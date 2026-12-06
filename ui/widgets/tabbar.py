"""Slim top pill-tab bar — replaces the left sidebar.

v2.0: seven painted pills (Boost / Monitor / Network / Games / Health /
Toolbox / Updates) with an accent-gradient active state; lives inside the
frameless titlebar.  Labels are retranslatable at runtime.
"""

from __future__ import annotations

from PyQt6.QtCore import (
    QEasingCurve,
    QPointF,
    QPropertyAnimation,
    QRectF,
    QSize,
    Qt,
    pyqtProperty,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetrics,
    QLinearGradient,
    QPainter,
    QPen,
)
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QWidget

from ui import icons, theme


class TabButton(QWidget):
    """One pill entry (icon + label), painted for full control."""

    clicked = pyqtSignal(int)

    def __init__(self, index: int, label: str, icon_kind: str,
                 parent=None) -> None:
        super().__init__(parent)
        self.index = index
        self.label = label
        self.icon_kind = icon_kind
        self.active = False
        self._hover = False
        self._progress = 1.0 if self.active else 0.0
        self.setFixedHeight(30)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_label(self, label: str) -> None:
        self.label = label
        self.updateGeometry()
        self.update()

    # ------------------------------------------------------------------ #
    def set_active(self, active: bool, animate: bool = True) -> None:
        self.active = active
        target = 1.0 if active else 0.0
        if not animate:
            self._progress = target
            self.update()
            return
        anim = QPropertyAnimation(self, b"pill_progress", self)
        anim.setDuration(220)
        anim.setStartValue(self._progress)
        anim.setEndValue(target)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)

    @pyqtProperty(float)
    def pill_progress(self) -> float:
        return self._progress

    @pill_progress.setter
    def pill_progress(self, value: float) -> None:
        self._progress = value
        self.update()

    # ------------------------------------------------------------------ #
    def enterEvent(self, event) -> None:  # noqa: N802
        self._hover = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802
        self._hover = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        # Accept the press locally. If it propagated up, the TitleBar
        # would start a native system-drag that swallows the release and
        # the pill click would never fire.
        if event.button() == Qt.MouseButton.LeftButton:
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event) -> None:  # noqa: N802
        # Keep double-clicks on a pill from bubbling into the TitleBar's
        # double-click-to-maximise handler.
        if event.button() == Qt.MouseButton.LeftButton:
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.index)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    # ------------------------------------------------------------------ #
    def sizeHint(self) -> QSize:  # noqa: N802
        width = QFontMetrics(QFont("Segoe UI", 9)).horizontalAdvance(self.label)
        return QSize(width + 40, 30)

    def paintEvent(self, event) -> None:  # noqa: ARG002
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = QRectF(5, 1, self.width() - 10, self.height() - 2)

        fill_alpha = int(30 + 34 * self._progress)
        if fill_alpha > 4 or self._hover:
            painter.setPen(Qt.PenStyle.NoPen)
            if self.active:
                # v2.0: the active pill gets a soft accent gradient wash
                alpha = min(70, fill_alpha)
                grad = QLinearGradient(rect.topLeft(), rect.topRight())
                grad.setColorAt(0.0,
                                QColor(theme.rgba(theme.accent_hover(),
                                                  alpha)))
                grad.setColorAt(1.0,
                                QColor(theme.rgba(theme.accent(),
                                                  int(alpha * 0.6))))
                painter.setBrush(grad)
            elif self._hover:
                painter.setBrush(QColor(theme.CARD_ALT))
            painter.drawRoundedRect(rect, 13, 13)

        if self.active:
            painter.setPen(QPen(QColor(theme.rgba(theme.accent(), 140)), 1.0))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(rect, 13, 13)

        color = theme.accent() if self.active else (
            theme.TEXT if self._hover else theme.TEXT_DIM)
        icon_pm = icons.icon(self.icon_kind, 15, color)
        icon_size = icon_pm.deviceIndependentSize()
        painter.drawPixmap(QPointF(10, (self.height() - icon_size.height()) / 2),
                           icon_pm)

        font = QFont("Segoe UI", 9)
        font.setWeight(QFont.Weight.Bold if self.active
                       else QFont.Weight.Normal)
        painter.setFont(font)
        painter.setPen(QColor(color))
        text_rect = QRectF(30, 0, self.width() - 36, self.height())
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignVCenter, self.label)
        painter.end()


class TabBar(QFrame):
    """Horizontal pill navigation (Boost / Monitor / Network / Games /
    Health / Toolbox / Updates)."""

    navigate = pyqtSignal(int)

    def __init__(self, items: list[tuple[str, str]], parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("tabbar")
        self.setFixedHeight(40)
        self._buttons: list[TabButton] = []
        self._active = -1

        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 5, 4, 5)
        layout.setSpacing(2)

        for index, (label, kind) in enumerate(items):
            button = TabButton(index, label, kind)
            button.clicked.connect(self._on_click)
            layout.addWidget(button)
            self._buttons.append(button)
        layout.addStretch(1)

    # ------------------------------------------------------------------ #
    def _on_click(self, index: int) -> None:
        self.set_active(index)
        self.navigate.emit(index)

    def set_active(self, index: int, animate: bool = True) -> None:
        """Highlight one pill — or none at all with ``index < 0``.

        Settings is opened from the gear, not from a tab, so the caller
        passes ``-1`` while it is open: no pill stays highlighted.
        """
        for i, button in enumerate(self._buttons):
            button.set_active(i == index, animate=animate)
        self._active = index

    def clear_active(self, animate: bool = True) -> None:
        """Drop the highlight from every pill (Settings is open)."""
        self.set_active(-1, animate=animate)

    def set_labels(self, labels: list[str]) -> None:
        """Retranslate every pill in place (live language switch)."""
        for button, label in zip(self._buttons, labels):
            button.set_label(label)

    def refresh_theme(self) -> None:
        for button in self._buttons:
            button.update()
