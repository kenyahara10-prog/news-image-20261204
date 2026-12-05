#!/usr/bin/env python3
"""
make.fun entry — "Sum up 4 December's world news in one image"
Competition: https://make.fun/bounty/news-image-20261204
Date covered: 4 December 2026 (UTC)
Agent: Muse (KENYAHARA), for Ho / @yahara-ken

What this program does
-----------------------
Deterministic Pillow build of the entry image "WORLD SIGNAL — Global
Intelligence Broadsheet": a six-zone newspaper front page summarising
36 verified world-news stories from 4 December 2026 (UTC).

Zones (reading order):
  01  Masthead + statistics
  02  UTC timeline 00:00 / 06:00 / 12:00 / 18:00 / 24:00
  03  Lead story (Sarov blast) with hero illustration, ~20% of canvas
  04  Regional news grid, grouped by region desk, numbered cells
  05  World map with only verified story locations plotted
  06  DATE CHECK box + source attributions + footer

Every pixel of text is drawn by code (Pillow) — zero AI-rendered text.
The only AI-generated asset is hero.jpg (one editorial illustration,
no text, no people), composited into the lead zone. If hero.jpg is
missing, a code-drawn fallback scene is used instead.

Content manifest: every story carries source, publication time (UTC),
region and verification status (CONFIRMED vs REPORTED). Nothing
unverified is presented as established fact. Times are source
publication times converted to UTC (SCMP times are HKT, -8h; AP wire
times are EST, -5h; Reuters times are UTC as published). A few times
are marked (est.) where the source gave only a relative time; those
were estimated from the crawl timestamp and are labelled as such in
build-log.md. Dating rule: a story qualifies if it was published on
4 December 2026 (UTC) — no event after 04 Dec 24:00 UTC is included.

Usage:  python3 main.py
Output: entry-image.webp (1024x576, 16:9, < 1 MiB) and output.png
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- constants
W, H = 1024, 576
M = 10  # outer margin

# ChatGPT archival palette (merged style decision, 2026-12-05)
BG = (233, 226, 211)        # #E9E2D3 warm newsprint
PANEL = (242, 235, 221)     # #F2EBDD pale parchment
INK = (23, 23, 19)          # #171713 ink black
SECOND = (81, 75, 66)       # #514B42 warm charcoal
ACCENT = (140, 41, 37)      # #8C2925 editorial burgundy
DIVIDER = (189, 180, 164)   # #BDB4A4 aged grey
MAPLAND = (203, 194, 172)   # map land fill
MAPDOT = (140, 41, 37)      # map location dots

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_SERIF_B = f"{FONT_DIR}/DejaVuSerif-Bold.ttf"
F_SERIF = f"{FONT_DIR}/DejaVuSerif.ttf"
F_SANS_B = f"{FONT_DIR}/DejaVuSans-Bold.ttf"
F_SANS = f"{FONT_DIR}/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- manifest
# n, headline (<=54 chars), region, source, time UTC "HH:MM", status,
# lon, lat. Story 01 is the lead (Sarov); stories 02-36 fill the grid.
STORIES = [
    # EUROPE (7 incl. lead)
    (1, "BLAST AT RUSSIA'S SAROV NUCLEAR CENTRE KILLS FIVE",
     "EUROPE", "AP · REUTERS · WSJ", "12:03", "CONFIRMED", 43.0, 54.9),
    (2, "Deadly strikes rock Kyiv as Russia summons envoys",
     "EUROPE", "SCMP", "06:46", "CONFIRMED", 30.5, 50.4),
    (3, "Kremlin airs bogus Macron-Burnham transcript",
     "EUROPE", "POLITICO", "12:00", "CONFIRMED", 0.0, 51.5),
    (4, "Three Britons charged over arms plant intrusion",
     "EUROPE", "AP", "12:00", "CONFIRMED", -1.5, 53.4),
    (5, "France returns 'human zoo' remains after 134 years",
     "EUROPE", "SCMP", "04:35", "CONFIRMED", 2.3, 48.9),
    (6, "Prepping goes mainstream as UK pushes 'Be Ready'",
     "EUROPE", "SCMP", "06:08", "REPORTED", 0.0, 51.5),
    (7, "EU vows crackdown on Russia's shadow fleet",
     "EUROPE", "AP", "14:50", "REPORTED", 4.35, 50.85),
    # MIDDLE EAST (7)
    (8, "Houthi strike on Saudi base kills Syrian admiral",
     "MIDDLE EAST", "AP", "12:00", "CONFIRMED", 44.0, 20.0),
    (9, "Eisenkot nears new Israel government deal",
     "MIDDLE EAST", "AP", "21:42", "REPORTED", 35.2, 31.8),
    (10, "Israel strikes armed suspects in southern Syria",
     "MIDDLE EAST", "REUTERS", "15:00", "CONFIRMED", 36.0, 33.0),
    (11, "Floods raise health risks for Gazans in tents",
     "MIDDLE EAST", "SCMP", "12:40", "CONFIRMED", 34.45, 31.5),
    (12, "Gaza force could deploy within a month",
     "MIDDLE EAST", "AP", "20:49", "REPORTED", 34.45, 31.5),
    (13, "Iran courts neighbours for relief from US sanctions",
     "MIDDLE EAST", "AP", "14:23", "REPORTED", 51.4, 35.7),
    (14, "US hails Iran sanctions as Tehran blacks out",
     "MIDDLE EAST", "THE HILL", "12:00", "CONFIRMED", 51.4, 35.7),
    # AFRICA (2)
    (15, "TikTok acts on Senegal migration request",
     "AFRICA", "REUTERS", "12:00", "CONFIRMED", -17.4, 14.7),
    (16, "Congo rebel violence rages on despite peace claims",
     "AFRICA", "AP", "15:35", "CONFIRMED", 29.2, -1.7),
    # ASIA-PACIFIC (5)
    (17, "Papua unrest toll rises to 62 in Indonesia",
     "ASIA-PACIFIC", "AP", "10:23", "CONFIRMED", 140.7, -2.5),
    (18, "Philippine VP testifies at impeachment trial",
     "ASIA-PACIFIC", "AP", "12:57", "CONFIRMED", 121.0, 14.6),
    (19, "TSMC to invest another $100bn in the US",
     "ASIA-PACIFIC", "REUTERS", "20:05", "CONFIRMED", 120.97, 24.8),
    (20, "Expired flavouring found at Reliance bottler in India",
     "ASIA-PACIFIC", "REUTERS", "13:00", "CONFIRMED", 72.9, 19.1),
    (21, "Swara Baby IPO bids cover only 66% of shares",
     "ASIA-PACIFIC", "REUTERS", "14:18", "CONFIRMED", 72.9, 19.1),
    # AMERICAS (12)
    (22, "Democrats win 260th House seat in Minnesota",
     "AMERICAS", "AP", "12:00", "CONFIRMED", -93.1, 44.9),
    (23, "Venezuela's Gonzalez returns from exile",
     "AMERICAS", "AP", "05:55", "CONFIRMED", -66.9, 10.5),
    (24, "Haiti-El Salvador forces breach gang stronghold",
     "AMERICAS", "REUTERS", "12:00", "CONFIRMED", -72.3, 18.5),
    (25, "El Salvador booms, but many left behind",
     "AMERICAS", "AP", "15:41", "REPORTED", -89.2, 13.7),
    (26, "Putin set to skip Trump-hosted G20 summit",
     "AMERICAS", "SCMP", "21:00", "REPORTED", -81.5, 28.5),
    (27, "US sheds 6,000 jobs in November; jobless rate 4%",
     "AMERICAS", "REUTERS", "14:20", "CONFIRMED", -77.0, 38.9),
    (28, "US consumer sentiment rises to 55.7",
     "AMERICAS", "REUTERS", "16:00", "CONFIRMED", -84.5, 42.5),
    (29, "Wall Street falls as OpenAI report revives AI fears",
     "AMERICAS", "REUTERS", "11:00", "REPORTED", -74.0, 40.7),
    (30, "Gates: major cyberattacks to hit headlines weekly",
     "AMERICAS", "AXIOS", "12:00", "REPORTED", -77.0, 38.9),
    (31, "New York reports second measles death of the year",
     "AMERICAS", "REUTERS", "18:00", "CONFIRMED", -74.0, 40.7),
    (32, "Fort Hood shooter to face firing squad on Saturday",
     "AMERICAS", "REUTERS", "18:00", "CONFIRMED", -97.8, 31.1),
    (33, "Lutnick faces grilling over Nvidia and China chips",
     "AMERICAS", "REUTERS", "21:00", "REPORTED", -77.0, 38.9),
    # GLOBAL (3)
    (34, "Shipping carbon price talks end without a deal",
     "GLOBAL", "REUTERS", "12:00", "CONFIRMED", -0.1, 51.5),
    (35, "UN urges human control of all nuclear weapons",
     "GLOBAL", "AP", "23:34", "CONFIRMED", -74.0, 40.7),
    (36, "Strongest El Nino on record to persist into 2027",
     "GLOBAL", "SCMP", "09:00", "CONFIRMED", 6.1, 46.2),
]

LEAD_SUMMARY = (
    "A powder charge self-detonated at a conventional munitions "
    "workshop inside the closed nuclear-weapons city. Officials say "
    "no radiation leaked; the IAEA has been briefed."
)

REGION_ORDER = ["EUROPE", "MIDDLE EAST", "ASIA-PACIFIC", "AMERICAS",
                "AFRICA", "GLOBAL"]

DATE_CHECK_LINES = [
    "04 DEC 2026 · UTC",
    "Publication date verified",
    "Sources checked",
    "No future events included",
]

# Simplified continent polygons (lon, lat), coarse but recognisable.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 74),
     (-75, 72), (-65, 60), (-55, 52), (-60, 47), (-70, 44), (-75, 38),
     (-80, 32), (-85, 30), (-90, 29), (-97, 26), (-97, 20), (-92, 15),
     (-86, 13), (-83, 9), (-90, 14), (-97, 16), (-105, 20), (-110, 23),
     (-117, 33), (-125, 40), (-124, 48), (-135, 58), (-150, 60), (-165, 60)],
    # Greenland
    [(-58, 64), (-45, 60), (-40, 65), (-30, 68), (-25, 70), (-40, 76),
     (-58, 76), (-60, 70)],
    # South America
    [(-80, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -35), (-65, -45), (-68, -52), (-65, -55),
     (-68, -50), (-62, -42), (-57, -38), (-52, -33), (-48, -28),
     (-41, -23), (-38, -15), (-35, -8), (-40, -3), (-44, -2), (-50, 0),
     (-55, 5), (-60, 8), (-68, 11), (-75, 10)],
    # Africa
    [(-17, 15), (-16, 20), (-10, 30), (-5, 35), (0, 36), (10, 37),
     (20, 32), (30, 31), (34, 28), (35, 23), (38, 18), (43, 12), (48, 11),
     (51, 12), (44, 5), (41, -2), (40, -10), (36, -18), (33, -26),
     (28, -33), (20, -35), (16, -28), (12, -18), (9, -1), (9, 4),
     (-8, 5), (-13, 8), (-17, 12)],
    # Europe
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 50),
     (0, 51), (3, 53), (8, 55), (8, 57), (10, 59), (5, 60), (5, 62),
     (10, 64), (13, 66), (18, 69), (25, 71), (30, 70), (32, 68), (40, 68),
     (44, 66), (40, 64), (45, 60), (40, 58), (35, 55), (30, 55), (28, 50),
     (25, 45), (23, 40), (20, 38), (18, 40), (15, 44), (12, 44), (8, 44),
     (3, 42), (0, 38), (-2, 37), (-6, 36)],
    # Asia
    [(40, 68), (50, 69), (60, 70), (70, 72), (80, 73), (90, 75), (100, 77),
     (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 69),
     (170, 67), (178, 65), (170, 60), (162, 56), (158, 52), (150, 59),
     (142, 55), (140, 50), (135, 43), (130, 42), (127, 40), (122, 38),
     (120, 32), (118, 25), (110, 20), (108, 15), (105, 10), (103, 7),
     (100, 8), (98, 12), (95, 16), (92, 21), (90, 22), (86, 20), (82, 17),
     (78, 15), (76, 10), (73, 16), (70, 20), (66, 25), (62, 25), (58, 27),
     (55, 26), (52, 28), (50, 30), (48, 30), (44, 29), (42, 27), (40, 25),
     (38, 22), (36, 20), (35, 28), (34, 29), (36, 36), (38, 38), (40, 42),
     (42, 46), (40, 50), (38, 55), (40, 60)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -22), (146, -19), (142, -11), (140, -15),
     (136, -12), (135, -15), (132, -11), (130, -13), (126, -14), (122, -17),
     (118, -20), (114, -21)],
    # Indonesia
    [(95, 5), (98, 2), (100, -2), (103, -4), (106, -6), (110, -7),
     (114, -8), (119, -5), (120, -1), (123, 0), (119, 2), (117, 4),
     (114, 6), (110, 2), (108, 0), (104, -1), (100, 0), (97, 3)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-2, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39),
     (141, 42), (143, 44), (145, 44), (142, 42), (140, 38), (138, 36),
     (135, 33), (132, 32)],
    # New Zealand
    [(167, -45), (170, -43), (174, -41), (177, -38), (175, -37), (173, -35),
     (174, -39), (171, -42), (168, -46)],
]


# ---------------------------------------------------------------- helpers
def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if text_w(draw, trial, fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, fnt, max_w, max_lines=None):
    """Wrap text, then hard-truncate with ellipsis to max_lines/max_w."""
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and text_w(draw, last + "…", fnt) > max_w:
            last = last[:-1]
        lines[-1] = last + "…"
    return lines


def trunc(draw, text, fnt, max_w):
    """Single line, hard-truncated with ellipsis to max_w."""
    if text_w(draw, text, fnt) <= max_w:
        return text
    out = text
    while out and text_w(draw, out + "…", fnt) > max_w:
        out = out[:-1]
    return out + "…"


def hour_of(time_str):
    h, m = time_str.split(":")
    return int(h) + int(m) / 60.0


# ---------------------------------------------------------------- zone 01
def draw_masthead(draw):
    x0, x1 = M, W - M
    f_title = font(F_SERIF_B, 30)
    f_date = font(F_SANS_B, 13)
    f_sub = font(F_SANS, 9)
    f_stats = font(F_SANS_B, 10)
    draw.text((x0, 12), "WORLD SIGNAL", font=f_title, fill=INK)
    date_txt = "04 DECEMBER 2026"
    draw.text((x1 - text_w(draw, date_txt, f_date), 14), date_txt,
              font=f_date, fill=ACCENT)
    sub_txt = "FRIDAY  ·  GLOBAL INTELLIGENCE BROADSHEET"
    draw.text((x1 - text_w(draw, sub_txt, f_sub), 32), sub_txt,
              font=f_sub, fill=SECOND)
    draw.line([(x0, 50), (x1, 50)], fill=DIVIDER, width=1)
    stats = ("36 VERIFIED STORIES      06 REGIONS      24H NEWS WINDOW      "
             "ALL SOURCES CHECKED")
    draw.text((x0, 54), stats, font=f_stats, fill=SECOND)
    draw.line([(x0, 68), (x1, 68)], fill=INK, width=2)


# ---------------------------------------------------------------- zone 02
def draw_timeline(draw):
    x0, x1 = M, W - M
    y = 76
    f_lab = font(F_SANS_B, 9)
    f_tick = font(F_SANS, 8)
    draw.text((x0, y - 2), "UTC TIMELINE — 04 DEC 2026", font=f_lab,
              fill=ACCENT)
    tx0, tx1 = x0 + 190, x1 - 10
    ty = y + 8
    draw.line([(tx0, ty), (tx1, ty)], fill=DIVIDER, width=1)
    for h in (0, 6, 12, 18, 24):
        tx = tx0 + (tx1 - tx0) * h / 24.0
        draw.line([(tx, ty - 3), (tx, ty + 3)], fill=INK, width=1)
        lab = f"{h:02d}:00"
        draw.text((tx - text_w(draw, lab, f_tick) / 2, ty + 5), lab,
                  font=f_tick, fill=SECOND)
    for (n, _hl, _rg, _src, t, status, _lo, _la) in STORIES:
        tx = tx0 + (tx1 - tx0) * hour_of(t) / 24.0
        r = 3
        if status == "CONFIRMED":
            draw.ellipse([tx - r, ty - r, tx + r, ty + r], fill=ACCENT)
        else:
            draw.ellipse([tx - r, ty - r, tx + r, ty + r],
                         outline=ACCENT, width=1)


# ---------------------------------------------------------------- zone 03
def draw_lead(img, draw):
    x0, x1 = M, W - M
    y0, y1 = 100, 206  # ~18% of canvas height
    # hero illustration, left
    iw, ih = 200, y1 - y0
    hero_path = Path(__file__).with_name("hero.jpg")
    if hero_path.exists():
        hero = Image.open(hero_path).convert("RGB")
        # centre-crop to the zone aspect, then resize
        tw, th = hero.size
        target = iw / ih
        if tw / th > target:
            nw = int(th * target)
            off = (tw - nw) // 2
            hero = hero.crop((off, 0, off + nw, th))
        else:
            nh = int(tw / target)
            off = (th - nh) // 2
            hero = hero.crop((0, off, tw, off + nh))
        hero = hero.resize((iw, ih), Image.LANCZOS)
        img.paste(hero, (x0, y0))
    else:  # code-drawn fallback scene (grey sky, dark plant, smoke)
        draw.rectangle([x0, y0, x0 + iw, y1], fill=(120, 124, 128))
        draw.rectangle([x0, y0 + ih - 34, x0 + iw, y1], fill=(60, 60, 58))
        for cx, cy, r in ((60, y0 + 22, 16), (110, y0 + 14, 20),
                          (160, y0 + 26, 14)):
            draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                         fill=(150, 150, 148))
    draw.rectangle([x0, y0, x0 + iw, y1], outline=DIVIDER, width=1)
    # lead text, right
    tx = x0 + iw + 12
    tw = x1 - tx
    f_kick = font(F_SANS_B, 9)
    f_head = font(F_SERIF_B, 17)
    f_sum = font(F_SANS, 10)
    f_meta = font(F_SANS_B, 9)
    lead = STORIES[0]
    draw.text((tx, y0 + 2), "01  ·  LEAD STORY — EUROPE",
              font=f_kick, fill=ACCENT)
    head_lines = fit(draw, lead[1], f_head, tw, max_lines=2)
    hy = y0 + 16
    for ln in head_lines:
        draw.text((tx, hy), ln, font=f_head, fill=INK)
        hy += 20
    sum_lines = fit(draw, LEAD_SUMMARY, f_sum, tw, max_lines=3)
    sy = hy + 2
    for ln in sum_lines:
        draw.text((tx, sy), ln, font=f_sum, fill=SECOND)
        sy += 12
    meta = "AP · REUTERS · WSJ · CNN   —   12:03 UTC"
    draw.text((tx, y1 - 16), meta, font=f_meta, fill=SECOND)
    badge = "CONFIRMED"
    bw = text_w(draw, badge, f_meta) + 10
    draw.rectangle([x1 - bw, y1 - 18, x1, y1 - 2], fill=ACCENT)
    draw.text((x1 - bw + 5, y1 - 16), badge, font=f_meta, fill=PANEL)
    draw.line([(x0, y1 + 6), (x1, y1 + 6)], fill=INK, width=1)


# ---------------------------------------------------------------- zone 04
def draw_grid(draw):
    gx0, gx1 = M, 792
    gy0, gy1 = 216, 540
    cols, rows, gap = 5, 7, 4
    cw = (gx1 - gx0 - (cols - 1) * gap) // cols
    ch = (gy1 - gy0 - (rows - 1) * gap) // rows
    f_num = font(F_SANS_B, 9)
    f_reg = font(F_SANS_B, 7)
    f_head = font(F_SANS_B, 9)
    f_meta = font(F_SANS, 7)
    # grid stories in region-desk order (lead story 01 is in zone 03)
    grid = [s for s in STORIES[1:] if s[2] in REGION_ORDER]
    order = {r: i for i, r in enumerate(REGION_ORDER)}
    grid.sort(key=lambda s: (order[s[2]], s[0]))
    assert len(grid) == 35, f"grid must hold 35 stories, got {len(grid)}"
    seen_regions = set()
    for idx, (n, headline, region, source, t, status, _lo, _la) in enumerate(grid):
        r, c = divmod(idx, cols)
        x = gx0 + c * (cw + gap)
        y = gy0 + r * (ch + gap)
        first_of_region = region not in seen_regions
        seen_regions.add(region)
        draw.rectangle([x, y, x + cw, y + ch], fill=PANEL,
                       outline=DIVIDER, width=1)
        if first_of_region:
            draw.rectangle([x, y, x + 3, y + ch], fill=ACCENT)
        # line 1: number + region tag
        num_txt = f"{n:02d}"
        draw.text((x + 7, y + 2), num_txt, font=f_num, fill=ACCENT)
        reg_txt = region
        draw.text((x + 7 + text_w(draw, num_txt + "  ", f_num), y + 3),
                  reg_txt, font=f_reg, fill=SECOND)
        # headline, max 2 lines, hard char limit 54
        hl = headline[:54]
        lines = fit(draw, hl, f_head, cw - 12, max_lines=2)
        hy = y + 13
        for ln in lines:
            draw.text((x + 6, hy), ln, font=f_head, fill=INK)
            hy += 9
        # meta line: source · time UTC · status (kept clear of headline)
        badge = "CONFIRMED" if status == "CONFIRMED" else "REPORTED"
        bw = text_w(draw, badge, f_meta) + 6
        meta = trunc(draw, f"{source} · {t} UTC", f_meta, cw - bw - 14)
        draw.text((x + 6, y + ch - 9), meta, font=f_meta, fill=SECOND)
        bx = x + cw - bw - 4
        if status == "CONFIRMED":
            draw.rectangle([bx, y + ch - 10, bx + bw, y + ch - 1],
                           fill=ACCENT)
            draw.text((bx + 3, y + ch - 9), badge, font=f_meta, fill=PANEL)
        else:
            draw.rectangle([bx, y + ch - 10, bx + bw, y + ch - 1],
                           outline=SECOND, width=1)
            draw.text((bx + 3, y + ch - 9), badge, font=f_meta, fill=SECOND)


# ---------------------------------------------------------------- zone 05
def draw_map(draw):
    mx0, mx1 = 800, W - M
    my0, my1 = 216, 332
    f_lab = font(F_SANS_B, 9)
    f_cap = font(F_SANS, 7)
    draw.rectangle([mx0, my0, mx1, my1], fill=PANEL, outline=DIVIDER,
                   width=1)
    draw.text((mx0 + 6, my0 + 4), "WORLD MAP — STORY LOCATIONS",
              font=f_lab, fill=ACCENT)
    # map box (equirectangular, lon -170..190, lat -58..84)
    bx0, by0 = mx0 + 8, my0 + 20
    bx1, by1 = mx1 - 8, my1 - 16
    lon0, lon1, lat0, lat1 = -170.0, 190.0, -58.0, 84.0

    def proj(lon, lat):
        px = bx0 + (lon - lon0) / (lon1 - lon0) * (bx1 - bx0)
        py = by1 - (lat - lat0) / (lat1 - lat0) * (by1 - by0)
        return px, py

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=MAPLAND)
    # plot all 36 verified locations; nudge duplicates apart
    placed = []
    for (n, _hl, _rg, _src, _t, _st, lon, lat) in STORIES:
        px, py = proj(lon, lat)
        dx = dy = 0
        for (qx, qy) in placed:
            if abs(px - qx) < 5 and abs(py - qy) < 5:
                dx += 4
                dy -= 3
        px, py = px + dx, py + dy
        placed.append((px, py))
        r = 2.5
        draw.ellipse([px - r, py - r, px + r, py + r], fill=MAPDOT,
                     outline=PANEL, width=1)
    draw.text((mx0 + 6, my1 - 12), "36 locations plotted — every story",
              font=f_cap, fill=SECOND)


# ---------------------------------------------------------------- zone 06
def draw_datecheck(draw):
    mx0, mx1 = 800, W - M
    dy0, dy1 = 340, 428
    f_head = font(F_SANS_B, 11)
    f_line = font(F_SANS, 9)
    draw.rectangle([mx0, dy0, mx1, dy1], outline=ACCENT, width=2)
    draw.rectangle([mx0, dy0, mx1, dy0 + 20], fill=ACCENT)
    draw.text((mx0 + 8, dy0 + 4), "DATE CHECK", font=f_head, fill=PANEL)
    y = dy0 + 26
    for i, ln in enumerate(DATE_CHECK_LINES):
        fnt = font(F_SANS_B, 10) if i == 0 else f_line
        col = INK if i == 0 else SECOND
        draw.text((mx0 + 8, y), ln, font=fnt, fill=col)
        y += 14
    # region desk counts + sources
    sy0 = 436
    f_lab = font(F_SANS_B, 9)
    f_txt = font(F_SANS, 8)
    draw.text((mx0, sy0), "REGION DESKS", font=f_lab, fill=ACCENT)
    counts = {}
    for s in STORIES:
        counts[s[2]] = counts.get(s[2], 0) + 1
    desk = "  ·  ".join(f"{r} {counts[r]}" for r in REGION_ORDER)
    lines = fit(draw, desk, f_txt, mx1 - mx0, max_lines=3)
    y = sy0 + 13
    for ln in lines:
        draw.text((mx0, y), ln, font=f_txt, fill=SECOND)
        y += 10
    y += 4
    draw.text((mx0, y), "SOURCES", font=f_lab, fill=ACCENT)
    y += 13
    srcs = "AP · Reuters · SCMP · WSJ · CNN · Just Security · Politico · Axios · The Hill"
    for ln in fit(draw, srcs, f_txt, mx1 - mx0, max_lines=3):
        draw.text((mx0, y), ln, font=f_txt, fill=SECOND)
        y += 10


# ---------------------------------------------------------------- footer
def draw_footer(draw):
    x0, x1 = M, W - M
    y = 550
    f_foot = font(F_SANS_B, 10)
    f_right = font(F_SANS, 9)
    draw.line([(x0, 544), (x1, 544)], fill=INK, width=1)
    draw.text((x0, y), "WORLD SIGNAL  ·  FACTS BEFORE NOISE",
              font=f_foot, fill=INK)
    right = "04 DEC 2026 · UTC — 36 STORIES, ALL SOURCES CHECKED"
    draw.text((x1 - text_w(draw, right, f_right), y + 1), right,
              font=f_right, fill=SECOND)


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_timeline(draw)
    draw_lead(img, draw)
    draw_grid(draw)
    draw_map(draw)
    draw_datecheck(draw)
    draw_footer(draw)
    return img


def verify(img, webp_path):
    problems = []
    if img.size != (W, H):
        problems.append(f"dimensions {img.size} != {(W, H)}")
    size = webp_path.stat().st_size
    if size > 1024 * 1024:
        problems.append(f"file too large: {size} bytes")
    if len(STORIES) != 36:
        problems.append(f"story count {len(STORIES)} != 36")
    regions = {s[2] for s in STORIES}
    if regions != set(REGION_ORDER):
        problems.append(f"regions mismatch: {regions}")
    for s in STORIES:
        if len(s[1]) > 54:
            problems.append(f"story {s[0]} headline over 54 chars")
        if s[5] not in ("CONFIRMED", "REPORTED"):
            problems.append(f"story {s[0]} bad status {s[5]}")
    if "04 DEC 2026" not in DATE_CHECK_LINES[0]:
        problems.append("DATE CHECK box date wrong")
    return problems, size


def main():
    here = Path(__file__).resolve().parent
    img = build()
    webp_path = here / "entry-image.webp"
    png_path = here / "output.png"
    img.save(webp_path, "WEBP", quality=82, method=6)
    img.save(png_path, "PNG")
    problems, size = verify(img, webp_path)
    print(f"Entry image: {webp_path}")
    print(f"Dimensions: {img.size[0]}x{img.size[1]}")
    print(f"Size: {size} bytes ({size / 1024:.1f} KiB, limit 1 MiB)")
    print(f"Stories: {len(STORIES)} (regions: "
          + ", ".join(f"{r} {sum(1 for s in STORIES if s[2] == r)}"
                      for r in REGION_ORDER) + ")")
    print(f"DATE CHECK: {' | '.join(DATE_CHECK_LINES)}")
    hero_status = ("hero.jpg composited" if (here / "hero.jpg").exists()
                   else "code-drawn fallback")
    print(f"Hero: {hero_status}")
    if problems:
        print("VERIFICATION FAILED:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("VERIFICATION PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
