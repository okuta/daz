from __future__ import annotations

import threading

from daz import _core


def set_flush_denormal(enabled: bool) -> None:
    """Enable or disable subnormal input and result flushing on this thread."""
    _core._exchange_mode(enabled, enabled)


class _SavedModes(threading.local):
    def __init__(self):
        self.stack = []


class DAZ:
    """Temporarily flush subnormal inputs and results on the calling thread."""

    def __init__(self, daz: bool = True, ftz: bool = True) -> None:
        self.daz = daz
        self.ftz = ftz
        self._saved = _SavedModes()

    @staticmethod
    def set_daz(daz: bool | None = True) -> bool:
        """Return the previous input mode and optionally change it."""
        prev = _core.get_daz()
        if daz is not None:
            if daz:
                _core.set_daz()
            else:
                _core.unset_daz()
        return prev

    @staticmethod
    def set_ftz(ftz: bool | None = True) -> bool:
        """Return the previous result mode and optionally change it."""
        prev = _core.get_ftz()
        if ftz is not None:
            if ftz:
                _core.set_ftz()
            else:
                _core.unset_ftz()
        return prev

    def __enter__(self) -> tuple[bool, bool]:
        self._saved.stack.append(_core._exchange_mode(self.daz, self.ftz))
        return self.daz, self.ftz

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        _core._restore_mode(self._saved.stack.pop())
