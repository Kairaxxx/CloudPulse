"""Styled dialogs and the background job runner."""

from __future__ import annotations

import logging

from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import QMessageBox, QWidget

from core import safety
from core.tweaks import ApplyReport, TweakResult
from utils import i18n

log = logging.getLogger(__name__)


class JobWorker(QThread):
    """Runs a callable off the UI thread (Apply / Restore can take s)."""

    done = pyqtSignal(object)

    def __init__(self, fn, parent=None) -> None:
        super().__init__(parent)
        self._fn = fn

    def run(self) -> None:  # noqa: D102
        try:
            result = self._fn()
            self.done.emit(result)
        except safety.SafetyBlock as exc:
            log.info("safety block: %s", exc)
            self.done.emit({"blocked": str(exc)})
        except Exception as exc:  # noqa: BLE001
            log.exception("job failed")
            self.done.emit({"error": str(exc)})


# --------------------------------------------------------------------------- #
def preview_info(parent: QWidget | None, action: str = "Apply Selected") -> None:
    """Explain why an action is locked in read-only preview mode."""
    action = i18n.tr(action)
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Information)
    box.setWindowTitle(i18n.tr("Read-only preview"))
    box.setText(i18n.tr("{action} is locked while running in preview mode.",
                        action=action))
    box.setInformativeText(i18n.tr(
        "CloudPulse was started with --preview for UI inspection, so "
        "no registry, power-plan, priority, memory, DNS or cleanup "
        "changes can happen.\n\n"
        "Close this window and run run.bat (without --preview) to use "
        "{action} for real.", action=action))
    box.setStandardButtons(QMessageBox.StandardButton.Ok)
    box.exec()


def confirm_apply(parent: QWidget | None, action_name: str,
                  tweak_lines: list[str], is_admin: bool) -> bool:
    """Confirmation dialog listing exactly what the action will do.

    Honours the Settings ▸ Configuration Backup & Safety switch
    ``ui.confirm_before_apply`` - when the user turns confirmation off,
    the action runs without this dialog.
    """
    from core import config

    try:
        if not bool(config.store.get("ui.confirm_before_apply", True)):
            return True
    except Exception:  # noqa: BLE001 - never block an action on a cfg read
        pass
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Question)
    box.setWindowTitle(i18n.tr(action_name))
    box.setText(f"Run “{action_name}” now?")
    lines = ["What will change:", ""]
    lines += [f"  •  {line}" for line in tweak_lines]
    lines += ["", "You can undo most of this with Restore Defaults."]
    if not is_admin:
        lines += ["", "Note: without administrator rights the "
                      "registry/power steps will be skipped."]
    box.setDetailedText("\n".join(lines))
    box.setStandardButtons(QMessageBox.StandardButton.Yes
                           | QMessageBox.StandardButton.Cancel)
    box.button(QMessageBox.StandardButton.Yes).setText(i18n.tr("Apply"))
    box.button(QMessageBox.StandardButton.Cancel).setText(i18n.tr("Cancel"))
    return box.exec() == QMessageBox.StandardButton.Yes


def confirm_restore(parent: QWidget | None) -> bool:
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Question)
    box.setWindowTitle(i18n.tr("Restore Defaults"))
    box.setText(i18n.tr("Revert every tweak CloudPulse has applied?"))
    box.setInformativeText(
        "Registry values, power plan, game priority and QoS policies go "
        "back to exactly how they were before Apply Selected."
    )
    box.setStandardButtons(QMessageBox.StandardButton.Yes
                           | QMessageBox.StandardButton.Cancel)
    box.button(QMessageBox.StandardButton.Yes).setText(i18n.tr("Restore"))
    box.button(QMessageBox.StandardButton.Cancel).setText(i18n.tr("Cancel"))
    return box.exec() == QMessageBox.StandardButton.Yes


def show_report(parent: QWidget | None, report: ApplyReport,
                title: str) -> None:
    """Show per-tweak results of an Apply/Restore run."""
    if report.fail_count:
        icon = QMessageBox.Icon.Warning
        head = (f"{report.ok_count} step(s) succeeded, "
                f"{report.fail_count} need attention.")
    else:
        icon = QMessageBox.Icon.Information
        head = f"All {report.ok_count} step(s) completed successfully."
        if report.ok_count == 0:
            head = "Nothing to do."

    lines: list[str] = []
    for result in report.results:
        mark = "○" if result.skipped else ("✓" if result.ok else "✗")
        lines.append(f"{mark}  {result.label} — {result.message}")

    box = QMessageBox(parent)
    box.setIcon(icon)
    box.setWindowTitle(i18n.tr(title))
    box.setText(head)
    if lines:
        box.setDetailedText("\n".join(lines))
    box.setStandardButtons(QMessageBox.StandardButton.Ok)
    box.exec()


def show_error(parent: QWidget | None, message: str,
               title: str = "Something went wrong") -> None:
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Critical)
    box.setWindowTitle(i18n.tr(title))
    box.setText(message)
    box.setStandardButtons(QMessageBox.StandardButton.Ok)
    box.exec()
