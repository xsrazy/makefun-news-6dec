#!/usr/bin/env python3
"""WORLD NEWS front page for Sunday 6 December 2026, in one image.

A complete, self-contained rewrite: the page is rasterised by hand with
nothing but the Python standard library.  A small 5x7 bitmap typeface is
embedded below, every illustration is built from filled rectangles,
circles, triangles and bars on an in-memory RGB canvas, and the PNG file
is encoded directly with zlib/struct.  No Pillow, no font files, no
network, no clock and no randomness, so two runs are byte-identical.

Layout (1024x1024, page margin 28 px on every side):
  * masthead: WORLD NEWS, the date line and the edition line
  * one lead story (Pakistan / Reko Diq) in a wide ruled box
  * a 3x2 grid with the six remaining stories of the day
  * a colophon strip whose baseline sits well inside the canvas

Usage:  python3 main.py     -> writes /output/entry.png (mode 0644)
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- canvas

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 28
OUT_PATH = "/output/entry.png"

PAPER = (247, 243, 234)
INK = (24, 24, 24)
BODY_INK = (40, 40, 40)
MUTED = (88, 84, 76)
RED = (178, 34, 34)
BLUE = (31, 78, 121)
GREEN = (34, 120, 74)
GOLD = (176, 132, 26)
SKY = (205, 224, 238)
SAND = (232, 222, 205)
WHITE = (255, 255, 255)


class Canvas:
    """A flat RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, width, height, colour):
        self.w = width
        self.h = height
        self.px = bytearray(bytes(colour) * (width * height))

    def put(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x0, y0, x1, y1, colour):
        x0, x1 = max(0, x0), min(self.w, x1)
        y0, y1 = max(0, y0), min(self.h, y1)
        if x0 >= x1 or y0 >= y1:
            return
        row = bytes(colour) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x0, y0, x1, y1, colour, thick=2):
        self.rect(x0, y0, x1, y0 + thick, colour)
        self.rect(x0, y1 - thick, x1, y1, colour)
        self.rect(x0, y0, x0 + thick, y1, colour)
        self.rect(x1 - thick, y0, x1, y1, colour)

    def disc(self, cx, cy, r, colour):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            span = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - span, y, cx + span + 1, y + 1, colour)

    def ring(self, cx, cy, r, colour, thick=3):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if (r - thick) ** 2 < d2 <= r * r:
                    self.put(x, y, colour)

    def tri(self, ax, ay, bx, by, cx, cy, colour):
        """Filled triangle via barycentric test over its bounding box."""
        x0, x1 = min(ax, bx, cx), max(ax, bx, cx)
        y0, y1 = min(ay, by, cy), max(ay, by, cy)
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if den == 0:
            return
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                w0 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                w1 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                if w0 >= 0 and w1 >= 0 and (1 - w0 - w1) >= 0:
                    self.put(x, y, colour)


def save_png(canvas, path):
    """Encode the canvas as a PNG using only zlib and struct."""

    def chunk(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload
                + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF))

    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter type 0 for every scanline
        raw += canvas.px[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                        8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


# ------------------------------------------------------- 5x7 bitmap type
# Each glyph is seven rows of five pixels, '#' = ink.  Only the characters
# the page actually prints are defined; en/em dashes reuse the hyphen.

GLYPHS = {
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".####"),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#.#.", "..#.."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "·": (".....", ".....", ".....", ".###.", ".###.", ".....", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
}
GLYPHS["–"] = GLYPHS["-"]
GLYPHS["—"] = GLYPHS["-"]


def text_width(text, scale, tracking):
    if not text:
        return 0
    return len(text) * (5 * scale + tracking) - tracking


def draw_text(cv, x, y, text, scale, colour, tracking=None):
    """Draw one line of bitmap text with its top-left corner at (x, y)."""
    if tracking is None:
        tracking = scale
    step = 5 * scale + tracking
    for ch in text:
        glyph = GLYPHS.get(ch, GLYPHS["?"])
        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == "#":
                    cv.rect(x + gx * scale, y + gy * scale,
                            x + (gx + 1) * scale, y + (gy + 1) * scale,
                            colour)
        x += step
    return x


def draw_centered(cv, cx, y, text, scale, colour, tracking=None):
    if tracking is None:
        tracking = scale
    return draw_text(cv, cx - text_width(text, scale, tracking) // 2,
                     y, text, scale, colour, tracking)


def wrap_text(text, scale, tracking, max_width):
    step = 5 * scale + tracking
    max_chars = max(1, (max_width + tracking) // step)
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if len(trial) <= max_chars:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_block(cv, x, y, max_width, text, scale, colour, leading,
               tracking=None):
    if tracking is None:
        tracking = scale
    for line in wrap_text(text, scale, tracking, max_width):
        draw_text(cv, x, y, line, scale, colour, tracking)
        y += leading
    return y


# ------------------------------------------------------------ story data
# The seven stories of Sunday 6 December 2026.  Wording, sources and
# dates are the record of the day and must not change.

LEAD = {
    "kicker": "LEAD STORY  ·  PAKISTAN",
    "headline": "Siege at Reko Diq copper mine enters third day",
    "body": ("Militants stormed Barrick's Reko Diq copper mine in Balochistan, "
             "holding about 30 staff hostage, among them Australians and South "
             "Africans. Five people were killed and 14 wounded; the siege was "
             "still under way on Sunday."),
    "source": "Source: Reuters / AP  ·  6 December 2026",
    "accent": RED,
    "art": "mine",
}

SMALL = [
    {
        "kicker": "THE GAMBIA", "accent": GREEN, "art": "ballot",
        "headline": "Gambia votes as Barrow seeks a third term",
        "body": ("Voters go to the polls today in The Gambia, where President "
                 "Adama Barrow is seeking a third term in office."),
        "source": "Source: Reuters  ·  6 December 2026",
    },
    {
        "kicker": "CUBA", "accent": BLUE, "art": "plane",
        "headline": "Canadian pilot drops leaflets over Havana",
        "body": ("A Canadian pilot scattered pro-democracy leaflets over Havana, "
                 "then made an emergency landing in the Florida Keys."),
        "source": "Source: AP  ·  6 December 2026",
    },
    {
        "kicker": "USA  ·  ECONOMY", "accent": GOLD, "art": "chart",
        "headline": "US shed 6,000 jobs in November",
        "body": ("America lost 6,000 jobs in November while unemployment fell to "
                 "4%, as the Federal Reserve weighs its next rate decision."),
        "source": "Source: AP / Bureau of Labor Statistics  ·  6 December 2026 (reported Friday)",
    },
    {
        "kicker": "GULF  ·  BACKGROUND", "accent": BLUE, "art": "jet",
        "headline": "US F-16 down near Strait of Hormuz; pilot rescued",
        "body": ("An American F-16 went down near the Strait of Hormuz and its "
                 "pilot was rescued, US Central Command said."),
        "source": "Source: US Central Command  ·  6 December 2026 (reported 4–5 Dec)",
    },
    {
        "kicker": "SPORT  ·  NBA", "accent": RED, "art": "hoop",
        "headline": "Thompson passes Allen for third on NBA three-point list",
        "body": ("Klay Thompson passed Ray Allen for third on the NBA three-point "
                 "list as the Heat beat the Wizards 125–121."),
        "source": "Source: AP  ·  6 December 2026",
    },
    {
        "kicker": "TECH", "accent": GREEN, "art": "car",
        "headline": "Waymo lets teens ride solo in three Florida cities",
        "body": ("Waymo will now let teenagers ride alone in its driverless cars "
                 "in Miami, Orlando and Tampa."),
        "source": "Source: Waymo  ·  6 December 2026",
    },
]


# ------------------------------------------------------------- artwork
# Each miniature is a handful of flat shapes inside its box; coordinates
# are fractions of the box so the same routine serves lead and grid art.

def _box_fn(box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    return (lambda f: int(x0 + f * w)), (lambda f: int(y0 + f * h)), w, h


def art_mine(cv, box):
    X, Y, w, h = _box_fn(box)
    cv.rect(*box[:2], *box[2:], SAND)
    cv.tri(X(0.00), Y(1.0), X(0.20), Y(0.30), X(0.40), Y(1.0), (176, 148, 108))
    cv.tri(X(0.25), Y(1.0), X(0.53), Y(0.12), X(0.82), Y(1.0), (150, 122, 84))
    cv.tri(X(0.60), Y(1.0), X(0.84), Y(0.32), X(1.00), Y(1.0), (176, 148, 108))
    for i, tw in enumerate((0.84, 0.70, 0.56, 0.42)):
        yy = Y(0.62 + i * 0.095)
        cv.rect(X((1 - tw) / 2), yy, X((1 + tw) / 2), yy + max(2, h // 11),
                (196, 110, 52) if i % 2 == 0 else (168, 88, 40))
    cv.rect(X(0.02), Y(0.55), X(0.98), Y(0.55) + 3, INK)
    cv.rect(X(0.02), Y(0.63), X(0.98), Y(0.63) + 3, INK)
    cv.disc(X(0.18), Y(0.18), max(6, w // 12), RED)
    cv.disc(X(0.18), Y(0.18), max(3, w // 22), (232, 150, 40))


def art_ballot(cv, box):
    X, Y, w, h = _box_fn(box)
    cv.rect(*box[:2], *box[2:], (235, 240, 244))
    cv.rect(X(0.28), Y(0.38), X(0.82), Y(0.98), BLUE)
    cv.rect(X(0.24), Y(0.28), X(0.86), Y(0.40), (20, 56, 88))
    cv.rect(X(0.48), Y(0.31), X(0.62), Y(0.38), PAPER)
    cv.rect(X(0.46), Y(0.04), X(0.64), Y(0.30), WHITE)
    cv.frame(X(0.46), Y(0.04), X(0.64), Y(0.30), INK, 2)
    cv.rect(X(0.49), Y(0.14), X(0.61), Y(0.14) + 2, INK)
    cv.rect(X(0.49), Y(0.21), X(0.61), Y(0.21) + 2, INK)
    for cx in (X(0.09), X(0.97)):
        cv.disc(cx, Y(0.66), max(4, w // 28), GREEN)
        cv.rect(cx - max(4, w // 28), Y(0.75), cx + max(4, w // 28), Y(0.98), GREEN)


def art_plane(cv, box):
    X, Y, w, h = _box_fn(box)
    cv.rect(*box[:2], *box[2:], SKY)
    cv.rect(box[0], Y(0.80), box[2], box[3], (70, 130, 180))
    px, py = X(0.46), Y(0.34)
    cv.rect(px - w // 4, py - max(3, h // 14), px + w // 4, py + max(3, h // 14), WHITE)
    cv.tri(px + w // 5, py - 2, px + int(w * 0.37), py - h // 4, px + int(w * 0.37), py, WHITE)
    cv.tri(px - int(w * 0.26), py - 2, px - int(w * 0.37), py - h // 5,
           px - int(w * 0.34), py + 2, WHITE)
    for fx, fy in [(0.12, 0.58), (0.30, 0.70), (0.52, 0.60), (0.74, 0.70), (0.92, 0.58)]:
        cv.rect(X(fx), Y(fy), X(fx) + max(6, w // 16), Y(fy) + max(8, h // 7), WHITE)
        cv.frame(X(fx), Y(fy), X(fx) + max(6, w // 16), Y(fy) + max(8, h // 7), INK, 1)


def art_chart(cv, box):
    X, Y, w, h = _box_fn(box)
    cv.rect(*box[:2], *box[2:], (235, 240, 244))
    for fy in (0.20, 0.46, 0.72):
        cv.rect(X(0.05), Y(fy), X(0.95), Y(fy) + 1, (200, 208, 214))
    pts = [(X(0.07), Y(0.28)), (X(0.27), Y(0.38)), (X(0.44), Y(0.34)),
           (X(0.63), Y(0.60)), (X(0.82), Y(0.68)), (X(0.94), Y(0.88))]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        steps = max(abs(bx - ax), abs(by - ay), 1)
        for i in range(steps + 1):
            cv.disc(ax + (bx - ax) * i // steps, ay + (by - ay) * i // steps, 3, RED)
    cv.disc(X(0.85), Y(0.26), max(7, w // 11), GOLD)
    draw_centered_in(cv, X(0.85), Y(0.26), "$", max(1, h // 22), WHITE)


def art_jet(cv, box):
    X, Y, w, h = _box_fn(box)
    cv.rect(*box[:2], *box[2:], SKY)
    cv.rect(box[0], Y(0.76), box[2], box[3], (60, 110, 160))
    jx, jy = X(0.52), Y(0.42)
    cv.tri(jx - w // 3, jy + 4, jx + w // 6, jy - h // 6, jx + w // 3, jy, (120, 124, 128))
    cv.tri(jx - w // 3, jy + 4, jx + w // 9, jy + h // 7, jx - w // 9, jy + h // 6,
           (120, 124, 128))
    cv.tri(jx, jy - 2, jx + w // 14, jy - h // 4, jx + w // 8, jy, (120, 124, 128))
    cv.ring(X(0.83), Y(0.62), max(6, w // 14), RED, 3)
    cv.rect(X(0.83) - 2, Y(0.62), X(0.83) + 2, Y(0.86), INK)
    cv.disc(X(0.83), Y(0.90), max(3, w // 30), RED)


def art_hoop(cv, box):
    X, Y, w, h = _box_fn(box)
    cv.rect(*box[:2], *box[2:], (238, 228, 210))
    cv.rect(box[0], Y(0.72), box[2], box[3], (196, 110, 52))
    cv.rect(X(0.62), Y(0.08), X(0.92), Y(0.46), WHITE)
    cv.frame(X(0.62), Y(0.08), X(0.92), Y(0.46), INK, 2)
    cv.frame(X(0.73), Y(0.24), X(0.81), Y(0.38), RED, 3)
    cv.ring(X(0.77), Y(0.44), max(5, w // 16), RED, 3)
    bx, by = X(0.30), Y(0.36)
    cv.disc(bx, by, max(7, w // 11), (232, 120, 40))
    cv.ring(bx, by, max(7, w // 11), (150, 70, 20), 2)
    cv.rect(bx - max(7, w // 11), by - 1, bx + max(7, w // 11), by + 2, (150, 70, 20))
    cv.rect(X(0.15), Y(0.56), X(0.23), Y(0.92), BLUE)
    draw_centered_in(cv, X(0.19), Y(0.74), "3", max(1, h // 20), WHITE)


def art_car(cv, box):
    X, Y, w, h = _box_fn(box)
    cv.rect(*box[:2], *box[2:], (232, 238, 232))
    cv.rect(box[0], Y(0.68), box[2], box[3], (90, 90, 96))
    for i in range(6):
        dx = X(0.03 + i * 0.17)
        cv.rect(dx, Y(0.82), dx + max(6, w // 11), Y(0.82) + max(2, h // 16), WHITE)
    cx, cy = X(0.58), Y(0.56)
    cv.rect(cx - w // 3, cy, cx + w // 3, cy + max(4, h // 9), BLUE)
    cv.tri(cx - w // 4, cy, cx - w // 16, cy - h // 5, cx + w // 6, cy, BLUE)
    cv.rect(cx - w // 5, cy - h // 7, cx - w // 24, cy - 1, SKY)
    cv.rect(cx + w // 24, cy - h // 7, cx + w // 6, cy - 1, SKY)
    for wx in (cx - w // 5, cx + w // 6):
        cv.disc(wx, cy + max(4, h // 9), max(5, w // 18), INK)
        cv.disc(wx, cy + max(4, h // 9), max(2, w // 36), (160, 160, 160))
    cv.disc(cx, Y(0.20), max(4, w // 20), GOLD)


def draw_centered_in(cv, cx, cy, text, scale, colour):
    """One short label centred on a point (used inside artwork)."""
    tw = text_width(text, scale, scale)
    draw_text(cv, cx - tw // 2, cy - (7 * scale) // 2, text, scale, colour)


ARTWORK = {
    "mine": art_mine, "ballot": art_ballot, "plane": art_plane,
    "chart": art_chart, "jet": art_jet, "hoop": art_hoop, "car": art_car,
}


# --------------------------------------------------------------- layout

def masthead(cv):
    cv.rect(0, 0, PAGE_W, 8, INK)
    draw_centered(cv, PAGE_W // 2, 18, "WORLD NEWS", 9, INK)
    draw_text(cv, MARGIN, 96, "VOL. I - NO. 6", 2, MUTED, tracking=1)
    label = "MORNING EDITION"
    draw_text(cv, PAGE_W - MARGIN - text_width(label, 2, 1), 96,
              label, 2, MUTED, tracking=1)
    draw_centered(cv, PAGE_W // 2, 92, "SUNDAY 6 DECEMBER 2026", 3, RED)
    # Thin rules flanking the date line.  The date spans roughly
    # x=315..708, so both rules stop well clear of the lettering.
    cv.rect(MARGIN, 101, 280, 103, INK)
    cv.rect(PAGE_W - 280, 101, PAGE_W - MARGIN, 103, INK)
    cv.rect(MARGIN, 128, PAGE_W - MARGIN, 132, INK)
    cv.rect(MARGIN, 136, PAGE_W - MARGIN, 137, INK)


def lead_story(cv):
    x0, y0, x1, y1 = MARGIN, 148, PAGE_W - MARGIN, 438
    cv.frame(x0, y0, x1, y1, INK, 3)
    cv.rect(x0, y0, x1, y0 + 38, LEAD["accent"])
    draw_text(cv, x0 + 14, y0 + 12, LEAD["kicker"], 2, WHITE, tracking=1)
    art_box = (x1 - 368, y0 + 50, x1 - 12, y1 - 12)
    ARTWORK[LEAD["art"]](cv, art_box)
    cv.frame(*art_box, INK, 1)
    tx, tw = x0 + 14, 570
    y = y0 + 54
    y = draw_block(cv, tx, y, tw, LEAD["headline"], 3, INK, 27)
    y = draw_block(cv, tx, y + 8, tw, LEAD["body"], 2, BODY_INK, 18)
    draw_block(cv, tx, y + 10, tw, LEAD["source"], 2, RED, 18, tracking=1)


def small_story(cv, story, box):
    x0, y0, x1, y1 = box
    inner_w = (x1 - x0) - 20
    cv.frame(x0, y0, x1, y1, INK, 2)
    cv.rect(x0, y0, x1, y0 + 30, story["accent"])
    draw_text(cv, x0 + 10, y0 + 8, story["kicker"], 2, WHITE, tracking=1)
    art_box = (x0 + 10, y0 + 38, x1 - 10, y0 + 76)
    ARTWORK[story["art"]](cv, art_box)
    cv.frame(*art_box, INK, 1)
    y = y0 + 82
    y = draw_block(cv, x0 + 10, y, inner_w, story["headline"], 2, INK, 16)
    y = draw_block(cv, x0 + 10, y + 3, inner_w, story["body"], 2, BODY_INK, 15)
    draw_block(cv, x0 + 10, y + 3, inner_w, story["source"], 2, RED, 15,
               tracking=0)


def colophon(cv):
    # Rule at y=986; the 14 px tall line of text starts at y=996 and its
    # lowest pixel lands at y=1009, a clear 15 px above the bottom edge.
    cv.rect(MARGIN, 986, PAGE_W - MARGIN, 988, INK)
    draw_centered(cv, PAGE_W // 2, 996,
                  "Sunday 6 December 2026  ·  All stories sourced and dated"
                  "  ·  World news in one image",
                  2, MUTED, tracking=1)


def build_page():
    cv = Canvas(PAGE_W, PAGE_H, PAPER)
    masthead(cv)
    lead_story(cv)
    gap, top, cell_h = 16, 450, 260
    cell_w = (PAGE_W - 2 * MARGIN - 2 * gap) // 3
    for i, story in enumerate(SMALL):
        col, row = i % 3, i // 3
        x0 = MARGIN + col * (cell_w + gap)
        y0 = top + row * (cell_h + gap)
        small_story(cv, story, (x0, y0, x0 + cell_w, y0 + cell_h))
    colophon(cv)
    return cv


def main():
    folder = os.path.dirname(OUT_PATH)
    os.makedirs(folder, exist_ok=True)
    os.chmod(folder, 0o755)
    save_png(build_page(), OUT_PATH)
    os.chmod(OUT_PATH, 0o644)


if __name__ == "__main__":
    main()
