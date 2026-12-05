"""Read-only ping / TCP-connect measurements (locale-proof parsing).

Windows ``ping`` output is localised (on a Russian system it prints
``время=25мс``), therefore replies are parsed at *byte* level with an
ASCII-only pattern that keys on ``TTL=`` -- present in every locale.
"""

from __future__ import annotations

import logging
import re
import socket
import time

from utils.win_utils import run_hidden

log = logging.getLogger(__name__)

# "число байт=32 время=25мс TTL=55" / "bytes=32 time=25ms TTL=55"
# -> match the digits directly before the unit, then "TTL=".
_RTT_RE = re.compile(rb"[=<](\d+)[^0-9]*TTL=")


def resolve(host: str) -> str | None:
    """Resolve a hostname to an IPv4 address (``None`` on failure)."""
    try:
        return socket.getaddrinfo(host, None, socket.AF_INET)[0][4][0]
    except OSError as exc:
        log.debug("DNS failed for %s: %s", host, exc)
        return None


def ping_rtts(host: str, count: int = 1, timeout_ms: int = 1000) -> list[int]:
    """ICMP ping; returns RTTs (ms) of the replies that arrived."""
    if not host:
        return []
    budget = max(5.0, count * (timeout_ms / 1000.0) + 5.0)
    try:
        cp = run_hidden(
            ["ping", "-4", "-n", str(max(1, count)), "-w", str(int(timeout_ms)), host],
            timeout=budget,
        )
    except Exception as exc:  # noqa: BLE001
        log.debug("ping %s failed: %s", host, exc)
        return []
    return [int(m.group(1)) for m in _RTT_RE.finditer(cp.stdout)]


def tcp_rtts(host: str, port: int, count: int = 4,
             timeout_ms: int = 1200) -> list[int]:
    """TCP connect timings (ms) -- works when ICMP is filtered."""
    rtts: list[int] = []
    timeout_s = max(0.3, timeout_ms / 1000.0)
    for _ in range(max(1, count)):
        started = time.perf_counter()
        try:
            sock = socket.create_connection((host, port), timeout=timeout_s)
            sock.close()
            rtts.append(int((time.perf_counter() - started) * 1000))
        except OSError:
            pass
        time.sleep(0.12)
    return rtts


def jitter_of(rtts: list[int]) -> float:
    """Mean absolute difference between consecutive RTTs (RFC 3550 style)."""
    if len(rtts) < 2:
        return 0.0
    diffs = [abs(rtts[i] - rtts[i - 1]) for i in range(1, len(rtts))]
    return round(sum(diffs) / len(diffs), 1)


def loss_pct(sent: int, received: int) -> float:
    if sent <= 0:
        return 100.0
    return round(max(0.0, (sent - received) / sent * 100.0), 1)


def quality(ping_ms: float | None, loss: float) -> str:
    """Return ``good`` / ``fair`` / ``bad`` for soft status colouring."""
    if ping_ms is None or loss >= 50:
        return "bad"
    if ping_ms <= 60 and loss == 0:
        return "good"
    if ping_ms <= 130 and loss <= 10:
        return "fair"
    return "bad" if ping_ms > 250 or loss > 25 else "fair"


# --------------------------------------------------------------------------- #
# Addresses (read-only)
# --------------------------------------------------------------------------- #
def local_ip() -> str | None:
    """LAN IPv4 of the default route (a UDP 'connect' sends no packets)."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.settimeout(0.3)
        sock.connect(("1.1.1.1", 80))
        ip = str(sock.getsockname()[0])
        return ip if ip and not ip.startswith("127.") else None
    except OSError:
        return None
    finally:
        sock.close()


_IP_RE = re.compile(r"\d{1,3}(?:\.\d{1,3}){3}")


def public_ip(timeout: float = 4.0) -> str | None:
    """Public IPv4 via a plain HTTPS echo (read-only; never cached)."""
    import urllib.request

    for url in ("https://api.ipify.org", "https://ifconfig.me/ip",
                "https://icanhazip.com"):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "CloudPulse/1.1.2"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                text = resp.read(64).decode("ascii", "ignore").strip()
            match = _IP_RE.fullmatch(text)
            if match:
                return match.group(0)
        except Exception:  # noqa: BLE001 - try the next echo service
            continue
    return None


# --------------------------------------------------------------------------- #
# Packet-loss stress test (read-only, 20 pings with progress)
# --------------------------------------------------------------------------- #
def ping_stress(host: str, count: int = 20, timeout_ms: int = 800,
                progress=None, cancelled=None) -> dict:
    """Send *count* pings one by one, reporting progress per packet.

    ``progress(done, total, rtt_ms_or_None)`` is invoked after every
    packet so the UI can animate a live bar; ``cancelled()`` is polled
    between packets so the user can abort a long run. Returns a summary
    dict with ``sent / received / loss_pct / min / avg / max / jitter /
    rtts``.
    """
    count = max(1, int(count))
    rtts: list[int] = []
    done = 0
    for done in range(1, count + 1):
        if cancelled is not None and cancelled():
            break
        rtt: int | None = None
        got = ping_rtts(host, count=1, timeout_ms=timeout_ms)
        if got:
            rtt = got[0]
            rtts.append(rtt)
        if progress is not None:
            try:
                progress(done, count, rtt)
            except Exception:  # noqa: BLE001 - progress must never kill a test
                log.debug("stress progress callback failed", exc_info=True)

    received = len(rtts)
    sent = done if (cancelled is not None and cancelled()) else count
    summary = {
        "host": host,
        "sent": sent,
        "received": received,
        "loss_pct": loss_pct(sent, received),
        "min": min(rtts) if rtts else None,
        "max": max(rtts) if rtts else None,
        "avg": round(sum(rtts) / received, 1) if received else None,
        "jitter": jitter_of(rtts),
        "rtts": rtts,
        "cancelled": bool(cancelled is not None and cancelled()),
    }
    return summary


def tcp_ping_stress(host: str, port: int, count: int = 20,
                    timeout_ms: int = 800, progress=None,
                    cancelled=None) -> dict:
    """TCP-connect variant of :func:`ping_stress` for ``host:port`` targets.

    Same progress/cancel contract and summary dict, but each packet is a
    TCP connect so it works against game servers that block ICMP.
    """
    count = max(1, int(count))
    rtts: list[int] = []
    done = 0
    for done in range(1, count + 1):
        if cancelled is not None and cancelled():
            break
        rtt: int | None = None
        got = tcp_rtts(host, port, count=1, timeout_ms=timeout_ms)
        if got:
            rtt = got[0]
            rtts.append(rtt)
        if progress is not None:
            try:
                progress(done, count, rtt)
            except Exception:  # noqa: BLE001
                log.debug("stress progress callback failed", exc_info=True)

    received = len(rtts)
    sent = done if (cancelled is not None and cancelled()) else count
    return {
        "host": f"{host}:{port}",
        "sent": sent,
        "received": received,
        "loss_pct": loss_pct(sent, received),
        "min": min(rtts) if rtts else None,
        "max": max(rtts) if rtts else None,
        "avg": round(sum(rtts) / received, 1) if received else None,
        "jitter": jitter_of(rtts),
        "rtts": rtts,
        "cancelled": bool(cancelled is not None and cancelled()),
    }
