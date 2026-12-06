"""Drivers tab (v2.0): official driver search hub.

Everything here is read-only: the hardware auto-fill runs a WMI query in a
worker thread, and the search buttons only open official vendor pages in
the default browser (``QDesktopServices``). Nothing is downloaded,
installed or written to the system.
"""

from __future__ import annotations

import logging

from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from core import config
from ui import dialogs
from ui.widgets.cards import SectionCard
from ui.widgets.flow import FlowLayout
from ui.widgets.info import InfoButton
from ui.widgets.wraplabel import WrapLabel
from utils import i18n
from utils.win_utils import run_powershell

log = logging.getLogger(__name__)

# categories shown as pills: key -> English source label
CATEGORIES: list[tuple[str, str]] = [
    ("gpu", "Graphics Card (GPU)"),
    ("mb", "Motherboard / Chipset"),
    ("cpu", "Processor (CPU)"),
    ("audio_lan", "Audio & LAN"),
]

# official vendor driver pages
PORTALS: list[tuple[str, str]] = [
    ("NVIDIA Drivers", "https://www.nvidia.com/Download/index.aspx"),
    ("AMD Adrenalin", "https://www.amd.com/en/support"),
    ("Intel Driver & Support",
     "https://www.intel.com/content/www/us/en/download-center/home.html"),
    ("Realtek", "https://www.realtek.com/Download/List?cate_id=584"),
    ("ASUS", "https://www.asus.com/support/download-center/"),
    ("MSI", "https://www.msi.com/support/download"),
    ("Gigabyte", "https://www.gigabyte.com/Support"),
    ("ASRock", "https://www.asrock.com/support/index.asp"),
    ("Logitech G HUB", "https://www.logitechg.com/software/ghub"),
    ("Razer Synapse", "https://www.razer.com/synapse-3"),
    ("HyperX", "https://www.hyperx.com/pages/software-downloads"),
]

# one-click model presets: (English label, category, model text)
PRESETS: list[tuple[str, str, str]] = [
    ("NVIDIA RTX 50 / 40 / 30 Series", "gpu", "RTX 5070"),
    ("AMD Radeon RX 7000 / 6000", "gpu", "Radeon RX 7800 XT"),
    ("AMD AM5 / AM4 Chipset", "mb", "AMD B650"),
    ("Intel Z790 / B760 Chipset", "mb", "Intel Z790"),
    ("Realtek HD Audio & 2.5GbE LAN", "audio_lan", "Realtek ALC897"),
]

_URLS = {
    "nvidia": "https://www.nvidia.com/Download/index.aspx",
    "amd": "https://www.amd.com/en/support",
    "intel": ("https://www.intel.com/content/www/us/en/download-center/"
              "home.html"),
    "asus": "https://www.asus.com/support/download-center/",
    "msi": "https://www.msi.com/support/download",
    "gigabyte": "https://www.gigabyte.com/Support",
    "asrock": "https://www.asrock.com/support/index.asp",
    "realtek": "https://www.realtek.com/Download/List?cate_id=584",
    "logitech": "https://www.logitechg.com/software/ghub",
    "razer": "https://www.razer.com/synapse-3",
    "hyperx": "https://www.hyperx.com/pages/software-downloads",
}

# model words -> vendor (checked in order, first hit wins)
_MODEL_VENDORS: list[tuple[tuple[str, ...], str]] = [
    (("nvidia", "geforce", "rtx", "gtx", "quadro"), "nvidia"),
    (("amd", "radeon", " rx ", "ryzen"), "amd"),
    (("intel", "arc ", "iris", "uhd", "core i"), "intel"),
    (("asus", "rog", "tuf", "prime"), "asus"),
    (("msi", "tomahawk", "mag ", "mpg ", "mega"), "msi"),
    (("gigabyte", "aorus"), "gigabyte"),
    (("asrock",), "asrock"),
    (("realtek", "alc8", "alc9", "alc1"), "realtek"),
    (("logitech", "g pro", "g502", "g hub"), "logitech"),
    (("razer", "synapse", "blackwidow", "kraken"), "razer"),
    (("hyperx", "ngenuity", "cloud ii"), "hyperx"),
]

_CATEGORY_DEFAULT = {
    "gpu": "nvidia",
    "mb": "asus",
    "cpu": "intel",
    "audio_lan": "realtek",
}


def driver_url(category: str, model: str) -> str:
    """Official driver page for *category* + typed *model* (pure)."""
    text = f" {(model or '').lower()} "
    for needles, vendor in _MODEL_VENDORS:
        if any(needle in text for needle in needles):
            return _URLS[vendor]
    return _URLS.get(_CATEGORY_DEFAULT.get(category, "nvidia"),
                     _URLS["nvidia"])


_PS_QUERIES = {
    "gpu": ("Get-CimInstance Win32_VideoController | Where-Object "
            "{$_.Name -notmatch 'Basic Display|Remote'} | "
            "Select-Object -First 1 -ExpandProperty Name"),
    "mb": ("$b = Get-CimInstance Win32_BaseBoard | Select-Object -First 1; "
           "\"$($b.Manufacturer) $($b.Product)\""),
    "cpu": ("(Get-CimInstance Win32_Processor | Select-Object -First 1)"
            ".Name"),
    "audio_lan": ("(Get-CimInstance Win32_SoundDevice | Select-Object "
                  "-First 1).Name"),
}


def detect_hardware(category: str) -> str:
    """Read-only WMI name of the installed GPU / board / CPU / audio."""
    script = _PS_QUERIES.get(category)
    if script is None:
        return ""
    try:
        ok, out = run_powershell(script, timeout=20)
    except Exception:  # noqa: BLE001 - WMI may be unavailable
        log.debug("hardware detection failed", exc_info=True)
        return ""
    lines = [line.strip() for line in (out or "").splitlines() if line.strip()]
    return lines[0] if ok and lines else ""


class DriversPage(QWidget):
    """Category pills · model box · auto-fill · official driver search."""

    def __init__(self, cfg: config.ConfigStore, parent=None) -> None:
        super().__init__(parent)
        self.cfg = cfg
        self._category = "gpu"
        self._fill_worker = None

        outer = QVBoxLayout(self)
        outer.setContentsMargins(4, 2, 12, 0)
        outer.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setViewportMargins(0, 0, 0, 0)
        body = QWidget()
        scroll.setWidget(body)
        self._scroll = scroll
        self._scroll_body = body
        outer.addWidget(scroll, stretch=1)

        layout = QVBoxLayout(body)
        layout.setContentsMargins(4, 16, 12, 16)
        layout.setSpacing(14)

        # ---------------- header --------------------------------------- #
        header = QHBoxLayout()
        titles = QVBoxLayout()
        titles.setSpacing(2)
        h1 = QLabel("Drivers")
        h1.setObjectName("h1")
        i18n.bind(h1, "Drivers")
        sub = WrapLabel(
            "Find the official driver page for your exact hardware - "
            "read-only, nothing is downloaded or installed.")
        sub.setObjectName("dim")
        i18n.bind(sub, "Find the official driver page for your exact "
                       "hardware - read-only, nothing is downloaded or "
                       "installed.")
        titles.addWidget(h1)
        titles.addWidget(sub)
        header.addLayout(titles)
        header.addStretch(1)
        layout.addLayout(header)

        # ---------------- driver search -------------------------------- #
        search = SectionCard("DRIVER SEARCH")
        i18n.bind(search.title_label, "DRIVER SEARCH")
        search.add_header_right(InfoButton(
            "Driver search",
            "Pick a category, type your model (or auto-fill it from this PC) "
            "and CloudPulse opens the official vendor page in your browser. "
            "It never downloads or installs anything itself.",
            "safe"))

        search.body.addWidget(self._label("Category"))
        cat_host = QWidget()
        cat_row = FlowLayout(cat_host, 0, 8, 8)
        self._category_buttons: dict[str, QPushButton] = {}
        for key, label in CATEGORIES:
            pill = QPushButton(f"  {i18n.tr(label)}  ")
            pill.setCheckable(True)
            pill.setChecked(key == self._category)
            pill.clicked.connect(lambda _=False, k=key: self._set_category(k))
            self._category_buttons[key] = pill
            cat_row.addWidget(pill)
        search.body.addWidget(cat_host)

        search.body.addWidget(self._label("Your model"))
        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText(
            i18n.tr("e.g. RTX 5060, B550 Tomahawk, Ryzen 5 5600X, "
                    "Realtek ALC897"))
        search.body.addWidget(self.model_input)

        # one-click model presets: category + model + official page
        search.body.addWidget(self._label("Quick presets"))
        preset_host = QWidget()
        preset_row = FlowLayout(preset_host, 0, 8, 6)
        self._preset_buttons: dict[str, QPushButton] = {}
        for label, category, model in PRESETS:
            chip = QPushButton(i18n.tr(label))
            chip.setObjectName("ghost")
            chip.clicked.connect(
                lambda _=False, c=category, m=model:
                    self._apply_preset(c, m))
            self._preset_buttons[label] = chip
            preset_row.addWidget(chip)
        search.body.addWidget(preset_host)

        action_row = FlowLayout(h_spacing=10, v_spacing=8)
        self.btn_autofill = QPushButton(
            "  " + i18n.tr("Auto-fill My Hardware") + "  ")
        self.btn_autofill.setObjectName("ghost")
        self.btn_autofill.clicked.connect(self._autofill)
        self.btn_find = QPushButton(
            "  " + i18n.tr("Find Driver in Browser") + "  ")
        self.btn_find.setObjectName("primary")
        self.btn_find.clicked.connect(self._find_driver)
        action_row.addWidget(self.btn_autofill)
        action_row.addWidget(self.btn_find)
        search.body.addLayout(action_row)

        self.status = WrapLabel("")
        self.status.setObjectName("faint")
        search.body.addWidget(self.status)
        layout.addWidget(search)

        # ---------------- official portals ----------------------------- #
        portals = SectionCard("OFFICIAL DRIVER PORTALS")
        i18n.bind(portals.title_label, "OFFICIAL DRIVER PORTALS")
        portals.add_header_right(InfoButton(
            "Official portals",
            "Direct links to the official driver download pages of the "
            "major hardware vendors. Always prefer these over third-party "
            "driver packs.",
            "safe"))
        portal_row = FlowLayout(h_spacing=10, v_spacing=8)
        for label, url in PORTALS:
            btn = QPushButton(f"  {i18n.tr(label)}  ")
            btn.setObjectName("ghost")
            btn.clicked.connect(
                lambda _=False, u=url: QDesktopServices.openUrl(QUrl(u)))
            portal_row.addWidget(btn)
        portals.body.addLayout(portal_row)
        layout.addWidget(portals)
        layout.addStretch(1)

        self._sync_categories()

    # ------------------------------------------------------------------ #
    # helpers
    # ------------------------------------------------------------------ #
    @staticmethod
    def _label(text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("h3")
        i18n.bind(label, text)
        return label

    def _set_category(self, key: str) -> None:
        if key not in {k for k, _ in CATEGORIES}:
            return
        self._category = key
        self._sync_categories()

    def _sync_categories(self) -> None:
        for key, btn in getattr(self, "_category_buttons", {}).items():
            btn.setChecked(key == self._category)

    def _autofill(self) -> None:
        """Fill the model box with the detected hardware (read-only WMI)."""
        if self._fill_worker is not None:
            return
        self.btn_autofill.setEnabled(False)
        self.status.setText(i18n.tr("Detecting your hardware…"))
        worker = dialogs.JobWorker(
            lambda: detect_hardware(self._category), self)
        worker.done.connect(self._on_detected)
        worker.finished.connect(worker.deleteLater)
        self._fill_worker = worker
        worker.start()

    def _on_detected(self, result: object) -> None:
        self._fill_worker = None
        self.btn_autofill.setEnabled(True)
        if isinstance(result, dict):
            self.status.setText(
                f"{i18n.tr('Action failed')}: {result.get('error', '')}")
            return
        name = str(result or "").strip()
        if not name:
            self.status.setText(
                i18n.tr("No matching hardware was detected."))
            return
        self.model_input.setText(name)
        self.status.setText(i18n.tr("Detected: {name}").format(name=name))

    def _find_driver(self) -> None:
        model = self.model_input.text().strip()
        url = driver_url(self._category, model)
        QDesktopServices.openUrl(QUrl(url))
        self.status.setText(
            i18n.tr("Opened the official driver page in your browser."))

    def shutdown(self) -> None:
        """Wait for an in-flight detection job before the window dies."""
        worker = getattr(self, "_fill_worker", None)
        if worker is not None:
            try:
                worker.wait(3000)
            except Exception:  # noqa: BLE001 - already deleted
                pass
            self._fill_worker = None

    def _apply_preset(self, category: str, model: str) -> None:
        """One click on a preset chip: category + model + official page."""
        self._set_category(category)
        self.model_input.setText(model)
        self._find_driver()

    # ------------------------------------------------------------------ #
    # page chrome (same scroll pinning as the other pages)
    # ------------------------------------------------------------------ #
    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self._arm_scroll_pin()

    def _scroll_bar(self):
        scroll = getattr(self, "_scroll", None)
        if scroll is None:
            return None
        return scroll.verticalScrollBar()

    def _pin_scroll_top(self) -> None:
        bar = self._scroll_bar()
        if bar is not None and bar.value() != 0:
            bar.setValue(0)

    def _arm_scroll_pin(self) -> None:
        bar = self._scroll_bar()
        if bar is not None:
            bar.setValue(0)
