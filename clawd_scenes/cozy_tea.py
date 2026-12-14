"""Tea time: Clawd pours a cup from a blue-trimmed teapot on a little round
table, sips it and sighs. The reference example for writing scenes."""

from clawd_kit import *  # noqa: F403

TEA = "#b5651d"
CHINA = "#efe9df"
CHINA_SHADE = "#d6cfc2"
TRIM = "#5a7bbf"


def table(rects):
    rects += [(20, 6.3, 10, 0.45, WOOD_TOP), (20.2, 6.75, 9.6, 0.3, WOOD), (24.4, 7.05, 1.2, 1.95, WOOD_DARK),
              (22.6, 8.7, 4.8, 0.3, WOOD_DARK)]


def teapot(rects, x, y, lid_up=0.0):
    disc(rects, x, y, 1.8, CHINA)
    rects += [(x - 1.6, y + 0.35, 3.2, 0.3, CHINA_SHADE), (x - 1.7, y - 0.1, 3.4, 0.18, TRIM),
              (x - 0.4, y - 0.42, 0.25, 0.14, TRIM), (x + 0.2, y - 0.42, 0.25, 0.14, TRIM)]
    rects += [(x - 0.8, y - 0.95 - lid_up, 1.6, 0.28, CHINA), (x - 0.25, y - 1.2 - lid_up, 0.5, 0.25, TRIM)]
    rects += [(x - 2.5, y - 0.15, 0.9, 0.3, CHINA), (x - 3.0, y - 0.45, 0.6, 0.3, CHINA), (x - 3.2, y - 0.6, 0.35, 0.18, CHINA)]
    rects += [(x + 1.6, y - 0.45, 0.7, 0.2, CHINA), (x + 2.1, y - 0.45, 0.28, 0.85, CHINA), (x + 1.6, y + 0.2, 0.7, 0.2, CHINA)]


def cup(rects, x, y, full=True):
    rects += [(x - 1.2, y + 0.7, 2.4, 0.16, CHINA_SHADE), (x - 0.8, y, 1.6, 0.72, CHINA),
              (x - 0.8, y + 0.5, 1.6, 0.22, CHINA_SHADE), (x + 0.8, y + 0.15, 0.32, 0.38, CHINA)]
    if full:
        rects.append((x - 0.65, y + 0.04, 1.3, 0.16, TEA))


def steam(front, x, y, t):
    for i in range(2):
        phase = (t + i * 9) % 18
        if phase < 14:
            front.append((x - 0.4 + i * 0.8 + (0.3 if (phase // 4) % 2 else 0), y - 0.4 - phase * 0.12, 0.45, 0.3, STEAM))


def draw(t, live, p, rects, front, glyphs):
    table(rects)
    pouring = 8 <= t < 26
    teapot(rects, 26.5, 5.2)
    if pouring:
        rects += [(23.3, 4.85, 0.25, 0.2, TEA)] + [(22.9 - k * 0.1, 5.0 + k * 0.25, 0.18, 0.27, TEA) for k in range(4)]
    sipping = 32 <= t < 46
    if sipping:
        p.update(right="hold", eyes="closed")
        cup(front, CX + 17.6, CY + 1.4)
    else:
        cup(rects, 21.5, 5.6, full=t >= 14)
        p.update(eyes="right" if t < 32 else "happy", right="side")
    if t >= 14 and not sipping:
        steam(front, 21.5, 5.6, live)
    if 48 <= t < 62:
        glyphs.append((CX + 16, 1.0, "ahh~", STEAM))
    p["blink"] = t in (4, 66)


def lift(t, base_t, p, rects, front, glyphs):
    table(rects)
    teapot(rects, 26.5, 5.2)
    cup(rects, 21.5, 5.6)
    p.update(eyes="wide" if t < 8 else "squint", right="hold")
    cup(front, CX + 17.6, CY + 1.4)
    if t % 10 < 6:
        front.append((CX + 17.4, CY + 2.3 + (t % 10) * 0.3, 0.3, 0.25, TEA))
    glyphs.append((CX + 21, 0.3, "my tea!", TEA))


def pet(t, base_t, p, rects, front, glyphs):
    table(rects)
    arc = [0, 0.4, 0.8, 1.1, 1.3, 1.3, 1.1, 0.8, 0.4, 0]
    teapot(rects, 26.5, 5.2, lid_up=arc[t] if t < len(arc) else 0)
    cup(rects, 21.5, 5.6)
    p.update(eyes="happy", right="side")
    if 2 <= t < 20:
        glyphs.append((26.1, 3.4 - (t - 2) * 0.12, "♥", STEAM))
    float_hearts(glyphs, t, [(CX + 16, 2.4)], start=8)


SCENES = [{
    "key": "tea", "label": "Pouring a cup of tea", "group": "Cozy", "cycle": 72,
    "draw": draw, "lift": lift, "pet": pet,
}]
