"""Administrator detection + 1-click elevation banner (v1.4.0).

``is_admin()``
    True when CloudPulse runs with administrator rights (UAC).

``restart_as_admin()``
    Relaunches the current CloudPulse command line elevated. Windows shows
    the standard UAC consent prompt; nothing runs without the user
    approving it. Returns ``False`` when the prompt is declined.

``AdminBanner``
    A compact banner shown in live mode when UAC elevation is missing.
    One click on ``Restart as Administrator`` relaunches the app elevated
    and closes the current (unelevated) instance.

Nothing here ever changes the system - the banner only relaunches the
app itself, and only after the user clicks the button.
"""

from __future__ import annotations

import logging
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget

from ui import theme
from utils import i18n
from utils.win_utils import is_admin  # re-exported: elevation.is_admin()

log = logging.getLogger(__name__)

__all__ = ["is_admin", "restart_as_admin", "AdminBanner"]


def restart_as_admin() -> bool:
    """Relaunch CloudPulse elevated (UAC prompt). True if Windows accepted."""
    if is_admin():
        return True
    if sys.platform != "win32":
        return False
    argv0 = sys.argv[0] if sys.argv else ""
    args = list(sys.argv[1:])
    try:
        if argv0.lower().endswith((".py", ".pyw")):
            # script mode -> python.exe "path\to\main.py" <args>
            executable = sys.executable
            params = subprocess.list2cmdline(
                [str(Path(argv0).resolve()), *args])
        else:
            # frozen exe mode -> CloudPulse.exe <args>
            executable = sys.executable
            params = subprocess.list2cmdline(args)
        # ShellExecuteW("runas") shows the UAC prompt; > 32 = accepted.
        rc = int(__import__("ctypes").windll.shell32.ShellExecuteW(
            None, "runas", executable, params, None, 1))
        log.info("elevation request rc=%s", rc)
        return rc > 32
    except Exception:  # noqa: BLE001
        log.exception("restart-as-administrator failed")
        return False


def needs_banner(preview: bool) -> bool:
    """Show the banner only in live mode without administrator rights."""
    return (not preview) and (not is_admin())


class AdminBanner(QWidget):
    """One-click "Restart as Administrator" banner for live mode."""

    restart_requested = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(12, 7, 12, 7)
        row.setSpacing(10)

        dot = QLabel("●")
        dot.setStyleSheet(f"color: {theme.WARN}; font-size: 9pt;")
        row.addWidget(dot, 0, Qt.AlignmentFlag.AlignVCenter)

        self.msg = QLabel(
            "Live mode without administrator: registry, service, power, "
            "NIC and QoS tweaks need UAC elevation.")
        self.msg.setWordWrap(True)
        self.msg.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 8.8pt;")
        i18n.bind(self.msg, self.msg.text())
        row.addWidget(self.msg, 1)

        self.btn = QPushButton("  " + i18n.tr("Restart as Administrator") + "  ")
        self.btn.setObjectName("primary")
        self.btn.setToolTip(i18n.tr(
            "Relaunch CloudPulse with administrator rights (Windows will "
            "ask for permission)."))
        self.btn.clicked.connect(self._on_click)
        row.addWidget(self.btn, 0, Qt.AlignmentFlag.AlignVCenter)

        self.status = QLabel("")
        self.status.setStyleSheet(f"color: {theme.WARN}; font-size: 8.5pt;")
        self.status.setWordWrap(True)
        row.addWidget(self.status, 1)

        self.setStyleSheet(
            f"AdminBanner {{ background: {theme.rgba(theme.WARN, 16)}; "
            f"border: 1px solid {theme.rgba(theme.WARN, 90)}; "
            "border-radius: 10px; }}")

    def _on_click(self) -> None:
        self.btn.setEnabled(False)
        self.status.setText(i18n.tr("Waiting for Windows permission…"))
        if restart_as_admin():
            # elevated copy accepted -> close this unelevated instance
            self.restart_requested.emit()
        else:
            self.status.setText(i18n.tr("Elevation declined - not restarted."))
            self.btn.setEnabled(True)

    def refresh_theme(self) -> None:
        self.msg.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 8.8pt;")
        self.status.setStyleSheet(f"color: {theme.WARN}; font-size: 8.5pt;")
        self.setStyleSheet(
            f"AdminBanner {{ background: {theme.rgba(theme.WARN, 16)}; "
            f"border: 1px solid {theme.rgba(theme.WARN, 90)}; "
            "border-radius: 10px; }}")
