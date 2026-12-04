"""Generate placeholder PNG assets using only numpy + stdlib."""
import struct
import zlib
import os

import numpy as np


def _png_chunk(ctype: bytes, data: bytes) -> bytes:
    c = ctype + data
    crc = zlib.crc32(c) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + c + struct.pack(">I", crc)


def save_png(path: str, pixels: np.ndarray) -> None:
    """Save RGBA numpy array (H, W, 4) uint8 as PNG."""
    h, w = pixels.shape[:2]
    raw = np.zeros((h, w * 4 + 1), dtype=np.uint8)
    raw[:, 1:] = pixels.reshape(h, w * 4)
    raw_bytes = raw.tobytes()

    sig = b"\x89PNG\r\n\x1a\n"
    ihdr = _png_chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
    idat = _png_chunk(b"IDAT", zlib.compress(raw_bytes, 9))
    iend = _png_chunk(b"IEND", b"")

    with open(path, "wb") as f:
        f.write(sig + ihdr + idat + iend)


def make_icon(path: str, size: int = 512) -> None:
    """App icon: mint-green rounded square with white 'F' shape."""
    px = np.zeros((size, size, 4), dtype=np.uint8)
    cy, cx = size // 2, size // 2
    r = int(size * 0.46)

    for y in range(size):
        for x in range(size):
            dy, dx = y - cy, x - cx
            if dy * dy + dx * dx <= r * r:
                px[y, x] = (51, 158, 133, 255)
            else:
                px[y, x] = (240, 248, 245, 255)

    bar_w = int(size * 0.10)
    bar_h = int(size * 0.50)
    top = cy - bar_h // 2
    left = cx - bar_w // 2
    px[top:top + bar_h, left:left + bar_w] = (255, 255, 255, 255)
    px[top:top + bar_w, left:left + int(size * 0.22)] = (255, 255, 255, 255)
    mid_y = top + bar_h // 2 - bar_w // 2
    px[mid_y:mid_y + bar_w, left:left + int(size * 0.18)] = (255, 255, 255, 255)

    save_png(path, px)


def make_presentation(path: str, w: int = 1024, h: int = 512) -> None:
    """Presentation image: gradient background with label area."""
    px = np.zeros((h, w, 4), dtype=np.uint8)
    for y in range(h):
        t = y / h
        r = int(80 + (94 - 80) * t)
        g = int(92 + (98 - 92) * t)
        b = int(88 + (96 - 88) * t)
        px[y, :] = (r, g, b, 255)

    card_x, card_y = 60, 80
    card_w, card_h = w - 120, h - 160
    px[card_y:card_y + card_h, card_x:card_x + card_w] = (255, 255, 255, 230)

    save_png(path, px)


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
    os.makedirs(out, exist_ok=True)
    make_icon(os.path.join(out, "icon.png"))
    make_presentation(os.path.join(out, "presentation.png"))
    print(f"Assets written to {out}")