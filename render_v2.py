#!/usr/bin/env python3
"""Render the Dec 5 2026 news-image v2 entry: 1024x1024 PNG, PIL only.

"THE WORLD IN ONE DAY — Saturday 5 December 2026": 30 verified stories
across all 6 continents, 13 flat-vector illustrated scenes, a world map
with numbered pins 1-13, a "Saturday in numbers" strip, a date-check strip
that names the near-miss stories we deliberately left out, and a status
legend. All text is drawn by code (PIL) — no image model writes any text.

Deterministic: no randomness, no timestamps, no network. Running twice
produces byte-identical PNGs.

Usage: python3 render_v2.py [output_path]   (default: entry.png next to this file)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
W = H = 1024
MIN_FONT_PX = 9  # smallest type is the 9px status-pill label; body >= 10px

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
CARD = (255, 253, 246)
INK = (26, 26, 46)
NAVY = (20, 38, 75)
NAVY_DK = (13, 27, 56)
RED = (185, 28, 28)
RED_DK = (153, 27, 27)
GOLD = (201, 162, 39)
GREY = (107, 114, 128)
LINE = (216, 210, 196)
GREEN = (30, 122, 52)
ORANGE = (194, 87, 11)
SLATE = (71, 85, 105)
BLUE = (29, 78, 216)
OCEAN = (215, 230, 242)
LAND = (227, 217, 194)
LAND_EDGE = (190, 176, 150)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B = font("DejaVuSerif-Bold.ttf", 50)   # masthead (may shrink to fit)
F_SERIF_H = font("DejaVuSerif-Bold.ttf", 18)   # hero headline
F_SERIF_S = font("DejaVuSerif-Bold.ttf", 13)   # small headline
F_KICK = font("DejaVuSans-Bold.ttf", 15)       # THE WORLD IN ONE DAY
F_TOPR = font("DejaVuSans-Bold.ttf", 12)       # top-right kicker
F_SUB = font("DejaVuSans.ttf", 14)             # masthead sub-line
F_REDBOX = font("DejaVuSans-Bold.ttf", 12)
F_NUML = font("DejaVuSans-Bold.ttf", 12)       # SATURDAY IN NUMBERS
F_NUM = font("DejaVuSans-Bold.ttf", 22)
F_NUMC = font("DejaVuSans.ttf", 10)
F_CATH = font("DejaVuSans-Bold.ttf", 11)
F_BODYH = font("DejaVuSans.ttf", 12)
F_WHY = font("DejaVuSans-Bold.ttf", 11)
F_SRCH = font("DejaVuSans.ttf", 10)
F_CATS = font("DejaVuSans-Bold.ttf", 10)
F_BODYS = font("DejaVuSans.ttf", 10)
F_SRCS = font("DejaVuSans.ttf", 10)
F_PILL = font("DejaVuSans-Bold.ttf", 9)
F_BADGE = font("DejaVuSans-Bold.ttf", 14)
F_BADGE_S = font("DejaVuSans-Bold.ttf", 11)
F_TAG = font("DejaVuSans-Bold.ttf", 11)
F_TAG_S = font("DejaVuSans-Bold.ttf", 9)
F_MAPT = font("DejaVuSans-Bold.ttf", 11)
F_ALSOT = font("DejaVuSans-Bold.ttf", 12)
F_ALSO = font("DejaVuSans.ttf", 10)
F_ALSOB = font("DejaVuSans-Bold.ttf", 10)
F_ALSOS = font("DejaVuSans.ttf", 9)
F_DATE = font("DejaVuSans-Bold.ttf", 10)
F_FOOT = font("DejaVuSans.ttf", 10)
F_PIN = font("DejaVuSans-Bold.ttf", 9)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, fnt, fill, lh):
    for i, line in enumerate(lines):
        d.text((x, y + i * lh), line, font=fnt, fill=fill)
    return y + len(lines) * lh


# ------------------------------------------------------------------- data
NUMBERS = [
    ("12", "killed in Russian attacks on Ukraine"),
    ("8", "hostages killed at Pakistani mine"),
    ("1961", "last US military execution before Hasan"),
    ("1.14M", "Gambians registered to vote"),
    ("5", "tankers Iran says exploded"),
    ("3–0", "Chelsea over 10-man Liverpool"),
]

# n, tag, category, headline, body, why (heroes only), source, status
HEROES = [
    (1, "12 KILLED", "UKRAINE · WAR",
     "Russian attacks kill at least 12 across Ukraine",
     "123 drones and 25 cruise missiles overnight; ballistic missiles "
     "killed 4 in Kyiv and Kaniv. Deaths also in Zaporizhzhia, Rivne and Izium.",
     "WHY IT MATTERS: Zelenskyy says Ukraine needs Patriot missiles.",
     "5 Dec · Al Jazeera · Reuters", "CONFIRMED"),
    (2, "8 KILLED", "PAKISTAN · ATTACK",
     "Mine siege ends: 8 hostages and 7 gunmen dead",
     "Troops ended the raid on the Reko Diq camp in Chagai. An Australian "
     "and two South Africans are among the dead; one soldier was killed.",
     "WHY IT MATTERS: Officials say such raids aim to deter investment.",
     "5 Dec · AP · BBC", "CONFIRMED"),
    (3, "12 CAMPS", "GAZA · HUMANITARIAN",
     "Storms flood 12 Gaza camps; WHO warns of meningitis",
     "Overnight rain swamped 12 displacement camps, hitting 4,000+ people; "
     "1.4 million Gazans still live in tents.",
     "WHY IT MATTERS: Floods drive a meningitis outbreak, WHO warns.",
     "5 Dec · Gaza Media Office · WHO", "REPORTED"),
]

SMALL = [
    (4, "1ST SINCE 1961", "US · JUSTICE",
     "Fort Hood gunman executed by firing squad",
     "Hasan, who killed 13 in 2009, was put to death there — the first US "
     "military execution since 1961.",
     "AP · BBC", "CONFIRMED"),
    (5, "COUNTING", "GAMBIA · ELECTION",
     "Polls close; Gambia counts marble votes",
     "Barrow seeks a third term against six challengers; Isatou Touray is "
     "the first woman to run.",
     "IEC · Al Jazeera", "OFFICIAL"),
    (6, "DELHI DEALS", "INDIA · DIPLOMACY",
     "Putin and Modi sign deals in Delhi",
     "On day two in Delhi, Putin signs a string of deals and pledges steady "
     "Russian fuel.",
     "Reuters · NV · Mehr", "CONFIRMED"),
    (7, "<$50K", "MARKETS · CRYPTO",
     "Bitcoin slides below $50,000",
     "The coin fell under $50,000, its lowest in two years, as "
     "quantum-security fears spread.",
     "WSJ · TradingView", "FRI CLOSE"),
    (8, "NO INJURIES", "SAUDI · YEMEN · GULF WAR",
     "Houthi missile hits Saudi port pier",
     "Strike on Farasan port caused limited damage and no injuries; strikes "
     "in Yemen killed 2.",
     "AP", "REPORTED"),
    (9, "5 TANKERS", "IRAN · GULF WAR",
     "Iran says 5 tankers exploded at sea",
     "IRGC Navy says the ships caught fire in ship-to-ship transfers on "
     "'unauthorised routes'.",
     "IRGC Navy · AP", "CLAIM"),
    (10, "CONVOY HIT", "VENEZUELA · POLITICS",
     "Stones and bottles hit Machado convoy",
     "Opposition leader was heading to the Coromoto shrine in Portuguesa; "
     "no injuries.",
     "Reuters · AFP", "CONFIRMED"),
    (11, "3-0", "ENGLAND · SPORT",
     "Chelsea beat 10-man Liverpool 3-0",
     "Caicedo headed in, then subs Emeqha and Estevao scored; Barcola was "
     "sent off on the hour.",
     "Sky Sports · Guardian", "CONFIRMED"),
    (12, "POLE", "UAE · F1",
     "Hadjar takes maiden F1 pole in Abu Dhabi",
     "Red Bull's Isack Hadjar qualified ahead of Antonelli and Russell for "
     "the season's last race.",
     "F1 · Reuters", "CONFIRMED"),
    (13, "HIV TEST", "NAURU · HEALTH",
     "Nauru orders HIV tests for travellers via Fiji",
     "People entering the Pacific island via Fiji now need an official "
     "HIV test.",
     "ABC · AFP", "CONFIRMED"),
]

ALSO = [
    (14, "UKRAINE", "Kaniv dam damaged; traffic suspended", "GOVERNOR"),
    (15, "UKRAINE", "Zaporizhzhia city: 4 killed in strikes", "GOVERNOR"),
    (16, "UKRAINE", "Power cuts all day; 40,500 without heat", "UKRENERGO"),
    (17, "RUSSIA", "Kyiv hits chemical plant in Stavropol", "UKR GEN. STAFF"),
    (18, "WORLD", "Seven Ukrainian children return home", "WHITE HOUSE"),
    (19, "PAKISTAN", "BLF separatists claim Reko Diq raid", "AP"),
    (20, "PAKISTAN", "1,000+ mine staff evacuated after siege", "AP"),
    (21, "YEMEN", "Houthis target Riyadh a third night", "AL JAZEERA"),
    (22, "QATAR", "Doha Forum urges dialogue to save lives", "DOHA FORUM"),
    (23, "LEBANON", "Qassem launches 'indefinite' campaign", "BBC"),
    (24, "ISRAEL", "Eisenkot faces deadline to form gov't", "AL JAZEERA"),
    (25, "US", "Jobs shrink: November payrolls fell 6,000", "BLS"),
    (26, "GREECE", "Tax portal offline for 3 hours after attack", "BBC"),
    (27, "SWITZERLAND", "Chess rests; Sindarov leads 5½–3½", "FIDE"),
    (28, "INDIA", "SpiceJet grounds flights for six days", "INDIAN EXPRESS"),
    (29, "US", "Mangione asks for 25-year maximum sentence", "BBC"),
    (30, "US", "Chicago Med actress Marilyne Barrett dies at 48", "LA TIMES"),
]

PILL_FILL = {
    "CONFIRMED": GREEN,
    "OFFICIAL": BLUE,
    "REPORTED": ORANGE,
    "CLAIM": SLATE,
    "FRI CLOSE": SLATE,
}

# (lon, lat, dx, dy) — dx/dy nudge the drawn pin away from its true spot
# so the Gulf cluster does not overlap; a thin leader line joins them.
PINS = [
    (30.5, 50.4, 0, -10),    # 1 Kyiv
    (62.0, 29.0, 16, -14),   # 2 Reko Diq
    (34.5, 31.5, -10, -8),   # 3 Gaza
    (-97.7, 31.1, 0, 0),     # 4 Fort Hood
    (-16.6, 13.4, 0, 0),     # 5 Banjul
    (77.2, 28.6, 0, 0),      # 6 Delhi
    (-74.0, 40.7, 0, 0),     # 7 New York (markets)
    (42.0, 16.7, -12, 8),    # 8 Farasan
    (51.5, 26.0, -6, 12),    # 9 Persian Gulf
    (-69.2, 9.1, 0, 0),      # 10 Portuguesa
    (-0.1, 51.5, 0, 0),      # 11 London
    (54.4, 24.5, 16, 10),    # 12 Abu Dhabi
    (166.9, -0.5, 0, 0),     # 13 Nauru
]

# Simplified continent outlines (lon, lat), equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60), (-135, 58),
     (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
     (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9),
     (-79, 9), (-81, 13), (-84, 16), (-87, 21), (-90, 21), (-91, 19),
     (-96, 19), (-97, 26), (-93, 30), (-89, 30), (-84, 30), (-81, 25),
     (-80, 32), (-76, 35), (-75, 39), (-70, 42), (-68, 45), (-65, 44),
     (-60, 47), (-55, 52), (-60, 55), (-65, 58), (-68, 58), (-75, 62),
     (-78, 62), (-85, 66), (-92, 66), (-95, 69), (-110, 68), (-125, 70),
     (-140, 70), (-155, 71), (-165, 68)],
    # Greenland
    [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-25, 70),
     (-20, 74), (-25, 76), (-35, 77), (-50, 76), (-58, 74), (-60, 70)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
     (-66, -55), (-68, -50), (-65, -45), (-62, -40), (-58, -34), (-52, -32),
     (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3),
     (-44, -2), (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11),
     (-72, 12), (-76, 10)],
    # Africa
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
     (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (9, -1), (12, -5),
     (13, -10), (12, -17), (14, -22), (16, -28), (19, -34), (26, -34),
     (32, -28), (35, -24), (40, -18), (40, -12), (42, -5), (46, -2),
     (51, 2), (51, 11), (48, 11), (44, 11), (40, 15), (38, 18), (37, 22),
     (35, 28), (32, 31), (25, 32), (19, 33), (11, 34), (10, 37), (5, 37)],
    # Europe
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-1, 50),
     (2, 51), (5, 53), (8, 55), (8, 57), (10, 59), (5, 60), (5, 62),
     (10, 64), (13, 66), (18, 69), (25, 71), (30, 70), (35, 68), (40, 68),
     (45, 68), (50, 69), (55, 68), (60, 69), (68, 69), (60, 66), (55, 62),
     (50, 58), (45, 55), (40, 52), (35, 50), (30, 48), (28, 45), (25, 43),
     (23, 40), (20, 40), (18, 42), (15, 44), (12, 44), (8, 44), (3, 42),
     (0, 39), (-2, 37), (-6, 36)],
    # Asia
    [(30, 36), (35, 36), (36, 33), (35, 31), (39, 31), (43, 29), (48, 30),
     (50, 29), (54, 27), (57, 26), (60, 25), (62, 25), (66, 25), (70, 23),
     (72, 20), (75, 15), (77, 8), (80, 7), (80, 10), (85, 15), (88, 22),
     (91, 22), (93, 18), (95, 16), (98, 10), (100, 8), (103, 7), (104, 2),
     (103, 1), (100, 3), (104, 8), (106, 10), (109, 13), (106, 20),
     (108, 21), (110, 20), (114, 22), (118, 25), (120, 28), (122, 31),
     (120, 35), (122, 38), (124, 40), (127, 40), (130, 42), (132, 43),
     (135, 44), (138, 46), (141, 50), (142, 53), (140, 56), (137, 55),
     (135, 60), (140, 62), (145, 65), (150, 70), (155, 70), (160, 69),
     (170, 67), (178, 65), (178, 62), (170, 60), (162, 60), (158, 56),
     (156, 52), (150, 59), (142, 59), (140, 55), (135, 50), (130, 48),
     (128, 45), (125, 43), (120, 40), (115, 38), (110, 38), (105, 40),
     (100, 42), (95, 44), (90, 46), (85, 48), (80, 50), (75, 52), (70, 54),
     (65, 55), (60, 56), (55, 55), (50, 54), (45, 52), (40, 50), (35, 48),
     (32, 46), (30, 44), (28, 42), (27, 40), (26, 38), (28, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -12), (132, -11), (130, -13), (126, -14), (122, -17),
     (118, -20)],
]


# ------------------------------------------------------------------ scenes
def scene_base(w, h, sky, ground=None, ground_y=None):
    img = Image.new("RGB", (w * 2, h * 2), sky)
    d = ImageDraw.Draw(img)
    if ground is not None:
        d.rectangle([0, ground_y * 2, w * 2, h * 2], fill=ground)
    return img, d


def finish(img, w, h):
    return img.resize((w, h), Image.LANCZOS)


def s_ukraine(tw, th):
    w, h = 200, 80  # canonical scene space
    img, d = scene_base(w, h, (38, 44, 68), (24, 28, 44), int(h * 0.78))
    s = 2
    # building silhouettes with lit windows
    for bx, bw, bh in [(4, 34, 62), (42, 26, 78), (72, 30, 55), (106, 28, 84),
                       (138, 30, 66), (172, 26, 74)]:
        d.rectangle([bx * s, (h - bh) * s, (bx + bw) * s, h * s], fill=(18, 20, 34))
        for wy in range(h - bh + 8, h - 6, 12):
            for wx in range(bx + 5, bx + bw - 5, 10):
                if (wx + wy) % 3 == 0:
                    d.rectangle([wx * s, wy * s, (wx + 4) * s, (wy + 5) * s],
                                fill=(232, 190, 90))
    # burning building (centre-left) with flames + smoke
    d.polygon([(96 * s, 78 * s), (112 * s, 52 * s), (128 * s, 78 * s)],
              fill=(237, 120, 30))
    d.polygon([(104 * s, 78 * s), (112 * s, 60 * s), (120 * s, 78 * s)],
              fill=(245, 180, 40))
    for cx, cy, r in [(100, 44, 9), (112, 34, 11), (124, 44, 8)]:
        d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s],
                  fill=(90, 92, 110))
    # drones as small lit dots
    for dx, dy in [(150, 18), (164, 26), (176, 14)]:
        d.ellipse([(dx - 2) * s, (dy - 2) * s, (dx + 2) * s, (dy + 2) * s],
                  fill=(255, 220, 120))
    return finish(img, tw, th)


def s_pakistan(tw, th):
    w, h = 200, 80  # canonical scene space
    img, d = scene_base(w, h, (232, 196, 138), (205, 164, 105), int(h * 0.62))
    s = 2
    d.polygon([(0, 62 * s), (40 * s, 30 * s), (80 * s, 62 * s)], fill=(188, 150, 96))
    d.polygon([(60 * s, 62 * s), (110 * s, 26 * s), (160 * s, 62 * s)],
              fill=(176, 138, 88))
    # mine headframe (A-frame) + tents
    d.line([(120 * s, 62 * s), (138 * s, 22 * s)], fill=(60, 44, 30), width=3 * s)
    d.line([(156 * s, 62 * s), (138 * s, 22 * s)], fill=(60, 44, 30), width=3 * s)
    d.line([(128 * s, 44 * s), (148 * s, 44 * s)], fill=(60, 44, 30), width=2 * s)
    d.rectangle([130 * s, 44 * s, 146 * s, 62 * s], fill=(90, 70, 48))
    for tx in (20, 52):
        d.polygon([(tx * s, 62 * s), ((tx + 12) * s, 44 * s),
                   ((tx + 24) * s, 62 * s)], fill=(240, 232, 210))
    for cx, cy, r in [(168, 20, 7), (178, 14, 9)]:
        d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s],
                  fill=(120, 118, 110))
    return finish(img, tw, th)


def s_gaza(tw, th):
    w, h = 200, 80  # canonical scene space
    img, d = scene_base(w, h, (120, 132, 150), (96, 110, 128), int(h * 0.66))
    s = 2
    # rain
    for rx in range(6, w, 14):
        d.line([(rx * s, 4 * s), ((rx - 5) * s, 22 * s)], fill=(210, 222, 235),
               width=1 * s)
    # row of tents
    for tx in range(8, w - 20, 30):
        d.polygon([(tx * s, 66 * s), ((tx + 13) * s, 46 * s),
                   ((tx + 26) * s, 66 * s)], fill=(238, 232, 214))
        d.line([(tx * s, 66 * s), ((tx + 13) * s, 46 * s)], fill=(180, 170, 150),
               width=1 * s)
    # puddles
    for px, pw in [(20, 34), (90, 44), (160, 30)]:
        d.ellipse([px * s, 70 * s, (px + pw) * s, 76 * s], fill=(150, 175, 200))
    return finish(img, tw, th)


def s_forthood(tw, th):
    w, h = 200, 80  # canonical scene space
    img, d = scene_base(w, h, (205, 220, 235), (178, 164, 128), int(h * 0.72))
    s = 2
    # fort building
    d.rectangle([52 * s, 30 * s, 148 * s, 72 * s], fill=(196, 182, 150))
    d.polygon([(46 * s, 30 * s), (100 * s, 16 * s), (154 * s, 30 * s)],
              fill=(150, 132, 100))
    for wx in range(62, 142, 18):
        d.rectangle([wx * s, 42 * s, (wx + 9) * s, 56 * s], fill=(70, 78, 92))
    # flag pole + US flag
    d.line([(160 * s, 72 * s), (160 * s, 12 * s)], fill=(90, 90, 90), width=2 * s)
    d.rectangle([160 * s, 12 * s, 184 * s, 26 * s], fill=(185, 28, 28))
    for fy in range(14, 26, 4):
        d.rectangle([160 * s, fy * s, 184 * s, (fy + 2) * s], fill=(255, 255, 255))
    d.rectangle([160 * s, 12 * s, 170 * s, 26 * s], fill=(20, 38, 75))
    # fence + floodlight
    for fx in range(8, w, 16):
        d.line([(fx * s, 72 * s), (fx * s, 62 * s)], fill=(110, 110, 110),
               width=1 * s)
    d.line([(8 * s, 64 * s), ((w - 8) * s, 64 * s)], fill=(110, 110, 110),
           width=1 * s)
    d.line([(24 * s, 72 * s), (24 * s, 26 * s)], fill=(80, 80, 80), width=2 * s)
    d.ellipse([(18 * s, 20 * s), (30 * s, 28 * s)], fill=(255, 230, 130))
    return finish(img, tw, th)


def s_gambia(tw, th):
    w, h = 200, 80  # canonical scene space
    img, d = scene_base(w, h, (140, 190, 235), (96, 168, 92), int(h * 0.60))
    s = 2
    # sun + clouds
    d.ellipse([(160 * s, 8 * s), (182 * s, 30 * s)], fill=(255, 214, 90))
    for cx, cy in [(30, 16), (90, 10)]:
        d.ellipse([(cx * s, cy * s), ((cx + 26) * s, (cy + 10) * s)],
                  fill=(255, 255, 255))
    # ballot box (blue) with slot + marbles
    d.rectangle([78 * s, 38 * s, 122 * s, 66 * s], fill=(28, 80, 160))
    d.rectangle([88 * s, 44 * s, 112 * s, 48 * s], fill=(10, 30, 70))
    d.text((86 * s, 52 * s), "VOTE", font=font("DejaVuSans-Bold.ttf", 9 * s),
           fill=(255, 255, 255))
    for mx, my, col in [(52, 58, (185, 28, 28)), (66, 64, (28, 80, 160)),
                        (136, 58, (30, 140, 70)), (150, 64, (230, 180, 30)),
                        (58, 70, (230, 180, 30)), (144, 70, (185, 28, 28))]:
        d.ellipse([(mx - 5) * s, (my - 5) * s, (mx + 5) * s, (my + 5) * s],
                  fill=col, outline=(255, 255, 255), width=1 * s)
    # Gambia flag stripes on a pole
    d.line([(24 * s, 66 * s), (24 * s, 30 * s)], fill=(90, 90, 90), width=2 * s)
    d.rectangle([24 * s, 30 * s, 48 * s, 36 * s], fill=(185, 28, 28))
    d.rectangle([24 * s, 36 * s, 48 * s, 40 * s], fill=(255, 255, 255))
    d.rectangle([24 * s, 40 * s, 48 * s, 46 * s], fill=(28, 80, 160))
    return finish(img, tw, th)


def s_delhi(tw, th):
    w, h = 200, 80  # canonical scene space
    img, d = scene_base(w, h, (240, 180, 110), (196, 150, 90), int(h * 0.70))
    s = 2
    # domed building
    d.rectangle([30 * s, 44 * s, 170 * s, 70 * s], fill=(216, 178, 120))
    d.rectangle([86 * s, 26 * s, 114 * s, 44 * s], fill=(216, 178, 120))
    d.pieslice([(84 * s, 8 * s), (116 * s, 34 * s)], 180, 360, fill=(196, 150, 90))
    for wx in range(40, 164, 16):
        d.rectangle([wx * s, 50 * s, (wx + 7) * s, 62 * s], fill=(120, 90, 55))
    # two flags: India (left) and Russia (right)
    d.line([(20 * s, 70 * s), (20 * s, 26 * s)], fill=(90, 90, 90), width=2 * s)
    d.rectangle([20 * s, 26 * s, 44 * s, 31 * s], fill=(255, 153, 51))
    d.rectangle([20 * s, 31 * s, 44 * s, 36 * s], fill=(255, 255, 255))
    d.rectangle([20 * s, 36 * s, 44 * s, 41 * s], fill=(19, 136, 8))
    d.line([(180 * s, 70 * s), (180 * s, 26 * s)], fill=(90, 90, 90), width=2 * s)
    d.rectangle([156 * s, 26 * s, 180 * s, 31 * s], fill=(255, 255, 255))
    d.rectangle([156 * s, 31 * s, 180 * s, 36 * s], fill=(0, 57, 166))
    d.rectangle([156 * s, 36 * s, 180 * s, 41 * s], fill=(213, 0, 50))
    return finish(img, tw, th)


def s_bitcoin(tw, th):
    w, h = 200, 80  # canonical scene space
    img, d = scene_base(w, h, (16, 24, 52), (12, 18, 40), int(h * 0.80))
    s = 2
    # falling chart line
    pts = [(8, 18), (40, 24), (70, 20), (100, 34), (130, 30), (160, 52),
           (185, 66)]
    d.line([(x * s, y * s) for x, y in pts], fill=(220, 60, 60), width=3 * s)
    # big gold coin with B
    d.ellipse([(96 * s, 22 * s), (156 * s, 82 * s)], fill=(247, 147, 26),
              outline=(200, 110, 10), width=2 * s)
    d.text((118 * s, 34 * s), "B", font=font("DejaVuSans-Bold.ttf", 34 * s),
           fill=(255, 255, 255))
    # red down arrow
    d.polygon([(24 * s, 44 * s), (40 * s, 44 * s), (40 * s, 58 * s),
               (52 * s, 58 * s), (32 * s, 76 * s), (12 * s, 58 * s),
               (24 * s, 58 * s)], fill=(220, 60, 60))
    return finish(img, tw, th)


def s_saudi(tw, th):
    w, h = 200, 80  # canonical scene space
    img, d = scene_base(w, h, (150, 190, 220), (40, 110, 170), int(h * 0.55))
    s = 2
    # pier + ship
    d.rectangle([10 * s, 52 * s, 120 * s, 60 * s], fill=(150, 120, 80))
    for px in range(16, 116, 14):
        d.line([(px * s, 60 * s), (px * s, 70 * s)], fill=(120, 95, 60),
               width=2 * s)
    d.rectangle([128 * s, 40 * s, 188 * s, 58 * s], fill=(60, 70, 86))
    d.rectangle([140 * s, 28 * s, 168 * s, 40 * s], fill=(90, 100, 118))
    # explosion burst on the ship + smoke
    for ang in range(0, 360, 30):
        import math
        r1, r2 = 6, 14
        x1 = 158 + r1 * math.cos(math.radians(ang))
        y1 = 30 + r1 * math.sin(math.radians(ang))
        x2 = 158 + r2 * math.cos(math.radians(ang))
        y2 = 30 + r2 * math.sin(math.radians(ang))
        d.line([(x1 * s, y1 * s), (x2 * s, y2 * s)], fill=(245, 150, 30),
               width=3 * s)
    d.ellipse([(150 * s, 22 * s), (166 * s, 38 * s)], fill=(250, 200, 60))
    for cx, cy, r in [(150, 16, 6), (162, 10, 8)]:
        d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s],
                  fill=(120, 118, 112))
    # waves
    for wx in range(8, w, 24):
        d.arc([(wx * s, 66 * s), ((wx + 16) * s, 74 * s)], 180, 360,
              fill=(220, 235, 245), width=2 * s)
    return finish(img, tw, th)


def s_tankers(tw, th):
    w, h = 200, 80  # canonical scene space
    img, d = scene_base(w, h, (170, 200, 225), (36, 100, 160), int(h * 0.50))
    s = 2
    # two tankers
    d.rectangle([14 * s, 44 * s, 84 * s, 60 * s], fill=(52, 58, 70))
    d.rectangle([22 * s, 34 * s, 40 * s, 44 * s], fill=(70, 78, 92))
    d.rectangle([112 * s, 46 * s, 182 * s, 62 * s], fill=(70, 62, 54))
    d.rectangle([150 * s, 36 * s, 168 * s, 46 * s], fill=(90, 82, 72))
    # fire on the second tanker + smoke
    d.polygon([(138 * s, 46 * s), (150 * s, 24 * s), (162 * s, 46 * s)],
              fill=(237, 120, 30))
    d.polygon([(144 * s, 46 * s), (150 * s, 32 * s), (156 * s, 46 * s)],
              fill=(245, 180, 40))
    for cx, cy, r in [(142, 18, 7), (154, 12, 9)]:
        d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s],
                  fill=(110, 108, 104))
    # waves
    for wx in range(6, w, 22):
        d.arc([(wx * s, 66 * s), ((wx + 14) * s, 73 * s)], 180, 360,
              fill=(215, 232, 244), width=2 * s)
    return finish(img, tw, th)


def s_venezuela(tw, th):
    w, h = 200, 80  # canonical scene space
    img, d = scene_base(w, h, (190, 215, 235), (120, 120, 118), int(h * 0.62))
    s = 2
    d.polygon([(0, 62 * s), (50 * s, 34 * s), (100 * s, 62 * s)], fill=(150, 165, 150))
    d.polygon([(90 * s, 62 * s), (150 * s, 30 * s), (200 * s, 62 * s)],
              fill=(140, 155, 140))
    # road + two cars
    d.rectangle([0, 62 * s, w * 2, h * 2], fill=(90, 90, 92))
    d.line([(0, 71 * s), (w * 2, 71 * s)], fill=(240, 220, 90), width=2 * s)
    for cx, col in [(46, (185, 28, 28)), (128, (30, 90, 160))]:
        d.rectangle([(cx - 20) * s, 58 * s, (cx + 20) * s, 68 * s], fill=col)
        d.rectangle([(cx - 12) * s, 50 * s, (cx + 12) * s, 58 * s], fill=col)
        d.ellipse([(cx - 14) * s, 66 * s, (cx - 6) * s, 74 * s], fill=(20, 20, 20))
        d.ellipse([(cx + 6) * s, 66 * s, (cx + 14) * s, 74 * s], fill=(20, 20, 20))
    # crowd dots + thrown stones
    for px, py in [(18, 46), (30, 42), (168, 44), (180, 48), (188, 42)]:
        d.ellipse([(px - 3) * s, (py - 3) * s, (px + 3) * s, (py + 3) * s],
                  fill=(40, 40, 60))
    for sx, sy in [(88, 34), (104, 28), (96, 40)]:
        d.ellipse([(sx - 2) * s, (sy - 2) * s, (sx + 2) * s, (sy + 2) * s],
                  fill=(60, 60, 60))
    return finish(img, tw, th)


def s_chelsea(tw, th):
    w, h = 200, 80  # canonical scene space
    img, d = scene_base(w, h, (30, 110, 60), (34, 130, 66), int(h * 0.30))
    s = 2
    # pitch lines
    d.line([(0, 30 * s), (w * 2, 30 * s)], fill=(255, 255, 255), width=2 * s)
    d.ellipse([(80 * s, 40 * s), (120 * s, 72 * s)], outline=(255, 255, 255),
              width=2 * s)
    # goal
    d.rectangle([140 * s, 34 * s, 188 * s, 58 * s], outline=(255, 255, 255),
                width=2 * s)
    for gx in range(140, 188, 8):
        d.line([(gx * s, 34 * s), (gx * s, 58 * s)], fill=(255, 255, 255),
               width=1 * s)
    # players + ball
    for px, py, col in [(40, 52, (20, 60, 200)), (66, 60, (200, 30, 30)),
                        (110, 56, (20, 60, 200))]:
        d.ellipse([(px - 4) * s, (py - 4) * s, (px + 4) * s, (py + 4) * s],
                  fill=col, outline=(255, 255, 255), width=1 * s)
    d.ellipse([(96 * s, 62 * s), (104 * s, 70 * s)], fill=(255, 255, 255),
              outline=(30, 30, 30), width=1 * s)
    # scoreboard
    d.rectangle([8 * s, 6 * s, 62 * s, 22 * s], fill=(10, 20, 40))
    d.text((13 * s, 9 * s), "CHE 3-0 LIV",
           font=font("DejaVuSans-Bold.ttf", 9 * s), fill=(255, 220, 90))
    return finish(img, tw, th)


def s_f1(tw, th):
    w, h = 200, 80  # canonical scene space
    img, d = scene_base(w, h, (24, 28, 48), (40, 42, 52), int(h * 0.55))
    s = 2
    # track curve
    d.line([(0, 62 * s), (70 * s, 58 * s), (140 * s, 66 * s), (w * 2, 56 * s)],
           fill=(120, 122, 128), width=10 * s)
    d.line([(0, 62 * s), (70 * s, 58 * s), (140 * s, 66 * s), (w * 2, 56 * s)],
           fill=(240, 220, 90), width=1 * s)
    # F1 car (low wedge + wheels + wing)
    d.polygon([(52 * s, 56 * s), (120 * s, 50 * s), (138 * s, 56 * s),
               (120 * s, 60 * s), (52 * s, 60 * s)], fill=(200, 30, 30))
    d.polygon([(52 * s, 56 * s), (44 * s, 48 * s), (52 * s, 50 * s)],
              fill=(160, 20, 20))
    for wx in (66, 118):
        d.ellipse([(wx - 6) * s, 56 * s, (wx + 6) * s, 68 * s], fill=(15, 15, 15))
    # checkered flag
    d.line([(168 * s, 58 * s), (168 * s, 20 * s)], fill=(220, 220, 220),
           width=2 * s)
    for fy in range(20, 34, 7):
        for fx in range(168, 190, 7):
            col = (20, 20, 20) if ((fx + fy) // 7) % 2 == 0 else (255, 255, 255)
            d.rectangle([fx * s, fy * s, (fx + 7) * s, (fy + 7) * s], fill=col)
    return finish(img, tw, th)


def s_nauru(tw, th):
    w, h = 200, 80  # canonical scene space
    img, d = scene_base(w, h, (150, 205, 235), (36, 130, 190), int(h * 0.58))
    s = 2
    # island + palm
    d.ellipse([(52 * s, 52 * s), (148 * s, 72 * s)], fill=(120, 180, 100))
    d.line([(100 * s, 56 * s), (100 * s, 30 * s)], fill=(120, 85, 50), width=3 * s)
    for ang, ln in [(-50, 20), (-20, 24), (10, 24), (40, 20)]:
        import math
        ex = 100 + ln * math.sin(math.radians(ang))
        ey = 30 - ln * math.cos(math.radians(ang)) * 0.6
        d.line([(100 * s, 30 * s), (ex * s, ey * s)], fill=(40, 140, 70),
               width=3 * s)
    # plane in the sky
    d.polygon([(20 * s, 16 * s), (48 * s, 16 * s), (52 * s, 19 * s),
               (24 * s, 19 * s)], fill=(255, 255, 255))
    d.polygon([(30 * s, 19 * s), (40 * s, 19 * s), (36 * s, 24 * s)],
              fill=(220, 220, 220))
    # test tube (HIV test) bottom-right
    d.rectangle([168 * s, 44 * s, 180 * s, 68 * s], fill=(240, 245, 250),
                outline=(90, 110, 130), width=2 * s)
    d.rectangle([170 * s, 56 * s, 178 * s, 66 * s], fill=(220, 60, 70))
    d.rectangle([166 * s, 40 * s, 182 * s, 45 * s], fill=(90, 110, 130))
    # waves
    for wx in range(6, w, 24):
        d.arc([(wx * s, 70 * s), ((wx + 16) * s, 77 * s)], 180, 360,
              fill=(225, 238, 248), width=2 * s)
    return finish(img, tw, th)


SCENES = {
    1: s_ukraine, 2: s_pakistan, 3: s_gaza, 4: s_forthood, 5: s_gambia,
    6: s_delhi, 7: s_bitcoin, 8: s_saudi, 9: s_tankers, 10: s_venezuela,
    11: s_chelsea, 12: s_f1, 13: s_nauru,
}


# ------------------------------------------------------------------- page
def pill(d, x_right, y, status):
    """Status pill, right-aligned at x_right; returns its left edge."""
    label = status
    tw = d.textlength(label, font=F_PILL)
    pw, ph = int(tw) + 12, 14
    x0 = x_right - pw
    d.rounded_rectangle([x0, y, x_right, y + ph], radius=7,
                        fill=PILL_FILL[status])
    d.text((x0 + 6, y + 2), label, font=F_PILL, fill=(255, 255, 255))
    return x0


def tag_box(d, x_right, y, text, fnt):
    tw = d.textlength(text, font=fnt)
    pw, ph = int(tw) + 12, 18 if fnt is F_TAG else 15
    x0 = x_right - pw
    d.rectangle([x0, y, x_right, y + ph], fill=RED)
    d.text((x0 + 6, y + 2), text, font=fnt, fill=(255, 255, 255))
    return x0


def badge(d, cx, cy, n, big=True):
    r = 13 if big else 10
    fnt = F_BADGE if big else F_BADGE_S
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255), width=2)
    t = str(n)
    tw = d.textlength(t, font=fnt)
    d.text((cx - tw / 2, cy - (9 if big else 7)), t, font=fnt,
           fill=(255, 255, 255))


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---------------------------------------------------------- masthead
    d.rectangle([0, 0, W, 112], fill=NAVY)
    d.text((10, 8), "THE WORLD IN ONE DAY", font=F_KICK, fill=GOLD)
    rt = "30 DATED STORIES · 6 CONTINENTS · 13 DRAWN SCENES · EVERY ITEM SOURCED"
    d.text((W - 10 - d.textlength(rt, font=F_TOPR), 10), rt, font=F_TOPR,
           fill=GOLD)
    # masthead, shrink until it fits left of the red box
    size = 50
    f_mast = font("DejaVuSerif-Bold.ttf", size)
    while d.textlength("Saturday 5 December 2026", font=f_mast) > 820 and size > 30:
        size -= 1
        f_mast = font("DejaVuSerif-Bold.ttf", size)
    d.text((10, 30), "Saturday 5 December 2026", font=f_mast,
           fill=(255, 255, 255))
    # red date box (3 lines at 12px inside a 214px-wide box)
    d.rectangle([800, 30, 1014, 86], outline=RED, width=2)
    d.rectangle([802, 32, 1012, 84], fill=(255, 255, 255))
    rb_lines = wrap(d, "Every story on this page happened or was first "
                    "reported on Sat 5 Dec 2026", F_REDBOX, 202)
    draw_lines(d, rb_lines, 808, 34, F_REDBOX, RED_DK, 15)
    # sub-line
    sub = ("Russian attacks kill 12 in Ukraine · Pakistan mine siege ends · "
           "Fort Hood gunman executed · The Gambia counts · Chelsea 3-0 Liverpool")
    d.text((10, 92), sub, font=F_SUB, fill=(220, 226, 240))

    # --------------------------------------------------- numbers strip
    y0 = 118
    d.text((10, y0), "SATURDAY", font=F_NUML, fill=RED)
    d.text((10, y0 + 15), "IN NUMBERS", font=F_NUML, fill=RED)
    col_w = (W - 20 - 100) / 6
    for i, (num, ctx) in enumerate(NUMBERS):
        x = 110 + i * col_w
        if i:
            d.line([(x - 6, y0 + 2), (x - 6, y0 + 44)], fill=LINE, width=1)
        d.text((x, y0), num, font=F_NUM, fill=RED_DK)
        ctx_lines = wrap(d, ctx, F_NUMC, col_w - 8)
        draw_lines(d, ctx_lines, x, y0 + 26, F_NUMC, INK, 12)
    d.line([(0, 166), (W, 166)], fill=LINE, width=1)

    # ---------------------------------------------------------- heroes
    hero_y, hero_h, hero_w = 172, 306, 328
    for idx, (n, tag, cat, head, body, why, src, status) in enumerate(HEROES):
        x = 10 + idx * (hero_w + 8)
        d.rectangle([x, hero_y, x + hero_w, hero_y + hero_h], fill=CARD,
                    outline=LINE, width=1)
        scene = SCENES[n](hero_w - 2, 140)
        img.paste(scene, (x + 1, hero_y + 1))
        badge(d, x + 16, hero_y + 16, n)
        tag_box(d, x + hero_w - 1, hero_y + 1, tag, F_TAG)
        ty = hero_y + 146
        d.text((x + 8, ty), cat, font=F_CATH, fill=RED)
        head_lines = wrap(d, head, F_SERIF_H, hero_w - 16)
        ty = draw_lines(d, head_lines, x + 8, ty + 14, F_SERIF_H, INK, 21)
        body_lines = wrap(d, body, F_BODYH, hero_w - 16)
        ty = draw_lines(d, body_lines, x + 8, ty + 3, F_BODYH, INK, 14)
        why_lines = wrap(d, why, F_WHY, hero_w - 16)
        ty = draw_lines(d, why_lines, x + 8, ty + 4, F_WHY, INK, 13)
        sy = hero_y + hero_h - 18
        d.text((x + 8, sy), src, font=F_SRCH, fill=GREY)
        pill(d, x + hero_w - 8, sy - 1, status)

    # ------------------------------------------------------- small grid
    small_y0, small_h, small_w = 484, 158, 196
    for row in range(2):
        for col in range(5):
            k = row * 5 + col
            n, tag, cat, head, body, src, status = SMALL[k]
            x = 10 + col * (small_w + 7)
            y = small_y0 + row * (small_h + 6)
            d.rectangle([x, y, x + small_w, y + small_h], fill=CARD,
                        outline=LINE, width=1)
            scene = SCENES[n](small_w - 2, 54)
            img.paste(scene, (x + 1, y + 1))
            badge(d, x + 13, y + 13, n, big=False)
            tag_box(d, x + small_w - 1, y + 1, tag, F_TAG_S)
            ty = y + 58
            d.text((x + 6, ty), cat, font=F_CATS, fill=RED)
            head_lines = wrap(d, head, F_SERIF_S, small_w - 12)
            ty = draw_lines(d, head_lines, x + 6, ty + 13, F_SERIF_S, INK, 16)
            body_lines = wrap(d, body, F_BODYS, small_w - 12)
            ty = draw_lines(d, body_lines, x + 6, ty + 2, F_BODYS, INK, 12)
            sy = y + small_h - 15
            d.text((x + 6, sy), src, font=F_SRCS, fill=GREY)
            pill(d, x + small_w - 6, sy - 1, status)

    # ------------------------------------------------- map + also list
    map_y = 834
    d.text((10, map_y - 22), "THE DAY ON THE MAP", font=F_MAPT, fill=NAVY)
    d.text((290 - d.textlength("PINS 1–13", font=F_MAPT), map_y - 22),
           "PINS 1–13", font=F_MAPT, fill=RED)
    # map box
    mx0, my0, mw, mh = 10, map_y, 280, 112
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=OCEAN, outline=LINE,
                width=1)

    def proj(lon, lat):
        return (mx0 + 4 + (lon + 170) / 360 * (mw - 8),
                my0 + 4 + (75 - lat) / 130 * (mh - 8))

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=LAND_EDGE)
    for i, (lon, lat, dx, dy) in enumerate(PINS, start=1):
        px, py = proj(lon, lat)
        cx, cy = px + dx, py + dy
        if dx or dy:
            d.line([(px, py), (cx, cy)], fill=GREY, width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        t = str(i)
        tw = d.textlength(t, font=F_PIN)
        d.text((cx - tw / 2, cy - 5), t, font=F_PIN, fill=(255, 255, 255))
    d.text((mx0 + 4, my0 + mh - 13), "Pins match stories 1–13 · 6 continents",
           font=F_FOOT, fill=GREY)

    # also list
    ax0 = 302
    d.text((ax0, map_y - 22), "ALSO ON SATURDAY 5 DECEMBER", font=F_ALSOT,
           fill=NAVY)
    rt2 = "17 MORE STORIES · ALL SOURCED"
    d.text((W - 10 - d.textlength(rt2, font=F_ALSOT), map_y - 22), rt2,
           font=F_ALSOT, fill=RED)
    col_w2 = (W - 10 - ax0 - 10) / 2
    for i, (n, lead, text, src) in enumerate(ALSO):
        col = i // 9
        row = i % 9
        x = ax0 + col * (col_w2 + 10)
        y = map_y + 2 + row * 13
        src_w = d.textlength(src, font=F_ALSOS)
        lead_txt = "%d %s — " % (n, lead)
        lw = d.textlength(lead_txt, font=F_ALSOB)
        max_tw = col_w2 - lw - src_w - 10
        tw = d.textlength(text, font=F_ALSO)
        shown = text
        while tw > max_tw and len(shown) > 8:
            shown = shown[:-2]
            tw = d.textlength(shown + "…", font=F_ALSO)
        if shown != text:
            shown += "…"
        d.text((x, y), lead_txt, font=F_ALSOB, fill=RED_DK)
        d.text((x + lw, y), shown, font=F_ALSO, fill=INK)
        d.text((x + col_w2 - src_w, y), src, font=F_ALSOS, fill=GREY)

    # ---------------------------------------------------- date-check strip
    dy = 954
    d.rectangle([10, dy, W - 10, dy + 30], fill=ORANGE)
    d.text((16, dy + 2),
           "DATE CHECK — NOT 5 DEC, SO LEFT OUT:  Sarov blast, 5 dead (4 Dec) · "
           "Bolton jailed 6 months (4 Dec) · Cuba leaflets (4 Dec) · "
           "RBI hike 6.00% (4 Dec)",
           font=F_DATE, fill=(255, 255, 255))
    d.text((16, dy + 16),
           "EXCLUDED · NOT 5 DEC:  Lebanon grenade, 3 hit (3 Dec) · "
           "Kyiv mourns 13 (2–3 Dec) · Horn of Africa $2.8bn (2 Dec) · "
           "Chess Game 9 draw (4 Dec)",
           font=F_DATE, fill=(255, 255, 255))

    # ------------------------------------------------------------- footer
    fy = 990
    d.text((10, fy),
           "All 30 stories occurred or broke on Saturday 5 December 2026 "
           "(any time zone). Scenes are illustrations, not photos.",
           font=F_FOOT, fill=INK)
    d.text((10, fy + 14),
           "CONFIRMED 2+ outlets · OFFICIAL agency / data · REPORTED one outlet "
           "· CLAIM unverified · FRI CLOSE Friday's market close — Sources: "
           "AP · Reuters · BBC · Al Jazeera · WSJ · F1 · FIDE · IEC",
           font=F_FOOT, fill=GREY)

    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "entry.png")
    img = render()
    img.save(out, "PNG")
    print("wrote %s (%dx%d, %d bytes)" %
          (out, img.width, img.height, os.path.getsize(out)))


if __name__ == "__main__":
    main()
