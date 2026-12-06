"""Toolbox tab (v1.5.0): cache cleaner, power plans, RAM optimizer and
Windows repair actions.

* **Cache Cleaner** - scans %TEMP%, DirectX / NVIDIA shader caches, GPU
  driver caches, browser/WebView2 caches, Windows Update & temp logs and
  the Recycle Bin (read-only sizes); ``Clean Selected`` is a gated
  mutation (whitelisted paths only).
* **Power Plan Switcher** - 1-click Balanced / High Performance /
  Ultimate Performance (gated by ``require_live``).
* **RAM Optimizer** - live used / free / cached memory with a 1-click
  Free Memory action (working-set trim + standby purge, gated).
* **Windows Repair & Quick Actions** - restart Explorer, clear the update
  cache, flush DNS + Winsock, clear shader caches, restart the audio
  service, rebuild the icon/thumbnail cache, resync the system clock and
  DISM/SFC health check plus control-panel shortcuts.

Startup Manager, the Power Countdown timer and the PC specs card were
removed in v1.5.0. Everything degrades gracefully in ``--preview``:
scans and live RAM stats still work, mutations show the read-only info
dialog.
"""

from __future__ import annotations

import logging

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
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

from core import config, power_plans, repair, safety
from core.tweaks import cleanup
from ui import dialogs, theme
from ui.widgets.cards import Chip, SectionCard, ValueBar
from ui.widgets.flow import FlowLayout
from ui.widgets.info import InfoButton
from ui.widgets.wraplabel import WrapLabel
from ui.safe import guarded
from utils import i18n
from utils.elevation import AdminBanner, needs_banner
from utils.win_utils import is_admin, run_hidden

log = logging.getLogger(__name__)

_NO_WINDOW = 0x08000000


def _system_cache_gb(mem) -> float:
    """Windows 'cached' memory in GB (psutil reports 0 on Windows)."""
    try:
        import ctypes
        from ctypes import wintypes

        class _PerfInfo(ctypes.Structure):
            _fields_ = [
                ("cb", wintypes.DWORD),
                ("CommitTotal", ctypes.c_size_t),
                ("CommitLimit", ctypes.c_size_t),
                ("CommitPeak", ctypes.c_size_t),
                ("PhysicalTotal", ctypes.c_size_t),
                ("PhysicalAvailable", ctypes.c_size_t),
                ("SystemCache", ctypes.c_size_t),
                ("KernelTotal", ctypes.c_size_t),
                ("KernelPaged", ctypes.c_size_t),
                ("KernelNonpaged", ctypes.c_size_t),
                ("PageSize", ctypes.c_size_t),
                ("HandleCount", wintypes.DWORD),
                ("ProcessCount", wintypes.DWORD),
                ("ThreadCount", wintypes.DWORD),
            ]

        info = _PerfInfo()
        info.cb = ctypes.sizeof(_PerfInfo)
        if ctypes.windll.psapi.GetPerformanceInfo(ctypes.byref(info), info.cb):
            return info.SystemCache * info.PageSize / (1024 ** 3)
    except Exception:  # noqa: BLE001
        log.debug("GetPerformanceInfo failed", exc_info=True)
    return float(getattr(mem, "cached", 0) or 0) / (1024 ** 3)

_PLAN_LABELS = {
    "balanced": "Balanced",
    "high": "High Performance",
    "ultimate": "Ultimate Performance",
}


class ToolboxPage(QWidget):
    """Cleaner · Power plans · RAM · Repair."""

    scans_finished = pyqtSignal()  # a cache scan / clean just finished

    def __init__(self, cfg: config.ConfigStore, parent=None) -> None:
        super().__init__(parent)
        self.cfg = cfg

        outer = QVBoxLayout(self)
        # same frame insets as the Boost dashboard page - the toolbox must
        # not sit flush against the titlebar / window frame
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
        h1 = QLabel("Toolbox")
        h1.setObjectName("h1")
        i18n.bind(h1, "Toolbox")
        self.sub_label = QLabel(
            "Cache cleaner, power plans, memory optimizer and repair - "
            "scans are read-only.")
        self.sub_label.setObjectName("dim")
        self.sub_label.setWordWrap(True)
        self.sub_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.sub_label, "Cache cleaner, power plans, memory "
                                  "optimizer and repair - scans are "
                                  "read-only.")
        titles.addWidget(h1)
        titles.addWidget(self.sub_label)
        header.addLayout(titles)
        header.addStretch(1)
        layout.addLayout(header)

        # 1-click elevation banner (live mode without UAC only)
        self.admin_banner = AdminBanner()
        self.admin_banner.setVisible(needs_banner(safety.is_preview()))
        self.admin_banner.restart_requested.connect(self._restart_elevated)
        layout.addWidget(self.admin_banner)

        # ================= cleaner ====================================== #
        clean_card = SectionCard("CACHE CLEANER")
        i18n.bind(clean_card.title_label, "CACHE CLEANER")
        clean_card.add_header_right(InfoButton(
            "Cache cleaner",
            "Scans temporary files, DirectX/NVIDIA/AMD shader caches, GPU "
            "driver caches, browser caches, Windows update leftovers and "
            "the Recycle Bin. Cleaning deletes only these whitelisted "
            "folders - never your documents. Caches rebuild automatically, "
            "so this is safe and reversible in practice.",
            "reversible"))
        self.clean_card = clean_card
        clean_note = QLabel(
            "Sizes are scanned read-only. Only whitelisted caches are "
            "touched (temp files, shader/GPU/browser caches, update logs, "
            "Recycle Bin).")
        clean_note.setObjectName("faint")
        clean_note.setWordWrap(True)
        clean_note.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(clean_note, clean_note.text())
        clean_card.body.addWidget(clean_note)

        self.clean_rows: dict[str, tuple[QLabel, QLabel, Chip]] = {}
        self.clean_parts: dict[str, QLabel] = {}
        self.clean_vars: dict[str, bool] = {}
        for key, label, _paths in cleanup.TARGETS:
            row = QHBoxLayout()
            row.setSpacing(8)
            check = QPushButton("☐")
            check.setCheckable(True)
            check.setFixedSize(26, 20)
            check.setStyleSheet("padding: 0px; font-size: 10pt;")
            check.toggled.connect(
                lambda on, k=key: self.clean_vars.__setitem__(k, on))
            check.setChecked(True)
            name_col = QVBoxLayout()
            name_col.setSpacing(1)
            name = WrapLabel(label)
            name.setStyleSheet(f"color: {theme.TEXT}; font-size: 9pt;")
            i18n.bind(name, label)
            part = WrapLabel("")
            part.setStyleSheet(
                f"color: {theme.TEXT_FAINT}; font-size: 7.5pt;")
            name_col.addWidget(name)
            name_col.addWidget(part)
            size = QLabel("—")
            size.setStyleSheet(
                f"color: {theme.TEXT_DIM}; font-size: 8.5pt; "
                'font-family:"Consolas","Cascadia Mono",monospace;')
            status = Chip(i18n.tr("scanning…"), None)
            row.addWidget(check, 0, Qt.AlignmentFlag.AlignTop)
            row.addLayout(name_col, 1)
            row.addWidget(size)
            row.addWidget(status)
            clean_card.body.addLayout(row)
            self.clean_rows[key] = (size, status, check)
            self.clean_parts[key] = part

        clean_actions = QHBoxLayout()
        clean_actions.setSpacing(10)
        self.btn_scan = QPushButton("  " + i18n.tr("Scan sizes") + "  ")
        self.btn_scan.setObjectName("ghost")
        self.btn_scan.clicked.connect(self._scan_caches)
        self.btn_clean = QPushButton("  " + i18n.tr("Clean Selected") + "  ")
        self.btn_clean.setObjectName("primary")
        self.btn_clean.clicked.connect(self._clean_selected)
        clean_actions.addWidget(self.btn_scan)
        clean_actions.addWidget(self.btn_clean)
        clean_actions.addStretch(1)
        clean_card.body.addLayout(clean_actions)
        self.clean_status = WrapLabel("")
        self.clean_status.setObjectName("faint")
        clean_card.body.addWidget(self.clean_status)
        layout.addWidget(clean_card)
        self._scan_queued = False

        # ================= power plan switcher ========================== #
        plan_card = SectionCard("WINDOWS POWER PLAN")
        i18n.bind(plan_card.title_label, "WINDOWS POWER PLAN")
        plan_card.add_header_right(InfoButton(
            "Power plan",
            "Switches Windows between Balanced, High Performance and "
            "Ultimate Performance in one click. A faster plan keeps the CPU "
            "at higher clocks for games; Balanced saves power and heat. "
            "Every switch is recorded so Restore Defaults on the Boost tab "
            "can put the old plan back (locked in --preview).",
            "power"))
        self.plan_card = plan_card
        plan_host = QWidget()
        plan_flow = FlowLayout(plan_host, 0, 10, 8)
        self._plan_buttons: dict[str, QPushButton] = {}
        for pref, label in (("balanced", "Balanced"),
                            ("high", "High Performance"),
                            ("ultimate", "Ultimate Performance")):
            btn = QPushButton(i18n.tr(label))
            btn.setObjectName("ghost")
            btn.clicked.connect(
                lambda _=False, p=pref: self._switch_plan(p))
            self._plan_buttons[pref] = btn
            plan_flow.addWidget(btn)
        plan_card.body.addWidget(plan_host)
        self.plan_status = QLabel("")
        self.plan_status.setObjectName("faint")
        self.plan_status.setWordWrap(True)
        self.plan_status.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        plan_card.body.addWidget(self.plan_status)
        layout.addWidget(plan_card)
        self._refresh_plan_status()

        # ================= RAM optimizer ================================ #
        ram_card = SectionCard("RAM OPTIMIZER")
        i18n.bind(ram_card.title_label, "RAM OPTIMIZER")
        ram_card.add_header_right(InfoButton(
            "RAM optimizer",
            "Shows how much memory is in use, free and cached right now. "
            "Free Memory trims idle app working sets and clears the "
            "standby (cached) list, so Windows hands RAM back to your "
            "games. It is a real system action, so it is locked in "
            "--preview.",
            "reversible"))
        self.ram_card = ram_card
        self.ram_headline = WrapLabel("--")
        self.ram_headline.setObjectName("h2")
        self.ram_headline.setStyleSheet(
            f"color: {theme.TEXT}; font-size: 14pt; font-weight: 700;")
        ram_card.body.addWidget(self.ram_headline)
        self.ram_bar = ValueBar(8)
        ram_card.body.addWidget(self.ram_bar)
        self.ram_detail = QLabel("--")
        self.ram_detail.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 9pt;")
        self.ram_detail.setWordWrap(True)
        self.ram_detail.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        ram_card.body.addWidget(self.ram_detail)
        ram_actions = QHBoxLayout()
        ram_actions.setSpacing(10)
        self.btn_ram_free = QPushButton(
            "  " + i18n.tr("Free Memory") + "  ")
        self.btn_ram_free.setObjectName("primary")
        self.btn_ram_free.clicked.connect(self._free_ram)
        self.ram_status = QLabel("")
        self.ram_status.setObjectName("faint")
        self.ram_status.setWordWrap(True)
        self.ram_status.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        ram_actions.addWidget(self.btn_ram_free)
        ram_actions.addWidget(self.ram_status, 1)
        ram_card.body.addLayout(ram_actions)
        layout.addWidget(ram_card)

        self._ram_timer = QTimer(self)
        self._ram_timer.setInterval(2000)
        self._ram_timer.timeout.connect(self._update_ram)
        # started on first show, stopped on hide/shutdown - never run while
        # the page is off-screen (idle polling waste)
        self._ram_timer_started = False
        self._update_ram()

        # ================= windows repair ================================ #
        repair_card = SectionCard("WINDOWS REPAIR & QUICK ACTIONS")
        i18n.bind(repair_card.title_label, "WINDOWS REPAIR & QUICK ACTIONS")
        repair_card.add_header_right(InfoButton(
            "Windows repair",
            "Quick fixes for common Windows annoyances: restart Explorer "
            "(taskbar/desktop glitches), clear the Windows Update download "
            "cache, flush DNS + reset Winsock, clear shader caches, "
            "restart the audio service, rebuild the icon/thumbnail cache, "
            "run a read-only DISM/SFC health check and open the Network "
            "control panel. The actions change the system, so they are "
            "locked in --preview; the health check is read-only.",
            "reversible"))
        self.repair_card = repair_card
        repair_note = QLabel(
            "The quick actions are real changes (locked in --preview). "
            "The health check is read-only.")
        repair_note.setObjectName("faint")
        repair_note.setWordWrap(True)
        repair_note.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(repair_note, repair_note.text())
        repair_card.body.addWidget(repair_note)

        # one action per row: every label stays fully readable at any width
        self.btn_restart_explorer = QPushButton(i18n.tr("Restart Explorer"))
        self.btn_restart_explorer.clicked.connect(self._restart_explorer)
        self.btn_clear_updates = QPushButton(
            i18n.tr("Clear Windows Update Cache"))
        self.btn_clear_updates.clicked.connect(self._clear_update_cache)
        self.btn_health = QPushButton(
            i18n.tr("System Health Check (DISM / SFC)"))
        self.btn_health.clicked.connect(self._health_check)
        self.btn_flush_winsock = QPushButton(
            i18n.tr("Flush DNS & Winsock Reset"))
        self.btn_flush_winsock.clicked.connect(self._flush_winsock)
        self.btn_shader_clear = QPushButton(
            i18n.tr("Clear DirectX/GPU Shader Cache"))
        self.btn_shader_clear.clicked.connect(self._clear_shader_cache)
        self.btn_audio_reset = QPushButton(
            i18n.tr("Reset Windows Audio Service"))
        self.btn_audio_reset.clicked.connect(self._reset_audio)
        self.btn_icon_cache = QPushButton(
            i18n.tr("Rebuild Icon & Thumbnail Cache + Shell Refresh"))
        self.btn_icon_cache.clicked.connect(self._rebuild_icon_cache)
        self.btn_time_sync = QPushButton(
            i18n.tr("Resync System Clock (Windows Time)"))
        self.btn_time_sync.clicked.connect(self._resync_time)
        repair_host = QWidget()
        repair_flow = FlowLayout(repair_host, 0, 10, 8)
        for button in (self.btn_restart_explorer, self.btn_clear_updates,
                       self.btn_health, self.btn_flush_winsock,
                       self.btn_shader_clear, self.btn_audio_reset,
                       self.btn_icon_cache, self.btn_time_sync):
            button.setObjectName("ghost")
            repair_flow.addWidget(button)
        repair_card.body.addWidget(repair_host)

        panel_row = QHBoxLayout()
        panel_row.setSpacing(10)
        self.btn_network_panel = QPushButton(i18n.tr("Network connections"))
        self.btn_network_panel.setObjectName("ghost")
        self.btn_network_panel.clicked.connect(
            lambda: repair.open_control_panel("network"))
        panel_row.addWidget(self.btn_network_panel)
        panel_row.addStretch(1)
        repair_card.body.addLayout(panel_row)

        self.repair_status = QLabel("")
        self.repair_status.setObjectName("faint")
        self.repair_status.setWordWrap(True)
        self.repair_status.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        repair_card.body.addWidget(self.repair_status)
        self.health_output = QLabel("")
        self.health_output.setObjectName("faint")
        self.health_output.setWordWrap(True)
        self.health_output.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self.health_output.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse)
        repair_card.body.addWidget(self.health_output)
        layout.addWidget(repair_card)

        layout.addStretch(1)

        if safety.is_preview():
            self.btn_clean.setText("  " + i18n.tr("Clean Selected") + "  ")

        # defer the slow read-only work until the page is first shown
        self._started = False

        # Full-width cards exactly like Boost: an Expanding policy plus the
        # scroll area's own widgetResizable stretch (no width cap here).
        for card in self.findChildren(SectionCard):
            card.setSizePolicy(QSizePolicy.Policy.Expanding,
                               QSizePolicy.Policy.Preferred)

    # ------------------------------------------------------------------ #
    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        # never inherit a stale scroll offset: pin the page to its top
        self._arm_scroll_pin()
        if not self._ram_timer_started:
            self._ram_timer_started = True
            self._ram_timer.start()
        if self._started:
            return
        self._started = True
        self._scan_caches()

    def hideEvent(self, event) -> None:  # noqa: N802
        super().hideEvent(event)
        if self._ram_timer_started:
            self._ram_timer.stop()
            self._ram_timer_started = False

    def _scroll_bar(self):
        scroll = getattr(self, "_scroll", None)
        if scroll is None:
            from PyQt6.QtWidgets import QScrollArea

            scroll = self.findChild(QScrollArea)
        return scroll.verticalScrollBar() if scroll is not None else None

    def _pin_scroll_top(self) -> None:
        """Always show the first card from the very top - never scrolled."""
        bar = self._scroll_bar()
        if bar is None:
            return
        try:
            bar.setValue(0)
        except Exception:  # noqa: BLE001 - scrollbar may not be ready yet
            return

    def _arm_scroll_pin(self) -> None:
        """Reset the scroll offset once the layout has settled.

        The first scan adds rows, wrapping layouts reflow and a pending
        focus scroll must not leave the page mid-scroll - otherwise the top
        border of the first card clips under the frame.
        """
        from PyQt6.QtCore import QTimer

        QTimer.singleShot(0, self._pin_scroll_top)
        QTimer.singleShot(80, self._pin_scroll_top)

    # ------------------------------------------------------------------ #
    # cleaner
    # ------------------------------------------------------------------ #
    def _scan_caches(self) -> None:
        if getattr(self, "_scan_worker", None) is not None:
            return
        self.clean_status.setText(i18n.tr("scanning sizes…"))
        self.btn_scan.setEnabled(False)
        worker = dialogs.JobWorker(cleanup.scan, self)
        worker.done.connect(self._on_scan_done)
        worker.finished.connect(self._on_scan_worker_finished)
        self._scan_worker = worker
        worker.start()

    def _on_scan_worker_finished(self) -> None:
        worker = getattr(self, "_scan_worker", None)
        self._scan_worker = None
        if worker is not None:
            worker.deleteLater()

    def _on_scan_done(self, result: object) -> None:
        self.btn_scan.setEnabled(True)
        self.scans_finished.emit()
        if not isinstance(result, list):
            self.clean_status.setText(
                f"scan failed: {result.get('error', '') if isinstance(result, dict) else ''}")
            return
        total_mb = 0.0
        by_key = {t.key: t for t in result}
        for key, (size_label, status, _check) in self.clean_rows.items():
            target = by_key.get(key)
            if target is None:
                size_label.setText("—")
                status.setText(i18n.tr("n/a"))
                status.set_tone(None)
                continue
            mb = float(target.bytes or 0) / (1024 * 1024)
            total_mb += mb
            size_label.setText(
                i18n.tr("{mb} MB · {n} files").format(
                    mb=f"{mb:.1f}", n=f"{target.files:,}"))
            parts = getattr(target, "parts", []) or []
            shown = []
            for path_label, part_bytes, part_files in parts[:3]:
                if part_files:
                    # "Recycle Bin" is a translatable label, real paths are
                    # not keys and pass through unchanged
                    shown.append(
                        f"{i18n.tr(path_label)}  "
                        f"{part_bytes / (1024 * 1024):.1f} MB")
            self.clean_parts[key].setText("  ·  ".join(shown))
            if target.exists and mb > 0:
                status.setText(i18n.tr("cleanable"))
                status.set_tone("accent")
            else:
                status.setText(i18n.tr("empty"))
                status.set_tone(None)
        self.clean_status.setText(
            i18n.tr("total reclaimable ≈ {mb} MB").format(mb=f"{total_mb:.1f}"))

    def _clean_selected(self) -> None:
        if safety.is_preview():
            dialogs.preview_info(self, "Clean Selected")
            return
        keys = [k for k, on in self.clean_vars.items() if on]
        if not keys:
            self.clean_status.setText(i18n.tr("no targets selected"))
            return
        if not dialogs.confirm_apply(
                self, "Clean Selected",
                [f"Delete files under: {label}"
                 for key, label, _ in cleanup.TARGETS if key in keys],
                is_admin()):
            return
        self.clean_status.setText(i18n.tr("cleaning…"))
        self.btn_clean.setEnabled(False)

        def work() -> list:
            state = self.cfg.load_state()
            results = cleanup.clean(keys, state)
            self.cfg.save_state(state)
            return results

        worker = dialogs.JobWorker(work, self)
        worker.done.connect(self._on_clean_done)
        worker.finished.connect(self._on_clean_worker_finished)
        self._clean_worker = worker
        worker.start()

    def _on_clean_worker_finished(self) -> None:
        worker = getattr(self, "_clean_worker", None)
        self._clean_worker = None
        if worker is not None:
            worker.deleteLater()

    def _on_clean_done(self, result: object) -> None:
        self.btn_clean.setEnabled(True)
        self.scans_finished.emit()
        if isinstance(result, dict):
            if "blocked" in result:
                dialogs.preview_info(self, "Clean Selected")
            else:
                self.clean_status.setText(
                    f"✗ {result.get('error', 'failed')}")
            return
        if isinstance(result, list):
            ok = [r for r in result if r.ok and not r.skipped]
            failed = [r for r in result if not r.ok and not r.skipped]
            self.clean_status.setText(
                f"✓ cleaned {len(ok)} target(s)"
                + (f"  ·  {len(failed)} failed" if failed else ""))
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(400, self._scan_caches)
            return
        self.clean_status.setText(i18n.tr("clean failed"))

    # ------------------------------------------------------------------ #
    # power plans
    # ------------------------------------------------------------------ #
    def _refresh_plan_status(self) -> None:
        try:
            active = power_plans.active_guid()
            guids = power_plans.available_guids()
        except Exception as exc:  # noqa: BLE001
            self.plan_status.setText(f"✗ {exc}")
            return
        names = {guid: name for guid, name in guids}
        active_name = names.get(active or "", "?")
        self.plan_status.setText(
            i18n.tr("Active plan: {name}").format(name=active_name))

    def _switch_plan(self, pref: str) -> None:
        if safety.is_preview():
            dialogs.preview_info(self, "Power plan switch")
            return
        guid = power_plans.desired_guid(pref)
        if not guid:
            self.plan_status.setText(i18n.tr("No plan selected."))
            return
        try:
            installed = {g for g, _n in power_plans.available_guids()}
        except Exception:  # noqa: BLE001
            installed = set()
        if installed and guid not in installed:
            self.plan_status.setText(
                i18n.tr("This power plan is not installed on this PC."))
            return
        if not dialogs.confirm_apply(
                self, "Power plan switch",
                [f"Switch Windows to the “{_PLAN_LABELS[pref]}” plan"],
                is_admin()):
            return

        def work() -> list:
            state = self.cfg.load_state()
            results = power_plans.set_plan(str(guid), state)
            self.cfg.save_state(state)
            return results

        worker = dialogs.JobWorker(work, self)
        worker.done.connect(self._on_plan_done)
        worker.finished.connect(self._on_plan_worker_finished)
        self._plan_worker = worker
        worker.start()

    def _on_plan_worker_finished(self) -> None:
        worker = getattr(self, "_plan_worker", None)
        self._plan_worker = None
        if worker is not None:
            worker.deleteLater()

    def _on_plan_done(self, result: object) -> None:
        if isinstance(result, dict):
            if "blocked" in result:
                dialogs.preview_info(self, "Power plan switch")
            else:
                self.plan_status.setText(f"✗ {result.get('error', 'failed')}")
            self._refresh_plan_status()
            return
        if isinstance(result, list):
            ok = all(r.ok or r.skipped for r in result)
            first = result[0].message if result else ""
            self.plan_status.setText(("✓ " if ok else "✗ ") + first)
        self._refresh_plan_status()

    # ------------------------------------------------------------------ #
    # hardware & OS specs
    # ------------------------------------------------------------------ #
    # ------------------------------------------------------------------ #
    # RAM optimizer
    # ------------------------------------------------------------------ #
    @guarded
    def _update_ram(self) -> None:
        try:
            import psutil
            mem = psutil.virtual_memory()
        except Exception:  # noqa: BLE001
            return
        total = mem.total / (1024 ** 3)
        available = mem.available / (1024 ** 3)
        used = total - available
        cached = _system_cache_gb(mem)
        pct = (used / total * 100.0) if total else 0.0
        self.ram_headline.setText(
            i18n.tr("{used} GB used of {total} GB ({pct}%)").format(
                used=f"{used:.1f}", total=f"{total:.1f}", pct=f"{pct:.0f}"))
        self.ram_bar.set_color(theme.WARN if pct >= 85 else theme.series_colors()[2])
        self.ram_bar.value = pct
        self.ram_detail.setText(
            i18n.tr("Free: {free} GB   ·   Cached/standby: {cached} GB").format(
                free=f"{available:.1f}", cached=f"{cached:.1f}"))

    def _free_ram(self) -> None:
        if safety.is_preview():
            dialogs.preview_info(self, "Free Memory")
            return
        if not dialogs.confirm_apply(
                self, "Free Memory",
                ["Trim idle app working sets",
                 "Clear the standby (cached) memory list"],
                is_admin()):
            return
        self.btn_ram_free.setEnabled(False)
        self.ram_status.setText(i18n.tr("Freeing memory…"))

        def work() -> list:
            from core.tweaks import memory
            state = self.cfg.load_state()
            results = memory.apply(
                state,
                min_mb=int(self.cfg.get("tweaks.ram_clean_min_mb", 64)),
                max_targets=int(
                    self.cfg.get("tweaks.ram_clean_max_targets", 24)))
            self.cfg.save_state(state)
            return results

        worker = dialogs.JobWorker(work, self)
        worker.done.connect(self._on_ram_done)
        worker.finished.connect(worker.deleteLater)
        self._ram_worker = worker
        worker.start()

    def _on_ram_done(self, result: object) -> None:
        self.btn_ram_free.setEnabled(True)
        self._ram_worker = None
        if isinstance(result, dict):
            if "blocked" in result:
                dialogs.preview_info(self, "Free Memory")
                self.ram_status.setText("")
            else:
                self.ram_status.setText(f"✗ {result.get('error', 'failed')}")
            return
        if isinstance(result, list) and result:
            self.ram_status.setText(
                ("✓ " if result[0].ok else "✗ ") + result[0].message)
        self._update_ram()

    # ------------------------------------------------------------------ #
    # windows repair
    # ------------------------------------------------------------------ #
    def _run_repair(self, label: str, fn) -> None:
        if safety.is_preview():
            dialogs.preview_info(self, label)
            return
        if not dialogs.confirm_apply(self, label, [i18n.tr(label)],
                                     is_admin()):
            return
        self.repair_status.setText(i18n.tr("Running {action}…").format(
            action=i18n.tr(label)))
        worker = dialogs.JobWorker(fn, self)
        worker.done.connect(self._on_repair_done)
        worker.finished.connect(self._on_repair_worker_finished)
        self._repair_worker = worker
        worker.start()

    def _on_repair_worker_finished(self) -> None:
        worker = getattr(self, "_repair_worker", None)
        self._repair_worker = None
        if worker is not None:
            worker.deleteLater()

    def _restart_explorer(self) -> None:
        self._run_repair("Restart Explorer", repair.restart_explorer)

    def _clear_update_cache(self) -> None:
        self._run_repair("Clear Windows Update Cache",
                         repair.clear_update_cache)

    def _flush_winsock(self) -> None:
        self._run_repair("Flush DNS & Winsock Reset",
                         repair.flush_dns_winsock)

    def _clear_shader_cache(self) -> None:
        self._run_repair("Clear DirectX/GPU Shader Cache",
                         repair.clear_shader_cache)

    def _reset_audio(self) -> None:
        self._run_repair("Reset Windows Audio Service",
                         repair.reset_audio_service)

    def _rebuild_icon_cache(self) -> None:
        self._run_repair("Rebuild Icon & Thumbnail Cache",
                         repair.rebuild_icon_cache)

    def _resync_time(self) -> None:
        self._run_repair("Resync System Clock (Windows Time)",
                         repair.resync_time)

    def _on_repair_done(self, result: object) -> None:
        if isinstance(result, dict):
            if "blocked" in result:
                dialogs.preview_info(self, "Windows repair")
                self.repair_status.setText("")
            else:
                self.repair_status.setText(
                    f"✗ {result.get('error', 'failed')}")
            return
        message = getattr(result, "message", str(result))
        ok = getattr(result, "ok", False)
        self.repair_status.setText(("✓ " if ok else "✗ ") + message)

    def _health_check(self) -> None:
        self.health_output.setText(i18n.tr(
            "Running DISM CheckHealth + SFC verify (read-only, can take a "
            "few minutes)…"))
        self.btn_health.setEnabled(False)
        worker = dialogs.JobWorker(repair.health_check, self)
        worker.done.connect(self._on_health_done)
        worker.finished.connect(self._on_health_worker_finished)
        self._health_worker = worker
        worker.start()

    def _on_health_worker_finished(self) -> None:
        worker = getattr(self, "_health_worker", None)
        self._health_worker = None
        if worker is not None:
            worker.deleteLater()

    def _on_health_done(self, result: object) -> None:
        self.btn_health.setEnabled(True)
        if not isinstance(result, dict):
            self.health_output.setText(str(result))
            return
        if "error" in result:
            self.health_output.setText(f"Health check failed: {result['error']}")
            return
        lines = [f"DISM: {result.get('dism', 'no output')}",
                 f"SFC: {result.get('sfc', 'no output')}"]
        self.health_output.setText("\n".join(lines))

    # ------------------------------------------------------------------ #
    def _restart_elevated(self) -> None:
        window = self.window()
        if window is not None:
            window.close()

    def refresh_theme(self) -> None:
        for _size, status, _check in self.clean_rows.values():
            status.refresh_theme()
        self.admin_banner.refresh_theme()
        self.update()

    def shutdown(self) -> None:
        """Stop the RAM refresh timer and any in-flight toolbox job."""
        for timer_name in ("_ram_timer",):
            timer = getattr(self, timer_name, None)
            if timer is not None:
                try:
                    timer.stop()
                except Exception:  # noqa: BLE001 - already torn down
                    pass
        for worker_name in ("_scan_worker", "_clean_worker", "_plan_worker",
                            "_ram_worker", "_repair_worker", "_health_worker"):
            worker = getattr(self, worker_name, None)
            if worker is None:
                continue
            try:
                worker.stop()
            except Exception:  # noqa: BLE001 - thread may not be running
                pass
            setattr(self, worker_name, None)


# Backwards-compatible alias (v1.0 name)
ToolboxTab = ToolboxPage
