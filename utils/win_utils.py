"""Small Windows helpers shared by the tweak modules.

Everything here is *invoked only from live mode* (see :mod:`core.safety`)
and only on an explicit user action ("Apply Selected" / "Restore Defaults").
"""

from __future__ import annotations

import base64
import ctypes
import logging
import subprocess
import sys
from typing import Any

log = logging.getLogger(__name__)

CREATE_NO_WINDOW = 0x08000000  # do not flash a console window


def is_admin() -> bool:
    """True when the current process has administrator privileges."""
    if sys.platform != "win32":
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:  # noqa: BLE001
        return False


def run_hidden(cmd: list[str], timeout: float = 15.0) -> subprocess.CompletedProcess:
    """Run a command without a console window, returning raw bytes output."""
    kwargs: dict[str, Any] = {"capture_output": True, "timeout": timeout}
    if sys.platform == "win32":
        kwargs["creationflags"] = CREATE_NO_WINDOW
    return subprocess.run(cmd, **kwargs)  # noqa: S603 - fixed command shapes


def run_powershell(script: str, timeout: float = 40.0) -> tuple[bool, str]:
    """Run a PowerShell snippet via ``-EncodedCommand`` (quote-safe).

    Returns ``(ok, stdout_text)``.
    """
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    cmd = [
        "powershell.exe",
        "-NoProfile",
        "-NonInteractive",
        "-ExecutionPolicy",
        "Bypass",
        "-EncodedCommand",
        encoded,
    ]
    try:
        cp = run_hidden(cmd, timeout=timeout)
    except subprocess.TimeoutExpired:
        log.warning("PowerShell timed out after %.0fs", timeout)
        return False, ""
    out = cp.stdout.decode("utf-8", errors="replace")
    err = cp.stderr.decode("utf-8", errors="replace")
    if cp.returncode != 0:
        log.warning("PowerShell exit %s: %s", cp.returncode, err.strip()[:400])
    return cp.returncode == 0, out


def ps_single_quote(value: str) -> str:
    """Escape a string for a PowerShell single-quoted literal."""
    return "'" + value.replace("'", "''") + "'"
