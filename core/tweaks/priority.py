"""High CPU priority for detected games (Profile B: Max FPS).

Only *running* processes matching the configured executable list are
touched, the original priority class of each PID is recorded, and
"Restore Defaults" puts it back (verifying the PID still runs the same
executable to avoid touching a recycled PID).
"""

from __future__ import annotations

import logging

import psutil

from core import safety
from core.tweaks import TweakResult

log = logging.getLogger(__name__)

LABEL = "High CPU priority for games"

# Never touch these, even if the user names them in a custom list.
CRITICAL_NAMES = {
    "system", "registry", "smss.exe", "csrss.exe", "wininit.exe",
    "services.exe", "lsass.exe", "svchost.exe", "fontdrvhost.exe",
    "dwm.exe", "sihost.exe", "memory compression", "secure system",
}


def _game_names(games: list[str]) -> set[str]:
    names = {g.strip().lower() for g in games if g and g.strip()}
    return names - CRITICAL_NAMES


def apply(games: list[str], state: dict) -> list[TweakResult]:
    """Raise priority of running game processes (records originals)."""
    safety.require_live(LABEL)

    wanted = _game_names(games)
    if not wanted:
        return [
            TweakResult(key="game_priority", label=LABEL, skipped=True,
                        ok=True, message="No game executables configured."),
        ]

    records: list[dict] = state.setdefault("priorities", [])
    known_pids = {r["pid"] for r in records}
    raised: list[str] = []

    for proc in psutil.process_iter(["pid", "name"]):
        name = (proc.info.get("name") or "").lower()
        if name not in wanted or proc.pid in known_pids:
            continue
        try:
            original = int(proc.nice())
            proc.nice(psutil.HIGH_PRIORITY_CLASS)
            records.append({"pid": proc.pid,
                            "name": proc.info.get("name") or name,
                            "nice": original})
            raised.append(proc.info.get("name") or name)
        except (psutil.NoSuchProcess, psutil.AccessDenied, OSError) as exc:
            log.debug("Skip priority for pid %s: %s", proc.pid, exc)

    if raised:
        return [
            TweakResult(
                key="game_priority", label=LABEL, ok=True,
                message="Raised priority: " + ", ".join(sorted(set(raised))),
            )
        ]
    return [
        TweakResult(
            key="game_priority", label=LABEL, skipped=True, ok=True,
            message="None of the configured games are running right now.",
        )
    ]


def revert(state: dict) -> list[TweakResult]:
    """Restore recorded priority classes for still-running matches."""
    safety.require_live(LABEL)
    records: list[dict] = state.get("priorities") or []
    if not records:
        return []

    restored, gone = 0, 0
    for rec in records:
        try:
            proc = psutil.Process(rec["pid"])
            # Guard against PID reuse: only touch it if it is still the game.
            if (proc.name() or "").lower() != str(rec["name"]).lower():
                gone += 1
                continue
            proc.nice(rec["nice"])
            restored += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied, OSError):
            gone += 1

    msg = f"Restored normal priority for {restored} process(es)."
    if gone:
        msg += f" {gone} had already exited."
    return [TweakResult(key="game_priority", label=LABEL, ok=True, message=msg)]
