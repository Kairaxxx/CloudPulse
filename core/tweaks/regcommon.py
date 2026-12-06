"""Registry snapshot helpers: record -> change -> revert.

``RegSnapshot`` remembers the exact original value (or the fact that the
value did not exist) before any write, so "Restore Defaults" can undo
changes precisely -- including putting back values the user had set
themselves before CloudPulse ran.
"""

from __future__ import annotations

import logging
from typing import Any

import winreg

from core.tweaks import TweakResult

log = logging.getLogger(__name__)

# Hive names as stored in state.json (portable across sessions).
HIVES = {
    "HKLM": winreg.HKEY_LOCAL_MACHINE,
    "HKCU": winreg.HKEY_CURRENT_USER,
}

# Always open the64-bit view so tweaks land where Windows looks.
_ACCESS = winreg.KEY_SET_VALUE | winreg.KEY_WOW64_64KEY
_READ_ACCESS = winreg.KEY_READ | winreg.KEY_WOW64_64KEY


class RegSnapshot:
    """Ordered, de-duplicated list of registry value originals."""

    def __init__(self, entries: list[dict] | None = None) -> None:
        self.entries: list[dict] = list(entries or [])
        # values Windows refused to write even as administrator
        # (TrustedInstaller / tamper protection) - reported as skipped
        self.protected: list[str] = []

    # ------------------------------------------------------------------ #
    def record(self, hive: str, path: str, name: str) -> None:
        """Remember the current value of ``name`` (no-op if already kept)."""
        if any(
            e["hive"] == hive and e["path"] == path and e["name"] == name
            for e in self.entries
        ):
            return
        existed, reg_type, value = _read_value(hive, path, name)
        self.entries.append(
            {"hive": hive, "path": path, "name": name,
             "existed": existed, "type": reg_type, "value": value}
        )

    # ------------------------------------------------------------------ #
    def set_dword(self, hive: str, path: str, name: str, value: int) -> bool:
        """Record the original then write a REG_DWORD (False if protected)."""
        return self.set_value(hive, path, name, int(value), winreg.REG_DWORD)

    def set_string(self, hive: str, path: str, name: str, value: str) -> bool:
        """Record the original then write a REG_SZ (False if protected)."""
        return self.set_value(hive, path, name, str(value), winreg.REG_SZ)

    def set_value(self, hive: str, path: str, name: str, value: Any,
                  reg_type: int) -> bool:
        """Write one value; fall back to PowerShell, never fail the tweak.

        Returns True when the value was written (directly or through
        PowerShell) and False when Windows protects it - the entry is
        then remembered in :attr:`protected` instead of raising.
        """
        self.record(hive, path, name)
        try:
            with winreg.CreateKeyEx(HIVES[hive], path, 0, _ACCESS) as key:
                winreg.SetValueEx(key, name, 0, int(reg_type), value)
            return True
        except PermissionError:
            if _set_via_powershell(hive, path, name, value, reg_type):
                log.info("registry value written via PowerShell: %s\\%s",
                         path, name)
                return True
            self.protected.append(f"{path}\\{name}")
            log.info("protected registry value skipped: %s\\%s", path, name)
            return False

    def restore_all(self) -> list[TweakResult]:
        """Revert every recorded entry (reverse order)."""
        results: list[TweakResult] = []
        errors: list[str] = []
        for entry in reversed(self.entries):
            hive, path, name = entry["hive"], entry["path"], entry["name"]
            label = f"{path}\\{name}"
            try:
                with winreg.CreateKeyEx(HIVES[hive], path, 0, _ACCESS) as key:
                    if entry["existed"]:
                        winreg.SetValueEx(
                            key, name, 0, int(entry["type"]), entry["value"]
                        )
                    else:
                        try:
                            winreg.DeleteValue(key, name)
                        except FileNotFoundError:
                            pass
            except OSError as exc:
                errors.append(f"{label}: {exc}")
                log.warning("Registry revert failed for %s: %s", label, exc)
        if errors:
            results.append(
                TweakResult(
                    key="registry",
                    label="Registry tweaks",
                    ok=False,
                    message="; ".join(errors[:3]),
                )
            )
        elif self.entries:
            results.append(
                TweakResult(
                    key="registry",
                    label="Registry tweaks",
                    ok=True,
                    message=f"Restored {len(self.entries)} original value(s).",
                )
            )
        return results

    # ------------------------------------------------------------------ #
    def to_list(self) -> list[dict]:
        return list(self.entries)

    @classmethod
    def from_list(cls, entries: list[dict] | None) -> "RegSnapshot":
        return cls(entries)


def _read_value(hive: str, path: str, name: str) -> tuple[bool, int | None, Any]:
    """Return ``(existed, reg_type, value)`` for a registry value."""
    try:
        with winreg.OpenKey(HIVES[hive], path, 0, _READ_ACCESS) as key:
            value, reg_type = winreg.QueryValueEx(key, name)
            return True, reg_type, value
    except FileNotFoundError:
        return False, None, None
    except OSError as exc:
        log.debug("Cannot read %s\\%s: %s", path, name, exc)
        return False, None, None


def _ps_quote(text: str) -> str:
    """Single-quoted PowerShell literal."""
    return "'" + str(text).replace("'", "''") + "'"


def _set_via_powershell(hive: str, path: str, name: str, value: Any,
                        reg_type: int) -> bool:
    """Retry a protected registry write through PowerShell.

    Works when the process runs elevated and the key only needs the
    normal administrator token; TrustedInstaller-protected keys still
    fail and are then reported as protected.
    """
    try:
        from utils.win_utils import run_powershell
    except Exception:  # noqa: BLE001
        return False
    root = "HKLM:" if hive == "HKLM" else "HKCU:"
    full = f"{root}\\{path}"
    if int(reg_type) == winreg.REG_DWORD:
        prop_type, prop_value = "DWord", str(int(value))
    else:
        prop_type, prop_value = "String", _ps_quote(str(value))
    script = (f"New-Item -Path {_ps_quote(full)} -Force | Out-Null; "
              f"New-ItemProperty -Path {_ps_quote(full)} "
              f"-Name {_ps_quote(name)} -Value {prop_value} "
              f"-PropertyType {prop_type} -Force | Out-Null")
    try:
        ok, _out = run_powershell(script, timeout=20)
    except Exception:  # noqa: BLE001
        return False
    return bool(ok)
