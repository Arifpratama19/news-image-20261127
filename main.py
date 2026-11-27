#!/usr/bin/env python3
"""THE WORLD TODAY - 27 November 2026.

A newspaper front page summing up Friday 27 November 2026 world news.
Pure Python 3 standard library: the PNG is encoded by hand (zlib +
struct), the type is a small 5x7 bitmap font defined below, and every
illustration is drawn from basic shapes. No network, no external files,
fully deterministic: running it twice writes byte-identical output.

Usage: python3 main.py [output-path]   (default /output/entry.png,
or OUTPUT_PATH env var)
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font: each glyph is 7 rows of 5 bits (MSB = left pixel).
# Uppercase letters, digits and common punctuation only; all copy is
# rendered in capitals, as a newspaper headline font.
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
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1E, 0x01, 0x01, 0x0E, 0x01, 0x01, 0x1E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "-": (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00, 0x00),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "*": (0x00, 0x15, 0x0E, 0x1F, 0x0E, 0x15, 0x00),
    "[": (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    "]": (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    "_": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
}

# ------------------------------------------------------------- palette ----
PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (163, 18, 18)
BLUE = (26, 58, 107)
SKY = (135, 190, 220)
SKY_D = (70, 120, 170)
GREEN = (34, 110, 60)
GOLD = (198, 148, 32)
GREY = (120, 116, 108)
LIGHT = (232, 226, 214)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SEA = (46, 110, 140)
SAND = (214, 186, 130)


class Canvas:
    """A plain RGB pixel buffer with simple shape and text drawing."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=True):
        if fill:
            for yy in range(cy - r, cy + r + 1):
                dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
                self.rect(cx - dx, yy, 2 * dx + 1, 1, color)
        else:
            for a in range(360):
                import math
                x = cx + int(r * math.cos(math.radians(a)))
                y = cy + int(r * math.sin(math.radians(a)))
                self.set(x, y, color)

    def text(self, x, y, s, scale, color):
        """Draw text left-aligned at (x, y). Returns width in pixels."""
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx - x

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, color)


def wrap(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# --------------------------------------------------------- PNG encode -----
def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                      8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ------------------------------------------------------ illustrated scenes --
# Four scenes, all drawn from basic shapes: a globe, a city skyline,
# a football stadium and a street market.

def draw_globe(cv, cx, cy, r):
    """A world globe: blue disc, latitude/longitude lines, land blobs."""
    cv.circle(cx, cy, r, SKY_D)
    cv.circle(cx, cy, r - 3, (96, 160, 205))
    # longitude ellipses (approximated with vertical chords)
    for k in (-2, -1, 1, 2):
        off = k * r // 3
        half = int((r * r - off * off) ** 0.5) if abs(off) < r else 0
        cv.vline(cx + off, cy - half, 2 * half, SKY_D)
    # latitude lines
    for k in (-1, 1):
        yy = cy + k * r // 2
        half = int((r * r - (k * r // 2) ** 2) ** 0.5)
        cv.hline(cx - half, yy, 2 * half, SKY_D)
    cv.hline(cx - r, cy, 2 * r, SKY_D)
    # land masses (stylised continents)
    cv.circle(cx - r // 2, cy - r // 4, r // 4, GREEN)
    cv.rect(cx - r // 2 - 6, cy - r // 4, 12, r // 3, GREEN)
    cv.circle(cx + r // 3, cy + r // 4, r // 5, GREEN)
    cv.rect(cx + r // 3 - 4, cy + r // 4 - 2, 16, r // 5, GREEN)
    cv.circle(cx + r // 6, cy - r // 2, r // 6, GREEN)
    # outline ring
    cv.circle(cx, cy, r, INK, fill=False)
    cv.circle(cx, cy, r - 1, INK, fill=False)


def draw_skyline(cv, x, y, w, h):
    """City skyline at dusk: gradient sky, towers, lit windows, sun."""
    for i in range(h):
        t = i / max(1, h - 1)
        r = int(250 - (250 - 60) * t)
        g = int(210 - (210 - 90) * t)
        b = int(150 - (150 - 130) * t)
        cv.hline(x, y + i, w, (r, g, b))
    # low sun
    cv.circle(x + w - 46, y + 22, 13, (235, 120, 40))
    cv.circle(x + w - 46, y + 22, 9, (250, 180, 80))
    # towers, deterministic heights
    heights = [58, 78, 46, 88, 66, 96, 52, 74, 40, 84, 60, 70]
    bw = w // len(heights)
    for i, th in enumerate(heights):
        bx = x + i * bw + 2
        bh = th * h // 110
        cv.rect(bx, y + h - bh, bw - 4, bh, (38, 44, 58))
        if i % 3 == 0:  # antenna
            cv.vline(bx + (bw - 4) // 2, y + h - bh - 8, 8, (38, 44, 58))
        # lit windows
        for wy in range(y + h - bh + 6, y + h - 4, 9):
            for wx in range(bx + 3, bx + bw - 7, 8):
                if (wx * 7 + wy * 13) % 5 < 2:
                    cv.rect(wx, wy, 3, 4, GOLD)


def draw_stadium(cv, x, y, w, h):
    """A floodlit football stadium at night with a green pitch."""
    cv.rect(x, y, w, h, (16, 24, 48))
    # stands, packed with a crowd
    cv.rect(x + 8, y + 10, w - 16, h // 2 - 6, (52, 66, 110))
    for sx in range(x + 12, x + w - 12, 6):
        for sy in range(y + 13, y + h // 2 - 2, 6):
            if (sx * 3 + sy * 5) % 4 < 2:
                cv.set(sx, sy, (225, 225, 225))
            elif (sx + sy) % 7 == 0:
                cv.set(sx, sy, GOLD)
    # pitch
    cv.rect(x + 8, y + h // 2 + 4, w - 16, h - h // 2 - 12, (28, 130, 62))
    cv.hline(x + 8, y + h // 2 + 4 + (h - h // 2 - 12) // 2, w - 16, WHITE)
    cv.circle(x + w // 2, y + h // 2 + 4 + (h - h // 2 - 12) // 2, 12,
              WHITE, fill=False)
    # players
    for px, py, col in ((x + w // 3, y + h - 22, RED),
                        (x + w // 2 + 18, y + h - 30, WHITE),
                        (x + 2 * w // 3, y + h - 18, BLUE)):
        cv.circle(px, py - 6, 3, col)
        cv.rect(px - 2, py - 3, 4, 7, col)
    # floodlights with beams
    for fx in (x + 14, x + w - 14):
        cv.rect(fx - 8, y + 2, 16, 5, WHITE)
        cv.line(fx, y + 7, fx, y + 12, WHITE)
        cv.line(fx - 6, y + 7, fx - 26, y + h // 2, (120, 140, 180))
        cv.line(fx + 6, y + 7, fx + 26, y + h // 2, (120, 140, 180))
    # ball
    cv.circle(x + w // 2 - 8, y + h - 26, 3, WHITE)


def draw_market(cv, x, y, w, h):
    """A street market: striped awnings, stalls, fruit, shoppers."""
    cv.rect(x, y, w, h, (238, 226, 200))
    # awnings and stalls
    stalls = [(RED, 0.06), (BLUE, 0.36), (GREEN, 0.66)]
    for col, fx in stalls:
        sx = x + int(w * fx)
        sw = w // 4
        for i in range(8):  # striped awning
            c = col if i % 2 == 0 else WHITE
            cv.rect(sx + i * (sw // 8), y + 8, sw // 8 + 1, 12, c)
        cv.rect(sx, y + 20, sw, 4, (90, 60, 30))
        # stall counter and produce
        cv.rect(sx + 2, y + 34, sw - 4, 22, (150, 105, 55))
        for j, fc in enumerate((RED, GOLD, GREEN, (230, 90, 30))):
            cv.circle(sx + 8 + j * (sw // 5), y + 30, 4, fc)
    # ground
    cv.rect(x, y + h - 18, w, 18, (190, 170, 140))
    # shoppers
    for px, col in ((x + w // 5, (40, 40, 90)), (x + w // 2, (120, 30, 30)),
                    (x + 4 * w // 5, (30, 90, 50))):
        cv.circle(px, y + h - 34, 5, (222, 184, 150))
        cv.rect(px - 4, y + h - 29, 8, 14, col)
        cv.rect(px - 4, y + h - 15, 3, 8, INK)
        cv.rect(px + 1, y + h - 15, 3, 8, INK)
    # sun and birds
    cv.circle(x + w - 24, y + 14, 8, GOLD)
    cv.line(x + 16, y + 10, x + 22, y + 13, INK)
    cv.line(x + 22, y + 13, x + 28, y + 10, INK)

# ------------------------------------------------------------- the news ----
# Every story below was reported on Friday 27 November 2026 (events that
# happened, or were first reported, that day). Sources checked by web
# search on the day: Reuters, AP, AFP, UEFA, ANI, Al Jazeera and others.
# Headlines are short so they wrap to two lines in the grid; bodies are
# one or two short lines. No figures are invented.

LEAD = {
    "kicker": "EU SUMMIT - BRUSSELS",
    "headline": "EU LEADERS DEADLOCKED OVER 1.8 TRILLION EURO BUDGET AND UKRAINE LOAN",
    "body": ("EU leaders ended an emergency Brussels summit still far apart "
             "on the bloc's next seven-year budget, worth about 1.8 trillion "
             "euros, and on a proposed 45 billion euro loan for Ukraine. "
             "Poland's prime minister joined the talks as Kyiv warned of a "
             "fresh Russian onslaught."),
}

# (region, headline, body) - 30 stories, 9 regions
GRID = [
    ("EUROPE", "KYIV HIT IN OVERNIGHT STRIKES",
     "Russian missiles and over 100 drones struck homes in Kyiv and "
     "Kharkiv overnight. At least three people were killed."),
    ("MIDDLE EAST", "DRONE KILLS 2 ITALIANS",
     "A drone attack on a Kuwaiti air-defence site killed two Italian "
     "defence technicians. Italy and Kuwait blame Iran; Tehran denies it."),
    ("MIDDLE EAST", "GAZA STRIKES KILL NINE",
     "Israeli strikes in Gaza killed nine Palestinians, Gaza officials "
     "said, as the ceasefire held only in name after weeks of tension."),
    ("N. AMERICA", "TRUMP: VICTORY AT HAND ON IRAN",
     "President Trump told troops at Mar-a-Lago that the US has victory "
     "at hand in the Iran war, and offered Tehran a chance for a deal."),
    ("N. AMERICA", "TRUMP PRESSES PUTIN",
     "Trump said Putin would like to make a deal to end the war, as the "
     "US delayed a review of its troop presence in Europe."),
    ("N. AMERICA", "THANKSGIVING STORM CUTS POWER",
     "A fierce storm battered the eastern US, leaving more than 724,000 "
     "homes without power and shutting major bridges for Thanksgiving."),
    ("N. AMERICA", "MACY'S PARADE PUT OFF A DAY",
     "New York postponed the 100th Macy's Thanksgiving Day Parade to "
     "Saturday as severe weather disrupted holiday travel nationwide."),
    ("EAST ASIA", "CHINA FACTORY PROFITS UP",
     "Profit growth at China's industrial firms accelerated in October, "
     "Reuters reported, helped by improving manufacturing conditions."),
    ("EAST ASIA", "NVIDIA HALTS CHIP SALES",
     "Nvidia halted sales to four Southeast Asian countries as a new US "
     "rule tightened licences for advanced AI chips bound for China."),
    ("EAST ASIA", "KIM: NUKES IRREVERSIBLE",
     "North Korea's Kim Jong Un declared the country's nuclear armament "
     "irreversible and accused the US of heightening tensions."),
    ("EAST ASIA", "CHINA LAUNCHES SPY SATELLITES",
     "China deployed a new set of surveillance satellites into space, "
     "state media said, the latest step in its growing orbital network."),
    ("EAST ASIA", "JAPAN SEEKS AI DATA DEALS",
     "Japan is seeking AI data-centre partnerships abroad, Reuters "
     "reported, as demand for computing power outpaces domestic supply."),
    ("S.E. ASIA", "13 DEAD IN INDONESIA MINE",
     "At least 13 people died and 13 more were thought trapped after "
     "heavy rain flooded a gold mine in Indonesia, rescuers said."),
    ("S.E. ASIA", "MAYON ERUPTION FEARS GROW",
     "The Philippines watched Mount Mayon closely after fresh activity "
     "raised fears of a larger volcanic eruption in the days ahead."),
    ("S.E. ASIA", "VIETNAM SEEKS US TRADE DEAL",
     "Vietnam is pursuing a trade agreement with Washington as US "
     "tariffs threaten its clothing and footwear exports, officials said."),
    ("S.E. ASIA", "ASEAN HEALTH CHAIR PASSES ON",
     "Laos handed the ASEAN+3 epidemiology network chairmanship to "
     "Malaysia at a meeting in Vientiane on disease surveillance."),
    ("SOUTH ASIA", "INDIA-SRI LANKA DRILLS END",
     "The 12th India-Sri Lanka joint military exercise, Mitra Shakti, "
     "culminated at Maduru Oya after two weeks of joint training."),
    ("SOUTH ASIA", "PAKISTAN COURT DELAYS AGAIN",
     "A Pakistan court delayed for a sixth time its verdict in the "
     "protest case involving Imran Khan's sister Aleema Khan."),
    ("SOUTH ASIA", "CHOPPERS COLLIDE NEAR EVEREST",
     "Two helicopters collided while landing near Mount Everest in "
     "Nepal, killing an Indian tourist and injuring a New Zealander."),
    ("AFRICA", "31 KILLED IN CAIRO TANKER FIRE",
     "At least 31 people were killed and 20 injured when a fuel tanker "
     "overturned and caught fire on Cairo's Ring Road, engulfing cars."),
    ("AFRICA", "EBOLA CASES PASS 12,000",
     "The Ebola crisis in DR Congo passed 12,000 cases, and unrest "
     "forced responders to withdraw from some areas, health teams said."),
    ("AFRICA", "GUINEA-BISSAU VOTE DELAYED",
     "Guinea-Bissau delayed its elections until 2028, Reuters reported, "
     "extending a political transition that has drawn wide criticism."),
    ("AFRICA", "KENYA CULT LEADER CONVICTED",
     "A Kenyan court convicted a cult leader of terrorism, Reuters "
     "reported, in a case that shocked the country and the region."),
    ("AFRICA", "NIGERIA VIOLENCE TOLL HITS 74",
     "The death toll from communal violence in Nigeria reached 74, "
     "Xinhua reported, after attacks destroyed villages in the north."),
    ("EUROPE", "UK MIGRATION FALLS TO 77,000",
     "Britain's net migration fell to 77,000, the lowest in three "
     "decades, official figures showed, down sharply on recent years."),
    ("S. AMERICA", "ARGENTINA BANS BANK FUNDING",
     "Argentina approved a ban on central bank funding of government "
     "spending, a landmark step in President Milei's economic overhaul."),
    ("S. AMERICA", "CHILE PLANS 22% BETTING TAX",
     "Chile proposed a 22 percent tax on online betting as opposition "
     "lawmakers pushed instead for a full prohibition of the industry."),
    ("S. AMERICA", "ECUADOR VOTES IN LOCAL POLLS",
     "Ecuadorians voted in local elections brought forward from "
     "February over El Nino flood fears, choosing mayors nationwide."),
    ("OCEANIA", "AUSTRALIA-SOLOMONS TREATY",
     "Australia and the Solomon Islands signed a sweeping treaty in "
     "Canberra making Australia its primary defence partner."),
    ("OCEANIA", "NZ COALITION ONE SEAT SHORT",
     "New Zealand's ruling coalition fell one seat short of a majority "
     "in official results, leaving its hold on power finely balanced."),
]

TICKER = [
    "RUSSIAN MILITARY PLANE CRASHES IN SIBERIA, 19 KILLED",
    "DIESEL TANKER SINKS OFF IBIZA, ONE CREW MEMBER DEAD",
    "HERNANDEZ DE COS TO SUCCEED LAGARDE AS ECB PRESIDENT",
    "US APPROVED NEARLY 900,000 AI CHIP EXPORTS TO CHINA",
    "AFP HIT BY CYBERATTACK, CONTENT PLATFORM SHUT DOWN",
]

# -------------------------------------------------------------- layout ----

def draw_masthead(cv):
    cv.rect(8, 8, W - 16, H - 16, INK)  # placeholder, replaced below
    cv.rect(10, 10, W - 20, H - 20, PAPER)
    cv.hline(24, 14, W - 48, INK)
    cv.hline(24, 17, W - 48, INK)
    cv.text_center(W // 2, 24, "THE WORLD TODAY", 7, INK)
    cv.hline(24, 80, W - 48, INK)
    cv.rect(24, 83, W - 48, 3, INK)
    cv.text(24, 94, "VOL. I - NO. 331", 1, GREY)
    cv.text_center(W // 2, 92, "FRIDAY, 27 NOVEMBER 2026", 3, RED)
    right = "PRICE: ONE DAY'S NEWS"
    cv.text(W - 24 - cv.text_w(right, 1), 94, right, 1, GREY)
    cv.hline(24, 110, W - 48, INK)


def draw_lead(cv):
    cv.text(24, 122, LEAD["kicker"], 2, RED)
    hl = wrap(LEAD["headline"], 37)
    y = 142
    for line in hl[:3]:
        cv.text(24, y, line, 3, INK)
        y += 22
    body = wrap(LEAD["body"], 56)
    y += 6
    for line in body[:5]:
        cv.text(24, y, line, 2, INK)
        y += 15
    # globe illustration on the right
    draw_globe(cv, 862, 200, 74)
    cv.text_center(862, 286, "THE WORLD IN ONE DAY", 1, GREY)
    cv.hline(24, 300, W - 48, INK)


def draw_scenes(cv):
    scenes = [
        (24, "CITIES AT DUSK", draw_skyline),
        (344, "SPORT: CHAMPIONS LEAGUE", draw_stadium),
        (664, "MARKETS AT DAWN", draw_market),
    ]
    for x, label, fn in scenes:
        cv.text(x, 308, label, 1, RED)
        fn(cv, x, 320, 312, 74)
        cv.rect(x, 320, 312, 1, INK)
        cv.rect(x, 393, 312, 1, INK)
        cv.rect(x, 320, 1, 74, INK)
        cv.rect(x + 311, 320, 1, 74, INK)
    cv.hline(24, 402, W - 48, INK)


def draw_grid(cv):
    cols, rows = 5, 6
    x0, y0 = 24, 412
    cw, ch = 188, 81
    gx, gy = 8, 6
    for i, (region, headline, body) in enumerate(GRID):
        cx = x0 + (i % cols) * (cw + gx)
        cy = y0 + (i // cols) * (ch + gy)
        cv.rect(cx, cy, cw, 2, INK)
        cv.text(cx, cy + 6, region, 1, RED)
        hl = wrap(headline, 15)[:3]
        y = cy + 16
        for line in hl:
            cv.text(cx, y, line, 2, INK)
            y += 15
        body_max = 3 if len(hl) <= 2 else 2
        bl = wrap(body, 31)[:body_max]
        for line in bl:
            cv.text(cx, y, line, 1, (40, 40, 40))
            y += 9


def draw_ticker(cv):
    cv.rect(24, 932, W - 48, 54, BLACK)
    cv.text(36, 952, "LATEST", 2, GOLD)
    cv.vline(128, 940, 38, GREY)
    joined = "   |   ".join(TICKER)
    lines = wrap(joined, 138)
    y = 940
    for line in lines[:2]:
        cv.text(140, y, line, 1, WHITE)
        y += 11


def draw_footer(cv):
    cv.text_center(W // 2, 996,
                   "THE WORLD TODAY - 27 NOVEMBER 2026 - 36 STORIES FROM "
                   "9 REGIONS - ALL EVENTS OF FRIDAY 27 NOVEMBER 2026",
                   1, GREY)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_scenes(cv)
    draw_grid(cv)
    draw_ticker(cv)
    draw_footer(cv)
    return cv


def main(argv):
    out = None
    if len(argv) > 1:
        out = argv[1]
    elif os.environ.get("OUTPUT_PATH"):
        out = os.environ["OUTPUT_PATH"]
    else:
        out = "/output/entry.png"
    cv = build()
    size = write_png(cv, out)
    print("wrote %s (%d bytes)" % (out, size))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
