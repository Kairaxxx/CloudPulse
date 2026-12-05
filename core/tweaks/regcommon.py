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
    def set_dword(self, hive: str, path: str, name: str, value: int) -> None:
        """Record the original then write a REG_DWORD."""
        self.record(hive, path, name)
        with winreg.CreateKeyEx(HIVES[hive], path, 0, _ACCESS) as key:
            winreg.SetValueEx(key, name, 0, winreg.REG_DWORD, int(value))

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
