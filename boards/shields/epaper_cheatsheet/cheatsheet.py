#!/usr/bin/env python3
"""
Draws the combo cheat sheet shown on the Halcyon ePaper display and writes it
as an LVGL 1-bit image (widgets/cheatsheet.c) plus a preview (cheatsheet.png).

The display is read in portrait: 88 px wide, 164 px tall below the battery
strip. The image is drawn upright here and rotated 90 degrees counter-clockwise
for storage, matching the stock Halcyon art (see the module's ePaper README).

Edit COMBOS / NOTES below when combos.dtsi changes, then run:
    python3 boards/shields/epaper_cheatsheet/cheatsheet.py
Requires Pillow.
"""

from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
W, H = 88, 164  # portrait, as seen on the keyboard

# --- Fonts -------------------------------------------------------------------
# '#' = ink. Small 3x5 font for key legends and notes, 5x7 for combo outputs.

F3 = {
    "A": ".#.|#.#|###|#.#|#.#", "B": "##.|#.#|##.|#.#|##.", "C": ".##|#..|#..|#..|.##",
    "D": "##.|#.#|#.#|#.#|##.", "E": "###|#..|##.|#..|###", "F": "###|#..|##.|#..|#..",
    "G": ".##|#..|#.#|#.#|.##", "H": "#.#|#.#|###|#.#|#.#", "I": "###|.#.|.#.|.#.|###",
    "J": "..#|..#|..#|#.#|.#.", "K": "#.#|#.#|##.|#.#|#.#", "L": "#..|#..|#..|#..|###",
    "M": "#.#|###|#.#|#.#|#.#", "N": "##.|#.#|#.#|#.#|#.#", "O": ".#.|#.#|#.#|#.#|.#.",
    "P": "##.|#.#|##.|#..|#..", "Q": ".#.|#.#|#.#|##.|.##", "R": "##.|#.#|##.|#.#|#.#",
    "S": ".##|#..|.#.|..#|##.", "T": "###|.#.|.#.|.#.|.#.", "U": "#.#|#.#|#.#|#.#|###",
    "V": "#.#|#.#|#.#|#.#|.#.", "W": "#.#|#.#|#.#|###|#.#", "X": "#.#|#.#|.#.|#.#|#.#",
    "Y": "#.#|#.#|.#.|.#.|.#.", "Z": "###|..#|.#.|#..|###",
    ";": "...|.#.|...|.#.|#..", ",": "...|...|...|.#.|#..", ".": "...|...|...|...|.#.",
    "/": "..#|..#|.#.|#..|#..", ":": "...|.#.|...|.#.|...", "+": "...|.#.|###|.#.|...",
    "-": "...|...|###|...|...", "=": "...|###|...|###|...", "(": ".#.|#..|#..|#..|.#.",
    ")": ".#.|..#|..#|..#|.#.", "[": "##.|#..|#..|#..|##.", "]": ".##|..#|..#|..#|.##",
    "{": ".##|.#.|#..|.#.|.##", "}": "##.|.#.|..#|.#.|##.", "<": "..#|.#.|#..|.#.|..#",
    ">": "#..|.#.|..#|.#.|#..", "`": "#..|.#.|...|...|...", " ": "...|...|...|...|...",
}

F5 = {
    "'": "..#..|..#..|..#..|.....|.....|.....|.....",
    '"': ".#.#.|.#.#.|.#.#.|.....|.....|.....|.....",
    "{": "...##|..#..|..#..|.#...|..#..|..#..|...##",
    "}": "##...|..#..|..#..|...#.|..#..|..#..|##...",
    "(": "...#.|..#..|.#...|.#...|.#...|..#..|...#.",
    ")": ".#...|..#..|...#.|...#.|...#.|..#..|.#...",
    "[": ".###.|.#...|.#...|.#...|.#...|.#...|.###.",
    "]": ".###.|...#.|...#.|...#.|...#.|...#.|.###.",
    "@": ".###.|#...#|#.###|#.#.#|#.###|#....|.###.",
    "#": ".#.#.|.#.#.|#####|.#.#.|#####|.#.#.|.#.#.",
    "$": "..#..|.####|#.#..|.###.|..#.#|####.|..#..",
    "%": "##...|##..#|...#.|..#..|.#...|#..##|...##",
    "`": ".#...|..#..|...#.|.....|.....|.....|.....",
    "\\": ".....|#....|.#...|..#..|...#.|....#|.....",
    "=": ".....|.....|#####|.....|#####|.....|.....",
    "~": ".....|.....|.#...|#.#.#|...#.|.....|.....",
    "^": "..#..|.#.#.|#...#|.....|.....|.....|.....",
    "+": ".....|..#..|..#..|#####|..#..|..#..|.....",
    "*": ".....|..#..|#.#.#|.###.|#.#.#|..#..|.....",
    "&": ".##..|#..#.|#.#..|.#...|#.#.#|#..#.|.##.#",
    "_": ".....|.....|.....|.....|.....|.....|#####",
    "-": ".....|.....|.....|#####|.....|.....|.....",
    "!": "..#..|..#..|..#..|..#..|..#..|.....|..#..",
    "|": "..#..|..#..|..#..|..#..|..#..|..#..|..#..",
    "Å": "..#..|.#.#.|..#..|.#.#.|#...#|#####|#...#",
    "Æ": ".####|#.#..|#.#..|####.|#.#..|#.#..|#.###",
    "Ø": ".####|#..##|#.#.#|#.#.#|#.#.#|##..#|####.",
}

img = Image.new("1", (W, H), 1)  # 1 = white paper, 0 = ink


def glyph(font, ch, x, y, ink=0):
    for dy, row in enumerate(font[ch].split("|")):
        for dx, px in enumerate(row):
            if px == "#":
                img.putpixel((x + dx, y + dy), ink)


def text3(s, x, y, ink=0):
    for i, ch in enumerate(s):
        glyph(F3, ch, x + 4 * i, y, ink)


def text3_width(s):
    return 4 * len(s) - 1


def rect(x, y, w, h, ink=0):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            img.putpixel((xx, yy), ink)


# --- Layout ------------------------------------------------------------------
# Each half: 5 key columns with 4 gaps between them, 3 key rows with 2 gaps.
# Keys are small black boxes with a white legend; combo outputs sit in the gap
# between the two keys that trigger them.

KEY_W, KEY_H, GAP_W, GAP_H = 7, 9, 13, 10
HALF_W = 5 * KEY_W + 4 * GAP_W  # 87
X0 = (W - HALF_W) // 2


def col_x(c):
    return X0 + c * (KEY_W + GAP_W)


def gap_x(c):  # gap between column c and c + 1
    return col_x(c) + KEY_W


def row_y(top, r):
    return top + r * (KEY_H + GAP_H)


def draw_half(top, keys, horizontal, vertical):
    for r, row in enumerate(keys):
        for c, ch in enumerate(row):
            rect(col_x(c), row_y(top, r), KEY_W, KEY_H)
            glyph(F3, ch, col_x(c) + 2, row_y(top, r) + 2, ink=1)
    # horizontal[row][gap] = label, 1 char in the 5x7 font or up to 3 in 3x5
    for r, gaps in enumerate(horizontal):
        for g, label in enumerate(gaps):
            if not label:
                continue
            y = row_y(top, r)
            if len(label) == 1 and label in F5:
                glyph(F5, label, gap_x(g) + (GAP_W - 5) // 2, y + 1)
            else:
                text3(label, gap_x(g) + (GAP_W - text3_width(label)) // 2, y + 2)
    # vertical[row_gap][column] = 1 char in the 5x7 font
    for rg, cols in enumerate(vertical):
        for c, label in enumerate(cols):
            if label:
                glyph(F5, label, col_x(c) + (KEY_W - 5) // 2, row_y(top, rg) + KEY_H + (GAP_H - 7) // 2)


# Combos from config/combos.dtsi (BASE layer view).
LEFT_KEYS = ["QWERT", "ASDFG", "ZXCVB"]
LEFT_H = [
    ["ESC", "'", '"', ""],  # Q+W, W+E, E+R
    ["```", "TAB", "RET", ""],  # A+S, S+D, D+F
    ["", "CPY", "PST", ""],  # X+C, C+V
]
LEFT_V = [
    ["", "@", "#", "$", "%"],  # W/S E/D R/F T/G
    ["", "`", "\\", "=", "~"],  # S/X D/C F/V G/B
]

RIGHT_KEYS = ["YUIOP", "HJKL;", "NM,./"]
RIGHT_H = [
    ["", "{", "}", "Å"],  # U+I, I+O, O+P
    ["", "(", ")", "Æ"],  # J+K, K+L, L+;
    ["", "[", "]", "Ø"],  # M+, ,+. .+/
]
RIGHT_V = [
    ["^", "+", "*", "&", ""],  # Y/H U/J I/K O/L
    ["_", "-", "!", "|", ""],  # H/N J/M K/, L/.
]

# Combos on keys that aren't neighbours, and layer notes (3x5 font, 21 chars).
NOTES = [
    "W+R MOUSE  X+V CUT",
    "U+O {} J+L () M+. []",
    "NAV: ( ) -> < >",
    "SPC:NAV  BSPC:FN",
    "FN+NUM:SYS",
]

HALF_H = 3 * KEY_H + 2 * GAP_H  # 47
draw_half(2, LEFT_KEYS, LEFT_H, LEFT_V)
draw_half(2 + HALF_H + 8, RIGHT_KEYS, RIGHT_H, RIGHT_V)

y = 2 + 2 * HALF_H + 8 + 8
rect(X0, y - 4, HALF_W, 1)  # rule above the notes
for line in NOTES:
    assert text3_width(line) <= W, line
    text3(line, X0, y)
    y += 7
assert y <= H, y

# --- Output ------------------------------------------------------------------

img.save(HERE / "cheatsheet.png")

stored = img.rotate(90, expand=True)  # 164 x 88, as the display expects
sw, sh = stored.size
stride = (sw + 7) // 8
data = []
for yy in range(sh):
    for bx in range(stride):
        byte = 0
        for bit in range(8):
            xx = bx * 8 + bit
            px = stored.getpixel((xx, yy)) if xx < sw else 1
            byte |= (1 if px else 0) << (7 - bit)
        data.append(byte)

rows = [", ".join(f"0x{b:02x}" for b in data[i:i + 16]) for i in range(0, len(data), 16)]
body = ",\n    ".join(rows)
c = f"""/*
 * Combo cheat sheet for the Halcyon ePaper display.
 * Generated by cheatsheet.py; edit that script instead of this file.
 * SPDX-License-Identifier: MIT
 */

#include <lvgl.h>

#ifndef LV_ATTRIBUTE_MEM_ALIGN
#define LV_ATTRIBUTE_MEM_ALIGN
#endif

static const LV_ATTRIBUTE_MEM_ALIGN LV_ATTRIBUTE_LARGE_CONST uint8_t cheatsheet_map[] = {{
#if CONFIG_HALCYON_EPAPER_WIDGET_INVERTED
    0xff, 0xff, 0xff, 0xff, // index 0: white
    0x00, 0x00, 0x00, 0xff, // index 1: black
#else
    0x00, 0x00, 0x00, 0xff, // index 0: black
    0xff, 0xff, 0xff, 0xff, // index 1: white
#endif
    {body},
}};

const lv_image_dsc_t cheatsheet = {{
    .header =
        {{
            .magic = LV_IMAGE_HEADER_MAGIC,
            .cf = LV_COLOR_FORMAT_I1,
            .flags = 0,
            .w = {sw},
            .h = {sh},
            .stride = {stride},
            .reserved_2 = 0,
        }},
    .data_size = sizeof(cheatsheet_map),
    .data = cheatsheet_map,
    .reserved = NULL,
}};
"""
(HERE / "widgets").mkdir(exist_ok=True)
(HERE / "widgets" / "cheatsheet.c").write_text(c)
print(f"wrote cheatsheet.png ({W}x{H}) and widgets/cheatsheet.c ({sw}x{sh}, {len(data)} bytes)")
