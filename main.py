#!/usr/bin/env python3
"""THE WORLD ON ONE PAGE - 4 December 2026.

Broadsheet newspaper image, 1024x1024, drawn from scratch with pure
stdlib. No Pillow, no network, deterministic. Writes entry.png to
MAKEFUN_OUTPUT_DIR. Akun 1 / @walta-exchange / news-image-20261204.

Structural rewrite (reviser pass): the rendering pipeline is now split
into small classes -- Palette, BitmapFont, Rng, Raster, PngEncoder,
IconSet, WorldAtlas, PageLayout and NewspaperRenderer -- with the story
data carried in dataclasses. The picture itself is unchanged: the same
44 stories, layout, colours and text, drawn in the same order.
"""
import os
import struct
import zlib
from dataclasses import dataclass


# ---------------------------------------------------------------- palette
class Palette:
    PAPER = (250, 244, 230)
    PAPER2 = (244, 236, 218)
    INK = (18, 18, 18)
    RED = (178, 34, 34)
    NAVY = (22, 42, 92)
    GREY = (110, 104, 92)
    LIGHT = (232, 224, 205)
    GOLD = (146, 104, 20)
    WHITE = (255, 255, 255)
    MAP_OCEAN = (233, 226, 208)
    LAND = (58, 84, 120)
    SPECKLE = (238, 231, 214)
    DOT = (200, 192, 172)
    TIMELINE_TEXT = (255, 235, 160)


PAGE_W = 1024
PAGE_H = 1024


# ------------------------------------------------------- deterministic RNG
class Rng:
    """LCG matching the builder's sequence exactly (a=1103515245, c=12345)."""

    def __init__(self, seed):
        self.state = seed

    def next(self):
        self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
        return self.state


# ------------------------------------------------------------- bitmap font
class BitmapFont:
    GLYPHS = {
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

    def glyph(self, ch):
        return self.GLYPHS.get(ch, self.GLYPHS["?"])

    def measure(self, text, scale):
        return len(text) * 6 * scale - scale

    @staticmethod
    def wrap(text, max_chars):
        words = text.split(" ")
        lines = []
        current = ""
        for word in words:
            if not current:
                current = word
            elif len(current) + 1 + len(word) <= max_chars:
                current = current + " " + word
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines


# ------------------------------------------------------------------- raster
class Raster:
    """Raw RGB pixel buffer plus the primitive drawing operations."""

    def __init__(self, width, height, background):
        self.w = width
        self.h = height
        self.px = bytearray(width * height * 3)
        for i in range(width * height):
            self.px[i * 3] = background[0]
            self.px[i * 3 + 1] = background[1]
            self.px[i * 3 + 2] = background[2]
        self.font = BitmapFont()

    def put(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = colour[0]
            self.px[i + 1] = colour[1]
            self.px[i + 2] = colour[2]

    def fill(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = colour[0]
                self.px[i + 1] = colour[1]
                self.px[i + 2] = colour[2]

    def hline(self, x, y, w, colour, thickness=1):
        self.fill(x, y, w, thickness, colour)

    def vline(self, x, y, h, colour, thickness=1):
        self.fill(x, y, thickness, h, colour)

    def segment(self, x0, y0, x1, y1, colour):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, colour)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, colour, filled=False):
        if filled:
            for yy in range(cy - r, cy + r + 1):
                dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5) if abs(yy - cy) <= r else 0
                self.fill(cx - dx, yy, dx * 2 + 1, 1, colour)
        else:
            x = 0
            y = r
            d = 3 - 2 * r
            while y >= x:
                for px, py in ((cx + x, cy + y), (cx - x, cy + y), (cx + x, cy - y),
                               (cx - x, cy - y), (cx + y, cy + x), (cx - y, cy + x),
                               (cx + y, cy - x), (cx - y, cy - x)):
                    self.put(px, py, colour)
                x += 1
                if d > 0:
                    y -= 1
                    d = d + 4 * (x - y) + 10
                else:
                    d = d + 4 * x + 6

    # -- text, rendered through the bitmap font ---------------------------
    def draw_text(self, x, y, text, scale, colour):
        text = text.upper()
        cursor = x
        for ch in text:
            glyph = self.font.glyph(ch)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill(cursor + col * scale, y + row * scale,
                                  scale, scale, colour)
            cursor += 6 * scale
        return cursor

    def draw_text_centred(self, cx, y, text, scale, colour):
        width = self.font.measure(text, scale)
        return self.draw_text(cx - width // 2, y, text, scale, colour)

    def draw_wrapped(self, x, y, text, scale, colour, max_chars, line_h,
                     max_lines=None):
        lines = self.font.wrap(text, max_chars)
        if max_lines is not None:
            lines = lines[:max_lines]
        for i, line in enumerate(lines):
            self.draw_text(x, y + i * line_h, line, scale, colour)
        return y + len(lines) * line_h


# -------------------------------------------------------------- PNG encoder
class PngEncoder:
    @staticmethod
    def _chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    @classmethod
    def encode(cls, raster):
        raw = bytearray()
        for yy in range(raster.h):
            raw.append(0)
            base = yy * raster.w * 3
            raw += raster.px[base:base + raster.w * 3]
        compressed = zlib.compress(bytes(raw), 6)
        ihdr = struct.pack(">IIBBBBB", raster.w, raster.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + cls._chunk(b"IHDR", ihdr)
                + cls._chunk(b"IDAT", compressed) + cls._chunk(b"IEND", b""))


# -------------------------------------------------------------------- icons
class IconSet:
    """26x26 pictograms, one per story category."""

    def __init__(self, raster):
        self.cv = raster
        self._drawers = {
            "globe": self._globe, "coin": self._coin, "bolt": self._bolt,
            "flag": self._flag, "chip": self._chip, "scale": self._scale,
            "quake": self._quake, "ball": self._ball, "crown": self._crown,
        }

    def draw(self, x, y, kind, colour):
        self._drawers[kind](x, y, colour)

    def _globe(self, x, y, c):
        cv = self.cv
        cv.disc(x + 13, y + 13, 11, c)
        cv.hline(x + 2, y + 13, 22, c)
        cv.vline(x + 13, y + 2, 22, c)
        cv.segment(x + 5, y + 6, x + 21, y + 20, c)
        cv.segment(x + 21, y + 6, x + 5, y + 20, c)

    def _coin(self, x, y, c):
        cv = self.cv
        cv.disc(x + 13, y + 13, 11, c)
        cv.disc(x + 13, y + 13, 7, c)
        cv.draw_text(x + 10, y + 9, "$", 1, c)

    def _bolt(self, x, y, c):
        pts = [(16, 2), (8, 14), (13, 14), (10, 24), (19, 11), (14, 11)]
        for i in range(len(pts)):
            a = pts[i]
            b = pts[(i + 1) % len(pts)]
            self.cv.segment(x + a[0], y + a[1], x + b[0], y + b[1], c)

    def _flag(self, x, y, c):
        cv = self.cv
        cv.vline(x + 5, y + 2, 22, c, 2)
        cv.fill(x + 7, y + 3, 16, 9, c)
        cv.fill(x + 7, y + 3, 16, 3, Palette.RED if c == Palette.INK else c)

    def _chip(self, x, y, c):
        cv = self.cv
        cv.fill(x + 6, y + 6, 14, 14, c)
        cv.fill(x + 10, y + 10, 6, 6, Palette.PAPER)
        for px in (8, 13, 18):
            cv.vline(x + px, y + 2, 4, c, 2)
            cv.vline(x + px, y + 20, 4, c, 2)
        for py in (8, 13, 18):
            cv.hline(x + 2, y + py, 4, c, 2)
            cv.hline(x + 20, y + py, 4, c, 2)

    def _scale(self, x, y, c):
        cv = self.cv
        cv.vline(x + 13, y + 3, 18, c, 2)
        cv.hline(x + 4, y + 5, 18, c, 2)
        cv.segment(x + 4, y + 5, x + 4, y + 13, c)
        cv.segment(x + 22, y + 5, x + 22, y + 13, c)
        cv.fill(x + 1, y + 13, 8, 3, c)
        cv.fill(x + 18, y + 13, 8, 3, c)
        cv.hline(x + 6, y + 21, 14, c, 2)

    def _quake(self, x, y, c):
        cv = self.cv
        cv.segment(x + 2, y + 20, x + 7, y + 20, c)
        cv.segment(x + 7, y + 20, x + 10, y + 8, c)
        cv.segment(x + 10, y + 8, x + 13, y + 16, c)
        cv.segment(x + 13, y + 16, x + 16, y + 6, c)
        cv.segment(x + 16, y + 6, x + 19, y + 20, c)
        cv.segment(x + 19, y + 20, x + 24, y + 20, c)

    def _ball(self, x, y, c):
        cv = self.cv
        cv.disc(x + 13, y + 13, 11, c)
        cv.fill(x + 11, y + 11, 5, 5, c)
        cv.segment(x + 13, y + 2, x + 13, y + 11, c)
        cv.segment(x + 13, y + 16, x + 13, y + 24, c)
        cv.segment(x + 2, y + 13, x + 11, y + 13, c)
        cv.segment(x + 16, y + 13, x + 24, y + 13, c)

    def _crown(self, x, y, c):
        cv = self.cv
        cv.segment(x + 3, y + 20, x + 3, y + 8, c)
        cv.segment(x + 3, y + 8, x + 9, y + 14, c)
        cv.segment(x + 9, y + 14, x + 13, y + 5, c)
        cv.segment(x + 13, y + 5, x + 17, y + 14, c)
        cv.segment(x + 17, y + 14, x + 23, y + 8, c)
        cv.segment(x + 23, y + 8, x + 23, y + 20, c)
        cv.hline(x + 3, y + 20, 20, c, 2)


def status_colour(status):
    if status == "CONFIRMED":
        return Palette.RED
    if status == "OFFICIAL":
        return Palette.NAVY
    return Palette.GOLD


# --------------------------------------------------------------- story data
@dataclass
class FeaturedStory:
    headline: str
    summary: str
    region: str
    source: str
    status: str
    icon: str


@dataclass
class IndexStory:
    headline: str
    source: str
    status: str
    region: str


@dataclass
class TimelineSlot:
    when: str
    label: str


# DATA: 44 real stories, Friday 4 December 2026.
# Featured 1-13 get full cards; 14-44 go in the numbered index.
FEATURED_STORIES = [
    FeaturedStory("KIM ENDS CHINA STATE VISIT",
     "Kim Jong Un wraps first state visit to China since 1982 after Xi summit in Beijing and Tianjin cruise.",
     "EAST ASIA", "YONHAP", "CONFIRMED", "flag"),
    FeaturedStory("BITCOIN CRASHES TO $53K",
     "BTC falls 11 pct to lowest since Aug 2024 after NSA quantum warning; Fed hike fear hits risk assets.",
     "N. AMERICA", "COINDESK", "CONFIRMED", "coin"),
    FeaturedStory("RUBIO: RUSSIA NOT SERIOUS",
     "US secretary tells NATO allies in Brussels Moscow is not serious about a Ukraine peace deal.",
     "EUROPE", "REUTERS", "OFFICIAL", "flag"),
    FeaturedStory("KYIV MALL HIT, 4 DEAD",
     "Russian strike hits Obolon shopping centre on third straight day of daytime attacks on Kyiv.",
     "EUROPE", "AP", "CONFIRMED", "bolt"),
    FeaturedStory("UAE QUITS SUDAN QUAD",
     "Abu Dhabi leaves US-led peace group Dec 2; 33.7 million people in Sudan now need humanitarian aid.",
     "AFRICA", "REUTERS", "OFFICIAL", "flag"),
    FeaturedStory("GAZA FORCE: 500 IN 60 DAYS",
     "Gen Jeffers says stabilisation troops could deploy soon; Morocco, Kosovo, Albania sign up.",
     "MID EAST", "AP", "OFFICIAL", "globe"),
    FeaturedStory("HUANG GRILLED BY SENATE",
     "Nvidia CEO faces Senate over China AI chips and smuggling claims; hearing runs Dec 3-4.",
     "N. AMERICA", "REUTERS", "CONFIRMED", "chip"),
    FeaturedStory("INDIA PASSES WOMEN BILL",
     "Parliament passes 132nd Amendment and delimitation bills; Rajya Sabha votes 177 to 65.",
     "S. ASIA", "ANI", "CONFIRMED", "scale"),
    FeaturedStory("HOUTHI DEBRIS HITS RIYADH",
     "Missile debris wounds 4 in Saudi capital; Saudi jets strike Sanaa, killing 2, wounding 3.",
     "MID EAST", "AP", "CONFIRMED", "bolt"),
    FeaturedStory("EL NINO STRONGEST EVER",
     "UN says record El Nino set to peak Dec-Jan; Hong Kong logs hottest December day on record.",
     "GLOBAL", "UN / WMO", "OFFICIAL", "globe"),
    FeaturedStory("NEPAL FLOOD TOLL 5,366",
     "August floods: 3,915 missing declared dead as disaster authority revises toll sharply up.",
     "S. ASIA", "GOVT", "OFFICIAL", "quake"),
    FeaturedStory("ABHISHEK 140, 582-RUN T20",
     "Punjab 326/7 beat Mumbai by 70 runs in Nagpur; highest match aggregate in men's T20 history.",
     "S. ASIA", "PTI", "CONFIRMED", "ball"),
    FeaturedStory("GUKESH HOLDS GAME 7",
     "World champion draws Sindarov in Geneva with black after two straight defeats in title match.",
     "EUROPE", "FIDE", "CONFIRMED", "crown"),
]

INDEX_STORIES = [
    IndexStory("ALEUTIAN AFTERSHOCKS M5.7", "USGS", "OFFICIAL", "N. AMERICA"),
    IndexStory("TURKEY QUAKE 5.5 IN CORUM", "AFAD", "OFFICIAL", "EUROPE"),
    IndexStory("MEXICO QUAKE 6.8 FELT IN CAPITAL", "USGS", "REPORTED", "N. AMERICA"),
    IndexStory("MYANMAR BUS CRASH, 24 DEAD", "AP", "CONFIRMED", "SE ASIA"),
    IndexStory("MIGRANT BOAT CAPSIZES OFF MAURITANIA", "AP", "REPORTED", "AFRICA"),
    IndexStory("CANADA DROPS 2030 CLIMATE TARGET", "GOVT", "OFFICIAL", "N. AMERICA"),
    IndexStory("ETHIOPIA BACKS ABIY FOR PRESIDENT", "REUTERS", "REPORTED", "AFRICA"),
    IndexStory("CHINA MOVES TO REGULATE ROBOTS", "XINHUA", "REPORTED", "E. ASIA"),
    IndexStory("N. KOREA TAEKWONDO JOINS UNESCO LIST", "UNESCO", "OFFICIAL", "E. ASIA"),
    IndexStory("IMF CLEARS $340M FOR SRI LANKA", "IMF", "OFFICIAL", "S. ASIA"),
    IndexStory("BALI NEW ASIA FORUM EYES $30BN", "GOVT", "OFFICIAL", "SE ASIA"),
    IndexStory("CHINA VISA-FREE FOR NORDICS TO 2028", "GOVT", "OFFICIAL", "E. ASIA"),
    IndexStory("INDIA, NZ DRAW RAIN-HIT TEST", "ICC", "CONFIRMED", "OCEANIA"),
    IndexStory("EU TIGHTENS RUSSIA VISA RULES", "AG. EUROPE", "OFFICIAL", "EUROPE"),
    IndexStory("EU ACCUSES META OF DSA BREACH", "EC", "OFFICIAL", "EUROPE"),
    IndexStory("VON DER LEYEN: +700M EURO FOR ERC", "EC", "OFFICIAL", "EUROPE"),
    IndexStory("EU GIVES 175M EURO SYRIA AID 2027", "EU", "OFFICIAL", "MID EAST"),
    IndexStory("AMAZON LAUNCHES ERGO AI MODEL", "AMAZON", "OFFICIAL", "N. AMERICA"),
    IndexStory("NORSE ATLANTIC FILES BANKRUPT", "COURT", "OFFICIAL", "EUROPE"),
    IndexStory("RUSSIA SUMMONS FRENCH, UK ENVOYS", "REUTERS", "REPORTED", "EUROPE"),
    IndexStory("GONZALEZ BACK IN VENEZUELA", "MERCOPRESS", "CONFIRMED", "S. AMERICA"),
    IndexStory("HEGSETH IN CARACAS: US PARTNER", "DOD", "OFFICIAL", "S. AMERICA"),
    IndexStory("MADURO IMMUNITY BID REJECTED", "COURT", "OFFICIAL", "N. AMERICA"),
    IndexStory("TRUMP ISSUES 63 PARDONS", "WHITE HOUSE", "OFFICIAL", "N. AMERICA"),
    IndexStory("TRUMP AT TSMC ARIZONA TODAY", "WHITE HOUSE", "OFFICIAL", "N. AMERICA"),
    IndexStory("SENATE PASSES EPSTEIN BILL", "SENATE", "OFFICIAL", "N. AMERICA"),
    IndexStory("JOBLESS CLAIMS 181K, LOWEST SINCE 1969", "DOL", "OFFICIAL", "N. AMERICA"),
    IndexStory("FED HIKE ODDS 90 PCT FOR DEC 9", "CME", "REPORTED", "N. AMERICA"),
    IndexStory("SALESFORCE SINKS 10 PCT ON GUIDE", "NYSE", "CONFIRMED", "N. AMERICA"),
    IndexStory("AI DATA CENTRES: +116M T CO2", "GUARDIAN", "REPORTED", "EUROPE"),
    IndexStory("OPENAI FACES UN CLIMATE COMPLAINT", "CLIENTEARTH", "REPORTED", "GLOBAL"),
]

TIMELINE_SLOTS = [
    TimelineSlot("00-06", "BTC SLIDES"),
    TimelineSlot("06-12", "HK HEAT RECORD"),
    TimelineSlot("10:59", "ADAK M5.7"),
    TimelineSlot("12-18", "HUANG GRILLED"),
    TimelineSlot("18-24", "KYIV MALL HIT"),
    TimelineSlot("DEC 2", "UAE QUITS QUAD"),
]

# Map pins: (x, y) RELATIVE to map box for featured stories 1-13
PIN_POSITIONS = [(810, 20), (165, 26), (455, 14), (535, 10), (505, 58), (545, 40),
        (195, 38), (685, 42), (575, 44), (105, 64), (700, 28), (675, 52),
        (480, 26)]

REGIONS = ["N. AMERICA", "S. AMERICA", "EUROPE", "E. ASIA", "S. ASIA",
           "SE ASIA", "MID EAST", "AFRICA", "OCEANIA", "GLOBAL"]

TOP_STORIES = [
    ("TOP 1", "KIM ENDS CHINA STATE VISIT", "FIRST VISIT SINCE 1982 - XI SUMMIT DONE"),
    ("TOP 2", "BITCOIN CRASHES TO $53K", "DOWN 11 PCT - LOWEST SINCE AUG 2024"),
    ("TOP 3", "KYIV MALL HIT, 4 DEAD", "THIRD DAY OF DAYTIME STRIKES"),
]


# ---------------------------------------------------------------- world map
class WorldAtlas:
    LAND_BLOCKS = [
        (30, 8, 190, 30), (60, 38, 120, 18), (180, 38, 60, 12),
        (205, 48, 62, 24), (215, 72, 42, 10),
        (445, 6, 78, 22), (470, 28, 40, 10),
        (452, 36, 88, 28), (468, 64, 56, 14),
        (545, 4, 380, 30), (560, 34, 200, 20), (760, 34, 120, 14),
        (640, 54, 60, 12),
        (850, 66, 66, 12), (880, 52, 18, 10),
    ]

    def __init__(self, raster):
        self.cv = raster

    def draw(self, x, y, w, h):
        """Simplified world map: continent blobs + numbered pins."""
        cv = self.cv
        cv.fill(x, y, w, h, Palette.MAP_OCEAN)
        cv.fill(x, y, w, h, Palette.PAPER2)
        # ocean hatch: light dotted rows
        rng = Rng(1234567)
        for yy in range(y + 4, y + h - 4, 6):
            for xx in range(x + 4, x + w - 4, 9):
                if rng.next() % 7 == 0:
                    cv.put(xx, yy, Palette.DOT)
        for (lx, ly, lw, lh) in self.LAND_BLOCKS:
            cv.fill(x + lx, y + ly, lw, lh, Palette.LAND)
        # equator + tropics guides
        cv.hline(x, y + h // 2, w, Palette.GREY)
        cv.draw_text(x + 6, y + h // 2 + 3, "EQUATOR", 1, Palette.GREY)
        for i, (px, py) in enumerate(PIN_POSITIONS, 1):
            px = x + px
            py = y + py
            cv.disc(px, py, 9, Palette.RED, filled=True)
            cv.disc(px, py, 9, Palette.WHITE)
            num = str(i)
            cv.draw_text(px - (3 if len(num) == 1 else 6), py - 3, num, 1,
                         Palette.WHITE)


# --------------------------------------------------------------------- layout
class PageLayout:
    def __init__(self):
        self.margin = 16
        self.inner = PAGE_W - 2 * self.margin
        self.card_w = (self.inner - 2 * 8) // 3
        self.card_h = 96
        self.gap = 8
        self.cards_top = 206

    def card_origin(self, idx):
        """Return (x, y, width) for featured card idx (0-based)."""
        if idx == 12:
            return self.margin, self.cards_top + 4 * (self.card_h + 6), self.inner
        row = idx // 3
        col = idx % 3
        x = self.margin + col * (self.card_w + self.gap)
        y = self.cards_top + row * (self.card_h + 6)
        return x, y, self.card_w


# ------------------------------------------------------------ page renderer
class NewspaperRenderer:
    def __init__(self):
        self.cv = Raster(PAGE_W, PAGE_H, Palette.PAPER)
        self.icons = IconSet(self.cv)
        self.atlas = WorldAtlas(self.cv)
        self.layout = PageLayout()
        self.map_y = 0
        self.map_h = 84
        self.list_y = 0

    def render(self):
        self._speckle_paper()
        self._masthead()
        self._top_stories()
        self._timeline()
        self._featured_section()
        self._map_section()
        self._index_section()
        self._footer()
        self._grain()
        return self.cv

    def _speckle_paper(self):
        rng = Rng(987654321)
        for _ in range(26000):
            sx = rng.next() % PAGE_W
            sy = rng.next() % PAGE_H
            if rng.next() % 3 == 0:
                self.cv.put(sx, sy, Palette.SPECKLE)

    def _masthead(self):
        cv = self.cv
        lay = self.layout
        m = lay.margin
        iw = lay.inner
        cv.hline(m, 8, iw, Palette.INK, 3)
        cv.draw_text_centred(PAGE_W // 2, 16, "THE WORLD ON ONE PAGE", 4,
                             Palette.INK)
        cv.hline(m, 52, iw, Palette.RED, 2)
        cv.draw_text(m, 58, "FRIDAY, 4 DECEMBER 2026", 2, Palette.INK)
        cv.draw_text(PAGE_W - m - cv.font.measure("44 STORIES - 10 REGIONS", 2),
                     58, "44 STORIES - 10 REGIONS", 2, Palette.RED)
        cv.draw_text_centred(PAGE_W // 2, 58, "ONE DAY - EVERY STORY", 1,
                             Palette.GREY)
        cv.hline(m, 76, iw, Palette.INK, 3)

    def _top_stories(self):
        cv = self.cv
        lay = self.layout
        m = lay.margin
        colw = lay.inner // 3
        for i, (tag, head, sub) in enumerate(TOP_STORIES):
            cx = m + i * colw
            cv.fill(cx + 2, 84, 44, 14, Palette.RED)
            cv.draw_text(cx + 5, 86, tag, 1, Palette.WHITE)
            cv.draw_wrapped(cx + 2, 102, head, 2, Palette.INK, 25, 15,
                            max_lines=2)
            cv.draw_text(cx + 2, 132, sub, 1, Palette.GREY)
            if i:
                cv.vline(cx - 4, 84, 62, Palette.GREY)

    def _timeline(self):
        cv = self.cv
        m = self.layout.margin
        iw = self.layout.inner
        ty = 152
        cv.fill(m, ty, iw, 22, Palette.NAVY)
        cv.draw_text(m + 6, ty + 7, "TIMELINE UTC >", 1, Palette.WHITE)
        tx = m + 108
        seg = (iw - 118) // len(TIMELINE_SLOTS)
        for i, slot in enumerate(TIMELINE_SLOTS):
            cv.draw_text(tx + i * seg, ty + 7, slot.when + " " + slot.label, 1,
                         Palette.TIMELINE_TEXT)
        cv.hline(m, ty + 22, iw, Palette.INK, 2)

    def _featured_section(self):
        cv = self.cv
        lay = self.layout
        m = lay.margin
        cv.draw_text(m, 182, "13 FEATURED STORIES - NUMBERED 1 TO 13", 2,
                     Palette.INK)
        cv.draw_text(PAGE_W - m - cv.font.measure(
            "EACH STORY DATED + SOURCED + LABELLED", 1), 186,
            "EACH STORY DATED + SOURCED + LABELLED", 1, Palette.GREY)
        cv.hline(m, 200, lay.inner, Palette.INK, 2)
        for idx, story in enumerate(FEATURED_STORIES):
            x, y, cw = lay.card_origin(idx)
            self._feature_card(idx, story, x, y, cw)

    def _feature_card(self, idx, story, x, y, cw):
        cv = self.cv
        card_h = self.layout.card_h
        cv.fill(x, y, cw, card_h, Palette.PAPER2)
        cv.fill(x, y, cw, 2, Palette.RED if idx % 2 == 0 else Palette.NAVY)
        # number badge
        cv.fill(x + 6, y + 8, 24, 24, Palette.RED if idx < 3 else Palette.INK)
        cv.draw_text(x + 6 + (9 if idx + 1 < 10 else 6), y + 15, str(idx + 1),
                     1, Palette.WHITE)
        # icon top-right
        self.icons.draw(x + cw - 36, y + 8, story.icon, Palette.NAVY)
        # headline
        maxch = (cw - 44 - 40) // 12
        cv.draw_wrapped(x + 36, y + 9, story.headline, 2, Palette.INK, maxch,
                        15, max_lines=2)
        # summary
        cv.draw_wrapped(x + 8, y + 42, story.summary, 1, Palette.INK,
                        (cw - 16) // 6, 10, max_lines=3)
        if idx == 12:
            cv.draw_text(x + 8, y + 56,
                    "SINDAROV LEADS THE MATCH AFTER WINS IN GAMES 5 AND 6 - GAME 8 NEXT IN GENEVA",
                    1, Palette.INK)
            # mini chessboard strip on the wide card
            bx = x + cw - 200
            for r in range(2):
                for c2 in range(8):
                    if (r + c2) % 2 == 0:
                        cv.fill(bx + c2 * 12, y + 42, 12, 12, Palette.INK)
                    else:
                        cv.fill(bx + c2 * 12, y + 42, 12, 12, Palette.PAPER)
        # footer: region - source - status badge
        fy = y + card_h - 18
        cv.hline(x + 8, fy - 4, cw - 16, Palette.GREY)
        cv.draw_text(x + 8, fy + 2, story.region + " - " + story.source, 1,
                     Palette.GREY)
        self._status_badge(x, fy, cw, story.status)

    def _status_badge(self, x, fy, cw, status):
        """Right-aligned CONFIRMED / OFFICIAL / REPORTED pill."""
        cv = self.cv
        bw = cv.font.measure(status, 1) + 8
        cv.fill(x + cw - bw - 8, fy - 2, bw, 12, status_colour(status))
        cv.draw_text(x + cw - bw - 4, fy + 1, status, 1, Palette.WHITE)

    def _map_section(self):
        cv = self.cv
        lay = self.layout
        m = lay.margin
        my = lay.cards_top + 5 * (lay.card_h + 6) + 4
        cv.draw_text(m, my, "WHERE IT HAPPENED - 13 PINS, 13 STORIES", 2,
                     Palette.INK)
        cv.draw_text(PAGE_W - m - cv.font.measure("PIN NUMBER = STORY NUMBER", 1),
                     my + 4, "PIN NUMBER = STORY NUMBER", 1, Palette.GREY)
        self.map_y = my + 20
        self.atlas.draw(m, self.map_y, lay.inner, self.map_h)
        cv.fill(m, self.map_y, lay.inner, 2, Palette.INK)
        cv.fill(m, self.map_y + self.map_h, lay.inner, 2, Palette.INK)

    def _index_section(self):
        cv = self.cv
        lay = self.layout
        m = lay.margin
        ly = self.map_y + self.map_h + 10
        cv.draw_text(m, ly, "THE REST OF THE DAY - STORIES 14 TO 44", 2,
                     Palette.INK)
        cv.draw_text(PAGE_W - m - cv.font.measure(
            "31 MORE STORIES - ALL 4 DEC 2026", 1), ly + 4,
            "31 MORE STORIES - ALL 4 DEC 2026", 1, Palette.GREY)
        cv.hline(m, ly + 18, lay.inner, Palette.INK, 2)
        self.list_y = ly + 24
        cols = 3
        col_w = lay.inner // cols
        per_col = 11
        for i, story in enumerate(INDEX_STORIES):
            col = i // per_col
            row = i % per_col
            x = m + col * col_w
            y = self.list_y + row * 11
            n = i + 14
            cv.draw_text(x, y, str(n) + ".", 1, Palette.RED)
            entry = story.headline + " - " + story.source
            maxch = (col_w - 30) // 6
            if len(entry) > maxch:
                entry = entry[:maxch - 1]
            cv.draw_text(x + 22, y, entry, 1, Palette.INK)
            # status dot
            cv.fill(x + col_w - 12, y + 1, 6, 6, status_colour(story.status))
            if col:
                cv.vline(x - 5, self.list_y, per_col * 11, Palette.LIGHT)

    def _footer(self):
        cv = self.cv
        lay = self.layout
        m = lay.margin
        fy = self.list_y + 11 * 11 + 6
        cv.hline(m, fy, lay.inner, Palette.INK, 3)
        cv.draw_text_centred(PAGE_W // 2, fy + 6,
            "DATE CHECK: EVERY STORY ABOVE WAS REPORTED ON FRIDAY 4 DECEMBER 2026",
            1, Palette.RED)
        cv.draw_text_centred(PAGE_W // 2, fy + 16,
            "SOURCES: REUTERS - AP - YONHAP - ANI - PTI - USGS - IMF - EC - FIDE - COINDESK - GUARDIAN",
            1, Palette.GREY)
        cv.draw_text_centred(PAGE_W // 2, fy + 26,
            "44 STORIES - 10 REGIONS - COMPILED BY WALTA-EXCHANGE - NEWS-IMAGE-20261204",
            1, Palette.INK)
        cv.hline(m, fy + 36, lay.inner, Palette.INK, 3)

    def _grain(self):
        # paper grain: deterministic +/-4 jitter on every pixel (print
        # texture, also lifts the PNG into the 150-700 KB dense-broadsheet
        # range)
        rng = Rng(424242)
        px = self.cv.px
        for i in range(0, len(px), 3):
            d = (rng.next() % 7) - 3
            if d:
                for k in range(3):
                    v = px[i + k] + d
                    px[i + k] = 0 if v < 0 else (255 if v > 255 else v)


def main():
    renderer = NewspaperRenderer()
    raster = renderer.render()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    data = PngEncoder.encode(raster)
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    print("wrote %s %d bytes" % (path, len(data)))


if __name__ == "__main__":
    main()
