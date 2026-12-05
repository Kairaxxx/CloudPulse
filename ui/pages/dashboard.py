"""Boost tab: profile chips + profile-specific optimization sections (v1.5.0).

v1.5.0 renders ONLY the sections that belong to the selected profile -
Max FPS gets CPU & Scheduler, GPU & Frame Pacing, Bloat & Service
Cleanup and Memory & Shader Cache; Low Latency gets Input & USB/HID,
Timer & MMCSS and DWM / Fullscreen; Chill gets Quiet Power, Update &
Telemetry Pause and Gentle Standby Trim; Custom is the full builder.
Network/ping tweaks moved to the Network tab. Every toggle runs a real
Windows optimization (gated by core.safety, blocked in --preview) and
every row reports ``Applied ✓`` vs ``Requires Admin`` after the run. A
one-click ``Restart as Administrator`` banner appears in live mode
without UAC.
"""

from __future__ import annotations

import logging
import time

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, Qt
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from core import config, profiles, safety
from core.tweaks import ApplyReport
from ui import dialogs, theme
from ui.widgets.cards import Chip, SectionCard, StatusDot
from ui.widgets.info import InfoButton
from ui.widgets.toggle import AnimatedToggle
from utils import i18n
from utils.elevation import AdminBanner, needs_banner

log = logging.getLogger(__name__)

class TweakRow(QFrame):
    """One tweak toggle row inside an expanded section card.

    v1.5.1: the redundant ``selected``/``off`` text badge beside the switch
    was removed - the toggle itself already shows the state, so the row is
    just label + explanation + switch.
    """

    def __init__(self, spec, checked: bool, parent=None) -> None:
        super().__init__(parent)
        self.spec = spec
        self.state = "selected" if checked else "off"
        self.setObjectName("cardAlt")
        self.on_changed = None  # (key, checked)

        row = QHBoxLayout(self)
        row.setContentsMargins(12, 8, 12, 8)
        row.setSpacing(10)
        text = QVBoxLayout()
        text.setSpacing(2)
        title_row = QHBoxLayout()
        title_row.setSpacing(6)
        self.label = QLabel(spec.label)
        self.label.setStyleSheet(
            f"color: {theme.TEXT}; font-size: 9.2pt; font-weight: 700;")
        self.label.setWordWrap(True)
        self.label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.label, spec.label)
        title_row.addWidget(self.label, 1)
        self.info = InfoButton(
            spec.label, spec.detail,
            "admin" if spec.requires_admin else "reversible")
        title_row.addWidget(self.info, 0, Qt.AlignmentFlag.AlignTop)
        text.addLayout(title_row)
        self.detail = QLabel(spec.detail)
        self.detail.setStyleSheet(
            f"color: {theme.TEXT_FAINT}; font-size: 8pt;")
        self.detail.setWordWrap(True)
        self.detail.setSizePolicy(QSizePolicy.Policy.Expanding,
                                 QSizePolicy.Policy.Minimum)
        i18n.bind(self.detail, spec.detail)
        text.addWidget(self.detail)
        row.addLayout(text, stretch=1)

        self.toggle = AnimatedToggle(checked=checked)
        self.toggle.toggled.connect(self._on_toggled)
        row.addWidget(self.toggle, alignment=Qt.AlignmentFlag.AlignTop)

    def _on_toggled(self, checked: bool) -> None:
        self.state = "selected" if checked else "off"
        if self.on_changed is not None:
            self.on_changed(self.spec.key, checked)

    def set_checked(self, checked: bool) -> None:
        self.toggle.setChecked(checked, animate=False)
        self.state = "selected" if checked else "off"

    def set_state(self, state: str) -> None:
        """Keep the last apply state (no badge is drawn any more)."""
        self.state = state

    def set_enabled_ui(self, enabled: bool) -> None:
        self.toggle.setEnabled(enabled)

    def refresh_theme(self) -> None:
        self.label.setStyleSheet(
            f"color: {theme.TEXT}; font-size: 9.2pt; font-weight: 700;")
        self.detail.setStyleSheet(
            f"color: {theme.TEXT_FAINT}; font-size: 8pt;")
        self.update()


class BundleCard(QFrame):
    """Collapsible section card for the active profile's tweak toggles."""

    def __init__(self, spec: profiles.SectionSpec, parent=None) -> None:
        super().__init__(parent)
        self.spec = spec
        self._expanded = False
        self._content_height_cache: int | None = None
        self._content_height_stamp: tuple | None = None
        self._rows: dict[str, TweakRow] = {}

        self.setObjectName("card")
        self.setSizePolicy(QSizePolicy.Policy.Expanding,
                           QSizePolicy.Policy.Maximum)

        root = QVBoxLayout(self)
        root.setContentsMargins(14, 10, 14, 10)
        root.setSpacing(0)

        header = QHBoxLayout()
        header.setSpacing(10)
        self.arrow = QLabel("▸")
        self.arrow.setFixedWidth(18)
        self.arrow.setStyleSheet(
            f"color: {theme.accent()}; font-size: 12pt; font-weight: 700;")
        header.addWidget(self.arrow, alignment=Qt.AlignmentFlag.AlignTop)

        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        name_row = QHBoxLayout()
        name_row.setSpacing(6)
        self.name_label = QLabel(spec.name)
        self.name_label.setStyleSheet(
            f"color: {theme.TEXT}; font-size: 11pt; font-weight: 800;")
        self.name_label.setWordWrap(True)
        self.name_label.setSizePolicy(QSizePolicy.Policy.Expanding,
                                      QSizePolicy.Policy.Minimum)
        i18n.bind(self.name_label, spec.name)
        name_row.addWidget(self.name_label, 1)
        # the "?" popover explaining what the whole bundle really does
        self.info = InfoButton(spec.name, spec.detail, "reversible")
        name_row.addWidget(self.info, 0, Qt.AlignmentFlag.AlignTop)
        title_box.addLayout(name_row)
        self.sub_label = QLabel(spec.detail)
        self.sub_label.setWordWrap(True)
        self.sub_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self.sub_label.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 8.5pt;")
        i18n.bind(self.sub_label, spec.detail)
        title_box.addWidget(self.sub_label)
        header.addLayout(title_box, stretch=1)

        self.count_chip = Chip("0/0", "accent")
        header.addWidget(self.count_chip, alignment=Qt.AlignmentFlag.AlignTop)

        self.btn_expand = QPushButton(i18n.tr("Customize"))
        self.btn_expand.setObjectName("ghost")
        self.btn_expand.setMinimumWidth(150)
        self.btn_expand.clicked.connect(self.toggle_expand)
        header.addWidget(self.btn_expand, alignment=Qt.AlignmentFlag.AlignTop)
        root.addLayout(header)

        self.body_host = QWidget()
        self.body_host.setObjectName("profileBody")
        body_layout = QVBoxLayout(self.body_host)
        body_layout.setContentsMargins(0, 10, 0, 0)
        body_layout.setSpacing(8)

        hint = QLabel(
            "Toggle individual optimizations. Changes are recorded for "
            "safe 1-click Restore Defaults.")
        hint.setStyleSheet(f"color: {theme.TEXT_FAINT}; font-size: 8pt;")
        hint.setWordWrap(True)
        hint.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(hint, "Toggle individual optimizations. Changes are "
                        "recorded for safe 1-click Restore Defaults.")
        body_layout.addWidget(hint)

        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setHorizontalSpacing(10)
        self.grid.setVerticalSpacing(8)
        body_layout.addWidget(self.grid_host)
        root.addWidget(self.body_host)

        self._anim = QPropertyAnimation(self.body_host, b"maximumHeight", self)
        self._anim.setDuration(150)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.body_host.setMaximumHeight(0)
        self.body_host.setVisible(False)

    # ------------------------------------------------------------------ #
    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            if event.position().y() < 62:
                self.toggle_expand()
        super().mousePressEvent(event)

    def add_tweak_row(self, row: TweakRow) -> None:
        self._rows[row.spec.key] = row
        idx = len(self._rows) - 1
        # one tweak per row: the description gets the full width and the
        # card never overflows horizontally
        self.grid.addWidget(row, idx, 0)
        self.grid.setColumnStretch(0, 1)

    def tweak_rows(self) -> dict[str, TweakRow]:
        return self._rows

    def update_count(self) -> None:
        total = len(self._rows)
        on = sum(1 for row in self._rows.values() if row.toggle.isChecked())
        self.count_chip.setText(f"{on}/{total}")

    def toggle_expand(self) -> None:
        self.set_expanded(not self._expanded)

    def set_expanded(self, expanded: bool, animate: bool = True) -> None:
        self._expanded = expanded
        self.arrow.setText("▾" if expanded else "▸")
        self.btn_expand.setText(
            i18n.tr("Hide") if expanded else i18n.tr("Customize"))
        if not animate:
            # unbounded when open (no clipping before first show), 0 when shut
            self.body_host.setMaximumHeight(
                16777215 if expanded else 0)
            self.body_host.setVisible(expanded)
            return
        target = self._content_height() if expanded else 0
        self.body_host.setVisible(True)
        self._anim.stop()
        self._anim.setStartValue(self.body_host.maximumHeight())
        self._anim.setEndValue(target)
        try:
            self._anim.finished.disconnect()
        except Exception:  # noqa: BLE001
            pass
        if expanded:
            # release the cap once open so resizing can never clip rows
            self._anim.finished.connect(
                lambda: self.body_host.setMaximumHeight(16777215))
        else:
            self._anim.finished.connect(
                lambda: self.body_host.setVisible(False))
        self._anim.start()

    def _content_height(self) -> int:
        # measure once per language: re-measuring on every click forces a
        # full layout pass of the whole window and makes the accordion
        # feel laggy - but translated rows can change height, so the
        # cache is invalidated when the language changes.
        stamp = (i18n.language(), len(self._rows), self.width())
        if (self._content_height_cache is None
                or self._content_height_stamp != stamp):
            self.body_host.setMaximumHeight(16777215)
            self.body_host.adjustSize()
            self._content_height_cache = max(
                0, self.body_host.sizeHint().height())
            self._content_height_stamp = stamp
        return self._content_height_cache

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        # wrapped text reflows with the width - re-measure on next expand
        self._content_height_cache = None

    def refresh_theme(self) -> None:
        self.arrow.setStyleSheet(
            f"color: {theme.accent()}; font-size: 12pt; font-weight: 700;")
        self.name_label.setStyleSheet(
            f"color: {theme.TEXT}; font-size: 11pt; font-weight: 800;")
        self.sub_label.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 8.5pt;")
        self.count_chip.refresh_theme()
        for row in self._rows.values():
            row.refresh_theme()
        self.update()


class ProfileChip(QPushButton):
    """Selectable profile pill in the profile selector row."""

    def __init__(self, spec: profiles.ProfileSpec, active: bool,
                 parent=None) -> None:
        # short pill text (the parenthetical stays in the tooltip) so three
        # chips always fit the row, in every language
        short = spec.name.split(" (")[0]
        super().__init__(short, parent)
        self.key = spec.key
        self.setCheckable(True)
        self.setChecked(active)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(30)
        self.setToolTip(f"{spec.name} - {spec.subtitle}")
        self._apply_style()

    def set_active(self, active: bool) -> None:
        self.setChecked(active)
        self._apply_style()

    def _apply_style(self) -> None:
        if self.isChecked():
            bg = theme.rgba(theme.accent(), 40)
            border = theme.accent()
            color = theme.TEXT
        else:
            bg = "transparent"
            border = theme.BORDER
            color = theme.TEXT_DIM
        self.setStyleSheet(
            f"QPushButton {{ background: {bg}; color: {color}; "
            f"border: 1px solid {border}; border-radius: 15px; "
            "padding: 4px 10px; font-size: 8.5pt; font-weight: 700; }}"
            f"QPushButton:hover {{ border-color: {theme.accent()}; }}"
            f"QPushButton:checked {{ color: {theme.accent()}; }}")

    def refresh_theme(self) -> None:
        self._apply_style()


class BoostPage(QWidget):
    """Profile chips + 5 bundle cards + Apply Profile / Restore Defaults."""

    def __init__(self, cfg: config.ConfigStore, parent=None) -> None:
        super().__init__(parent)
        self.cfg = cfg
        self._worker = None
        self._busy = False
        self._applied_at: float | None = None
        self._syncing = False
        self._bundle_cards: dict[str, BundleCard] = {}
        self._profile_chips: dict[str, ProfileChip] = {}

        outer = QVBoxLayout(self)
        outer.setContentsMargins(4, 2, 12, 0)
        outer.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        body = QWidget()
        scroll.setWidget(body)
        outer.addWidget(scroll, stretch=1)

        layout = QVBoxLayout(body)
        layout.setContentsMargins(4, 16, 12, 16)
        layout.setSpacing(14)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        titles.setSpacing(2)
        h1 = QLabel("Boost")
        h1.setObjectName("h1")
        i18n.bind(h1, "Boost")
        self.sub_label = QLabel(
            "Pick a profile, expand a bundle to customize real Windows "
            "optimizations, then press Apply Profile.")
        self.sub_label.setObjectName("dim")
        self.sub_label.setWordWrap(True)
        self.sub_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(self.sub_label, "Pick a profile, expand a bundle to "
                                  "customize real Windows optimizations, "
                                  "then press Apply Profile.")
        titles.addWidget(h1)
        titles.addWidget(self.sub_label)
        header.addLayout(titles)
        header.addStretch(1)
        layout.addLayout(header)

        # 1-click elevation banner (live mode without UAC only)
        self.admin_banner = AdminBanner()
        self.admin_banner.setVisible(needs_banner(safety.is_preview()))
        self.admin_banner.restart_requested.connect(self._restart_elevated)
        layout.addWidget(self.admin_banner)

        # ---- profile selector chips ---------------------------------- #
        profile_card = SectionCard("PROFILES")
        if profile_card.title_label is not None:
            i18n.bind(profile_card.title_label, "PROFILES")
        profile_card.setSizePolicy(QSizePolicy.Policy.Expanding,
                                   QSizePolicy.Policy.Maximum)
        chips_row = QHBoxLayout()
        chips_row.setSpacing(8)
        active = profiles.active_profile(cfg)
        for key in profiles.PROFILE_ORDER:
            spec = profiles.PROFILES[key]
            chip = ProfileChip(spec, active=(key == active))
            chip.clicked.connect(
                lambda _=False, k=key: self._on_profile_selected(k))
            chips_row.addWidget(chip)
            self._profile_chips[key] = chip
        chips_row.addStretch(1)
        profile_card.body.addLayout(chips_row)
        self.profile_detail = QLabel(profiles.PROFILES[active].detail)
        self.profile_detail.setWordWrap(True)
        self.profile_detail.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self.profile_detail.setStyleSheet(
            f"color: {theme.TEXT_DIM}; font-size: 8.5pt;")
        i18n.bind(self.profile_detail, profiles.PROFILES[active].detail)
        profile_card.body.addWidget(self.profile_detail)
        layout.addWidget(profile_card)

        # ---- profile-specific optimization sections ------------------ #
        self.bundles_card = SectionCard("OPTIMIZATION BUNDLES")
        if self.bundles_card.title_label is not None:
            i18n.bind(self.bundles_card.title_label, "OPTIMIZATION BUNDLES")
        self.bundles_card.setSizePolicy(QSizePolicy.Policy.Expanding,
                                        QSizePolicy.Policy.Maximum)
        self._bundles_layout = QVBoxLayout()
        self._bundles_layout.setSpacing(10)
        self.bundles_card.body.addLayout(self._bundles_layout)
        layout.addWidget(self.bundles_card)
        self._build_sections()
        layout.addStretch(1)

        # ---- actions -------------------------------------------------- #
        actions = QFrame()
        actions.setObjectName("card")
        action_row = QHBoxLayout(actions)
        action_row.setContentsMargins(18, 12, 18, 12)
        action_row.setSpacing(14)

        left = QVBoxLayout()
        left.setSpacing(3)
        status_row = QHBoxLayout()
        status_row.setSpacing(8)
        self.status_dot = StatusDot("accent", 9)
        self.status_label = QLabel(i18n.tr("Ready"))
        self.status_label.setObjectName("h3")
        self.status_label.setWordWrap(True)
        self.status_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        status_row.addWidget(self.status_dot)
        status_row.addWidget(self.status_label)
        status_row.addStretch(1)
        left.addLayout(status_row)
        self.status_sub = QLabel("")
        self.status_sub.setObjectName("faint")
        self.status_sub.setWordWrap(True)
        self.status_sub.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        left.addWidget(self.status_sub)
        action_row.addLayout(left, stretch=1)

        self.btn_restore = QPushButton(i18n.tr("Restore Defaults"))
        self.btn_restore.setObjectName("ghost")
        self.btn_restore.setToolTip(
            i18n.tr("Revert every change made by Apply Profile"))
        self.btn_restore.clicked.connect(self._on_restore)

        self.btn_apply = QPushButton("  " + i18n.tr("Apply Profile") + "  ")
        self.btn_apply.setObjectName("primary")
        self.btn_apply.setToolTip(
            i18n.tr("Apply the active profile's enabled tweaks"))
        self.btn_apply.clicked.connect(self._on_apply)

        action_row.addWidget(self.btn_restore)
        action_row.addWidget(self.btn_apply)
        outer.addWidget(actions)

        if safety.is_preview():
            note = QLabel(
                "Preview mode is on - every system tweak is locked. "
                "Telemetry and the ping radar stay live because they are "
                "read-only.")
            note_tone = theme.WARN
        else:
            note = QLabel(
                "All systems ready. Tweaks apply only when you press "
                "Apply Profile.")
            note_tone = theme.TEXT_FAINT
        note.setObjectName("faint")
        note.setStyleSheet(f"color: {note_tone}; font-size: 9pt;")
        note.setWordWrap(True)
        note.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        i18n.bind(note, note.text())
        outer.addWidget(note)

        self._refresh_status()

    # ------------------------------------------------------------------ #
    def _build_sections(self) -> None:
        """(Re)build the section cards for the active profile only."""
        for card in self._bundle_cards.values():
            self._bundles_layout.removeWidget(card)
            card.setParent(None)
            card.deleteLater()
        self._bundle_cards.clear()

        profile_key = self._active_key()
        enabled = set(profiles.profile_enabled(profile_key, self.cfg))
        for key in profiles.section_order(profile_key):
            spec = profiles.SECTIONS[key]
            card = BundleCard(spec, parent=self.bundles_card)
            for tkey in spec.tweaks:
                row = TweakRow(profiles.TWEAKS[tkey], checked=tkey in enabled)
                row.on_changed = self._on_tweak_changed
                card.add_tweak_row(row)
            card.update_count()
            # v1.5.0: every section starts collapsed - the user opens the
            # one they care about with its arrow
            self._bundles_layout.addWidget(card)
            self._bundle_cards[key] = card

    def _all_rows(self) -> dict[str, TweakRow]:
        rows: dict[str, TweakRow] = {}
        for card in self._bundle_cards.values():
            rows.update(card.tweak_rows())
        return rows

    def _restart_elevated(self) -> None:
        # elevated copy already accepted by UAC -> close this instance
        window = self.window()
        if window is not None:
            window.close()

    def _on_profile_selected(self, key: str) -> None:
        profiles.set_active_profile(key, self.cfg)
        for k, chip in self._profile_chips.items():
            chip.set_active(k == key)
        self.profile_detail.setText(profiles.PROFILES[key].detail)
        i18n.bind(self.profile_detail, profiles.PROFILES[key].detail)
        # v1.5.0: only the selected profile's own sections are rendered
        self._syncing = True
        try:
            self._build_sections()
        finally:
            self._syncing = False
        name = profiles.PROFILES[key].name
        self._set_status(None, "Profile selected", name)

    def _on_tweak_changed(self, tweak_key: str, checked: bool) -> None:
        if self._syncing:
            return
        keys = [k for k, row in self._all_rows().items()
                if row.toggle.isChecked()]
        try:
            profiles.set_profile_enabled(
                profiles.active_profile(self.cfg), keys, self.cfg)
        except Exception:  # noqa: BLE001
            log.warning("could not persist profile tweaks", exc_info=True)
        row = self._all_rows().get(tweak_key)
        if row is not None and not checked:
            row.set_state("off")
        for card in self._bundle_cards.values():
            card.update_count()

    def _active_key(self) -> str:
        return profiles.active_profile(self.cfg)

    def on_sample(self, sample: dict) -> None:  # noqa: ARG002
        return

    def _set_all_pills(self, state: str) -> None:
        for row in self._all_rows().values():
            row.set_state(state)

    @staticmethod
    def _needs_admin(results) -> bool:
        for r in results:
            if getattr(r, "needs_admin", False):
                return True
            if (not r.ok and not r.skipped
                    and "administrator" in (r.message or "").lower()):
                return True
        return False

    def _apply_pill_states(self, report: ApplyReport | None,
                           locked: bool = False) -> None:
        rows = self._all_rows()
        if locked or report is None:
            for row in rows.values():
                row.set_state(
                    "locked" if row.toggle.isChecked() else "off")
            return
        for key, row in rows.items():
            if not row.toggle.isChecked():
                row.set_state("off")
                continue
            results = (report.per_key or {}).get(key)
            if not results:
                row.set_state("selected")
                continue
            if self._needs_admin(results):
                row.set_state("needs_admin")
            elif any(not r.ok and not r.skipped for r in results):
                row.set_state("failed")
            elif all(r.skipped for r in results):
                row.set_state("skipped")
            else:
                row.set_state("applied")

    def _on_apply(self) -> None:
        if self._busy:
            return
        if safety.is_preview():
            dialogs.preview_info(self, "Apply Profile")
            self._apply_pill_states(None, locked=True)
            return
        key = self._active_key()
        spec = profiles.PROFILES[key]
        keys = profiles.profile_enabled(key, self.cfg)
        if not keys:
            self._set_status(
                "warn", "Nothing selected",
                "Enable at least one tweak in the active profile.")
            return
        tweak_lines = [
            f"{profiles.TWEAKS[k].label} - {profiles.TWEAKS[k].detail}"
            for k in keys if k in profiles.TWEAKS]
        if not dialogs.confirm_apply(self, spec.name, tweak_lines,
                                     profiles.is_admin_mode()):
            return
        self._set_busy(True)
        for row in self._all_rows().values():
            if row.toggle.isChecked():
                row.set_state("applying")
        self._set_status(
            "accent", i18n.tr("Applying {name}…").format(
                name=i18n.tr(spec.name)),
            "Collecting originals, then running the steps.")
        worker = dialogs.JobWorker(
            lambda: profiles.apply_profile(key, self.cfg), self)
        worker.done.connect(self._on_job_done)
        worker.finished.connect(worker.deleteLater)
        self._worker = worker
        worker.start()

    def _on_restore(self) -> None:
        if self._busy:
            return
        if safety.is_preview():
            dialogs.preview_info(self, "Restore Defaults")
            return
        if not profiles.has_applied_changes(self.cfg):
            self._set_status(
                "accent", "Nothing to restore",
                "No tweaks have been applied on this PC yet.")
            return
        if not dialogs.confirm_restore(self):
            return
        self._set_busy(True)
        self._set_status(
            "accent", "Restoring defaults…",
            "Putting back every recorded original value.")
        worker = dialogs.JobWorker(
            lambda: profiles.restore_defaults(self.cfg), self)
        worker.done.connect(self._on_job_done)
        worker.finished.connect(worker.deleteLater)
        self._worker = worker
        worker.start()

    def _on_job_done(self, result: object) -> None:
        self._set_busy(False)
        if isinstance(result, dict):
            if "blocked" in result:
                dialogs.preview_info(self, "Apply Profile")
                self._apply_pill_states(None, locked=True)
                self._refresh_status()
                return
            if "error" in result:
                self._set_all_pills("failed")
                self._set_status("bad", "Action failed",
                                 str(result["error"]))
                dialogs.show_error(self, str(result["error"]))
                self._refresh_status()
                return
        if not isinstance(result, ApplyReport):
            self._refresh_status()
            return
        self._applied_at = time.time()
        self._apply_pill_states(result)
        if result.fail_count:
            tone = "warn"
            head = i18n.tr("{ok} applied, {fail} need attention").format(
                ok=result.ok_count, fail=result.fail_count)
        else:
            tone = "ok"
            head = i18n.tr("Done - {n} step(s) completed").format(
                n=result.ok_count)
        first = next((r.message for r in result.results if r.message), "")
        self._set_status(tone, head, first)
        dialogs.show_report(self, result, "Apply Profile")

    def _set_busy(self, busy: bool) -> None:
        self._busy = busy
        self.btn_apply.setEnabled(not busy)
        self.btn_restore.setEnabled(not busy)
        for row in self._all_rows().values():
            row.set_enabled_ui(not busy)

    def _set_status(self, tone: str | None, text: str, sub: str = "") -> None:
        self.status_dot.set_tone(tone)
        self.status_label.setText(i18n.tr(text))
        self.status_sub.setText(i18n.tr(sub) if sub else "")
        self.status_sub.setVisible(bool(sub))

    def _refresh_status(self) -> None:
        if safety.is_preview():
            self._set_status(
                "warn", "Read-only preview - tweaks locked",
                "Start CloudPulse without --preview to enable Apply Profile.")
            self.btn_apply.setEnabled(False)
            self.btn_restore.setEnabled(False)
            return
        self.btn_apply.setEnabled(not self._busy)
        self.btn_restore.setEnabled(not self._busy)
        if profiles.has_applied_changes(self.cfg):
            stamp = time.strftime(
                "%H:%M", time.localtime(self._applied_at or time.time()))
            self._set_status(
                "ok",
                i18n.tr("Tweaks active since {time}").format(time=stamp),
                "Restore Defaults puts everything back exactly as it was.")
        elif profiles.is_admin_mode():
            self._set_status(
                "accent", "Ready",
                "Administrator mode - every tweak is available.")
        else:
            self._set_status(
                None, "Ready",
                "Tip: run as administrator to unlock registry, service, "
                "QoS and update tweaks.")

    def refresh_theme(self) -> None:
        for card in self._bundle_cards.values():
            card.refresh_theme()
        for chip in self._profile_chips.values():
            chip.refresh_theme()
        self.admin_banner.refresh_theme()
        self.update()

    def shutdown(self) -> None:
        return


DashboardPage = BoostPage
