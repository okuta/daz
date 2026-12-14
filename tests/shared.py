import sys

import numpy as np
import pytest

import daz


@pytest.mark.parametrize('enable', [daz.set_daz, daz.set_ftz])
@pytest.mark.parametrize('disable', [daz.unset_daz, daz.unset_ftz])
def test_shared_control(enable, disable):
    normal = sys.float_info.min
    subnormal = normal / 2

    enable()
    assert daz.get_daz() and daz.get_ftz()
    assert subnormal == 0
    assert subnormal * 2 == 0
    result = normal / 2

    disable()
    assert not daz.get_daz() and not daz.get_ftz()
    assert result == 0
    assert subnormal * 2 == normal
    assert normal / 2 == subnormal


@pytest.mark.parametrize('enable', [daz.set_daz, daz.set_ftz])
@pytest.mark.parametrize('dtype', [np.float32, np.float64])
def test_shared_control_with_numpy(enable, dtype):
    normal = np.full(3, np.finfo(dtype).tiny, dtype=dtype)
    subnormal = normal / 2
    enable()
    np.testing.assert_equal(subnormal, 0)
    np.testing.assert_equal(subnormal * 2, 0)
    result = normal / 2
    daz.unset_ftz()
    daz.unset_daz()
    np.testing.assert_equal(result, 0)


@pytest.mark.parametrize('flags', [(True, False), (False, True)])
def test_unsupported_pair_leaves_state_unchanged(flags):
    with pytest.raises(NotImplementedError):
        with daz.DAZ(*flags):
            pytest.fail('A mixed mode cannot use the shared control')
    assert not daz.get_daz() and not daz.get_ftz()
