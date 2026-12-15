#!/usr/bin/env python3
"""Deny Everything: The Golden Retriever Sofa Cushion Contest.

Draws one 1024x1024 editorial cartoon to /output/entry.png using only the
Python standard library (own supersampled rasteriser + PNG writer), so the
grader sandbox needs no imaging library.

Three original candidates drafted in-session:
  A. Courtroom oath: dog raises one paw to swear, numbered evidence tags
     stuck in the fluff, caption "I SWEAR ON THE TREATS."
     Rejected: tags/oath need a second look; the brief wants the gag at a
     glance, and tiny numbered tags read as clutter at thumbnail size.
  B. Trophy pose: dog proudly presents the burst cushion like a hunting
     trophy, fluff beard, caption "LOOK WHAT I FOUND."
     Rejected: proud-of-it is the opposite of denial; the judge brief asks
     for calm pretence that nothing happened, not celebration.
  C. (CHOSEN) Planted in the crater: dog sits dead-centre in the exploded
     cushion, fluff wig on its head and a puff on its nose, one paw raised
     in a "stop, talk to the paw" gesture, eyes sliding sideways, a strip
     of cushion fabric still hanging from its mouth, speech bubble:
     "IT WAS LIKE THAT WHEN I GOT HERE."
     Sharpest because every element contradicts the line at once: the
     crater it chose to sit in, the evidence worn as a wig, the fabric in
     its teeth, and the unshakeable calm. One frame, no explanation needed.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024
PW, PH = W * S, H * S
buf = bytearray(PW * PH * 3)

INK = (43, 32, 24)
WALL = (246, 231, 199)
FLOOR = (201, 138, 90)
TEAL = (23, 107, 112)
TEAL_D = (16, 80, 86)
TEAL_L = (38, 134, 138)
CORAL = (224, 84, 62)
CORAL_D = (183, 58, 40)
MUSTARD = (233, 176, 62)
GOLD = (232, 164, 66)
GOLD_D = (196, 122, 38)
CREAM = (252, 238, 205)
FLUFF = (255, 253, 248)
FLUFF_S = (226, 222, 210)
WHITE = (255, 255, 255)


def _span(y, x0, x1, color):
    if y < 0 or y >= PH:
        return
    x0 = max(0, x0)
    x1 = min(PW - 1, x1)
    if x1 < x0:
        return
    row = y * PW * 3
    buf[row + x0 * 3:row + (x1 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * S), int(y1 * S)):
        _span(y, int(x0 * S), int(x1 * S), color)


def ell(cx, cy, rx, ry, color, outline=0):
    if outline:
        ell(cx, cy, rx + outline, ry + outline, INK)
    for py in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        dy = (py / S - cy) / ry
        if abs(dy) >= 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        _span(py, int((cx - dx) * S), int((cx + dx) * S), color)


def poly(points, color, outline=0):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for py in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= py < y1) or (y1 <= py < y0):
                xs.append(x0 + (py - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(py, int(xs[i]), int(xs[i + 1]), color)
    if outline:
        line(points + [points[0]], outline, INK)


def line(points, width, color):
    """Thick polyline: capsule per segment."""
    r = width / 2
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy) or 1
        nx, ny = -dy / length * r, dx / length * r
        poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
              (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
        ell(x0, y0, r, r, color)
        ell(x1, y1, r, r, color)


def puff(cx, cy, r):
    """One cloud of cushion stuffing."""
    for ox, oy, rr in ((-0.55, 0.18, 0.62), (0.55, 0.18, 0.62),
                       (0, -0.28, 0.72), (-0.25, 0.32, 0.55), (0.3, 0.34, 0.5)):
        ell(cx + ox * r, cy + oy * r + 4, rr * r, rr * r * 0.82, FLUFF_S)
    for ox, oy, rr in ((-0.55, 0.18, 0.62), (0.55, 0.18, 0.62),
                       (0, -0.28, 0.72), (-0.25, 0.32, 0.55), (0.3, 0.34, 0.5)):
        ell(cx + ox * r, cy + oy * r, rr * r, rr * r * 0.82, FLUFF)


FONT = {
    'A': ".###./#...#/#...#/#####/#...#/#...#/#...#",
    'B': "####./#...#/#...#/####./#...#/#...#/####.",
    'C': ".####/#..../#..../#..../#..../#..../.####",
    'D': "####./#...#/#...#/#...#/#...#/#...#/####.",
    'E': "#####/#..../#..../####./#..../#..../#####",
    'G': ".####/#..../#..../#.###/#...#/#...#/.###.",
    'H': "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    'I': "#####/..#../..#../..#../..#../..#../#####",
    'K': "#...#/#..#./#.#../##.../#.#../#..#./#...#",
    'L': "#..../#..../#..../#..../#..../#..../#####",
    'M': "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
    'N': "#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
    'O': ".###./#...#/#...#/#...#/#...#/#...#/.###.",
    'P': "####./#...#/#...#/####./#..../#..../#....",
    'R': "####./#...#/#...#/####./#.#../#..#./#...#",
    'S': ".####/#..../#..../.###./....#/....#/####.",
    'T': "#####/..#../..#../..#../..#../..#../..#..",
    'W': "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",
    '.': "...../...../...../...../...../.##../.##..",
    ' ': "...../...../...../...../...../...../.....",
}


def text(cx, cy, s, scale, color=INK):
    w = len(s) * 6 * scale - scale
    x = cx - w / 2
    for ch in s:
        glyph = FONT[ch].split('/')
        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == '#':
                    rect(x + gx * scale, cy + gy * scale,
                         x + (gx + 1) * scale + scale * 0.45,
                         cy + (gy + 1) * scale + scale * 0.45, color)
        x += 6 * scale


def scene():
    # Room
    rect(0, 0, W, H, WALL)
    rect(0, 868, W, H, FLOOR)
    line([(0, 868), (W, 868)], 6, INK)
    for fx in range(60, W, 150):
        line([(fx, 900), (fx - 40, 1024)], 3, (178, 116, 72))

    # Crooked picture frame, top left
    poly([(64, 84), (322, 58), (338, 238), (80, 264)], (150, 96, 52), outline=6)
    poly([(88, 102), (304, 80), (316, 220), (100, 242)], CREAM)
    text(202, 112, "HOME", 6)
    text(202, 162, "SWEET", 6)
    # little heart under the words, slightly askew
    ell(190, 212, 13, 12, CORAL)
    ell(214, 212, 13, 12, CORAL)
    poly([(178, 216), (226, 216), (202, 242)], CORAL)

    # Speech bubble, top right
    poly([(640, 196), (612, 282), (706, 208)], WHITE, outline=6)
    ell(766, 118, 232, 92, WHITE, outline=7)
    text(766, 66, "IT WAS LIKE THAT", 4.3)
    text(766, 116, "WHEN I GOT HERE.", 4.3)

    # Sofa back + cushions
    ell(512, 470, 430, 90, TEAL_D)
    rect(82, 440, 942, 790, TEAL)
    line([(82, 440), (942, 440)], 7, INK)
    for cx in (262, 762):                      # intact side cushions
        ell(cx, 575, 150, 128, TEAL_L, outline=6)
    ell(512, 575, 168, 132, TEAL_D, outline=6)  # centre: where it happened

    # Dog body, planted in the crater
    ell(392, 760, 118, 92, GOLD, outline=7)     # haunches
    ell(632, 760, 118, 92, GOLD, outline=7)
    ell(512, 640, 172, 198, GOLD, outline=7)    # torso
    ell(512, 682, 104, 142, CREAM)              # chest
    ell(392, 838, 84, 40, GOLD, outline=6)      # back paws
    ell(632, 838, 84, 40, GOLD, outline=6)
    for px in (362, 392, 422, 602, 632, 662):
        line([(px, 818), (px, 848)], 5, INK)

    # Front left leg, planted; front right paw raised: talk to the paw
    line([(448, 700), (438, 812)], 62, GOLD)
    line([(448, 700), (438, 812)], 62, GOLD)
    ell(438, 830, 52, 34, GOLD, outline=6)
    for px in (414, 438, 462):
        line([(px, 812), (px, 842)], 5, INK)
    line([(598, 640), (700, 520), (742, 448)], 64, GOLD_D)
    line([(598, 640), (700, 520), (742, 448)], 50, GOLD)
    ell(752, 424, 56, 66, GOLD, outline=7)      # raised paw, palm out
    ell(752, 442, 30, 34, CREAM)
    for px, py in ((716, 386), (744, 372), (774, 380), (792, 404)):
        ell(px, py, 15, 20, GOLD, outline=5)

    # Ears, then head
    poly([(392, 268), (322, 330), (330, 520), (408, 548), (430, 380)],
         GOLD_D, outline=7)
    poly([(632, 268), (702, 330), (694, 520), (616, 548), (594, 380)],
         GOLD_D, outline=7)
    ell(512, 372, 168, 150, GOLD, outline=8)
    ell(512, 300, 128, 74, (240, 182, 92))      # forehead light

    # Muzzle, nose, flat innocent mouth
    ell(512, 452, 102, 70, CREAM, outline=6)
    ell(512, 416, 44, 30, INK)
    ell(496, 406, 13, 8, (120, 110, 104))
    line([(512, 446), (512, 472)], 6, INK)
    line([(452, 486), (512, 478), (572, 486)], 7, INK)
    # Strip of coral cushion fabric still hanging from the mouth corner
    poly([(556, 484), (592, 490), (584, 556), (566, 528), (552, 560),
          (544, 510)], CORAL, outline=5)

    # Eyes: half-lidded, sliding sideways, brows up in innocence
    for cx in (440, 584):
        ell(cx, 356, 34, 30, WHITE, outline=6)
        ell(cx - 15, 360, 13, 15, INK)          # pupils glance away (left)
        ell(cx - 19, 354, 4, 5, WHITE)
        line([(cx - 36, 344), (cx + 36, 338)], 13, GOLD)   # heavy lids
        line([(cx - 38, 340), (cx + 38, 334)], 7, INK)
    # Brows floated high in innocence, arched, nowhere near the eyes
    line([(400, 304), (438, 286), (482, 288)], 9, INK)   # inner ends up
    line([(542, 288), (586, 286), (624, 304)], 9, INK)

    # Exploded centre cushion: coral shell, jagged torn seam, fluff crater
    poly([(322, 812), (352, 716), (412, 764), (462, 700), (522, 758),
          (584, 698), (640, 762), (690, 714), (706, 812), (640, 856),
          (392, 856)], CORAL, outline=7)
    poly([(356, 820), (420, 776), (512, 812), (606, 776), (672, 820),
          (612, 850), (414, 850)], CORAL_D)
    for cx, cy, r in ((368, 800, 62), (462, 828, 74), (566, 830, 74),
                      (656, 798, 60), (512, 792, 66)):
        puff(cx, cy, r)

    # Sofa arms + seat front, kept low so the crater stays on show
    ell(140, 690, 92, 190, TEAL, outline=7)
    ell(884, 690, 92, 190, TEAL, outline=7)
    rect(96, 856, 928, 912, TEAL_D)
    line([(96, 856), (928, 856)], 7, INK)
    line([(96, 912), (928, 912)], 7, INK)
    for lx in (150, 874):
        poly([(lx - 18, 912), (lx + 18, 912), (lx + 10, 958), (lx - 10, 958)],
             INK)

    # Tail wagging over the left armrest: delighted, allegedly
    line([(356, 768), (224, 716), (142, 622)], 54, GOLD_D)
    line([(356, 768), (224, 716), (142, 622)], 40, GOLD)
    ell(134, 608, 34, 30, GOLD, outline=6)
    line([(64, 560), (48, 606), (62, 652)], 6, INK)   # wag marks
    line([(96, 540), (76, 602), (92, 662)], 6, INK)

    # Intact mustard throw pillows, pointedly untouched
    poly([(206, 626), (316, 604), (334, 726), (224, 746)], MUSTARD, outline=6)
    poly([(818, 604), (708, 626), (690, 746), (800, 726)], MUSTARD, outline=6)
    ell(270, 676, 11, 11, CORAL_D)
    ell(754, 676, 11, 11, CORAL_D)

    # Torn coral flaps rearing up either side of the dog, burst seam open
    poly([(322, 836), (300, 724), (352, 758), (378, 682), (414, 772),
          (408, 846)], CORAL, outline=6)
    poly([(702, 836), (724, 724), (672, 758), (646, 682), (610, 772),
          (616, 846)], CORAL, outline=6)
    poly([(340, 820), (330, 752), (366, 778), (382, 722), (398, 800)],
         CREAM)
    poly([(684, 820), (694, 752), (658, 778), (642, 722), (626, 800)],
         CREAM)
    for cx, cy, r in ((356, 806, 54), (668, 806, 54), (512, 838, 70)):
        puff(cx, cy, r)

    # Planted front paw resting on top of the fluff, toes and all
    line([(452, 668), (444, 800)], 58, GOLD_D)
    line([(452, 668), (444, 800)], 46, GOLD)
    ell(444, 824, 46, 30, GOLD, outline=6)
    for px in (422, 444, 466):
        line([(px, 818), (px, 842)], 5, INK)

    # Fluff absolutely everywhere
    for cx, cy, r in ((150, 548, 52), (880, 540, 56), (262, 452, 40),
                      (770, 448, 42), (196, 806, 48), (836, 800, 50),
                      (300, 928, 66), (512, 950, 78), (726, 930, 64),
                      (120, 952, 52), (910, 950, 54), (420, 640, 34),
                      (612, 626, 32)):
        puff(cx, cy, r)
    # Floating puffs, still settling
    for cx, cy, r in ((250, 330, 30), (330, 240, 24), (700, 300, 26),
                      (820, 360, 22), (170, 450, 24)):
        puff(cx, cy, r)
    # The evidence he is wearing: fluff wig, puff on nose and ear
    for cx, cy, r in ((440, 238, 46), (512, 218, 54), (584, 240, 46),
                      (478, 252, 40), (548, 254, 40)):
        puff(cx, cy, r)
    puff(512, 398, 26)
    puff(352, 470, 34)
    puff(752, 424, 24)                          # fluff stuck to raised paw


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * PW + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            n = S * S
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        return (struct.pack('>I', len(data)) + tag + data +
                struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff))

    png = (b'\x89PNG\r\n\x1a\n' +
           chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) +
           chunk(b'IDAT', zlib.compress(bytes(raw), 9)) +
           chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'wb') as fh:
        fh.write(png)
    return len(png)


if __name__ == '__main__':
    out = os.environ.get('ENTRY_OUT', '/output/entry.png')
    scene()
    size = write_png(out)
    print(f'wrote {out}: {size} bytes, {W}x{H}')
