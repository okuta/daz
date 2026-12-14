import sys
import unittest

import numpy as np

import daz


class TestDaz(unittest.TestCase):

    def setUp(self):
        self.scale = 128
        self.normal = sys.float_info.min
        self.denormal = sys.float_info.min / self.scale

    def check_normal(self):
        assert self.normal == self.denormal * self.scale
        assert self.normal / self.scale == self.denormal
        assert not daz.get_daz()
        assert not daz.get_ftz()

    def test_normal(self):
        self.check_normal()

    def test_daz(self):
        daz.set_daz()
        assert daz.get_daz()
        assert not daz.get_ftz()
        assert self.normal / self.scale == 0
        assert self.denormal * self.scale == 0
        assert self.denormal == 0
        daz.unset_daz()
        self.check_normal()

    def test_ftz(self):
        daz.set_ftz()
        assert daz.get_ftz()
        assert not daz.get_daz()
        assert self.normal / self.scale == 0
        assert self.denormal * self.scale == self.normal
        assert self.denormal != 0
        daz.unset_ftz()
        self.check_normal()


class TestDazWithNumPy(unittest.TestCase):

    dtype = np.float64

    def setUp(self):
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
        result = self.normal / self.scale
        daz.unset_daz()
        np.testing.assert_equal(result, self.denormal)
        self.check_normal()

    def test_ftz(self):
        daz.set_ftz()
        np.testing.assert_equal(self.normal / self.scale, 0)
        np.testing.assert_equal(self.denormal * self.scale, self.normal)
        assert np.all(self.denormal != 0)
        daz.unset_ftz()
        self.check_normal()


class TestDazWithNumPyFloat32(TestDazWithNumPy):

    dtype = np.float32


class TestIndependentControls(unittest.TestCase):

    def test_daz_preserves_stored_result(self):
        normal = sys.float_info.min
        subnormal = normal / 2
        daz.set_daz()
        result = normal / 2
        daz.unset_daz()
        assert result == subnormal

    def test_mixed_context(self):
        for flags in [(True, False), (False, True)]:
            with daz.DAZ(*flags) as active:
                assert active == (daz.get_daz(), daz.get_ftz()) == flags
                with daz.DAZ():
                    assert daz.get_daz() and daz.get_ftz()
                assert (daz.get_daz(), daz.get_ftz()) == flags
            assert not daz.get_daz() and not daz.get_ftz()

    def test_unset_preserves_other_flag(self):
        daz.set_daz()
        daz.set_ftz()
        daz.unset_ftz()
        assert daz.get_daz() and not daz.get_ftz()
        daz.set_ftz()
        daz.unset_daz()
        assert daz.get_ftz() and not daz.get_daz()
