"""Central safety guard: preview mode hard-blocks every system mutation.

All tweak entry points in ``core.tweaks`` and ``core.profiles`` must call
:func:`require_live` before touching the registry, power plan, process
priority, memory or network settings. Telemetry and radar never call it
because they are100% read-only.
"""

from __future__ import annotations

import logging

log = logging.getLogger(__name__)

_preview = False


class SafetyBlock(RuntimeError):
    """Raised when a mutation is attempted while preview mode is on."""


def set_preview(enabled: bool) -> None:
    """Enable/disable read-only preview mode (set once at startup)."""
    global _preview
    _preview = bool(enabled)
    log.info("preview mode = %s", _preview)


def is_preview() -> bool:
    return _preview


def require_live(action: str = "system tweak") -> None:
    """Block the call unless CloudPulse is running in live mode."""
    if _preview:
        msg = (f"Blocked '{action}': CloudPulse is running in read-only "
               "preview mode, so no system changes are allowed.")
        log.warning(msg)
        raise SafetyBlock(msg)


def guard(action: str):
    """Decorator form of :func:`require_live`."""
    import functools

    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            require_live(action)
            return fn(*args, **kwargs)

        return wrapper

    return deco
