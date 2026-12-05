#!/usr/bin/env python3
"""Generate the CloudPulse application icon assets.

Outputs
-------
``assets/cloudpulse.png``   256x256 RGBA brand tile
``assets/cloudpulse.ico``   multi-resolution icon (16/32/48/64/128 BMP + 256 PNG)

The mark is identical to what ``ui/icons.py`` paints at runtime: a dark
rounded tile carrying the violet cloud silhouette with the pulse line
knocked through it.  Run with::

    .\\venv\\Scripts\\python.exe tools\\gen_icon.py
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PyQt6.QtCore import QBuffer, QByteArray, QIODevice, QRectF, Qt  # noqa: E402
from PyQt6.QtGui import QColor, QImage, QPainter  # noqa: E402

ICO_SIZES = (16, 32, 48, 64, 128, 256)
MASTER = 1024


def render_master() -> QImage:
    """1024px RGBA master of the brand tile.

    A crisp rounded dark-violet badge with the centred white cloud and a
    pulse line knocked through it. The cloud keeps ~18% safe margins, so
    nothing is ever clipped at 16-256 px.
    """
    from PyQt6.QtCore import QPointF  # local: keeps module imports lean
    from PyQt6.QtGui import QLinearGradient

    from ui import icons, theme

    image = QImage(MASTER, MASTER, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
    painter.setPen(Qt.PenStyle.NoPen)

    tile = QRectF(0, 0, MASTER, MASTER)
    gradient = QLinearGradient(QPointF(0, 0), QPointF(0, MASTER))
    gradient.setColorAt(0.0, QColor(theme.darken(theme.accent(), 0.45)))
    gradient.setColorAt(1.0, QColor(theme.darken(theme.accent(), 0.80)))
    painter.setBrush(gradient)
    painter.drawRoundedRect(tile, MASTER * 0.24, MASTER * 0.24)

    # white cloud + pulse knocked in the deep badge colour
    icons.draw_logo(painter, MASTER, "#FFFFFF",
                    theme.darken(theme.accent(), 0.72))
    painter.end()
    return image


def scaled(master: QImage, size: int) -> QImage:
    return master.scaled(size, size, Qt.AspectRatioMode.IgnoreAspectRatio,
                         Qt.TransformationMode.SmoothTransformation)


def png_bytes(image: QImage) -> bytes:
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    image.save(buffer, "PNG")
    return bytes(buffer.data())


def bmp_entry(image: QImage) -> bytes:
    """32-bit BMP icon payload (XOR bitmap + AND mask), rows bottom-up."""
    size = image.width()
    header = struct.pack("<IiiHHIIiiII", 40, size, size * 2, 1, 32, 0,
                         size * 4 * size, 0, 0, 0, 0)
    xor = bytearray()
    for y in range(size - 1, -1, -1):
        for x in range(size):
            c = image.pixelColor(x, y)
            xor += bytes((c.blue(), c.green(), c.red(), c.alpha()))
    mask_row = ((size + 31) // 32) * 4
    mask = bytes(mask_row * size)  # all-zero = fully opaque
    return header + bytes(xor) + mask


def write_ico(path: Path, images: dict[int, QImage]) -> None:
    entries = []
    payloads = []
    offset = 6 + 16 * len(images)
    for size in sorted(images):
        image = images[size]
        payload = png_bytes(image) if size >= 256 else bmp_entry(image)
        dim = 0 if size >= 256 else size
        entries.append(struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32,
                                   len(payload), offset))
        payloads.append(payload)
        offset += len(payload)
    data = struct.pack("<HHH", 0, 1, len(entries))
    data += b"".join(entries) + b"".join(payloads)
    path.write_bytes(data)


def main() -> int:
    master = render_master()
    assets = ROOT / "assets"
    assets.mkdir(parents=True, exist_ok=True)

    png_path = assets / "cloudpulse.png"
    if not scaled(master, 256).save(str(png_path), "PNG"):
        raise SystemExit(f"could not write {png_path}")

    ico_path = assets / "cloudpulse.ico"
    write_ico(ico_path, {size: scaled(master, size) for size in ICO_SIZES})

    print(f"wrote {png_path} ({png_path.stat().st_size} bytes)")
    print(f"wrote {ico_path} ({ico_path.stat().st_size} bytes, "
          f"sizes {', '.join(map(str, ICO_SIZES))})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
