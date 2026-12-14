[![pypi](https://img.shields.io/pypi/v/daz.svg)](https://pypi.python.org/pypi/daz)
[![GitHub license](https://img.shields.io/github/license/chainer/daz.svg)](https://github.com/chainer/daz)
[![CI](https://github.com/chainer/daz/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/chainer/daz/actions/workflows/ci.yml)

# daz : Denormals are zeros
The tool to change the CPU flag about denormals number.

  * **DAZ** (Denormals-Are-Zero) treats denormal inputs as zero
  * **FTZ** (Flush-To-Zero) writes zero for denormal outputs


# Application

On x86-64 CPUs with 64-bit programs, the CPUs SSE unit performs the floating point operations.
When it comes to calculate with denormal (aka. subnormal) numbers, there are performance penalties.

If your specific use-case doesn't require highest accuracy with small numbers,
these can be treated as - or rounded to - zero.
This is achieved by setting the CPU-flags.
When doing so, the calculations won't be slowed down by factors!

See [Wikipedia](https://en.wikipedia.org/wiki/Subnormal_number) for additional infos on denormal numbers.

In python, especially [NumPy](https://numpy.org/) functions show a measurable benefit.


# Usage

Use `with DAZ():` to flush subnormal inputs and results on the calling
thread. Both settings are restored on exit, even if an exception is raised.
For a persistent change, call `daz.set_flush_denormal(True)` to flush
subnormals or `daz.set_flush_denormal(False)` to preserve them.

On ARM64 (including Apple Silicon), the default mode links DAZ and FTZ.
Changing either affects both, and requesting different values in a
context raises `NotImplementedError`. Independent controls are available
on x86 and when ARM64 alternate handling is already enabled.

basic functional use:
```python
import daz
daz.set_ftz()
daz.set_daz()
daz.unset_ftz()
daz.unset_daz()
daz.get_ftz()
daz.get_daz()
```

alternative 1:
```python
from daz import DAZ
# prev_daz: bool = DAZ.set_daz(daz: bool | None = True)
# prev_ftz: bool = DAZ.set_ftz(ftz: bool | None = True)
prev_daz = DAZ.set_daz(True)
prev_ftz = DAZ.set_ftz()
```

alternative 2:
```python
from daz import DAZ

# DAZ(daz: bool = True, ftz: bool = True)
with DAZ():
    # daz and ftz set True
    pass

with DAZ(False, True):  # requires independent controls
    # daz unset, but ftz set True
    pass
```
