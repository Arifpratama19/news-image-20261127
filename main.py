#!/usr/bin/env python3
"""THE WORLD TODAY -- Friday 27 November 2026.

Draws a one-page newspaper front page summarising the world news of
Friday 27 November 2026, using only the Python standard library and PIL.
Deterministic: no randomness, no timestamps, no network.
Writes exactly one file: /output/entry.png (1024x1024, PNG).
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"

# ---- palette (small, flat colours keep the PNG small) ----
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (158, 28, 28)
BLUE = (24, 58, 110)
GREY = (90, 88, 82)
LIGHT = (226, 220, 204)
RULE = (60, 58, 52)
SKY = (168, 205, 225)
SEA = (38, 96, 140)
GREEN = (46, 110, 62)
GOLD = (198, 148, 42)

FD = "/usr/share/fonts/truetype/dejavu"
FL = "/usr/share/fonts/truetype/liberation"


def font(path, size):
    return ImageFont.truetype(path, size)


F_MAST = font(FL + "/LiberationSerif-Bold.ttf", 66)
F_MAST_SUB = font(FL + "/LiberationSans-Bold.ttf", 15)
F_DATE = font(FL + "/LiberationSans-Bold.ttf", 16)
F_LEAD_H = font(FL + "/LiberationSerif-Bold.ttf", 31)
F_LEAD_B = font(FL + "/LiberationSerif-Regular.ttf", 16)
F_KICK = font(FL + "/LiberationSans-Bold.ttf", 11)
F_HEAD = font(FL + "/LiberationSerif-Bold.ttf", 17)
F_BODY = font(FL + "/LiberationSans-Regular.ttf", 12)
F_BRIEF_H = font(FL + "/LiberationSans-Bold.ttf", 12)
F_BRIEF_B = font(FL + "/LiberationSans-Regular.ttf", 10)
F_CAP = font(FL + "/LiberationSans-Italic.ttf", 11)
F_SEC = font(FL + "/LiberationSans-Bold.ttf", 14)
F_FOOT = font(FL + "/LiberationSans-Regular.ttf", 11)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines that fit `width` px."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, width, max_lines, lh, fill=INK):
    """Draw wrapped text; returns y just below the last line drawn."""
    lines = wrap(draw, text, fnt, width)[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def rule(draw, x, y, w, fill=RULE, width=1):
    draw.line([(x, y), (x + w, y)], fill=fill, width=width)


# ---------------------------------------------------------------- scenes
def scene_tanker(d, x, y, w, h):
    """Lead illustration: a tanker in the Strait of Hormuz at dusk."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.ellipse([x + w - 78, y + 14, x + w - 18, y + 74], fill=(240, 196, 90))
    d.rectangle([x, y + h - 62, x + w, y + h], fill=SEA)
    for i in range(5):  # wave lines
        wx = x + 12 + i * 78
        d.arc([wx, y + h - 46, wx + 56, y + h - 26], 0, 180, fill=(210, 228, 240), width=3)
        d.arc([wx + 30, y + h - 26, wx + 86, y + h - 6], 0, 180, fill=(210, 228, 240), width=3)
    # tanker hull and superstructure
    d.polygon([(x + 30, y + h - 62), (x + w - 30, y + h - 62),
               (x + w - 52, y + h - 34), (x + 52, y + h - 34)], fill=(122, 30, 30))
    d.rectangle([x + w - 128, y + h - 118, x + w - 62, y + h - 62], fill=(240, 236, 224))
    d.rectangle([x + w - 122, y + h - 112, x + w - 68, y + h - 100], fill=(30, 60, 90))
    d.rectangle([x + 58, y + h - 96, x + 96, y + h - 62], fill=(240, 236, 224))
    d.rectangle([x + 62, y + h - 92, x + 92, y + h - 80], fill=(30, 60, 90))
    # funnels / masts
    d.rectangle([x + w - 100, y + h - 138, x + w - 90, y + h - 118], fill=(60, 60, 60))
    d.line([(x + 70, y + h - 96), (x + 70, y + h - 128)], fill=(60, 60, 60), width=3)
    # helicopter above
    hx, hy = x + 92, y + 26
    d.ellipse([hx, hy, hx + 52, hy + 16], fill=(40, 40, 40))
    d.line([(hx + 6, hy + 4), (hx + 46, hy + 4)], fill=(40, 40, 40), width=4)
    d.line([(hx + 52, hy + 8), (hx + 74, hy + 8)], fill=(40, 40, 40), width=3)
    d.line([(hx + 26, hy + 16), (hx + 22, hy + 26)], fill=(40, 40, 40), width=3)
    d.line([(hx + 26, hy + 16), (hx + 30, hy + 26)], fill=(40, 40, 40), width=3)
    d.text((x + 10, y + 8), "STRAIT OF HORMUZ", font=F_CAP, fill=INK)


def scene_storm(d, x, y, w, h):
    """Storm clouds, rain and a leaning power pole."""
    d.rectangle([x, y, x + w, y + h], fill=(96, 104, 122))
    d.ellipse([x + 8, y + 6, x + 76, y + 34], fill=(60, 64, 78))
    d.ellipse([x + 52, y + 0, x + 128, y + 30], fill=(70, 74, 88))
    d.ellipse([x + 108, y + 8, x + 168, y + 36], fill=(60, 64, 78))
    d.polygon([(x + 120, y + 34), (x + 104, y + 62), (x + 118, y + 62),
               (x + 100, y + 88), (x + 132, y + 56), (x + 118, y + 56)],
              fill=(240, 200, 60))
    for i in range(6):  # rain
        rx = x + 14 + i * 28
        d.line([(rx, y + 44), (rx - 6, y + 58)], fill=(180, 196, 214), width=2)
        d.line([(rx + 8, y + 60), (rx + 2, y + 70)], fill=(180, 196, 214), width=2)
    # leaning pole with sagging wire
    d.line([(x + 30, y + h - 4), (x + 46, y + 40)], fill=(40, 32, 24), width=5)
    d.line([(x + 46, y + 40), (x + w - 12, y + 62)], fill=(40, 32, 24), width=2)
    d.line([(x + 46, y + 40), (x + w - 12, y + 62)], fill=(40, 32, 24), width=2)
    d.rectangle([x + 10, y + h - 8, x + w, y + h], fill=(52, 58, 52))


def scene_stadium(d, x, y, w, h):
    """Floodlit football stadium at night."""
    d.rectangle([x, y, x + w, y + h], fill=(22, 34, 66))
    for fx in (x + 18, x + w - 46):
        d.rectangle([fx, y + 8, fx + 28, y + 26], fill=(240, 240, 220))
        for k in range(3):
            d.ellipse([fx + 3 + k * 9, y + 12, fx + 9 + k * 9, y + 18], fill=(255, 240, 150))
    d.polygon([(x + 14, y + h - 34), (x + w - 14, y + h - 34),
               (x + w - 40, y + h - 64), (x + 40, y + h - 64)], fill=(210, 214, 220))
    d.text((x + 8, y + 4), "5-1", font=F_BRIEF_H, fill=(255, 255, 255))
    d.rectangle([x + 14, y + h - 34, x + w - 14, y + h], fill=GREEN)
    for s in range(5):  # pitch stripes
        d.rectangle([x + 14 + s * 36, y + h - 34, x + 32 + s * 36, y + h], fill=(56, 128, 72))
    d.ellipse([x + w // 2 - 16, y + h - 30, x + w // 2 + 16, y + h - 6],
              outline=(240, 240, 240), width=2)
    d.ellipse([x + w // 2 - 4, y + h - 22, x + w // 2 + 4, y + h - 14],
              fill=(240, 240, 240))


def scene_chess(d, x, y, w, h):
    """Chess board mid-game, world championship in Geneva."""
    d.rectangle([x, y, x + w, y + h], fill=(222, 206, 178))
    s = (h - 16) // 8
    ox, oy = x + 8, y + 8
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s, oy + (r + 1) * s],
                            fill=(240, 232, 214))
            else:
                d.rectangle([ox + c * s, oy + r * s, ox + (c + 1) * s, oy + (r + 1) * s],
                            fill=(92, 66, 44))
    # pieces: simple discs with crowns
    def piece(cx, cy, col):
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=col, outline=(0, 0, 0))
        d.polygon([(cx - 5, cy - 5), (cx, cy - 11), (cx + 5, cy - 5)], fill=col,
                  outline=(0, 0, 0))
    piece(ox + 4 * s + s // 2, oy + 0 * s + s // 2, (20, 20, 20))
    piece(ox + 3 * s + s // 2, oy + 1 * s + s // 2, (20, 20, 20))
    piece(ox + 4 * s + s // 2, oy + 7 * s + s // 2, (245, 245, 240))
    piece(ox + 5 * s + s // 2, oy + 6 * s + s // 2, (245, 245, 240))
    piece(ox + 2 * s + s // 2, oy + 3 * s + s // 2, (20, 20, 20))
    piece(ox + 6 * s + s // 2, oy + 4 * s + s // 2, (245, 245, 240))


def scene_satellite(d, x, y, w, h):
    """Satellites above the Earth; FCC clears a million-satellite plan."""
    d.rectangle([x, y, x + w, y + h], fill=(12, 18, 40))
    for sx, sy in [(x + 20, y + 14), (x + 70, y + 30), (x + 130, y + 10),
                   (x + 160, y + 44), (x + 40, y + 52), (x + 100, y + 58)]:
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 255))
    d.ellipse([x - 40, y + h - 34, x + w + 40, y + h], fill=(38, 96, 140))
    d.ellipse([x + 16, y + h - 22, x + w - 16, y + h], fill=(58, 130, 170))
    # satellite body + panels
    d.rectangle([x + 66, y + 16, x + 96, y + 32], fill=(200, 200, 200))
    d.rectangle([x + 34, y + 20, x + 64, y + 30], fill=(40, 80, 160))
    d.rectangle([x + 98, y + 20, x + 128, y + 30], fill=(40, 80, 160))
    d.line([(x + 132, y + 32), (x + 148, y + 46)], fill=(200, 200, 200), width=2)
    d.rectangle([x + 118, y + 48, x + 140, y + 60], fill=(200, 200, 200))
    d.rectangle([x + 104, y + 52, x + 116, y + 58], fill=(40, 80, 160))
    d.rectangle([x + 142, y + 52, x + 154, y + 58], fill=(40, 80, 160))


def scene_market(d, x, y, w, h):
    """Rising market bars over a city skyline; Shanghai +3.74%."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 208))
    # skyline
    for bx, bh, bw in [(x + 8, 34, 22), (x + 36, 52, 18), (x + 60, 28, 24),
                       (x + 90, 44, 20), (x + 116, 60, 18), (x + 140, 38, 22)]:
        d.rectangle([bx, y + h - 10 - bh, bx + bw, y + h - 10], fill=(120, 116, 108))
        for wy in range(y + h - 6 - bh, y + h - 12, 10):
            d.rectangle([bx + 4, wy, bx + 8, wy + 4], fill=(240, 220, 120))
    # rising bars (scaled to the scene height)
    base = y + h - 8
    for bx, bh in [(x + 20, 16), (x + 52, 26), (x + 84, 36),
                   (x + 116, 46), (x + 148, 56)]:
        d.rectangle([bx, base - bh, bx + 22, base], fill=(46, 110, 62))
    d.line([(x + 16, base - 12), (x + 52, base - 22), (x + 88, base - 32),
            (x + 124, base - 42), (x + 166, base - 54)], fill=RED, width=3)
    d.polygon([(x + 166, base - 54), (x + 152, base - 52), (x + 164, base - 40)],
              fill=RED)
    d.rectangle([x + 6, y + 4, x + 66, y + 20], fill=PAPER)
    d.text((x + 8, y + 6), "+3.74%", font=F_BRIEF_H, fill=GREEN)

# ---------------------------------------------------------------- stories
# Every story below was first reported on Friday 27 November 2026.
LEAD = {
    "kick": "GULF OF OMAN  |  LEAD STORY",
    "head": "U.S. DISABLES SECOND SHIP IN IRAN BLOCKADE",
    "body": ("A U.S. aircraft fired precision munitions at the stern of a "
             "Palau-flagged merchant ship in the Gulf of Oman after repeated "
             "warnings, knocking out its propulsion. The crew was unharmed. "
             "It is the second ship stopped this way since the blockade of "
             "Iranian ports began, and an Iranian adviser said the Strait of "
             "Hormuz will not reopen."),
}

GRID = [
    ("SPAIN",
     "Spain votes Sunday as conservatives lead polls",
     "Sanchez makes his final pitch before Sunday's vote. Housing and "
     "immigration top the agenda."),
    ("UKRAINE",
     "Zelensky questions Trump's 'friend' Putin",
     "Zelensky called it strange to call Putin a friend. Kyiv offered a "
     "Black Sea ceasefire."),
    ("EUROPE",
     "EU summit ends with no budget or Ukraine loan deal",
     "Leaders left Brussels with no deal on the budget or a 45bn euro loan "
     "for Ukraine."),
    ("CONGO",
     "Ebola outbreak passes 12,000 cases",
     "Cases in DR Congo passed 12,000, with 5,900 deaths. Fighting hampers "
     "the response."),
    ("KENYA",
     "Cult leader convicted over 123 more deaths",
     "A court found Mackenzie guilty over 123 starved followers. He is "
     "already serving 200 years."),
    ("GAZA",
     "Israeli strikes kill four in Gaza",
     "Four Palestinians were killed on Friday. Hamas said a bid to kill the "
     "leader's son failed."),
    ("KUWAIT",
     "Two Italians killed in Kuwait drone strike",
     "Two Italian technicians died in a drone strike on a Kuwaiti base. "
     "Tehran denied blame."),
    ("CANADA",
     "Top court upholds Quebec religious symbols ban",
     "Canada's top court upheld Bill 21, barring public servants from "
     "wearing religious symbols."),
    ("NEW ZEALAND",
     "Coalition falls one seat short of majority",
     "Luxon's coalition fell one seat short, at 65. The Opportunity Party "
     "holds the balance."),
    ("CHINA",
     "Shanghai stocks jump 3.74% in best day in two years",
     "Chinese shares surged as factory profits grew again. The Hang Seng "
     "rose 3.32%."),
    ("GERMANY",
     "Germany approves record defence budget",
     "Berlin approved its largest defence spending since the Cold War, as "
     "Europe rearms."),
    ("ESTONIA",
     "Estonia to shut all road crossings with Russia",
     "All five crossings close on 1 December. NATO jets scrambled as a "
     "drone entered Latvia."),
    ("UNITED STATES",
     "Storms leave hundreds of thousands without power",
     "Thanksgiving storms cut power in the east. Macy's moved its parade "
     "to Saturday."),
    ("BRAZIL",
     "Lula picks banker Trabuco as finance minister",
     "Lula chose Bradesco chairman Trabuco, 75, as finance minister. "
     "Investors welcomed the pick."),
    ("MEXICO",
     "Mexico protests DEA tip line as interference",
     "Mexico filed a formal complaint after the DEA opened tip lines on "
     "cartels and officials."),
    ("VENEZUELA",
     "Venezuela to repeal law barring opposition",
     "Caracas will scrap the law barring opposition figures from office, "
     "after Machado's return."),
]

BRIEF = [
    ("TAIWAN", "Taiwan votes in local polls test for Lai",
     "Mayors and councils elected on Saturday."),
    ("UGANDA", "Uganda trials Moderna Ebola vaccine",
     "Tested as the Congo outbreak grows."),
    ("SUDAN", "UN warns of hunger in 16 hotspots",
     "Conflict, fuel costs and aid cuts drive it."),
    ("EGYPT", "Driver held after Cairo tanker fire",
     "The fire killed 31 and injured 21."),
    ("BANGLADESH", "Garment workers clash with police",
     "400 factories shut over a wage row."),
    ("AUSTRALIA", "Australia keeps gas for home use",
     "LNG exporters must reserve a fifth."),
    ("JAPAN", "Tokyo inflation backs a rate rise",
     "Core prices rose 2.9% in November."),
    ("IRAQ", "Baghdad moves on Kurdish oil",
     "Federal control of exports and borders."),
    ("ISRAEL", "Eisenkot accuses Likud of stalling",
     "Coalition talks drag; a deadline nears."),
    ("SPACE", "FCC clears SpaceX satellite plan",
     "Astronomers warn of debris and disruption."),
    ("SPACE", "Hera finds crater on asteroid",
     "Europe's probe surveyed the DART target."),
    ("CLIMATE", "Earth tops 2C warming for a week",
     "A first; Antarctic ice hit record lows."),
    ("INDIA", "India presents 2036 Olympics vision",
     "Roadmap shown to the IOC commission."),
    ("SPORT", "Real Madrid hit PSV for five in Europe",
     "Madrid won 5-1; City drew 2-2 with Napoli."),
    ("SPORT", "Forest beat Chelsea 3-2",
     "Gibbs-White scored twice at the City Ground."),
    ("SPORT", "Gukesh draws third title game",
     "Level at 1.5-1.5 with Sindarov in Geneva."),
    ("SPORT", "Brar debuts in Christchurch Test",
     "India bowl first against New Zealand."),
    ("SPORT", "Antonelli fastest in Qatar GP practice",
     "Topped the times at Lusail on Friday."),
    ("FOOTBALL", "FIFA says data stolen in cyberattack",
     "Personal and business data accessed."),
    ("BRITAIN", "Norse Atlantic collapses as fuel soars",
     "Flights halted; UK bills rise 26% in January."),
    ("MOROCCO", "Morocco plans $222m tourism push",
     "Investment up sharply next year."),
    ("USA", "Trump welcomes Putin to G20",
     "Summit set for 14-15 December in Florida."),
    ("MYANMAR", "Myanmar rejects world court orders",
     "Refuses some ICJ measures after ruling."),
    ("CANARY ISLANDS", "Migrants found dead off El Hierro",
     "Boat carried 100 people to the Canaries."),
]

SCENES = [
    ("THE STORM", "Thanksgiving storms cut power across the eastern US.", scene_storm),
    ("THE STADIUM", "Real Madrid 5-1 PSV; Forest 3-2 Chelsea.", scene_stadium),
    ("THE BOARD", "Gukesh and Sindarov draw Game 3 in Geneva.", scene_chess),
    ("THE SKY", "FCC clears SpaceX plan for a million satellites.", scene_satellite),
    ("THE MARKET", "Shanghai +3.74% in its best day in two years.", scene_market),
]

# ---------------------------------------------------------------- layout
HEAD16 = font(FL + "/LiberationSerif-Bold.ttf", 16)
BODY11 = font(FL + "/LiberationSans-Regular.ttf", 11)
MX = 24
CW = 1024 - 2 * MX  # 976


def section_head(d, x, y, w, label):
    d.text((x, y), label, font=F_SEC, fill=INK)
    lw = d.textlength(label, font=F_SEC)
    rule(d, x + lw + 10, y + 8, w - lw - 10, fill=RULE, width=1)
    return y + 20


def draw_grid_story(d, x, y, w, kick, head, body):
    d.text((x, y), kick, font=F_KICK, fill=RED)
    y += 13
    y = text_block(d, x, y, head, HEAD16, w, 2, 18)
    y = text_block(d, x, y, body, BODY11, w, 2, 13)
    return y


def draw_brief(d, x, y, w, kick, head, body):
    # Line heights sum to exactly the 35px column stride (11+13+11):
    # the old 13+15+13 = 41px overflowed the stride, so each item's body
    # was printed over the next item's red kicker.
    d.text((x, y), kick, font=F_KICK, fill=RED)
    y += 11
    y = text_block(d, x, y, head, F_BRIEF_H, w, 1, 13)
    y = text_block(d, x, y, body, F_BRIEF_B, w, 1, 11)
    return y


def draw():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    rule(d, MX, 8, CW, width=2)
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=F_MAST)
    d.text(((W - tw) / 2, 12), title, font=F_MAST, fill=INK)
    d.text((MX, 84), "No. 331", font=F_FOOT, fill=GREY)
    date = "FRIDAY 27 NOVEMBER 2026"
    dw = d.textlength(date, font=F_DATE)
    d.text(((W - dw) / 2, 82), date, font=F_DATE, fill=RED)
    right = "ONE PAGE  •  ONE DAY"
    rw = d.textlength(right, font=F_FOOT)
    d.text((W - MX - rw, 84), right, font=F_FOOT, fill=GREY)
    rule(d, MX, 100, CW, width=2)

    # ---- lead story ----
    scene_tanker(d, MX, 108, 400, 184)
    lx, lw = 440, 1024 - MX - 440
    d.text((lx, 108), LEAD["kick"], font=F_KICK, fill=RED)
    y = text_block(d, lx, 124, LEAD["head"], F_LEAD_H, lw, 2, 35)
    text_block(d, lx, y + 6, LEAD["body"], F_LEAD_B, lw, 5, 19)

    # ---- main grid: 4 columns x 4 stories ----
    gy = section_head(d, MX, 300, CW, "AROUND THE WORLD")
    col_w = 235
    col_x = [MX, MX + 247, MX + 494, MX + 741]
    for vx in col_x[1:]:
        d.line([(vx - 12, gy), (vx - 12, gy + 308)], fill=LIGHT, width=1)
    for ci in range(4):
        y = gy
        for ri in range(4):
            kick, head, body = GRID[ci * 4 + ri]
            draw_grid_story(d, col_x[ci], y, col_w, kick, head, body)
            y += 77

    # ---- scene strip: 5 illustrated scenes ----
    sy = 634
    sw = 185
    for i, (cap, note, fn) in enumerate(SCENES):
        sx = MX + i * (sw + 12)
        fn(d, sx, sy, sw, 72)
        d.text((sx, sy + 76), cap, font=F_KICK, fill=BLUE)
        text_block(d, sx, sy + 89, note, F_CAP, sw, 2, 13)

    # ---- in brief: 4 columns x 6 items ----
    by = section_head(d, MX, 752, CW, "IN BRIEF  —  MORE OF THE DAY")
    for vx in col_x[1:]:
        d.line([(vx - 12, by), (vx - 12, by + 216)], fill=LIGHT, width=1)
    for ci in range(4):
        y = by
        for ri in range(6):
            kick, head, body = BRIEF[ci * 6 + ri]
            draw_brief(d, col_x[ci], y, col_w, kick, head, body)
            y += 35

    # ---- footer ----
    rule(d, MX, 990, CW, width=1)
    foot = ("All stories first reported Friday 27 November 2026.  Sources: BBC, "
            "Reuters, AP, Al Jazeera, CNBC, The Guardian.")
    fw = d.textlength(foot, font=F_FOOT)
    d.text(((W - fw) / 2, 998), foot, font=F_FOOT, fill=GREY)
    return img


def main():
    os.makedirs("/output", exist_ok=True)
    img = draw()
    img.save(OUT, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
