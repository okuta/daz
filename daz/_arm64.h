#ifndef DAZ_ARM64_H
#define DAZ_ARM64_H

#include <Python.h>
#include <stdint.h>

#ifdef _MSC_VER
#include <intrin.h>
#include <arm64intr.h>
#endif

#define FPCR_FZ  (1ULL << 24)
#define FPCR_AH  (1ULL << 1)
#define FPCR_FIZ (1ULL << 0)

static uint64_t read_fpcr(void)
{
#ifdef _MSC_VER
  return _ReadStatusReg(ARM64_FPCR);
#else
  uint64_t fpcr;
  __asm__ volatile("mrs %0, fpcr" : "=r"(fpcr));
  return fpcr;
#endif
}

static void write_fpcr(uint64_t fpcr)
{
#ifdef _MSC_VER
  _WriteStatusReg(ARM64_FPCR, fpcr);
#else
  __asm__ volatile("msr fpcr, %0" : : "r"(fpcr));
#endif
}

enum flush_mode { DAZ, FTZ };

static PyObject* uses_shared_fz(PyObject* self, PyObject* args)
{
  /* AH is part of the calling thread's floating-point environment. */
  return PyBool_FromLong((read_fpcr() & FPCR_AH) == 0);
}

static void update_mode(enum flush_mode mode, int enable)
{
  uint64_t fpcr = read_fpcr();
  uint64_t mask = FPCR_FZ;

  /* FZ normally controls both inputs and outputs. With alternate
     handling enabled, only FIZ controls input flushing. */
  if (mode == DAZ) {
    if (fpcr & FPCR_AH) {
      mask = FPCR_FIZ;
    } else if (!enable) {
      /* An existing FIZ setting can also flush inputs independently. */
      mask |= FPCR_FIZ;
    }
  }
  write_fpcr(enable ? fpcr | mask : fpcr & ~mask);
}

static PyObject* set_daz(PyObject* self, PyObject* args)
{
  update_mode(DAZ, 1);
  Py_RETURN_NONE;
}

static PyObject* set_ftz(PyObject* self, PyObject* args)
{
  update_mode(FTZ, 1);
  Py_RETURN_NONE;
}

static PyObject* unset_daz(PyObject* self, PyObject* args)
{
  update_mode(DAZ, 0);
  Py_RETURN_NONE;
}

static PyObject* unset_ftz(PyObject* self, PyObject* args)
{
  update_mode(FTZ, 0);
  Py_RETURN_NONE;
}

/* ARM64 counterparts for the getters proposed in #7 and #8. The shared
   method table determines which functions are exposed to Python. */
static inline PyObject* get_daz(PyObject* self, PyObject* args)
{
  uint64_t fpcr = read_fpcr();
  return PyBool_FromLong((fpcr & FPCR_FIZ) ||
                         (!(fpcr & FPCR_AH) && (fpcr & FPCR_FZ)));
}

static inline PyObject* get_ftz(PyObject* self, PyObject* args)
{
  return PyBool_FromLong((read_fpcr() & FPCR_FZ) != 0);
}

#endif
