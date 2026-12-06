"""Keep a page's scroll content exactly as wide as its viewport.

QScrollArea with ``widgetResizable(True)`` still grows the inner widget
past the viewport when a child row demands a large *minimum* width, and
with the horizontal scrollbar disabled that overflow simply clips off the
right edge - unreachable.  Pinning the body width to the viewport keeps
every card aligned with the frame; the rows themselves wrap (FlowLayout)
or shrink (word-wrapped labels) instead of running off screen.
"""

from __future__ import annotations

from PyQt6.QtWidgets import QScrollArea, QWidget


def fit_body_width(scroll: QScrollArea | None, body: QWidget | None) -> None:
    """Constrain *body* to *scroll*'s viewport width (safe no-op if absent)."""
    if scroll is None or body is None:
        return
    viewport = scroll.viewport()
    if viewport is None:
        return
    width = max(1, viewport.width())
    if body.maximumWidth() != width:
        body.setMaximumWidth(width)
    if body.minimumWidth() > width:
        body.setMinimumWidth(width)
