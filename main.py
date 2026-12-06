#!/usr/bin/env python3
"""World News front page - Sunday 6 December 2026.

Draws a 1024x1024 newspaper front page summing up the world news of
Sunday 6 December 2026: one big lead story (the Reko Diq mine siege in
Pakistan) plus six smaller stories, every one naming its source and the
date 6 December 2026. Stories first reported on 4-5 December appear
only as developments continuing on 6 December, labelled as such.

Deterministic: no network, no clock, no randomness. Two runs produce
byte-identical PNG output. Python 3.12/3.13 + Pillow, DejaVu fonts.

Revision (fresh build session, 6 December 2026): the masthead now
carries classic newspaper furniture - "VOL. I - NO. 6" on the left,
"MORNING EDITION" on the right, and thin rules flanking the date
line - and the footer colophon is vertically centred in the strip
below its rule instead of hanging off the bottom edge of the canvas,
where its descenders were previously clipped.

Usage:
    python3 main.py            # writes /output/entry.png (variant 1)
    VARIANT=2 python3 main.py  # variant 2: lead + 4 stories, larger type
    VARIANT=3 python3 main.py  # variant 3: lead art on the left

Output is written to /output/entry.png with mode 0644.
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT_PATH = "/output/entry.png"
VARIANT = int(os.environ.get("VARIANT", "1"))

PAPER = (247, 243, 234)
INK = (24, 24, 24)
MUTED = (88, 84, 76)
RED = (178, 34, 34)
BLUE = (31, 78, 121)
GREEN = (34, 120, 74)
GOLD = (176, 132, 26)
SKY = (205, 224, 238)
SAND = (232, 222, 205)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FSB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(draw, x, y, max_width, text, fnt, fill, leading):
    for line in wrap(draw, text, fnt, max_width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def burst(draw, cx, cy, r_out, r_in, points, fill):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


# ---------------- illustrations (all drawn from shapes) ----------------

def art_mine(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    X = lambda f: x0 + f * w
    Y = lambda f: y0 + f * h
    draw.rectangle([x0, y0, x1, y1], fill=SAND)
    draw.polygon([(X(0.00), Y(1.0)), (X(0.20), Y(0.30)), (X(0.40), Y(1.0))], fill=(176, 148, 108))
    draw.polygon([(X(0.25), Y(1.0)), (X(0.53), Y(0.12)), (X(0.82), Y(1.0))], fill=(150, 122, 84))
    draw.polygon([(X(0.60), Y(1.0)), (X(0.84), Y(0.32)), (X(1.00), Y(1.0))], fill=(176, 148, 108))
    for i, tw in enumerate((0.84, 0.70, 0.56, 0.42)):
        yy = Y(0.62 + i * 0.095)
        draw.rectangle([X((1 - tw) / 2), yy, X((1 + tw) / 2), yy + h * 0.095],
                       fill=(196, 110, 52) if i % 2 == 0 else (168, 88, 40))
    for fx in range(0, 11):
        fxv = X(0.03 + fx * 0.095)
        draw.line([(fxv, Y(0.52)), (fxv, Y(0.68))], fill=INK, width=4)
    draw.line([(X(0.02), Y(0.55)), (X(0.98), Y(0.55))], fill=INK, width=3)
    draw.line([(X(0.02), Y(0.63)), (X(0.98), Y(0.63))], fill=INK, width=3)
    burst(draw, X(0.18), Y(0.18), w * 0.095, w * 0.047, 10, RED)
    burst(draw, X(0.18), Y(0.18), w * 0.055, w * 0.028, 8, (232, 150, 40))


def art_ballot(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    X = lambda f: x0 + f * w
    Y = lambda f: y0 + f * h
    draw.rectangle([x0, y0, x1, y1], fill=(235, 240, 244))
    draw.rectangle([X(0.28), Y(0.38), X(0.82), Y(0.98)], fill=BLUE)
    draw.rectangle([X(0.24), Y(0.28), X(0.86), Y(0.40)], fill=(20, 56, 88))
    draw.rectangle([X(0.48), Y(0.31), X(0.62), Y(0.38)], fill=PAPER)
    draw.polygon([(X(0.46), Y(0.04)), (X(0.64), Y(0.04)),
                  (X(0.64), Y(0.30)), (X(0.46), Y(0.30))], fill=(255, 255, 255), outline=INK)
    draw.line([(X(0.49), Y(0.14)), (X(0.61), Y(0.14))], fill=INK, width=2)
    draw.line([(X(0.49), Y(0.21)), (X(0.61), Y(0.21))], fill=INK, width=2)
    draw.line([(X(0.49), Y(0.52)), (X(0.53), Y(0.62)), (X(0.62), Y(0.42))],
              fill=(255, 255, 255), width=6, joint="curve")
    for cx in (X(0.09), X(0.97)):
        draw.ellipse([cx - w * 0.035, Y(0.58), cx + w * 0.035, Y(0.74)], fill=GREEN)
        draw.rectangle([cx - w * 0.035, Y(0.75), cx + w * 0.035, Y(0.98)], fill=GREEN)


def art_plane(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    X = lambda f: x0 + f * w
    Y = lambda f: y0 + f * h
    draw.rectangle([x0, y0, x1, y1], fill=SKY)
    draw.rectangle([x0, Y(0.80), x1, y1], fill=(70, 130, 180))
    for fx in range(0, 7):
        wx = X(0.03 + fx * 0.14)
        draw.arc([wx, Y(0.84), wx + w * 0.10, Y(0.96)], 180, 360, fill=(255, 255, 255), width=3)
    px, py = X(0.46), Y(0.34)
    draw.ellipse([px - w * 0.28, py - h * 0.07, px + w * 0.28, py + h * 0.07],
                 fill=(255, 255, 255), outline=INK, width=2)
    draw.polygon([(px + w * 0.19, py - h * 0.05), (px + w * 0.37, py - h * 0.24),
                  (px + w * 0.37, py - h * 0.03)], fill=(255, 255, 255), outline=INK)
    draw.polygon([(px - w * 0.03, py + h * 0.04), (px + w * 0.09, py + h * 0.30),
                  (px + w * 0.16, py + h * 0.05)], fill=(255, 255, 255), outline=INK)
    draw.polygon([(px - w * 0.26, py - h * 0.06), (px - w * 0.37, py - h * 0.22),
                  (px - w * 0.34, py + h * 0.01)], fill=(255, 255, 255), outline=INK)
    for fx, fy in [(0.12, 0.58), (0.28, 0.72), (0.46, 0.62), (0.64, 0.74), (0.82, 0.60), (0.96, 0.72)]:
        lx, ly = X(fx), Y(fy)
        draw.polygon([(lx, ly), (lx + w * 0.055, ly + h * 0.03),
                      (lx + w * 0.045, ly + h * 0.14), (lx - w * 0.012, ly + h * 0.11)],
                     fill=(255, 255, 255), outline=INK)


def art_chart(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    X = lambda f: x0 + f * w
    Y = lambda f: y0 + f * h
    draw.rectangle([x0, y0, x1, y1], fill=(235, 240, 244))
    for fy in (0.20, 0.46, 0.72):
        draw.line([(X(0.05), Y(fy)), (X(0.95), Y(fy))], fill=(200, 208, 214), width=1)
    pts = [(X(0.07), Y(0.28)), (X(0.27), Y(0.38)), (X(0.44), Y(0.34)),
           (X(0.63), Y(0.60)), (X(0.82), Y(0.68)), (X(0.96), Y(0.90))]
    draw.line(pts, fill=RED, width=6, joint="curve")
    draw.polygon([(X(0.96), Y(0.90)), (X(0.90), Y(0.85)), (X(0.94), Y(0.76))], fill=RED)
    cx, cy, r = X(0.85), Y(0.26), w * 0.10
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD, outline=(140, 100, 16), width=3)
    draw.text((cx, cy), "$", font=font(FB, max(18, int(h * 0.30))), fill=(255, 255, 255), anchor="mm")
    for i in range(12):
        dx = X(0.07 + i * 0.075)
        draw.line([(dx, Y(0.97)), (dx + w * 0.035, Y(0.97))], fill=RED, width=3)


def art_jet(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    X = lambda f: x0 + f * w
    Y = lambda f: y0 + f * h
    draw.rectangle([x0, y0, x1, y1], fill=SKY)
    draw.rectangle([x0, Y(0.76), x1, y1], fill=(60, 110, 160))
    for fx in range(0, 7):
        wx = X(0.02 + fx * 0.14)
        draw.arc([wx, Y(0.80), wx + w * 0.10, Y(0.92)], 180, 360, fill=(255, 255, 255), width=3)
    jx, jy = X(0.55), Y(0.42)
    draw.polygon([(jx - w * 0.32, jy + h * 0.06), (jx + w * 0.17, jy - h * 0.16),
                  (jx + w * 0.32, jy - h * 0.04), (jx + w * 0.11, jy + h * 0.14),
                  (jx - w * 0.11, jy + h * 0.18)], fill=(120, 124, 128), outline=INK)
    draw.polygon([(jx - w * 0.06, jy - h * 0.04), (jx + w * 0.03, jy - h * 0.28),
                  (jx + w * 0.10, jy - h * 0.05)], fill=(120, 124, 128), outline=INK)
    draw.arc([X(0.72), Y(0.48), X(0.94), Y(0.86)], 180, 360, fill=RED, width=4)
    draw.line([(X(0.74), Y(0.66)), (X(0.83), Y(0.86))], fill=INK, width=2)
    draw.line([(X(0.92), Y(0.66)), (X(0.83), Y(0.86))], fill=INK, width=2)
    draw.ellipse([X(0.81), Y(0.84), X(0.85), Y(0.94)], fill=RED)


def art_hoop(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    X = lambda f: x0 + f * w
    Y = lambda f: y0 + f * h
    draw.rectangle([x0, y0, x1, y1], fill=(238, 228, 210))
    draw.rectangle([x0, Y(0.72), x1, y1], fill=(196, 110, 52))
    draw.arc([X(0.18), Y(0.42), X(0.86), Y(1.10)], 180, 360, fill=(255, 255, 255), width=3)
    draw.rectangle([X(0.62), Y(0.08), X(0.92), Y(0.46)], fill=(255, 255, 255), outline=INK, width=2)
    draw.rectangle([X(0.73), Y(0.24), X(0.81), Y(0.38)], outline=RED, width=3)
    draw.ellipse([X(0.71), Y(0.40), X(0.83), Y(0.48)], outline=RED, width=4)
    for fx in (0.72, 0.76, 0.80):
        draw.line([(X(fx), Y(0.47)), (X(fx - 0.01), Y(0.66))], fill=RED, width=2)
    bx, by = X(0.30), Y(0.36)
    r = w * 0.10
    draw.ellipse([bx - r, by - r, bx + r, by + r], fill=(232, 120, 40), outline=(150, 70, 20), width=3)
    draw.arc([bx - r, by - r, bx + r, by + r], 90, 270, fill=(150, 70, 20), width=3)
    draw.line([(bx - r, by), (bx + r, by)], fill=(150, 70, 20), width=3)
    cx, cy = X(0.19), Y(0.74)
    draw.ellipse([cx - w * 0.08, cy - h * 0.18, cx + w * 0.08, cy + h * 0.18], fill=BLUE)
    draw.text((cx, cy), "3", font=font(FB, max(18, int(h * 0.26))), fill=(255, 255, 255), anchor="mm")


def art_car(draw, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    X = lambda f: x0 + f * w
    Y = lambda f: y0 + f * h
    draw.rectangle([x0, y0, x1, y1], fill=(232, 238, 232))
    draw.rectangle([x0, Y(0.68), x1, y1], fill=(90, 90, 96))
    for i in range(6):
        dx = X(0.03 + i * 0.17)
        draw.rectangle([dx, Y(0.82), dx + w * 0.09, Y(0.88)], fill=(255, 255, 255))
    for fx, fh in [(0.05, 0.30), (0.20, 0.46), (0.35, 0.34)]:
        draw.rectangle([X(fx), Y(0.60 - fh), X(fx + 0.12), Y(0.60)], fill=(150, 170, 190))
    cx, cy = X(0.58), Y(0.56)
    draw.polygon([(cx - w * 0.32, cy + h * 0.10), (cx - w * 0.23, cy - h * 0.12),
                  (cx - w * 0.06, cy - h * 0.20), (cx + w * 0.17, cy - h * 0.18),
                  (cx + w * 0.32, cy + h * 0.02), (cx + w * 0.32, cy + h * 0.10)],
                 fill=BLUE, outline=INK, width=2)
    draw.rectangle([cx - w * 0.20, cy - h * 0.10, cx - w * 0.03, cy + h * 0.01], fill=SKY)
    draw.rectangle([cx + w * 0.02, cy - h * 0.11, cx + w * 0.16, cy + h * 0.01], fill=SKY)
    for wx in (cx - w * 0.21, cx + w * 0.17):
        draw.ellipse([wx - w * 0.06, cy + h * 0.03, wx + w * 0.06, cy + h * 0.27], fill=INK)
        draw.ellipse([wx - w * 0.03, cy + h * 0.09, wx + w * 0.03, cy + h * 0.21], fill=(160, 160, 160))
    draw.ellipse([cx - w * 0.02, cy - h * 0.28, cx + w * 0.06, cy - h * 0.16], fill=GOLD)
    burst(draw, cx + w * 0.02, Y(0.20), w * 0.05, w * 0.025, 8, GOLD)


# ---------------- stories ----------------

LEAD = {
    "kicker": "LEAD STORY  ·  PAKISTAN",
    "headline": "Siege at Reko Diq copper mine enters third day",
    "body": ("Militants stormed Barrick's Reko Diq copper mine in Balochistan, "
             "holding about 30 staff hostage, among them Australians and South "
             "Africans. Five people were killed and 14 wounded; the siege was "
             "still under way on Sunday."),
    "source": "Source: Reuters / AP  ·  6 December 2026",
    "art": art_mine, "accent": RED,
}

SMALL = [
    {
        "kicker": "THE GAMBIA", "accent": GREEN, "art": art_ballot,
        "headline": "Gambia votes as Barrow seeks a third term",
        "body": ("Voters go to the polls today in The Gambia, where President "
                 "Adama Barrow is seeking a third term in office."),
        "source": "Source: Reuters  ·  6 December 2026",
    },
    {
        "kicker": "CUBA", "accent": BLUE, "art": art_plane,
        "headline": "Canadian pilot drops leaflets over Havana",
        "body": ("A Canadian pilot scattered pro-democracy leaflets over Havana, "
                 "then made an emergency landing in the Florida Keys."),
        "source": "Source: AP  ·  6 December 2026",
    },
    {
        "kicker": "USA  ·  ECONOMY", "accent": GOLD, "art": art_chart,
        "headline": "US shed 6,000 jobs in November",
        "body": ("America lost 6,000 jobs in November while unemployment fell to "
                 "4%, as the Federal Reserve weighs its next rate decision."),
        "source": "Source: AP / Bureau of Labor Statistics  ·  6 December 2026 (reported Friday)",
    },
    {
        "kicker": "GULF  ·  BACKGROUND", "accent": BLUE, "art": art_jet,
        "headline": "US F-16 down near Strait of Hormuz; pilot rescued",
        "body": ("An American F-16 went down near the Strait of Hormuz and its "
                 "pilot was rescued, US Central Command said."),
        "source": "Source: US Central Command  ·  6 December 2026 (reported 4–5 Dec)",
    },
    {
        "kicker": "SPORT  ·  NBA", "accent": RED, "art": art_hoop,
        "headline": "Thompson passes Allen for third on NBA three-point list",
        "body": ("Klay Thompson passed Ray Allen for third on the NBA three-point "
                 "list as the Heat beat the Wizards 125–121."),
        "source": "Source: AP  ·  6 December 2026",
    },
    {
        "kicker": "TECH", "accent": GREEN, "art": art_car,
        "headline": "Waymo lets teens ride solo in three Florida cities",
        "body": ("Waymo will now let teenagers ride alone in its driverless cars "
                 "in Miami, Orlando and Tampa."),
        "source": "Source: Waymo  ·  6 December 2026",
    },
]


def draw_masthead(draw):
    draw.rectangle([0, 0, W, 8], fill=INK)
    draw.text((W // 2, 52), "WORLD NEWS", font=font(FSB, 54), fill=INK, anchor="mm")
    # Newspaper furniture flanking the title (the title spans roughly
    # x=297..727, so both side labels sit clear of it).
    draw.text((28, 52), "VOL. I · NO. 6", font=font(FB, 15), fill=MUTED, anchor="lm")
    draw.text((W - 28, 52), "MORNING EDITION", font=font(FB, 15), fill=MUTED, anchor="rm")
    draw.text((W // 2, 100), "SUNDAY 6 DECEMBER 2026",
              font=font(FB, 26), fill=RED, anchor="mm")
    # Thin rules flanking the date line (the date spans roughly
    # x=347..677, so the rules stop well short of the text).
    draw.line([(28, 100), (290, 100)], fill=INK, width=2)
    draw.line([(734, 100), (W - 28, 100)], fill=INK, width=2)
    draw.line([(28, 132), (W - 28, 132)], fill=INK, width=4)
    draw.line([(28, 140), (W - 28, 140)], fill=INK, width=1)


def draw_lead(draw, art_left=False):
    x0, y0, x1, y1 = 28, 150, 996, 440
    draw.rectangle([x0, y0, x1, y1], outline=INK, width=3)
    draw.rectangle([x0, y0, x1, y0 + 38], fill=LEAD["accent"])
    draw.text((x0 + 14, y0 + 19), LEAD["kicker"], font=font(FB, 21),
              fill=(255, 255, 255), anchor="lm")
    if art_left:
        art_box = (x0 + 12, y0 + 50, x0 + 368, y1 - 12)
        tx, tw = x0 + 388, x1 - 14 - (x0 + 388)
    else:
        art_box = (x1 - 368, y0 + 50, x1 - 12, y1 - 12)
        tx, tw = x0 + 14, 570
    LEAD["art"](draw, art_box)
    draw.rectangle(art_box, outline=INK, width=1)
    y = y0 + 54
    y = block(draw, tx, y, tw, LEAD["headline"], font(FB, 32), INK, 38)
    y = block(draw, tx, y + 8, tw, LEAD["body"], font(FR, 18), (40, 40, 40), 24)
    draw.text((tx, y + 10), LEAD["source"], font=font(FB, 16), fill=RED)


def draw_small(draw, story, box, big=False):
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y1], outline=INK, width=2)
    draw.rectangle([x0, y0, x1, y0 + 30], fill=story["accent"])
    draw.text((x0 + 10, y0 + 15), story["kicker"], font=font(FB, 17 if not big else 19),
              fill=(255, 255, 255), anchor="lm")
    art_h = 72 if big else 58
    art_box = (x0 + 10, y0 + 40, x1 - 10, y0 + 40 + art_h)
    story["art"](draw, art_box)
    draw.rectangle(art_box, outline=INK, width=1)
    y = y0 + 40 + art_h + 8
    hf = font(FB, 22 if big else 19)
    bf = font(FR, 17 if big else 15)
    sf = font(FB, 15 if big else 13)
    y = block(draw, x0 + 10, y, (x1 - x0) - 20, story["headline"], hf, INK, 26 if big else 22)
    y = block(draw, x0 + 10, y + 4, (x1 - x0) - 20, story["body"], bf, (40, 40, 40), 21 if big else 18)
    block(draw, x0 + 10, y + 4, (x1 - x0) - 20, story["source"], sf, RED, 15)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)

    if VARIANT == 2:
        stories = [s for s in SMALL if s["kicker"] not in ("GULF  ·  BACKGROUND", "TECH")]
        draw_lead(draw)
        margin, gap = 28, 20
        top, cell_h = 452, 260
        cell_w = (W - 2 * margin - gap) // 2
        for i, s in enumerate(stories):
            col, row = i % 2, i // 2
            x0 = margin + col * (cell_w + gap)
            y0 = top + row * (cell_h + gap)
            draw_small(draw, s, (x0, y0, x0 + cell_w, y0 + cell_h), big=True)
    else:
        draw_lead(draw, art_left=(VARIANT == 3))
        margin, gap = 28, 16
        top, cell_h = 452, 260
        cell_w = (W - 2 * margin - 2 * gap) // 3
        for i, s in enumerate(SMALL):
            col, row = i % 3, i // 3
            x0 = margin + col * (cell_w + gap)
            y0 = top + row * (cell_h + gap)
            draw_small(draw, s, (x0, y0, x0 + cell_w, y0 + cell_h))

    draw.line([(28, 993), (W - 28, 993)], fill=INK, width=2)
    # Anchor "mm" centres the colophon in the 993..1024 strip; the old
    # top-anchored text at y=1009 ran past the bottom edge and its
    # descenders were clipped.
    draw.text((W // 2, 1008),
              "Sunday 6 December 2026  ·  All stories sourced and dated  ·  World news in one image",
              font=font(FR, 14), fill=MUTED, anchor="mm")

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    os.chmod(os.path.dirname(OUT_PATH), 0o755)
    img.save(OUT_PATH, format="PNG", optimize=True)
    os.chmod(OUT_PATH, 0o644)


if __name__ == "__main__":
    main()
