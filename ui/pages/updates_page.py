"""Updates & News tab (v2.0) - release timeline + safe update check.

The changelog is a proper timeline: version badges (LATEST / PUBLIC /
BETA PREP / FIX), full dates and categorised tags (NEW / IMPROVED /
FIXED / REMOVED) on every entry, expandable from v2.0.2 down to v1.0.0.
The update check only reads a local ``update_manifest.json`` - CloudPulse
never downloads or installs anything by itself.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, Qt
from PyQt6.QtWidgets import (
    QSizePolicy,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from core import config
from ui import theme
from ui.widgets.cards import Chip, SectionCard
from ui.widgets.info import InfoButton
from utils import i18n

log = logging.getLogger(__name__)

# tag -> (label, tone)  - categorised changelog entries
_ITEM_TAGS = {
    "NEW": ("NEW", "ok"),
    "IMPROVED": ("IMPROVED", "accent"),
    "FIXED": ("FIXED", "warn"),
    "REMOVED": ("REMOVED", "bad"),
}
# strict display order inside every changelog: Added, Improved, Fixed, Removed
_TAG_RANK = {"NEW": 0, "IMPROVED": 1, "FIXED": 2, "REMOVED": 3}
# release badge -> tone
_BADGE_TONES = {
    "LATEST": "ok",
    "PUBLIC": "accent",
    "BETA PREP": "accent",
    "FIX": "warn",
    "GLOBAL FIX": "warn",
}

RELEASE_NOTES = [{'version': 'v2.0.2',
  'date': '06.12.2026',
  'badges': ['GLOBAL FIX'],
  'title': 'GLOBAL FIX - codebase-wide bug hunt, polish and performance cleanup',
  'items': [
      {'tag': 'IMPROVED',
       'text': 'Crash diagnostics: faulthandler plus excepthooks for the '
               'main and worker threads write to '
               '%TEMP%\\cloudpulse_crash.log.'},
      {'tag': 'IMPROVED',
       'text': 'UI performance: the spline smoothing loop stops itself once '
               'a graph has settled instead of ticking at 60 FPS forever, '
               'so idle pages use almost no CPU.'},
      {'tag': 'IMPROVED',
       'text': 'Shutdown safety: the Drivers and Settings background jobs '
               'are awaited before the window is destroyed, and the DNS '
               'benchmark survives a failing resolver.'},
      {'tag': 'IMPROVED',
       'text': 'The stylesheet is rendered once per palette, accent and '
               'density combination and then reused, and the window icon is '
               'created once.'},
      {'tag': 'IMPROVED',
       'text': 'Monitor tab CPU cut by about 5x: every psutil query now '
               'shares one process handle, the socket table refreshes at '
               'most every 3 s, and the live feed runs at Task Manager\'s '
               '1 Hz cadence.'},
      {'tag': 'IMPROVED',
       'text': 'Collapsed release notes build their rows lazily - opening '
               'Updates saves ~55 ms of startup and ~3 MB of RAM, and a '
               'release is filled in the first time it is expanded.'},
      {'tag': 'IMPROVED',
       'text': 'Graph and gauge animations converge faster and repaint less '
               '(30 FPS smoothing, shorter gauge easing), so the Monitor '
               'stays smooth with a fraction of the CPU.'},
      {'tag': 'FIXED',
       'text': 'Fixed the crash after ~5 minutes in the background: every '
               'worker loop, timer slot and native call is now guarded, WMI '
               'threads initialise and release COM cleanly, and uncaught '
               'exceptions are written to %TEMP%\\cloudpulse_crash.log '
               'instead of killing the app.'},
      {'tag': 'FIXED',
       'text': 'Fixed the empty Server Radar («Сервера не настроены») in '
               'the compiled exe: config.json is resolved from the exe '
               'folder, then sys._MEIPASS, and the radar ships a complete '
               'built-in server list.'},
      {'tag': 'FIXED',
       'text': 'Fixed «Отказано в доступе» when applying profiles: '
               'registry writes retry through PowerShell and values Windows '
               'protects (TrustedInstaller, tamper protection, Secure Boot) '
               'are reported as «Защищено системой Windows (пропущено)» '
               'instead of a red warning - a profile now completes with 0 '
               'errors and 0 warnings.'},
      {'tag': 'FIXED',
       'text': 'Fixed the main window never receiving the CloudPulse icon '
               '(dead code in the constructor).'},
      {'tag': 'FIXED',
       'text': 'Localized the PREVIEW badge in the titlebar - it stayed '
               'English in every language.'},
      {'tag': 'FIXED',
       'text': 'Localized the Updates status line, the update-check '
               'messages and the roadmap.'},
      {'tag': 'FIXED',
       'text': 'Localized the Network boost, DNS benchmark and Winsock '
               'repair progress lines plus the IP:Port hint.'},
      {'tag': 'FIXED',
       'text': 'Localized the Toolbox DISM/SFC progress line, the Monitor '
               'empty-process hint and the Settings preview explanation.'}]},
 {'version': 'v2.0.1',
  'date': '06.12.2026',
  'badges': ['FIX'],
  'title': 'Hotfix - WindowsPath error when applying a profile',
  'items': [
      {'tag': 'FIXED',
       'text': 'Fixed "unsupported operand type(s) for +: WindowsPath and '
               'str" when applying a profile: every path is now built with '
               'pathlib joins and converted to text before string '
               'operations.'}]},
 {'version': 'v2.0.0',
  'date': '06.12.2026',
  'badges': ['LATEST'],
  'title': 'MAJOR RELEASE - Drivers hub, Games teaser and the v2.0 refresh',
  'items': [
      # ------------------------- Added ------------------------------- #
      {'tag': 'NEW',
       'text': 'Added the Drivers tab - an official driver search hub with '
               'GPU, motherboard, CPU and Audio & LAN categories.'},
      {'tag': 'NEW',
       'text': 'Added auto-fill of your exact hardware: the Drivers tab '
               'reads your GPU, board, CPU or audio device with a read-only '
               'WMI query.'},
      {'tag': 'NEW',
       'text': 'Added a Find Driver in Browser button that opens the '
               'matching official NVIDIA, AMD, Intel, ASUS, MSI, Gigabyte, '
               'ASRock or Realtek page.'},
      {'tag': 'NEW',
       'text': 'Added quick official portal buttons for NVIDIA, AMD, '
               'Intel, Realtek, ASUS, MSI, Gigabyte, ASRock, Logitech '
               'G HUB, Razer Synapse and HyperX, plus one-click model '
               'presets for RTX 50/40/30, Radeon RX 7000/6000, AM5/AM4, '
               'Z790/B760 and Realtek audio & LAN.'},
      {'tag': 'NEW',
       'text': 'Added the Games tab teaser: per-game auto profiles are marked '
               'Coming Soon on a clean card instead of a half-working '
               'scanner.'},
      {'tag': 'NEW',
       'text': 'Added two Max FPS tweaks: Optimize Shader Cache Size & GPU '
               'Power Management Mode, and Disable Background Apps & Game '
               'Bar Presence Writer.'},
      {'tag': 'NEW',
       'text': 'Added Fast TCP Recovery and a Wide Ephemeral Port Pool to '
               'the Network Optimizer.'},
      {'tag': 'NEW',
       'text': 'Added Nizhny Novgorod and Minsk to the server radar.'},
      {'tag': 'NEW',
       'text': 'Added a Windows Telemetry & Bloat Cleanup bundle to Max FPS '
               'and Chill: DiagTrack telemetry, Copilot & Widgets, Xbox Game '
               'Bar DVR and Start Menu suggestions.'},
      {'tag': 'NEW',
       'text': 'Added the Solar Black & Gold and Amber Graphite themes while '
               'keeping every earlier theme.'},
      {'tag': 'NEW',
       'text': 'Added four accent colours - Vibrant Pink, Crimson Red, '
               'Tangerine Orange and Solar Gold - in a tight 2x4 picker.'},
      {'tag': 'NEW',
       'text': 'Added Korean (한국어): the whole interface now speaks seven '
               'languages.'},
      {'tag': 'NEW',
       'text': 'Added two new IP:Port presets (OpenDNS and AdGuard) with zero '
               'duplicates in the latency checker.'},
      {'tag': 'NEW',
       'text': 'Added a Window & Closing settings card: close (X) to the '
               'tray and a Comfortable / Compact density switch.'},
      {'tag': 'NEW',
       'text': 'Added an NVIDIA / DirectX crash dumps & telemetry logs '
               'target to the Toolbox cache cleaner.'},
      {'tag': 'NEW',
       'text': 'Added a Resync System Clock (Windows Time) repair action to '
               'Toolbox.'},
      # ----------------------- Improved ----------------------------- #
      {'tag': 'IMPROVED',
       'text': 'Network and ping tweaks moved out of Max FPS and Low '
               'Latency - the Network tab is now their single home.'},
      {'tag': 'IMPROVED',
       'text': 'The Network optimizer prompt is a crisp expand hint without '
               'a hardcoded tweak count, and the boost subtitle is fully '
               'translated.'},
      {'tag': 'IMPROVED',
       'text': 'The server radar is cleaner and better spaced, and the '
               'Russia & CIS list keeps only the cities that actually '
               'answer.'},
      {'tag': 'IMPROVED',
       'text': 'The Cyber Emerald theme was renamed Forest Slate to match '
               'its new palette.'},
      {'tag': 'IMPROVED',
       'text': 'The packet stress test picks its count with compact '
               '10 | 20 | 30 | 50 | 100 pills.'},
      {'tag': 'IMPROVED',
       'text': 'Smart DNS replaced the retired Level3 resolvers with '
               'NextDNS.'},
      {'tag': 'IMPROVED',
       'text': 'Toolbox cards now span the full window width like Boost, so '
               'file counts are never truncated.'},
      {'tag': 'IMPROVED',
       'text': 'The accent swatches sit in a tight centred 2x4 grid - the '
               'wide gaps between columns are gone.'},
      {'tag': 'IMPROVED',
       'text': 'The interface was refreshed: seven pill tabs, a Drivers '
               'glyph, a gradient accent pill and softer 14px cards.'},
      {'tag': 'IMPROVED',
       'text': 'Settings offers seven start pages, so CloudPulse can open on '
               'any tab.'},
      {'tag': 'IMPROVED',
       'text': 'Deep CPU & RAM optimization: telemetry, ping, process scans '
               'and chart repaints pause when their tab is hidden or the '
               'window is in the tray; garbage collection and a working-set '
               'trim run after startup, tab switches and heavy scans; the '
               'stylesheet and icons are cached.'},
      {'tag': 'IMPROVED',
       'text': 'The Network optimizer card was reorganised into nine rows, '
               'each with its own toggle.'},
      # ------------------------- Fixed ------------------------------ #
      {'tag': 'FIXED',
       'text': 'Fixed the packet-count pills being squeezed to 40px, which '
               'clipped the 50 and 100 labels.'},
      {'tag': 'FIXED',
       'text': 'Toolbox content can no longer run wider than its viewport - '
               'rows shrink or wrap instead of clipping off the right edge.'},
      {'tag': 'FIXED',
       'text': 'Fixed the tab highlight staying lit after opening Settings.'},
      # ------------------------ Removed ----------------------------- #
      {'tag': 'REMOVED',
       'text': 'Removed the half-working game scanner and the old Health tab '
               '- Games is now an honest Coming Soon card.'},
      {'tag': 'REMOVED',
       'text': 'Removed Khabarovsk and Samara from the Russia & CIS radar.'},
      {'tag': 'REMOVED',
       'text': 'Removed duplicate IP:Port presets from the latency checker.'},
      {'tag': 'REMOVED',
       'text': 'Removed every hover tooltip - only the clickable info '
               'buttons remain.'},
      {'tag': 'REMOVED',
       'text': 'Removed the standalone Configuration Backup card from '
               'Settings.'}]},
 {'version': 'v1.5.2',
  'date': '05.12.2026',
  'badges': ['PUBLIC'],
  'title': 'New theme, deeper Boost libraries and a final layout fix',
  'items': [{'tag': 'NEW',
             'text': 'Added the Crimson Obsidian theme - deep charcoal black '
                     'with rich ruby-red accents - to Settings.'},
            {'tag': 'NEW',
             'text': 'Added the Kernel & Interrupt Latency Tuning library to '
                     'Low Latency: MSI interrupts for GPU/USB controllers, a '
                     'stable timer tick and fully responsive cores.'},
            {'tag': 'NEW',
             'text': 'Added the Quiet Background & Thermal Comfort library to '
                     'Chill: background search and telemetry pause, update '
                     'bandwidth is throttled and PCIe/USB use gentle power '
                     'saving.'},
            {'tag': 'NEW',
             'text': 'Added Disable Multi-Plane Overlay (MPO) to the GPU & '
                     'Frame Pacing library of Max FPS.'},
            {'tag': 'NEW',
             'text': 'Toolbox gained Rebuild Icon & Thumbnail Cache + Shell '
                     'Refresh, a one-click fix for blank or broken Explorer '
                     'icons.'},
            {'tag': 'NEW',
             'text': 'The Network Optimizer now applies nine real ping '
                     'optimizations: LSO and interrupt moderation off, TCP '
                     'auto-tuning/ECN tuning and UDP game-port priority with '
                     'Delivery Optimization P2P off joined the original six.'},
            {'tag': 'IMPROVED',
             'text': 'CPU % now comes from the native PerfOS_Processor '
                     'counter, the same kernel counter Task Manager displays, '
                     'and GPU telemetry is read directly from nvml.dll.'},
            {'tag': 'IMPROVED',
             'text': 'The packet-target and preset selectors on Network '
                     'ignore the mouse wheel - only a click changes them.'},
            {'tag': 'IMPROVED',
             'text': 'Controls stay in horizontal rows: power plans, repair '
                     'actions, flush buttons and the language / theme pickers '
                     'wrap naturally instead of stacking into tall columns.'},
            {'tag': 'FIXED',
             'text': 'Toolbox and Network no longer start scrolled under the '
                     'titlebar: identical outer margins and an explicit '
                     'scroll-to-top every time a page is shown.'},
            {'tag': 'FIXED',
             'text': 'Boost section titles wrap too, so every page now fits '
                     'the window width - no card is ever cut off '
                     'horizontally.'},
            {'tag': 'REMOVED',
             'text': 'Removed the basic Sound and Display settings buttons '
                     'from Windows Repair & Quick Actions.'}]},
 {'version': 'v1.5.1',
  'date': '05.12.2026',
  'badges': ['FIX'],
  'title': 'Task Manager parity, lighter app, cleaner toggles',
  'items': [{'tag': 'IMPROVED',
             'text': "CPU % is read on Task Manager's own 1-second window and "
                     'the CPU gauge shows the real boost clock instead of the '
                     'base frequency.'},
            {'tag': 'IMPROVED',
             'text': "GPU % follows Task Manager's method - the busiest "
                     'single engine instead of a sum - with nvidia-smi for '
                     'VRAM and temperature.'},
            {'tag': 'IMPROVED',
             'text': 'CloudPulse itself is much lighter: GPU, process and '
                     'temperature polling pause unless Monitor is visible, '
                     'ping slows down elsewhere and graphs stop repainting '
                     'off-tab.'},
            {'tag': 'IMPROVED',
             'text': 'Toggle switches are a crisp 44x22 pill with a subtle '
                     'border, one smooth animation and no glow artefacts.'},
            {'tag': 'FIXED',
             'text': 'Every description label expands and wraps, so no '
                     'setting text is clipped in any language.'},
            {'tag': 'REMOVED',
             'text': 'Removed the redundant selected/off badges next to the '
                     'Boost and Network toggles.'}]},
 {'version': 'v1.5.0',
  'date': '05.12.2026',
  'badges': ['PUBLIC'],
  'title': 'Visual and core UI overhaul - public release',
  'items': [{'tag': 'NEW',
             'text': 'New CloudPulse app icon - a centred cloud and pulse '
                     'mark in six sizes - used by the window, taskbar, tray '
                     'and the built exe.'},
            {'tag': 'NEW',
             'text': 'The whole interface is available in six languages: '
                     'Russian, English, German, French, Spanish and '
                     'Simplified Chinese.'},
            {'tag': 'NEW',
             'text': 'Boost shows only the sections of the selected profile, '
                     'and the network optimizations moved to their own '
                     'Network card.'},
            {'tag': 'NEW',
             'text': 'Network Optimizer & Anti-Lag card, a region-grouped '
                     'server radar, eight DNS providers, a power-plan '
                     'switcher and a live RAM optimizer in Toolbox.'},
            {'tag': 'IMPROVED',
             'text': 'Monitor shows large centred gauge values, full-width '
                     'gauges and a process inspector with labelled columns.'},
            {'tag': 'IMPROVED',
             'text': 'Settings gained two themes, three accent colours, a '
                     'drag-only opacity slider and a configuration backup '
                     'card.'},
            {'tag': 'FIXED',
             'text': 'Two PDH decoding bugs that could make CPU and GPU '
                     'readings zero were fixed.'},
            {'tag': 'REMOVED',
             'text': 'The redundant Custom profile, the Startup Manager, the '
                     'Power Timer and the PC specs card were removed.'}]},
 {'version': 'v1.4.0',
  'date': '05.12.2026',
  'badges': [],
  'title': 'Real-action audit, Task Manager parity, bundle overhaul',
  'items': [{'tag': 'NEW',
             'text': 'Administrator detection with a one-click Restart as '
                     'Administrator banner, and every row now reports Applied '
                     'or Requires Admin.'},
            {'tag': 'NEW',
             'text': 'Boost was rebuilt around real optimization bundles with '
                     'a help popover on each, and four more FPS tweaks were '
                     'added.'},
            {'tag': 'NEW',
             'text': 'Network tab: 1-click Gaming Network Boost, Smart DNS '
                     'Optimizer, stack repair and a 20-packet loss check.'},
            {'tag': 'IMPROVED',
             'text': 'Telemetry moved closer to Task Manager, and the Monitor '
                     'gauges and process cards were polished.'},
            {'tag': 'IMPROVED',
             'text': 'Updates became a release timeline with badges, dates '
                     'and tagged changes.'},
            {'tag': 'FIXED',
             'text': 'The empty network chart and header pill were removed, '
                     'and Restore Defaults now restarts disabled services.'}]},
 {'version': 'v1.3.0',
  'date': '05.12.2026',
  'badges': [],
  'title': 'Languages, help popovers, deeper profiles, polished UI',
  'items': [{'tag': 'NEW',
             'text': 'A localisation engine with Russian, English and German, '
                     'switchable live in Settings.'},
            {'tag': 'NEW',
             'text': 'Human-friendly help popovers on every tweak and '
                     'utility.'},
            {'tag': 'NEW',
             'text': 'Mini Mode was removed for a clean 980x660 window with a '
                     'Settings gear.'},
            {'tag': 'IMPROVED',
             'text': 'Five themes, four deep Max FPS optimizations and a '
                     'Monitor with four arc gauges.'},
            {'tag': 'IMPROVED',
             'text': 'Network got more servers and a DNS optimizer; Toolbox '
                     'got a cache breakdown, Explorer restart and health '
                     'check.'}]},
 {'version': 'v1.2.1',
  'date': '04.12.2026',
  'badges': ['FIX'],
  'title': 'Deep tweaks, Task Manager parity, Network Suite',
  'items': [{'tag': 'NEW',
             'text': 'Max FPS grew to ten real optimizations and the Network '
                     'Suite was introduced.'},
            {'tag': 'IMPROVED',
             'text': 'Monitor overhaul: Task Manager-style CPU and RAM '
                     'accuracy, arc gauges and a modern process list.'},
            {'tag': 'FIXED',
             'text': 'UI polish: refined spacing, borders, hover states and '
                     'smoother animations.'}]},
 {'version': 'v1.2.0',
  'date': '02.12.2026',
  'badges': [],
  'title': 'Profiles, accurate monitor, updates feed',
  'items': [{'tag': 'NEW',
             'text': 'Four customizable profiles with per-tweak toggles, an '
                     'Updates tab and a compact Settings gear.'},
            {'tag': 'IMPROVED',
             'text': 'More accurate CPU, RAM, GPU and network metrics with '
                     'smoother charts.'}]},
 {'version': 'v1.1.2',
  'date': '24.11.2026',
  'badges': [],
  'title': 'Five-tab rebuild, toolbox, safety hardening',
  'items': [{'tag': 'NEW',
             'text': 'The Boost / Monitor / Network / Toolbox / Settings '
                     'layout with pill tabs.'},
            {'tag': 'NEW',
             'text': 'Mini Mode, switchable themes, a tray icon and the Alt+G '
                     'hotkey.'},
            {'tag': 'IMPROVED',
             'text': 'Cache cleaner, startup manager, power countdown and '
                     'power-plan switcher.'}]},
 {'version': 'v1.0.0',
  'date': '01.11.2026',
  'badges': [],
  'title': 'Initial release',
  'items': [{'tag': 'NEW',
             'text': 'Basic boost toggles with reversible Apply and Restore.'},
            {'tag': 'NEW',
             'text': 'Live CPU, RAM and GPU telemetry with a simple ping '
                     'radar.'},
            {'tag': 'IMPROVED',
             'text': 'Read-only preview mode and a central safety guard.'}]}]

ROADMAP = [
    "Per-game profile auto-detect (optional, safe).",
    "More NIC/latency diagnostics (read-only).",
    "Exportable benchmark reports.",
]


class ReleaseBlock(QFrame):
    """Expandable release-timeline card: badges, date, tagged changelog."""

    def __init__(self, release: dict, expanded: bool = False,
                 parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("cardAlt")
        self._expanded = expanded
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 9, 12, 9)
        root.setSpacing(4)

        header = QHBoxLayout()
        header.setSpacing(8)
        self.arrow = QLabel("▾" if expanded else "▸")
        self.arrow.setFixedWidth(14)
        self.arrow.setStyleSheet(
            f"color: {theme.accent()}; font-size: 11pt; font-weight: 700;")
        header.addWidget(self.arrow, alignment=Qt.AlignmentFlag.AlignTop)

        col = QVBoxLayout()
        col.setSpacing(3)
        title_row = QHBoxLayout()
        title_row.setSpacing(6)
        ver = QLabel(release["version"])
        ver.setStyleSheet(
            f"color: {theme.TEXT}; font-size: 10pt; font-weight: 800;")
        title_row.addWidget(ver)
        # version badges: LATEST / BETA PREP / FIX
        for badge in release.get("badges", []):
            chip = Chip(i18n.tr(str(badge)),
                        _BADGE_TONES.get(str(badge)))
            i18n.bind(chip, str(badge))
            title_row.addWidget(chip,
                                alignment=Qt.AlignmentFlag.AlignVCenter)
        title_row.addStretch(1)
        col.addLayout(title_row)

        meta_row = QHBoxLayout()
        meta_row.setSpacing(8)
        date = QLabel(str(release.get("date", "")))
        date.setStyleSheet(
            f"color: {theme.TEXT_FAINT}; font-size: 8pt;")
        meta_row.addWidget(date)
        title = QLabel(str(release.get("title", "")))
        title.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 8.5pt;")
        title.setWordWrap(True)
        i18n.bind(title, str(release.get("title", "")))
        title.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        meta_row.addWidget(title, 1)
        col.addLayout(meta_row)
        header.addLayout(col, 1)

        self.btn = QPushButton(i18n.tr("Hide") if expanded
                               else i18n.tr("Open"))
        self.btn.setObjectName("ghost")
        self.btn.setMinimumWidth(110)
        self.btn.clicked.connect(self.toggle)
        header.addWidget(self.btn, alignment=Qt.AlignmentFlag.AlignTop)
        root.addLayout(header)

        self._release = release
        self._body_built = False
        self.body = QWidget()
        self._body_layout = QVBoxLayout(self.body)
        self._body_layout.setContentsMargins(22, 6, 0, 2)
        self._body_layout.setSpacing(4)
        if expanded:
            self._build_body()
        root.addWidget(self.body)

        self._anim = QPropertyAnimation(self.body, b"maximumHeight", self)
        self._anim.setDuration(180)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.body.setVisible(expanded)
        self.body.setMaximumHeight(16777215 if expanded else 0)

    def _build_body(self) -> None:
        """Create the changelog rows on first expansion (startup speed).

        Collapsed releases keep only their header, so opening the Updates
        tab builds a handful of widgets instead of hundreds.
        """
        if self._body_built:
            return
        self._body_built = True
        for item in sorted(
                self._release["items"],
                key=lambda it: _TAG_RANK.get(
                    str(it.get("tag")) if isinstance(it, dict) else "",
                    1)):
            # v1.4.0: entries are {tag, text} dicts; plain strings still work
            if isinstance(item, dict):
                tag = str(item.get("tag") or "IMPROVED")
                text = str(item.get("text") or "")
            else:
                tag, text = "IMPROVED", str(item)
            line = QHBoxLayout()
            line.setSpacing(8)
            tag_label, tag_tone = _ITEM_TAGS.get(tag, (tag, "accent"))
            tag_chip = Chip(i18n.tr(tag_label), tag_tone)
            i18n.bind(tag_chip, tag_label)
            tag_chip.setMinimumWidth(96)
            line.addWidget(tag_chip, 0, Qt.AlignmentFlag.AlignTop)
            label = QLabel(text)
            i18n.bind(label, text)
            label.setWordWrap(True)
            label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
            label.setStyleSheet(
                f"color: {theme.TEXT_DIM}; font-size: 8.5pt;")
            line.addWidget(label, 1)
            self._body_layout.addLayout(line)

    def toggle(self) -> None:
        self._expanded = not self._expanded
        self.arrow.setText("▾" if self._expanded else "▸")
        self.btn.setText(i18n.tr("Hide") if self._expanded
                         else i18n.tr("Open"))
        target = 16777215 if self._expanded else 0
        if self._expanded:
            self._build_body()
            self.body.setVisible(True)
        self._anim.stop()
        self._anim.setStartValue(self.body.maximumHeight())
        self._anim.setEndValue(target)
        try:
            self._anim.finished.disconnect()
        except TypeError:
            pass
        if not self._expanded:
            self._anim.finished.connect(lambda: self.body.setVisible(False))
        self._anim.start()


class UpdatesPage(QWidget):
    """Release timeline / roadmap / local update check."""

    def __init__(self, cfg: config.ConfigStore, parent=None) -> None:
        super().__init__(parent)
        self.cfg = cfg

        outer = QVBoxLayout(self)
        outer.setContentsMargins(4, 2, 12, 0)
        outer.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        body = QWidget()
        scroll.setWidget(body)
        outer.addWidget(scroll, stretch=1)

        layout = QVBoxLayout(body)
        layout.setContentsMargins(4, 16, 12, 16)
        layout.setSpacing(14)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        h1 = QLabel("Updates & News")
        h1.setObjectName("h1")
        i18n.bind(h1, "Updates & News")
        sub = QLabel("Release notes, roadmap, and a safe local update check.")
        sub.setObjectName("dim")
        sub.setWordWrap(True)
        sub.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(sub, "Release notes, roadmap, and a safe local update check.")
        titles.addWidget(h1)
        titles.addWidget(sub)
        header.addLayout(titles)
        header.addStretch(1)
        layout.addLayout(header)

        check_card = SectionCard("VERSION / UPDATE CHECK")
        i18n.bind(check_card.title_label, "VERSION / UPDATE CHECK")
        row = QHBoxLayout()
        row.setSpacing(10)
        self.status_label = QLabel(self._status_text())
        self.status_label.setObjectName("h3")
        self.status_label.setWordWrap(True)
        self.status_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        row.addWidget(self.status_label, stretch=1)
        self.btn_check = QPushButton(i18n.tr("Check for Updates"))
        self.btn_check.setObjectName("primary")
        self.btn_check.clicked.connect(self._check_updates)
        row.addWidget(self.btn_check, alignment=Qt.AlignmentFlag.AlignTop)
        check_card.body.addLayout(row)
        self.detail_label = QLabel(
            "Read-only check: compares this build with a local update "
            "manifest (update_manifest.json) when present. No downloads.")
        self.detail_label.setObjectName("faint")
        self.detail_label.setWordWrap(True)
        self.detail_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.detail_label, self.detail_label.text())
        check_card.body.addWidget(self.detail_label)
        layout.addWidget(check_card)

        notes_card = SectionCard("RELEASE TIMELINE")
        i18n.bind(notes_card.title_label, "RELEASE TIMELINE")
        notes_card.add_header_right(InfoButton(
            "Release timeline",
            "Every release with its full date and what changed in it. "
            "Open a version to read the notes; the newest release is open "
            "by default.",
            "safe"))
        notes_layout = QVBoxLayout()
        notes_layout.setSpacing(8)
        self.release_blocks: list[ReleaseBlock] = []
        for index, release in enumerate(RELEASE_NOTES):
            block = ReleaseBlock(release, expanded=index == 0)
            self.release_blocks.append(block)
            notes_layout.addWidget(block)
        notes_card.body.addLayout(notes_layout)
        layout.addWidget(notes_card)

        road = SectionCard("ROADMAP")
        i18n.bind(road.title_label, "ROADMAP")
        road_layout = QVBoxLayout()
        road_layout.setSpacing(4)
        for item in ROADMAP:
            row = QHBoxLayout()
            row.setSpacing(6)
            dot = QLabel("•")
            dot.setStyleSheet(
                f"color: {theme.accent()}; font-size: 9pt; font-weight: 700;")
            row.addWidget(dot, 0, Qt.AlignmentFlag.AlignTop)
            label = QLabel()
            i18n.bind(label, item)
            label.setWordWrap(True)
            label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
            label.setStyleSheet(
                f"color: {theme.TEXT_DIM}; font-size: 9pt;")
            row.addWidget(label, 1)
            road_layout.addLayout(row)
        road.body.addLayout(road_layout)
        layout.addWidget(road)
        layout.addStretch(1)

    def _status_text(self) -> str:
        ver = str(self.cfg.get("app.version", "2.0.2"))
        return i18n.tr("Installed version: v{ver}").format(ver=ver)

    def _check_updates(self) -> None:
        ver = str(self.cfg.get("app.version", "2.0.2"))
        manifest = Path(self.cfg.app_dir) / "update_manifest.json"
        try:
            if not manifest.exists():
                self.status_label.setText(
                    i18n.tr("You're up to date (v{ver}).").format(ver=ver))
                self.detail_label.setText(i18n.tr(
                    "No local update manifest found (update_manifest.json). "
                    "This build is current for local/offline use."))
                return
            data = json.loads(manifest.read_text(encoding="utf-8-sig"))
            latest = str(data.get("latest_version")
                         or data.get("version") or ver)
            notes = str(data.get("notes") or "")
            if latest.lstrip("v") == ver.lstrip("v"):
                self.status_label.setText(
                    i18n.tr("You're up to date (v{ver}).").format(ver=ver))
                self.detail_label.setText(
                    notes or i18n.tr("Local manifest matches this version."))
            else:
                self.status_label.setText(i18n.tr(
                    "Update available: v{latest} (installed v{ver})").format(
                        latest=latest, ver=ver))
                self.detail_label.setText(notes or i18n.tr(
                    "A newer version is listed in update_manifest.json."))
        except Exception as exc:  # noqa: BLE001
            log.warning("update check failed: %s", exc)
            self.status_label.setText(
                i18n.tr("Installed version: v{ver}").format(ver=ver))
            self.detail_label.setText(i18n.tr(
                "Update check could not read the local manifest. "
                "No changes were made."))

    def refresh_theme(self) -> None:
        self.update()

