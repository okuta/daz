import threading
import typing

import daz._core as daz_core


class _SavedModes(threading.local):
    def __init__(self):
        self.stack = []


def _modes() -> typing.Tuple[bool, bool]:
    return daz_core.get_daz(), daz_core.get_ftz()


def _validate(daz: bool, ftz: bool) -> None:
    if not isinstance(daz, bool) or not isinstance(ftz, bool):
        raise TypeError('daz and ftz must be bools')


def _apply(daz: bool, ftz: bool) -> None:
    if daz:
        daz_core.set_daz()
    else:
        daz_core.unset_daz()
    if ftz:
        daz_core.set_ftz()
    else:
        daz_core.unset_ftz()


class DAZ:
    """Temporarily set both subnormal controls on the calling thread."""

    def __init__(self, *, daz: bool = True, ftz: bool = True) -> None:
        _validate(daz, ftz)
        self.daz = daz
        self.ftz = ftz
        self._saved = _SavedModes()

    def __enter__(self) -> typing.Tuple[bool, bool]:
        """Return (DAZ, FTZ) once both requested settings are active."""
        requested = self.daz, self.ftz
        _validate(*requested)
        self._saved.stack.append(daz_core._save_mode())
        try:
            _apply(*requested)
            if _modes() != requested:
                raise NotImplementedError('requested DAZ/FTZ mode unavailable')
            return requested
        except BaseException:
            # Python only calls __exit__ after __enter__ succeeds.
            self._restore()
            raise

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self._restore()

    def _restore(self) -> None:
        daz_core._restore_mode(self._saved.stack.pop())
