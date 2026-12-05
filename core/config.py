"""Configuration for CloudPulse.

Two configuration layers:

* ``config.json``       -- committed defaults, safe to share on GitHub.
* ``config.local.json`` -- personal overrides (git-ignored): custom game
  EXEs, custom radar servers, accent colour, ping target, ...

A third file, ``state.json`` (also git-ignored), records exactly what
``Apply Selected`` changed so ``Restore Defaults`` can put everything back.
"""

from __future__ import annotations

import copy
import json
import logging
import sys
import threading
from pathlib import Path
from typing import Any

log = logging.getLogger(__name__)
_LOCK = threading.Lock()


def app_dir() -> Path:
    """Project root (or the folder containing the .exe when frozen)."""
    if getattr(sys, "frozen", False):  # PyInstaller onefile
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


APP_DIR = app_dir()


def _deep_merge(base: dict, override: dict) -> dict:
    out = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _deep_merge(out[key], value)
        else:
            out[key] = copy.deepcopy(value)
    return out


def _read_json(path: Path) -> dict | None:
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - config must never crash the app
        log.warning("Could not read %s: %s", path, exc)
    return None


class ConfigStore:
    """Read-only access to merged config + helpers for local overrides."""

    def __init__(self, base_dir: Path | None = None) -> None:
        self.app_dir = base_dir or APP_DIR
        self.path = self.app_dir / "config.json"
        self.local_path = self.app_dir / "config.local.json"
        self.state_path = self.app_dir / "state.json"
        self.data: dict = {}
        self.reload()

    # ------------------------------------------------------------------ #
    def reload(self) -> None:
        defaults = _read_json(self.path) or {}
        local = _read_json(self.local_path) or {}
        self.data = _deep_merge(defaults, local)

    def get(self, dotted: str, default: Any = None) -> Any:
        node: Any = self.data
        for part in dotted.split("."):
            if not isinstance(node, dict) or part not in node:
                return default
            node = node[part]
        return node

    # ------------------------------------------------------------------ #
    def update_local(self, patch: dict) -> None:
        """Merge *patch* into ``config.local.json`` (lists replace)."""
        with _LOCK:
            local = _read_json(self.local_path) or {}
            local = _deep_merge(local, patch)
            self.local_path.write_text(
                json.dumps(local, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        self.reload()
        log.info("config.local.json updated: %s", list(patch))

    def reset_local(self) -> None:
        """Delete the personal override file (returns to shared defaults)."""
        with _LOCK:
            if self.local_path.exists():
                self.local_path.unlink()
        self.reload()

    def replace_local(self, data: dict) -> None:
        """Overwrite ``config.local.json`` wholesale (Import feature)."""
        with _LOCK:
            self.local_path.write_text(
                json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        self.reload()
        log.info("config.local.json replaced (%d top-level key(s))",
                 len(data))

    # ------------------------------------------------------------------ #
    # Apply-Boost state (what was changed, so it can be restored)
    # ------------------------------------------------------------------ #
    def load_state(self) -> dict:
        return _read_json(self.state_path) or {}

    def save_state(self, state: dict) -> None:
        with _LOCK:
            payload = dict(state)
            payload.setdefault("saved_at", _now_iso())
            self.state_path.write_text(
                json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )

    def clear_state(self) -> None:
        with _LOCK:
            if self.state_path.exists():
                self.state_path.unlink()

    @property
    def has_applied_state(self) -> bool:
        return self.state_path.exists()


def _now_iso() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# Global store used by the app.
store = ConfigStore()
