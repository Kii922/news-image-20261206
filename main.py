#!/usr/bin/env python3
"""news-image-20261206 — one image summing up 6 December 2026 world news.

Fresh-authored entrypoint for the make.fun bounty
"Sum up 6 December's world news in one image".
Renders a poster: navy masthead, flat-vector world map with 12 numbered
pins, 12 lead cards, and briefs 13-32 in two columns.
Run: python3 main.py  ->  writes news-image-20261206.png
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "news-image-20261206.png")

W, H = 1600, 2620

NAVY = (10, 30, 60)
NAVY2 = (16, 48, 92)
GOLD = (201, 162, 39)
GOLD_LT = (226, 190, 90)
RED = (198, 32, 48)
RED_DK = (160, 22, 36)
INK = (24, 28, 36)
GREY = (96, 104, 116)
GREY_LT = (226, 230, 235)
OCEAN = (216, 231, 242)
LAND = (239, 230, 207)
LAND_EDGE = (183, 166, 126)
WHITE = (255, 255, 255)
PAPER = (250, 249, 246)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap text, truncating with an ellipsis if it exceeds max_lines."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + "...", font=fnt) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + "..."
    return lines


# ---------------------------------------------------------------- stories
# 12 leads: (number, place, category, headline, subline, lat, lon)
LEADS = [
    (1, "GAZA CITY", "GAZA", "Israel kills Hamas military chief",
     "Nafez Sbeih killed in an overnight strike on an apartment; 6 dead incl. two children; 1,700+ killed since the Oct 2025 ceasefire.",
     31.50, 34.47),
    (2, "ZAPORIZHZHIA", "UKRAINE", "Russia's Dec 6 drone wave hits cities",
     "127 drones overnight, 117 downed; 24 injured incl. four children in Zaporizhzhia; fires in Chernihiv, Kropyvnytskyi, Lviv.",
     47.85, 35.12),
    (3, "BALOCHISTAN", "PAKISTAN", "Car bomb hits Reko Diq mine",
     "2,000kg car bomb at Barrick's copper-gold project; 3 foreigners killed, 23 workers held hostage, 19 freed.",
     29.00, 62.00),
    (4, "STRAIT OF HORMUZ", "HORMUZ", "Five tankers on fire; US F-16 down",
     "Iran says five tankers caught fire in an \u201cillegal\u201d ship-to-ship transfer; a US F-16 went down off Oman on Friday.",
     26.50, 56.30),
    (5, "TEXAS", "USA", "Military executes Fort Hood shooter",
     "Nidal Hasan put to death by firing squad \u2014 first US military execution in 65 years, first by firing squad since WWII.",
     31.10, -97.80),
    (6, "DR CONGO", "CONGO", "Ebola workers killed in attack",
     "Two workers transporting Ebola supplies killed in an armed attack; WHO chief Tedros confirms.",
     0.50, 29.50),
    (7, "BAIDOA", "SOMALIA", "Heavy fighting erupts in Baidoa",
     "Clashes break out in the southern city; rival accounts of who holds parts of the city.",
     3.10, 43.65),
    (8, "BANJUL", "GAMBIA", "Marble vote: results due today",
     "Gambians voted Saturday by dropping glass marbles into drums; Barrow seeks a third term vs Darboe; results due Sunday.",
     13.45, -16.58),
    (9, "SENKAKU / DIAOYU", "CHINA", "Coast guard expels Japanese boat",
     "Chinese vessels drove off a Japanese fishing boat near the disputed islets for a second straight day; 22nd such entry this year.",
     25.70, 123.50),
    (10, "JERUSALEM", "ISRAEL", "Eisenkot races government deadline",
     "Gadi Eisenkot must form a coalition before the Sunday deadline; deal with Bennett signed, still short of a majority.",
     31.77, 35.21),
    (11, "CANBERRA", "AUSTRALIA", "Under-16 social media ban bites",
     "Meta deleted 1.5 million accounts in year one of the world's first under-16 ban; minister says too many children still on.",
     -35.28, 149.13),
    (12, "ABU DHABI", "SPORT", "Abu Dhabi keeps F1 to 2040",
     "Season finale stays in the UAE capital to at least 2040; Ireland's Alex Dunne crowned F2 champion on Sunday.",
     24.45, 54.38),
]

# Briefs 13-32: (number, headline, subline)
BRIEFS = [
    (13, "Gaza floods swamp tent camps", "Heavy rain floods 12 camps sheltering 4,000+ displaced Palestinians."),
    (14, "Pope Leo condemns attacks on civilians", "Urges protection for Ukrainian civilians and Gaza flood relief."),
    (15, "Aleppo to draw power from Turkey", "Syria's Aleppo to draw up to 500 MW of electricity from Turkey's grid."),
    (16, "Schumer to retire in 2028", "Senator Chuck Schumer to retire in 2028, NYT reports."),
    (17, "Hegseth presses for $1.5tn Pentagon budget", "US defence chief presses Congress for the 2027 defence budget."),
    (18, "CIA chief: Ukraine war unlikely to end this winter", "Ratcliffe says Russia may wait out another winter."),
    (19, "Tunnel tyre fire kills 26 in China", "Truck tyre fire in a Fujian highway tunnel kills 26."),
    (20, "Search for missing MH370 resumes", "Families say the search for the missing plane has resumed."),
    (21, "Le Pen meets Meloni in Rome", "Le Pen eyes European alliances ahead of France's 2027 vote."),
    (22, "Mercosur summit: Lula and Milei clash", "Milei takes the bloc presidency in Montevideo; breaks gavel."),
    (23, "Witness: Duterte controlled Davao police", "Witness tells the ICC of killings amid Davao police control."),
    (24, "Trump pardons Billie Holiday", "Posthumous pardon for the jazz icon."),
    (25, "Iran hints at nuclear doctrine shift", "Araghchi warns of a perilous moment."),
    (26, "Senegal president visits Bargny families", "President visits families after the Bargny tragedy."),
    (27, "Three migrants dead in the Channel", "Three dead in two days in the English Channel."),
    (28, "Surfer killed by shark in Australia", "Surfer killed by a shark in New South Wales."),
    (29, "Standard Chartered banking outage", "Widespread digital banking outage across Asia and Africa."),
    (30, "India's mehndi joins UNESCO list", "Mehndi joins the UNESCO intangible heritage list."),
    (31, "Ethiopia's new constitution", "New constitution puts Abiy Ahmed in the presidency."),
    (32, "UN finding on Lebanon war crimes", "UN finds likely Israeli war crimes in Lebanon."),
]

# ---------------------------------------------------------------- map data
# Simplified continent outlines as (lon, lat) points, equirectangular.
NORTH_AMERICA = [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60),
    (-135, 58), (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29),
    (-110, 24), (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12),
    (-83, 9), (-80, 8), (-77, 7), (-79, 9), (-81, 13), (-84, 16),
    (-87, 21), (-90, 21), (-91, 19), (-96, 19), (-97, 26), (-93, 30),
    (-89, 30), (-84, 30), (-81, 25), (-80, 32), (-76, 35), (-74, 40),
    (-70, 42), (-68, 45), (-65, 44), (-60, 47), (-55, 52), (-60, 55),
    (-65, 60), (-68, 58), (-78, 62), (-85, 66), (-92, 66), (-95, 69),
    (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68)]
GREENLAND = [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68),
    (-22, 70), (-20, 74), (-25, 78), (-35, 80), (-55, 80), (-58, 76),
    (-60, 70)]
SOUTH_AMERICA = [(-80, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
    (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44),
    (-74, -50), (-70, -54), (-66, -55), (-65, -50), (-62, -45),
    (-58, -38), (-57, -30), (-48, -28), (-41, -23), (-39, -17),
    (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-53, 4),
    (-58, 6), (-62, 9), (-68, 11), (-72, 12), (-77, 8)]
AFRICA = [(-17, 15), (-16, 20), (-15, 27), (-10, 31), (-5, 35), (0, 36),
    (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (34, 28), (37, 22),
    (39, 18), (43, 12), (48, 11), (51, 10), (46, 5), (42, 0), (40, -5),
    (40, -10), (37, -15), (35, -20), (32, -26), (28, -33), (20, -35),
    (16, -29), (14, -22), (12, -18), (13, -12), (12, -6), (9, -1),
    (9, 4), (-8, 5), (-13, 8), (-17, 12)]
EUROPE = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
    (-2, 50), (0, 51), (3, 53), (5, 53), (8, 57), (10, 59), (5, 60),
    (5, 62), (10, 64), (13, 66), (18, 69), (25, 71), (30, 70), (32, 68),
    (35, 66), (40, 68), (44, 68), (48, 66), (50, 64), (52, 60),
    (55, 58), (58, 55), (60, 52), (55, 50), (50, 48), (48, 46),
    (44, 44), (40, 44), (38, 46), (35, 45), (32, 44), (30, 45),
    (28, 44), (25, 42), (23, 40), (22, 38), (23, 36), (26, 38),
    (28, 37), (30, 36), (27, 37), (23, 36), (20, 38), (18, 40),
    (15, 40), (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36)]
ASIA = [(30, 36), (33, 35), (35, 33), (38, 31), (42, 29), (45, 29),
    (48, 30), (50, 29), (54, 26), (57, 25), (60, 25), (62, 25),
    (66, 25), (68, 23), (70, 21), (73, 20), (76, 18), (77, 15),
    (77, 10), (80, 8), (80, 13), (84, 18), (88, 22), (91, 22),
    (93, 20), (95, 16), (98, 15), (100, 13), (101, 10), (103, 8),
    (105, 9), (107, 11), (109, 13), (106, 20), (108, 18), (110, 20),
    (114, 22), (118, 25), (120, 28), (122, 30), (122, 33), (124, 35),
    (126, 38), (128, 38), (130, 40), (132, 43), (135, 44), (138, 46),
    (140, 48), (142, 50), (142, 53), (140, 55), (138, 58), (136, 60),
    (140, 60), (142, 59), (145, 59), (150, 60), (156, 59), (158, 55),
    (160, 55), (162, 60), (165, 60), (170, 62), (170, 66), (178, 65),
    (178, 68), (170, 70), (165, 70), (160, 70), (155, 69), (150, 70),
    (145, 72), (140, 72), (135, 72), (130, 72), (125, 73), (120, 73),
    (115, 73), (110, 74), (105, 76), (100, 76), (95, 76), (90, 75),
    (85, 74), (80, 73), (75, 72), (70, 72), (65, 69), (60, 69),
    (55, 68), (52, 66), (50, 64), (48, 62), (45, 60), (42, 58),
    (40, 55), (38, 52), (35, 50), (32, 48), (30, 46), (28, 45),
    (30, 44), (32, 44), (35, 44), (38, 46), (40, 46), (42, 47),
    (45, 48), (48, 48), (50, 50), (55, 52), (58, 55), (60, 55),
    (58, 52), (55, 50), (52, 48), (50, 46), (48, 45), (45, 44),
    (42, 43), (40, 42), (38, 41), (35, 41), (33, 41), (30, 41)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33),
    (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
    (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
    (146, -19), (142, -15), (142, -11), (140, -17), (136, -15),
    (135, -12), (132, -11), (130, -13), (126, -14), (122, -17),
    (118, -20), (114, -22)]
JAPAN = [(130, 31), (133, 34), (137, 35), (140, 38), (141, 41),
    (143, 43), (145, 44)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53)]
NEW_ZEALAND = [(167, -45), (170, -42), (174, -39), (177, -38),
    (174, -41), (170, -43), (167, -46)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (50, -20), (47, -24),
    (44, -25), (43, -21)]
CONTINENTS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EUROPE,
              ASIA, AUSTRALIA, JAPAN, UK, NEW_ZEALAND, MADAGASCAR]

# Map frame (equirectangular, lon -170..190, lat 85..-60)
MAP = (40, 230, 1560, 790)


def project(lon, lat):
    x0, y0, x1, y1 = MAP
    px = x0 + (lon + 170.0) / 360.0 * (x1 - x0)
    py = y0 + (85.0 - lat) / 145.0 * (y1 - y0)
    return px, py


def draw_map(draw):
    x0, y0, x1, y1 = MAP
    draw.rectangle([x0, y0, x1, y1], fill=OCEAN, outline=NAVY, width=2)
    # faint graticule
    for lon in range(-150, 181, 30):
        px, _ = project(lon, 0)
        draw.line([(px, y0), (px, y1)], fill=(196, 214, 230), width=1)
    for lat in range(-45, 76, 30):
        _, py = project(0, lat)
        draw.line([(x0, py), (x1, py)], fill=(196, 214, 230), width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # ocean labels
    f_ocean = font(SANS_B, 22)
    for label, lon, lat in [("PACIFIC OCEAN", -135, 5),
                            ("ATLANTIC OCEAN", -30, 20),
                            ("INDIAN OCEAN", 85, -30),
                            ("PACIFIC OCEAN", 155, -10)]:
        px, py = project(lon, lat)
        w_ = draw.textlength(label, font=f_ocean)
        draw.text((px - w_ / 2, py - 12), label, font=f_ocean,
                  fill=(120, 150, 180))


def draw_pin(draw, num, lat, lon, dx=0, dy=0):
    """Numbered red pin. If dx/dy given, badge is offset from the true
    location and joined by a leader line (for pins that sit too close)."""
    tx, ty = project(lon, lat)
    bx, by = tx + dx, ty + dy
    if dx or dy:
        draw.ellipse([tx - 5, ty - 5, tx + 5, ty + 5], fill=RED,
                     outline=WHITE, width=2)
        draw.line([(tx, ty), (bx, by)], fill=INK, width=2)
    r = 15
    draw.ellipse([bx - r, by - r, bx + r, by + r], fill=RED,
                 outline=WHITE, width=3)
    f_num = font(SANS_B, 20)
    t = str(num)
    tw = draw.textlength(t, font=f_num)
    draw.text((bx - tw / 2, by - 13), t, font=f_num, fill=WHITE)


def draw_masthead(draw):
    draw.rectangle([0, 0, W, 168], fill=NAVY)
    draw.rectangle([0, 168, W, 174], fill=GOLD)
    f_title = font(SERIF_B, 76)
    f_date = font(SANS_B, 30)
    f_sub = font(SANS, 24)
    draw.text((60, 22), "WORLD NEWS", font=f_title, fill=WHITE)
    d = "SUNDAY 6 DECEMBER 2026"
    dw = draw.textlength(d, font=f_date)
    draw.text((W - 60 - dw, 38), d, font=f_date, fill=GOLD_LT)
    # bottom row of the masthead: kicker left, strapline right
    draw.rectangle([60, 132, 72, 144], fill=GOLD)
    draw.text((84, 122), "THE DAY IN ONE PICTURE", font=font(SANS_B, 22),
              fill=GOLD_LT)
    s = "32 STORIES  \u00b7  ONE IMAGE  \u00b7  EVERYTHING THAT MATTERED TODAY"
    sw = draw.textlength(s, font=f_sub)
    draw.text((W - 60 - sw, 122), s, font=f_sub, fill=(190, 205, 225))


# ---------------------------------------------------------------- icons
def draw_icon(draw, kind, x, y, s=64):
    """White pictogram inside the navy 64px icon square at (x, y)."""
    cx, cy = x + s // 2, y + s // 2
    w = (255, 255, 255)
    if kind == 1:  # crosshair / target
        draw.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], outline=w, width=4)
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=w)
        for dx, dy in [(0, -26), (0, 26), (-26, 0), (26, 0)]:
            draw.line([(cx, cy), (cx + dx, cy + dy)], fill=w, width=4)
    elif kind == 2:  # drone
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=w)
        for dx, dy in [(-20, -16), (20, -16), (-20, 16), (20, 16)]:
            draw.line([(cx, cy), (cx + dx, cy + dy)], fill=w, width=4)
            draw.ellipse([cx + dx - 8, cy + dy - 8, cx + dx + 8, cy + dy + 8],
                         outline=w, width=3)
    elif kind == 3:  # explosion star
        pts = []
        for i in range(16):
            ang = math.pi * i / 8
            r = 24 if i % 2 == 0 else 10
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        draw.polygon(pts, fill=w)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=NAVY)
    elif kind == 4:  # tanker / ship
        draw.polygon([(cx - 24, cy + 6), (cx + 24, cy + 6), (cx + 18, cy + 20),
                      (cx - 18, cy + 20)], fill=w)
        draw.rectangle([cx - 16, cy - 12, cx + 16, cy + 4], fill=w)
        draw.rectangle([cx - 8, cy - 20, cx + 8, cy - 12], fill=w)
        for wx in (-26, -8, 10):
            draw.arc([cx + wx, cy + 22, cx + wx + 12, cy + 30], 0, 180,
                     fill=w, width=3)
    elif kind == 5:  # gavel
        draw.line([(cx - 20, cy + 18), (cx + 14, cy - 16)], fill=w, width=6)
        draw.line([(cx + 2, cy - 22), (cx + 24, cy - 4)], fill=w, width=10)
        draw.line([(cx - 24, cy + 22), (cx + 24, cy + 22)], fill=w, width=5)
    elif kind == 6:  # medical cross
        draw.rectangle([cx - 8, cy - 22, cx + 8, cy + 22], fill=w)
        draw.rectangle([cx - 22, cy - 8, cx + 22, cy + 8], fill=w)
    elif kind == 7:  # clash: crossed swords
        draw.line([(cx - 20, cy - 20), (cx + 20, cy + 20)], fill=w, width=6)
        draw.line([(cx + 20, cy - 20), (cx - 20, cy + 20)], fill=w, width=6)
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=w)
    elif kind == 8:  # ballot box + marble
        draw.rectangle([cx - 20, cy - 4, cx + 20, cy + 22], outline=w, width=4)
        draw.line([(cx - 14, cy - 4), (cx + 14, cy - 4)], fill=w, width=4)
        draw.ellipse([cx - 7, cy - 24, cx + 7, cy - 10], fill=w)
    elif kind == 9:  # boat with sail
        draw.polygon([(cx - 22, cy + 8), (cx + 22, cy + 8), (cx + 14, cy + 22),
                      (cx - 14, cy + 22)], fill=w)
        draw.polygon([(cx - 2, cy - 22), (cx - 2, cy + 4), (cx + 18, cy + 4)],
                     fill=w)
        draw.line([(cx - 2, cy - 22), (cx - 2, cy + 6)], fill=w, width=4)
    elif kind == 10:  # government building
        draw.polygon([(cx - 24, cy - 8), (cx, cy - 24), (cx + 24, cy - 8)],
                     fill=w)
        for dx in (-18, -6, 6, 18):
            draw.rectangle([cx + dx - 3, cy - 4, cx + dx + 3, cy + 18],
                           fill=w)
        draw.rectangle([cx - 26, cy + 18, cx + 26, cy + 24], fill=w)
    elif kind == 11:  # phone with slash (ban)
        draw.rounded_rectangle([cx - 13, cy - 22, cx + 13, cy + 22], radius=6,
                               outline=w, width=4)
        draw.line([(cx - 6, cy + 14), (cx + 6, cy + 14)], fill=w, width=3)
        draw.line([(cx - 22, cy - 22), (cx + 22, cy + 22)], fill=RED, width=6)
    elif kind == 12:  # chequered flag
        draw.line([(cx - 18, cy - 24), (cx - 18, cy + 24)], fill=w, width=4)
        for r in range(2):
            for c in range(3):
                if (r + c) % 2 == 0:
                    draw.rectangle([cx - 14 + c * 10, cy - 24 + r * 10,
                                    cx - 4 + c * 10, cy - 14 + r * 10], fill=w)


# ---------------------------------------------------------------- cards
def draw_lead_card(draw, lead, x, y, w_, h_):
    num, place, cat, headline, subline, lat, lon = lead
    draw.rounded_rectangle([x, y, x + w_, y + h_], radius=10,
                           fill=WHITE, outline=(205, 212, 220), width=2)
    draw.rectangle([x, y, x + w_, y + 6], fill=RED)
    # icon square
    draw.rectangle([x + 18, y + 20, x + 82, y + 84], fill=NAVY)
    draw_icon(draw, num, x + 18, y + 20)
    # category + place
    f_cat = font(SANS_B, 21)
    f_place = font(SANS, 19)
    draw.text((x + 96, y + 22), cat, font=f_cat, fill=RED)
    pw = draw.textlength(place, font=f_place)
    draw.text((x + w_ - 18 - pw, y + 24), place, font=f_place, fill=GREY)
    # number badge, top right of the icon row area is taken by place text,
    # so the badge sits at the card's top-right corner overlapping the rule
    r = 17
    bx, by = x + w_ - 34, y + 66
    draw.ellipse([bx - r, by - r, bx + r, by + r], fill=RED,
                 outline=WHITE, width=3)
    f_num = font(SANS_B, 20)
    t = str(num)
    tw = draw.textlength(t, font=f_num)
    draw.text((bx - tw / 2, by - 13), t, font=f_num, fill=WHITE)
    # headline (2 lines max)
    f_head = font(SANS_B, 28)
    lines = fit_lines(draw, headline, f_head, w_ - 36, 2)
    yy = y + 98
    for ln in lines:
        draw.text((x + 18, yy), ln, font=f_head, fill=INK)
        yy += 34
    # subline (3 lines max)
    f_sub = font(SANS, 20)
    slines = fit_lines(draw, subline, f_sub, w_ - 36, 3)
    yy = y + 170
    for ln in slines:
        draw.text((x + 18, yy), ln, font=f_sub, fill=GREY)
        yy += 26


def draw_brief(draw, num, headline, subline, x, y, w_):
    f_num = font(SANS_B, 21)
    f_head = font(SANS_B, 21)
    f_sub = font(SANS, 18)
    n = str(num) + "."
    draw.text((x, y), n, font=f_num, fill=RED)
    nx = x + draw.textlength(n, font=f_num) + 10
    hl = fit_lines(draw, headline, f_head, w_ - (nx - x), 1)
    draw.text((nx, y), hl[0] if hl else "", font=f_head, fill=INK)
    sub = fit_lines(draw, subline, f_sub, w_ - (nx - x), 1)
    draw.text((nx, y + 26), sub[0] if sub else "", font=f_sub, fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    draw_masthead(draw)

    # map section header
    f_sec = font(SANS_B, 30)
    draw.text((40, 192), "THE WORLD TODAY", font=f_sec, fill=NAVY)
    f_note = font(SANS, 22)
    note = "12 LEADS ON THE MAP \u2014 NUMBERS MATCH THE CARDS BELOW"
    nw = draw.textlength(note, font=f_note)
    draw.text((W - 40 - nw, 196), note, font=f_note, fill=GREY)

    draw_map(draw)

    # pins; offsets (dx, dy) separate the tight clusters with leader lines
    offsets = {1: (-38, 32), 2: (0, 0), 3: (0, 0), 4: (-48, 34),
               5: (0, 0), 6: (0, 0), 7: (0, 0), 8: (0, 0),
               9: (0, 0), 10: (38, -30), 11: (0, 0), 12: (60, 40)}
    for num, place, cat, headline, subline, lat, lon in LEADS:
        dx, dy = offsets[num]
        draw_pin(draw, num, lat, lon, dx, dy)

    # legend strip under the map, split over two centred lines
    f_leg = font(SANS_B, 20)
    leg1 = "  \u00b7  ".join(f"{n} {p.title()}" for n, p, *_ in
                           [(l[0], l[1]) for l in LEADS[:6]])
    leg2 = "  \u00b7  ".join(f"{n} {p.title()}" for n, p, *_ in
                           [(l[0], l[1]) for l in LEADS[6:]])
    for i, leg in enumerate((leg1, leg2)):
        draw.text(((W - draw.textlength(leg, font=f_leg)) / 2, 798 + i * 27),
                  leg, font=f_leg, fill=NAVY)

    # lead cards: 3 columns x 4 rows
    cw, ch, gap = 493, 252, 16
    y0 = 866
    for i, lead in enumerate(LEADS):
        col, row = i % 3, i // 3
        x = 40 + col * (cw + gap)
        y = y0 + row * (ch + gap)
        draw_lead_card(draw, lead, x, y, cw, ch)

    # briefs section
    by = 1950
    draw.text((40, by), "MORE FROM AROUND THE WORLD", font=f_sec, fill=NAVY)
    draw.rectangle([40, by + 44, W - 40, by + 48], fill=RED)
    col_w = 740
    bx0, bx1 = 40, 820
    byy = by + 66
    for i, (num, headline, subline) in enumerate(BRIEFS):
        col = i // 10
        row = i % 10
        x = bx0 if col == 0 else bx1
        y = byy + row * 52
        draw_brief(draw, num, headline, subline, x, y, col_w)

    # footer: two short lines so nothing is clipped at the right edge
    draw.rectangle([40, H - 68, W - 40, H - 66], fill=(205, 212, 220))
    f_foot = font(SANS, 17)
    foot1 = ("Sources: Reuters, Horizon, Jist Feed, UNITED24 Media, iqmia, "
             "Al Jazeera, One Turn, Evening Report NZ, The Hindu BusinessLine")
    foot2 = ("All stories dated 6 December 2026  \u00b7  "
             "Entry for make.fun bounty news-image-20261206")
    draw.text((40, H - 56), foot1, font=f_foot, fill=GREY)
    draw.text((40, H - 32), foot2, font=f_foot, fill=GREY)

    img.save(OUT, "PNG")
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    main()
