"""Resource culprit sampler (read-only): who is eating the PC right now.

v1.1 samples four dimensions and merges them into one ranked table:

* **CPU**   — per-process ``cpu_percent()`` (primed on first sight).
* **RAM**   — per-process working set (``memory_info().rss``).
* **Disk**  — per-process ``io_counters()`` byte deltas (authoritative).
* **Network** — per-process active socket counts (psutil exposes no
  per-process byte counters on Windows without an ETW session), shown
  next to the machine-wide up/down throughput which *is* byte-accurate.

The merged ``rows`` list is what the Monitor tab's "Resource Culprits"
table renders; the legacy ``disk`` / ``net`` lists remain for anything
that still wants the per-metric top-3.
"""

from __future__ import annotations

import logging
import time

import psutil

log = logging.getLogger(__name__)

_MAX_ROWS = 8


def _is_idle_noise(name: str, pid: int) -> bool:
    """System Idle Process (PID 0) is not a real app - never show it."""
    return pid == 0 or "idle" in (name or "").strip().lower()


class CulpritSampler:
    """Stateful delta sampler; call :meth:`sample` once per interval."""

    def __init__(self) -> None:
        self._disk_prev: dict[int, tuple[float, str]] = {}
        self._ts: float | None = None
        self._net_prev = psutil.net_io_counters()
        self._net_prev_ts = time.time()
        self._net_counts: dict[int, int] = {}
        self._net_counts_ts = 0.0

    # ------------------------------------------------------------------ #
    def sample(self) -> dict:
        now = time.time()
        dt = (now - self._ts) if self._ts else None
        self._ts = now

        per_proc = self._proc_scan(dt) if dt and dt > 0.4 else {}
        disk = self._disk_top(per_proc)
        net, up_kbs, down_kbs = self._net_top(now, per_proc)
        rows = self._merge(per_proc, disk, net)

        return {
            "rows": rows,
            "disk": disk,
            "net": net,
            "net_up_kbs": up_kbs,
            "net_down_kbs": down_kbs,
        }

    # ------------------------------------------------------------------ #
    def _proc_scan(self, dt: float) -> dict[int, dict]:
        """One pass: CPU % + RAM MB (+ disk deltas) for every process.

        ``process_iter(attrs=...)`` fetches everything inside a single
        ``oneshot()`` per process - one handle open instead of three.
        """
        out: dict[int, dict] = {}
        disk_now: dict[int, tuple[float, str]] = {}

        for proc in psutil.process_iter(
                ["pid", "name", "cpu_percent", "memory_info", "io_counters"]):
            info = proc.info
            pid = int(info.get("pid") or 0)
            name = info.get("name") or f"pid {pid}"
            if _is_idle_noise(name, pid):
                continue
            mem = info.get("memory_info")
            entry: dict = {
                "pid": pid,
                "name": name,
                "cpu_pct": float(info.get("cpu_percent") or 0.0),
                "ram_mb": round(mem.rss / (1024 * 1024), 1) if mem else 0.0,
                "disk_kbs": 0.0,
            }
            io = info.get("io_counters")
            if io is not None:
                total = io.read_bytes + io.write_bytes
                disk_now[pid] = (total, name)
                prev = self._disk_prev.get(pid)
                if prev is not None and dt > 0:
                    rate = (total - prev[0]) / dt
                    if rate > 512:  # ignore sub-0.5 KB/s noise
                        entry["disk_kbs"] = round(rate / 1024.0, 1)
            out[pid] = entry

        self._disk_prev = disk_now
        return out

    def _disk_top(self, per_proc: dict[int, dict]) -> list[dict]:
        rows = [r for r in per_proc.values() if r["disk_kbs"] > 0]
        rows.sort(key=lambda r: r["disk_kbs"], reverse=True)
        return [{"pid": r["pid"], "name": r["name"],
                 "rate_kbs": r["disk_kbs"]} for r in rows[:3]]

    def _net_top(self, now: float, per_proc: dict[int, dict]
                 ) -> tuple[list[dict], float, float]:
        # machine-wide throughput (byte accurate)
        up_kbs = down_kbs = 0.0
        try:
            current = psutil.net_io_counters()
            dt = now - self._net_prev_ts
            if dt > 0:
                up_kbs = max(0.0, (current.bytes_sent - self._net_prev.bytes_sent)
                             / dt / 1024.0)
                down_kbs = max(0.0, (current.bytes_recv - self._net_prev.bytes_recv)
                               / dt / 1024.0)
            self._net_prev = current
            self._net_prev_ts = now
        except Exception:  # noqa: BLE001
            pass

        # per-process: active established sockets. Enumerating the whole
        # TCP table is expensive, so it is refreshed at most every 3 s and
        # the last counts are reused in between.
        counts: dict[int, int] = {}
        if now - self._net_counts_ts >= 3.0:
            try:
                for conn in psutil.net_connections(kind="inet"):
                    if conn.pid and conn.status == "ESTABLISHED":
                        counts[conn.pid] = counts.get(conn.pid, 0) + 1
                self._net_counts = counts
                self._net_counts_ts = now
            except Exception:  # noqa: BLE001 - rare access issues
                log.debug("net_connections failed", exc_info=True)
                counts = dict(self._net_counts)
        else:
            counts = dict(self._net_counts)

        rows: list[dict] = []
        for pid, count in counts.items():
            if count <= 0:
                continue
            name = (per_proc.get(pid) or {}).get("name")
            if name is None:
                try:
                    name = psutil.Process(pid).name()
                except Exception:  # noqa: BLE001
                    name = f"pid {pid}"
            rows.append({"pid": pid, "name": name, "conns": count})
            if pid in per_proc:
                per_proc[pid]["conns"] = count

        rows.sort(key=lambda r: r["conns"], reverse=True)
        return rows[:3], round(up_kbs, 1), round(down_kbs, 1)

    @staticmethod
    def _merge(per_proc: dict[int, dict], disk: list[dict],
               net: list[dict]) -> list[dict]:
        """Union of each metric's leaders, ranked by CPU then RAM."""
        chosen: dict[int, dict] = {}

        def take(rows: list[dict], metric: str, key: str, limit: int) -> None:
            ranked = sorted(rows, key=lambda r: float(r.get(key) or 0),
                            reverse=True)
            for row in ranked[:limit]:
                pid = int(row["pid"])
                if pid in per_proc:
                    chosen.setdefault(pid, dict(per_proc[pid]))

        take(list(per_proc.values()), "cpu", "cpu_pct", 5)
        take(list(per_proc.values()), "ram", "ram_mb", 5)
        take(disk, "disk", "rate_kbs", 3)
        take(net, "net", "conns", 3)

        rows = list(chosen.values())
        rows.sort(key=lambda r: (r.get("cpu_pct", 0.0), r.get("ram_mb", 0.0)),
                  reverse=True)
        for row in rows:
            row.setdefault("conns", 0)
        return rows[:_MAX_ROWS]
