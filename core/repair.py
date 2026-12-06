"""Windows repair & quick actions (Toolbox, v1.4.0).

Read-only helpers (control-panel shortcuts, DISM/SFC health report) run
anywhere.  Mutations (Explorer restart, update-cache clear) are hard-gated
by :func:`core.safety.require_live` and only run from an explicit click in
live mode.
"""

from __future__ import annotations

import logging
import subprocess

from core import safety
from core.tweaks import TweakResult
from utils.win_utils import is_admin, run_hidden, run_powershell

log = logging.getLogger(__name__)

LABEL = "Windows repair"


def restart_explorer() -> TweakResult:
    """Restart Explorer.exe (fixes taskbar / shell glitches)."""
    safety.require_live("Restart Explorer")
    try:
        ok, out = run_powershell(
            "Stop-Process -Name explorer -Force -ErrorAction SilentlyContinue; "
            "Start-Sleep -Milliseconds 700; Start-Process explorer; "
            "Write-Output 'OK'",
            timeout=25,
        )
        if ok and "OK" in out:
            return TweakResult(key="restart_explorer", label=LABEL, ok=True,
                               message="Explorer restarted (taskbar/desktop refreshed).")
        return TweakResult(key="restart_explorer", label=LABEL, ok=False,
                           message="Explorer restart failed.")
    except Exception as exc:  # noqa: BLE001
        return TweakResult(key="restart_explorer", label=LABEL, ok=False,
                           message=str(exc))


def clear_update_cache() -> TweakResult:
    """Stop update services, clear SoftwareDistribution\\Download, restart."""
    safety.require_live("Clear Windows Update cache")
    if not is_admin():
        return TweakResult(key="update_cache", label=LABEL, ok=False,
                           needs_admin=True, message="Requires administrator.")
    messages: list[str] = []
    try:
        run_hidden(["net", "stop", "wuauserv"], timeout=20)
        run_hidden(["net", "stop", "bits"], timeout=20)
        ok, out = run_powershell(
            "$p=\"$env:windir\\SoftwareDistribution\\Download\"; "
            "if (Test-Path $p) { Get-ChildItem $p -Force | "
            "Remove-Item -Recurse -Force -ErrorAction SilentlyContinue }; "
            "Write-Output 'CLEARED'",
            timeout=90,
        )
        messages.append("download cache cleared" if ok and "CLEARED" in out
                        else "cache clear had errors")
    except Exception as exc:  # noqa: BLE001
        messages.append(f"clear failed: {exc}")
    finally:
        try:
            run_hidden(["net", "start", "wuauserv"], timeout=20)
            run_hidden(["net", "start", "bits"], timeout=20)
        except Exception:  # noqa: BLE001
            log.debug("could not restart update services", exc_info=True)
    return TweakResult(key="update_cache", label=LABEL,
                       ok=all("cleared" in m for m in messages),
                       message="; ".join(messages) or "nothing to do")


def flush_dns_winsock() -> TweakResult:
    """Flush DNS + ARP and reset Winsock (classic 'no connection' fix)."""
    safety.require_live("Flush DNS & Winsock Reset")
    notes: list[str] = []
    winsock_ok = False
    try:
        run_hidden(["ipconfig", "/flushdns"], timeout=20)
        notes.append("DNS flushed")
        run_hidden(["netsh", "interface", "ip", "delete", "arpcache"],
                   timeout=20)
        notes.append("ARP cleared")
        cp = run_hidden(["netsh", "winsock", "reset"], timeout=40)
        if getattr(cp, "returncode", 1) == 0:
            winsock_ok = True
            notes.append("Winsock reset (reboot to finish)")
        else:
            notes.append("Winsock reset needs administrator")
    except Exception as exc:  # noqa: BLE001
        return TweakResult(key="flush_winsock", label=LABEL, ok=False,
                           message=str(exc))
    return TweakResult(key="flush_winsock", label=LABEL, ok=winsock_ok,
                       needs_admin=not winsock_ok,
                       message="; ".join(notes) + ".")


def resync_time() -> TweakResult:
    """Force a Windows Time (w32tm) resync - fixes a drifting clock.

    A wrong clock breaks TLS handshakes, logins and scheduled tasks, so a
    one-click resync against time.windows.com is a genuine repair action.
    """
    safety.require_live("Resync System Clock (Windows Time)")
    if not is_admin():
        return TweakResult(key="time_sync", label=LABEL, ok=False,
                           needs_admin=True, message="Requires administrator.")
    notes: list[str] = []
    try:
        svc = run_hidden(["net", "start", "w32time"], timeout=20)
        if getattr(svc, "returncode", 1) == 0:
            notes.append("Windows Time service running")
        cp = run_hidden(["w32tm", "/resync", "/force"], timeout=25)
        text = ((getattr(cp, "stdout", "") or "")
                + (getattr(cp, "stderr", "") or "")).lower()
        ok = ("success" in text
              or getattr(cp, "returncode", 1) == 0
              and "error" not in text)
        if ok:
            notes.append("clock resynced with time.windows.com")
        else:
            notes.append("w32tm could not resync (clock drifted or the "
                         "service is disabled)")
        return TweakResult(key="time_sync", label=LABEL, ok=ok,
                           needs_admin=not ok,
                           message="; ".join(notes) + ".")
    except Exception as exc:  # noqa: BLE001
        return TweakResult(key="time_sync", label=LABEL, ok=False,
                           message=str(exc))


def reset_audio_service() -> TweakResult:
    """Restart the Windows Audio service (sound glitches fix)."""
    safety.require_live("Reset Windows Audio Service")
    if not is_admin():
        return TweakResult(key="audio_service", label=LABEL, ok=False,
                           needs_admin=True, message="Requires administrator.")
    try:
        run_hidden(["net", "stop", "Audiosrv"], timeout=20)
        run_hidden(["net", "start", "Audiosrv"], timeout=20)
        return TweakResult(key="audio_service", label=LABEL, ok=True,
                           message="Windows Audio service restarted.")
    except Exception as exc:  # noqa: BLE001
        return TweakResult(key="audio_service", label=LABEL, ok=False,
                           message=str(exc))


def rebuild_icon_cache() -> TweakResult:
    """Rebuild Explorer icon/thumbnail caches and refresh the shell."""
    safety.require_live("Rebuild Icon & Thumbnail Cache")
    import os
    from pathlib import Path

    removed = 0
    explorer_dir = (Path(os.environ.get("LOCALAPPDATA", ""))
                    / "Microsoft" / "Windows" / "Explorer")
    # Explorer keeps the cache files open - stop it while they are deleted
    try:
        run_powershell("Stop-Process -Name explorer -Force "
                       "-ErrorAction SilentlyContinue", timeout=20)
    except Exception:  # noqa: BLE001
        pass
    try:
        if explorer_dir.is_dir():
            for pattern in ("iconcache_*.db", "thumbcache_*.db"):
                for path in explorer_dir.glob(pattern):
                    try:
                        path.unlink()
                        removed += 1
                    except OSError:
                        continue
    finally:
        try:
            run_powershell("Start-Process explorer", timeout=20)
        except Exception:  # noqa: BLE001
            log.debug("could not restart explorer", exc_info=True)
    if removed:
        return TweakResult(
            key="icon_cache", label=LABEL, ok=True,
            message=(f"{removed} icon/thumbnail cache file(s) rebuilt - "
                     "Explorer was refreshed."))
    return TweakResult(
        key="icon_cache", label=LABEL, ok=False,
        message="No icon cache files could be removed (Explorer restart "
                "may be required).")


def health_check() -> dict:
    """Read-only DISM CheckHealth + SFC verify report (may need admin)."""
    report: dict[str, str] = {}
    try:
        cp = run_hidden(
            ["dism", "/Online", "/Cleanup-Image", "/CheckHealth"],
            timeout=120)
        text = (cp.stdout or b"").decode("utf-8", "ignore")
        err = (cp.stderr or b"").decode("utf-8", "ignore")
        report["dism"] = (text or err).strip()[-1200:] or "no output"
    except Exception as exc:  # noqa: BLE001
        report["dism"] = f"DISM check failed: {exc}"
    try:
        cp = run_hidden(["sfc", "/verifyonly"], timeout=240)
        text = (cp.stdout or b"").decode("utf-8", "ignore")
        err = (cp.stderr or b"").decode("utf-8", "ignore")
        report["sfc"] = (text or err).strip()[-1200:] or "no output"
    except Exception as exc:  # noqa: BLE001
        report["sfc"] = f"SFC check failed: {exc}"
    log.info("health check finished")
    return report


_PANELS = {
    "sound": ["control", "mmsys.cpl"],
    "display": ["control", "desk.cpl"],
    "network": ["control", "ncpa.cpl"],
}


def open_control_panel(kind: str) -> bool:
    """Open a Windows control panel page (read-only, no changes)."""
    cmd = _PANELS.get(kind)
    if cmd is None:
        return False
    try:
        subprocess.Popen(cmd)  # noqa: S603 - fixed command shapes
        return True
    except Exception:  # noqa: BLE001
        log.debug("could not open control panel %s", kind, exc_info=True)
        return False
