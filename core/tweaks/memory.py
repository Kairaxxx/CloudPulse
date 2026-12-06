"""Safe RAM cleaner + shader cache purge (Max FPS).

1. **Working-set trim** -- EmptyWorkingSet on largest user processes.
2. **Standby list purge** -- NtSetSystemInformation (best-effort).
3. **Shader cache purge** -- clears known DX/NVIDIA shader cache folders
   (whitelisted locations only). Gated by safety.require_live.
"""

from __future__ import annotations

import ctypes
import logging
import os
import shutil
from pathlib import Path

import psutil

from core import safety
from core.tweaks import TweakResult

log = logging.getLogger(__name__)

LABEL = "Standby RAM & Working Set Cleaner"
SHADER_LABEL = "DirectX / NVIDIA shader cache purge"

PROCESS_SET_QUERIES = 0x0200
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000

SYSTEM_MEMORY_LIST_INFORMATION = 80
MEMORY_PURGE_STANDBY_LIST = 4

CRITICAL_NAMES = {
    "system", "registry", "smss.exe", "csrss.exe", "wininit.exe",
    "services.exe", "lsass.exe", "svchost.exe", "fontdrvhost.exe",
    "dwm.exe", "sihost.exe", "memory compression", "secure system",
    "audiodg.exe", "lsm.exe", "winlogon.exe",
}


def _current_exe_names() -> set[str]:
    names = set()
    for pid in (os.getpid(), os.getppid()):
        try:
            names.add((psutil.Process(pid).name() or "").lower())
        except Exception:  # noqa: BLE001
            pass
    return names


def _empty_working_set(pid: int) -> int:
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.OpenProcess(
        PROCESS_SET_QUERIES | PROCESS_QUERY_LIMITED_INFORMATION, False, pid
    )
    if not handle:
        return 0
    try:
        before = 0
        try:
            before = psutil.Process(pid).memory_info().rss
        except Exception:  # noqa: BLE001
            pass
        ok = ctypes.windll.psapi.EmptyWorkingSet(handle)
        if not ok:
            return 0
        freed = 0
        try:
            after = psutil.Process(pid).memory_info().rss
            freed = max(0, before - after)
        except Exception:  # noqa: BLE001
            pass
        return freed
    finally:
        kernel32.CloseHandle(handle)


def _purge_standby() -> tuple[bool, str]:
    ntdll = ctypes.windll.ntdll
    ntdll.NtSetSystemInformation.argtypes = [
        ctypes.c_int, ctypes.c_void_p, ctypes.c_uint
    ]
    ntdll.NtSetSystemInformation.restype = ctypes.c_long
    command = ctypes.c_int(MEMORY_PURGE_STANDBY_LIST)
    status = ntdll.NtSetSystemInformation(
        SYSTEM_MEMORY_LIST_INFORMATION,
        ctypes.byref(command),
        ctypes.sizeof(command),
    )
    if status == 0:
        return True, "standby list purged"
    return False, f"kernel returned 0x{status & 0xFFFFFFFF:08X}"


def apply(state: dict, min_mb: int = 64, max_targets: int = 24) -> list[TweakResult]:
    """Trim working sets of heavy user processes + purge standby cache."""
    safety.require_live(LABEL)

    deny = CRITICAL_NAMES | _current_exe_names()
    before = psutil.virtual_memory()

    targets: list[psutil.Process] = []
    for proc in psutil.process_iter(["pid", "name"]):
        name = (proc.info.get("name") or "").lower()
        if not name or name in deny or proc.pid <= 10:
            continue
        try:
            rss = proc.memory_info().rss
            if rss >= min_mb * 1024 * 1024:
                targets.append(proc)
        except (psutil.NoSuchProcess, psutil.AccessDenied, OSError):
            continue

    targets.sort(key=lambda p: p.memory_info().rss if p.is_running() else 0,
                 reverse=True)
    targets = targets[:max_targets]

    trimmed, freed = 0, 0
    for proc in targets:
        try:
            got = _empty_working_set(proc.pid)
            trimmed += 1
            freed += got
        except Exception as exc:  # noqa: BLE001
            log.debug("Working-set trim failed for %s: %s", proc.pid, exc)

    standby_ok, standby_msg = _purge_standby()
    after = psutil.virtual_memory()

    freed_mb = max(freed // (1024 * 1024),
                   int((before.used - after.used) // (1024 * 1024)))
    parts = [f"Trimmed {trimmed} process(es) (~{freed_mb} MB working set)"]
    parts.append("standby cache: " + ("purged" if standby_ok
                                      else f"unavailable ({standby_msg})"))
    return [
        TweakResult(key="ram_clean", label=LABEL, ok=True,
                    message="; ".join(parts) + ".")
    ]


def shader_cache_paths() -> list[Path]:
    local = Path(os.environ.get("LOCALAPPDATA", ""))
    # Use known safe cache locations (always joined with the / operator -
    # a Path must never be concatenated with a str).
    paths = []
    candidates = [
        local / "D3DSCache",
        local / "NVIDIA" / "DXCache",
        local / "NVIDIA" / "GLCache",
        local / "AMD" / "DxCache",
        local / "Temp" / "NVIDIA Corporation" / "NV_Cache",
        Path(os.environ.get("ProgramData", r"C:\ProgramData")) / "NVIDIA Corporation" / "NV_Cache",
    ]
    for p in candidates:
        try:
            if p.exists():
                paths.append(p)
        except OSError:
            pass
    return paths


def purge_shader_caches(state: dict) -> list[TweakResult]:
    """Clear known DirectX/NVIDIA/AMD shader cache folders (whitelisted only)."""
    safety.require_live(SHADER_LABEL)
    total_files = 0
    total_bytes = 0
    errors: list[str] = []
    for root in shader_cache_paths():
        for p in root.rglob("*"):
            if not p.is_file():
                continue
            try:
                size = p.stat().st_size
                p.unlink(missing_ok=True)
                total_files += 1
                total_bytes += size
            except OSError as exc:
                errors.append(str(exc))
    mb = total_bytes / (1024 * 1024)
    msg = f"Removed {total_files} shader cache file(s) (~{mb:.1f} MB)."
    if errors:
        msg += f" ({len(errors)} locked/skipped)"
    return [TweakResult(key="shader_cache", label=SHADER_LABEL, ok=True, message=msg)]


def revert(state: dict) -> list[TweakResult]:
    """Working-set trims / cache purges are transient by design."""
    safety.require_live(LABEL)
    return [
        TweakResult(
            key="ram_clean", label=LABEL, ok=True,
            message=("Transient only - Windows refills memory pages on "
                     "demand, nothing to restore."),
        )
    ]
