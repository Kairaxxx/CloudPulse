"""Settings tab (v2.0) — opened from the titlebar gear icon.

Sections:
- Language: six languages
- Appearance: eight themes, a tight 2x4 accent grid, opacity (drag only),
  glow/border intensity
- Behavior & Config: default startup tab, tray, hotkey, start-with-Windows,
  confirm-before-apply
- Window & Closing: close-to-tray preference + comfortable/compact density
- Safety & Mode / About
"""

from __future__ import annotations

import logging

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QSizePolicy,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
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

# (key, label, color) — theme palettes (v2.0: eight)
_THEMES = [
    ("obsidian", "Obsidian Purple", "#8B5CF6"),
    ("monochrome", "Pure Monochrome", "#FFFFFF"),
    ("midnight", "Midnight Blue", "#3B82F6"),
    ("crimson", "Crimson Dark", "#E05268"),
    ("emerald", "Forest Slate", "#12DF8F"),
    ("amethyst", "Amethyst Night", "#A78BFA"),
    ("solar", "Solar Black & Gold", "#F5C518"),
    ("amber_graphite", "Amber Graphite", "#FF9F1C"),
    ("paper", "Pure White & Black", "#000000"),
    ("crimson_obsidian", "Crimson Obsidian", "#E0344E"),
]

# tight 2x4 grid: purple / pink / red / orange / gold / cyan / emerald / white
_ACCENTS = [
    ("#8B5CF6", "Purple"), ("#EC4899", "Vibrant Pink"),
    ("#E11D48", "Crimson Red"), ("#F97316", "Tangerine Orange"),
    ("#FBBF24", "Solar Gold"), ("#22D3EE", "Cyan"),
    ("#12DF8F", "Emerald"), ("#FFFFFF", "White"),
]

_ACCENT_COLS = 4

_START_PAGES = [
    ("Boost", 0), ("Monitor", 1), ("Network", 2), ("Games", 3),
    ("Health", 4), ("Toolbox", 5), ("Updates", 6),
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
                 on_close_to_tray_changed=None, on_density_changed=None,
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
        self.on_close_to_tray_changed = on_close_to_tray_changed
        self.on_density_changed = on_density_changed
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
            btn.clicked.connect(lambda _=False, k=key: self._set_theme(k))
            self._theme_buttons[key] = btn
            row.addWidget(btn)
        appear.body.addWidget(theme_host)

        appear.body.addWidget(self._label("Accent color"))
        accent_host = QWidget()
        arow = QGridLayout(accent_host)
        arow.setContentsMargins(0, 0, 0, 0)
        # tight, centred 2x4 grid - no column stretch, so no huge gaps
        arow.setHorizontalSpacing(12)
        arow.setVerticalSpacing(12)
        for index, (color, name) in enumerate(_ACCENTS):
            btn = QPushButton()
            btn.setFixedSize(28, 28)
            btn.setStyleSheet(self._swatch_style(color, color.lower() == theme.accent().lower()))
            btn.clicked.connect(lambda _=False, c=color: self._set_accent(c))
            self._accent_buttons[color.lower()] = btn
            arow.addWidget(btn, index // _ACCENT_COLS, index % _ACCENT_COLS,
                           Qt.AlignmentFlag.AlignCenter)
        appear.body.addWidget(accent_host, alignment=Qt.AlignmentFlag.AlignHCenter)
        self.accent_label = QLabel("")
        self.accent_label.setObjectName("faint")
        self.accent_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        appear.body.addWidget(self.accent_label)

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
            "Startup tab, tray icon, the Alt+G hotkey, autostart and the "
            "confirmation prompt before system tweaks. Start with Windows "
            "writes a single HKCU Run entry, so it is locked in --preview.",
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
        self.tray_toggle.toggled.connect(self._tray_changed)
        self.hotkey_toggle.toggled.connect(self._hotkey_changed)
        self.autostart_toggle.toggled.connect(self._autostart_changed)
        beh.body.addLayout(self._toggle_row("System tray icon", "Show CloudPulse in the notification area when running.", self.tray_toggle))
        beh.body.addLayout(self._toggle_row("Global hotkey (Alt+G)", "Show/hide the window from anywhere.", self.hotkey_toggle))
        beh.body.addLayout(self._toggle_row("Launch with Windows", "Adds a single HKCU Run entry (gated in --preview).", self.autostart_toggle))
        self.confirm_toggle = AnimatedToggle(
            checked=bool(cfg.get("ui.confirm_before_apply", True)))
        self.confirm_toggle.toggled.connect(self._confirm_changed)
        beh.body.addLayout(self._toggle_row(
            "Confirm before applying system tweaks",
            "Ask for confirmation before Apply Profile, DNS changes, "
            "cleanup and other system tweaks.",
            self.confirm_toggle))
        layout.addWidget(beh)

        # ---- Window & closing (v2.0) ---------------------------------- #
        win = SectionCard("WINDOW & CLOSING")
        i18n.bind(win.title_label, "WINDOW & CLOSING")
        win.add_header_right(InfoButton(
            "Window and closing",
            "Decides what the X button does - keep CloudPulse running in "
            "the system tray, or close it completely - and how tight the "
            "interface feels. Both apply instantly and are saved to "
            "config.local.json.",
            "safe"))
        self.close_to_tray_toggle = AnimatedToggle(
            checked=bool(cfg.get("ui.close_to_tray", False)))
        self.close_to_tray_toggle.toggled.connect(self._close_to_tray_changed)
        win.body.addLayout(self._toggle_row(
            "Close button (X) minimizes to tray",
            "CloudPulse keeps running quietly in the notification area; "
            "use the tray menu to quit for real.",
            self.close_to_tray_toggle))

        win.body.addWidget(self._label("Interface density"))
        drow = QHBoxLayout()
        drow.setSpacing(8)
        self.density_buttons: dict[str, QPushButton] = {}
        for value, label in (("comfortable", "Comfortable"),
                             ("compact", "Compact")):
            btn = QPushButton(i18n.tr(label))
            btn.clicked.connect(lambda _=False, v=value: self._set_density(v))
            self.density_buttons[value] = btn
            drow.addWidget(btn)
        drow.addStretch(1)
        win.body.addLayout(drow)
        self.density_note = QLabel(
            "Comfortable keeps generous card padding; Compact tightens "
            "buttons, inputs and page margins so more fits on screen.")
        self.density_note.setObjectName("faint")
        self.density_note.setWordWrap(True)
        self.density_note.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.density_note,
                  "Comfortable keeps generous card padding; Compact tightens "
                  "buttons, inputs and page margins so more fits on screen.")
        win.body.addWidget(self.density_note)
        layout.addWidget(win)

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
        note = QLabel()
        note.setObjectName("faint")
        note.setWordWrap(True)
        i18n.bind(
            note,
            "Preview mode hard-locks every system mutation (profiles/"
            "tweaks, DNS/flush, power plan, End Task, priority, cleanup, "
            "startup, power timer, start-with-Windows). Telemetry, radar, "
            "and DNS benchmark are read-only and stay live.")
        note.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        safety_card.body.addWidget(note)
        layout.addWidget(safety_card)

        # ---- About ----------------------------------------------------- #
        about = SectionCard("ABOUT")
        i18n.bind(about.title_label, "ABOUT")
        version = str(cfg.get("app.version", "2.0.2"))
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
        self._sync_density_buttons()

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
        names = {color.lower(): name for color, name in _ACCENTS}
        for color, btn in self._accent_buttons.items():
            btn.setStyleSheet(self._swatch_style(color, color == cur))
        if hasattr(self, "accent_label"):
            selected = names.get(cur, cur)
            self.accent_label.setText(
                i18n.tr("Selected") + ": " + i18n.tr(selected)
                + f"  ·  {cur.upper()}")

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
        self._autostart_worker = worker
        worker.start()

    def _autostart_done(self, result: object, checked: bool) -> None:
        if isinstance(result, dict) and "error" in result:
            dialogs.show_error(self, str(result["error"]))
            self.autostart_toggle.setChecked(startup.autostart_enabled(), animate=False)
            return
        self.autostart_toggle.setChecked(startup.autostart_enabled(), animate=False)

    def shutdown(self) -> None:
        """Wait for the autostart job before the window is torn down."""
        worker = getattr(self, "_autostart_worker", None)
        if worker is not None:
            try:
                worker.wait(3000)
            except Exception:  # noqa: BLE001 - already deleted
                pass
            self._autostart_worker = None

    # ---- window & closing (v2.0) ------------------------------------- #
    def _close_to_tray_changed(self, checked: bool) -> None:
        if self.on_close_to_tray_changed is not None:
            self.on_close_to_tray_changed(bool(checked))
        else:
            self.cfg.update_local({"ui": {"close_to_tray": bool(checked)}})

    def _set_density(self, value: str) -> None:
        if self.on_density_changed is not None:
            self.on_density_changed(value)
        else:
            theme.set_density(value)
            self.cfg.update_local({"ui": {"density": value}})
        self._sync_density_buttons()

    def _sync_density_buttons(self) -> None:
        current = theme.density()
        for value, btn in self.density_buttons.items():
            btn.setObjectName("primary" if value == current else "ghost")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    # ---- misc -------------------------------------------------------- #
    def refresh_theme(self) -> None:
        self._sync_theme_buttons()
        self._sync_accent_buttons()
        self._sync_language_buttons()
        self._sync_density_buttons()
        mode = "READ-ONLY PREVIEW" if safety.is_preview() else "LIVE"
        mode_tone = "color: #E2A93B;" if safety.is_preview() else f"color: {theme.OK};"
        self.mode_label.setStyleSheet(f"{mode_tone} font-size: 10pt; font-weight: 700;")
        self.update()

