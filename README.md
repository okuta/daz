# daz : Denormals are zeros
The tool to change the CPU flag about denormals number.

[![pypi](https://img.shields.io/pypi/v/daz.svg)](https://pypi.python.org/pypi/daz)
[![GitHub license](https://img.shields.io/github/license/chainer/daz.svg)](https://github.com/chainer/daz)
[![CI](https://github.com/chainer/daz/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/chainer/daz/actions/workflows/ci.yml)


# Usage

```python
import daz
daz.set_ftz()
daz.set_daz()
```

On x86, DAZ (inputs) and FTZ (results) are independent. In the default
ARM64 mode (including Apple Silicon), changing either affects both.
To preserve subnormal values on both platforms, call `daz.unset_daz()`
and `daz.unset_ftz()` on the thread performing the calculation.
