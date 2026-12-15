#!/usr/bin/env python3
"""Deny Everything: a golden retriever, an exploded sofa cushion, total denial.

Pure-stdlib editorial cartoon renderer. Draws one deterministic 1024x1024
PNG: a proud golden retriever planted in the burst remains of a sofa
cushion, white stuffing everywhere, insisting it knows nothing.
"""

import math
import os
import struct
import zlib

W = H = 1024

# Limited, punchy palette.
CREAM = (250, 240, 214)
CREAM_SHADE = (243, 226, 190)
INK = (38, 42, 52)
TEAL = (18, 122, 128)
TEAL_DARK = (11, 90, 98)
TEAL_LIGHT = (38, 150, 152)
CORAL = (232, 93, 78)
CORAL_DARK = (146, 52, 54)
CAVITY = (84, 36, 44)
GOLD = (233, 165, 63)
GOLD_LIGHT = (248, 198, 108)
GOLD_DARK = (183, 111, 37)
DOG_CREAM = (255, 239, 201)
FLUFF = (255, 255, 252)
FLUFF_SHADE = (211, 225, 228)
PINK = (244, 139, 150)
WHITE = (255, 255, 255)


class Canvas:
    def __init__(self, width, height, colour):
        self.w = width
        self.h = height
        self.px = bytearray(colour * (width * height))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def span(self, x0, x1, y, colour):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(colour) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, colour):
        for y in range(int(y0), int(y1) + 1):
            self.span(int(x0), int(x1), y, colour)

    def ellipse(self, cx, cy, rx, ry, colour):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(max(0.0, 1.0 - t * t))
            self.span(int(cx - dx), int(cx + dx), y, colour)

    def circle(self, cx, cy, r, colour):
        self.ellipse(cx, cy, r, r, colour)

    def outlined_ellipse(self, cx, cy, rx, ry, fill, outline=INK, width=6):
        self.ellipse(cx, cy, rx + width, ry + width, outline)
        self.ellipse(cx, cy, rx, ry, fill)

    def polygon(self, points, colour):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(int(nodes[i]), int(nodes[i + 1]), y, colour)

    def outlined_polygon(self, points, fill, outline=INK, width=6):
        # Grow the polygon about its centroid for a bold cartoon outline.
        cx = sum(p[0] for p in points) / len(points)
        cy = sum(p[1] for p in points) / len(points)
        grown = []
        for x, y in points:
            dx, dy = x - cx, y - cy
            d = max(1.0, math.hypot(dx, dy))
            grown.append((x + dx / d * width, y + dy / d * width))
        self.polygon(grown, outline)
        self.polygon(points, fill)

    def line(self, x0, y0, x1, y1, colour, width=6):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0)) + 1)
        r = width / 2.0
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, colour)

    def polyline(self, points, colour, width=6):
        for a, b in zip(points, points[1:]):
            self.line(a[0], a[1], b[0], b[1], colour, width)

    def arc(self, cx, cy, rx, ry, start_deg, end_deg, colour, width=6):
        steps = max(8, int(abs(end_deg - start_deg)))
        pts = []
        for i in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        self.polyline(pts, colour, width)

    def rounded_rect(self, x0, y0, x1, y1, radius, colour):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                qx = min(max(x, x0 + radius), x1 - radius)
                qy = min(max(y, y0 + radius), y1 - radius)
                if (x - qx) ** 2 + (y - qy) ** 2 <= radius * radius:
                    self.set(x, y, colour)

    def outlined_rounded_rect(self, x0, y0, x1, y1, radius, fill,
                              outline=INK, width=7):
        self.rounded_rect(x0 - width, y0 - width, x1 + width, y1 + width,
                          radius + width, outline)
        self.rounded_rect(x0, y0, x1, y1, radius, fill)


def fluff_cloud(c, cx, cy, scale=1.0, outline=True):
    """A drift of cushion stuffing: overlapping white puffs, grey shade."""
    puffs = [(-58, 10, 34), (-30, -14, 40), (4, -24, 46), (38, -12, 40),
             (64, 12, 32), (-6, 14, 44), (30, 18, 34), (-40, 20, 30)]
    if outline:
        for dx, dy, r in puffs:
            c.circle(cx + dx * scale, cy + dy * scale, (r + 5) * scale,
                     FLUFF_SHADE)
    for dx, dy, r in puffs:
        c.circle(cx + dx * scale, cy + dy * scale, r * scale, FLUFF)
    # A few soft shade crescents so the white reads as volume, not holes.
    for dx, dy, r in [(-30, 16, 26), (34, 20, 24), (2, -2, 30)]:
        c.arc(cx + dx * scale, cy + dy * scale, r * scale, r * 0.62 * scale,
              25, 150, FLUFF_SHADE, max(3, int(5 * scale)))


def tuft(c, cx, cy, scale=1.0):
    fluff_cloud(c, cx, cy, 0.42 * scale)


# --- Tiny stroke font: only the glyphs the speech bubble needs. -----------
# Coordinates live in a unit box, y pointing down.
def _oval(cx=0.5, cy=0.55, rx=0.42, ry=0.45):
    return [(cx + rx * math.cos(math.radians(a)),
             cy + ry * math.sin(math.radians(a)))
            for a in range(-90, 271, 24)]


GLYPHS = {
    "I": [[(0.2, 0.0), (0.8, 0.0)], [(0.5, 0.0), (0.5, 1.0)],
          [(0.2, 1.0), (0.8, 1.0)]],
    "h": [[(0.12, 0.0), (0.12, 1.0)],
          [(0.12, 0.55), (0.35, 0.38), (0.65, 0.38), (0.86, 0.58),
           (0.86, 1.0)]],
    "a": [_oval(0.46, 0.62, 0.38, 0.38), [(0.84, 0.28), (0.84, 1.0)]],
    "v": [[(0.05, 0.28), (0.5, 1.0), (0.95, 0.28)]],
    "e": [[(0.86, 0.55), (0.14, 0.55)],
          [(0.86, 0.55), (0.78, 0.34), (0.5, 0.22), (0.22, 0.36),
           (0.14, 0.62), (0.26, 0.88), (0.55, 1.0), (0.86, 0.9)]],
    "n": [[(0.12, 0.28), (0.12, 1.0)],
          [(0.12, 0.55), (0.35, 0.32), (0.65, 0.32), (0.88, 0.55),
           (0.88, 1.0)]],
    "o": [_oval()],
    "i": [[(0.5, 0.42), (0.5, 1.0)]],
    "d": [_oval(0.44, 0.62, 0.38, 0.38), [(0.86, 0.0), (0.86, 1.0)]],
    "w": [[(0.02, 0.28), (0.24, 1.0), (0.5, 0.42), (0.76, 1.0),
           (0.98, 0.28)]],
    "t": [[(0.5, 0.05), (0.5, 0.86), (0.66, 1.0), (0.86, 0.96)],
          [(0.14, 0.34), (0.86, 0.34)]],
    "p": [[(0.14, 0.28), (0.14, 1.18)], _oval(0.52, 0.55, 0.4, 0.32)],
    ".": [],
}


def draw_text(c, text, cx, top, glyph_w=36, glyph_h=52, colour=INK):
    advance = glyph_w + 9
    x = cx - advance * len(text) / 2.0
    for ch in text:
        if ch == "i":
            c.circle(x + glyph_w * 0.5, top + glyph_h * 0.12, 6, colour)
        if ch == ".":
            c.circle(x + glyph_w * 0.5, top + glyph_h * 0.94, 6, colour)
        for stroke in GLYPHS.get(ch, []):
            pts = [(x + px * glyph_w, top + py * glyph_h) for px, py in stroke]
            c.polyline(pts, colour, 8)
        x += advance


def draw_scene(c):
    # Wall: warm cream with a quiet sunburst of pale rays behind the sofa.
    c.rect(0, 0, W - 1, H - 1, CREAM)
    for i in range(12):
        a = math.radians(i * 30 + 8)
        c.line(512, 560, 512 + 760 * math.cos(a), 560 + 760 * math.sin(a),
               CREAM_SHADE, 26)
    # Rug.
    c.outlined_ellipse(512, 948, 470, 78, CORAL, INK, 6)
    c.ellipse(512, 948, 392, 56, (240, 122, 98))
    c.ellipse(512, 948, 300, 38, CORAL)

    # --- Sofa -------------------------------------------------------------
    # Backrest and side cushions.
    c.outlined_rounded_rect(120, 392, 904, 716, 64, TEAL, INK, 8)
    c.outlined_rounded_rect(150, 422, 392, 668, 44, TEAL_LIGHT, INK, 6)
    c.outlined_rounded_rect(632, 422, 874, 668, 44, TEAL_LIGHT, INK, 6)
    # Seat base.
    c.outlined_rounded_rect(104, 660, 920, 856, 48, TEAL_DARK, INK, 8)
    c.outlined_rounded_rect(150, 646, 402, 772, 36, TEAL, INK, 6)
    c.outlined_rounded_rect(622, 646, 874, 772, 36, TEAL, INK, 6)
    # Arms.
    c.outlined_rounded_rect(64, 548, 196, 852, 58, TEAL, INK, 8)
    c.outlined_rounded_rect(828, 548, 960, 852, 58, TEAL, INK, 8)
    c.ellipse(130, 566, 58, 30, TEAL_LIGHT)
    c.ellipse(894, 566, 58, 30, TEAL_LIGHT)
    # Stubby legs.
    for lx in (168, 822):
        c.outlined_polygon([(lx, 846), (lx + 34, 846), (lx + 28, 918),
                            (lx + 6, 918)], (122, 78, 44), INK, 5)

    # --- The exploded centre cushion --------------------------------------
    # Jagged torn seam: coral lining flapping around a dark cavity.
    jagged = [(512, 520), (578, 578), (664, 540), (644, 628), (730, 646),
              (656, 706), (716, 782), (612, 766), (584, 848), (512, 786),
              (440, 848), (412, 766), (308, 782), (368, 706), (294, 646),
              (380, 628), (360, 540), (446, 578)]
    c.outlined_polygon(jagged, CORAL, INK, 7)
    cavity = [(512, 592), (590, 632), (616, 706), (566, 772), (512, 748),
              (458, 772), (408, 706), (434, 632)]
    c.polygon(cavity, CAVITY)
    # Torn fabric flaps.
    c.outlined_polygon([(392, 566), (458, 596), (430, 660), (376, 630)],
                       CORAL_DARK, INK, 5)
    c.outlined_polygon([(632, 566), (566, 596), (594, 660), (648, 630)],
                       CORAL_DARK, INK, 5)
    # Stuffing erupting behind where the dog will sit.
    fluff_cloud(c, 372, 622, 1.05)
    fluff_cloud(c, 652, 622, 1.05)
    fluff_cloud(c, 512, 574, 0.9)

    # --- The culprit --------------------------------------------------------
    # Tail curling out to the right, fluff stuck to it.
    c.polyline([(622, 742), (716, 760), (790, 722), (818, 650)],
               INK, 68)
    c.polyline([(622, 742), (716, 760), (790, 722), (818, 650)],
               GOLD, 52)
    c.polyline([(696, 752), (778, 712), (804, 658)], GOLD_LIGHT, 22)
    c.polyline([(716, 776), (792, 738)], GOLD_DARK, 7)
    tuft(c, 806, 640, 1.1)

    # Body: upright, proud, planted dead centre in the wreckage.
    c.outlined_ellipse(512, 646, 148, 168, GOLD, INK, 8)
    c.ellipse(512, 682, 92, 122, DOG_CREAM)          # cream chest
    c.arc(512, 682, 92, 122, 200, 340, GOLD_DARK, 5)
    # Haunches.
    c.outlined_ellipse(392, 764, 74, 62, GOLD, INK, 7)
    c.outlined_ellipse(632, 764, 74, 62, GOLD, INK, 7)
    # Front legs placed neatly together, like a dog at a press conference.
    for lx in (462, 528):
        c.outlined_rounded_rect(lx, 668, lx + 44, 812, 22, GOLD_LIGHT,
                                INK, 6)
        c.outlined_ellipse(lx + 22, 820, 40, 26, DOG_CREAM, INK, 6)
        c.line(lx + 8, 808, lx + 8, 828, INK, 5)
        c.line(lx + 36, 808, lx + 36, 828, INK, 5)
    # Torn cushion flaps flopping out either side of the suspect, ripped
    # seams and all, so the explosion reads even behind the dog.
    c.outlined_polygon([(356, 640), (430, 676), (414, 780), (330, 812),
                         (300, 716)], CORAL, INK, 7)
    c.outlined_polygon([(668, 640), (594, 676), (610, 780), (694, 812),
                         (724, 716)], CORAL, INK, 7)
    for sx, sy in [(344, 676), (356, 716), (352, 758)]:
        c.line(sx, sy, sx + 26, sy + 12, WHITE, 6)
    for sx, sy in [(654, 676), (642, 716), (646, 758)]:
        c.line(sx, sy, sx - 26, sy + 12, WHITE, 6)
    # Dark cavity wedges where the stuffing used to live.
    c.polygon([(402, 700), (440, 730), (424, 800), (386, 770)], CAVITY)
    c.polygon([(622, 700), (584, 730), (600, 800), (638, 770)], CAVITY)
    # Collar with a tag: a respectable citizen.
    c.arc(512, 516, 96, 58, 18, 162, CORAL, 26)
    c.arc(512, 516, 96, 58, 18, 162, INK, 4)
    c.ellipse(512, 580, 20, 20, (246, 201, 76))
    c.arc(512, 580, 20, 20, 0, 360, INK, 5)
    c.circle(512, 580, 5, INK)

    # Ears: long, floppy, darker; one has cushion fabric draped over it.
    c.outlined_polygon([(414, 330), (352, 386), (348, 520), (402, 566),
                         (448, 500), (446, 392)], GOLD_DARK, INK, 7)
    c.outlined_polygon([(610, 330), (672, 386), (676, 520), (622, 566),
                         (576, 500), (578, 392)], GOLD_DARK, INK, 7)
    c.outlined_polygon([(352, 386), (402, 360), (414, 452), (364, 486),
                         (340, 430)], TEAL_LIGHT, INK, 5)

    # Head held high.
    c.outlined_ellipse(512, 404, 138, 126, GOLD_LIGHT, INK, 8)
    c.ellipse(512, 356, 104, 66, GOLD)               # forehead shading
    c.ellipse(512, 392, 116, 92, GOLD_LIGHT)
    # Muzzle.
    c.outlined_ellipse(512, 470, 76, 54, DOG_CREAM, INK, 6)
    c.outlined_ellipse(512, 446, 34, 24, INK, INK, 3)
    c.ellipse(500, 438, 11, 7, (120, 128, 140))      # nose shine
    # Smug asymmetric smile, tiny tongue tip of pure innocence.
    c.arc(488, 472, 34, 26, 15, 120, INK, 7)
    c.arc(540, 470, 30, 24, 60, 168, INK, 7)
    c.outlined_ellipse(560, 506, 17, 24, PINK, INK, 5)
    c.line(560, 490, 560, 520, CORAL_DARK, 4)
    # Freckle dots.
    for fx, fy in [(466, 462), (482, 476), (556, 462), (542, 478)]:
        c.circle(fx, fy, 4, GOLD_DARK)

    # Half-lidded side-glance: looking anywhere but at the evidence.
    for ex in (452, 572):
        c.outlined_ellipse(ex, 398, 34, 30, WHITE, INK, 6)
        c.circle(ex + 16, 404, 13, INK)              # pupils slid sideways
        c.circle(ex + 20, 398, 4, WHITE)
        c.line(ex - 36, 384, ex + 36, 378, INK, 10)  # heavy eyelid
        c.ellipse(ex, 372, 36, 16, GOLD_LIGHT)       # lid cover
        c.line(ex - 36, 386, ex + 36, 380, INK, 8)
    # One eyebrow raised in theatrical surprise; the other unbothered.
    c.arc(452, 344, 40, 22, 195, 340, INK, 9)
    c.line(536, 352, 610, 358, INK, 9)

    # A tuft of stuffing perched on the head like a wig. He has not noticed.
    fluff_cloud(c, 512, 272, 0.95)
    tuft(c, 408, 300, 0.9)
    tuft(c, 626, 306, 0.8)

    # --- Fluff everywhere ---------------------------------------------------
    fluff_cloud(c, 272, 800, 1.15)
    fluff_cloud(c, 752, 800, 1.15)
    fluff_cloud(c, 512, 892, 1.05)
    fluff_cloud(c, 196, 884, 1.0)
    fluff_cloud(c, 828, 884, 1.0)
    fluff_cloud(c, 512, 922, 0.95)
    # Drifts on the arms and backrest.
    fluff_cloud(c, 138, 548, 0.8)
    fluff_cloud(c, 886, 548, 0.8)
    tuft(c, 238, 452, 1.0)
    tuft(c, 792, 440, 1.0)
    # Still airborne.
    for tx, ty, ts in [(196, 300, 1.0), (828, 292, 1.1), (272, 196, 0.8),
                       (756, 188, 0.85), (140, 452, 0.8), (888, 430, 0.8),
                       (330, 120, 0.7), (700, 116, 0.7)]:
        tuft(c, tx, ty, ts)

    # --- The denial ---------------------------------------------------------
    # Speech bubble with a tail aimed at the suspect.
    c.polygon([(596, 196), (648, 196), (566, 282)], INK)
    c.polygon([(602, 192), (640, 192), (572, 272)], WHITE)
    c.outlined_rounded_rect(150, 40, 874, 198, 52, WHITE, INK, 8)
    draw_text(c, "I have no idea", 512, 62)
    draw_text(c, "what happened.", 512, 128)


def encode_png(c):
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)
        raw.extend(c.px[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    canvas = Canvas(W, H, CREAM)
    draw_scene(canvas)
    png = encode_png(canvas)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
            fh.write(png)
    except OSError:
        fallback = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "output")
        os.makedirs(fallback, exist_ok=True)
        with open(os.path.join(fallback, "entry.png"), "wb") as fh:
            fh.write(png)


if __name__ == "__main__":
    main()
