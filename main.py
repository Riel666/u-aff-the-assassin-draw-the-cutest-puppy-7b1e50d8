#!/usr/bin/env python3
"""Draw one cute puppy with code, to /output/entry.png.

A cartoon puppy face: warm cream background with a soft radial vignette,
big round head, floppy ears, oversized glossy eyes, snout with a dark
nose, a small pink tongue, blush cheeks, little paws at the bottom and a
red bow. Everything is drawn with a small scanline rasterizer (circles,
ellipses, polygons, strokes) at 2x supersampling and downsampled for
smooth edges. Python 3 standard library only (math, os, struct, zlib);
no network, no extra files, deterministic. Draws at 800x800.
"""

import math
import os
import struct
import zlib

W = 800
H = 800
S = 2  # supersampling factor for smooth edges
BW = W * S
BH = H * S

# Palette.
CREAM = (255, 246, 229)      # background centre
VIGNETTE = (243, 222, 188)   # background corners
OUTLINE = (122, 74, 32)      # dark brown outline
FUR = (240, 193, 132)        # golden-tan fur
FUR_LIGHT = (247, 210, 160)  # light fur (tuft)
EAR = (166, 106, 51)         # floppy ears
EAR_INNER = (196, 138, 78)   # inner ear
MUZZLE = (253, 235, 208)     # cream muzzle
MUZZLE_EDGE = (216, 154, 85)  # muzzle outline
DARK = (58, 36, 21)          # nose / pupils
IRIS = (91, 58, 30)          # eye iris
MOUTH = (90, 55, 30)         # mouth lines
TONGUE = (242, 139, 139)     # tongue
TONGUE_EDGE = (214, 110, 110)
BLUSH = (246, 165, 160)      # cheeks
BOW = (232, 84, 84)  # soft coral-red bow
HEART = (244, 170, 165)      # background hearts
WHITE = (255, 255, 255)

buf = bytearray(BW * BH * 3)
buf[:] = bytes(CREAM) * (BW * BH)


def _span(y, x0, x1, color):
    """Fill one buffer row span [x0, x1) with a solid colour."""
    if y < 0 or y >= BH:
        return
    x0 = max(0, x0)
    x1 = min(BW, x1)
    if x1 <= x0:
        return
    n = x1 - x0
    buf[y * BW * 3 + x0 * 3: y * BW * 3 + x1 * 3] = bytes(color) * n


def fill_circle(cx, cy, r, color):
    """Filled circle; centre and radius in canvas coordinates."""
    cx2, cy2, r2 = cx * S, cy * S, r * S
    y0 = int(math.ceil(cy2 - r2))
    y1 = int(math.floor(cy2 + r2))
    for y in range(y0, y1 + 1):
        dy = y + 0.5 - cy2
        dx2 = r2 * r2 - dy * dy
        if dx2 < 0:
            continue
        dx = math.sqrt(dx2)
        _span(y, int(math.ceil(cx2 - dx)), int(math.floor(cx2 + dx)) + 1, color)


def fill_ellipse(cx, cy, rx, ry, color):
    """Filled axis-aligned ellipse; centre and radii in canvas coords."""
    cx2, cy2, rx2, ry2 = cx * S, cy * S, rx * S, ry * S
    y0 = int(math.ceil(cy2 - ry2))
    y1 = int(math.floor(cy2 + ry2))
    for y in range(y0, y1 + 1):
        dy = (y + 0.5 - cy2) / ry2
        dx2 = 1.0 - dy * dy
        if dx2 < 0:
            continue
        dx = rx2 * math.sqrt(dx2)
        _span(y, int(math.ceil(cx2 - dx)), int(math.floor(cx2 + dx)) + 1, color)


def fill_polygon(points, color):
    """Scanline fill; points are (x, y) canvas coordinates."""
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    y0 = int(math.ceil(min(ys)))
    y1 = int(math.floor(max(ys)))
    n = len(pts)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                xs.append(x1 + (yc - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, int(math.ceil(xs[i])), int(math.floor(xs[i + 1])) + 1, color)


def rotated_ellipse_points(cx, cy, rx, ry, angle_deg, steps=40):
    """Outline points of a rotated ellipse, in canvas coordinates."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    return pts


def stroke(points, width, color):
    """Thick polyline drawn as a chain of small filled circles."""
    r = width / 2.0
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        length = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(length * S))
        for i in range(steps + 1):
            t = i / steps
            fill_circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, color)


def heart(cx, cy, s, color):
    """Small heart from two circles and a triangle."""
    fill_circle(cx - s * 0.32, cy - s * 0.18, s * 0.36, color)
    fill_circle(cx + s * 0.32, cy - s * 0.18, s * 0.36, color)
    fill_polygon([(cx - s * 0.62, cy - s * 0.05), (cx + s * 0.62, cy - s * 0.05),
                  (cx, cy + s * 0.75)], color)


def lerp(c1, c2, t):
    return tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))


def draw():
    # Soft radial vignette: concentric circles, darkest at the corners.
    for i in range(28, -1, -1):
        r = 300 + i * 10
        fill_circle(400, 400, r, lerp(CREAM, VIGNETTE, i / 28.0))

    # Little hearts floating in the background.
    heart(95, 105, 17, HEART)
    heart(708, 112, 14, HEART)
    heart(718, 692, 16, HEART)
    heart(88, 700, 13, HEART)

    # Floppy ears (behind the head).
    for cx, angle in ((195, -18), (605, 18)):
        fill_polygon(rotated_ellipse_points(cx, 395, 78, 162, angle), OUTLINE)
        fill_polygon(rotated_ellipse_points(cx, 395, 70, 153, angle), EAR)
        fill_polygon(rotated_ellipse_points(cx, 405, 38, 105, angle), EAR_INNER)

    # Big round head.
    fill_circle(400, 400, 244, OUTLINE)
    fill_circle(400, 400, 235, FUR)

    # Forehead tuft.
    fill_polygon([(366, 186), (378, 146), (392, 178), (406, 144),
                  (420, 178), (434, 184)], FUR_LIGHT)

    # Red bow on top of the head.
    fill_polygon([(525, 170), (468, 138), (470, 196)], BOW)
    fill_polygon([(525, 170), (582, 138), (580, 196)], BOW)
    fill_circle(525, 170, 15, BOW)
    fill_circle(518, 162, 4, WHITE)

    # Oversized glossy eyes.
    for cx in (315, 485):
        fill_ellipse(cx, 362, 54, 60, WHITE)
        fill_circle(cx, 366, 36, IRIS)
        fill_circle(cx, 366, 21, DARK)
        fill_circle(cx - 15, 346, 13, WHITE)
        fill_circle(cx + 15, 382, 6, WHITE)

    # Blush cheeks.
    fill_ellipse(262, 482, 36, 21, BLUSH)
    fill_ellipse(538, 482, 36, 21, BLUSH)

    # Muzzle, nose, mouth, tongue.
    fill_ellipse(400, 482, 116, 80, MUZZLE_EDGE)
    fill_ellipse(400, 482, 108, 73, MUZZLE)
    fill_ellipse(400, 446, 34, 24, DARK)
    fill_ellipse(389, 437, 9, 5, WHITE)
    stroke([(400, 470), (385, 492), (365, 498)], 5, MOUTH)
    stroke([(400, 470), (415, 492), (435, 498)], 5, MOUTH)
    fill_ellipse(400, 520, 30, 33, TONGUE_EDGE)
    fill_ellipse(400, 520, 27, 30, TONGUE)
    stroke([(400, 498), (400, 542)], 3, TONGUE_EDGE)

    # Little paws at the bottom of the face.
    for cx in (295, 505):
        fill_ellipse(cx, 622, 78, 44, OUTLINE)
        fill_ellipse(cx, 622, 71, 38, FUR)
        stroke([(cx - 22, 600), (cx - 22, 632)], 4, MOUTH)
        stroke([(cx + 22, 600), (cx + 22, 632)], 4, MOUTH)


def downsample():
    """Average each 2x2 supersampled block down to one pixel."""
    out = bytearray(W * H * 3)
    b = buf
    for y in range(H):
        y0 = 2 * y
        for x in range(W):
            x0 = 2 * x
            i00 = (y0 * BW + x0) * 3
            i01 = i00 + 3
            i10 = ((y0 + 1) * BW + x0) * 3
            i11 = i10 + 3
            o = (y * W + x) * 3
            out[o] = (b[i00] + b[i01] + b[i10] + b[i11]) >> 2
            out[o + 1] = (b[i00 + 1] + b[i01 + 1] + b[i10 + 1] + b[i11 + 1]) >> 2
            out[o + 2] = (b[i00 + 2] + b[i01 + 2] + b[i10 + 2] + b[i11 + 2]) >> 2
    return out


def write_png(path, rgb, w, h):
    """Minimal PNG encoder: 8-bit RGB, no filter, zlib level 9."""
    raw = b"".join(b"\x00" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    rgb = downsample()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), rgb, W, H)


if __name__ == "__main__":
    main()
