"""Network Suite (v2.0): stability analyzer, Gaming Network Boost,
Smart DNS Optimizer, 1-Click Network Stack Repair, regional/game server
radar with Ping All / Find Best, IP:Port checker + segmented packet
loss/jitter stress test (10|20|30|50|100) with a target picker.

All probes are read-only. DNS apply / flush / boost / repair are gated
by core.safety (blocked in --preview).
"""

from __future__ import annotations

import logging
from collections import deque

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QSizePolicy,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from core import config, dnsbench, profiles, safety
from core.tweaks import ApplyReport
from ui import dialogs, theme
from ui.widgets.cards import Chip, SectionCard, ValueBar
from ui.widgets.flow import FlowLayout
from ui.widgets.info import InfoButton
from ui.widgets.spline_graph import SplineGraph
from ui.widgets.toggle import AnimatedToggle
from ui.safe import guarded
from utils import i18n
from utils.elevation import AdminBanner, needs_banner
from utils.netutils import (
    jitter_of,
    loss_pct,
    ping_rtts,
    ping_stress,
    tcp_rtts,
)

log = logging.getLogger(__name__)

# Smart DNS Optimizer: the eight resolvers (v2.0 replaces the retired
# Level3 resolvers with NextDNS).
_DNS_PROVIDERS = ["Cloudflare", "Google", "Yandex", "Quad9", "AdGuard",
                  "OpenDNS", "NextDNS", "Comodo Secure"]
# One-click IP:Port presets in the custom latency checker (v2.0 adds the
# Quad9, NextDNS, OpenDNS and AdGuard resolver endpoints).
_GAME_PRESETS = [
    ("Valve EU West", "162.254.193.47:27015"),
    ("Valve Stockholm", "146.66.152.12:27015"),
    ("Faceit Frankfurt", "78.46.245.2:27015"),
    ("Cloudflare Anycast", "1.1.1.1:443"),
    ("Google DNS", "8.8.8.8:443"),
    ("Quad9 DNS", "9.9.9.9:53"),
    ("NextDNS", "45.90.28.0:53"),
    ("OpenDNS", "208.67.222.222:443"),
    ("AdGuard DNS", "94.140.14.14:443"),
]
_DEFAULT_PRESETS = ["1.1.1.1:443", "8.8.8.8:443", "77.88.8.8:443"]

# Compact segmented control: how many packets the stress test sends.
_STRESS_COUNTS = (10, 20, 30, 50, 100)

_REGION_LABELS = [
    ("all", "All"),
    ("russia_cis", "Russia & CIS"),
    ("europe", "Europe"),
    ("asia", "Asia"),
    ("americas", "Americas"),
]


class _NoWheelCombo(QComboBox):
    """Combo box that ignores the mouse wheel.

    Scrolling a page must never change the selected packet target or
    preset - only a direct click (or keyboard) does.
    """

    def wheelEvent(self, event) -> None:  # noqa: N802
        event.ignore()


class DnsRow(QFrame):
    def __init__(self, provider: str, parent=None) -> None:
        super().__init__(parent)
        self.provider = provider
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(12)
        name = QLabel(provider)
        name.setStyleSheet(
            f"color:{theme.TEXT}; font-size:9.5pt; font-weight:600;")
        name.setMinimumWidth(132)
        layout.addWidget(name)
        self.ip_label = QLabel("-")
        self.ip_label.setStyleSheet(
            f"color:{theme.TEXT_FAINT}; font-size:8.5pt;")
        self.ip_label.setFixedWidth(156)
        layout.addWidget(self.ip_label)
        self.value_label = QLabel("-")
        self.value_label.setStyleSheet(
            f"color:{theme.TEXT}; font-size:11pt; font-weight:700; "
            'font-family:"Consolas","Cascadia Mono",monospace;')
        self.value_label.setFixedWidth(76)
        self.value_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self.value_label)
        self.status = Chip("not tested", None)
        layout.addWidget(self.status, 1)

    def set_stats(self, stats: dict) -> None:
        self.ip_label.setText(str(stats.get("server") or "-"))
        avg = stats.get("avg")
        if avg is None:
            self.value_label.setText("-")
            self.status.setText(i18n.tr("no reply"))
            self.status.set_tone("bad")
            return
        self.value_label.setText(f"{avg:.0f} ms")
        best = stats.get("best")
        self.status.setText(
            f"best {stats.get('min', avg):.0f} ms" if best
            else f"avg {avg:.0f} ms")
        self.status.set_tone("ok" if best else None)

    def reset(self) -> None:
        self.ip_label.setText("-")
        self.value_label.setText("-")
        self.status.setText(i18n.tr("not tested"))
        self.status.set_tone(None)


class NetTweakRow(QFrame):
    """One network tweak with its toggle (moved from Boost in v1.5.0)."""

    def __init__(self, spec, checked: bool, on_toggled, parent=None) -> None:
        super().__init__(parent)
        self.spec = spec
        self.setObjectName("cardAlt")

        row = QHBoxLayout(self)
        row.setContentsMargins(12, 8, 12, 8)
        row.setSpacing(10)
        text = QVBoxLayout()
        text.setSpacing(2)
        title_row = QHBoxLayout()
        title_row.setSpacing(6)
        self.label = QLabel(spec.label)
        self.label.setStyleSheet(
            f"color: {theme.TEXT}; font-size: 9.2pt; font-weight: 700;")
        self.label.setWordWrap(True)
        self.label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.label, spec.label)
        title_row.addWidget(self.label, 1)
        self.info = InfoButton(spec.label, spec.detail, "network")
        title_row.addWidget(self.info, 0, Qt.AlignmentFlag.AlignTop)
        text.addLayout(title_row)
        self.detail = QLabel(spec.detail)
        self.detail.setStyleSheet(
            f"color: {theme.TEXT_FAINT}; font-size: 8pt;")
        self.detail.setWordWrap(True)
        self.detail.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.detail, spec.detail)
        text.addWidget(self.detail)
        row.addLayout(text, stretch=1)

        self.toggle = AnimatedToggle(checked=checked)
        self.toggle.toggled.connect(
            lambda on, key=spec.key: on_toggled(key, on))
        row.addWidget(self.toggle, alignment=Qt.AlignmentFlag.AlignTop)


class ServerRow(QFrame):
    """One regional/game server with a live latency reading."""

    def __init__(self, spec: dict, parent=None) -> None:
        super().__init__(parent)
        self.spec = spec
        self.setObjectName("cardAlt")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 6, 12, 6)
        lay.setSpacing(10)
        col = QVBoxLayout()
        col.setSpacing(0)
        name = QLabel(str(spec.get("name") or spec.get("id")))
        name.setStyleSheet(
            f"color:{theme.TEXT}; font-size:9pt; font-weight:700;")
        sub = QLabel(f"{spec.get('region', '')}  ·  "
                     f"{spec.get('host')}:{spec.get('port') or 'ICMP'}")
        sub.setStyleSheet(
            f"color:{theme.TEXT_FAINT}; font-size:7.5pt;")
        col.addWidget(name)
        col.addWidget(sub)
        lay.addLayout(col, 1)
        self.ping_lbl = QLabel("--")
        self.ping_lbl.setFixedWidth(70)
        self.ping_lbl.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.ping_lbl.setStyleSheet(
            f"color:{theme.TEXT}; font-size:10pt; font-weight:700; "
            'font-family:"Consolas","Cascadia Mono",monospace;')
        lay.addWidget(self.ping_lbl)
        self.bar = ValueBar(5)
        self.bar.setFixedWidth(110)
        lay.addWidget(self.bar)
        self.chip = Chip("idle", None)
        self.chip.setFixedWidth(110)
        lay.addWidget(self.chip)

    def set_result(self, avg: float | None, loss: float,
                   best: bool = False) -> None:
        if avg is None:
            self.ping_lbl.setText(i18n.tr("timeout"))
            self.chip.setText(i18n.tr("no reply"))
            self.chip.set_tone("bad")
            self.bar.set_color(theme.BAD)
            self.bar.animate_to(0, 180)
            return
        self.ping_lbl.setText(f"{avg:.0f} ms")
        tone = ("ok" if avg < 80 and loss == 0
                else "warn" if avg < 180 else "bad")
        self.chip.setText(i18n.tr("best") if best else f"loss {loss:.0f}%")
        self.chip.set_tone("ok" if best else tone)
        self.bar.set_color(
            theme.OK if tone == "ok" else theme.WARN if tone == "warn"
            else theme.BAD)
        self.bar.animate_to(max(0.0, 100.0 - min(100.0, avg / 3.0)), 220)

    def reset(self) -> None:
        self.ping_lbl.setText("--")
        self.chip.setText(i18n.tr("idle"))
        self.chip.set_tone(None)
        self.bar.animate_to(0, 150)


class RadarPage(QWidget):
    def __init__(self, cfg: config.ConfigStore, parent=None) -> None:
        super().__init__(parent)
        self.cfg = cfg
        self.dns_worker: dnsbench.DnsBenchWorker | None = None
        self._boost_worker = None
        self._net_worker = None
        self._dns_results: list[dict] = []
        self._ping_history: deque[float | None] = deque(maxlen=60)
        self._loss_history: deque[float] = deque(maxlen=60)
        self._jitter_history: deque[float] = deque(maxlen=60)
        self._spike = None
        self._stress_running = False
        self._stress_cancel = False
        self._stress_state: dict = {"done": 0, "total": 20, "rtts": []}
        # how many packets the stress test sends (segmented pills, v2.0)
        self._stress_count = 20
        self._stress_pills: dict[int, QPushButton] = {}

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        body = QWidget()
        scroll.setWidget(body)
        outer.addWidget(scroll)
        layout = QVBoxLayout(body)
        layout.setContentsMargins(20, 14, 20, 20)
        layout.setSpacing(14)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        titles.setSpacing(2)
        h1 = QLabel("Network Suite")
        h1.setObjectName("h1")
        i18n.bind(h1, "Network Suite")
        self.sub_label = QLabel(
            "Gaming Network Boost, Smart DNS Optimizer, stack repair and a "
            "live latency analyzer with server radar. Probes are read-only.")
        self.sub_label.setObjectName("dim")
        self.sub_label.setWordWrap(True)
        self.sub_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.sub_label, "Gaming Network Boost, Smart DNS "
                                  "Optimizer, stack repair and a live "
                                  "latency analyzer with server radar. "
                                  "Probes are read-only.")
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

        # ---- Unified Network optimizer & anti-lag --------------------- #
        # One card (like the Boost profiles): a 1-click preset button on
        # top, plus an expand arrow for the individual tweaks.
        net = SectionCard("NETWORK OPTIMIZER & ANTI-LAG")
        i18n.bind(net.title_label, "NETWORK OPTIMIZER & ANTI-LAG")
        net.add_header_right(InfoButton(
            "Network optimizer",
            "Nine real latency optimizations for online games. Press Apply "
            "Network Boost for the whole preset - it also speeds up "
            "recovery after packet loss and widens the port pool - or "
            "expand the card and pick individual tweaks. Everything is "
            "recorded, so Restore Defaults on the Boost tab puts it back. "
            "Locked in --preview.",
            "network"))
        self.net_card = net

        boost_row = QHBoxLayout()
        boost_row.setSpacing(10)
        self.btn_gaming_boost = QPushButton(
            "  " + i18n.tr("Apply Network Boost") + "  ")
        self.btn_gaming_boost.setObjectName("primary")
        self.btn_gaming_boost.clicked.connect(self._run_gaming_boost)
        self.boost_status = QLabel(
            "One click accelerates online play: TCP anti-jitter and fast "
            "ACKs, throttling off, NIC power saving off, faster recovery "
            "from lost packets and game QoS (DSCP 46).")
        self.boost_status.setObjectName("faint")
        self.boost_status.setWordWrap(True)
        self.boost_status.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.boost_status, "One click accelerates online play: "
                                     "TCP anti-jitter and fast ACKs, "
                                     "throttling off, NIC power saving "
                                     "off, faster recovery from lost "
                                     "packets and game QoS (DSCP 46).")
        boost_row.addWidget(self.btn_gaming_boost)
        boost_row.addWidget(self.boost_status, 1)
        net.body.addLayout(boost_row)

        net_head = QHBoxLayout()
        net_head.setSpacing(8)
        self.net_arrow = QPushButton("▸")
        self.net_arrow.setObjectName("flat")
        self.net_arrow.setFixedWidth(34)
        self.net_arrow.clicked.connect(self._toggle_net_body)
        self.net_summary = QLabel(
            "Click to expand and configure the network acceleration "
            "settings.")
        self.net_summary.setObjectName("faint")
        self.net_summary.setWordWrap(True)
        self.net_summary.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.net_summary,
                  "Click to expand and configure the network acceleration "
                  "settings.")
        net_head.addWidget(self.net_arrow)
        net_head.addWidget(self.net_summary, 1)
        net.body.addLayout(net_head)

        self.net_body = QWidget()
        net_body_layout = QVBoxLayout(self.net_body)
        net_body_layout.setContentsMargins(0, 8, 0, 0)
        net_body_layout.setSpacing(8)
        net_note = QLabel(
            "These network tweaks apply here instead of on the Boost tab. "
            "Restore Defaults on the Boost tab reverts them.")
        net_note.setObjectName("faint")
        net_note.setWordWrap(True)
        net_note.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(net_note, "These network tweaks apply here instead of on "
                            "the Boost tab. Restore Defaults on the Boost "
                            "tab reverts them.")
        net_body_layout.addWidget(net_note)
        saved_net = self.cfg.get("network.tweaks.enabled")
        if not isinstance(saved_net, list):
            saved_net = ["net_stack", "game_qos", "nic_offload",
                         "tcp_global", "udp_priority", "dns_refresh",
                         "tcp_retry", "port_pool"]
        self.net_toggles: dict[str, AnimatedToggle] = {}
        net_rows = QVBoxLayout()
        net_rows.setSpacing(8)
        for key in ("net_stack", "game_qos", "socket_tuning", "nic_offload",
                    "tcp_global", "udp_priority", "dns_refresh", "tcp_retry",
                    "port_pool"):
            row = NetTweakRow(profiles.TWEAKS[key], key in saved_net,
                              self._on_net_toggle)
            net_rows.addWidget(row)
            self.net_toggles[key] = row.toggle
        net_body_layout.addLayout(net_rows)
        net_apply_row = QHBoxLayout()
        net_apply_row.setSpacing(10)
        self.btn_net_apply = QPushButton(
            "  " + i18n.tr("Apply Selected") + "  ")
        self.btn_net_apply.setObjectName("primary")
        self.btn_net_apply.clicked.connect(self._apply_net_tweaks)
        self.net_status = QLabel("")
        self.net_status.setObjectName("faint")
        self.net_status.setWordWrap(True)
        self.net_status.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        net_apply_row.addWidget(self.btn_net_apply)
        net_apply_row.addWidget(self.net_status, 1)
        net_body_layout.addLayout(net_apply_row)
        net.body.addWidget(self.net_body)
        # starts collapsed - the arrow opens the individual tweaks
        self._net_expanded = False
        self.net_body.setVisible(False)
        layout.addWidget(net)
        self._net_keys = ("net_stack", "game_qos", "socket_tuning",
                          "nic_offload", "tcp_global", "udp_priority",
                          "dns_refresh", "tcp_retry", "port_pool")

        # ---- Stability analyzer + packet stress test ------------------ #
        stab = SectionCard("CONNECTION STABILITY & PACKET LOSS ANALYZER")
        i18n.bind(stab.title_label, "CONNECTION STABILITY & PACKET LOSS ANALYZER")
        stab.add_header_right(InfoButton(
            "Connection stability",
            "Shows live ping, jitter and packet loss for your current "
            "target. The packet stress test sends 10, 20, 30, 50 or 100 "
            "quick pings to reveal loss spikes that a single ping misses. "
            "It is read-only.",
            "safe"))
        self.stab_card = stab
        top = QHBoxLayout()
        top.setSpacing(10)
        self.stab_status = QLabel(i18n.tr("Target: -"))
        self.stab_status.setStyleSheet(
            f"color:{theme.TEXT_DIM}; font-size:9pt;")
        top.addWidget(self.stab_status, 1)
        self.stab_chip = Chip("idle", None)
        top.addWidget(self.stab_chip)
        self.spike_chip = Chip("no spikes", "ok")
        top.addWidget(self.spike_chip)
        stab.body.addLayout(top)

        stats = QHBoxLayout()
        stats.setSpacing(14)
        self.lbl_ping = QLabel("Ping: -")
        self.lbl_jitter = QLabel("Jitter: -")
        self.lbl_loss = QLabel("Loss: -")
        for widget in (self.lbl_ping, self.lbl_jitter, self.lbl_loss):
            widget.setStyleSheet(
                f"color:{theme.TEXT}; font-size:10pt; font-weight:700; "
                'font-family:"Consolas","Cascadia Mono",monospace;')
            stats.addWidget(widget)
        stats.addStretch(1)
        stab.body.addLayout(stats)
        self.stab_bar = ValueBar(8)
        stab.body.addWidget(self.stab_bar)
        self.graph_stab = SplineGraph(
            history=60, height=120, suffix=" ms",
            series=[("ping", "Ping"), ("jitter", "Jitter")])
        stab.body.addWidget(self.graph_stab)

        # ---- packet count pills + target picker (v2.0) --------------- #
        count_row = QHBoxLayout()
        count_row.setSpacing(6)
        for _count in _STRESS_COUNTS:
            pill = QPushButton(str(_count))
            pill.setCheckable(True)
            # never narrower than the button's own text hint (v2.0.1 fix)
            pill.setMinimumWidth(52)
            pill.clicked.connect(
                lambda _=False, c=_count: self._set_stress_count(c))
            self._stress_pills[_count] = pill
            count_row.addWidget(pill)
        count_row.addStretch(1)
        stab.body.addLayout(count_row)

        stress_row = QHBoxLayout()
        stress_row.setSpacing(10)
        self.btn_stress = QPushButton(
            "  " + i18n.tr("Packet Loss Stress Test") + "  ")
        self.btn_stress.setObjectName("ghost")
        self.btn_stress.clicked.connect(self._run_stress)
        # v1.4.0: compact target picker - current target, a region, or a
        # custom IP:Port typed into the checker below.
        self.stress_combo = _NoWheelCombo()
        self.stress_combo.setMinimumWidth(210)
        self._reload_stress_targets()
        self.stress_bar = ValueBar(8)
        self.stress_status = QLabel("")
        self.stress_status.setObjectName("faint")
        self.stress_status.setWordWrap(True)
        self.stress_status.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        stress_row.addWidget(self.btn_stress)
        stress_row.addWidget(self.stress_combo, 0)
        stress_row.addWidget(self.stress_bar, 1)
        stress_row.addWidget(self.stress_status, 1)
        stab.body.addLayout(stress_row)
        self._set_stress_count(self._stress_count)
        layout.addWidget(stab)

        # ---- Regional / game server radar ----------------------------- #
        radar = SectionCard("GAME & REGIONAL SERVER RADAR")
        i18n.bind(radar.title_label, "GAME & REGIONAL SERVER RADAR")
        radar.add_header_right(InfoButton(
            "Server radar",
            "Pings real servers in Russia & CIS, Europe, Asia and the "
            "Americas so you can see which region gives you the lowest "
            "latency. Use the region pills to filter, Ping All to measure "
            "everything and Find Best Server to highlight the fastest "
            "one. Only network probes are sent - nothing is changed.",
            "safe"))
        self.radar_card = radar
        region_row = QHBoxLayout()
        region_row.setSpacing(6)
        self._region = "all"
        self.region_buttons: dict[str, QPushButton] = {}
        for key, label in _REGION_LABELS:
            btn = QPushButton(i18n.tr(label))
            btn.setObjectName("ghost")
            btn.setCheckable(True)
            btn.clicked.connect(
                lambda _=False, k=key: self._set_region(k))
            self.region_buttons[key] = btn
            region_row.addWidget(btn)
        region_row.addStretch(1)
        radar.body.addLayout(region_row)
        controls = QHBoxLayout()
        controls.setSpacing(10)
        self.btn_ping_all = QPushButton("  " + i18n.tr("Ping All") + "  ")
        self.btn_ping_all.setObjectName("primary")
        self.btn_ping_all.clicked.connect(lambda: self._ping_servers(False))
        self.btn_best = QPushButton(i18n.tr("Find Best Server"))
        self.btn_best.setObjectName("ghost")
        self.btn_best.clicked.connect(lambda: self._ping_servers(True))
        self.radar_status = QLabel("")
        self.radar_status.setObjectName("faint")
        self.radar_status.setWordWrap(True)
        self.radar_status.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        controls.addWidget(self.btn_ping_all)
        controls.addWidget(self.btn_best)
        controls.addWidget(self.radar_status, 1)
        radar.body.addLayout(controls)
        self.server_host = QWidget()
        self.server_layout = QVBoxLayout(self.server_host)
        self.server_layout.setContentsMargins(0, 2, 0, 2)
        self.server_layout.setSpacing(7)
        radar.body.addWidget(self.server_host)
        self.server_rows: dict[str, ServerRow] = {}
        self._server_widgets: dict[str, tuple[QWidget, str]] = {}
        servers = self._server_specs()
        for spec in servers:
            if not isinstance(spec, dict):
                continue
            row = ServerRow(spec, self.server_host)
            sid = str(spec.get("id") or spec.get("host"))
            self.server_rows[sid] = row
            self._server_widgets[sid] = (
                row, str(spec.get("region") or "europe"))
            self.server_layout.addWidget(row)
        self._set_region("all")
        layout.addWidget(radar)

        # ---- Smart DNS Optimizer --------------------------------------- #
        dns_card = SectionCard("SMART DNS OPTIMIZER")
        i18n.bind(dns_card.title_label, "SMART DNS OPTIMIZER")
        dns_card.add_header_right(InfoButton(
            "Smart DNS Optimizer",
            "Measures how fast eight public DNS providers answer a real "
            "query, then applies the fastest with one click. Applying DNS "
            "changes Windows settings, so it is locked in --preview. The "
            "benchmark itself is read-only.",
            "network"))
        self.dns_card = dns_card
        self.dns_status = QLabel(
            "Benchmark resolvers (read-only). Apply/flush actions are gated in --preview.")
        self.dns_status.setObjectName("faint")
        self.dns_status.setWordWrap(True)
        self.dns_status.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.dns_status, "Benchmark resolvers (read-only). Apply/flush actions are gated in --preview.")
        dns_card.body.addWidget(self.dns_status)
        self.dns_rows: dict[str, DnsRow] = {}
        for provider in _DNS_PROVIDERS:
            row = DnsRow(provider)
            self.dns_rows[provider] = row
            dns_card.body.addWidget(row)
        dns_controls = QHBoxLayout()
        dns_controls.setSpacing(10)
        self.btn_dns_run = QPushButton("  " + i18n.tr("Run benchmark") + "  ")
        self.btn_dns_run.setObjectName("primary")
        self.btn_dns_run.clicked.connect(self._run_dns)
        self.btn_dns_apply = QPushButton(i18n.tr("Apply Fastest DNS"))
        self.btn_dns_apply.setObjectName("ghost")
        self.btn_dns_apply.setEnabled(False)
        self.btn_dns_apply.clicked.connect(self._apply_dns)
        dns_controls.addWidget(self.btn_dns_run)
        dns_controls.addWidget(self.btn_dns_apply)
        dns_controls.addStretch(1)
        self.current_dns_label = QLabel("Current DNS: ...")
        self.current_dns_label.setStyleSheet(
            f"color:{theme.TEXT_FAINT}; font-size:8.5pt;")
        dns_controls.addWidget(self.current_dns_label)
        dns_card.body.addLayout(dns_controls)
        layout.addWidget(dns_card)

        # ---- 1-Click Network Stack Repair ------------------------------ #
        repair = SectionCard("1-CLICK NETWORK STACK REPAIR")
        i18n.bind(repair.title_label, "1-CLICK NETWORK STACK REPAIR")
        repair.add_header_right(InfoButton(
            "Network Stack Repair",
            "Flushes the DNS resolver cache, clears the ARP/neighbor "
            "cache and resets Winsock to a clean state - the classic "
            "fix for 'can't connect' or weird lag after VPN or DNS "
            "experiments. Nothing is changed until you click the button "
            "(locked in --preview).",
            "network"))
        self.repair_card = repair
        self.btn_flush_full = QPushButton(
            i18n.tr("Flush DNS & ARP + Reset Winsock"))
        self.btn_flush_full.setObjectName("primary")
        self.btn_flush_full.setSizePolicy(QSizePolicy.Policy.Expanding,
                                          QSizePolicy.Policy.Fixed)
        self.btn_flush_full.clicked.connect(self._flush_full)
        self.btn_flush = QPushButton(i18n.tr("Flush DNS / ARP only"))
        self.btn_flush.setObjectName("ghost")
        self.btn_flush.setSizePolicy(QSizePolicy.Policy.Expanding,
                                     QSizePolicy.Policy.Fixed)
        self.btn_flush.clicked.connect(self._flush_dns)
        self.repair_status = QLabel(
            "One click: ipconfig /flushdns + ARP flush + netsh winsock "
            "reset. A reboot finishes the Winsock reset.")
        self.repair_status.setObjectName("faint")
        self.repair_status.setWordWrap(True)
        self.repair_status.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.repair_status, "One click: ipconfig /flushdns + ARP "
                                      "flush + netsh winsock reset. A "
                                      "reboot finishes the Winsock reset.")
        repair_host = QWidget()
        repair_flow = FlowLayout(repair_host, 0, 10, 8)
        repair_flow.addWidget(self.btn_flush_full)
        repair_flow.addWidget(self.btn_flush)
        repair.body.addWidget(repair_host)
        repair.body.addWidget(self.repair_status)
        layout.addWidget(repair)

        # ---- Custom IP:Port checker ----------------------------------- #
        custom = SectionCard("CUSTOM SERVER LATENCY CHECK (IP:PORT)")
        i18n.bind(custom.title_label, "CUSTOM SERVER LATENCY CHECK (IP:PORT)")
        custom.add_header_right(InfoButton(
            "Custom latency check",
            "Pings any host or IP you type. Add a port to use a TCP connect "
            "test, which works even when a server blocks ICMP. Useful for "
            "checking a specific game server.",
            "safe"))
        self.custom_card = custom
        row = QHBoxLayout()
        row.setSpacing(8)
        self.host_input = QLineEdit()
        self.host_input.setPlaceholderText(
            i18n.tr("host or IP (e.g. 1.1.1.1)"))
        self.port_input = QLineEdit()
        self.port_input.setPlaceholderText(
            i18n.tr("port (optional, e.g. 443)"))
        self.port_input.setFixedWidth(130)
        self.btn_check = QPushButton(i18n.tr("Check"))
        self.btn_check.setObjectName("primary")
        self.btn_check.clicked.connect(self._check_custom)
        row.addWidget(self.host_input, 2)
        row.addWidget(self.port_input, 0)
        row.addWidget(self.btn_check)
        custom.body.addLayout(row)

        preset_row = QHBoxLayout()
        preset_row.setSpacing(8)
        self.preset_combo = _NoWheelCombo()
        self.preset_combo.setMinimumWidth(230)
        self.preset_combo.currentIndexChanged.connect(self._apply_preset)
        self.btn_save_preset = QPushButton(i18n.tr("Save preset"))
        self.btn_save_preset.setObjectName("ghost")
        self.btn_save_preset.clicked.connect(self._save_preset)
        preset_row.addWidget(self.preset_combo, 0)
        preset_row.addWidget(self.btn_save_preset)
        preset_row.addStretch(1)
        custom.body.addLayout(preset_row)
        self._reload_presets()

        self.custom_result = QLabel()
        self.custom_result.setObjectName("faint")
        self.custom_result.setWordWrap(True)
        self.custom_result.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.custom_result,
                  "Enter a host/IP and optional port for a quick TCP/ICMP "
                  "latency check.")
        custom.body.addWidget(self.custom_result)
        layout.addWidget(custom)

        layout.addStretch(1)

        # ---- timers --------------------------------------------------- #
        QTimer.singleShot(1200, self._fetch_current_dns)

        self._stress_timer = QTimer(self)
        self._stress_timer.setInterval(150)
        self._stress_timer.timeout.connect(self._update_stress)

    # ---- elevation ----------------------------------------------------- #
    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        # never inherit a stale scroll offset: pin the page to its top
        QTimer.singleShot(0, self._pin_scroll_top)

    def _pin_scroll_top(self) -> None:
        scroll = self.findChild(QScrollArea)
        if scroll is not None:
            scroll.verticalScrollBar().setValue(0)

    def _restart_elevated(self) -> None:
        window = self.window()
        if window is not None:
            window.close()

    # ---- region filter ------------------------------------------------ #
    def _set_region(self, key: str) -> None:
        self._region = key
        for k, btn in self.region_buttons.items():
            active = k == key
            btn.setChecked(active)
            btn.setObjectName("primary" if active else "ghost")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        for _sid, (widget, region) in self._server_widgets.items():
            widget.setVisible(key == "all" or region == key)

    # ---- 1-click gaming boost ------------------------------------------ #
    def _run_gaming_boost(self) -> None:
        if safety.is_preview():
            dialogs.preview_info(self, "Gaming Network Boost")
            return
        if self._boost_worker is not None:
            return
        self.btn_gaming_boost.setEnabled(False)
        self.btn_gaming_boost.setText("  " + i18n.tr("Applying…") + "  ")
        self.boost_status.setText(i18n.tr(
            "Accelerating: TCP anti-jitter, throttling off, NIC power "
            "saving off, DSCP 46 QoS, fast recovery, wide port pool…"))
        worker = dialogs.JobWorker(
            lambda: profiles.apply_gaming_boost(self.cfg), self)
        worker.done.connect(self._on_boost_done)
        worker.finished.connect(worker.deleteLater)
        self._boost_worker = worker
        worker.start()

    def _on_boost_done(self, result: object) -> None:
        self._boost_worker = None
        self.btn_gaming_boost.setEnabled(True)
        self.btn_gaming_boost.setText(
            "  " + i18n.tr("Apply Network Boost") + "  ")
        if isinstance(result, dict):
            if "blocked" in result:
                dialogs.preview_info(self, "Gaming Network Boost")
                self.boost_status.setText(
                    "One click accelerates online play: TCP anti-jitter "
                    "and fast ACKs, throttling off, NIC power saving off, "
                    "faster recovery from lost packets and game QoS "
                    "(DSCP 46).")
                return
            self.boost_status.setText(
                f"Boost failed: {result.get('error', 'unknown error')}")
            dialogs.show_error(
                self, str(result.get("error", "failed")),
                "Gaming Network Boost failed")
            return
        from core.tweaks import ApplyReport
        if not isinstance(result, ApplyReport):
            self.boost_status.setText(str(result))
            return
        if result.fail_count:
            self.boost_status.setText(
                f"Boost applied with notes: {result.ok_count} ok, "
                f"{result.fail_count} need attention. "
                "Run it as administrator for the full stack.")
        else:
            self.boost_status.setText(
                f"Gaming Network Boost applied - {result.ok_count} "
                "step(s) done. Restore Defaults on the Boost tab reverts "
                "everything.")
        dialogs.show_report(self, result, "Gaming Network Boost")

    # ---- network optimizer ------------------------------------------- #
    def _toggle_net_body(self) -> None:
        self._net_expanded = not self._net_expanded
        self.net_arrow.setText("▾" if self._net_expanded else "▸")
        self.net_body.setVisible(self._net_expanded)

    def _net_enabled(self) -> list[str]:
        return [k for k, toggle in self.net_toggles.items()
                if toggle.isChecked()]

    def _on_net_toggle(self, key: str, checked: bool) -> None:  # noqa: ARG002
        try:
            self.cfg.update_local(
                {"network": {"tweaks": {"enabled": self._net_enabled()}}})
        except Exception:  # noqa: BLE001
            log.warning("could not persist network tweaks", exc_info=True)

    def _apply_net_tweaks(self) -> None:
        if self._net_worker is not None:
            return
        keys = self._net_enabled()
        if not keys:
            self.net_status.setText(
                i18n.tr("Select at least one tweak to apply."))
            return
        if safety.is_preview():
            dialogs.preview_info(self, "Apply Selected")
            return
        self.btn_net_apply.setEnabled(False)
        self.net_status.setText(i18n.tr("Applying network tweaks…"))
        worker = dialogs.JobWorker(
            lambda: self._apply_net_job(keys), self)
        worker.done.connect(self._on_net_done)
        worker.finished.connect(worker.deleteLater)
        self._net_worker = worker
        worker.start()

    def _apply_net_job(self, keys: list[str]) -> ApplyReport:
        report = ApplyReport()
        for key in keys:
            sub = profiles.apply_tweak(key, self.cfg)
            report.results += sub.results
            report.per_key[key] = list(sub.results)
        return report

    def _on_net_done(self, result: object) -> None:
        self._net_worker = None
        self.btn_net_apply.setEnabled(True)
        if isinstance(result, dict):
            if "blocked" in result:
                dialogs.preview_info(self, "Apply Selected")
                self.net_status.setText("")
                return
            self.net_status.setText(
                f"{i18n.tr('Action failed')}: "
                f"{result.get('error', 'unknown error')}")
            dialogs.show_error(self, str(result.get("error", "failed")),
                               "Apply Selected")
            return
        if isinstance(result, ApplyReport):
            self.net_status.setText(
                f"{result.ok_count} ok · {result.fail_count} need attention")
            dialogs.show_report(self, result, "Apply Selected")

    # ---- stress target picker ------------------------------------------ #
    def _server_specs(self) -> list[dict]:
        """Configured servers, or the complete built-in list.

        ``config.json`` may be missing when the compiled exe runs from
        another folder - the radar must still show every region.
        """
        from core.radar import DEFAULT_SERVERS

        return self.cfg.get("radar.servers") or DEFAULT_SERVERS

    def _reload_stress_targets(self) -> None:
        """Fill the stress-test target combo: regions, servers, custom."""
        combo = getattr(self, "stress_combo", None)
        if combo is None:
            return
        current = str(self.cfg.get("telemetry.ping_target", "1.1.1.1"))
        combo.blockSignals(True)
        combo.clear()
        combo.addItem(f"Current target ({current})", current)
        for spec in self._server_specs():
            if not isinstance(spec, dict):
                continue
            host = str(spec.get("host") or "")
            if not host:
                continue
            port = spec.get("port")
            target = f"{host}:{port}" if port else host
            name = str(spec.get("name") or spec.get("id") or host)
            combo.addItem(f"{name} ({target})", target)
        custom = "custom"
        combo.addItem(i18n.tr("Custom (type IP:Port below)"), custom)
        combo.blockSignals(False)

    def _stress_target(self) -> str:
        data = self.stress_combo.currentData()
        if data == "custom":
            host = (self.host_input.text() or "").strip()
            port = (self.port_input.text() or "").strip()
            return f"{host}:{port}" if host and port else (host or
                                                           "1.1.1.1")
        return str(data or self.cfg.get("telemetry.ping_target", "1.1.1.1"))

    # ---- stability (fed by telemetry samples) ------------------------- #
    def on_sample(self, sample: dict) -> None:
        host = str(sample.get("ping_target")
                   or self.cfg.get("telemetry.ping_target", "1.1.1.1"))
        self.stab_status.setText(
            i18n.tr("Target: {host} (live telemetry ping)").format(host=host))
        rtt = sample.get("ping_ms")
        jitter = float(sample.get("jitter_ms") or 0.0)
        loss = float(sample.get("loss_pct") or 0.0)
        self._ping_history.append(float(rtt) if rtt is not None else None)
        self._loss_history.append(loss)
        self._jitter_history.append(jitter)
        ping_txt = f"{float(rtt):.0f} ms" if rtt is not None else "timeout"
        self.lbl_ping.setText(f"Ping: {ping_txt}")
        self.lbl_jitter.setText(f"Jitter: {jitter:.0f} ms")
        self.lbl_loss.setText(f"Loss: {loss:.0f}%")
        known = [v for v in self._ping_history if v is not None]
        spike = None
        if rtt is None:
            spike = "Packet timeout detected"
        elif len(known) >= 5:
            avg = sum(known[-10:]) / len(known[-10:])
            if float(rtt) > max(120, avg * 2.2):
                spike = f"Latency spike: {float(rtt):.0f} ms (avg {avg:.0f} ms)"
        if loss >= 10 and spike is None:
            spike = f"High packet loss: {loss:.0f}%"
        if spike:
            self.spike_chip.setText(spike)
            self.spike_chip.set_tone("bad")
            self.stab_chip.setText(i18n.tr("unstable"))
            self.stab_chip.set_tone("bad")
        else:
            self.spike_chip.setText(i18n.tr("stable"))
            self.spike_chip.set_tone("ok")
            self.stab_chip.setText(i18n.tr("live"))
            self.stab_chip.set_tone("accent")
        score = 100.0
        if rtt is not None:
            score = max(0.0, 100.0 - min(
                100.0, (float(rtt) / 2.0) + jitter * 2 + loss * 2))
        else:
            score = max(0.0, 40.0 - loss)
        self.stab_bar.set_color(
            theme.BAD if score < 35 else theme.WARN if score < 65
            else theme.accent())
        self.stab_bar.animate_to(score, 250)
        ping_series = list(self._ping_history)
        jitter_series = list(self._jitter_history)
        if len(jitter_series) < len(ping_series):
            jitter_series = ([0.0] * (len(ping_series) - len(jitter_series))
                             + jitter_series)
        self.graph_stab.set_all({
            "ping": ping_series,
            "jitter": jitter_series[-len(ping_series):],
        })

    # ---- packet stress test ------------------------------------------- #
    def _set_stress_count(self, count: int) -> None:
        """Select how many packets the stress test sends (pills)."""
        count = int(count)
        if self._stress_running or count not in _STRESS_COUNTS:
            return
        self._stress_count = count
        for value, btn in self._stress_pills.items():
            active = value == count
            btn.setChecked(active)
            btn.setObjectName("primary" if active else "ghost")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _run_stress(self) -> None:
        if self._stress_running:
            self._stress_cancel = True
            self.btn_stress.setText(i18n.tr("cancelling…"))
            return
        host_spec = self._stress_target()
        host, _, port_s = host_spec.partition(":")
        port = int(port_s) if port_s.isdigit() else None
        count = int(self._stress_count)
        self._stress_running = True
        self._stress_cancel = False
        self._stress_state = {"done": 0, "total": count, "rtts": []}
        self.btn_stress.setText("  " + i18n.tr("Stop stress test") + "  ")
        self.stress_status.setText(f"{count} pings to {host_spec}…")
        self.stress_bar.set_color(theme.accent())
        self.stress_bar.animate_to(0, 120)
        self._stress_timer.start()

        def work() -> dict:
            def progress(done: int, total: int, rtt) -> None:
                self._stress_state["done"] = done
                self._stress_state["total"] = total
                if rtt is not None:
                    self._stress_state["rtts"].append(rtt)

            if port is not None:
                from utils.netutils import tcp_ping_stress
                return tcp_ping_stress(
                    host, port, count=count, timeout_ms=800,
                    progress=progress,
                    cancelled=lambda: self._stress_cancel)
            return ping_stress(
                host, count=count, timeout_ms=800, progress=progress,
                cancelled=lambda: self._stress_cancel)

        worker = dialogs.JobWorker(work, self)
        worker.done.connect(self._on_stress_done)
        worker.finished.connect(worker.deleteLater)
        self._stress_worker = worker
        worker.start()

    @guarded
    def _update_stress(self) -> None:
        state = self._stress_state
        done, total = int(state.get("done", 0)), int(state.get("total", 20))
        pct = (done / total * 100.0) if total else 0.0
        self.stress_bar.animate_to(pct, 120)
        rtts = list(state.get("rtts", []))
        if rtts:
            self.stress_status.setText(
                f"{done}/{total} packets  ·  avg {sum(rtts) / len(rtts):.0f} ms"
                f"  ·  loss {loss_pct(done, len(rtts)):.0f}%")
        else:
            self.stress_status.setText(f"{done}/{total} packets…")

    def _on_stress_done(self, result: object) -> None:
        self._stress_running = False
        self._stress_timer.stop()
        self.btn_stress.setText(
            "  " + i18n.tr("Packet Loss Stress Test") + "  ")
        if not isinstance(result, dict) or "error" in result:
            self.stress_status.setText(
                f"stress test failed: {result.get('error') if isinstance(result, dict) else result}")
            return
        self.stress_bar.animate_to(
            100.0 - float(result.get("loss_pct") or 0), 250)
        self.stress_status.setText(
            f"sent {result.get('sent')}  ·  received {result.get('received')}"
            f"  ·  loss {result.get('loss_pct')}%  ·  "
            f"min {result.get('min')} / avg {result.get('avg')} / "
            f"max {result.get('max')} ms  ·  jitter {result.get('jitter')} ms")

    # ---- server radar ------------------------------------------------ #
    def _ping_servers(self, find_best: bool) -> None:
        if getattr(self, "_radar_busy", False):
            return
        servers = [s for s in self._server_specs()
                   if isinstance(s, dict)]
        if not servers:
            self.radar_status.setText(i18n.tr("No servers configured."))
            return
        self._radar_busy = True
        self.btn_ping_all.setEnabled(False)
        self.btn_best.setEnabled(False)
        self.radar_status.setText(
            f"Pinging {len(servers)} servers…")
        for row in self.server_rows.values():
            row.reset()

        def work() -> list[dict]:
            results: list[dict] = []
            for spec in servers:
                host = str(spec.get("host") or "")
                port = spec.get("port")
                if port:
                    rtts = tcp_rtts(host, int(port), count=2,
                                    timeout_ms=900)
                else:
                    rtts = ping_rtts(host, count=2, timeout_ms=900)
                avg = round(sum(rtts) / len(rtts), 1) if rtts else None
                results.append({
                    "id": str(spec.get("id") or host),
                    "avg": avg,
                    "loss": loss_pct(2, len(rtts)),
                })
            return results

        worker = dialogs.JobWorker(work, self)
        worker.done.connect(
            lambda results: self._on_servers_done(results, find_best))
        worker.finished.connect(worker.deleteLater)
        self._radar_worker = worker
        worker.start()

    def _on_servers_done(self, results: object, find_best: bool) -> None:
        self._radar_busy = False
        self.btn_ping_all.setEnabled(True)
        self.btn_best.setEnabled(True)
        if not isinstance(results, list):
            self.radar_status.setText(
                f"Ping failed: {results.get('error') if isinstance(results, dict) else results}")
            return
        best = min((r for r in results if r.get("avg") is not None),
                   key=lambda r: r["avg"], default=None)
        for result in results:
            row = self.server_rows.get(str(result.get("id")))
            if row is not None:
                row.set_result(result.get("avg"),
                               float(result.get("loss") or 0),
                               best=bool(find_best and best is not None
                                         and result.get("id") == best.get("id")))
        measured = [r for r in results if r.get("avg") is not None]
        if not measured:
            self.radar_status.setText(
            i18n.tr("No server replied (timeouts)."))
            return
        if find_best and best is not None:
            spec = next((s for s in self._server_specs()
                         if isinstance(s, dict)
                         and str(s.get("id")) == str(best.get("id"))), {})
            self.radar_status.setText(
                f"Best server: {spec.get('name', best.get('id'))} "
                f"({best.get('avg')} ms)")
        else:
            avg = sum(r["avg"] for r in measured) / len(measured)
            self.radar_status.setText(
                f"{len(measured)}/{len(results)} replied  ·  "
                f"average {avg:.0f} ms")

    # ---- DNS ---------------------------------------------------------- #
    def _run_dns(self) -> None:
        if self.dns_worker is not None and self.dns_worker.isRunning():
            return
        self.btn_dns_run.setEnabled(False)
        self.btn_dns_run.setText(i18n.tr("Benchmarking..."))
        for row in self.dns_rows.values():
            row.reset()
        self.dns_status.setText(i18n.tr(
            "Running DNS benchmark (UDP queries, read-only)..."))
        worker = dnsbench.DnsBenchWorker(self)
        worker.row_ready.connect(self._on_dns_row)
        worker.finished_bench.connect(self._on_dns_done)
        worker.finished.connect(lambda: (
            self.btn_dns_run.setEnabled(True),
            self.btn_dns_run.setText("  " + i18n.tr("Run benchmark") + "  ")))
        worker.finished.connect(worker.deleteLater)
        self.dns_worker = worker
        worker.start()

    def _on_dns_row(self, stats: dict) -> None:
        row = self.dns_rows.get(str(stats.get("provider") or ""))
        if row:
            row.set_stats(stats)

    def _on_dns_done(self, results: list) -> None:
        self._dns_results = list(results)
        for res in results:
            row = self.dns_rows.get(str(res.get("provider") or ""))
            if row:
                row.set_stats(dict(res, best=True))
        if results:
            best = results[0]
            self.dns_status.setText(
                f"Fastest: {best.get('provider')} ({best.get('server')}) "
                f"avg {best.get('avg')} ms. You can apply it (gated in preview).")
            self.btn_dns_apply.setEnabled(True)
        else:
            self.dns_status.setText(i18n.tr("No DNS results."))

    def _apply_dns(self) -> None:
        if safety.is_preview():
            dialogs.preview_info(self, "Apply Fastest DNS")
            return
        if not self._dns_results:
            return
        best = self._dns_results[0]
        servers = [str(best.get("server"))]
        for res in self._dns_results[1:]:
            if res.get("provider") == best.get("provider"):
                servers.append(str(res.get("server")))
                break

        def work():
            return dnsbench.apply_fastest(servers, self.cfg)

        worker = dialogs.JobWorker(work, self)
        worker.done.connect(self._on_dns_applied)
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def _on_dns_applied(self, result) -> None:
        if isinstance(result, dict) and "error" in result:
            self.dns_status.setText(f"Apply failed: {result['error']}")
            return
        self.dns_status.setText(str(result))
        self._fetch_current_dns()

    def _flush_dns(self) -> None:
        if safety.is_preview():
            dialogs.preview_info(self, "Flush DNS / ARP only")
            return
        self.repair_status.setText(
            i18n.tr("Flushing DNS resolver + ARP cache…"))
        worker = dialogs.JobWorker(dnsbench.flush, self)
        worker.done.connect(lambda r: self.repair_status.setText(
            str(r.get("error") if isinstance(r, dict) and "error" in r else r)))
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def _flush_full(self) -> None:
        if safety.is_preview():
            dialogs.preview_info(
                self, "Flush DNS & ARP + Reset Winsock")
            return
        self.repair_status.setText(i18n.tr(
            "Flushing DNS + ARP and resetting Winsock…"))
        worker = dialogs.JobWorker(dnsbench.flush_full, self)
        worker.done.connect(self._on_repair_done)
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def _on_repair_done(self, result: object) -> None:
        if isinstance(result, dict) and "error" in result:
            self.repair_status.setText(f"Repair failed: {result['error']}")
            return
        self.repair_status.setText(
            str(result) + "  ·  reboot finishes the Winsock reset.")

    def _fetch_current_dns(self) -> None:
        worker = dialogs.JobWorker(dnsbench.current_dns, self)
        worker.done.connect(lambda r: self.current_dns_label.setText(
            f"Current DNS: {r}" if isinstance(r, str)
            else "Current DNS: unknown"))
        worker.finished.connect(worker.deleteLater)
        worker.start()

    # ---- custom checker + presets ------------------------------------ #
    def _reload_presets(self) -> None:
        self.preset_combo.blockSignals(True)
        self.preset_combo.clear()
        # named game / DNS presets first, then the plain defaults, then
        # anything the user saved - every IP:Port appears exactly once
        seen: set[str] = set()
        for name, target in _GAME_PRESETS:
            if target in seen:
                continue
            seen.add(target)
            self.preset_combo.addItem(f"{name}  ·  {target}", target)
        for text in _DEFAULT_PRESETS:
            if text in seen:
                continue
            seen.add(text)
            self.preset_combo.addItem(text, text)
        for item in (self.cfg.get("radar.custom") or []):
            text = str(item)
            if text and text not in seen:
                seen.add(text)
                self.preset_combo.addItem(text, text)
        self.preset_combo.blockSignals(False)

    def _apply_preset(self, index: int) -> None:
        text = str(self.preset_combo.itemData(index) or "")
        if not text:
            return
        host, _, port = text.partition(":")
        self.host_input.setText(host)
        self.port_input.setText(port)

    def _save_preset(self) -> None:
        host = (self.host_input.text() or "").strip()
        if not host:
            return
        port = (self.port_input.text() or "").strip()
        entry = f"{host}:{port}" if port else host
        current = list(self.cfg.get("radar.custom") or [])
        if entry not in current:
            current.append(entry)
            self.cfg.update_local({"radar": {"custom": current}})
        self._reload_presets()
        index = self.preset_combo.findData(entry)
        if index >= 0:
            self.preset_combo.setCurrentIndex(index)

    def _check_custom(self) -> None:
        host = (self.host_input.text() or "").strip()
        port_s = (self.port_input.text() or "").strip()
        if not host:
            self.custom_result.setText(
                i18n.tr("Enter a host or IP address."))
            return
        port = None
        if port_s:
            try:
                port = int(port_s)
            except ValueError:
                self.custom_result.setText(
                    i18n.tr("Port must be a number."))
                return
        self.custom_result.setText(i18n.tr("Checking..."))

        def work() -> str:
            if port:
                rtts = tcp_rtts(host, port, count=4, timeout_ms=1200)
                mode = f"TCP {host}:{port}"
            else:
                rtts = ping_rtts(host, count=4, timeout_ms=1000)
                mode = f"ICMP {host}"
            if not rtts:
                return f"{mode} - no reply / timeout."
            avg = sum(rtts) / len(rtts)
            return (f"{mode} - avg {avg:.0f} ms, min {min(rtts):.0f} ms, "
                    f"max {max(rtts):.0f} ms, jitter {jitter_of(rtts):.0f} ms, "
                    f"loss {loss_pct(4, len(rtts)):.0f}%")

        worker = dialogs.JobWorker(work, self)
        worker.done.connect(lambda r: self.custom_result.setText(
            str(r.get("error") if isinstance(r, dict) and "error" in r else r)))
        worker.finished.connect(worker.deleteLater)
        worker.start()

    def refresh_theme(self) -> None:
        self.admin_banner.refresh_theme()
        self.update()

    def shutdown(self) -> None:
        try:
            self._stress_timer.stop()
        except Exception:  # noqa: BLE001
            pass
        self._stress_cancel = True
        if self.dns_worker is not None:
            try:
                self.dns_worker.stop()
                self.dns_worker.wait(1500)
            except Exception:  # noqa: BLE001
                pass
        self.dns_worker = None

