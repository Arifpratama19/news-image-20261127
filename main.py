import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (246, 241, 227)
INK = (26, 26, 26)
NAVY = (20, 38, 74)
NAVY_L = (35, 62, 110)
RED = (163, 22, 33)
BLUE = (29, 78, 137)
GOLD = (176, 141, 45)
GREEN = (31, 110, 60)
GREY = (110, 110, 104)
LGREY = (200, 196, 184)
SKY = (135, 190, 220)
SEA = (24, 90, 140)
SEA_D = (16, 66, 104)
WHITE = (255, 255, 255)
CREAM = (250, 246, 236)

PIX = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PIX[i] = c[0]
        PIX[i + 1] = c[1]
        PIX[i + 2] = c[2]


def fill_rect(x, y, w, h, c):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    r, g, b = c
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            PIX[i] = r
            PIX[i + 1] = g
            PIX[i + 2] = b


def hline(x, y, w, c, t=1):
    fill_rect(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    fill_rect(x, y, t, h, c)


def rect(x, y, w, h, c, t=1):
    hline(x, y, w, c, t)
    hline(x, y + h - t, w, c, t)
    vline(x, y, h, c, t)
    vline(x + w - t, y, h, c, t)


def line(x0, y0, x1, y1, c, t=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        fill_rect(x0 - t // 2, y0 - t // 2, t, t, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def disc(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        dy = yy - cy
        dx = int((r * r - dy * dy) ** 0.5)
        fill_rect(cx - dx, yy, dx * 2 + 1, 1, c)


def circle(cx, cy, r, c, t=1):
    for a in range(0, 360, 2):
        x = cx + int(r * math.cos(a * 3.14159265 / 180))
        y = cy + int(r * math.sin(a * 3.14159265 / 180))
        fill_rect(x - t // 2, y - t // 2, t, t, c)


def tri(x0, y0, x1, y1, x2, y2, c):
    xs = sorted([x0, x1, x2])
    ys = sorted([y0, y1, y2])
    for yy in range(ys[0], ys[2] + 1):
        pts = []
        for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0)):
            if ay == by:
                continue
            if (yy >= min(ay, by)) and (yy < max(ay, by)):
                xx = ax + (yy - ay) * (bx - ax) / (by - ay)
                pts.append(xx)
        if len(pts) >= 2:
            a = int(min(pts))
            b = int(max(pts))
            fill_rect(a, yy, b - a + 1, 1, c)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(PIX[y * W * 3:(y + 1) * W * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", comp)
    data += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)
    return len(data)

FONT = {}
FONT["A"] = ("01110", "10001", "10001", "11111", "10001", "10001", "10001")
FONT["B"] = ("11110", "10001", "10001", "11110", "10001", "10001", "11110")
FONT["C"] = ("01110", "10001", "10000", "10000", "10000", "10001", "01110")
FONT["D"] = ("11110", "10001", "10001", "10001", "10001", "10001", "11110")
FONT["E"] = ("11111", "10000", "10000", "11110", "10000", "10000", "11111")
FONT["F"] = ("11111", "10000", "10000", "11110", "10000", "10000", "10000")
FONT["G"] = ("01110", "10001", "10000", "10111", "10001", "10001", "01111")
FONT["H"] = ("10001", "10001", "10001", "11111", "10001", "10001", "10001")
FONT["I"] = ("01110", "00100", "00100", "00100", "00100", "00100", "01110")
FONT["J"] = ("00111", "00010", "00010", "00010", "00010", "10010", "01100")
FONT["K"] = ("10001", "10010", "10100", "11000", "10100", "10010", "10001")
FONT["L"] = ("10000", "10000", "10000", "10000", "10000", "10000", "11111")
FONT["M"] = ("10001", "11011", "10101", "10101", "10001", "10001", "10001")
FONT["N"] = ("10001", "11001", "10101", "10011", "10001", "10001", "10001")
FONT["O"] = ("01110", "10001", "10001", "10001", "10001", "10001", "01110")
FONT["P"] = ("11110", "10001", "10001", "11110", "10000", "10000", "10000")
FONT["Q"] = ("01110", "10001", "10001", "10001", "10101", "10010", "01101")
FONT["R"] = ("11110", "10001", "10001", "11110", "10100", "10010", "10001")
FONT["S"] = ("01111", "10000", "10000", "01110", "00001", "00001", "11110")
FONT["T"] = ("11111", "00100", "00100", "00100", "00100", "00100", "00100")
FONT["U"] = ("10001", "10001", "10001", "10001", "10001", "10001", "01110")
FONT["V"] = ("10001", "10001", "10001", "10001", "10001", "01010", "00100")
FONT["W"] = ("10001", "10001", "10001", "10101", "10101", "11011", "10001")
FONT["X"] = ("10001", "10001", "01010", "00100", "01010", "10001", "10001")
FONT["Y"] = ("10001", "10001", "01010", "00100", "00100", "00100", "00100")
FONT["Z"] = ("11111", "00001", "00010", "00100", "01000", "10000", "11111")
FONT["0"] = ("01110", "10001", "10011", "10101", "11001", "10001", "01110")
FONT["1"] = ("00100", "01100", "00100", "00100", "00100", "00100", "01110")
FONT["2"] = ("01110", "10001", "00001", "00110", "01000", "10000", "11111")
FONT["3"] = ("11110", "00001", "00001", "01110", "00001", "00001", "11110")
FONT["4"] = ("00010", "00110", "01010", "10010", "11111", "00010", "00010")
FONT["5"] = ("11111", "10000", "11110", "00001", "00001", "10001", "01110")
FONT["6"] = ("00110", "01000", "10000", "11110", "10001", "10001", "01110")
FONT["7"] = ("11111", "00001", "00010", "00100", "01000", "01000", "01000")
FONT["8"] = ("01110", "10001", "10001", "01110", "10001", "10001", "01110")
FONT["9"] = ("01110", "10001", "10001", "01111", "00001", "00010", "01100")
FONT[" "] = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")
FONT["."] = ("00000", "00000", "00000", "00000", "00000", "01100", "01100")
FONT[","] = ("00000", "00000", "00000", "00000", "01100", "00100", "01000")
FONT["'"] = ("00100", "00100", "01000", "00000", "00000", "00000", "00000")
FONT["-"] = ("00000", "00000", "00000", "01110", "00000", "00000", "00000")
FONT["!"] = ("00100", "00100", "00100", "00100", "00100", "00000", "00100")
FONT["?"] = ("01110", "10001", "00001", "00010", "00100", "00000", "00100")
FONT["%"] = ("11001", "11010", "00010", "00100", "01000", "01011", "10011")
FONT["&"] = ("01100", "10010", "10100", "01000", "10101", "10010", "01101")
FONT["("] = ("00010", "00100", "01000", "01000", "01000", "00100", "00010")
FONT[")"] = ("01000", "00100", "00010", "00010", "00010", "00100", "01000")
FONT["/"] = ("00001", "00010", "00010", "00100", "01000", "01000", "10000")
FONT[":"] = ("00000", "01100", "01100", "00000", "01100", "01100", "00000")
FONT[";"] = ("00000", "01100", "01100", "00000", "01100", "00100", "01000")
FONT["+"] = ("00000", "00100", "00100", "11111", "00100", "00100", "00000")
FONT["="] = ("00000", "00000", "11111", "00000", "11111", "00000", "00000")
FONT["*"] = ("00000", "10101", "01110", "10101", "00000", "00000", "00000")
FONT["$"] = ("00100", "01111", "10100", "01110", "00101", "11110", "00100")
FONT["\""] = ("01010", "01010", "00000", "00000", "00000", "00000", "00000")
FONT["#"] = ("01010", "01010", "11111", "01010", "11111", "01010", "01010")
FONT["@"] = ("01110", "10001", "10111", "10101", "10110", "10000", "01110")
FONT[">"] = ("10000", "01000", "00100", "00010", "00100", "01000", "10000")
FONT["<"] = ("00001", "00010", "00100", "01000", "00100", "00010", "00001")
FONT["_"] = ("00000", "00000", "00000", "00000", "00000", "00000", "11111")

FONT["a"] = ("00000", "00000", "01110", "00001", "01111", "10001", "01111")
FONT["b"] = ("10000", "10000", "11110", "10001", "10001", "10001", "11110")
FONT["c"] = ("00000", "00000", "01110", "10000", "10000", "10001", "01110")
FONT["d"] = ("00001", "00001", "01111", "10001", "10001", "10001", "01111")
FONT["e"] = ("00000", "00000", "01110", "10001", "11111", "10000", "01110")
FONT["f"] = ("00110", "01000", "01000", "11110", "01000", "01000", "01000")
FONT["g"] = ("00000", "01111", "10001", "10001", "01111", "00001", "01110")
FONT["h"] = ("10000", "10000", "11110", "10001", "10001", "10001", "10001")
FONT["i"] = ("00100", "00000", "01100", "00100", "00100", "00100", "01110")
FONT["j"] = ("00010", "00000", "00110", "00010", "00010", "10010", "01100")
FONT["k"] = ("10000", "10000", "10010", "10100", "11000", "10100", "10010")
FONT["l"] = ("01100", "00100", "00100", "00100", "00100", "00100", "01110")
FONT["m"] = ("00000", "00000", "11010", "10101", "10101", "10101", "10101")
FONT["n"] = ("00000", "00000", "11110", "10001", "10001", "10001", "10001")
FONT["o"] = ("00000", "00000", "01110", "10001", "10001", "10001", "01110")
FONT["p"] = ("00000", "11110", "10001", "10001", "11110", "10000", "10000")
FONT["q"] = ("00000", "01111", "10001", "10001", "01111", "00001", "00001")
FONT["r"] = ("00000", "00000", "10110", "11001", "10000", "10000", "10000")
FONT["s"] = ("00000", "00000", "01111", "10000", "01110", "00001", "11110")
FONT["t"] = ("01000", "01000", "11100", "01000", "01000", "01000", "00110")
FONT["u"] = ("00000", "00000", "10001", "10001", "10001", "10011", "01101")
FONT["v"] = ("00000", "00000", "10001", "10001", "10001", "01010", "00100")
FONT["w"] = ("00000", "00000", "10001", "10001", "10101", "10101", "01010")
FONT["x"] = ("00000", "00000", "10001", "01010", "00100", "01010", "10001")
FONT["y"] = ("00000", "00000", "10001", "10001", "01111", "00001", "01110")
FONT["z"] = ("00000", "00000", "11111", "00010", "00100", "01000", "11111")


def text_w(s, scale):
    return len(s) * 6 * scale


def draw_text(x, y, s, scale, c):
    for ch in s:
        g = FONT.get(ch, FONT[" "])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == "1":
                    fill_rect(x + col * scale, y + r * scale, scale, scale, c)
        x += 6 * scale
    return x


def draw_text_c(x, y, w, s, scale, c):
    tw = text_w(s, scale)
    draw_text(x + (w - tw) // 2, y, s, scale, c)


def wrap(s, scale, maxw):
    words = s.split(" ")
    lines = []
    cur = ""
    for wd in words:
        t = wd if not cur else cur + " " + wd
        if text_w(t, scale) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_para(x, y, s, scale, c, maxw, maxlines, lh):
    lines = wrap(s, scale, maxw)[:maxlines]
    for i, ln in enumerate(lines):
        draw_text(x, y + i * lh, ln, scale, c)
    return y + len(lines) * lh

def scene_tanker(x, y, w, h):
    fill_rect(x, y, w, h, SKY)
    disc(x + w - 40, y + 22, 14, (255, 214, 120))
    fill_rect(x, y + h - 46, w, 46, SEA)
    fill_rect(x, y + h - 46, w, 3, (120, 200, 235))
    for i in range(6):
        wx = x + 12 + i * 52
        hline(wx, y + h - 34 + (i % 2) * 8, 34, (120, 200, 235), 2)
    hull_y = y + h - 66
    fill_rect(x + 18, hull_y, w - 36, 22, (40, 40, 48))
    fill_rect(x + 18, hull_y + 18, w - 36, 4, RED)
    cols = [(163, 22, 33), (29, 78, 137), (176, 141, 45), (31, 110, 60)]
    for i in range(7):
        fill_rect(x + 26 + i * 40, hull_y - 16, 34, 16, cols[i % 4])
        rect(x + 26 + i * 40, hull_y - 16, 34, 16, INK, 1)
    fill_rect(x + w - 62, hull_y - 34, 26, 18, (240, 240, 235))
    fill_rect(x + w - 56, hull_y - 44, 14, 10, (240, 240, 235))
    disc(x + w - 84, hull_y - 48, 6, (150, 150, 150))
    disc(x + w - 72, hull_y - 54, 8, (170, 170, 170))
    disc(x + w - 60, hull_y - 48, 6, (150, 150, 150))
    line(x + 30, hull_y - 40, x + 44, hull_y - 26, (60, 60, 60), 2)
    fill_rect(x + 8, y + h - 14, 14, 6, (255, 255, 255))
    tri(x + 8, y + h - 14, x + 22, y + h - 14, x + 15, y + h - 24, (255, 255, 255))


def scene_storm(x, y, w, h):
    # h is 48: every element must stay inside y..y+48 (earlier version
    # drew lightning/rain/poles out to y+74, striking through the panel
    # headline and body text below the scene).
    fill_rect(x, y, w, h, (52, 58, 74))
    disc(x + 30, y + 16, 13, (90, 96, 112))
    disc(x + 58, y + 14, 13, (100, 106, 122))
    disc(x + 92, y + 16, 12, (90, 96, 112))
    disc(x + w - 40, y + 15, 12, (100, 106, 122))
    fill_rect(x, y + 24, w, 5, (90, 96, 112))
    fill_rect(x, y + 36, w, 12, (30, 34, 44))
    for i in range(8):
        rx = x + 10 + i * 28
        line(rx, y + 27 + (i % 2) * 2, rx - 3, y + 34 + (i % 2) * 2, (150, 190, 230), 1)
    vline(x + 22, y + 30, 18, (20, 20, 24), 2)
    vline(x + w - 26, y + 30, 18, (20, 20, 24), 2)
    line(x + 22, y + 32, x + w - 26, y + 35, (20, 20, 24), 1)
    cx = x + w // 2
    line(cx, y + 26, cx - 9, y + 31, (255, 220, 60), 2)
    line(cx - 9, y + 31, cx + 1, y + 31, (255, 220, 60), 2)
    line(cx + 1, y + 31, cx - 5, y + 36, (255, 220, 60), 2)
    fill_rect(x + 30, y + 41, 26, 5, (255, 220, 60))
    fill_rect(x + 34, y + 38, 18, 3, (255, 220, 60))


def scene_market(x, y, w, h):
    fill_rect(x, y, w, h, CREAM)
    rect(x, y, w, h, INK, 1)
    vline(x + 10, y + 6, h - 16, INK, 1)
    hline(x + 10, y + h - 10, w - 20, INK, 1)
    bars = [14, 20, 17, 26, 24, 34, 31, 42]
    bw = (w - 30) // len(bars)
    for i, v in enumerate(bars):
        bx = x + 14 + i * bw
        bh = min(v, 38)
        fill_rect(bx, y + h - 10 - bh, bw - 3, bh, GREEN if i >= 4 else BLUE)
    line(x + 14, y + h - 24, x + w - 16, y + 10, RED, 3)
    tri(x + w - 16, y + 10, x + w - 26, y + 8, x + w - 18, y + 20, RED)
    fill_rect(x + w - 92, y + 4, 88, 12, RED)
    draw_text(x + w - 88, y + 6, "+3.74%", 1, WHITE)


def scene_stadium(x, y, w, h):
    fill_rect(x, y, w, h, (28, 90, 52))
    fill_rect(x, y, w, 12, (120, 30, 40))
    for i in range(14):
        fill_rect(x + 4 + i * 17, y + 3, 9, 6, (240, 230, 200))
    fill_rect(x, y + 12, w, h - 12, (34, 110, 58))
    for i in range(5):
        fill_rect(x, y + 14 + i * 10, w, 4, (28, 96, 50))
    rect(x + w // 2 - 46, y + 18, 92, h - 26, WHITE, 1)
    hline(x, y + h // 2 + 4, w, WHITE, 1)
    circle(x + w // 2, y + h // 2 + 4, 12, WHITE, 1)
    disc(x + w // 2 - 26, y + h - 16, 7, WHITE)
    disc(x + w // 2 - 26, y + h - 16, 7, WHITE)
    for dx, dy in ((-3, -2), (3, -2), (0, 3)):
        px(x + w // 2 - 26 + dx, y + h - 16 + dy, INK)
    disc(x + w // 2 + 30, y + 26, 5, (255, 255, 255))


def scene_rocket(x, y, w, h):
    fill_rect(x, y, w, h, (14, 20, 44))
    for (sx, sy) in ((12, 10), (40, 22), (w - 20, 8), (w - 48, 18), (24, 34), (w - 30, 34)):
        px(x + sx, y + sy, WHITE)
        px(x + sx + 1, y + sy, WHITE)
    tri(x + w // 2, y + 6, x + w // 2 - 9, y + 24, x + w // 2 + 9, y + 24, (220, 225, 235))
    fill_rect(x + w // 2 - 9, y + 24, 18, 26, (220, 225, 235))
    fill_rect(x + w // 2 - 9, y + 34, 18, 6, RED)
    tri(x + w // 2 - 9, y + 34, x + w // 2 - 17, y + 50, x + w // 2 - 9, y + 50, RED)
    tri(x + w // 2 + 9, y + 34, x + w // 2 + 17, y + 50, x + w // 2 + 9, y + 50, RED)
    tri(x + w // 2, y + h - 4, x + w // 2 - 6, y + 47, x + w // 2 + 6, y + 47, (255, 170, 40))
    tri(x + w // 2, y + h - 12, x + w // 2 - 3, y + 47, x + w // 2 + 3, y + 47, (255, 220, 60))
    line(x + 8, y + h - 8, x + w - 8, y + h - 8, (90, 110, 150), 1)

LEAD_HEAD = "US DISABLES SECOND SHIP IN IRAN BLOCKADE"
LEAD_BODY = ("The US military said it disabled a second merchant ship trying to breach its "
    "blockade of Iranian ports, a Palau-flagged vessel stopped in the Gulf of Oman. "
    "It was day 16 of the blockade, as Iran kept up attacks on ships in the Strait of "
    "Hormuz and oil prices climbed toward $97 a barrel. Washington's campaign has "
    "raised fears of a wider war in the Gulf, with Europe's airlines already "
    "grounded by soaring jet fuel prices.")

PANELS = [
    ("STORM BLACKOUTS",
     "Hundreds of thousands of homes in the eastern US were still without power."),
    ("ASIAN MARKETS RALLY",
     "Shanghai gained 3.74% and Hong Kong 2.11% as Beijing pledged support."),
    ("FOREST STUN CHELSEA",
     "Forest beat Chelsea 3-2 at the City Ground; Gibbs-White scored twice."),
    ("DARK EAGLE DEPLOYED",
     "The US Army deployed its first long-range hypersonic weapon battery."),
]

STORIES = [
    ("EU FAILS TO AGREE 45BN UKRAINE LOAN",
     "EU leaders ended a summit without a deal on the 2028-2034 budget or a new 45 "
     "billion euro loan for Kyiv, leaving Ukraine funding unresolved."),
    ("ZELENSKY QUESTIONS TRUMP-PUTIN TIES",
     "Ukraine's president told the BBC it is strange for Trump to call Putin a friend, "
     "as Kyiv offered a Black Sea ceasefire."),
    ("SPAIN VOTES SUNDAY AS RIGHT LEADS POLLS",
     "Spain holds a snap general election on Sunday, with conservatives ahead and "
     "housing, migration and the economy dominating the campaign."),
    ("CONGO EBOLA CASES PASS 12,000",
     "Confirmed Ebola cases in DR Congo passed 12,000, with 5,900 deaths, in the "
     "second-largest outbreak on record, as fighting disrupts aid."),
    ("KENYA CULT LEADER GUILTY IN 123 DEATHS",
     "A court in Mombasa convicted Paul Mackenzie of manslaughter over 123 followers "
     "who starved, in the Shakahola cult case."),
    ("ISRAELI STRIKES KILL FOUR IN GAZA",
     "Israeli attacks killed at least four Palestinians in Gaza on Friday, while the "
     "son of the Hamas chief survived a strike."),
    ("TWO ITALIANS KILLED IN KUWAIT ATTACK",
     "Two Italians were killed in a drone attack in Kuwait, in a widening of the "
     "region's conflict."),
    ("HOUTHI STRIKE HITS SAUDI JAZAN REFINERY",
     "A strike blamed on Yemen's Houthis hit Saudi Arabia's Jazan refinery, a day "
     "after they claimed to target Ras Tanura."),
    ("US PARTNERS REJECT NEW TARIFF REASONS",
     "US trading partners rejected Washington's new justification for tariffs, as "
     "trade tensions rose again."),
    ("NORTH KOREA 'HALTS' AID TO RUSSIA",
     "North Korea has reportedly suspended military aid to Russia, a possible shift "
     "in the war's supply lines."),
    ("DE COS CHOSEN AS NEXT ECB PRESIDENT",
     "European leaders backed Pablo Hernandez de Cos to succeed Christine Lagarde as "
     "president of the European Central Bank."),
    ("UN NAMES 16 HUNGER HOTSPOTS",
     "The United Nations identified 16 hunger hotspots where food insecurity is "
     "expected to worsen in the coming months."),
    ("BRITAIN CALLS UP 100,000 VETERANS",
     "Britain contacted 100,000 veterans over military readiness, as Europe prepares "
     "for a possible wider war."),
    ("CANADA COURT UPHOLDS QUEBEC SYMBOLS BAN",
     "Canada's Supreme Court largely upheld a Quebec law banning some public workers "
     "from wearing religious symbols."),
    ("NEW ZEALAND COALITION ONE SEAT SHORT",
     "Final election results left New Zealand's ruling coalition one seat short of a "
     "majority, forcing a deal with the Opportunity Party."),
    ("TAIWAN VOTES IN ELECTIONS SATURDAY",
     "Taiwan holds local elections on Saturday, a test for President Lai's party "
     "ahead of the 2028 presidential race."),
    ("CHINA PLANS DEFENCE EDUCATION DRIVE",
     "China issued a five-year plan to expand national defence education through "
     "2030, reaching students and gig workers."),
    ("LULA PICKS BRADESCO CHIEF AS MINISTER",
     "Brazil's President Lula picked Bradesco chairman Luiz Carlos Trabuco Cappi as "
     "his next finance minister."),
    ("TRUMP WOULD WELCOME PUTIN AT G20",
     "President Trump said he would welcome Russia's Putin at next month's G20 summit "
     "in Florida, though he doubted he would come."),
    ("NORSE ATLANTIC HALTS FLIGHTS",
     "Norway's Norse Atlantic suspended all flights and said it would file for "
     "bankruptcy without emergency financing."),
    ("RUSSIAN FLOTILLA TURNS BACK FROM LIBYA",
     "A Russian military flotilla bound for Libya turned around after a warship was "
     "sunk on 22 November, sources said."),
    ("14 DEAD ON MIGRANT BOAT OFF CANARIES",
     "Fourteen people were found dead on a migrant boat off Spain's Canary Islands."),
    ("MEXICO SLAMS DEA TIP LINE",
     "Mexico's government condemned a DEA crime tip line as foreign interference and "
     "filed a complaint with Washington."),
    ("COSTA RICA BARS UN RAPPORTEUR",
     "Costa Rica denied entry to the UN special rapporteur on the Palestinian "
     "territories, drawing criticism from the UN rights chief."),
    ("S&P CUTS FRANCE OUTLOOK TO NEGATIVE",
     "S&P cut France's outlook to negative, citing the budget and political "
     "uncertainty."),
    ("SHANGHAI SOARS 3.7% ON BEIJING SUPPORT",
     "Chinese shares rallied after the State Council reaffirmed support for the "
     "market; Shanghai gained 3.74% and the Star 50 jumped 13.8%."),
    ("SENSEX TUMBLES 989 POINTS",
     "India's Sensex fell 989 points to 83,339 as IT stocks slid, oil rose and the "
     "rupee sank to 92.98 per dollar."),
    ("TOKYO INFLATION FASTEST THIS YEAR",
     "Tokyo's core inflation rose at its fastest pace this year, backing the case "
     "for a Bank of Japan rate rise on 18 December."),
    ("BRENT OIL NEARS $97 ON SUPPLY FEARS",
     "Brent crude rose to 97.22 dollars a barrel, its first weekly gain in November, "
     "on Middle East supply fears."),
    ("NFL: BEARS, EAGLES, BILLS WIN THRILLERS",
     "Thanksgiving NFL: Chicago beat Detroit 39-35, Philadelphia rallied past Dallas "
     "39-38 and Buffalo edged Kansas City 13-10."),
    ("TEXAS TECH REACHES BIG 12 FINAL",
     "No. 11 Texas Tech beat TCU 48-27 to secure a place in the Big 12 Championship "
     "Game."),
    ("WORLD UYGHUR CONGRESS URGES ACTION",
     "The World Uyghur Congress welcomed a US probe finding state-imposed Uyghur "
     "forced labour and urged global action."),
    ("INDIA AND EU PUSH UKRAINE PEACE",
     "India and the EU pushed for peace in Ukraine and condemned cross-border "
     "terrorism at their 12th foreign policy talks."),
    ("RUSSIAN SCIENTISTS SEEK ANCIENT ICE",
     "Russian scientists will search Antarctica for ice up to 1.5 million years old, "
     "a record of Earth's ancient climate."),
]

TICKER = ("ALSO: Dollar set for weekly gain - UN rights chief seeks US visit - Erdogan "
    "ratifies Mecca defence pact - Depardieu faces new court case - Karachi now 2nd "
    "most polluted city - Venezuela eyes lifting opposition bans - US-made cars 40% "
    "of Canadian imports, down from 49.1% in 2024")

def main():
    fill_rect(0, 0, W, H, PAPER)
    # Masthead
    fill_rect(0, 0, W, 4, NAVY)
    draw_text_c(0, 10, W, "THE WORLD TODAY", 6, NAVY)
    draw_text_c(0, 58, W, "FRIDAY 27 NOVEMBER 2026", 2, RED)
    draw_text(16, 60, "No. 331", 1, GREY)
    draw_text(W - 16 - text_w("PRICE: FREE", 1), 60, "PRICE: FREE", 1, GREY)
    hline(0, 78, W, NAVY, 3)
    hline(0, 83, W, RED, 1)

    # Lead story
    draw_text(16, 94, "LEAD STORY - GULF OF OMAN", 1, RED)
    draw_para(16, 110, LEAD_HEAD, 3, NAVY, 600, 2, 24)
    draw_para(16, 164, LEAD_BODY, 1, INK, 600, 6, 10)
    scene_tanker(636, 94, 372, 148)
    draw_para(636, 246, "A tanker in the Gulf of Oman, where the US disabled a second ship breaching the Iran blockade.", 1, GREY, 372, 2, 9)
    hline(16, 268, 992, INK, 1)

    # Scene panels
    scenes = [scene_storm, scene_market, scene_stadium, scene_rocket]
    for i in range(4):
        x = 16 + i * 248
        rect(x, 274, 240, 94, INK, 1)
        scenes[i](x + 1, 275, 238, 48)
        head, body = PANELS[i]
        draw_text(x + 6, 328, head, 2, NAVY)
        draw_para(x + 6, 344, body, 1, INK, 228, 2, 9)

    # Story grid: 2 columns x 17 rows
    col_x = [16, 520]
    col_w = 488
    for idx, (head, body) in enumerate(STORIES):
        col = idx // 17
        row = idx % 17
        x = col_x[col]
        y = 376 + row * 35
        fill_rect(x, y + 2, 8, 8, RED)
        draw_text(x + 14, y, head, 2, NAVY)
        draw_para(x + 14, y + 16, body, 1, INK, col_w - 14, 2, 9)

    # Footer
    hline(16, 976, 992, NAVY, 2)
    draw_para(16, 984, TICKER, 1, INK, 992, 2, 9)
    draw_text_c(0, 1006, W, "THE WORLD TODAY - FRIDAY 27 NOVEMBER 2026 - 46 STORIES - 20+ REGIONS", 1, GREY)

    os.makedirs("/output", exist_ok=True)
    n = write_png("/output/entry.png")
    sys.stdout.write("wrote /output/entry.png %d bytes\n" % n)


if __name__ == "__main__":
    main()
