#include <Python.h>

#if defined(__SSE__) || defined(_M_X64) || (defined(_M_IX86_FP) && _M_IX86_FP >= 1)
#define DAZ_HAS_SSE
#define FLUSH_MASK ((1u << 6) | (1u << 15))
#include <xmmintrin.h>
#endif

static PyObject* set_daz(PyObject* self, PyObject* unused)
{
#ifdef DAZ_HAS_SSE
  unsigned int mxcsr = _mm_getcsr();
  mxcsr |= (1<<6);
  _mm_setcsr(mxcsr);
#endif
  Py_INCREF(Py_None);
  return Py_None;
}

static PyObject* set_ftz(PyObject* self, PyObject* unused)
{
#ifdef DAZ_HAS_SSE
  unsigned int mxcsr = _mm_getcsr();
  mxcsr |= (1<<15);
  _mm_setcsr(mxcsr);
#endif
  Py_INCREF(Py_None);
  return Py_None;
}

static PyObject* get_daz(PyObject* self, PyObject* unused)
{
#ifdef DAZ_HAS_SSE
  unsigned int mxcsr = _mm_getcsr();
  if((1<<6)&mxcsr)
    Py_RETURN_TRUE;
#endif
  Py_RETURN_FALSE;
}

static PyObject* get_ftz(PyObject* self, PyObject* unused)
{
#ifdef DAZ_HAS_SSE
  unsigned int mxcsr = _mm_getcsr();
  if((1<<15)&mxcsr)
    Py_RETURN_TRUE;
#endif
  Py_RETURN_FALSE;
}

static PyObject* unset_daz(PyObject* self, PyObject* unused)
{
#ifdef DAZ_HAS_SSE
  unsigned int mxcsr = _mm_getcsr();
  mxcsr &= ~(1<<6);
  _mm_setcsr(mxcsr);
#endif
  Py_INCREF(Py_None);
  return Py_None;
}

static PyObject* unset_ftz(PyObject* self, PyObject* unused)
{
#ifdef DAZ_HAS_SSE
  unsigned int mxcsr = _mm_getcsr();
  mxcsr &= ~(1<<15);
  _mm_setcsr(mxcsr);
#endif
  Py_INCREF(Py_None);
  return Py_None;
}

/* Save only the flush controls. Changes to rounding and exception flags
   made inside the block must survive its exit. */
static PyObject* save_mode(PyObject* self, PyObject* unused)
{
#ifdef DAZ_HAS_SSE
  return PyLong_FromUnsignedLong(_mm_getcsr() & FLUSH_MASK);
#else
  PyErr_SetString(PyExc_NotImplementedError,
                  "this build cannot control subnormal handling");
  return NULL;
#endif
}

static PyObject* restore_mode(PyObject* self, PyObject* saved)
{
  unsigned long bits = PyLong_AsUnsignedLong(saved);
  if (PyErr_Occurred())
    return NULL;
#ifdef DAZ_HAS_SSE
  _mm_setcsr((_mm_getcsr() & ~FLUSH_MASK) | (bits & FLUSH_MASK));
#endif
  Py_RETURN_NONE;
}

static PyMethodDef methods[] = {
  {"_save_mode", save_mode, METH_NOARGS, 0},
  {"_restore_mode", restore_mode, METH_O, 0},
  {"set_ftz", set_ftz, METH_NOARGS, 0},
  {"set_daz", set_daz, METH_NOARGS, 0},
  {"get_ftz", get_ftz, METH_NOARGS, 0},
  {"get_daz", get_daz, METH_NOARGS, 0},
  {"unset_ftz", unset_ftz, METH_NOARGS, 0},
  {"unset_daz", unset_daz, METH_NOARGS, 0},
  {NULL, NULL, 0, NULL}
};


#if PY_MAJOR_VERSION >= 3
static struct PyModuleDef module = {
  PyModuleDef_HEAD_INIT,
  "_core",
  NULL,
  -1,
  methods,
  NULL,
  NULL,
  NULL
};

PyMODINIT_FUNC PyInit__core(void)
{
  return PyModule_Create(&module);
}
#else
PyMODINIT_FUNC init_core(void)
{
  Py_InitModule("_core", methods);
}
#endif
