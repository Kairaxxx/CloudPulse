"""Monitor tab (v1.5.0): accurate metrics + 4 arc gauges + card process list.

- CPU: typeperf/PDH Utility with fast fallback (sampled in telemetry worker).
- RAM: (total-available)/total (Task Manager style), centre reads GB used.
- GPU: nvidia-smi load/temp/VRAM with a Windows GPU Engine PDH fallback.
- PING: latency + jitter/loss from the telemetry worker.
- One full-width row of four ArcGauges (CPU / GPU / RAM / PING), each with
  a large centred readout inside the ring and stretch=1 so there is no
  dead space on the right.
- Fixed-width monospace numbers = zero layout jitter.
- Process list: modern card rows with labelled columns (PID / CPU % /
  Memory / Disk / Network), filter pills, search; System Idle is hidden.
All read-only; End Task / High Priority gated in --preview.
"""

from __future__ import annotations

import logging
from collections import deque

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QRectF, Qt, pyqtProperty
from PyQt6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen, QRadialGradient
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from core import config, processes, safety
from ui import dialogs, theme
from ui.widgets.cards import Chip, SectionCard, ValueBar
from ui.widgets.info import InfoButton
from ui.widgets.spline_graph import SplineGraph
from utils import i18n

log = logging.getLogger(__name__)

_MONO = '"Consolas", "Cascadia Mono", "Courier New", monospace'

# Friendly names for the processes people actually recognise.
_FRIENDLY = {
    "chrome.exe": "Google Chrome", "msedge.exe": "Microsoft Edge",
    "firefox.exe": "Mozilla Firefox", "opera.exe": "Opera",
    "brave.exe": "Brave", "discord.exe": "Discord",
    "steam.exe": "Steam", "steamwebhelper.exe": "Steam Web Helper",
    "cs2.exe": "Counter-Strike 2", "dota2.exe": "Dota 2",
    "rustclient.exe": "Rust", "valorant.exe": "VALORANT",
    "fortniteclient-win64-shipping.exe": "Fortnite",
    "spotify.exe": "Spotify", "telegram.exe": "Telegram",
    "code.exe": "Visual Studio Code", "explorer.exe": "Windows Explorer",
    "dwm.exe": "Desktop Window Manager", "svchost.exe": "Windows Service Host",
    "system": "System", "system idle process": "System Idle",
    "python.exe": "Python", "pythonw.exe": "Python (windowless)",
    "nvcontainer.exe": "NVIDIA Container", "nvidia share.exe": "NVIDIA Share",
    "obs64.exe": "OBS Studio", "vlc.exe": "VLC",
    "cloudpulse.exe": "CloudPulse", "msmpeng.exe": "Windows Defender",
}


def friendly_name(name: str) -> str:
    key = (name or "").strip().lower()
    if key in _FRIENDLY:
        return _FRIENDLY[key]
    base = key[:-4] if key.endswith(".exe") else key
    return base.replace("_", " ").replace("-", " ").title() or "?"


class ArcGauge(QWidget):
    """Circular arc gauge with a large centred readout and sub-label."""

    def __init__(self, label: str, color_key: str = "cpu",
                 unit: str = "%", parent=None) -> None:
        super().__init__(parent)
        self._label = label
        self._color_key = color_key
        self._unit = unit
        self._sub = ""
        self._center_text: str | None = None
        self._value = 0.0
        self._display = 0.0
        self._target = 0.0
        self._has_value = False
        self._anim = QPropertyAnimation(self, b"gaugeValue", self)
        self._anim.setDuration(420)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMinimumSize(150, 166)

    # -- animated property (proper Qt property -> no native crash) ------ #
    def getGaugeValue(self) -> float:
        return self._value

    def setGaugeValue(self, value: float) -> None:
        self._value = max(0.0, min(100.0, float(value)))
        self.update()

    gaugeValue = pyqtProperty(float, fget=getGaugeValue, fset=setGaugeValue)

    def set_value(self, value: float | None, arc: float | None = None) -> None:
        self._has_value = value is not None
        self._display = 0.0 if value is None else float(value)
        target = 0.0 if value is None else (
            float(value) if arc is None else float(arc))
        self._target = max(0.0, min(100.0, target))
        self._anim.stop()
        self._anim.setStartValue(self._value)
        self._anim.setEndValue(self._target)
        self._anim.start()

    def set_sub(self, text: str) -> None:
        self._sub = text or ""
        self.update()

    def set_center_text(self, text: str | None) -> None:
        """Override the big centred readout (e.g. ``8.4 GB`` for RAM)."""
        self._center_text = text or None
        self.update()

    def set_label(self, text: str) -> None:
        self._label = text
        self.update()

    def _color(self) -> QColor:
        colors = theme.series_colors()
        mapping = {"cpu": 0, "gpu": 1, "ram": 2, "ping": 3}
        return QColor(colors[mapping.get(self._color_key, 0) % len(colors)])

    def paintEvent(self, event) -> None:  # noqa: N802, ARG002
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        side = 118
        rect = QRectF((self.width() - side) / 2, 6, side, side)
        color = self._color()

        # track
        pen = QPen(QColor(theme.rgba(theme.TEXT_FAINT, 45)), 9)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(rect, 225 * 16, -270 * 16)

        # value arc
        pen = QPen(color, 9)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        span = int(-270 * 16 * (self._value / 100.0))
        painter.drawArc(rect, 225 * 16, span)

        # soft inner glow
        glow = QRadialGradient(rect.center(), side / 2)
        glow.setColorAt(0.0, QColor(theme.rgba(color.name(), 26)))
        glow.setColorAt(1.0, QColor(theme.rgba(color.name(), 0)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(glow)
        painter.drawEllipse(rect.adjusted(10, 10, -10, -10))

        # large centred readout inside the ring - integer font sizes only.
        # The ring centre is at rect.top() + side/2; the value band is
        # vertically centred on it and the label sits right below.
        value_font = QFont("Consolas", 18)
        value_font.setStyleHint(QFont.StyleHint.Monospace)
        value_font.setBold(True)
        painter.setFont(value_font)
        painter.setPen(QColor(theme.TEXT))
        if self._center_text is not None:
            text = self._center_text
        elif not self._has_value:
            text = "--"
        else:
            text = f"{self._display:.0f}{self._unit}"
        painter.drawText(QRectF(rect.left(), rect.top() + 39, side, 40),
                         Qt.AlignmentFlag.AlignCenter, text)

        # label below the number (fixed gap, integer font)
        label_font = QFont("Segoe UI", 8)
        label_font.setBold(True)
        painter.setFont(label_font)
        painter.setPen(QColor(theme.TEXT_DIM))
        painter.drawText(QRectF(rect.left(), rect.top() + 83, side, 16),
                         Qt.AlignmentFlag.AlignHCenter
                         | Qt.AlignmentFlag.AlignTop, self._label)

        # sub-label under the ring; up to two elided lines so the PING
        # gauge can carry latency + throughput without clipping
        sub_font = QFont("Segoe UI", 8)
        painter.setFont(sub_font)
        metrics = QFontMetrics(sub_font)
        sub_rect = QRectF(4, side + 8, self.width() - 8, 34)
        lines = [metrics.elidedText(line, Qt.TextElideMode.ElideRight,
                                    int(sub_rect.width()))
                 for line in str(self._sub).split("\n")[:2]]
        painter.setPen(QColor(theme.TEXT_FAINT))
        painter.drawText(sub_rect, Qt.AlignmentFlag.AlignHCenter
                         | Qt.AlignmentFlag.AlignTop, "\n".join(lines))
        painter.end()


class ElidedLabel(QLabel):
    """QLabel that keeps its full text but paints an elided version."""

    def __init__(self, text: str = "", parent=None) -> None:
        super().__init__(text, parent)
        self._full = text

    def set_full_text(self, text: str) -> None:
        self._full = text
        self._refresh()

    def full_text(self) -> str:
        return self._full

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._refresh()

    def _refresh(self) -> None:
        metrics = self.fontMetrics()
        self.setText(metrics.elidedText(
            self._full, Qt.TextElideMode.ElideRight,
            max(20, self.width() - 2)))


class ProcessCard(QFrame):
    """One rounded process row with human names, badges and inline bars."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("processCard")
        self.pid = 0
        self.name = ""
        self.cpu = 0.0
        self.ram = 0.0
        self.disk = 0.0
        self.net = 0
        self._selected = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 7, 12, 7)
        lay.setSpacing(8)

        self.name_lbl = ElidedLabel("-")
        self.name_lbl.setStyleSheet(
            f"color:{theme.TEXT}; font-size:9.5pt; font-weight:700;")
        self.name_lbl.setMinimumWidth(80)
        lay.addWidget(self.name_lbl, 1)

        self.badge_cpu = Chip("Heavy CPU", "bad")
        self.badge_ram = Chip("High RAM", "warn")
        self.badge_disk = Chip("Active Disk", "accent")
        self.badge_net = Chip("Active Network", "accent")
        self.badge_bg = Chip("Background", None)
        for badge in (self.badge_cpu, self.badge_ram, self.badge_disk,
                      self.badge_net, self.badge_bg):
            badge.hide()
            lay.addWidget(badge)

        self.pid_lbl = self._mono("0", 58, theme.TEXT_FAINT, 8)
        lay.addWidget(self.pid_lbl)

        self.cpu_lbl = self._mono("0%", 50, theme.TEXT_DIM, 8)
        lay.addWidget(self.cpu_lbl)
        self.cpu_bar = ValueBar(6)
        self.cpu_bar.setFixedWidth(48)
        lay.addWidget(self.cpu_bar)

        self.ram_lbl = self._mono("0 MB", 72, theme.TEXT_DIM, 8)
        lay.addWidget(self.ram_lbl)
        self.ram_bar = ValueBar(6)
        self.ram_bar.setFixedWidth(48)
        lay.addWidget(self.ram_bar)

        self.disk_lbl = self._mono("0 KB/s", 88, theme.TEXT_DIM, 8)
        lay.addWidget(self.disk_lbl)

        self.net_lbl = self._mono("0", 44, theme.TEXT_DIM, 8)
        lay.addWidget(self.net_lbl)

        self._apply_style()

    @staticmethod
    def _mono(text: str, width: int, color: str, size: float) -> QLabel:
        lbl = QLabel(text)
        lbl.setFixedWidth(width)
        lbl.setStyleSheet(
            f"color:{color}; font-family:{_MONO}; font-size:{size}pt;")
        return lbl

    def _apply_style(self) -> None:
        border = theme.accent() if self._selected else "transparent"
        bg = theme.rgba(theme.accent(), 18) if self._selected else theme.CARD_ALT
        self.setStyleSheet(
            f"QFrame#processCard {{ background:{bg}; "
            f"border:1px solid {border}; border-radius:10px; }}")

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            w = self.parent()
            while w is not None:
                cb = getattr(w, "_on_process_card_clicked", None)
                if callable(cb):
                    cb(self)
                    break
                w = w.parent()
        super().mousePressEvent(event)

    def set_selected(self, selected: bool) -> None:
        self._selected = selected
        self._apply_style()

    def set_data(self, row: dict) -> None:
        self.pid = int(row.get("pid") or 0)
        self.name = str(row.get("name") or "?")
        self.cpu = float(row.get("cpu_pct") or 0.0)
        self.ram = float(row.get("ram_mb") or 0.0)
        self.disk = float(row.get("disk_kbs") or 0.0)
        self.net = int(row.get("conns") or 0)
        pretty = friendly_name(self.name)
        self.name_lbl.set_full_text(pretty)
        self.name_lbl.setToolTip(f"{self.name}  ·  PID {self.pid}")
        self.pid_lbl.setText(str(self.pid))
        self.cpu_lbl.setText(f"{self.cpu:.0f}%")
        self.ram_lbl.setText(f"{self.ram:.0f} MB")
        if self.disk >= 1024:
            self.disk_lbl.setText(f"{self.disk / 1024:.1f} MB/s")
        else:
            self.disk_lbl.setText(f"{self.disk:.0f} KB/s")
        self.net_lbl.setText(str(self.net))
        self.setToolTip(
            f"{pretty} ({self.name})\nPID {self.pid}\n"
            f"CPU {self.cpu:.1f}%  ·  RAM {self.ram:.0f} MB\n"
            f"Disk {self.disk:.1f} KB/s  ·  {self.net} socket(s)")
        self.badge_cpu.setVisible(False)
        self.badge_ram.setVisible(False)
        self.badge_disk.setVisible(False)
        self.badge_net.setVisible(False)
        self.badge_bg.setVisible(False)
        # at most two tags per row keep the card readable and unclipped
        active = [
            (self.cpu >= 25.0, self.badge_cpu),
            (self.ram >= 512.0, self.badge_ram),
            (self.disk >= 512.0, self.badge_disk),
            (self.net >= 5, self.badge_net),
        ]
        shown = 0
        for is_active, badge in active:
            if is_active and shown < 2:
                badge.setVisible(True)
                shown += 1
        if shown == 0 and self.cpu < 1.0 and self.ram < 100.0:
            self.badge_bg.setVisible(True)
        self.cpu_bar.set_color(
            theme.BAD if self.cpu >= 80 else
            theme.WARN if self.cpu >= 50 else theme.accent())
        self.cpu_bar.animate_to(min(100.0, self.cpu), 220)
        # RAM bar scaled to 2 GB for a readable visual
        self.ram_bar.set_color(
            theme.WARN if self.ram >= 1024 else theme.series_colors()[2])
        self.ram_bar.animate_to(min(100.0, (self.ram / 2048.0) * 100.0), 220)

    def refresh_theme(self) -> None:
        self._apply_style()
        self.name_lbl.setStyleSheet(
            f"color:{theme.TEXT}; font-size:9.5pt; font-weight:700;")
        self.pid_lbl.setStyleSheet(
            f"color:{theme.TEXT_FAINT}; font-family:{_MONO}; font-size:8pt;")
        for w in (self.cpu_lbl, self.ram_lbl, self.disk_lbl, self.net_lbl):
            w.setStyleSheet(
                f"color:{theme.TEXT_DIM}; font-family:{_MONO}; font-size:8pt;")


def _cpu_cores() -> str:
    import psutil
    try:
        physical = psutil.cpu_count(logical=False) or 0
        logical = psutil.cpu_count() or 0
        if physical and logical and physical != logical:
            return f"{physical}C / {logical}T"
        return f"{logical}C"
    except Exception:  # noqa: BLE001
        return ""


class MonitorPage(QWidget):
    def __init__(self, cfg: config.ConfigStore, parent=None) -> None:
        super().__init__(parent)
        self.cfg = cfg
        history = int(cfg.get("telemetry.history_seconds", 60))
        self._hist: dict[str, deque] = {
            key: deque(maxlen=history)
            for key in ("cpu", "gpu", "ram", "ping", "jitter", "up", "down")
        }
        self._last_rows: list[dict] = []
        self._net_unit = str(cfg.get("telemetry.net_unit", "mbps")).lower()
        self._filter = "all"
        self._selected_pid: int | None = None
        self._proc_cards: list[ProcessCard] = []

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
        layout.setSpacing(14)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        titles.setSpacing(2)
        h1 = QLabel("Monitor")
        h1.setObjectName("h1")
        i18n.bind(h1, "Monitor")
        self.sub_label = QLabel(
            "Accurate live metrics (Task Manager style) - read-only. Nothing on your PC is changed.")
        self.sub_label.setObjectName("dim")
        self.sub_label.setWordWrap(True)
        self.sub_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.sub_label, "Accurate live metrics (Task Manager style) - read-only. Nothing on your PC is changed.")
        titles.addWidget(h1)
        titles.addWidget(self.sub_label)
        header.addLayout(titles)
        header.addStretch(1)
        # v1.4.0: no more "measuring x.x.x.x" pill - the PING gauge
        # subtitle shows the target plus live throughput instead.
        self._ping_target = str(cfg.get("telemetry.ping_target", "1.1.1.1"))
        layout.addLayout(header)

        # ---- ONE symmetrical row of 4 arc gauges ---------------------- #
        gauge_box = QFrame()
        gauge_box.setObjectName("card")
        gb = QHBoxLayout(gauge_box)
        gb.setContentsMargins(18, 10, 18, 8)
        gb.setSpacing(10)
        self.gauge_cpu = ArcGauge("CPU", "cpu", "%")
        self.gauge_gpu = ArcGauge("GPU", "gpu", "%")
        self.gauge_ram = ArcGauge("RAM", "ram", "%")
        self.gauge_ping = ArcGauge("PING", "ping", " ms")
        for gauge in (self.gauge_cpu, self.gauge_gpu,
                      self.gauge_ram, self.gauge_ping):
            # stretch=1 on every gauge: the row fills the whole card width
            # with zero dead space on the right
            gb.addWidget(gauge, 1, Qt.AlignmentFlag.AlignCenter)
        gb.addWidget(InfoButton(
            "Arc gauges",
            "CPU, GPU, RAM and ping at a glance. CPU and RAM match Task "
            "Manager; GPU shows load and temperature; PING shows the "
            "round-trip time to your server. Everything here is "
            "read-only - nothing on your PC is changed.",
            "safe"), 0, Qt.AlignmentFlag.AlignTop)
        layout.addWidget(gauge_box)

        # ---- charts --------------------------------------------------- #
        charts = QGridLayout()
        charts.setHorizontalSpacing(14)
        charts.setVerticalSpacing(14)
        load_card = SectionCard("SYSTEM LOAD - CPU / GPU / RAM %")
        i18n.bind(load_card.title_label, "SYSTEM LOAD - CPU / GPU / RAM %")
        load_card.add_header_right(InfoButton(
            "System load chart",
            "Shows how hard your processor, graphics card and memory are "
            "working right now. CPU or GPU staying near 100% means the "
            "game is using everything it can; RAM climbing towards the "
            "total means memory is getting tight.",
            "safe"))
        load_sub = QLabel(
            "Live CPU, GPU and RAM usage over the last minute. Hover the "
            "chart to read the exact value at any moment.")
        load_sub.setObjectName("faint")
        load_sub.setWordWrap(True)
        load_sub.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        load_sub.setStyleSheet(
            f"color: {theme.TEXT_FAINT}; font-size: 8.5pt;")
        i18n.bind(load_sub, "Live CPU, GPU and RAM usage over the last "
                            "minute. Hover the chart to read the exact "
                            "value at any moment.")
        load_card.body.addWidget(load_sub)
        self.graph_load = SplineGraph(
            history=history, height=140, suffix=" %",
            series=[("cpu", "CPU"), ("gpu", "GPU"), ("ram", "RAM")],
            fixed_max=100.0)
        load_card.body.addWidget(self.graph_load)
        lat_card = SectionCard("LATENCY - PING / JITTER")
        i18n.bind(lat_card.title_label, "LATENCY - PING / JITTER")
        lat_card.add_header_right(InfoButton(
            "Latency chart",
            "Shows how long a signal takes to reach your game server. "
            "Ping is the round trip; jitter is how much it wobbles. "
            "Spikes here usually mean lag or packet loss.",
            "safe"))
        lat_sub = QLabel(
            "Ping and jitter to your target over the last minute. Lower is "
            "better; a flat line means a stable connection.")
        lat_sub.setObjectName("faint")
        lat_sub.setWordWrap(True)
        lat_sub.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        lat_sub.setStyleSheet(
            f"color: {theme.TEXT_FAINT}; font-size: 8.5pt;")
        i18n.bind(lat_sub, "Ping and jitter to your target over the last "
                           "minute. Lower is better; a flat line means a "
                           "stable connection.")
        lat_card.body.addWidget(lat_sub)
        self.graph_lat = SplineGraph(
            history=history, height=140, suffix=" ms",
            series=[("ping", "Ping"), ("jitter", "Jitter")])
        lat_card.body.addWidget(self.graph_lat)
        # v1.4.0: the decorative upload/download chart is gone - live
        # throughput moves into the PING gauge subtitle.
        charts.addWidget(load_card, 0, 0)
        charts.addWidget(lat_card, 0, 1)
        charts.setColumnStretch(0, 1)
        charts.setColumnStretch(1, 1)
        layout.addLayout(charts)
        self._charts = charts
        self._load_card = load_card
        self._lat_card = lat_card

        # ---- process inspector ---------------------------------------- #
        inspector = SectionCard("PROCESS INSPECTOR")
        self._inspector_card = inspector
        # two compact rows instead of one wide row: filters on top,
        # throughput + search + help below (never overflows the width)
        host = QWidget()
        host_col = QVBoxLayout(host)
        host_col.setContentsMargins(0, 0, 0, 0)
        host_col.setSpacing(6)
        filter_row = QHBoxLayout()
        filter_row.setSpacing(6)
        self.filter_buttons: dict[str, QPushButton] = {}
        for key, label in [("all", "All"), ("cpu", "Top CPU"),
                           ("ram", "Top RAM"), ("disk", "Top Disk"),
                           ("net", "Top Net")]:
            button = QPushButton(i18n.tr(label))
            button.setObjectName("ghost")
            button.setCheckable(True)
            button.clicked.connect(
                lambda _=False, k=key: self._set_filter(k))
            self.filter_buttons[key] = button
            filter_row.addWidget(button)
        filter_row.addStretch(1)
        host_col.addLayout(filter_row)

        util_row = QHBoxLayout()
        util_row.setSpacing(8)
        self.throughput_label = QLabel("↑ 0.0   ↓ 0.0 Mbps")
        self.throughput_label.setStyleSheet(
            f"color:{theme.TEXT_DIM}; font-family:{_MONO}; "
            "font-size:9pt; font-weight:600;")
        util_row.addWidget(self.throughput_label)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(i18n.tr("search process..."))
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setFixedWidth(150)
        self.search_input.textChanged.connect(self._apply_filter)
        util_row.addWidget(self.search_input)
        util_row.addWidget(InfoButton(
            "Process inspector",
            "Every running app with its CPU, memory, disk and network use. "
            "Sort by what is eating your PC or search for a name, then End "
            "Task or raise its priority. Windows idle noise is hidden and "
            "protected system processes are refused.",
            "safe"))
        util_row.addStretch(1)
        host_col.addLayout(util_row)
        inspector.add_header_right(host)

        # column header so the numbers are not cryptic
        header_row = QHBoxLayout()
        header_row.setContentsMargins(12, 0, 12, 0)
        header_row.setSpacing(8)
        head_style = (f"color:{theme.TEXT_FAINT}; font-size:8pt; "
                      "font-weight:700;")
        name_head = QLabel(i18n.tr("Process"))
        name_head.setStyleSheet(head_style)
        header_row.addWidget(name_head, 1)
        for text, width in (("PID", 58), ("CPU %", 106),
                            ("Memory (MB)", 128), ("Disk", 88),
                            ("Network", 44)):
            label = QLabel(i18n.tr(text))
            label.setFixedWidth(width)
            label.setStyleSheet(head_style)
            header_row.addWidget(label)
        inspector.body.addLayout(header_row)

        self.proc_list_host = QWidget()
        self.proc_list_layout = QVBoxLayout(self.proc_list_host)
        self.proc_list_layout.setContentsMargins(0, 0, 0, 0)
        self.proc_list_layout.setSpacing(6)
        inspector.body.addWidget(self.proc_list_host)

        self.proc_empty = QLabel(
            "No significant activity yet - rows appear as processes use CPU/RAM/disk/network.")
        self.proc_empty.setObjectName("faint")
        self.proc_empty.setWordWrap(True)
        self.proc_empty.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        inspector.body.addWidget(self.proc_empty)

        actions = QHBoxLayout()
        actions.setSpacing(10)
        self.btn_end = QPushButton("  " + i18n.tr("End Task") + "  ")
        self.btn_end.setObjectName("ghost")
        self.btn_end.setToolTip(
            i18n.tr("Stops the selected process. Protected system processes are refused."))
        self.btn_end.clicked.connect(self._end_selected)
        self.btn_prio = QPushButton("  " + i18n.tr("Set High Priority") + "  ")
        self.btn_prio.setObjectName("ghost")
        self.btn_prio.setToolTip(
            i18n.tr("Raises the selected process priority so the CPU schedules it sooner."))
        self.btn_prio.clicked.connect(self._prioritise_selected)
        self.task_status = QLabel("")
        self.task_status.setObjectName("faint")
        self.task_status.setWordWrap(True)
        self.task_status.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        actions.addWidget(self.btn_end)
        actions.addWidget(self.btn_prio)
        actions.addWidget(self.task_status, 1)
        inspector.body.addLayout(actions)
        layout.addWidget(inspector)

        note = QLabel(
            "CPU/RAM per-process from psutil counters; disk from byte deltas; "
            "network from active sockets. End Task / High Priority are locked "
            "in --preview and refuse protected system processes.")
        note.setObjectName("faint")
        note.setWordWrap(True)
        note.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(note, note.text())
        layout.addWidget(note)
        layout.addStretch(1)

        self._blocked_end = safety.is_preview()
        self._refresh_button_states()
        self._set_filter("all")
        self._on_process_card_clicked = self._select_card

    # ---- filter / selection ------------------------------------------- #
    def _set_filter(self, key: str) -> None:
        self._filter = key
        for k, button in self.filter_buttons.items():
            button.setChecked(k == key)
            button.setStyleSheet(
                f"color:{theme.accent()}; font-weight:700;" if k == key else "")
        self._apply_filter(self.search_input.text())

    def _select_card(self, card: ProcessCard) -> None:
        self._selected_pid = card.pid
        for c in self._proc_cards:
            c.set_selected(c.pid == self._selected_pid)
        self._refresh_button_states()
        self.task_status.setText(
            i18n.tr("Selected: {name} (PID {pid})").format(
                name=friendly_name(card.name), pid=card.pid))

    def _selected_name(self) -> str:
        for c in self._proc_cards:
            if c.pid == self._selected_pid:
                return friendly_name(c.name)
        return "?"

    def _refresh_button_states(self) -> None:
        has = self._selected_pid is not None
        self.btn_end.setEnabled(has and not self._blocked_end)
        self.btn_prio.setEnabled(has and not self._blocked_end)
        if self._blocked_end:
            tip = i18n.tr("Locked in read-only preview mode")
            self.btn_end.setToolTip(tip)
            self.btn_prio.setToolTip(tip)

    def _apply_filter(self, _text: str = "") -> None:
        needle = (self.search_input.text() or "").strip().lower()
        rows = list(self._last_rows)
        if self._filter == "cpu":
            rows = sorted(rows, key=lambda r: float(r.get("cpu_pct") or 0),
                          reverse=True)[:12]
        elif self._filter == "ram":
            rows = sorted(rows, key=lambda r: float(r.get("ram_mb") or 0),
                          reverse=True)[:12]
        elif self._filter == "disk":
            rows = sorted(rows, key=lambda r: float(r.get("disk_kbs") or 0),
                          reverse=True)[:12]
        elif self._filter == "net":
            rows = sorted(rows, key=lambda r: int(r.get("conns") or 0),
                          reverse=True)[:12]
        else:
            rows = sorted(
                rows,
                key=lambda r: (float(r.get("cpu_pct") or 0),
                               float(r.get("ram_mb") or 0)),
                reverse=True)[:20]
        if needle:
            rows = [r for r in rows
                    if needle in str(r.get("name", "")).lower()
                    or needle in friendly_name(str(r.get("name", ""))).lower()]
        self._render_rows(rows)

    def _render_rows(self, rows: list[dict]) -> None:
        # v1.4.0: pool the cards - update in place, create only what is
        # missing, hide the surplus (no deleteLater churn every 500 ms).
        while len(self._proc_cards) < len(rows):
            card = ProcessCard(self.proc_list_host)
            self.proc_list_layout.addWidget(card)
            self._proc_cards.append(card)
        for index, card in enumerate(self._proc_cards):
            if index < len(rows):
                row = rows[index]
                card.set_data(row)
                card.set_selected(card.pid == self._selected_pid)
                if card.isHidden():
                    card.show()
            elif not card.isHidden():
                card.hide()
        self.proc_empty.setVisible(len(rows) == 0)
        visible_pids = {c.pid for c in self._proc_cards[:len(rows)]}
        if self._selected_pid not in visible_pids:
            self._selected_pid = None
        self._refresh_button_states()

    # ---- actions ------------------------------------------------------ #
    def _end_selected(self) -> None:
        pid = self._selected_pid
        if pid is None:
            return
        name = self._selected_name()
        if safety.is_preview():
            dialogs.preview_info(self, "End Task")
            return
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle("End Task")
        box.setText(f"End {name} (pid {pid})?")
        box.setInformativeText(
            "The process is terminated immediately. Unsaved data may be lost. "
            "Protected system processes can never be ended from CloudPulse.")
        box.setStandardButtons(QMessageBox.StandardButton.Yes
                               | QMessageBox.StandardButton.Cancel)
        box.button(QMessageBox.StandardButton.Yes).setText(
            i18n.tr("End task"))
        if box.exec() != QMessageBox.StandardButton.Yes:
            return
        self.task_status.setText(f"ending {name}...")
        worker = dialogs.JobWorker(lambda: processes.end_task(pid), self)
        worker.done.connect(
            lambda result: self._on_action_done(result, name, "End Task"))
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def _prioritise_selected(self) -> None:
        pid = self._selected_pid
        if pid is None:
            return
        name = self._selected_name()
        if safety.is_preview():
            dialogs.preview_info(self, "Set High Priority")
            return
        self.task_status.setText(f"raising {name}...")
        worker = dialogs.JobWorker(
            lambda: processes.set_priority(pid, self.cfg), self)
        worker.done.connect(
            lambda result: self._on_action_done(result, name,
                                                "Set High Priority"))
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def _on_action_done(self, result: object, name: str, action: str) -> None:
        if isinstance(result, dict):
            if "blocked" in result:
                dialogs.preview_info(self, action)
                return
            self.task_status.setText(
                f"✖ {name}: {result.get('error', 'failed')}")
            dialogs.show_error(self, str(result.get("error", "failed")),
                               f"{action} failed")
            return
        self.task_status.setText(f"✔ {result}")

    # ---- data --------------------------------------------------------- #
    def on_sample(self, sample: dict) -> None:
        cpu = sample.get("cpu_pct")
        if cpu is not None:
            self.gauge_cpu.set_value(float(cpu))
        parts = []
        freq = sample.get("cpu_freq_mhz")
        if freq:
            parts.append(f"{freq / 1000.0:.1f} GHz")
        temp = sample.get("cpu_temp_c")
        if temp:
            parts.append(f"{temp:.0f}°C")
        if not parts:
            parts.append(_cpu_cores())
        self.gauge_cpu.set_sub("  •  ".join(parts))

        gpu = sample.get("gpu_pct")
        gpu_temp = sample.get("gpu_temp_c")
        vram_used = sample.get("gpu_vram_used_mb")
        vram_total = sample.get("gpu_vram_total_mb")
        gpu_parts = []
        if vram_used is not None and vram_total:
            gpu_parts.append(
                f"VRAM {vram_used / 1024.0:.1f}/{vram_total / 1024.0:.1f} GB")
        if gpu_temp is not None:
            gpu_parts.append(f"{gpu_temp:.0f}°C")
        if not gpu_parts and sample.get("gpu_name"):
            gpu_parts.append(str(sample["gpu_name"]))
        if gpu is None:
            self.gauge_gpu.set_value(None)
            self.gauge_gpu.set_sub(i18n.tr("N/A - no GPU counter"))
        else:
            self.gauge_gpu.set_value(float(gpu))
            self.gauge_gpu.set_sub("  •  ".join(gpu_parts) or "GPU")

        ram = sample.get("ram_pct")
        used, total = sample.get("ram_used_gb"), sample.get("ram_total_gb")
        if ram is not None:
            self.gauge_ram.set_value(float(ram))
        # the big number stays the occupied percentage (78%); the subtitle
        # carries the absolute figure (12.4 / 15.9 GB)
        self.gauge_ram.set_center_text(None)
        if used is not None and total is not None:
            self.gauge_ram.set_sub(f"{used:.1f} / {total:.1f} GB")
        else:
            self.gauge_ram.set_sub("")

        ping = sample.get("ping_ms")
        jitter = sample.get("jitter_ms") or 0.0
        loss = sample.get("loss_pct") or 0.0
        if ping is None:
            self.gauge_ping.set_value(None)
        else:
            self.gauge_ping.set_value(
                float(ping), arc=min(100.0, float(ping) / 2.0))

        # throughput feeds the PING subtitle + process header (no chart)
        if self._net_unit == "mbs":
            up_v = float(sample.get("up_mbs") or 0.0)
            down_v = float(sample.get("down_mbs") or 0.0)
            unit = "MB/s"
        else:
            up_v = float(sample.get("up_mbps") or 0.0)
            down_v = float(sample.get("down_mbps") or 0.0)
            unit = "Mbps"
        self.gauge_ping.set_sub(
            f"jitter {jitter:.0f} ms  •  loss {loss:.0f}%\n"
            f"↓ {down_v:.1f}  •  ↑ {up_v:.1f} {unit}")

        self._push("cpu", cpu)
        self._push("gpu", gpu)
        self._push("ram", ram)
        self._push("ping", ping)
        self._push("jitter", float(jitter))
        self._push("up", up_v)
        self._push("down", down_v)
        # repaint the spline graphs only while the Monitor tab is visible
        if self.isVisible():
            self.graph_load.set_all(
                {k: list(self._hist[k]) for k in ("cpu", "gpu", "ram")})
            self.graph_lat.set_all(
                {k: list(self._hist[k]) for k in ("ping", "jitter")})

        culprits = sample.get("culprits") or {}
        rows = culprits.get("rows") or []
        if rows != self._last_rows:
            self._last_rows = rows
            self._apply_filter()
        self.throughput_label.setText(
            f"↑ {up_v:.1f}   ↓ {down_v:.1f} {unit}")

    def _push(self, key: str, value) -> None:
        """Push a sample, holding the last value so curves stay continuous."""
        if value is None and self._hist[key]:
            last = next((v for v in reversed(self._hist[key])
                         if v is not None), None)
            value = last
        self._hist[key].append(value)

    def set_net_unit(self, unit: str) -> None:
        """Compat: throughput unit changed (shown in PING subtitle now)."""
        self._net_unit = ("mbs" if str(unit).lower() in
                          ("mbs", "mb/s", "mbytes") else "mbps")
        self._hist["up"].clear()
        self._hist["down"].clear()

    def showEvent(self, event) -> None:  # noqa: N802
        """Catch the graphs up with the history when the tab becomes visible."""
        super().showEvent(event)
        self.graph_load.set_all(
            {k: list(self._hist[k]) for k in ("cpu", "gpu", "ram")})
        self.graph_lat.set_all(
            {k: list(self._hist[k]) for k in ("ping", "jitter")})

    def refresh_theme(self) -> None:
        self.throughput_label.setStyleSheet(
            f"color:{theme.TEXT_DIM}; font-family:{_MONO}; "
            "font-size:9pt; font-weight:600;")
        for card in self._proc_cards:
            card.refresh_theme()
        self.update()


TelemetryPage = MonitorPage
