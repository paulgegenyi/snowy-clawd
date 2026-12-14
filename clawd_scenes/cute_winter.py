"""Cute and Winter fun scenes: a robin that comes for crumbs, a teddy hug, a heart
balloon, stargazing through a telescope, a snow angel, ice skating, a penguin
friend and an igloo built block by block."""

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


def flake(out, x, y, big=False):
    """A snow clump with a blue-grey rim, so it shows on light and dark."""
    w, h = (0.9, 0.42) if big else (0.6, 0.28)
    out += [(x - w / 2, y - h / 2, w, h, SNOW_EDGE), (x - w / 2 + PX, y - h / 2 + PY, w - 2 * PX, h - 2 * PY, SNOW)]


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
    "up": ["......dd......",
           "....bbddd.....",
           "..bbbbbdd.....",
           ".brkrbbbbb...d",
           "yyrrrrbbbbbddd",
           ".rrrrrbbbbdd..",
           "..rrrrwbbb....",
           "...wwwwb......",
           "..............",
           ".............."],
    "down": ["..............",
             "...bbbb.......",
             "..bbbbbbb.....",
             ".brkrbbbbb...d",
             "yyrrrrbbbbbddd",
             ".rrrrrbdddddd.",
             "..rrrrwddddd..",
             "...wwwwddd....",
             ".......dd.....",
             ".............."],
}
PAW = (17.4, 4.75)
HEAD = (8.5, 3.0)
PECKS = (33, 39, 45)


def robin(out, x, feet, pose="sit", right=False):
    """A robin: brown back, orange-red face and breast; (x, feet) is its left edge and feet."""
    sprite(out, x, feet - 10 * DY, ROBIN[pose], ROBIN_INK, flip=right)


def robin_at(t):
    """The robin at tick t: x, feet y, pose, facing right."""
    wing = "up" if t % 2 else "down"
    if t < 16:
        return 40.5 - 16.5 * t / 16, 8.0 + [0, -0.45, -0.6, -0.3][t % 4], "sit", False
    if t < 24:
        return 24.0, 8.0, "peck" if t in (19, 20) else "sit", False
    if t < 30:
        k = (t - 24) / 6
        return lerp(24.0, PAW[0], k), lerp(8.0, PAW[1], k) - math.sin(math.pi * k) * 1.2, wing, False
    if t < 48:
        return PAW[0], PAW[1], "peck" if any(s <= t < s + 2 for s in PECKS) else "sit", False
    if t < 54:
        k = (t - 48) / 6
        return lerp(PAW[0], HEAD[0], k), lerp(PAW[1], HEAD[1], k) - math.sin(math.pi * k) * 1.4, wing, False
    if t < 84:
        return HEAD[0], HEAD[1] - (0.3 if t in (65, 66, 75, 76) else 0), "sit", True
    k = (t - 84) / 16
    return lerp(HEAD[0], 42.0, k), lerp(HEAD[1], 1.9, k) - math.sin(math.pi * k) * 0.5, wing, True


def crumbs(front, n):
    """Breadcrumbs on his held-out paw."""
    for cx in (17.8, 17.2, 16.6)[3 - n:]:
        front += [(cx, 4.6, 0.34, 0.15, "#d49a4a"), (cx + 0.17, 4.6, 0.17, 0.08, "#f0c987")]


def bird_draw(t, live, p, rects, front, glyphs):
    x, feet, pose, right = robin_at(t)
    if 12 <= t < 48:
        p["right"] = "lift"
        crumbs(front, 3 - sum(t >= s + 1 for s in PECKS))
    elif 86 <= t < 96:
        p["right"] = "up" if (t // 2) % 2 else "out"
    p["eyes"] = ("open" if t < 4 else "right" if t < 40 else "happy" if t < 48 else "up" if t < 62
                 else "happy" if t < 84 else "right")
    p["blink"] = t in (10, 36)
    robin(front, x, feet, pose, right)
    if 16 <= t < 23:
        glyphs.append((25.0, 5.0 - (t - 16) * 0.12, "♪", NOTE))
    if 56 <= t < 82 and (t - 56) % 9 < 7:
        phase = (t - 56) % 9
        glyphs.append((13.4 + phase * 0.1, 1.2 - phase * 0.13, "♫" if (t - 56) // 9 % 2 else "♪", NOTE))
    float_hearts(glyphs, t, [(CX + 17, 3.2)], start=66)


def bird_lift(t, base_t, p, rects, front, glyphs):
    p.update(eyes="right", right="side")
    robin(front, 18.6, 3.0 + [0, -0.2, -0.35, -0.2][t % 4], "up" if t % 2 else "down")
    glyphs.append((CX + 22.5, 0.4, "tweet!", ROBIN_RED))


def bird_pet(t, base_t, p, rects, front, glyphs):
    """A click: wherever the robin is, it hops and chirps a heart."""
    x, feet, _, right = robin_at(base_t)
    if base_t < 16 or base_t >= 84 or 48 <= base_t < 54:
        x, feet, right = HEAD[0], HEAD[1], True
    elif 24 <= base_t < 30:
        x, feet = PAW
    if 12 <= base_t < 48:
        p["right"] = "lift"
        crumbs(front, 3 - sum(base_t >= s + 1 for s in PECKS))
    hop = [0, -0.35, -0.6, -0.35, 0, 0, -0.35, -0.6, -0.35, 0]
    robin(front, x, feet + (hop[t] if t < len(hop) else 0), "sit", right)
    beak, top = x + (4.4 if right else -0.9), feet - 10 * DY
    p["eyes"] = "happy" if t >= 8 else "up" if feet <= HEAD[1] else "right"
    if 1 <= t < 7:
        glyphs.append((beak, top - 0.9, "♪", NOTE))
    if 6 <= t < 24:
        glyphs.append((beak + (t - 6) * 0.05 * (1 if right else -1), top - 0.25 - (t - 6) * 0.045, "♥", HEART))
    float_hearts(glyphs, t, [(CX + 0.5, 3.0)], start=9)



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
TOE = "#a8492f"


def hug(front, p, raise_=0.0, nudge=0.0):
    """A big teddy bear held against his front, his two paws round its arms."""
    tx, ty = p["x"] + 5.25 + nudge, p["y"] + 1.6 - raise_
    sprite(front, tx, ty, TEDDY, TEDDY_INK, pw=TX, ph=TY)
    for px in (tx - 0.4, tx + 5.95):
        py = ty + 12 * TY + 0.05
        front += [(px - PX, py - PY, 1.95 + 2 * PX, 0.62 + 2 * PY, TOE), (px, py, 1.95, 0.62, BODY),
                  (px + 0.65, py + 0.3, PX, 0.32, TOE), (px + 1.3, py + 0.3, PX, 0.32, TOE)]


def teddy_draw(t, live, p, rects, front, glyphs):
    dx = [0, 0.25, 0.5, 0.25, 0, -0.25, -0.5, -0.25][(t // 4) % 8]
    squeeze = 36 <= t < 43
    p.update(x=CX + dx, left="none", right="none", legs="tuck", squish=squeeze,
             eyes="closed" if t < 14 or squeeze else "happy")
    hug(front, p)
    float_hearts(glyphs, t, [(CX + 17.5, 3.2)], start=18)
    float_hearts(glyphs, t, [(CX + 0.5, 3.0), (CX + 17, 3.2), (CX + 18.8, 3.4)], start=37)


def teddy_lift(t, base_t, p, rects, front, glyphs):
    p.update(eyes="closed", left="none", right="none")
    hug(front, p)
    glyphs.append((CX + 17.5, 0.5, "teddy!", HEART))


def teddy_pet(t, base_t, p, rects, front, glyphs):
    nuzzle = [0, 0.17, 0, -0.17][t % 4] if t < 10 else 0
    p.update(left="none", right="none", legs="tuck", eyes="happy")
    hug(front, p, 0.0, nuzzle)
    if t >= 6:
        y = p["y"] + 0.6
        front += [(p["x"] + 3.6, y + 2.25, 1.3, 0.4, PINK), (p["x"] + 13.1, y + 2.25, 1.3, 0.4, PINK)]
    if 4 <= t < 22:
        glyphs.append((CX + 8.45, 3.1 - (t - 4) * 0.13, "♥", HEART))
    float_hearts(glyphs, t, [(CX + 17.5, 3.2)], start=9)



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
    hop = [0, -0.4, -0.7, -0.4, 0, 0, -0.4, -0.7, -0.4, 0][t - 22] if 22 <= t < 32 else 0
    p.update(y=CY + hop, right="hold", blink=t in (9, 55), glint=HEART,
             eyes="up" if t < 22 else "happy" if t < 34 else "big" if t < 50 else "up")
    balloon(front, bx, max(0.08, by + hop * 0.6), CX + 17.6, CY + 2 + hop)
    float_hearts(glyphs, t, [(CX + 0.5, 3.0)], start=36)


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
    float_hearts(glyphs, t, [(CX + 0.5, 3.0), (CX + 18.6, 3.4)], start=5)



TUBE, TUBE_LIGHT, TUBE_DARK = "#4a6fa5", "#7d9fd1", "#2f4c78"
BRASS, BRASS_LIGHT, LENS = "#c9962e", "#efc25a", "#bfe3ff"
STAR_RIM, STAR_MID = "#d99a1e", "#ffe48a"
STARS = [(18.0, 1.0), (21.5, 0.4), (26.8, 0.3), (29.6, 1.6), (33.2, 0.6), (36.2, 2.4), (38.4, 0.9),
         (31.0, 3.6), (8.5, 0.4), (13.6, 1.4)]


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
        n = 14
        for k in range(n):
            rects.append((lerp(mx, fx, k / n) - 0.12, lerp(my + 0.45, 8.0, k / n), 0.25, (8.0 - my) / n, WOOD))
        rects.append((fx - 0.25, 7.85, 0.5, 0.15, WOOD_DARK))


def twinkle(rects, sx, sy, big):
    """A star: a small dot, or a four-point sparkle with a gold rim."""
    if big:
        rects += [(sx - 3 * PX, sy, 7 * PX, PY, STAR_RIM), (sx, sy - 3 * PY, PX, 7 * PY, STAR_RIM),
                  (sx - PX, sy - PY, 3 * PX, 3 * PY, STAR_RIM), (sx, sy, PX, PY, STAR_MID)]
    else:
        rects.append((sx - PX, sy - PY, 2 * PX, 2 * PY, STAR_RIM))


def sky(rects, t, all_big=False, clear=None):
    """Twinkling stars and a crescent moon; `clear` is an x range left empty."""
    for i, (sx, sy) in enumerate(STARS):
        if not (clear and clear[0] <= sx <= clear[1]):
            twinkle(rects, sx, sy, all_big or (t + i * 7) % 14 < 8)
    cx, cy, r = 2.6, 1.3, 1.5
    rows = 8
    height = r * 2 * 6 / 13
    for i in range(rows):
        dy = -height / 2 + (i + 0.5) * height / rows
        outer = (max(0.0, r * r - (dy * 13 / 6) ** 2)) ** 0.5
        di = dy + 0.12
        inner = (max(0.0, (r * 0.85) ** 2 - (di * 13 / 6) ** 2)) ** 0.5
        right = min(cx + outer, cx + 0.8 - inner) if inner > 0 else cx + outer
        if right > cx - outer:
            rects.append((cx - outer, cy + dy - height / rows / 2, right - cx + outer, height / rows + 0.01, STAR_RIM))
            rects.append((cx - outer + 0.17, cy + dy - height / rows / 2, max(0.0, right - cx + outer - 0.34),
                          height / rows + 0.01, "#f2c94c"))


def shooting_star(front, glyphs, k):
    """A shooting star crossing the sky, k from 0 to 1."""
    hx, hy = lerp(39.5, 27.2, k), lerp(0.2, 1.25, k)
    for i in range(9):
        front.append((hx + 0.3 + i * 0.6, hy + 0.12 - i * 0.04, 0.62, max(0.08, 0.3 - i * 0.03),
                      ["#fff6c8", "#ffe48a", "#f6d36a", GOLD, GOLD, "#e9be52", "#e0b04a", "#d9a540", "#d39d3a"][i]))
    front += [(hx - 0.17, hy - 0.02, 0.6, 0.36, STAR_RIM), (hx, hy + 0.06, 0.3, 0.2, "#fff6c8")]


def stars_draw(t, live, p, rects, front, glyphs):
    sky(rects, live)
    telescope(rects)
    if t < 38 or t >= 84:
        p.update(right="out", eyes="wink" if t < 38 else "right")
        if t % 12 < 3 and t < 38:
            glyphs.append((25.8, 0.1, "✦", STAR_RIM))
    elif t < 48:
        p["eyes"] = "up"
    elif t < 68:
        p.update(eyes="big", glint=GOLD, mouth_o=50 <= t < 60, left="up" if t >= 56 else "side")
        if t >= 54:
            glyphs.append((CX + 6, 0.9, "wow!", DEEP_GOLD))
    else:
        p.update(eyes="closed", left="down", right="down")
        float_hearts(glyphs, t, [(CX + 0.5, 3.0)], start=70)
    if 46 <= t < 58:
        shooting_star(front, glyphs, (t - 46) / 11)


def stars_lift(t, base_t, p, rects, front, glyphs):
    sky(rects, t, all_big=t % 6 < 3, clear=(26.5, 36.0))
    telescope(rects)
    p.update(eyes="big", glint=GOLD)
    glyphs.append((CX + 26.5, 2.2, "closer!", DEEP_GOLD))


HEART_STARS = [(31.5, 1.0), (32.4, 0.4), (33.6, 0.45), (34.2, 1.2), (33.6, 2.1), (32.5, 2.9), (31.5, 3.5),
               (30.5, 2.9), (29.4, 2.1), (28.8, 1.2), (29.4, 0.45), (30.6, 0.4), (31.5, 1.0)]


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
    float_hearts(glyphs, t, [(CX + 0.5, 3.0)], start=9)



DENT_FADE = [("#cbd8e8", "#93a9c4"), ("#dbe4ef", "#b3c4d8"), ("#ebf0f6", "#d5dfea")]
BANK = [(14.4, 8.0), (15.2, 6.1), (16.0, 4.1), (16.9, 2.6), (17.9, 1.55), (19.4, 0.9), (22.0, 0.55),
        (26.0, 0.42), (30.0, 0.48), (34.0, 0.6), (36.4, 0.95), (37.9, 1.6), (39.1, 2.9), (40.6, 5.5)]
LIE = (18.8, 2.95)


def bank_top(x):
    for (x0, y0), (x1, y1) in zip(BANK, BANK[1:]):
        if x0 <= x <= x1:
            return lerp(y0, y1, (x - x0) / (x1 - x0))
    return 8.0


def snowbank(rects):
    """A deep, rounded drift of snow on the right, outlined and shaded at its foot."""
    cols = [(14.5 + i * 0.5, bank_top(14.75 + i * 0.5)) for i in range(51)]
    for x, top in cols:
        rects.append((x, top, 0.5, 8.0 - top, SNOW))
        if top < 7.4:
            rects.append((x, 7.4, 0.5, 0.55, SNOW_SHADE))
    for i, (x, top) in enumerate(cols):
        rects.append((x, top, 0.5, 0.1, SNOW_EDGE))
        left = cols[i - 1][1] if i else 8.0
        right = cols[i + 1][1] if i + 1 < len(cols) else top
        if left > top:
            rects.append((x, top, PX, left - top + 0.1, SNOW_EDGE))
        if right > top:
            rects.append((x + 0.5 - PX, top, PX, right - top + 0.1, SNOW_EDGE))


def dent(rects, x0, y0, wings, fade=0):
    """The hollow he leaves in the drift: his body and beanie, a skirt, and two feathered wings."""
    fill, rim = DENT_FADE[fade]
    shapes = [(x0 + 2.6, y0 - 0.15, 12.8, 4.3), (x0 + 4.6, y0 - 1.65, 8.8, 1.6), (x0 + 7.8, y0 - 2.35, 2.4, 0.8)]
    for j in range(4):
        w = 11 + j * 1.6
        shapes.append((x0 + 9 - w / 2, y0 + 4.1 + j * 0.24, w, 0.25))
    lines = []
    if wings > 0:
        rx, ry, n = wings, wings * 0.88, 16
        for side in (-1, 1):
            px, py = x0 + (2.8 if side < 0 else 15.2), y0 + 2.8
            for i in range(n):
                dy = (i + 0.5) * ry / n
                half = rx * math.sqrt(max(0.0, 1 - (dy / ry) ** 2)) - (0.35 if (i // 2) % 2 else 0)
                if half > 0:
                    shapes.append((px - half if side < 0 else px, py - (i + 1) * ry / n, half, ry / n + 0.01))
            for a in (0.45, 1.0):
                for r in range(4, 10):
                    k = r / 11
                    lines.append((px + side * math.cos(a) * rx * k - 0.17, py - math.sin(a) * ry * k - 0.08))
    for x, y, w, h in shapes:
        rects.append((x - PX, y - PY, w + 2 * PX, h + 2 * PY, rim))
    for x, y, w, h in shapes:
        rects.append((x, y, w, h, fill))
    for x, y in lines:
        rects.append((x, y, 0.34, 0.15, rim))


def halo(rects, cx, cy):
    rects += [(cx - 1.2, cy, 2.4, 0.1, DEEP_GOLD), (cx - 1.2, cy + 0.4, 2.4, 0.1, DEEP_GOLD),
              (cx - 1.55, cy + 0.08, 0.36, 0.34, DEEP_GOLD), (cx + 1.2, cy + 0.08, 0.36, 0.34, DEEP_GOLD)]


def angel_at(t):
    """Where he is at tick t: x, y and what he is doing."""
    if t < 8:
        return CX, CY, "look"
    if t < 26:
        return lerp(CX, LIE[0], (t - 8) / 18), CY, "walk"
    if t < 30:
        return LIE[0], LIE[1], "flop"
    if t < 62:
        return LIE[0], LIE[1], "sweep"
    if t < 72:
        k = (t - 62) / 10
        return lerp(LIE[0], CX, k), CY - math.sin(math.pi * k) * 0.7, "hop"
    return CX, CY, "admire"


def angel_scene(rects, t):
    """The drift and, once he has lain in it, the angel he made (snowed over again at the end)."""
    snow_ground(rects)
    snowbank(rects)
    if 28 <= t < 108:
        wings = 1.2 + 3.8 * min(1.0, max(0.0, (t - 30) / 30))
        dent(rects, LIE[0], LIE[1], wings, 0 if t < 98 else 1 if t < 103 else 2)
        if 76 <= t < 98:
            halo(rects, LIE[0] + 9, 0.0)


def angel_draw(t, live, p, rects, front, glyphs):
    angel_scene(rects, t)
    x, y, what = angel_at(t)
    p.update(x=x, y=y, hat=True)
    if what == "look":
        p.update(eyes="right", blink=t == 4)
    elif what == "walk":
        p.update(eyes="right", legs="stepA" if (t // 2) % 2 else "stepB")
    elif what == "flop":
        p.update(squish=t < 28, eyes="closed")
        puff(front, x + 9, y + 2.2, (t - 26) / 3)
        glyphs.append((CX + 2, 1.0, "flump!", WORD_BLUE))
    elif what == "sweep":
        up = ((t - 30) // 3) % 2 == 0
        p.update(eyes="happy", left="up" if up else "side", right="up" if up else "side",
                 legs="dangleA" if up else "stand")
        if (t - 30) % 3 < 2:
            for fx, fy in (((x + 1.0, y - 0.6), (x + 17.0, y - 0.6)) if up else ((x + 0.3, y + 2.3), (x + 17.7, y + 2.3))):
                flake(front, fx, fy - (t - 30) % 3 * 0.25, big=True)
        if t < 36:
            glyphs.append((CX + 2, 1.0, "flump!", WORD_BLUE))
    elif what == "hop":
        p.update(eyes="left", left="up", right="up")
    else:
        p.update(eyes="right" if t < 78 else "happy" if t < 96 else "up", blink=t == 102)
        if 78 <= t < 94:
            glyphs.append((CX - 0.5, 0.0, "ta-da!", WORD_BLUE))
            if t % 4 < 2:
                glyphs.append((LIE[0] + 11.4, 0.0, "✦", DEEP_GOLD))
    if t >= 94:
        for i in range(min(14, (t - 94) * 2, (110 - t) * 2)):
            fx = 15.5 + (mix(i * 31) % 240) / 10
            fy = 0.3 + ((t - 94) * 0.45 + (mix(i * 17) % 80) / 10) % 7.4
            flake(front, fx, fy)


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
    x, y, what = angel_at(base_t)
    p.update(x=x, y=y, hat=True, eyes="closed" if t < 10 else "happy")
    if t < 8:
        p.update(squish=True, legs="tuck", left="out", right="out")
        puff(front, x + 9, y + 2.4, t / 5, n=10)
    if 2 <= t < 14:
        glyphs.append((CX + 1 if x > 10 else CX - 0.5, 1.0 if x > 10 else 0.0, "poof!", WORD_BLUE))
    float_hearts(glyphs, t, [(x + 17.5 if x < 10 else x - 1.5, 3.2)], start=10)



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
    """A frozen pond along the floor, a snow heap at each end and a little pine on the right."""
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
    """A green-and-cream striped scarf; its tail streams the way `trail` says (-1 left, 1 right, 0 hangs)."""
    x, s = p["x"], 0.75 if p.get("squish") else 0
    y = p["y"] + (0.6 if p["legs"] == "tuck" else 0) + s
    left, width = x + 3 - (1 if s else 0), 12 + (2 if s else 0)
    for k in range(width):
        front.append((left + k, y + 2.55 - s / 2, 1, 0.5, SCARF[k % 2]))
    if trail == 0:
        for k in range(2):
            front.append((x + 4.0, y + 3.0 + k * 0.5, 0.9, 0.5, SCARF[(k + 1) % 2]))
        front.append((x + 4.05, y + 4.0, 0.8, 0.12, SCARF[1]))
    else:
        start = left - 1.0 if trail < 0 else left + width
        for k in range(3):
            wave = 0.14 * math.sin(t * 1.3 + k * 1.4)
            front.append((start + trail * k * 0.95, y + 2.62 + k * 0.1 + wave, 1.05, 0.44, SCARF[k % 2]))
        tip = start + trail * 3 * 0.95 + (0.9 if trail < 0 else 0)
        for k in range(3):
            front.append((tip + (k * 0.34 * trail), y + 2.95 + 0.14 * math.sin(t * 1.3 + 4.2), PX, 0.2, SCARF[1]))


def skate_at(t):
    """x and what he is doing at tick t."""
    if t < 26:
        return lerp(2.0, 17.0, ease(t / 26)), "right"
    if t < 42:
        return 17.0, "spin"
    if t < 46:
        return 17.0, "tada"
    if t < 72:
        return lerp(17.0, 2.0, ease((t - 46) / 26)), "left"
    return 2.0, "rest"


def skate_draw(t, live, p, rects, front, glyphs):
    pond(rects)
    x, what = skate_at(t)
    p.update(x=x, hat=True)
    trail, facing = 0, 1
    if what in ("right", "left"):
        facing = 1 if what == "right" else -1
        trail = -facing
        p.update(eyes=what, left="out", right="out", legs=["stepA", "stand", "stepB", "stand"][(t // 4) % 4])
        if p["legs"] != "stand":
            fx = x + (2.6 if facing > 0 else 15.2)
            for i in range(3):
                front.append((fx - facing * i * 0.45, 7.95 - i * 0.12 - (t % 2) * 0.1, 0.3, 0.12, ICE_RIM))
    elif what == "spin":
        k = (t // 2) % 4
        p.update(eyes=["right", "back", "left", "open"][k], left=["out", "up", "up", "up"][k],
                 right=["up", "up", "out", "up"][k])
        trail = 1 if k < 2 else -1
        for i in range(3):
            off = ((t + i * 3) % 6) * 0.15
            front += [(x + 0.2, CY + 0.6 + i * 1.3 + off, 1.1, 0.1, ICE_RIM),
                      (x + 16.8, CY + 1.2 + i * 1.3 - off, 1.1, 0.1, ICE_RIM)]
        for i in range(4):
            front.append((x + 3 + i * 3.5 + (t % 2) * 0.4, 7.7 - (i % 2) * 0.2, 0.3, 0.12, ICE_SHINE))
    elif what == "tada":
        p.update(eyes="happy", left="up", right="up")
        glyphs += [(x + 0.2, 1.2, "✦", DEEP_GOLD), (x + 17.0, 1.0, "✦", DEEP_GOLD)]
    else:
        p.update(blink=t == 76)
    skates(front, p, facing)
    scarf(front, p, trail, t)


def skate_lift(t, base_t, p, rects, front, glyphs):
    pond(rects)
    p.update(hat=True, eyes="wide", left="out", right="out", legs="dangleA" if t % 2 else "dangleB")
    skates(front, p)
    scarf(front, p, 1 if (t // 2) % 2 else -1, t)
    glyphs.append((CX + 17.5, 0.4, "wobbly!", WORD_BLUE))


def skate_pet(t, base_t, p, rects, front, glyphs):
    pond(rects)
    x, _ = skate_at(base_t)
    if t < 4:
        p.update(x=x + t * 0.2, legs="stepA", left="up", right="up", eyes="wide")
    else:
        p.update(x=x + 0.8, legs="tuck", squish=t < 8, eyes="closed" if t < 18 else "happy")
    p["hat"] = True
    skates(front, p)
    scarf(front, p, 0, t)
    if 6 <= t < 18:
        for i in range(3):
            a = t * 0.7 + i * 2 * math.pi / 3
            glyphs.append((p["x"] + 8.4 + math.cos(a) * 3.2, 0.6 + math.sin(a) * 0.5, "✦", DEEP_GOLD))
    side = p["x"] + 17.5 if p["x"] < 12 else p["x"] - 5.5
    if 4 <= t < 14:
        glyphs.append((side, 1.2, "oops!", WORD_BLUE))
    float_hearts(glyphs, t, [(side + 1, 3.2)], start=10)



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
SLIDE = ["..........nNNN......",
         "......NNNNNNNNNN....",
         "...NNNNNNNNNNNNNNN..",
         "OONNNNNNNNNNNNNWWkN.",
         "OONNNNNNNNNNNNWWWWOO",
         "...NWWWWWWWWWWWWpWOO",
         "....WWWWWWWWWWWWWW..",
         "......eeeeeeeeee...."]
FLIPPERS = {"down": [(1, 8, 1, 4), (0, 10, 1, 3)],
            "out": [(0, 8, 2, 1), (-2, 7, 2, 1)],
            "up": [(1, 4, 1, 5), (0, 2, 1, 4)],
            "five": [(1, 6, 1, 3), (0, 4, 1, 3), (-1, 2, 1, 3)]}


def penguin(out, x, feet, left="down", right="down", step=0):
    """A little penguin facing us, x its left edge; flippers 'down', 'out', 'up' or 'five'."""
    top = feet - 16 * DY
    sprite(out, x, top, PENGUIN, PENGUIN_INK)
    for side, kind in ((-1, left), (1, right)):
        for c, r, w, h in FLIPPERS[kind]:
            if side > 0:
                c = 16 - c - w
            out.append((x + c * DX, top + r * DY, w * DX, h * DY, PENGUIN_INK["N"]))
    out += [(x + 4 * DX, top + (15 - (step == 1)) * DY, 3 * DX, DY, CARROT),
            (x + 9 * DX, top + (15 - (step == 2)) * DY, 3 * DX, DY, CARROT)]


def penguin_at(t):
    """x, feet y and what the penguin is doing at tick t."""
    if t < 22:
        return lerp(41.0, 22.0, t / 22), 8.0, "waddle"
    if t < 30:
        return 22.0, 8.0, "flap"
    if t < 36:
        return lerp(22.0, 19.3, (t - 30) / 6), 8.0, "waddle"
    if t < 44:
        return 19.3, 8.0 - (0.55 if 37 <= t < 41 else 0), "five"
    if t < 56:
        return 19.3, 8.0 - [0, 0.5, 0.8, 0.5, 0, 0][(t - 44) % 6], "hop"
    if t < 60:
        return 19.3, 8.0, "flop"
    if t < 82:
        return lerp(19.3, 42.0, ((t - 60) / 22) ** 1.2), 8.0, "slide"
    return 50.0, 8.0, "gone"


def slide_x(t):
    """Where Clawd is while and after he slides along beside the penguin."""
    if 60 <= t < 80:
        return CX + 6 * ease(min(1.0, (t - 60) / 12))
    if 80 <= t < 92:
        return CX + 6
    if t >= 92:
        return CX + 6 * (100 - t) / 8
    return CX


def draw_penguin(front, t, x, feet, what):
    if what == "waddle":
        penguin(front, x + (DX / 2 if (t // 2) % 2 else -DX / 2), feet, "out" if (t // 2) % 2 else "down",
                "down" if (t // 2) % 2 else "out", 1 + (t // 2) % 2)
    elif what in ("flap", "hop"):
        wing = "up" if t % 2 else "out"
        penguin(front, x, feet, wing, wing)
    elif what == "five":
        penguin(front, x, feet, "five" if t >= 37 else "up", "down")
    elif what in ("flop", "slide"):
        sprite(front, x, feet - 8 * DY + 0.05, SLIDE, PENGUIN_INK)
        if what == "slide":
            for i in range(3):
                flake(front, x - 0.4 - i * 0.7, feet - 0.3 - ((t + i) % 3) * 0.15)


def penguin_draw(t, live, p, rects, front, glyphs):
    snow_ground(rects)
    x, feet, what = penguin_at(t)
    p["hat"] = True
    if t < 4:
        pass
    elif t < 22 or 30 <= t < 36:
        p["eyes"] = "right"
    elif t < 30:
        p.update(eyes="happy", right="up" if (t // 2) % 2 else "out")
        glyphs.append((CX + 17.2, 1.4, "hi!", BODY))
    elif t < 44:
        p.update(eyes="happy" if t >= 37 else "right", right="hold")
        if 37 <= t < 41:
            glyphs.append((18.3, 3.0, "✦", DEEP_GOLD))
            front += [(17.9, 4.55, 0.6, 0.1, DEEP_GOLD), (19.5, 4.55, 0.6, 0.1, DEEP_GOLD),
                      (18.95, 4.15, PX, 0.3, DEEP_GOLD), (17.95, 4.15, PX, 0.2, DEEP_GOLD), (19.9, 4.15, PX, 0.2, DEEP_GOLD)]
        if t >= 38:
            glyphs.append((25.4, 4.4, "yay!", WORD_BLUE))
    elif t < 56:
        p.update(eyes="happy", left="up", right="up",
                 y=CY - [0, 0.5, 0.8, 0.5, 0, 0][(t - 41) % 6])
        float_hearts(glyphs, t, [(CX + 17, 3.0)], start=46)
    elif t < 60:
        p.update(eyes="right")
        puff(front, 22.6, 7.5, (t - 56) / 4, n=6, rx=3.8, ry=0.9)
    elif t < 80:
        p.update(x=slide_x(t), squish=True, legs="tuck", eyes="happy" if t < 72 else "closed")
        if t < 72:
            for i in range(3):
                flake(front, p["x"] + 17 + i * 0.6, 7.6 - ((t + i) % 3) * 0.2)
    elif t < 92:
        p.update(x=slide_x(t), eyes="happy", right="up" if (t // 2) % 2 else "out")
        glyphs.append((CX + 23, 1.4, "bye!", BODY))
    else:
        p.update(x=slide_x(t), eyes="left", legs="stepA" if (t // 2) % 2 else "stepB")
    if what != "gone":
        draw_penguin(front, t, x, feet, what)


def penguin_lift(t, base_t, p, rects, front, glyphs):
    snow_ground(rects)
    x, _, what = penguin_at(base_t)
    x = x if what not in ("slide", "gone") and x < 30 else 21.0
    p.update(hat=True, eyes="right", right="out")
    wing = "up" if t % 2 else "out"
    penguin(front, x, 8.0 - [0, 0.5, 0.8, 0.5][t % 4], wing, wing)
    glyphs.append((CX + 17.5, 0.4, "buddy!", WORD_BLUE))


def penguin_pet(t, base_t, p, rects, front, glyphs):
    snow_ground(rects)
    x, _, what = penguin_at(base_t)
    p.update(x=slide_x(base_t), hat=True, eyes="happy", squish=t in (2, 3))
    x = x if what not in ("slide", "gone") and x < 30 else max(21.0, p["x"] + 18.5)
    wing = "up" if t % 2 else "down"
    hop = [0, 0.4, 0.7, 0.4, 0, 0, 0.4, 0.7, 0.4, 0]
    penguin(front, x, 8.0 - (hop[t] if t < len(hop) else 0), wing, wing)
    if t < 20:
        glyphs.append((x + 2.0, 4.0 - t * 0.12, "♥", HEART))
    float_hearts(glyphs, t, [(p["x"] + 0.5 if p["x"] > 3 else CX + 0.5, 3.0)], start=8)



DOOR_DARK, DOOR_FLOOR = "#2a3850", "#3a4c6e"
DOOR = (24.8, 34.2, 5.24)
ROWS = [(6.62, 9.95, 2, 0.5), (5.24, 9.55, 2, 0.4), (3.86, 8.7, 5, 0), (2.48, 7.24, 4, 0), (1.1, 4.62, 3, 0)]
PEEK = (20.5, 4.75)


def igloo_blocks():
    """The igloo's blocks in building order: (x, y, w, h, rounded corner -1 left / 1 right / 0)."""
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
EVERY = 4.2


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


def igloo(out, placed):
    """The igloo with its first `placed` blocks; the doorway goes dark once it has a roof."""
    if placed >= 13:
        out += [(DOOR[0] + 0.3, DOOR[2], DOOR[1] - DOOR[0] - 0.6, 8 - DOOR[2], DOOR_DARK),
                (DOOR[0], DOOR[2] + 0.3, DOOR[1] - DOOR[0], 7.7 - DOOR[2], DOOR_DARK),
                (DOOR[0], 6.9, DOOR[1] - DOOR[0], 1.1, DOOR_FLOOR)]
    for b in BLOCKS[:placed]:
        block(out, *b)


def sill(out):
    """The heap of snow in front of the door, which he peeks over."""
    rows = [(25.4, 7.3, 8.2, 0.3), (24.8, 7.5, 9.4, 0.3), (24.4, 7.72, 10.2, 1.28)]
    for x, y, w, h in rows:
        out.append((x - PX, y - PY, w + 2 * PX, h + PY, SNOW_EDGE))
    for x, y, w, h in rows:
        out.append((x, y, w, h, SNOW))
    out += [(25.2, 8.5, 2.0, 0.09, SNOW_SHADE), (31.4, 8.3, 2.2, 0.09, SNOW_SHADE)]


def sill_paws(front):
    for px in (25.7, 31.8):
        front += [(px - PX, 6.95 - PY, 1.5 + 2 * PX, 0.5 + 2 * PY, TOE), (px, 6.95, 1.5, 0.5, BODY),
                  (px + 0.5, 7.2, PX, 0.25, TOE), (px + 1.0, 7.2, PX, 0.25, TOE)]


def placed_at(t):
    return max(0, min(len(BLOCKS), int((t - 4) // EVERY) + 1)) if t >= 4 else 0


def inside(rects, front):
    """The finished igloo drawn round him, so only the doorway shows him."""
    igloo(rects, len(BLOCKS))
    for gx, dash in ((23.2, (23.2, 8.65, 1.2)), (34.6, (35.0, 8.7, 0.9))):
        front += [(gx, 7.95, 1.2, 1.05, SNOW), (gx, 7.9, 1.2, 0.09, SNOW_EDGE), (*dash, 0.09, SNOW_EDGE)]
    for b in BLOCKS:
        block(front, *b)
    sill(front)


def igloo_draw(t, live, p, rects, front, glyphs):
    snow_ground(rects)
    p["hat"] = True
    if t < 94:
        placed = placed_at(t)
        igloo(rects, placed)
        sill(rects)
        if placed < len(BLOCKS):
            nx, ny, nw, nh, _ = BLOCKS[placed]
            left = 4 + placed * EVERY - t
            hx, hy = CX + 15.3, CY + 0.85
            if left > 2.6:
                p["right"] = "hold"
                block(front, hx, hy, 3.0, 1.15)
            else:
                k = 1 - left / 2.6
                p["right"] = "out"
                block(front, lerp(hx, nx, k), lerp(hy, ny, k) - math.sin(math.pi * k) * 1.4,
                      lerp(3.0, nw, k), lerp(1.15, nh, k))
            p.update(eyes="right", blink=t in (30, 61))
        else:
            p.update(eyes="happy", left="up", right="up")
            if t % 4 < 2:
                glyphs.append((29.0, 0.0, "✦", DEEP_GOLD))
            glyphs.append((CX + 17, 3.2 - (t - 84) * 0.28, "♥", HEART))
        return
    if t < 102:
        igloo(rects, len(BLOCKS))
        sill(rects)
        p.update(x=lerp(CX, PEEK[0], (t - 94) / 8), eyes="right", legs="stepA" if (t // 2) % 2 else "stepB")
        return
    inside(rects, front)
    if t < 106:
        y = lerp(CY, 7.9, (t - 102) / 4)
    elif t < 110:
        y = 7.9
    else:
        y = lerp(7.9, PEEK[1], ease((t - 110) / 6))
    p.update(x=PEEK[0], y=y, left="none", right="none")
    if t < 116:
        p["eyes"] = "up" if t >= 110 else "closed"
        return
    p.update(eyes=["open", "left", "open", "right", "happy", "open"][(live // 12) % 6], blink=live % 37 == 0)
    sill_paws(front)
    float_hearts(glyphs, live % 90, [(35.6, 4.4)], start=60)


def igloo_lift(t, base_t, p, rects, front, glyphs):
    snow_ground(rects)
    igloo(rects, placed_at(base_t))
    sill(rects)
    p.update(hat=True, eyes="squint" if t % 10 < 7 else "open")
    block(front, CX + 14.2, CY - 1.7, 3.0, 1.15)
    glyphs.append((CX + 18.5, 0.0, "my igloo!", WORD_BLUE))


def igloo_pet(t, base_t, p, rects, front, glyphs):
    snow_ground(rects)
    if base_t >= 102:
        inside(rects, front)
        if t < 4:
            y = lerp(PEEK[1], 7.9, t / 4)
        elif t < 9:
            y = 7.9
        elif t < 12:
            y = lerp(7.9, PEEK[1] - 0.3, (t - 9) / 3)
        else:
            y = PEEK[1]
        p.update(x=PEEK[0], y=y, hat=True, left="none", right="none", eyes="happy" if t >= 12 else "closed")
        if t >= 12:
            sill_paws(front)
        if 11 <= t < 22:
            glyphs.append((14.5, 3.4, "boo!", WORD_BLUE))
        float_hearts(glyphs, t, [(36.4, 4.4)], start=10)
        return
    placed = placed_at(base_t)
    igloo(rects, placed)
    sill(rects)
    x = CX if base_t < 94 else lerp(CX, PEEK[0], (base_t - 94) / 8)
    p.update(x=x, hat=True, eyes="happy", right="out" if (t // 3) % 2 else "side")
    for i in range(3):
        if (t + i * 3) % 8 < 4 and placed:
            bx, by, bw, bh, _ = BLOCKS[mix(i * 5 + 1) % placed]
            glyphs.append((bx + bw / 2 - 0.5, by - 0.2, "✦", DEEP_GOLD))
    float_hearts(glyphs, t, [(x + 17, 3.2)], start=6)


SCENES = [
    {"key": "cute_bird", "label": "Feeding a robin", "group": "Cute", "cycle": 100,
     "draw": bird_draw, "lift": bird_lift, "pet": bird_pet},
    {"key": "cute_teddy", "label": "Hugging his teddy", "group": "Cute", "cycle": 64,
     "draw": teddy_draw, "lift": teddy_lift, "pet": teddy_pet},
    {"key": "cute_balloon", "label": "Holding a heart balloon", "group": "Cute", "cycle": 60,
     "draw": balloon_draw, "lift": balloon_lift, "pet": balloon_pet},
    {"key": "cute_stars", "label": "Stargazing", "group": "Cute", "cycle": 90,
     "draw": stars_draw, "lift": stars_lift, "pet": stars_pet},
    {"key": "winter_angel", "label": "Making a snow angel", "group": "Winter fun", "cycle": 110,
     "draw": angel_draw, "lift": angel_lift, "pet": angel_pet},
    {"key": "winter_skate", "label": "Ice skating", "group": "Winter fun", "cycle": 80,
     "draw": skate_draw, "lift": skate_lift, "pet": skate_pet},
    {"key": "winter_penguin", "label": "Playing with a penguin", "group": "Winter fun", "cycle": 100,
     "draw": penguin_draw, "lift": penguin_lift, "pet": penguin_pet},
    {"key": "winter_igloo", "label": "Building an igloo", "group": "Winter fun", "cycle": 120, "hold": True,
     "draw": igloo_draw, "lift": igloo_lift, "pet": igloo_pet},
]
