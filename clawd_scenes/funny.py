"""Funny scenes: calm, silly little situations Clawd simply sits in (toasting a
marshmallow, wrapped in fairy lights, a ladybug on his nose, a tiny snowman on
his head, lazy juggling, a sled that never quite goes, ice fishing with a boot
in the bucket, and his snow twin)."""

import math

from clawd_kit import *  # noqa: F403

RED_TEXT = "#e5484d"
BLUE_TEXT = "#4a90d9"
GOLD_TEXT = "#d99a1e"
GREEN_TEXT = "#3fa35a"
PURPLE_TEXT = "#9b6fe0"
SNOW_DASH = "#c3d1e0"
FLAKE = "#7fb0e0"
STONE = "#7b818b"
STONE_2 = "#959ca6"
STONE_LIGHT = "#b4bac2"
STICK = "#a0703f"
MARSH_EDGE = "#cdbba3"
TOAST = "#e8ac5a"
TOAST_EDGE = "#a8692b"
BAG = "#f4f7fb"
SLED = "#c8414b"
SLED_DARK = "#8f2731"
SLED_LIGHT = "#e2646d"
ROPE = "#c9a27a"
COAL = "#2f3238"
TONGUE = "#ff7f9e"


def room(*lists):
    """Trims every rectangle to the 40 x 9 room."""
    for lst in lists:
        kept = []
        for x, y, w, h, c in lst:
            x0, y0, x1, y1 = max(0.0, x), max(0.0, y), min(40.0, x + w), min(9.0, y + h)
            if x1 - x0 > 0.02 and y1 - y0 > 0.02:
                kept.append((x0, y0, x1 - x0, y1 - y0, c))
        lst[:] = kept


def blend(a, b, k):
    """A colour part-way from a to b."""
    k = max(0.0, min(1.0, k))
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * k):02x}" for x, y in zip(ca, cb))


def wave(t, period, phase=0.0):
    """A smooth -1..1 swing that repeats every `period` ticks."""
    return math.sin(2 * math.pi * (t / period + phase))


def px(v):
    """A position rounded to a whole screen pixel across (1/6 of a unit), so slow drifts move everything together."""
    return round(v * 6) / 6


def ease(k):
    """Smooth start and stop for a 0..1 move."""
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def segment(out, x0, y0, x1, y1, colour, w=0.45, h=0.2, n=12):
    """A thin straight line (a stick, a rod, a wire) of n+1 small pieces."""
    for i in range(n + 1):
        k = i / n
        out.append((x0 + (x1 - x0) * k - w / 2, y0 + (y1 - y0) * k - h / 2, w, h, colour))


def mound(out, cx, top, bottom, half, colour):
    """A rounded heap from top down to bottom, half wide each side."""
    rows = max(3, round((bottom - top) / 0.2))
    step = (bottom - top) / rows
    for i in range(rows):
        v = (i + 0.5) / rows
        w = half * (v * (2 - v)) ** 0.5
        out.append((cx - w, top + i * step, 2 * w, step + 0.01, colour))


def snowball(out, cx, cy, size=1.0):
    """A round snowball centred on (cx, cy), rimmed so it shows on light backgrounds."""
    w, h = 1.9 * size, 0.95 * size
    out += [(cx - w / 2 + 0.3 * size, cy - h / 2 - 0.07, w - 0.6 * size, h + 0.14, SNOW_EDGE),
            (cx - w / 2, cy - h / 2 + 0.16 * size, w, h - 0.32 * size, SNOW_EDGE),
            (cx - w / 2 + 0.38 * size, cy - h / 2 + 0.05, w - 0.76 * size, h - 0.1, SNOW),
            (cx - w / 2 + 0.14, cy - h / 2 + 0.22 * size, w - 0.28, h - 0.44 * size, SNOW),
            (cx - w * 0.22, cy - h * 0.28, max(0.2, w * 0.2), max(0.1, h * 0.16), "#ffffff")]


def flame(out, cx, base, h, w=1.3, sway=0.0, rows=3):
    """A tapering three-colour flame tongue standing on `base` (always the same number of pieces)."""
    for colour, hk, wk in ((FLAME_RED, 1.0, 1.0), (FLAME_ORANGE, 0.7, 0.62), (FLAME_YELLOW, 0.4, 0.3)):
        hh = h * hk
        for r in range(rows):
            k = r / rows
            ww = max(0.2, w * wk * (1 - k ** 1.7))
            out.append((cx - ww / 2 + sway * k * k, base - hh * (r + 1) / rows, ww, hh / rows + 0.01, colour))


def flake(out, x, y):
    """A small falling snowflake."""
    out += [(x - 0.3, y - 0.05, 0.6, 0.12, FLAKE), (x - 0.09, y - 0.2, 0.18, 0.42, FLAKE)]


def snowfall(out, t, cycle, spots):
    """Snowflakes drifting down and round again, in step with the loop."""
    for x, y0, laps in spots:
        y = 0.3 + (y0 + (t // 2) * 2 * 8.2 * laps / cycle) % 8.2
        flake(out, x + px(0.25 * wave(t // 2 * 2, cycle / laps / 2, y0 / 8)), min(y, 8.7))


def beanie(out, x, y):
    """A red beanie; (x, y) is where its wearer's top-left would be."""
    out += [(x + 5, y - 1.5, 8, 1.25, HAT), (x + 4, y - 0.5, 10, 0.75, CUFF), (x + 7.85, y - 2.32, 2.3, 0.86, SNOW_EDGE),
            (x + 8, y - 2.25, 2, 0.75, POM)]


FIRE_X = 30.0
PAW = (18.4, 6.05)
TOAST_TIP = (28.9, 3.75)
MOUTH_TIP = (13.3, 6.35)


def mallow(out, cx, cy, toast=0.0, size=1.0, turn=0):
    """A marshmallow: white, toasting golden; `turn` moves its shine as the stick turns."""
    w = 2.0 * size
    fill, edge = blend(MARSH, TOAST, toast), blend(MARSH_EDGE, TOAST_EDGE, toast)
    out += [(cx - w / 2, cy - 0.5, w, 1.0, edge), (cx - w / 2 + 0.18, cy - 0.4, w - 0.36, 0.8, fill),
            (cx - w / 2 + 0.18, cy + 0.2, w - 0.36, 0.2, blend(MARSH_EDGE, TOAST_EDGE, min(1.0, toast + 0.3))),
            (cx - w / 2 + 0.3 + turn * 0.3 * size, cy - 0.37, 0.45, 0.14, blend("#ffffff", "#f8dba6", toast))]


def campfire(rects, live):
    """A ring of stones, crossed logs, five gently flickering flame tongues and two sparks."""
    for i, (dx, w, tall) in enumerate(((-1.9, 1.3, 0.9), (-0.95, 1.6, 1.3), (0.0, 2.0, 1.7), (0.95, 1.6, 1.3), (1.9, 1.3, 0.9))):
        h = tall + (mix((live // 4) * 13 + i * 7) % 5) * 0.14
        flame(rects, FIRE_X + dx, 7.25, h, w, ((mix((live // 4) * 3 + i) % 3) - 1) * 0.2)
    segment(rects, FIRE_X - 3.0, 7.55, FIRE_X + 2.2, 6.95, LOG, 0.8, 0.36, 8)
    segment(rects, FIRE_X + 3.0, 7.55, FIRE_X - 2.2, 6.95, LOG_LIGHT, 0.8, 0.36, 8)
    rects += [(FIRE_X - 3.35, 7.36, 0.55, 0.4, "#d2a271"), (FIRE_X + 2.8, 7.36, 0.55, 0.4, "#d2a271"),
              (FIRE_X - 3.2, 7.46, 0.25, 0.16, LOG), (FIRE_X + 2.95, 7.46, 0.25, 0.16, LOG)]
    for k, sx in enumerate((25.9, 27.2, 28.5, 29.8, 31.1, 32.4)):
        rects += [(sx, 7.48, 1.2, 0.52, STONE if k % 2 else STONE_2), (sx + 0.2, 7.48, 0.6, 0.12, STONE_LIGHT)]
    for i in range(2):
        phase = (live + i * 6) % 12
        rects.append((FIRE_X - 0.8 + i * 1.4 + 0.3 * wave(live, 12, i * 0.3), 4.9 - phase * 0.3, 0.25, 0.14, FLAME_YELLOW))


def mallow_bag(rects):
    """An open, slumped bag of marshmallows on the floor, one spilled beside it."""
    rects += [(20.0, 6.3, 3.6, 1.7, SNOW_EDGE), (20.3, 5.95, 3.0, 0.4, SNOW_EDGE), (20.15, 6.42, 3.3, 1.46, BAG),
              (20.45, 6.05, 2.7, 0.4, BAG)]
    for mx, my in ((20.55, 5.55), (21.55, 5.45), (22.5, 5.6)):
        rects += [(mx, my, 1.1, 0.55, MARSH_EDGE), (mx + 0.14, my + 0.07, 0.82, 0.38, MARSH)]
    rects += [(20.15, 6.85, 3.3, 0.62, PINK), (20.95, 6.94, 1.7, 0.44, "#ffffff"), (21.25, 7.0, 0.5, 0.3, MARSH_EDGE),
              (21.85, 7.0, 0.5, 0.3, MARSH_EDGE), (23.9, 7.45, 1.1, 0.55, MARSH_EDGE), (24.04, 7.52, 0.82, 0.38, MARSH)]


def marsh_draw(t, live, p, rects, front, glyphs):
    """Sits by a little campfire turning a marshmallow slowly golden, nibbles it, puts on a fresh one."""
    campfire(rects, live)
    mallow_bag(rects)
    p.update(legs="tuck", right="hold")
    toast, size, shown, eyes = 0.0, 1.0, True, "right"
    if t < 70:
        k, toast = 0.0, t / 70
        eyes = "happy" if t >= 60 else "right"
    elif t < 80:
        k, toast, eyes = ease((t - 70) / 10), 1.0, "happy"
    elif t < 100:
        k, toast, eyes = 1.0, 1.0, "happy"
        size = 1.0 if t < 84 else 0.6
        shown = t < 92
        p.update(mouth_o=t in (81, 82, 83, 89, 90, 91), squish=(84 <= t < 88 or 92 <= t < 100) and t % 2 == 0)
    elif t < 110:
        k, eyes = 1.0 - ease((t - 100) / 10), "right"
        shown = t >= 103
    else:
        k = 0.0
    p.update(eyes=eyes, blink=t in (18, 46, 112))
    tip = (TOAST_TIP[0] + (MOUTH_TIP[0] - TOAST_TIP[0]) * k,
           TOAST_TIP[1] + (MOUTH_TIP[1] - TOAST_TIP[1]) * k - 1.4 * 4 * k * (1 - k) + (0.06 * wave(t, 20) if k == 0.0 else 0.0))
    segment(front, PAW[0], PAW[1], tip[0], tip[1], STICK, 0.75, 0.22, 16)
    if 94 <= t < 108:
        glyphs.append((10.0, 2.6 - (t - 94) * 0.12, "♥", HEART))
    if shown:
        mallow(front, tip[0] + 0.7 - 1.45 * k, tip[1] - 0.04, toast, size, (t // 5) % 3)
    room(rects, front)


def marsh_lift(t, base_t, p, rects, front, glyphs):
    """Carried off with his golden marshmallow held high."""
    campfire(rects, base_t + t)
    mallow_bag(rects)
    p.update(eyes="happy" if t >= 4 else "wide", left="up", right="up")
    wob = 0.15 if (t // 3) % 2 else -0.15
    segment(front, 16.5, 2.7, 21.2 + wob, 1.45, STICK, 0.6, 0.22, 10)
    mallow(front, 21.9 + wob, 1.4, 1.0)
    glyphs.append((23.5, 0.3, "s'more?", CARROT))
    room(rects, front)


def marsh_pet(t, base_t, p, rects, front, glyphs):
    """A click toasts it to a perfect golden brown; his eyes shine at it."""
    campfire(rects, base_t + t)
    mallow_bag(rects)
    p.update(legs="tuck", right="hold", eyes="big" if t >= 2 else "right", glint=GOLD)
    segment(front, PAW[0], PAW[1], TOAST_TIP[0], TOAST_TIP[1], STICK, 0.75, 0.22, 16)
    mallow(front, TOAST_TIP[0] + 0.7, TOAST_TIP[1] - 0.04, min(1.0, 0.4 + t * 0.15), 1.0, (t // 3) % 3)
    for i, (sx, sy) in enumerate([(FIRE_X + 0.8, 2.6), (FIRE_X - 1.6, 3.0), (FIRE_X + 0.1, 1.9)]):
        if 3 <= t and (t + i * 2) % 6 < 3:
            glyphs.append((sx, sy, "✦", GOLD_TEXT))
    if t >= 4:
        glyphs.append((19.0, 0.6, "perfect!", CARROT))
    room(rects, front)


BOX = "#b98a5a"
BOX_DARK = "#8a6240"
BOX_LIGHT = "#d6ab7b"
TAPE = "#e6d29e"
WIRE_G = "#3d6e46"
SOCKET_G = "#2f4f35"
BOX_X = 30.5
TX = 4.0


def light_box(rects, hop=0.0):
    """An open cardboard box of decorations, flaps up, a bauble and some tinsel peeking out."""
    x, y = BOX_X, 5.7 - hop
    rects += [(x + 0.9, y - 0.5, 1.1, 0.6, "#e5484d"), (x + 1.25, y - 0.68, 0.4, 0.2, GOLD),
              (x + 3.4, y - 0.35, 2.0, 0.42, PINE), (x + 3.6, y - 0.3, 0.3, 0.16, GOLD), (x + 4.6, y - 0.25, 0.3, 0.16, "#e5484d")]
    rects += [(x, y, 6.4, 2.3, BOX_DARK), (x + 0.15, y + 0.12, 6.1, 2.06, BOX), (x + 0.15, y + 0.12, 6.1, 0.3, BOX_DARK),
              (x - 1.2, y - 0.62, 1.5, 0.42, BOX_LIGHT), (x - 0.6, y - 0.25, 0.9, 0.3, BOX_LIGHT),
              (x + 6.1, y - 0.62, 1.5, 0.42, BOX_LIGHT), (x + 6.1, y - 0.25, 0.9, 0.3, BOX_LIGHT),
              (x + 2.6, y + 0.42, 1.2, 0.6, TAPE), (x + 0.6, y + 1.3, 2.0, 0.14, BOX_DARK), (x + 0.6, y + 1.6, 1.4, 0.14, BOX_DARK)]


def bulb(front, bx, by, colour, lit=True):
    """One Christmas light on the wire: a dark socket, a coloured bulb and its shine."""
    on = colour if lit else blend(colour, "#3c3c3c", 0.55)
    front += [(bx - 0.22, by + 0.05, 0.44, 0.22, SOCKET_G), (bx - 0.32, by + 0.25, 0.64, 0.48, on),
              (bx - 0.2, by + 0.32, 0.18, 0.14, "#ffffff" if lit else on)]


def bulb_colour(i, step, mode):
    """The colour of bulb i, and whether it is lit, for the light pattern `mode` at a step."""
    if mode == "flash":
        return LIGHTS[step % len(LIGHTS)], True
    if mode == "chase":
        return LIGHTS[i % len(LIGHTS)], (i + step) % 3 != 0
    return LIGHTS[(i + step) % len(LIGHTS)], (i * 2 + step) % 7 != 0


def tangle(front, p, step, mode, sag=1.2):
    """The string of lights wound round him: three bands, a loose end with a plug, and a lead to the box."""
    s = 0.75 if p.get("squish") else 0.0
    y0 = p["y"] + (0.6 if p["legs"] == "tuck" else 0.0) + s
    bx, bw, bh = p["x"] + (2 if s else 3), 14 if s else 12, 4 - s
    i = 0
    lead = (bx + bw + 0.1, y0 + bh * 0.3)
    end = (BOX_X + 0.9, 5.8)
    n = 10
    points = [(lead[0] + (end[0] - lead[0]) * k / n, lead[1] + (end[1] - lead[1]) * k / n + sag * 4 * (k / n) * (1 - k / n))
              for k in range(n + 1)]
    for (ax, ay), (cx, cy) in zip(points, points[1:]):
        segment(front, ax, ay, cx, cy, WIRE_G, 0.4, 0.2, 3)
    for k in (3, 7):
        colour, lit = bulb_colour(i, step, mode)
        bulb(front, points[k][0], points[k][1], colour, lit)
        i += 1
    segment(front, bx + 0.2, y0 + bh * 0.9, bx - 1.6, 7.6, WIRE_G, 0.4, 0.2, 6)
    front += [(bx - 2.75, 7.32, 1.0, 0.56, STEEL_DARK), (bx - 2.65, 7.38, 0.8, 0.44, "#e8eaee"),
              (bx - 3.05, 7.42, 0.32, 0.1, STEEL_DARK), (bx - 3.05, 7.66, 0.32, 0.1, STEEL_DARK)]
    for b, ((u0, v0), (u1, v1)) in enumerate((((-0.02, 0.07), (1.02, 0.17)), ((-0.02, 0.88), (1.02, 0.6)),
                                              ((-0.02, 0.62), (1.02, 0.95)))):
        x0, yy0, x1, yy1 = bx + u0 * bw, y0 + v0 * bh, bx + u1 * bw, y0 + v1 * bh
        segment(front, x0, yy0, x1, yy1, WIRE_G, 0.95, 0.2, 14)
        for u in ((0.36, 0.62) if b == 0 else (0.12, 0.38, 0.64, 0.9)):
            u += b * 0.05
            colour, lit = bulb_colour(i, step, mode)
            bulb(front, x0 + (x1 - x0) * u, yy0 + (yy1 - yy0) * u, colour, lit)
            i += 1


def tangled_draw(t, live, p, rects, front, glyphs):
    """Sits wrapped up in a string of fairy lights, swaying, perfectly content, as they slowly change colour."""
    p.update(x=TX + px(0.34 * wave(t, 96)), legs="tuck", eyes="down" if 50 <= t < 66 else "happy")
    light_box(rects)
    tangle(front, p, t // 12, "calm")
    if 20 <= t < 38:
        glyphs.append((TX + 16.5, 2.8 - (t - 20) * 0.08, "♪", NOTE))
    room(rects, front)


def tangled_lift(t, base_t, p, rects, front, glyphs):
    """Lifted still wrapped up; the lights flash all together and the lead pulls tight."""
    light_box(rects)
    p.update(x=TX, eyes="big", glint=LIGHTS[(t // 4) % len(LIGHTS)])
    tangle(front, p, t // 4, "flash", sag=0.3)
    glyphs.append((23.0, 0.5, "sparkly!", PURPLE_TEXT))
    room(rects, front)


def tangled_pet(t, base_t, p, rects, front, glyphs):
    """A click tickles him through the lights: he giggles and they chase round him."""
    light_box(rects)
    p.update(x=TX, legs="tuck", eyes="happy", squish=(t // 2) % 2 == 1, mouth=(t // 2) % 2 == 0 and t < 18)
    tangle(front, p, t // 2, "chase")
    glyphs.append((22.0, 0.9, "tee-hee!", BODY))
    for i, (sx, sy) in enumerate([(TX + 1.0, 2.4), (TX + 17.0, 2.8), (TX + 8.0, 1.4)]):
        if (t + i * 2) % 6 < 3:
            glyphs.append((sx, sy, "✦", LIGHTS[(i + t // 3) % len(LIGHTS)]))
    room(rects, front)


BUG_RED = "#e5484d"
BUG_DARK = "#241a18"
WING = "#e8eef5"
POT = "#c0653a"
POT_DARK = "#a14f2c"
SOIL = "#5a3a24"
LEAF = "#4fae63"
LB_X = 7.0
POT_X = 27.0


def ladybug(out, x, y, t, s=1.0, facing=-1, wings=0.0):
    """A ladybird, top-left at (x, y): red spotted shell, black head, little legs; wings 0 shut to 1 open."""
    shell = x + (0.42 * s if facing < 0 else 0)
    head = x if facing < 0 else x + 1.2 * s
    up = 0.3 * s * wings
    out += [(shell + 0.1 * s - 0.6 * s * wings - 0.08, y + 0.12 * s - up - 0.06, 0.5 * s + 0.16, 0.3 * s + 0.12, SNOW_EDGE),
            (shell + 0.6 * s + 0.6 * s * wings - 0.08, y + 0.12 * s - up - 0.06, 0.5 * s + 0.16, 0.3 * s + 0.12, SNOW_EDGE),
            (shell + 0.1 * s - 0.6 * s * wings, y + 0.12 * s - up, 0.5 * s, 0.3 * s, WING),
            (shell + 0.6 * s + 0.6 * s * wings, y + 0.12 * s - up, 0.5 * s, 0.3 * s, WING)]
    out += [(shell + 0.12 * s, y, 0.96 * s, 0.14 * s, BUG_RED), (shell, y + 0.1 * s, 1.2 * s, 0.42 * s, BUG_RED),
            (shell + 0.52 * s, y + 0.04 * s, 0.17 * s, 0.48 * s, BUG_DARK),
            (shell + 0.18 * s, y + 0.18 * s, 0.24 * s, 0.14 * s, BUG_DARK), (shell + 0.8 * s, y + 0.2 * s, 0.24 * s, 0.14 * s, BUG_DARK),
            (shell + 0.3 * s, y + 0.06 * s, 0.18 * s, 0.08 * s, "#ff9a9a"),
            (head, y + 0.2 * s, 0.42 * s, 0.3 * s, BUG_DARK), (head + (0.04 if facing < 0 else 0.21) * s, y + 0.24 * s, 0.17 * s, 0.1 * s, "#ffffff"),
            (head + (-0.18 if facing < 0 else 0.42) * s, y + (0.06 if t % 6 < 3 else 0.12) * s, 0.18 * s, 0.1 * s, BUG_DARK)]
    for k in range(3):
        out.append((shell + (0.14 + k * 0.36) * s + (0.06 * s if (t // 3 + k) % 2 else 0), y + 0.52 * s, 0.18 * s, 0.12 * s, BUG_DARK))


def pot_plant(rects, t):
    """A little potted plant with a pink flower, its leaves swaying a touch."""
    s = 0.12 * wave(t, 30)
    rects += [(POT_X + 1.55, 3.9, 0.24, 2.5, PINE_DARK),
              (POT_X + 0.3 + s, 4.9, 1.35, 0.42, LEAF), (POT_X + 1.75 - s, 4.35, 1.4, 0.42, PINE),
              (POT_X + 0.5 - s, 5.55, 1.15, 0.38, PINE), (POT_X + 1.75 + s, 5.25, 1.2, 0.38, LEAF),
              (POT_X + 1.0 + s, 3.45, 0.55, 0.34, PINK), (POT_X + 2.0 + s, 3.45, 0.55, 0.34, PINK),
              (POT_X + 1.45 + s, 3.15, 0.55, 0.34, PINK), (POT_X + 1.45 + s, 3.75, 0.55, 0.34, PINK),
              (POT_X + 1.5 + s, 3.48, 0.45, 0.28, GOLD),
              (POT_X, 6.35, 3.4, 0.45, POT_DARK), (POT_X + 0.12, 6.4, 3.16, 0.3, POT), (POT_X + 0.3, 6.8, 2.8, 1.2, POT),
              (POT_X + 0.3, 6.8, 2.8, 0.14, POT_DARK), (POT_X + 0.25, 6.28, 2.9, 0.14, SOIL)]


def crossed_eyes(front, x, y, blink=False):
    """His eyes drawn big and crossed, both looking in at his nose (covering his usual ones)."""
    front += [(x + 5, y + 1, 1, 1, BODY), (x + 12, y + 1, 1, 1, BODY)]
    if blink:
        front += [(x + 4.7, y + 1.45, 1.6, 0.3, EYE), (x + 11.7, y + 1.45, 1.6, 0.3, EYE),
                  (x + 4.7, y + 1.45, 1.6, 0.3, EYE), (x + 11.7, y + 1.45, 1.6, 0.3, EYE)]
    else:
        front += [(x + 4.7, y + 0.8, 1.6, 1.3, "#ffffff"), (x + 11.7, y + 0.8, 1.6, 1.3, "#ffffff"),
                  (x + 5.55, y + 1.3, 0.75, 0.75, EYE), (x + 11.7, y + 1.3, 0.75, 0.75, EYE)]


def lb_draw(t, live, p, rects, front, glyphs):
    """A ladybug sits on his nose; he gazes at it cross-eyed, and now and then it opens its wings."""
    y = 3.0 + (0.08 if (t // 15) % 2 else 0.0)
    p.update(x=LB_X, y=y)
    pot_plant(rects, t)
    crossed_eyes(front, LB_X, y, t in (33, 34, 77, 78))
    phase = t % 30
    wings = (1.0 if phase % 2 else 0.7) if 20 <= phase < 27 else 0.0
    ladybug(front, LB_X + 9.5 - 1.46, y + 1.95, t, 1.8, -1 if t < 45 else 1, wings)
    if 60 <= t < 74:
        glyphs.append((LB_X + 9.2, 1.6 - (t - 60) * 0.1, "♥", HEART))
    room(rects, front)


def lb_lift(t, base_t, p, rects, front, glyphs):
    """Carried off with the ladybug clinging on to his nose, wings aflutter."""
    pot_plant(rects, base_t + t)
    p.update(x=LB_X)
    crossed_eyes(front, LB_X, 3.0)
    ladybug(front, LB_X + 9.5 - 1.46, 4.95, t, 1.8, -1, 1.0 if t % 2 else 0.6)
    glyphs.append((LB_X + 18.0, 0.4, "hold on!", RED_TEXT))
    room(rects, front)


def lb_pet(t, base_t, p, rects, front, glyphs):
    """A click: the ladybug flutters up in a little hop and lands back; he giggles."""
    pot_plant(rects, base_t)
    hop = math.sin(math.pi * min(t, 12) / 12) * 1.6
    p.update(x=LB_X, squish=t >= 13 and (t // 2) % 2 == 1)
    y = 3.0 + (0.75 if p["squish"] else 0.0)
    crossed_eyes(front, LB_X, y, t >= 13 and (t // 2) % 2 == 1)
    ladybug(front, LB_X + 9.5 - 1.46, y + 1.95 - hop, t, 1.8, -1, (1.0 if t % 2 else 0.5) if t < 12 else 0.0)
    if t >= 12:
        glyphs.append((LB_X + 17.0, 0.8, "tickles!", BODY))
    room(rects, front)


BX = 11.0
SNOWMAN_HAT = "#5470c6"


def tiny_snowman(front, cx, cx2, wave_arm=0.0):
    """A little two-ball snowman with coal eyes, a carrot nose, twig arms and a blue hat."""
    snowball(front, cx, 2.3, 1.5)
    snowball(front, cx2, 1.1, 1.0)
    front += [(cx2 - 0.5, 0.95, 0.22, 0.16, COAL), (cx2 + 0.25, 0.95, 0.22, 0.16, COAL),
              (cx2 - 0.02, 1.18, 0.65, 0.16, CARROT),
              (cx - 2.1, 2.05 - wave_arm, 0.7, 0.14, TRUNK), (cx - 2.45, 1.85 - wave_arm * 1.6, 0.2, 0.24, TRUNK),
              (cx + 1.4, 2.05, 0.7, 0.14, TRUNK), (cx + 2.2, 1.85, 0.2, 0.24, TRUNK),
              (cx - 0.12, 2.1, 0.24, 0.16, COAL), (cx - 0.12, 2.5, 0.24, 0.16, COAL),
              (cx2 - 0.72, 0.5, 1.44, 0.24, SNOWMAN_HAT), (cx2 - 0.45, 0.18, 0.9, 0.34, SNOWMAN_HAT)]


def bal_draw(t, live, p, rects, front, glyphs):
    """Balances a tiny snowman on his head, arms out, tongue poking out in concentration, swaying."""
    x = BX + px(0.25 * wave(t, 48))
    cx = BX + 9.0 + px(0.6 * wave(t, 48, -0.12))
    p.update(x=x, left="out", right="out", eyes="up", blink=t in (20, 70))
    tiny_snowman(front, cx, cx + px(0.3 * wave(t, 48, -0.22)))
    front += [(x + 8.9, 5.7, 1.5, 0.25, EYE), (x + 9.7, 5.95, 0.55, 0.4, TONGUE)]
    room(rects, front)


def bal_lift(t, base_t, p, rects, front, glyphs):
    """Carried off still balancing it, the little snowman wobbling wildly."""
    p.update(x=BX, eyes="up", left="out", right="out")
    cx = BX + 9.0 + 0.9 * wave(t, 6)
    tiny_snowman(front, cx, cx + 0.5 * wave(t, 6, -0.2))
    front += [(BX + 8.9, 5.7, 1.5, 0.25, EYE), (BX + 9.7, 5.95, 0.55, 0.4, TONGUE)]
    glyphs.append((BX + 15.5, 0.6, "steady...", BLUE_TEXT))
    room(rects, front)


def bal_pet(t, base_t, p, rects, front, glyphs):
    """A click: the little snowman waves its twig arm at him and he beams."""
    p.update(x=BX, left="out", right="out", eyes="up" if t < 6 else "happy")
    tiny_snowman(front, BX + 9.0, BX + 9.0, 0.3 if (t // 2) % 2 else 0.0)
    if t >= 4:
        glyphs.append((BX + 18.0, 0.6, "friend!", GREEN_TEXT))
    float_hearts(glyphs, t, [(BX + 13.0, 3.2)], start=4)
    room(rects, front)


JX = 11.0


def juggle_balls(t, height=1.5):
    """Where the three snowballs are in an endless three-ball cascade at moment t."""
    lh, rh = (JX + 2.5, 2.05), (JX + 15.5, 2.05)
    spots = []
    for throw, home, other in ((0, lh, rh), (4, rh, lh), (8, lh, rh)):
        k = (t - throw) % 24
        if k < 10:
            f = k / 10
            spots.append((home[0] + (other[0] - home[0]) * f, home[1] - 4 * height * f * (1 - f)))
        elif k < 12:
            spots.append(other)
        elif k < 22:
            f = (k - 12) / 10
            spots.append((other[0] + (home[0] - other[0]) * f, other[1] - 4 * height * f * (1 - f)))
        else:
            spots.append(home)
    return spots


def juggle_draw(t, live, p, rects, front, glyphs):
    """Juggles three snowballs on and on with sleepy, can't-be-bothered eyes, tapping a foot."""
    p.update(x=JX, left="up", right="up", eyes="sleepy", blink=t in (30, 31, 66, 67),
             legs="stepA" if t % 12 < 2 else "stand")
    for cx, cy in juggle_balls(t):
        snowball(front, cx, cy)
    if 36 <= t < 54:
        glyphs.append((JX + 17.5, 2.4 - (t - 36) * 0.08, "♪", NOTE))
    room(rects, front)


def juggle_lift(t, base_t, p, rects, front, glyphs):
    """Carried off and still juggling, very pleased with himself."""
    p.update(x=JX, eyes="happy" if t >= 4 else "wide")
    for cx, cy in juggle_balls(base_t + t * 2):
        snowball(front, cx, cy)
    glyphs.append((JX + 18.0, 0.5, "look ma!", NOTE))
    room(rects, front)


def juggle_pet(t, base_t, p, rects, front, glyphs):
    """A click: all three snowballs land in a neat stack on one paw."""
    p.update(x=JX, left="side", right="up", eyes="up" if t < 8 else "happy")
    stack = [(JX + 15.5, 2.05), (JX + 15.5, 1.27), (JX + 15.5, 0.5)]
    for k, (sx, sy) in enumerate(juggle_balls(base_t)):
        f = ease((t - k * 2) / 6)
        tx, ty = stack[k]
        snowball(front, sx + (tx - sx) * f, sy + (ty - sy) * f - 1.2 * f * (1 - f))
    if t >= 10:
        glyphs.append((JX + 16.6, 0.1, "nailed it", GOLD_TEXT))
    room(rects, front)


PLATEAU = 6.6
SLOPE_X0, SLOPE_X1 = 18.5, 33.0
SLED_TOP = PLATEAU - 1.06
SLED_X = 1.6
GOGGLE = "#3d4250"
GOGGLE_GLASS = "#7fd0ff"
SLED_FLAKES = [(21.5, 0.5, 1), (25.0, 4.2, 1), (28.5, 2.0, 1), (32.0, 5.6, 1), (37.5, 1.2, 1), (12.5, 2.6, 1), (6.0, 0.8, 1)]


def hill(rects):
    """A snowy hilltop on the left, a gentle slope down to the right and a little pine at the bottom."""
    rects += [(0, PLATEAU - 0.14, SLOPE_X0, 0.16, SNOW_EDGE), (0, PLATEAU, SLOPE_X0, 9 - PLATEAU, SNOW)]
    steps = 15
    for i in range(steps):
        x = SLOPE_X0 + i * (SLOPE_X1 - SLOPE_X0) / steps
        ys = PLATEAU + (i + 0.5) / steps * (8.0 - PLATEAU)
        rects += [(x, ys - 0.14, 1.0, 0.16, SNOW_EDGE), (x, ys, 1.0, 9 - ys, SNOW)]
    rects += [(SLOPE_X1, 7.86, 40 - SLOPE_X1, 0.16, SNOW_EDGE), (SLOPE_X1, 8.0, 40 - SLOPE_X1, 1.0, SNOW)]
    rects += [(3.0, 7.4, 1.6, 0.12, SNOW_DASH), (9.5, 7.9, 1.4, 0.12, SNOW_DASH), (14.0, 7.3, 1.2, 0.12, SNOW_DASH),
              (24.0, 8.3, 1.5, 0.12, SNOW_DASH)]
    rects += [(36.6, 7.2, 0.6, 0.75, TRUNK), (35.2, 6.3, 3.4, 0.95, PINE), (35.6, 5.4, 2.6, 0.95, PINE),
              (36.0, 4.6, 1.8, 0.85, PINE), (36.5, 4.1, 0.8, 0.55, PINE), (35.2, 6.95, 3.4, 0.3, PINE_DARK),
              (35.6, 6.05, 2.6, 0.25, PINE_DARK), (36.2, 4.5, 1.2, 0.18, SNOW), (35.7, 5.35, 1.4, 0.16, SNOW)]


def sled(out, sx, top=SLED_TOP):
    """A red wooden sled on steel runners with a curled front and a rope."""
    out += [(sx, top, 15, 0.42, SLED), (sx, top, 15, 0.1, SLED_LIGHT), (sx, top + 0.42, 15, 0.12, SLED_DARK)]
    out += [(sx + k * 3, top + 0.1, 0.18, 0.32, SLED_DARK) for k in range(1, 5)]
    out += [(sx + k, top + 0.54, 0.35, 0.36, STEEL_DARK) for k in (1.2, 7.3, 13.4)]
    out += [(sx + 0.2, top + 0.88, 15.3, 0.18, STEEL), (sx + 15.3, top + 0.2, 0.32, 0.86, STEEL),
            (sx + 14.9, top + 0.12, 0.72, 0.16, STEEL), (sx, top + 0.7, 0.3, 0.3, STEEL)]
    out += [(sx + 15.62, top + 0.3, 0.6, 0.1, ROPE), (sx + 16.05, top + 0.3, 0.18, 0.45, ROPE), (sx + 15.85, top + 0.7, 0.38, 0.1, ROPE)]


def goggles(front, x, top):
    """Ski goggles pushed up on his forehead."""
    front += [(x + 3, top + 0.12, 12, 0.26, GOGGLE)]
    for gx in (x + 4.5, x + 10.5):
        front += [(gx, top - 0.38, 3.0, 0.82, GOGGLE), (gx + 0.22, top - 0.28, 2.56, 0.62, GOGGLE_GLASS),
                  (gx + 0.45, top - 0.22, 0.6, 0.16, "#ffffff")]


def sled_draw(t, live, p, rects, front, glyphs):
    """Sits on his sled at the top of a little slope in falling snow, goggles on, rocking, never quite going."""
    hill(rects)
    sx = SLED_X + px(0.35 * wave(t, 40))
    sled(rects, sx)
    py = SLED_TOP - 4.84
    p.update(x=sx - 1, y=py, legs="tuck", eyes="happy" if 40 <= t < 56 else "right", blink=t in (12, 70))
    goggles(front, sx - 1, py + 0.6)
    snowfall(rects, t, 80, SLED_FLAKES)
    if 42 <= t < 58:
        glyphs.append((sx + 16.5, 1.6 - (t - 42) * 0.07, "♪", NOTE))
    room(rects, front)


def sled_lift(t, base_t, p, rects, front, glyphs):
    """Lifted together with his sled: at last, it moves."""
    hill(rects)
    sx = SLED_X + px(0.35 * wave(base_t, 40))
    p.update(x=sx - 1, y=SLED_TOP - 5.3, legs="tuck", eyes="happy" if t >= 3 else "wide")
    sled(front, sx, SLED_TOP - 0.46)
    goggles(front, sx - 1, SLED_TOP - 4.7)
    for k in range(3):
        front.append((sx + 3 + k * 5, SLED_TOP + 0.75 + ((t + k * 2) % 5) * 0.1, 0.3, 0.2, SNOW_EDGE))
    glyphs.append((sx + 16.5, 0.3, "finally!", RED_TEXT))
    room(rects, front)


def sled_pet(t, base_t, p, rects, front, glyphs):
    """A click: a brave little push forward, then he settles back. Nearly went."""
    hill(rects)
    sx = SLED_X + 0.9 * math.sin(math.pi * min(t, 16) / 16)
    sled(rects, sx)
    py = SLED_TOP - 4.84
    p.update(x=sx - 1, y=py, legs="tuck", eyes="wide" if t < 14 else "happy", left="down" if t < 6 else "side",
             right="down" if t < 6 else "side")
    goggles(front, sx - 1, py + 0.6)
    snowfall(rects, base_t, 80, SLED_FLAKES)
    if t >= 8:
        glyphs.append((sx + 16.5, 0.8, "nearly!", BLUE_TEXT))
    room(rects, front)


ICE_RIM = "#5d93c4"
ICE_SHINE = "#e2f2fd"
WATER = "#1d3f63"
WATER_2 = "#2a5a8a"
RIPPLE = "#6fa3d6"
ROD = "#7d838c"
LINE = "#9aa1ab"
BUCKET = "#8f969f"
BOOT = "#7a4d2d"
BOB_X = 29.0
ROD_TIP = (25.5, 2.2)


def ice_floor(rects):
    """A frozen lake floor with a fishing hole and little snow banks round it."""
    rects += [(0, 7.86, 40, 0.5, ICE_RIM), (0, 7.93, 40, 0.36, ICE)]
    for sx, sw in ((2.0, 2.6), (8.5, 1.6), (15.0, 3.0), (33.5, 2.2), (37.6, 1.4)):
        rects.append((sx, 7.97, sw, 0.1, ICE_SHINE))
    rects += [(27.0, 7.9, 4.0, 0.44, WATER), (27.3, 7.97, 3.4, 0.28, WATER_2),
              (26.2, 7.62, 1.2, 0.38, SNOW_EDGE), (26.32, 7.68, 0.96, 0.3, SNOW),
              (30.7, 7.62, 1.2, 0.38, SNOW_EDGE), (30.82, 7.68, 0.96, 0.3, SNOW)]


def bucket_and_boot(rects, drip_t):
    """A little bucket holding his catch so far: one old boot, still dripping."""
    rects += [(20.6, 5.85, 2.9, 0.12, STEEL_DARK), (20.6, 5.85, 0.18, 0.75, STEEL_DARK), (23.32, 5.85, 0.18, 0.75, STEEL_DARK)]
    rects += [(21.25, 5.15, 1.1, 1.6, BOOT), (21.25, 4.85, 2.15, 0.55, BOOT), (21.2, 4.72, 2.25, 0.16, "#3a2a20"),
              (21.45, 5.5, 0.6, 0.12, "#5c3a22")]
    rects += [(20.5, 6.55, 3.1, 0.25, STONE_LIGHT), (20.7, 6.78, 2.7, 1.22, BUCKET), (20.7, 7.3, 2.7, 0.12, STEEL_DARK)]
    rects.append((23.25, 5.45 + (drip_t % 12) * 0.12, 0.2, 0.22, FLAKE))


def fishing_line(front, tip_dy, by):
    """The rod from his paw up to its tip, and the line down to the bobber at height by."""
    segment(front, 18.6, 6.2, 20.0, 5.4, ROPE, 0.5, 0.3, 4)
    front.append((19.55, 5.85, 0.5, 0.36, STEEL_DARK))
    segment(front, 20.0, 5.4, ROD_TIP[0], ROD_TIP[1] + tip_dy, ROD, 0.45, 0.26, 14)
    segment(front, ROD_TIP[0], ROD_TIP[1] + tip_dy, BOB_X, by - 0.2, LINE, 0.2, 0.2, 22)
    front += [(BOB_X - 0.08, by - 0.2, 0.17, 0.2, BUG_RED), (BOB_X - 0.32, by, 0.64, 0.3, BUG_RED),
              (BOB_X - 0.32, by + 0.3, 0.64, 0.25, SNOW)]


def fish_draw(t, live, p, rects, front, glyphs):
    """Ice fishing by a hole, beanie on, dozing; the bobber bobs, and his bucket holds one old boot."""
    ice_floor(rects)
    bucket_and_boot(rects, t)
    bob = 0.08 if (t // 8) % 2 else 0.0
    by = 7.45 + bob
    for k in range(2):
        w = 0.6 + 1.8 * (((t + k * 8) % 16) / 16)
        rects.append((BOB_X - w / 2, 8.0 + k * 0.12, w, 0.1, RIPPLE))
    p.update(legs="tuck", right="hold", hat=True, y=3.0 + (0.08 if (t // 12) % 2 else 0.0),
             eyes="closed" if 40 <= t < 72 else "sleepy", blink=t in (14, 86))
    fishing_line(front, bob * 0.5, by)
    for i in range(2):
        phase = t - 46 - i * 10
        if 0 <= phase < 14:
            glyphs.append((17.0 + phase * 0.12, 2.6 - phase * 0.12, "z", "#6f9be8"))
    room(rects, front)


def fish_lift(t, base_t, p, rects, front, glyphs):
    """Carried off with his rod, the old boot swinging on the end of the line."""
    ice_floor(rects)
    rects += [(20.5, 6.55, 3.1, 0.25, STONE_LIGHT), (20.7, 6.78, 2.7, 1.22, BUCKET), (20.7, 7.3, 2.7, 0.12, STEEL_DARK)]
    p.update(hat=True, eyes="happy" if t >= 4 else "wide")
    swing = 0.6 * wave(t, 12)
    segment(front, 16.5, 2.6, 22.0, 0.45, ROD, 0.6, 0.26, 10)
    bx = 22.4 + swing
    segment(front, 22.0, 0.45, bx + 0.5, 3.0, LINE, 0.2, 0.2, 14)
    front += [(bx, 3.0, 1.1, 1.5, BOOT), (bx, 4.3, 2.15, 0.55, BOOT), (bx - 0.05, 4.8, 2.25, 0.16, "#3a2a20")]
    glyphs.append((25.5, 0.4, "big catch!", BLUE_TEXT))
    room(rects, front)


def fish_pet(t, base_t, p, rects, front, glyphs):
    """A click: the bobber dips, he wakes with a start... and it bobs back up."""
    ice_floor(rects)
    bucket_and_boot(rects, t)
    dip = 0.35 if 2 <= t < 9 and t % 2 == 0 else 0.15 if 2 <= t < 9 else 0.0
    by = 7.45 + dip
    for k in range(2):
        w = 0.8 + 2.2 * (((t * 2 + k * 8) % 16) / 16)
        rects.append((BOB_X - w / 2, 8.0 + k * 0.12, w, 0.1, RIPPLE))
    p.update(legs="tuck", right="hold", hat=True, eyes="wide" if t < 16 else "happy")
    fishing_line(front, dip * 0.8, by)
    if t >= 3:
        glyphs.append((22.0, 0.4, "a bite?", BLUE_TEXT))
    room(rects, front)


TWIN_X, TWIN_Y = 21.0, 3.0
TWIN_FLAKES = [(3.0, 0.6, 1), (18.0, 2.2, 1), (19.5, 6.2, 1), (27.5, 0.4, 1), (38.5, 3.8, 1), (13.5, 5.2, 1)]


def snow_twin(rects):
    """A snowman built exactly in his shape, coal eyes, carrot nose, wearing his red beanie."""
    x, y = TWIN_X, TWIN_Y
    parts = [(x + 3, y, 12, 4), (x + 1, y + 2, 2, 1), (x + 15, y + 2, 2, 1),
             (x + 4, y + 4, 1, 1), (x + 6, y + 4, 1, 1), (x + 11, y + 4, 1, 1), (x + 13, y + 4, 1, 1)]
    for px, py, w, h in parts:
        rects.append((px - 0.17, py - 0.08, w + 0.34, h + 0.16, SNOW_EDGE))
    for px, py, w, h in parts:
        rects.append((px, py, w, h, SNOW))
    rects += [(x + 4.5, y + 3.2, 1.4, 0.1, SNOW_DASH), (x + 10.4, y + 0.6, 1.2, 0.1, SNOW_DASH), (x + 13.0, y + 2.9, 0.9, 0.1, SNOW_DASH),
              (x + 5, y + 1, 1, 1, COAL), (x + 12, y + 1, 1, 1, COAL),
              (x + 8.4, y + 1.95, 1.4, 0.42, CARROT), (x + 9.8, y + 2.05, 0.6, 0.24, CARROT),
              (x + 7.2, y + 2.7, 0.4, 0.22, COAL), (x + 8.1, y + 2.95, 0.4, 0.22, COAL), (x + 9.5, y + 2.95, 0.4, 0.22, COAL),
              (x + 10.4, y + 2.7, 0.4, 0.22, COAL)]
    beanie(rects, x, y)


def twin_draw(t, live, p, rects, front, glyphs):
    """Stands beside his snow twin, who is wearing his beanie; glances over, gives it a slow little wave."""
    snowfall(rects, t, 96, TWIN_FLAKES)
    snow_twin(rects)
    eyes = "right" if t < 24 or 64 <= t < 80 else "happy" if 56 <= t < 64 else "open"
    arm = "out" if 40 <= t < 46 or 50 <= t < 52 or 56 <= t < 60 else "up" if 46 <= t < 56 else "side"
    p.update(x=0.5, eyes=eyes, right=arm, blink=t in (10, 32, 86), y=3.0 + (0.08 if (t // 16) % 2 else 0.0))
    if 58 <= t < 72:
        glyphs.append((19.0, 2.8 - (t - 58) * 0.12, "♥", HEART))
    room(rects, front)


def twin_lift(t, base_t, p, rects, front, glyphs):
    """Carried away, reaching back towards his twin."""
    snowfall(rects, base_t, 96, TWIN_FLAKES)
    snow_twin(rects)
    p.update(x=0.5, right="out", left="up", eyes="right" if t < 8 else "happy")
    glyphs.append((7.0, 0.2, "see ya, me!", BODY))
    room(rects, front)


def twin_pet(t, base_t, p, rects, front, glyphs):
    """A click: he cheers with both arms up, and a heart pops up between them."""
    snowfall(rects, base_t, 96, TWIN_FLAKES)
    snow_twin(rects)
    p.update(x=0.5, left="up" if (t // 3) % 2 else "out", right="out" if (t // 3) % 2 else "up", eyes="happy")
    if t >= 3:
        glyphs.append((6.0, 0.4, "twins!", BODY))
    float_hearts(glyphs, t, [(19.0, 3.0), (20.5, 3.4)], start=4)
    room(rects, front)


SCENES = [
    {"key": "funny_marshmallow", "label": "Toasting a marshmallow", "group": "Funny", "cycle": 120,
     "draw": marsh_draw, "lift": marsh_lift, "pet": marsh_pet},
    {"key": "funny_tangled", "label": "Tangled in fairy lights", "group": "Funny", "cycle": 96,
     "draw": tangled_draw, "lift": tangled_lift, "pet": tangled_pet},
    {"key": "funny_ladybug", "label": "A ladybug on his nose", "group": "Funny", "cycle": 90,
     "draw": lb_draw, "lift": lb_lift, "pet": lb_pet},
    {"key": "funny_balance", "label": "A tiny snowman on his head", "group": "Funny", "cycle": 96,
     "draw": bal_draw, "lift": bal_lift, "pet": bal_pet},
    {"key": "funny_juggle", "label": "Lazy juggling", "group": "Funny", "cycle": 72,
     "draw": juggle_draw, "lift": juggle_lift, "pet": juggle_pet},
    {"key": "funny_sled", "label": "On a sled that never goes", "group": "Funny", "cycle": 80,
     "draw": sled_draw, "lift": sled_lift, "pet": sled_pet},
    {"key": "funny_fishing", "label": "Ice fishing (caught a boot)", "group": "Funny", "cycle": 96,
     "draw": fish_draw, "lift": fish_lift, "pet": fish_pet},
    {"key": "funny_twin", "label": "With his snow twin", "group": "Funny", "cycle": 96,
     "draw": twin_draw, "lift": twin_lift, "pet": twin_pet},
]
