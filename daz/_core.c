#include <Python.h>
#include <stdint.h>

#if defined(__aarch64__) || defined(_M_ARM64)

#ifdef _MSC_VER
#include <intrin.h>
#include <arm64intr.h>
#endif

#define FIZ (1u << 0)
#define AH  (1u << 1)
#define FZ  (1u << 24)

static uint64_t read_control(void)
{
#ifdef _MSC_VER
  return _ReadStatusReg(ARM64_FPCR);
#else
  uint64_t value;
  __asm__ volatile("mrs %0, fpcr" : "=r"(value));
  return value;
#endif
}

static void write_control(uint64_t value)
{
#ifdef _MSC_VER
  _WriteStatusReg(ARM64_FPCR, value);
#else
  __asm__ volatile("msr fpcr, %0" : : "r"(value));
#endif
}

/* In the default mode FZ also affects inputs. Leave AH unchanged. */
static int shared_fz(uint64_t control)
{
  return !(control & AH);
}

#elif defined(__SSE__) || defined(_M_X64) || defined(_M_IX86_FP)
#include <xmmintrin.h>

#define FIZ (1u << 6)   /* MXCSR.DAZ */
#define FZ  (1u << 15)  /* MXCSR.FTZ */

static uint64_t read_control(void)
{
  return _mm_getcsr();
}

static void write_control(uint64_t value)
{
  _mm_setcsr((unsigned int)value);
}

static int shared_fz(uint64_t control)
{
  return 0;
}

#else
#error "daz requires x86 with SSE or ARM64"
#endif

#define FLUSH_BITS ((uint64_t)(FIZ | FZ))

static PyObject* get_daz(PyObject* self, PyObject* unused)
{
  uint64_t control = read_control();
  return PyBool_FromLong((control & FIZ) ||
                         (shared_fz(control) && (control & FZ)));
}

static PyObject* get_ftz(PyObject* self, PyObject* unused)
{
  return PyBool_FromLong((read_control() & FZ) != 0);
}

static PyObject* set_daz(PyObject* self, PyObject* unused)
{
  uint64_t control = read_control();
  write_control(control | (shared_fz(control) ? FZ : FIZ));
  Py_RETURN_NONE;
}

static PyObject* unset_daz(PyObject* self, PyObject* unused)
{
  uint64_t control = read_control();
  /* Input flushing can also be inherited through FIZ with AH clear. */
  uint64_t mask = shared_fz(control) ? FLUSH_BITS : FIZ;
  write_control(control & ~mask);
  Py_RETURN_NONE;
}

static PyObject* set_ftz(PyObject* self, PyObject* unused)
{
  write_control(read_control() | FZ);
  Py_RETURN_NONE;
}

static PyObject* unset_ftz(PyObject* self, PyObject* unused)
{
  write_control(read_control() & ~(uint64_t)FZ);
  Py_RETURN_NONE;
}

/* Save both bits before changing either one. Two effective booleans
   cannot distinguish FZ from FZ plus an inherited FIZ on ARM64. */
static PyObject* exchange_mode(PyObject* self, PyObject* args)
{
  PyObject *daz, *ftz;
  if (!PyArg_ParseTuple(args, "O!O!:_exchange_mode",
                        &PyBool_Type, &daz, &PyBool_Type, &ftz))
    return NULL;

  uint64_t control = read_control();
  uint64_t bits = (ftz == Py_True) ? FZ : 0;
  if (shared_fz(control)) {
    if (daz != ftz) {
      PyErr_SetString(PyExc_NotImplementedError,
                      "DAZ and FTZ share a control in this floating-point mode");
      return NULL;
    }
  } else if (daz == Py_True) {
    bits |= FIZ;
  }

  unsigned long saved = (unsigned long)(control & FLUSH_BITS);
  PyObject* previous = PyLong_FromUnsignedLong(saved);
  if (previous != NULL)
    write_control((control & ~FLUSH_BITS) | bits);
  return previous;
}

static PyObject* restore_mode(PyObject* self, PyObject* previous)
{
  unsigned long bits = PyLong_AsUnsignedLong(previous);
  if (PyErr_Occurred())
    return NULL;
  /* Keep changes to rounding, exception status and unrelated control bits. */
  write_control((read_control() & ~FLUSH_BITS) | (bits & FLUSH_BITS));
  Py_RETURN_NONE;
}

static PyMethodDef methods[] = {
  {"set_ftz", set_ftz, METH_NOARGS, NULL},
  {"set_daz", set_daz, METH_NOARGS, NULL},
  {"get_ftz", get_ftz, METH_NOARGS, NULL},
  {"get_daz", get_daz, METH_NOARGS, NULL},
  {"unset_ftz", unset_ftz, METH_NOARGS, NULL},
  {"unset_daz", unset_daz, METH_NOARGS, NULL},
  {"_exchange_mode", exchange_mode, METH_VARARGS, NULL},
  {"_restore_mode", restore_mode, METH_O, NULL},
  {NULL, NULL, 0, NULL}
};

static struct PyModuleDef module = {
  PyModuleDef_HEAD_INIT,
  "_core",
  NULL,
  -1,
  methods,
  NULL,
  NULL,
  NULL,
  NULL
};

PyMODINIT_FUNC PyInit__core(void)
{
  return PyModule_Create(&module);
}
