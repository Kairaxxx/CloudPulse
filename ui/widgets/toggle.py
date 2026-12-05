"""Smooth iOS-style animated toggle switch."""

from __future__ import annotations

from PyQt6.QtCore import (
    QEasingCurve,
    QPointF,
    QPropertyAnimation,
    QRectF,
    Qt,
    pyqtProperty,
    pyqtSignal,
)
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QSizePolicy, QWidget

from ui import theme


class AnimatedToggle(QWidget):
    """Rounded switch with a sliding handle and a soft inner accent glow.

    The track and the handle share one padding constant, so the handle
    sits exactly ``PAD`` pixels from every track edge at both ends of its
    travel - no clipping and no overflow.
    """

    toggled = pyqtSignal(bool)

    TRACK_W = 44
    TRACK_H = 22
    PAD = 2

    def __init__(self, checked: bool = False, parent=None) -> None:
        super().__init__(parent)
        self._checked = checked
        self._progress = 1.0 if checked else 0.0
        self.setFixedSize(self.TRACK_W, self.TRACK_H)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.setToolTip("Switch profile")
        self._anim = QPropertyAnimation(self, b"progress", self)
        self._anim.setDuration(220)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    # ------------------------------------------------------------------ #
    @pyqtProperty(float)
    def progress(self) -> float:
        return self._progress

    @progress.setter
    def progress(self, value: float) -> None:
        self._progress = value
        self.update()

    # ------------------------------------------------------------------ #
    def isChecked(self) -> bool:
        return self._checked

    def setChecked(self, checked: bool, animate: bool = True) -> None:
        checked = bool(checked)
        if checked == self._checked and animate:
            return
        self._checked = checked
        self._animate_to(1.0 if checked else 0.0, animate)
        self.toggled.emit(self._checked)

    def toggle(self) -> None:
        self.setChecked(not self._checked)

    def _animate_to(self, value: float, animate: bool = True) -> None:
        # one animation drives ``progress``: restarting it (instead of
        # stacking a second animation) keeps fast clicks glitch-free
        self._anim.stop()
        if not animate:
            self.progress = value
            return
        self._anim.setStartValue(self._progress)
        self._anim.setEndValue(value)
        self._anim.start()

    # ------------------------------------------------------------------ #
    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.toggle()
            event.accept()
            return
        super().mousePressEvent(event)

    def keyPressEvent(self, event) -> None:
        if event.key() in (Qt.Key.Key_Space, Qt.Key.Key_Enter, Qt.Key.Key_Return):
            self.toggle()
            return
        super().keyPressEvent(event)

    # ------------------------------------------------------------------ #
    def paintEvent(self, event) -> None:  # noqa: ARG002
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        # pixel-aligned 1px border track: no glow, no shadow, no blur
        track = QRectF(self.PAD + 0.5, self.PAD + 0.5,
                       self.TRACK_W - 2 * self.PAD - 1,
                       self.TRACK_H - 2 * self.PAD - 1)
        radius = track.height() / 2
        on = QColor(theme.accent())
        off = QColor("#2A3145")

        # track: colour blends between off and on
        blend = QColor(
            int(off.red() + (on.red() - off.red()) * self._progress),
            int(off.green() + (on.green() - off.green()) * self._progress),
            int(off.blue() + (on.blue() - off.blue()) * self._progress),
        )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(blend)
        painter.drawRoundedRect(track, radius, radius)

        # subtle 1px border just inside the track edge
        border = QColor(theme.accent_pressed()) if self._checked \
            else QColor("#333B52")
        border.setAlpha(170)
        painter.setPen(QPen(border, 1.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(track, radius, radius)

        # thumb: a crisp circle inset PAD from every edge, sliding between
        # both end positions (Qt drives the animation at ~60 FPS)
        handle = track.height() - 2 * self.PAD
        hx = track.left() + self.PAD + self._handle_offset() + handle / 2
        hy = track.center().y()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#F4F6FB" if self._checked else "#98A1B8"))
        painter.drawEllipse(QPointF(hx, hy), handle / 2, handle / 2)
        painter.end()

    def _handle_offset(self) -> float:
        """Distance the handle slides between off and on.

        The track is ``W-2PAD-1`` wide and the thumb ``H-4PAD-1`` tall,
        so an even inset on both ends gives exactly ``W - H`` of travel.
        """
        return float(self.TRACK_W - self.TRACK_H) * self._progress
