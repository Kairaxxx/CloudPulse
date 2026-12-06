"""Frameless main window: titlebar + pill tabs + page stack (v2.0).

v2.0 layout: seven pill tabs (Boost / Monitor / Network / Games / Drivers /
Toolbox / Updates) in the titlebar at a comfortable 980x660. Settings
opened from the gear icon (its own page, no pill stays lit).

Owns cross-cutting settings: language, window opacity, tray icon,
global Alt+G hotkey, close-to-tray and interface density.
"""

from __future__ import annotations

import logging

from PyQt6.QtCore import QEvent, QRectF, Qt, QTimer
from PyQt6.QtWidgets import (
    QFrame,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from core import config, profiles, safety
from core.telemetry import TelemetryWorker
from ui import theme
from ui.animations import fade_slide_in
from ui.pages.dashboard import BoostPage
from ui.pages.drivers_page import DriversPage
from ui.pages.games_page import GamesPage
from ui.pages.radar_page import RadarPage
from ui.pages.settings_page import SettingsPage
from ui.pages.telemetry_page import MonitorPage
from ui.pages.toolbox_page import ToolboxPage
from ui.pages.updates_page import UpdatesPage
from ui.widgets.titlebar import TitleBar
from utils import i18n

log = logging.getLogger(__name__)

_MARGIN = 8  # transparent frameless margin around the rounded root
_EDGE = 6    # resize grab zone width

NORMAL_SIZE = (980, 660)

WM_HOTKEY = 0x0312
HOTKEY_ID = 0x4350  # 'CP'

# Main pill tabs (Settings is opened via the gear icon, not a tab).
# The stack order below must match this list.
TABS = [
    ("Boost", "dashboard"),
    ("Monitor", "telemetry"),
    ("Network", "globe"),
    ("Games", "gamepad"),
    ("Drivers", "drivers"),
    ("Toolbox", "wrench"),
    ("Updates", "sparkle"),
]
SETTINGS_INDEX = 7


class ResizeCorner(QWidget):
    """Bottom-right resize grip (also paints the rounded corner)."""

    def __init__(self, window: "MainWindow", parent: QWidget) -> None:
        super().__init__(parent)
        self._window = window
        self.setFixedSize(_MARGIN * 2, _MARGIN * 2)
        self.setCursor(Qt.CursorShape.SizeFDiagCursor)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            handle = self._window.windowHandle()
            if handle is not None:
                handle.startSystemResize(
                    Qt.Edges.BottomEdge | Qt.Edges.RightEdge)
            event.accept()
            return
        super().mousePressEvent(event)


class MainWindow(QWidget):
    """Application shell."""

    def __init__(self, cfg: config.ConfigStore, preview: bool,
                 version: str) -> None:
        super().__init__(None)
        self.cfg = cfg
        self.preview = preview
        self.version = version

        self.setWindowTitle("CloudPulse")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        from ui.icons import app_icon

        self.setWindowIcon(app_icon())
        self.setMinimumSize(820, 560)
        self.resize(*NORMAL_SIZE)

        # -------------------------------------------------------------- #
        # root rounded frame
        # -------------------------------------------------------------- #
        root = QFrame(self)
        root.setObjectName("root")
        root.setGeometry(_MARGIN, _MARGIN,
                         self.width() - 2 * _MARGIN,
                         self.height() - 2 * _MARGIN)
        self._root = root

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(root)

        column = QVBoxLayout(root)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(0)

        # -------------------------------------------------------------- #
        # titlebar with integrated pill tabs + gear
        # -------------------------------------------------------------- #
        self.titlebar = TitleBar("CloudPulse", version, preview,
                                 tabs=[(i18n.tr(label), kind)
                                       for label, kind in TABS],
                                 parent=root)
        self.titlebar.navigate.connect(self.switch_page)
        self.titlebar.settings_clicked.connect(self.open_settings)
        column.addWidget(self.titlebar)

        # -------------------------------------------------------------- #
        # page stack (full width — no sidebar)
        # -------------------------------------------------------------- #
        pages_host = QWidget(root)
        column.addWidget(pages_host, stretch=1)
        pages_layout = QVBoxLayout(pages_host)
        self._pages_layout = pages_layout
        self._apply_page_margins()
        pages_layout.setSpacing(0)

        self.stack = QStackedWidget(pages_host)
        pages_layout.addWidget(self.stack, stretch=1)

        self.dashboard = BoostPage(cfg, self.stack)
        self.telemetry_page = MonitorPage(cfg, self.stack)
        self.radar_page = RadarPage(cfg, self.stack)
        self.games_page = GamesPage(cfg, self.stack)
        self.drivers_page = DriversPage(cfg, self.stack)
        self.toolbox_page = ToolboxPage(cfg, self.stack)
        self.updates_page = UpdatesPage(cfg, self.stack)
        self.settings_page = SettingsPage(
            cfg,
            on_accent_changed=self._on_accent_changed,
            on_ping_changed=self._on_ping_changed,
            on_theme_changed=self._on_theme_changed,
            on_opacity_changed=self._on_opacity_changed,
            on_refresh_changed=self._on_refresh_changed,
            on_tray_changed=self._on_tray_changed,
            on_hotkey_changed=self._on_hotkey_changed,
            on_unit_changed=self._on_unit_changed,
            on_glow_changed=self._on_glow_changed,
            on_language_changed=self._on_language_changed,
            on_close_to_tray_changed=self._on_close_to_tray_changed,
            on_density_changed=self._on_density_changed,
            parent=self.stack)
        for page in (self.dashboard, self.telemetry_page,
                     self.radar_page, self.games_page, self.drivers_page,
                     self.toolbox_page, self.updates_page,
                     self.settings_page):
            self.stack.addWidget(page)

        # -------------------------------------------------------------- #
        # Settings extras: opacity, tray icon, global hotkey
        # -------------------------------------------------------------- #
        self._tray = None
        self._hotkey_registered = False
        self._force_close = False
        self._apply_initial_settings()

        # -------------------------------------------------------------- #
        # resize grips (edge + corner)
        # -------------------------------------------------------------- #
        self._grips: list[QWidget] = []
        for edge_name, rect in (
            ("top", QRectF(_MARGIN, 0, self.width() - 2 * _MARGIN, _MARGIN)),
            ("bottom", QRectF(_MARGIN, self.height() - _MARGIN,
                              self.width() - 2 * _MARGIN, _MARGIN)),
            ("left", QRectF(0, _MARGIN, _MARGIN, self.height() - 2 * _MARGIN)),
            ("right", QRectF(self.width() - _MARGIN, _MARGIN,
                             _MARGIN, self.height() - 2 * _MARGIN)),
        ):
            grip = _EdgeGrip(self, edge_name, rect, self)
            self._grips.append(grip)
        self._corner = ResizeCorner(self, self)
        self._corner.move(self.width() - 2 * _MARGIN,
                          self.height() - 2 * _MARGIN)

        # -------------------------------------------------------------- #
        # workers
        # -------------------------------------------------------------- #
        self.telemetry_worker: TelemetryWorker | None = None
        self._start_telemetry()

        # RAM hygiene: collect garbage + trim our working set shortly
        # after startup, on tab switches and after heavy scans (debounced
        # so a page switch itself stays instant).
        self._trim_timer = QTimer(self)
        self._trim_timer.setSingleShot(True)
        self._trim_timer.setInterval(400)
        self._trim_timer.timeout.connect(self._trim_memory)
        if hasattr(self.toolbox_page, "scans_finished"):
            self.toolbox_page.scans_finished.connect(self._trim_timer.start)
        QTimer.singleShot(1500, self._trim_memory)

        # -------------------------------------------------------------- #
        # initial page
        # -------------------------------------------------------------- #
        start = int(cfg.get("ui.start_page", 0) or 0)
        start = max(0, min(len(TABS) - 1, start))
        self.titlebar.set_active(start, animate=False)
        self.stack.setCurrentIndex(start)
        # top of every page after the first layout settles
        QTimer.singleShot(0, self._reset_page_scroll)
        if preview:
            self.dashboard._set_status(
                "warn", "Read-only preview - tweaks locked",
                "Start CloudPulse without --preview to enable Apply Profile.")

    # ------------------------------------------------------------------ #
    # workers
    # ------------------------------------------------------------------ #
    def _start_telemetry(self) -> None:
        if self.telemetry_worker is not None:
            return
        self.telemetry_worker = TelemetryWorker(self.cfg, self)
        self.telemetry_worker.sample_ready.connect(self._on_sample)
        self.telemetry_worker.start()
        self._update_telemetry_context()

    def _telemetry_context(self) -> str:
        """How much polling is worth doing for the current UI state."""
        if not self.isVisible() or self.isMinimized():
            # hidden window / tray: suspend every timer and probe
            return "paused"
        index = self.stack.currentIndex()
        if index == 1:
            return "monitor"
        if index == 2:
            return "network"
        return "idle"

    def _update_telemetry_context(self) -> None:
        worker = self.telemetry_worker
        if worker is not None:
            worker.set_context(self._telemetry_context())

    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self._update_telemetry_context()

    def hideEvent(self, event) -> None:  # noqa: N802
        super().hideEvent(event)
        self._update_telemetry_context()

    def _on_sample(self, sample: dict) -> None:
        """Deliver a sample only to the page that is actually visible.

        Hidden pages keep their last values; skipping them avoids process
        inspector work and spline repaints nobody can see.
        """
        try:
            page = self.stack.currentWidget()
            handler = getattr(page, "on_sample", None)
            if callable(handler):
                handler(sample)
        except Exception:  # noqa: BLE001 - never let UI kill the feed
            log.exception("sample render failed")

    def _trim_memory(self) -> None:
        """Collect garbage and hand unused pages back to Windows."""
        try:
            from utils.memtrim import trim_process_memory

            trim_process_memory()
        except Exception:  # noqa: BLE001 - never abort on a trim hiccup
            log.debug("memory trim failed", exc_info=True)

    # ------------------------------------------------------------------ #
    # navigation
    # ------------------------------------------------------------------ #
    def switch_page(self, index: int) -> None:
        index = max(0, min(SETTINGS_INDEX, index))
        if index == self.stack.currentIndex():
            return
        is_settings = index == SETTINGS_INDEX
        self.titlebar.set_settings_active(is_settings)
        if is_settings:
            # Settings is opened from the gear - no tab pill is active.
            self.titlebar.clear_active()
        else:
            self.titlebar.set_active(index)
        self.stack.setCurrentIndex(index)
        self._update_telemetry_context()
        self._reset_page_scroll(index)
        # a child widget may still grab focus during the first layout
        # pass, which would auto-scroll the page - reset once more after
        QTimer.singleShot(0, lambda i=index: self._reset_page_scroll(i))
        QTimer.singleShot(120, lambda i=index: self._reset_page_scroll(i))
        fade_slide_in(self.stack.currentWidget(), duration=220, dx=14)
        trim = getattr(self, "_trim_timer", None)
        if trim is not None:
            trim.start()

    def _reset_page_scroll(self, index: int | None = None) -> None:
        """Always show a page from the very top (never mid-scroll)."""
        try:
            if index is None:
                index = self.stack.currentIndex()
            page = self.stack.widget(index)
            if page is None:
                return
            from PyQt6.QtWidgets import QScrollArea

            scroll = getattr(page, "_scroll", None)
            if scroll is None:
                scroll = page.findChild(QScrollArea)
            if scroll is not None:
                scroll.verticalScrollBar().setValue(0)
        except Exception:  # noqa: BLE001 - a scroll reset must never abort
            log.debug("scroll reset failed", exc_info=True)

    def open_settings(self) -> None:
        """Toggle/open the Settings page from the gear icon."""
        if self.stack.currentIndex() == SETTINGS_INDEX:
            # return to Boost
            self.switch_page(0)
            self.titlebar.set_active(0)
            return
        self.switch_page(SETTINGS_INDEX)

    # ------------------------------------------------------------------ #
    # live settings
    # ------------------------------------------------------------------ #
    def _on_language_changed(self, code: str) -> None:
        """Switch the UI language live (Russian default / English / German)."""
        if not i18n.set_language(code):
            return
        try:
            self.cfg.update_local({"ui": {"language": code}})
        except Exception:  # noqa: BLE001
            log.debug("could not persist language", exc_info=True)
        if self.titlebar.tabbar is not None:
            self.titlebar.tabbar.set_labels(
                [i18n.tr(label) for label, _kind in TABS])
        self.settings_page.sync_language()
        log.info("language changed to %s", code)

    def _on_accent_changed(self, colour: str) -> None:
        theme.set_accent(colour)
        try:
            self.cfg.update_local({"theme": {"accent": colour}})
        except Exception:  # noqa: BLE001
            log.debug("could not persist accent", exc_info=True)
        from PyQt6.QtWidgets import QApplication

        QApplication.instance().setStyleSheet(theme.build_stylesheet())
        self._refresh_theme_tree()
        log.info("accent changed to %s", colour)

    def _on_theme_changed(self, name: str) -> None:
        """Palette switch — rebuild QSS and repaint every custom widget."""
        theme.set_theme(name)
        try:
            self.cfg.update_local({"theme": {"selected": name}})
        except Exception:  # noqa: BLE001
            log.debug("could not persist theme", exc_info=True)
        from PyQt6.QtWidgets import QApplication

        QApplication.instance().setStyleSheet(theme.build_stylesheet())
        self._refresh_theme_tree()
        log.info("theme changed to %s", name)

    def _refresh_theme_tree(self) -> None:
        from PyQt6.QtWidgets import QApplication

        app = QApplication.instance()
        if app is None:
            return
        for widget in self.findChildren(QWidget):
            refresh = getattr(widget, "refresh_theme", None)
            if callable(refresh):
                try:
                    refresh()
                except Exception:  # noqa: BLE001
                    log.debug("refresh_theme failed on %s", widget)
            widget.update()

    def _on_ping_changed(self, target: str) -> None:
        if self.telemetry_worker is not None:
            self.telemetry_worker.ping_target = target
        page = self.telemetry_page
        # v1.4.0: no header pill - the target lives in the PING subtitle
        page._ping_target = target
        page.gauge_ping.set_sub(f"→ {target}")
        page.graph_lat.reset()
        page._hist["ping"].clear()
        page._hist["jitter"].clear()
        log.info("ping target changed to %s", target)

    def _on_unit_changed(self, unit: str) -> None:
        page = self.telemetry_page
        setter = getattr(page, "set_net_unit", None)
        if callable(setter):
            setter(unit)
        log.info("net unit changed to %s", unit)

    def _on_glow_changed(self, enabled: bool) -> None:
        theme.set_glow(bool(enabled))
        try:
            self.cfg.update_local({"theme": {"glow": bool(enabled)}})
        except Exception:  # noqa: BLE001
            log.debug("could not persist glow", exc_info=True)
        from PyQt6.QtWidgets import QApplication

        QApplication.instance().setStyleSheet(theme.build_stylesheet())
        self._refresh_theme_tree()
        log.info("card glow = %s", enabled)

    # ------------------------------------------------------------------ #
    # v2.0 window preferences: closing behaviour + interface density
    # ------------------------------------------------------------------ #
    def _on_close_to_tray_changed(self, enabled: bool) -> None:
        """X hides the window to the tray instead of quitting (v2.0)."""
        try:
            self.cfg.update_local({"ui": {"close_to_tray": bool(enabled)}})
        except Exception:  # noqa: BLE001
            log.debug("could not persist close-to-tray", exc_info=True)
        log.info("close to tray = %s", enabled)

    def _on_density_changed(self, value: str) -> None:
        """Comfortable / compact control padding + page margins (v2.0)."""
        if not theme.set_density(value):
            return
        try:
            self.cfg.update_local({"ui": {"density": str(value)}})
        except Exception:  # noqa: BLE001
            log.debug("could not persist density", exc_info=True)
        from PyQt6.QtWidgets import QApplication

        QApplication.instance().setStyleSheet(theme.build_stylesheet())
        self._apply_page_margins()
        self._refresh_theme_tree()
        log.info("interface density = %s", value)

    def _apply_page_margins(self) -> None:
        layout = getattr(self, "_pages_layout", None)
        if layout is None:
            return
        left, top, right, bottom = theme.page_margins()
        layout.setContentsMargins(left, top, right, bottom)

    # ------------------------------------------------------------------ #
    # Settings extras: opacity / refresh / tray / hotkey
    # ------------------------------------------------------------------ #
    def _apply_initial_settings(self) -> None:
        """Apply opacity + tray + hotkey + glow persisted in config."""
        try:
            theme.set_glow(bool(self.cfg.get("theme.glow", True)))
            saved_accent = str(self.cfg.get("theme.accent", "") or "")
            if saved_accent.startswith("#") and len(saved_accent) == 7:
                theme.set_accent(saved_accent)
            theme.set_density(str(self.cfg.get("ui.density", "comfortable")))
            from PyQt6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is not None:
                app.setStyleSheet(theme.build_stylesheet())
                self._refresh_theme_tree()
        except Exception:  # noqa: BLE001
            log.debug("initial theme extras failed", exc_info=True)
        self._apply_page_margins()
        try:
            self._on_opacity_changed(
                int(self.cfg.get("ui.opacity_pct", 100)))
        except Exception:  # noqa: BLE001
            log.debug("initial opacity failed", exc_info=True)
        if bool(self.cfg.get("ui.tray_enabled", True)):
            QTimer.singleShot(0, lambda: self._on_tray_changed(True))
        if bool(self.cfg.get("ui.hotkey_enabled", True)):
            QTimer.singleShot(0, lambda: self._on_hotkey_changed(True))

    def _on_opacity_changed(self, pct: int) -> None:
        """Window opacity slider from Settings (85–100 %)."""
        pct = max(85, min(100, int(pct)))
        opacity = pct / 100.0
        changed = abs(self.windowOpacity() - opacity) > 1e-6
        self.setWindowOpacity(opacity)
        if changed:
            try:
                self.cfg.update_local({"ui": {"opacity_pct": pct}})
            except Exception:  # noqa: BLE001
                log.warning("could not persist opacity", exc_info=True)
        log.info("window opacity = %d%%", pct)

    def _on_refresh_changed(self, interval_ms: int) -> None:
        """Telemetry refresh selector (250 / 500 / 1000 ms) — restart the
        worker so the new cadence takes effect immediately."""
        interval_ms = max(250, int(interval_ms))
        try:
            self.cfg.update_local({"telemetry": {"interval_ms": interval_ms}})
        except Exception:  # noqa: BLE001
            log.warning("could not persist refresh rate", exc_info=True)
        if self.telemetry_worker is not None:
            self.telemetry_worker.stop()
            self.telemetry_worker.wait(3000)
            self.telemetry_worker.deleteLater()
            self.telemetry_worker = None
        self._start_telemetry()
        log.info("telemetry refresh = %d ms", interval_ms)
    def _on_tray_changed(self, enabled: bool) -> None:
        """Show/hide the system tray icon."""
        try:
            self.cfg.update_local({"ui": {"tray_enabled": bool(enabled)}})
        except Exception:  # noqa: BLE001
            log.warning("could not persist tray flag", exc_info=True)
        if not enabled:
            if self._tray is not None:
                self._tray.hide()
                self._tray.deleteLater()
                self._tray = None
            return
        if self._tray is not None:
            return
        from PyQt6.QtGui import QAction
        from PyQt6.QtWidgets import QMenu, QSystemTrayIcon

        from ui.icons import app_icon

        self._tray = QSystemTrayIcon(self)
        self._tray.setIcon(self.windowIcon()
                            if not self.windowIcon().isNull() else app_icon())
        self._tray.setToolTip("CloudPulse")
        menu = QMenu()
        show_action = QAction("Show CloudPulse", menu)
        show_action.triggered.connect(self._show_from_tray)
        hide_action = QAction("Hide", menu)
        hide_action.triggered.connect(self.hide)
        quit_action = QAction("Quit", menu)
        quit_action.triggered.connect(self._quit_from_tray)
        menu.addAction(show_action)
        menu.addAction(hide_action)
        menu.addSeparator()
        menu.addAction(quit_action)
        self._tray.setContextMenu(menu)
        self._tray.activated.connect(self._on_tray_activated)
        self._tray.show()
        log.info("tray icon shown")

    def _on_tray_activated(self, reason) -> None:
        from PyQt6.QtWidgets import QSystemTrayIcon

        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if self.isVisible():
                self.hide()
            else:
                self._show_from_tray()

    def _show_from_tray(self) -> None:
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _quit_from_tray(self) -> None:
        """Tray menu → Quit always exits, even with close-to-tray on."""
        self._force_close = True
        self.close()

    def _on_hotkey_changed(self, enabled: bool) -> None:
        """Register/unregister the global ``Alt+G`` hotkey."""
        try:
            self.cfg.update_local({"ui": {"hotkey_enabled": bool(enabled)}})
        except Exception:  # noqa: BLE001
            log.warning("could not persist hotkey flag", exc_info=True)
        if not enabled:
            self._teardown_hotkey()
            return
        if self._hotkey_registered:
            return
        try:
            import ctypes

            hwnd = int(self.winId())
            # MOD_ALT = 0x0001, MOD_NOREPEAT = 0x4000
            ok = ctypes.windll.user32.RegisterHotKey(
                hwnd, HOTKEY_ID, 0x0001 | 0x4000, ord("G"))
            if ok:
                self._hotkey_registered = True
                log.info("global hotkey Alt+G registered")
            else:
                log.warning("RegisterHotKey(Alt+G) failed — already in use?")
        except Exception:  # noqa: BLE001
            log.warning("hotkey registration failed", exc_info=True)

    def _teardown_hotkey(self) -> None:
        if not self._hotkey_registered:
            return
        try:
            import ctypes

            ctypes.windll.user32.UnregisterHotKey(int(self.winId()), HOTKEY_ID)
        except Exception:  # noqa: BLE001
            log.debug("UnregisterHotKey failed", exc_info=True)
        self._hotkey_registered = False

    def nativeEvent(self, event_type, message) -> tuple[bool, int]:  # noqa: N802
        """Handle WM_HOTKEY (global Alt+G → toggle window visibility)."""
        try:
            if event_type in (b"windows_generic_MSG",
                              "windows_generic_MSG"):
                import ctypes

                class _MSG(ctypes.Structure):
                    _fields_ = [
                        ("hwnd", ctypes.c_void_p), ("message", ctypes.c_uint),
                        ("wParam", ctypes.c_size_t),
                        ("lParam", ctypes.c_size_t),
                        ("time", ctypes.c_uint),
                        ("pt_x", ctypes.c_long), ("pt_y", ctypes.c_long),
                    ]

                msg = _MSG.from_address(int(message))
                if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID:
                    QTimer.singleShot(0, self._toggle_from_hotkey)
                    return True, 0
        except Exception:  # noqa: BLE001
            log.debug("nativeEvent hotkey parse failed", exc_info=True)
        # NOTE: do NOT call super().nativeEvent() here. On PyQt6 6.12 the
        # Python -> C++ upcall for this particular virtual faults natively
        # (access violation 0xC000041D inside QtCore) the first time a real
        # window message arrives during show(). Returning "not handled"
        # lets Qt run its default processing, which is exactly what the
        # base implementation would do.
        return False, 0

    def _toggle_from_hotkey(self) -> None:
        if self.isVisible() and not self.isMinimized():
            self.hide()
        else:
            self._show_from_tray()

    # ------------------------------------------------------------------ #
    # frameless chrome
    # ------------------------------------------------------------------ #
    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        size = event.size()
        self._root.setGeometry(_MARGIN, _MARGIN,
                               size.width() - 2 * _MARGIN,
                               size.height() - 2 * _MARGIN)
        self._corner.move(size.width() - 2 * _MARGIN,
                          size.height() - 2 * _MARGIN)
        if len(self._grips) == 4:
            w, h = size.width(), size.height()
            self._grips[0].setGeometry(_MARGIN, 0, w - 2 * _MARGIN, _MARGIN)
            self._grips[1].setGeometry(_MARGIN, h - _MARGIN,
                                       w - 2 * _MARGIN, _MARGIN)
            self._grips[2].setGeometry(0, _MARGIN, _MARGIN, h - 2 * _MARGIN)
            self._grips[3].setGeometry(w - _MARGIN, _MARGIN,
                                       _MARGIN, h - 2 * _MARGIN)

    def changeEvent(self, event) -> None:  # noqa: N802
        super().changeEvent(event)
        if event.type() == QEvent.Type.WindowStateChange:
            self.titlebar.set_maximized(self.isMaximized())
            self._update_telemetry_context()
            QTimer.singleShot(0, self._relayout_after_max)

    def _relayout_after_max(self) -> None:
        """Maximized windows drop the rounded margin for edge-to-edge look."""
        if self.isMaximized():
            self._root.setGeometry(0, 0, self.width(), self.height())
            if len(self._grips) == 4:
                for grip in self._grips:
                    grip.hide()
            self._corner.hide()
        else:
            self._root.setGeometry(_MARGIN, _MARGIN,
                                   self.width() - 2 * _MARGIN,
                                   self.height() - 2 * _MARGIN)
            for grip in self._grips:
                grip.show()
            self._corner.show()

    # ------------------------------------------------------------------ #
    # shutdown
    # ------------------------------------------------------------------ #
    def closeEvent(self, event) -> None:  # noqa: N802
        # v2.0: "minimize to tray on X" - keep running quietly unless the
        # tray menu explicitly quits (or the tray icon is off entirely).
        close_to_tray = bool(self.cfg.get("ui.close_to_tray", False))
        if (close_to_tray and not self._force_close
                and self._tray is not None and self.isVisible()):
            event.ignore()
            self.hide()
            log.info("close requested - minimized to tray instead")
            return
        log.info("window closing")
        for i in range(self.stack.count()):
            page = self.stack.widget(i)
            shutdown = getattr(page, "shutdown", None)
            if callable(shutdown):
                try:
                    shutdown()
                except Exception:  # noqa: BLE001
                    log.debug("page shutdown failed", exc_info=True)
        self._teardown_hotkey()
        if self._tray is not None:
            try:
                self._tray.hide()
                self._tray.deleteLater()
            except Exception:  # noqa: BLE001
                log.debug("tray teardown failed", exc_info=True)
            self._tray = None
        if self.telemetry_worker is not None:
            self.telemetry_worker.stop()
            self.telemetry_worker.wait(3000)
            self.telemetry_worker.deleteLater()
            self.telemetry_worker = None
        super().closeEvent(event)

    # ------------------------------------------------------------------ #
    def paintEvent(self, event) -> None:  # noqa: N802
        # transparent outside the rounded root
        super().paintEvent(event)


class _EdgeGrip(QWidget):
    """Thin invisible strip along one window edge for resizing."""

    def __init__(self, window: MainWindow, edge: str, rect: QRectF,
                 parent: QWidget) -> None:
        super().__init__(parent)
        self._window = window
        self._edge = edge
        self.setGeometry(rect.toAlignedRect())
        cursors = {
            "top": Qt.CursorShape.SizeVerCursor,
            "bottom": Qt.CursorShape.SizeVerCursor,
            "left": Qt.CursorShape.SizeHorCursor,
            "right": Qt.CursorShape.SizeHorCursor,
        }
        self.setCursor(cursors[edge])

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            handle = self._window.windowHandle()
            if handle is not None:
                mapping = {
                    "top": Qt.Edges.TopEdge,
                    "bottom": Qt.Edges.BottomEdge,
                    "left": Qt.Edges.LeftEdge,
                    "right": Qt.Edges.RightEdge,
                }
                handle.startSystemResize(mapping[self._edge])
            event.accept()
            return
        super().mousePressEvent(event)
