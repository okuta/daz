import struct
import sys
import unittest

import numpy as np

import daz
from daz._core import _uses_shared_fz


def reset_flush_modes():
    daz.unset_daz()
    daz.unset_ftz()


class TestDaz(unittest.TestCase):

    def setUp(self):
        # A runtime or a library may already have enabled flushing.
        self.shared_fz = _uses_shared_fz()
        reset_flush_modes()
        self.addCleanup(reset_flush_modes)
        self.scale = 128
        self.normal = sys.float_info.min
        self.denormal = sys.float_info.min / self.scale

    def check_normal(self):
        assert self.normal == self.denormal * self.scale
        assert self.normal / self.scale == self.denormal

    def test_normal(self):
        self.check_normal()

    def test_daz(self):
        daz.set_daz()
        assert self.normal / self.scale == 0
        assert self.denormal * self.scale == 0
        assert self.denormal == 0
        # DAZ affects comparisons. Also check the stored result bit for bit.
        result = self.normal / self.scale
        expected = 0.0 if self.shared_fz else self.denormal
        assert struct.pack('d', result) == struct.pack('d', expected)
        daz.unset_daz()
        self.check_normal()

    def test_ftz(self):
        daz.set_ftz()
        assert self.normal / self.scale == 0
        if self.shared_fz:
            assert self.denormal * self.scale == 0
            assert self.denormal == 0
        else:
            assert self.denormal * self.scale == self.normal
            assert self.denormal != 0
        daz.unset_ftz()
        self.check_normal()

    def test_both(self):
        daz.set_ftz()
        daz.set_daz()
        assert self.denormal * self.scale == 0
        result = self.normal / self.scale
        assert struct.pack('d', result) == struct.pack('d', 0.0)
        reset_flush_modes()
        self.check_normal()

    def test_unset_daz_after_ftz(self):
        daz.set_ftz()
        daz.unset_daz()
        assert self.denormal * self.scale == self.normal
        if self.shared_fz:
            assert self.normal / self.scale == self.denormal
        else:
            assert self.normal / self.scale == 0

    def test_unset_ftz_after_daz(self):
        daz.set_daz()
        daz.unset_ftz()
        if self.shared_fz:
            self.check_normal()
        else:
            assert self.denormal * self.scale == 0


class TestDazWithNumPy(unittest.TestCase):

    dtype = np.float64

    def setUp(self):
        self.shared_fz = _uses_shared_fz()
        reset_flush_modes()
        self.addCleanup(reset_flush_modes)
        self.scale = 2
        self.normal = np.full(3, np.finfo(self.dtype).tiny, dtype=self.dtype)
        self.denormal = self.normal / self.scale

    def check_normal(self):
        np.testing.assert_equal(self.normal, self.denormal * self.scale)
        np.testing.assert_equal(self.normal / self.scale, self.denormal)

    def test_normal(self):
        self.check_normal()

    def test_daz(self):
        daz.set_daz()
        np.testing.assert_equal(self.normal / self.scale, 0)
        np.testing.assert_equal(self.denormal * self.scale, 0)
        np.testing.assert_equal(self.denormal, 0)
        expected = self.denormal
        if self.shared_fz:
            expected = np.zeros_like(self.denormal)
        assert (self.normal / self.scale).tobytes() == expected.tobytes()
        daz.unset_daz()
        self.check_normal()

    def test_ftz(self):
        daz.set_ftz()
        np.testing.assert_equal(self.normal / self.scale, 0)
        if self.shared_fz:
            np.testing.assert_equal(self.denormal * self.scale, 0)
            np.testing.assert_equal(self.denormal, 0)
        else:
            np.testing.assert_equal(self.denormal * self.scale, self.normal)
            assert np.all(self.denormal != 0)
        daz.unset_ftz()
        self.check_normal()

    def test_both(self):
        daz.set_ftz()
        daz.set_daz()
        np.testing.assert_equal(self.denormal * self.scale, 0)
        result = self.normal / self.scale
        assert result.tobytes() == np.zeros_like(result).tobytes()
        reset_flush_modes()
        self.check_normal()


class TestDazWithNumPyFloat32(TestDazWithNumPy):

    dtype = np.float32
