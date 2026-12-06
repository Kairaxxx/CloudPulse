"""Soft frosted card widgets: stat cards, bars, dots, culprit rows."""

from __future__ import annotations

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ui import theme


def tone_color(tone: str | None) -> str:
    if tone == "ok":
        return theme.OK
    if tone == "warn":
        return theme.WARN
    if tone == "bad":
        return theme.BAD
    return theme.accent()


# --------------------------------------------------------------------------- #
class ValueBar(QWidget):
    """Rounded progress bar that animates smoothly between values."""

    def __init__(self, height: int = 6, parent=None) -> None:
        super().__init__(parent)
        self.setFixedHeight(height)
        self.setSizePolicy(QSizePolicy.Policy.Expanding,
                           QSizePolicy.Policy.Fixed)
        self._value = 0.0
        self._target = 0.0
        self._color = theme.accent()
        self._anim: QPropertyAnimation | None = None

    @property
    def value(self) -> float:
        return self._value

    @value.setter
    def value(self, v: float) -> None:
        self._value = max(0.0, min(100.0, float(v)))
        self.update()

    def set_color(self, color: str) -> None:
        self._color = color
        self.update()

    def animate_to(self, pct: float, duration: int = 320) -> None:
        self._target = max(0.0, min(100.0, float(pct)))
        # one animation drives the bar: restart instead of stacking
        # overlapping animations on every telemetry tick
        if self._anim is not None:
            try:
                self._anim.stop()
            except RuntimeError:  # noqa: BLE001 - already deleted
                pass
        anim = QPropertyAnimation(self, b"bar_value", self)
        anim.setDuration(duration)
        anim.setStartValue(self._value)
        anim.setEndValue(self._target)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        self._anim = anim

    # pyqtProperty so QPropertyAnimation can drive the fill -------------- #
    from PyQt6.QtCore import pyqtProperty as _pyqtProperty

    @_pyqtProperty(float)
    def bar_value(self) -> float:
        return self._value

    @bar_value.setter
    def bar_value(self, v: float) -> None:
        self.value = v

    def paintEvent(self, event) -> None:  # noqa: ARG002
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = QRectF(0, 0, self.width(), self.height())
        radius = self.height() / 2

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(theme.lighten(theme.CARD, 0.12)))
        painter.drawRoundedRect(rect, radius, radius)

        fill_w = rect.width() * (self._value / 100.0)
        if fill_w > 1:
            color = QColor(self._color)
            painter.setBrush(color)
            painter.drawRoundedRect(QRectF(rect.left(), rect.top(),
                                           fill_w, rect.height()),
                                    radius, radius)
        painter.end()


# --------------------------------------------------------------------------- #
class Chip(QLabel):
    """Small rounded pill."""

    def __init__(self, text: str, tone: str | None = None,
                 parent=None) -> None:
        super().__init__(text, parent)
        self.setObjectName("pill")
        self._tone = tone
        self.set_tone(tone)

    def set_tone(self, tone: str | None) -> None:
        self._tone = tone
        color = tone_color(tone)
        if tone in (None, "accent"):
            bg = theme.rgba(theme.accent(), 30)
            border = theme.rgba(theme.accent(), 90)
        else:
            bg = theme.rgba(color, 26)
            border = theme.rgba(color, 80)
        self.setStyleSheet(
            f"background: {bg}; color: {color}; border: 1px solid {border}; "
            "border-radius: 9px; padding: 2px 9px; font-size: 8pt; "
            "font-weight: 700;"
        )

    def refresh_theme(self) -> None:
        self.set_tone(self._tone)


class StatusDot(QWidget):
    """Tiny soft status indicator."""

    def __init__(self, tone: str | None = "accent", size: int = 9,
                 parent=None) -> None:
        super().__init__(parent)
        self._tone = tone
        self.setFixedSize(size, size)

    def set_tone(self, tone: str | None) -> None:
        self._tone = tone
        self.update()

    def paintEvent(self, event) -> None:  # noqa: ARG002
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        color = QColor(tone_color(self._tone))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(color)
        painter.drawEllipse(0, 0, self.width(), self.height())
        painter.end()


# --------------------------------------------------------------------------- #
class SectionCard(QFrame):
    """A titled frosted card exposing a content layout."""

    def __init__(self, title: str = "", parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        self._layout = QVBoxLayout(self)
        self._apply_density()

        self.title_label: QLabel | None = None
        if title:
            header = QHBoxLayout()
            label = QLabel(title)
            label.setObjectName("h3")
            # long titles must be allowed to shrink (Mini Mode / scaling)
            label.setWordWrap(True)
            self.title_label = label
            header.addWidget(label, stretch=1)
            header.addStretch(0)
            self._layout.addLayout(header)

    def _apply_density(self) -> None:
        """Comfortable (default) vs compact card padding — v2.0."""
        if theme.is_compact():
            self._layout.setContentsMargins(14, 11, 14, 12)
            self._layout.setSpacing(7)
        else:
            self._layout.setContentsMargins(18, 15, 18, 16)
            self._layout.setSpacing(10)

    def refresh_theme(self) -> None:
        self._apply_density()
        self.update()

    @property
    def body(self) -> QVBoxLayout:
        return self._layout

    def add_header_right(self, widget: QWidget) -> None:
        """Insert a widget at the right end of the (first) header row."""
        item = self._layout.itemAt(0)
        if item is not None and item.layout() is not None:
            # top-aligned so every ``?`` sits on the same baseline across
            # all cards, no matter how tall the wrapped title is
            item.layout().addWidget(widget, 0, Qt.AlignmentFlag.AlignTop)
            item.layout().addStretch(1)


# --------------------------------------------------------------------------- #
class StatCard(QFrame):
    """Dashboard/telemetry metric card: title, big value, sub, bar."""

    def __init__(self, title: str, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("card")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 15, 18, 15)
        layout.setSpacing(6)

        head = QHBoxLayout()
        self.title_label = QLabel(title)
        self.title_label.setObjectName("dim")
        self.title_label.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 9pt; font-weight: 600; "
            "letter-spacing: 1px;"
        )
        head.addWidget(self.title_label)
        head.addStretch(1)
        self.badge = Chip("", None)
        self.badge.hide()
        head.addWidget(self.badge)
        layout.addLayout(head)

        value_row = QHBoxLayout()
        value_row.setSpacing(6)
        self.value_label = QLabel("—")
        self.value_label.setObjectName("value")
        value_row.addWidget(self.value_label)
        self.unit_label = QLabel("")
        self.unit_label.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 10pt; font-weight: 600; "
            "margin-top: 8px;"
        )
        value_row.addWidget(self.unit_label)
        value_row.addStretch(1)
        layout.addLayout(value_row)

        self.sub_label = QLabel("")
        self.sub_label.setObjectName("faint")
        self.sub_label.setStyleSheet(
            f"color: {theme.TEXT_FAINT}; font-size: 9pt;"
        )
        self.sub_label.setWordWrap(True)
        layout.addWidget(self.sub_label)

        self.bar = ValueBar(6)
        layout.addWidget(self.bar)
        layout.addStretch(1)

    # ------------------------------------------------------------------ #
    def set_value_text(self, text: str) -> None:
        self.value_label.setText(text)

    def animate_value(self, value: float, decimals: int = 0,
                      suffix: str = "") -> None:
        from ui.animations import animate_number
        animate_number(self.value_label, value, suffix=suffix,
                       decimals=decimals)

    def set_unit(self, text: str) -> None:
        self.unit_label.setText(text)

    def set_sub(self, text: str) -> None:
        self.sub_label.setText(text)
        self.sub_label.setVisible(bool(text))

    def set_bar(self, pct: float | None, tone: str | None = None) -> None:
        if pct is None:
            self.bar.set_color(theme.accent())
            self.bar.animate_to(0)
            return
        self.bar.set_color(tone_color(tone))
        self.bar.animate_to(pct)

    def set_badge(self, text: str, tone: str | None = None) -> None:
        if not text:
            self.badge.hide()
            return
        self.badge.setText(text)
        self.badge.set_tone(tone)
        self.badge.show()

    def refresh_theme(self) -> None:
        self.title_label.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 9pt; font-weight: 600; "
            "letter-spacing: 1px;"
        )
        self.unit_label.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 10pt; font-weight: 600; "
            "margin-top: 8px;"
        )
        self.sub_label.setStyleSheet(
            f"color: {theme.TEXT_FAINT}; font-size: 9pt;"
        )
        self.update()


# --------------------------------------------------------------------------- #
class CulpritRow(QWidget):
    """One line of the lag-culprit list: name, value, mini bar."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 2)
        layout.setSpacing(10)

        self.dot = StatusDot("accent", 7)
        layout.addWidget(self.dot)

        self.name_label = QLabel("—")
        self.name_label.setStyleSheet(f"color: {theme.TEXT}; font-size: 9.5pt;")
        self.name_label.setMinimumWidth(120)
        layout.addWidget(self.name_label, stretch=1)

        self.value_label = QLabel("")
        self.value_label.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 9pt; font-weight: 600;"
        )
        self.value_label.setMinimumWidth(78)
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignRight
                                      | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self.value_label)

        self.bar = ValueBar(5)
        self.bar.setFixedWidth(96)
        layout.addWidget(self.bar)

    def set_row(self, name: str, value_text: str, pct: float,
                tone: str | None = "accent") -> None:
        self.name_label.setText(name)
        self.value_label.setText(value_text)
        self.bar.set_color(tone_color(tone))
        self.bar.animate_to(pct)

    def set_empty(self) -> None:
        self.name_label.setText("—")
        self.value_label.setText("")
        self.bar.animate_to(0)

    def refresh_theme(self) -> None:
        self.name_label.setStyleSheet(f"color: {theme.TEXT}; font-size: 9.5pt;")
        self.value_label.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 9pt; font-weight: 600;"
        )
        self.update()


def elide_text(text: str, font: QFont, width: int) -> str:
    """Simple mid-elision for narrow labels."""
    from PyQt6.QtGui import QFontMetrics

    metrics = QFontMetrics(font)
    if metrics.horizontalAdvance(text) <= width:
        return text
    while text and metrics.horizontalAdvance(text + "…") > width:
        text = text[:-1]
    return text + "…"
