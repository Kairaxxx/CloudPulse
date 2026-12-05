"""Settings tab (v1.5.0) — opened from the titlebar gear icon.

Sections:
- Language: six languages
- Appearance: seven themes, ten accent swatches, opacity (drag only),
  glow/border intensity
- Behavior & Config: default startup tab, tray, hotkey, start-with-Windows
- Configuration Backup & Safety: export/import/reset + confirm toggle
- Safety & Mode / About
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QSizePolicy,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from core import config, safety, startup
from ui import dialogs, theme
from ui.widgets.cards import SectionCard
from ui.widgets.flow import FlowLayout
from ui.widgets.info import InfoButton
from ui.widgets.toggle import AnimatedToggle
from utils import i18n

log = logging.getLogger(__name__)

# (key, label, color) — theme palettes (v1.5.0: seven)
_THEMES = [
    ("obsidian", "Obsidian Purple", "#8B5CF6"),
    ("monochrome", "Pure Monochrome", "#FFFFFF"),
    ("midnight", "Midnight Blue", "#3B82F6"),
    ("crimson", "Crimson Dark", "#E05268"),
    ("emerald", "Cyber Emerald", "#12DF8F"),
    ("paper", "Pure White & Black", "#000000"),
    ("amethyst", "Amethyst Night", "#A78BFA"),
    ("crimson_obsidian", "Crimson Obsidian", "#E0344E"),
]

_ACCENTS = [
    ("#8B5CF6", "Purple"), ("#3B82F6", "Blue"), ("#22D3EE", "Cyan"),
    ("#12DF8F", "Emerald"), ("#E05268", "Crimson"), ("#F59E0B", "Amber"),
    ("#FFFFFF", "White"), ("#10B981", "Neon Emerald"),
    ("#67E8F9", "Ice Cyan"), ("#F43F5E", "Crimson Sunset"),
]

_START_PAGES = [
    ("Boost", 0), ("Monitor", 1), ("Network", 2), ("Toolbox", 3), ("Updates", 4),
]


class _OpacitySlider(QSlider):
    """Horizontal slider that ignores the mouse wheel.

    Window opacity must only change by clicking or dragging the handle -
    scrolling the Settings page must never make the window translucent.
    """

    def wheelEvent(self, event) -> None:  # noqa: N802
        event.ignore()


class SettingsPage(QWidget):
    """Settings — opened from the gear icon."""

    def __init__(self, cfg: config.ConfigStore,
                 on_accent_changed=None, on_ping_changed=None,
                 on_theme_changed=None, on_opacity_changed=None,
                 on_refresh_changed=None, on_tray_changed=None,
                 on_hotkey_changed=None, on_unit_changed=None,
                 on_glow_changed=None, on_language_changed=None,
                 parent=None) -> None:
        super().__init__(parent)
        self.cfg = cfg
        self.on_accent_changed = on_accent_changed
        self.on_ping_changed = on_ping_changed
        self.on_theme_changed = on_theme_changed
        self.on_opacity_changed = on_opacity_changed
        self.on_refresh_changed = on_refresh_changed
        self.on_tray_changed = on_tray_changed
        self.on_hotkey_changed = on_hotkey_changed
        self.on_unit_changed = on_unit_changed
        self.on_glow_changed = on_glow_changed
        self.on_language_changed = on_language_changed
        self._theme_buttons: dict[str, QPushButton] = {}
        self._accent_buttons: dict[str, QPushButton] = {}
        self._page_buttons: dict[int, QPushButton] = {}
        self._language_buttons: dict[str, QPushButton] = {}

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        body = QWidget()
        scroll.setWidget(body)
        outer.addWidget(scroll)

        layout = QVBoxLayout(body)
        layout.setContentsMargins(4, 16, 12, 16)
        layout.setSpacing(10)

        # header
        header = QHBoxLayout()
        titles = QVBoxLayout()
        titles.setSpacing(2)
        h1 = QLabel("Settings")
        h1.setObjectName("h1")
        i18n.bind(h1, "Settings")
        sub = QLabel("Appearance, monitoring, behavior and config. "
                     "Everything is saved locally to config.local.json.")
        sub.setObjectName("dim")
        sub.setWordWrap(True)
        sub.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(sub, "Appearance, monitoring, behavior and config. Everything is saved locally to config.local.json.")
        titles.addWidget(h1)
        titles.addWidget(sub)
        header.addLayout(titles)
        header.addStretch(1)
        layout.addLayout(header)

        # ---- Language -------------------------------------------------- #
        lang_card = SectionCard("LANGUAGE")
        i18n.bind(lang_card.title_label, "LANGUAGE")
        lang_card.add_header_right(InfoButton(
            "Language",
            "Switches the whole interface between Russian, English, "
            "German, French, Spanish and Chinese instantly - no restart. "
            "Russian is the default.",
            "safe"))
        lang_host = QWidget()
        lang_row = FlowLayout(lang_host, 0, 8, 8)
        for code, label in i18n.LANGUAGES.items():
            button = QPushButton(f"  {label}  ")
            button.clicked.connect(
                lambda _=False, c=code: self._set_language(c))
            self._language_buttons[code] = button
            lang_row.addWidget(button)
        lang_card.body.addWidget(lang_host)
        layout.addWidget(lang_card)

        # ---- Appearance ------------------------------------------------- #
        appear = SectionCard("APPEARANCE")
        i18n.bind(appear.title_label, "APPEARANCE")
        appear.add_header_right(InfoButton(
            "Appearance",
            "Choose a palette, an accent colour, window opacity and whether "
            "cards glow. All of it is purely visual and changes instantly.",
            "safe"))
        appear.body.addWidget(self._label("Theme"))
        theme_host = QWidget()
        row = FlowLayout(theme_host, 0, 8, 8)
        for index, (key, label, swatch) in enumerate(_THEMES):
            btn = QPushButton(f"  {i18n.tr(label)}  ")
            btn.setToolTip(i18n.tr(label))
            btn.clicked.connect(lambda _=False, k=key: self._set_theme(k))
            self._theme_buttons[key] = btn
            row.addWidget(btn)
        appear.body.addWidget(theme_host)

        appear.body.addWidget(self._label("Accent color"))
        arow = QGridLayout()
        arow.setHorizontalSpacing(8)
        arow.setVerticalSpacing(8)
        for index, (color, name) in enumerate(_ACCENTS):
            btn = QPushButton()
            btn.setFixedSize(28, 28)
            btn.setToolTip(f"{i18n.tr(name)} ({color})")
            btn.setStyleSheet(self._swatch_style(color, color.lower() == theme.accent().lower()))
            btn.clicked.connect(lambda _=False, c=color: self._set_accent(c))
            self._accent_buttons[color.lower()] = btn
            # 2 rows x 5 columns
            arow.addWidget(btn, index // 5, index % 5,
                           Qt.AlignmentFlag.AlignLeft)
        appear.body.addLayout(arow)

        # opacity (mouse drag only - the wheel is ignored)
        appear.body.addWidget(self._label("Window opacity (85% – 100%)"))
        orow = QHBoxLayout()
        orow.setSpacing(10)
        self.opacity_slider = _OpacitySlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(85, 100)
        self.opacity_slider.setSingleStep(1)
        self.opacity_slider.setValue(int(cfg.get("ui.opacity_pct", 100)))
        self.opacity_slider.valueChanged.connect(self._opacity_changed)
        self.opacity_value = QLabel(f"{int(self.opacity_slider.value())}%")
        self.opacity_value.setObjectName("h3")
        self.opacity_value.setFixedWidth(46)
        orow.addWidget(self.opacity_slider, stretch=1)
        orow.addWidget(self.opacity_value)
        appear.body.addLayout(orow)

        # glow toggle
        grow = QHBoxLayout()
        grow.setSpacing(10)
        glow_lbl = QLabel("Card glow / border intensity")
        glow_lbl.setObjectName("h3")
        i18n.bind(glow_lbl, "Card glow / border intensity")
        self.glow_toggle = AnimatedToggle(checked=bool(cfg.get("theme.glow", True)))
        self.glow_toggle.toggled.connect(self._glow_changed)
        grow.addWidget(glow_lbl)
        grow.addStretch(1)
        grow.addWidget(self.glow_toggle)
        appear.body.addLayout(grow)
        layout.addWidget(appear)

        # ---- Behavior & Config ----------------------------------------- #
        beh = SectionCard("BEHAVIOR & CONFIG")
        i18n.bind(beh.title_label, "BEHAVIOR & CONFIG")
        beh.add_header_right(InfoButton(
            "Behavior",
            "Startup tab, tray icon, the Alt+G hotkey and autostart. "
            "Start with Windows writes a single HKCU Run entry, so it is "
            "locked in --preview. Config export/import is local file I/O.",
            "reversible"))
        beh.body.addWidget(self._label("Default startup tab"))
        trow = QHBoxLayout()
        trow.setSpacing(8)
        for label, idx in _START_PAGES:
            btn = QPushButton(i18n.tr(label))
            btn.clicked.connect(lambda _=False, i=idx: self._set_start_page(i))
            self._page_buttons[idx] = btn
            trow.addWidget(btn)
        trow.addStretch(1)
        beh.body.addLayout(trow)

        # tray / hotkey / autostart toggles
        self.tray_toggle = AnimatedToggle(checked=bool(cfg.get("ui.tray_enabled", True)))
        self.hotkey_toggle = AnimatedToggle(checked=bool(cfg.get("ui.hotkey_enabled", True)))
        self.autostart_toggle = AnimatedToggle(checked=startup.autostart_enabled())
        if safety.is_preview():
            self.autostart_toggle.setEnabled(False)
            self.autostart_toggle.setToolTip("Locked in --preview (would write to HKCU\\Run)")
        self.tray_toggle.toggled.connect(self._tray_changed)
        self.hotkey_toggle.toggled.connect(self._hotkey_changed)
        self.autostart_toggle.toggled.connect(self._autostart_changed)
        beh.body.addLayout(self._toggle_row("System tray icon", "Show CloudPulse in the notification area when running.", self.tray_toggle))
        beh.body.addLayout(self._toggle_row("Global hotkey (Alt+G)", "Show/hide the window from anywhere.", self.hotkey_toggle))
        beh.body.addLayout(self._toggle_row("Launch with Windows", "Adds a single HKCU Run entry (gated in --preview).", self.autostart_toggle))
        layout.addWidget(beh)

        # ---- Configuration Backup & Safety ----------------------------- #
        backup = SectionCard("CONFIGURATION BACKUP & SAFETY")
        i18n.bind(backup.title_label, "CONFIGURATION BACKUP & SAFETY")
        backup.add_header_right(InfoButton(
            "Configuration backup",
            "Keeps your settings safe: export config.local.json to a file, "
            "import it on any PC, or reset everything to defaults. The "
            "confirmation switch decides whether system tweaks ask you "
            "first before they run.",
            "reversible"))
        self.confirm_toggle = AnimatedToggle(
            checked=bool(cfg.get("ui.confirm_before_apply", True)))
        self.confirm_toggle.toggled.connect(self._confirm_changed)
        backup.body.addLayout(self._toggle_row(
            "Confirm before applying system tweaks",
            "Ask for confirmation before Apply Profile, DNS changes, "
            "cleanup and other system tweaks.",
            self.confirm_toggle))

        brow = QHBoxLayout()
        brow.setSpacing(8)
        self.btn_export = QPushButton(i18n.tr("Export config…"))
        self.btn_export.clicked.connect(self._export_config)
        self.btn_import = QPushButton(i18n.tr("Import config…"))
        self.btn_import.clicked.connect(self._import_config)
        self.btn_reset = QPushButton(i18n.tr("Reset to defaults"))
        self.btn_reset.setObjectName("ghost")
        self.btn_reset.clicked.connect(self._reset_local)
        brow.addWidget(self.btn_export)
        brow.addWidget(self.btn_import)
        brow.addStretch(1)
        brow.addWidget(self.btn_reset)
        backup.body.addLayout(brow)
        self.backup_note = QLabel(
            "Your settings live in config.local.json - export a copy "
            "before big changes.")
        self.backup_note.setObjectName("faint")
        self.backup_note.setWordWrap(True)
        self.backup_note.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.backup_note, "Your settings live in config.local.json - export a copy before big changes.")
        backup.body.addWidget(self.backup_note)
        layout.addWidget(backup)

        # ---- Safety & mode --------------------------------------------- #
        safety_card = SectionCard("SAFETY & MODE")
        i18n.bind(safety_card.title_label, "SAFETY & MODE")
        safety_card.add_header_right(InfoButton(
            "Safety model",
            "In preview mode every system mutation is blocked by a central "
            "guard. Telemetry, network probes and scans are read-only and "
            "stay live. Restore Defaults reverts everything recorded.",
            "safe"))
        mode = "READ-ONLY PREVIEW" if safety.is_preview() else "LIVE"
        mode_tone = "color: #E2A93B;" if safety.is_preview() else f"color: {theme.OK};"
        self.mode_label = QLabel(f"Mode: {mode}")
        self.mode_label.setStyleSheet(f"{mode_tone} font-size: 10pt; font-weight: 700;")
        self.mode_label.setWordWrap(True)
        self.mode_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        safety_card.body.addWidget(self.mode_label)
        note = QLabel(
            "Preview mode hard-locks every system mutation (profiles/tweaks, DNS/flush, power plan, "
            "End Task, priority, cleanup, startup, power timer, start-with-Windows). "
            "Telemetry, radar, and DNS benchmark are read-only and stay live."
        )
        note.setObjectName("faint")
        note.setWordWrap(True)
        note.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        safety_card.body.addWidget(note)
        layout.addWidget(safety_card)

        # ---- About ----------------------------------------------------- #
        about = SectionCard("ABOUT")
        i18n.bind(about.title_label, "ABOUT")
        version = str(cfg.get("app.version", "1.5.2"))
        self.about_label = QLabel(
            f"CloudPulse v{version}\n"
            f"Config: {cfg.path}\n"
            f"Local overrides: {cfg.local_path}\n"
            f"Apply/restore state: {cfg.state_path}")
        self.about_label.setObjectName("faint")
        self.about_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse)
        self.about_label.setWordWrap(True)
        self.about_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        about.body.addWidget(self.about_label)
        layout.addWidget(about)
        layout.addStretch(1)

        self._sync_theme_buttons()
        self._sync_accent_buttons()
        self._sync_start_page_buttons()
        self._sync_language_buttons()

    # ------------------------------------------------------------------ #
    def _set_language(self, code: str) -> None:
        if self.on_language_changed is not None:
            self.on_language_changed(code)
        else:
            i18n.set_language(code)
            self.cfg.update_local({"ui": {"language": code}})
        self._sync_language_buttons()

    def sync_language(self) -> None:
        self._sync_language_buttons()

    def _sync_language_buttons(self) -> None:
        current = i18n.language()
        for code, button in self._language_buttons.items():
            button.setObjectName("primary" if code == current else "ghost")
            button.style().unpolish(button)
            button.style().polish(button)


    # ------------------------------------------------------------------ #
    def _label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("dim")
        lbl.setStyleSheet(f"color: {theme.TEXT_DIM}; font-size: 9pt; margin-top: 4px;")
        i18n.bind(lbl, text)
        return lbl

    def _toggle_row(self, title: str, detail: str, toggle: AnimatedToggle) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(10)
        col = QVBoxLayout()
        col.setSpacing(1)
        t = QLabel(title)
        t.setObjectName("h3")
        i18n.bind(t, title)
        d = QLabel(detail)
        d.setObjectName("faint")
        d.setWordWrap(True)
        d.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(d, detail)
        col.addWidget(t)
        col.addWidget(d)
        row.addLayout(col, stretch=1)
        row.addWidget(toggle, alignment=Qt.AlignmentFlag.AlignTop)
        return row

    def _swatch_style(self, color: str, active: bool) -> str:
        border = theme.accent() if active else theme.BORDER
        width = 2 if active else 1
        return (f"background: {color}; border: {width}px solid {border}; "
                f"border-radius: 14px; min-width: 28px; min-height: 28px;")

    # ---- theme ------------------------------------------------------- #
    def _set_theme(self, name: str) -> None:
        if self.on_theme_changed is not None:
            self.on_theme_changed(name)
        else:
            theme.set_theme(name)
            self.cfg.update_local({"theme": {"selected": name}})
        self._sync_theme_buttons()
        self._sync_accent_buttons()

    def _sync_theme_buttons(self) -> None:
        current = theme.current()
        for key, btn in self._theme_buttons.items():
            active = key == current
            btn.setObjectName("primary" if active else "ghost")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    # ---- accent ------------------------------------------------------ #
    def _set_accent(self, color: str) -> None:
        if self.on_accent_changed is not None:
            self.on_accent_changed(color)
        else:
            theme.set_accent(color)
            self.cfg.update_local({"theme": {"accent": color}})
        self._sync_accent_buttons()

    def _sync_accent_buttons(self) -> None:
        cur = theme.accent().lower()
        for color, btn in self._accent_buttons.items():
            btn.setStyleSheet(self._swatch_style(color, color == cur))

    # ---- opacity ----------------------------------------------------- #
    def _opacity_changed(self, value: int) -> None:
        self.opacity_value.setText(f"{int(value)}%")
        if self.on_opacity_changed is not None:
            self.on_opacity_changed(int(value))

    # ---- glow -------------------------------------------------------- #
    def _glow_changed(self, checked: bool) -> None:
        if self.on_glow_changed is not None:
            self.on_glow_changed(bool(checked))
        else:
            theme.set_glow(bool(checked))
            self.cfg.update_local({"theme": {"glow": bool(checked)}})

    # ---- confirmation ------------------------------------------------ #
    def _confirm_changed(self, checked: bool) -> None:
        self.cfg.update_local(
            {"ui": {"confirm_before_apply": bool(checked)}})

    # ---- startup tab ------------------------------------------------- #
    def _set_start_page(self, idx: int) -> None:
        self.cfg.update_local({"ui": {"start_page": int(idx)}})
        self._sync_start_page_buttons(idx)

    def _sync_start_page_buttons(self, current: int | None = None) -> None:
        if current is None:
            current = int(self.cfg.get("ui.start_page", 0))
        for idx, btn in self._page_buttons.items():
            active = idx == current
            btn.setObjectName("primary" if active else "ghost")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    # ---- tray / hotkey / autostart ----------------------------------- #
    def _tray_changed(self, checked: bool) -> None:
        if self.on_tray_changed is not None:
            self.on_tray_changed(bool(checked))

    def _hotkey_changed(self, checked: bool) -> None:
        if self.on_hotkey_changed is not None:
            self.on_hotkey_changed(bool(checked))

    def _autostart_changed(self, checked: bool) -> None:
        if safety.is_preview():
            dialogs.preview_info(self, "Start with Windows")
            self.autostart_toggle.setChecked(startup.autostart_enabled(), animate=False)
            return
        worker = dialogs.JobWorker(lambda: startup.set_autostart(bool(checked)), self)
        worker.done.connect(lambda r: self._autostart_done(r, checked))
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def _autostart_done(self, result: object, checked: bool) -> None:
        if isinstance(result, dict) and "error" in result:
            dialogs.show_error(self, str(result["error"]))
            self.autostart_toggle.setChecked(startup.autostart_enabled(), animate=False)
            return
        self.autostart_toggle.setChecked(startup.autostart_enabled(), animate=False)

    # ---- config import/export/reset ---------------------------------- #
    def _export_config(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Export config.local.json", str(self.cfg.local_path), "JSON (*.json)")
        if not path:
            return
        try:
            data = json.loads(self.cfg.local_path.read_text(encoding="utf-8")) if self.cfg.local_path.exists() else {}
            Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            QMessageBox.information(self, "Exported", f"Config exported to:\n{path}")
        except Exception as exc:  # noqa: BLE001
            dialogs.show_error(self, str(exc), "Export failed")

    def _import_config(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Import config.local.json", str(self.cfg.app_dir), "JSON (*.json)")
        if not path:
            return
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Config file must contain a JSON object.")
            self.cfg.replace_local(data)
            QMessageBox.information(self, "Imported", "Config imported. Restart CloudPulse to apply all changes cleanly.")
        except Exception as exc:  # noqa: BLE001
            dialogs.show_error(self, str(exc), "Import failed")

    def _reset_local(self) -> None:
        if QMessageBox.question(self, "Reset settings", "Reset config.local.json to defaults?") != QMessageBox.StandardButton.Yes:
            return
        self.cfg.reset_local()
        QMessageBox.information(self, "Reset", "Local config reset. Restart CloudPulse to fully apply defaults.")

    # ---- misc -------------------------------------------------------- #
    def refresh_theme(self) -> None:
        self._sync_theme_buttons()
        self._sync_accent_buttons()
        self._sync_language_buttons()
        mode = "READ-ONLY PREVIEW" if safety.is_preview() else "LIVE"
        mode_tone = "color: #E2A93B;" if safety.is_preview() else f"color: {theme.OK};"
        self.mode_label.setStyleSheet(f"{mode_tone} font-size: 10pt; font-weight: 700;")
        self.update()
