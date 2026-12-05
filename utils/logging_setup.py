"""Logging setup for CloudPulse.

Logs are written to ``<app>/logs/cloudpulse.log`` (git-ignored) so a
friend cloning the repo starts with a clean tree.
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"
_configured = False


def setup_logging(app_dir: Path, level: int = logging.INFO) -> Path:
    """Configure root logger with a rotating file handler (idempotent)."""
    global _configured
    log_dir = app_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "cloudpulse.log"

    if _configured:
        return log_file

    root = logging.getLogger()
    root.setLevel(level)

    fh = RotatingFileHandler(log_file, maxBytes=512_000, backupCount=2,
                             encoding="utf-8", delay=False)
    fh.setFormatter(logging.Formatter(_FORMAT))
    fh.setLevel(level)
    root.addHandler(fh)

    # Keep console output quiet-ish (there is none in --windowed builds).
    sh = logging.StreamHandler()
    sh.setFormatter(logging.Formatter(_FORMAT))
    sh.setLevel(logging.WARNING)
    root.addHandler(sh)

    logging.getLogger(__name__).info(
        "CloudPulse logging initialised -> %s", log_file
    )
    _configured = True
    return log_file
