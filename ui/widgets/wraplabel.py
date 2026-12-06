"""Word-wrapped label that reserves the height its text really needs.

Qt's :class:`QLabel` reports a one-line size hint even when it is word
wrapped, so rows frequently give it a single line of height and clip the
second and third line. :class:`WrapLabel` recomputes its hint from
``heightForWidth`` whenever it is resized, which keeps every row tall
enough for the full text at any width and in any language.
"""

from __future__ import annotations

from PyQt6.QtCore import QSize
from PyQt6.QtWidgets import QLabel


class WrapLabel(QLabel):
    """A QLabel whose size hint follows the wrapped text height."""

    def __init__(self, text: str = "", parent=None) -> None:
        super().__init__(text, parent)
        self.setWordWrap(True)

    def _fit_hint(self, hint: QSize) -> QSize:
        if self.width() > 0:
            need = self.heightForWidth(self.width())
            if need > 0:
                hint.setHeight(max(hint.height(), need))
        return hint

    def sizeHint(self) -> QSize:  # noqa: N802 - Qt naming
        return self._fit_hint(super().sizeHint())

    def minimumSizeHint(self) -> QSize:  # noqa: N802 - Qt naming
        return self._fit_hint(super().minimumSizeHint())

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt naming
        super().resizeEvent(event)
        need = self.heightForWidth(self.width())
        if need > 0 and need != self.minimumHeight():
            self.setMinimumHeight(need)
