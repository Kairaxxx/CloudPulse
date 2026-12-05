"""Startup Manager (Toolbox tab).

Reads the per-user autostart sources -- ``HKCU\\...\\Run`` and the user
Startup folder -- and can enable/disable individual entries. Disabling
*renames* the Startup-folder shortcut (``.disabled`` suffix) or moves the
Run value into ``CloudPulseDisabled`` instead of deleting it, so the
original entry is always recoverable.

Every mutation is gated by :func:`core.safety.require_live`.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import winreg

from core import safety
from core.tweaks import TweakResult
from utils.win_utils import run_hidden

log = logging.getLogger(__name__)

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
DISABLED_SUBKEY = "CloudPulseDisabled"

# User Startup folder (inside the profile -- never a user-typed path).
STARTUP_DIR = Path.home() / (
    "AppData/Roaming/Microsoft/Windows/Start Menu/Programs/Startup"
)

LABEL = "Startup Manager"


@dataclass
class StartupItem:
    id: str  # "run:<name>" | "folder:<filename>"
    name: str
    source: str  # "Registry Run" | "Startup folder"
    command: str
    enabled: bool


def _run_items(enabled_only: bool = True) -> list[StartupItem]:
    items: list[StartupItem] = []
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_READ) as key:
            i = 0
            while True:
                try:
                    name, value, _ = winreg.EnumValue(key, i)
                except OSError:
                    break
                items.append(StartupItem(
                    id=f"run:{name}", name=name, source="Registry Run",
                    command=str(value), enabled=True))
                i += 1
        # Disabled values parked in our subkey.
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                RUN_KEY + "\\" + DISABLED_SUBKEY,
                                0, winreg.KEY_READ) as dkey:
                i = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(dkey, i)
                    except OSError:
                        break
                    items.append(StartupItem(
                        id=f"run:{name}", name=name, source="Registry Run",
                        command=str(value), enabled=False))
                    i += 1
        except OSError:
            pass
    except OSError as exc:
        log.debug("Run key read failed: %s", exc)
    if enabled_only:
        return [it for it in items if it.enabled]
    return items


def _folder_items(enabled_only: bool = True) -> list[StartupItem]:
    items: list[StartupItem] = []
    if not STARTUP_DIR.is_dir():
        return items
    for p in sorted(STARTUP_DIR.iterdir()):
        if p.suffix.lower() == ".disabled":
            items.append(StartupItem(
                id=f"folder:{p.name}", name=p.name[:-9],
                source="Startup folder", command=str(p), enabled=False))
        elif p.is_file() or p.is_symlink():
            items.append(StartupItem(
                id=f"folder:{p.name}", name=p.name, source="Startup folder",
                command=str(p), enabled=True))
    if enabled_only:
        return [it for it in items if it.enabled]
    return items


def list_items() -> list[StartupItem]:
    """All autostart entries (enabled + disabled) for the manager table."""
    return _run_items(enabled_only=False) + _folder_items(enabled_only=False)


def _split(item_id: str) -> tuple[str, str] | None:
    kind, _, rest = item_id.partition(":")
    if kind in ("run", "folder") and rest:
        return kind, rest
    return None


def set_enabled(item_id: str, enabled: bool, state: dict) -> TweakResult:
    """Enable/disable one autostart entry (live mode only, reversible)."""
    safety.require_live(LABEL)
    parts = _split(item_id)
    if not parts:
        return TweakResult(key=item_id, label=LABEL, ok=False,
                           message="Malformed startup entry id.")
    kind, name = parts

    if kind == "run":
        try:
            if enabled:
                # Move the value back from the parked subkey to Run.
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                    RUN_KEY + "\\" + DISABLED_SUBKEY,
                                    0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as dkey:
                    try:
                        value, vtype = winreg.QueryValueEx(dkey, name)
                    except FileNotFoundError:
                        return TweakResult(key=item_id, label=LABEL, ok=False,
                                           message="Parked value not found.")
                    winreg.DeleteValue(dkey, name)
                with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_KEY,
                                        0, winreg.KEY_SET_VALUE) as rkey:
                    winreg.SetValueEx(rkey, name, 0, vtype, value)
            else:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY,
                                    0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as rkey:
                    try:
                        value, vtype = winreg.QueryValueEx(rkey, name)
                    except FileNotFoundError:
                        return TweakResult(key=item_id, label=LABEL, ok=False,
                                           message="Run value not found.")
                    winreg.DeleteValue(rkey, name)
                with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER,
                                        RUN_KEY + "\\" + DISABLED_SUBKEY,
                                        0, winreg.KEY_SET_VALUE) as dkey:
                    winreg.SetValueEx(dkey, name, 0, vtype, value)
            action = "enabled" if enabled else "disabled"
            log.info("startup run entry %s %s", name, action)
            return TweakResult(key=item_id, label=LABEL, ok=True,
                               message=f"‘{name}’ {action}.")
        except OSError as exc:
            return TweakResult(key=item_id, label=LABEL, ok=False, message=str(exc))

    # folder: rename <-> .disabled (the original file is never deleted).
    path = STARTUP_DIR / name
    if enabled:
        target = STARTUP_DIR / name[:-9] if name.endswith(".disabled") else path
        source = path if path.exists() else target
        try:
            source.rename(target)
        except OSError as exc:
            return TweakResult(key=item_id, label=LABEL, ok=False, message=str(exc))
    else:
        target = path.with_name(path.name + ".disabled")
        if target.exists():
            return TweakResult(key=item_id, label=LABEL, ok=True,
                               message=f"‘{name}’ already disabled.")
        try:
            path.rename(target)
        except OSError as exc:
            return TweakResult(key=item_id, label=LABEL, ok=False, message=str(exc))
    action = "enabled" if enabled else "disabled"
    log.info("startup folder entry %s %s", name, action)
    return TweakResult(key=item_id, label=LABEL, ok=True,
                       message=f"‘{name}’ {action}.")


def open_startup_folder() -> None:
    """Reveal the user Startup folder in Explorer (read-only action)."""
    try:
        run_hidden(["explorer", str(STARTUP_DIR)], timeout=10)
    except Exception as exc:  # noqa: BLE001
        log.debug("open startup folder failed: %s", exc)


# --------------------------------------------------------------------------- #
# "Start with Windows" (HKCU Run) -- gated mutation
# --------------------------------------------------------------------------- #
AUTOSTART_NAME = "CloudPulse"


def autostart_command() -> str:
    """Command line Windows will run at logon (frozen exe or script)."""
    import sys

    if getattr(sys, "frozen", False):  # PyInstaller onefile
        return f'"{sys.executable}"'
    main_py = Path(__file__).resolve().parent.parent / "main.py"
    return f'"{sys.executable}" "{main_py}"'


def autostart_enabled() -> bool:
    """True when the CloudPulse Run entry exists and is active."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY,
                            0, winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, AUTOSTART_NAME)
            return True
    except OSError:
        return False


def set_autostart(enabled: bool) -> TweakResult:
    """Add/remove the HKCU Run entry (raises SafetyBlock in preview)."""
    safety.require_live("Start with Windows")
    try:
        if enabled:
            with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_KEY,
                                    0, winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, AUTOSTART_NAME, 0, winreg.REG_SZ,
                                  autostart_command())
            # if it was parked by the Startup Manager, it is active again
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                    RUN_KEY + "\\" + DISABLED_SUBKEY,
                                    0, winreg.KEY_SET_VALUE) as dkey:
                    winreg.DeleteValue(dkey, AUTOSTART_NAME)
            except OSError:
                pass
            message = "CloudPulse will start with Windows."
        else:
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY,
                                    0, winreg.KEY_SET_VALUE) as key:
                    winreg.DeleteValue(key, AUTOSTART_NAME)
                message = "CloudPulse will no longer start with Windows."
            except FileNotFoundError:
                message = "CloudPulse was not set to start with Windows."
        log.info("autostart %s", "enabled" if enabled else "disabled")
        return TweakResult(key="autostart", label="Start with Windows",
                           ok=True, message=message)
    except OSError as exc:
        return TweakResult(key="autostart", label="Start with Windows",
                           ok=False, message=str(exc))
