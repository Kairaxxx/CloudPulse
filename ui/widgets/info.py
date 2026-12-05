"""Subtle ``?`` buttons + glass info popovers (v1.4.0).

Every tweak and utility can carry an :class:`InfoButton`.  Clicking it opens
a frameless popover that explains - in plain everyday language - what the
setting does, why it helps and whether it is safe.
"""

from __future__ import annotations

from PyQt6.QtCore import QPoint, QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import (
    QSizePolicy,
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from ui import theme
from ui.widgets.cards import Chip
from utils import i18n

_SAFETY = {
    "safe": ("Safe for your PC", "ok"),
    "reversible": ("Reversible", "ok"),
    "admin": ("Needs administrator", "warn"),
    "network": ("Network change (reversible)", "warn"),
    "power": ("Power setting (reversible)", "warn"),
}


class InfoPopover(QFrame):
    """Glass card explaining one setting."""

    def __init__(self, anchor: QWidget, title: str, body: str,
                 safety: str = "safe") -> None:
        super().__init__(None, Qt.WindowType.Popup
                         | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setObjectName("infoPopover")
        self.setMaximumWidth(360)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        card = QFrame()
        card.setObjectName("card")
        card.setStyleSheet(
            f"QFrame#card {{ background: {theme.CARD_ALT}; "
            f"border: 1px solid {theme.rgba(theme.accent(), 130)}; "
            "border-radius: 12px; }}")
        outer.addWidget(card)

        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 13, 16, 14)
        lay.setSpacing(8)

        head = QHBoxLayout()
        head.setSpacing(8)
        title_lbl = QLabel(title)
        title_lbl.setWordWrap(True)
        title_lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        title_lbl.setStyleSheet(
            f"color: {theme.TEXT}; font-size: 10.5pt; font-weight: 800;")
        i18n.bind(title_lbl, title)
        head.addWidget(title_lbl, 1)
        label, tone = _SAFETY.get(safety, _SAFETY["safe"])
        chip = Chip(label, tone)
        i18n.bind(chip, label)
        head.addWidget(chip, 0, Qt.AlignmentFlag.AlignTop)
        lay.addLayout(head)

        body_lbl = QLabel(body)
        body_lbl.setWordWrap(True)
        body_lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        body_lbl.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 9pt;")
        i18n.bind(body_lbl, body)
        lay.addWidget(body_lbl)

        hint = QLabel("Click anywhere outside to close")
        hint.setStyleSheet(
            f"color: {theme.TEXT_FAINT}; font-size: 7.5pt;")
        i18n.bind(hint, "Click anywhere outside to close")
        lay.addWidget(hint)

        self.adjustSize()
        screen = QApplication.screenAt(anchor.mapToGlobal(QPoint(0, 0)))
        if screen is not None:
            geo = screen.availableGeometry()
            pos = anchor.mapToGlobal(QPoint(0, anchor.height() + 6))
            x = min(max(geo.left() + 6, pos.x() - 40),
                    geo.right() - self.width() - 6)
            y = pos.y()
            if y + self.height() > geo.bottom():
                y = anchor.mapToGlobal(QPoint(0, 0)).y() - self.height() - 6
            self.move(x, y)

    def keyPressEvent(self, event) -> None:  # noqa: N802
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            return
        super().keyPressEvent(event)


class InfoButton(QWidget):
    """Small painted ``?`` that opens an :class:`InfoPopover`."""

    def __init__(self, title: str, body: str, safety: str = "safe",
                 parent=None) -> None:
        super().__init__(parent)
        self._title = title
        self._body = body
        self._safety = safety
        self._hover = False
        self._popover: InfoPopover | None = None
        self.setFixedSize(16, 16)
        self.setCursor(Qt.CursorShape.WhatsThisCursor)
        self.setToolTip(i18n.tr("What does this do?"))
        i18n.bind(self, "What does this do?", "toolTip")

    def enterEvent(self, event) -> None:  # noqa: N802
        self._hover = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802
        self._hover = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self._toggle()
            event.accept()
            return
        super().mousePressEvent(event)

    def _toggle(self) -> None:
        if self._popover is not None and self._popover.isVisible():
            self._popover.close()
            return
        if self._popover is not None:
            # drop a stale (hidden) popover before opening a new one
            try:
                self._popover.close()
            except Exception:  # noqa: BLE001 - already deleted
                pass
            self._popover = None
        self._popover = InfoPopover(self, self._title, self._body,
                                    self._safety)
        self._popover.show()

    def paintEvent(self, event) -> None:  # noqa: ARG002
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = QRectF(1.5, 1.5, self.width() - 3, self.height() - 3)
        if self._hover or (self._popover is not None
                           and self._popover.isVisible()):
            painter.setBrush(QColor(theme.rgba(theme.accent(), 45)))
            painter.setPen(QPen(QColor(theme.rgba(theme.accent(), 150)), 1.0))
        else:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(theme.rgba(theme.TEXT_FAINT, 120)), 1.0))
        painter.drawEllipse(rect)
        # crisp "i" glyph: dot + rounded stem
        colour = QColor(theme.accent() if self._hover else theme.TEXT_DIM)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(colour)
        cx = rect.center().x()
        cy = rect.center().y()
        painter.drawEllipse(QPointF(cx, cy - 3.4), 1.05, 1.05)
        stem = QPen(colour, 2.0)
        stem.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(stem)
        painter.drawLine(QPointF(cx, cy - 0.9), QPointF(cx, cy + 3.6))
        painter.end()
