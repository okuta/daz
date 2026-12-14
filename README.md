[![pypi](https://img.shields.io/pypi/v/daz.svg)](https://pypi.python.org/pypi/daz)
[![GitHub license](https://img.shields.io/github/license/chainer/daz.svg)](https://github.com/chainer/daz)
[![travis](https://img.shields.io/travis/chainer/daz/master.svg)](https://travis-ci.org/chainer/daz)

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

Use `DAZ` for temporary changes on the calling thread. It restores both
settings on exit, including when an exception leaves the block.

```python
from daz import DAZ

with DAZ():
    # Flush subnormal inputs and results.
    pass

with DAZ(daz=False, ftz=False):
    # Preserve subnormal inputs and results.
    pass
```

Both options are keyword-only booleans and default to `True`. For example,
`DAZ(daz=False, ftz=True)` flushes only results on x86. If the build cannot
save the controls or apply the requested settings, entering the context
raises `NotImplementedError`. Keep `await` and `yield` outside the block.
