#!/usr/bin/env python3
"""Throne of Fluff - editorial cartoon, code-rendered deterministically.

A proud golden retriever sits enthroned in the middle of a teal sofa
whose centre cushion has exploded. Fibrous stuffing forms a halo and
crown, drifts across the floor and clings to the dog, who crosses one
paw over a scrap of torn fabric and denies everything.
Output: /output/entry.png (1024x1024).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor, downscaled at the end
W = 1024 * S
rng = random.Random(1215)  # fixed seed: identical bytes every run

INK = (43, 32, 28)
WALL = (250, 238, 214)
WALL_D = (243, 222, 188)
FLOOR = (196, 141, 96)
FLOOR_D = (172, 118, 76)
TEAL = (18, 116, 122)
TEAL_D = (11, 84, 92)
TEAL_L = (35, 146, 150)
TEAL_XD = (7, 58, 66)
GOLD = (233, 168, 74)
GOLD_D = (196, 126, 44)
GOLD_L = (248, 199, 110)
CREAM = (252, 231, 190)
FLUFF = (255, 253, 247)
FLUFF_S = (216, 222, 226)
FLUFF_D = (188, 199, 207)
PINK = (244, 164, 150)


def sc(v):
    return v * S


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def ellipse(d, box, **kw):
    d.ellipse([c * S for c in box], **kw)


def rrect(d, box, rad, **kw):
    d.rounded_rectangle([c * S for c in box], radius=rad * S, **kw)


def line(d, seq, fill=INK, width=5):
    d.line(pts(seq), fill=fill, width=max(1, int(width * S)), joint="curve")


def poly(d, seq, **kw):
    d.polygon(pts(seq), **kw)


def arc(d, box, a0, a1, fill=INK, width=5):
    d.arc([c * S for c in box], a0, a1, fill=fill, width=max(1, int(width * S)))


def blob(cx, cy, rx, ry, wob=0.22, n=26, phase=0.0):
    """Irregular closed blob outline (never a clean ellipse)."""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        k = 1.0 + wob * math.sin(3 * t + phase) * 0.6 \
            + wob * math.sin(7 * t + phase * 2.1) * 0.4
        out.append((cx + rx * k * math.cos(t), cy + ry * k * math.sin(t)))
    return out


def tuft(d, cx, cy, r, seed, outline=True):
    """One fibrous stuffing tuft: spiky star body + loose fibre strokes.

    Deliberately ragged - long uneven spikes and stray hairs, shaded
    underneath - so it reads as torn cushion stuffing, not a cloud.
    """
    r_ = random.Random(seed)
    # cottony body: overlapping wobbly lobes, no two alike - ragged
    # silhouette without ever looking like a snowflake or a clean cloud
    lobes = []
    for i in range(9):
        a = 2 * math.pi * i / 9 + r_.uniform(-0.25, 0.25)
        dist = r * r_.uniform(0.34, 0.62)
        lobes.append((cx + dist * math.cos(a),
                      cy + dist * 0.8 * math.sin(a),
                      r * r_.uniform(0.42, 0.66)))
    lobes.append((cx, cy, r * 0.72))
    for lx, ly, lr in lobes:  # shaded underlay first
        b = blob(lx, ly + r * 0.14, lr, lr * 0.84, wob=0.3, n=18,
                 phase=r_.uniform(0, 6))
        poly(d, b, fill=FLUFF_D)
    for lx, ly, lr in lobes:
        b = blob(lx, ly, lr, lr * 0.84, wob=0.3, n=18,
                 phase=r_.uniform(0, 6))
        poly(d, b, fill=FLUFF)
        if outline:
            line(d, b + [b[0]], fill=FLUFF_S, width=1.8)
    # interior fibre strokes
    for _ in range(max(4, int(r / 4))):
        a = r_.uniform(0, 2 * math.pi)
        rr = r_.uniform(0.1, 0.62) * r
        x0, y0 = cx + rr * math.cos(a), cy + rr * 0.8 * math.sin(a)
        a2 = a + r_.uniform(-0.9, 0.9)
        ln = r_.uniform(0.28, 0.55) * r
        mx = x0 + ln * 0.5 * math.cos(a2 + 0.5)
        my = y0 + ln * 0.5 * math.sin(a2 + 0.5)
        line(d, [(x0, y0), (mx, my),
                 (x0 + ln * math.cos(a2), y0 + ln * math.sin(a2))],
             fill=FLUFF_S, width=2.4)
    # stray hairs escaping the silhouette
    for _ in range(5):
        a = r_.uniform(0, 2 * math.pi)
        x0 = cx + r * 0.95 * math.cos(a)
        y0 = cy + r * 0.78 * math.sin(a)
        ln = r_.uniform(0.35, 0.7) * r
        line(d, [(x0, y0),
                 (x0 + ln * 0.55 * math.cos(a + 0.45),
                  y0 + ln * 0.55 * math.sin(a + 0.45)),
                 (x0 + ln * math.cos(a - 0.25),
                  y0 + ln * math.sin(a - 0.25))],
             fill=FLUFF, width=2.6)


def drift(d, cx, cy, w, seed):
    """A piled drift of stuffing: overlapping tufts along a mound."""
    r_ = random.Random(seed)
    n = max(4, int(w / 46))
    for i in range(n):
        t = i / max(1, n - 1)
        x = cx - w / 2 + w * t + r_.uniform(-14, 14)
        mound = math.sin(math.pi * t)
        y = cy - mound * w * 0.13 + r_.uniform(-6, 8)
        tuft(d, x, y, r_.uniform(30, 52) * (0.7 + 0.5 * mound),
             seed * 31 + i)


def torn_flap(d, cx, cy, w, h, flip, seed):
    """A deflated, ripped-open cushion half slumped beside the dog.

    Reads as an opened cushion: dark hollow interior, jagged torn rim
    with white stuffing spilling out, limp fabric folds, piping cord.
    """
    r_ = random.Random(seed)
    # limp outer shell, sagging like an empty skin
    shell = []
    for i in range(15):
        t = i / 14
        x = cx + flip * (t - 0.5) * w
        y = cy - h * (0.52 * math.sin(math.pi * (0.12 + 0.8 * t))) \
            + r_.uniform(-5, 5)
        shell.append((x, y))
    for i in range(14, -1, -1):
        t = i / 14
        x = cx + flip * (t - 0.5) * w
        y = cy + h * 0.42 - h * 0.1 * math.sin(math.pi * t) \
            + r_.uniform(-4, 4)
        shell.append((x, y))
    poly(d, shell, fill=TEAL)
    line(d, shell + [shell[0]], fill=INK, width=5)
    # dark hollow mouth of the cushion
    mouth = blob(cx, cy - h * 0.08, w * 0.34, h * 0.34, wob=0.3,
                 n=22, phase=seed)
    poly(d, mouth, fill=TEAL_XD)
    # jagged torn rim around the mouth (fabric teeth)
    teeth = []
    for i in range(26):
        t = 2 * math.pi * i / 26
        rad = 1.16 if i % 2 == 0 else 0.94
        teeth.append((cx + w * 0.36 * rad * math.cos(t),
                      cy - h * 0.08 + h * 0.37 * rad * math.sin(t)))
    line(d, teeth + [teeth[0]], fill=TEAL_L, width=6)
    line(d, teeth + [teeth[0]], fill=INK, width=2)
    # stuffing spilling from the mouth
    for i in range(6):
        a = r_.uniform(-2.6, -0.5)
        tuft(d, cx + w * 0.3 * math.cos(a), cy - h * 0.08
             + h * 0.3 * math.sin(a), r_.uniform(20, 34), seed * 7 + i)
    tuft(d, cx, cy - h * 0.12, 36, seed * 13 + 1)
    # limp folds + piping + loose threads
    for k in range(3):
        fx = cx + flip * (k - 1) * w * 0.3
        arc(d, [fx - 34, cy - h * 0.34, fx + 34, cy + h * 0.3],
            300, 80, fill=TEAL_D, width=4)
    for i in range(4):
        x0 = cx + r_.uniform(-w, w) * 0.42
        y0 = cy - h * r_.uniform(0.2, 0.45)
        line(d, [(x0, y0), (x0 + r_.uniform(-16, 16), y0 - 20),
                 (x0 + r_.uniform(-26, 26), y0 - 34)],
             fill=CREAM, width=2.4)


def room(d):
    d.rectangle([0, 0, W, sc(800)], fill=WALL)
    d.rectangle([0, sc(800), W, W], fill=FLOOR)
    for i in range(9):  # floor boards
        y = 812 + i * 26
        line(d, [(0, y), (1024, y - 6)], fill=FLOOR_D, width=3)
    d.rectangle([0, sc(786), W, sc(804)], fill=WALL_D)
    line(d, [(0, 786), (1024, 786)], fill=INK, width=3)
    # rug under the sofa
    ellipse(d, [96, 838, 928, 972], fill=(172, 62, 58), outline=INK,
            width=sc(4))
    ellipse(d, [140, 856, 884, 954], outline=(232, 178, 120), width=sc(5))
    # crooked picture frame, knocked askew by the blast
    cx, cy, w, h, ang = 128, 150, 150, 118, math.radians(-11)
    corners = []
    for dx, dy in [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]:
        corners.append((cx + dx * math.cos(ang) - dy * math.sin(ang),
                        cy + dx * math.sin(ang) + dy * math.cos(ang)))
    poly(d, corners, fill=(255, 250, 238))
    line(d, corners + [corners[0]], fill=(120, 78, 44), width=11)
    # tiny portrait of a very innocent ancestor dog
    ellipse(d, [cx - 30, cy - 26, cx + 30, cy + 30], fill=GOLD)
    ellipse(d, [cx - 44, cy - 22, cx - 22, cy + 26], fill=GOLD_D)
    ellipse(d, [cx + 22, cy - 22, cx + 44, cy + 26], fill=GOLD_D)
    ellipse(d, [cx - 13, cy - 6, cx - 3, cy + 4], fill=INK)
    ellipse(d, [cx + 3, cy - 6, cx + 13, cy + 4], fill=INK)
    ellipse(d, [cx - 8, cy + 10, cx + 8, cy + 20], fill=INK)
    # wall clock, hands at the exact moment of the incident
    ellipse(d, [838, 84, 946, 192], fill=(255, 250, 238), outline=INK,
            width=sc(6))
    line(d, [(892, 138), (892, 102)], fill=INK, width=6)
    line(d, [(892, 138), (922, 152)], fill=INK, width=6)
    ellipse(d, [885, 131, 899, 145], fill=(172, 62, 58))


def sofa(d):
    # legs
    for x in (168, 828):
        poly(d, [(x, 812), (x + 30, 812), (x + 24, 862), (x + 6, 862)],
             fill=(96, 60, 36), outline=INK)
    # backrest shell
    rrect(d, [108, 296, 916, 668], 54, fill=TEAL_D, outline=INK,
          width=sc(6))
    # side back cushions (intact but dented, stuffing leaking at seams)
    for x0, ph in ((138, 0.4), (672, 2.2)):
        c = blob(x0 + 106, 452, 104, 138, wob=0.07, n=30, phase=ph)
        poly(d, c, fill=TEAL)
        line(d, c + [c[0]], fill=INK, width=5)
        arc(d, [x0 + 26, 352, x0 + 186, 556], 90, 270, fill=TEAL_L,
            width=5)
    # centre back cushion: burst open, slumped, hollow showing
    c = blob(512, 448, 148, 146, wob=0.1, n=30, phase=1.1)
    poly(d, c, fill=TEAL)
    line(d, c + [c[0]], fill=INK, width=5)
    hole = blob(512, 428, 122, 118, wob=0.34, n=24, phase=3.0)
    poly(d, hole, fill=TEAL_XD)
    teeth = []
    for i in range(30):
        t = 2 * math.pi * i / 30
        rad = 1.14 if i % 2 == 0 else 0.95
        teeth.append((512 + 126 * rad * math.cos(t),
                      428 + 122 * rad * math.sin(t)))
    line(d, teeth + [teeth[0]], fill=TEAL_L, width=7)
    line(d, teeth + [teeth[0]], fill=INK, width=2)
    # stuffing erupting from the back cushion, behind the dog's head
    for i, (x, y, r) in enumerate([(430, 352, 46), (512, 322, 56),
                                   (596, 352, 46), (462, 404, 40),
                                   (566, 404, 40), (512, 382, 48)]):
        tuft(d, x, y, r, 500 + i)
    # seam leaks on the side cushions
    tuft(d, 338, 392, 26, 610)
    tuft(d, 688, 470, 24, 611)
    tuft(d, 300, 548, 22, 612)
    # seat base
    rrect(d, [120, 636, 904, 824], 40, fill=TEAL, outline=INK,
          width=sc(6))
    line(d, [(140, 700), (884, 700)], fill=TEAL_D, width=5)
    # arms, one with a torn top spilling fluff
    for x0 in (84, 824):
        rrect(d, [x0, 478, x0 + 116, 800], 46, fill=TEAL_D, outline=INK,
              width=sc(6))
        ellipse(d, [x0 + 8, 462, x0 + 108, 540], fill=TEAL_L,
                outline=INK, width=sc(5))
    tuft(d, 882, 470, 34, 620)
    tuft(d, 140, 486, 26, 621)
    # buttons on the base front
    for x in (300, 512, 724):
        ellipse(d, [x - 9, 748, x + 9, 766], fill=TEAL_XD)


def dog(d):
    cx = 512
    # tail thumping out to the right, feathered
    tail = blob(742, 706, 108, 40, wob=0.16, n=24, phase=0.7)
    poly(d, tail, fill=GOLD)
    line(d, tail + [tail[0]], fill=INK, width=5)
    for k in range(4):
        arc(d, [680 + k * 30, 676, 740 + k * 30, 736], 300, 60,
            fill=GOLD_D, width=4)
    # haunches spread wide, enthroned
    for sgn in (-1, 1):
        h = blob(cx + sgn * 168, 688, 104, 96, wob=0.08, n=28,
                  phase=sgn)
        poly(d, h, fill=GOLD)
        line(d, h + [h[0]], fill=INK, width=6)
        arc(d, [cx + sgn * 168 - 62, 622, cx + sgn * 168 + 62, 744],
            20 if sgn > 0 else 110, 160 if sgn > 0 else 250,
            fill=GOLD_D, width=5)
    # torso: proud upright chest
    torso = [(cx - 138, 742), (cx - 152, 560), (cx - 118, 452),
             (cx - 52, 408), (cx + 52, 408), (cx + 118, 452),
             (cx + 152, 560), (cx + 138, 742), (cx + 70, 766),
             (cx - 70, 766)]
    poly(d, torso, fill=GOLD)
    line(d, torso + [torso[0]], fill=INK, width=6)
    # cream chest bib: soft teardrop with a feathered lower edge
    bib = [(cx - 66, 436), (cx - 84, 520), (cx - 76, 618),
           (cx - 52, 700), (cx - 34, 668), (cx - 14, 716),
           (cx + 4, 676), (cx + 26, 714), (cx + 44, 664),
           (cx + 66, 696), (cx + 80, 606), (cx + 86, 512),
           (cx + 66, 436), (cx + 30, 462), (cx, 448), (cx - 30, 462)]
    poly(d, bib, fill=CREAM)
    # hind paws planted either side
    for sgn in (-1, 1):
        paw = blob(cx + sgn * 216, 764, 62, 34, wob=0.1, n=22,
                   phase=sgn * 2)
        poly(d, paw, fill=GOLD_L)
        line(d, paw + [paw[0]], fill=INK, width=5)
        for k in (-1, 0, 1):
            line(d, [(cx + sgn * 216 + k * 26, 742),
                     (cx + sgn * 216 + k * 26, 766)], fill=INK, width=4)
    # front legs: left planted straight, right crossed over it,
    # pinning a scrap of torn teal fabric under the paw
    # shoulders blend the legs into the torso
    for sgn in (-1, 1):
        sh = blob(cx + sgn * 104, 548, 58, 74, wob=0.08, n=24,
                  phase=sgn)
        poly(d, sh, fill=GOLD)
    leg_l = [(cx - 128, 536), (cx - 48, 536), (cx - 54, 742),
             (cx - 112, 742)]
    poly(d, leg_l, fill=GOLD)
    line(d, leg_l + [leg_l[0]], fill=INK, width=5)
    arc(d, [cx - 112, 590, cx - 58, 724], 100, 250, fill=GOLD_D, width=4)
    ellipse(d, [cx - 132, 730, cx - 34, 784], fill=GOLD_L, outline=INK,
            width=sc(5))
    for k in range(3):
        line(d, [(cx - 108 + k * 28, 740), (cx - 108 + k * 28, 764)],
             fill=INK, width=4)
    scrap = [(cx - 140, 778), (cx - 76, 756), (cx - 6, 772),
             (cx - 28, 806), (cx - 104, 808)]
    poly(d, scrap, fill=TEAL_L)
    line(d, scrap + [scrap[0]], fill=INK, width=4)
    tuft(d, cx - 70, 772, 20, 700)
    # right leg draped diagonally across the left, paw flopped over
    leg_r = [(cx + 40, 528), (cx + 122, 552), (cx + 6, 738),
             (cx - 56, 708)]
    poly(d, leg_r, fill=GOLD_L)
    line(d, leg_r + [leg_r[0]], fill=INK, width=5)
    arc(d, [cx + 2, 580, cx + 84, 700], 300, 80, fill=GOLD_D, width=4)
    ellipse(d, [cx - 84, 706, cx + 10, 760], fill=GOLD_L, outline=INK,
            width=sc(5))
    for k in range(3):
        line(d, [(cx - 60 + k * 26, 716), (cx - 60 + k * 26, 740)],
             fill=INK, width=4)
    # ears: long floppy, darker, fluff caught in them
    for sgn in (-1, 1):
        ear = blob(cx + sgn * 158, 330, 56, 118, wob=0.14, n=26,
                   phase=sgn * 1.7)
        poly(d, ear, fill=GOLD_D)
        line(d, ear + [ear[0]], fill=INK, width=6)
        for k in range(3):
            arc(d, [cx + sgn * 158 - 34 + k * 8, 258 + k * 34,
                    cx + sgn * 158 + 34 - k * 8, 420 + k * 20],
                100, 260, fill=(168, 102, 34), width=4)
    tuft(d, cx - 176, 420, 24, 710)
    tuft(d, cx + 182, 392, 20, 711)
    # head, held high and slightly tilted with dignity
    head = blob(cx, 316, 152, 138, wob=0.05, n=34, phase=0.3)
    poly(d, head, fill=GOLD)
    line(d, head + [head[0]], fill=INK, width=6)
    # forehead blaze
    blaze = blob(cx, 252, 56, 62, wob=0.12, n=22, phase=1.0)
    poly(d, blaze, fill=GOLD_L)
    # muzzle
    muz = blob(cx, 392, 88, 62, wob=0.06, n=26, phase=2.0)
    poly(d, muz, fill=CREAM)
    line(d, muz + [muz[0]], fill=INK, width=4)
    ellipse(d, [cx - 34, 348, cx + 34, 392], fill=(52, 38, 34),
            outline=INK, width=sc(4))
    ellipse(d, [cx - 22, 354, cx - 4, 366], fill=(140, 118, 108))
    # smirk: one corner lifted, utterly unbothered
    line(d, [(cx, 392), (cx, 412)], fill=INK, width=6)
    arc(d, [cx - 62, 390, cx + 2, 446], 10, 95, fill=INK, width=7)
    # the smirk: right corner curled up well past the left
    arc(d, [cx - 4, 372, cx + 80, 440], 20, 115, fill=INK, width=7)
    line(d, [(cx + 72, 398), (cx + 88, 382)], fill=INK, width=6)
    arc(d, [cx + 58, 368, cx + 92, 400], 250, 60, fill=INK, width=4)
    # cheeks
    ellipse(d, [cx - 138, 372, cx - 84, 408], fill=PINK)
    ellipse(d, [cx + 84, 372, cx + 138, 408], fill=PINK)
    # eyes: half-lidded, pupils slid sideways (toward the exit)
    for sgn in (-1, 1):
        ex = cx + sgn * 66
        ellipse(d, [ex - 32, 290, ex + 32, 340], fill=(255, 252, 244),
                outline=INK, width=sc(4))
        # iris slid hard to the left: looking anywhere but at you
        ellipse(d, [ex - 30, 302, ex + 0, 336], fill=(96, 58, 28))
        ellipse(d, [ex - 22, 308, ex - 8, 330], fill=(30, 20, 16))
        ellipse(d, [ex - 19, 309, ex - 11, 317], fill=(255, 255, 255))
        # heavy lid pressing down over the top half
        lid = [(ex - 32, 314), (ex - 20, 292), (ex + 20, 290),
               (ex + 32, 312), (ex + 18, 320), (ex - 18, 322)]
        poly(d, lid, fill=GOLD)
        line(d, [(ex - 32, 314), (ex - 12, 320), (ex + 14, 319),
                 (ex + 32, 312)], fill=INK, width=6)
    # brows: one raised in injured innocence
    arc(d, [cx - 102, 248, cx - 36, 288], 190, 335, fill=INK, width=8)
    arc(d, [cx + 34, 262, cx + 100, 300], 195, 340, fill=INK, width=8)
    # a single incriminating tuft stuck on the nose
    tuft(d, cx + 30, 344, 17, 720)
    # crown of stuffing, worn like royalty
    for i, (dx, dy, r) in enumerate([(-92, -128, 34), (-44, -152, 42),
                                     (6, -160, 48), (56, -150, 42),
                                     (100, -124, 32)]):
        tuft(d, cx + dx, 316 + dy, r, 730 + i)


def fluff_storm(d):
    # halo ring of tufts behind the head (drawn before the dog in main
    # via a second pass list; here: airborne + floor drifts)
    spots = [(196, 238, 30), (300, 168, 26), (716, 176, 28),
             (828, 262, 32), (150, 420, 24), (876, 430, 26),
             (238, 596, 22), (792, 606, 24), (392, 128, 20),
             (640, 116, 22), (110, 640, 26), (918, 652, 26)]
    for i, (x, y, r) in enumerate(spots):
        tuft(d, x, y, r, 800 + i)
        arc(d, [x - r - 16, y + r * 0.4, x + r + 16, y + r + 26],
            20, 150, fill=(150, 128, 104), width=3)
    # drifts piled on the floor and spilling off the sofa
    drift(d, 252, 884, 330, 900)
    drift(d, 772, 888, 340, 901)
    drift(d, 512, 922, 420, 902)
    drift(d, 168, 806, 200, 903)
    drift(d, 862, 800, 200, 904)
    # stray single fibres everywhere
    r_ = random.Random(99)
    for i in range(46):
        x, y = r_.uniform(60, 964), r_.uniform(90, 930)
        if 360 < x < 664 and 150 < y < 780:
            continue
        a = r_.uniform(0, 6.28)
        ln = r_.uniform(10, 26)
        line(d, [(x, y), (x + ln * math.cos(a), y + ln * math.sin(a))],
             fill=FLUFF, width=3.4)


def caption(d):
    text = "IT WAS LIKE THAT WHEN I SAT DOWN."
    try:
        font = ImageFont.load_default(size=int(43 * S))
    except TypeError:
        font = ImageFont.load_default()
    box = d.textbbox((0, 0), text, font=font)
    tw = box[2] - box[0]
    rrect(d, [512 - tw / (2 * S) - 34, 938, 512 + tw / (2 * S) + 34,
              1006], 20, fill=(43, 32, 28))
    d.text((sc(512) - tw / 2 - box[0], sc(972) - (box[3] - box[1]) / 2
            - box[1]), text, font=font, fill=(255, 246, 226))


def main():
    img = Image.new("RGB", (W, W), WALL)
    d = ImageDraw.Draw(img)
    room(d)
    sofa(d)
    # exploded centre seat cushion: two deflated halves either side
    torn_flap(d, 228, 652, 330, 176, -1, 41)
    torn_flap(d, 796, 652, 330, 176, 1, 42)
    # halo of stuffing ringing the throne
    for i in range(14):
        t = math.pi * (0.06 + 0.88 * i / 13)
        x = 512 + 268 * math.cos(t)
        y = 386 - 252 * math.sin(t)
        tuft(d, x, y, 24 + 9 * math.sin(t), 1000 + i)
    dog(d)
    fluff_storm(d)
    # torn-open mouths of the two cushion halves, kept readable in
    # the foreground: dark hollow, jagged fabric teeth, stuffing out
    for cx, seed in ((196, 1200), (828, 1201)):
        mouth = blob(cx, 646, 74, 52, wob=0.32, n=22, phase=seed)
        poly(d, mouth, fill=TEAL_XD)
        teeth = []
        for i in range(26):
            t = 2 * math.pi * i / 26
            rad = 1.18 if i % 2 == 0 else 0.96
            teeth.append((cx + 78 * rad * math.cos(t),
                          646 + 56 * rad * math.sin(t)))
        line(d, teeth + [teeth[0]], fill=TEAL_L, width=7)
        line(d, teeth + [teeth[0]], fill=INK, width=2)
        tuft(d, cx - 30, 622, 30, seed + 5)
        tuft(d, cx + 34, 660, 26, seed + 6)
    # foreground tufts overlapping paws and cushion rims
    tuft(d, 330, 792, 38, 1100)
    tuft(d, 700, 788, 36, 1101)
    tuft(d, 512, 824, 34, 1102)
    caption(d)
    img = img.resize((1024, 1024), Image.LANCZOS)
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out, "PNG", optimize=True)


if __name__ == "__main__":
    main()
