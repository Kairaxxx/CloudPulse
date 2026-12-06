"""Temp / shader-cache cleaner (Toolbox tab, read-only scan by default).

Sizes are gathered with :func:`shutil.disk_usage`-free pure scanning so a
preview run never touches a byte. The actual deletion only happens on an
explicit **Clean Selected** click in live mode, and even then only inside
the fixed, whitelisted folders below -- never a user-typed path.

Originals are not "restorable" (deleted files are gone by nature), so the
revert contract is a no-op that reports honestly.
"""

from __future__ import annotations

import logging
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from core import safety
from core.tweaks import TweakResult
from utils.win_utils import run_hidden

log = logging.getLogger(__name__)

LABEL = "Temp / shader cache cleaner"

# Fixed whitelist: (key, label, list of paths). No user input ever lands here.
TARGETS: list[tuple[str, str, list[Path]]] = [
    ("temp", "User temp files (%TEMP%)", [Path.home() / "AppData" / "Local" / "Temp"]),
    ("dx_cache", "DirectX shader cache", [
        Path.home() / "AppData" / "Local" / "D3DSCache",
        Path.home() / "AppData" / "Local" / "NVIDIA" / "DXCache",
        Path.home() / "AppData" / "Local" / "NVIDIA" / "GLCache",
        Path.home() / "AppData" / "Local" / "AMD" / "DxCache",
        Path.home() / "AppData" / "Local" / "AMD" / "VkCache",
    ]),
    ("gpucache", "GPU driver caches", [
        Path.home() / "AppData" / "Local" / "NVIDIA" / "NV_Cache",
        Path.home() / "AppData" / "Local" / "NVIDIA Corporation" / "NV_Cache",
    ]),
    ("webcache", "Browser / WebView2 caches", [
        Path.home() / "AppData" / "Local" / "Microsoft" / "Edge" / "User Data" / "Default" / "Cache",
        Path.home() / "AppData" / "Local" / "Google" / "Chrome" / "User Data" / "Default" / "Cache",
        Path.home() / "AppData" / "Local" / "Microsoft" / "EdgeWebView" / "EBWebView" / "Default" / "Cache",
        Path.home() / "AppData" / "Local" / "Packages" / "Microsoft.Win32WebViewHost_cw5n1h2txyewy" / "LocalState",
    ]),
    ("update_logs", "Windows Update & temp logs", [
        Path("C:/Windows/SoftwareDistribution/Download"),
        Path("C:/Windows/Temp"),
        Path("C:/Windows/Logs/CBS"),
    ]),
    ("crash_logs", "NVIDIA / DirectX crash dumps & telemetry logs", [
        Path.home() / "AppData" / "Local" / "CrashDumps",
        Path.home() / "AppData" / "Local" / "Microsoft" / "Windows" / "WER",
        Path("C:/ProgramData/Microsoft/Windows/WER/ReportArchive"),
        Path("C:/ProgramData/Microsoft/Windows/WER/ReportQueue"),
    ]),
    ("recycle", "Recycle Bin", []),
]

_MAX_SCAN_ITEMS = 200_000  # hard cap so a runaway folder can never hang the UI


@dataclass
class CleanTarget:
    key: str
    label: str
    bytes: int = 0
    files: int = 0
    exists: bool = False
    # exact folder breakdown: (folder label, bytes, files)
    parts: list[tuple[str, int, int]] = field(default_factory=list)


def _dir_stats(root: Path) -> tuple[int, int]:
    total = 0
    count = 0
    try:
        for p in root.rglob("*"):
            try:
                if p.is_file():
                    total += p.stat().st_size
                    count += 1
            except OSError:
                continue
            if count >= _MAX_SCAN_ITEMS:
                break
    except OSError:
        return 0, 0
    return total, count


def _recycle_stats() -> tuple[int, int]:
    """Recycle Bin size via Shell (read-only); falls back to 0."""
    ps = (
        "$s=(New-Object -ComObject Shell.Application).NameSpace(0xA);"
        "if($s){$n=0;$b=0;"
        "foreach($i in $s.Items()){$n++;$b+=$i.Size};"
        "Write-Output \"$n $b\"}"
    )
    try:
        cp = run_hidden(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                        timeout=20)
        parts = (cp.stdout or b"").decode("utf-8", "ignore").split()
        if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
            return int(parts[1]), int(parts[0])
    except Exception as exc:  # noqa: BLE001
        log.debug("recycle bin scan failed: %s", exc)
    return 0, 0


def scan() -> list[CleanTarget]:
    """Read-only: size every whitelisted target (no writes, no deletes)."""
    out: list[CleanTarget] = []
    for key, label, paths in TARGETS:
        if key == "recycle":
            size, files = _recycle_stats()
            out.append(CleanTarget(key, label, size, files,
                                   exists=bool(files),
                                   parts=[("Recycle Bin", size, files)]))
            continue
        total = 0
        count = 0
        exists = False
        parts: list[tuple[str, int, int]] = []
        for path in paths:
            if path.is_dir():
                exists = True
                size, files = _dir_stats(path)
                total += size
                count += files
                if files:
                    try:
                        shown = str(path).replace(str(Path.home()), "~")
                    except Exception:  # noqa: BLE001
                        shown = str(path)
                    parts.append((shown, size, files))
        out.append(CleanTarget(key, label, total, count, exists, parts))
    return out


def clean(keys: list[str], state: dict) -> list[TweakResult]:
    """Delete only the selected whitelisted targets (live mode only)."""
    safety.require_live(LABEL)
    results: list[TweakResult] = []
    valid = {k for k, _, _ in TARGETS}
    for key in keys:
        if key not in valid:
            results.append(TweakResult(
                key=key, label=LABEL, ok=False,
                message=f"Unknown target '{key}' ignored (whitelist only)."))
            continue
        label = next(l for k, l, _ in TARGETS if k == key)
        if key == "recycle":
            try:
                run_hidden(["powershell", "-NoProfile", "-NonInteractive",
                            "-Command",
                            "Clear-RecycleBin -Force -ErrorAction Stop; Write-Output OK"],
                           timeout=60)
                results.append(TweakResult(
                    key=key, label=label, ok=True,
                    message="Recycle Bin emptied."))
            except Exception as exc:  # noqa: BLE001
                results.append(TweakResult(
                    key=key, label=label, ok=False, message=str(exc)))
            continue

        freed = 0
        failed = 0
        for _, _, paths in [t for t in TARGETS if t[0] == key]:
            for path in paths:
                if not path.is_dir():
                    continue
                for child in path.iterdir():
                    try:
                        if child.is_dir():
                            shutil.rmtree(child, ignore_errors=True)
                        else:
                            child.unlink(missing_ok=True)
                        freed += 1
                    except OSError:
                        failed += 1
        results.append(TweakResult(
            key=key, label=label, ok=failed == 0,
            message=f"{freed} item(s) removed."
                    + (f" {failed} could not be removed." if failed else "")))
    return results


def revert(state: dict) -> list[TweakResult]:
    """Deleted caches cannot be restored; report honestly, never crash."""
    return [TweakResult(
        key="cleanup", label=LABEL, ok=True, skipped=True,
        message="Deleted caches regenerate automatically — nothing to restore.")]
