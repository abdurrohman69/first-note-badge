#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint — entry program (program/v1).

Writes one image to /output/entry.png: a clean, high-contrast presentation
of the FIRST NOTE stamp in the Detail Passport section of the entrant's
profile page, with the name, Prelude Pass number and personal 8-note
melody all legible at a glance.

Gate (RULES.txt): whole PNG or JPEG, at most 1 MiB (1,048,576 bytes) and
1024 x 1024 pixels. Output here is a 1024 x 1024 PNG.

Everything is drawn from scratch with Pillow primitives — no external
assets, no network, no randomness — so the output is fully deterministic.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT_PATH = "/output/entry.png"

# --- palette ---------------------------------------------------------------
INK_BG_TOP = (13, 16, 48)        # deep indigo
INK_BG_BOT = (28, 20, 64)        # violet-indigo
GOLD = (212, 175, 105)           # stamp gold
GOLD_BRIGHT = (240, 205, 130)
GOLD_DIM = (150, 122, 70)
WHITE = (245, 242, 235)
MUTED = (176, 174, 200)
CARD_BG = (16, 19, 54)
CARD_EDGE = (212, 175, 105)
STAFF_LINE = (120, 116, 160)

# --- entrant details (original to this entry) -------------------------------
NAME = "JOLLY WREN"
HANDLE = "@jolly-wren-53-5611"
PASS_NO = "No. 53-5611"
# Personal 8-note melody, letters shown under each note on the staff.
MELODY = ["C", "E", "G", "A", "G", "E", "D", "C"]
# Staff steps above the bottom line (diatonic steps; higher = higher pitch).
MELODY_STEPS = [0, 2, 4, 5, 4, 2, 1, 0]


# --- fonts -----------------------------------------------------------------
def _load_font(bold, size):
    candidates = []
    if bold:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
    else:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default(size)


def font(bold, size):
    return _load_font(bold, size)


def text_w(draw, s, fnt):
    box = draw.textbbox((0, 0), s, font=fnt)
    return box[2] - box[0]


def draw_centered(draw, cx, y, s, fnt, fill):
    w = text_w(draw, s, fnt)
    draw.text((cx - w / 2, y), s, font=fnt, fill=fill)


def draw_tracked(draw, cx, y, s, fnt, fill, tracking=6):
    """Draw text with extra letter spacing, centered on cx."""
    widths = [text_w(draw, ch, fnt) for ch in s]
    total = sum(widths) + tracking * (len(s) - 1)
    x = cx - total / 2
    for ch, w in zip(s, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + tracking


def draw_arc_text(draw, cx, cy, radius, s, fnt, fill, start_deg, end_deg,
                  flip=False):
    """Draw characters evenly along a circular arc (degrees, 0 = east).

    flip=False: glyph tops point outward (top arc, reads left to right as
    the angle grows). flip=True: glyph tops point inward (bottom arc, pass
    start > end so the text still reads left to right).
    """
    n = len(s)
    if n == 0:
        return
    for i, ch in enumerate(s):
        t = start_deg + (end_deg - start_deg) * (i / (n - 1) if n > 1 else 0.5)
        rad = math.radians(t)
        x = cx + radius * math.cos(rad)
        y = cy + radius * math.sin(rad)
        # Render the glyph upright-ish: rotate so its top points outward
        # (or inward when flip=True).
        glyph = Image.new("RGBA", (60, 60), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glyph)
        gd.text((30, 30), ch, font=fnt, fill=fill + (255,), anchor="mm")
        angle = -(t - 90) if flip else -(t + 90)
        rotated = glyph.rotate(angle, resample=Image.BICUBIC, center=(30, 30))
        draw._image.paste(rotated, (int(x - 30), int(y - 30)), rotated)


# --- background ------------------------------------------------------------
def make_background():
    img = Image.new("RGB", (W, H), INK_BG_TOP)
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        r = int(INK_BG_TOP[0] + (INK_BG_BOT[0] - INK_BG_TOP[0]) * t)
        g = int(INK_BG_TOP[1] + (INK_BG_BOT[1] - INK_BG_TOP[1]) * t)
        b = int(INK_BG_TOP[2] + (INK_BG_BOT[2] - INK_BG_TOP[2]) * t)
        for x in range(W):
            px[x, y] = (r, g, b)
    draw = ImageDraw.Draw(img, "RGBA")
    # Faint music staff lines drifting across the background.
    for i, y0 in enumerate((150, 300, 700, 850)):
        for k in range(5):
            y = y0 + k * 14
            draw.line([(0, y), (W, y)], fill=(255, 255, 255, 10), width=2)
    # Soft glow behind the stamp.
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r, a in ((300, 14), (270, 18), (235, 24)):
        gd.ellipse([512 - r, 380 - r, 512 + r, 380 + r], fill=(212, 175, 105, a))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    draw = ImageDraw.Draw(img, "RGBA")
    # Double gold frame.
    draw.rectangle([18, 18, W - 19, H - 19], outline=GOLD + (255,), width=3)
    draw.rectangle([30, 30, W - 31, H - 31], outline=GOLD_DIM + (255,), width=1)
    return img, draw


# --- stamp -----------------------------------------------------------------
def draw_stamp(draw):
    cx, cy, R = 512, 380, 185
    # Outer rings.
    draw.ellipse([cx - R, cy - R, cx + R, cy + R], outline=GOLD, width=6)
    draw.ellipse([cx - R + 14, cy - R + 14, cx + R - 14, cy + R - 14],
                 outline=GOLD, width=2)
    # Arc text: top and bottom of the ring, between the rings and the face.
    arc_font = font(True, 24)
    draw_arc_text(draw, cx, cy, R - 30, "★  FIRST NOTE  ★",
                  arc_font, GOLD_BRIGHT, 210, 330)
    draw_arc_text(draw, cx, cy, R - 30, "SYMPHONY PRELUDE",
                  arc_font, GOLD_BRIGHT, 140, 40, flip=True)
    # Big note glyph.
    draw_centered(draw, cx, cy - 104, "♪", font(True, 88), GOLD_BRIGHT)
    # Stamp title.
    draw_centered(draw, cx, cy - 2, "FIRST NOTE", font(True, 46), WHITE)
    draw.rectangle([cx - 80, cy + 54, cx + 80, cy + 56], fill=GOLD)
    draw_centered(draw, cx, cy + 66, "SOUNDCHECK", font(True, 24), GOLD_BRIGHT)
    draw_centered(draw, cx, cy + 96, "★  EARNED  ★", font(False, 20), MUTED)


# --- details card ----------------------------------------------------------
def draw_details(draw):
    x0, x1 = 112, 912
    y0, y1 = 600, 948
    draw.rounded_rectangle([x0, y0, x1, y1], radius=18,
                           fill=CARD_BG, outline=CARD_EDGE, width=2)
    draw.rounded_rectangle([x0 + 8, y0 + 8, x1 - 8, y1 - 8], radius=12,
                           outline=GOLD_DIM, width=1)
    cx = (x0 + x1) / 2

    # Row 1: name.
    draw_centered(draw, cx, y0 + 18, "NAME", font(True, 22), GOLD)
    draw_centered(draw, cx, y0 + 44, NAME, font(True, 48), WHITE)
    draw_centered(draw, cx, y0 + 100, HANDLE, font(False, 26), MUTED)

    # Row 2: pass number.
    draw.line([(x0 + 60, y0 + 138), (x1 - 60, y0 + 138)],
              fill=GOLD_DIM, width=1)
    draw_centered(draw, cx, y0 + 150, "PRELUDE PASS", font(True, 22), GOLD)
    draw_centered(draw, cx, y0 + 176, PASS_NO, font(True, 40), GOLD_BRIGHT)

    # Row 3: 8-note melody on a staff.
    draw.line([(x0 + 60, y0 + 224), (x1 - 60, y0 + 224)],
              fill=GOLD_DIM, width=1)
    draw_centered(draw, cx, y0 + 232, "MY 8-NOTE MELODY",
                  font(True, 22), GOLD)
    staff_top = y0 + 274
    staff_x0, staff_x1 = x0 + 70, x1 - 70
    step = 7  # pixels per diatonic step
    base_y = staff_top + 4 * step  # bottom line (C)
    for k in range(5):
        y = staff_top + k * step
        draw.line([(staff_x0, y), (staff_x1, y)], fill=STAFF_LINE, width=2)
    n = len(MELODY)
    for i, (letter, st) in enumerate(zip(MELODY, MELODY_STEPS)):
        nx = staff_x0 + (i + 0.5) * (staff_x1 - staff_x0) / n
        ny = base_y - st * (step // 2)
        # Note head + stem.
        draw.ellipse([nx - 11, ny - 8, nx + 11, ny + 8], fill=GOLD_BRIGHT)
        draw.line([(nx + 10, ny - 4), (nx + 10, ny - 28)],
                  fill=GOLD_BRIGHT, width=3)
        # Letter label under the note, for legibility.
        draw_centered(draw, nx, staff_top + 5 * step + 6, letter,
                      font(True, 22), WHITE)


def draw_header_footer(draw):
    draw_tracked(draw, 512, 52, "SYMPHONY PRELUDE", font(True, 26),
                 GOLD_BRIGHT, tracking=8)
    draw_centered(draw, 512, 88, "DETAIL PASSPORT", font(True, 46), WHITE)
    draw.line([(312, 148), (712, 148)], fill=GOLD, width=2)
    draw_centered(draw, 512, 956, "FIRST NOTE  ·  Detail Passport  ·  Soundcheck",
                  font(False, 22), MUTED)


def main():
    img, draw = make_background()
    draw_header_footer(draw)
    draw_stamp(draw)
    draw_details(draw)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    img.save(OUT_PATH, format="PNG")
    size = os.path.getsize(OUT_PATH)
    print(f"Wrote {OUT_PATH}: {W}x{H} PNG, {size} bytes")


if __name__ == "__main__":
    main()
