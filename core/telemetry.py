"""Read-only live telemetry: CPU / GPU / RAM / ping + lag culprits (v1.5.0).

CPU uses a persistent Windows PDH query for
``\\Processor Information(_Total)\\% Processor Utility`` - the exact counter
Task Manager shows - with fast GetSystemTimes / psutil fallbacks. Per-core
values come from the same PDH family (``\\Processor Information(*)``).
GPU % sums ``\\GPU Engine(*)\\Utilization Percentage`` across every engine
of the busiest adapter, exactly like Task Manager's Performance tab, and
is merged with nvidia-smi (which also provides VRAM / temp).
RAM is (total - available) / total. All read-only.
"""

from __future__ import annotations

import ctypes
import logging
import re
import subprocess
import sys
import time
from collections import deque
from ctypes import wintypes

import psutil
from PyQt6.QtCore import QThread, pyqtSignal

from core import config
from core.culprits import CulpritSampler
from utils.netutils import jitter_of, loss_pct, ping_rtts, resolve

log = logging.getLogger(__name__)

_NO_WINDOW = 0x08000000

PDH_FMT_DOUBLE = 0x00000200
PDH_MORE_DATA = -2147481643  # 0x800007D5 as signed HRESULT


class _PdhFmtCounterValue(ctypes.Structure):
    """PDH_FMT_COUNTERVALUE: DWORD status + 8-byte-aligned value union."""

    class _Value(ctypes.Union):
        _fields_ = [
            ("longValue", wintypes.LONG),
            ("doubleValue", ctypes.c_double),
            ("largeValue", ctypes.c_longlong),
            ("AnsiStringValue", ctypes.c_char_p),
            ("WideStringValue", ctypes.c_wchar_p),
        ]

    _anonymous_ = ("value",)
    _fields_ = [("CStatus", wintypes.DWORD), ("value", _Value)]


def _ceil(value: float) -> int:
    return int(value) if value == int(value) else int(value) + 1


def _clamp_pct(value: float) -> float:
    return max(0.0, min(100.0, float(value)))


class _PdhQuery:
    """Minimal persistent PDH query (open once, collect per sample)."""

    def __init__(self) -> None:
        self._pdh = None
        self._h = None
        self._counters: dict[str, ctypes.c_void_p] = {}
        if sys.platform != "win32":
            return
        try:
            self._pdh = ctypes.windll.pdh
            handle = ctypes.c_void_p()
            if self._pdh.PdhOpenQueryW(None, 0, ctypes.byref(handle)) == 0 \
                    and handle.value:
                self._h = handle
        except Exception:  # noqa: BLE001
            log.debug("PDH unavailable", exc_info=True)
            self._pdh = None
            self._h = None

    @property
    def ok(self) -> bool:
        return self._h is not None

    def add(self, path: str) -> bool:
        if not self.ok:
            return False
        if path in self._counters:
            return True
        handle = ctypes.c_void_p()
        try:
            err = self._pdh.PdhAddEnglishCounterW(
                self._h, path, 0, ctypes.byref(handle))
        except Exception:  # noqa: BLE001
            return False
        if err != 0 or not handle.value:
            return False
        self._counters[path] = handle
        return True

    def collect(self) -> bool:
        if not self.ok:
            return False
        try:
            return self._pdh.PdhCollectQueryData(self._h) == 0
        except Exception:  # noqa: BLE001
            return False

    def value(self, path: str) -> float | None:
        handle = self._counters.get(path)
        if handle is None:
            return None
        fmt = ctypes.c_uint()
        val = _PdhFmtCounterValue()
        try:
            err = self._pdh.PdhGetFormattedCounterValue(
                handle, PDH_FMT_DOUBLE, ctypes.byref(fmt), ctypes.byref(val))
        except Exception:  # noqa: BLE001
            return None
        if err != 0:
            return None
        return float(val.doubleValue)

    def expand(self, wildcard: str) -> list[str]:
        """Concrete counter paths for a wildcard (instance) counter."""
        if not self.ok:
            return []
        try:
            size = ctypes.c_uint(0)
            self._pdh.PdhExpandWildCardPathW(
                None, wildcard, None, ctypes.byref(size), 0)
            if not 0 < size.value <= (1 << 20):
                return []
            buf = ctypes.create_unicode_buffer(size.value + 4)
            rc = self._pdh.PdhExpandWildCardPathW(
                None, wildcard, buf, ctypes.byref(size), 0)
            if rc == PDH_MORE_DATA:
                buf = ctypes.create_unicode_buffer(size.value + 4)
                rc = self._pdh.PdhExpandWildCardPathW(
                    None, wildcard, buf, ctypes.byref(size), 0)
            if rc != 0:
                return []
            # the API returns a MULTI_SZ (NUL-separated strings ending in
            # a double NUL) - read it as one wide string, then split
            raw = ctypes.wstring_at(ctypes.addressof(buf), size.value)
            return [part for part in raw.split("\0") if part]
        except Exception:  # noqa: BLE001
            log.debug("PDH expand failed for %s", wildcard, exc_info=True)
            return []

    def close(self) -> None:
        if self.ok:
            try:
                self._pdh.PdhCloseQuery(self._h)
            except Exception:  # noqa: BLE001
                pass
        self._h = None
        self._counters.clear()


class _CpuSampler:
    """CPU % sampler with Task Manager parity.

    * ``\\Processor Information(_Total)\\% Processor Utility`` is Task
      Manager's source and is clamped to 0..100, exactly like the value the
      Task Manager Performance tab shows.
    * The live clock is ``Processor Frequency * % Processor Performance
      / 100`` - exactly how Task Manager computes the boost GHz.
    Falls back to ``\\Processor(_Total)\\% Processor Time`` when the
    Processor Information counters are unavailable.

    The value is re-read once per full CPU window (see the worker) so the
    displayed percentage covers the same 1000 ms window Task Manager uses.
    """

    _TOTAL = r"\Processor Information(_Total)\% Processor Utility"
    _PERF = r"\Processor Information(_Total)\% Processor Performance"
    _FREQ = r"\Processor Information(_Total)\Processor Frequency"
    _TOTAL_FALLBACK = r"\Processor(_Total)\% Processor Time"
    _PER_CORE = r"\Processor Information(*)\% Processor Utility"

    def __init__(self, wmi=None) -> None:
        self._last_sys = None  # (idle, kernel, user)
        self._query = _PdhQuery()
        self._counter: str | None = None
        self._has_perf = False
        self._per_core: dict[str, str] = {}
        self._fresh = False
        self._refresh_counter = 0
        # live boost clock cached between the 1.0 s CPU samples
        # (base MHz * % Processor Performance / 100, Task Manager style)
        self._freq_mhz: float | None = None
        # WMI fallback: Win32_PerfFormattedData_PerfOS_Processor
        # (Name='_Total', PercentProcessorTime)
        self._wmi = wmi
        if self._query.ok:
            if self._query.add(self._TOTAL):
                self._counter = self._TOTAL
                self._has_perf = (self._query.add(self._PERF)
                                  and self._query.add(self._FREQ))
            elif self._query.add(self._TOTAL_FALLBACK):
                self._counter = self._TOTAL_FALLBACK
            if self._counter:
                self._refresh_per_core()
                self._query.collect()  # prime
                # % Processor Utility averages over the PDH sample window;
                # a second read right before the first real sample makes
                # the very first value accurate too.
                self._query.collect()
        if self._counter is None:
            log.info("PDH CPU counter unavailable - using fast fallbacks")

    # ------------------------------------------------------------------ #
    def _refresh_per_core(self) -> None:
        for path in self._query.expand(self._PER_CORE):
            if "(" not in path or path in self._per_core.values():
                continue
            instance = path.split("(", 1)[1].split(")", 1)[0]
            if instance == "_Total" or instance in self._per_core:
                continue
            if self._query.add(path):
                self._per_core[instance] = path

    @staticmethod
    def _instance_key(instance: str) -> tuple[int, str]:
        return (int(instance), "") if instance.isdigit() else (1 << 30, instance)

    def sample(self) -> float:
        self._fresh = False
        if self._counter:
            self._refresh_counter += 1
            if self._refresh_counter % 100 == 0:
                self._refresh_per_core()
            if self._query.collect():
                self._fresh = True
                val = self._query.value(self._counter)
                if val is not None and val >= 0:
                    # Task Manager parity: % Processor Utility, capped at 100
                    return _clamp_pct(val)
        # Fast fallback: GetSystemTimes delta
        val = self._sample_system_times()
        if val is not None:
            return _clamp_pct(val)
        if self._wmi is not None:
            try:
                wmi_val = float(self._wmi.sample())
            except Exception:  # noqa: BLE001 - never let fallback crash
                wmi_val = None
            if wmi_val is not None:
                # Win32_PerfFormattedData_PerfOS_Processor (Task Manager
                # kernel counter fallback, Name='_Total')
                return _clamp_pct(wmi_val)
        return _clamp_pct(float(psutil.cpu_percent(interval=None)))

    def _boost_frequency(self) -> float | None:
        """Live clock: base MHz * % Processor Performance / 100.

        This is exactly how Task Manager derives the boost GHz. Cached in
        ``_freq_mhz`` so it survives between the 1.0 s CPU samples.
        """
        if not self._has_perf:
            return None
        perf = self._query.value(self._PERF)
        base = self._query.value(self._FREQ)
        if perf is None or not base or base <= 0:
            return None
        return round(base * perf / 100.0)

    def frequency_mhz(self) -> float | None:
        """Live clock: base MHz * % Processor Performance / 100.

        This is exactly how Task Manager computes the boost GHz. The value
        is cached between samples (one PDH read per CPU window) and only
        recomputed on the next sample.
        """
        if self._freq_mhz is not None and self._freq_mhz > 0:
            return float(self._freq_mhz)
        return self._boost_frequency()

    def per_core(self) -> list[float]:
        """Per-core % from the same PDH family (empty -> caller falls back)."""
        if not self._per_core:
            return []
        out: list[float] = []
        for instance in sorted(self._per_core, key=self._instance_key):
            val = self._query.value(self._per_core[instance])
            out.append(_clamp_pct(val) if val is not None and val >= 0 else 0.0)
        return out

    def close(self) -> None:
        self._query.close()

    def _sample_system_times(self) -> float | None:
        try:
            class FILETIME(ctypes.Structure):
                _fields_ = [("dwLowDateTime", wintypes.DWORD),
                            ("dwHighDateTime", wintypes.DWORD)]

                def to_int(self) -> int:
                    return (self.dwHighDateTime << 32) + self.dwLowDateTime

            idle, kernel, user = FILETIME(), FILETIME(), FILETIME()
            ok = ctypes.windll.kernel32.GetSystemTimes(
                ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user))
            if not ok:
                return None
            cur = (idle.to_int(), kernel.to_int(), user.to_int())
            if self._last_sys is None:
                self._last_sys = cur
                # prime psutil too
                psutil.cpu_percent(interval=None)
                return None
            prev = self._last_sys
            self._last_sys = cur
            idle_d = cur[0] - prev[0]
            kernel_d = cur[1] - prev[1]
            user_d = cur[2] - prev[2]
            # kernel includes idle
            total = kernel_d + user_d
            if total <= 0:
                return None
            busy = total - idle_d
            return (busy / total) * 100.0
        except Exception:  # noqa: BLE001
            return None


class _GpuEngineSampler:
    """GPU % from ``\\GPU Engine(*)`` PDH counters (Task Manager parity).

    Task Manager's overall GPU % is the **maximum single engine** of the
    primary adapter, so each LUID keeps its busiest engine and the
    busiest adapter wins - never a sum or an average.
    """

    _WILDCARD = r"\GPU Engine(*)\Utilization Percentage"
    _LUID_RE = re.compile(r"luid_0x([0-9a-fA-F]+)", re.IGNORECASE)
    # rebuild the counter set every few ticks - engines appear/disappear with
    # driver updates and the rebuild is cheap (PDH query is reopened once)
    _REFRESH_EVERY = 2  # ticks between query rebuilds

    def __init__(self) -> None:
        self._query = _PdhQuery()
        self._paths: list[str] = []
        self._tick = 0
        self._build()

    def _build(self) -> None:
        self._query.close()
        self._query = _PdhQuery()
        self._paths = []
        if not self._query.ok:
            return
        for path in self._query.expand(self._WILDCARD):
            # every engine type counts: 3D, Copy, VideoDecode, Compute ...
            if self._query.add(path):
                self._paths.append(path)

    def sample(self) -> float | None:
        if not self._query.ok or not self._paths:
            return None
        if not self._query.collect():
            return None
        engines: dict[str, float] = {}
        found = False
        for path in self._paths:
            val = self._query.value(path)
            if val is None or val < 0:
                continue
            found = True
            match = self._LUID_RE.search(path)
            key = match.group(1).lower() if match else ""
            engines[key] = max(engines.get(key, 0.0), val)
        if not found:
            return None
        # Task Manager parity: the busiest single engine of the busiest
        # adapter (max, not sum and not average)
        return _clamp_pct(max(engines.values()))

    def tick(self) -> float | None:
        self._tick += 1
        if self._tick % self._REFRESH_EVERY == 1 and self._tick > 1:
            self._build()
        return self.sample()

    def close(self) -> None:
        self._query.close()


class _NvmlSampler:
    """Direct in-process nvml.dll access for NVIDIA GPUs.

    Calls ``nvmlDeviceGetUtilizationRates``, ``nvmlDeviceGetMemoryInfo``
    and ``nvmlDeviceGetTemperature`` through ctypes - about 0.1 ms, no
    subprocess, and it works with Hardware-Accelerated GPU Scheduling
    enabled. Returns ``None`` on non-NVIDIA systems so the caller can
    fall back to the PDH ``\\GPU Engine`` counters.
    """

    class _Utilization(ctypes.Structure):
        _fields_ = [("gpu", ctypes.c_uint), ("memory", ctypes.c_uint)]

    class _Memory(ctypes.Structure):
        _fields_ = [("total", ctypes.c_ulonglong),
                    ("free", ctypes.c_ulonglong),
                    ("used", ctypes.c_ulonglong)]

    _CANDIDATES = (
        "nvml.dll",
        r"C:\Program Files\NVIDIA Corporation\NVSMI\nvml.dll",
        r"C:\Windows\System32\nvml.dll",
    )

    def __init__(self) -> None:
        self._lib = None
        self._handle = ctypes.c_void_p()
        self._tried = False
        self._shutdown = None  # ctypes fn ptr to nvmlShutdown_v2/…

    def _init(self) -> bool:
        """Load nvml.dll once and bind the needed entry points (cached)."""
        if self._tried:
            return self._lib is not None
        self._tried = True
        if sys.platform != "win32":
            return False
        for candidate in self._CANDIDATES:
            try:
                lib = ctypes.WinDLL(candidate)
            except OSError:
                continue
            try:
                init = getattr(lib, "nvmlInit_v2", None) or \
                    getattr(lib, "nvmlInit", None)
                if init is None or int(init()) != 0:
                    continue
                handle = ctypes.c_void_p()
                get_handle = getattr(
                    lib, "nvmlDeviceGetHandleByIndex_v2",
                    getattr(lib, "nvmlDeviceGetHandleByIndex", None))
                if get_handle is None:
                    continue
                if get_handle(0, ctypes.byref(handle)) != 0 or not handle.value:
                    try:
                        init()
                    except Exception:  # noqa: BLE001
                        pass
                    continue
            except Exception:  # noqa: BLE001
                try:
                    if getattr(lib, "nvmlShutdown", None) is not None:
                        lib.nvmlShutdown()
                except Exception:  # noqa: BLE001
                    pass
                continue
            self._lib = lib
            self._handle = handle
            self._get_handle = get_handle
            self._init_fn = init
            self._shutdown_fn = getattr(lib, "nvmlShutdown_v2", None) \
                or getattr(lib, "nvmlShutdown", None)
            self._get_util = getattr(
                lib, "nvmlDeviceGetUtilizationRates_v2",
                getattr(lib, "nvmlDeviceGetUtilizationRates", None))
            self._get_temp = getattr(
                lib, "nvmlDeviceGetTemperature_v2",
                getattr(lib, "nvmlDeviceGetTemperature", None))
            self._get_mem = getattr(
                lib, "nvmlDeviceGetMemoryInfo", None)
            self._get_name = getattr(lib, "nvmlDeviceGetName", None)
            self._nvml_ok = True
            log.info("nvml.dll loaded for GPU telemetry")
            return True
        return False

    def sample(self) -> dict | None:
        if not getattr(self, "_nvml_ok", False):
            return None
        try:
            util = self._Utilization()
            if self._get_util(self._handle, ctypes.byref(util)) != 0:
                return None
            out: dict = {"gpu": float(util.gpu), "temp": None,
                         "vram_used": None, "vram_total": None,
                         "name": None}
            mem = self._Memory()
            if self._get_mem(self._handle, ctypes.byref(mem)) == 0:
                out["vram_used"] = mem.used / (1024 ** 2)
                out["vram_total"] = mem.total / (1024 ** 2)
            temp = ctypes.c_uint(0)
            # 0 = NVML_TEMPERATURE_GPU
            if self._get_temp(self._handle, 0, ctypes.byref(temp)) == 0:
                out["temp"] = float(temp.value)
            name = ctypes.create_string_buffer(96)
            if self._get_name(self._handle, name, len(name)) == 0:
                out["name"] = name.value.decode("utf-8", "replace")
            return out
        except Exception:  # noqa: BLE001
            return None

    def close(self) -> None:
        if self._lib is None:
            return
        try:
            if self._shutdown_fn is not None:
                self._shutdown_fn(self._handle)
        except Exception:  # noqa: BLE001
            pass
        self._lib = None
        self._handle = ctypes.c_void_p()
        self._nvml_ok = False


class _WmiCpuSampler:
    """``PercentProcessorTime`` from Win32_PerfFormattedData_PerfOS_Processor.

    Opens ONE persistent WMI/COM connection inside the telemetry thread
    (COM is initialised per thread) and reuses it for every sample - the
    native kernel counter Windows Task Manager displays. Returns ``None``
    when WMI is unavailable so the caller can fall back to psutil.
    """

    _QUERY = ("SELECT PercentProcessorTime FROM "
              "Win32_PerfFormattedData_PerfOS_Processor WHERE Name='_Total'")

    def __init__(self) -> None:
        self._svc = None
        self._com = None
        self._failed = False

    def _connect(self) -> bool:
        if self._svc is not None:
            return True
        if self._failed:
            return False
        try:
            import pythoncom
            import win32com.client

            pythoncom.CoInitialize()
            self._com = pythoncom
            locator = win32com.client.Dispatch("WbemScripting.SWbemLocator")
            self._svc = locator.ConnectServer(".", "root\\cimv2")
            log.info("WMI CPU counter connected")
            return True
        except Exception:  # noqa: BLE001 - never crash the telemetry thread
            log.debug("WMI CPU counter unavailable", exc_info=True)
            self._failed = True
            self._svc = None
            return False

    def sample(self) -> float | None:
        if not self._connect():
            return None
        try:
            for item in self._svc.ExecQuery(self._QUERY):
                return _clamp_pct(float(item.PercentProcessorTime))
        except Exception:  # noqa: BLE001
            log.debug("WMI CPU query failed", exc_info=True)
            self._failed = True
            self._svc = None
        return None

    def close(self) -> None:
        self._svc = None
        if self._com is not None:
            try:
                self._com.CoUninitialize()
            except Exception:  # noqa: BLE001
                pass
            self._com = None


class TelemetryWorker(QThread):
    """Samples the system every ``telemetry.interval_ms`` milliseconds."""

    sample_ready = pyqtSignal(dict)

    def __init__(self, cfg: config.ConfigStore, parent=None) -> None:
        super().__init__(parent)
        self.cfg = cfg
        self._stop = False

        self.interval = max(
            0.2, float(cfg.get("telemetry.interval_ms", 1000)) / 1000.0
        )
        tps = 1.0 / self.interval
        # Task Manager refreshes the GPU engine utilisation once per second
        # window too - honour the configured rate, but never faster than a
        # single 1000 ms GPU window.
        self.gpu_every = max(
            1, min(int(cfg.get("telemetry.gpu_sample_every") or 1),
                  _ceil(1.0 * tps)))
        # a visible Monitor does not need faster than 2 s GPU updates
        self.gpu_every = max(self.gpu_every, _ceil(2.0 * tps))
        self.wmi_every = max(
            int(cfg.get("telemetry.wmi_sample_every") or 4), _ceil(4.0 * tps))
        # process-table scans are the heaviest read-only work: 3 s floor
        self.culprit_every = max(
            int(cfg.get("telemetry.culprit_sample_every") or 2),
            _ceil(3.0 * tps))
        self.ping_every = max(1, _ceil(1.0 * tps))
        self.ping_target = str(cfg.get("telemetry.ping_target", "1.1.1.1"))
        self.ping_timeout_ms = int(cfg.get("telemetry.ping_timeout_ms", 1000))

        self._games = {
            g.strip().lower()
            for g in (
                list(cfg.get("games.builtin") or [])
                + list(cfg.get("games.custom") or [])
            )
            if g.strip()
        }

        self._wmi_cpu = _WmiCpuSampler()
        self._cpu = _CpuSampler(wmi=self._wmi_cpu)
        self._gpu_pdh = _GpuEngineSampler()
        self._nvml = _NvmlSampler()
        # Task Manager parity: the CPU value is only refreshed once per
        # full 1000 ms window and is taken straight from the native
        # "% Processor Utility" counter - no smoothing on top of the OS
        # value, exactly like the Task Manager Performance tab.
        self._cpu_window: float | None = None
        self._cpu_window_ts: float = 0.0
        # Which page is visible drives how much expensive polling runs.
        # 'monitor' = full, 'network' = ping only, 'idle' = minimal.
        self._context = "monitor"
        # nvidia-smi is a process spawn: cache its result and remember
        # when the binary is missing so we never retry it every second.
        self._smi_ts = 0.0
        self._smi_cache: tuple[float | None, float | None] = (None, None)
        self._smi_available = True
        self._wmi_ts = 0.0
        self._gpu_name: str | None = None
        self._gpu_backend: str | None = None
        self._gpu_vram_used: float | None = None
        self._gpu_vram_total: float | None = None
        self._last_gpu_pct: float | None = None
        self._last_gpu_temp: float | None = None
        self._cpu_temp: float | None = None
        self._ping_window: deque = deque(maxlen=10)
        self._last_ping: dict = {"ping_ms": None, "jitter_ms": None,
                                 "loss_pct": 0.0}
        self._culprits = CulpritSampler()
        self._last_culprits: dict = {"disk": [], "net": [],
                                     "net_up_kbs": 0.0, "net_down_kbs": 0.0}
        self._last_games: list[str] = []
        self._last_games_ts: float = 0.0
        self._last_net = psutil.net_io_counters()
        self._last_net_ts = time.time()

    def set_context(self, context: str) -> None:
        """Tell the worker which page is visible ('monitor'|'network'|'idle').

        ``paused`` is used while the window is hidden/minimized: the loop
        then sleeps without collecting anything at all. Plain attribute
        write (GIL-atomic) - safe from the UI thread.
        """
        self._context = context if context in ("monitor", "network",
                                               "idle", "paused") else "idle"

    def stop(self) -> None:
        self._stop = True

    def run(self) -> None:
        try:
            psutil.cpu_percent(interval=None)
        except Exception:  # noqa: BLE001 - priming is optional
            log.debug("cpu_percent priming failed", exc_info=True)
        tick = 0
        while not self._stop:
            if self._context == "paused":
                # window hidden / minimized to tray: no timer, no probe,
                # no sample - the process drops to ~0% CPU
                deadline = time.time() + 0.5
                while not self._stop and time.time() < deadline:
                    time.sleep(0.1)
                continue
            try:
                started = time.time()
                tick += 1
                try:
                    sample = self._collect(tick)
                    self.sample_ready.emit(sample)
                except Exception:  # noqa: BLE001
                    log.exception("telemetry tick failed")
                elapsed = max(0.0, time.time() - started)
                interval = self.interval
                if self._context == "monitor":
                    # Task Manager itself refreshes once per second - the
                    # CPU window is 1 s anyway, so 2 Hz only doubled work.
                    interval = max(interval, 1.0)
                elif self._context == "idle":
                    # nothing heavy is polling: a 1 s floor keeps the
                    # process near 0% CPU in Task Manager
                    interval = max(interval, 1.0)
                remaining = interval - elapsed
                if remaining > 0:
                    deadline = time.time() + remaining
                    while not self._stop and time.time() < deadline:
                        time.sleep(min(0.1, deadline - time.time()))
            except Exception:  # noqa: BLE001 - the worker must never die
                log.exception("telemetry loop hiccup")
                time.sleep(0.25)
        # close PDH queries from the worker thread that used them
        try:
            self._cpu.close()
        except Exception:  # noqa: BLE001
            log.debug("cpu PDH close failed", exc_info=True)
        try:
            self._gpu_pdh.close()
        except Exception:  # noqa: BLE001
            log.debug("gpu PDH close failed", exc_info=True)
        try:
            self._nvml.close()
        except Exception:  # noqa: BLE001
            log.debug("nvml close failed", exc_info=True)
        try:
            self._wmi_cpu.close()
        except Exception:  # noqa: BLE001
            log.debug("wmi cpu close failed", exc_info=True)
        log.info("telemetry worker stopped")

    # Task Manager reads the processor counter once per 1000 ms window and
    # derives everything it displays from that single window.
    _CPU_WINDOW_S = 1.0

    def _cpu_window_value(self) -> float:
        """One Task Manager-style 1000 ms processor window (0..100)."""
        now = time.time()
        if (self._cpu_window is None
                or (now - self._cpu_window_ts) >= self._CPU_WINDOW_S):
            self._cpu_window = float(self._cpu.sample())
            self._cpu_window_ts = now
        return self._cpu_window

    def _collect(self, tick: int) -> dict:
        full = self._context == "monitor"
        # Task Manager parity: one full 1000 ms processor window per value,
        # read from the native "\Processor Information(_Total)\% Processor
        # Utility" counter (clamped 0..100), fallbacks handled in the sampler.
        cpu_pct = self._cpu_window_value()
        cpu_per_core: list[float] = []
        freq = None
        if full:
            cpu_per_core = self._cpu.per_core()
            if not cpu_per_core:
                try:
                    cpu_per_core = [
                        float(x) for x in psutil.cpu_percent(percpu=True)]
                except Exception:  # noqa: BLE001
                    cpu_per_core = []
            try:
                freq = self._cpu.frequency_mhz()
            except Exception:  # noqa: BLE001
                freq = None
            if not freq:
                try:
                    f = psutil.cpu_freq()
                    if f and f.current:
                        freq = round(float(f.current), 0)
                except Exception:  # noqa: BLE001
                    pass
        mem = psutil.virtual_memory()
        now = time.time()
        # Task Manager "In use" = total - available.
        ram_used_bytes = max(0, int(mem.total) - int(mem.available))

        gpu_pct, gpu_temp = self._last_gpu_pct, self._last_gpu_temp
        if full and tick % self.gpu_every == 1:
            self._sample_gpu()
            gpu_pct, gpu_temp = self._last_gpu_pct, self._last_gpu_temp
        # WMI/PowerShell temperature is expensive: only on the Monitor tab,
        # at most every 30 s, and only when nvidia-smi gave no temperature
        if (full and self._last_gpu_temp is None
                and now - self._wmi_ts >= 30.0):
            self._wmi_ts = now
            self._cpu_temp = self._sample_wmi_temp()

        ping_every = self.ping_every
        network = self._context in ("monitor", "network")
        if not network:
            ping_every = 0  # no probe unless Monitor / Network is visible
        elif self._context == "idle":
            ping_every = max(ping_every, _ceil(5.0 / self.interval))
        elif self._context == "monitor":
            # 2 s is plenty for the Monitor gauge; Network keeps 1 s
            ping_every = max(ping_every, _ceil(2.0 / self.interval))
        if ping_every and tick % ping_every == 1:
            rtts = ping_rtts(self.ping_target, count=1,
                             timeout_ms=self.ping_timeout_ms)
            ping_ms = rtts[0] if rtts else None
            self._ping_window.append(ping_ms)
            known = [r for r in self._ping_window if r is not None]
            window_len = len(self._ping_window)
            self._last_ping = {
                "ping_ms": ping_ms,
                "jitter_ms": jitter_of(known),
                "loss_pct": loss_pct(window_len, len(known)),
            }
        ping_ms = self._last_ping["ping_ms"]
        jitter = self._last_ping["jitter_ms"]
        loss = self._last_ping["loss_pct"]

        up_kbs, down_kbs = self._net_throughput()
        up_mbps = round(up_kbs * 8 / 1000.0, 3)
        down_mbps = round(down_kbs * 8 / 1000.0, 3)
        up_mbs = round(up_kbs / 1024.0, 3)
        down_mbs = round(down_kbs / 1024.0, 3)

        if full and tick % self.culprit_every == 1:
            try:
                self._last_culprits = self._culprits.sample()
            except Exception:  # noqa: BLE001
                log.debug("culprit sampling failed", exc_info=True)

        running_games = self._running_games_cached(full)
        ram_pct = (ram_used_bytes / mem.total * 100.0) if mem.total else float(mem.percent)
        return {
            "ts": time.time(),
            "cpu_pct": cpu_pct,
            "cpu_per_core": cpu_per_core,
            "cpu_freq_mhz": freq,
            "cpu_temp_c": self._cpu_temp,
            "ram_pct": round(float(ram_pct), 1),
            "ram_used_gb": round(ram_used_bytes / (1024 ** 3), 2),
            "ram_total_gb": round(mem.total / (1024 ** 3), 2),
            "ram_available_gb": round(int(mem.available) / (1024 ** 3), 2),
            "gpu_pct": gpu_pct,
            "gpu_temp_c": gpu_temp,
            "gpu_vram_used_mb": self._gpu_vram_used,
            "gpu_vram_total_mb": self._gpu_vram_total,
            "gpu_name": self._gpu_name,
            "gpu_backend": self._gpu_backend,
            "ping_ms": ping_ms,
            "ping_target": self.ping_target,
            "jitter_ms": jitter,
            "loss_pct": loss,
            "net_up_kbs": up_kbs,
            "net_down_kbs": down_kbs,
            "up_mbps": up_mbps,
            "down_mbps": down_mbps,
            "up_mbs": up_mbs,
            "down_mbs": down_mbs,
            "culprits": self._last_culprits,
            "games_running": running_games,
        }

    def _sample_gpu(self) -> None:
        """GPU % from nvml.dll (NVIDIA) with a PDH GPU Engine fallback."""
        nv = self._nvml.sample()
        if nv is not None:
            self._last_gpu_pct = _clamp_pct(nv["gpu"])
            self._gpu_backend = "nvml"
            if nv.get("temp") is not None:
                self._last_gpu_temp = nv["temp"]
            if nv.get("vram_used") is not None:
                self._gpu_vram_used = nv["vram_used"]
            if nv.get("vram_total") is not None:
                self._gpu_vram_total = nv["vram_total"]
            if nv.get("name"):
                self._gpu_name = nv["name"]
            return

        pdh_pct = self._gpu_pdh.tick()
        util_nvidia, temp = self._sample_nvidia()
        values = [v for v in (pdh_pct, util_nvidia) if v is not None]
        if values:
            best = max(values)
            self._last_gpu_pct = _clamp_pct(best)
            if pdh_pct is not None and pdh_pct >= (util_nvidia or 0.0):
                self._gpu_backend = "pdh-gpu-engine"
            elif util_nvidia is not None:
                self._gpu_backend = "nvidia-smi"
        if temp is not None:
            self._last_gpu_temp = temp

    def _sample_nvidia(self) -> tuple[float | None, float | None]:
        # nvidia-smi is a process spawn: reuse the result for 2.5 s and
        # never retry once the binary proved to be missing.
        now = time.time()
        if not self._smi_available or now - self._smi_ts < 2.5:
            return self._smi_cache
        self._smi_ts = now
        try:
            cp = subprocess.run(
                ["nvidia-smi",
                 "--query-gpu=utilization.gpu,temperature.gpu,"
                 "memory.used,memory.total,name",
                 "--format=csv,noheader,nounits"],
                capture_output=True, timeout=3, creationflags=_NO_WINDOW,
            )
        except FileNotFoundError:
            self._smi_available = False
            return self._smi_cache
        except Exception:  # noqa: BLE001
            return self._smi_cache

        lines = cp.stdout.decode("utf-8", errors="replace").strip().splitlines()
        if not lines:
            self._smi_cache = (None, None)
            return self._smi_cache
        parts = [p.strip() for p in lines[0].split(",")]
        util = _to_float(parts[0]) if parts else None
        temp = _to_float(parts[1]) if len(parts) > 1 else None
        if len(parts) > 2:
            self._gpu_vram_used = _to_float(parts[2])
        if len(parts) > 3:
            self._gpu_vram_total = _to_float(parts[3])
        name = ",".join(parts[4:]).strip() or None
        if name:
            self._gpu_name = name
        if util is not None or temp is not None:
            self._gpu_backend = "nvidia-smi"
        self._smi_cache = (util, temp)
        return util, temp

    def _sample_wmi_temp(self) -> float | None:
        """Best-effort thermal fallback via WMI/PowerShell (safe, no COM crashes)."""
        # Avoid importing pythoncom/wmi in background threads (can native-crash on some systems).
        try:
            import subprocess
            ps = (
                "Get-CimInstance -Namespace root/wmi -ClassName MSAcpi_ThermalZoneTemperature "
                "-ErrorAction SilentlyContinue | Select-Object -ExpandProperty CurrentTemperature"
            )
            cp = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                                capture_output=True, text=True, timeout=4, creationflags=_NO_WINDOW)
            values = []
            for line in (cp.stdout or "").splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    celsius = (float(line) / 10.0) - 273.15
                    if -50.0 < celsius < 150.0:
                        values.append(celsius)
                except ValueError:
                    continue
            if values:
                self._gpu_backend = self._gpu_backend or "wmi"
                return round(max(values), 1)
        except Exception:  # noqa: BLE001
            pass
        return None

    def _net_throughput(self) -> tuple[float, float]:
        now = time.time()
        try:
            current = psutil.net_io_counters()
        except Exception:  # noqa: BLE001
            return 0.0, 0.0
        dt = now - self._last_net_ts
        if dt <= 0:
            return 0.0, 0.0
        up = (current.bytes_sent - self._last_net.bytes_sent) / dt / 1024.0
        down = (current.bytes_recv - self._last_net.bytes_recv) / dt / 1024.0
        self._last_net = current
        self._last_net_ts = now
        return max(0.0, round(up, 1)), max(0.0, round(down, 1))

    def _running_games(self) -> list[str]:
        if not self._games:
            return []
        found: set[str] = set()
        for proc in psutil.process_iter(["name"]):
            name = (proc.info.get("name") or "").lower()
            if name in self._games:
                found.add(proc.info.get("name") or name)
        return sorted(found)

    def _running_games_cached(self, full: bool) -> list[str]:
        """Scan for running games at most every ~2 s (and only while the
        Monitor tab is being watched) - process walks are not free."""
        if not self._games or not full:
            return []
        now = time.time()
        if self._last_games is not None and (now - self._last_games_ts) < 2.0:
            return self._last_games
        running = self._running_games()
        self._last_games_ts = now
        self._last_games = running
        return running


def _to_float(text: str) -> float | None:
    try:
        return float(str(text).strip().rstrip("%"))
    except (TypeError, ValueError):
        return None


def warm_up_ping_target(target: str) -> str | None:
    return resolve(target)
