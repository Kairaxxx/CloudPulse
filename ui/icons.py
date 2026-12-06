"""Vector icons painted at runtime + the shipped CloudPulse app icon.

Tab/UI glyphs are all drawn with QPainter so colours follow the live
accent.  The *application* emblem (window, taskbar, tray, titlebar) ships
as binary assets in ``assets/cloudpulse.ico`` / ``assets/cloudpulse.png``
(regenerate them with ``tools/gen_icon.py``); when those files are absent
the module falls back to painting the same mark in memory, so the app
still starts from a bare source checkout.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap, QRadialGradient

# cache: (kind, colour, size) -> QPixmap
_cache: dict[tuple[str, str, int], QPixmap] = {}
_pixmap_cache: dict[int, tuple[tuple, QPixmap]] = {}
_asset_icon_cache: dict[str, QIcon] = {}


def _asset_dirs() -> list[Path]:
    """Where the shipped icon assets may live (source tree or next to exe)."""
    dirs = [Path(__file__).resolve().parent.parent / "assets"]
    if getattr(sys, "frozen", False):  # PyInstaller: assets sit beside the exe
        dirs.append(Path(sys.executable).resolve().parent / "assets")
    return dirs


def _asset(name: str) -> Path | None:
    for base in _asset_dirs():
        candidate = base / name
        if candidate.is_file():
            return candidate
    return None




def _paint(size: int, draw) -> QPixmap:
    dpr = 2.0  # render at 2x for crispness on high-DPI screens
    pm = QPixmap(int(size * dpr), int(size * dpr))
    pm.setDevicePixelRatio(dpr)
    pm.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pm)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
    try:
        draw(painter, size)
    finally:
        painter.end()
    return pm


def icon(kind: str, size: int = 22, color: str = "#9AA3B8") -> QPixmap:
    key = (kind, color, size)
    if key in _cache:
        return _cache[key]
    drawer = _DRAWERS.get(kind, _drawer_dot)
    pm = _paint(size, lambda p, s: drawer(p, s, color))
    _cache[key] = pm
    return pm


def qicon(kind: str, size: int = 22, color: str = "#9AA3B8") -> QIcon:
    return QIcon(icon(kind, size, color))


# --------------------------------------------------------------------------- #
# drawers: fn(painter, size, color)
# --------------------------------------------------------------------------- #
def _pen(color: str, width: float) -> QPen:
    pen = QPen(QColor(color))
    pen.setWidthF(width)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return pen


def _drawer_dot(p: QPainter, s: int, color: str) -> None:
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    p.drawEllipse(QRectF(s * 0.3, s * 0.3, s * 0.4, s * 0.4))


def draw_logo(p: QPainter, s: int, color: str = "#7B8CDE",
              knock: str = "#13161F") -> None:
    """Symmetric cloud silhouette with a pulse line knocked through it.

    The shape spans x 0.16..0.84 and y 0.27..0.74 - neatly centred with
    generous safe margins so it is never clipped at 16 px or 256 px.
    """
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    path = QPainterPath()
    # base slab first, then the three humps on top of it
    path.addRoundedRect(QRectF(s * 0.16, s * 0.50, s * 0.68, s * 0.24),
                        s * 0.12, s * 0.12)
    path.addEllipse(QRectF(s * 0.17, s * 0.42, s * 0.31, s * 0.31))   # left
    path.addEllipse(QRectF(s * 0.30, s * 0.27, s * 0.40, s * 0.40))   # top
    path.addEllipse(QRectF(s * 0.52, s * 0.42, s * 0.31, s * 0.31))   # right
    p.drawPath(path)

    # pulse line - horizontally centred, kept inside the cloud. Below
    # ~20 px the zigzag would just be antialiased noise, so tiny icons
    # keep the clean cloud silhouette instead.
    if s > 20:
        pen = _pen(knock, max(1.4, s * 0.058))
        p.setPen(pen)
        pulse = QPainterPath(QPointF(s * 0.24, s * 0.60))
        pulse.lineTo(QPointF(s * 0.40, s * 0.60))
        pulse.lineTo(QPointF(s * 0.46, s * 0.48))
        pulse.lineTo(QPointF(s * 0.54, s * 0.68))
        pulse.lineTo(QPointF(s * 0.60, s * 0.60))
        pulse.lineTo(QPointF(s * 0.76, s * 0.60))
        p.drawPath(pulse)


def _drawer_dashboard(p: QPainter, s: int, color: str) -> None:
    """Speedometer gauge with tick marks — the Boost tab."""
    rect = QRectF(s * 0.14, s * 0.16, s * 0.72, s * 0.72)
    pen = _pen(color, max(1.7, s * 0.085))
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawArc(rect, int(165 * 16), int(210 * 16))
    # graduation ticks around the scale
    cx, cy = rect.center().x(), rect.center().y()
    r_out = rect.width() * 0.5
    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        ang = math.radians(165 + 210 * frac)
        p.drawLine(QPointF(cx + (r_out - s * 0.02) * math.cos(ang),
                           cy + (r_out - s * 0.02) * math.sin(ang)),
                   QPointF(cx + (r_out - s * 0.12) * math.cos(ang),
                           cy + (r_out - s * 0.12) * math.sin(ang)))
    # needle
    angle = math.radians(165 + 210 * 0.66)
    r = rect.width() * 0.32
    p.drawLine(QPointF(cx, cy),
               QPointF(cx + r * math.cos(angle), cy + r * math.sin(angle)))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    p.drawEllipse(QPointF(cx, cy), s * 0.065, s * 0.065)


def _drawer_telemetry(p: QPainter, s: int, color: str) -> None:
    """Monitor screen with a heartbeat line — the Monitor tab."""
    pen = _pen(color, max(1.5, s * 0.072))
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawRoundedRect(QRectF(s * 0.09, s * 0.17, s * 0.82, s * 0.60),
                      s * 0.13, s * 0.13)
    path = QPainterPath(QPointF(s * 0.20, s * 0.49))
    path.lineTo(QPointF(s * 0.33, s * 0.49))
    path.lineTo(QPointF(s * 0.41, s * 0.31))
    path.lineTo(QPointF(s * 0.53, s * 0.67))
    path.lineTo(QPointF(s * 0.61, s * 0.49))
    path.lineTo(QPointF(s * 0.80, s * 0.49))
    p.drawPath(path)
    # stand
    p.drawLine(QPointF(s * 0.36, s * 0.86), QPointF(s * 0.64, s * 0.86))


def _drawer_radar(p: QPainter, s: int, color: str) -> None:
    """Radar rings + sweep."""
    p.setBrush(Qt.BrushStyle.NoBrush)
    pen = _pen(color, max(1.5, s * 0.07))
    p.setPen(pen)
    c = QPointF(s * 0.5, s * 0.5)
    p.drawEllipse(c, s * 0.16, s * 0.16)
    p.drawEllipse(c, s * 0.31, s * 0.31)
    p.drawEllipse(c, s * 0.45, s * 0.45)
    p.drawLine(c, QPointF(s * 0.80, s * 0.24))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    p.drawEllipse(QPointF(s * 0.68, s * 0.33), s * 0.07, s * 0.07)


def _drawer_settings(p: QPainter, s: int, color: str) -> None:
    """Two sliders glyph."""
    pen = _pen(color, max(1.7, s * 0.08))
    p.setPen(pen)
    p.drawLine(QPointF(s * 0.14, s * 0.35), QPointF(s * 0.86, s * 0.35))
    p.drawLine(QPointF(s * 0.14, s * 0.66), QPointF(s * 0.86, s * 0.66))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    p.drawEllipse(QPointF(s * 0.36, s * 0.35), s * 0.11, s * 0.11)
    p.drawEllipse(QPointF(s * 0.64, s * 0.66), s * 0.11, s * 0.11)
    # knock out knob centres for contrast
    p.setBrush(QColor("#13161F"))
    p.drawEllipse(QPointF(s * 0.36, s * 0.35), s * 0.045, s * 0.045)
    p.drawEllipse(QPointF(s * 0.64, s * 0.66), s * 0.045, s * 0.045)


def _drawer_lock(p: QPainter, s: int, color: str) -> None:
    p.setBrush(Qt.BrushStyle.NoBrush)
    pen = _pen(color, max(1.6, s * 0.08))
    p.setPen(pen)
    body = QRectF(s * 0.24, s * 0.46, s * 0.52, s * 0.40)
    p.drawRoundedRect(body, s * 0.07, s * 0.07)
    shackle = QPainterPath(QPointF(s * 0.34, s * 0.46))
    shackle.arcTo(QRectF(s * 0.34, s * 0.22, s * 0.32, s * 0.40), 180, -180)
    p.drawPath(shackle)


def _drawer_shield(p: QPainter, s: int, color: str) -> None:
    p.setBrush(Qt.BrushStyle.NoBrush)
    pen = _pen(color, max(1.6, s * 0.08))
    p.setPen(pen)
    path = QPainterPath(QPointF(s * 0.5, s * 0.12))
    path.lineTo(QPointF(s * 0.84, s * 0.26))
    path.lineTo(QPointF(s * 0.84, s * 0.54))
    path.cubicTo(QPointF(s * 0.84, s * 0.76), QPointF(s * 0.66, s * 0.86),
                 QPointF(s * 0.5, s * 0.92))
    path.cubicTo(QPointF(s * 0.34, s * 0.86), QPointF(s * 0.16, s * 0.76),
                 QPointF(s * 0.16, s * 0.54))
    path.lineTo(QPointF(s * 0.16, s * 0.26))
    path.closeSubpath()
    p.drawPath(path)


def _drawer_play(p: QPainter, s: int, color: str) -> None:
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    path = QPainterPath(QPointF(s * 0.34, s * 0.24))
    path.lineTo(QPointF(s * 0.78, s * 0.5))
    path.lineTo(QPointF(s * 0.34, s * 0.76))
    path.closeSubpath()
    p.drawPath(path)


def _drawer_stop(p: QPainter, s: int, color: str) -> None:
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    p.drawRoundedRect(QRectF(s * 0.30, s * 0.30, s * 0.40, s * 0.40),
                      s * 0.06, s * 0.06)


def _drawer_plus(p: QPainter, s: int, color: str) -> None:
    pen = _pen(color, max(1.8, s * 0.09))
    p.setPen(pen)
    mid = s * 0.5
    p.drawLine(QPointF(s * 0.22, mid), QPointF(s * 0.78, mid))
    p.drawLine(QPointF(mid, s * 0.22), QPointF(mid, s * 0.78))


def _drawer_globe(p: QPainter, s: int, color: str) -> None:
    """Globe (meridian + equator + latitudes) — the Network tab."""
    pen = _pen(color, max(1.4, s * 0.062))
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    r = s * 0.37
    cx, cy = s * 0.5, s * 0.5
    centre = QPointF(cx, cy)
    p.drawEllipse(centre, r, r)                       # horizon
    p.drawEllipse(centre, r * 0.42, r)                # meridian
    p.drawLine(QPointF(cx - r, cy), QPointF(cx + r, cy))  # equator
    for dy in (-r * 0.52, r * 0.52):                  # tropics
        half = math.sqrt(max(0.0, r * r - dy * dy))
        p.drawLine(QPointF(cx - half, cy + dy), QPointF(cx + half, cy + dy))


def _drawer_wrench(p: QPainter, s: int, color: str) -> None:
    """Double-ended spanner (ring + open jaw) — the Toolbox tab."""
    pen = _pen(color, max(1.6, s * 0.078))
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    # handle
    p.drawLine(QPointF(s * 0.34, s * 0.66), QPointF(s * 0.62, s * 0.38))
    # open jaw, gap facing up-right (away from the handle)
    jaw = QRectF(s * 0.56, s * 0.13, s * 0.35, s * 0.35)
    p.drawArc(jaw, int(345 * 16), int(300 * 16))
    # closed ring end
    ring = QRectF(s * 0.14, s * 0.52, s * 0.32, s * 0.32)
    p.drawEllipse(ring.center(), s * 0.16, s * 0.16)


def _drawer_gamepad(p: QPainter, s: int, color: str) -> None:
    """Gamepad silhouette with a D-pad and two buttons — the Games tab."""
    pen = _pen(color, max(1.5, s * 0.070))
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawRoundedRect(QRectF(s * 0.09, s * 0.29, s * 0.82, s * 0.46),
                      s * 0.21, s * 0.21)
    # D-pad
    p.drawLine(QPointF(s * 0.30, s * 0.44), QPointF(s * 0.30, s * 0.61))
    p.drawLine(QPointF(s * 0.215, s * 0.525), QPointF(s * 0.385, s * 0.525))
    # action buttons
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    p.drawEllipse(QPointF(s * 0.66, s * 0.45), s * 0.048, s * 0.048)
    p.drawEllipse(QPointF(s * 0.76, s * 0.58), s * 0.048, s * 0.048)


def _drawer_health(p: QPainter, s: int, color: str) -> None:
    """Heart outline with a pulse trace — Health & Benchmark tab."""
    pen = _pen(color, max(1.5, s * 0.072))
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    heart = QPainterPath(QPointF(s * 0.50, s * 0.82))
    heart.cubicTo(QPointF(s * 0.14, s * 0.58), QPointF(s * 0.16, s * 0.20),
                  QPointF(s * 0.36, s * 0.20))
    heart.cubicTo(QPointF(s * 0.46, s * 0.20), QPointF(s * 0.50, s * 0.30),
                  QPointF(s * 0.50, s * 0.37))
    heart.cubicTo(QPointF(s * 0.50, s * 0.30), QPointF(s * 0.54, s * 0.20),
                  QPointF(s * 0.64, s * 0.20))
    heart.cubicTo(QPointF(s * 0.84, s * 0.20), QPointF(s * 0.86, s * 0.58),
                  QPointF(s * 0.50, s * 0.82))
    heart.closeSubpath()
    p.drawPath(heart)
    pulse = QPainterPath(QPointF(s * 0.27, s * 0.50))
    pulse.lineTo(QPointF(s * 0.40, s * 0.50))
    pulse.lineTo(QPointF(s * 0.46, s * 0.40))
    pulse.lineTo(QPointF(s * 0.55, s * 0.62))
    pulse.lineTo(QPointF(s * 0.61, s * 0.50))
    pulse.lineTo(QPointF(s * 0.74, s * 0.50))
    p.drawPath(pulse)


def _drawer_drivers(p: QPainter, s: int, color: str) -> None:
    """Microchip with a download arrow - the Drivers tab."""
    pen = _pen(color, max(1.5, s * 0.07))
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawRoundedRect(QRectF(s * 0.22, s * 0.22, s * 0.56, s * 0.56),
                      s * 0.12, s * 0.12)
    for t in (0.36, 0.50, 0.64):
        p.drawLine(QPointF(s * t, s * 0.10), QPointF(s * t, s * 0.22))
        p.drawLine(QPointF(s * t, s * 0.78), QPointF(s * t, s * 0.90))
        p.drawLine(QPointF(s * 0.10, s * t), QPointF(s * 0.22, s * t))
        p.drawLine(QPointF(s * 0.78, s * t), QPointF(s * 0.90, s * t))
    p.drawLine(QPointF(s * 0.50, s * 0.33), QPointF(s * 0.50, s * 0.56))
    p.drawLine(QPointF(s * 0.40, s * 0.46), QPointF(s * 0.50, s * 0.57))
    p.drawLine(QPointF(s * 0.60, s * 0.46), QPointF(s * 0.50, s * 0.57))
    p.drawLine(QPointF(s * 0.40, s * 0.66), QPointF(s * 0.60, s * 0.66))


def _drawer_sparkle(p: QPainter, s: int, color: str) -> None:
    """Four-point sparkle + satellite star — the Updates tab."""
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    cx, cy = s * 0.47, s * 0.52
    reach, waist = s * 0.40, s * 0.115
    path = QPainterPath()
    path.moveTo(cx, cy - reach)
    path.cubicTo(cx + waist, cy - waist, cx + waist, cy - waist,
                 cx + reach, cy)
    path.cubicTo(cx + waist, cy + waist, cx + waist, cy + waist,
                 cx, cy + reach)
    path.cubicTo(cx - waist, cy + waist, cx - waist, cy + waist,
                 cx - reach, cy)
    path.cubicTo(cx - waist, cy - waist, cx - waist, cy - waist,
                 cx, cy - reach)
    path.closeSubpath()
    p.drawPath(path)
    # small companion star, top-right
    sx, sy, sr = s * 0.80, s * 0.20, s * 0.10
    tiny = QPainterPath()
    tiny.moveTo(sx, sy - sr)
    tiny.cubicTo(sx + sr * 0.3, sy - sr * 0.3, sx + sr * 0.3, sy - sr * 0.3,
                 sx + sr, sy)
    tiny.cubicTo(sx + sr * 0.3, sy + sr * 0.3, sx + sr * 0.3, sy + sr * 0.3,
                 sx, sy + sr)
    tiny.cubicTo(sx - sr * 0.3, sy + sr * 0.3, sx - sr * 0.3, sy + sr * 0.3,
                 sx - sr, sy)
    tiny.cubicTo(sx - sr * 0.3, sy - sr * 0.3, sx - sr * 0.3, sy - sr * 0.3,
                 sx, sy - sr)
    tiny.closeSubpath()
    p.drawPath(tiny)


_DRAWERS = {
    "logo": lambda p, s, c: draw_logo(p, s, c),
    "dashboard": _drawer_dashboard,
    "telemetry": _drawer_telemetry,
    "radar": _drawer_radar,
    "globe": _drawer_globe,
    "wrench": _drawer_wrench,
    "sparkle": _drawer_sparkle,
    "gamepad": _drawer_gamepad,
    "health": _drawer_health,
    "drivers": _drawer_drivers,
    "settings": _drawer_settings,
    "lock": _drawer_lock,
    "shield": _drawer_shield,
    "play": _drawer_play,
    "stop": _drawer_stop,
    "plus": _drawer_plus,
    "network": _drawer_globe,     # network tweaks read better as a globe
    "power": _drawer_dashboard,
    "ram": _drawer_telemetry,
    "toolbox": _drawer_wrench,
    "updates": _drawer_sparkle,
    "games": _drawer_gamepad,
    "heart": _drawer_health,
}


def _painted_tile(size: int) -> QPixmap:
    """Rounded dark-violet badge with the centred cloud (asset fallback)."""
    from ui import theme  # local: avoids an import cycle at module load

    dpr = 2.0
    pm = QPixmap(int(size * dpr), int(size * dpr))
    pm.setDevicePixelRatio(dpr)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    p.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(theme.darken(theme.accent(), 0.62)))
    p.drawRoundedRect(QRectF(0, 0, size, size), size * 0.24, size * 0.24)
    draw_logo(p, size, "#FFFFFF", theme.darken(theme.accent(), 0.72))
    p.end()
    return pm


def app_pixmap(size: int = 24) -> QPixmap:
    """Brand tile at *size* logical pixels (asset PNG when available)."""
    cache_entry = _pixmap_cache.get(size)
    if cache_entry is not None:
        return cache_entry[1]
    png = _asset("cloudpulse.png")
    pm: QPixmap | None = None
    if png is not None:
        src = QPixmap(str(png))
        if not src.isNull():
            dpr = 2.0
            target = max(1, int(size * dpr))
            pm = src.scaled(target, target,
                            Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation)
            pm.setDevicePixelRatio(dpr)
    if pm is None:
        pm = _painted_tile(size)
    _pixmap_cache[size] = ((size, png), pm)
    return pm


def _asset_icon() -> QIcon | None:
    """The shipped ``assets/cloudpulse.ico`` (all sizes), or None."""
    ico = _asset("cloudpulse.ico")
    if ico is None:
        return None
    cached = _asset_icon_cache.get(str(ico))
    if cached is not None:
        return cached
    icon = QIcon(str(ico))
    if icon.isNull():
        return None
    _asset_icon_cache[str(ico)] = icon
    return icon


def app_icon(size: int = 64) -> QIcon:
    """Window / taskbar / tray icon.

    Prefers the shipped ``assets/cloudpulse.ico`` (16-256 px layers) and
    falls back to painting the same cloud+pulse tile in memory.
    """
    asset = _asset_icon()
    if asset is not None:
        return asset

    out = QIcon()
    base = _painted_tile(size)
    for px in (16, 24, 32, 48, 64, 128, 256):
        out.addPixmap(base.scaled(px, px,
                                  Qt.AspectRatioMode.KeepAspectRatio,
                                  Qt.TransformationMode.SmoothTransformation))
    return out
