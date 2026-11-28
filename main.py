#!/usr/bin/env python3
"""news-image-20261128: render one dense newspaper front page summing up the
world's news of Saturday, 28 November 2026, as a 1024x1024 PNG.

Python 3.13, standard library only, no network. All news is embedded as data
below (researched from real reporting of 28 Nov 2026); the program draws the
page with its own 5x7 bitmap font and its own PNG encoder.

Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
Output: $MAKEFUN_OUTPUT_DIR/entry.png  (or /output/entry.png)
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024
OUT_NAME = "entry.png"

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows; each row is a 5-bit mask, MSB = leftmost pixel.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x1F, 0, 0, 0),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "*": (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    "|": (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
}

_REPL = {"\u2014": "-", "\u2013": "-", "\u2019": "'", "\u201c": '"',
          "\u201d": '"', "\u2022": "|", "\u20ac": "E", "\u00a3": "L",
          "\u00d7": "X", "\u00b2": "2", "\u00e9": "E", "\u2018": "'"}


def clean(text):
    """Uppercase ASCII-only text the font can draw."""
    out = []
    for ch in text.upper():
        if ch in _REPL:
            ch = _REPL[ch]
        out.append(ch if ch in FONT else " ")
    return "".join(out)


def advance(scale):
    return 5 * scale + (1 if scale < 3 else 2)


def text_width(text, scale):
    return len(clean(text)) * advance(scale) - (1 if scale < 3 else 2)


def wrap(text, max_chars):
    """Greedy word wrap to lines of at most max_chars characters. When the
    result is exactly two lines and the second holds a single short word, pull
    the last word of the first line down so no headline ends on an orphan."""
    words = clean(text).split(" ")
    lines, cur = [], ""
    for word in words:
        if not word:
            continue
        while len(word) > max_chars:  # hard-split a very long word
            lines.append(word[:max_chars])
            word = word[max_chars:]
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) == 2:
        a, b = lines
        if " " not in b and len(b) <= 10 and " " in a:
            head, _, tail = a.rpartition(" ")
            lines = [head, tail + " " + b]
    return lines


# ---------------------------------------------------------------- canvas
PAPER = (253, 253, 248)
INK = (17, 17, 17)
GREY = (120, 120, 115)
RED = (185, 28, 28)
LIGHT = (232, 232, 226)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bg * (w * h))

    def _set(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = rgb

    def fill(self, x, y, w, h, rgb):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.buf[base:(base + (x1 - x0) * 3)] = rgb * (x1 - x0)

    def hline(self, x, y, w, rgb, t=1):
        self.fill(x, y, w, t, rgb)

    def vline(self, x, y, h, rgb, t=1):
        self.fill(x, y, t, h, rgb)

    def box(self, x, y, w, h, rgb, t=2):
        self.fill(x, y, w, t, rgb)
        self.fill(x, y + h - t, w, t, rgb)
        self.fill(x, y, t, h, rgb)
        self.fill(x + w - t, y, t, h, rgb)

    def text(self, x, y, s, text, rgb, bold=False):
        """Draw text at top-left (x, y); returns width in pixels."""
        cx = x
        adv = advance(s)
        for ch in clean(text):
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits >> (4 - col) & 1:
                        px, py = cx + col * s, y + row * s
                        self.fill(px, py, s, s, rgb)
                        if bold:
                            self.fill(px + s, py, 1, s, rgb)
            cx += adv
        return cx - x - (1 if s < 3 else 2)

    def text_center(self, x, y, w, s, text, rgb, bold=False):
        tw = text_width(text, s)
        return self.text(x + max(0, (w - tw) // 2), y, s, text, rgb, bold)


# ---------------------------------------------------------------- PNG out
def write_png(path, canvas):
    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.buf[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- the news
# Every item below was verified against real reporting of Saturday, 28 Nov
# 2026 (AP, Reuters, AFP, BBC, CNN, Bloomberg, The Times, PIB, USGS, Adobe
# Analytics, and others — full source list in README.md). Headline <= 56
# chars, summary <= 56 chars; the renderer wraps to 2 lines each.

LEAD = (
    "TAIWAN VOTES IN LOCAL POLLS",
    "AS CHINA SENDS 33 WARPLANES",
    "VOTERS IN 22 CITIES AND COUNTIES ALSO DECIDE A REFERENDUM ON SCRAPPING "
    "NUCLEAR-FREE ENERGY POLICY. THE KMT HELD TAIPEI AND NEW TAIPEI; THE "
    "RULING PARTY GAINED SEATS.",
)

# (headline, summary) per column; 12 items each.
COL_WORLD = [
    ("BLAST BY AFGHAN SCHOOL KILLS 10",
     "EXPLOSION AT DEPOT IN KUNAR HURTS 110, MOSTLY PUPILS"),
    ("RUSSIA CLAIMS RECORD 1,246 DRONES DOWNED",
     "KYIV SAYS 141 OF 162 RUSSIAN DRONES DOWNED"),
    ("UKRAINE RETAKES 14 VILLAGES IN KHARKIV",
     "OPERATION BEAR TRAP RETAKES 200 SQ KM, KYIV SAYS"),
    ("US DISABLES SHIP IN IRAN BLOCKADE",
     "PALAU-FLAGGED PACIFIC ARCHER STRUCK AFTER WARNINGS"),
    ("SAUDI INTERCEPTS HOUTHI MISSILE",
     "CRUISE MISSILE AIMED AT RIYADH DESTROYED IN AIR"),
    ("TWO MSF STAFF KILLED IN GAZA STRIKE",
     "CHARITY'S DEATH TOLL IN GAZA REACHES 17"),
    ("MYANMAR STRIKE HITS WEDDING, 20 DEAD",
     "WITNESSES SAY CHILDREN AMONG THE DEAD"),
    ("UN: HUNGER TO WORSEN IN 16 HOTSPOTS",
     "CONFLICT AND EL NINO DEEPEN FOOD CRISIS"),
    ("UN PEACEKEEPERS TO LEAVE SOUTH LEBANON",
     "PULLOUT LEAVES A SECURITY VACUUM, UN WARNS"),
    ("TRIBUNAL REJECTS ARGENTINA ON FALKLANDS OIL",
     "COURT VOTES 18-3 IT LACKS JURISDICTION"),
    ("SPAIN HEADS TO POLLS IN SNAP ELECTION",
     "POLLS PUT CONSERVATIVE PP AHEAD OF PM SANCHEZ"),
    ("GERMANY PASSES RECORD 556BN EURO BUDGET",
     "BUNDESTAG VOTES 317-260; 12BN EUROS FOR UKRAINE"),
]

COL_POLITICS = [
    ("MAGNITUDE 5.0 QUAKE SHAKES LOS ANGELES",
     "TILES FALL AT LAX, PIER SHUT; 4.5 AFTERSHOCK FOLLOWS"),
    ("LABOR LOSES VICTORIA AFTER 12 YEARS",
     "CONSERVATIVES WIN LANDSLIDE; WILSON TO BE PREMIER"),
    ("KENYA CULT LEADER GUILTY OF 123 DEATHS",
     "MACKENZIE TOLD FOLLOWERS TO FAST TO DEATH"),
    ("PERU HELICOPTER CRASH KILLS EIGHT",
     "PILOT IS SOLE SURVIVOR OF VRAEM RESCUE MISSION"),
    ("EL NINO FLOODS HIT PERU AND ECUADOR",
     "RAINS FLOOD CITIES ACROSS BOTH COUNTRIES"),
    ("BLACK FRIDAY RALLY: DOW +592, NASDAQ +2.3%",
     "WALL ST CAPS BEST WEEK SINCE 2008; CHIPS LEAD"),
    ("BLACK FRIDAY ONLINE SALES TOP $13BN",
     "ADOBE: $9.7BN SPENT BY 6.30PM ET, UP 12.8%"),
    ("TSMC UNVEILS AI DESIGN KIT FOR CHIPS",
     "AI AGENTS TO DO PHYSICAL CHIP DESIGN"),
    ("TENCENT FREES DFLY2 INFERENCE TECH",
     "LONG-CONTEXT AI SPEEDS UP; CODE RELEASED"),
    ("OPENAI COUNTERSUES APPLE",
     "ACCUSES APPLE OF STEALING TRADE SECRETS"),
    ("STATES SUE SPACEX OVER GROK IMAGES",
     "VIRGINIA, OREGON ALLEGE NON-CONSENSUAL IMAGES"),
    ("BANNED NVIDIA RACKS FOUND IN SHANGHAI",
     "GB300 RACK TRACED TO SITE LINKED TO MEGASPEED"),
]

COL_SPORT = [
    ("MAN UTD HUMBLED 4-0 BY BRENTFORD",
     "WILSON SCORES TWICE ON POCHETTINO'S HOME DEBUT"),
    ("LEEDS CRUISE 3-0 PAST COVENTRY",
     "CALVERT-LEWIN AND LONGSTAFF LIFT LEEDS TO SIXTH"),
    ("LA LIGA: RAYO WIN 1-0 AT BETIS",
     "RACING SANTANDER WIN 3-1 AT LEVANTE"),
    ("PADERBORN HIT SCHALKE FOR EIGHT",
     "8-1 WIN; KOLN 5-0, BAYERN HELD 0-0 BY HAMBURG"),
    ("EUROPE: LENS HIT FIVE IN 5-2 WIN",
     "FROSINONE 3-0 PARMA; LAZIO WIN 2-1 AT TORINO"),
    ("PSV HIT FOUR; SAINTS WIN 2-0",
     "PSV BEAT GO AHEAD EAGLES 4-0; BREST 1-0 PARIS FC"),
    ("JOLIE AND PITT SETTLE WINERY BATTLE",
     "PAIR END LONG-RUNNING FRENCH WINERY FIGHT"),
    ("GOLDEN PEACOCK FOR 'AQUI' AT IFFI GOA",
     "FRENCH-PORTUGUESE FILM WINS BEST FILM IN GOA"),
    ("HUNGER GAMES TOPS THANKSGIVING BOX OFFICE",
     "'SUNRISE ON THE REAPING' LEADS; DISNEY'S HEXED LAGS"),
    ("RAMAYANA PASSES 1,800 CRORE WORLDWIDE",
     "EPIC IS INDIA'S THIRD-BIGGEST FILM EVER"),
    ("HEART PACEMAKER AGEING 'PARTLY REVERSED'",
     "SIGNAL BLOCK REVERSES AGEING IN MICE, STUDY SAYS"),
    ("FLORIDA RIVER HITS RECORD FLOOD LEVEL",
     "ST. JOHNS AT SANFORD TOPS 2022 RECORD AT 8.98 FT"),
]

# Two ticker lines of extra briefs (each counts as a story).
TICKER = [
    "ALSO: STORM ARGOS SOAKS GREECE | ALBERTINIA FIRE BURNS ON | "
    "M5.2 QUAKES IN ARGENTINA, LAOS",
    "KOREA DRAFTS ROBOT DATA RULES | 4 AGENTS LEARN TEAMWORK | "
    "TURKEY, GREECE TO MEET",
]

COLUMNS = [
    ("WORLD", COL_WORLD),
    ("POLITICS / MARKETS / TECH", COL_POLITICS),
    ("SPORT / CULTURE / SCIENCE", COL_SPORT),
]

TOTAL_STORIES = 1 + sum(len(items) for _, items in COLUMNS) + 6  # lead + grid + ticker briefs


# ---------------------------------------------------------------- layout
def render():
    c = Canvas(W, H, PAPER)
    mx = 14                      # side margin
    cw = (W - 2 * mx - 18) // 3  # column width: 326
    col_x = [mx, mx + cw + 9, mx + 2 * (cw + 9)]
    inner = cw - 12              # text width inside a column: 314
    per_line = inner // advance(2)  # 28 chars per line at scale 2

    # ---- dateline bar
    c.text(mx, 10, 2, "SATURDAY, 28 NOVEMBER 2026", INK, bold=True)
    right = "%d STORIES FROM AROUND THE WORLD" % TOTAL_STORIES
    tw = text_width(right, 2)
    c.text(W - mx - tw, 10, 2, right, RED, bold=True)
    c.hline(mx, 30, W - 2 * mx, INK, 2)

    # ---- masthead
    c.text_center(mx, 38, W - 2 * mx, 5, "THE WORLD TODAY", INK, bold=True)
    c.hline(mx, 80, W - 2 * mx, INK, 3)
    c.hline(mx, 85, W - 2 * mx, INK, 1)

    # ---- lead story box
    ly, lh = 94, 112
    c.box(mx, ly, W - 2 * mx, lh, INK, 2)
    c.fill(mx + 8, ly + 8, text_width("TOP STORY", 2) + 12, 18, RED)
    c.text(mx + 14, ly + 10, 2, "TOP STORY", (255, 255, 255), bold=True)
    hx = mx + 14
    y = ly + 30
    for line in (LEAD[0], LEAD[1]):
        c.text(hx, y, 3, line, INK, bold=True)
        y += 3 * 7 + 4  # glyph height 21 + gap
    for line in wrap(LEAD[2], (W - 2 * mx - 28) // advance(2)):
        c.text(hx, y, 2, line, INK)
        y += 2 * 7 + 2

    # ---- section headers
    hy = 216
    for i, (name, _) in enumerate(COLUMNS):
        x = col_x[i]
        c.fill(x, hy, cw, 24, INK)
        c.text_center(x, hy + 5, cw, 2, name, (255, 255, 255), bold=True)

    # ---- grid (12 rows max: 12 * 60px = 720px, gy 248 -> 968)
    gy = 248
    item_h = 60
    for _, items in COLUMNS:
        assert len(items) <= 12, "column overflows the grid: %d items" % len(items)
    for i, (_, items) in enumerate(COLUMNS):
        x = col_x[i]
        y = gy
        for headline, summary in items:
            hl = wrap(headline, per_line)[:2]
            yy = y
            for line in hl:
                c.text(x + 6, yy, 2, line, INK, bold=True)
                yy += 15
            for line in wrap(summary, per_line)[:2]:
                c.text(x + 6, yy, 2, line, (40, 40, 40))
                yy += 15
            y += item_h
            if y < gy + 12 * item_h:
                c.hline(x + 6, y - 2, cw - 12, LIGHT, 1)
        # vertical rule between columns
        if i < 2:
            c.vline(x + cw + 4, gy, 12 * item_h, LIGHT, 1)

    # ---- ticker
    ty = 972
    c.hline(mx, ty - 4, W - 2 * mx, INK, 1)
    for line in TICKER:
        c.text(mx, ty, 2, line, INK)
        ty += 16

    # ---- footer
    c.text(mx, 1006, 2,
           "SOURCES: AP, REUTERS, AFP, BBC, CNN, BLOOMBERG, THE TIMES, "
           "USGS, ADOBE, PIB", GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, OUT_NAME)
    canvas = render()
    nbytes = write_png(path, canvas)
    print("wrote %s (%dx%d, %d bytes, %d stories)"
          % (path, W, H, nbytes, TOTAL_STORIES), file=sys.stderr)
    if nbytes > 1048576:
        print("WARNING: over the 1 MiB gate cap", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
