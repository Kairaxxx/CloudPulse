"""Safe process termination ("End Task" on the Monitor tab).

Every path goes through :func:`core.safety.require_live`, so End Task
is hard-blocked in ``--preview`` mode. On top of that, a small
deny-list protects Windows-critical processes and CloudPulse itself —
even in live mode.
"""

from __future__ import annotations

import logging
import os

import psutil

from core import safety

log = logging.getLogger(__name__)

# Never allow these to be terminated from CloudPulse (live or preview).
_CRITICAL_NAMES = {
    "system", "registry", "smss.exe", "csrss.exe", "wininit.exe",
    "winlogon.exe", "services.exe", "lsass.exe", "lsaiso.exe",
    "fontdrvhost.exe", "dwm.exe", "memory compression", "system settings",
    "svchost.exe", "explorer.exe", "cloudpulse.exe", "python.exe",
    "pythonw.exe",
}


class EndTaskError(RuntimeError):
    """Raised when a process refuses to be ended (safe-guard hit)."""


def is_protected(pid: int, name: str | None = None) -> bool:
    """True when *pid* must never be terminated by the app."""
    if pid <= 4 or pid == os.getpid():
        return True
    if name is None:
        try:
            name = psutil.Process(pid).name()
        except Exception:  # noqa: BLE001
            return True
    return str(name).lower() in _CRITICAL_NAMES


def end_task(pid: int) -> str:
    """Terminate process *pid*. Raises :class:`EndTaskError` if protected.

    Runs in live mode only — :func:`safety.require_live` raises
    :class:`safety.SafetyBlock` under ``--preview``.
    """
    safety.require_live("End Task")

    try:
        process = psutil.Process(pid)
        name = process.name()
    except psutil.NoSuchProcess as exc:
        raise EndTaskError(f"Process {pid} no longer exists.") from exc
    except psutil.AccessDenied as exc:
        raise EndTaskError(
            f"Access denied to process {pid} "
            "(try running CloudPulse as administrator).") from exc

    if is_protected(pid, name):
        raise EndTaskError(f"{name} is a protected system process.")

    try:
        process.terminate()
    except psutil.NoSuchProcess:
        return f"{name} already exited."
    except psutil.AccessDenied as exc:
        raise EndTaskError(
            f"Access denied terminating {name} (administrator required).") from exc

    try:
        process.wait(timeout=2.0)
    except psutil.TimeoutExpired:
        # polite terminate was ignored -> confirm with a kill
        try:
            process.kill()
        except Exception:  # noqa: BLE001
            pass
    log.info("End Task: terminated %s (pid %s)", name, pid)
    return f"Ended {name} (pid {pid})."


def set_priority(pid: int, cfg=None) -> str:
    """Raise one process to High CPU priority (Monitor tab button).

    Gated by :func:`core.safety.require_live` (blocked in ``--preview``)
    and protected by the same deny-list as End Task. The original
    priority class is recorded in ``state.json`` so Restore Defaults can
    put it back.
    """
    safety.require_live("Set High Priority")
    from core import config as cfg_module

    cfg = cfg or cfg_module.store

    try:
        process = psutil.Process(pid)
        name = process.name()
    except psutil.NoSuchProcess as exc:
        raise EndTaskError(f"Process {pid} no longer exists.") from exc
    except psutil.AccessDenied as exc:
        raise EndTaskError(
            f"Access denied to process {pid} "
            "(try running CloudPulse as administrator).") from exc

    if is_protected(pid, name):
        raise EndTaskError(f"{name} is a protected system process.")

    try:
        original = int(process.nice())
        if original == psutil.HIGH_PRIORITY_CLASS:
            return f"{name} already runs at High priority."
        process.nice(psutil.HIGH_PRIORITY_CLASS)
    except (psutil.AccessDenied, OSError) as exc:
        raise EndTaskError(
            f"Access denied changing priority for {name} "
            "(administrator required).") from exc

    state = cfg.load_state()
    records = state.setdefault("priorities", [])
    if pid not in {int(r.get("pid", -1)) for r in records}:
        records.append({"pid": pid, "name": name, "nice": original})
    cfg.save_state(state)
    log.info("priority raised for %s (pid %s)", name, pid)
    return f"{name} → High priority (was {original})."
