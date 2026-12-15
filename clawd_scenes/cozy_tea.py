"""Tea time: Clawd lifts a blue-trimmed teapot by its handle, pours a cup on a
little round table and breathes in the steam. The reference example for
writing scenes."""

from clawd_kit import *  # noqa: F403

TEA = "#b5651d"
CHINA = "#efe9df"
CHINA_SHADE = "#d6cfc2"
CHINA_EDGE = "#b9b2a5"    # a soft rim so the white china shows on a light background
TRIM = "#5a7bbf"


def table(rects):
    rects += [(19.5, 6.3, 10, 0.45, WOOD_TOP), (19.7, 6.75, 9.6, 0.3, WOOD), (23.9, 7.05, 1.2, 1.95, WOOD_DARK),
              (22.1, 8.7, 4.8, 0.3, WOOD_DARK)]


def teapot(rects, x, y, lid_up=0.0, tip=0.0):
    """The teapot, centred on (x, y), its handle towards Clawd on the left and its
    spout on the right; `tip` from 0 to 1 tips it forward to pour."""
    pot = []
    disc(pot, x, y, 1.95, CHINA_EDGE)
    disc(pot, x, y, 1.8, CHINA)
    pot += [(x - 1.6, y + 0.35, 3.2, 0.3, CHINA_SHADE), (x - 1.7, y - 0.1, 3.4, 0.18, TRIM),
            (x - 0.45, y - 0.42, 0.25, 0.14, TRIM), (x + 0.2, y - 0.42, 0.25, 0.14, TRIM),
            (x - 0.8, y - 0.95 - lid_up, 1.6, 0.28, CHINA), (x - 0.25, y - 1.2 - lid_up, 0.5, 0.25, TRIM),
            (x - 2.3, y - 0.45, 0.7, 0.2, CHINA), (x - 2.38, y - 0.45, 0.28, 0.85, CHINA), (x - 2.3, y + 0.2, 0.7, 0.2, CHINA)]
    if tip:
        pot += [(x + 1.6, y - 0.05, 0.8, 0.3, CHINA), (x + 2.3, y + 0.15, 0.55, 0.3, CHINA), (x + 2.7, y + 0.4, 0.35, 0.3, CHINA)]
        pot = tilt(pot, y + 0.85, -0.3 * tip)
    else:
        pot += [(x + 1.6, y - 0.15, 0.9, 0.3, CHINA), (x + 2.4, y - 0.45, 0.6, 0.3, CHINA), (x + 2.85, y - 0.6, 0.35, 0.18, CHINA)]
    rects += pot


def cup(rects, x, y, full=True):
    rects += [(x - 1.3, y + 0.65, 2.6, 0.26, CHINA_EDGE), (x - 0.92, y - 0.06, 1.84, 0.84, CHINA_EDGE),
              (x - 1.2, y + 0.7, 2.4, 0.16, CHINA_SHADE), (x - 0.8, y, 1.6, 0.72, CHINA),
              (x - 0.8, y + 0.5, 1.6, 0.22, CHINA_SHADE), (x + 0.8, y + 0.15, 0.32, 0.38, CHINA)]
    if full:
        rects.append((x - 0.65, y + 0.04, 1.3, 0.16, TEA))


def steam(front, x, y, t):
    for i in range(2):
        phase = (t + i * 9) % 18
        if phase < 14:
            front.append((x - 0.4 + i * 0.8 + (0.3 if (phase // 4) % 2 else 0), y - 0.4 - phase * 0.12, 0.45, 0.3, STEAM))


POT_REST = (21.3, 5.2)                  # on the table, its handle in his paw
CUP_AT = (25.9, 5.6)                    # the cup, under the spout when he pours
POUR = [(0, 21.3, 5.2, 0), (9, 21.3, 5.2, 0), (13, 22.8, 4.0, 1), (27, 22.8, 4.0, 1), (31, 21.3, 5.2, 0)]


def pot_in_paw(rects, front, p, x, y, px, py, tip, lid_up=0.0):
    """The teapot with its handle in his right paw, his arm reaching up to it when it is lifted."""
    teapot(rects, px, py, lid_up, tip)
    if abs(px - POT_REST[0]) < 0.01 and abs(py - POT_REST[1]) < 0.01:
        p["right"] = "hold"
        return
    p["right"] = "none"
    hx, hy = px - 2.45, py - 0.25
    front.append((x + 15, hy + 0.05, hx - x - 14.6, 0.8, BODY))
    paw(front, hx, hy)


def draw(t, live, p, rects, front, glyphs):
    """He lifts the teapot by its handle, tips it and pours, puts it down and
    breathes in the steam."""
    table(rects)
    px, py, tip = along(t, POUR)
    pot_in_paw(rects, front, p, p["x"], p["y"], px, py, tip)
    pouring = 13 <= t < 28
    if pouring:
        sx = px + 2.75
        front += [(sx, y_, 0.2, 0.28, TEA) for y_ in [py + 0.75 + k * 0.28 for k in range(int((CUP_AT[1] - py - 0.75) / 0.28) + 1)]]
    cup(rects, *CUP_AT, full=t >= 19)
    if t >= 28:
        steam(front, CUP_AT[0], CUP_AT[1], live)
    p.update(eyes="right" if t < 32 else "happy" if t < 48 else "closed" if t < 60 else "right", blink=t in (4, 66))
    if 36 <= t < 50:
        glyphs.append((CUP_AT[0] + 2.0, 4.6 - (t - 36) / 8, "♥", HEART))


def lift(t, base_t, p, rects, front, glyphs):
    """Carried off with the teapot still in his paw, dripping."""
    table(rects)
    cup(rects, *CUP_AT, full=19 <= base_t)
    x, y = p["x"], p["y"]
    px, py = x + 20.3, y + 2.2
    teapot(front, px, py)
    if t % 10 < 6:
        front.append((px + 3.05, py - 0.3 + (t % 10) * 0.3, 0.25, 0.25, TEA))
    p.update(eyes="wide" if t < 8 else "squint", right="hold")
    glyphs.append((x + 24.5, 0.3, "my tea!", TEA))


def pet(t, base_t, p, rects, front, glyphs):
    """A click makes the teapot's lid hop and a heart of steam rise."""
    table(rects)
    arc = [0, 0.4, 0.8, 1.1, 1.3, 1.3, 1.1, 0.8, 0.4, 0]
    pot_in_paw(rects, front, p, p["x"], p["y"], *POT_REST, 0, lid_up=arc[t] if t < len(arc) else 0)
    cup(rects, *CUP_AT, full=19 <= base_t)
    p.update(eyes="happy")
    if 2 <= t < 20:
        glyphs.append((POT_REST[0] - 0.4, 3.4 - (t - 2) * 0.12, "♥", STEAM))
    float_hearts(glyphs, t, [(CX + 16, 2.4)], start=8)


SCENES = [{
    "key": "tea", "label": "Pouring a cup of tea", "group": "Cozy", "cycle": 72,
    "draw": draw, "lift": lift, "pet": pet,
}]
