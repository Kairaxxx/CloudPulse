"""Power plan helpers (Boost tab toggle card).

``active_guid`` / ``plan_name`` are 100% read-only queries (``powercfg``).
Switching plans is gated by :func:`core.safety.require_live` and records
the previously active scheme so Restore Defaults can put it back.
"""

from __future__ import annotations

import logging
import re

from core import safety
from core.tweaks import TweakResult
from utils.win_utils import run_hidden

log = logging.getLogger(__name__)

LABEL = "Ultimate / High-Performance power plan"

HIGH_PERFORMANCE_GUID = "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"
ULTIMATE_GUID = "e9a42b02-d5df-448d-aa00-03f14749eb61"
BALANCED_GUID = "381b4222-f694-41f0-9685-ff5bb260df2e"

_GUID_RE = re.compile(
    rb"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    rb"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)
_NAME_RE = re.compile(r"\(([^)]+)\)")


def _decode_console(raw: bytes) -> str:
    """Decode console output from powercfg.

    The Windows console emits the OEM code page (cp866 on Russian
    systems), so UTF-8 first for modern shells and cp866 as the correct
    fallback - this is what fixes mojibake like ``Активный план: Ђ``.
    """
    raw = raw or b""
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        pass
    try:
        return raw.decode("cp866")
    except UnicodeDecodeError:
        return raw.decode("cp1251", "replace")


def _run(args: list[str]) -> str:
    cp = run_hidden(args, timeout=10)
    return _decode_console(cp.stdout or b"")


def active_guid() -> str | None:
    """GUID of the currently active scheme (locale-proof byte parse)."""
    try:
        raw = run_hidden(["powercfg", "/getactivescheme"], timeout=10).stdout or b""
    except Exception as exc:  # noqa: BLE001
        log.debug("powercfg /getactivescheme failed: %s", exc)
        return None
    match = _GUID_RE.search(raw)
    return match.group(0).lower().decode() if match else None


def plan_name(guid: str | None = None) -> str:
    """Human name of the active plan ('Ultimate Performance', 'Balanced'...)."""
    guid = guid or active_guid()
    if guid == ULTIMATE_GUID:
        return "Ultimate Performance"
    if guid == HIGH_PERFORMANCE_GUID:
        return "High Performance"
    if guid == BALANCED_GUID:
        return "Balanced"
    if not guid:
        return "Unknown"
    try:
        out = _run(["powercfg", "/list"])
    except Exception:  # noqa: BLE001
        return guid[:8]
    for line in out.splitlines():
        if guid in line.lower():
            m = _NAME_RE.search(line)
            if m:
                return m.group(1).strip()
    return guid[:8]


def available_guids() -> list[tuple[str, str]]:
    """(guid, name) of every scheme on the machine (read-only)."""
    try:
        out = _run(["powercfg", "/list"])
    except Exception:  # noqa: BLE001
        return []
    found: list[tuple[str, str]] = []
    for line in out.splitlines():
        m = _GUID_RE.search(line.encode("utf-8", "ignore"))
        if not m:
            continue
        guid = m.group(0).lower().decode()
        nm = _NAME_RE.search(line)
        found.append((guid, nm.group(1).strip() if nm else guid[:8]))
    return found


def desired_guid(pref: str) -> str:
    """Resolve config preference ('ultimate'/'high'/'balanced') to a GUID."""
    if pref == "ultimate":
        return ULTIMATE_GUID
    if pref == "balanced":
        return BALANCED_GUID
    return HIGH_PERFORMANCE_GUID


def set_plan(guid: str, state: dict) -> list[TweakResult]:
    """Switch the active scheme (live mode only; originals recorded)."""
    safety.require_live(LABEL)
    current = active_guid()
    if current == guid:
        return [TweakResult(
            key="power_plan", label=LABEL, ok=True, skipped=True,
            message=f"Already on {plan_name(guid)}.")]
    if current and state.get("power_scheme") is None:
        state["power_scheme"] = current
    try:
        run_hidden(["powercfg", "/setactive", guid], timeout=15)
    except Exception as exc:  # noqa: BLE001
        return [TweakResult(key="power_plan", label=LABEL, ok=False,
                            message=str(exc))]
    ok = active_guid() == guid
    return [TweakResult(
        key="power_plan", label=LABEL, ok=ok,
        message=f"Switched to {plan_name(guid)}." if ok
        else "powercfg did not switch the plan (admin may be required).")]


def revert(state: dict) -> list[TweakResult]:
    """Put back the scheme recorded before the first switch."""
    previous = state.pop("power_scheme", None)
    if not previous:
        return [TweakResult(key="power_plan", label=LABEL, ok=True,
                            skipped=True, message="No previous plan recorded.")]
    try:
        run_hidden(["powercfg", "/setactive", previous], timeout=15)
        return [TweakResult(
            key="power_plan", label=LABEL, ok=True,
            message=f"Restored {plan_name(previous)}.")]
    except Exception as exc:  # noqa: BLE001
        return [TweakResult(key="power_plan", label=LABEL, ok=False,
                            message=str(exc))]
