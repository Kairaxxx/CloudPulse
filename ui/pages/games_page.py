"""Games tab (v2.0): a clean Coming Soon teaser.

Per-game auto-profiles are on the roadmap - this page only shows the
teaser, it does not scan, poll or touch anything.
"""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from core import config
from ui import icons, theme
from ui.widgets.cards import Chip, SectionCard
from ui.widgets.info import InfoButton
from ui.widgets.wraplabel import WrapLabel
from utils import i18n


class GamesPage(QWidget):
    """Centred dark-glass Coming Soon card for per-game profiles."""

    def __init__(self, cfg: config.ConfigStore, parent=None) -> None:
        super().__init__(parent)
        self.cfg = cfg

        outer = QVBoxLayout(self)
        outer.setContentsMargins(4, 2, 12, 0)
        outer.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setViewportMargins(0, 0, 0, 0)
        body = QWidget()
        scroll.setWidget(body)
        self._scroll = scroll
        self._scroll_body = body
        outer.addWidget(scroll, stretch=1)

        layout = QVBoxLayout(body)
        layout.setContentsMargins(4, 16, 12, 16)
        layout.setSpacing(14)

        # ---------------- header --------------------------------------- #
        header = QHBoxLayout()
        titles = QVBoxLayout()
        titles.setSpacing(2)
        h1 = QLabel("Games")
        h1.setObjectName("h1")
        i18n.bind(h1, "Games")
        self.sub_label = WrapLabel(
            "Your library hub - per-game auto profiles are coming to "
            "CloudPulse.")
        self.sub_label.setObjectName("dim")
        i18n.bind(self.sub_label, "Your library hub - per-game auto "
                                  "profiles are coming to CloudPulse.")
        titles.addWidget(h1)
        titles.addWidget(self.sub_label)
        header.addLayout(titles)
        header.addStretch(1)
        layout.addLayout(header)

        # ---------------- Coming Soon teaser --------------------------- #
        teaser = SectionCard("COMING SOON")
        i18n.bind(teaser.title_label, "COMING SOON")
        teaser.add_header_right(InfoButton(
            "Games (coming soon)",
            "This tab will detect the games you own, keep a separate "
            "profile for each title and apply its boost automatically when "
            "a game starts. Nothing is scanned or changed yet.",
            "safe"))

        centre = QVBoxLayout()
        centre.setSpacing(10)
        centre.setContentsMargins(20, 26, 20, 30)

        glyph = QLabel()
        glyph.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        glyph.setPixmap(icons.icon("gamepad", 46, theme.accent()))
        centre.addWidget(glyph)

        badge_row = QHBoxLayout()
        badge_row.addStretch(1)
        badge = Chip("Soon in CloudPulse", "accent")
        i18n.bind(badge, "Soon in CloudPulse")
        badge_row.addWidget(badge)
        badge_row.addStretch(1)
        centre.addLayout(badge_row)

        headline = QLabel("Game profiles are on the way")
        headline.setObjectName("h2")
        headline.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        i18n.bind(headline, "Game profiles are on the way")
        centre.addWidget(headline)

        blurb = WrapLabel(
            "Soon CloudPulse will scan your Steam, Epic and GOG libraries, "
            "keep a separate auto-boost profile for every title, launch a "
            "game with its profile in one click and log each session here.")
        blurb.setObjectName("dim")
        blurb.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        blurb.setMaximumWidth(560)
        i18n.bind(blurb, "Soon CloudPulse will scan your Steam, Epic and "
                         "GOG libraries, keep a separate auto-boost profile "
                         "for every title, launch a game with its profile "
                         "in one click and log each session here.")
        blurb_row = QHBoxLayout()
        blurb_row.addStretch(1)
        blurb_row.addWidget(blurb, 4)
        blurb_row.addStretch(1)
        centre.addLayout(blurb_row)

        teaser.body.addLayout(centre)
        layout.addWidget(teaser)
        layout.addStretch(1)

    # ------------------------------------------------------------------ #
    # page chrome (same scroll pinning as the other pages)
    # ------------------------------------------------------------------ #
    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self._arm_scroll_pin()

    def _scroll_bar(self):
        scroll = getattr(self, "_scroll", None)
        if scroll is None:
            return None
        return scroll.verticalScrollBar()

    def _pin_scroll_top(self) -> None:
        bar = self._scroll_bar()
        if bar is not None and bar.value() != 0:
            bar.setValue(0)

    def _arm_scroll_pin(self) -> None:
        bar = self._scroll_bar()
        if bar is not None:
            bar.setValue(0)
