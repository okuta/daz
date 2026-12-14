#if defined(__aarch64__) || defined(_M_ARM64)
#include "_arm64.h"
#else
#include <Python.h>
#include <xmmintrin.h>

static PyObject* set_daz(void)
{
  unsigned int mxcsr = _mm_getcsr();
  mxcsr |= (1<<6);
  _mm_setcsr(mxcsr);
  Py_INCREF(Py_None);
  return Py_None;
}

static PyObject* set_ftz(void)
{
  unsigned int mxcsr = _mm_getcsr();
  mxcsr |= (1<<15);
  _mm_setcsr(mxcsr);
  Py_INCREF(Py_None);
  return Py_None;
}

static PyObject* unset_daz(void)
{
  unsigned int mxcsr = _mm_getcsr();
  mxcsr &= ~(1<<6);
  _mm_setcsr(mxcsr);
  Py_INCREF(Py_None);
  return Py_None;
}

static PyObject* unset_ftz(void)
{
  unsigned int mxcsr = _mm_getcsr();
  mxcsr &= ~(1<<15);
  _mm_setcsr(mxcsr);
  Py_INCREF(Py_None);
  return Py_None;
}

static PyObject* uses_shared_fz(PyObject* self, PyObject* args)
{
  Py_RETURN_FALSE;
}
#endif

static PyMethodDef methods[] = {
  {"set_ftz", (PyCFunction)set_ftz, METH_NOARGS, 0},
  {"set_daz", (PyCFunction)set_daz, METH_NOARGS, 0},
  {"unset_ftz", (PyCFunction)unset_ftz, METH_NOARGS, 0},
  {"unset_daz", (PyCFunction)unset_daz, METH_NOARGS, 0},
  {"_uses_shared_fz", uses_shared_fz, METH_NOARGS, 0},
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
