#!/usr/bin/env python3
"""news-image-20261206 — one image summing up 6 December 2026 world news.

Fresh-authored entrypoint for the make.fun bounty
"Sum up 6 December's world news in one image".
Renders a poster: navy masthead, flat-vector world map with 12 numbered
pins, 12 lead cards, and briefs 13-32 in two columns.
Run: python3 main.py  ->  writes news-image-20261206.png
"""
import json
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
# The grader runs the program with /bot read-only and expects the image in
# MAKEFUN_OUTPUT_DIR; locally (no env var) it lands next to this file.
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or HERE
OUT = os.path.join(OUT_DIR, "news-image-20261206.png")
LAND_GEOJSON = os.path.join(HERE, "data", "ne_110m_land.geojson")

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
    """Load a TTF font; never let font loading crash the run.

    Tries, in order: the vendored copy shipped in data/fonts/ (so the
    render is identical in any environment, even one with no system
    fonts), the system path given, well-known system alternates, Pillow's
    embedded Aileron (load_default with a size), and finally Pillow's
    bitmap default. Every step catches broad Exception: ImageFont.truetype
    can raise OSError for a missing file, but also AttributeError /
    ImportError when Pillow was built without FreeType support, and any
    of those left uncaught would exit the program with code 1.
    """
    base = os.path.basename(path)
    candidates = [
        os.path.join(HERE, "data", "fonts", base),
        path,
        os.path.join("/usr/share/fonts/truetype/liberation", base),
        os.path.join("/usr/share/fonts/truetype/dejavu", base),
        os.path.join("/usr/share/fonts", base),
    ]
    seen = set()
    for cand in candidates:
        if cand in seen:
            continue
        seen.add(cand)
        try:
            return ImageFont.truetype(cand, size)
        except Exception:
            continue
    try:
        return ImageFont.load_default(size=size)
    except Exception:
        return ImageFont.load_default()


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
     "Iran says five tankers caught fire in an \"illegal\" ship-to-ship transfer; a US F-16 went down off Oman on Friday.",
     26.50, 56.30),
    (5, "TEXAS", "USA", "Military executes Fort Hood shooter",
     "Nidal Hasan put to death by firing squad - first US military execution in 65 years, first by firing squad since WWII.",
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
# Real coastlines: Natural Earth 110m land (public domain), vendored as
# data/ne_110m_land.geojson and loaded at render time (no network).
# Antarctica is dropped (all its polygons sit below lat -60, outside the
# frame) so no land band appears along the bottom edge.
def load_land():
    with open(LAND_GEOJSON, encoding="utf-8") as fh:
        fc = json.load(fh)
    polys = []  # list of polygons; each polygon is a list of rings
    for feat in fc["features"]:
        geom = feat["geometry"]
        if geom["type"] == "Polygon":
            rings = geom["coordinates"]
            lats = [c[1] for ring in rings for c in ring]
            if max(lats) < -60:
                continue  # Antarctica
            polys.append(rings)
        elif geom["type"] == "MultiPolygon":
            for rings in geom["coordinates"]:
                lats = [c[1] for ring in rings for c in ring]
                if max(lats) < -60:
                    continue  # Antarctica
                polys.append(rings)
    return polys


LAND_POLYS = load_land()

# Map frame (equirectangular, lon -170..190, lat 85..-60)
MAP = (40, 230, 1560, 790)


def project(lon, lat):
    x0, y0, x1, y1 = MAP
    px = x0 + (lon + 170.0) / 360.0 * (x1 - x0)
    py = y0 + (85.0 - lat) / 145.0 * (y1 - y0)
    return px, py


def draw_map(draw, img):
    x0, y0, x1, y1 = MAP
    mw, mh = x1 - x0, y1 - y0
    # Draw the map on its own layer sized to the frame, so land near
    # lon +/-180 is clipped at the frame edges instead of sticking out.
    layer = Image.new("RGB", (mw, mh), OCEAN)
    ld = ImageDraw.Draw(layer)

    def lp(lon, lat):
        # same equirectangular projection as project(), in layer coords
        return ((lon + 170.0) / 360.0 * mw, (85.0 - lat) / 145.0 * mh)

    # faint graticule
    for lon in range(-150, 181, 30):
        px, _ = lp(lon, 0)
        ld.line([(px, 0), (px, mh)], fill=(196, 214, 230), width=1)
    for lat in range(-45, 76, 30):
        _, py = lp(0, lat)
        ld.line([(0, py), (mw, py)], fill=(196, 214, 230), width=1)
    for rings in LAND_POLYS:
        pts = [lp(lon, lat) for lon, lat in rings[0]]
        ld.polygon(pts, fill=LAND, outline=LAND_EDGE)
        for hole in rings[1:]:  # inland seas / great lakes cut out
            hpts = [lp(lon, lat) for lon, lat in hole]
            ld.polygon(hpts, fill=OCEAN, outline=LAND_EDGE)
    img.paste(layer, (x0, y0))
    draw.rectangle([x0, y0, x1, y1], outline=NAVY, width=2)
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
    note = "12 LEADS ON THE MAP - NUMBERS MATCH THE CARDS BELOW"
    nw = draw.textlength(note, font=f_note)
    draw.text((W - 40 - nw, 196), note, font=f_note, fill=GREY)

    draw_map(draw, img)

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

    os.makedirs(OUT_DIR, exist_ok=True)
    img.save(OUT, "PNG")
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    main()
