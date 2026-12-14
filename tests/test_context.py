import concurrent.futures
import threading

import pytest

import daz


def modes():
    return daz.get_daz(), daz.get_ftz()


@pytest.fixture(autouse=True)
def reset_modes():
    before_daz, before_ftz = modes()
    daz.unset_daz()
    daz.unset_ftz()
    yield
    (daz.set_daz if before_daz else daz.unset_daz)()
    (daz.set_ftz if before_ftz else daz.unset_ftz)()


def test_nested_context_restores_each_entry():
    flush = daz.DAZ()
    with flush as active:
        assert active == modes() == (True, True)
        with pytest.raises(ValueError):
            with flush:
                daz.unset_ftz()
                raise ValueError
        assert modes() == (True, True)
    assert modes() == (False, False)


def test_mixed_settings():
    with daz.DAZ(daz=True, ftz=False) as active:
        assert active == modes() == (True, False)
    assert modes() == (False, False)


def test_keyword_only_controls():
    with pytest.raises(TypeError):
        daz.DAZ(False)
    with daz.DAZ(daz=False, ftz=False) as active:
        assert active == modes() == (False, False)


@pytest.mark.parametrize('value', [1, None, 'False'])
def test_invalid_settings_leave_flags_unchanged(value):
    with pytest.raises(TypeError):
        daz.DAZ(ftz=value)
    flush = daz.DAZ()
    flush.daz = value
    with pytest.raises(TypeError):
        with flush:
            pytest.fail('entered with invalid settings')
    assert modes() == (False, False)


def test_unavailable_setting_rolls_back(monkeypatch):
    monkeypatch.setattr(daz._core, 'set_ftz', daz.unset_ftz)
    with pytest.raises(NotImplementedError):
        with daz.DAZ():
            pytest.fail('entered without FTZ')
    assert modes() == (False, False)


def test_failed_entry_restores_both_settings(monkeypatch):
    def fail():
        raise RuntimeError('cannot enable FTZ')

    monkeypatch.setattr(daz._core, 'set_ftz', fail)
    with pytest.raises(RuntimeError, match='cannot enable FTZ'):
        with daz.DAZ():
            pytest.fail('entered a partially configured context')
    assert modes() == (False, False)


def test_failed_setter_is_not_needed_to_restore_settings(monkeypatch):
    daz.set_ftz()
    previous = modes()

    def fail():
        daz.unset_ftz()
        raise RuntimeError('FTZ changed before failure')

    monkeypatch.setattr(daz._core, 'set_ftz', fail)
    with pytest.raises(RuntimeError, match='changed before failure'):
        with daz.DAZ():
            pytest.fail('entered a partially configured context')
    assert modes() == previous


def test_same_context_in_two_threads():
    flush = daz.DAZ()
    barrier = threading.Barrier(2, timeout=10)

    def worker():
        daz.set_daz()
        daz.set_ftz()
        with flush:
            barrier.wait()
            barrier.wait()
        return modes()

    # The first thread to enter also exits first.
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        with flush:
            result = pool.submit(worker)
            barrier.wait()
        barrier.wait()
        assert modes() == (False, False)
        assert result.result() == (True, True)
