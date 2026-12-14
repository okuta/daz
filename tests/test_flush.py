import sys

import numpy as np
import pytest

import daz


def modes():
    return daz.get_daz(), daz.get_ftz()


def test_flush_denormal():
    normal = sys.float_info.min
    subnormal = normal / 2
    daz.set_flush_denormal(True)
    assert modes() == (True, True)
    assert subnormal * 2 == 0
    result = normal / 2

    # Check the stored value after disabling DAZ, which affects comparisons.
    daz.set_flush_denormal(False)
    assert modes() == (False, False)
    assert result == 0
    assert subnormal * 2 == normal
    assert normal / 2 == subnormal


@pytest.mark.parametrize('dtype', [np.float32, np.float64])
def test_context_with_numpy(dtype):
    normal = np.full(3, np.finfo(dtype).tiny, dtype=dtype)
    subnormal = normal / 2
    with daz.DAZ() as active:
        assert active == modes() == (True, True)
        np.testing.assert_equal(subnormal * 2, 0)
        result = normal / 2

    assert modes() == (False, False)
    np.testing.assert_equal(result, 0)
    np.testing.assert_equal(subnormal * 2, normal)
    np.testing.assert_equal(normal / 2, subnormal)


def test_nested_context_restores_after_exception():
    flush = daz.DAZ()
    with flush:
        with pytest.raises(ValueError):
            with daz.DAZ(False, False):
                assert modes() == (False, False)
                with flush:
                    assert modes() == (True, True)
                assert modes() == (False, False)
                raise ValueError
        assert modes() == (True, True)
    assert modes() == (False, False)


def test_context_restores_enabled_flags():
    daz.set_daz()
    daz.set_ftz()
    with daz.DAZ(False, False):
        assert modes() == (False, False)
    assert modes() == (True, True)


def test_legacy_api():
    daz.set_ftz()
    daz.set_daz()
    assert modes() == (True, True)
    assert daz.DAZ.set_daz(None) is True
    assert daz.DAZ.set_ftz(None) is True
    assert modes() == (True, True)
    daz.unset_ftz()
    daz.unset_daz()
    assert modes() == (False, False)


def test_invalid_mode_leaves_state_unchanged():
    with pytest.raises(TypeError):
        daz.set_flush_denormal(None)
    assert modes() == (False, False)
