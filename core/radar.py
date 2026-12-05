"""Game server ping radar (100% read-only).

ICMP tests use the Windows ``ping`` binary (works without admin), TCP
tests do plain connect timing -- ideal for ``IP:Port`` game servers such
as Rust (28015) or CS2 (27015+).

v1.5.0 groups the built-in servers by region (Russia & CIS, Europe,
Asia, Americas) so the radar can be filtered with compact pills.

Servers run in parallel on a small thread pool so one dead host never
stalls the whole cycle.
"""

from __future__ import annotations

import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass

from PyQt6.QtCore import QThread, pyqtSignal

from core import config
from utils.netutils import (
    jitter_of,
    loss_pct,
    ping_rtts,
    quality,
    resolve,
    tcp_rtts,
)

log = logging.getLogger(__name__)

REGIONS = ("russia_cis", "europe", "asia", "americas")


@dataclass
class RadarServer:
    id: str
    name: str
    host: str
    port: int | None = None
    custom: bool = False
    region: str = "europe"

    @property
    def mode(self) -> str:
        return "tcp" if self.port else "icmp"

    @property
    def target(self) -> str:
        return f"{self.host}:{self.port}" if self.port else self.host


def servers_from_config(cfg: config.ConfigStore | None = None) -> list[RadarServer]:
    """Built-in regional rows followed by the user's custom rows."""
    cfg = cfg or config.store
    out: list[RadarServer] = []
    for item in cfg.get("radar.servers") or []:
        region = str(item.get("region") or "")
        if region not in REGIONS:
            region = "europe"
        out.append(RadarServer(
            id=str(item.get("id") or item.get("host")),
            name=str(item.get("name") or item.get("host")),
            host=str(item.get("host") or ""),
            port=int(item["port"]) if item.get("port") else None,
            region=region,
        ))
    for i, item in enumerate(cfg.get("radar.custom") or []):
        out.append(RadarServer(
            id=f"custom-{i}",
            name=str(item.get("name") or item.get("host")),
            host=str(item.get("host") or ""),
            port=int(item["port"]) if item.get("port") else None,
            custom=True,
            region="europe",
        ))
    return [s for s in out if s.host]


class RadarWorker(QThread):
    """Pings every server each cycle and emits per-server results."""

    server_updated = pyqtSignal(str, dict)  # server id -> stats

    def __init__(self, servers: list[RadarServer],
                 cfg: config.ConfigStore, parent=None) -> None:
        super().__init__(parent)
        self.servers = servers
        self.cfg = cfg
        self._stop = False

        self.packets = max(1, int(cfg.get("radar.packets", 4)))
        self.timeout_ms = max(300, int(cfg.get("radar.timeout_ms", 1200)))
        self.pause_ms = max(500, int(cfg.get("radar.pause_ms", 2500)))

    def stop(self) -> None:
        self._stop = True

    # ------------------------------------------------------------------ #
    def run(self) -> None:
        log.info("radar started for %d server(s)", len(self.servers))
        while not self._stop:
            results = self._run_cycle()
            for server_id, stats in results:
                if self._stop:
                    break
                self.server_updated.emit(server_id, stats)
            self._sleep_interruptible(self.pause_ms / 1000.0)
        log.info("radar stopped")

    def _run_cycle(self) -> list[tuple[str, dict]]:
        out: list[tuple[str, dict]] = []
        workers = min(6, max(1, len(self.servers)))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(self._test, s): s for s in self.servers}
            for future in as_completed(futures):
                server = futures[future]
                try:
                    stats = future.result()
                except Exception as exc:  # noqa: BLE001
                    stats = {"error": str(exc), "mode": server.mode}
                out.append((server.id, stats))
                if self._stop:
                    break
        return out

    # ------------------------------------------------------------------ #
    def _test(self, server: RadarServer) -> dict:
        host = server.host
        ip = resolve(host)
        if not ip:
            return {"mode": server.mode, "error": "DNS failed",
                    "ip": None, "loss": 100.0, "avg": None, "jitter": 0.0,
                    "sent": 0, "recv": 0}

        if server.port:
            rtts = tcp_rtts(ip, server.port, count=self.packets,
                            timeout_ms=self.timeout_ms)
        else:
            rtts = ping_rtts(ip, count=self.packets, timeout_ms=self.timeout_ms)

        sent, recv = self.packets, len(rtts)
        loss = loss_pct(sent, recv)
        avg = round(sum(rtts) / len(rtts)) if rtts else None
        stats = {
            "mode": server.mode,
            "ip": ip,
            "avg": avg,
            "min": min(rtts) if rtts else None,
            "max": max(rtts) if rtts else None,
            "jitter": jitter_of(rtts),
            "loss": loss,
            "sent": sent,
            "recv": recv,
        }
        stats["quality"] = quality(stats["avg"], loss)
        if recv == 0:
            stats["error"] = "no reply (timeout)"
        return stats

    def _sleep_interruptible(self, seconds: float) -> None:
        deadline = time.time() + seconds
        while not self._stop and time.time() < deadline:
            time.sleep(0.1)
