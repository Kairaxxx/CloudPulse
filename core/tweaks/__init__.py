"""Tweak subsystem for CloudPulse.

Every tweak module follows the same contract:

``apply(...) -> list[TweakResult]``
    Record originals first, then change the system.

``revert(state) -> list[TweakResult]``
    Put recorded originals back.

All entry points call :func:`core.safety.require_live` so nothing can run
while the app is in read-only preview mode.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Shown when Windows itself protects a value (TrustedInstaller, tamper
# protection, Secure Boot): an informational skip, never a red error.
PROTECTED_MSG = "Защищено системой Windows (пропущено)"


@dataclass
class TweakResult:
    """Outcome of a single tweak action (shown in the UI)."""

    key: str
    label: str
    ok: bool
    message: str
    skipped: bool = False
    needs_admin: bool = False

    def as_dict(self) -> dict:
        return {
            "key": self.key,
            "label": self.label,
            "ok": self.ok,
            "message": self.message,
            "skipped": self.skipped,
            "needs_admin": self.needs_admin,
        }


@dataclass
class ApplyReport:
    """Aggregated results of one Apply/Restore run."""

    results: list[TweakResult] = field(default_factory=list)
    # tweak key -> its own results (filled by profiles.apply_tweak /
    # apply_enabled so the Boost tab can colour each card individually)
    per_key: dict[str, list[TweakResult]] = field(default_factory=dict)

    @property
    def ok_count(self) -> int:
        return sum(1 for r in self.results if r.ok and not r.skipped)

    @property
    def fail_count(self) -> int:
        return sum(1 for r in self.results if not r.ok and not r.skipped)

    @property
    def all_ok(self) -> bool:
        return self.fail_count == 0
