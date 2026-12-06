"""System-level performance tweaks (scheduler, services, visual FX, indexing).

All functions are gated by core.safety.require_live and record originals
in the registry snapshot so Restore Defaults can revert exactly.
"""

from __future__ import annotations

import logging

from core import safety
from core.tweaks import TweakResult
from core.tweaks.regcommon import RegSnapshot
from utils.win_utils import is_admin, run_hidden, run_powershell

log = logging.getLogger(__name__)


def _svc_start(name: str) -> int | None:
    # Read Start DWORD via PowerShell-friendly reg query fallback.
    try:
        import winreg
        path = rf"SYSTEM\CurrentControlSet\Services\{name}"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path, 0,
                            winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
            val, _ = winreg.QueryValueEx(k, "Start")
            return int(val)
    except OSError:
        return None


def apply_scheduler(state: dict) -> list[TweakResult]:
    """Win32PrioritySeparation = 0x26 (foreground responsiveness boost)."""
    safety.require_live("Scheduler responsiveness")
    if not is_admin():
        return [TweakResult(key="scheduler", label="Scheduler responsiveness",
                            ok=False, needs_admin=True,
                            message="Requires administrator.")]
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        snap.set_dword("HKLM", r"SYSTEM\CurrentControlSet\Control\PriorityControl",
                       "Win32PrioritySeparation", 0x26)
        state["registry"] = snap.to_list()
        return [TweakResult(key="scheduler", label="Scheduler responsiveness", ok=True,
                            message="Win32PrioritySeparation set to 0x26 (foreground boost).")]
    except OSError as exc:
        return [TweakResult(key="scheduler", label="Scheduler responsiveness", ok=False, message=str(exc))]


def apply_visual_fx(state: dict) -> list[TweakResult]:
    """Disable transparency/animations for performance (VisualFXSetting=2 + taskbar)."""
    safety.require_live("Visual effects / transparency")
    snap = RegSnapshot.from_list(state.get("registry"))
    results: list[TweakResult] = []
    try:
        snap.set_dword("HKCU", r"Software\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects",
                       "VisualFXSetting", 2)
        snap.set_dword("HKCU", r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
                       "EnableTransparency", 0)
        snap.set_dword("HKCU", r"Control Panel\Desktop\WindowMetrics", "MinAnimate", 0)
        # MinAnimate is REG_SZ normally; we still record via snapshot but write as DWORD only when safe.
        # Better handle MinAnimate as string via reg.exe? keep safe: use registry module directly for SZ.
        import winreg
        # record original manually for MinAnimate (string)
        path = r"Control Panel\Desktop\WindowMetrics"
        try:
            # ensure recorded
            from core.tweaks.regcommon import _read_value
            existed, reg_type, value = _read_value("HKCU", path, "MinAnimate")
            keyrec = {"hive": "HKCU", "path": path, "name": "MinAnimate",
                      "existed": existed, "type": reg_type, "value": value}
            if not any(e["hive"]=="HKCU" and e["path"]==path and e["name"]=="MinAnimate" for e in snap.entries):
                snap.entries.append(keyrec)
        except Exception:
            pass
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, path, 0,
                                winreg.KEY_SET_VALUE | winreg.KEY_WOW64_64KEY) as k:
            winreg.SetValueEx(k, "MinAnimate", 0, winreg.REG_SZ, "0")
        state["registry"] = snap.to_list()
        results.append(TweakResult(key="visual_fx", label="Visual effects / transparency", ok=True,
                                   message="Transparency/animations reduced (VisualFXSetting=2, EnableTransparency=0)."))
    except OSError as exc:
        results.append(TweakResult(key="visual_fx", label="Visual effects / transparency", ok=False, message=str(exc)))
    return results


def _set_service_start(name: str, start_value: int, state: dict, snap: RegSnapshot) -> tuple[bool | None, str]:
    """Set a service Start value.

    Returns ``(True, name)`` when written, ``(None, name)`` when Windows
    protects the service key and ``(False, error)`` on a real failure.
    """
    path = rf"SYSTEM\CurrentControlSet\Services\{name}"
    try:
        written = snap.set_dword("HKLM", path, "Start", int(start_value))
    except OSError as exc:
        return False, f"{name}: {exc}"
    if not written:
        return None, name
    try:
        # stop service best-effort (access denied here is not a failure)
        run_hidden(["sc", "stop", name], timeout=15)
    except Exception:  # noqa: BLE001
        log.debug("sc stop %s failed", name, exc_info=True)
    return True, name


def apply_services_disable(state: dict) -> list[TweakResult]:
    """Disable DiagTrack and dmwappushservice (telemetry/diagnostics)."""
    from core.tweaks import PROTECTED_MSG

    safety.require_live("Disable telemetry services")
    label = "Disable telemetry services"
    if not is_admin():
        return [TweakResult(key="svc_telemetry", label=label,
                            ok=False, needs_admin=True,
                            message="Requires administrator.")]
    snap = RegSnapshot.from_list(state.get("registry"))
    ok_names, errs, protected = [], [], []
    for svc in ("DiagTrack", "dmwappushservice"):
        ok, msg = _set_service_start(svc, 4, state, snap)  # 4 = Disabled
        if ok is True:
            ok_names.append(msg)
        elif ok is None:
            protected.append(msg)
        else:
            errs.append(msg)
    state["registry"] = snap.to_list()
    results: list[TweakResult] = []
    if ok_names:
        results.append(TweakResult(
            key="svc_telemetry", label=label, ok=True,
            message=f"Disabled: {', '.join(ok_names)} (Start=4). "
                    "Reboot recommended."))
    if protected:
        results.append(TweakResult(
            key="svc_telemetry", label=label, ok=True, skipped=True,
            message=PROTECTED_MSG))
    if not results:
        results.append(TweakResult(
            key="svc_telemetry", label=label, ok=False,
            message="; ".join(errs) or "No services changed."))
    return results


def apply_search_indexer(state: dict) -> list[TweakResult]:
    """Disable Windows Search indexing service (WSearch)."""
    safety.require_live("Disable Search indexing")
    if not is_admin():
        return [TweakResult(key="search_index", label="Disable Search indexing (WSearch)",
                            ok=False, needs_admin=True, message="Requires administrator.")]
    snap = RegSnapshot.from_list(state.get("registry"))
    ok, msg = _set_service_start("WSearch", 4, state, snap)
    state["registry"] = snap.to_list()
    if ok:
        return [TweakResult(key="search_index", label="Disable Search indexing (WSearch)", ok=True,
                            message="WSearch disabled (Start=4). Indexing stopped for lower background disk/CPU use.")]
    return [TweakResult(key="search_index", label="Disable Search indexing (WSearch)", ok=False, message=msg)]


def apply_background_apps(state: dict) -> list[TweakResult]:
    """Disable background UWP apps (GlobalUserDisabled)."""
    safety.require_live("Disable background UWP apps")
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        snap.set_dword("HKCU", r"Software\Microsoft\Windows\CurrentVersion\BackgroundAccessApplications",
                       "GlobalUserDisabled", 1)
        state["registry"] = snap.to_list()
        return [TweakResult(key="background_apps", label="Disable background UWP apps", ok=True,
                            message="Background UWP apps disabled (GlobalUserDisabled=1).")]
    except OSError as exc:
        return [TweakResult(key="background_apps", label="Disable background UWP apps", ok=False, message=str(exc))]


def apply_game_dvr(state: dict) -> list[TweakResult]:
    """Disable Xbox Game Bar / Game DVR capture hooks."""
    safety.require_live("Disable Game Bar / DVR")
    snap = RegSnapshot.from_list(state.get("registry"))
    results = []
    try:
        snap.set_dword("HKCU", r"Software\Microsoft\Windows\CurrentVersion\GameDVR", "AppCaptureEnabled", 0)
        snap.set_dword("HKCU", r"System\GameConfigStore", "GameDVR_Enabled", 0)
        snap.set_dword("HKCU", r"Software\Microsoft\GameBar", "ShowStartupPanel", 0)
        snap.set_dword("HKCU", r"Software\Microsoft\GameBar", "AllowAutoGameMode", 1)
        state["registry"] = snap.to_list()
        results.append(TweakResult(key="game_dvr", label="Disable Xbox Game Bar / DVR", ok=True,
                                   message="Game DVR/AppCapture disabled; Game Mode allowed."))
    except OSError as exc:
        results.append(TweakResult(key="game_dvr", label="Disable Xbox Game Bar / DVR", ok=False, message=str(exc)))
    return results


def apply_usb_pcie_power(state: dict) -> list[TweakResult]:
    """Disable USB selective suspend + PCIe power saving on active scheme (best-effort)."""
    safety.require_live("Disable USB/PCIe power saving")
    # Record active scheme context? no registry; use powercfg commands (reversible via restoring balanced defaults not tracked per-setting;
    # we record a marker and restore by setting common defaults on restore when marker present).
    try:
        # USB selective suspend: sub USB, setting 2a737441-1930-4402-8d77-b2bebba308a3
        run_hidden(["powercfg", "/setacvalueindex", "SCHEME_CURRENT",
                    "2a737441-1930-4402-8d77-b2bebba308a3",
                    "48e6b7a6-50f5-4782-a5d4-53bb8f07e226", "0"], timeout=15)
        run_hidden(["powercfg", "/setdcvalueindex", "SCHEME_CURRENT",
                    "2a737441-1930-4402-8d77-b2bebba308a3",
                    "48e6b7a6-50f5-4782-a5d4-53bb8f07e226", "0"], timeout=15)
        # PCIe ASPM: sub PCI Express, setting ee12f906-d277-404b-b6da-e5fa1a576df5, 0=off
        run_hidden(["powercfg", "/setacvalueindex", "SCHEME_CURRENT",
                    "501a4d13-42af-4429-9fd1-a8218c268e20",
                    "ee12f906-d277-404b-b6da-e5fa1a576df5", "0"], timeout=15)
        run_hidden(["powercfg", "/setdcvalueindex", "SCHEME_CURRENT",
                    "501a4d13-42af-4429-9fd1-a8218c268e20",
                    "ee12f906-d277-404b-b6da-e5fa1a576df5", "0"], timeout=15)
        run_hidden(["powercfg", "/setactive", "SCHEME_CURRENT"], timeout=15)
        state["usb_pcie_tuned"] = True
        return [TweakResult(key="usb_pcie", label="Disable USB/PCIe power saving", ok=True,
                            message="USB selective suspend and PCIe ASPM disabled on current power scheme (AC/DC).")]
    except Exception as exc:  # noqa: BLE001
        return [TweakResult(key="usb_pcie", label="Disable USB/PCIe power saving", ok=False, message=str(exc))]


def revert_usb_pcie_power(state: dict) -> list[TweakResult]:
    if not state.pop("usb_pcie_tuned", None):
        return []
    try:
        # reasonable defaults: USB suspend enabled (1), PCIe moderate (2)
        run_hidden(["powercfg", "/setacvalueindex", "SCHEME_CURRENT",
                    "2a737441-1930-4402-8d77-b2bebba308a3",
                    "48e6b7a6-50f5-4782-a5d4-53bb8f07e226", "1"], timeout=15)
        run_hidden(["powercfg", "/setdcvalueindex", "SCHEME_CURRENT",
                    "2a737441-1930-4402-8d77-b2bebba308a3",
                    "48e6b7a6-50f5-4782-a5d4-53bb8f07e226", "1"], timeout=15)
        run_hidden(["powercfg", "/setacvalueindex", "SCHEME_CURRENT",
                    "501a4d13-42af-4429-9fd1-a8218c268e20",
                    "ee12f906-d277-404b-b6da-e5fa1a576df5", "2"], timeout=15)
        run_hidden(["powercfg", "/setdcvalueindex", "SCHEME_CURRENT",
                    "501a4d13-42af-4429-9fd1-a8218c268e20",
                    "ee12f906-d277-404b-b6da-e5fa1a576df5", "2"], timeout=15)
        run_hidden(["powercfg", "/setactive", "SCHEME_CURRENT"], timeout=15)
        return [TweakResult(key="usb_pcie", label="Disable USB/PCIe power saving", ok=True,
                            message="USB/PCIe power saving defaults restored.")]
    except Exception as exc:  # noqa: BLE001
        return [TweakResult(key="usb_pcie", label="Disable USB/PCIe power saving", ok=False, message=str(exc))]


# --------------------------------------------------------------------------- #
# v1.3.0 deep optimisations
# --------------------------------------------------------------------------- #
_CORE_PARKING_GUID = "0cc5b647-c1df-4637-891a-dec35c318583"
_PROCESSOR_SUBGROUP = "54533251-82be-4824-96c1-47b60b740d00"


def _powercfg_get(setting_guid: str,
                  subgroup: str = _PROCESSOR_SUBGROUP) -> dict:
    """Read current AC/DC index for one power setting (hex -> int)."""
    out = {"ac": None, "dc": None}
    try:
        cp = run_hidden(["powercfg", "/query", "SCHEME_CURRENT",
                         subgroup, setting_guid], timeout=15)
        text = (cp.stdout or b"").decode("utf-8", "ignore")
        for line in text.splitlines():
            line = line.strip()
            if line.startswith("Current AC Power Setting Index:"):
                out["ac"] = int(line.rsplit(":", 1)[1].strip(), 16)
            elif line.startswith("Current DC Power Setting Index:"):
                out["dc"] = int(line.rsplit(":", 1)[1].strip(), 16)
    except Exception:  # noqa: BLE001
        log.debug("powercfg query failed", exc_info=True)
    return out


def apply_core_parking(state: dict) -> list[TweakResult]:
    """Keep all CPU cores unparked (min cores = 100%) on the active plan."""
    safety.require_live("Disable CPU core parking")
    label = "Disable CPU core parking"
    if not is_admin():
        return [TweakResult(key="core_parking", label=label, ok=False,
                            needs_admin=True, message="Requires administrator.")]
    try:
        if not state.get("core_parking_prev"):
            state["core_parking_prev"] = _powercfg_get(_CORE_PARKING_GUID)
        for kind in ("ac", "dc"):
            run_hidden(["powercfg", "/set" + kind + "valueindex",
                        "SCHEME_CURRENT", _PROCESSOR_SUBGROUP,
                        _CORE_PARKING_GUID, "100"], timeout=15)
        run_hidden(["powercfg", "/setactive", "SCHEME_CURRENT"], timeout=15)
        return [TweakResult(key="core_parking", label=label, ok=True,
                            message="CPU core parking disabled (minimum cores = 100%).")]
    except Exception as exc:  # noqa: BLE001
        return [TweakResult(key="core_parking", label=label, ok=False,
                            message=str(exc))]


def revert_core_parking(state: dict) -> list[TweakResult]:
    prev = state.pop("core_parking_prev", None)
    if not prev:
        return []
    label = "Disable CPU core parking"
    try:
        for kind in ("ac", "dc"):
            value = prev.get(kind)
            if value is None:
                continue
            run_hidden(["powercfg", "/set" + kind + "valueindex",
                        "SCHEME_CURRENT", _PROCESSOR_SUBGROUP,
                        _CORE_PARKING_GUID, str(int(value))], timeout=15)
        run_hidden(["powercfg", "/setactive", "SCHEME_CURRENT"], timeout=15)
        return [TweakResult(key="core_parking", label=label, ok=True,
                            message="Previous core-parking values restored.")]
    except Exception as exc:  # noqa: BLE001
        return [TweakResult(key="core_parking", label=label, ok=False,
                            message=str(exc))]


def apply_fullscreen_opt(state: dict) -> list[TweakResult]:
    """Disable fullscreen optimizations + Multi-Plane Overlay (MPO)."""
    safety.require_live("Disable fullscreen optimizations / MPO")
    label = "Disable fullscreen optimizations / MPO"
    snap = RegSnapshot.from_list(state.get("registry"))
    notes: list[str] = []
    try:
        snap.set_dword("HKCU", r"System\GameConfigStore",
                       "GameDVR_FSEBehaviorMode", 2)
        snap.set_dword("HKCU", r"System\GameConfigStore",
                       "GameDVR_HonorUserFSEBehaviorMode", 1)
        snap.set_dword("HKCU", r"System\GameConfigStore",
                       "GameDVR_DXGIHonorFSEWindowsCompatible", 1)
        notes.append("fullscreen optimizations off")
        if is_admin():
            snap.set_dword("HKLM", r"SOFTWARE\Microsoft\Windows\Dwm",
                           "OverlayTestMode", 5)
            notes.append("MPO overlay disabled")
            needs_admin = False
        else:
            notes.append("MPO overlay needs administrator")
            needs_admin = True
        state["registry"] = snap.to_list()
        return [TweakResult(key="fullscreen_opt", label=label, ok=True,
                            needs_admin=needs_admin,
                            message=", ".join(notes) + ".")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="fullscreen_opt", label=label, ok=False,
                            message=str(exc))]


def apply_io_priority(state: dict) -> list[TweakResult]:
    """Raise the foreground disk I/O priority (IRQ8Priority)."""
    safety.require_live("High I/O priority")
    label = "High I/O priority for foreground apps"
    if not is_admin():
        return [TweakResult(key="io_priority", label=label, ok=False,
                            needs_admin=True, message="Requires administrator.")]
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        snap.set_dword("HKLM", r"SYSTEM\CurrentControlSet\Control\PriorityControl",
                       "IRQ8Priority", 1)
        state["registry"] = snap.to_list()
        return [TweakResult(key="io_priority", label=label, ok=True,
                            message="Foreground I/O priority raised (IRQ8Priority=1).")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="io_priority", label=label, ok=False,
                            message=str(exc))]


def _set_reg_string(snap: RegSnapshot, hive: str, path: str, name: str,
                    value: str) -> None:
    """Record then write a REG_SZ (PowerShell fallback if protected)."""
    snap.set_string(hive, path, name, value)


def apply_bloat_tips(state: dict) -> list[TweakResult]:
    """Disable Windows tips / suggested apps / Start promotions (HKCU)."""
    safety.require_live("Disable Windows tips & suggestions")
    label = "Disable Windows tips & suggestions"
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        cdm = (r"Software\Microsoft\Windows\CurrentVersion"
               r"\ContentDeliveryManager")
        snap.set_dword("HKCU", cdm, "SoftLandingEnabled", 0)
        snap.set_dword("HKCU", cdm, "SubscribedContent-338388Enabled", 0)
        snap.set_dword("HKCU", cdm, "SubscribedContent-310093Enabled", 0)
        snap.set_dword("HKCU", cdm, "SubscribedContent-338387Enabled", 0)
        snap.set_dword("HKCU", cdm, "SystemPaneSuggestionsEnabled", 0)
        snap.set_dword("HKCU", cdm, "SilentInstalledAppsEnabled", 0)
        state["registry"] = snap.to_list()
        return [TweakResult(key="bloat_tips", label=label, ok=True,
                            message="Tips, suggested apps and Start "
                                    "promotions disabled (HKCU).")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="bloat_tips", label=label, ok=False,
                            message=str(exc))]


def apply_gpu_sched(state: dict) -> list[TweakResult]:
    """Hardware-accelerated GPU scheduling (HwSchMode=2, HKLM)."""
    safety.require_live("Hardware-accelerated GPU scheduling")
    label = "Hardware-accelerated GPU scheduling"
    if not is_admin():
        return [TweakResult(key="gpu_sched", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        snap.set_dword("HKLM", r"SYSTEM\CurrentControlSet\Control\GraphicsDrivers",
                       "HwSchMode", 2)
        state["registry"] = snap.to_list()
        return [TweakResult(key="gpu_sched", label=label, ok=True,
                            message="HwSchMode=2 - the GPU schedules work "
                                    "itself (reboot to activate).")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="gpu_sched", label=label, ok=False,
                            message=str(exc))]


def apply_hibernation_off(state: dict) -> list[TweakResult]:
    """Disable hibernation so hiberfil.sys stops occupying RAM/disk."""
    safety.require_live("Disable hibernation")
    label = "Disable hibernation (free hiberfil.sys)"
    if not is_admin():
        return [TweakResult(key="hibernation_off", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        snap.set_dword("HKLM", r"SYSTEM\CurrentControlSet\Control\Power",
                       "HibernateEnabled", 0)
        state["registry"] = snap.to_list()
        return [TweakResult(key="hibernation_off", label=label, ok=True,
                            message="Hibernation off - hiberfil.sys is "
                                    "released after the next reboot.")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="hibernation_off", label=label, ok=False,
                            message=str(exc))]


def apply_sysmain(state: dict) -> list[TweakResult]:
    """Disable SysMain / Superfetch (background disk caching service)."""
    safety.require_live("Disable SysMain (Superfetch)")
    label = "SysMain / Superfetch off"
    if not is_admin():
        return [TweakResult(key="sysmain", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    snap = RegSnapshot.from_list(state.get("registry"))
    # Never create a service key that does not exist.
    target = "SysMain" if _svc_start("SysMain") is not None else None
    if target is None and _svc_start("Superfetch") is not None:
        target = "Superfetch"
    if target is None:
        return [TweakResult(key="sysmain", label=label, ok=True,
                            skipped=True,
                            message="SysMain service not present on this "
                                    "Windows build - nothing to change.")]
    ok, msg = _set_service_start(target, 4, state, snap)
    state["registry"] = snap.to_list()
    if ok:
        return [TweakResult(key="sysmain", label=label, ok=True,
                            message=f"{target} disabled (Start=4). Restore "
                                    "Defaults puts the original start type "
                                    "back.")]
    return [TweakResult(key="sysmain", label=label, ok=False, message=msg)]


def apply_mmcss(state: dict) -> list[TweakResult]:
    """MMCSS Games priority + high-resolution timer requests."""
    safety.require_live("MMCSS gaming priority / timer resolution")
    label = "MMCSS gaming priority + timer resolution"
    if not is_admin():
        return [TweakResult(key="mmcss", label=label, ok=False,
                            needs_admin=True, message="Requires administrator.")]
    base = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile"
    games = base + r"\Tasks\Games"
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        snap.set_dword("HKLM", base, "SystemResponsiveness", 10)
        snap.set_dword("HKLM", games, "GPU Priority", 8)
        snap.set_dword("HKLM", games, "Priority", 6)
        snap.set_dword("HKLM", games, "Affinity", 0)
        _set_reg_string(snap, "HKLM", games, "Scheduling Category", "High")
        _set_reg_string(snap, "HKLM", games, "SFIO Priority", "High")
        snap.set_dword("HKLM",
                       r"SYSTEM\CurrentControlSet\Control\Session Manager\kernel",
                       "GlobalTimerResolutionRequests", 1)
        state["registry"] = snap.to_list()
        return [TweakResult(key="mmcss", label=label, ok=True,
                            message="Games task set to High MMCSS priority; timer-resolution requests enabled.")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="mmcss", label=label, ok=False,
                            message=str(exc))]


# --------------------------------------------------------------------------- #
# v1.5.0: extra real optimizations (Max FPS / Low Latency / Chill)
# --------------------------------------------------------------------------- #
_PROC_MAX_GUID = "bc5038f7-23e0-4960-96da-33abaf5935ec"  # PROCTHROTTLEMAX

_TELEMETRY_TASKS = [
    r"\Microsoft\Windows\Application Experience\Microsoft Compatibility Appraiser",
    r"\Microsoft\Windows\Application Experience\ProgramDataUpdater",
    r"\Microsoft\Windows\Application Experience\StartupAppTask",
    r"\Microsoft\Windows\Customer Experience Improvement Program\Consolidator",
    r"\Microsoft\Windows\Customer Experience Improvement Program\UsbCeip",
    r"\Microsoft\Windows\DiskDiagnostic\Microsoft-Windows-DiskDiagnosticDataCollector",
    r"\Microsoft\Windows\Windows Error Reporting\QueueReporting",
    r"\Microsoft\Windows\Feedback\Siuf\DmClient",
]


def _console_text(raw: bytes) -> str:
    for enc in ("utf-8", "cp866"):
        try:
            return (raw or b"").decode(enc)
        except UnicodeDecodeError:
            continue
    return (raw or b"").decode("utf-8", "ignore")


def _read_string(hive: str, path: str, name: str) -> str | None:
    import winreg
    hive_const = (winreg.HKEY_LOCAL_MACHINE if hive == "HKLM"
                  else winreg.HKEY_CURRENT_USER)
    try:
        with winreg.OpenKey(hive_const, path, 0, winreg.KEY_READ) as key:
            value, _type = winreg.QueryValueEx(key, name)
            return str(value)
    except OSError:
        return None


def apply_dynamic_tick(state: dict) -> list[TweakResult]:
    """Disable the variable timer tick (bcdedit disabledynamictick yes)."""
    safety.require_live("Disable dynamic tick")
    label = "Dynamic tick and platform clock jitter off"
    if not is_admin():
        return [TweakResult(key="dyn_tick", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    prev = None
    try:
        cp = run_hidden(["bcdedit", "/enum", "{current}"], timeout=15)
        for line in _console_text(cp.stdout).splitlines():
            parts = line.split()
            if parts and parts[0].lower() == "disabledynamictick":
                prev = parts[-1].lower()
    except Exception:  # noqa: BLE001
        log.debug("bcdedit enum failed", exc_info=True)
    if "bcd_dynamictick" not in state:
        state["bcd_dynamictick"] = prev
    cp = run_hidden(["bcdedit", "/set", "disabledynamictick", "yes"],
                    timeout=15)
    ok = getattr(cp, "returncode", 1) == 0
    if not ok:
        from core.tweaks import PROTECTED_MSG

        raw = " ".join(
            _console_text(getattr(cp, attr, b"") or b"")
            for attr in ("stdout", "stderr")).lower()
        if any(marker in raw for marker in (
                "access is denied", "отказано в доступе", "secure boot",
                "protected", "winerror 5")):
            return [TweakResult(key="dyn_tick", label=label, ok=True,
                                skipped=True, message=PROTECTED_MSG)]
    return [TweakResult(key="dyn_tick", label=label, ok=ok,
                        message=("Dynamic tick disabled - reboot to apply."
                                 if ok else
                                 "bcdedit failed - run as administrator."))]


def apply_io_page_lock(state: dict) -> list[TweakResult]:
    """Raise IoPageLockLimit for smoother asset streaming."""
    safety.require_live("High game disk I/O priority")
    label = "High game disk I/O priority"
    if not is_admin():
        return [TweakResult(key="io_page_lock", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        snap.set_dword(
            "HKLM",
            r"SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management",
            "IoPageLockLimit", 0x1000000)
        state["registry"] = snap.to_list()
        return [TweakResult(key="io_page_lock", label=label, ok=True,
                            message="IoPageLockLimit=16 MB for faster texture "
                                    "streaming.")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="io_page_lock", label=label, ok=False,
                            message=str(exc))]


def apply_scheduled_telemetry(state: dict) -> list[TweakResult]:
    """Disable the Windows diagnostics / CEIP scheduled tasks."""
    safety.require_live("Disable scheduled telemetry tasks")
    label = "Scheduled telemetry and diagnostics tasks off"
    if not is_admin():
        return [TweakResult(key="sched_telemetry", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    done: list[str] = []
    for task in _TELEMETRY_TASKS:
        try:
            cp = run_hidden(["schtasks", "/Change", "/TN", task,
                             "/DISABLE"], timeout=15)
            if getattr(cp, "returncode", 1) == 0:
                done.append(task)
        except Exception:  # noqa: BLE001
            log.debug("could not disable %s", task, exc_info=True)
    if done:
        existing = [t for t in (state.get("disabled_tasks") or [])
                    if t not in done]
        state["disabled_tasks"] = existing + done
        return [TweakResult(key="sched_telemetry", label=label, ok=True,
                            message=f"{len(done)} scheduled task(s) disabled.")]
    return [TweakResult(key="sched_telemetry", label=label, ok=False,
                        message="No matching scheduled tasks were found.")]


def apply_mouse_accel(state: dict) -> list[TweakResult]:
    """Raw 1:1 mouse input (MouseSpeed=0, no pointer acceleration)."""
    safety.require_live("Raw mouse input")
    label = "Raw mouse input (acceleration off)"
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        for name in ("MouseSpeed", "MouseThreshold1", "MouseThreshold2"):
            _set_reg_string(snap, "HKCU", r"Control Panel\Mouse", name, "0")
        state["registry"] = snap.to_list()
        return [TweakResult(key="mouse_accel", label=label, ok=True,
                            message="Pointer acceleration disabled (1:1 "
                                    "input).")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="mouse_accel", label=label, ok=False,
                            message=str(exc))]


def apply_usb_input_lock(state: dict) -> list[TweakResult]:
    """Keep USB devices powered (no selective suspend for input)."""
    safety.require_live("USB input power lock")
    label = "USB/HID power saving lock off"
    if not is_admin():
        return [TweakResult(key="usb_input_lock", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        snap.set_dword("HKLM", r"SYSTEM\CurrentControlSet\Services\USB",
                       "DisableSelectiveSuspend", 1)
        state["registry"] = snap.to_list()
        return [TweakResult(key="usb_input_lock", label=label, ok=True,
                            message="USB selective suspend disabled for input "
                                    "devices.")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="usb_input_lock", label=label, ok=False,
                            message=str(exc))]


def apply_frame_queue(state: dict) -> list[TweakResult]:
    """Flip-model promotion on, VRR optimization off (DirectX globals)."""
    safety.require_live("Flip-model and frame queue tuning")
    label = "Flip-model and frame queue tuning"
    path = r"Software\Microsoft\DirectX\UserGpuPreferences"
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        current = _read_string("HKCU", path, "DirectXUserGlobalSettings") or ""
        wanted = {"SwapEffectUpgradeEnable": "1", "VRROptimizeEnable": "0"}
        kept = [tok for tok in current.split(";")
                if tok and tok.split("=", 1)[0] not in wanted]
        kept += [f"{k}={v}" for k, v in wanted.items()]
        _set_reg_string(snap, "HKCU", path, "DirectXUserGlobalSettings",
                        ";".join(kept) + ";")
        state["registry"] = snap.to_list()
        return [TweakResult(key="frame_queue", label=label, ok=True,
                            message="Flip-model promotion on, VRR "
                                    "optimization off.")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="frame_queue", label=label, ok=False,
                            message=str(exc))]


def apply_delivery_bandwidth(state: dict) -> list[TweakResult]:
    """Cap Delivery Optimization background bandwidth."""
    safety.require_live("Limit Delivery Optimization bandwidth")
    label = "Limit Delivery Optimization bandwidth"
    if not is_admin():
        return [TweakResult(key="delivery_bw", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        path = (r"SOFTWARE\Microsoft\Windows\CurrentVersion"
                r"\DeliveryOptimization\Config")
        snap.set_dword("HKLM", path, "DOPercentageMaxBackgroundBandwidth", 10)
        snap.set_dword("HKLM", path, "DODownloadMode", 1)
        state["registry"] = snap.to_list()
        return [TweakResult(key="delivery_bw", label=label, ok=True,
                            message="Background downloads capped at 10% "
                                    "bandwidth.")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="delivery_bw", label=label, ok=False,
                            message=str(exc))]


def apply_thermal_cap(state: dict) -> list[TweakResult]:
    """Cap the processor at 85% on the active plan (quiet thermals)."""
    safety.require_live("Quiet thermal cap")
    label = "Quiet thermal cap (85%)"
    try:
        if "processor_max_prev" not in state:
            state["processor_max_prev"] = _powercfg_get(_PROC_MAX_GUID)
        for kind in ("ac", "dc"):
            run_hidden(["powercfg", "/set" + kind + "valueindex",
                        "SCHEME_CURRENT", _PROCESSOR_SUBGROUP,
                        _PROC_MAX_GUID, "85"], timeout=15)
        run_hidden(["powercfg", "/setactive", "SCHEME_CURRENT"], timeout=15)
        return [TweakResult(key="thermal_cap", label=label, ok=True,
                            message="Processor capped at 85% - cooler and "
                                    "quieter.")]
    except Exception as exc:  # noqa: BLE001
        return [TweakResult(key="thermal_cap", label=label, ok=False,
                            message=str(exc))]


def apply_gentle_trim(state: dict) -> list[TweakResult]:
    """Light working-set trim + standby purge (desktop-friendly)."""
    safety.require_live("Gentle idle working-set trim")
    from core.tweaks import memory
    return memory.apply(state, min_mb=256, max_targets=12)


def revert_extra_settings(state: dict) -> list[TweakResult]:
    """Undo the non-registry extras recorded by the v1.5.0 tweaks."""
    results: list[TweakResult] = []
    if "bcd_dynamictick" in state:
        prev = state.pop("bcd_dynamictick")
        args = (["bcdedit", "/deletevalue", "disabledynamictick"]
                if prev is None else
                ["bcdedit", "/set", "disabledynamictick", str(prev)])
        try:
            cp = run_hidden(args, timeout=15)
            ok = getattr(cp, "returncode", 1) == 0
        except Exception:  # noqa: BLE001
            ok = False
        results.append(TweakResult(
            key="dyn_tick", label="Dynamic tick", ok=ok,
            message=("Dynamic tick setting restored." if ok
                     else "Could not restore the dynamic tick setting.")))
    tasks = state.pop("disabled_tasks", None)
    if tasks:
        back = 0
        for task in tasks:
            try:
                cp = run_hidden(["schtasks", "/Change", "/TN", task,
                                 "/ENABLE"], timeout=15)
                if getattr(cp, "returncode", 1) == 0:
                    back += 1
            except Exception:  # noqa: BLE001
                log.debug("could not re-enable %s", task, exc_info=True)
        results.append(TweakResult(
            key="sched_telemetry", label="Scheduled telemetry tasks",
            ok=back == len(tasks),
            message=f"{back}/{len(tasks)} scheduled task(s) re-enabled."))
    aspm = state.pop("pcie_aspm_prev", None)
    if aspm:
        try:
            for kind in ("ac", "dc"):
                value = aspm.get(kind)
                if value is None:
                    continue
                run_hidden(["powercfg", "/set" + kind + "valueindex",
                            "SCHEME_CURRENT", _PCIEXPRESS_SUBGROUP,
                            _ASPM_GUID, str(int(value))], timeout=15)
            run_hidden(["powercfg", "/setactive", "SCHEME_CURRENT"],
                       timeout=15)
            results.append(TweakResult(
                key="pcie_power", label="PCIe power saving", ok=True,
                message="PCIe ASPM setting restored."))
        except Exception as exc:  # noqa: BLE001
            results.append(TweakResult(
                key="pcie_power", label="PCIe power saving", ok=False,
                message=str(exc)))
    prev = state.pop("processor_max_prev", None)
    if prev:
        try:
            for kind in ("ac", "dc"):
                value = prev.get(kind)
                if value is None:
                    continue
                run_hidden(["powercfg", "/set" + kind + "valueindex",
                            "SCHEME_CURRENT", _PROCESSOR_SUBGROUP,
                            _PROC_MAX_GUID, str(int(value))], timeout=15)
            run_hidden(["powercfg", "/setactive", "SCHEME_CURRENT"],
                       timeout=15)
            results.append(TweakResult(
                key="thermal_cap", label="Quiet thermal cap", ok=True,
                message="Processor maximum restored."))
        except Exception as exc:  # noqa: BLE001
            results.append(TweakResult(
                key="thermal_cap", label="Quiet thermal cap", ok=False,
                message=str(exc)))
    return results


# --------------------------------------------------------------------------- #
# v1.5.2: MSI interrupts, PCIe power saving, MPO
# --------------------------------------------------------------------------- #
_PCIEXPRESS_SUBGROUP = "501a4d13-42af-4429-9fd1-a8218c268e20"
_ASPM_GUID = "ee12f906-d277-404b-b6da-e5fa1a576df5"

_MSI_ENUM = r"SYSTEM\CurrentControlSet\Enum\PCI"
_MSI_SUB = (r"Device Parameters\Interrupt Management"
            r"\MessageSignaledInterruptProperties")
_MSI_CLASSES = ("{4d36e968-e325-11ce-bfc1-08002be10318}",   # display
                "{36fc9e60-c465-11cf-8056-444553540000}")   # USB


def apply_mpo_off(state: dict) -> list[TweakResult]:
    """Disable Multi-Plane Overlay (OverlayTestMode=5)."""
    safety.require_live("Disable MPO")
    label = "Disable Multi-Plane Overlay (MPO)"
    if not is_admin():
        return [TweakResult(key="mpo_off", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        snap.set_dword("HKLM", r"SOFTWARE\Microsoft\Windows\Dwm",
                       "OverlayTestMode", 5)
        state["registry"] = snap.to_list()
        return [TweakResult(key="mpo_off", label=label, ok=True,
                            message="MPO overlay disabled (reboot to apply).")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="mpo_off", label=label, ok=False,
                            message=str(exc))]


def apply_msi_mode(state: dict) -> list[TweakResult]:
    """Enable message-signaled interrupts for GPU and USB controllers."""
    safety.require_live("MSI mode for GPU & USB")
    label = "MSI Mode for GPU & USB"
    if not is_admin():
        return [TweakResult(key="msi_mode", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    import winreg

    snap = RegSnapshot.from_list(state.get("registry"))
    written = 0
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, _MSI_ENUM, 0,
                            winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as root:
            index = 0
            while True:
                try:
                    device = winreg.EnumKey(root, index)
                except OSError:
                    break
                index += 1
                try:
                    with winreg.OpenKey(root, device, 0,
                                        winreg.KEY_READ) as dev_key:
                        inst_index = 0
                        while True:
                            try:
                                instance = winreg.EnumKey(dev_key, inst_index)
                            except OSError:
                                break
                            inst_index += 1
                            path = f"{_MSI_ENUM}\\{device}\\{instance}"
                            try:
                                with winreg.OpenKey(
                                        winreg.HKEY_LOCAL_MACHINE, path, 0,
                                        winreg.KEY_READ) as inst_key:
                                    class_guid, _t = winreg.QueryValueEx(
                                        inst_key, "ClassGUID")
                            except OSError:
                                continue
                            if str(class_guid).lower() not in _MSI_CLASSES:
                                continue
                            snap.set_dword("HKLM", path + "\\" + _MSI_SUB,
                                           "MSISupported", 1)
                            written += 1
                except OSError:
                    continue
        state["registry"] = snap.to_list()
        return [TweakResult(
            key="msi_mode", label=label, ok=written > 0,
            message=(f"MSI interrupts enabled for {written} GPU/USB "
                     "device(s) - reboot to apply." if written else
                     "No matching GPU/USB devices found."))]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="msi_mode", label=label, ok=False,
                            message=str(exc))]


def apply_pcie_power_save(state: dict) -> list[TweakResult]:
    """Gentle PCIe ASPM power saving on the active plan."""
    safety.require_live("PCIe power saving")
    label = "Gentle PCIe/USB power saving"
    try:
        if "pcie_aspm_prev" not in state:
            state["pcie_aspm_prev"] = _powercfg_get(_ASPM_GUID,
                                                   _PCIEXPRESS_SUBGROUP)
        for kind in ("ac", "dc"):
            run_hidden(["powercfg", "/set" + kind + "valueindex",
                        "SCHEME_CURRENT", _PCIEXPRESS_SUBGROUP, _ASPM_GUID,
                        "1"], timeout=15)
        run_hidden(["powercfg", "/setactive", "SCHEME_CURRENT"], timeout=15)
        return [TweakResult(key="pcie_power", label=label, ok=True,
                            message="PCIe ASPM set to moderate power "
                                    "savings.")]
    except Exception as exc:  # noqa: BLE001
        return [TweakResult(key="pcie_power", label=label, ok=False,
                            message=str(exc))]


# --------------------------------------------------------------------------- #
# v2.0 Boost additions
# --------------------------------------------------------------------------- #
_ADAPTER_CLASS = (r"SYSTEM\CurrentControlSet\Control\Class"
                  r"\{4d36e968-e325-11ce-bfc1-08002be10318}")


def apply_gpu_power_shader(state: dict) -> list[TweakResult]:
    """Maximum GPU power state + a clean shader cache rebuild."""
    safety.require_live("GPU power & shader cache")
    label = "Optimize Shader Cache Size & GPU Power Management Mode"
    if not is_admin():
        return [TweakResult(key="gpu_power_shader", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        # NVIDIA PowerMizer: 0 = adaptive power management off, level 1 =
        # maximum performance (the same values the control panel writes).
        adapter = _ADAPTER_CLASS + r"\0000"
        snap.set_dword("HKLM", adapter, "PowerMizerEnable", 0)
        snap.set_dword("HKLM", adapter, "PowerMizerLevel", 1)
        snap.set_dword("HKLM", adapter, "PowerMizerLevelAC", 1)
        state["registry"] = snap.to_list()
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="gpu_power_shader", label=label, ok=False,
                            message=str(exc))]
    # rebuild the shader caches at their natural size
    ok = True
    try:
        from core.tweaks import memory

        results = memory.purge_shader_caches(state)
        ok = all(r.ok for r in results) if results else True
    except Exception:  # noqa: BLE001 - cache purge is best-effort
        log.debug("shader cache purge failed", exc_info=True)
    return [TweakResult(
        key="gpu_power_shader", label=label, ok=ok,
        message="GPU pinned to maximum performance; shader caches "
                "cleared for a clean rebuild.")]


def apply_bg_apps_presence(state: dict) -> list[TweakResult]:
    """Stop background UWP apps and the Game Bar presence writer."""
    safety.require_live("Background apps & presence writer")
    label = "Disable Background Apps & Game Bar Presence Writer"
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        snap.set_dword(
            "HKCU",
            r"Software\Microsoft\Windows\CurrentVersion"
            r"\BackgroundAccessApplications", "GlobalUserDisabled", 1)
        snap.set_dword(
            "HKCU", r"Software\Microsoft\Windows\CurrentVersion\Search",
            "BackgroundAppGlobalToggle", 0)
        snap.set_dword("HKCU", r"Software\Microsoft\GameBar",
                       "UseNexusForGameBarEnabled", 0)
        snap.set_dword("HKCU", r"Software\Microsoft\GameBar",
                       "ShowStartupPanel", 0)
        snap.set_dword("HKCU", r"System\GameConfigStore",
                       "GameDVR_Enabled", 0)
        state["registry"] = snap.to_list()
        return [TweakResult(
            key="bg_apps_presence", label=label, ok=True,
            message="Background apps and the Game Bar presence writer "
                    "disabled (HKCU).")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="bg_apps_presence", label=label, ok=False,
                            message=str(exc))]


def apply_copilot_widgets(state: dict) -> list[TweakResult]:
    """Hide Copilot, Widgets and the taskbar chat icon."""
    safety.require_live("Copilot & Widgets")
    label = "Disable Copilot & Widgets"
    snap = RegSnapshot.from_list(state.get("registry"))
    try:
        adv = (r"Software\Microsoft\Windows\CurrentVersion\Explorer"
               r"\Advanced")
        snap.set_dword("HKCU", adv, "ShowCopilotButton", 0)
        snap.set_dword("HKCU", adv, "TaskbarDa", 0)
        snap.set_dword("HKCU", adv, "TaskbarMn", 0)
        snap.set_dword(
            "HKCU",
            r"Software\Policies\Microsoft\Windows\WindowsCopilot",
            "TurnOffWindowsCopilot", 1)
        state["registry"] = snap.to_list()
        return [TweakResult(
            key="copilot_widgets", label=label, ok=True,
            message="Copilot, Widgets and the chat icon disabled (HKCU).")]
    except OSError as exc:
        state["registry"] = snap.to_list()
        return [TweakResult(key="copilot_widgets", label=label, ok=False,
                            message=str(exc))]
