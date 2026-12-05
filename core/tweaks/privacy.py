"""Game Bar / telemetry privacy tweaks (Boost tab toggle card).

Small, well-documented registry values -- all recorded first so Restore
Defaults puts back exactly what was there (including values the user had
set themselves before CloudPulse ran).

Targets:

* **Game Bar / Game DVR** -- ``AppCaptureEnabled`` and ``GameDVR_Enabled``
  off (HKCU, no admin needed): stops the overlay recorder's background
  capture and its small FPS cost.
* **Startup banner** -- Game Bar's welcome overlay off.
* **Feedback frequency** -- ``NumberOfSIUFInPeriod=0`` (no popups).
* **Telemetry level** -- ``AllowTelemetry=0`` (HKLM policy, needs admin;
  skipped with an honest message otherwise). Windows 11 falls back to
  Security level, which is the minimum available.

Every entry point calls :func:`core.safety.require_live`.
"""

from __future__ import annotations

import logging

from core import safety
from core.tweaks import TweakResult
from core.tweaks.regcommon import RegSnapshot
from utils.win_utils import is_admin

log = logging.getLogger(__name__)

LABEL = "Game Bar / telemetry off"

# (hive, key path, value name, data, requires_admin)
_TARGETS = [
    ("HKCU", r"Software\Microsoft\Windows\CurrentVersion\GameDVR",
     "AppCaptureEnabled", 0, False),
    ("HKCU", r"System\GameConfigStore", "GameDVR_Enabled", 0, False),
    ("HKCU", r"Software\Microsoft\GameBar", "ShowStartupBanner", 0, False),
    ("HKCU", r"Software\Microsoft\Siuf\Rules", "NumberOfSIUFInPeriod", 0, False),
    ("HKLM", r"SOFTWARE\Policies\Microsoft\Windows\DataCollection",
     "AllowTelemetry", 0, True),
]


def apply(state: dict) -> list[TweakResult]:
    """Disable Game Bar capture + telemetry (raises SafetyBlock in preview)."""
    safety.require_live(LABEL)
    admin = is_admin()
    snapshot = RegSnapshot.from_list(state.get("registry"))
    results: list[TweakResult] = []
    written = 0
    skipped_admin = 0

    for hive, path, name, data, needs_admin in _TARGETS:
        if needs_admin and not admin:
            skipped_admin += 1
            results.append(TweakResult(
                key=f"privacy:{name}", label=LABEL, ok=True, skipped=True,
                needs_admin=True,
                message=f"{name}: run CloudPulse as admin to set telemetry level."))
            continue
        try:
            snapshot.set_dword(hive, path, name, data)
            written += 1
        except OSError as exc:
            results.append(TweakResult(
                key=f"privacy:{name}", label=LABEL, ok=False, message=str(exc)))

    state["registry"] = snapshot.to_list()
    state["privacy"] = True
    results.append(TweakResult(
        key="privacy", label=LABEL, ok=True,
        message=f"{written} value(s) set"
                + (f", {skipped_admin} skipped (admin)." if skipped_admin else ".")))
    log.info("privacy tweaks: %d written, %d skipped", written, skipped_admin)
    return results


def revert(state: dict) -> list[TweakResult]:
    """Restored by the generic registry snapshot restore in profiles."""
    state.pop("privacy", None)
    return []
