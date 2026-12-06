"""Smooth anti-aliased Catmull-Rom spline graph with rich styling (v1.1).

New in v1.1:

* **multi-metric** — several named series share one plot (e.g. CPU %,
  GPU %, RAM % or Ping + Jitter in ms);
* **rich vertical gradient fills** under every stroke (3-stop alpha ramp);
* **dashed gridlines** both horizontally and vertically;
* **live Min / Avg / Max badges** for the primary series, top-right;
* **legend** with live values, top-left.

``None`` entries are gaps (timeouts) and break the line, which makes
packet loss visually obvious. The legacy single-series API
(``set_data([...])``) still works.
"""

from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, QRectF, QSize, Qt, QTimer
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetrics,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)
from PyQt6.QtWidgets import QSizePolicy, QWidget

from ui import theme
from ui.safe import guarded


class SplineGraph(QWidget):
    """Catmull-Rom spline over a fixed-length window of samples."""

    def __init__(self, history: int = 60, height: int = 170,
                 suffix: str = " ms", parent=None, *,
                 series: list[tuple[str, str]] | None = None,
                 fixed_max: float | None = None,
                 show_stats: bool = True) -> None:
        super().__init__(parent)
        self.history = max(10, int(history))
        self.suffix = suffix
        self.show_stats = show_stats
        self.fixed_max = fixed_max
        self.setMinimumHeight(height)
        self.setSizePolicy(QSizePolicy.Policy.Expanding,
                           QSizePolicy.Policy.Expanding)
        self._hover_x: float | None = None
        self.setMouseTracking(True)

        # series: ordered (key, label); single legacy series when None
        self._series_defs: list[tuple[str, str]] = (
            list(series) if series else [("value", "value")]
        )
        self._raw: dict[str, list[float | None]] = {
            key: [None] * self.history for key, _ in self._series_defs
        }
        self._display: dict[str, list[float | None]] = {
            key: [None] * self.history for key, _ in self._series_defs
        }
        self._scale = 60.0
        self._scale_target = 60.0
        self._reveal = 0.0
        self._seen_data = False

        self._timer = QTimer(self)
        self._timer.setInterval(33)  # 30 FPS smoothing is plenty
        self._timer.timeout.connect(self._step)
        self._timer.start()

    # ------------------------------------------------------------------ #
    # visibility: stop the 60 FPS loop when the graph is not on screen so
    # hidden tabs do not keep scheduling repaints
    # ------------------------------------------------------------------ #
    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self._timer.start()

    def hideEvent(self, event) -> None:  # noqa: N802
        super().hideEvent(event)
        self._timer.stop()

    # ------------------------------------------------------------------ #
    # data API
    # ------------------------------------------------------------------ #
    def set_data(self, values: list[float | None]) -> None:
        """Legacy single-series window (newest at the end)."""
        key = self._series_defs[0][0]
        self.set_series(key, values)

    def set_series(self, key: str, values: list[float | None]) -> None:
        """Push a new sample window for *key* (newest at the end)."""
        if key not in self._raw:
            return
        window = list(values[-self.history:])
        if len(window) < self.history:
            window = [None] * (self.history - len(window)) + window
        self._raw[key] = window
        if any(v is not None for v in window):
            self._seen_data = True
        self._recompute_scale()
        # wake the smoothing loop again (it stops itself once settled)
        if self.isVisible() and not self._timer.isActive():
            self._timer.start()

    def set_all(self, data: dict[str, list[float | None]]) -> None:
        for key, values in data.items():
            self.set_series(key, values)

    def reset(self) -> None:
        for key in self._raw:
            self._raw[key] = [None] * self.history
            self._display[key] = [None] * self.history
        self._seen_data = False
        self._reveal = 0.0

    def set_suffix(self, suffix: str) -> None:
        self.suffix = suffix
        self.update()

    def _recompute_scale(self) -> None:
        if self.fixed_max is not None:
            self._scale_target = float(self.fixed_max)
            return
        peak = 0.0
        for window in self._raw.values():
            for v in window:
                if v is not None and v > peak:
                    peak = v
        self._scale_target = max(
            30.0, math.ceil(max(peak * 1.3, 30.0) / 10) * 10)

    # ------------------------------------------------------------------ #
    @guarded
    def _step(self) -> None:
        changed = False

        if self._seen_data and self._reveal < 1.0:
            self._reveal = min(1.0, self._reveal + 0.06)
            changed = True

        for key, targets in self._raw.items():
            display = self._display[key]
            for i, target in enumerate(targets):
                current = display[i]
                if target is None:
                    if current is not None:
                        display[i] = None
                        changed = True
                    continue
                if current is None:
                    display[i] = target
                    changed = True
                    continue
                delta = target - current
                if abs(delta) > 0.5:
                    display[i] = current + delta * 0.5
                    changed = True
                elif current != target:
                    display[i] = target
                    changed = True

        if abs(self._scale - self._scale_target) > 0.5:
            self._scale += (self._scale_target - self._scale) * 0.12
            changed = True

        if changed:
            self.update()
        elif self._timer.isActive():
            # nothing left to smooth: stop the 60 FPS loop until new data
            self._timer.stop()

    # ------------------------------------------------------------------ #
    def paintEvent(self, event) -> None:  # noqa: ARG002
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        stats_h = 20 if (self.show_stats and self._has_stats()) else 0
        legend_h = 18
        left, right = 44, 14
        top = legend_h + stats_h + 6
        plot = QRectF(left, top,
                      max(10.0, self.width() - left - right),
                      max(10.0, self.height() - top - 20))

        self._draw_grid(painter, plot)
        self._draw_series(painter, plot)
        self._draw_hover(painter, plot)
        self._draw_legend(painter, plot, stats_h)
        painter.end()

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        self._hover_x = float(event.position().x())
        self.update()
        super().mouseMoveEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802
        if self._hover_x is not None:
            self._hover_x = None
            self.update()
        super().leaveEvent(event)

    # ------------------------------------------------------------------ #
    def _draw_grid(self, painter: QPainter, plot: QRectF) -> None:
        pen = QPen(QColor(theme.BORDER))
        pen.setStyle(Qt.PenStyle.DashLine)
        pen.setWidthF(1)
        painter.setPen(pen)

        font = QFont("Segoe UI", 8)
        painter.setFont(font)
        metrics = QFontMetrics(font)

        # horizontal dashed lines + y labels
        steps = 3
        for i in range(steps + 1):
            frac = i / steps
            y = plot.bottom() - plot.height() * frac
            painter.drawLine(QPointF(plot.left(), y),
                             QPointF(plot.right(), y))
            value = self._scale * frac
            text_rect = QRectF(0, y - metrics.height() / 2,
                               plot.left() - 8, metrics.height())
            painter.setPen(QColor(theme.TEXT_FAINT))
            painter.drawText(text_rect,
                             Qt.AlignmentFlag.AlignRight
                             | Qt.AlignmentFlag.AlignVCenter,
                             f"{value:.0f}")
            painter.setPen(pen)

        # vertical dashed lines
        cols = 4
        for i in range(1, cols):
            x = plot.left() + plot.width() * (i / cols)
            painter.drawLine(QPointF(x, plot.top()), QPointF(x, plot.bottom()))

        # baseline
        painter.setPen(QPen(QColor(theme.BORDER), 1.2))
        painter.drawLine(QPointF(plot.left(), plot.bottom()),
                         QPointF(plot.right(), plot.bottom()))

        # "now" label
        painter.setPen(QColor(theme.TEXT_FAINT))
        now_rect = QRectF(plot.right() - 60, plot.bottom() + 3, 60, 14)
        painter.drawText(now_rect, Qt.AlignmentFlag.AlignRight, "now")

    # ------------------------------------------------------------------ #
    def _draw_series(self, painter: QPainter, plot: QRectF) -> None:
        if not self._seen_data:
            painter.setPen(QColor(theme.TEXT_FAINT))
            font = QFont("Segoe UI", 9)
            painter.setFont(font)
            painter.drawText(plot, Qt.AlignmentFlag.AlignCenter,
                             "waiting for samples…")
            return

        multi = len(self._series_defs) > 1

        # reveal clip (first load draws left -> right)
        if self._reveal < 1.0:
            painter.save()
            clip = QRectF(plot.left(), plot.top() - 4,
                          plot.width() * self._reveal, plot.height() + 8)
            painter.setClipRect(clip, Qt.ClipOperation.IntersectClip)

        for position, (key, _label) in enumerate(self._series_defs):
            color = QColor(self._color_for(position))
            indexed = self._indexed_points(key, plot)
            points = [p for _, p in indexed]
            if not points:
                continue
            expected_dx = plot.width() / max(1, self.history - 1)
            runs = self._runs(indexed, expected_dx)

            # --- rich vertical gradient fill --------------------------- #
            top_alpha = 46 if multi else 74
            for run in runs:
                if len(run) < 2:
                    continue
                path = self._spline(run)
                area = QPainterPath(path)
                area.lineTo(run[-1].x(), plot.bottom())
                area.lineTo(run[0].x(), plot.bottom())
                area.closeSubpath()
                grad = QLinearGradient(plot.topLeft(), plot.bottomLeft())
                c_top = QColor(color)
                c_top.setAlpha(top_alpha)
                c_mid = QColor(color)
                c_mid.setAlpha(int(top_alpha * 0.42))
                c_bottom = QColor(color)
                c_bottom.setAlpha(0)
                grad.setColorAt(0.0, c_top)
                grad.setColorAt(0.55, c_mid)
                grad.setColorAt(1.0, c_bottom)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(grad)
                painter.drawPath(area)

            # --- stroke ------------------------------------------------ #
            pen = QPen(color, 2.0 if multi else 2.2)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            for run in runs:
                if len(run) == 1:
                    painter.drawEllipse(run[0], 2.4, 2.4)
                    continue
                painter.drawPath(self._spline(run))

            # glowing latest point on the primary series only
            if position == 0:
                last = points[-1]
                glow = QRadialGradient(last, 14)
                glow.setColorAt(0, _alpha(color, 100))
                glow.setColorAt(1, _alpha(color, 0))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(glow)
                painter.drawEllipse(last, 14, 14)
                painter.setBrush(QColor(theme.TEXT))
                painter.drawEllipse(last, 3.2, 3.2)

        if self._reveal < 1.0:
            painter.restore()

    # ------------------------------------------------------------------ #
    def _draw_legend(self, painter: QPainter, plot: QRectF,
                     stats_h: int) -> None:
        font = QFont("Segoe UI", 8)
        font.setBold(True)
        painter.setFont(font)
        metrics = QFontMetrics(font)

        # stats badges (primary series) sit top-right
        badges = ""
        stats = self._stats(self._series_defs[0][0])
        badge_width = 0.0
        if stats is not None:
            lo, avg, hi = stats
            parts = [f"MIN {lo:.0f}", f"AVG {avg:.0f}", f"MAX {hi:.0f}"]
            badge_width = sum(
                metrics.horizontalAdvance(p) + 18 + 6 for p in parts) + 4

        x = 2.0
        y = 1.0
        for position, (key, label) in enumerate(self._series_defs):
            color = QColor(self._color_for(position))
            value = self._latest(key)
            text = (f"{label} {value:.0f}{self.suffix}"
                    if value is not None else f"{label} —")
            item_w = 10 + metrics.horizontalAdvance(text) + 12
            if badge_width and x + item_w > self.width() - badge_width - 8:
                break
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(color)
            painter.drawEllipse(QPointF(x + 4, y + metrics.height() / 2),
                                3.4, 3.4)
            painter.setPen(QColor(theme.TEXT_DIM))
            painter.drawText(QRectF(x + 12, y, item_w, metrics.height()),
                             Qt.AlignmentFlag.AlignVCenter
                             | Qt.AlignmentFlag.AlignLeft, text)
            x += item_w

        if stats is None or badge_width < 40:
            return
        if self.width() - badge_width < x + 4:
            return  # legend and badges would collide

        lo, avg, hi = stats
        parts = [(f"MIN {lo:.0f}", theme.TEXT_FAINT),
                 (f"AVG {avg:.0f}", theme.TEXT_DIM),
                 (f"MAX {hi:.0f}", theme.TEXT)]
        right = self.width() - 4.0
        for text, color in reversed(parts):
            w = metrics.horizontalAdvance(text) + 16
            rect = QRectF(right - w, y - 1, w, metrics.height() + 4)
            painter.setPen(QPen(QColor(theme.BORDER), 1.0))
            painter.setBrush(QColor(theme.CARD_ALT))
            painter.drawRoundedRect(rect, 7, 7)
            painter.setPen(QColor(color))
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)
            right -= w + 5

    # ------------------------------------------------------------------ #
    def _draw_hover(self, painter: QPainter, plot: QRectF) -> None:
        if self._hover_x is None or not self._seen_data:
            return
        x = max(plot.left(), min(plot.right(), self._hover_x))
        if not plot.contains(QPointF(x, plot.center().y())):
            return
        # nearest sample index
        rel = (x - plot.left()) / max(1.0, plot.width())
        idx = int(round(rel * (self.history - 1)))
        idx = max(0, min(self.history - 1, idx))
        sx = plot.left() + plot.width() * (idx / max(1, self.history - 1))

        # crosshair
        pen = QPen(QColor(theme.rgba(theme.TEXT_DIM, 90)), 1.0, Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.drawLine(QPointF(sx, plot.top()), QPointF(sx, plot.bottom()))

        # tooltip
        lines: list[tuple[str, str]] = []
        for pos, (key, label) in enumerate(self._series_defs):
            vals = self._raw.get(key, [])
            v = vals[idx] if 0 <= idx < len(vals) else None
            if v is None:
                continue
            lines.append((self._color_for(pos), f"{label}: {v:.1f}{self.suffix}"))
        if not lines:
            return
        font = QFont("Segoe UI", 8)
        painter.setFont(font)
        fm = QFontMetrics(font)
        pad_x, pad_y = 8, 5
        line_h = fm.height() + 2
        w = max(fm.horizontalAdvance(t) for _, t in lines) + pad_x * 2 + 10
        h = line_h * len(lines) + pad_y * 2
        tx = sx + 10
        ty = plot.top() + 6
        if tx + w > plot.right():
            tx = sx - w - 10
        if ty + h > plot.bottom():
            ty = plot.bottom() - h
        rect = QRectF(tx, ty, w, h)
        painter.setPen(QPen(QColor(theme.BORDER), 1.0))
        painter.setBrush(QColor(theme.rgba(theme.CARD_ALT, 235)))
        painter.drawRoundedRect(rect, 6, 6)
        yy = ty + pad_y
        for color_hex, text in lines:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(color_hex))
            painter.drawEllipse(QPointF(tx + pad_x, yy + line_h / 2 - 1), 3, 3)
            painter.setPen(QColor(theme.TEXT))
            painter.drawText(QRectF(tx + pad_x + 10, yy, w - pad_x * 2 - 10, line_h),
                             Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, text)
            yy += line_h

    # ------------------------------------------------------------------ #
    def _color_for(self, position: int) -> str:
        colors = theme.series_colors()
        return colors[position % len(colors)]

    def _has_stats(self) -> bool:
        return self._stats(self._series_defs[0][0]) is not None

    def _stats(self, key: str) -> tuple[float, float, float] | None:
        window = [v for v in self._raw.get(key, []) if v is not None]
        if not window:
            return None
        return min(window), sum(window) / len(window), max(window)

    def _latest(self, key: str) -> float | None:
        window = self._raw.get(key, [])
        for value in reversed(window):
            if value is not None:
                return value
        return None

    # ------------------------------------------------------------------ #
    def _indexed_points(self, key: str, plot: QRectF
                        ) -> list[tuple[int, QPointF]]:
        """(index, position) of every non-gap sample of *key*."""
        display = self._display.get(key, [])
        n = len(display)
        out: list[tuple[int, QPointF]] = []
        scale = max(1.0, self._scale)
        for i, value in enumerate(display):
            if value is None:
                continue
            x = plot.left() + plot.width() * (i / max(1, n - 1))
            frac = max(0.0, min(1.0, value / scale))
            y = plot.bottom() - plot.height() * frac
            out.append((i, QPointF(x, y)))
        return out

    @staticmethod
    def _runs(indexed: list[tuple[int, QPointF]],
              expected_dx: float) -> list[list[QPointF]]:
        """Split into connected runs; wide horizontal jumps = packet gaps."""
        if not indexed:
            return []
        runs: list[list[QPointF]] = [[indexed[0][1]]]
        for k in range(1, len(indexed)):
            dx = indexed[k][1].x() - indexed[k - 1][1].x()
            if expected_dx > 0 and dx > expected_dx * 1.6:
                runs.append([indexed[k][1]])
            else:
                runs[-1].append(indexed[k][1])
        return runs

    @staticmethod
    def _spline(points: list[QPointF]) -> QPainterPath:
        """Catmull-Rom -> cubic Bezier smoothing.

        v1.4.0: control points are clamped inside each segment's value
        range so a sharp first sample (or a timeout gap) can never make
        the curve overshoot into a spike above/below the real data.
        """
        path = QPainterPath(points[0])
        if len(points) == 2:
            path.lineTo(points[1])
            return path
        for i in range(len(points) - 1):
            p0 = points[i - 1] if i > 0 else points[i]
            p1 = points[i]
            p2 = points[i + 1]
            p3 = points[i + 2] if i + 2 < len(points) else points[i + 1]
            c1 = QPointF(p1.x() + (p2.x() - p0.x()) / 6.0,
                         p1.y() + (p2.y() - p0.y()) / 6.0)
            c2 = QPointF(p2.x() - (p3.x() - p1.x()) / 6.0,
                         p2.y() - (p3.y() - p1.y()) / 6.0)
            # clamp y so the bezier stays inside the segment's range
            lo, hi = (p1.y(), p2.y()) if p1.y() <= p2.y() \
                else (p2.y(), p1.y())
            c1.setY(max(lo, min(hi, c1.y())))
            c2.setY(max(lo, min(hi, c2.y())))
            path.cubicTo(c1, c2, p2)
        return path

    def sizeHint(self) -> QSize:
        return QSize(600, 170)


def _alpha(color: QColor, alpha: int) -> QColor:
    c = QColor(color)
    c.setAlpha(alpha)
    return c
