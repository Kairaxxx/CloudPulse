"""Guards for UI slots that run from timers or worker callbacks (v2.0.2).

An uncaught Python exception inside a Qt slot can abort the whole
application (PyQt escalates it to ``qFatal``), so every timer-driven
slot is wrapped with :func:`guarded`: the error is logged and the GUI
keeps running.
"""

from __future__ import annotations

import functools
import logging

log = logging.getLogger(__name__)


def guarded(fn):
    """Return *fn* wrapped so it can never raise into the Qt event loop."""

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception:  # noqa: BLE001 - a slot must never abort the app
            log.exception("UI slot %s failed", getattr(fn, "__name__", fn))
            return None

    return wrapper
