"""Update pause while gaming (part of the Game QoS toggle card).

Sets the documented ``NoAutoUpdate=1`` policy under
``HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\WindowsUpdate\\AU`` so
Windows never auto-downloads patches mid-match. The value is recorded
first; Restore Defaults removes it (or puts the original back), and
Windows Update resumes normal behaviour immediately afterwards.

Administrator rights are required (HKLM) -- skipped with an honest message
otherwise. Gated by :func:`core.safety.require_live`.
"""

from __future__ import annotations

import logging

from core import safety
from core.tweaks import TweakResult
from core.tweaks.regcommon import RegSnapshot
from utils.win_utils import is_admin

log = logging.getLogger(__name__)

LABEL = "Update pause while gaming"

AU_PATH = r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU"
AU_VALUE = "NoAutoUpdate"


def apply(state: dict) -> list[TweakResult]:
    """Pause automatic updates (raises SafetyBlock in preview)."""
    safety.require_live(LABEL)
    if not is_admin():
        return [TweakResult(
            key="update_pause", label=LABEL, ok=False, needs_admin=True,
            message="Requires administrator — restart CloudPulse as admin.")]
    snapshot = RegSnapshot.from_list(state.get("registry"))
    try:
        snapshot.set_dword("HKLM", AU_PATH, AU_VALUE, 1)
    except OSError as exc:
        return [TweakResult(key="update_pause", label=LABEL, ok=False,
                            message=str(exc))]
    state["registry"] = snapshot.to_list()
    state["update_pause"] = True
    log.info("update pause enabled")
    return [TweakResult(
        key="update_pause", label=LABEL, ok=True,
        message="Windows auto-updates paused until Restore Defaults.")]


def revert(state: dict) -> list[TweakResult]:
    """Restored by the generic registry snapshot restore in profiles."""
    state.pop("update_pause", None)
    return []
