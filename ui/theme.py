"""CloudPulse v2.0 theme system: eight switchable palettes + stylesheet.

Palettes (all compact):

* ``obsidian``       — **Obsidian Purple** (default): near-black ``#0B0B10``
  with purple ``#8B5CF6`` accent.
* ``monochrome``     — **Pure Monochrome (Black & White)**: neutral grays,
  white accent.
* ``midnight``       — **Midnight Blue**: deep navy with blue ``#3B82F6``.
* ``crimson``        — **Crimson Dark**: warm near-black with crimson
  ``#E05268``.
* ``emerald``        — **Forest Slate**: black-green with deep emerald
  ``#12DF8F`` accent.
* ``amethyst``       — **Amethyst Night**: deep violet night with lavender
  accent.
* ``solar``          — **Solar Black & Gold**: near-black with rich gold
  ``#F5C518``.
* ``amber_graphite`` — **Amber Graphite**: graphite gray with warm amber
  ``#FF9F1C``.

Every colour used by custom-painted widgets must be read *at paint time*
from this module (``theme.CARD``, ``theme.accent()``, ...) so a live
:func:`set_theme` switch restyles the whole app together with the QSS.

v2.0 also exposes a **density** switch (``comfortable`` / ``compact``):
the stylesheet pads controls tighter in compact mode, and the shell pulls
its page margins in with it (``theme.page_margins()``).
"""

from __future__ import annotations

# --------------------------------------------------------------------------- #
# Palette definitions
# --------------------------------------------------------------------------- #
_THEMES: dict[str, dict] = {
    "obsidian": {
        "label": "Obsidian Purple",
        "bg": "#0B0B10",
        "bg_deep": "#07070B",
        "card": "#13131D",
        "card_alt": "#191826",
        "input_bg": "#0F0F17",
        "border": "#242236",
        "border_soft": "#1D1C2C",
        "text": "#EAE9F4",
        "text_dim": "#9B98B4",
        "text_faint": "#66637F",
        "accent": "#8B5CF6",
        "ok": "#5FD3A3",
        "warn": "#E2A93B",
        "bad": "#E4757C",
        "series": ["#8B5CF6", "#38BDF8", "#34D399", "#FBBF24"],
    },
    "monochrome": {
        "label": "Pure Monochrome (Black & White)",
        "bg": "#0A0A0A",
        "bg_deep": "#060606",
        "card": "#141414",
        "card_alt": "#1C1C1C",
        "input_bg": "#101010",
        "border": "#2A2A2A",
        "border_soft": "#232323",
        "text": "#F2F2F2",
        "text_dim": "#A0A0A0",
        "text_faint": "#6E6E6E",
        "accent": "#FFFFFF",
        "ok": "#BDBDBD",
        "warn": "#8C8C8C",
        "bad": "#E8E8E8",
        "series": ["#FFFFFF", "#C0C0C0", "#8F8F8F", "#5E5E5E"],
    },
    "midnight": {
        "label": "Midnight Blue",
        "bg": "#070B14",
        "bg_deep": "#050810",
        "card": "#0E1526",
        "card_alt": "#131B30",
        "input_bg": "#0A101E",
        "border": "#1F2B45",
        "border_soft": "#1A2439",
        "text": "#E3EAF7",
        "text_dim": "#8FA1C7",
        "text_faint": "#5B6A8C",
        "accent": "#3B82F6",
        "ok": "#34D399",
        "warn": "#F59E0B",
        "bad": "#EF4444",
        "series": ["#3B82F6", "#22D3EE", "#34D399", "#F59E0B"],
    },
    "crimson": {
        "label": "Crimson Dark",
        "bg": "#100A0C",
        "bg_deep": "#0A0608",
        "card": "#1A1316",
        "card_alt": "#22181C",
        "input_bg": "#140E11",
        "border": "#3A252B",
        "border_soft": "#2D1D22",
        "text": "#F6ECEE",
        "text_dim": "#C3A7AE",
        "text_faint": "#8A6F77",
        "accent": "#E05268",
        "ok": "#6FD3A3",
        "warn": "#F0B35A",
        "bad": "#FF6B7A",
        "series": ["#E05268", "#F0B35A", "#6FD3A3", "#60A5FA"],
    },
    "emerald": {
        "label": "Forest Slate",
        "bg": "#04100C",
        "bg_deep": "#020906",
        "card": "#0A1A14",
        "card_alt": "#0F241C",
        "input_bg": "#071510",
        "border": "#1B3A2E",
        "border_soft": "#153027",
        "text": "#E6F7EF",
        "text_dim": "#93BFA9",
        "text_faint": "#5C8272",
        "accent": "#12DF8F",
        "ok": "#5FD3A3",
        "warn": "#E2C05B",
        "bad": "#F07178",
        "series": ["#12DF8F", "#22D3EE", "#A3E635", "#FBBF24"],
    },
    "amethyst": {
        "label": "Amethyst Night",
        "bg": "#0C0716",
        "bg_deep": "#070410",
        "card": "#150E24",
        "card_alt": "#1D1430",
        "input_bg": "#110A1C",
        "border": "#2E2148",
        "border_soft": "#251A3A",
        "text": "#F0E9FF",
        "text_dim": "#A996CC",
        "text_faint": "#6E5A94",
        "accent": "#A78BFA",
        "ok": "#5FD3A3",
        "warn": "#E2A93B",
        "bad": "#E4757C",
        "series": ["#A78BFA", "#F472B6", "#38BDF8", "#34D399"],
    },
    "solar": {
        "label": "Solar Black & Gold",
        "bg": "#0A0906",
        "bg_deep": "#060503",
        "card": "#14120A",
        "card_alt": "#1C1910",
        "input_bg": "#0F0D08",
        "border": "#3A3320",
        "border_soft": "#2C2718",
        "text": "#F7F2E4",
        "text_dim": "#C6B791",
        "text_faint": "#8B7C57",
        "accent": "#F5C518",
        "ok": "#7CC98A",
        "warn": "#F0A93B",
        "bad": "#E4757C",
        "series": ["#F5C518", "#38BDF8", "#34D399", "#F97316"],
    },
    "amber_graphite": {
        "label": "Amber Graphite",
        "bg": "#101113",
        "bg_deep": "#0A0B0C",
        "card": "#1A1C1F",
        "card_alt": "#212427",
        "input_bg": "#15171A",
        "border": "#33383E",
        "border_soft": "#282C31",
        "text": "#EFEFF1",
        "text_dim": "#A5ABB3",
        "text_faint": "#6E757E",
        "accent": "#FF9F1C",
        "ok": "#5FD3A3",
        "warn": "#FFC048",
        "bad": "#E4757C",
        "series": ["#FF9F1C", "#F472B6", "#38BDF8", "#34D399"],
    },
    "paper": {
        "label": "Pure White & Black",
        "bg": "#F2F2F2",
        "bg_deep": "#FFFFFF",
        "card": "#FFFFFF",
        "card_alt": "#EAEAEA",
        "input_bg": "#FFFFFF",
        "border": "#111111",
        "border_soft": "#CFCFCF",
        "text": "#0A0A0A",
        "text_dim": "#3A3A3A",
        "text_faint": "#6A6A6A",
        "accent": "#000000",
        "ok": "#0A7A3D",
        "warn": "#8A5A00",
        "bad": "#B00020",
        "series": ["#000000", "#444444", "#777777", "#AAAAAA"],
    },
    "crimson_obsidian": {
        "label": "Crimson Obsidian",
        "bg": "#0C0708",
        "bg_deep": "#070405",
        "card": "#161011",
        "card_alt": "#1E1416",
        "input_bg": "#100A0B",
        "border": "#3A2126",
        "border_soft": "#2B181C",
        "text": "#F4EAEC",
        "text_dim": "#C0A0A6",
        "text_faint": "#7E5B62",
        "accent": "#E0344E",
        "ok": "#6FD3A3",
        "warn": "#F0B35A",
        "bad": "#FF6B7A",
        "series": ["#E0344E", "#F0B35A", "#6FD3A3", "#60A5FA"],
    },
}

DEFAULT_THEME = "obsidian"

# --------------------------------------------------------------------------- #
# Active palette (module globals — read live by every paint method)
# --------------------------------------------------------------------------- #
BG = "#0B0B10"
BG_DEEP = "#07070B"
CARD = "#13131D"
CARD_ALT = "#191826"
INPUT_BG = "#0F0F17"
BORDER = "#242236"
BORDER_SOFT = "#1D1C2C"
TEXT = "#EAE9F4"
TEXT_DIM = "#9B98B4"
TEXT_FAINT = "#66637F"
OK = "#5FD3A3"
WARN = "#E2A93B"
BAD = "#E4757C"

DEFAULT_ACCENT = "#8B5CF6"

_theme: str = DEFAULT_THEME
_accent: str = DEFAULT_ACCENT
_series: list[str] = list(_THEMES[DEFAULT_THEME]["series"])
_glow: bool = True


# --------------------------------------------------------------------------- #
# Theme switching
# --------------------------------------------------------------------------- #
def theme_names() -> list[str]:
    return list(_THEMES.keys())


def theme_label(name: str | None = None) -> str:
    entry = _THEMES.get(name or _theme)
    return str(entry["label"]) if entry else ""


def current() -> str:
    return _theme


def set_theme(name: str) -> bool:
    """Switch the active palette. Returns False for unknown names."""
    entry = _THEMES.get(name)
    if entry is None:
        return False
    global _theme, BG, BG_DEEP, CARD, CARD_ALT, INPUT_BG, BORDER
    global BORDER_SOFT, TEXT, TEXT_DIM, TEXT_FAINT, OK, WARN, BAD
    global _accent, _series, DEFAULT_ACCENT

    _theme = name
    BG = str(entry["bg"])
    BG_DEEP = str(entry["bg_deep"])
    CARD = str(entry["card"])
    CARD_ALT = str(entry["card_alt"])
    INPUT_BG = str(entry["input_bg"])
    BORDER = str(entry["border"])
    BORDER_SOFT = str(entry["border_soft"])
    TEXT = str(entry["text"])
    TEXT_DIM = str(entry["text_dim"])
    TEXT_FAINT = str(entry["text_faint"])
    OK = str(entry["ok"])
    WARN = str(entry["warn"])
    BAD = str(entry["bad"])
    DEFAULT_ACCENT = str(entry["accent"])
    _accent = DEFAULT_ACCENT
    _series = list(entry["series"])
    return True


def series_colors() -> list[str]:
    """Ordered colours for multi-metric charts (theme aware)."""
    return list(_series)


# --------------------------------------------------------------------------- #
# Colour helpers
# --------------------------------------------------------------------------- #
def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    if len(value) != 6:
        return (123, 140, 222)
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*(max(0, min(255, int(c))) for c in rgb))


def lighten(value: str, factor: float) -> str:
    r, g, b = hex_to_rgb(value)
    return rgb_to_hex((r + (255 - r) * factor,
                       g + (255 - g) * factor,
                       b + (255 - b) * factor))


def darken(value: str, factor: float) -> str:
    r, g, b = hex_to_rgb(value)
    return rgb_to_hex((r * (1 - factor), g * (1 - factor), b * (1 - factor)))


def rgba(value: str, alpha: int) -> str:
    r, g, b = hex_to_rgb(value)
    return f"rgba({r}, {g}, {b}, {alpha})"


# --------------------------------------------------------------------------- #
# Live accent (can change from Settings on top of any palette)
# --------------------------------------------------------------------------- #
def accent() -> str:
    return _accent


def set_accent(value: str) -> None:
    global _accent
    if value.startswith("#") and len(value) == 7:
        _accent = value.upper()


def accent_hover() -> str:
    return lighten(_accent, 0.14)


def accent_pressed() -> str:
    return darken(_accent, 0.16)


def accent_soft() -> str:
    """Muted accent for subtle fills."""
    return darken(_accent, 0.30)


# --------------------------------------------------------------------------- #
# Density (comfortable / compact) — v2.0 window preference
# --------------------------------------------------------------------------- #
_density: str = "comfortable"


def density() -> str:
    """``"comfortable"`` (default) or ``"compact"``."""
    return _density


def set_density(value: str) -> bool:
    """Switch the interface density. Returns False for unknown values."""
    global _density
    if str(value) not in ("comfortable", "compact"):
        return False
    _density = str(value)
    return True


def is_compact() -> bool:
    return _density == "compact"


def page_margins() -> tuple[int, int, int, int]:
    """(left, top, right, bottom) insets around a page's content."""
    return (12, 4, 8, 8) if is_compact() else (16, 8, 12, 12)


def card_spacing() -> int:
    """Vertical gap between cards on a page."""
    return 10 if is_compact() else 14


# --------------------------------------------------------------------------- #
# Glow / border intensity
# --------------------------------------------------------------------------- #
def glow() -> bool:
    return _glow


def set_glow(enabled: bool) -> None:
    global _glow
    _glow = bool(enabled)


# --------------------------------------------------------------------------- #
# Stylesheet
# --------------------------------------------------------------------------- #
# Rendering the QSS is a long chain of string replacements; cache the last
# few results so tab switches and hover repaints never re-parse it.
_style_cache: dict[tuple[str, str, bool, str], str] = {}

_TEMPLATE = """
/* ---------- base ------------------------------------------------------ */
* {
    font-family: "Segoe UI", "Segoe UI Variable Display", sans-serif;
    font-size: 10pt;
    color: @TEXT@;
}
QMainWindow { background: transparent; }
QWidget#root {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 @BG@, stop:1 @BG_DEEP@);
    border: 1px solid @BORDER@;
    border-radius: 16px;
}
QLabel { background: transparent; border: none; }
QLabel#h1 { font-size: 17pt; font-weight: 700; color: @TEXT@; }
QLabel#h2 { font-size: 12pt; font-weight: 600; color: @TEXT@; }
QLabel#h3 { font-size: 10pt; font-weight: 600; color: @TEXT@; }
QLabel#dim { color: @TEXT_DIM@; }
QLabel#faint { color: @TEXT_FAINT@; font-size: 9pt; }
QLabel#accent { color: @ACCENT@; }
QLabel#value { font-size: 22pt; font-weight: 700; color: @TEXT@; }
QLabel#valueSmall { font-size: 15pt; font-weight: 700; color: @TEXT@; }
QLabel#pill {
    background: @ACCENT_DIM@;
    color: @ACCENT@;
    border: 1px solid @ACCENT_SOFT@;
    border-radius: 9px;
    padding: 2px 9px;
    font-size: 8pt;
    font-weight: 700;
}
QLabel#pillWarn {
    background: rgba(226, 169, 59, 26);
    color: @WARN@;
    border: 1px solid rgba(226, 169, 59, 70);
    border-radius: 9px;
    padding: 2px 9px;
    font-size: 8pt;
    font-weight: 700;
}
QLabel#pillOk {
    background: rgba(95, 211, 163, 24);
    color: @OK@;
    border: 1px solid rgba(95, 211, 163, 64);
    border-radius: 9px;
    padding: 2px 9px;
    font-size: 8pt;
    font-weight: 700;
}

/* ---------- cards ------------------------------------------------------ */
QFrame#card {
    background: @CARD@;
    border: 1px solid @BORDER_SOFT@;
    border-radius: 14px;
}
QFrame#cardAlt {
    background: @CARD_ALT@;
    border: 1px solid @BORDER_SOFT@;
    border-radius: 11px;
}
QFrame#divider { background: @BORDER@; max-height: 1px; border: none; }

/* ---------- buttons ---------------------------------------------------- */
QPushButton {
    background: @BTN@;
    border: 1px solid @BTN_B@;
    border-radius: 10px;
    padding: 7px 16px;
    font-weight: 600;
    color: @TEXT@;
}
QPushButton:hover { background: @BTN_H@; border-color: @BTN_HB@; }
QPushButton:pressed { background: @BTN_P@; padding-top: 8px; padding-bottom: 6px; }
QPushButton:focus { border-color: @ACCENT@; }
QPushButton:disabled {
    background: @BTN@; border-color: @BORDER@; color: @TEXT_FAINT@;
}

QPushButton#primary {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
        stop:0 @ACCENT_H@, stop:1 @ACCENT@);
    border: 1px solid @ACCENT@;
    color: @BG@;
    font-weight: 700;
}
QPushButton#primary:hover { background: @ACCENT_H@; border-color: @ACCENT_H@; }
QPushButton#primary:pressed { background: @ACCENT_P@; border-color: @ACCENT_P@; }
QPushButton#primary:disabled {
    background: @BTN@; border-color: @BORDER@; color: @TEXT_FAINT@;
}

QPushButton#ghost {
    background: transparent;
    border: 1px solid @BTN_B@;
    color: @TEXT_DIM@;
}
QPushButton#ghost:hover { background: @BTN@; border-color: @BTN_HB@; color: @TEXT@; }
QPushButton#ghost:disabled { background: transparent; border-color: @BORDER@; color: @TEXT_FAINT@; }

QPushButton#flat {
    background: transparent; border: none; padding: 5px 9px; color: @TEXT_DIM@;
}
QPushButton#flat:hover { background: @BTN@; color: @TEXT@; }
QPushButton#flat:disabled { color: @TEXT_FAINT@; }

QPushButton#iconBtn {
    background: transparent; border: none; border-radius: 7px; padding: 4px;
}
QPushButton#iconBtn:hover { background: @BTN@; }

/* ---------- inputs ----------------------------------------------------- */
QLineEdit, QSpinBox, QTextEdit, QPlainTextEdit {
    background: @INPUT_BG@;
    border: 1px solid @BORDER@;
    border-radius: 9px;
    padding: 6px 11px;
    selection-background-color: @ACCENT@;
    selection-color: @BG@;
}
QLineEdit:hover, QSpinBox:hover { border-color: @BTN_HB@; }
QLineEdit:focus, QSpinBox:focus, QTextEdit:focus {
    border-color: @ACCENT@;
}
QLineEdit:disabled { color: @TEXT_FAINT@; background: @INPUT_BG@; }
QSpinBox::up-button, QSpinBox::down-button { width: 18px; background: transparent; border: none; }

/* ---------- lists / tables --------------------------------------------- */
QListWidget, QListView {
    background: @INPUT_BG@;
    border: 1px solid @BORDER@;
    border-radius: 9px;
    padding: 4px;
    outline: 0;
}
QListWidget::item {
    padding: 5px 9px;
    border-radius: 7px;
    color: @TEXT_DIM@;
}
QListWidget::item:selected { background: @ACCENT_DIM@; color: @TEXT@; }
QListWidget::item:hover { background: @CARD_ALT@; }

QComboBox {
    background: @INPUT_BG@;
    border: 1px solid @BORDER@;
    border-radius: 9px;
    padding: 6px 11px;
    color: @TEXT@;
}
QComboBox:hover { border-color: @BTN_HB@; }
QComboBox::drop-down { border: none; width: 22px; }
QComboBox QAbstractItemView {
    background: @CARD_ALT@;
    border: 1px solid @BORDER@;
    color: @TEXT@;
    selection-background-color: @ACCENT_DIM@;
    outline: 0;
}

/* ---------- tables ------------------------------------------------------ */
QTableWidget, QTableView {
    background: @INPUT_BG@;
    border: 1px solid @BORDER@;
    border-radius: 9px;
    gridline-color: @BORDER_SOFT@;
    selection-background-color: @ACCENT_DIM@;
    selection-color: @TEXT@;
    outline: 0;
}
QTableWidget::item { padding: 3px 7px; }
QTableWidget::item:hover { background: @CARD_ALT@; }
QHeaderView::section {
    background: @CARD@;
    color: @TEXT_DIM@;
    border: none;
    border-right: 1px solid @BORDER_SOFT@;
    border-bottom: 1px solid @BORDER@;
    padding: 5px 9px;
    font-weight: 600;
    font-size: 9pt;
}
QHeaderView::section:hover { color: @TEXT@; background: @CARD_ALT@; }
QTableCornerButton::section { background: @CARD@; border: none; }

/* ---------- progress bars ------------------------------------------------ */
QProgressBar {
    background: @INPUT_BG@;
    border: 1px solid @BORDER@;
    border-radius: 7px;
    height: 14px;
    text-align: center;
    color: @TEXT@;
    font-size: 8pt;
}
QProgressBar::chunk {
    background: @ACCENT@;
    border-radius: 6px;
}

/* ---------- scrollbars ------------------------------------------------- */
QScrollBar:vertical {
    background: transparent; width: 10px; margin: 3px;
}
QScrollBar::handle:vertical {
    background: @SCROLL@; border-radius: 5px; min-height: 30px;
}
QScrollBar::handle:vertical:hover { background: @SCROLL_H@; }
QScrollBar:horizontal {
    background: transparent; height: 10px; margin: 3px;
}
QScrollBar::handle:horizontal {
    background: @SCROLL@; border-radius: 5px; min-width: 30px;
}
QScrollBar::handle:horizontal:hover { background: @SCROLL_H@; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; background: transparent; border: none; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; border: none; }

QScrollArea { background: transparent; border: none; }
QScrollArea > QWidget > QWidget { background: transparent; }

/* ---------- messages --------------------------------------------------- */
QToolTip {
    background: @CARD_ALT@; color: @TEXT@; border: 1px solid @BORDER@;
    padding: 6px 9px; border-radius: 7px; font-size: 9pt;
}
QMessageBox { background: @CARD@; }
QMessageBox QLabel { color: @TEXT@; background: transparent; }
QMessageBox QPushButton { min-width: 96px; }

QStatusBar { background: transparent; color: @TEXT_DIM@; }
"""


def build_stylesheet() -> str:
    """Render the QSS with the current palette + accent colour."""
    cache_key = (_theme, _accent, _glow, _density)
    cached = _style_cache.get(cache_key)
    if cached is not None:
        return cached
    btn = lighten(CARD, 0.08)
    # "Glow" = slightly accent-tinted borders; off = flatter borders.
    border = BORDER
    border_soft = BORDER_SOFT
    if _glow:
        # blend a hint of accent into the border for a subtle glow edge
        r, g, b = hex_to_rgb(BORDER)
        ar, ag, ab = hex_to_rgb(_accent)
        mix = 0.18
        border = rgb_to_hex((r * (1 - mix) + ar * mix,
                             g * (1 - mix) + ag * mix,
                             b * (1 - mix) + ab * mix))
        r2, g2, b2 = hex_to_rgb(BORDER_SOFT)
        border_soft = rgb_to_hex((r2 * (1 - mix) + ar * mix,
                                  g2 * (1 - mix) + ag * mix,
                                  b2 * (1 - mix) + ab * mix))
    else:
        # flatter, more muted
        r, g, b = hex_to_rgb(BORDER)
        border = rgb_to_hex((r * 0.85, g * 0.85, b * 0.85))
        r2, g2, b2 = hex_to_rgb(BORDER_SOFT)
        border_soft = rgb_to_hex((r2 * 0.85, g2 * 0.85, b2 * 0.85))

    text = (
        _TEMPLATE
        .replace("@ACCENT_H@", accent_hover())
        .replace("@ACCENT_P@", accent_pressed())
        .replace("@ACCENT_SOFT@", darken(_accent, 0.25))
        .replace("@ACCENT_DIM@", rgba(_accent, 38 if _glow else 20))
        .replace("@ACCENT@", _accent)
        .replace("@SCROLL_H@", lighten(CARD, 0.22))
        .replace("@SCROLL@", lighten(CARD, 0.14))
        .replace("@BTN_HB@", lighten(border, 0.28))
        .replace("@BTN_H@", lighten(CARD, 0.15))
        .replace("@BTN_P@", darken(CARD, 0.25))
        .replace("@BTN_B@", lighten(border, 0.14))
        .replace("@BTN@", btn)
        .replace("@TEXT_FAINT@", TEXT_FAINT)
        .replace("@TEXT_DIM@", TEXT_DIM)
        .replace("@TEXT@", TEXT)
        .replace("@INPUT_BG@", INPUT_BG)
        .replace("@BORDER_SOFT@", border_soft)
        .replace("@BORDER@", border)
        .replace("@CARD_ALT@", CARD_ALT)
        .replace("@CARD@", CARD)
        .replace("@BG_DEEP@", BG_DEEP)
        .replace("@BG@", BG)
        .replace("@WARN@", WARN)
        .replace("@OK@", OK)
    )
    if is_compact():
        # tighter control padding for the compact density preference
        text = (text
                .replace("padding: 7px 16px;", "padding: 5px 12px;")
                .replace("padding: 6px 11px;", "padding: 4px 9px;")
                .replace("padding: 5px 9px;", "padding: 3px 7px;")
                .replace("QMessageBox QPushButton { min-width: 96px; }",
                         "QMessageBox QPushButton { min-width: 84px; }"))
    if len(_style_cache) >= 8:
        _style_cache.clear()
    _style_cache[cache_key] = text
    return text
