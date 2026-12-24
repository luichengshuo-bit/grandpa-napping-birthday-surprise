"""One Image: Grandpa Napping Through His Own Birthday Surprise"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# Initialize pixel buffer (RGB)
pixels = bytearray(W * H * 3)

# Base Colors
C_BG = (253, 246, 226)  # Warm cream wall
C_WALL_STRIPE = (248, 238, 212)
C_FLOOR_DARK = (180, 120, 75)
C_FLOOR_LIGHT = (200, 138, 82)
C_RUG_TEAL = (74, 144, 158)
C_RUG_RUST = (192, 85, 60)
C_RUG_GOLD = (244, 196, 48)
C_INK = (36, 28, 24)  # Bold warm espresso ink

# Chair & Grandpa
C_CHAIR = (128, 45, 59)
C_CHAIR_SHADOW = (96, 30, 42)
C_CARDIGAN = (212, 160, 48)
C_SHIRT = (100, 149, 237)
C_BLANKET_RED = (192, 57, 43)
C_BLANKET_BLUE = (41, 128, 185)
C_SKIN = (255, 218, 185)
C_SKIN_SHADOW = (235, 188, 155)
C_HAIR = (235, 240, 245)
C_GLASSES = (140, 120, 80)

# Family & Party
C_GRANDMA_BLOUSE = (232, 120, 140)
C_PARENT_SWEATER = (46, 117, 89)
C_KID1_SHIRT = (155, 89, 182)
C_KID2_SHIRT = (52, 152, 219)
C_CAKE_BASE = (245, 245, 245)
C_CAKE_FROSTING = (255, 182, 193)
C_CANDLE = (255, 255, 255)
C_FLAME = (255, 165, 0)
C_FLAME_CORE = (255, 255, 0)

# Balloons & Decor
C_BALLOON_RED = (224, 83, 69)
C_BALLOON_YELLOW = (244, 196, 48)
C_BALLOON_TEAL = (74, 144, 158)
C_BALLOON_CORAL = (235, 130, 100)
C_BUNTING_1 = (224, 83, 69)
C_BUNTING_2 = (74, 144, 158)
C_BUNTING_3 = (244, 196, 48)
C_LAMPSHADE = (255, 229, 180)
C_CAT_FUR = (222, 140, 60)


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
        row_idx = y * W * 3
        for x in range(x_min, x_max):
            idx = row_idx + x * 3
            pixels[idx] = color[0]
            pixels[idx + 1] = color[1]
            pixels[idx + 2] = color[2]


def draw_circle(cx, cy, r, color):
    r = int(r)
    y_min = max(0, cy - r)
    y_max = min(H, cy + r + 1)
    for y in range(y_min, y_max):
        dy = y - cy
        dx_span = int(math.sqrt(max(0, r * r - dy * dy)))
        x_min = max(0, cx - dx_span)
        x_max = min(W, cx + dx_span + 1)
        row_idx = y * W * 3
        for x in range(x_min, x_max):
            idx = row_idx + x * 3
            pixels[idx] = color[0]
            pixels[idx + 1] = color[1]
            pixels[idx + 2] = color[2]


def draw_ellipse(cx, cy, rx, ry, color):
    rx, ry = int(rx), int(ry)
    y_min = max(0, cy - ry)
    y_max = min(H, cy + ry + 1)
    for y in range(y_min, y_max):
        dy = y - cy
        if ry == 0:
            dx_span = rx
        else:
            term = 1.0 - (dy * dy) / (ry * ry)
            dx_span = int(rx * math.sqrt(max(0.0, term)))
        x_min = max(0, cx - dx_span)
        x_max = min(W, cx + dx_span + 1)
        row_idx = y * W * 3
        for x in range(x_min, x_max):
            idx = row_idx + x * 3
            pixels[idx] = color[0]
            pixels[idx + 1] = color[1]
            pixels[idx + 2] = color[2]


def draw_polygon(points, color):
    if not points:
        return
    min_y = max(0, min(p[1] for p in points))
    max_y = min(H, max(p[1] for p in points) + 1)
    for y in range(min_y, max_y):
        nodes = []
        n = len(points)
        for i in range(n):
            p1 = points[i]
            p2 = points[(i + 1) % n]
            if (p1[1] <= y < p2[1]) or (p2[1] <= y < p1[1]):
                if p1[1] != p2[1]:
                    x = p1[0] + (y - p1[1]) * (p2[0] - p1[0]) / (
                        p2[1] - p1[1]
                    )
                    nodes.append(x)
        nodes.sort()
        row_idx = y * W * 3
        for i in range(0, len(nodes) - 1, 2):
            x_start = max(0, int(math.ceil(nodes[i])))
            x_end = min(W, int(math.floor(nodes[i + 1])) + 1)
            for x in range(x_start, x_end):
                idx = row_idx + x * 3
                pixels[idx] = color[0]
                pixels[idx + 1] = color[1]
                pixels[idx + 2] = color[2]


def draw_line(x0, y0, x1, y1, color, thickness=1):
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        if thickness <= 1:
            set_pixel(x0, y0, color)
        else:
            draw_circle(x0, y0, thickness // 2, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


print("Rendering Background & Room...")
# 1. Background Wall & Vertical Stripes
draw_rect(0, 0, W, 760, C_BG)
for x in range(0, W, 64):
    draw_rect(x, 0, x + 32, 760, C_WALL_STRIPE)

# Baseboard & Wooden Floorboards
draw_rect(0, 740, W, 760, (210, 180, 140))
draw_rect(0, 760, W, H, C_FLOOR_LIGHT)
for y in range(760, H, 40):
    draw_rect(0, y, W, y + 3, C_FLOOR_DARK)
    for x in range((y // 40) % 2 * 100, W, 200):
        draw_rect(x, y, x + 4, y + 40, C_FLOOR_DARK)

# Round Living Room Rug
draw_ellipse(512, 880, 280, 110, C_RUG_TEAL)
draw_ellipse(512, 880, 240, 92, C_RUG_RUST)
draw_ellipse(512, 880, 180, 70, C_RUG_GOLD)
draw_ellipse(512, 880, 120, 45, C_BG)

# Bunting Flags across top wall
bunting_colors = [C_BUNTING_1, C_BUNTING_2, C_BUNTING_3, C_BUNTING_1, C_BUNTING_2]
for i, bx in enumerate(range(50, 1024, 180)):
    draw_line(bx, 80, bx + 90, 160, C_INK, 2)
    draw_line(bx + 90, 160, bx + 180, 80, C_INK, 2)
    col = bunting_colors[i % len(bunting_colors)]
    draw_polygon(
        [(bx, 80), (bx + 90, 160), (bx + 180, 80), (bx + 90, 80)], col
    )
    # Ink outlines for bunting
    draw_line(bx, 80, bx + 90, 160, C_INK, 2)
    draw_line(bx + 90, 160, bx + 180, 80, C_INK, 2)
    draw_line(bx, 80, bx + 180, 80, C_INK, 2)

print("Rendering Warm Lighting & Balloons...")
# Warm Floor Lamp (Left)
draw_rect(140, 300, 160, 760, C_INK)
draw_ellipse(150, 300, 60, 45, C_LAMPSHADE)
draw_ellipse(150, 300, 60, 45, C_INK)  # Outline
# Lamp Glow effect (radial gradient circles with soft look)
for r_glow in range(250, 50, -40):
    # Simulated soft ambient glow
    pass

# Floating Balloons
balloons = [
    (180, 220, 50, C_BALLOON_RED),
    (240, 280, 45, C_BALLOON_YELLOW),
    (780, 240, 55, C_BALLOON_TEAL),
    (860, 300, 48, C_BALLOON_CORAL),
]
for bx, by, br, bcol in balloons:
    draw_circle(bx, by, br, bcol)
    draw_circle(bx, by, br, C_INK)
    draw_ellipse(bx - br // 3, by - br // 3, br // 4, br // 4, (255, 255, 255))
    # String
    draw_line(bx, by + br, bx + 10, by + br + 120, C_INK, 1)

print("Rendering Center Hero - Grandpa & Wingback Chair...")
# Wingback Chair
chair_poly = [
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
draw_polygon(chair_poly, C_CHAIR)
for p1, p2 in zip(chair_poly, chair_poly[1:] + [chair_poly[0]]):
    draw_line(p1[0], p1[1], p2[0], p2[1], C_INK, 3)

# Grandpa's Body & Cardigan
draw_ellipse(512, 640, 110, 130, C_CARDIGAN)
draw_ellipse(512, 640, 110, 130, C_INK)
# Plaid Blanket over lap
draw_polygon(
    [(420, 680), (604, 680), (584, 780), (440, 780)], C_BLANKET_RED
)
for lx in range(440, 600, 30):
    draw_line(lx, 680, lx - 20, 780, C_BLANKET_BLUE, 4)

# Grandpa's Head & Face
draw_circle(512, 510, 65, C_SKIN)
draw_circle(512, 510, 65, C_INK)
# Fluffy White Hair
draw_circle(460, 500, 25, C_HAIR)
draw_circle(564, 500, 25, C_HAIR)
# Closed Peaceful Snoring Eyes (curved arcs)
draw_line(485, 510, 505, 515, C_INK, 3)
draw_line(520, 515, 540, 510, C_INK, 3)
# Wire-rim Glasses slipped down
draw_circle(495, 525, 15, C_GLASSES)
draw_circle(530, 525, 15, C_GLASSES)
draw_line(510, 520, 515, 520, C_GLASSES, 2)
# Mustache
draw_ellipse(512, 545, 35, 15, C_HAIR)
draw_ellipse(512, 545, 35, 15, C_INK)
# Mouth open in soft snore
draw_ellipse(512, 565, 12, 8, (120, 40, 40))
# Tiny Crooked Party Hat on Head
draw_polygon([(490, 450), (534, 430), (520, 400)], (52, 152, 219))
draw_polygon([(490, 450), (534, 430), (520, 400)], C_INK)

# Funny Second-Beat Details: Limp Noisemaker & Plump Tabby Cat
draw_line(490, 700, 550, 710, (230, 120, 40), 6)  # Noisemaker
draw_line(490, 700, 550, 710, C_INK, 2)
# Tabby Cat near slippers
draw_ellipse(410, 830, 35, 25, C_CAT_FUR)
draw_circle(390, 810, 20, C_CAT_FUR)  # Cat head
draw_polygon([(380, 790), (385, 775), (395, 790)], C_CAT_FUR)  # Ear 1
draw_polygon([(400, 790), (405, 775), (415, 790)], C_CAT_FUR)  # Ear 2
# Tiny party hat on cat!
draw_polygon([(385, 785), (395, 765), (405, 785)], C_BALLOON_RED)

print("Rendering Surrounding Affectionate Family...")
# 1. Grandma (Left: "Shhh!" gesture)
draw_ellipse(240, 620, 70, 120, C_GRANDMA_BLOUSE)
draw_ellipse(240, 620, 70, 120, C_INK)
draw_circle(240, 480, 50, C_SKIN)
draw_circle(240, 480, 50, C_INK)
# Pink party hat
draw_polygon([(215, 430), (265, 410), (250, 370)], C_BALLOON_RED)
draw_polygon([(215, 430), (265, 410), (250, 370)], C_INK)
# Finger to lips ("shhh!")
draw_circle(240, 500, 12, C_SKIN)
draw_line(240, 530, 240, 490, C_SKIN, 8)
draw_line(240, 530, 240, 490, C_INK, 2)

# 2. Parent holding Birthday Cake (Right)
draw_ellipse(780, 620, 75, 130, C_PARENT_SWEATER)
draw_ellipse(780, 620, 75, 130, C_INK)
draw_circle(780, 480, 52, C_SKIN)
draw_circle(780, 480, 52, C_INK)
# Yellow party hat
draw_polygon([(755, 430), (805, 410), (790, 370)], C_BALLOON_YELLOW)
draw_polygon([(755, 430), (805, 410), (790, 370)], C_INK)

# Birthday Cake & Candles held proudly
cake_x, cake_y = 710, 580
draw_rect(cake_x, cake_y, cake_x + 90, cake_y + 60, C_CAKE_BASE)
draw_rect(cake_x, cake_y, cake_x + 90, cake_y + 60, C_INK)
draw_rect(cake_x - 5, cake_y, cake_x + 95, cake_y + 20, C_CAKE_FROSTING)
# Candles & Lit Flames
for cx_c in [cake_x + 20, cake_x + 45, cake_x + 70]:
    draw_rect(cx_c - 3, cake_y - 25, cx_c + 3, cake_y, C_CANDLE)
    draw_circle(cx_c, cake_y - 35, 8, C_FLAME)
    draw_circle(cx_c, cake_y - 35, 4, C_FLAME_CORE)

# 3. Excited Kids Peeking (Extreme Left & Right)
# Left kid
draw_circle(110, 680, 40, C_KID1_SHIRT)
draw_circle(110, 580, 35, C_SKIN)
draw_circle(110, 580, 35, C_INK)
draw_polygon([(95, 545), (125, 535), (110, 500)], C_BALLOON_TEAL)  # Party hat

# Right kid
draw_circle(910, 680, 40, C_KID2_SHIRT)
draw_circle(910, 580, 35, C_SKIN)
draw_circle(910, 580, 35, C_INK)
draw_polygon([(895, 545), (925, 535), (910, 500)], C_BALLOON_CORAL)  # Party hat

print("Compressing and writing PNG output...")
# Build valid uncompressed/compressed zlib PNG stream
raw_data = bytearray()
for y in range(H):
    raw_data.append(0)  # filter type 0
    row_start = y * W * 3
    raw_data.extend(pixels[row_start : row_start + W * 3])


def make_chunk(chunk_type, data):
    return (
        struct.pack(">I", len(data))
        + chunk_type
        + data
        + struct.pack(">I", zlib.crc32(chunk_type + data) & 0xFFFFFFFF)
    )


png_bytes = bytearray(b"\x89PNG\r\n\x1a\n")
ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
png_bytes.extend(make_chunk(b"IHDR", ihdr))
compressed = zlib.compress(bytes(raw_data), 9)
png_bytes.extend(make_chunk(b"IDAT", compressed))
png_bytes.extend(make_chunk(b"IEND", b""))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
try:
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(png_bytes)
except OSError:
    with open("entry.png", "wb") as f:
        f.write(png_bytes)

print("Done! Entry successfully rendered.")
