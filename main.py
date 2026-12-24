"""One Image: Grandpa Napping Through His Own Birthday Surprise"""

import math
import os
import struct
import zlib

W, H = 1024, 1024
pixels = bytearray(W * H * 3)

# Palette
C_BG = (253, 246, 226)
C_WALL_STRIPE = (248, 238, 212)
C_FLOOR_DARK = (180, 120, 75)
C_FLOOR_LIGHT = (200, 138, 82)
C_RUG_TEAL = (74, 144, 158)
C_RUG_RUST = (192, 85, 60)
C_RUG_GOLD = (244, 196, 48)
C_INK = (36, 28, 24)

C_CHAIR = (128, 45, 59)
C_CARDIGAN = (212, 160, 48)
C_BLANKET_RED = (192, 57, 43)
C_BLANKET_BLUE = (41, 128, 185)
C_SKIN = (255, 218, 185)
C_HAIR = (235, 240, 245)
C_GLASSES = (140, 120, 80)

C_GRANDMA = (232, 120, 140)
C_PARENT = (46, 117, 89)
C_KID1 = (155, 89, 182)
C_KID2 = (52, 152, 219)
C_CAKE = (245, 245, 245)
C_FROST = (255, 182, 193)
C_FLAME = (255, 165, 0)

C_RED = (224, 83, 69)
C_YELLOW = (244, 196, 48)
C_TEAL = (74, 144, 158)
C_CORAL = (235, 130, 100)
C_LAMP = (255, 229, 180)
C_CAT = (222, 140, 60)


def set_pixel(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        idx = (y * W + x) * 3
        pixels[idx] = color[0]
        pixels[idx + 1] = color[1]
        pixels[idx + 2] = color[2]


def draw_rect(x1, y1, x2, y2, color):
    x_min, x_max = max(0, min(x1, x2)), min(W, max(x1, x2))
    y_min, y_max = max(0, min(y1, y2)), min(H, max(y1, y2))
    for y in range(y_min, y_max):
        row = y * W * 3
        for x in range(x_min, x_max):
            idx = row + x * 3
            pixels[idx] = color[0]
            pixels[idx + 1] = color[1]
            pixels[idx + 2] = color[2]


def draw_circle(cx, cy, r, color):
    r = int(r)
    y_min, y_max = max(0, cy - r), min(H, cy + r + 1)
    for y in range(y_min, y_max):
        dy = y - cy
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        x_min, x_max = max(0, cx - dx), min(W, cx + dx + 1)
        row = y * W * 3
        for x in range(x_min, x_max):
            idx = row + x * 3
            pixels[idx] = color[0]
            pixels[idx + 1] = color[1]
            pixels[idx + 2] = color[2]


def draw_ellipse(cx, cy, rx, ry, color):
    rx, ry = int(rx), int(ry)
    y_min, y_max = max(0, cy - ry), min(H, cy + ry + 1)
    for y in range(y_min, y_max):
        dy = y - cy
        dx = (
            int(rx * math.sqrt(max(0.0, 1.0 - (dy * dy) / (ry * ry))))
            if ry > 0
            else rx
        )
        x_min, x_max = max(0, cx - dx), min(W, cx + dx + 1)
        row = y * W * 3
        for x in range(x_min, x_max):
            idx = row + x * 3
            pixels[idx] = color[0]
            pixels[idx + 1] = color[1]
            pixels[idx + 2] = color[2]


def draw_polygon(pts, color):
    if not pts:
        return
    min_y, max_y = (
        max(0, min(p[1] for p in pts)),
        min(H, max(p[1] for p in pts) + 1),
    )
    n = len(pts)
    for y in range(min_y, max_y):
        nodes = []
        for i in range(n):
            p1, p2 = pts[i], pts[(i + 1) % n]
            if (p1[1] <= y < p2[1]) or (p2[1] <= y < p1[1]):
                if p1[1] != p2[1]:
                    nodes.append(
                        p1[0] + (y - p1[1]) * (p2[0] - p1[0]) / (p2[1] - p1[1])
                    )
        nodes.sort()
        row = y * W * 3
        for i in range(0, len(nodes) - 1, 2):
            x_start = max(0, int(math.ceil(nodes[i])))
            x_end = min(W, int(math.floor(nodes[i + 1])) + 1)
            for x in range(x_start, x_end):
                idx = row + x * 3
                pixels[idx] = color[0]
                pixels[idx + 1] = color[1]
                pixels[idx + 2] = color[2]


def draw_line(x0, y0, x1, y1, color, thick=1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx - dy
    while True:
        if thick <= 1:
            set_pixel(x0, y0, color)
        else:
            draw_circle(x0, y0, thick // 2, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err, x0 = err - dy, x0 + sx
        if e2 < dx:
            err, y0 = err + dx, y0 + sy


# Correct Ink Wrapper Helpers (Draw Outline FIRST, Fill ON TOP)
def ink_circle(cx, cy, r, col, t=3):
    draw_circle(cx, cy, r + t, C_INK)
    draw_circle(cx, cy, r, col)


def ink_ellipse(cx, cy, rx, ry, col, t=3):
    draw_ellipse(cx, cy, rx + t, ry + t, C_INK)
    draw_ellipse(cx, cy, rx, ry, col)


def ink_rect(x1, y1, x2, y2, col, t=3):
    draw_rect(x1 - t, y1 - t, x2 + t, y2 + t, C_INK)
    draw_rect(x1, y1, x2, y2, col)


def ink_poly(pts, col, t=3):
    n = len(pts)
    for i in range(n):
        p1, p2 = pts[i], pts[(i + 1) % n]
        draw_line(p1[0], p1[1], p2[0], p2[1], C_INK, t * 2)
    draw_polygon(pts, col)


# 1. Background & Room
draw_rect(0, 0, W, 760, C_BG)
for x in range(0, W, 64):
    draw_rect(x, 0, x + 32, 760, C_WALL_STRIPE)
draw_rect(0, 740, W, 760, (210, 180, 140))
draw_rect(0, 760, W, H, C_FLOOR_LIGHT)
for y in range(760, H, 40):
    draw_rect(0, y, W, y + 3, C_FLOOR_DARK)
    for x in range((y // 40) % 2 * 100, W, 200):
        draw_rect(x, y, x + 4, y + 40, C_FLOOR_DARK)

# Rug & Bunting
draw_ellipse(512, 880, 280, 110, C_RUG_TEAL)
draw_ellipse(512, 880, 240, 92, C_RUG_RUST)
draw_ellipse(512, 880, 180, 70, C_RUG_GOLD)
draw_ellipse(512, 880, 120, 45, C_BG)
for bx in range(50, 1024, 180):
    draw_line(bx, 80, bx + 90, 160, C_INK, 2)
    draw_line(bx + 90, 160, bx + 180, 80, C_INK, 2)
    draw_polygon(
        [(bx, 80), (bx + 90, 160), (bx + 180, 80), (bx + 90, 80)], C_TEAL
    )
    draw_line(bx, 80, bx + 180, 80, C_INK, 2)

# Floor Lamp & Balloons
draw_rect(140, 300, 160, 760, C_INK)
ink_ellipse(150, 300, 60, 45, C_LAMP, 3)
for bx, by, br, bcol in [
    (180, 220, 50, C_RED),
    (240, 280, 45, C_YELLOW),
    (780, 240, 55, C_TEAL),
    (860, 300, 48, C_CORAL),
]:
    ink_circle(bx, by, br, bcol, 3)
    draw_ellipse(bx - 12, by - 12, 10, 10, (255, 255, 255))
    draw_line(bx, by + br, bx + 10, by + br + 120, C_INK, 1)

# Grandpa & Chair
chair = [
    (380, 450),
    (340, 380),
    (400, 350),
    (460, 420),
    (564, 420),
    (624, 350),
    (684, 380),
    (644, 450),
    (670, 750),
    (650, 840),
    (374, 840),
    (354, 750),
]
ink_poly(chair, C_CHAIR, 3)
ink_ellipse(512, 640, 110, 130, C_CARDIGAN, 3)
draw_polygon(
    [(420, 680), (604, 680), (584, 780), (440, 780)], C_BLANKET_RED
)
for lx in range(440, 600, 30):
    draw_line(lx, 680, lx - 20, 780, C_BLANKET_BLUE, 4)

ink_circle(512, 510, 65, C_SKIN, 3)
ink_circle(460, 500, 25, C_HAIR, 2)
ink_circle(564, 500, 25, C_HAIR, 2)
draw_line(485, 510, 505, 515, C_INK, 3)
draw_line(520, 515, 540, 510, C_INK, 3)
draw_circle(495, 525, 15, C_GLASSES)
draw_circle(495, 525, 13, C_SKIN)
draw_circle(530, 525, 15, C_GLASSES)
draw_circle(530, 525, 13, C_SKIN)
draw_line(510, 520, 515, 520, C_GLASSES, 2)
ink_ellipse(512, 545, 35, 15, C_HAIR, 2)
draw_ellipse(512, 565, 12, 8, (120, 40, 40))
ink_poly([(490, 450), (534, 430), (520, 400)], C_KID2, 3)

# Cat & Noisemaker
draw_line(490, 700, 550, 710, (230, 120, 40), 6)
draw_line(490, 700, 550, 710, C_INK, 2)
ink_ellipse(410, 830, 35, 25, C_CAT, 2)
ink_circle(390, 810, 20, C_CAT, 2)
draw_polygon([(380, 790), (385, 775), (395, 790)], C_CAT)
draw_polygon([(400, 790), (405, 775), (415, 790)], C_CAT)
ink_poly([(385, 785), (395, 765), (405, 785)], C_RED, 2)

# Family: Grandma, Parent, Kids
ink_ellipse(240, 620, 70, 120, C_GRANDMA, 3)
ink_circle(240, 480, 50, C_SKIN, 3)
ink_poly([(215, 430), (265, 410), (250, 370)], C_RED, 3)
draw_circle(240, 500, 12, C_SKIN)
draw_line(240, 530, 240, 490, C_SKIN, 8)
draw_line(240, 530, 240, 490, C_INK, 2)
draw_circle(230, 470, 4, C_INK)
draw_circle(250, 470, 4, C_INK)
draw_line(235, 490, 245, 490, C_INK, 2)

ink_ellipse(780, 620, 75, 130, C_PARENT, 3)
ink_circle(780, 480, 52, C_SKin if 'C_SKin' in locals() else C_SKIN, 3)
ink_poly([(755, 430), (805, 410), (790, 370)], C_YELLOW, 3)
draw_circle(770, 470, 4, C_INK)
draw_circle(790, 470, 4, C_INK)
draw_line(775, 490, 785, 490, C_INK, 2)

ink_rect(710, 580, 800, 640, C_CAKE, 2)
draw_rect(705, 580, 805, 600, C_FROST)
for cx_c in [730, 755, 780]:
    draw_rect(cx_c - 3, 555, cx_c + 3, 580, (255, 255, 255))
    draw_circle(cx_c, 545, 8, C_FLAME)
    draw_circle(cx_c, 545, 4, (255, 255, 0))

for kx, kcol, ksh in [(110, C_KID1, C_TEAL), (910, C_KID2, C_CORAL)]:
    ink_circle(kx, 680, 40, kcol, 3)
    ink_circle(kx, 580, 35, C_SKIN, 3)
    ink_poly([(kx - 15, 545), (kx + 15, 535), (kx, 500)], ksh, 2)
    draw_circle(kx - 10, 575, 3, C_INK)
    draw_circle(kx + 10, 575, 3, C_INK)
    draw_circle(kx, 595, 6, C_INK)

# Compress & Save PNG
raw = bytearray()
for y in range(H):
    raw.append(0)
    raw.extend(pixels[y * W * 3 : (y + 1) * W * 3])


def chunk(t, d):
    return (
        struct.pack(">I", len(d))
        + t
        + d
        + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    )


png = (
    bytearray(b"\x89PNG\r\n\x1a\n")
    + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    + chunk(b"IEND", b"")
)

out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
try:
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as f:
        f.write(png)
except OSError:
    with open(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"),
        "wb",
    ) as f:
        f.write(png)
print("Done!")
