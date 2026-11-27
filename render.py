#!/usr/bin/env python3
"""THE FRIDAY WORLD - front page for Friday 27 November 2026.

Draws a one-day newspaper front page with PIL primitives only: masthead,
stat strip, UTC timeline, three hero panels with flat scenes, a dotted world
map with numbered pins, ten region blocks, an ALSO TODAY line, a DATE CHECK
box and a footer. Output is 1024x1024 PNG, deterministic.
"""
import os

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024
MARGIN = 28
PAPER = (247, 241, 227)
INK = (25, 23, 19)
MUTED = (96, 90, 78)
RULE = (25, 23, 19)
RED = (163, 22, 33)
TAG_BG = (255, 214, 90)
TAG_INK = (60, 40, 0)
SKY = (178, 208, 224)
PALE = (238, 232, 214)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, font, max_w, max_lines=2):
    """Greedy word wrap; extra lines fold into the last with an ellipsis."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and draw.textlength(last + "...", font=font) > max_w:
            last = last[:-1]
        lines[-1] = last + "..."
    return lines


def centre(draw, cx, y, text, font, fill=INK):
    w = draw.textlength(text, font=font)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)


def right_text(draw, x, y, text, font, fill=INK):
    w = draw.textlength(text, font=font)
    draw.text((x - w, y), text, font=font, fill=fill)


def tag_pill(draw, x, y, label, font):
    pad = 5
    w = int(draw.textlength(label, font=font)) + pad * 2
    h = 15
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=TAG_BG,
                           outline=TAG_INK)
    draw.text((x + pad, y + 2), label, font=font, fill=TAG_INK)
    return w


# ------------------------------------------------------------------ content
# CONFIRMED = verified by a named outlet; REPORTED = as claimed by a party.

HEROES = [
    {
        "kicker": "KUWAIT",
        "scene": "drone",
        "headline": "TWO ITALIANS KILLED IN KUWAIT DRONE STRIKE",
        "sub": "Italy blames Iranian drones; Tehran denies any role. Two more hurt.",
        "tag": "REPORTED",
        "source": "Reuters",
    },
    {
        "kicker": "JAZAN, SAUDI ARABIA",
        "scene": "refinery",
        "headline": "HOUTHI STRIKE KILLS ONE AT SAUDI REFINERY",
        "sub": "Nepali worker killed, ops halted; coalition hits 50 Houthi targets.",
        "tag": "CONFIRMED",
        "source": "Saudi Press Agency",
    },
    {
        "kicker": "SHANGHAI",
        "scene": "chart",
        "headline": "ASIA SHARES SOAR ON CHINA SUPPORT VOW",
        "sub": "Shanghai +3.7%, Kospi +4.2% after State Council pledges support.",
        "tag": "CONFIRMED",
        "source": "Xinhua",
    },
]

# (number, name, colour, icon, [story lines])
REGIONS = [
    (1, "MIDDLE EAST", (178, 34, 34), "derrick", [
        "Kuwait drone strike kills 2 Italians, 2 hurt (Reuters)",
        "Houthi strike on Jazan refinery kills 1 Nepali (SPA)",
        "Coalition destroys 50 Houthi targets in Yemen (coalition)",
        "Hamas weighs reply after 10 killed in Gaza (reports)",
    ]),
    (2, "EASTERN EUROPE", (31, 73, 125), "dome", [
        "Zelensky warns of a new Russian mass strike (Kyiv)",
        "EU summit ends with no budget or EUR45bn loan deal",
        "Russia has lost 1.6m troops since Feb 2022 (Gen. Staff)",
        "Serbia sets presidential vote for 27 Dec (parliament)",
    ]),
    (3, "EAST ASIA", (27, 94, 90), "chip", [
        "Shanghai +3.7%, Shenzhen +6.3% on state support (Xinhua)",
        "Kospi +4.2%, Nikkei +2.1% as AI trade rebounds (Dow Jones)",
        "Nvidia pauses chip shipments to 4 SE Asian states (WSJ)",
        "Nvidia reinstates Jensen Huang as chief executive",
    ]),
    (4, "SOUTH & SE ASIA", (46, 125, 50), "wave", [
        "Indonesia mine flood: 13 dead, 13 feared trapped",
        "Bangladesh BNP clash in Munshiganj: 1 dead, 5 hurt",
        "400 garment factories shut over wage rejection",
        "Duterte ICC trial opens Monday on 3 counts (ICC)",
    ]),
    (5, "AFRICA", (196, 110, 0), "cross", [
        "Ebola in Congo passes 12,000 cases; teams evacuate",
        "Kenyan court halts US-backed Ebola facility build",
        "Gunmen kill 30, burn homes in Niger State, Nigeria",
        "RSF attacks kill at least 14 in Darfur, Kordofan",
    ]),
    (6, "NORTH AMERICA", (40, 90, 160), "storm", [
        "Thanksgiving storm cuts power to 800,000+ on East Coast",
        "Wall Street reopens for short Black Friday session",
        "US proposes 20% tariffs on China, up to 40% (CNBC)",
        "Democrats split on shutdown bid to curb Iran funding",
    ]),
    (7, "MARKETS & TECH", (0, 120, 110), "bars", [
        "Brent near $97, WTI ~$86 as Gulf attacks lift oil (Reuters)",
        "Gold back above $3,650/oz, silver jumps 10% (briefs)",
        "AFP hit by cyberattack, content platform offline",
        "Anthropic +8%, back above its $83 IPO price (briefs)",
    ]),
    (8, "DEFENCE", (120, 30, 40), "shield", [
        "Poland defence agency to sign Palantir deal Friday",
        "Finland extends border security law through 2028",
        "US delays realignment of forces in Europe; NATO waits",
        "North Korea's Kim urges wider nuclear deployment",
    ]),
    (9, "WESTERN EUROPE", (110, 60, 140), "euro", [
        "UK net migration 77,000, lowest since 1997 (ONS)",
        "ECB elects Hernandez de Cos as president (ECB)",
        "London 24-hour Tube strike begins (TfL)",
        "Depardieu to face trial over alleged 2018 assault",
    ]),
    (10, "GLOBAL & SPORT", (180, 30, 90), "globe", [
        "FAO/WFP: hunger to worsen in 16 hotspots to May",
        "UN tribunal: UNRWA firings lacked evidence (court)",
        "NZ final results: Luxon coalition 65 of 130 seats",
        "Alcaraz beats Zverev to win first ATP Finals title",
    ]),
]

STATS = ["BRENT $97.62", "KOSPI +4.2%", "SHANGHAI +3.7%",
         "2 ITALIANS KILLED", "50 TARGETS HIT", "12,000 EBOLA CASES"]

TIMELINE = [
    ("01:37 UTC", "ECB elects de Cos"),
    ("06:05 UTC", "Asia markets rally"),
    ("10:41 UTC", "US futures surge"),
    ("11:06 UTC", "Tube strike begins"),
    ("12:00 UTC", "50 targets hit"),
    ("13:44 UTC", "Depardieu trial"),
]

ALSO_TODAY = ("ALSO TODAY \u2014 Trump says Putin welcome at G20 \u00b7 Tanker "
              "blast 50nm west of Dubai, crew safe \u00b7 Spain ends campaigning "
              "before Sunday snap vote \u00b7 China says India border secure")

DATE_CHECK = ("DATE CHECK \u2014 LEFT OUT (OTHER DAYS): COP31 collapse, "
              "Wed 25 Nov \u00b7 Huawei convicted, Tue 24 Nov \u00b7 "
              "Shenzhou-24 docks, Tue 24 Nov \u00b7 Tanker mines off "
              "Hormuz, Mon 23 Nov.")

FOOTER = ("Every story above happened or was first reported on 26\u201327 "
          "November 2026. REPORTED = as claimed, not independently confirmed. "
          "All scenes are drawn illustrations, not photographs.")

# ------------------------------------------------------------------- scenes
# Every scene is a small flat illustration drawn with primitives only.


def scene_drone(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(120, 140, 110))
    # radar dish on the ground
    d.pieslice([x + 18, y + h - 52, x + 58, y + h - 12], 180, 360,
               fill=(240, 240, 235), outline=INK)
    d.line([x + 38, y + h - 32, x + 38, y + h - 22], fill=INK, width=3)
    d.line([x + 38, y + h - 32, x + 78, y + h - 58], fill=RED, width=2)
    for cx, cy in [(150, 58), (200, 40), (248, 62)]:
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(90, 90, 90))
    # quadcopter drone
    d.rectangle([x + 190, y + 42, x + 238, y + 58], fill=INK)
    d.rectangle([x + 208, y + 58, x + 220, y + 66], fill=INK)
    for rx in (176, 238):
        d.line([rx, y + 38, rx + 26, y + 38], fill=INK, width=3)
    d.ellipse([x + 204, y + 30, x + 224, y + 42], fill=RED)
    d.line([x + 120, y + 78, x + 190, y + 52], fill=RED, width=2)


def scene_refinery(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 200))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(110, 100, 85))
    # distillation towers
    for tx, tw, th in [(30, 26, 62), (66, 20, 78), (100, 30, 54)]:
        d.rectangle([x + tx, y + h - 18 - th, x + tx + tw, y + h - 18],
                    fill=(70, 78, 88), outline=INK)
        d.line([x + tx, y + h - 18 - th + 12, x + tx + tw,
                y + h - 18 - th + 12], fill=INK, width=1)
    # flame and smoke over the middle tower
    d.polygon([(x + 74, y + h - 96), (x + 66, y + h - 74),
               (x + 82, y + h - 74)], fill=(230, 120, 20))
    d.polygon([(x + 74, y + h - 88), (x + 69, y + h - 74),
               (x + 79, y + h - 74)], fill=(250, 200, 40))
    for cx, cy, r in [(58, 26, 9), (76, 18, 11), (96, 28, 8)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill=(120, 118, 112))
    # storage tank and pipe
    d.ellipse([x + 190, y + h - 48, x + 262, y + h - 18], fill=(200, 195, 180),
              outline=INK)
    d.line([x + 150, y + h - 30, x + 190, y + h - 30], fill=INK, width=3)


def scene_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255))
    for gy in range(4):
        yy = y + 14 + gy * 26
        d.line([x + 12, yy, x + w - 12, yy], fill=(215, 210, 198), width=1)
    pts = [(24, 88), (62, 76), (100, 82), (138, 58), (176, 62), (214, 38),
           (252, 44), (288, 18)]
    pts = [(x + px, y + py) for px, py in pts]
    d.line(pts, fill=RED, width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
    d.polygon([(x + 288, y + 18), (x + 272, y + 16), (x + 286, y + 30)],
              fill=RED)
    d.text((x + 16, y + 8), "+3.7%", font=load(SANS_B, 15), fill=RED)


def icon_derrick(d, x, y, s):
    d.line([x + 4, y + s, x + s // 2, y + 2], fill=INK, width=2)
    d.line([x + s - 4, y + s, x + s // 2, y + 2], fill=INK, width=2)
    d.line([x + 8, y + s - 8, x + s - 8, y + s - 8], fill=INK, width=2)
    d.polygon([(x + s // 2, y + 12), (x + s // 2 - 4, y + 20),
               (x + s // 2 + 4, y + 20)], fill=(230, 120, 20))


def icon_dome(d, x, y, s):
    d.pieslice([x + 4, y + 4, x + s - 4, y + s - 6], 180, 360, fill=(31, 73, 125))
    d.rectangle([x + 4, y + s // 2, x + s - 4, y + s - 2], fill=(31, 73, 125))
    for cx in (x + 10, x + s // 2, x + s - 10):
        d.line([cx, y + s // 2 + 3, cx, y + s - 4], fill=PAPER, width=2)


def icon_chip(d, x, y, s):
    d.rectangle([x + 7, y + 7, x + s - 7, y + s - 7], fill=(27, 94, 90),
                outline=INK)
    d.rectangle([x + 12, y + 12, x + s - 12, y + s - 12], outline=PAPER)
    for i in range(3):
        px = x + 11 + i * 9
        d.line([px, y + 2, px, y + 7], fill=INK, width=2)
        d.line([px, y + s - 7, px, y + s - 2], fill=INK, width=2)
        py = y + 11 + i * 9
        d.line([x + 2, py, x + 7, py], fill=INK, width=2)
        d.line([x + s - 7, py, x + s - 2, py], fill=INK, width=2)


def icon_wave(d, x, y, s):
    d.polygon([(x + 2, y + s - 12), (x + 10, y + 8), (x + 18, y + s - 12)],
              fill=(120, 140, 110))
    d.polygon([(x + 14, y + s - 12), (x + 22, y + 12), (x + 30, y + s - 12)],
              fill=(90, 110, 90))
    for wy in (y + s - 10, y + s - 5):
        d.line([(x + 2, wy), (x + 9, wy - 3), (x + 16, wy), (x + 23, wy - 3),
                (x + 30, wy)], fill=(40, 110, 160), width=2)


def icon_cross(d, x, y, s):
    d.ellipse([x + 2, y + 2, x + s - 2, y + s - 2], outline=RED, width=2)
    d.rectangle([x + s // 2 - 3, y + 8, x + s // 2 + 3, y + s - 8], fill=RED)
    d.rectangle([x + 8, y + s // 2 - 3, x + s - 8, y + s // 2 + 3], fill=RED)


def icon_storm(d, x, y, s):
    for cx, cy, r in [(12, 12, 7), (20, 9, 8), (26, 14, 6)]:
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill=(120, 122, 126))
    d.polygon([(x + 18, y + 16), (x + 12, y + 26), (x + 17, y + 26),
               (x + 13, y + s - 2), (x + 21, y + 22), (x + 16, y + 22)],
              fill=(250, 200, 40))


def icon_bars(d, x, y, s):
    base = y + s - 4
    for i, bh in enumerate((10, 17, 24)):
        bx = x + 5 + i * 9
        d.rectangle([bx, base - bh, bx + 6, base], fill=(0, 120, 110))
    d.line([x + 2, base, x + s - 2, base], fill=INK, width=2)


def icon_shield(d, x, y, s):
    d.polygon([(x + s // 2, y + 2), (x + s - 3, y + 8), (x + s - 3, y + 18),
               (x + s // 2, y + s - 2), (x + 3, y + 18), (x + 3, y + 8)],
              outline=(120, 30, 40), width=2)
    d.line([x + s // 2, y + 9, x + s // 2, y + s - 7], fill=(120, 30, 40),
           width=2)


def icon_euro(d, x, y, s):
    d.ellipse([x + 2, y + 2, x + s - 2, y + s - 2], fill=(250, 200, 40),
              outline=INK)
    d.text((x + s // 2 - 6, y + 5), "\u20ac", font=load(SANS_B, 17), fill=INK)


def icon_globe(d, x, y, s):
    d.ellipse([x + 2, y + 2, x + s - 2, y + s - 2], outline=(180, 30, 90),
              width=2)
    d.ellipse([x + s // 2 - 6, y + 2, x + s // 2 + 6, y + s - 2],
              outline=(180, 30, 90))
    d.line([x + 2, y + s // 2, x + s - 2, y + s // 2], fill=(180, 30, 90),
           width=1)


ICONS = {"derrick": icon_derrick, "dome": icon_dome, "chip": icon_chip,
         "wave": icon_wave, "cross": icon_cross, "storm": icon_storm,
         "bars": icon_bars, "shield": icon_shield, "euro": icon_euro,
         "globe": icon_globe}
HERO_SCENES = {"drone": scene_drone, "refinery": scene_refinery,
               "chart": scene_chart}

# ---------------------------------------------------------------------- map
# Dotted world map on a 64 x 15 grid; each row lists land runs (x0, x1).
LAND = [
    [(3, 13), (24, 27), (40, 61)],
    [(2, 15), (24, 28), (38, 62)],
    [(1, 16), (30, 33), (37, 62)],
    [(2, 15), (31, 35), (39, 60)],
    [(3, 14), (32, 36), (41, 58)],
    [(5, 13), (33, 37), (42, 56)],
    [(6, 12), (30, 38), (43, 55)],
    [(7, 11), (31, 37), (44, 53)],
    [(9, 11), (14, 20), (31, 36), (45, 52)],
    [(15, 21), (32, 35), (46, 50)],
    [(16, 21), (32, 34), (49, 57)],
    [(17, 20), (50, 56)],
    [(18, 19), (51, 55)],
    [(18, 19)],
    [(19, 19)],
]

# region number -> (grid x, grid y) pin position
PINS = {1: (43, 5), 2: (33, 3), 3: (51, 3), 4: (46, 7), 5: (33, 8),
        6: (8, 4), 7: (5, 3), 8: (35, 2), 9: (30, 3), 10: (54, 10)}
REGION_COLORS = {n: c for n, _, c, _, _ in REGIONS}


def draw_map(d, x, y, w, h):
    cols, rows = 64, 15
    step_x = w / cols
    step_y = h / rows
    for gy, runs in enumerate(LAND):
        for x0, x1 in runs:
            for gx in range(x0, x1 + 1):
                cx = x + gx * step_x + step_x / 2
                cy = y + gy * step_y + step_y / 2
                d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=MUTED)
    num_font = load(SANS_B, 11)
    for n, (gx, gy) in PINS.items():
        cx = x + gx * step_x + step_x / 2
        cy = y + gy * step_y + step_y / 2
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=REGION_COLORS[n],
                  outline=(255, 255, 255))
        label = str(n)
        tw = d.textlength(label, font=num_font)
        d.text((cx - tw / 2, cy - 7), label, font=num_font, fill=(255, 255, 255))


# -------------------------------------------------------------------- layout
def draw_masthead(d):
    cx = WIDTH // 2
    centre(d, cx, 8, "THE FRIDAY WORLD", load(SERIF_B, 62))
    centre(d, cx, 82, "FRIDAY 27 NOVEMBER 2026", load(SERIF_B, 27))
    centre(d, cx, 118, "THE WORLD IN ONE DAY \u2014 40 STORIES, 10 REGIONS, "
                        "13 SCENES", load(SANS_B, 13))
    d.line([MARGIN, 140, WIDTH - MARGIN, 140], fill=RULE, width=2)


def draw_stats(d):
    y = 148
    cell = (WIDTH - 2 * MARGIN) // len(STATS)
    font = load(SANS_B, 12)
    for i, item in enumerate(STATS):
        centre(d, MARGIN + cell * i + cell // 2, y, item, font)
        if i:
            d.line([MARGIN + cell * i, y - 2, MARGIN + cell * i, y + 15],
                   fill=MUTED, width=1)
    d.line([MARGIN, 168, WIDTH - MARGIN, 168], fill=RULE, width=1)


def draw_timeline(d):
    y = 174
    time_font = load(SANS_B, 11)
    text_font = load(SANS, 11)
    cell = (WIDTH - 2 * MARGIN) // len(TIMELINE)
    for i, (when, what) in enumerate(TIMELINE):
        tx = MARGIN + cell * i
        d.text((tx, y), when, font=time_font, fill=RED)
        d.text((tx, y + 13), what, font=text_font, fill=INK)
    d.line([MARGIN, 200, WIDTH - MARGIN, 200], fill=RULE, width=1)


def draw_heroes(d):
    y = 208
    gap = 8
    panel_w = (WIDTH - 2 * MARGIN - gap * 2) // 3
    scene_h = 96
    head_font = load(SERIF_B, 19)
    sub_font = load(SERIF, 12)
    kick_font = load(SANS_B, 11)
    tag_font = load(SANS_B, 10)
    src_font = load(SANS, 10)
    for i, hero in enumerate(HEROES):
        px = MARGIN + i * (panel_w + gap)
        d.rectangle([px, y, px + panel_w, y + scene_h], outline=INK, width=1)
        HERO_SCENES[hero["scene"]](d, px + 1, y + 1, panel_w - 2, scene_h - 2)
        ky = y + scene_h + 6
        d.text((px, ky), hero["kicker"], font=kick_font, fill=RED)
        lines = wrap_text(d, hero["headline"], head_font, panel_w, 3)
        hy = ky + 16
        for line in lines:
            d.text((px, hy), line, font=head_font, fill=INK)
            hy += 25
        sub_lines = wrap_text(d, hero["sub"], sub_font, panel_w, 2)
        sy = hy + 2
        for line in sub_lines:
            d.text((px, sy), line, font=sub_font, fill=INK)
            sy += 15
        ty = sy + 3
        tag_w = tag_pill(d, px, ty, hero["tag"], tag_font)
        right_text(d, px + panel_w, ty + 2, "Source: " + hero["source"],
                   src_font, fill=MUTED)


def draw_regions(d):
    top = 520
    row_h = 80
    col_w = (WIDTH - 2 * MARGIN - 12) // 2
    name_font = load(SANS_B, 13)
    story_font = load(SERIF, 12)
    for idx, (num, name, colour, icon, stories) in enumerate(REGIONS):
        col = idx % 2
        row = idx // 2
        x = MARGIN + col * (col_w + 12)
        y = top + row * row_h
        # number badge + region name + rule
        d.ellipse([x, y, x + 20, y + 20], fill=colour)
        label = str(num)
        tw = d.textlength(label, font=load(SANS_B, 11))
        d.text((x + 10 - tw / 2, y + 4), label, font=load(SANS_B, 11),
               fill=(255, 255, 255))
        d.text((x + 26, y + 2), name, font=name_font, fill=colour)
        d.line([x, y + 24, x + col_w, y + 24], fill=colour, width=1)
        # small scene icon at the left, stories to its right
        ICONS[icon](d, x + 2, y + 30, 34)
        tx = x + 44
        tw_text = col_w - 44
        sy = y + 28
        for story in stories:
            lines = wrap_text(d, story, story_font, tw_text, 1)
            d.text((tx, sy), lines[0], font=story_font, fill=INK)
            sy += 13


def draw_bottom(d):
    y = 926
    also_font = load(SANS, 11)
    for line in wrap_text(d, ALSO_TODAY, also_font, WIDTH - 2 * MARGIN, 2):
        d.text((MARGIN, y), line, font=also_font, fill=INK)
        y += 13
    y = 956
    d.rectangle([MARGIN, y, WIDTH - MARGIN, y + 32], outline=RED, width=2)
    check_font = load(SANS_B, 10)
    cy = y + 4
    for line in wrap_text(d, DATE_CHECK, check_font, WIDTH - 2 * MARGIN - 16, 2):
        d.text((MARGIN + 8, cy), line, font=check_font, fill=RED)
        cy += 13
    foot_font = load(SANS, 9)
    centre(d, WIDTH // 2, 994, FOOTER, foot_font, fill=MUTED)


def main():
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_stats(d)
    draw_timeline(d)
    draw_heroes(d)
    draw_map(d, MARGIN, 436, WIDTH - 2 * MARGIN, 76)
    draw_regions(d)
    draw_bottom(d)
    out = os.environ.get("NEWS_OUT", "entry.png")
    img.save(out, "PNG", optimize=True)


if __name__ == "__main__":
    main()
