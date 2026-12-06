"""Frameless window chrome: titlebar with integrated pill tabs (v2.0).

Layout:  logo · [preview] · **pill tabs** · stretch · gear · minimise /
maximise / close.  v2.0 navigation: seven pills (Boost / Monitor /
Network / Games / Drivers / Toolbox / Updates) plus Settings behind the
gear icon.  Mini Mode was removed in v1.3.0; the window keeps a
comfortable 980x660 default size.
"""

from __future__ import annotations

from PyQt6.QtCore import QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QWidget

from ui import icons, theme
from ui.widgets.tabbar import TabBar, TabButton
from utils import i18n


class TitleBarButton(QWidget):
    """Flat window control (minimise / maximise / close) with hover fill."""

    clicked = pyqtSignal()

    def __init__(self, kind: str, parent=None) -> None:
        super().__init__(parent)
        self.kind = kind  # "min" | "max" | "restore" | "close"
        self._hover = False
        self.setFixedSize(46, 36)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def enterEvent(self, event) -> None:
        self._hover = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._hover = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event) -> None:
        # Accept locally so the press never bubbles into the TitleBar's
        # startSystemMove() drag, which would swallow the release.
        if event.button() == Qt.MouseButton.LeftButton:
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def paintEvent(self, event) -> None:  # noqa: ARG002
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = QRectF(3, 3, self.width() - 6, self.height() - 6)

        if self._hover:
            if self.kind == "close":
                painter.setBrush(QColor(theme.BAD))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawRoundedRect(rect, 7, 7)
                glyph = QColor(theme.BG)
            else:
                painter.setBrush(QColor(theme.CARD_ALT))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawRoundedRect(rect, 7, 7)
                glyph = QColor(theme.TEXT)
        else:
            glyph = QColor(theme.TEXT_DIM)

        pen = QPen(glyph, 1.35)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        cx, cy = self.width() / 2, self.height() / 2

        if self.kind == "min":
            painter.drawLine(int(cx - 6), int(cy), int(cx + 6), int(cy))
        elif self.kind == "max":
            painter.drawRoundedRect(QRectF(cx - 6.5, cy - 5.5, 13, 11), 1.5, 1.5)
        elif self.kind == "restore":
            painter.drawRoundedRect(QRectF(cx - 4.5, cy - 6.5, 11, 11), 1.5, 1.5)
            painter.drawRoundedRect(QRectF(cx - 1.5, cy - 3.5, 11, 11), 1.5, 1.5)
        elif self.kind == "close":
            painter.drawLine(int(cx - 5), int(cy - 5), int(cx + 5), int(cy + 5))
            painter.drawLine(int(cx + 5), int(cy - 5), int(cx - 5), int(cy + 5))
        painter.end()


class GearButton(QWidget):
    """Small gear icon button that opens Settings."""

    clicked = pyqtSignal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._hover = False
        self._active = False
        self.setFixedSize(28, 28)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_active(self, active: bool) -> None:
        self._active = active
        self.update()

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
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def paintEvent(self, event) -> None:  # noqa: ARG002
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        rect = QRectF(2, 2, self.width() - 4, self.height() - 4)
        if self._active or self._hover:
            painter.setBrush(QColor(theme.rgba(theme.accent(),
                                               44 if self._active else 24)))
            painter.setPen(QPen(QColor(theme.rgba(theme.accent(), 120)
                                       if self._active else theme.BORDER), 1.0))
            painter.drawRoundedRect(rect, 7, 7)
        colour = theme.accent() if (self._active or self._hover) else theme.TEXT_DIM
        # draw a simple gear glyph
        painter.setPen(Qt.PenStyle.NoPen)
        cx, cy = self.width() / 2, self.height() / 2
        painter.setBrush(QColor(colour))
        # outer teeth ring
        import math
        teeth = 6
        outer = 8.0
        inner = 5.8
        hole = 2.6
        from PyQt6.QtGui import QPainterPath
        path = QPainterPath()
        for i in range(teeth * 2):
            ang = (i * math.pi) / teeth - math.pi / 2
            r = outer if i % 2 == 0 else inner
            x = cx + r * math.cos(ang)
            y = cy + r * math.sin(ang)
            if i == 0:
                path.moveTo(x, y)
            else:
                path.lineTo(x, y)
        path.closeSubpath()
        # inner hole
        hole_path = QPainterPath()
        hole_path.addEllipse(QRectF(cx - hole, cy - hole, hole * 2, hole * 2))
        path = path.subtracted(hole_path)
        painter.drawPath(path)
        painter.end()


class TitleBar(QFrame):
    """Logo + name (+ preview pill) + pill tabs on the left/top, controls right."""

    navigate = pyqtSignal(int)
    settings_clicked = pyqtSignal()

    def __init__(self, app_name: str, version: str, preview: bool,
                 tabs: list[tuple[str, str]] | None = None,
                 parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("titlebar")
        self.setFixedHeight(46)
        self._press_pos = None
        self._preview = preview

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 4, 0)
        layout.setSpacing(0)

        logo = QLabel()
        logo.setPixmap(icons.app_pixmap(20))
        logo.setFixedWidth(28)
        self.logo_label = logo
        layout.addWidget(logo)

        self.name_label = QLabel(app_name)
        self.name_label.setObjectName("h3")
        self.name_label.setStyleSheet(
            f"color: {theme.TEXT}; font-size: 11pt; font-weight: 700;")
        layout.addWidget(self.name_label)

        self.ver_label = QLabel(f"v{version}")
        self.ver_label.setObjectName("faint")
        self.ver_label.setStyleSheet(
            f"color: {theme.TEXT_FAINT}; font-size: 8pt; margin-left: 6px;")
        layout.addWidget(self.ver_label)

        self.preview_pill: QLabel | None = None
        if preview:
            pill = QLabel()
            pill.setObjectName("pillWarn")
            pill.setStyleSheet(
                "background: rgba(226,169,59,26); color: #E2A93B; "
                "border: 1px solid rgba(226,169,59,70); border-radius: 9px; "
                "padding: 2px 8px; font-size: 8pt; font-weight: 700; "
                "margin-left: 8px;"
            )
            i18n.bind(pill, "PREVIEW")
            self.preview_pill = pill
            layout.addWidget(pill)

        # Name/version stay hidden to keep the 980px chrome unclipped;
        # the version lives in Settings ▸ About and Updates.
        self.name_label.hide()
        self.ver_label.hide()

        # -------------------------------------------------------------- #
        # pill tabs live inside the titlebar
        # -------------------------------------------------------------- #
        self.tabbar: TabBar | None = None
        if tabs:
            layout.addSpacing(8)
            self.tabbar = TabBar(tabs)
            self.tabbar.navigate.connect(self.navigate.emit)
            layout.addWidget(self.tabbar)

        layout.addStretch(1)

        self.gear_btn = GearButton()
        self.gear_btn.clicked.connect(self.settings_clicked.emit)
        layout.addWidget(self.gear_btn)
        layout.addSpacing(6)

        self.btn_min = TitleBarButton("min")
        self.btn_max = TitleBarButton("max")
        self.btn_close = TitleBarButton("close")
        self.btn_min.clicked.connect(self._on_min)
        self.btn_max.clicked.connect(self._on_max)
        self.btn_close.clicked.connect(self._on_close)

        layout.addWidget(self.btn_min)
        layout.addWidget(self.btn_max)
        layout.addWidget(self.btn_close)

    # ------------------------------------------------------------------ #
    def set_active(self, index: int, animate: bool = True) -> None:
        if self.tabbar is not None:
            self.tabbar.set_active(index, animate=animate)

    def clear_active(self, animate: bool = True) -> None:
        """No tab pill stays highlighted (Settings page is open)."""
        if self.tabbar is not None:
            self.tabbar.clear_active(animate=animate)

    def set_settings_active(self, active: bool) -> None:
        self.gear_btn.set_active(bool(active))

    def set_maximized(self, maximized: bool) -> None:
        self.btn_max.kind = "restore" if maximized else "max"
        self.btn_max.update()

    def refresh_theme(self) -> None:
        # logo + labels cache colours captured at build time
        self.name_label.setStyleSheet(
            f"color: {theme.TEXT}; font-size: 11pt; font-weight: 700;")
        self.ver_label.setStyleSheet(
            f"color: {theme.TEXT_FAINT}; font-size: 8pt; margin-left: 6px;")
        self.logo_label.setPixmap(icons.app_pixmap(20))
        if self.tabbar is not None:
            self.tabbar.refresh_theme()
        self.gear_btn.update()
        self.update()

    # ------------------------------------------------------------------ #
    def _window(self):
        return self.window()

    def _on_min(self) -> None:
        self._window().showMinimized()

    def _on_max(self) -> None:
        window = self._window()
        if window.isMaximized():
            window.showNormal()
        else:
            window.showMaximized()

    def _on_close(self) -> None:
        self._window().close()

    # ------------------------------------------------------------------ #
    def mousePressEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return super().mousePressEvent(event)
        # Belt and braces: never start a window drag from an interactive
        # child (pill tabs, Mini, window buttons). Those handle their own
        # press/release; a system drag here would swallow their click.
        child = self.childAt(event.position().toPoint())
        if isinstance(child, (TabBar, TabButton, TitleBarButton, GearButton)):
            event.ignore()
            return
        window = self._window()
        if window.isMaximized():
            # restore under the cursor before starting the drag
            pos = event.globalPosition().toPoint()
            window.showNormal()
            window.move(pos - self._press_local(event))
            self._press_pos = pos - window.pos()
        else:
            self._press_pos = event.globalPosition().toPoint() - window.pos()
        handle = window.windowHandle()
        if handle is not None:
            handle.startSystemMove()
        event.accept()

    @staticmethod
    def _press_local(event) -> "QRectF | object":  # pragma: no cover
        return event.position().toPoint()

    def mouseDoubleClickEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            child = self.childAt(event.position().toPoint())
            if isinstance(child, (TabBar, TabButton,
                                  TitleBarButton, GearButton)):
                event.ignore()
                return
            window = self._window()
            if window.isMaximized():
                window.showNormal()
            else:
                window.showMaximized()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)
