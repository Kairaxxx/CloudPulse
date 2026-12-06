"""Shared animation helpers (smooth tab swaps, rolling numbers).

v1.1 transitions are pure geometry: the widget is only *moved*, never
re-rendered through an opacity effect, so heavy pages (graphs, tables)
keep a buttery 60 FPS and the UI thread is never blocked.
"""

from __future__ import annotations

import logging
import time

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QTimer
from PyQt6.QtWidgets import QWidget

log = logging.getLogger(__name__)

# Single source of truth for the cloud-like page transition.
TRANSITION_MS = 220


def fade_slide_in(widget: QWidget, duration: int = TRANSITION_MS,
                  dx: int = 14) -> None:
    """Slide *widget* into place with a 220 ms OutCubic ease.

    Used when switching tabs. A still-running slide on the same widget
    is stopped first so two animations can never fight over its
    position (that was a source of visible jank on fast tab switching).
    """
    previous = getattr(widget, "_cp_slide", None)
    if previous is not None:
        try:
            previous.stop()
        except RuntimeError:  # pragma: no cover - already deleted
            pass
        widget._cp_slide = None
        # reuse the home position captured by the interrupted run so a
        # mid-flight restart cannot drift the page off its layout spot
        home = getattr(widget, "_cp_home", widget.pos())
    else:
        home = widget.pos()
    widget._cp_home = home

    if not dx:
        return

    widget.move(home.x() + dx, home.y())
    move = QPropertyAnimation(widget, b"pos", widget)
    move.setDuration(duration)
    move.setStartValue(widget.pos())
    move.setEndValue(home)
    move.setEasingCurve(QEasingCurve.Type.OutCubic)

    def _clear(_w=widget, _m=move) -> None:
        if getattr(_w, "_cp_slide", None) is _m:
            _w._cp_slide = None

    move.finished.connect(_clear)
    widget._cp_slide = move
    move.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)


def animate_number(label, target: float, suffix: str = "",
                   decimals: int = 0, duration: int = 380) -> None:
    """Roll the number inside *label* from its displayed value to *target*.

    Uses a plain timer (no custom Qt property needed) with an ease-out
    curve so cards feel alive instead of snapping. 16 ms tick = 60 FPS.
    """
    state = getattr(label, "_cp_display", None)
    start = float(state) if state is not None else 0.0
    label._cp_display = float(target)

    if duration <= 0 or abs(target - start) < 1e-9:
        label.setText(f"{target:.{decimals}f}{suffix}")
        return

    timer = QTimer(label)
    timer.setInterval(16)
    began = time.monotonic()
    span = duration / 1000.0

    def _tick() -> None:
        try:
            k = min(1.0, (time.monotonic() - began) / span)
            eased = 1.0 - (1.0 - k) ** 3
            value = start + (target - start) * eased
            label.setText(f"{value:.{decimals}f}{suffix}")
            if k >= 1.0:
                timer.stop()
        except Exception:  # noqa: BLE001 - animation must never abort
            log.exception("counter animation failed")
            timer.stop()

    timer.timeout.connect(_tick)
    timer.start()
    _tick()
