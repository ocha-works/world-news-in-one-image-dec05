#!/usr/bin/env python3
"""Draw the front page of 5 December 2026 world news as a 1024x1024 PNG.

Pure Python standard library only. The picture is drawn with a hand-built
5x7 bitmap font and simple geometric pictograms, then encoded as PNG with
zlib/struct. Running this file writes entry.png next to it.
Deterministic: the same code always produces the same bytes.
"""

import os
import struct
import zlib

W, H = 1024, 1024

INK = (18, 18, 18)
PAPER = (252, 250, 244)
RED = (176, 32, 32)
GREY = (110, 110, 105)
LIGHT = (214, 210, 200)
BLUE = (38, 74, 128)
ORANGE = (214, 110, 20)
TEAL = (24, 120, 110)

# ---------------------------------------------------------------- font ----
# Each glyph is 7 rows of 5 pixels, '#' = on, '.' = off.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".#...", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...##.", "..#..", ".....", "..#.."),
    '-': (".....", ".....", ".....", ".####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    '%': ("##..#", "##.#.", "....#", "...#.", "..#..", ".#.#.", "#..##"),
    '&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '$': ("..#..", ".####", "#.#...", ".###.", "...#.", "####.", "..#.."),
    ';': (".....", ".##..", ".....", ".##..", ".##..", "..#..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '*': (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '~': (".....", ".....", ".##.#", "#.##.", ".....", ".....", "....."),
}

CHAR_W = 6  # advance per character, in font units


def text_width(text, scale):
    return len(text) * CHAR_W * scale


# ------------------------------------------------------------- canvas -----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            for t in range(thick):
                self.set(x, y + t, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, color)

    def glyph(self, ch, x, y, scale, color):
        rows = FONT.get(ch, FONT['?'])
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == '1':
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, s, x, y, scale, color):
        cx = x
        for ch in s:
            self.glyph(ch, cx, y, scale, color)
            cx += CHAR_W * scale
        return cx

    def text_center(self, s, cx, y, scale, color):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, color)


def wrap(text, max_chars):
    """Greedy word wrap returning a list of lines, each <= max_chars."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_paragraph(cv, text, x, y, width, scale, color, leading=None):
    """Draw wrapped body text; returns y just below the last line."""
    max_chars = width // (CHAR_W * scale)
    line_h = 7 * scale + (leading if leading is not None else 2 * scale)
    for line in wrap(text, max_chars):
        cv.text(line, x, y, scale, color)
        y += line_h
    return y


# ----------------------------------------------------------- pictograms ----
def pic_mine(cv, x, y, s):
    """Mountain with a mine entrance."""
    cv.triangle(x, y + 8 * s, x + 4 * s, y, x + 8 * s, y + 8 * s, GREY)
    cv.triangle(x + 3 * s, y + 8 * s, x + 7 * s, y + 3 * s, x + 11 * s, y + 8 * s, INK)
    cv.rect(x + 4 * s, y + 5 * s, 3 * s, 3 * s, PAPER)
    cv.rect(x + 5 * s, y + 6 * s, 1 * s, 2 * s, INK)


def pic_ship_fire(cv, x, y, s):
    """Ship hull with flames above it."""
    cv.rect(x, y + 7 * s, 12 * s, 3 * s, BLUE)
    cv.rect(x + 2 * s, y + 5 * s, 2 * s, 2 * s, BLUE)
    cv.rect(x + 8 * s, y + 5 * s, 2 * s, 2 * s, BLUE)
    cv.triangle(x + 3 * s, y + 5 * s, x + 5 * s, y, x + 7 * s, y + 5 * s, ORANGE)
    cv.triangle(x + 7 * s, y + 5 * s, x + 9 * s, y + 1 * s, x + 11 * s, y + 5 * s, RED)


def pic_jet(cv, x, y, s):
    """Jet in flight, nose to the right."""
    cv.triangle(x + 8 * s, y + 4 * s, x + 12 * s, y + 5 * s, x + 8 * s, y + 6 * s, INK)
    cv.rect(x, y + 4 * s, 9 * s, 2 * s, INK)
    cv.triangle(x + 3 * s, y + 6 * s, x + 5 * s, y + 6 * s, x + 4 * s, y + 9 * s, INK)
    cv.triangle(x + 6 * s, y + 4 * s, x + 8 * s, y + 4 * s, x + 7 * s, y + 1 * s, INK)
    cv.line(x, y + 5 * s, x - 3 * s, y + 5 * s, RED, 1)


def pic_tunnel(cv, x, y, s):
    """Tunnel mouth with fire inside."""
    cv.rect(x, y, 12 * s, 10 * s, INK)
    cv.rect(x + 2 * s, y + 2 * s, 8 * s, 8 * s, PAPER)
    cv.triangle(x + 4 * s, y + 9 * s, x + 6 * s, y + 4 * s, x + 8 * s, y + 9 * s, ORANGE)
    cv.triangle(x + 7 * s, y + 9 * s, x + 9 * s, y + 6 * s, x + 10 * s, y + 9 * s, RED)


def pic_blast(cv, x, y, s):
    """Explosion starburst."""
    cx, cy = x + 6 * s, y + 5 * s
    for ang in range(0, 360, 30):
        import math
        r = 5 * s
        ex = int(cx + r * math.cos(math.radians(ang)))
        ey = int(cy + r * math.sin(math.radians(ang)))
        cv.line(cx, cy, ex, ey, RED, 2)
    cv.circle(cx, cy, 2 * s, ORANGE)


def pic_flood(cv, x, y, s):
    """Wavy water lines over a tent."""
    cv.triangle(x + 1 * s, y + 6 * s, x + 6 * s, y, x + 11 * s, y + 6 * s, TEAL)
    for k, yy in enumerate((y + 7 * s, y + 9 * s)):
        for xx in range(x, x + 12 * s, 2):
            cv.set(xx + (k % 2), yy, BLUE)
            cv.set(xx + 1 + (k % 2), yy + 1, BLUE)


def pic_ballot(cv, x, y, s):
    """Ballot drum with a marble dropping in."""
    cv.rect(x + 1 * s, y + 4 * s, 10 * s, 6 * s, BLUE)
    cv.rect(x + 1 * s, y + 3 * s, 10 * s, 1 * s, INK)
    cv.circle(x + 6 * s, y + 1 * s, 1 * s, RED)
    cv.rect(x + 5 * s, y + 6 * s, 2 * s, 2 * s, PAPER)


def pic_seal(cv, x, y, s):
    """Podium / seal for the White House appointment."""
    cv.rect(x + 1 * s, y + 7 * s, 10 * s, 2 * s, INK)
    cv.rect(x + 4 * s, y + 4 * s, 4 * s, 3 * s, INK)
    cv.circle(x + 6 * s, y + 2 * s, 2 * s, RED)


# -------------------------------------------------------------- layout ----
LEAD_BODY = (
    "Gunmen from the Balochistan Liberation Front attacked the Reko Diq "
    "copper-gold mine in Balochistan early on Saturday, killing five "
    "people and seizing about two dozen workers, including foreign "
    "nationals. The prime minister said freeing the hostages was "
    "the top priority."
)

STORIES = [
    {
        "kicker": "GULF SHIPPING",
        "headline": "TANKERS ABLAZE OFF UAE",
        "body": "Two oil tankers caught fire off the UAE coast after "
                "attacks near the Strait of Hormuz, maritime agencies "
                "said.",
        "pic": pic_ship_fire,
    },
    {
        "kicker": "GULF CRISIS",
        "headline": "IRAN: US JET DOWNED BY FRIENDLY FIRE",
        "body": "Iran said on Saturday the US F-16 lost near Hormuz "
                "was hit by friendly fire. The pilot was rescued.",
        "pic": pic_jet,
    },
    {
        "kicker": "CHINA",
        "headline": "TUNNEL FIRE IN CHINA KILLS 26",
        "body": "A truck carrying plastic goods caught fire inside a "
                "highway tunnel in Fujian, killing at least 26 "
                "people, state media said.",
        "pic": pic_tunnel,
    },
    {
        "kicker": "UKRAINE",
        "headline": "RUSSIAN STRIKES KILL FOUR IN KYIV",
        "body": "Russian strikes hit Kyiv and the nearby city of "
                "Kaniv, killing at least four people, Ukrainian "
                "officials said.",
        "pic": pic_blast,
    },
    {
        "kicker": "GAZA",
        "headline": "FLOODS SWAMP GAZA CAMPS",
        "body": "Storms flooded twelve displacement camps in Gaza "
                "overnight, and health officials reported rising "
                "meningitis cases.",
        "pic": pic_flood,
    },
    {
        "kicker": "THE GAMBIA",
        "headline": "GAMBIA ELECTION DAY",
        "body": "Gambians voted for president, with Adama Barrow "
                "seeking a third five-year term. Voters cast marbles "
                "into drums.",
        "pic": pic_ballot,
    },
    {
        "kicker": "WASHINGTON",
        "headline": "TRUMP NAMES WALTZ PRESS SECRETARY",
        "body": "Trump named UN Ambassador Mike Waltz as the next "
                "White House press secretary. He takes office on "
                "1 January 2027.",
        "pic": pic_seal,
    },
]


def draw_masthead(cv):
    cv.text_center("THE WORLD IN ONE PAGE", W // 2, 26, 5, INK)
    cv.hline(48, 92, W - 96, INK, 3)
    cv.text_center("SATURDAY, 5 DECEMBER 2026", W // 2, 106, 3, RED)
    cv.text_center("WORLD NEWS OF THE DAY, IN ONE IMAGE", W // 2, 140, 2, GREY)
    cv.hline(48, 176, W - 96, INK, 2)


def draw_lead(cv):
    y0 = 190
    cv.text("LEAD  -  PAKISTAN", 48, y0, 2, RED)
    cv.text("MILITANTS STORM MINE,", 48, y0 + 26, 4, INK)
    cv.text("TAKE 24 HOSTAGES", 48, y0 + 62, 4, INK)
    pic_mine(cv, 800, y0 + 8, 9)
    cv.text("REKO DIQ", 800, y0 + 92, 2, GREY)
    draw_paragraph(cv, LEAD_BODY, 48, y0 + 110, 700, 2, INK)
    cv.hline(48, y0 + 226, W - 96, INK, 2)


def draw_story(cv, st, x, y, w, h, hscale=3, pscale=5):
    """One story cell. Headlines wrap clear of the pictogram at top right;
    the body starts below the headline block."""
    pic_w = 12 * pscale
    cv.text(st["kicker"], x, y, 2, RED)
    st["pic"](cv, x + w - pic_w, y, pscale)
    head_w = w - pic_w - 8
    hy = draw_paragraph(cv, st["headline"], x, y + 22, head_w, hscale, INK)
    draw_paragraph(cv, st["body"], x, hy + 6, w, 2, INK)


def draw_page(cv):
    draw_masthead(cv)
    draw_lead(cv)
    # Middle grid: stories 0-3 in a 2x2 grid.
    gx, gy = 48, 428
    cw, ch = 452, 160
    for i, st in enumerate(STORIES[:4]):
        x = gx + (i % 2) * (cw + 24)
        y = gy + (i // 2) * (ch + 12)
        draw_story(cv, st, x, y, cw, ch)
        if i % 2 == 0:
            cv.line(x + cw + 12, y, x + cw + 12, y + ch - 8, LIGHT, 1)
    cv.hline(48, gy + 2 * ch + 12, W - 96, INK, 2)
    # Bottom row: stories 4-6 in three columns, smaller headlines.
    bx, by = 48, 780
    bw = 288
    for i, st in enumerate(STORIES[4:]):
        x = bx + i * (bw + 20)
        draw_story(cv, st, x, by, bw, 150, hscale=2, pscale=4)
        if i:
            cv.line(x - 10, by, x - 10, by + 150, LIGHT, 1)
    cv.hline(48, 950, W - 96, INK, 2)
    cv.text_center(
        "COMPILED FROM WIRE REPORTS  -  5 DECEMBER 2026", W // 2, 964, 2, GREY)


# ------------------------------------------------------------ PNG out ------
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def build_png():
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    return encode_png(cv)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.png"), "wb") as f:
        f.write(build_png())


if __name__ == "__main__":
    main()
