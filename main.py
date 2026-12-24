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
C_CARDIGAN = (212, 160, 48)
C_BLANKET_RED = (192, 57, 43)
C_BLANKET_BLUE = (41, 128, 185)
C_SKIN = (255, 218, 185)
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
