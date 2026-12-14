"""Funny scenes: Clawd's sweet slapstick moments (slipping on ice, a snowball in
the face, tangled lights, a big sneeze, juggling, a sled crash, a burnt
marshmallow and a bug hunt)."""

import math

from clawd_kit import *  # noqa: F403

RED_TEXT = "#e5484d"
BLUE_TEXT = "#4a90d9"
GOLD_TEXT = "#d99a1e"
DOTS = "#7a92c9"
SNOW_SHADE = "#dce5ef"
SNOW_DASH = "#c3d1e0"
STONE = "#7b818b"
STONE_2 = "#959ca6"
STONE_LIGHT = "#b4bac2"
STICK = "#a0703f"
MARSH_EDGE = "#cdbba3"
TOAST = "#e8ac5a"
TOAST_EDGE = "#a8692b"
CHAR = "#3b2b23"
CHAR_EDGE = "#9a7660"
EMBER = "#ff8a3d"
PUFF = "#c3cad3"
PUFF_EDGE = "#7f8a97"
SMOKE = "#8f969f"
BAG = "#f4f7fb"
SLED = "#c8414b"
SLED_DARK = "#8f2731"
SLED_LIGHT = "#e2646d"
ROPE = "#c9a27a"


def room(*lists):
    """Trims every rectangle to the 40 x 9 room and drops the empty ones."""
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


def segment(out, x0, y0, x1, y1, colour, w=0.45, h=0.2):
    """A thin straight line (a stick, a wire) from (x0, y0) to (x1, y1)."""
    n = max(2, int(max(abs(x1 - x0) / 0.3, abs(y1 - y0) / 0.12)))
    for i in range(n + 1):
        k = i / n
        out.append((x0 + (x1 - x0) * k - w / 2, y0 + (y1 - y0) * k - h / 2, w, h, colour))


def mound(out, cx, top, bottom, half, colour, shape=2.0):
    """A rounded heap from top down to bottom, half wide each side (shape > 2 gives a flatter top)."""
    rows = max(3, round((bottom - top) / 0.2))
    step = (bottom - top) / rows
    for i in range(rows):
        v = (i + 0.5) / rows
        w = half * (1 - (1 - v) ** shape) ** (1 / shape)
        out.append((cx - w, top + i * step, 2 * w, step + 0.01, colour))


def snow_heap(out, cx, top, bottom, half, shape=2.0):
    """A heap of snow with a blue-grey rim, so it shows on a light background too."""
    mound(out, cx, top - 0.14, bottom, half + 0.32, SNOW_EDGE, shape)
    mound(out, cx, top, bottom, half, SNOW, shape)


def chunk(out, x, y, size=1.0):
    """A small lump of flying snow."""
    out += [(x - 0.12, y - 0.07, 0.8 * size + 0.24, 0.4 * size + 0.14, SNOW_EDGE), (x, y, 0.8 * size, 0.4 * size, SNOW)]


def puff(out, x, y, size=1.0, colour=PUFF, edge=PUFF_EDGE):
    """A small round cloud (a breath, a bit of smoke)."""
    w, h = 1.1 * size, 0.5 * size
    out += [(x - 0.12, y + 0.06, w + 0.24, h - 0.12, edge), (x + 0.1, y - 0.06, w - 0.2, h + 0.12, edge),
            (x, y + 0.08, w, h - 0.16, colour), (x + 0.2, y, w - 0.4, h, colour)]


def flame(out, cx, base, h, w=1.3, sway=0.0):
    """A tapering three-colour flame tongue standing on `base`."""
    for colour, hk, wk in ((FLAME_RED, 1.0, 1.0), (FLAME_ORANGE, 0.7, 0.62), (FLAME_YELLOW, 0.4, 0.3)):
        hh = h * hk
        rows = max(2, round(hh / 0.26))
        for r in range(rows):
            k = r / rows
            ww = w * wk * (1 - k ** 1.7)
            if ww > 0.12:
                out.append((cx - ww / 2 + sway * k * k, base - hh * (r + 1) / rows, ww, hh / rows + 0.01, colour))


FIRE_X = 30.0
TOAST_TIP = (28.9, 3.75)


def mallow(out, cx, cy, toast=0.0, burnt=False, live=0):
    """A marshmallow on the stick: white, toasted golden, or burnt."""
    if burnt:
        out += [(cx - 1.0, cy - 0.5, 2.0, 1.0, CHAR_EDGE), (cx - 0.82, cy - 0.4, 1.64, 0.8, CHAR),
                (cx - 0.6, cy - 0.38, 0.7, 0.14, "#5c4536"), (cx - 0.4 + (live % 3) * 0.25, cy + 0.1, 0.26, 0.14, EMBER),
                (cx + 0.3, cy - 0.15, 0.2, 0.12, EMBER if live % 4 < 2 else CHAR)]
        return
    fill, edge = blend(MARSH, TOAST, toast), blend(MARSH_EDGE, TOAST_EDGE, toast)
    out += [(cx - 1.0, cy - 0.5, 2.0, 1.0, edge), (cx - 0.82, cy - 0.4, 1.64, 0.8, fill),
            (cx - 0.62, cy - 0.37, 0.7, 0.14, blend("#ffffff", "#f8dba6", toast)),
            (cx - 0.82, cy + 0.2, 1.64, 0.2, blend(MARSH_EDGE, TOAST_EDGE, min(1.0, toast + 0.3)))]


def campfire(rects, live, flare=0.0):
    """A ring of stones, crossed logs and five flickering flame tongues."""
    for i, (dx, w, tall) in enumerate(((-1.9, 1.3, 0.9), (-0.95, 1.6, 1.35), (0.0, 2.0, 1.8), (0.95, 1.6, 1.35), (1.9, 1.3, 0.9))):
        h = tall + (mix((live // 2) * 13 + i * 7) % 5) * 0.18 + (flare if i == 2 else 0)
        sway = ((mix(live * 3 + i) % 3) - 1) * 0.25
        flame(rects, FIRE_X + dx, 7.25, h, w, sway)
    segment(rects, FIRE_X - 3.0, 7.55, FIRE_X + 2.2, 6.95, LOG, 0.6, 0.36)
    segment(rects, FIRE_X + 3.0, 7.55, FIRE_X - 2.2, 6.95, LOG_LIGHT, 0.6, 0.36)
    rects += [(FIRE_X - 3.35, 7.36, 0.55, 0.4, "#d2a271"), (FIRE_X + 2.8, 7.36, 0.55, 0.4, "#d2a271"),
              (FIRE_X - 3.2, 7.46, 0.25, 0.16, LOG), (FIRE_X + 2.95, 7.46, 0.25, 0.16, LOG)]
    for k, sx in enumerate((25.9, 27.2, 28.5, 29.8, 31.1, 32.4)):
        rects += [(sx, 7.48, 1.2, 0.52, STONE if k % 2 else STONE_2), (sx + 0.2, 7.48, 0.6, 0.12, STONE_LIGHT)]
    for i in range(2):
        phase = (live + i * 5) % 10
        if phase < 7:
            rects.append((FIRE_X - 1.0 + (mix(live // 10 + i * 9) % 6) * 0.4, 4.6 - phase * 0.4, 0.25, 0.14, FLAME_YELLOW))


def mallow_bag(rects):
    """An open, slumped bag of marshmallows on the floor, two spilled beside it."""
    rects += [(20.0, 6.3, 3.6, 1.7, SNOW_EDGE), (20.3, 5.95, 3.0, 0.4, SNOW_EDGE), (20.15, 6.42, 3.3, 1.46, BAG),
              (20.45, 6.05, 2.7, 0.4, BAG)]
    for k, (mx, my) in enumerate(((20.55, 5.55), (21.55, 5.45), (22.5, 5.6))):
        rects += [(mx, my, 1.1, 0.55, MARSH_EDGE), (mx + 0.14, my + 0.07, 0.82, 0.38, MARSH)]
    rects += [(20.15, 6.85, 3.3, 0.62, PINK), (20.95, 6.94, 1.7, 0.44, "#ffffff"), (21.25, 7.0, 0.5, 0.3, MARSH_EDGE),
              (21.85, 7.0, 0.5, 0.3, MARSH_EDGE)]
    rects += [(23.9, 7.45, 1.1, 0.55, MARSH_EDGE), (24.04, 7.52, 0.82, 0.38, MARSH)]


def mallow_on_stick(front, x0, y0, tip, **kind):
    """The toasting stick from his paw to its tip, with a marshmallow unless kind is empty."""
    segment(front, x0, y0, tip[0], tip[1], STICK, 0.42, 0.2)
    if kind:
        mallow(front, tip[0] + 0.7, tip[1] - 0.04, **kind)


def marsh_draw(t, live, p, rects, front, glyphs):
    """Toasts it golden, it catches fire, he panics and blows, then eats the burnt one happily."""
    campfire(rects, live, flare=1.6 if 27 <= t < 30 else 0.0)
    mallow_bag(rects)
    x, y = p["x"], p["y"]
    toast = max(0.0, min(1.0, (t - 2) / 22))
    if t < 27 or t >= 80:
        p.update(legs="tuck", right="hold", eyes="happy" if 22 <= t < 27 else "right", blink=t in (9, 88))
        if 78 <= t < 83:
            p["right"] = "type"
        elif t >= 83 or t < 27:
            bob = 0.08 if (t // 5) % 2 else 0.0
            tip = (TOAST_TIP[0], TOAST_TIP[1] + bob)
            if t >= 80:
                mallow_on_stick(front, 18.4, 6.05, tip, toast=0.0)
            else:
                mallow_on_stick(front, 18.4, 6.05, tip, toast=toast)
        if 22 <= t < 27 and t % 2 == 0:
            glyphs.append((FIRE_X + 0.6, 2.4, "✦", GOLD_TEXT))
        return room(rects, front)
    if t < 34:
        p.update(legs="tuck", right="hold", eyes="wide")
        mallow_on_stick(front, 18.4, 6.05, TOAST_TIP, toast=1.0)
        flame(front, TOAST_TIP[0] + 0.7, TOAST_TIP[1] - 0.5, 1.0 + (live % 3) * 0.15, 1.3)
        glyphs.append((x + 7.8, 1.1, "!!", RED_TEXT))
        return room(rects, front)
    if t < 48:
        blowing = t >= 41
        tips = [(26.6, 3.1), (25.4, 4.0), (27.0, 3.5), (25.0, 3.2)]
        tip = (25.8, 3.3) if blowing else tips[(t // 2) % 4]
        p.update(right="lift", left="out" if blowing else ("up" if (t // 2) % 2 else "out"),
                 eyes="squint", mouth_o=blowing, mouth=not blowing, legs="stand" if blowing else ("stepA" if t % 2 else "stepB"))
        mallow_on_stick(front, 19.7, 5.2, tip, toast=1.0)
        size = 1.5 if not blowing else 1.5 * (48 - t) / 7
        if size > 0.2:
            flame(front, tip[0] + 0.7, tip[1] - 0.5, size + (live % 3) * 0.12, 1.4, 0.3 if t % 2 else -0.3)
        if blowing:
            for i in range(3):
                k = ((t - 41) + i * 2) % 6 / 6
                puff(front, 17.2 + (tip[0] - 18.2) * k, 5.0 + (tip[1] - 5.2) * k, 0.7 + k * 0.5)
        else:
            glyphs.append((x + 4.0, 0.4, "hot hot!", RED_TEXT))
        return room(rects, front)
    hold = (25.0, 3.7)
    if t < 62:
        p.update(right="hold", eyes="wide" if t < 51 else "open", blink=t in (54, 57))
        mallow_on_stick(front, 18.5, 5.45, hold, burnt=True, live=live)
        if t < 51:
            puff(front, hold[0] - 0.1, hold[1] - 1.1 - (t - 48) * 0.3, 1.4, "#a6adb6", SMOKE)
        for i in range(2):
            phase = (t - 48 + i * 4) % 8
            front.append((hold[0] + 0.3 + (0.3 if (phase // 2) % 2 else 0) + i * 0.4, hold[1] - 0.9 - phase * 0.3, 0.3, 0.3, SMOKE))
        if 52 <= t < 60:
            glyphs.append((x + 16.5, 1.0, "...", DOTS))
        if t >= 59:
            p.update(left="up", eyes="closed")
        return room(rects, front)
    if t < 66:
        p.update(right="hold", eyes="closed", mouth=True)
        mallow_on_stick(front, 18.5, 5.45, (12.9, 5.95), burnt=True, live=live)
        return room(rects, front)
    chew = (t // 2) % 2
    p.update(right="hold", eyes="happy", squish=t < 76 and chew == 1, mouth=t < 76 and chew == 0)
    mallow_on_stick(front, 18.5, 5.45, (24.0, 3.4))
    s = 0.75 if p["squish"] else 0
    front += [(x + 10.4, y + 2.9 + s, 0.6, 0.28, CHAR), (x + 7.3, y + 3.0 + s, 0.45, 0.24, CHAR)]
    if t >= 70:
        glyphs.append((19.5, 1.0, "yum!", HEART))
    room(rects, front)


def marsh_lift(t, base_t, p, rects, front, glyphs):
    """Carried off with his golden marshmallow held high."""
    campfire(rects, base_t + t)
    mallow_bag(rects)
    p.update(eyes="happy" if t >= 4 else "wide", left="up", right="up")
    wob = 0.15 if (t // 3) % 2 else -0.15
    segment(front, 16.5, 2.7, 21.2 + wob, 1.45, STICK, 0.42, 0.2)
    mallow(front, 21.9 + wob, 1.4, toast=1.0)
    glyphs.append((23.5, 0.3, "s'more?", CARROT))
    room(rects, front)


def marsh_pet(t, base_t, p, rects, front, glyphs):
    """A click toasts it to a perfect golden brown; his eyes shine at it."""
    campfire(rects, base_t + t)
    mallow_bag(rects)
    p.update(legs="tuck", right="hold", eyes="big" if t >= 2 else "right", glint=GOLD)
    mallow_on_stick(front, 18.4, 6.05, TOAST_TIP, toast=min(1.0, 0.4 + t * 0.15))
    for i, (sx, sy) in enumerate([(FIRE_X + 0.8, 2.6), (FIRE_X - 1.6, 3.0), (FIRE_X + 0.1, 1.9)]):
        if 3 <= t and (t + i * 2) % 6 < 3:
            glyphs.append((sx, sy, "✦", GOLD_TEXT))
    if t >= 4:
        glyphs.append((19.0, 0.6, "perfect!", CARROT))
    float_hearts(glyphs, t, [(10.0, 3.0)], start=8)
    room(rects, front)


PILE = (32.6, 2.3, 8.0, 8.0)
LUMPS = [(26.6, 5.0, 3.4), (38.2, 4.1, 2.6)]
SLED_TOP = 6.94
SLED_HOME = 1.0
SLED_STOP = 8.6
FLIGHT = [(9.5, 1.4), (13.0, 0.4), (16.5, 0.1), (20.0, 0.9)]
POP = [(22.0, 0.9), (20.5, 0.6), (18.5, 0.5), (16.5, 0.6), (14.0, 0.9), (11.5, 1.4), (9.5, 1.9)]


def sled_pile(out, live):
    """A big lumpy snow pile on the right, with a few twinkles."""
    cx, top, bottom, half = PILE
    mound(out, cx, top - 0.14, bottom, half + 0.32, SNOW_EDGE, 2.3)
    for lx, ltop, lhalf in LUMPS:
        mound(out, lx, ltop - 0.14, bottom, lhalf + 0.32, SNOW_EDGE)
    mound(out, cx, top, bottom, half, SNOW, 2.3)
    for lx, ltop, lhalf in LUMPS:
        mound(out, lx, ltop, bottom, lhalf, SNOW)
    lx, ltop, lhalf = LUMPS[0]
    rows = 12
    for i in range(rows):
        v = 0.2 + 0.8 * (i + 0.5) / rows
        w = lhalf * (v * (2 - v)) ** 0.5
        out.append((lx - w, ltop + v * (bottom - ltop) - 0.2, 0.6 + v * 0.8, 0.3, SNOW_SHADE))
    out += [(cx - 4.6, 4.1, 1.4, 0.12, SNOW_DASH), (cx + 1.6, 3.4, 1.2, 0.12, SNOW_DASH), (cx - 0.8, 5.6, 1.6, 0.12, SNOW_DASH),
            (cx + 4.2, 6.2, 1.3, 0.12, SNOW_DASH), (cx - 4.4, 7.0, 1.2, 0.12, SNOW_DASH), (cx + 2.2, 7.2, 1.4, 0.12, SNOW_DASH)]
    for i, (gx, gy) in enumerate(((cx - 2.0, 2.9), (cx + 3.4, 4.6), (cx - 5.0, 5.8))):
        if (live // 3 + i * 2) % 7 < 2:
            out += [(gx - 0.3, gy, 0.8, 0.1, ICE), (gx, gy - 0.18, 0.2, 0.46, ICE)]


def sled(out, sx, top=SLED_TOP):
    """A red wooden sled on two steel runners with a curled front and a rope."""
    out += [(sx, top, 15, 0.42, SLED), (sx, top, 15, 0.1, SLED_LIGHT), (sx, top + 0.42, 15, 0.12, SLED_DARK)]
    out += [(sx + k * 3, top + 0.1, 0.18, 0.32, SLED_DARK) for k in range(1, 5)]
    out += [(sx + k, top + 0.54, 0.35, 0.36, STEEL_DARK) for k in (1.2, 7.3, 13.4)]
    out += [(sx + 0.2, top + 0.88, 15.3, 0.18, STEEL), (sx + 15.3, top + 0.2, 0.32, 0.86, STEEL),
            (sx + 14.9, top + 0.12, 0.72, 0.16, STEEL), (sx, top + 0.7, 0.3, 0.3, STEEL)]
    out += [(sx + 15.62, top + 0.3, 0.6, 0.1, ROPE), (sx + 16.05, top + 0.3, 0.18, 0.45, ROPE), (sx + 15.85, top + 0.7, 0.38, 0.1, ROPE)]


def snow_cap(front, x, top):
    """A lumpy heap of snow sitting on his head (top = the top of his body), dripping down."""
    snow_heap(front, x + 9.4, top - 0.85, top + 0.3, 2.6)
    snow_heap(front, x + 7.0, top - 0.45, top + 0.3, 1.7)
    snow_heap(front, x + 11.8, top - 0.3, top + 0.3, 1.2)
    front += [(x + 5.6, top + 0.2, 0.75, 0.7, SNOW_EDGE), (x + 5.72, top + 0.2, 0.5, 0.58, SNOW),
              (x + 12.9, top + 0.2, 0.55, 0.42, SNOW_EDGE), (x + 13.0, top + 0.2, 0.35, 0.3, SNOW)]


def sled_where(t):
    """Where the sled is and where he is at moment t: (sx, px, py, legs)."""
    if t < 10:
        return SLED_HOME, SLED_HOME - 1, 2.1, "tuck"
    if t < 24:
        sx = SLED_HOME + (SLED_STOP - SLED_HOME) * ((t - 10) / 14) ** 2
        return sx, sx - 1, 2.1, "tuck"
    if t < 28:
        fx, fy = FLIGHT[t - 24]
        return SLED_STOP, fx, fy, "dangleA" if t % 2 else "dangleB"
    if t < 40:
        return SLED_STOP, 23.5, 3.0, "tuck"
    if t < 47:
        fx, fy = POP[t - 40]
        return SLED_STOP, fx, fy, "dangleA" if t % 2 else "dangleB"
    if t < 70:
        return SLED_STOP, SLED_STOP - 1, 2.1, "tuck"
    if t < 94:
        sx = SLED_STOP + (SLED_HOME - SLED_STOP) * (t - 70) / 24
        return sx, sx - 1, 2.1, "tuck"
    return SLED_HOME, SLED_HOME - 1, 2.1, "tuck"


def sled_draw(t, live, p, rects, front, glyphs):
    """Whooshes into the snow pile, ends up legs-up in it, pops out snowy and scoots back."""
    sx, px, py, legs = sled_where(t)
    jolt = 0.25 if t in (24, 25) else 0.0
    sled(rects, sx - jolt)
    buried = 28 <= t < 40
    sled_pile(front if buried else rects, live)
    p.update(x=px, y=py, legs=legs)
    if t < 10:
        p.update(eyes="right", blink=t == 4, squish=4 <= t < 9 and t % 2 == 1,
                 left="down" if 4 <= t < 9 and t % 2 else "side", right="down" if 4 <= t < 9 and t % 2 else "side")
    elif t < 24:
        p.update(eyes="happy", left="up" if t >= 12 else "hold", right="up" if t >= 12 else "hold", mouth=t >= 13)
        speed = (t - 10) / 14
        for k, ly in enumerate((3.4, 4.6, 5.8)):
            length = 1.0 + speed * 2.5
            rects.append((max(0.0, sx - 1.2 - length - k * 0.4), ly, length, 0.12, SMOKE))
        if t >= 14:
            for k in range(3):
                chunk(rects, sx - 0.6 - k * 0.9, 7.3 - k * 0.25 - (t % 2) * 0.15, 0.5)
            glyphs.append((min(px + 16.5, 25.0), 0.2, "yahoo!", BODY))
    elif t < 28:
        p.update(eyes="wide", left="out", right="out", mouth_o=True)
    elif t < 40:
        p.update(left="none", right="none")
        cx = PILE[0]
        kick = (t // 2) % 2
        front.append((cx - 6.0, 0.95, 12.0, 1.5, BODY))
        for k, lx in enumerate((cx - 5.0, cx - 3.0, cx + 2.0, cx + 4.0)):
            h = 0.9 if (k % 2) == kick else 0.5
            front.append((lx, 0.95 - h, 1.0, h, BODY))
        snow_heap(front, cx - 6.1, 1.7, 2.45, 1.4)
        snow_heap(front, cx + 6.1, 1.7, 2.45, 1.4)
        snow_heap(front, cx - 0.4, 2.05, 2.45, 4.2)
        if t >= 33 and t % 4 < 2:
            chunk(front, cx - 6.8 - (t % 4) * 0.6, 0.9 + (t % 4) * 0.4, 0.5)
            chunk(front, cx + 6.2 + (t % 4) * 0.6, 0.7 + (t % 4) * 0.4, 0.5)
        if t < 33:
            for i in range(6):
                dt = t - 28 + 1
                chunk(front, cx - 1.0 + (i - 2.5) * 0.9 * dt * 0.6, 1.0 - (0.5 + (i % 3) * 0.2) * dt + 0.12 * dt * dt, 0.7)
        else:
            glyphs.append((19.0, 0.9, "mmf!", BODY))
    elif t < 47:
        p.update(eyes="squint", left="up", right="up")
        if t < 44:
            for i in range(5):
                dt = t - 40 + 1
                chunk(rects, PILE[0] + (i - 2) * 1.1 * dt * 0.5, 1.6 - (0.4 + (i % 2) * 0.3) * dt + 0.1 * dt * dt, 0.6)
        snow_cap(front, px, py)
    elif t < 70:
        p.update(eyes="open" if t < 57 else "happy", blink=t in (50, 53), squish=t in (47, 48),
                 right="up" if 58 <= t < 64 else "side")
        if t < 66:
            snow_cap(front, px, py + 0.6 + (0.75 if t in (47, 48) else 0))
        if 57 <= t < 65:
            glyphs.append((px + 2.0, 0.1, "again!", CARROT))
        if t >= 64:
            p.update(eyes="closed", x=px + (0.3 if t % 2 else -0.3))
            for i in range(4):
                dt = t - 64 + 1
                side = -1 if i % 2 else 1
                chunk(front, px + 9 + side * (2.0 + dt * 1.1 + i * 0.3), py + 0.4 - 0.5 * dt + 0.15 * dt * dt + i * 0.2, 0.6)
    else:
        paddle = (t // 3) % 2
        paddle = paddle and t < 92
        p.update(eyes="left" if t < 90 else "right", left="down" if paddle else "side", right="down" if paddle else "side",
                 squish=paddle)
        if paddle:
            chunk(rects, px + 1.6, 7.3, 0.4)
            chunk(rects, px + 16.2, 7.3, 0.4)
    room(rects, front)


def sled_lift(t, base_t, p, rects, front, glyphs):
    """Lifted still sitting on his sled: he thinks it flies."""
    sled_pile(rects, base_t + t)
    sway = 0.2 if (t // 4) % 2 else -0.2
    sx = sled_where(base_t if not 24 <= base_t < 47 else 47)[0]
    p.update(x=sx - 1, legs="tuck", eyes="happy" if t >= 3 else "wide", left="up", right="up")
    sled(front, p["x"] + 1 + sway, p["y"] + 4.84)
    if t % 6 < 3:
        chunk(front, p["x"] + 4 + (t % 6), 8.5 - 0.0, 0.4)
    glyphs.append((p["x"] + 18.5, 0.4, "flying!", BLUE_TEXT))
    room(rects, front)


def sled_pet(t, base_t, p, rects, front, glyphs):
    """A click makes the snow pile burst into snowflake confetti; he bounces for joy."""
    bt = base_t if not 24 <= base_t < 47 else 47
    sx, px, py, legs = sled_where(bt)
    sled(rects, sx)
    sled_pile(rects, t)
    p.update(x=px, y=py, legs=legs, eyes="happy", squish=(t // 3) % 2 == 1, left="up" if t % 6 < 3 else "side",
             right="side" if t % 6 < 3 else "up")
    if 47 <= bt < 66:
        snow_cap(front, px, py + 0.6 + (0.75 if p["squish"] else 0))
    for i in range(7):
        phase = t - i
        if 0 <= phase < 18:
            gx = PILE[0] + (i - 3) * 0.6 * min(phase, 6) * 0.5
            gy = 1.2 - min(phase, 5) * 0.2 + max(0, phase - 5) * 0.32
            glyphs.append((gx, gy, "❄", BLUE_TEXT if i % 2 else ICE))
    if t >= 3:
        glyphs.append((px + 2.0, 0.1, "yay!", CARROT))
    room(rects, front)


ICE_RIM = "#5d93c4"
ICE_SHINE = "#e2f2fd"
SIGN = "#f2c94c"
SIGN_EDGE = "#3a3226"
ICE_X0, ICE_X1 = 16.0, 33.0


def ice_patch(rects, glyphs, live, px):
    """A long shiny patch of ice on the floor, twinkling where he is not standing."""
    x0, x1 = ICE_X0, ICE_X1
    rects += [(x0 + 0.5, 7.7, x1 - x0 - 1.0, 0.6, ICE_RIM), (x0, 7.82, x1 - x0, 0.4, ICE_RIM),
              (x0 + 0.6, 7.8, x1 - x0 - 1.2, 0.42, ICE), (x0 + 0.15, 7.92, x1 - x0 - 0.3, 0.2, ICE)]
    for sx, sw in ((1.4, 2.6), (5.8, 1.5), (9.6, 3.0), (14.0, 1.6)):
        rects.append((x0 + sx, 7.86, sw, 0.1, ICE_SHINE))
    k = (live // 5) % 6
    if k < 3:
        gx = x0 + (2.5, 8.5, 13.5)[k]
        if not px + 2 < gx < px + 17:
            glyphs.append((gx, 6.7, "✦", BLUE_TEXT))


def caution_sign(rects):
    """A yellow warning triangle with an exclamation mark on a little post, snow on top."""
    cx, top, rows = 37.0, 2.6, 9
    rects.append((cx - 0.2, top + 2.0, 0.4, 8.0 - top - 2.0, STEEL_DARK))
    for r in range(rows):
        w = 0.7 + r * 0.5
        rects.append((cx - w / 2, top + r * 0.25, w, 0.26, SIGN_EDGE))
    for r in range(1, rows - 1):
        w = 0.7 + r * 0.5 - 0.75
        rects.append((cx - w / 2, top + r * 0.25 + 0.04, w, 0.24, SIGN))
    rects += [(cx - 0.17, top + 0.72, 0.34, 0.75, SIGN_EDGE), (cx - 0.17, top + 1.6, 0.34, 0.2, SIGN_EDGE)]
    snow_heap(rects, cx, top - 0.3, top + 0.1, 0.8)


def slip_where(t):
    """His x, y and legs at moment t of the slip."""
    if t < 14:
        return t * 0.43, 3.0, "stepA" if (t // 2) % 2 else "stepB"
    if t < 22:
        return 5.6 + (t - 14) * 0.65, 3.0, "stepA" if t % 2 else "stepB"
    if t < 25:
        return (10.8, 11.4, 11.9)[t - 22], (2.3, 1.7, 2.0)[t - 22], "dangleA" if t % 2 else "dangleB"
    if t < 32:
        return 12.2 + (t - 25) * 0.12, 3.0, "tuck"
    if t < 60:
        return 13.0, 3.0, "tuck"
    if t < 66:
        return 13.0, 3.0, "stand"
    if t < 88:
        return 13.0 - (t - 66) * 13.0 / 22, 3.0, "stepA" if (t // 3) % 2 else "stepB"
    return 0.0, 3.0, "stand"


def ice_chip(out, x, y):
    """A little flying chip of ice."""
    out += [(x, y, 0.45, 0.22, ICE_RIM), (x + 0.08, y + 0.04, 0.29, 0.12, ICE_SHINE)]


def slip_draw(t, live, p, rects, front, glyphs):
    """Strolls onto the ice, skids, lands on his bottom, sees stars, then tiptoes off."""
    px, py, legs = slip_where(t)
    caution_sign(rects)
    ice_patch(rects, glyphs, live, px)
    p.update(x=px, y=py, legs=legs)
    if t < 14:
        p.update(eyes="right", blink=t == 6)
        if 2 <= t < 13:
            glyphs.append((px + 16.5, 1.8 - (t % 4) * 0.15, "♪", NOTE))
    elif t < 22:
        p.update(x=px + (0.3 if t % 2 else -0.3), eyes="wide", left="up" if t % 2 else "out", right="out" if t % 2 else "up")
        for k in range(3):
            rects.append((px + 1.0 - k * 1.3 - (t % 2) * 0.3, 7.25 + k * 0.22, 1.1, 0.1, ICE_RIM))
        glyphs.append((px + 16.5, 0.3, "uh-oh!", RED_TEXT))
    elif t < 25:
        p.update(eyes="wide", left="up", right="up", mouth_o=True)
        for k in range(3):
            rects.append((px + 3.5 + k * 4.0, py + 5.9 + (k % 2) * 0.2, 2.2, 0.1, ICE_RIM))
    elif t < 46:
        if t < 27:
            p.update(squish=True, eyes="closed", left="out", right="out")
        else:
            p.update(eyes=("left", "up", "right", "down")[(t // 2) % 4])
            cx, cy = px + 9.2, 2.5
            for k in range(3):
                a = live * 0.55 + k * 2.094
                glyphs.append((cx + 5.0 * math.cos(a) - 0.6, cy + 0.5 * math.sin(a) - 0.6, "✦", (GOLD_TEXT, CARROT, GOLD_TEXT)[k]))
        if 25 <= t < 31:
            glyphs.append((px + 2.0, 0.4, "bump!", BODY))
            for i in range(6):
                dt = t - 24
                ice_chip(front, px + 9 + (i - 2.5) * 0.9 * dt, 7.6 - (0.5 + (i % 3) * 0.15) * dt + 0.15 * dt * dt)
    elif t < 52:
        p.update(x=px + (0.3 if t % 2 else -0.3), eyes="closed")
    elif t < 54:
        p.update(eyes="open", blink=t == 53)
    elif t < 60:
        p.update(eyes="happy")
    elif t < 66:
        p.update(x=px + (0.15 if (t // 2) % 2 else -0.15), eyes="down", left="out", right="out")
    else:
        on_ice = px > 3.0
        p.update(eyes="down" if on_ice else "right", left="out" if on_ice else "side", right="out" if on_ice else "side",
                 blink=t == 89)
    room(rects, front)


def slip_lift(t, base_t, p, rects, front, glyphs):
    """Carried off the ice, a relieved little sweat drop by his head."""
    px = min(slip_where(base_t)[0], 15.0)
    caution_sign(rects)
    ice_patch(rects, glyphs, base_t + t, px)
    p.update(x=px, eyes="happy" if t >= 4 else "wide")
    dy = (t % 10) * 0.05
    front += [(px + 16.45, 1.95 + dy, 0.3, 0.25, ICE_RIM), (px + 16.25, 2.15 + dy, 0.7, 0.55, ICE_RIM),
              (px + 16.4, 2.25 + dy, 0.4, 0.35, ICE)]
    glyphs.append((min(px + 18.0, 28.0), 0.4, "phew!", BLUE_TEXT))
    room(rects, front)


def slip_pet(t, base_t, p, rects, front, glyphs):
    """A click makes him wobble on the ice, then strike a proud balancing pose."""
    px = max(0.4, slip_where(base_t)[0])
    caution_sign(rects)
    ice_patch(rects, glyphs, base_t, px)
    if t < 12:
        p.update(x=px + (0.35 if t % 2 else -0.35), eyes="wide", legs="stepA" if t % 2 else "stepB",
                 left="up" if (t // 2) % 2 else "out", right="out" if (t // 2) % 2 else "up")
    else:
        p.update(x=px, eyes="happy", left="up", right="out", legs="stand")
        glyphs.append((min(px + 17.5, 28.0), 0.6, "ta-da!", CARROT))
        for i, (sx, sy) in enumerate([(px + 0.5, 1.2), (px + 19.5, 2.4)]):
            if (t + i * 2) % 6 < 3:
                glyphs.append((sx, sy, "✦", GOLD_TEXT))
    room(rects, front)


def snowball(out, cx, cy, size=1.0):
    """A round snowball centred on (cx, cy)."""
    w, h = 1.9 * size, 0.95 * size
    out += [(cx - w / 2 + 0.3 * size, cy - h / 2 - 0.07, w - 0.6 * size, h + 0.14, SNOW_EDGE),
            (cx - w / 2, cy - h / 2 + 0.16 * size, w, h - 0.32 * size, SNOW_EDGE),
            (cx - w / 2 + 0.38 * size, cy - h / 2 + 0.05, w - 0.76 * size, h - 0.1, SNOW),
            (cx - w / 2 + 0.14, cy - h / 2 + 0.22 * size, w - 0.28, h - 0.44 * size, SNOW),
            (cx - w * 0.22, cy - h * 0.28, w * 0.2, h * 0.16, "#ffffff")]


def sb_pile(rects):
    """A small heap of snow by his side to make snowballs from."""
    snow_heap(rects, 19.4, 6.6, 8.0, 2.4)
    rects += [(18.0, 7.3, 1.0, 0.1, SNOW_DASH), (19.9, 7.55, 0.9, 0.1, SNOW_DASH)]


def face_splat(front, x, y, slide=0.0):
    """A white splat of snow on his face, one eye under it, drips running down."""
    y += slide
    parts = [(4.3, 0.85, 7.0, 1.95), (4.9, 0.45, 2.3, 0.5), (8.1, 0.5, 2.1, 0.45), (3.8, 1.35, 0.9, 0.9),
             (10.9, 1.15, 0.85, 1.05), (5.4, 2.7, 1.7, 0.5), (8.5, 2.7, 2.2, 0.55),
             (6.0, 3.1, 0.6, 0.45 + slide * 0.8), (9.5, 3.15, 0.5, 0.7 + slide)]
    for dx, dy, w, h in parts:
        front.append((x + dx - 0.14, y + dy - 0.08, w + 0.28, h + 0.16, SNOW_EDGE))
    for dx, dy, w, h in parts:
        front.append((x + dx, y + dy, w, h, SNOW))
    front += [(x + 6.2, y + 1.3, 1.2, 0.12, SNOW_DASH), (x + 8.8, y + 1.9, 0.9, 0.12, SNOW_DASH)]


def sb_draw(t, live, p, rects, front, glyphs):
    """Makes a snowball and throws it off to the right; one comes back, splat, right in his face."""
    sb_pile(rects)
    x, y = p["x"], p["y"]
    p["hat"] = True
    if t < 7:
        p.update(right="type", eyes="down")
        if t >= 3:
            snowball(front, x + 19.6, y + 3.0, 0.6 + (t - 3) * 0.15)
    elif t < 16:
        p.update(right="hold", eyes="wink" if t >= 9 else "right")
        snowball(front, x + 18.6, y + 1.85, 1.25 + (0.08 if t % 2 else 0))
    elif t < 20:
        p.update(right="up", eyes="squint")
        snowball(front, x + 15.5, y - 1.1, 1.25)
    elif t < 38:
        p.update(right="out" if t < 23 else "side", eyes="right" if t < 31 else "happy")
        if t < 28:
            bx = x + 18.5 + (t - 20) * 2.7
            if bx < 39.2:
                snowball(front, bx, y + 1.2 - 2.0 * math.sin(math.pi * (t - 20) / 12), 1.25)
        if 28 <= t < 31:
            glyphs.append((38.0, 1.8, "✦", GOLD_TEXT))
        if 30 <= t < 38:
            glyphs.append((x + 18.0, 1.0, "got 'em!", DONE))
    elif t < 48:
        p.update(eyes="happy" if t < 44 else "wide")
        bx = 39.2 - (t - 38) * 3.0
        by = 2.5 + (t - 38) * 0.19 - 0.6 * math.sin(math.pi * (t - 38) / 10)
        snowball(front, bx, by, 1.5)
        front += [(bx + 1.6, by - 0.25, 1.5, 0.1, SMOKE), (bx + 1.8, by + 0.2, 1.1, 0.1, SMOKE)]
    elif t < 70:
        squish = t in (48, 49)
        s = 0.75 if squish else 0.0
        slide = max(0.0, (t - 62) * 0.1)
        p.update(squish=squish, eyes="closed" if t < 50 else "open", blink=t in (52, 55))
        face_splat(front, x, y + s, slide)
        if t < 53:
            dt = t - 47
            for k in range(8):
                a = k * math.pi / 4
                chunk(front, x + 8.0 + math.cos(a) * 1.5 * dt, y + 1.6 + math.sin(a) * 0.55 * dt, 0.45)
            glyphs.append((x + 16.5, 0.6, "splat!", BLUE_TEXT))
        if 66 <= t:
            chunk(front, x + 9.4, y + 3.6 + (t - 66) * 0.25, 0.7)
    elif t < 76:
        p.update(x=x + (0.35 if t % 2 else -0.35), eyes="closed")
        if t < 71:
            face_splat(front, x, y, 0.8)
        dt = t - 69
        for k in range(4):
            side = -1 if k % 2 else 1
            chunk(front, x + 9 + side * (5.0 + dt * 1.2 + k * 0.3), y + 1.2 - 0.4 * dt + 0.12 * dt * dt + k * 0.25, 0.5)
    else:
        p.update(eyes="squint", right="down" if t >= 82 else "side")
        glyphs.append((x + 16.5, 0.8, "it's on!", RED_TEXT))
    room(rects, front)


def sb_lift(t, base_t, p, rects, front, glyphs):
    """Carried away waving a little white flag of surrender."""
    sb_pile(rects)
    p.update(hat=True, eyes="squint" if t < 6 else "happy")
    x = p["x"]
    front.append((x + 15.38, 0.15, 0.24, 2.5, STICK))
    if (t // 3) % 2:
        front += [(x + 15.62, 0.2, 2.6, 1.05, SNOW_EDGE), (x + 15.62, 0.28, 2.48, 0.89, SNOW), (x + 17.4, 1.13, 0.8, 0.2, SNOW_EDGE)]
    else:
        front += [(x + 15.62, 0.2, 1.4, 1.0, SNOW_EDGE), (x + 16.9, 0.4, 1.4, 1.0, SNOW_EDGE),
                  (x + 15.62, 0.28, 1.3, 0.84, SNOW), (x + 16.9, 0.48, 1.28, 0.84, SNOW)]
    glyphs.append((x + 19.5, 0.5, "truce!", BLUE_TEXT))
    room(rects, front)


def sb_pet(t, base_t, p, rects, front, glyphs):
    """A click: he ducks just in time as a snowball whizzes over his head."""
    sb_pile(rects)
    x, y = p["x"], p["y"]
    p["hat"] = True
    splatted = 48 <= base_t < 71
    if t < 12:
        p.update(legs="tuck", squish=True, eyes="closed", left="down", right="down")
        if splatted:
            face_splat(front, x, y + 1.35)
        bx = 39.0 - (t - 1) * 4.0
        if t >= 1 and bx > 0.8:
            snowball(front, bx, 1.3, 1.3)
            front += [(bx + 1.4, 1.1, 1.6, 0.1, SMOKE), (bx + 1.6, 1.45, 1.2, 0.1, SMOKE)]
    else:
        p.update(eyes="happy", right="up")
        if splatted:
            face_splat(front, x, y)
        glyphs.append((x + 17.5, 0.8, "missed!", DONE))
        if t % 6 < 3:
            glyphs.append((x + 2.0, 1.2, "✦", GOLD_TEXT))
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
    """One Christmas light hanging from the wire: a dark socket and a coloured bulb."""
    front += [(bx - 0.22, by + 0.05, 0.44, 0.22, SOCKET_G),
              (bx - 0.32, by + 0.25, 0.64, 0.48, colour if lit else blend(colour, "#3c3c3c", 0.6))]
    if lit:
        front.append((bx - 0.2, by + 0.32, 0.18, 0.14, "#ffffff"))


def bulb_colour(i, live, mode):
    """The colour of bulb i, and whether it is lit, for the light pattern `mode`."""
    if mode == "off":
        return "#6b7079", False
    if mode == "flash":
        return LIGHTS[(live // 2) % len(LIGHTS)], True
    if mode == "chase":
        return LIGHTS[i % len(LIGHTS)], (i + live) % 3 != 0
    return LIGHTS[(i + live // 4) % len(LIGHTS)], (i + live // 3) % 5 != 0


def tangle(front, p, live, mode, hop=0.0, sag=1.2):
    """The string of lights wound round him: three bands, a loose end with a plug, and a lead to the box."""
    s = 0.75 if p.get("squish") else 0.0
    y0 = p["y"] + (0.6 if p["legs"] == "tuck" else 0.0) + s
    bx, bw, bh = p["x"] + (2 if s else 3), 14 if s else 12, 4 - s
    i = 0
    lead = (bx + bw + 0.1, y0 + bh * 0.3)
    end = (BOX_X + 0.9, 5.8 - hop)
    n = 14
    points = [(lead[0] + (end[0] - lead[0]) * k / n, lead[1] + (end[1] - lead[1]) * k / n + sag * 4 * (k / n) * (1 - k / n))
              for k in range(n + 1)]
    for (ax, ay), (cx, cy) in zip(points, points[1:]):
        segment(front, ax, ay, cx, cy, WIRE_G, 0.4, 0.2)
    for k in (4, 9):
        colour, lit = bulb_colour(i, live, mode)
        bulb(front, points[k][0], points[k][1], colour, lit)
        i += 1
    segment(front, bx + 0.2, y0 + bh * 0.9, bx - 1.6, 7.6, WIRE_G, 0.4, 0.2)
    front += [(bx - 2.75, 7.32, 1.0, 0.56, STEEL_DARK), (bx - 2.65, 7.38, 0.8, 0.44, "#e8eaee"),
              (bx - 3.05, 7.42, 0.32, 0.1, STEEL_DARK), (bx - 3.05, 7.66, 0.32, 0.1, STEEL_DARK)]
    for b, ((u0, v0), (u1, v1)) in enumerate((((-0.02, 0.07), (1.02, 0.17)), ((-0.02, 0.88), (1.02, 0.6)),
                                              ((-0.02, 0.62), (1.02, 0.95)))):
        x0, yy0, x1, yy1 = bx + u0 * bw, y0 + v0 * bh, bx + u1 * bw, y0 + v1 * bh
        segment(front, x0, yy0, x1, yy1, WIRE_G, 0.4, 0.2)
        for u in ((0.36, 0.62) if b == 0 else (0.12, 0.38, 0.64, 0.9)):
            u += b * 0.05
            colour, lit = bulb_colour(i, live, mode)
            bulb(front, x0 + (x1 - x0) * u, yy0 + (yy1 - yy0) * u, colour, lit)
            i += 1


def tangled_draw(t, live, p, rects, front, glyphs):
    """Wriggles in a string of lights, gives up, and turns into a proud little Christmas tree."""
    hop, mode = 0.0, "normal"
    p["x"] = TX
    if t < 18 or t >= 68:
        k = (t // 2) % 2
        p.update(x=TX + (0.4 if k else -0.4), eyes="squint", legs="stepA" if k else "stepB",
                 left="up" if k else "out", right="out" if k else "up")
    elif t < 27:
        p.update(eyes="down", blink=t == 23)
    elif t < 38:
        arc = (0.0, -0.6, -0.9, -0.6)[(t - 27) % 4]
        hop = 0.3 if arc < -0.8 else 0.0
        p.update(y=3.0 + arc, squish=arc == 0.0, eyes="squint", legs="dangleA" if arc else "stand",
                 left="up" if t % 2 else "out", right="out" if t % 2 else "up")
        glyphs.append((22.0, 0.6, "hnnng!", RED_TEXT))
    elif t < 42:
        mode = "off"
        p.update(eyes="wide")
    elif t < 46:
        mode = "flash"
        p.update(eyes="big", glint=LIGHTS[(live // 2) % len(LIGHTS)])
    elif t < 64:
        mode = "chase"
        p.update(eyes="happy", left="out", right="out")
        glyphs.append((TX + 8.2, 1.05, "★", GOLD_TEXT))
        if t % 6 < 3:
            glyphs.append((TX + 10.2, 0.2, "✦", GOLD_TEXT))
        if 48 <= t < 63:
            glyphs.append((22.0, 0.9, "festive!", DONE))
    else:
        p.update(eyes="down")
    light_box(rects, hop)
    tangle(front, p, live, mode, hop)
    room(rects, front)


def tangled_lift(t, base_t, p, rects, front, glyphs):
    """Lifted still wrapped up, the lead pulled tight to the box."""
    light_box(rects)
    p.update(x=TX, eyes="squint" if (t // 8) % 2 else "wide")
    tangle(front, p, base_t + t, "normal", sag=0.3)
    glyphs.append((23.0, 0.5, "help?", RED_TEXT))
    room(rects, front)


def tangled_pet(t, base_t, p, rects, front, glyphs):
    """A click tickles him through the lights: he giggles and they twinkle."""
    light_box(rects)
    p.update(x=TX, eyes="happy", squish=(t // 2) % 2 == 1, mouth=(t // 2) % 2 == 0 and t < 18)
    tangle(front, p, t * 3, "chase")
    glyphs.append((22.0, 0.9, "tee-hee!", BODY))
    for i, (sx, sy) in enumerate([(TX + 1.0, 2.2), (TX + 17.0, 2.6), (TX + 8.0, 1.0)]):
        if (t + i * 2) % 6 < 3:
            glyphs.append((sx, sy, "✦", LIGHTS[(i + t // 3) % len(LIGHTS)]))
    room(rects, front)


FLAKE = "#7fb0e0"
FLAKES = [(21.5, 0.8), (26.0, 4.4), (31.5, 2.4), (36.0, 5.6)]
SNEEZE_X = 3.0


def tiny_flake(out, x, y, colour=FLAKE):
    """A small six-armed snowflake."""
    out += [(x - 0.5, y - 0.05, 1.0, 0.1, colour), (x - 0.09, y - 0.26, 0.18, 0.52, colour),
            (x - 0.42, y - 0.22, 0.18, 0.1, colour), (x + 0.24, y - 0.22, 0.18, 0.1, colour),
            (x - 0.42, y + 0.12, 0.18, 0.1, colour), (x + 0.24, y + 0.12, 0.18, 0.1, colour)]


def big_flake(out, cx, cy, colour):
    """The bigger, ticklish snowflake."""
    out += [(cx - 0.75, cy - 0.06, 1.5, 0.12, colour), (cx - 0.1, cy - 0.38, 0.2, 0.76, colour),
            (cx - 0.5, cy - 0.3, 0.22, 0.12, colour), (cx + 0.28, cy - 0.3, 0.22, 0.12, colour),
            (cx - 0.5, cy + 0.18, 0.22, 0.12, colour), (cx + 0.28, cy + 0.18, 0.22, 0.12, colour)]


def beanie(out, x, y):
    """His red beanie drawn loose; (x, y) is where his own top-left would be."""
    out += [(x + 5, y - 1.5, 8, 1.25, HAT), (x + 4, y - 0.5, 10, 0.75, CUFF), (x + 8, y - 2.25, 2, 0.75, POM)]


def sneeze_where(t):
    """His x and y at moment t of the sneeze."""
    if t < 30:
        return SNEEZE_X, 3.0
    if t < 35:
        return SNEEZE_X, 2.75
    if t < 39:
        return SNEEZE_X, 2.55
    if t == 39:
        return 1.6, 2.7
    if t < 70:
        return 0.5, 3.0
    if t < 80:
        return 0.5 + (t - 70) * 0.25, 3.0
    return SNEEZE_X, 3.0


def drift_flakes(rects, t):
    """The background snowflakes: falling gently, blown away by the sneeze, then falling again."""
    for k, (fx, fy) in enumerate(FLAKES):
        if t < 39:
            x, y = fx + 0.3 * math.sin(t * 0.3 + k), fy + 0.05 * t
        elif t < 48:
            x, y = fx + (t - 39) * 2.4, fy + 0.05 * 39 - (t - 39) * 0.1
        else:
            x, y = fx + 0.3 * math.sin(t * 0.3 + k), fy - 0.05 * (84 - t)
        if 0.3 <= y <= 7.7 and x < 39.4:
            tiny_flake(rects, x, y)


def sneeze_draw(t, live, p, rects, front, glyphs):
    """A snowflake lands on his face, tickles: a... a... ACHOO! His hat stays in the air, then lands over his eyes."""
    px, py = sneeze_where(t)
    p.update(x=px, y=py, hat=t < 39 or t >= 60)
    drift_flakes(rects, t)
    face_x, face_y = px + 9.0, py + 1.55
    if t < 22:
        k = t / 22
        big_flake(front, SNEEZE_X + 9.0 + 0.6 * math.sin(t * 0.5), 0.4 + (4.55 - 0.4) * k, FLAKE if k < 0.7 else SNOW)
    elif t < 39:
        big_flake(front, face_x, face_y, SNOW)
    elif t < 46:
        big_flake(front, SNEEZE_X + 9.0 + (t - 38) * 2.6, 4.3 - (t - 39) * 0.3, FLAKE)
    if t < 14:
        p.update(eyes="up")
    elif t < 20:
        p.update(eyes="open")
    elif t < 26:
        p.update(eyes="down")
    elif t < 30:
        p.update(eyes="squint")
        glyphs.append((px + 15.5, 1.9, "a...", BODY))
    elif t < 35:
        p.update(eyes="closed", mouth_o=True, left="out", right="out")
        glyphs.append((px + 15.5, 1.3, "aah...", BODY))
    elif t < 39:
        p.update(eyes="closed", mouth=True, left="up", right="up")
        glyphs.append((px + 15.5, 0.7, "AAH...", RED_TEXT))
    elif t < 47:
        p.update(squish=t < 41, eyes="closed" if t < 41 else "up" if t < 44 else "wide", mouth=t < 42,
                 left="out", right="out")
        if t < 44:
            beanie(front, SNEEZE_X, 2.55)
        else:
            k = (t - 44) / 3
            beanie(front, SNEEZE_X + (0.5 - SNEEZE_X) * k, 2.55 + (4.6 - 2.55) * k)
        if t < 43:
            for k in range(3):
                puff(front, SNEEZE_X + 15.0 + (t - 38) * (1.0 + k * 0.6), 3.6 + k * 0.7 - (t - 38) * 0.1 * (k - 1), 1.3 + (t - 39) * 0.2)
        if t < 46:
            glyphs.append((17.0, 0.3, "ACHOO!", RED_TEXT))
            dt = t - 38
            for k in range(12):
                colour = (FLAKE, ICE, SNOW_EDGE)[k % 3]
                rects.append((SNEEZE_X + 16.5 + dt * (1.1 + (k % 4) * 0.45), 5.2 + (k - 5.5) * 0.13 * dt, 0.4, 0.2, colour))
    elif t < 56:
        p.update(eyes="down", left="out" if (t // 3) % 2 else "side", right="side" if (t // 3) % 2 else "out",
                 squish=t == 47)
        beanie(front, px, 4.6 + (0.75 if t == 47 else 0))
    elif t < 60:
        p.update(eyes="open", right="up")
        beanie(front, px, 4.6 - (t - 55) * 0.4)
    elif t < 70:
        p.update(eyes="happy")
        if t >= 61:
            glyphs.append((px + 15.5, 1.0, "bless me!", CARROT))
    else:
        p.update(eyes="right" if t < 80 else "up", legs=("stepA" if (t // 2) % 2 else "stepB") if t < 80 else "stand")
    room(rects, front)


def sneeze_lift(t, base_t, p, rects, front, glyphs):
    """Carried off sniffling into a tissue."""
    px = sneeze_where(base_t)[0]
    drift_flakes(rects, (base_t + t) % 39)
    p.update(x=px, hat=True, eyes="sleepy", right="up")
    front += [(px + 14.7, 1.35, 1.8, 1.25, SNOW_EDGE), (px + 14.82, 1.45, 1.56, 1.05, SNOW), (px + 15.5, 1.5, 0.18, 0.9, SNOW_DASH)]
    glyphs.append((min(px + 18.0, 28.0), 0.5 + (0.15 if t % 12 < 6 else 0.0), "sniff", BLUE_TEXT))
    room(rects, front)


def sneeze_pet(t, base_t, p, rects, front, glyphs):
    """A click tickles out a dainty little sneeze that bumps his hat up."""
    px = sneeze_where(base_t)[0]
    py = 3.0
    drift_flakes(rects, base_t % 39)
    hat_off = 39 <= base_t < 60
    p.update(x=px, hat=not hat_off)
    if hat_off and base_t >= 47:
        beanie(front, px, 4.6)
    if t < 5:
        p.update(eyes="squint", mouth_o=True)
    elif t < 9:
        p.update(eyes="closed", squish=t < 7, hat=False)
        if not hat_off:
            beanie(front, px, py - (0.6 if t < 8 else 0.25) + (0.75 if t < 7 else 0))
        for k in range(3):
            rects.append((px + 16.5 + (t - 4) * 0.8, py + 2.0 + (k - 1) * 0.3, 0.3, 0.18, FLAKE))
    else:
        p.update(eyes="happy")
        float_hearts(glyphs, t, [(px + 17.5, 3.2)], start=10)
    if 5 <= t < 14:
        glyphs.append((min(px + 16.5, 28.0), 0.6, "tchoo!", CARROT))
    room(rects, front)


JX = 11.0


def juggle_balls(t):
    """Where the three snowballs are at moment t (None when one is off the top)."""
    lh, rh = (JX + 2.5, 2.05), (JX + 15.5, 2.05)
    stack = (JX + 2.5, 1.3)
    if t < 6 or t >= 74:
        return [lh, rh, stack]
    j = t - 6
    out = []
    for i, (throw, home, other, stop) in enumerate(((0, lh, rh, 34), (4, rh, lh, 38), (8, lh, rh, 31))):
        if j < throw:
            out.append(stack if i == 2 else home)
            continue
        jj = min(j, stop)
        k = (jj - throw) % 24
        if k < 10:
            f = k / 10
            out.append((home[0] + (other[0] - home[0]) * f, home[1] - 6.4 * f * (1 - f)))
        elif k < 12:
            out.append(other)
        elif k < 22:
            f = (k - 12) / 10
            out.append((other[0] + (home[0] - other[0]) * f, other[1] - 6.4 * f * (1 - f)))
        else:
            out.append(home)
    if j >= 32:
        up = lh[1] - (j - 31) * 0.9
        out[2] = (lh[0] + (j - 31) * 0.5, up) if up > -0.3 else None
    if 50 <= t < 54:
        out[2] = (JX + 9.4, -0.3 + (t - 50) * 0.75)
    elif 54 <= t < 72:
        out[2] = None
    elif 72 <= t < 74:
        f = (t - 71) / 3
        out[2] = (JX + 9.4 + (stack[0] - JX - 9.4) * f, 1.6 + (stack[1] - 1.6) * f - 1.2 * f * (1 - f))
    return out


def juggle_draw(t, live, p, rects, front, glyphs):
    """Juggles three snowballs, shows off with a wink, loses one... which lands on his head."""
    p.update(x=JX, left="up", right="up")
    for spot in juggle_balls(t):
        if spot:
            snowball(front, spot[0], spot[1])
    if t < 22:
        p.update(eyes="up", blink=t == 3)
    elif t < 36:
        p.update(eyes="happy")
        glyphs.append((JX + 17.5, 1.6 - (t % 4) * 0.12, "♪", NOTE))
    elif t < 39:
        p.update(eyes="wink")
    elif t < 44:
        p.update(eyes="open")
    elif t < 50:
        p.update(eyes="left" if (t // 2) % 2 else "right")
        glyphs.append((JX + 17.5, 0.6, "?", DOTS))
    elif t < 54:
        p.update(eyes="up")
    else:
        squish = t in (54, 55)
        top = 3.0 + (0.75 if squish else 0.0)
        p.update(squish=squish, eyes="closed" if t < 58 else "open", blink=t in (61, 63))
        if t < 66:
            snow_cap(front, JX, top)
        elif t < 70:
            k = (t - 65) / 5
            snow_heap(front, JX + 9.4, top - 0.85 * (1 - k) - 0.6 * k, top + 0.3, 2.6 * (1 - k) + 0.8 * k)
        elif t < 72:
            snowball(front, JX + 9.4, top - 0.4)
        if t < 59:
            glyphs.append((JX + 17.0, 0.2, "bonk!", RED_TEXT))
        if t >= 66:
            p["eyes"] = "up"
    room(rects, front)


def juggle_lift(t, base_t, p, rects, front, glyphs):
    """Picked up mid-act: the snowballs tumble to the floor."""
    p.update(x=JX, eyes="down" if t >= 3 else "wide")
    for k, (x0, y0) in enumerate(((JX + 2.5, 2.05), (JX + 15.5, 2.05), (JX + 2.5, 1.3))):
        y = y0 + 0.18 * t * t
        landed = y >= 7.6
        x = x0 + (k - 1) * min(t, 7) * 0.35
        if landed:
            land_t = ((7.6 - y0) / 0.18) ** 0.5
            y = 7.6 - (0.35 if t - land_t < 2 else 0.0)
        snowball(front if not landed else rects, x, y)
    glyphs.append((JX + 18.0, 0.4, "oops!", RED_TEXT))
    room(rects, front)


def juggle_pet(t, base_t, p, rects, front, glyphs):
    """A click: he balances a snowball on his head, arms out, very proud."""
    wob = (0.35 if t % 4 < 2 else -0.35) * max(0.0, 1 - t / 14)
    p.update(x=JX, left="out", right="out", eyes="up" if t < 12 else "happy")
    snowball(front, JX + 9.4 + wob, 2.55)
    snowball(front, JX + 0.6, 4.0)
    snowball(front, JX + 17.4, 4.0)
    if t >= 10:
        glyphs.append((JX + 18.5, 0.6, "look!", NOTE))
        if t % 6 < 3:
            glyphs.append((JX + 11.2, 0.0, "✦", GOLD_TEXT))
    room(rects, front)


BUG_RED = "#e5484d"
BUG_DARK = "#241a18"
BRASS = "#c9a24a"
LENS = "#cfe8f7"
BUG_CYCLE = 100
BUG_Y = 7.38
BUG_KEYS = [(0, 38.6), (8, 33.6), (12, 33.6), (16, 30.8), (19, 32.6), (23, 27.8), (26, 28.6), (30, 25.4), (33, 26.6),
            (37, 23.6), (41, 23.6)]
BUG_HOP = [3.0, 2.3, 1.8, 1.7, 2.0, 2.6]


def keyed(keys, t):
    """A value at moment t, straight-line between (moment, value) keys."""
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            return v1 if t1 == t0 else v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return keys[-1][1]


def bug_plan():
    """Works out, once, where he and the bug are at every moment of the chase."""
    px, bug = [4.0] * BUG_CYCLE, [None] * BUG_CYCLE
    for t in range(42):
        bug[t] = keyed(BUG_KEYS, t)
    pos = 4.0
    for t in range(12, 42):
        target = min(15.0, max(0.0, bug[t - 2] - 22.0))
        pos += max(-1.0, min(1.0, target - pos))
        px[t] = pos
    search = [(41, pos), (46, pos), (51, pos - 2.5), (56, pos - 2.5), (62, pos + 2.0), (67, pos + 2.0), (71, pos)]
    for t in range(42, 82):
        px[t] = max(0.0, keyed(search, t))
    for t in range(82, BUG_CYCLE):
        px[t] = pos + (4.0 - pos) * (t - 82) / 18
    for t in range(42, 46):
        bug[t] = 23.6 + (px[t] + 8.2 - 23.6) * (t - 41) / 4
    for t in range(46, 77):
        bug[t] = px[t] + 8.2
    for t in range(77, BUG_CYCLE):
        x = px[76] + 8.2 + (t - 76) * 2.6
        bug[t] = x if x < 38.8 else None
    return px, bug


BUG_PX, BUG_X = bug_plan()


def ladybug(out, x, y, t, s=1.0, facing=-1, wings=False):
    """A tiny ladybird, top-left at (x, y): red spotted shell, black head, scuttling legs."""
    shell = x + (0.42 * s if facing < 0 else 0)
    head = x if facing < 0 else x + 1.2 * s
    if wings:
        up = 0.25 * s if t % 2 else 0.0
        out += [(shell - 0.3 * s, y - 0.35 * s - up, 0.8 * s, 0.4 * s, SNOW_EDGE), (shell + 0.7 * s, y - 0.35 * s - up, 0.8 * s, 0.4 * s, SNOW_EDGE),
                (shell - 0.2 * s, y - 0.3 * s - up, 0.6 * s, 0.28 * s, "#eef4fa"), (shell + 0.8 * s, y - 0.3 * s - up, 0.6 * s, 0.28 * s, "#eef4fa")]
    out += [(shell + 0.12 * s, y, 0.96 * s, 0.14 * s, BUG_RED), (shell, y + 0.1 * s, 1.2 * s, 0.42 * s, BUG_RED),
            (shell + 0.52 * s, y + 0.04 * s, 0.17 * s, 0.48 * s, BUG_DARK),
            (shell + 0.18 * s, y + 0.18 * s, 0.24 * s, 0.14 * s, BUG_DARK), (shell + 0.8 * s, y + 0.2 * s, 0.24 * s, 0.14 * s, BUG_DARK),
            (shell + 0.3 * s, y + 0.06 * s, 0.18 * s, 0.08 * s, "#ff9a9a"),
            (head, y + 0.2 * s, 0.42 * s, 0.3 * s, BUG_DARK), (head + (0.04 if facing < 0 else 0.21) * s, y + 0.24 * s, 0.17 * s, 0.1 * s, "#ffffff")]
    out.append((head + (-0.18 if facing < 0 else 0.42) * s, y + (0.06 if t % 4 < 2 else 0.12) * s, 0.18 * s, 0.1 * s, BUG_DARK))
    for k in range(3):
        out.append((shell + (0.14 + k * 0.36) * s + (0.08 * s if (t + k) % 2 else 0), y + 0.52 * s, 0.18 * s, 0.12 * s, BUG_DARK))


def magnifier(front, hx, hy, cx, cy, r=2.1):
    """A brass magnifying glass: wooden handle from the paw at (hx, hy) to a lens centred on (cx, cy)."""
    segment(front, hx, hy, cx - r * 0.75, cy - 0.12, WOOD, 0.5, 0.28)
    disc(front, cx, cy, r, BRASS)
    disc(front, cx, cy, r - 0.34, LENS)
    front.append((cx - r * 0.55, cy - 0.38, 0.5, 0.12, "#ffffff"))


def bug_facing(t):
    """Which way the bug faces at moment t (-1 left, 1 right)."""
    a, b = BUG_X[t], BUG_X[t - 1]
    if a is None or b is None or abs(a - b) < 0.05:
        return -1 if (t // 8) % 2 else 1
    return -1 if a < b else 1


def bug_draw(t, live, p, rects, front, glyphs):
    """Hunts a ladybird with a magnifying glass; it hides right underneath him; he finally notices."""
    px, bx = BUG_PX[t], BUG_X[t]
    moving = abs(BUG_PX[t] - BUG_PX[t - 1]) > 0.05
    py, legs = 3.0, ("stepA" if (t // 2) % 2 else "stepB") if moving else "stand"
    if 76 <= t < 82:
        py, legs = BUG_HOP[t - 76], "dangleA" if t % 2 else "dangleB"
    p.update(x=px, y=py, legs=legs, right="type")
    if bx is not None:
        ladybug(rects, bx, BUG_Y, live, 1.0, bug_facing(t))
    cx, cy = px + 22.0, py + 3.95
    magnifier(front, px + 18.7, py + 3.0, cx, cy)
    if bx is not None and abs(bx + 0.8 - cx) < 1.5:
        off = max(-0.25, min(0.25, (bx + 0.8 - cx) * 0.3))
        ladybug(front, cx - 1.3 + off, cy - 0.5, live, 1.6, bug_facing(t))
    if t < 8:
        p.update(eyes="open", blink=t == 4)
    elif t < 14:
        p.update(eyes="right")
        glyphs.append((px + 8.4, 1.2, "!", RED_TEXT))
    elif t < 42:
        p.update(eyes="down")
    elif t < 46:
        p.update(eyes="wide")
    elif t < 70:
        p.update(eyes=("right", "left", "up")[(t // 6) % 3])
        if 48 <= t < 68:
            glyphs.append((px + 16.0, 1.0, "where?", DOTS))
    elif t < 76:
        p.update(eyes="down")
        if t >= 72:
            glyphs.append((px + 8.4, 1.2, "!", RED_TEXT))
    elif t < 82:
        p.update(eyes="wide", left="up")
    else:
        p.update(eyes="happy" if t < 96 else "open")
        if 84 <= t < 96:
            glyphs.append((min(px + 16.0, 28.0), 1.0, "bye bug!", CARROT))
    room(rects, front)


def bug_lift(t, base_t, p, rects, front, glyphs):
    """As he is carried off, the ladybird flies up and settles on his head."""
    px = BUG_PX[base_t % BUG_CYCLE]
    start = BUG_X[base_t % BUG_CYCLE]
    start = 38.0 if start is None else start
    p.update(x=px, eyes="up" if t < 12 else "happy")
    sx, sy = px + 8.6, 2.4
    if t < 12:
        k = t / 12
        ladybug(front, start + (sx - start) * k, BUG_Y + (sy - BUG_Y) * k - 1.6 * k * (1 - k) * 4, t, 1.0, -1, wings=True)
    else:
        ladybug(front, sx, sy, t // 2, 1.0, 1 if (t // 10) % 2 else -1)
        rise = (t - 12) % 24
        if rise < 10:
            glyphs.append((sx + 0.3, 1.4 - rise * 0.14, "♥", HEART))
    magnifier(front, px + 16.5, 2.6, px + 17.4, 1.3, 1.25)
    glyphs.append((min(px + 19.5, 28.0), 0.4, "bug buddy!", DONE))
    room(rects, front)


def bug_pet(t, base_t, p, rects, front, glyphs):
    """A click: he peers at you through the magnifying glass with one giant eye."""
    bt = base_t % BUG_CYCLE
    px, bx = BUG_PX[bt], BUG_X[bt]
    p.update(x=px, eyes="open", right="hold")
    if bx is not None:
        ladybug(rects, bx, BUG_Y, t, 1.0, bug_facing(bt))
    cx, cy = px + 12.5, 4.45
    segment(front, px + 17.6, 5.5, cx + 1.5, cy + 0.5, WOOD, 0.5, 0.28)
    disc(front, cx, cy, 2.05, BRASS)
    disc(front, cx, cy, 1.7, LENS)
    if t in (13, 14):
        front.append((cx - 0.9, cy - 0.1, 1.8, 0.32, EYE))
    else:
        front += [(cx - 0.75, cy - 0.65, 1.5, 1.3, EYE), (cx - 0.55, cy - 0.55, 0.5, 0.34, "#ffffff"),
                  (cx + 0.3, cy + 0.2, 0.28, 0.22, "#ffffff")]
    if t >= 3:
        glyphs.append((min(px + 17.5, 28.0), 0.6, "I see you", BLUE_TEXT))
    room(rects, front)


SCENES = [
    {"key": "funny_slip", "label": "Slipping on the ice", "group": "Funny", "cycle": 90,
     "draw": slip_draw, "lift": slip_lift, "pet": slip_pet},
    {"key": "funny_snowball", "label": "A snowball to the face", "group": "Funny", "cycle": 84,
     "draw": sb_draw, "lift": sb_lift, "pet": sb_pet},
    {"key": "funny_tangled", "label": "Tangled in the lights", "group": "Funny", "cycle": 72,
     "draw": tangled_draw, "lift": tangled_lift, "pet": tangled_pet},
    {"key": "funny_sneeze", "label": "A big sneeze", "group": "Funny", "cycle": 84,
     "draw": sneeze_draw, "lift": sneeze_lift, "pet": sneeze_pet},
    {"key": "funny_juggle", "label": "Juggling snowballs", "group": "Funny", "cycle": 84,
     "draw": juggle_draw, "lift": juggle_lift, "pet": juggle_pet},
    {"key": "funny_sled", "label": "Sledding into a snow pile", "group": "Funny", "cycle": 96,
     "draw": sled_draw, "lift": sled_lift, "pet": sled_pet},
    {"key": "funny_marshmallow", "label": "Toasting a marshmallow", "group": "Funny", "cycle": 92,
     "draw": marsh_draw, "lift": marsh_lift, "pet": marsh_pet},
    {"key": "funny_bug", "label": "Chasing a tiny bug", "group": "Funny", "cycle": BUG_CYCLE,
     "draw": bug_draw, "lift": bug_lift, "pet": bug_pet},
]
