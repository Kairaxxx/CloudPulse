"""Power countdown timer (Toolbox tab): shutdown / restart / sleep.

A one-shot ``threading.Timer`` armed by an explicit click. Every entry
point calls :func:`core.safety.require_live`, so in read-only preview mode
arming is always blocked (the UI shows the block message instead).

Cancel works at any moment before the command is issued, and the timer is
thread-safe (a small lock around arm/cancel/state).
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass

from core import safety
from utils.win_utils import run_hidden

log = logging.getLogger(__name__)

# Sleep never touches hibernation/power-plan state: it uses the documented
# ``SetSuspendState`` API directly inside ``_fire``.

LABEL = "Power countdown"


@dataclass
class TimerState:
    action: str = ""
    action_label: str = ""
    seconds_left: int = 0
    armed: bool = False

    def as_dict(self) -> dict:
        return {
            "action": self.action,
            "action_label": self.action_label,
            "seconds_left": self.seconds_left,
            "armed": self.armed,
        }


_state = TimerState()
_lock = threading.Lock()
_timer: threading.Timer | None = None
_tick_cb = None  # set by the UI: called every second with seconds_left
_done_cb = None  # set by the UI: called when the timer finishes/cancels


def set_callbacks(tick=None, done=None) -> None:
    global _tick_cb, _done_cb
    _tick_cb = tick
    _done_cb = done


def _label(action: str) -> str:
    return {"shutdown": "Shutdown", "restart": "Restart",
            "sleep": "Sleep"}.get(action, action)


def _fire(action: str) -> None:
    global _timer
    log.warning("power countdown fired: %s", action)
    try:
        if action == "sleep":
            # Documented, reversible-by-nature: suspend now (no state saved).
            import ctypes

            # BOOLEAN SetSuspendState(BOOLEAN Hibernate, BOOLEAN ForceCritical,
            #                         BOOLEAN DisableWakeEvent)
            ctypes.windll.powrprof.SetSuspendState(0, 0, 0)
        else:
            cmd = ["shutdown", "/s", "/t", "0"] if action == "shutdown" \
                else ["shutdown", "/r", "/t", "0"]
            run_hidden(cmd, timeout=10)
    except Exception as exc:  # noqa: BLE001
        log.error("power countdown fire failed: %s", exc)
    with _lock:
        _timer = None
        _state.armed = False
        _state.seconds_left = 0
    if _done_cb:
        try:
            _done_cb()
        except Exception:  # noqa: BLE001
            log.exception("done callback failed")


def _tick(seconds_left: int) -> None:
    with _lock:
        if not _state.armed:
            return
        _state.seconds_left = seconds_left
    if _tick_cb:
        try:
            _tick_cb(seconds_left)
        except Exception:  # noqa: BLE001
            log.exception("tick callback failed")


def arm(action: str, minutes: int) -> dict:
    """Arm the countdown (raises SafetyBlock in preview)."""
    safety.require_live(f"{LABEL}: {_label(action)}")
    if action not in ("shutdown", "restart", "sleep"):
        raise ValueError(f"unknown action {action!r}")
    if minutes <= 0:
        raise ValueError("minutes must be positive")

    global _timer
    total = int(minutes * 60)

    def _loop(left: int) -> None:
        global _timer
        with _lock:
            if not _state.armed:
                return
        if left <= 0:
            _fire(action)
            return
        _tick(left)
        with _lock:
            if not _state.armed:
                return
            t = threading.Timer(1.0, _loop, args=(left - 1,))
            t.daemon = True
            _timer = t
        t.start()

    with _lock:
        if _timer is not None:
            _timer.cancel()
        _state.action = action
        _state.action_label = _label(action)
        _state.seconds_left = total
        _state.armed = True
        t = threading.Timer(1.0, _loop, args=(total,))
        t.daemon = True
        _timer = t
    t.start()

    log.info("armed %s countdown: %d min", action, minutes)
    return _state.as_dict()


def cancel() -> dict:
    """Cancel an armed countdown (always allowed -- it only stops a timer)."""
    global _timer
    with _lock:
        was_armed = _state.armed
        if _timer is not None:
            _timer.cancel()
            _timer = None
        _state.armed = False
        _state.seconds_left = 0
        _state.action = ""
        _state.action_label = ""
    if was_armed and _done_cb:
        try:
            _done_cb()
        except Exception:  # noqa: BLE001
            log.exception("done callback failed")
    log.info("countdown cancelled (was armed=%s)", was_armed)
    return _state.as_dict()


def status() -> dict:
    with _lock:
        return _state.as_dict()


def shutdown() -> None:
    """Teardown: never leave a pending timer behind on quit."""
    cancel()
