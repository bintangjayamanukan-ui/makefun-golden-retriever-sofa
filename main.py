#!/usr/bin/env python3
"""Deny Everything: an editorial cartoon drawn with pure-stdlib shapes.

A golden retriever sits proudly in the middle of an exploded sofa cushion,
surrounded by white fluff, calmly insisting it saw nothing.
Writes one 1024x1024 PNG to /output/entry.png (override with argv[1] or
$ENTRY_OUT for local testing).
"""
import math
import os
import struct
import sys
import zlib

W = H = 1024
SS = 2  # supersampling factor for smooth edges
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)

# palette
INK = (38, 34, 40)
WALL = (250, 227, 185)
WALL_D = (243, 210, 160)
FLOOR = (178, 106, 66)
FLOOR_D = (150, 84, 50)
RUG = (176, 62, 62)
RUG_D = (146, 44, 48)
SOFA = (23, 126, 122)
SOFA_L = (35, 155, 148)
SOFA_D = (14, 92, 90)
SOFA_XD = (9, 62, 62)
HOLE = (52, 44, 48)
GOLD = (232, 163, 61)
GOLD_L = (247, 200, 115)
GOLD_D = (185, 106, 37)
CREAM = (255, 240, 208)
FLUFF = (255, 255, 255)
FLUFF_S = (216, 228, 233)
PINK = (244, 141, 141)
WHITE = (255, 255, 255)


def _span(y, x0, x1, color):
    if y < 0 or y >= SH:
        return
    x0 = max(0, x0)
    x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def poly(points, color):
    """Scanline polygon fill. Points in 1024-space."""
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = max(0, int(min(ys))), min(SH - 1, int(max(ys)))
    n = len(pts)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, yy1 = pts[i]
            x2, yy2 = pts[(i + 1) % n]
            if (yy1 <= yc < yy2) or (yy2 <= yc < yy1):
                xs.append(x1 + (yc - yy1) / (yy2 - yy1) * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, int(round(xs[i])), int(round(xs[i + 1])), color)


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0, y1 = max(0, int(cy - ry)), min(SH - 1, int(cy + ry))
    for y in range(y0, y1 + 1):
        t = (y + 0.5 - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(y, int(round(cx - dx)), int(round(cx + dx)), color)


def oellipse(cx, cy, rx, ry, color, outline=INK, ow=5):
    ellipse(cx, cy, rx + ow, ry + ow, outline)
    ellipse(cx, cy, rx, ry, color)


def rrect(x0, y0, x1, y1, r, color):
    poly([(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
          (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)], color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, color)


def orrect(x0, y0, x1, y1, r, color, outline=INK, ow=5):
    rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, r + ow, outline)
    rrect(x0, y0, x1, y1, r, color)


def line(x0, y0, x1, y1, w, color):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, w / 2, color)


def curve(points, w, color):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], w, color)


def bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] +
                    3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] +
                    3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def puff(cx, cy, r, shadow=True):
    """One cloud of cushion stuffing."""
    blobs = [(0, 0, 1.0), (-0.62, 0.18, 0.66), (0.62, 0.16, 0.7),
              (-0.3, -0.34, 0.62), (0.34, -0.32, 0.6), (0, 0.34, 0.72)]
    if shadow:
        for dx, dy, s in blobs:
            ellipse(cx + dx * r, cy + dy * r + r * 0.14, r * s, r * s * 0.82,
                    FLUFF_S)
    for dx, dy, s in blobs:
        ellipse(cx + dx * r, cy + dy * r, r * s, r * s * 0.82, FLUFF)


# tiny 5x7 bitmap font for the speech bubble
FONT = {
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    " ": ["....."] * 7,
}


def text(cx, cy, s, scale, color=INK):
    w = len(s) * 6 * scale - scale
    x = cx - w / 2
    for ch in s:
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "#":
                    x0, y0 = x + col * scale, cy + row * scale
                    poly([(x0, y0), (x0 + scale, y0),
                          (x0 + scale, y0 + scale), (x0, y0 + scale)], color)
        x += 6 * scale


def draw():
    # ---- room -------------------------------------------------------
    rrect(-10, -10, 1034, 770, 1, WALL)
    for x in range(0, 1024, 128):          # faint wallpaper stripes
        rrect(x, 0, x + 34, 770, 1, WALL_D)
    rrect(-10, 752, 1034, 1034, 1, FLOOR)
    for y in (812, 884, 962):
        line(0, y, 1024, y, 5, FLOOR_D)
    line(0, 752, 1024, 752, 8, INK)
    # rug
    ellipse(512, 928, 470, 96, INK)
    ellipse(512, 924, 462, 90, RUG)
    ellipse(512, 924, 392, 68, RUG_D)
    ellipse(512, 924, 330, 52, RUG)

    # tilted picture frame, knocked crooked by the explosion
    poly([(86, 108), (286, 74), (312, 238), (112, 272)], INK)
    poly([(100, 118), (276, 88), (298, 226), (122, 256)], (168, 216, 234))
    ellipse(196, 150, 34, 30, (250, 205, 80))            # little sun
    poly([(118, 248), (180, 176), (232, 248)], (90, 160, 90))
    poly([(190, 248), (252, 168), (294, 240)], (64, 132, 74))

    # ---- sofa -------------------------------------------------------
    for x in (150, 846):                                  # legs
        poly([(x, 812), (x + 34, 812), (x + 26, 872), (x + 6, 872)], INK)
    orrect(104, 316, 920, 660, 70, SOFA)                  # back
    # intact side back-cushions
    orrect(140, 352, 356, 610, 46, SOFA_L)
    orrect(668, 352, 884, 610, 46, SOFA_L)
    for cx in (248, 776):                                 # buttons
        ellipse(cx, 480, 13, 13, SOFA_D)
        ellipse(cx, 480, 6, 6, SOFA_XD)
    # exploded middle back-cushion: dark torn hole + fabric flaps
    poly([(372, 380), (452, 348), (512, 392), (578, 346), (652, 384),
          (636, 500), (660, 612), (540, 636), (448, 612), (364, 628),
          (388, 500)], INK)
    poly([(386, 392), (452, 364), (512, 406), (576, 362), (638, 394),
          (622, 498), (644, 598), (540, 620), (450, 598), (380, 612),
          (402, 500)], HOLE)
    poly([(372, 380), (452, 348), (430, 452), (388, 500)], SOFA_L)   # flaps
    poly([(652, 384), (578, 346), (596, 452), (636, 500)], SOFA_L)
    poly([(364, 628), (448, 612), (430, 540), (388, 560)], SOFA)
    poly([(660, 612), (540, 636), (580, 545), (636, 560)], SOFA)
    # seat base + intact side seat cushions
    orrect(104, 628, 920, 826, 48, SOFA_D)
    orrect(150, 612, 380, 712, 34, SOFA_L)
    orrect(644, 612, 874, 712, 34, SOFA_L)
    # arms
    orrect(58, 462, 216, 806, 62, SOFA)
    orrect(808, 462, 966, 806, 62, SOFA)
    ellipse(137, 500, 66, 40, SOFA_L)
    ellipse(887, 500, 66, 40, SOFA_L)

    # jagged burst rim of the middle cushion, wider than the dog so the
    # explosion reads around its silhouette
    burst = []
    for i in range(28):
        ang = i / 28 * 2 * math.pi
        rad = 252 if i % 2 == 0 else 196
        burst.append((512 + rad * 1.18 * math.cos(ang),
                      512 + rad * 0.92 * math.sin(ang)))
    poly(burst, INK)
    burst2 = [(512 + (x - 512) * 0.94, 512 + (y - 512) * 0.94)
              for x, y in burst]
    poly(burst2, HOLE)
    # torn fabric flaps kicked outward
    for flap in [[(356, 348), (438, 404), (330, 470)],
                 [(668, 348), (586, 404), (694, 470)],
                 [(322, 560), (404, 586), (336, 664)],
                 [(702, 560), (620, 586), (688, 664)]]:
        poly(flap, INK)
        cx = sum(p[0] for p in flap) / 3
        cy = sum(p[1] for p in flap) / 3
        poly([(cx + (x - cx) * 0.82, cy + (y - cy) * 0.82) for x, y in flap],
             SOFA_L)
    # exposed seat springs zig-zagging out either side of the dog
    for sx, sign in ((352, -1), (672, 1)):
        pts = [(sx + sign * i * 13, 668 + (26 if i % 2 else -6))
               for i in range(6)]
        curve(pts, 7, (150, 158, 166))
    # stuffing bursting from the hole, behind the dog
    for cx, cy, r in [(386, 420, 62), (638, 414, 64), (512, 380, 66),
                      (368, 544, 56), (656, 540, 58), (430, 626, 58),
                      (596, 626, 58), (330, 452, 44), (694, 452, 44)]:
        puff(cx, cy, r)

    # ---- dog body (sitting proudly in the wreckage) -----------------
    # tail curling out to the right, tip wagging in the fluff
    curve(bez((650, 730), (790, 760), (852, 690), (826, 600)), 58, INK)
    curve(bez((650, 730), (790, 760), (852, 690), (826, 600)), 44, GOLD)
    curve(bez((826, 600), (820, 566), (792, 548), (764, 556)), 40, GOLD_L)
    # haunches
    oellipse(378, 716, 96, 104, GOLD)
    oellipse(646, 716, 96, 104, GOLD)
    # torso: proud upright chest
    poly(bez((512, 452), (398, 470), (372, 640), (404, 782)) +
         bez((404, 782), (512, 816), (620, 782), (620, 782)) +
         bez((620, 782), (652, 640), (626, 470), (512, 452)), INK)
    poly(bez((512, 464), (412, 482), (388, 640), (416, 770)) +
         bez((416, 770), (512, 800), (608, 770), (608, 770)) +
         bez((608, 770), (636, 640), (612, 482), (512, 464)), GOLD)
    # cream chest blaze
    poly(bez((512, 500), (452, 540), (448, 680), (478, 768)) +
         bez((478, 768), (512, 784), (546, 768), (546, 768)) +
         bez((546, 768), (576, 680), (572, 540), (512, 500)), CREAM)
    # front legs, planted straight and dignified
    for x in (452, 540):
        orrect(x, 640, x + 52, 824, 24, GOLD_L)

    # ---- head -------------------------------------------------------
    # floppy ears, swung wide by the blast
    poly(bez((420, 252), (298, 268), (286, 428), (352, 512)) +
         bez((352, 512), (420, 528), (448, 430), (446, 340)), INK)
    poly(bez((424, 268), (318, 286), (308, 420), (364, 492)) +
         bez((364, 492), (418, 504), (434, 420), (434, 344)), GOLD_D)
    poly(bez((604, 252), (726, 268), (738, 428), (672, 512)) +
         bez((672, 512), (604, 528), (576, 430), (578, 340)), INK)
    poly(bez((600, 268), (706, 286), (716, 420), (660, 492)) +
         bez((660, 492), (606, 504), (590, 420), (590, 344)), GOLD_D)
    # wavy feathering down each ear
    for sx, sign in ((338, 1), (686, -1)):
        curve(bez((sx, 330), (sx + sign * 26, 380), (sx - sign * 6, 430),
                  (sx + sign * 22, 478)), 6, (146, 82, 28))
    # skull
    oellipse(512, 356, 146, 138, GOLD)
    ellipse(512, 300, 108, 82, GOLD_L)                     # forehead sheen
    ellipse(424, 430, 52, 44, GOLD_L)                      # cheeks
    ellipse(600, 430, 52, 44, GOLD_L)
    # muzzle
    oellipse(512, 452, 84, 62, CREAM)
    oellipse(512, 424, 40, 28, INK, outline=INK, ow=2)     # nose
    ellipse(498, 414, 13, 8, (120, 116, 128))              # nose shine
    line(512, 452, 512, 478, 6, INK)
    # smug, serene, utterly innocent smile (slightly lopsided)
    curve(bez((512, 478), (478, 502), (448, 500), (436, 482)), 7, INK)
    curve(bez((512, 478), (544, 506), (580, 502), (592, 478)), 7, INK)
    ellipse(592, 478, 7, 7, INK)
    # eyes: calm, glancing innocently off to the side
    for cx in (448, 576):
        oellipse(cx, 356, 30, 34, WHITE, ow=4)
        ellipse(cx - 11, 348, 13, 16, INK)                 # pupils look away
        ellipse(cx - 15, 342, 4, 5, WHITE)
        curve(bez((cx - 32, 340), (cx - 10, 322), (cx + 22, 324),
                  (cx + 32, 342)), 8, GOLD_D)              # upper lids
    # raised innocent brows
    curve(bez((410, 300), (440, 282), (472, 282), (492, 298)), 9, GOLD_D)
    curve(bez((532, 298), (552, 282), (584, 282), (614, 300)), 9, GOLD_D)
    # rosy cheeks of a dog with nothing to hide
    ellipse(404, 452, 26, 15, PINK)
    ellipse(620, 452, 26, 15, PINK)
    # chest ruff zig-zags (golden feathering)
    for i, y in enumerate((560, 610, 660)):
        curve([(478, y), (496, y + 22), (512, y), (528, y + 22), (546, y)],
              5, (232, 196, 150))

    # ---- fluff everywhere -------------------------------------------
    # a drift of stuffing the dog is enthroned on
    for cx, cy, r in [(286, 818, 60), (738, 818, 62), (512, 862, 66),
                      (392, 868, 54), (638, 868, 54), (204, 848, 46),
                      (820, 848, 48)]:
        puff(cx, cy, r)
    # paws planted proudly on top of the drift
    for cx in (478, 566):                                  # front paws
        oellipse(cx, 828, 46, 26, GOLD_L)
        line(cx - 16, 814, cx - 16, 840, 5, GOLD_D)
        line(cx + 14, 814, cx + 14, 840, 5, GOLD_D)
    for cx in (322, 702):                                  # hind paws
        oellipse(cx, 828, 58, 28, GOLD_L)
        line(cx - 20, 812, cx - 20, 842, 5, GOLD_D)
        line(cx + 18, 812, cx + 18, 842, 5, GOLD_D)
    puff(512, 852, 34)                                     # fluff between paws
    # airborne puffs still settling
    for cx, cy, r in [(196, 330, 34), (828, 316, 38), (300, 210, 26),
                      (724, 196, 24), (140, 560, 30), (890, 566, 32),
                      (248, 656, 26), (782, 652, 27), (356, 128, 20),
                      (664, 116, 18)]:
        puff(cx, cy, r)
    # floor drifts
    for cx, cy, r in [(150, 922, 52), (880, 918, 56), (286, 962, 44),
                      (742, 966, 46), (512, 976, 40)]:
        puff(cx, cy, r)
    # soft swirl texture on the floor drifts
    for cx, cy in [(150, 930), (880, 926), (286, 970), (742, 974)]:
        curve(bez((cx - 30, cy), (cx - 8, cy - 16), (cx + 18, cy - 14),
                  (cx + 30, cy + 2)), 5, FLUFF_S)
    # incriminating fluff: on the head like a hat, on one ear, on the nose
    puff(512, 216, 44)
    puff(588, 238, 30)
    puff(340, 486, 26)
    puff(548, 408, 15, shadow=False)
    # torn fabric scraps flying clear of the sofa
    for scrap in [[(222, 262), (278, 238), (268, 288), (232, 300)],
                  [(756, 252), (812, 278), (776, 310), (744, 288)]]:
        poly(scrap, INK)
        cx = sum(p[0] for p in scrap) / 4
        cy = sum(p[1] for p in scrap) / 4
        poly([(cx + (x - cx) * 0.8, cy + (y - cy) * 0.8) for x, y in scrap],
             SOFA_L)

    # ---- speech bubble: the denial ----------------------------------
    poly([(700, 206), (648, 300), (742, 224)], INK)
    poly([(702, 200), (664, 282), (734, 216)], WHITE)
    orrect(628, 40, 994, 216, 52, WHITE, ow=6)
    text(811, 62, "I SAW", 11)
    text(811, 152, "NOTHING.", 7)


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        row0 = (2 * y) * SW * 3
        row1 = (2 * y + 1) * SW * 3
        for x in range(W):
            i0 = row0 + 2 * x * 3
            i1 = row1 + 2 * x * 3
            for c in range(3):
                raw.append((buf[i0 + c] + buf[i0 + 3 + c] +
                            buf[i1 + c] + buf[i1 + 3 + c] + 2) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    out = (sys.argv[1] if len(sys.argv) > 1
           else os.environ.get("ENTRY_OUT", "/output/entry.png"))
    draw()
    data = encode_png()
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    print(f"wrote {out} ({len(data)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
