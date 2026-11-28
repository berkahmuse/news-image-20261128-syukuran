#!/usr/bin/env python3
"""news-image-20261128 - entry for @syukuran.

A dark "night edition" poster that sums up Saturday 28 November 2026 in
world news, drawn from scratch with only the Python standard library, and
written to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Deterministic by construction: fixed palette, fixed layout, a built-in 5x7
bitmap font stored as integer bitmasks, and a hand-rolled PNG encoder
(zlib). Two runs write byte-identical output. No network, no fonts on disk,
no timestamps, no randomness.

Freshness anchor quoted before the first write of this file (drand quicknet,
fetched 2026-11-28T20:39:32Z):
  round 34365002
  randomness 326460920f104e8bcb3146f121cefb2cfd0df4968f9e733f1dea8d0d843bae66
  signature a2b1a693ce968091417112c66557675a0c5ab65f4e657089ecfcad2dbacf233c439461476788b400d50c83a2572a3790

Stories (all happened or first reported on 28 Nov 2026; AP / Reuters / BBC /
wire reports, checked against the day's news on 28 Nov 2026):
  1. Kunar, Afghanistan - mining-explosives depot blows up beside a middle
     school in Asadabad: at least 10 pupils killed, more than 110 hurt.
  2. Russia-Ukraine - record drone night: Moscow claims 1,246 Ukrainian
     drones downed; Kyiv offers a Black Sea ceasefire.
  3. Saudi Arabia - Houthi cruise missile aimed at Riyadh intercepted,
     the third attack on the kingdom in 72 hours.
  4. Victoria, Australia - Liberals win a landslide after 12 years of
     Labor; Jess Wilson to be the first woman elected premier.
  5. Taiwan - local elections in 22 cities plus a nuclear-power vote, as
     33 Chinese warplanes circle the island.
  6. Kenya - cult leader Paul Mackenzie guilty of the manslaughter of
     123 followers in the Shakahola fasting deaths.
  7. Gaza - Israeli strike kills two MSF staff in Gaza City; Israel
     confirms the strike; 17 of the charity's staff now dead.
  Ticker: Germany passes a 556 bn euro budget; Peru helicopter crash
  kills 8; Spain votes Sunday; S&P 500 +1.6%, Brent $90.84.
"""
import hashlib
import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024
NAVY = (14, 26, 43)        # page background (night edition)
PANEL = (27, 58, 82)       # hero panel
STRIP = (22, 40, 62)       # "also today" strip
PAPER = (247, 243, 232)    # story cards
INK = (20, 33, 61)
WHITE = (255, 255, 255)
GOLD = (201, 162, 39)
LIGHT = (215, 222, 232)    # light body text on dark panels
MUTED = (138, 148, 166)    # dim text on dark panels
RED = (180, 35, 24)
BODY = (58, 58, 58)        # body text on paper cards
GREY = (96, 96, 96)

# --- 5x7 bitmap font, one glyph = 7 row bitmasks, bit 4 is the left pixel ---
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "a": (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E),
    "c": (0x00, 0x00, 0x0E, 0x10, 0x10, 0x10, 0x0E),
    "d": (0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F),
    "e": (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    "g": (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "h": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "i": (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    "n": (0x00, 0x00, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "o": (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0x00, 0x00, 0x1E, 0x11, 0x1E, 0x10, 0x10),
    "q": (0x00, 0x00, 0x0F, 0x11, 0x0F, 0x01, 0x01),
    "r": (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x04, 0x04, 0x1F, 0x04, 0x04, 0x04, 0x03),
    "u": (0x00, 0x00, 0x11, 0x11, 0x11, 0x11, 0x0F),
    "v": (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0x00, 0x00, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "x": (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "y": (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "z": (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "-": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    "'": (0x04, 0x04, 0x00, 0x00, 0x00, 0x00, 0x00),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '"': (0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00, 0x00),
    ";": (0x00, 0x0C, 0x00, 0x0C, 0x0C, 0x04, 0x08),
    ":": (0x00, 0x0C, 0x00, 0x00, 0x00, 0x0C, 0x00),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
}


# --- canvas ---------------------------------------------------------------
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        half = t // 2
        while True:
            self.fill_rect(x0 - half, y0 - half, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c, t=3):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            outer = dx
            inner = int(max(0, (r - t) * (r - t) - dy * dy) ** 0.5) if abs(dy) < r - t else 0
            self.fill_rect(cx - outer, cy + dy, outer - inner, 1, c)
            self.fill_rect(cx + inner, cy + dy, outer - inner + 1, 1, c)

    def triangle(self, p1, p2, p3, c):
        pts = sorted([p1, p2, p3], key=lambda p: p[1])
        (x1, y1), (x2, y2), (x3, y3) = pts

        def interp(xa, ya, xb, yb, y):
            return xa if yb == ya else xa + (xb - xa) * (y - ya) / (yb - ya)

        for y in range(y1, y3 + 1):
            if y < y2:
                xa = interp(x1, y1, x2, y2, y)
                xb = interp(x1, y1, x3, y3, y)
            else:
                xa = interp(x2, y2, x3, y3, y)
                xb = interp(x1, y1, x3, y3, y)
            if xa > xb:
                xa, xb = xb, xa
            self.fill_rect(int(xa), y, int(xb) - int(xa) + 1, 1, c)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, c, right=None):
    """Draw text; fails loudly if any glyph is missing or it passes `right`."""
    if right is not None:
        assert x + text_w(s, scale) <= right, "text overflows: %r" % s
    for ch in s:
        g = FONT.get(ch)
        assert g is not None, "missing glyph: %r" % ch
        for r, bits in enumerate(g):
            for col in range(5):
                if (bits >> (4 - col)) & 1:
                    cv.fill_rect(x + col * scale, y + r * scale, scale, scale, c)
        x += 6 * scale


def draw_centered(cv, cx, y, s, scale, c):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, scale, c)


def wrap_text(text, max_px, scale):
    """Greedy word wrap by pixel width; every line is guaranteed to fit."""
    max_chars = max_px // (6 * scale)
    lines, cur = [], ""
    for word in text.split(" "):
        cand = word if not cur else cur + " " + word
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    for ln in lines:
        assert text_w(ln, scale) <= max_px, "wrapped line too wide: %r" % ln
    return lines


# --- PNG encoder (stdlib only) --------------------------------------------
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


# --- pictograms (white, drawn around a centre point) -----------------------
def icon_burst(cv, cx, cy):
    for k in range(8):
        ang = k * math.pi / 4
        cv.line(cx, cy, cx + int(23 * math.cos(ang)), cy + int(23 * math.sin(ang)), WHITE, 4)
    cv.circle(cx, cy, 7, WHITE)


def icon_drone(cv, cx, cy):
    cv.fill_rect(cx - 12, cy - 5, 24, 10, WHITE)
    for dx, dy in ((-22, -15), (22, -15), (-22, 15), (22, 15)):
        cv.line(cx, cy, cx + dx, cy + dy, WHITE, 3)
        cv.circle(cx + dx, cy + dy, 5, WHITE)
    cv.circle(cx, cy, 3, NAVY)


def icon_missile(cv, cx, cy):
    cv.line(cx - 17, cy + 17, cx + 9, cy - 9, WHITE, 9)
    cv.triangle((cx + 9, cy - 9), (cx + 23, cy - 1), (cx + 15, cy - 21), WHITE)
    cv.triangle((cx - 17, cy + 17), (cx - 25, cy + 9), (cx - 9, cy + 25), WHITE)
    cv.triangle((cx - 19, cy + 19), (cx - 27, cy + 27), (cx - 11, cy + 27), GOLD)


def icon_ballot(cv, cx, cy):
    cv.fill_rect(cx - 16, cy - 24, 32, 15, WHITE)
    cv.line(cx - 11, cy - 16, cx - 4, cy - 9, NAVY, 3)
    cv.line(cx - 4, cy - 9, cx + 12, cy - 22, NAVY, 3)
    cv.fill_rect(cx - 19, cy - 3, 38, 23, WHITE)
    cv.fill_rect(cx - 19, cy - 3, 38, 3, NAVY)
    cv.fill_rect(cx - 7, cy - 3, 13, 3, NAVY)


def icon_vote(cv, cx, cy):
    cv.ring(cx, cy, 21, WHITE, 4)
    cv.line(cx - 12, cy, cx - 3, cy + 9, WHITE, 5)
    cv.line(cx - 3, cy + 9, cx + 13, cy - 11, WHITE, 5)


# --- hero illustration: school beside a depot blast, dusk sky --------------
def draw_school_scene(cv, x0, y0, w, h):
    sky = (127, 179, 213)
    ground = (111, 160, 85)
    wall = (242, 230, 200)
    roof = (166, 58, 46)
    win = (46, 90, 138)
    cv.fill_rect(x0, y0, w, h, sky)
    cv.fill_rect(x0, y0 + h - 58, w, 58, ground)
    # school building
    bx, by, bw, bh = x0 + 28, y0 + h - 138, 190, 80
    cv.triangle((bx - 16, by), (bx + bw + 16, by), (bx + bw // 2, by - 46), roof)
    cv.fill_rect(bx, by, bw, bh, wall)
    cv.fill_rect(bx, by, bw, 4, roof)
    for wx in (bx + 18, bx + 82, bx + 146):
        cv.fill_rect(wx, by + 16, 26, 26, win)
        cv.hline(wx, by + 28, 26, WHITE, 2)
        cv.vline(wx + 12, by + 16, 26, WHITE, 2)
    cv.fill_rect(bx + 82, by + 52, 26, 28, (122, 74, 40))
    # flag on the roof
    cv.vline(bx + bw // 2, by - 78, 34, INK, 3)
    cv.triangle((bx + bw // 2, by - 78), (bx + bw // 2 + 26, by - 70),
                (bx + bw // 2, by - 62), RED)
    # explosion: jagged orange-red burst, no clean sun disc
    ex, ey = x0 + w - 74, y0 + 74
    for k in range(12):
        ang = k * math.pi / 6
        long_r = 54 if k % 2 == 0 else 34
        tipx = ex + int(long_r * math.cos(ang))
        tipy = ey + int(long_r * math.sin(ang))
        mid = ang + math.pi / 12
        cv.triangle((ex, ey),
                    (ex + int(20 * math.cos(mid - 0.24)), ey + int(20 * math.sin(mid - 0.24))),
                    (tipx, tipy), (214, 74, 18))
        cv.triangle((ex, ey),
                    (tipx, tipy),
                    (ex + int(20 * math.cos(mid + 0.24)), ey + int(20 * math.sin(mid + 0.24))),
                    (214, 74, 18))
    cv.circle(ex, ey, 24, (240, 138, 29))
    cv.circle(ex, ey, 13, (255, 210, 63))
    # smoke drifting up, overlapping the burst
    for sx, sy, sr in ((ex - 44, ey - 34, 13), (ex - 18, ey - 52, 16),
                       (ex + 12, ey - 62, 13), (ex - 62, ey - 8, 10),
                       (ex + 30, ey - 30, 11)):
        cv.circle(sx, sy, sr, (110, 110, 110))


# --- stories --------------------------------------------------------------
CARDS = [
    dict(region="UKRAINE - RUSSIA", color=(29, 53, 87), icon=icon_drone,
         head=["RECORD DRONE NIGHT", "OVER RUSSIA"],
         body="Moscow says it downed 1,246 Ukrainian drones overnight, a "
              "record claim. Kyiv offers a Black Sea ceasefire."),
    dict(region="SAUDI ARABIA", color=(15, 118, 110), icon=icon_missile,
         head=["MISSILE OVER RIYADH", "SHOT DOWN"],
         body="Saudi defences destroy a Houthi cruise missile aimed at "
              "Riyadh, the third attack in 72 hours."),
    dict(region="AUSTRALIA", color=(46, 125, 50), icon=icon_ballot,
         head=["VICTORIA TURNS BLUE", "AFTER 12 YEARS"],
         body="Liberals win a landslide in Victoria; Jess Wilson to "
              "become the first woman elected premier."),
    dict(region="TAIWAN", color=(106, 63, 181), icon=icon_vote,
         head=["TAIWAN VOTES AS", "JETS CIRCLE"],
         body="Local elections in 22 cities, plus a nuclear vote, as 33 "
              "Chinese warplanes circle the island."),
]

MINIS = [
    dict(color=(141, 90, 43),
         head="KENYA: CULT LEADER GUILTY",
         body="Paul Mackenzie convicted of the manslaughter of 123 "
              "followers in the Shakahola fasting deaths."),
    dict(color=(180, 35, 24),
         head="GAZA: STRIKE KILLS TWO MSF STAFF",
         body="Israel confirms the Gaza City strike; MSF says the clinic "
              "site was known. 17 of the charity's staff now dead."),
]


def draw_card(cv, x, y, st):
    pw, ph = 488, 184
    cv.fill_rect(x, y, pw, ph, PAPER)
    cv.hline(x, y, pw, st["color"], 6)
    cv.hline(x, y, pw, INK, 2)
    cv.hline(x, y + ph - 2, pw, INK, 2)
    cv.vline(x, y, ph, INK, 2)
    cv.vline(x + pw - 2, y, ph, INK, 2)
    cv.fill_rect(x + 14, y + 18, 56, 56, st["color"])
    st["icon"](cv, x + 14 + 28, y + 18 + 28)
    draw_text(cv, x + 84, y + 20, st["region"], 2, RED, right=x + pw - 14)
    for i, line in enumerate(st["head"]):
        draw_text(cv, x + 84, y + 44 + i * 24, line, 3, INK, right=x + pw - 14)
    for i, line in enumerate(wrap_text(st["body"], 460, 2)):
        draw_text(cv, x + 14, y + 104 + i * 16, line, 2, BODY, right=x + pw - 14)
    cv.fill_rect(x + 14, y + ph - 20, 10, 10, st["color"])
    draw_text(cv, x + 30, y + ph - 19, "28 NOV 2026", 1, GREY)


def draw_mini(cv, x, y, st):
    pw, ph = 488, 112
    cv.fill_rect(x, y, pw, ph, STRIP)
    cv.fill_rect(x, y, 6, ph, st["color"])
    cv.fill_rect(x + 20, y + 16, 10, 10, st["color"])
    draw_text(cv, x + 38, y + 15, st["head"], 2, WHITE, right=x + pw - 16)
    for i, line in enumerate(wrap_text(st["body"], 448, 2)):
        draw_text(cv, x + 20, y + 42 + i * 16, line, 2, LIGHT, right=x + pw - 16)


def build():
    cv = Canvas(W, H, NAVY)
    # masthead
    draw_centered(cv, W // 2, 24, "THE WORLD IN ONE DAY", 5, WHITE)
    draw_centered(cv, W // 2, 82, "SATURDAY, 28 NOVEMBER 2026", 3, GOLD)
    draw_centered(cv, W // 2, 118, "SEVEN STORIES FROM FIVE CONTINENTS - ONE DAY, ONE PICTURE",
                  2, MUTED)
    cv.hline(16, 142, W - 32, GOLD, 3)
    # hero: the day's lead story
    hx, hy, hw, hh = 16, 156, 992, 244
    cv.fill_rect(hx, hy, hw, hh, PANEL)
    cv.hline(hx, hy, hw, GOLD, 3)
    cv.hline(hx, hy + hh - 3, hw, GOLD, 3)
    cv.vline(hx, hy, hh, GOLD, 3)
    cv.vline(hx + hw - 3, hy, hh, GOLD, 3)
    draw_school_scene(cv, hx + 16, hy + 16, 368, hh - 32)
    tx = hx + 400
    draw_text(cv, tx, hy + 20, "AFGHANISTAN - KUNAR - TOP STORY", 2, GOLD,
              right=hx + hw - 16)
    draw_text(cv, tx, hy + 48, "BLAST BESIDE SCHOOL", 4, WHITE, right=hx + hw - 16)
    draw_text(cv, tx, hy + 80, "KILLS 10 PUPILS", 4, WHITE, right=hx + hw - 16)
    hero_body = ("A mining-explosives depot blows up beside a middle school "
                 "in Asadabad, Kunar. More than 110 people are hurt, most "
                 "of them children. Officials blame negligence; the toll "
                 "may rise.")
    for i, line in enumerate(wrap_text(hero_body, 568, 2)):
        draw_text(cv, tx, hy + 122 + i * 16, line, 2, LIGHT, right=hx + hw - 16)
    # four story cards, 2 x 2
    for i, st in enumerate(CARDS):
        draw_card(cv, 16 + (i % 2) * 504, 416 + (i // 2) * 196, st)
    # two more stories, compact
    for i, st in enumerate(MINIS):
        draw_mini(cv, 16 + i * 504, 812, st)
    # ticker + footer
    draw_centered(cv, W // 2, 944,
                  "GERMANY: 556 BN EURO BUDGET - PERU: HELICOPTER CRASH KILLS 8 - SPAIN VOTES SUNDAY",
                  2, GOLD)
    draw_centered(cv, W // 2, 976,
                  "S AND P 500 +1.6% - BRENT $90.84 - AP, REUTERS, WIRE REPORTS",
                  2, MUTED)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    data = png_bytes(build())
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, sha256 %s)" % (path, len(data),
          hashlib.sha256(data).hexdigest()), file=sys.stderr)
    assert len(data) <= 1048576, "picture cap: entry.png is over 1 MiB"


if __name__ == "__main__":
    main()
