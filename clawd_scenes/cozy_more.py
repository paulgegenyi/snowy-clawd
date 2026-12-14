"""Eight calm, cozy loops for Clawd: knitting a scarf, watching the snow from a
frosty window, warm by the oven with a gingerbread cookie, writing to Santa by
candlelight, shaking a wrapped present, a kitten asleep on his lap, music on big
headphones and a nearly finished jigsaw puzzle. Each loop simply is; carrying
and clicking him bring a livelier moment. Shapes keep the same order from frame
to frame, so only what moves has to be redrawn."""

from clawd_kit import *  # noqa: F403

TXT_RED = "#d9534f"
TXT_BLUE = "#4f8fd9"
TXT_BROWN = "#c8742f"
TXT_GREEN = "#2f9e6a"
TXT_LILAC = "#9a6ee6"
TXT_PINK = "#e05a7a"
TXT_GOLD = "#d99a1c"
GOLD_DARK = "#c9962a"
BODY_SHADE = "#b8603f"
PX, PY = 1 / 3, 2 / 13
HEART_ROWS = [".#.#.", "#####", ".###.", "..#.."]


def lerp(a, b, k):
    return a + (b - a) * k


def clamp(k):
    return 0.0 if k < 0 else 1.0 if k > 1 else k


def smooth(k):
    k = clamp(k)
    return k * k * (3 - 2 * k)


def tri(t, period):
    """0 -> 1 -> 0 over one period."""
    phase = (t % period) / period
    return 1 - abs(2 * phase - 1)


def arc(x0, y0, x1, y1, k, peak):
    """A point along a hop from (x0, y0) to (x1, y1)."""
    k = clamp(k)
    return lerp(x0, x1, k), lerp(y0, y1, k) - peak * 4 * k * (1 - k)


def sag(x0, y0, x1, y1, droop, n=10):
    """Points of a string hanging between two ends."""
    return [(lerp(x0, x1, i / n), lerp(y0, y1, i / n) + droop * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]


def along(points, n):
    """n points spread evenly along a path."""
    legs = list(zip(points, points[1:]))
    lengths = [((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in legs]
    total = sum(lengths) or 1.0
    out = []
    for i in range(n):
        d = total * i / (n - 1)
        for k, ((a, b), length) in enumerate(zip(legs, lengths)):
            if d <= length or k == len(legs) - 1:
                f = min(1.0, d / length) if length else 0.0
                out.append((lerp(a[0], b[0], f), lerp(a[1], b[1], f)))
                break
            d -= length
    return out


def dots(out, points, colour, w=0.42, h=0.1):
    """A small rect on each point: yarn, string or cable that always keeps its shape count."""
    for px, py in points:
        out.append((px - w / 2, py - h / 2, w, h, colour))


def slope(out, x0, y0, x1, y1, colour, h=0.16, n=6):
    """A long, nearly level line drawn as n steps."""
    for i in range(n):
        xa, xb = lerp(x0, x1, i / n), lerp(x0, x1, (i + 1) / n)
        out.append((min(xa, xb), lerp(y0, y1, (i + 0.5) / n) - h / 2, abs(xb - xa) + 0.02, h, colour))


def sprite(out, x, y, rows, palette, pw=PX, ph=PY):
    """A little picture from strings, one character per pixel ('.' and unknown are see-through)."""
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            end = c + 1
            while end < len(row) and row[end] == row[c]:
                end += 1
            colour = palette.get(row[c])
            if colour:
                out.append((x + c * pw, y + r * ph, (end - c) * pw, ph, colour))
            c = end


def outline_of(rows):
    """The same picture with its border pixels marked 'e'."""
    h, w = len(rows), len(rows[0])

    def solid(r, c):
        return 0 <= r < h and 0 <= c < w and rows[r][c] == "#"

    return ["".join("." if rows[r][c] != "#" else "e" if not all(solid(r + a, c + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) else "#"
                    for c in range(w)) for r in range(h)]


def darker(colour, f=0.62):
    r, g, b = (int(colour[k:k + 2], 16) for k in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


def paw(front, px, py):
    """One of his paws resting on something in front of him, edged so it shows against his body."""
    front += [(px - 0.12, py - 0.1, 1.54, 0.72, BODY_SHADE), (px, py, 1.3, 0.55, BODY), (px + 0.4, py + 0.47, 0.17, 0.08, BODY_SHADE),
              (px + 0.8, py + 0.47, 0.17, 0.08, BODY_SHADE)]


YARNS = [("#c8414b", "#9e2f38"), ("#efe9df", "#c9bca5"), ("#2f8f4e", "#226b3a")]
ROW = 0.16
SCARF_X, SCARF_W = 7.7, 4.6
HANG = [(0, 4), (1, 2), (2, 4), (1, 2), (0, 4), (1, 2), (2, 1)]
FLOOR_BANDS = [(2, 3), (1, 2), (0, 5)]
BALLS = [(20.9, 8.38), (23.6, 8.38), (26.2, 8.38)]
WICKER, WICKER_D, WICKER_L = "#b9854e", "#8a5a30", "#d8a66c"


def scarf(out, top, lie=True, floor=9.0):
    """The striped scarf hanging from the needles, then lying along the floor to a fringe."""
    y = top
    for i, rows in HANG:
        h = max(0.02, min(rows * ROW, floor - y))
        main, dark = YARNS[i]
        out.append((SCARF_X, y, SCARF_W, h + 0.01, main))
        if rows == 4:
            for j in range(6):
                out.append((SCARF_X + 0.3 + j * 0.72, y + h / 2 - 0.04, 0.17, 0.08, dark))
        y += h
    if lie:
        x = SCARF_X + SCARF_W
        for i, cols in FLOOR_BANDS:
            out.append((x, floor - 0.6, cols * 0.34, 0.6, YARNS[i][0]))
            x += cols * 0.34
        for j in range(4):
            out.append((x, floor - 0.55 + j * 0.15, 0.45, 0.08, YARNS[0][0]))
    else:
        for j in range(6):
            out.append((SCARF_X + 0.25 + j * 0.8, y, 0.17, min(0.3, floor - y), YARNS[2][0]))


def needles(out, x, y, up):
    """Two knitting needles from his paws, their tips crossing over the knitting; `up` lifts one tip."""
    ly = y + 2.6
    for paw_x, tip, raised in ((x + 0.6, x + 11.4, up), (x + 17.4, x + 6.6, 1 - up)):
        ty = ly - 1.0 - 0.3 * raised
        slope(out, paw_x, ly + 0.09, tip, ty + 0.09, STEEL_DARK, 0.17)
        slope(out, paw_x, ly, tip, ty, STEEL, 0.17)
        disc(out, paw_x, ly + 0.03, 0.5, GOLD_DARK)
        disc(out, paw_x - 0.05, ly, 0.36, GOLD)
    for j in range(8):
        out.append((SCARF_X + 0.15 + j * 0.56, y + 2.02, 0.3, 0.3, YARNS[0][0]))


def yarn_ball(out, cx, cy, i, spin=0, r=1.25):
    main, dark = YARNS[i]
    disc(out, cx, cy, r, dark)
    disc(out, cx - 0.06, cy - 0.04, r - 0.22, main)
    for j in range(2):
        sx = cx + (((spin * 0.125 + j * 0.5) % 1.0) - 0.5) * r
        out += [(sx - 0.45, cy + 0.16, 0.34, 0.08, dark), (sx - 0.12, cy + 0.02, 0.34, 0.08, dark),
                (sx + 0.21, cy - 0.12, 0.34, 0.08, dark)]
    out.append((cx - 0.55 * r, cy - 0.3 * r, 0.34, 0.08, "#fff8ef"))


def basket(out):
    """A wicker basket with finished scarves folded in it, one end hanging over the rim."""
    for fx, fy, n in ((28.0, 6.32, 6), (28.6, 5.92, 5)):
        for k in range(n):
            out.append((fx + k * 0.9, fy, 0.9, 0.42, YARNS[(k + n) % 3][0]))
        out.append((fx, fy + 0.34, n * 0.9, 0.08, WICKER_D))
    out.append((27.6, 7.0, 6.2, 2.0, WICKER))
    for row in range(3):
        for col in range(6):
            out.append((27.8 + col * 1.0 + (0.5 if row % 2 else 0), 7.2 + row * 0.55, 0.5, 0.24, WICKER_D))
    out += [(27.3, 6.72, 6.8, 0.36, WICKER_L), (27.3, 7.04, 6.8, 0.1, WICKER_D), (27.8, 8.85, 5.8, 0.15, WICKER_D)]
    for k, i in enumerate((0, 1, 2, 1, 0)):
        out.append((31.0, 6.55 + k * 0.32, 1.3, 0.33, YARNS[i][0]))
    for j in range(3):
        out.append((31.1 + j * 0.45, 8.15, 0.17, 0.3, YARNS[0][0]))


def knit_room(rects, wob, spin):
    basket(rects)
    for i, (bx, by) in enumerate(BALLS):
        yarn_ball(rects, bx + (wob if i == 0 else 0), by, i, spin if i == 0 else 0)


def knit_draw(t, live, p, rects, front, glyphs):
    x, y = p["x"], p["y"] + 0.6
    p.update(legs="tuck", left="hold", right="hold", eyes="open", blink=t % 32 == 31)
    wob = 0.12 if (t // 3) % 2 else -0.12
    knit_room(rects, wob, t // 3)
    bx, by = BALLS[0]
    dots(front, sag(bx - 0.2, by - 0.45, x + 10.3, y + 2.05, 0.7, 24), YARNS[0][0], 0.45, 0.1)
    scarf(front, y + 2.25)
    needles(front, x, y, (t // 4) % 2)
    float_hearts(glyphs, t, [(x + 17.4, 4.2)], start=60)


def knit_lift(t, base_t, p, rects, front, glyphs):
    x, y = p["x"], p["y"]
    hop = -0.35 if (t // 3) % 2 else 0.0
    knit_room(rects, 0.0, t)
    bx, by = BALLS[0]
    p.update(left="hold", right="hold", eyes="wide" if t < 6 else "squint")
    dots(front, sag(bx - 0.2, by - 0.45 + hop, x + 10.3, y + 2.05, 0.15, 24), YARNS[0][0], 0.45, 0.1)
    scarf(front, y + 2.25, lie=False)
    needles(front, x, y, 0)
    glyphs.append((x + 20, 0.3, "my scarf!", TXT_RED))


def knit_pet(t, base_t, p, rects, front, glyphs):
    """A click sets him speed-knitting: the needles blur, the yarn ball spins, sparks fly."""
    x, y = p["x"], p["y"] + 0.6
    fast = t < 18
    p.update(legs="tuck", left="hold", right="hold", eyes="squint" if fast else "happy", squish=fast and t % 2 == 0)
    wob = (0.2 if t % 2 else -0.2) if fast else 0.0
    knit_room(rects, wob, t * 3 if fast else 0)
    bx, by = BALLS[0]
    dots(front, sag(bx + wob - 0.2, by - 0.45, x + 10.3, y + 2.05, 0.3 if fast else 0.7, 24), YARNS[0][0], 0.45, 0.1)
    scarf(front, y + 2.25)
    needles(front, x, y, t % 2 if fast else 0)
    if fast:
        for k in range(3):
            if (t + k) % 2:
                front += [(x + 12.2 + k * 0.5, y + 0.9 + k * 0.35, 0.6, 0.08, STEEL), (x + 5.0 - k * 0.5, y + 0.9 + k * 0.35, 0.6, 0.08, STEEL)]
        if t % 4 < 2:
            glyphs.append((x + 9.4 + (1.2 if t % 8 < 4 else -1.6), 1.4, "✦", TXT_GOLD))
    float_hearts(glyphs, t, [(x + 17, 3.4)], start=18)


WIN_CYCLE = 96
GLASS = (22.0, 36.0, 1.05, 6.2)
PANES = [(22.0, 28.75, 1.05, 3.5), (29.25, 36.0, 1.05, 3.5), (22.0, 28.75, 3.75, 6.2), (29.25, 36.0, 3.75, 6.2)]
SKY_BANDS = ["#1e3765", "#22406f", "#284a7a", "#2f5486", "#365f93", "#3e69a0"]
FROST, FROST_D = "#e4eef9", "#a9c0dc"
CURTAIN, CURTAIN_D = "#2f6b4f", "#224f3a"
TIE = "#e0a81e"
KNIT, KNIT_D, KNIT_TRIM = "#4f74b8", "#3b5a94", "#efe9df"
STARS = [(23.1, 1.5), (25.6, 1.25), (27.4, 2.55), (30.2, 2.05), (31.9, 1.35), (27.0, 3.15)]
FLAKE = "#f5f8fc"
SNOWBANK = "#dfe8f3"


def hill(x):
    return 5.45 - 0.55 * max(0.0, 1 - ((x - 24.8) / 3.4) ** 2) - 0.45 * max(0.0, 1 - ((x - 32.6) / 3.2) ** 2)


def shooting_star(rects, k):
    """A star streaking across the glass, k from 0 to 1."""
    for j, colour in enumerate(("#fff6c8", "#ffe58a", "#f2c94c", "#c9a648", "#8f7f55")):
        kk = k - j * 0.05
        if 0 <= kk <= 1:
            sx, sy = lerp(22.6, 35.0, kk), lerp(1.3, 3.0, kk)
            if sx < 35.5:
                rects.append((sx, sy, 0.55 if j == 0 else 0.45, 0.22 if j == 0 else 0.14, colour))


def window(rects, t, live, star=None):
    """A wooden window on a snowy night: moon, stars, a pine and a cottage, falling snow,
    frost in the corners, green curtains tied back."""
    x0, x1, y0, y1 = GLASS
    rects += [(21.3, 0.7, 15.4, 5.85, WOOD_DARK), (21.5, 0.85, 15.0, 5.55, WOOD)]
    y = y0
    for colour in SKY_BANDS:
        rects.append((x0, y, x1 - x0, min(0.9, y1 - y) + 0.01, colour))
        y += 0.9
    for i, (sx, sy) in enumerate(STARS):
        bright = (live + i * 7) % 23 < 3
        rects.append((sx - (0.08 if bright else 0), sy, 0.34 if bright else 0.17, 0.08, "#fffbe0" if bright else "#e8d98f"))
    disc(rects, 34.4, 1.75, 0.75, "#f6e7b0")
    disc(rects, 34.75, 1.66, 0.62, SKY_BANDS[0])
    for i in range(3):
        phase = (live + i * 9) % 27
        rects.append((33.4 + phase * 0.045 + (0.12 if (phase // 4) % 2 else 0), 3.85 - phase * 0.07,
                      0.5 - phase * 0.008, 0.22, "#8e9cb0"))
    rects += [(33.3, 3.95, 0.38, 0.5, "#6b3a30"), (33.24, 3.9, 0.5, 0.1, FLAKE),
              (31.6, 4.55, 2.5, 0.75, "#8f3a33"), (31.95, 4.68, 0.6, 0.32, "#ffd54a"),
              (33.25, 4.75, 0.45, 0.55, "#4a2a22"),
              (31.35, 4.42, 3.0, 0.2, FLAKE), (31.7, 4.25, 2.3, 0.2, FLAKE), (32.05, 4.08, 1.6, 0.2, FLAKE)]
    for i in range(5):
        w = 0.5 + i * 0.5
        ty = 3.85 + i * 0.23
        rects += [(24.8 - w / 2, ty, w, 0.26, "#1f5a37"), (24.8 - w / 2, ty + 0.16, 0.3, 0.08, FLAKE)]
    for k in range(14):
        hx = x0 + k * 1.0
        g = hill(hx + 0.5)
        rects += [(hx, g, 1.0, y1 - g, SNOWBANK), (hx, g, 1.0, 0.12, FLAKE)]
    for f in range(14):
        speed = 1 + f % 2
        base_x = x0 + 0.1 + (mix(f * 31 + 7) % 1300) / 100
        fall = hill(base_x) - 0.3 - y0
        fx = base_x + 0.3 * tri(t + f * 5, 24)
        fy = y0 + ((mix(f * 17 + 3) % 500) / 100 + t * speed * fall / WIN_CYCLE) % fall
        big = f % 3 == 0
        rects.append((fx, fy, 0.5 if big else 0.34, 0.23 if big else 0.16, FLAKE))
    for (a, b, c, d) in PANES:
        rects += [(a, c, 0.68, 0.18, FROST), (a, c + 0.18, 0.34, 0.12, FROST), (b - 0.34, c, 0.34, 0.14, FROST),
                  (b - 0.68, d - 0.2, 0.68, 0.2, FROST), (b - 0.34, d - 0.34, 0.34, 0.14, FROST), (a, d - 0.16, 0.34, 0.16, FROST),
                  (a + 0.4, c + 0.12, 0.17, 0.08, FROST_D)]
    rects += [(28.75, y0, 0.5, y1 - y0, WOOD), (x0, 3.5, x1 - x0, 0.25, WOOD), (29.17, y0, 0.08, y1 - y0, WOOD_DARK),
              (x0, 3.67, x1 - x0, 0.08, WOOD_DARK), (x0, y0, x1 - x0, 0.08, WOOD_DARK),
              (20.9, 6.5, 16.2, 0.32, WOOD_TOP), (21.2, 6.82, 15.6, 0.16, WOOD_DARK)]
    for side in (-1, 1):
        for i in range(12):
            cy = 0.42 + i * 0.63
            w = 2.8 - (cy - 0.42) / 3.9 * 1.55 if cy < 4.32 else 1.25 + (cy - 4.32) / 3.4 * 1.0
            cx = 19.6 if side < 0 else 38.4 - w
            rects += [(cx, cy, w, 0.64, CURTAIN), (cx + w * 0.45, cy, 0.17, 0.64, CURTAIN_D)]
        tx = 19.5 if side < 0 else 37.05
        rects += [(tx, 4.18, 1.45, 0.3, TIE), (tx + (1.15 if side < 0 else 0.0), 4.45, 0.3, 0.55, TIE),
                  (tx + (1.1 if side < 0 else -0.05), 4.95, 0.4, 0.15, GOLD_DARK)]
    rects += [(19.2, 0.22, 19.6, 0.2, WOOD_DARK), (19.0, 0.12, 0.4, 0.4, TIE), (38.6, 0.12, 0.4, 0.4, TIE)]
    for k in range(2):
        rects += [(20.0 + k * 1.2, 0.3, 0.3, 0.22, TIE), (36.6 + k * 1.2, 0.3, 0.3, 0.22, TIE)]
    if star is not None:
        shooting_star(rects, star)
        rects += [(28.75, 1.05, 0.5, 2.45, WOOD), (22.0, 3.5, 14.0, 0.25, WOOD)]


def shawl(front, x, y, rise=0.0):
    """A blue knitted blanket round him like a hood, cream trim and a pom-pom, his paws holding it."""
    h = y - 0.85 - rise
    front += [(x + 8.15, h - 0.55, 1.7, 0.65, "#b9ab92"), (x + 8.3, h - 0.48, 1.4, 0.5, KNIT_TRIM),
              (x + 3.6, h, 10.8, 0.5, KNIT), (x + 2.4, h + 0.4, 13.2, 0.85, KNIT),
              (x + 1.6, h + 1.1, 2.3, 2.6, KNIT), (x + 14.1, h + 1.1, 2.3, 2.6, KNIT),
              (x + 3.75, y + 0.26 - rise, 10.5, 0.14, KNIT_TRIM), (x + 3.75, y + 0.26 - rise, 0.17, 2.1, KNIT_TRIM),
              (x + 14.08, y + 0.26 - rise, 0.17, 2.1, KNIT_TRIM)]
    for top, bottom, inset in ((y + 2.15 - rise, y + 3.05, 1.2), (y + 3.0, y + 4.0, 0.8), (y + 3.95, y + 4.9, 0.5)):
        front.append((x + inset, top, 18 - 2 * inset, bottom - top, KNIT))
    for k in range(8):
        front.append((x + 1.0 + k * 2.0, y + 3.25 + (0.16 if k % 2 else 0), 1.4, 0.16, KNIT_TRIM))
    for k in range(3):
        front += [(x + 2.4 + k * 5.6, y + 4.25, 0.34, 0.16, KNIT_TRIM), (x + 4.0 + k * 4.6, h + 0.7, 0.34, 0.16, KNIT_TRIM)]
    front += [(x + 9.0, y + 2.2 - rise, 0.17, 2.6 + rise, KNIT_D), (x + 0.5, y + 4.72, 17, 0.18, KNIT_TRIM)]
    for k in range(9):
        front.append((x + 1.2 + k * 1.9, y + 4.72, 0.17, 0.18, KNIT_D))
    front += [(x + 7.7, y + 2.35 - rise, 0.9, 0.55, BODY), (x + 9.8, y + 2.35 - rise, 0.9, 0.55, BODY)]


def window_draw(t, live, p, rects, front, glyphs):
    window(rects, t, live)
    x, y = p["x"], p["y"] + 0.6
    p.update(legs="tuck", left="none", right="none", eyes="up" if 30 <= t < 42 else "right", blink=t in (20, 58, 85))
    shawl(front, x, y, 0.12 if (t // 16) % 2 else 0.0)
    float_hearts(glyphs, t, [(x + 17.6, 4.0)], start=66)


def window_lift(t, base_t, p, rects, front, glyphs):
    window(rects, base_t, base_t + t)
    x, y = p["x"], p["y"]
    p.update(left="none", right="none", eyes="wide" if t < 6 else "right")
    shawl(front, x, y, 0.12 if (t // 3) % 2 else 0.0)
    glyphs.append((x + 4, 0.2, "the snow!", TXT_BLUE))


def window_pet(t, base_t, p, rects, front, glyphs):
    """A click: a shooting star streaks past the window; he makes a wish."""
    window(rects, base_t, base_t + t, star=(t - 1) / 9 if 1 <= t < 12 else None)
    x, y = p["x"], p["y"] + 0.6
    p.update(legs="tuck", left="none", right="none", glint="#fff6c8",
             eyes="big" if t < 11 else "closed" if t < 19 else "happy")
    shawl(front, x, y, 0.12 if 11 <= t < 19 else 0.0)
    if 9 <= t < 14:
        glyphs.append((34.6, 2.3, "✦", TXT_GOLD))
    float_hearts(glyphs, t, [(x + 17.6, 3.4)], start=17)


GINGER = ["..###..", ".#####.", ".#####.", "..###..", "#######", "#######", ".#####.", ".##.##.", "##...##"]
GINGER_EDGE = outline_of(GINGER)
BAKED, BAKED_D = "#a65a2c", "#6e3519"
ICING = "#ffffff"
OVEN, OVEN_D, OVEN_EDGE = "#e9dcc3", "#d2c19f", "#6b5f52"
HAT_WHITE, HAT_SHADE, HAT_EDGE = "#fbf8f2", "#ddd5c7", "#bcb3a4"
TRAY_MEN = [(21.6, 5.0), (24.7, 5.0)]
OVEN_MEN = [(33.3, 5.82), (35.6, 5.82)]
DOT = (1 / 6, 1 / 13)


def gingerbread(out, x, y):
    """A baked gingerbread man with white icing eyes, smile, buttons and cuffs."""
    sprite(out, x, y, GINGER_EDGE, {"#": BAKED, "e": BAKED_D})
    out += [(x + 2 * PX + 0.1, y + PY + 0.08, *DOT, ICING), (x + 4 * PX + 0.07, y + PY + 0.08, *DOT, ICING),
            (x + 3 * PX + 0.08, y + 2 * PY + 0.08, *DOT, ICING), (x + 3 * PX + 0.08, y + 4 * PY + 0.08, *DOT, "#e5484d"),
            (x + 3 * PX + 0.08, y + 5 * PY + 0.08, *DOT, "#3fbf6a"), (x + 0.08, y + 4 * PY + 0.04, 1 / 6, PY, ICING),
            (x + 6 * PX + 0.08, y + 4 * PY + 0.04, 1 / 6, PY, ICING)]


def chef_hat(out, x, y):
    out += [(x + 3.7, y - 2.1, 10.6, 2.12, HAT_EDGE), (x + 4.3, y - 2.5, 3.0, 0.5, HAT_EDGE), (x + 7.5, y - 2.66, 3.0, 0.6, HAT_EDGE),
            (x + 10.7, y - 2.5, 3.0, 0.5, HAT_EDGE),
            (x + 4.4, y - 2.42, 2.8, 0.45, HAT_WHITE), (x + 7.6, y - 2.58, 2.8, 0.6, HAT_WHITE), (x + 10.8, y - 2.42, 2.8, 0.45, HAT_WHITE),
            (x + 3.8, y - 2.0, 10.4, 1.25, HAT_WHITE), (x + 6.9, y - 2.0, 0.17, 1.1, HAT_SHADE), (x + 10.5, y - 2.1, 0.17, 1.2, HAT_SHADE),
            (x + 4.4, y - 0.75, 9.2, 0.75, HAT_WHITE), (x + 4.4, y - 0.75, 9.2, 0.1, HAT_SHADE), (x + 4.4, y - 0.15, 9.2, 0.15, HAT_SHADE)]


def kitchen(rects, live, hop=0.0):
    """A table with a tray of cooling gingerbread men, and a cream oven glowing as a batch bakes."""
    rects += [(20.6, 6.55, 7.6, 0.35, WOOD_TOP), (20.6, 6.9, 7.6, 0.2, WOOD), (21.0, 7.1, 0.6, 1.9, WOOD_DARK),
              (27.2, 7.1, 0.6, 1.9, WOOD_DARK), (21.0, 6.38, 6.8, 0.17, STEEL_DARK), (21.1, 6.33, 6.6, 0.1, STEEL)]
    gingerbread(rects, *TRAY_MEN[0])
    gingerbread(rects, TRAY_MEN[1][0], TRAY_MEN[1][1] - hop)
    flick = (live // 3) % 2
    rects += [(37.0, 2.45, 0.6, 0.6, STEEL_DARK), (37.07, 2.45, 0.46, 0.55, STEEL),
              (31.4, 3.0, 7.4, 5.75, OVEN_EDGE), (31.55, 3.12, 7.1, 5.5, OVEN), (31.55, 3.12, 7.1, 0.95, OVEN_D),
              (34.6, 3.3, 2.0, 0.55, "#3d3532"), (35.3, 3.42, 0.6, 0.2, FLAME_ORANGE), (37.45, 3.4, 0.55, 0.32, "#8a3a30"),
              (32.0, 3.32, 0.8, 0.52, "#3d3532"), (32.3, 3.32, 0.2, 0.28, STEEL), (33.2, 3.32, 0.8, 0.52, "#3d3532"),
              (33.5, 3.32, 0.2, 0.28, STEEL),
              (31.9, 4.3, 6.4, 4.2, OVEN_EDGE), (32.02, 4.38, 6.16, 4.04, OVEN),
              (32.4, 4.55, 5.4, 0.25, STEEL), (32.4, 4.8, 5.4, 0.08, STEEL_DARK),
              (32.5, 5.2, 5.2, 2.75, OVEN_EDGE), (32.65, 5.32, 4.9, 2.5, "#f0953a" if flick else "#e07b28"),
              (32.65, 7.65, 4.9, 0.17, FLAME_YELLOW if flick else "#f7c24a"), (32.65, 5.32, 4.9, 0.12, "#f7b95a"),
              (32.65, 7.2, 4.9, 0.1, "#5b4a40"), (31.8, 8.75, 0.7, 0.25, "#3d3532"), (37.7, 8.75, 0.7, 0.25, "#3d3532")]
    for mx, my in OVEN_MEN:
        sprite(rects, mx, my, GINGER, {"#": "#9a4f24"})
    rects += [(32.9, 5.5, 0.17, 0.7, "#fff2dc"), (33.15, 5.5, 0.17, 0.35, "#fff2dc"),
              (30.8, 8.88, 8.6, 0.12, "#e9a24a" if flick else "#d98a3a")]
    for i in range(3):
        phase = (live + i * 7) % 21
        rects.append((37.05 + (0.15 if (phase // 4) % 2 else -0.1), 2.3 - phase * 0.08, 0.5, 0.25, SNOW_EDGE))


def cookie_steam(front, x, y, t):
    for i in range(2):
        phase = (t + i * 8) % 16
        front.append((x + 0.5 + i * 0.9 + (0.2 if (phase // 4) % 2 else 0), y - 0.3 - phase * 0.08, 0.4, 0.22, SNOW_EDGE))


def bake_draw(t, live, p, rects, front, glyphs):
    x, y = p["x"], p["y"] + 0.6
    kitchen(rects, live)
    p.update(legs="tuck", right="hold", eyes="happy" if 36 <= t < 56 else "right", blink=t == 20)
    chef_hat(front, x, y)
    gingerbread(front, x + 16.9, y + 0.62)
    cookie_steam(front, x + 16.9, y + 0.62, t)
    float_hearts(glyphs, t, [(x + 20.2, 3.6)], start=44)


def bake_lift(t, base_t, p, rects, front, glyphs):
    x, y = p["x"], p["y"]
    kitchen(rects, base_t + t)
    p.update(right="hold", eyes="wide" if t < 6 else "squint")
    chef_hat(front, x, y)
    gingerbread(front, x + 16.9, y + 0.62 + (0.15 if (t // 3) % 2 else 0.0))
    glyphs.append((x + 20, 0.3, "cookies!", TXT_BROWN))


def bake_pet(t, base_t, p, rects, front, glyphs):
    """A click wakes a gingerbread man on the tray: it hops up and down; he cheers."""
    x, y = p["x"], p["y"] + 0.6
    hops = [0, 0, 0.3, 0.8, 1.1, 0.8, 0.3, 0, 0.4, 0.9, 1.2, 0.9, 0.4, 0, 0.5, 1.0, 1.3, 1.0, 0.5, 0, 0, 0, 0, 0, 0, 0]
    kitchen(rects, base_t + t, hops[t] if t < len(hops) else 0.0)
    cheer = 4 <= t < 20
    p.update(legs="tuck", eyes="wide" if t < 4 else "happy", right="hold", left="up" if cheer and t % 4 < 2 else "side")
    chef_hat(front, x, y)
    gingerbread(front, x + 16.9, y + 0.62)
    if 2 <= t < 20 and t % 6 < 3:
        glyphs.append((TRAY_MEN[1][0] + 2.6, 3.0, "✦", TXT_GOLD))
    float_hearts(glyphs, t, [(x + 20.2, 3.4)], start=14)


LETTER_CYCLE = 72
PAPER = (15.2, 6.08, 6.4, 0.86)
INKPOT = (22.5, 5.6)
LETTER_LINES = [[(0.0, 0.9), (1.05, 1.45)],
                [(0.0, 1.0), (1.15, 0.7), (2.0, 1.5), (3.65, 0.9), (4.7, 0.8)],
                [(0.0, 1.3), (1.45, 0.8), (2.4, 1.2), (3.75, 1.0)]]
INK = "#2c3e66"
INK_RIM = "#8a8f99"
FEATHER, FEATHER_D = "#f1ece3", "#aaa08f"
SHAFT = "#8f8574"
SEAL = "#c8414b"


def desk(front):
    front += [(9.4, 6.0, 18.0, 1.0, WOOD_TOP), (9.4, 7.0, 18.0, 0.5, WOOD), (9.4, 7.5, 18.0, 0.1, WOOD_DARK),
              (9.8, 7.6, 0.7, 1.4, WOOD_DARK), (26.3, 7.6, 0.7, 1.4, WOOD_DARK), (18.0, 7.12, 0.7, 0.22, GOLD_DARK),
              (9.4, 6.0, 18.0, 0.08, "#c48a62"), (11.0, 6.55, 3.4, 0.06, "#99653f")]


def inkpot(front):
    ix, iy = INKPOT
    front += [(ix + 0.05, iy - 0.3, 0.9, 0.12, INK_RIM), (ix + 0.15, iy - 0.18, 0.7, 0.2, "#2f3e63"),
              (ix - 0.1, iy, 1.2, 0.8, "#2f3e63"), (ix + 0.1, iy + 0.12, 0.17, 0.42, "#6f86b8"),
              (ix - 0.1, iy + 0.72, 1.2, 0.08, "#1f2a45")]


def candle(front, live):
    flick = mix(live // 2) % 3
    front += [(24.7, 6.2, 1.6, 0.18, GOLD_DARK), (25.1, 6.05, 0.8, 0.18, GOLD_DARK), (24.98, 4.9, 1.04, 1.18, "#bfb4a2"),
              (25.15, 4.95, 0.7, 1.1, "#f3efe6"), (25.6, 4.95, 0.25, 1.1, "#d9d2c3"), (25.15, 4.95, 0.25, 0.4, "#fbf8f2"),
              (25.45, 4.8, 0.1, 0.15, "#3a3330"),
              (25.3 + (0.05 if flick == 1 else 0), 4.2 - flick * 0.05, 0.4, 0.62 + flick * 0.05, FLAME_ORANGE),
              (25.4, 4.45, 0.2, 0.35, FLAME_YELLOW)]


def paper(front):
    """The letter on the desk, already written: a red greeting, two lines, a heart."""
    px, py, pw, ph = PAPER
    front += [(px - 0.08, py - 0.04, pw + 0.16, ph + 0.08, "#cfc5b3"), (px, py, pw, ph, PAGE)]
    for i, line in enumerate(LETTER_LINES):
        for sx, w in line:
            front.append((px + 0.4 + sx, py + 0.12 + i * 0.24, w, 0.1, TXT_RED if i == 0 else INK))
    sprite(front, px + pw - 1.3, py + 0.08, HEART_ROWS, {"#": SEAL}, 0.2, 0.08)


def quill(out, nx, ny, dx=1.2, dy=-2.4):
    """A white quill whose nib is at (nx, ny)."""
    for i in range(12):
        k = i / 11
        if k > 0.28:
            half = max(0.1, 0.1 + 0.36 * (1 - ((k - 0.64) / 0.36) ** 2))
            sx, sy = nx + dx * k, ny + dy * k
            out += [(sx - half, sy, half * 2, 0.24, FEATHER), (sx - half, sy, 0.17, 0.24, FEATHER_D),
                    (sx + half - 0.17, sy, 0.17, 0.24, FEATHER_D)]
    dots(out, [(lerp(nx, nx + dx, i / 7), lerp(ny, ny + dy, i / 7)) for i in range(8)], SHAFT, 0.17, 0.34)
    out.append((nx - 0.08, ny - 0.14, 0.17, 0.24, "#22252b"))


def nib_at(t):
    """Where the quill's nib is: gliding along the last line as he writes, then lifted gently back."""
    line_y = PAPER[1] + 0.12 + 2 * 0.24 + 0.05
    x0, x1 = PAPER[0] + 0.5, PAPER[0] + 5.4
    if t < 48:
        step = t // 3
        return lerp(x0, x1, step / 16), line_y - (0.06 if step % 2 else 0.0)
    k = ((t - 48) // 3) / 7
    return lerp(x1, x0, k), line_y - 0.4 * (1 - abs(2 * k - 1))


def letter_room(front, live):
    desk(front)
    paper(front)
    inkpot(front)
    candle(front, live)


def letter_draw(t, live, p, rects, front, glyphs):
    x, y = p["x"], p["y"] + 0.6
    p.update(legs="tuck", left="side", right="none", eyes="right", blink=t in (30, 66))
    letter_room(front, live)
    nx, ny = nib_at(t)
    quill(front, nx, ny)
    front.append((x + 14.5, y + 1.85, max(0.3, nx - x - 14.2), 0.55, BODY))
    paw(front, nx - 0.25, y + 1.95)
    float_hearts(glyphs, t, [(22.6, 4.4)], start=24)


def letter_lift(t, base_t, p, rects, front, glyphs):
    x, y = p["x"], p["y"]
    p.update(right="out", eyes="wide" if t < 6 else "squint")
    letter_room(front, base_t + t)
    quill(front, x + 18.2, y + 1.55, 0.9, -2.2)
    front.append((x + 18.15, y + 1.75 + min(t % 10, 6) * 0.5, 0.17, 0.2, INK))
    glyphs.append((x + 20, 0.3, "my letter!", TXT_RED))


def letter_pet(t, base_t, p, rects, front, glyphs):
    """A click: he holds his letter up high to show you, signed with a heart."""
    x, y = p["x"], p["y"] + 0.6
    up = smooth(t / 4) if t < 20 else smooth((24 - t) / 4)
    p.update(legs="tuck", right="up" if up > 0.5 else "side", eyes="happy" if up > 0.5 else "right")
    desk(front)
    inkpot(front)
    candle(front, base_t + t)
    quill(front, INKPOT[0] + 0.55, INKPOT[1] + 0.05)
    if up == 0:
        paper(front)
        float_hearts(glyphs, t, [(x + 21.5, 3.4)], start=8)
        return
    lx, ly = lerp(PAPER[0], x + 16.1, up), lerp(PAPER[1], y - 1.6, up)
    lw, lh = lerp(PAPER[2], 4.4, up), lerp(PAPER[3], 3.0, up)
    front += [(lx - 0.1, ly - 0.06, lw + 0.2, lh + 0.12, "#cfc5b3"), (lx, ly, lw, lh, PAGE),
              (lx + 0.1 * lw, ly + 0.12 * lh, 0.55 * lw, 0.05 * lh + 0.06, TXT_RED)]
    for i, length in enumerate((0.78, 0.6, 0.72, 0.42)):
        front.append((lx + 0.1 * lw, ly + (0.27 + i * 0.14) * lh, length * lw, 0.04 * lh + 0.05, INK))
    sprite(front, lx + lw * 0.68, ly + lh * 0.76, HEART_ROWS, {"#": SEAL}, 0.05 * lw, 0.04 * lh)
    if up > 0.9 and (t // 2) % 2:
        glyphs.append((lx + lw + 0.3, ly - 0.2, "✦", TXT_GOLD))
    float_hearts(glyphs, t, [(x + 21.5, 3.4)], start=8)


GIFT_CYCLE = 64
RIBBON, RIBBON_D = "#f2c94c", "#c9962a"
PILE = [(21.0, 6.4, 4.6, 2.6, "#c8414b", RIBBON, RIBBON_D, False, None),
        (21.8, 5.3, 3.0, 1.1, "#2f8f4e", "#e5484d", "#a8323a", True, None),
        (26.6, 5.2, 2.8, 3.8, "#3b6ea8", "#efe9df", "#b9b2a6", True, None),
        (30.4, 7.0, 3.2, 2.0, "#f3efe6", "#2f8f4e", "#226b3a", True, "#e5484d"),
        (34.4, 7.6, 2.6, 1.4, GOLD, "#c8414b", "#9e2f38", True, None),
        (37.4, 8.2, 1.8, 0.8, "#8a63c9", "#efe9df", "#b9b2a6", True, None)]


def bow(out, bx, top, ribbon, ribbon_d):
    """A two-loop bow whose knot sits at (bx, top)."""
    out += [(bx - 1.0, top - 0.45, 0.9, 0.45, ribbon_d), (bx - 0.85, top - 0.38, 0.6, 0.3, ribbon),
            (bx + 0.1, top - 0.45, 0.9, 0.45, ribbon_d), (bx + 0.25, top - 0.38, 0.6, 0.3, ribbon),
            (bx - 0.22, top - 0.32, 0.44, 0.34, ribbon_d)]


def gift(out, x, y, w, h, paper_colour, ribbon, ribbon_d, bowed=True, stripe=None, wob=0.0):
    """A wrapped present: paper (striped if asked), a ribbon both ways, a bow on top."""
    out += [(x - 0.08, y - 0.04, w + 0.16, h + (0.04 if y + h > 8.95 else 0.08), darker(paper_colour, 0.7)), (x, y, w, h, paper_colour)]
    if stripe:
        for k in range(3):
            out.append((x + 0.3 + k * 1.1, y + 0.1, 0.35, h - 0.2, stripe))
    out += [(x + w / 2 - 0.3, y, 0.6, h, ribbon), (x, y + h * 0.45, w, min(0.4, h * 0.3), ribbon)]
    if bowed:
        bow(out, x + w / 2 + wob, y, ribbon, ribbon_d)


def gift_room(rects):
    for x, y, w, h, colour, ribbon, ribbon_d, bowed, stripe in PILE:
        gift(rects, x, y, w, h, colour, ribbon, ribbon_d, bowed, stripe)
    for k in range(4):
        rects.append((21.4 + k * 1.1 + (0.3 if k > 1 else 0), 7.0 + (0.9 if k % 2 else 0), 0.34, 0.16, "#f6e3c4"))


def gift_draw(t, live, p, rects, front, glyphs):
    x, y = p["x"], p["y"] + 0.6
    gift_room(rects)
    shaking = t % 32 < 10
    shake = (0.18 if t % 2 else -0.18) if shaking else 0.0
    p.update(legs="tuck", right="out", eyes="up" if shaking else "open", blink=t in (20, 52))
    gift(front, x + 15.9 + shake, y - 0.1, 2.6, 1.3, "#c8414b", RIBBON, RIBBON_D, True, None, -shake * 0.6)
    if 10 <= t < 26:
        glyphs.append((x + 19.6, 2.8 - (t - 10) * 0.1, "♪", TXT_GREEN))


def gift_lift(t, base_t, p, rects, front, glyphs):
    x, y = p["x"], p["y"]
    gift_room(rects)
    p.update(left="none", right="none", eyes="wink" if (t // 8) % 2 else "squint")
    gift(front, x + 7.7, y + 1.9, 2.6, 1.3, "#c8414b", RIBBON, RIBBON_D, True, None, 0.1 if (t // 3) % 2 else -0.1)
    paw(front, x + 6.6, y + 2.3)
    paw(front, x + 10.2, y + 2.3)
    glyphs.append((x + 20, 0.4, "no peeking", TXT_GREEN))


def gift_pet(t, base_t, p, rects, front, glyphs):
    """A click: the bow on his present springs up on a coil and boings back down."""
    x, y = p["x"], p["y"] + 0.6
    gift_room(rects)
    p.update(legs="tuck", right="out", eyes="open" if t < 3 else "wide" if t < 10 else "happy", squish=t in (10, 11))
    spring = [0, 1.0, 2.0, 2.5, 2.3, 1.9, 2.2, 2.1, 1.9, 2.05, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 1.8, 1.4, 1.0, 0.6, 0.3, 0, 0, 0, 0]
    h = spring[t] if t < len(spring) else 0
    gx, top = x + 15.9, y - 0.1
    gift(front, gx, top, 2.6, 1.3, "#c8414b", RIBBON, RIBBON_D, False)
    for k in range(int(h / 0.25)):
        front.append((gx + 1.1 + (-0.3 if k % 2 else 0.0), top - (k + 1) * 0.25, 0.4, 0.12, STEEL))
    bow(front, gx + 1.3, top - h, RIBBON, RIBBON_D)
    if 3 <= t < 14:
        for i, (sx, sy) in enumerate([(x + 13.4, 0.6), (x + 19.2, 0.3)]):
            if (t + i) % 4 < 2:
                glyphs.append((sx, sy, "✦", TXT_GOLD))
    float_hearts(glyphs, t, [(x + 20.5, 3.4)], start=12)


KIT, KIT_D, KIT_W, KIT_EDGE, KIT_PINK, KIT_EYE = "#a7a7b1", "#76767f", "#f2eee8", "#5c5c66", "#ff9bce", "#2a2a2e"
BED, BED_L, BED_IN = "#b8343f", "#d0505a", "#efe4d0"


def kitten(out, kx, ky, b=0.0, tail=0, awake=False, look=0.0):
    """A grey tabby kitten curled up asleep, head on its paws, tail round its front."""
    hy = ky - look
    out += [(kx + 0.7, ky - 0.08 - b, 5.0, 0.12, KIT_EDGE), (kx + 0.7, ky + 0.04 - b, 5.0, 0.26, KIT),
            (kx + 0.15, ky + 0.25 - b, 6.0, 0.35, KIT), (kx - 0.05, ky + 0.55, 6.4, 0.75, KIT), (kx + 0.15, ky + 1.3, 6.0, 0.22, KIT),
            (kx - 0.05, ky + 0.55, 0.17, 0.75, KIT_EDGE), (kx + 0.15, ky + 0.25 - b, 0.6, 0.1, KIT_EDGE)]
    for sx in (1.2, 2.2, 3.2, 4.2):
        out += [(kx + sx, ky + 0.0 - b, 0.34, 0.42, KIT_D), (kx + sx + 0.17, ky + 0.42 - b, 0.17, 0.2, KIT_D)]
    tip = [(0.0, 0.0), (0.12, -0.12), (0.2, -0.22)][tail]
    out += [(kx - 0.5, ky + 0.8, 0.6, 0.6, KIT), (kx - 0.45, ky + 1.3, 4.0, 0.32, KIT), (kx - 0.45, ky + 1.56, 4.0, 0.08, KIT_EDGE),
            (kx + 0.4, ky + 1.3, 0.34, 0.3, KIT_D), (kx + 1.5, ky + 1.3, 0.34, 0.3, KIT_D),
            (kx + 3.4 + tip[0], ky + 1.25 + tip[1], 0.7, 0.36, KIT_D)]
    hx = kx + 5.0
    out += [(hx + 0.15, hy + 0.05, 2.4, 0.12, KIT_EDGE), (hx, hy + 0.15, 2.7, 1.0, KIT), (hx + 0.15, hy + 1.15, 2.4, 0.15, KIT),
            (hx + 0.1, hy - 0.25, 0.75, 0.32, KIT), (hx + 0.2, hy - 0.42, 0.45, 0.2, KIT), (hx + 0.3, hy - 0.52, 0.2, 0.12, KIT_EDGE),
            (hx + 1.85, hy - 0.25, 0.75, 0.32, KIT), (hx + 2.05, hy - 0.42, 0.45, 0.2, KIT), (hx + 2.2, hy - 0.52, 0.2, 0.12, KIT_EDGE),
            (hx + 0.3, hy - 0.2, 0.3, 0.2, KIT_PINK), (hx + 2.1, hy - 0.2, 0.3, 0.2, KIT_PINK),
            (hx + 0.85, hy + 0.15, 0.17, 0.25, KIT_D), (hx + 1.25, hy + 0.15, 0.17, 0.3, KIT_D), (hx + 1.65, hy + 0.15, 0.17, 0.25, KIT_D),
            (hx + 0.75, hy + 0.75, 1.3, 0.45, KIT_W), (hx + 1.27, hy + 0.72, 0.3, 0.12, KIT_PINK),
            (hx + 1.15, hy + 0.9, 0.17, 0.08, KIT_EDGE), (hx + 1.55, hy + 0.9, 0.17, 0.08, KIT_EDGE),
            (hx + 2.7, hy + 0.66, 0.55, 0.08, "#d8d4ce"), (hx + 2.7, hy + 0.88, 0.5, 0.08, "#d8d4ce"),
            (hx - 0.5, hy + 0.7, 0.5, 0.08, "#d8d4ce"),
            (kx + 4.3, ky + 1.15, 1.1, 0.38, KIT_W), (kx + 5.5, ky + 1.2, 1.0, 0.34, KIT_W)]
    if awake:
        for ex in (hx + 0.55, hx + 1.75):
            out += [(ex, hy + 0.38, 0.38, 0.3, KIT_EYE), (ex + 0.05, hy + 0.4, 0.17, 0.08, "#ffffff")]
    else:
        for ex in (hx + 0.5, hx + 1.7):
            out += [(ex, hy + 0.45, 0.17, 0.08, KIT_EYE), (ex + 0.15, hy + 0.52, 0.3, 0.08, KIT_EYE), (ex + 0.43, hy + 0.45, 0.17, 0.08, KIT_EYE)]


def cat_corner(rects):
    """The kitten's own bed, a toy mouse and a saucer of milk."""
    rects += [(22.6, 7.25, 6.8, 0.3, BED_L), (22.2, 7.5, 7.6, 0.9, BED), (22.4, 8.4, 7.2, 0.45, BED), (22.8, 8.85, 6.4, 0.15, "#8f2731"),
              (23.4, 7.32, 5.2, 0.3, BED_IN), (23.4, 7.55, 5.2, 0.1, "#cfc2a8"), (22.2, 7.9, 7.6, 0.1, "#8f2731")]
    for k in range(5):
        rects.append((22.9 + k * 1.4, 8.1, 0.34, 0.16, BED_L))
    rects += [(31.2, 8.45, 1.3, 0.5, KIT), (32.4, 8.55, 0.3, 0.3, KIT), (31.5, 8.3, 0.4, 0.25, KIT_PINK), (32.45, 8.62, 0.17, 0.08, KIT_EYE),
              (30.5, 8.8, 0.8, 0.08, KIT_PINK), (30.3, 8.7, 0.3, 0.1, KIT_PINK)]
    rects += [(34.0, 8.45, 3.4, 0.12, "#fffaf0"), (33.8, 8.55, 3.8, 0.25, "#b9b2a6"), (33.9, 8.56, 3.6, 0.2, "#efe9df"),
              (34.4, 8.8, 2.6, 0.2, "#b9b2a6")]


def kitten_draw(t, live, p, rects, front, glyphs):
    x, y = p["x"], p["y"] + 0.6
    cat_corner(rects)
    p.update(legs="tuck", left="side", right="none", eyes="happy" if (t // 24) % 3 else "closed")
    kx, ky = x + 7.6, y + 2.45
    kitten(front, kx, ky, 0.08 if (t // 12) % 2 else 0.0, [0, 1, 2, 1][(t // 4) % 4] if t % 48 < 16 else 0)
    paw(front, kx + 0.7 + 3.0 * tri(t, 24), ky - 0.05)
    phase = t % 48
    if phase < 20:
        glyphs.append((kx + 8.0 + phase * 0.06, ky - 1.1 - phase * 0.06, "z", "#6f9be8"))


def kitten_lift(t, base_t, p, rects, front, glyphs):
    x, y = p["x"], p["y"]
    cat_corner(rects)
    p.update(left="side", right="none", eyes="wide" if t < 6 else "closed")
    kx, ky = x + 7.6, y + 2.45
    kitten(front, kx, ky, 0.08 if (t // 8) % 2 else 0.0)
    paw(front, kx + 2.0, ky - 0.05)
    glyphs.append((x + 17.5, 0.6, "shh!", TXT_LILAC))


def kitten_pet(t, base_t, p, rects, front, glyphs):
    """A click wakes the kitten a little: it opens its eyes and purrs, tail swishing."""
    x, y = p["x"], p["y"] + 0.6
    cat_corner(rects)
    p.update(legs="tuck", left="side", right="none", eyes="happy")
    kx, ky = x + 7.6, y + 2.45
    awake = 3 <= t < 22
    kitten(front, kx, ky, 0.08 if t % 4 < 2 else 0.0, [0, 1, 2, 1][(t // 2) % 4], awake, 0.15 if awake else 0.0)
    paw(front, kx + 2.4 + (0.3 if (t // 2) % 2 else 0.0), ky - 0.05)
    if awake:
        for k in range(3):
            if (t + k) % 3:
                front.append((kx + 8.1 + k * 0.3, ky + 0.2 + k * 0.05, 0.17, 0.5 - k * 0.1, KIT_D))
        glyphs.append((kx + 8.2, ky - 3.0, "prr", TXT_PINK))
    float_hearts(glyphs, t, [(kx + 12.8, ky - 0.4), (kx + 14.4, ky + 0.2)], start=5)


HP, HP_D, HP_L, PAD = "#3fa7a0", "#2b7a74", "#86d4cc", "#efe9df"
RADIO, RADIO_D, RADIO_L = "#d0514b", "#9e3632", "#e47a6f"
CABLE = "#7d838c"
SPOKES = [[(-0.3, -0.04, 0.6, 0.08), (-0.08, -0.2, 0.17, 0.4)], [(-0.25, -0.17, 0.5, 0.08), (-0.25, 0.09, 0.5, 0.08)]]


def headphones(out, x, y, lifted=False, beat=0):
    out += [(x + 4.6, y - 1.05, 8.8, 0.42, HP), (x + 4.6, y - 0.68, 8.8, 0.1, HP_D), (x + 5.0, y - 0.97, 3.0, 0.1, HP_L),
            (x + 3.6, y - 0.8, 1.2, 0.5, HP), (x + 13.2, y - 0.8, 1.2, 0.5, HP),
            (x + 2.95, y - 0.45, 0.9, 0.7, HP), (x + 14.15, y - 0.45, 0.9, 0.7, HP)]
    cups = [(x + 2.0, y, False), (x + 15.3, y - 1.4, True) if lifted else (x + 14.5, y, True)]
    for cx, cy, right in cups:
        pad = cx - 0.2 if right else cx + 1.35
        cap = cx + 1.45 if right else cx - 0.4
        out += [(cx, cy + 0.15, 1.5, 1.9, HP_D), (cx + 0.12, cy + 0.25, 1.26, 1.7, HP), (cap, cy + 0.4, 0.45, 1.4, HP_D),
                (pad, cy + 0.25, 0.35, 1.7, PAD), (cx + (0.95 if right else 0.2), cy + 0.4, 0.3, 0.6, HP_L)]
    out.append((x + 15.0 + (0.8 if lifted else 0.0), y + 1.6 - (1.4 if lifted else 0.0), 0.3, 0.14, "#ff6b8b" if beat % 2 else "#7a2f4a"))


def radio(out, t, wobble=0.0, loud=False):
    """A red radio-cassette player: speaker, turning reels, level lights."""
    bx = 22.0 + wobble
    pulse = loud or t % 8 < 2
    out += [(bx + 1.6, 4.75, 5.8, 0.28, FRAME), (bx + 1.6, 4.75, 0.35, 0.85, FRAME), (bx + 7.05, 4.75, 0.35, 0.85, FRAME),
            (bx + 8.2, 3.3, 0.17, 2.3, STEEL_DARK), (bx + 8.08, 3.15, 0.4, 0.2, STEEL),
            (bx, 5.5, 9.0, 3.3, RADIO_D), (bx + 0.12, 5.58, 8.76, 3.1, RADIO), (bx + 0.12, 5.58, 8.76, 0.14, RADIO_L),
            (bx + 0.5, 8.8, 0.9, 0.2, FRAME), (bx + 7.6, 8.8, 0.9, 0.2, FRAME)]
    for k in range(3):
        out.append((bx + 5.2 + k * 0.9, 5.3 + (0.08 if k == 1 else 0), 0.7, 0.22, PAD if k != 1 else STEEL))
    disc(out, bx + 2.5, 7.15, 1.75, "#3a3f46")
    disc(out, bx + 2.5, 7.15, 1.2, "#6b727c" if pulse else "#5b616b")
    disc(out, bx + 2.5, 7.15, 0.5, "#b5bcc6" if pulse else "#9aa1ab")
    out += [(bx + 5.0, 6.0, 3.5, 1.65, "#2b2f36"), (bx + 5.2, 6.15, 3.1, 0.42, PAD), (bx + 5.4, 6.27, 1.6, 0.08, RADIO)]
    for cx in (bx + 5.9, bx + 7.6):
        disc(out, cx, 7.12, 0.45, "#d7d2c8")
        for sx, sy, sw, sh in SPOKES[(t // 4) % 2]:
            out.append((cx + sx, 7.12 + sy, sw, sh, "#3a3f46"))
    for k in range(5):
        level = 4 if loud else 1 + mix((t // 4) * 5 + k) % 4
        out.append((bx + 5.1 + k * 0.66, 8.47 - level * 0.16, 0.45, level * 0.16 - 0.04, (DONE, DONE, GOLD, "#e5484d")[level - 1]))


def cable(rects, x):
    dots(rects, along([(x + 16.3, 5.2), (x + 17.4, 8.6), (x + 19.0, 8.85), (21.0, 8.8), (22.1, 8.2)], 30), CABLE, 0.3, 0.14)


def music_draw(t, live, p, rects, front, glyphs):
    x = p["x"]
    y = p["y"] + (0.15 if t % 8 < 2 else 0.0)
    p.update(y=y, legs="stepA" if (t // 8) % 2 else "stepB", eyes="closed")
    radio(rects, t)
    cable(rects, x)
    headphones(front, x, y, beat=t // 8)
    phase = t % 48
    if phase < 20:
        glyphs.append((x + 1.2 + phase * 0.06, y + 0.1 - phase * 0.11, "♪", HP_D))
    elif 24 <= phase < 44:
        glyphs.append((x + 16.8 + (phase - 24) * 0.1, y + 0.1 - (phase - 24) * 0.11, "♪", TXT_LILAC))


def music_lift(t, base_t, p, rects, front, glyphs):
    x, y = p["x"], p["y"]
    p.update(left="side", right="side", eyes="closed", legs="dangleA" if (t // 4) % 2 else "dangleB")
    radio(rects, t, 0.15 if t % 4 < 2 else -0.15)
    dots(rects, along([(x + 16.3, y + 2.2), (22.1, 7.0)], 30), CABLE, 0.3, 0.14)
    headphones(front, x, y, beat=t // 4)
    glyphs.append((x + 20, 0.3, "my jam!", TXT_LILAC))


BURST = [(1.0, -0.15), (0.9, -0.55), (0.55, -0.9), (0.15, -1.0), (1.0, 0.3), (0.7, -0.35), (0.35, -0.7), (0.8, 0.1)]


def music_pet(t, base_t, p, rects, front, glyphs):
    """A click: he lifts one ear cup and the music bursts out in notes and sound waves."""
    x, y = p["x"], p["y"]
    lifted = 2 <= t < 18
    p.update(right="up" if lifted else "side", eyes="wide" if t < 9 else "happy", mouth_o=2 <= t < 8)
    radio(rects, t, loud=lifted)
    cable(rects, x)
    headphones(front, x, y, lifted, t // 4)
    ex, ey = x + 16.0, y + 0.4
    for i, (dx, dy) in enumerate(BURST):
        age = t - 2 - i
        if 0 <= age < 10:
            gx, gy = ex + dx * age * 0.9, ey + dy * age * 0.35
            if 0 <= gx <= 38.5 and 0 <= gy <= 8:
                glyphs.append((gx, gy, "♫" if i % 2 else "♪", TXT_LILAC if i % 3 else HP_D))
    if lifted:
        for k in range(3):
            r = 1.0 + ((t * 0.5 + k * 1.0) % 3.0)
            front += [(ex + r, ey + 0.5 - r * 0.3, 0.17, r * 0.6, HP_D), (ex + r - 0.17, ey + 0.5 - r * 0.32, 0.17, 0.1, HP_D),
                      (ex + r - 0.17, ey + 0.5 + r * 0.3 - 0.1, 0.17, 0.1, HP_D)]
    float_hearts(glyphs, t, [(x + 17.5, 3.4)], start=16)


PUZ_CYCLE = 64
NC, NR = 20, 9
BOARD_TOP, BOARD_BOTTOM = 4.4, 8.8
TOP_X, BOTTOM_X = (22.4, 36.4), (20.6, 38.2)
EMPTY, EMPTY_SEAM = "#3c4658", "#55607a"
H_TAB = [[1, -1, 1], [-1, 1, -1], [1, 1, -1], [-1, -1, 1]]
V_TAB = [[1, -1], [-1, 1], [1, 1], [-1, 1], [1, -1]]
PUZ_BOX, PUZ_BOX_L = "#3d6bb3", "#6b93d6"
TREE_ROWS = {1: (5, 5), 2: (4, 6), 3: (4, 6), 4: (3, 7), 5: (3, 7), 6: (2, 8)}
TREE_BAUBLES = {(5, 0): GOLD, (4, 3): "#e5484d", (6, 4): GOLD, (4, 5): "#5aa9ff", (7, 6): "#e5484d", (5, 6): GOLD}
SKY_STARS = [(1, 1), (9, 0), (10, 2), (19, 4), (8, 4), (13, 0)]
PLACED = {(i, j) for j in range(3) for i in range(5)} - {(1, 1)}


def picture(c, r):
    """The puzzle's picture: a snowy night, a decorated tree, a cottage with a lit window, the moon."""
    if (c, r) in TREE_BAUBLES:
        return TREE_BAUBLES[(c, r)]
    if r in TREE_ROWS and TREE_ROWS[r][0] <= c <= TREE_ROWS[r][1]:
        return PINE if c <= 5 else PINE_DARK
    if (c, r) == (5, 7):
        return TRUNK
    if (c, r) == (12, 5):
        return "#ffd54a"
    if (c, r) == (14, 6):
        return "#5a2f22"
    if 11 <= c <= 14 and 5 <= r <= 6:
        return "#b8343f"
    if (r == 3 and 12 <= c <= 13) or (r == 4 and 11 <= c <= 14):
        return "#f4f7fb"
    if (c, r) == (14, 2):
        return "#6b3a30"
    if r >= 7:
        return "#eef3f9" if (c + r) % 4 else "#d3deea"
    if ((c - 16.8) / 1.4) ** 2 + ((r - 1.4) / 1.1) ** 2 <= 1:
        return "#f6e7b0"
    if (c, r) in SKY_STARS:
        return "#ffe08a"
    return "#2a4a7e" if r < 3 else "#36609a"


def owner(c, r):
    i, j = c // 4, r // 3
    cc, rr = c % 4, r % 3
    if cc == 0 and i > 0 and rr == 1 and H_TAB[i - 1][j] > 0:
        return i - 1, j
    if cc == 3 and i < 4 and rr == 1 and H_TAB[i][j] < 0:
        return i + 1, j
    if rr == 0 and j > 0 and cc == 2 and V_TAB[i][j - 1] > 0:
        return i, j - 1
    if rr == 2 and j < 2 and cc == 2 and V_TAB[i][j] < 0:
        return i, j + 1
    return i, j


def cell_box(c, r):
    v = (r + 0.5) / NR
    left, right = lerp(TOP_X[0], BOTTOM_X[0], v), lerp(TOP_X[1], BOTTOM_X[1], v)
    y0 = BOARD_TOP + r * (BOARD_BOTTOM - BOARD_TOP) / NR
    return lerp(left, right, c / NC), y0, lerp(left, right, (c + 1) / NC), y0 + (BOARD_BOTTOM - BOARD_TOP) / NR


def board(rects):
    """The nearly finished puzzle in a wooden tray on the floor, one piece's slot still empty."""
    rh = (BOARD_BOTTOM - BOARD_TOP) / NR
    rects.append((TOP_X[0] - 0.4, BOARD_TOP - 0.25, TOP_X[1] - TOP_X[0] + 0.8, 0.25, WOOD))
    for r in range(NR):
        v0, v1 = r / NR, (r + 1) / NR
        y0 = BOARD_TOP + r * rh
        rects += [(lerp(TOP_X[0], BOTTOM_X[0], v0) - 0.4 - 0.15 * v1, y0, 0.45, rh + 0.01, WOOD),
                  (lerp(TOP_X[1], BOTTOM_X[1], v0) - 0.05 + 0.15 * v1, y0, 0.45, rh + 0.01, WOOD)]
        cells = [picture(c, r) if owner(c, r) in PLACED else EMPTY for c in range(NC)]
        c = 0
        while c < NC:
            end = c + 1
            while end < NC and cells[end] == cells[c]:
                end += 1
            x0, ya, _, yb = cell_box(c, r)
            rects.append((x0, ya, cell_box(end - 1, r)[2] - x0 + 0.01, yb - ya + 0.01, cells[c]))
            c = end
        run = None
        for c in range(NC):
            here = owner(c, r)
            x0, ya, x1, yb = cell_box(c, r)
            seam = darker(cells[c]) if here in PLACED else EMPTY_SEAM
            if c < NC - 1 and owner(c + 1, r) != here:
                rects.append((x1 - 0.1, ya, 0.17, yb - ya + 0.01, seam))
            below = r < NR - 1 and owner(c, r + 1) != here
            if below and run and run[2] == seam:
                run[1] = x1
                continue
            if run:
                rects.append((run[0], y0 + rh - 0.05, run[1] - run[0] + 0.01, 0.08, run[2]))
                run = None
            if below:
                run = [x0, x1, seam]
        if run:
            rects.append((run[0], y0 + rh - 0.05, run[1] - run[0] + 0.01, 0.08, run[2]))
    rects.append((BOTTOM_X[0] - 0.55, BOARD_BOTTOM, BOTTOM_X[1] - BOTTOM_X[0] + 1.1, 0.2, WOOD_DARK))


def held_piece(out, cx, cy, turn, s=1.35):
    """The last piece, a bit of the tree with a red bauble, turned a quarter at a time."""
    kx, ky, kw, kh = [(-0.15, -0.42, 0.3, 0.2), (0.62, -0.1, 0.22, 0.2), (-0.15, 0.24, 0.3, 0.2), (-0.84, -0.1, 0.22, 0.2)][turn % 4]
    bx = (0.1, 0.1, -0.3, -0.3)[turn % 4]
    out += [(cx - 0.7 * s, cy - 0.3 * s, 1.4 * s, 0.6 * s, "#efe9df"),
            (cx + (kx - 0.08) * s, cy + (ky - 0.06) * s, (kw + 0.16) * s, (kh + 0.12) * s, "#efe9df"),
            (cx - 0.6 * s, cy - 0.24 * s, 1.2 * s, 0.48 * s, PINE), (cx + kx * s, cy + ky * s, kw * s, kh * s, PINE),
            (cx - 0.6 * s, cy + 0.16 * s, 1.2 * s, 0.08 * s, PINE_DARK), (cx + bx * s, cy - 0.12 * s, 0.25 * s, 0.2 * s, "#e5484d")]


def puzzle_box(rects):
    rects += [(16.7, 7.25, 3.4, 0.35, "#232833"), (17.0, 7.15, 0.6, 0.2, "#e5484d"), (17.9, 7.1, 0.6, 0.25, PINE),
              (18.8, 7.17, 0.6, 0.2, GOLD), (16.6, 7.55, 3.6, 1.45, PUZ_BOX), (16.6, 7.55, 3.6, 0.12, PUZ_BOX_L),
              (17.0, 7.85, 1.6, 0.85, "#eef3f9"), (17.5, 7.95, 0.6, 0.6, PINE), (17.72, 7.85, 0.17, 0.12, GOLD),
              (18.9, 7.95, 0.9, 0.12, PUZ_BOX_L), (18.9, 8.2, 0.7, 0.12, PUZ_BOX_L)]


def puzzle_draw(t, live, p, rects, front, glyphs):
    x, y = p["x"], p["y"] + 0.6
    puzzle_box(rects)
    board(rects)
    p.update(legs="tuck", right="out", eyes="up" if 28 <= t < 42 else "right", blink=t in (12, 54))
    held_piece(front, x + 18.4, y + 1.05 + (0.08 if (t // 4) % 2 else 0.0), t // 8)


def puzzle_lift(t, base_t, p, rects, front, glyphs):
    x, y = p["x"], p["y"]
    puzzle_box(rects)
    board(rects)
    p.update(right="out", eyes="wide" if t < 6 else "squint")
    held_piece(front, x + 18.4 + (0.15 if (t // 3) % 2 else 0), y + 1.05, t // 3)
    glyphs.append((x + 20, 0.3, "one more!", TXT_BLUE))


def puzzle_pet(t, base_t, p, rects, front, glyphs):
    """A click brings the picture to life: snow falls over it, its stars twinkle and he gazes."""
    x, y = p["x"], p["y"] + 0.6
    puzzle_box(rects)
    board(rects)
    p.update(legs="tuck", right="out", eyes="big" if t < 18 else "happy", glint="#ffe08a", mouth_o=4 <= t < 14)
    held_piece(front, x + 18.4, y + 1.05, 0)
    for f in range(12):
        fy = BOARD_TOP + 0.1 + ((mix(f * 13 + 5) % 400) / 100 + t * 0.16 * (1 + f % 2)) % 4.2
        v = (fy - BOARD_TOP) / (BOARD_BOTTOM - BOARD_TOP)
        left, right = lerp(TOP_X[0], BOTTOM_X[0], v), lerp(TOP_X[1], BOTTOM_X[1], v)
        fx = lerp(left + 0.3, right - 0.6, (mix(f * 29 + 1) % 100) / 100) + (0.2 if (t + f) % 6 < 3 else 0)
        rects.append((fx, fy, 0.34, 0.16, SNOW))
    for i, cell in enumerate(SKY_STARS + [(12, 5)]):
        if (t + i * 3) % 6 < 3 and owner(*cell) in PLACED:
            x0, y0, x1, y1 = cell_box(*cell)
            rects.append((x0, y0, x1 - x0, y1 - y0, "#fffbe6"))
    for i, (gx, gy) in enumerate([(23.2, 3.0), (33.6, 3.2), (28.4, 2.6)]):
        if (t + i * 4) % 8 < 4:
            glyphs.append((gx, gy, "✦", TXT_GOLD))
    float_hearts(glyphs, t, [(x + 17, 3.4)], start=14)


SCENES = [
    {"key": "cozy_knit", "label": "Knitting a striped scarf", "group": "Cozy", "cycle": 96,
     "draw": knit_draw, "lift": knit_lift, "pet": knit_pet},
    {"key": "cozy_window", "label": "Watching the snow from the window", "group": "Cozy", "cycle": WIN_CYCLE,
     "draw": window_draw, "lift": window_lift, "pet": window_pet},
    {"key": "cozy_bake", "label": "Cookies warm from the oven", "group": "Cozy", "cycle": 64,
     "draw": bake_draw, "lift": bake_lift, "pet": bake_pet},
    {"key": "cozy_letter", "label": "Writing to Santa by candlelight", "group": "Cozy", "cycle": LETTER_CYCLE,
     "draw": letter_draw, "lift": letter_lift, "pet": letter_pet},
    {"key": "cozy_present", "label": "Shaking a wrapped present", "group": "Cozy", "cycle": GIFT_CYCLE,
     "draw": gift_draw, "lift": gift_lift, "pet": gift_pet},
    {"key": "cozy_kitten", "label": "A kitten asleep on his lap", "group": "Cozy", "cycle": 96,
     "draw": kitten_draw, "lift": kitten_lift, "pet": kitten_pet},
    {"key": "cozy_music", "label": "Listening to music", "group": "Cozy", "cycle": 96,
     "draw": music_draw, "lift": music_lift, "pet": music_pet},
    {"key": "cozy_puzzle", "label": "Doing a jigsaw puzzle", "group": "Cozy", "cycle": PUZ_CYCLE,
     "draw": puzzle_draw, "lift": puzzle_lift, "pet": puzzle_pet},
]
