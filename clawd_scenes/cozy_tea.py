"""Tea time: Clawd lifts a blue-trimmed teapot by its handle and pours a cup
on a little round table, then reaches round the pot for the cup and tips it
to his mouth. The reference example for writing scenes."""

from clawd_kit import *  # noqa: F403

TEA = "#b5651d"
CHINA = "#efe9df"
CHINA_SHADE = "#d6cfc2"
CHINA_EDGE = "#b9b2a5"    # a soft rim so the white china shows on a light background
TRIM = "#5a7bbf"


def table(rects):
    rects += [(19.5, 6.3, 10, 0.45, WOOD_TOP), (19.7, 6.75, 9.6, 0.3, WOOD), (23.9, 7.05, 1.2, 1.95, WOOD_DARK),
              (22.1, 8.7, 4.8, 0.3, WOOD_DARK)]


def teapot(rects, x, y, lid_up=0.0, turn=0):
    """The teapot, centred on (x, y), its handle towards Clawd on the left and
    its spout on the right, turned `turn` degrees about the handle to pour."""
    pot = []
    if turn:              # smooth outlines turn cleanly; stacked rows would leave notches
        pot += [oval(x, y, 1.95, CHINA_EDGE), oval(x, y, 1.8, CHINA)]
    else:
        disc(pot, x, y, 1.95, CHINA_EDGE)
        disc(pot, x, y, 1.8, CHINA)
    pot += [(x - 1.6, y + 0.35, 3.2, 0.3, CHINA_SHADE), (x - 1.7, y - 0.1, 3.4, 0.18, TRIM),
            (x - 0.45, y - 0.42, 0.25, 0.14, TRIM), (x + 0.2, y - 0.42, 0.25, 0.14, TRIM),
            (x - 0.8, y - 0.95 - lid_up, 1.6, 0.28, CHINA), (x - 0.25, y - 1.2 - lid_up, 0.5, 0.25, TRIM),
            (x - 2.3, y - 0.45, 0.7, 0.2, CHINA), (x - 2.38, y - 0.45, 0.28, 0.85, CHINA), (x - 2.3, y + 0.2, 0.7, 0.2, CHINA),
            (x + 1.6, y - 0.15, 0.9, 0.3, CHINA), (x + 2.4, y - 0.45, 0.6, 0.3, CHINA), (x + 2.85, y - 0.6, 0.35, 0.18, CHINA)]
    rects += turned(pot, x - 2.0, y - 0.05, turn)


K = 1.35                    # the cup's size: big enough to read as a cup at his mouth


def saucer(rects, x, y):
    rects += [(x - 1.3 * K, y + 0.65 * K, 2.6 * K, 0.26 * K, CHINA_EDGE), (x - 1.2 * K, y + 0.7 * K, 2.4 * K, 0.16 * K, CHINA_SHADE)]


def cup(rects, x, y, full=True, turn=0):
    """The teacup, its rim's middle at (x, y), the handle on the right; turned
    `turn` degrees about the rim's left corner to drink from it."""
    shapes = [(x - 0.92 * K, y - 0.06 * K, 1.84 * K, 0.84 * K, CHINA_EDGE), (x - 0.8 * K, y, 1.6 * K, 0.72 * K, CHINA),
              (x - 0.8 * K, y + 0.5 * K, 1.6 * K, 0.22 * K, CHINA_SHADE), (x + 0.8 * K, y + 0.15 * K, 0.32 * K, 0.38 * K, CHINA)]
    if full and not turn:
        shapes.append((x - 0.65 * K, y + 0.04 * K, 1.3 * K, 0.16 * K, TEA))
    rects += turned(shapes, x - 0.8 * K, y, turn)


def steam(front, x, y, t):
    for i in range(2):
        phase = (t + i * 9) % 18
        if phase < 14:
            front.append((x - 0.4 + i * 0.8 + (0.3 if (phase // 4) % 2 else 0), y - 0.4 - phase * 0.12, 0.45, 0.3, STEAM))


POT_REST = (21.0, 5.2)      # the teapot on the table, its handle in his paw
CUP_AT = (24.9, 5.05)       # the cup on its saucer, where the spout pours when he tips the pot
GRIP = (-2.0, -0.05)        # his paw on the handle, from the teapot's middle
# The teapot over a loop: (tick, middle x, middle y, degrees turned).
POT = [(0, 21.0, 5.2, 0), (10, 21.0, 5.2, 0), (13, 22.9, 3.25, 0), (16, 22.9, 3.25, 45), (27, 22.9, 3.25, 45),
       (30, 22.9, 3.25, 0), (33, 21.0, 5.2, 0)]
# The cup over a loop, once his paw has it: (tick, rim middle x, y, degrees turned).
CUP = [(44, 24.9, 5.05, 0), (46, 20.6, 4.7, 0), (48, 14.5, 5.3, 0), (49, 11.6, 5.8, 0), (51, 10.8, 5.9, -42),
       (61, 10.8, 5.9, -42), (63, 11.6, 5.8, 0), (64, 14.5, 5.3, 0), (66, 20.6, 4.7, 0), (68, 24.9, 5.05, 0)]


def tea_at(t):
    """Everything about the tea table at tick t, so the loop, a pickup and a click all agree."""
    pot = tuple(along(t, POT))
    grip = (pot[0] + GRIP[0], pot[1] + GRIP[1])
    on_pot = (POT_REST[0] + GRIP[0], POT_REST[1] + GRIP[1])
    handle = (CUP_AT[0] + 1.25, CUP_AT[1] + 0.15)
    cup_at = tuple(along(t, CUP)) if 44 <= t < 68 else (*CUP_AT, 0)
    if 40 <= t < 44:          # reaching behind the teapot for the cup
        k = (t - 39) / 4
        paw_at, holds = (on_pot[0] + (handle[0] - on_pot[0]) * k, on_pot[1] + (handle[1] - on_pot[1]) * k), "reach"
    elif 44 <= t < 68:
        hx, hy = turn_point(cup_at[0] + 1.85, cup_at[1] + 0.46, cup_at[0] - 0.8 * K, cup_at[1], cup_at[2])
        paw_at, holds = (hx - 0.6, hy - 0.31), "cup"
    elif 68 <= t < 72:        # and back to the teapot's handle
        k = (t - 67) / 4
        paw_at, holds = (handle[0] + (on_pot[0] - handle[0]) * k, handle[1] + (on_pot[1] - handle[1]) * k), "reach"
    else:
        paw_at, holds = grip, "pot"
    return {"pot": pot, "cup": cup_at, "full": 20 <= t < 56, "pouring": 16 <= t < 27,
            "lifted": 44 <= t < 68, "paw": paw_at, "holds": holds}


def draw_table(state, p, rects, front, live, lid_up=0.0):
    """The table, the teapot, the cup and his paw as `tea_at` says, for any moment."""
    x, y = p["x"], p["y"]
    table(rects)
    cx, cy, turn = state["cup"]
    saucer(rects, *CUP_AT)
    resting = state["holds"] == "pot" and abs(state["pot"][1] - POT_REST[1]) < 0.01
    p["right"] = "hold" if resting else "none"
    if not resting:           # his arm, behind the teapot and the cup, out to his paw
        px, py = state["paw"]
        if px > x + 14.6:
            rects.append((x + 15, py - 0.05, px - x - 14.6, 0.75, BODY))
    teapot(rects, *state["pot"][:2], lid_up, state["pot"][2])
    cup(front if state["lifted"] else rects, cx, cy, state["full"], turn)
    if not resting:
        paw(front, *state["paw"])
    if state["pouring"]:
        sx, sy = turn_point(state["pot"][0] + 3.15, state["pot"][1] - 0.5, state["pot"][0] + GRIP[0],
                            state["pot"][1] + GRIP[1], state["pot"][2])
        top = sy
        while top < CUP_AT[1]:
            front.append((sx - 0.1, top, 0.2, min(0.28, CUP_AT[1] + 0.05 - top), TEA))
            top += 0.28
    if state["full"] and not state["lifted"] and not state["pouring"]:
        steam(front, *CUP_AT, live)


def draw(t, live, p, rects, front, glyphs):
    """He lifts the teapot by its handle and pours, reaches round it for his
    cup, tips the cup to his mouth for a sip and puts it back."""
    draw_table(tea_at(t), p, rects, front, live)
    p.update(eyes="closed" if 51 <= t < 62 else "happy" if 34 <= t < 44 or 62 <= t < 88 else "right",
             blink=t in (4, 92))
    if 74 <= t < 88:
        glyphs.append((CUP_AT[0] + 1.8, 4.6 - (t - 74) / 8, "♥", HEART))


def lift(t, base_t, p, rects, front, glyphs):
    """Carried off with whatever is in his paw: the teapot, dripping, or his cup."""
    state = tea_at(base_t)
    x, y = p["x"], p["y"]
    table(rects)
    saucer(rects, *CUP_AT)
    p.update(eyes="wide" if t < 8 else "squint", right="hold")
    if state["holds"] == "cup":            # holds his cup up high, out of harm's way
        teapot(rects, *POT_REST)
        p["right"] = "up"
        cup(front, x + 15.5, y - 1.6, state["full"])
    else:
        cup(rects, *CUP_AT, state["full"])
        px, py = x + 20.0, y + 2.2
        teapot(front, px, py)
        if t % 10 < 6:
            front.append((px + 3.05, py - 0.3 + (t % 10) * 0.3, 0.25, 0.25, TEA))
    glyphs.append((x + 24.5, 0.3, "my tea!", TEA))


def pet(t, base_t, p, rects, front, glyphs):
    """A click makes the teapot's lid hop and a heart of steam rise."""
    arc = [0, 0.4, 0.8, 1.1, 1.3, 1.3, 1.1, 0.8, 0.4, 0]
    state = tea_at(base_t)
    draw_table(state, p, rects, front, base_t + t, lid_up=arc[t] if t < len(arc) else 0)
    p.update(eyes="happy")
    if 2 <= t < 20:
        glyphs.append((state["pot"][0] - 0.4, 3.4 - (t - 2) * 0.12, "♥", STEAM))
    float_hearts(glyphs, t, [(CX + 16, 2.4)], start=8)


SCENES = [{
    "key": "tea", "label": "Pouring a cup of tea", "group": "Cozy", "cycle": 96,
    "draw": draw, "lift": lift, "pet": pet,
}]
