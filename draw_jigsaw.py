#!/usr/bin/env python3
"""Draw entry.png: Sunday 29 November 2026 world news as a jigsaw puzzle.

Pure Python 3 standard library. Writes the PNG bytes by hand with zlib.
No network, no external fonts, no PIL. All text uses a built-in 5x7
bitmap font drawn by this script. Deterministic: same bytes every run.
"""
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 241, 227)
NAVY = (27, 42, 74)
NAVY2 = (38, 58, 102)
WHITE = (255, 255, 255)
INK = (30, 30, 34)
GOLD = (255, 196, 66)
RED = (214, 48, 49)
TEAL = (0, 128, 128)
SKY = (120, 180, 220)

PIECE_COLORS = [
    (255, 232, 163),  # Spain - yellow
    (255, 211, 194),  # Taiwan - peach
    (201, 231, 255),  # Victoria - sky
    (216, 243, 220),  # LA quake - green
    (255, 201, 214),  # Hormuz - pink/red
    (227, 215, 255),  # Black Friday - lavender
]
TAG_COLORS = [
    (146, 90, 0),
    (150, 52, 20),
    (18, 80, 140),
    (20, 110, 60),
    (160, 20, 30),
    (90, 50, 160),
]

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows, 5 bits each (MSB = left column).
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ';': (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    '-': (0, 0, 0, 0x0E, 0, 0, 0),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '/': (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    '%': (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    '+': (0, 0x04, 0x04, 0x0E, 0x04, 0x04, 0),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '=': (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '"': (0x0A, 0x0A, 0, 0, 0, 0, 0),
    '*': (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=3):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=2):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.fill_rect(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=True):
        if fill:
            for yy in range(cy - r, cy + r + 1):
                dx = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
                self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)
        else:
            import math
            steps = max(24, int(2 * math.pi * r))
            for k in range(steps):
                a = 2 * math.pi * k / steps
                self.set(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), c)

    def ring(self, cx, cy, r, c, t=3):
        import math
        steps = max(48, int(2 * math.pi * r))
        for k in range(steps):
            a = 2 * math.pi * k / steps
            self.fill_rect(int(cx + r * math.cos(a)) - t // 2,
                           int(cy + r * math.sin(a)) - t // 2, t, t, c)

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                self.fill_rect(int(min(xs)), yy, int(max(xs)) - int(min(xs)) + 1, 1, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += 6 * scale

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)


def wrap(s, scale, max_w):
    """Greedy word wrap; returns list of lines fitting max_w."""
    words = s.split(' ')
    lines, cur = [], ''
    for wd in words:
        trial = wd if not cur else cur + ' ' + wd
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- PNG writer
def write_png(path, cv):
    def chunk(typ, data):
        b = struct.pack('>I', len(data)) + typ + data
        return b + struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)

    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
           + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- scenes
def scene_spain(cv, x, y, w, h):
    # Ballot box with a ballot paper, red/yellow stripes behind.
    cv.fill_rect(x, y, w, 26, (255, 210, 63))
    cv.fill_rect(x, y + 26, w, 26, (214, 48, 49))
    cv.fill_rect(x, y + 52, w, h - 52, (255, 255, 255))
    bx, by, bw, bh = x + w // 2 - 62, y + 78, 124, 66
    cv.fill_rect(bx, by, bw, bh, (38, 58, 102))
    cv.rect(bx, by, bw, bh, NAVY, 3)
    cv.fill_rect(bx + 32, by - 6, 60, 8, NAVY)  # slot
    # ballot paper rising out of the slot
    cv.fill_rect(bx + 42, by - 52, 40, 48, WHITE)
    cv.rect(bx + 42, by - 52, 40, 48, NAVY, 2)
    cv.line(bx + 50, by - 34, bx + 66, by - 22, RED, 4)
    cv.line(bx + 66, by - 22, bx + 78, by - 44, RED, 4)
    cv.fill_rect(bx + 18, by + 22, 88, 10, GOLD)
    cv.fill_rect(bx + 18, by + 40, 88, 10, WHITE)


def scene_taiwan(cv, x, y, w, h):
    # Ballot paper + atom (nuclear vote) over a teal field.
    cv.fill_rect(x, y, w, h, (0, 128, 128))
    cv.circle(x + w // 2, y + h // 2 - 6, 52, (255, 232, 163))
    cv.ring(x + w // 2, y + h // 2 - 6, 52, NAVY, 4)
    cv.ring(x + w // 2, y + h // 2 - 6, 34, NAVY, 3)
    cv.circle(x + w // 2, y + h // 2 - 6, 12, RED)
    # ballot slip bottom-left
    cv.fill_rect(x + 18, y + h - 58, 64, 44, WHITE)
    cv.rect(x + 18, y + h - 58, 64, 44, NAVY, 2)
    cv.line(x + 28, y + h - 36, x + 40, y + h - 26, RED, 4)
    cv.line(x + 40, y + h - 26, x + 66, y + h - 48, RED, 4)
    # rising sun corner
    cv.circle(x + w - 34, y + 30, 20, GOLD)


def scene_victoria(cv, x, y, w, h):
    # Parliament house: pediment, columns, steps; green/gold.
    cv.fill_rect(x, y, w, h, (216, 243, 220))
    cx = x + w // 2
    cv.triangle([(cx - 96, y + 62), (cx + 96, y + 62), (cx, y + 18)], (38, 58, 102))
    cv.circle(cx, y + 48, 10, GOLD)
    for i in range(5):
        colx = x + 34 + i * 52
        cv.fill_rect(colx, y + 66, 16, 62, WHITE)
        cv.rect(colx, y + 66, 16, 62, NAVY, 2)
    cv.fill_rect(x + 20, y + 128, w - 40, 8, NAVY)
    cv.fill_rect(x + 12, y + 138, w - 24, 8, (120, 120, 120))
    cv.fill_rect(x + 4, y + 148, w - 8, 8, (90, 90, 90))
    # rising arrow of the swing
    cv.line(x + 24, y + h - 22, x + w - 60, y + h - 62, RED, 5)
    cv.triangle([(x + w - 60, y + h - 62), (x + w - 78, y + h - 52),
                 (x + w - 66, y + h - 74)], RED)


def scene_quake(cv, x, y, w, h):
    # Skyline, cracked ground, waves.
    cv.fill_rect(x, y, w, 96, (201, 231, 255))
    cv.circle(x + w - 46, y + 34, 22, GOLD)
    # buildings
    for bx, bh, bc in ((x + 22, 66, (90, 110, 150)),
                       (x + 78, 88, (38, 58, 102)),
                       (x + 140, 58, (120, 140, 180)),
                       (x + 196, 80, (70, 95, 135))):
        cv.fill_rect(bx, y + 96 - bh, 48, bh, bc)
        cv.rect(bx, y + 96 - bh, 48, bh, NAVY, 2)
    cv.fill_rect(x, y + 96, w, h - 96, (216, 243, 220))
    # jagged crack
    pts = [(x + 30, y + 100), (x + 70, y + 122), (x + 110, y + 108),
           (x + 150, y + 138), (x + 190, y + 118), (x + 240, y + 150),
           (x + 280, y + 132)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], NAVY, 5)
    # waves bottom
    for i, wy in enumerate((y + h - 34, y + h - 18)):
        for k in range(6):
            wx = x + 8 + k * 52
            cv.line(wx, wy, wx + 26, wy - 8, (0, 128, 180), 4)
            cv.line(wx + 26, wy - 8, wx + 52, wy, (0, 128, 180), 4)


def scene_hormuz(cv, x, y, w, h):
    # Tanker on a burning sea at dusk.
    cv.fill_rect(x, y, w, 92, (255, 190, 120))
    cv.circle(x + 52, y + 30, 20, (255, 120, 40))
    cv.fill_rect(x, y + 92, w, h - 92, (30, 80, 120))
    # hull
    cv.fill_rect(x + 34, y + 96, 220, 34, (160, 30, 30))
    cv.rect(x + 34, y + 96, 220, 34, NAVY, 3)
    cv.fill_rect(x + 60, y + 66, 60, 30, (220, 220, 220))
    cv.rect(x + 60, y + 66, 60, 30, NAVY, 2)
    cv.fill_rect(x + 132, y + 74, 26, 22, (220, 220, 220))
    # flames
    for fx, fh in ((x + 70, 34), (x + 110, 46), (x + 150, 30), (x + 200, 40)):
        cv.triangle([(fx, y + 96), (fx + 14, y + 96 - fh), (fx + 28, y + 96)],
                    (255, 196, 0))
        cv.triangle([(fx + 6, y + 96), (fx + 14, y + 96 - fh + 14),
                     (fx + 22, y + 96)], (255, 90, 0))
    # smoke
    cv.circle(x + 90, y + 40, 12, (90, 90, 90))
    cv.circle(x + 130, y + 28, 14, (110, 110, 110))
    cv.circle(x + 175, y + 42, 11, (90, 90, 90))
    # sea lines
    for wy in (y + 142, y + 158):
        cv.line(x + 12, wy, x + w - 12, wy, (120, 200, 230), 3)


def scene_blackfriday(cv, x, y, w, h):
    # Rising bar chart + shopping bags.
    cv.fill_rect(x, y, w, h, (227, 215, 255))
    base = y + h - 58
    bars = [(x + 28, 34), (x + 78, 52), (x + 128, 74), (x + 178, 100)]
    for bx, bh in bars:
        cv.fill_rect(bx, base - bh, 34, bh, (90, 50, 160))
        cv.rect(bx, base - bh, 34, bh, NAVY, 2)
    cv.line(x + 20, base - 8, x + w - 24, base - 108, RED, 5)
    cv.triangle([(x + w - 24, base - 108), (x + w - 44, base - 102),
                 (x + w - 30, base - 88)], RED)
    cv.line(x + 16, base, x + w - 16, base, NAVY, 3)
    # shopping bag
    bx, by = x + w - 78, y + 16
    cv.fill_rect(bx, by, 52, 44, GOLD)
    cv.rect(bx, by, 52, 44, NAVY, 2)
    cv.ring(bx + 26, by + 4, 12, NAVY, 3)


SCENES = [scene_spain, scene_taiwan, scene_victoria,
          scene_quake, scene_hormuz, scene_blackfriday]

PIECES = [
    ("EUROPE", "SPAIN VOTES",
     ["SNAP ELECTION TODAY.", "38.7M VOTERS, 350 SEATS.", "176 TO WIN."]),
    ("ASIA", "TAIWAN DECIDES",
     ["KMT WINS 11 OF 22", "LOCAL POSTS. NUCLEAR", "VOTE PASSES 62%."]),
    ("AUSTRALIA", "VICTORIA SWINGS",
     ["COALITION WINS MAJORITY,", "ENDS 12 YEARS OF LABOR.", "WILSON, 36, FIRST WOMAN", "PREMIER."]),
    ("USA", "LA SHAKEN",
     ["M5.0 QUAKE OFF MANHATTAN", "BEACH. 40+ AFTERSHOCKS.", "NO MAJOR DAMAGE."]),
    ("MIDDLE EAST", "HORMUZ ON FIRE",
     ["TWO TANKERS HIT MINES", "AND BURN. IRAN SAYS", "STRAIT STAYS SHUT."]),
    ("BUSINESS", "BLACK FRIDAY",
     ["US ONLINE SPEND HITS", "$13.1BN, UP 11%.", "A NEW RECORD."]),
]


# ---------------------------------------------------------------- build
def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead
    cv.fill_rect(0, 0, W, 118, NAVY)
    cv.fill_rect(0, 118, W, 6, GOLD)
    # small globe left
    cv.ring(64, 59, 30, GOLD, 4)
    cv.line(64, 29, 64, 89, GOLD, 2)
    cv.line(34, 59, 94, 59, GOLD, 2)
    cv.circle(64, 59, 30, GOLD, fill=False)
    cv.text_center(512 + 30, 22, "SUNDAY 29 NOVEMBER 2026", 4, WHITE)
    cv.text_center(512 + 30, 76, "THE WORLD AS A JIGSAW - SIX STORIES, ONE DAY", 2, GOLD)

    # ---- puzzle grid: 3 x 2 pieces
    px0, py0 = 16, 134
    pw, ph, gap = 320, 396, 16
    for i, (tag, head, facts) in enumerate(PIECES):
        col, row = i % 3, i // 3
        x = px0 + col * (pw + gap)
        y = py0 + row * (ph + gap)
        color = PIECE_COLORS[i]

        # piece body
        cv.fill_rect(x, y, pw, ph, color)
        cv.rect(x, y, pw, ph, NAVY, 4)

        # jigsaw tabs / notches: tab on right edge (except last col),
        # notch on left edge (except first col), both centred on the
        # scene band so they never cover the text below; tab on top
        # edge for bottom row, notch on bottom edge for top row.
        if col < 2:
            cv.circle(x + pw, y + 100, 24, color)
            cv.ring(x + pw, y + 100, 24, NAVY, 3)
        if col > 0:
            cv.circle(x, y + 100, 22, PAPER)
            cv.ring(x, y + 100, 22, NAVY, 3)
        if row == 1:
            cv.circle(x + pw // 2, y, 24, color)
            cv.ring(x + pw // 2, y, 24, NAVY, 3)
        if row == 0:
            cv.circle(x + pw // 2, y + ph, 22, PAPER)
            cv.ring(x + pw // 2, y + ph, 22, NAVY, 3)

        # scene band
        sx, sy, sw, sh = x + 16, y + 16, pw - 32, 168
        cv.rect(sx - 2, sy - 2, sw + 4, sh + 4, NAVY, 3)
        SCENES[i](cv, sx, sy, sw, sh)

        # region tag, headline, facts
        cv.text(x + 16, y + 200, tag, 2, TAG_COLORS[i])
        cv.text(x + 16, y + 226, head, 3, INK)
        fy = y + 268
        for line in facts:
            cv.text(x + 16, fy, line, 2, INK)
            fy += 20

        # piece number badge, bottom-right corner (clear of all text)
        cv.circle(x + pw - 24, y + ph - 24, 13, NAVY)
        cv.text_center(x + pw - 24, y + ph - 32, str(i + 1), 2, WHITE)

    # ---- footer
    cv.text_center(512, 962,
                   "ALL SIX STORIES HAPPENED OR WERE FIRST REPORTED ON 29 NOVEMBER 2026",
                   2, INK)
    cv.text_center(512, 988, "SOURCES: REUTERS, AP, ABC, CNN, USGS", 2, NAVY2)
    return cv


if __name__ == '__main__':
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else 'entry.png'
    size = write_png(out, build())
    print(f'{out}: {size} bytes, {W}x{H}')
