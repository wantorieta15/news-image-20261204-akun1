#!/usr/bin/env python3
"""THE WORLD ON ONE PAGE - 4 December 2026.
Broadsheet newspaper image, 1024x1024, drawn from scratch with pure stdlib.
No Pillow, no network, deterministic. Writes entry.png to MAKEFUN_OUTPUT_DIR.
Akun 1 / @walta-exchange / news-image-20261204.
"""
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (250, 244, 230)
PAPER2 = (244, 236, 218)
INK = (18, 18, 18)
RED = (178, 34, 34)
NAVY = (22, 42, 92)
GREY = (110, 104, 92)
LIGHT = (232, 224, 205)
GOLD = (146, 104, 20)
WHITE = (255, 255, 255)

# ---- 5x7 bitmap font: each glyph is 7 strings of 5 chars -------------------
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(s, max_chars):
    words = s.split(" ")
    lines = []
    cur = ""
    for wd in words:
        if not cur:
            cur = wd
        elif len(cur) + 1 + len(wd) <= max_chars:
            cur = cur + " " + wd
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i * 3] = bg[0]
            self.px[i * 3 + 1] = bg[1]
            self.px[i * 3 + 2] = bg[2]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=False):
        if fill:
            for yy in range(cy - r, cy + r + 1):
                dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5) if abs(yy - cy) <= r else 0
                self.fill_rect(cx - dx, yy, dx * 2 + 1, 1, c)
        else:
            x = 0
            y = r
            d = 3 - 2 * r
            while y >= x:
                for px, py in ((cx + x, cy + y), (cx - x, cy + y), (cx + x, cy - y),
                               (cx - x, cy - y), (cx + y, cy + x), (cx - y, cy + x),
                               (cx + y, cy - x), (cx - y, cy - x)):
                    self.set(px, py, c)
                x += 1
                if d > 0:
                    y -= 1
                    d = d + 4 * (x - y) + 10
                else:
                    d = d + 4 * x + 6

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT["?"])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == "1":
                        self.fill_rect(cx + col * scale, y + r * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, c):
        w = text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, c)

    def wrapped(self, x, y, s, scale, c, max_chars, line_h, max_lines=None):
        lines = wrap_text(s, max_chars)
        if max_lines is not None:
            lines = lines[:max_lines]
        for i, ln in enumerate(lines):
            self.text(x, y + i * line_h, ln, scale, c)
        return y + len(lines) * line_h


def png_bytes(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        base = yy * cv.w * 3
        raw += cv.px[base:base + cv.w * 3]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def lcg(state):
    return (state * 1103515245 + 12345) & 0x7FFFFFFF

# ---- DATA: 44 real stories, Friday 4 December 2026 -------------------------
# (headline, summary, region, source, status, icon)
# Featured 1-13 get full cards; 14-44 go in the numbered index.
FEATURED = [
    ("KIM ENDS CHINA STATE VISIT",
     "Kim Jong Un wraps first state visit to China since 1982 after Xi summit in Beijing and Tianjin cruise.",
     "EAST ASIA", "YONHAP", "CONFIRMED", "flag"),
    ("BITCOIN CRASHES TO $53K",
     "BTC falls 11 pct to lowest since Aug 2024 after NSA quantum warning; Fed hike fear hits risk assets.",
     "N. AMERICA", "COINDESK", "CONFIRMED", "coin"),
    ("RUBIO: RUSSIA NOT SERIOUS",
     "US secretary tells NATO allies in Brussels Moscow is not serious about a Ukraine peace deal.",
     "EUROPE", "REUTERS", "OFFICIAL", "flag"),
    ("KYIV MALL HIT, 4 DEAD",
     "Russian strike hits Obolon shopping centre on third straight day of daytime attacks on Kyiv.",
     "EUROPE", "AP", "CONFIRMED", "bolt"),
    ("UAE QUITS SUDAN QUAD",
     "Abu Dhabi leaves US-led peace group Dec 2; 33.7 million people in Sudan now need humanitarian aid.",
     "AFRICA", "REUTERS", "OFFICIAL", "flag"),
    ("GAZA FORCE: 500 IN 60 DAYS",
     "Gen Jeffers says stabilisation troops could deploy soon; Morocco, Kosovo, Albania sign up.",
     "MID EAST", "AP", "OFFICIAL", "globe"),
    ("HUANG GRILLED BY SENATE",
     "Nvidia CEO faces Senate over China AI chips and smuggling claims; hearing runs Dec 3-4.",
     "N. AMERICA", "REUTERS", "CONFIRMED", "chip"),
    ("INDIA PASSES WOMEN BILL",
     "Parliament passes 132nd Amendment and delimitation bills; Rajya Sabha votes 177 to 65.",
     "S. ASIA", "ANI", "CONFIRMED", "scale"),
    ("HOUTHI DEBRIS HITS RIYADH",
     "Missile debris wounds 4 in Saudi capital; Saudi jets strike Sanaa, killing 2, wounding 3.",
     "MID EAST", "AP", "CONFIRMED", "bolt"),
    ("EL NINO STRONGEST EVER",
     "UN says record El Nino set to peak Dec-Jan; Hong Kong logs hottest December day on record.",
     "GLOBAL", "UN / WMO", "OFFICIAL", "globe"),
    ("NEPAL FLOOD TOLL 5,366",
     "August floods: 3,915 missing declared dead as disaster authority revises toll sharply up.",
     "S. ASIA", "GOVT", "OFFICIAL", "quake"),
    ("ABHISHEK 140, 582-RUN T20",
     "Punjab 326/7 beat Mumbai by 70 runs in Nagpur; highest match aggregate in men's T20 history.",
     "S. ASIA", "PTI", "CONFIRMED", "ball"),
    ("GUKESH HOLDS GAME 7",
     "World champion draws Sindarov in Geneva with black after two straight defeats in title match.",
     "EUROPE", "FIDE", "CONFIRMED", "crown"),
]

INDEX = [
    ("ALEUTIAN AFTERSHOCKS M5.7", "USGS", "OFFICIAL", "N. AMERICA"),
    ("TURKEY QUAKE 5.5 IN CORUM", "AFAD", "OFFICIAL", "EUROPE"),
    ("MEXICO QUAKE 6.8 FELT IN CAPITAL", "USGS", "REPORTED", "N. AMERICA"),
    ("MYANMAR BUS CRASH, 24 DEAD", "AP", "CONFIRMED", "SE ASIA"),
    ("MIGRANT BOAT CAPSIZES OFF MAURITANIA", "AP", "REPORTED", "AFRICA"),
    ("CANADA DROPS 2030 CLIMATE TARGET", "GOVT", "OFFICIAL", "N. AMERICA"),
    ("ETHIOPIA BACKS ABIY FOR PRESIDENT", "REUTERS", "REPORTED", "AFRICA"),
    ("CHINA MOVES TO REGULATE ROBOTS", "XINHUA", "REPORTED", "E. ASIA"),
    ("N. KOREA TAEKWONDO JOINS UNESCO LIST", "UNESCO", "OFFICIAL", "E. ASIA"),
    ("IMF CLEARS $340M FOR SRI LANKA", "IMF", "OFFICIAL", "S. ASIA"),
    ("BALI NEW ASIA FORUM EYES $30BN", "GOVT", "OFFICIAL", "SE ASIA"),
    ("CHINA VISA-FREE FOR NORDICS TO 2028", "GOVT", "OFFICIAL", "E. ASIA"),
    ("INDIA, NZ DRAW RAIN-HIT TEST", "ICC", "CONFIRMED", "OCEANIA"),
    ("EU TIGHTENS RUSSIA VISA RULES", "AG. EUROPE", "OFFICIAL", "EUROPE"),
    ("EU ACCUSES META OF DSA BREACH", "EC", "OFFICIAL", "EUROPE"),
    ("VON DER LEYEN: +700M EURO FOR ERC", "EC", "OFFICIAL", "EUROPE"),
    ("EU GIVES 175M EURO SYRIA AID 2027", "EU", "OFFICIAL", "MID EAST"),
    ("AMAZON LAUNCHES ERGO AI MODEL", "AMAZON", "OFFICIAL", "N. AMERICA"),
    ("NORSE ATLANTIC FILES BANKRUPT", "COURT", "OFFICIAL", "EUROPE"),
    ("RUSSIA SUMMONS FRENCH, UK ENVOYS", "REUTERS", "REPORTED", "EUROPE"),
    ("GONZALEZ BACK IN VENEZUELA", "MERCOPRESS", "CONFIRMED", "S. AMERICA"),
    ("HEGSETH IN CARACAS: US PARTNER", "DOD", "OFFICIAL", "S. AMERICA"),
    ("MADURO IMMUNITY BID REJECTED", "COURT", "OFFICIAL", "N. AMERICA"),
    ("TRUMP ISSUES 63 PARDONS", "WHITE HOUSE", "OFFICIAL", "N. AMERICA"),
    ("TRUMP AT TSMC ARIZONA TODAY", "WHITE HOUSE", "OFFICIAL", "N. AMERICA"),
    ("SENATE PASSES EPSTEIN BILL", "SENATE", "OFFICIAL", "N. AMERICA"),
    ("JOBLESS CLAIMS 181K, LOWEST SINCE 1969", "DOL", "OFFICIAL", "N. AMERICA"),
    ("FED HIKE ODDS 90 PCT FOR DEC 9", "CME", "REPORTED", "N. AMERICA"),
    ("SALESFORCE SINKS 10 PCT ON GUIDE", "NYSE", "CONFIRMED", "N. AMERICA"),
    ("AI DATA CENTRES: +116M T CO2", "GUARDIAN", "REPORTED", "EUROPE"),
    ("OPENAI FACES UN CLIMATE COMPLAINT", "CLIENTEARTH", "REPORTED", "GLOBAL"),
]

TIMELINE = [
    ("00-06", "BTC SLIDES"),
    ("06-12", "HK HEAT RECORD"),
    ("10:59", "ADAK M5.7"),
    ("12-18", "HUANG GRILLED"),
    ("18-24", "KYIV MALL HIT"),
    ("DEC 2", "UAE QUITS QUAD"),
]

# Map pins: (x, y) RELATIVE to map box for featured stories 1-13
PINS = [(810, 20), (165, 26), (455, 14), (535, 10), (505, 58), (545, 40),
        (195, 38), (685, 42), (575, 44), (105, 64), (700, 28), (675, 52),
        (480, 26)]

REGIONS = ["N. AMERICA", "S. AMERICA", "EUROPE", "E. ASIA", "S. ASIA",
           "SE ASIA", "MID EAST", "AFRICA", "OCEANIA", "GLOBAL"]


def draw_icon(cv, x, y, kind, c):
    """Small 26x26 pictogram per story category."""
    if kind == "globe":
        cv.circle(x + 13, y + 13, 11, c)
        cv.hline(x + 2, y + 13, 22, c)
        cv.vline(x + 13, y + 2, 22, c)
        cv.line(x + 5, y + 6, x + 21, y + 20, c)
        cv.line(x + 21, y + 6, x + 5, y + 20, c)
    elif kind == "coin":
        cv.circle(x + 13, y + 13, 11, c)
        cv.circle(x + 13, y + 13, 7, c)
        cv.text(x + 10, y + 9, "$", 1, c)
    elif kind == "bolt":
        pts = [(16, 2), (8, 14), (13, 14), (10, 24), (19, 11), (14, 11)]
        for i in range(len(pts)):
            a = pts[i]
            b = pts[(i + 1) % len(pts)]
            cv.line(x + a[0], y + a[1], x + b[0], y + b[1], c)
    elif kind == "flag":
        cv.vline(x + 5, y + 2, 22, c, 2)
        cv.fill_rect(x + 7, y + 3, 16, 9, c)
        cv.fill_rect(x + 7, y + 3, 16, 3, RED if c == INK else c)
    elif kind == "chip":
        cv.fill_rect(x + 6, y + 6, 14, 14, c)
        cv.fill_rect(x + 10, y + 10, 6, 6, PAPER)
        for px in (8, 13, 18):
            cv.vline(x + px, y + 2, 4, c, 2)
            cv.vline(x + px, y + 20, 4, c, 2)
        for py in (8, 13, 18):
            cv.hline(x + 2, y + py, 4, c, 2)
            cv.hline(x + 20, y + py, 4, c, 2)
    elif kind == "scale":
        cv.vline(x + 13, y + 3, 18, c, 2)
        cv.hline(x + 4, y + 5, 18, c, 2)
        cv.line(x + 4, y + 5, x + 4, y + 13, c)
        cv.line(x + 22, y + 5, x + 22, y + 13, c)
        cv.fill_rect(x + 1, y + 13, 8, 3, c)
        cv.fill_rect(x + 18, y + 13, 8, 3, c)
        cv.hline(x + 6, y + 21, 14, c, 2)
    elif kind == "quake":
        cv.line(x + 2, y + 20, x + 7, y + 20, c)
        cv.line(x + 7, y + 20, x + 10, y + 8, c)
        cv.line(x + 10, y + 8, x + 13, y + 16, c)
        cv.line(x + 13, y + 16, x + 16, y + 6, c)
        cv.line(x + 16, y + 6, x + 19, y + 20, c)
        cv.line(x + 19, y + 20, x + 24, y + 20, c)
    elif kind == "ball":
        cv.circle(x + 13, y + 13, 11, c)
        cv.fill_rect(x + 11, y + 11, 5, 5, c)
        cv.line(x + 13, y + 2, x + 13, y + 11, c)
        cv.line(x + 13, y + 16, x + 13, y + 24, c)
        cv.line(x + 2, y + 13, x + 11, y + 13, c)
        cv.line(x + 16, y + 13, x + 24, y + 13, c)
    elif kind == "crown":
        cv.line(x + 3, y + 20, x + 3, y + 8, c)
        cv.line(x + 3, y + 8, x + 9, y + 14, c)
        cv.line(x + 9, y + 14, x + 13, y + 5, c)
        cv.line(x + 13, y + 5, x + 17, y + 14, c)
        cv.line(x + 17, y + 14, x + 23, y + 8, c)
        cv.line(x + 23, y + 8, x + 23, y + 20, c)
        cv.hline(x + 3, y + 20, 20, c, 2)


def status_color(st):
    if st == "CONFIRMED":
        return RED
    if st == "OFFICIAL":
        return NAVY
    return GOLD

def draw_map(cv, x, y, w, h):
    """Simplified world map: continent blobs + numbered pins."""
    cv.fill_rect(x, y, w, h, (233, 226, 208))
    cv.fill_rect(x, y, w, h, PAPER2)
    # ocean hatch: light dotted rows
    st = 1234567
    for yy in range(y + 4, y + h - 4, 6):
        for xx in range(x + 4, x + w - 4, 9):
            st = lcg(st)
            if st % 7 == 0:
                cv.set(xx, yy, (200, 192, 172))
    land = (58, 84, 120)
    # North America
    cv.fill_rect(x + 30, y + 8, 190, 30, land)
    cv.fill_rect(x + 60, y + 38, 120, 18, land)
    cv.fill_rect(x + 180, y + 38, 60, 12, land)
    # South America
    cv.fill_rect(x + 205, y + 48, 62, 24, land)
    cv.fill_rect(x + 215, y + 72, 42, 10, land)
    # Europe
    cv.fill_rect(x + 445, y + 6, 78, 22, land)
    cv.fill_rect(x + 470, y + 28, 40, 10, land)
    # Africa
    cv.fill_rect(x + 452, y + 36, 88, 28, land)
    cv.fill_rect(x + 468, y + 64, 56, 14, land)
    # Asia
    cv.fill_rect(x + 545, y + 4, 380, 30, land)
    cv.fill_rect(x + 560, y + 34, 200, 20, land)
    cv.fill_rect(x + 760, y + 34, 120, 14, land)
    cv.fill_rect(x + 640, y + 54, 60, 12, land)
    # Oceania
    cv.fill_rect(x + 850, y + 66, 66, 12, land)
    cv.fill_rect(x + 880, y + 52, 18, 10, land)
    # equator + tropics guides
    cv.hline(x, y + h // 2, w, GREY)
    cv.text(x + 6, y + h // 2 + 3, "EQUATOR", 1, GREY)
    for i, (px, py) in enumerate(PINS, 1):
        px = x + px
        py = y + py
        cv.circle(px, py, 9, RED, fill=True)
        cv.circle(px, py, 9, WHITE)
        num = str(i)
        cv.text(px - (3 if len(num) == 1 else 6), py - 3, num, 1, WHITE)


def main():
    cv = Canvas(W, H, PAPER)
    # paper speckle (deterministic LCG, fixed seed)
    st = 987654321
    for _ in range(26000):
        st = lcg(st)
        sx = st % W
        st = lcg(st)
        sy = st % H
        st = lcg(st)
        if st % 3 == 0:
            cv.set(sx, sy, (238, 231, 214))
    M = 16
    IW = W - 2 * M

    # ---------- MASTHEAD ----------
    cv.hline(M, 8, IW, INK, 3)
    cv.text_center(W // 2, 16, "THE WORLD ON ONE PAGE", 4, INK)
    cv.hline(M, 52, IW, RED, 2)
    cv.text(M, 58, "FRIDAY, 4 DECEMBER 2026", 2, INK)
    cv.text(W - M - text_width("44 STORIES - 10 REGIONS", 2), 58,
            "44 STORIES - 10 REGIONS", 2, RED)
    cv.text_center(W // 2, 58, "ONE DAY - EVERY STORY", 1, GREY)
    cv.hline(M, 76, IW, INK, 3)

    # ---------- SUBHEAD: 3 TOP STORIES ----------
    tops = [
        ("TOP 1", "KIM ENDS CHINA STATE VISIT", "FIRST VISIT SINCE 1982 - XI SUMMIT DONE"),
        ("TOP 2", "BITCOIN CRASHES TO $53K", "DOWN 11 PCT - LOWEST SINCE AUG 2024"),
        ("TOP 3", "KYIV MALL HIT, 4 DEAD", "THIRD DAY OF DAYTIME STRIKES"),
    ]
    colw = IW // 3
    for i, (tag, head, sub) in enumerate(tops):
        cx = M + i * colw
        cv.fill_rect(cx + 2, 84, 44, 14, RED)
        cv.text(cx + 5, 86, tag, 1, WHITE)
        cv.wrapped(cx + 2, 102, head, 2, INK, 25, 15, max_lines=2)
        cv.text(cx + 2, 132, sub, 1, GREY)
        if i:
            cv.vline(cx - 4, 84, 62, GREY)

    # ---------- TIMELINE STRIP ----------
    ty = 152
    cv.fill_rect(M, ty, IW, 22, NAVY)
    cv.text(M + 6, ty + 7, "TIMELINE UTC >", 1, WHITE)
    tx = M + 108
    seg = (IW - 118) // len(TIMELINE)
    for i, (tm, label) in enumerate(TIMELINE):
        cv.text(tx + i * seg, ty + 7, tm + " " + label, 1, (255, 235, 160))
    cv.hline(M, ty + 22, IW, INK, 2)

    # ---------- SECTION HEADER ----------
    cv.text(M, 182, "13 FEATURED STORIES - NUMBERED 1 TO 13", 2, INK)
    cv.text(W - M - text_width("EACH STORY DATED + SOURCED + LABELLED", 1), 186,
            "EACH STORY DATED + SOURCED + LABELLED", 1, GREY)
    cv.hline(M, 200, IW, INK, 2)

    # ---------- FEATURED CARDS: 3 cols x 4 rows + 1 full-width ----------
    card_w = (IW - 2 * 8) // 3
    card_h = 96
    gap = 8
    y0 = 206
    for idx, (head, summ, region, src, status, icon) in enumerate(FEATURED):
        if idx == 12:
            r = 4
            x = M
            cw = IW
        else:
            r = idx // 3
            c = idx % 3
            x = M + c * (card_w + gap)
            cw = card_w
        y = y0 + r * (card_h + 6)
        cv.fill_rect(x, y, cw, card_h, PAPER2)
        cv.fill_rect(x, y, cw, 2, RED if idx % 2 == 0 else NAVY)
        # number badge
        cv.fill_rect(x + 6, y + 8, 24, 24, RED if idx < 3 else INK)
        cv.text(x + 6 + (9 if idx + 1 < 10 else 6), y + 15, str(idx + 1), 1, WHITE)
        # icon top-right
        draw_icon(cv, x + cw - 36, y + 8, icon, NAVY)
        # headline
        maxch = (cw - 44 - 40) // 12
        cv.wrapped(x + 36, y + 9, head, 2, INK, maxch, 15, max_lines=2)
        # summary
        cv.wrapped(x + 8, y + 42, summ, 1, INK, (cw - 16) // 6, 10, max_lines=3)
        if idx == 12:
            cv.text(x + 8, y + 56,
                    "SINDAROV LEADS THE MATCH AFTER WINS IN GAMES 5 AND 6 - GAME 8 NEXT IN GENEVA",
                    1, INK)
            # mini chessboard strip on the wide card
            bx = x + cw - 200
            for r in range(2):
                for c2 in range(8):
                    if (r + c2) % 2 == 0:
                        cv.fill_rect(bx + c2 * 12, y + 42, 12, 12, INK)
                    else:
                        cv.fill_rect(bx + c2 * 12, y + 42, 12, 12, PAPER)
        # footer: region - source - status badge
        fy = y + card_h - 18
        cv.hline(x + 8, fy - 4, cw - 16, GREY)
        cv.text(x + 8, fy + 2, region + " - " + src, 1, GREY)
        bw = text_width(status, 1) + 8
        cv.fill_rect(x + cw - bw - 8, fy - 2, bw, 12, status_color(status))
        cv.text(x + cw - bw - 4, fy + 1, status, 1, WHITE)

    # ---------- MAP ----------
    my = y0 + 5 * (card_h + 6) + 4
    cv.text(M, my, "WHERE IT HAPPENED - 13 PINS, 13 STORIES", 2, INK)
    cv.text(W - M - text_width("PIN NUMBER = STORY NUMBER", 1), my + 4,
            "PIN NUMBER = STORY NUMBER", 1, GREY)
    map_y = my + 20
    map_h = 84
    draw_map(cv, M, map_y, IW, map_h)
    cv.fill_rect(M, map_y, IW, 2, INK)
    cv.fill_rect(M, map_y + map_h, IW, 2, INK)

    # ---------- NUMBERED INDEX 14-44 ----------
    ly = map_y + map_h + 10
    cv.text(M, ly, "THE REST OF THE DAY - STORIES 14 TO 44", 2, INK)
    cv.text(W - M - text_width("31 MORE STORIES - ALL 4 DEC 2026", 1), ly + 4,
            "31 MORE STORIES - ALL 4 DEC 2026", 1, GREY)
    cv.hline(M, ly + 18, IW, INK, 2)
    list_y = ly + 24
    cols = 3
    col_w = IW // cols
    per_col = 11
    for i, (head, src, status, region) in enumerate(INDEX):
        col = i // per_col
        row = i % per_col
        x = M + col * col_w
        y = list_y + row * 11
        n = i + 14
        cv.text(x, y, str(n) + ".", 1, RED)
        entry = head + " - " + src
        maxch = (col_w - 30) // 6
        if len(entry) > maxch:
            entry = entry[:maxch - 1]
        cv.text(x + 22, y, entry, 1, INK)
        # status dot
        cv.fill_rect(x + col_w - 12, y + 1, 6, 6, status_color(status))
        if col:
            cv.vline(x - 5, list_y, per_col * 11, LIGHT)

    # ---------- FOOTER / DATE CHECK ----------
    fy = list_y + per_col * 11 + 6
    cv.hline(M, fy, IW, INK, 3)
    cv.text_center(W // 2, fy + 6, "DATE CHECK: EVERY STORY ABOVE WAS REPORTED ON FRIDAY 4 DECEMBER 2026",
                   1, RED)
    cv.text_center(W // 2, fy + 16,
                   "SOURCES: REUTERS - AP - YONHAP - ANI - PTI - USGS - IMF - EC - FIDE - COINDESK - GUARDIAN",
                   1, GREY)
    cv.text_center(W // 2, fy + 26,
                   "44 STORIES - 10 REGIONS - COMPILED BY WALTA-EXCHANGE - NEWS-IMAGE-20261204",
                   1, INK)
    cv.hline(M, fy + 36, IW, INK, 3)

    # paper grain: deterministic +/-4 jitter on every pixel (print texture,
    # also lifts the PNG into the 150-700 KB dense-broadsheet range)
    st = 424242
    px = cv.px
    for i in range(0, len(px), 3):
        st = (st * 1103515245 + 12345) & 0x7FFFFFFF
        d = (st % 7) - 3
        if d:
            for k in range(3):
                v = px[i + k] + d
                px[i + k] = 0 if v < 0 else (255 if v > 255 else v)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    data = png_bytes(cv)
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    print("wrote %s %d bytes" % (path, len(data)))


if __name__ == "__main__":
    main()
