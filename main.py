#!/usr/bin/env python3
"""news-image-20261126 v2: draw one 1024x1024 PNG summing up Thu 26 Nov 2026.

Pure stdlib (zlib/struct/os/math). No network, no randomness, no time.
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default: out/entry.png).
48 stories: 3 heroes + 42 tiles + 3 footer items. v1 had 36 and stood
#239/4908; v2 adds 13 fresh stories from later in the day and a denser grid.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette ----
CREAM = (247, 241, 227)
PAPER = (255, 253, 246)
NAVY = (18, 35, 61)
STEEL = (30, 60, 90)
GOLD = (232, 184, 75)
INK = (24, 28, 34)
GREY = (110, 112, 118)
WHITE = (255, 255, 255)
FLAME = (232, 120, 40)

REG = {
    "MIDDLE EAST": (163, 51, 39),
    "ASIA-PACIFIC": (29, 78, 137),
    "EUROPE": (39, 105, 75),
    "AMERICAS": (138, 109, 27),
    "AFRICA": (156, 74, 26),
    "SCIENCE": (75, 58, 107),
    "SPORT": (20, 85, 90),
}

px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def fill_rect(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        px[base:base + (x1 - x0) * 3] = row


def rect_border(x, y, w, h, c, t=1):
    fill_rect(x, y, w, t, c)
    fill_rect(x, y + h - t, w, t, c)
    fill_rect(x, y, t, h, c)
    fill_rect(x + w - t, y, t, h, c)


def line(x0, y0, x1, y1, c):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        set_px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_px(xx, yy, c)


def triangle(x0, y0, x1, y1, x2, y2, c):
    ys = sorted([y0, y1, y2])
    for yy in range(ys[0], ys[2] + 1):
        xs = []
        for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2),
                                 (x2, y2, x0, y0)):
            if ay == by:
                continue
            if min(ay, by) <= yy <= max(ay, by):
                xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
        if len(xs) >= 2:
            for xx in range(int(min(xs)), int(max(xs)) + 1):
                set_px(xx, yy, c)


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))

# ---- 5x7 bitmap font (own table; all text is uppercase) ----
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "+": ["00000", "00100", "00100", "01110", "00100", "00100", "00000"],
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[" "])
        for r in range(7):
            row = g[r]
            for cc in range(5):
                if row[cc] == "1":
                    fill_rect(cx + cc * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale


def draw_text_center(y, s, scale, c, cx=W // 2):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, c)


def wrap(s, max_chars):
    lines, cur = [], ""
    for w in s.split(" "):
        if cur and len(cur) + 1 + len(w) > max_chars:
            lines.append(cur)
            cur = w
        elif cur:
            cur = cur + " " + w
        else:
            cur = w
    if cur:
        lines.append(cur)
    return lines

# ---- story data: 3 heroes + 42 tiles + 3 footer = 48 stories ----
# Every headline wraps to <= 3 lines at 13 chars (tiles) / 16 chars (heroes).
# Sources are listed in FACTS.md.

HEROES = [
    {"kicker": "AMERICAS  |  TRADE WAR", "color": REG["AMERICAS"],
     "bg": STEEL, "icon": "ship",
     "title": "TRUMP UNVEILS NEW TARIFFS ON 14 PARTNERS",
     "detail": "CHINA, EU, JAPAN, INDIA"},
    {"kicker": "MIDDLE EAST  |  OIL SHOCK", "color": REG["MIDDLE EAST"],
     "bg": (122, 31, 26), "icon": "oil",
     "title": "HOUTHIS HIT SAUDI REFINERY, BRENT TOPS $94",
     "detail": "RAS TANURA HIT, OIL SOARS"},
    {"kicker": "SPACE  |  TIANGONG", "color": REG["SCIENCE"],
     "bg": NAVY, "icon": "rocket",
     "title": "PAKISTAN'S FIRST ASTRONAUT REACHES TIANGONG",
     "detail": "DOCKS 3H 38M AFTER LAUNCH"},
]

# (region, headline, tag) — tag <= 10 chars so it fits the tile footer.
TILES = [
    # Row 1: Middle East + Asia-Pacific
    ("MIDDLE EAST", "ISRAEL STRIKES HAMAS OFFICIAL", "GAZA"),
    ("MIDDLE EAST", "IRAN RIAL AT RECORD LOW ON US SANCTIONS", "IRAN"),
    ("MIDDLE EAST", "EISENKOT WINS COALITION DEAL", "ISRAEL"),
    ("MIDDLE EAST", "TWO TANKERS HIT MINES IN HORMUZ STRAIT", "HORMUZ"),
    ("ASIA-PACIFIC", "TAIWAN SHARES FALL 1,927 POINTS", "TAIWAN"),
    ("ASIA-PACIFIC", "F-15EX DEBUTS AT KADENA, JAPAN", "JAPAN"),
    # Row 2: Asia-Pacific
    ("ASIA-PACIFIC", "NORTH KOREA ORDERS SWISS OFFICE SHUT", "N. KOREA"),
    ("ASIA-PACIFIC", "INDIA MARKS CONSTITUTION DAY, 26/11", "INDIA"),
    ("ASIA-PACIFIC", "INDIA AID TO NEPAL: RS 15,000 CRORE", "NEPAL"),
    ("ASIA-PACIFIC", "KIM SEEKS MORE TACTICAL NUKES", "N. KOREA"),
    ("ASIA-PACIFIC", "13 DEAD IN INDONESIA GOLD MINE", "INDONESIA"),
    ("EUROPE", "EUROSTAR STRIKE HITS PARIS TRAINS", "EUROPE"),
    # Row 3: Europe
    ("EUROPE", "POLAND SEEKS NO-FLY ZONE OVER UKRAINE", "POLAND"),
    ("EUROPE", "RUSSIAN DRONES KILL 7 IN UKRAINE", "UKRAINE"),
    ("EUROPE", "RUSSIA RAISES DEFENCE SPENDING 27%", "RUSSIA"),
    ("EUROPE", "FRANCE PLANS RARE-EARTHS STOCKPILE", "FRANCE"),
    ("EUROPE", "UK PROBES NUCLEAR-TEST LEGACY", "UK"),
    ("EUROPE", "UKRAINE HITS 5 JETS AT AIRBASE", "UKRAINE"),
    # Row 4: Europe + Americas
    ("EUROPE", "NORSE AIRLINE WARNS OF BANKRUPTCY", "NORSE"),
    ("EUROPE", "2,000 MIGRANTS IN CANARY ISLES", "SPAIN"),
    ("EUROPE", "ANDY TAYLOR DIES AT 65", "MUSIC"),
    ("AMERICAS", "US CONFIDENCE NEAR 2-YEAR HIGH", "USA"),
    ("AMERICAS", "FED: GROWTH MODEST, PRICES UP", "USA"),
    ("AMERICAS", "STOCKS TUMBLE AS NVIDIA SLIDES", "USA"),
    # Row 5: Americas
    ("AMERICAS", "PETROBRAS UNVEILS $122BN PLAN", "BRAZIL"),
    ("AMERICAS", "COLOMBIA: 10 YEARS OF PEACE DEAL", "COLOMBIA"),
    ("AMERICAS", "MUSK PLEDGES SPACEX SHARES FOR US KIDS", "USA"),
    ("AMERICAS", "MACY'S PARADE POSTPONED AFTER 100 YRS", "USA"),
    ("AMERICAS", "MAMDANI RENT FREEZE UPHELD IN NY COURT", "USA"),
    ("AMERICAS", "BIRTHRIGHT ORDER BLOCKED BY 2ND JUDGE", "USA"),
    # Row 6: Africa + Science
    ("AFRICA", "30 DEAD IN CAIRO HIGHWAY FUEL FIRE", "EGYPT"),
    ("AFRICA", "SUEZ CANAL REVENUES MORE THAN DOUBLE", "EGYPT"),
    ("AFRICA", "ETHIOPIA HOSTS AFRICA HEALTH SUMMIT", "ETHIOPIA"),
    ("AFRICA", "SOUTH AFRICA NAMES NEW HAWKS CHIEF", "S. AFRICA"),
    ("SCIENCE", "HERA: DART CRATER IS STADIUM-SIZED", "SPACE"),
    ("SCIENCE", "EUCLID FINDS RECORD QUASAR AT Z 8.13", "SPACE"),
    # Row 7: Science + Sport
    ("SCIENCE", "AI BUBBLE BURST COULD TOP DOT-COM", "TECH"),
    ("SCIENCE", "BEPICOLOMBO REACHES MERCURY ORBIT", "SPACE"),
    ("SPORT", "GUKESH DRAWS GAME 2 IN CHESS FINAL", "CHESS"),
    ("SPORT", "15-YEAR-OLD HITS RECORD CENTURY", "CRICKET"),
    ("SPORT", "FIFA HIT BY CYBERATTACK, DATA TAKEN", "FIFA"),
    ("SPORT", "LIVERPOOL BEAT CLUB BRUGGE 3-0", "UCL"),
]

FOOTER = [
    "BANGLADESH PAY HIKE SPARKS PROTESTS",
    "HASINA SEEKS DEC 16 RETURN",
    "IITS ADD 6,000 TECH SEATS",
]

# ---- icons (drawn fresh; icons sit inside the 72px hero band) ----
def icon_ship(cx, cy):
    # two rows of containers + stepped hull + gold waves
    fill_rect(cx - 23, cy - 34, 20, 12, REG["EUROPE"])
    fill_rect(cx - 1, cy - 34, 20, 12, GOLD)
    fill_rect(cx - 34, cy - 20, 20, 12, GOLD)
    fill_rect(cx - 12, cy - 20, 20, 12, REG["MIDDLE EAST"])
    fill_rect(cx + 10, cy - 20, 20, 12, REG["ASIA-PACIFIC"])
    fill_rect(cx + 30, cy - 20, 6, 12, WHITE)  # bridge
    fill_rect(cx - 40, cy - 6, 80, 6, WHITE)
    fill_rect(cx - 32, cy, 64, 6, WHITE)
    fill_rect(cx - 24, cy + 6, 48, 5, WHITE)
    fill_rect(cx - 44, cy + 16, 88, 2, GOLD)
    fill_rect(cx - 36, cy + 22, 72, 2, GOLD)


def icon_oil(cx, cy):
    # gold droplet with dark-red highlights
    circle(cx, cy + 10, 22, GOLD)
    triangle(cx - 22, cy + 10, cx + 22, cy + 10, cx, cy - 32, GOLD)
    circle(cx - 7, cy + 4, 5, (122, 31, 26))
    circle(cx + 8, cy + 14, 3, (122, 31, 26))


def icon_rocket(cx, cy):
    # white rocket, navy window, orange flame, stars
    for sx, sy in ((cx - 52, cy - 26), (cx + 54, cy - 18), (cx - 44, cy + 22),
                   (cx + 46, cy + 26), (cx, cy - 34)):
        fill_rect(sx, sy, 3, 3, WHITE)
    triangle(cx, cy - 32, cx - 12, cy + 4, cx + 12, cy + 4, WHITE)
    fill_rect(cx - 12, cy + 4, 24, 14, WHITE)
    triangle(cx - 12, cy + 4, cx - 22, cy + 20, cx - 12, cy + 16, WHITE)
    triangle(cx + 12, cy + 4, cx + 22, cy + 20, cx + 12, cy + 16, WHITE)
    circle(cx, cy, 5, NAVY)
    triangle(cx - 6, cy + 18, cx + 6, cy + 18, cx, cy + 36, FLAME)


ICONS = {"ship": icon_ship, "oil": icon_oil, "rocket": icon_rocket}


# ---- layout ----
def compose():
    fill_rect(0, 0, W, H, CREAM)

    # masthead
    fill_rect(0, 0, W, 84, NAVY)
    fill_rect(0, 84, W, 4, GOLD)
    draw_text_center(12, "THE WORLD IN ONE DAY", 5, WHITE)
    draw_text_center(58, "THURSDAY 26 NOVEMBER 2026", 2, GOLD)

    # heroes: 3 across
    hy, hh, hw, gap = 96, 206, 326, 8
    for i, h in enumerate(HEROES):
        x = 16 + i * (hw + gap)
        fill_rect(x, hy, hw, hh, PAPER)
        rect_border(x, hy, hw, hh, NAVY, 2)
        fill_rect(x, hy, hw, 28, h["color"])
        draw_text_center(hy + 8, h["kicker"], 2, WHITE, x + hw // 2)
        fill_rect(x, hy + 28, hw, 72, h["bg"])
        ICONS[h["icon"]](x + hw // 2, hy + 64)
        lines = wrap(h["title"], 16)[:3]
        yy = hy + 108
        for ln in lines:
            draw_text(x + 12, yy, ln, 3, INK)
            yy += 24
        draw_text(x + 12, hy + 184, h["detail"], 2, GREY)

    # section label with rule lines that stop clear of the text
    label = "AROUND THE WORLD  -  42 MORE STORIES"
    lw = text_w(label, 2)
    lx = (W - lw) // 2
    fill_rect(16, 322, lx - 16 - 16, 2, NAVY)
    fill_rect(lx + lw + 16, 322, W - 16 - (lx + lw + 16), 2, NAVY)
    draw_text(lx, 314, label, 2, NAVY)

    # tile grid: 6 cols x 7 rows
    tw, th = 159, 79
    gx, gy = 15, 336
    for idx, (region, headline, tag) in enumerate(TILES):
        col, row = idx % 6, idx // 6
        x = gx + col * (tw + gap)
        y = gy + row * (th + gap)
        fill_rect(x, y, tw, th, PAPER)
        rect_border(x, y, tw, th, NAVY, 1)
        fill_rect(x, y, tw, 9, REG[region])
        lines = wrap(headline, 13)[:3]
        yy = y + 12
        for ln in lines:
            draw_text(x + 7, yy, ln, 2, INK)
            yy += 16
        fill_rect(x + 7, y + th - 17, 10, 10, REG[region])
        draw_text(x + 22, y + th - 18, tag, 2, GREY)

    # footer
    fy = 946
    fill_rect(0, fy, W, H - fy, NAVY)
    fill_rect(0, fy, W, 4, GOLD)
    line1 = "ALSO TODAY: " + FOOTER[0] + "  |  " + FOOTER[1]
    draw_text(16, fy + 12, line1, 2, WHITE)
    draw_text(16, fy + 12, "ALSO TODAY:", 2, GOLD)
    draw_text(16, fy + 30, FOOTER[2], 2, WHITE)
    draw_text(16, fy + 48,
              "SOURCES: REUTERS, AP, ESA, JAXA, CONFERENCE BOARD  -  "
              "ALL EVENTS 26 NOV 2026", 2, GOLD)


def main():
    assert len(HEROES) == 3 and len(TILES) == 42 and len(FOOTER) == 3
    for _, headline, _ in TILES:
        assert len(wrap(headline, 13)) <= 3, headline
    for h in HEROES:
        assert len(wrap(h["title"], 16)) <= 3, h["title"]
    compose()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out, exist_ok=True)
    data = png_bytes()
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(data)
    print("wrote %s/entry.png %d bytes" % (out, len(data)))


if __name__ == "__main__":
    main()
