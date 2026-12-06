"""Process memory helpers (v2.0): garbage collect + trim the working set.

Both operations are local to the CloudPulse process - they free Python
objects and hand unused pages back to Windows. Nothing else on the
machine is touched.
"""

from __future__ import annotations

import gc
import logging
import sys

log = logging.getLogger(__name__)


def _rss_bytes() -> int:
    try:
        import psutil

        return int(psutil.Process().memory_info().rss)
    except Exception:  # noqa: BLE001 - measurement is best-effort
        return 0


def trim_process_memory() -> int:
    """Run ``gc.collect()`` and trim our working set.

    Returns the number of megabytes released (0 when it could not be
    measured). Safe to call from the GUI thread - both steps are fast.
    """
    before = _rss_bytes()
    try:
        gc.collect()
    except Exception:  # noqa: BLE001
        log.debug("gc.collect failed", exc_info=True)
    if sys.platform == "win32":
        try:
            import ctypes

            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetCurrentProcess()
            # -1, -1 asks Windows to trim the working set to the minimum
            kernel32.SetProcessWorkingSetSize(handle, -1, -1)
        except Exception:  # noqa: BLE001
            log.debug("SetProcessWorkingSetSize failed", exc_info=True)
    after = _rss_bytes()
    freed = max(0, before - after) // (1024 * 1024) if before else 0
    if freed:
        log.debug("trimmed %d MB of working set", freed)
    return freed
