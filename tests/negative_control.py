"""Negative control: prove the pill-click guard catches the OLD bug.

The smoke test's key invariant is that a left-press on a pill is
ACCEPTED by the pill itself, so it can never propagate up to the
TitleBar's startSystemMove() drag (which would swallow the release
and dead-click the tab).

This control delivers a synthetic press first to the FIXED TabButton
(must be accepted) and then to the OLD code path (QWidget's default
handler, which ignores it -> would propagate) and asserts the
difference. Pure Python: no native event dispatch, no system drag.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import Qt  # noqa: E402
from PyQt6.QtWidgets import QApplication, QWidget  # noqa: E402

from ui import theme  # noqa: E402

app = QApplication(sys.argv[:1])
app.setStyleSheet(theme.build_stylesheet())

from core import config, safety  # noqa: E402

safety.set_preview(True)

from ui.main_window import MainWindow  # noqa: E402

window = MainWindow(config.store, preview=True, version="1.1.2")
window.show()
for _ in range(10):
    app.processEvents()

pill = window.titlebar.tabbar._buttons[1]

from PyQt6.QtCore import QEvent, QPointF  # noqa: E402
from PyQt6.QtGui import QMouseEvent  # noqa: E402


def make_press() -> QMouseEvent:
    return QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(5, 5),
        QPointF(5, 5),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )


# 1) FIXED code: the pill consumes the press locally.
fixed = make_press()
pill.mousePressEvent(fixed)
assert fixed.isAccepted(), \
    "fixed TabButton did NOT accept the press (would propagate!)"
print("FIXED code: pill accepts the press locally = True", flush=True)

# 2) OLD code: QWidget's default handler ignores it -> propagation.
old = make_press()
old.ignore()
QWidget.mousePressEvent(pill, old)
assert not old.isAccepted(), \
    "old handler unexpectedly accepted (control is meaningless)"
print("OLD code: press ignored -> would bubble to TitleBar drag = True",
      flush=True)

# 3) Therefore the smoke invariant (`_press_pos is None` after press)
#    genuinely discriminates old vs new behaviour.
print("=> the smoke test's press invariant WOULD fail on the old code.",
      flush=True)

window.hide()
window.close()
window.setParent(None)
window.deleteLater()
app.processEvents()
app.quit()
print("NEGATIVE CONTROL OK", flush=True)
