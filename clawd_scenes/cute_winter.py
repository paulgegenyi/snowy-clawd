"""Calm Cute and Winter fun scenes: Clawd keeping company with a robin on his paw,
a teddy, a heart balloon and a telescope under the stars; lying in a snow angel,
gliding on a frozen pond, swaying with a penguin friend and peeking out of his
igloo. Each is one quiet situation that simply loops."""

import math

from clawd_kit import *  # noqa: F403

PX, PY = 1 / 6, 1 / 13
DX, DY = 2 / 6, 2 / 13
WORD_BLUE = "#4f8fd6"
DEEP_GOLD = "#d99a1e"
RED = "#e5484d"
RED_DARK = "#b8343f"
SNOW_SHADE = "#dde6f0"
ROBIN_RED = "#e8552d"
TOE = "#a8492f"


def sprite(out, x, y, rows, ink, flip=False, pw=DX, ph=DY):
    """Pixel art from strings, one character a dot ('.' is empty), runs merged."""
    for r, row in enumerate(rows):
        if flip:
            row = row[::-1]
        c = 0
        while c < len(row):
            ch, start = row[c], c
            while c < len(row) and row[c] == ch:
                c += 1
            if ch != ".":
                out.append((x + start * pw, y + r * ph, (c - start) * pw, ph, ink[ch]))


def lerp(a, b, k):
    """a to b as k goes 0 to 1."""
    return a + (b - a) * k


def ease(k):
    """A smooth 0..1 ramp."""
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def wave(t, period, size):
    """A gentle back-and-forth of the given size, snapped to whole screen pixels."""
    return round(size * math.sin(2 * math.pi * t / period) * 6) / 6


def flake(out, x, y, big=False):
    """A snow clump with a blue-grey rim, so it shows on light and dark."""
    w, h = (0.9, 0.42) if big else (0.6, 0.28)
    out += [(x - w / 2, y - h / 2, w, h, SNOW_EDGE), (x - w / 2 + PX, y - h / 2 + PY, w - 2 * PX, h - 2 * PY, SNOW)]


def snowfall(out, t, cycle, n, x0, x1, seed=0):
    """n flakes drifting down through the room, the same flakes every frame, looping with the scene."""
    for i in range(n):
        x = x0 + (mix(i * 31 + seed) % int((x1 - x0) * 10)) / 10 + 0.35 * math.sin(2 * math.pi * (2 * t / cycle + i / 3))
        y = 0.2 + ((t / cycle * 8.6 * (1 + i % 2)) + (mix(i * 17 + seed) % 86) / 10) % 8.6
        out += [(x - 0.25, y - 0.11, 0.5, 0.23, SNOW_EDGE), (x - 0.25 + PX, y - 0.11 + PY, 0.5 - 2 * PX, 0.23 - 2 * PY, SNOW)]


def puff(out, cx, cy, k, n=8, rx=7.5, ry=2.8):
    """A ring of snow bits bursting out round (cx, cy) as k goes 0 to 1."""
    grow = 0.55 + 0.45 * min(1.0, k)
    for i in range(n):
        a = i * 2 * math.pi / n + 0.4
        flake(out, cx + math.cos(a) * rx * grow, cy + math.sin(a) * ry * grow, big=i % 2 == 0)


def snow_ground(rects):
    """Snow along the floor, its top outlined so it shows on a light background."""
    rects += [(0, 7.95, 40, 1.05, SNOW), (0, 7.9, 40, 0.09, SNOW_EDGE)]
    for k, (sx, sy) in enumerate([(2.5, 8.5), (9.0, 8.7), (15.5, 8.45), (22.0, 8.65), (28.5, 8.5), (35.0, 8.7)]):
        rects.append((sx, sy, 1.6 + (k % 2) * 0.8, 0.09, SNOW_EDGE))


def rising(glyphs, t, start, x, y, mark, colour, length=14):
    """One small symbol drifting up from (x, y) for `length` ticks from `start`."""
    if start <= t < start + length:
        glyphs.append((x + 0.15 * math.sin((t - start) * 0.6), y - (t - start) * 0.11, mark, colour))


def legs_bottom(p):
    """Where each of his four legs ends, for the pose in p."""
    y = p["y"] + (0.6 if p["legs"] == "tuck" else 0)
    out = []
    for lx in (4, 6, 11, 13):
        first = lx in (4, 11)
        h = 1.0
        if p["legs"] == "tuck":
            h = 0.4
        elif (p["legs"] == "stepA" and first) or (p["legs"] == "stepB" and not first):
            h = 0.5
        elif p["legs"] == "dangleA":
            h = 1.6 if first else 1
        elif p["legs"] == "dangleB":
            h = 1 if first else 1.6
        out.append((p["x"] + lx, y + 4 + h))
    return out


ROBIN_INK = {"b": "#8a5a3c", "d": "#5e3b26", "r": ROBIN_RED, "w": "#f1e8da", "k": EYE, "y": "#e9a23b",
             "l": "#6e4630"}
ROBIN = {
    "sit": ["...bbbb.......",
            "..bbbbbbb.....",
            ".brkrbbbbb...d",
            "yyrrrrbbbbb.dd",
            ".rrrrrbbbbbddd",
            ".rrrrrrbddddd.",
            ".rrrrrrdddd...",
            "..rrrrwddd....",
            "...wwwwd......",
            "....l..l......"],
    "peck": ["..............",
             "......bbb.....",
             "....bbbbbb...d",
             "..bbbbbbbbb.dd",
             ".brkrbbbbbbddd",
             ".rrrrrbbddddd.",
             "yrrrrrbdddd...",
             "yyrrrrwddd....",
             "...wwwwd......",
             "....l..l......"],
    "fluff": ["...bbbbb......",
              "..bbbbbbbb....",
              ".brkrbbbbbb..d",
              "yyrrrrbbbbbbdd",
              "rrrrrrbbbbbddd",
              "rrrrrrrbddddd.",
              "rrrrrrrdddddd.",
              ".rrrrrwdddd...",
              "..wwwwwwd.....",
              "....l..l......"],
    "up": ["......dd......",
           "....bbddd.....",
           "..bbbbbdd.....",
           ".brkrbbbbb...d",
           "yyrrrrbbbbbddd",
           ".rrrrrbbbbdd..",
           "..rrrrwbbb....",
           "...wwwwb......",
           "....l..l......",
           ".............."],
}
PERCH = (17.6, 4.75)


def robin(out, x, feet, pose="sit", right=False):
    """A robin: brown back, orange-red face and breast; (x, feet) is its left edge and feet."""
    sprite(out, x, feet - 10 * DY, ROBIN[pose], ROBIN_INK, flip=right)


def crumbs(front):
    """Three breadcrumbs on his held-out paw."""
    for cx in (16.3, 16.85, 17.35):
        front += [(cx, 4.6, 0.34, 0.15, "#d49a4a"), (cx + PX, 4.6, PX, 0.08, "#f0c987")]


def perched(t):
    """What the robin on his paw is doing at tick t of the loop: pose and whether it faces out."""
    if t in (10, 11, 14, 15, 60, 61):
        return "peck", False
    if 30 <= t < 36:
        return "fluff", False
    if 46 <= t < 58:
        return "sit", True
    return "sit", False


def bird_draw(t, live, p, rects, front, glyphs):
    pose, out = perched(t)
    p.update(right="lift", eyes="happy" if 50 <= t < 62 else "right", blink=t in (8, 40))
    crumbs(front)
    robin(front, PERCH[0] - (1 if out else 0), PERCH[1], pose, out)
    rising(glyphs, t, 48, 21.5, 2.3, "♪", NOTE, 8)
    if (live // 72) % 2:
        rising(glyphs, t, 62, CX + 9.2, 1.8, "♥", HEART, 9)


def bird_lift(t, base_t, p, rects, front, glyphs):
    p.update(eyes="up", left="side")
    robin(front, 14.6, 2.5, "up" if (t // 3) % 2 else "sit")
    glyphs.append((CX + 19.6, 0.3, "tweet!", ROBIN_RED))


def bird_pet(t, base_t, p, rects, front, glyphs):
    hop = [0, -0.35, -0.6, -0.35, 0, 0, -0.35, -0.6, -0.35, 0]
    p.update(right="lift", eyes="happy" if t >= 6 else "right")
    crumbs(front)
    robin(front, PERCH[0] - 1, PERCH[1] + (hop[t] if t < len(hop) else 0), "sit", True)
    rising(glyphs, t, 1, 21.6, 2.4, "♪", NOTE, 6)
    rising(glyphs, t, 7, 21.4, 2.6, "♥", HEART, 16)


TEDDY_INK = {"F": "#9c6539", "f": "#6e4428", "p": "#d99a6c", "m": "#e3bf8f", "n": "#3a2418", "k": EYE,
             "R": RED, "B": RED_DARK, "b": "#d6a877"}
TEDDY = ["...ff.....ff...",
         "..fppf...fppf..",
         "...fpFFFFFpf...",
         "...FFFFFFFFF...",
         "...FFFFFFFFF...",
         "..FFkFFFFFkFF..",
         "..FFFFmmmFFFF..",
         "..FFFmmnmmFFF..",
         "...FFmmmmmFF...",
         "....FFFFFFF....",
         "...RRRBBRRR....",
         "..FFFFbbbFFFF..",
         ".FFFFbbbbbFFFF.",
         "FFFFFbbbbbFFFFF",
         "FFf.FbbbbbF.fFF",
         "....FFbbbFF....",
         "...FFFFFFFFF...",
         "..pppF...Fppp..",
         "..fff.....fff.."]
TX, TY = 0.5, 3 / 13


def hug(front, p, nudge=0.0):
    """A big teddy bear held against his front, his two paws round its arms."""
    tx, ty = p["x"] + 5.25 + nudge, p["y"] + 1.6
    sprite(front, tx, ty, TEDDY, TEDDY_INK, pw=TX, ph=TY)
    for px in (tx - 0.4, tx + 5.95):
        py = ty + 12 * TY + 0.05
        front += [(px - PX, py - PY, 1.95 + 2 * PX, 0.62 + 2 * PY, TOE), (px, py, 1.95, 0.62, BODY),
                  (px + 0.65, py + 0.3, PX, 0.32, TOE), (px + 1.3, py + 0.3, PX, 0.32, TOE)]


def teddy_draw(t, live, p, rects, front, glyphs):
    snug = t < 16 or 40 <= t < 56
    p.update(x=CX + wave(t, 64, 0.5), left="none", right="none", legs="tuck",
             eyes="closed" if snug else "happy")
    hug(front, p)
    rising(glyphs, t, 22, CX + 17.4, 3.2, "♥", HEART)


def teddy_lift(t, base_t, p, rects, front, glyphs):
    p.update(eyes="closed", left="none", right="none")
    hug(front, p)
    glyphs.append((CX + 17.5, 0.5, "teddy!", HEART))


def teddy_pet(t, base_t, p, rects, front, glyphs):
    p.update(left="none", right="none", legs="tuck", eyes="happy")
    hug(front, p, [0, 0.17, 0, -0.17][t % 4] if t < 10 else 0)
    y = p["y"] + 0.6
    front += [(p["x"] + 3.6, y + 2.25, 1.3, 0.4, PINK), (p["x"] + 13.1, y + 2.25, 1.3, 0.4, PINK)]
    rising(glyphs, t, 4, CX + 8.45, 3.1, "♥", HEART, 18)


BALLOON_INK = {"R": RED, "D": RED_DARK, "W": "#ffc2cb"}
BALLOON = ["..RRR.....RRR..",
           ".RRRRR...RRRRR.",
           "RRWWRRR.RRRRRRD",
           "RWWRRRRRRRRRRRD",
           "RWRRRRRRRRRRRRD",
           "RRRRRRRRRRRRRDD",
           ".RRRRRRRRRRRDD.",
           "..RRRRRRRRRDD..",
           "...RRRRRRRDD...",
           "....RRRRRDD....",
           ".....RRRDD.....",
           "......RDD......",
           ".......D.......",
           "......DDD......"]


def balloon(front, bx, by, hx, hy, sway=0.35):
    """The heart balloon centred on bx, top at by, its string down to the paw at (hx, hy)."""
    sprite(front, bx - 2.5, by, BALLOON, BALLOON_INK)
    x0, y0, n = bx - 0.08, by + 14 * DY, 20
    for i in range(n + 1):
        k = i / n
        front.append((lerp(x0, hx, k) + math.sin(math.pi * k) * sway, lerp(y0, hy, k), 0.2, 0.17, INK))


def float_spot(t):
    """Where the balloon bobs at tick t (centre x, top y)."""
    return 22.0 + 0.5 * math.sin(2 * math.pi * t / 60), 0.32 + 0.2 * math.sin(2 * math.pi * t / 30)


def balloon_draw(t, live, p, rects, front, glyphs):
    bx, by = float_spot(t)
    p.update(right="hold", blink=t in (9, 47), eyes="happy" if 22 <= t < 36 else "up")
    balloon(front, bx, by, CX + 17.6, CY + 2)
    if (live // 60) % 2:
        rising(glyphs, t, 38, CX + 0.5, 3.0, "♥", HEART)


def balloon_lift(t, base_t, p, rects, front, glyphs):
    bx, by = float_spot(base_t + t * 2)
    p.update(left="up", right="hold", eyes="up")
    balloon(front, bx, by, CX + 17.6, CY + 2, sway=0.15)
    glyphs.append((CX + 24.5, 0.5, "up we go!", RED))


def balloon_pet(t, base_t, p, rects, front, glyphs):
    bx, by = float_spot(base_t)
    arc = [0, 0.3, 0.55, 0.65, 0.55, 0.3, 0.05, -0.1, 0]
    boop = t < 3
    p.update(right="out" if boop else "hold", eyes="open" if boop else "big", glint=HEART)
    balloon(front, bx, by + (arc[t] if t < len(arc) else 0), CX + 17.6, CY + (1.25 if boop else 2))
    if 3 <= t < 14 and t % 4 < 2:
        glyphs.append((bx + 2.4, 1.6, "✦", HEART))
    rising(glyphs, t, 5, CX + 0.5, 3.0, "♥", HEART, 18)


TUBE, TUBE_LIGHT, TUBE_DARK = "#4a6fa5", "#7d9fd1", "#2f4c78"
BRASS, BRASS_LIGHT, LENS = "#c9962e", "#efc25a", "#bfe3ff"
STAR_RIM, STAR_MID = "#d99a1e", "#ffe48a"
STARS = [(18.0, 1.0), (21.5, 0.4), (26.8, 0.3), (29.6, 1.6), (33.2, 0.6), (36.2, 2.4), (38.4, 0.9),
         (31.0, 3.6), (8.5, 0.4), (13.6, 1.4)]
HEART_STARS = [(31.5, 1.0), (32.4, 0.4), (33.6, 0.45), (34.2, 1.2), (33.6, 2.1), (32.5, 2.9), (31.5, 3.5),
               (30.5, 2.9), (29.4, 2.1), (28.8, 1.2), (29.4, 0.45), (30.6, 0.4), (31.5, 1.0)]


def telescope(rects):
    """A blue telescope on a wooden tripod, its eyepiece at his eye."""
    ex, ey = 16.9, 4.45
    for i in range(17):
        x, th, yc = ex + i * 0.5, 0.55 + i * 0.022, ey - i * 0.18
        brass = i in (5, 11)
        rects += [(x, yc - th / 2, 0.52, th, BRASS if brass else TUBE),
                  (x, yc - th / 2, 0.52, 0.1, BRASS_LIGHT if brass else TUBE_LIGHT),
                  (x, yc + th / 2 - 0.1, 0.52, 0.1, TUBE_DARK)]
    lx, ly = ex + 8.5, ey - 17 * 0.18
    rects += [(lx, ly - 0.6, 0.5, 1.2, BRASS), (lx + 0.17, ly - 0.42, 0.25, 0.84, LENS),
              (ex - 0.6, ey - 0.22, 0.65, 0.44, "#3a3f4a")]
    mx, my = ex + 4.25, ey - 8 * 0.18 + 0.38
    rects.append((mx - 0.45, my, 0.9, 0.45, SOCKET))
    for fx in (mx - 2.2, mx, mx + 2.2):
        n = 10
        for k in range(n):
            rects.append((lerp(mx, fx, k / n) - 0.12, lerp(my + 0.45, 8.0, k / n), 0.25, (8.0 - my) / n, WOOD))
        rects.append((fx - 0.25, 7.85, 0.5, 0.15, WOOD_DARK))


def twinkle(rects, sx, sy, big):
    """A star of four shapes: a four-point sparkle when bright, a small cross when dim."""
    arm = 3 if big else 1
    rects += [(sx - arm * PX, sy, (2 * arm + 1) * PX, PY, STAR_RIM), (sx, sy - arm * PY, PX, (2 * arm + 1) * PY, STAR_RIM),
              (sx - PX, sy - PY, 3 * PX, 3 * PY, STAR_RIM if big else "#c08a1a"), (sx, sy, PX, PY, STAR_MID if big else STAR_RIM)]


def sky(rects, t, all_big=False, clear=None):
    """Twinkling stars and a crescent moon; `clear` is an x range left empty."""
    for i, (sx, sy) in enumerate(STARS):
        if not (clear and clear[0] <= sx <= clear[1]):
            twinkle(rects, sx, sy, all_big or (t + i * 7) % 16 < 9)
    cx, cy, r = 2.6, 1.3, 1.5
    rows = 8
    height = r * 2 * 6 / 13
    for i in range(rows):
        dy = -height / 2 + (i + 0.5) * height / rows
        outer = (max(0.0, r * r - (dy * 13 / 6) ** 2)) ** 0.5
        inner = (max(0.0, (r * 0.85) ** 2 - ((dy + 0.12) * 13 / 6) ** 2)) ** 0.5
        right = min(cx + outer, cx + 0.8 - inner) if inner > 0 else cx + outer
        if right > cx - outer:
            rects.append((cx - outer, cy + dy - height / rows / 2, right - cx + outer, height / rows + 0.01, STAR_RIM))
            rects.append((cx - outer + 0.17, cy + dy - height / rows / 2, max(0.0, right - cx + outer - 0.34),
                          height / rows + 0.01, GOLD))


def shooting_star(front, k):
    """A shooting star gliding across the sky, k from 0 to 1."""
    hx, hy = lerp(39.5, 27.2, k), lerp(0.2, 1.25, k)
    for i in range(9):
        if hx + 0.92 + i * 0.6 <= 40:
            front.append((hx + 0.3 + i * 0.6, hy + 0.12 - i * 0.04, 0.62, max(0.08, 0.3 - i * 0.03),
                          ["#fff6c8", "#ffe48a", "#f6d36a", GOLD, GOLD, "#e9be52", "#e0b04a", "#d9a540", "#d39d3a"][i]))
    front += [(hx - 0.17, hy - 0.02, 0.6, 0.36, STAR_RIM), (hx, hy + 0.06, 0.3, 0.2, "#fff6c8")]


def stars_draw(t, live, p, rects, front, glyphs):
    sky(rects, live)
    telescope(rects)
    peeking = t < 56 or t >= 88
    passing = (live // 96) % 3 == 2 and 62 <= t < 73
    if peeking:
        p.update(right="out", eyes="wink" if t < 56 or t >= 90 else "right")
    else:
        p.update(eyes="big" if passing else "up", glint=GOLD, blink=t == 78)
    if peeking and t % 16 < 3:
        front.append((25.55, 1.0, 0.2, 0.3, "#ffffff"))
    if passing:
        shooting_star(front, (t - 62) / 10)


def stars_lift(t, base_t, p, rects, front, glyphs):
    sky(rects, t, all_big=t % 6 < 3, clear=(26.5, 36.0))
    telescope(rects)
    p.update(eyes="big", glint=GOLD)
    glyphs.append((CX + 26.5, 2.2, "closer!", DEEP_GOLD))


def stars_pet(t, base_t, p, rects, front, glyphs):
    """A click joins the stars up into a heart-shaped constellation."""
    sky(rects, t, clear=(28.0, 35.0))
    telescope(rects)
    p.update(eyes="big", glint=HEART, mouth_o=t < 10)
    joined = min(len(HEART_STARS) - 1, t)
    dot = HEART if t >= 14 and t % 4 < 2 else STAR_RIM
    for (x0, y0), (x1, y1) in zip(HEART_STARS[:joined], HEART_STARS[1:joined + 1]):
        steps = max(2, int(math.hypot(x1 - x0, (y1 - y0) * 13 / 6) / 0.45))
        for k in range(1, steps):
            front.append((lerp(x0, x1, k / steps) - PX, lerp(y0, y1, k / steps) - PY / 2, 2 * PX, PY, dot))
    for sx, sy in HEART_STARS[:joined + 1]:
        twinkle(front, sx, sy, True)
    rising(glyphs, t, 9, CX + 0.5, 3.0, "♥", HEART, 16)


DENT, DENT_RIM = "#cbd8e8", "#93a9c4"
BANK = [(14.4, 8.0), (15.2, 6.1), (16.0, 4.1), (16.9, 2.6), (17.9, 1.55), (19.4, 0.9), (22.0, 0.55),
        (26.0, 0.42), (30.0, 0.48), (34.0, 0.6), (36.4, 0.95), (37.9, 1.6), (39.1, 2.9), (40.6, 5.5)]
LIE = (18.8, 2.95)
SWEEP = ["up", "out", "side", "out"]


def bank_top(x):
    for (x0, y0), (x1, y1) in zip(BANK, BANK[1:]):
        if x0 <= x <= x1:
            return lerp(y0, y1, (x - x0) / (x1 - x0))
    return 8.0


def snowbank(rects):
    """A deep, rounded drift of snow on the right, outlined and shaded at its foot."""
    cols = [(14.5 + i, bank_top(15.0 + i)) for i in range(26)]
    cols[-1] = (39.5, bank_top(39.75))
    for i, (x, top) in enumerate(cols):
        w = 0.5 if i == len(cols) - 1 else 1.0
        rects += [(x, top, w, 8.0 - top, SNOW), (x, 7.4, w, 0.55, SNOW_SHADE), (x, top, w, 0.1, SNOW_EDGE)]
        left = cols[i - 1][1] if i else 8.0
        if left > top:
            rects.append((x, top, PX, left - top + 0.1, SNOW_EDGE))
        right = cols[i + 1][1] if i + 1 < len(cols) else top
        if right > top:
            rects.append((x + w - PX, top, PX, right - top + 0.1, SNOW_EDGE))


def dent(rects, x0, y0):
    """The angel he has made in the drift: his body and beanie, a skirt, and two feathered wings."""
    shapes = [(x0 + 2.6, y0 - 0.15, 12.8, 4.3), (x0 + 4.6, y0 - 1.65, 8.8, 1.6), (x0 + 7.8, y0 - 2.35, 2.4, 0.8)]
    for j in range(3):
        w = 11 + j * 2.2
        shapes.append((x0 + 9 - w / 2, y0 + 4.1 + j * 0.32, w, 0.33))
    lines = []
    rx, ry, n = 5.0, 4.4, 10
    for side in (-1, 1):
        px, py = x0 + (2.8 if side < 0 else 15.2), y0 + 2.8
        for i in range(n):
            dy = (i + 0.5) * ry / n
            half = rx * math.sqrt(max(0.0, 1 - (dy / ry) ** 2)) - (0.35 if i % 2 else 0)
            shapes.append((px - half if side < 0 else px, py - (i + 1) * ry / n, half, ry / n + 0.01))
        for a in (0.45, 1.0):
            for r in range(4, 10, 2):
                k = r / 11
                lines.append((px + side * math.cos(a) * rx * k - 0.17, py - math.sin(a) * ry * k - 0.08))
    for x, y, w, h in shapes:
        rects.append((x - PX, y - PY, w + 2 * PX, h + 2 * PY, DENT_RIM))
    for x, y, w, h in shapes:
        rects.append((x, y, w, h, DENT))
    for x, y in lines:
        rects.append((x, y, 0.34, 0.15, DENT_RIM))


def halo(rects, cx, cy, colour):
    rects += [(cx - 1.2, cy, 2.4, 0.1, colour), (cx - 1.2, cy + 0.4, 2.4, 0.1, colour),
              (cx - 1.55, cy + 0.08, 0.36, 0.34, colour), (cx + 1.2, cy + 0.08, 0.36, 0.34, colour)]


def angel_scene(rects, t):
    """The drift with his snow angel in it and a little halo above."""
    snow_ground(rects)
    snowbank(rects)
    dent(rects, *LIE)
    halo(rects, LIE[0] + 9, 0.05, GOLD if (t // 8) % 3 == 0 else DEEP_GOLD)


def angel_draw(t, live, p, rects, front, glyphs):
    angel_scene(rects, t)
    arms = SWEEP[(t // 6) % 4]
    p.update(x=LIE[0], y=LIE[1], hat=True, left=arms, right=arms,
             legs="dangleA" if arms == "side" else "stand", eyes="happy" if 24 <= t < 40 else "closed")
    snowfall(front, t, 72, 10, 1.0, 39.0, seed=3)
    if t % 6 < 2:
        x, y = LIE
        spots = {"up": ((x + 1.6, y - 0.8), (x + 16.4, y - 0.8)), "out": ((x - 0.4, y + 1.0), (x + 18.4, y + 1.0)),
                 "side": ((x + 0.6, y + 2.9), (x + 17.4, y + 2.9))}[arms]
        for fx, fy in spots:
            flake(front, fx, fy - (t % 6) * 0.2)
    if (live // 72) % 2:
        rising(glyphs, t, 44, CX + 2, 2.8, "♥", HEART)


def angel_lift(t, base_t, p, rects, front, glyphs):
    angel_scene(rects, base_t)
    flap = (t // 3) % 2
    p.update(hat=True, left="out" if flap else "up", right="up" if flap else "out")
    for fx, fy in ((CX + 4.8, CY + 0.3), (CX + 13.2, CY + 0.5), (CX + 9, CY + 3.4), (CX + 15.6, CY + 3.0)):
        flake(front, fx, fy, big=True)
    for i in range(3):
        flake(front, CX + 5.5 + i * 3.4, CY + 5.0 + ((t + i * 4) % 10) * 0.08)
    glyphs.append((CX - 0.8, 0.0, "angel!", WORD_BLUE))


def angel_pet(t, base_t, p, rects, front, glyphs):
    angel_scene(rects, base_t)
    p.update(x=LIE[0], y=LIE[1], hat=True, eyes="closed" if t < 10 else "happy")
    if t < 8:
        p.update(squish=True, legs="tuck", left="out", right="out")
        puff(front, LIE[0] + 9, LIE[1] + 2.4, t / 5, n=10)
    if 2 <= t < 14:
        glyphs.append((CX + 1, 1.0, "poof!", WORD_BLUE))
    rising(glyphs, t, 10, CX + 2, 3.0, "♥", HEART, 15)


ICE_FILL, ICE_RIM, ICE_DEEP, ICE_SHINE = "#a9d3f2", "#7fb3e0", "#5b8fc4", "#e6f3fc"
SKATE_RED = "#c8414b"
SCARF = (PINE, "#efe9df")


def mound(rects, x0, x1, top):
    """A rounded heap of snow from x0 to x1 standing on the floor, outlined."""
    rows = [(x0 + 0.7, top, x1 - x0 - 1.4, 0.3), (x0 + 0.25, top + 0.22, x1 - x0 - 0.5, 0.3),
            (x0, top + 0.45, x1 - x0, 9 - top - 0.45)]
    for x, y, w, h in rows:
        rects.append((x - PX, y - PY, w + 2 * PX, h + PY, SNOW_EDGE))
    for x, y, w, h in rows:
        rects.append((x, y, w, h, SNOW))


def pond(rects):
    """A frozen pond along the floor, a snow heap and a little pine on the right."""
    rects += [(1.4, 7.75, 33.4, 1.2, ICE_RIM), (0.9, 8.0, 34.4, 0.75, ICE_RIM),
              (1.6, 7.85, 33.0, 1.0, ICE_FILL), (1.1, 8.05, 34.0, 0.6, ICE_FILL),
              (1.6, 8.75, 33.0, 0.1, ICE_DEEP)]
    for sx in (5.5, 13.0, 21.5, 29.0):
        rects += [(sx, 8.12, 1.0, 0.08, ICE_SHINE), (sx + 0.6, 8.32, 1.4, 0.08, ICE_SHINE)]
    rects += [(36.9, 6.6, 0.8, 0.9, TRUNK)]
    for top, left, width in ((5.3, 35.4, 3.8), (4.0, 35.9, 2.8), (2.9, 36.4, 1.8), (2.1, 36.9, 0.8)):
        rects += [(left, top, width, 1.35, PINE), (left, top + 1.2, width, 0.15, PINE_DARK),
                  (left + 0.2, top, width * 0.45, 0.14, SNOW), (left + width * 0.6, top + 0.05, width * 0.3, 0.12, SNOW)]
    mound(rects, 33.8, 39.83, 7.2)


def skates(front, p, facing=1):
    """Little red skates with steel blades on all four of his feet."""
    for lx, bottom in legs_bottom(p):
        front += [(lx - 0.15, bottom - 0.5, 1.3, 0.5, SKATE_RED), (lx - 0.15, bottom - 0.5, 1.3, 0.1, "#efe9df"),
                  (lx + 0.1, bottom, PX, 0.1, STEEL_DARK), (lx + 0.75, bottom, PX, 0.1, STEEL_DARK),
                  (lx - 0.35, bottom + 0.1, 1.7, 0.16, STEEL_DARK), (lx - 0.2, bottom + 0.1, 1.4, PY, STEEL),
                  (lx + 1.35 if facing > 0 else lx - 0.52, bottom - 0.04, PX, 0.2, STEEL_DARK)]


def scarf(front, p, trail, t):
    """A green-and-cream striped scarf whose tail streams out behind him (trail -1 left, 1 right)."""
    x, s = p["x"], 0.75 if p.get("squish") else 0
    y = p["y"] + (0.6 if p["legs"] == "tuck" else 0) + s
    left, width = x + 3 - (1 if s else 0), 12 + (2 if s else 0)
    for k in range(width):
        front.append((left + k, y + 2.55 - s / 2, 1, 0.5, SCARF[k % 2]))
    start = left - 1.0 if trail < 0 else left + width
    for k in range(3):
        front.append((start + trail * k * 0.95, y + 2.62 + k * 0.1 + 0.14 * math.sin(t * 0.7 + k * 1.4), 1.05, 0.44,
                       SCARF[k % 2]))
    tip = start + trail * 3 * 0.95 + (0.9 if trail < 0 else 0)
    for k in range(3):
        front.append((tip + k * 0.34 * trail, y + 2.95 + 0.14 * math.sin(t * 0.7 + 4.2), PX, 0.2, SCARF[1]))


def glide(t):
    """His x on the pond at tick t, which way he faces, and how fast he is going (0 to 1)."""
    if t < 44:
        k = t / 44
        return lerp(2.0, 17.0, ease(k)), 1, math.sin(math.pi * k)
    if t < 48:
        return 17.0, 1, 0.0
    if t < 92:
        k = (t - 48) / 44
        return lerp(17.0, 2.0, ease(k)), -1, math.sin(math.pi * k)
    return 2.0, -1, 0.0


def skate_draw(t, live, p, rects, front, glyphs):
    pond(rects)
    x, facing, speed = glide(t)
    pushing = speed > 0.45
    p.update(x=x, hat=True, eyes=("right" if facing > 0 else "left") if speed > 0.1 else "open",
             left="out" if speed > 0.1 else "side", right="out" if speed > 0.1 else "side",
             legs=["stepA", "stand", "stepB", "stand"][(t // 5) % 4] if pushing else "stand", blink=t in (46, 94))
    skates(front, p, facing)
    scarf(front, p, -facing, t)
    if pushing and p["legs"] != "stand":
        fx = x + (2.6 if facing > 0 else 15.2)
        for i in range(2):
            front.append((fx - facing * i * 0.5, 7.95 - i * 0.12, 0.3, 0.12, ICE_RIM))
    if (live // 96) % 2:
        rising(glyphs, t, 20, x + 17.4 if facing > 0 else x - 1.2, 3.0, "♪", NOTE, 12)


def skate_lift(t, base_t, p, rects, front, glyphs):
    pond(rects)
    p.update(hat=True, eyes="wide", left="out", right="out", legs="dangleA" if t % 2 else "dangleB")
    skates(front, p)
    scarf(front, p, 1 if (t // 2) % 2 else -1, t)
    glyphs.append((CX + 17.5, 0.4, "wobbly!", WORD_BLUE))


def skate_pet(t, base_t, p, rects, front, glyphs):
    pond(rects)
    x, facing, _ = glide(base_t)
    if t < 4:
        p.update(x=x + t * 0.2, legs="stepA", left="up", right="up", eyes="wide")
    else:
        p.update(x=x + 0.8, legs="tuck", squish=t < 8, eyes="closed" if t < 18 else "happy")
    p["hat"] = True
    skates(front, p, facing)
    scarf(front, p, -facing, t)
    if 6 <= t < 18:
        for i in range(3):
            a = t * 0.7 + i * 2 * math.pi / 3
            glyphs.append((p["x"] + 8.4 + math.cos(a) * 3.2, 0.6 + math.sin(a) * 0.5, "✦", DEEP_GOLD))
    side = p["x"] + 17.5 if p["x"] < 12 else p["x"] - 5.5
    if 4 <= t < 14:
        glyphs.append((side, 1.2, "oops!", WORD_BLUE))
    rising(glyphs, t, 10, side + 1, 3.2, "♥", HEART, 15)


PENGUIN_INK = {"N": "#46597d", "n": "#7088b0", "W": "#f5f8fc", "e": "#b9c3cf", "k": EYE, "O": CARROT,
               "p": PINK}
PENGUIN = ["......NNNN......",
           "....NnnNNNNN....",
           "...NnNNNNNNNN...",
           "...NNWWNNWWNN...",
           "..NNWWWWWWWWNN..",
           "..NNWkWWWWkWNN..",
           "..NNWkWOOWkWNN..",
           "..NNpWWOOWWpNN..",
           "..NNWWWWWWWWNN..",
           "..NWWWWWWWWWWN..",
           "..NWWWWWWWWWWN..",
           "..NWWWWWWWWWWN..",
           "..NNWWWWWWWWNN..",
           "...NNWWWWWWNN...",
           "....NNNNNNNN...."]
FLIPPERS = {"down": [(1, 8, 1, 4), (0, 10, 1, 3)],
            "out": [(0, 8, 2, 1), (-2, 7, 2, 1)],
            "up": [(1, 4, 1, 5), (0, 2, 1, 4)],
            "hand": [(0, 7, 2, 2), (-1, 6, 2, 1)]}
BUDDY = 20.3


def penguin(out, x, feet, left="down", right="down"):
    """A little penguin facing us, x its left edge; flippers 'down', 'out', 'up' or 'hand'."""
    top = feet - 16 * DY
    sprite(out, x, top, PENGUIN, PENGUIN_INK)
    for side, kind in ((-1, left), (1, right)):
        for c, r, w, h in FLIPPERS[kind]:
            if side > 0:
                c = 16 - c - w
            out.append((x + c * DX, top + r * DY, w * DX, h * DY, PENGUIN_INK["N"]))
    out += [(x + 4 * DX, top + 15 * DY, 3 * DX, DY, CARROT), (x + 9 * DX, top + 15 * DY, 3 * DX, DY, CARROT)]


def penguin_draw(t, live, p, rects, front, glyphs):
    snow_ground(rects)
    sway = wave(t, 40, 0.34)
    flapping = 50 <= t < 58
    p.update(x=CX + sway, hat=True, right="type", blink=t == 10,
             eyes="right" if t < 20 or 48 <= t < 64 else "happy")
    penguin(front, BUDDY + sway, 8.0, "hand", ("up" if t % 4 < 2 else "out") if flapping else "down")
    snowfall(front, t, 80, 8, 1.0, 39.0, seed=11)
    if t in (30, 31, 70):
        top = 8.0 - 16 * DY
        front += [(BUDDY + sway + c * DX, top + 5 * DY, DX, DY, PENGUIN_INK["W"]) for c in (5, 10)]
    if (live // 80) % 2 == 0:
        rising(glyphs, t, 24, 19.0, 3.6, "♥", HEART)


def penguin_lift(t, base_t, p, rects, front, glyphs):
    snow_ground(rects)
    p.update(hat=True, eyes="right", right="out")
    wing = "up" if t % 2 else "out"
    penguin(front, 21.0, 8.0 - [0, 0.5, 0.8, 0.5][t % 4], wing, wing)
    glyphs.append((CX + 17.5, 0.4, "buddy!", WORD_BLUE))


def penguin_pet(t, base_t, p, rects, front, glyphs):
    snow_ground(rects)
    p.update(hat=True, eyes="happy", squish=t in (2, 3))
    wing = "up" if t % 2 else "down"
    hop = [0, 0.4, 0.7, 0.4, 0, 0, 0.4, 0.7, 0.4, 0]
    penguin(front, BUDDY + 0.4, 8.0 - (hop[t] if t < len(hop) else 0), wing, wing)
    if t < 20:
        glyphs.append((BUDDY + 2.4, 4.0 - t * 0.12, "♥", HEART))
    rising(glyphs, t, 8, CX + 0.5, 3.0, "♥", HEART, 16)


DOOR_DARK, DOOR_FLOOR = "#2a3850", "#3a4c6e"
DOOR = (24.8, 34.2, 5.24)
ROWS = [(6.62, 9.95, 2, 0.5), (5.24, 9.55, 2, 0.4), (3.86, 8.7, 5, 0), (2.48, 7.24, 4, 0), (1.1, 4.62, 3, 0)]
PEEK = (20.5, 4.45)


def igloo_blocks():
    """The igloo's blocks: (x, y, w, h, rounded corner -1 left / 1 right / 0)."""
    out = []
    for top, half, n, first in ROWS:
        left, right = 29.5 - half, 29.5 + half
        segs = [(left, DOOR[0]), (DOOR[1], right)] if top >= DOOR[2] else [(left, right)]
        row = []
        for a, b in segs:
            if first:
                cut = a + (b - a) * first
                row += [(a, top, cut - a, 1.38), (cut, top, b - cut, 1.38)]
            else:
                w = (b - a) / n
                row += [(a + j * w, top, w, 1.38) for j in range(n)]
        out += [(x, y, w, h, -1 if i == 0 else 1 if i == len(row) - 1 else 0) for i, (x, y, w, h) in enumerate(row)]
    return out


BLOCKS = igloo_blocks()


def block(out, x, y, w, h, corner=0):
    """One snow block with a blue-grey edge; `corner` rounds its outer top corner."""
    cw, ch = (0.6, 0.45) if corner else (0, 0)
    if corner < 0:
        parts = [(x, y + ch, w, h - ch), (x + cw, y, w - cw, h)]
    elif corner > 0:
        parts = [(x, y + ch, w, h - ch), (x, y, w - cw, h)]
    else:
        parts = [(x, y, w, h)]
    for px_, py_, pw, ph in parts:
        out.append((px_, py_, pw, ph, SNOW_EDGE))
    for px_, py_, pw, ph in parts:
        out.append((px_ + PX, py_ + PY, pw - 2 * PX, ph - 2 * PY, SNOW))
    out.append((x + PX + (cw if corner < 0 else 0), y + h - 0.27, w - 2 * PX - cw, 0.16, SNOW_SHADE))


def doorway(rects):
    rects += [(DOOR[0] + 0.3, DOOR[2], DOOR[1] - DOOR[0] - 0.6, 8 - DOOR[2], DOOR_DARK),
              (DOOR[0], DOOR[2] + 0.3, DOOR[1] - DOOR[0], 7.7 - DOOR[2], DOOR_DARK),
              (DOOR[0], 6.9, DOOR[1] - DOOR[0], 1.1, DOOR_FLOOR)]


def sill(out):
    """The heap of snow in front of the door, which he peeks over."""
    rows = [(25.4, 7.3, 8.2, 0.3), (24.8, 7.5, 9.4, 0.3), (24.4, 7.72, 10.2, 1.28)]
    for x, y, w, h in rows:
        out.append((x - PX, y - PY, w + 2 * PX, h + PY, SNOW_EDGE))
    for x, y, w, h in rows:
        out.append((x, y, w, h, SNOW))
    out += [(25.2, 8.5, 2.0, 0.09, SNOW_SHADE), (31.4, 8.3, 2.2, 0.09, SNOW_SHADE)]


def sill_paws(front, lift=0.0):
    for px in (25.7, 31.8):
        front += [(px - PX, 6.95 - PY - lift, 1.5 + 2 * PX, 0.5 + 2 * PY, TOE), (px, 6.95 - lift, 1.5, 0.5, BODY),
                  (px + 0.5, 7.2 - lift, PX, 0.25, TOE), (px + 1.0, 7.2 - lift, PX, 0.25, TOE)]


def inside(rects, front):
    """The igloo drawn round him, so only the doorway shows him."""
    doorway(rects)
    for gx, dash in ((23.2, (23.2, 8.65, 1.2)), (34.6, (35.0, 8.7, 0.9))):
        front += [(gx, 7.95, 1.2, 1.05, SNOW), (gx, 7.9, 1.2, 0.09, SNOW_EDGE), (*dash, 0.09, SNOW_EDGE)]
    for b in BLOCKS:
        block(front, *b)
    sill(front)


def breath(front, k):
    """A little cloud of warm breath rising out of the doorway, k from 0 to 1."""
    x, y = 28.8 + k * 1.8, 6.9 - k * 2.6
    size = 1.0 - 0.4 * k
    blobs = [(0.0, 0.0), (0.5 * size, -0.16 * size), (1.0 * size, 0.0)]
    for bx, by in blobs:
        front.append((x + bx - PX, y + by - PY, 0.6 * size + 2 * PX, 0.32 * size + 2 * PY, SNOW_EDGE))
    for bx, by in blobs:
        front.append((x + bx, y + by, 0.6 * size, 0.32 * size, "#eef3f9"))


def igloo_draw(t, live, p, rects, front, glyphs):
    snow_ground(rects)
    inside(rects, front)
    looks = ["open", "down", "open", "happy", "happy", "open"]
    p.update(x=PEEK[0], y=PEEK[1], hat=True, left="none", right="none",
             eyes=looks[min(5, t // 14)], blink=t in (8, 30, 70))
    sill_paws(front)
    snowfall(front, t, 84, 10, 1.0, 39.0, seed=7)
    for start in (18, 60):
        if start <= t < start + 14:
            breath(front, (t - start) / 14)
    if (live // 84) % 2:
        rising(glyphs, t, 46, 35.6, 4.4, "♥", HEART)


def igloo_lift(t, base_t, p, rects, front, glyphs):
    snow_ground(rects)
    doorway(rects)
    for b in BLOCKS:
        block(rects, *b)
    sill(rects)
    p.update(hat=True, eyes="squint" if t % 10 < 7 else "open")
    glyphs.append((CX + 14.6, 0.0, "my igloo!", WORD_BLUE))


def igloo_pet(t, base_t, p, rects, front, glyphs):
    """A click: peekaboo, both paws over his eyes, then out again."""
    snow_ground(rects)
    inside(rects, front)
    hiding = t < 10
    p.update(x=PEEK[0], y=PEEK[1], hat=True, left="none", right="none", eyes="closed" if hiding else "happy")
    if hiding:
        for ex in (PEEK[0] + 4.6, PEEK[0] + 11.6):
            front += [(ex - PX, PEEK[1] + 0.9 - PY, 1.8 + 2 * PX, 1.1 + 2 * PY, TOE), (ex, PEEK[1] + 0.9, 1.8, 1.1, BODY),
                      (ex + 0.6, PEEK[1] + 0.9, PX, 0.35, TOE), (ex + 1.2, PEEK[1] + 0.9, PX, 0.35, TOE)]
    else:
        sill_paws(front)
    if 10 <= t < 22:
        glyphs.append((9.0, 3.4, "peekaboo!", WORD_BLUE))
    rising(glyphs, t, 12, 35.6, 4.4, "♥", HEART, 14)


SCENES = [
    {"key": "cute_bird", "label": "A robin on his paw", "group": "Cute", "cycle": 72,
     "draw": bird_draw, "lift": bird_lift, "pet": bird_pet},
    {"key": "cute_teddy", "label": "Hugging his teddy", "group": "Cute", "cycle": 64,
     "draw": teddy_draw, "lift": teddy_lift, "pet": teddy_pet},
    {"key": "cute_balloon", "label": "Holding a heart balloon", "group": "Cute", "cycle": 60,
     "draw": balloon_draw, "lift": balloon_lift, "pet": balloon_pet},
    {"key": "cute_stars", "label": "Stargazing", "group": "Cute", "cycle": 96,
     "draw": stars_draw, "lift": stars_lift, "pet": stars_pet},
    {"key": "winter_angel", "label": "Lying in a snow angel", "group": "Winter fun", "cycle": 72,
     "draw": angel_draw, "lift": angel_lift, "pet": angel_pet},
    {"key": "winter_skate", "label": "Gliding on the ice", "group": "Winter fun", "cycle": 96,
     "draw": skate_draw, "lift": skate_lift, "pet": skate_pet},
    {"key": "winter_penguin", "label": "With his penguin friend", "group": "Winter fun", "cycle": 80,
     "draw": penguin_draw, "lift": penguin_lift, "pet": penguin_pet},
    {"key": "winter_igloo", "label": "Peeking out of his igloo", "group": "Winter fun", "cycle": 84,
     "draw": igloo_draw, "lift": igloo_lift, "pet": igloo_pet},
]
