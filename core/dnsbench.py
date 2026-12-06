"""DNS benchmark + apply + flush (v1.4.0 Network Suite).

* benchmark / DnsBenchWorker - read-only: raw UDP A-record queries.
* apply_fastest - mutation: switches active NIC DNS (gated/preview-blocked).
* flush - mutation: ipconfig /flushdns + arp -d * (gated).
* flush_full - mutation: DNS + ARP + Winsock reset catalog (gated).
"""

from __future__ import annotations

import logging
import random
import socket
import struct
import time

from PyQt6.QtCore import QThread, pyqtSignal

from core import config, safety
from utils.win_utils import run_hidden, run_powershell

log = logging.getLogger(__name__)

# provider -> candidate resolvers (best of each provider wins)
RESOLVERS: list[tuple[str, str]] = [
    ("Cloudflare", "1.1.1.1"),
    ("Cloudflare", "1.0.0.1"),
    ("Google", "8.8.8.8"),
    ("Google", "8.8.4.4"),
    ("Yandex", "77.88.8.1"),
    ("Yandex", "77.88.8.2"),
    ("Quad9", "9.9.9.9"),
    ("Quad9", "149.112.112.112"),
    ("AdGuard", "94.140.14.14"),
    ("AdGuard", "94.140.15.15"),
    ("OpenDNS", "208.67.222.222"),
    ("OpenDNS", "208.67.220.220"),
    ("NextDNS", "45.90.28.0"),
    ("NextDNS", "45.90.30.0"),
    ("Comodo Secure", "8.26.56.26"),
    ("Comodo Secure", "8.20.247.20"),
]

QUERY_NAME = "example.com"
QUERIES_PER_SERVER = 3
TIMEOUT_S = 1.5


def _build_query(name: str) -> tuple[bytes, int]:
    tid = random.randint(0, 0xFFFF)
    header = struct.pack(">HHHHHH", tid, 0x0100, 1, 0, 0, 0)
    qname = b"".join(
        bytes([len(label)]) + label.encode("ascii")
        for label in name.split(".") if label
    ) + b"\x00"
    question = qname + struct.pack(">HH", 1, 1)
    return header + question, tid


def _parse_reply(data: bytes, tid: int) -> bool:
    if len(data) < 12:
        return False
    resp_tid, flags = struct.unpack(">HH", data[:4])
    if resp_tid != tid:
        return False
    rcode = flags & 0x000F
    return rcode == 0


def query_ms(server: str, name: str = QUERY_NAME,
             timeout: float = TIMEOUT_S) -> float | None:
    payload, tid = _build_query(name)
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(timeout)
            started = time.perf_counter()
            sock.sendto(payload, (server, 53))
            data, _ = sock.recvfrom(512)
            elapsed = (time.perf_counter() - started) * 1000.0
    except OSError:
        return None
    if not _parse_reply(data, tid):
        return None
    return round(elapsed, 1)


def benchmark_server(server: str) -> dict:
    query_ms(server)  # warmup
    samples = [ms for ms in (query_ms(server) for _ in range(QUERIES_PER_SERVER))
               if ms is not None]
    if not samples:
        return {"server": server, "ok": False, "avg": None,
                "min": None, "loss": 100.0}
    return {
        "server": server,
        "ok": True,
        "avg": round(sum(samples) / len(samples), 1),
        "min": round(min(samples), 1),
        "loss": round((QUERIES_PER_SERVER - len(samples))
                      / QUERIES_PER_SERVER * 100.0),
    }


class DnsBenchWorker(QThread):
    row_ready = pyqtSignal(dict)
    finished_bench = pyqtSignal(list)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._stop = False

    def stop(self) -> None:
        self._stop = True

    def run(self) -> None:
        results: list[dict] = []
        try:
            for provider, server in RESOLVERS:
                if self._stop:
                    return
                try:
                    stats = benchmark_server(server)
                except Exception:  # noqa: BLE001 - one server must not stop
                    log.exception("DNS benchmark failed for %s", server)
                    continue
                stats["provider"] = provider
                results.append(stats)
                self.row_ready.emit(dict(stats))
            if self._stop:
                return
            self.finished_bench.emit(self._group(results))
        except Exception:  # noqa: BLE001 - the worker must never die
            log.exception("DNS benchmark worker failed")
            self.finished_bench.emit([])

    @staticmethod
    def _group(results: list[dict]) -> list[dict]:
        grouped: dict[str, dict] = {}
        for row in results:
            provider = str(row["provider"])
            best = grouped.get(provider)
            if best is None:
                grouped[provider] = row
                continue
            a, b = best.get("avg"), row.get("avg")
            if a is None and b is not None:
                grouped[provider] = row
            elif b is not None and a is not None and b < a:
                grouped[provider] = row
        order = ["Cloudflare", "Google", "Yandex", "Quad9", "AdGuard",
                 "OpenDNS", "NextDNS", "Comodo Secure"]
        out = [grouped[p] for p in order if p in grouped]
        out += [v for k, v in grouped.items() if k not in order]
        return out


_PS_CURRENT = """
$if = Get-NetRoute -AddressFamily IPv4 -DestinationPrefix '0.0.0.0/0' `
    -ErrorAction SilentlyContinue | Sort-Object RouteMetric |
    Select-Object -First 1 -Expand InterfaceAlias
if (-not $if) { Write-Output 'NONE'; exit 0 }
$s = (Get-DnsClientServerAddress -InterfaceAlias $if -AddressFamily IPv4 `
    -ErrorAction SilentlyContinue).ServerAddresses
if ($s) { Write-Output ($s -join ',') } else { Write-Output 'DHCP' }
"""


def current_dns() -> str:
    ok, out = run_powershell(_PS_CURRENT, timeout=20)
    if not ok:
        return "?"
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    return lines[-1] if lines else "?"


def apply_fastest(servers: list[str],
                  cfg: config.ConfigStore | None = None) -> str:
    cfg = cfg or config.store
    safety.require_live("Apply Fastest DNS")
    if not servers:
        raise ValueError("No DNS servers to apply.")

    quoted = ", ".join(f"'{s}'" for s in servers)
    script = f"""
$if = Get-NetRoute -AddressFamily IPv4 -DestinationPrefix '0.0.0.0/0' `
    -ErrorAction SilentlyContinue | Sort-Object RouteMetric |
    Select-Object -First 1 -Expand InterfaceAlias
if (-not $if) {{ Write-Output 'ERR:NOIF'; exit 1 }}
$prev = (Get-DnsClientServerAddress -InterfaceAlias $if -AddressFamily IPv4 `
    -ErrorAction SilentlyContinue).ServerAddresses
if ($prev) {{ Write-Output ('PREV=' + ($prev -join ',')) }} else {{ Write-Output 'PREV=DHCP' }}
Set-DnsClientServerAddress -InterfaceAlias $if `
    -ServerAddresses @({quoted}) -ErrorAction Stop
Write-Output ('OK=' + $if)
"""
    ok, out = run_powershell(script, timeout=30)
    text = out.strip()
    if not ok or "ERR:" in text:
        log.warning("apply DNS failed: %s", text[:300])
        raise RuntimeError("Could not change DNS - run CloudPulse as administrator.")
    state = cfg.load_state()
    prev = "DHCP"
    for line in text.splitlines():
        if line.startswith("PREV="):
            prev = line.split("=", 1)[1] or "DHCP"
    state["dns"] = {"previous": prev, "applied": ",".join(servers)}
    cfg.save_state(state)
    log.info("DNS applied: %s (previous: %s)", ",".join(servers), prev)
    return f"DNS set to {', '.join(servers)} (was {prev})."


def revert_dns(cfg: config.ConfigStore | None = None) -> str | None:
    cfg = cfg or config.store
    safety.require_live("Restore DNS")
    state = cfg.load_state()
    dns_state = state.get("dns")
    if not dns_state:
        return None
    previous = str(dns_state.get("previous") or "DHCP")
    if previous == "DHCP":
        script = """
$if = Get-NetRoute -AddressFamily IPv4 -DestinationPrefix '0.0.0.0/0' `
    -ErrorAction SilentlyContinue | Sort-Object RouteMetric |
    Select-Object -First 1 -Expand InterfaceAlias
if ($if) { Set-DnsClientServerAddress -InterfaceAlias $if -ResetServerAddresses }
Write-Output 'OK'
"""
    else:
        quoted = ", ".join(f"'{s.strip()}'"
                           for s in previous.split(",") if s.strip())
        script = f"""
$if = Get-NetRoute -AddressFamily IPv4 -DestinationPrefix '0.0.0.0/0' `
    -ErrorAction SilentlyContinue | Sort-Object RouteMetric |
    Select-Object -First 1 -Expand InterfaceAlias
if ($if) {{ Set-DnsClientServerAddress -InterfaceAlias $if -ServerAddresses @({quoted}) }}
Write-Output 'OK'
"""
    ok, out = run_powershell(script, timeout=30)
    if ok and "OK" in out:
        state.pop("dns", None)
        cfg.save_state(state)
        return f"DNS restored to {previous}."
    log.warning("revert DNS failed: %s", out[:200])
    raise RuntimeError("Could not restore DNS - administrator required.")


def flush() -> str:
    safety.require_live("Flush DNS/ARP")
    messages: list[str] = []
    try:
        cp = run_hidden(["ipconfig", "/flushdns"], timeout=10)
        messages.append("DNS cache flushed" if cp.returncode == 0 else "ipconfig failed")
    except Exception as exc:  # noqa: BLE001
        messages.append(f"ipconfig failed: {exc}")
    try:
        cp = run_hidden(["arp", "-d", "*"], timeout=10)
        messages.append("ARP table cleared" if cp.returncode == 0 else "ARP clear skipped")
    except Exception as exc:  # noqa: BLE001
        messages.append(f"ARP failed: {exc}")
    log.info("flush: %s", "; ".join(messages))
    return "; ".join(messages)


def flush_full() -> str:
    """Full network flush: DNS + ARP + Winsock reset (gated, reboot recommended)."""
    safety.require_live("Full Network Flush")
    messages: list[str] = [flush.__wrapped__() if hasattr(flush, '__wrapped__') else None]  # not used
    # Call inner operations directly (we already passed safety gate)
    messages = []
    try:
        cp = run_hidden(["ipconfig", "/flushdns"], timeout=10)
        messages.append("DNS cache flushed" if cp.returncode == 0 else "DNS flush failed")
    except Exception as exc:  # noqa: BLE001
        messages.append(f"DNS flush failed: {exc}")
    try:
        cp = run_hidden(["arp", "-d", "*"], timeout=10)
        messages.append("ARP table cleared" if cp.returncode == 0 else "ARP clear skipped")
    except Exception as exc:  # noqa: BLE001
        messages.append(f"ARP failed: {exc}")
    try:
        cp = run_hidden(["netsh", "winsock", "reset"], timeout=20)
        messages.append("Winsock catalog reset (reboot recommended)" if cp.returncode == 0
                        else "Winsock reset failed/admin required")
    except Exception as exc:  # noqa: BLE001
        messages.append(f"Winsock reset failed: {exc}")
    log.info("full flush: %s", "; ".join(messages))
    return "; ".join(messages)
