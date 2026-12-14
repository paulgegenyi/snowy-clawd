"""Eight cozy scenes for Clawd: knitting a striped scarf, watching the snow from a
frosty window, baking gingerbread, writing to Santa, wrapping a present, a kitten
asleep on his lap, music on big headphones and a jigsaw puzzle."""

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


def rope(out, points, colour, w=0.42, h=0.1):
    """A thin yarn, string or cable through the points."""
    for a, b in zip(points, points[1:]):
        steps = max(1, round(max(abs(b[0] - a[0]) / (w * 0.8), abs(b[1] - a[1]) / (h * 0.8))))
        for i in range(steps):
            k = i / steps
            out.append((lerp(a[0], b[0], k) - w / 2, lerp(a[1], b[1], k) - h / 2, w, h, colour))


def slope(out, x0, y0, x1, y1, colour, h=0.16):
    """A long, nearly level line drawn as a few steps."""
    n = max(1, round(abs(y1 - y0) / (h * 0.8)))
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


HEART_ROWS = [".#.#.", "#####", ".###.", "..#.."]


def paw(front, px, py):
    """One of his paws resting on something in front of him, edged so it shows against his body."""
    front += [(px - 0.12, py - 0.1, 1.54, 0.72, BODY_SHADE), (px, py, 1.3, 0.55, BODY), (px + 0.4, py + 0.47, 0.17, 0.08, BODY_SHADE),
              (px + 0.8, py + 0.47, 0.17, 0.08, BODY_SHADE)]


YARNS = [("#c8414b", "#9e2f38"), ("#efe9df", "#c9bca5"), ("#2f8f4e", "#226b3a")]
STRAND = ["#c8414b", "#cdbfa6", "#2f8f4e"]
STRIPES = [0, 0, 0, 0, 1, 1, 2, 2, 2, 2, 1, 1]
ROW = 0.16
SCARF_X, SCARF_W = 7.7, 4.6
BALLS = [(20.9, 8.38), (23.6, 8.38), (26.2, 8.38)]
WICKER, WICKER_D, WICKER_L = "#b9854e", "#8a5a30", "#d8a66c"


def knit_rows(t):
    if t < 76:
        return 3 + t * 30 // 76
    if t < 86:
        return 33
    if t < 98:
        return 0
    return 1 + (t - 98) // 3


def scarf(out, n, top, floor=9.0):
    """The scarf on the needles: newest row on top, the rest hanging down and along the floor."""
    hang = int((floor - 0.05 - top) / ROW)
    for r in range(n):
        main, dark = YARNS[STRIPES[(n - 1 - r) % 12]]
        if r < hang:
            y = top + r * ROW
            out.append((SCARF_X, y, SCARF_W, ROW + 0.01, main))
            if r % 2 == 0:
                for j in range(7):
                    out.append((SCARF_X + 0.2 + j * 0.62 + (0.31 if r % 4 else 0), y + 0.04, 0.17, 0.08, dark))
        else:
            c = r - hang
            out += [(SCARF_X + SCARF_W + c * 0.34, floor - 0.6, 0.35, 0.6, main),
                    (SCARF_X + SCARF_W + c * 0.34 + 0.1, floor - 0.42 + (0.2 if c % 2 else 0), 0.17, 0.08, dark)]
    if n:
        main = YARNS[STRIPES[0]][0]
        if n <= hang:
            y = top + n * ROW
            for j in range(6):
                out.append((SCARF_X + 0.25 + j * 0.8, y, 0.17, min(0.3, floor - y), main))
        else:
            xe = SCARF_X + SCARF_W + (n - hang) * 0.34
            for j in range(4):
                out.append((xe, floor - 0.55 + j * 0.15, 0.45, 0.08, main))


def needles(out, x, y, t, colour):
    """Two knitting needles from his paws, their tips crossing over the knitting and clicking."""
    ly = y + 2.6
    up = (t // 2) % 2
    for paw, tip, raised in ((x + 0.6, x + 11.4, up), (x + 17.4, x + 6.6, 1 - up)):
        ty = ly - 1.0 - 0.3 * raised
        slope(out, paw, ly + 0.09, tip, ty + 0.09, STEEL_DARK, 0.17)
        slope(out, paw, ly, tip, ty, STEEL, 0.17)
        disc(out, paw, ly + 0.03, 0.5, GOLD_DARK)
        disc(out, paw - 0.05, ly, 0.36, GOLD)
    for j in range(8):
        out.append((SCARF_X + 0.15 + j * 0.56, y + 2.02, 0.3, 0.3, colour))


def yarn_ball(out, cx, cy, i, spin=0, r=1.25):
    main, dark = YARNS[i]
    disc(out, cx, cy, r, dark)
    disc(out, cx - 0.06, cy - 0.04, r - 0.22, main)
    for j in range(3):
        o = ((spin * 0.12 + j * 0.33) % 1.0) - 0.5
        sx = cx + o * r * 1.1
        out += [(sx - 0.5, cy + 0.2, 0.3, 0.08, dark), (sx - 0.22, cy + 0.08, 0.3, 0.08, dark),
                (sx + 0.06, cy - 0.04, 0.3, 0.08, dark), (sx + 0.34, cy - 0.16, 0.3, 0.08, dark)]
    out += [(cx - 0.75, cy - 0.3, 0.17, 0.08, dark), (cx + 0.55, cy + 0.22, 0.17, 0.08, dark),
            (cx - 0.55 * r, cy - 0.3 * r, 0.34, 0.08, "#fff8ef")]


def basket(out):
    """A wicker basket, a finished scarf heaped in it and one end hanging over the rim."""
    for fx, fy, n in ((28.0, 6.32, 12), (28.6, 5.92, 9)):
        for k in range(n):
            out.append((fx + k * 0.45, fy, 0.45, 0.42, YARNS[STRIPES[(k * 2) % 12]][0]))
        out.append((fx, fy + 0.34, n * 0.45, 0.08, WICKER_D))
    out.append((27.6, 7.0, 6.2, 2.0, WICKER))
    for row in range(4):
        for col in range(9):
            out.append((27.72 + col * 0.68 + (0.34 if row % 2 else 0), 7.14 + row * 0.47, 0.34, 0.22, WICKER_D))
    out += [(27.3, 6.72, 6.8, 0.36, WICKER_L), (27.3, 7.04, 6.8, 0.1, WICKER_D), (27.8, 8.85, 5.8, 0.15, WICKER_D)]
    for r in range(9):
        out.append((31, 6.55 + r * 0.17, 1.3, 0.18, YARNS[STRIPES[(r + 3) % 12]][0]))
    for j in range(4):
        out.append((31.08 + j * 0.34, 8.08, 0.17, 0.3, YARNS[0][0]))


def bundle(out, bx, by):
    """A finished scarf, folded up."""
    for k, i in enumerate((0, 1, 2, 1)):
        out.append((bx + k * 0.5, by, 0.5, 0.85, YARNS[i][0]))
    for j in range(3):
        out += [(bx - 0.35, by + 0.1 + j * 0.25, 0.35, 0.08, YARNS[0][0]),
                (bx + 2.0, by + 0.1 + j * 0.25, 0.35, 0.08, YARNS[0][0])]


def knit_balls(rects, n, live, working, skip=None):
    active = STRIPES[(n - 1) % 12] if n else 0
    for i, (bx, by) in enumerate(BALLS):
        if i == skip:
            continue
        wob = (0.12 if (live // 2) % 2 else -0.12) if working and i == active else 0
        yarn_ball(rects, bx + wob, by, i, live if working and i == active else 0)
    return active


def knit_draw(t, live, p, rects, front, glyphs):
    x, y = p["x"], p["y"] + 0.6
    n = knit_rows(t)
    p.update(legs="tuck", left="hold", right="hold", eyes="right" if 30 <= t < 40 else "open",
             blink=t % 34 == 33)
    fly = (t - 86) / 12 if 86 <= t < 98 else None
    if fly is not None and fly >= 0.7:
        bundle(rects, *arc(x + 6.8, y + 3.3, 29.4, 6.4, fly, 4.2))
    basket(rects)
    working = n > 0 and (t < 76 or t >= 98)
    active = knit_balls(rects, n, live, working)
    if n:
        bx, by = BALLS[active]
        rope(front, sag(bx, by - 0.4, x + 10.3, y + 2.05, 0.7, 14), STRAND[active])
    scarf(front, n, y + 2.25)
    needles(front, x, y, t if working else 0, YARNS[STRIPES[(n - 1) % 12]][0] if n else YARNS[0][0])
    if 76 <= t < 86:
        p["eyes"] = "happy"
        for i, (gx, gy) in enumerate([(x + 12.6, 7.4), (x + 17.0, 4.2), (x + 15.6, 1.6)]):
            if (t + i * 2) % 6 < 4:
                glyphs.append((gx, gy, "✦", TXT_GOLD))
    if fly is not None:
        p["eyes"] = "right"
        if fly < 0.7:
            bundle(front, *arc(x + 6.8, y + 3.3, 29.4, 6.4, fly, 4.2))


def knit_lift(t, base_t, p, rects, front, glyphs):
    x, y = p["x"], p["y"]
    n = max(3, knit_rows(base_t))
    active = STRIPES[(n - 1) % 12] if n else 0
    basket(rects)
    knit_balls(rects, n, 0, False, skip=active)
    bx, by = BALLS[active]
    by -= 0.35 if (t // 3) % 2 else 0
    yarn_ball(rects, bx, by, active, t)
    p.update(left="hold", right="hold", eyes="wide" if t < 6 else "squint")
    if n:
        rope(front, sag(bx, by - 0.4, x + 10.3, y + 2.05, 0.15, 14), STRAND[active])
    scarf(front, n, y + 2.25)
    needles(front, x, y, 0, YARNS[active][0])
    glyphs.append((x + 20, 0.3, "my scarf!", TXT_RED))


def knit_pet(t, base_t, p, rects, front, glyphs):
    """A click sets him speed-knitting: the needles blur, rows shoot out, sparks fly."""
    x, y = p["x"], p["y"] + 0.6
    fast = t < 18
    n = min(40, max(3, knit_rows(base_t)) + min(t, 18) // 2)
    active = STRIPES[(n - 1) % 12]
    p.update(legs="tuck", left="hold", right="hold", eyes="squint" if fast else "happy", squish=fast and t % 2 == 0)
    basket(rects)
    knit_balls(rects, n, t * 3, fast)
    bx, by = BALLS[active]
    rope(front, sag(bx, by - 0.4, x + 10.3, y + 2.05, 0.3 if fast else 0.7, 14), STRAND[active])
    scarf(front, n, y + 2.25)
    needles(front, x, y, t * 2 if fast else 0, YARNS[active][0])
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
CURTAIN, CURTAIN_D, CURTAIN_L = "#2f6b4f", "#224f3a", "#45886a"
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
        rects.append((sx, sy, 0.17, 0.08, "#fff4c2"))
        if (live + i * 7) % 23 < 3:
            rects += [(sx - 0.17, sy, 0.5, 0.08, "#fff4c2"), (sx, sy - 0.08, 0.17, 0.24, "#fff4c2")]
    disc(rects, 34.4, 1.75, 0.75, "#f6e7b0")
    disc(rects, 34.75, 1.66, 0.62, SKY_BANDS[0])
    for i in range(3):
        phase = (live + i * 9) % 27
        rects.append((33.4 + phase * 0.045 + (0.12 if (phase // 4) % 2 else 0), 3.85 - phase * 0.07,
                      0.5 - phase * 0.008, 0.22, "#8e9cb0"))
    rects += [(33.3, 3.95, 0.38, 0.5, "#6b3a30"), (33.24, 3.9, 0.5, 0.1, FLAKE),
              (31.6, 4.55, 2.5, 0.75, "#8f3a33"), (31.95, 4.68, 0.6, 0.32, "#ffd54a"),
              (32.21, 4.68, 0.08, 0.32, "#8f3a33"), (33.25, 4.75, 0.45, 0.55, "#4a2a22"),
              (31.35, 4.42, 3.0, 0.2, FLAKE), (31.7, 4.25, 2.3, 0.2, FLAKE), (32.05, 4.08, 1.6, 0.2, FLAKE)]
    for i in range(6):
        w = 0.5 + i * 0.4
        ty = 3.85 + i * 0.19
        rects += [(24.8 - w / 2, ty, w, 0.22, "#1f5a37"), (24.8 - w / 2, ty + 0.13, 0.3, 0.08, FLAKE),
                  (24.8 + w / 2 - 0.3, ty + 0.13, 0.3, 0.08, FLAKE)]
    for k in range(28):
        hx = x0 + k * 0.5
        g = hill(hx + 0.25)
        rects += [(hx, g, 0.5, y1 - g, SNOWBANK), (hx, g, 0.5, 0.12, FLAKE)]
    for f in range(18):
        speed = 1 + f % 2
        fx = x0 + 0.1 + (mix(f * 31 + 7) % 1300) / 100 + 0.3 * tri(t + f * 5, 24)
        fy = y0 + ((mix(f * 17 + 3) % 515) / 100 + t * speed * 5.15 / WIN_CYCLE) % 5.15
        if fy < hill(fx) - 0.15:
            big = f % 3 == 0
            rects.append((fx, fy, 0.5 if big else 0.34, 0.23 if big else 0.16, FLAKE))
    if star is not None:
        shooting_star(rects, star)
    for (a, b, c, d) in PANES:
        for k in range(3):
            h = 0.42 - k * 0.13
            rects += [(a + k * 0.34, c, 0.34, h * 0.7, FROST), (b - (k + 1) * 0.34, c, 0.34, h * 0.7, FROST),
                      (a + k * 0.34, d - h, 0.34, h, FROST), (b - (k + 1) * 0.34, d - h, 0.34, h, FROST)]
        rects += [(a + 0.32, c + 0.1, 0.17, 0.08, FROST_D), (b - 0.5, d - 0.25, 0.17, 0.08, FROST_D),
                  (a + 0.15, d - 0.2, 0.17, 0.08, FROST_D)]
    rects += [(28.75, y0, 0.5, y1 - y0, WOOD), (x0, 3.5, x1 - x0, 0.25, WOOD), (29.17, y0, 0.08, y1 - y0, WOOD_DARK),
              (x0, 3.67, x1 - x0, 0.08, WOOD_DARK), (x0, y0, x1 - x0, 0.08, WOOD_DARK),
              (20.9, 6.5, 16.2, 0.32, WOOD_TOP), (21.2, 6.82, 15.6, 0.16, WOOD_DARK)]
    for side in (-1, 1):
        for i in range(17):
            cy = 0.42 + i * 0.44
            w = 2.8 - (cy - 0.42) / 3.9 * 1.55 if cy < 4.32 else 1.25 + (cy - 4.32) / 3.4 * 1.0
            cx = 19.6 if side < 0 else 38.4 - w
            rects += [(cx, cy, w, 0.45, CURTAIN), (cx + w * 0.3, cy, 0.17, 0.45, CURTAIN_D), (cx + w * 0.62, cy, 0.17, 0.45, CURTAIN_L)]
        tx = 19.5 if side < 0 else 37.05
        rects += [(tx, 4.18, 1.45, 0.3, TIE), (tx + (1.15 if side < 0 else 0.0), 4.45, 0.3, 0.55, TIE),
                  (tx + (1.1 if side < 0 else -0.05), 4.95, 0.4, 0.15, GOLD_DARK)]
    rects += [(19.2, 0.22, 19.6, 0.2, WOOD_DARK), (19.0, 0.12, 0.4, 0.4, TIE), (38.6, 0.12, 0.4, 0.4, TIE)]
    for k in range(4):
        rects += [(19.8 + k * 0.7, 0.3, 0.3, 0.22, TIE), (36.1 + k * 0.7, 0.3, 0.3, 0.22, TIE)]


def shawl(front, x, y, rise=0.0):
    """A blue knitted blanket round him like a hood, cream trim and a pom-pom, his paws holding it."""
    h = y - 0.85 - rise
    front += [(x + 8.15, h - 0.55, 1.7, 0.65, "#b9ab92"), (x + 8.3, h - 0.48, 1.4, 0.5, KNIT_TRIM), (x + 3.6, h, 10.8, 0.5, KNIT), (x + 2.4, h + 0.4, 13.2, 0.85, KNIT),
              (x + 1.6, h + 1.1, 2.3, 2.6, KNIT), (x + 14.1, h + 1.1, 2.3, 2.6, KNIT),
              (x + 3.75, y + 0.26 - rise, 10.5, 0.14, KNIT_TRIM), (x + 3.75, y + 0.26 - rise, 0.17, 2.1, KNIT_TRIM),
              (x + 14.08, y + 0.26 - rise, 0.17, 2.1, KNIT_TRIM)]
    for top, bottom, inset in ((y + 2.15 - rise, y + 3.05, 1.2), (y + 3.0, y + 4.0, 0.8), (y + 3.95, y + 4.9, 0.5)):
        front.append((x + inset, top, 18 - 2 * inset, bottom - top, KNIT))
    for k in range(16):
        front.append((x + 0.9 + k * 1.02, y + 3.25 + (0.16 if k % 2 else 0), 0.68, 0.16, KNIT_TRIM))
    for k in range(6):
        front += [(x + 2.2 + k * 2.6, y + 4.25, 0.34, 0.16, KNIT_TRIM), (x + 3.5 + k * 2.2, h + 0.7, 0.34, 0.16, KNIT_TRIM)]
    front += [(x + 9.0, y + 2.2 - rise, 0.17, 2.6 + rise, KNIT_D), (x + 0.5, y + 4.72, 17, 0.18, KNIT_TRIM)]
    for k in range(17):
        front.append((x + 0.75 + k * 1.0, y + 4.72, 0.17, 0.18, KNIT_D))
    front += [(x + 7.7, y + 2.35 - rise, 0.9, 0.55, BODY), (x + 9.8, y + 2.35 - rise, 0.9, 0.55, BODY)]


def window_draw(t, live, p, rects, front, glyphs):
    window(rects, t, live)
    x, y = p["x"], p["y"] + 0.6
    eyes = "up" if 30 <= t < 40 else "happy" if 60 <= t < 72 else "right"
    p.update(legs="tuck", left="none", right="none", eyes=eyes, blink=t in (20, 52, 85))
    shawl(front, x, y, 0.12 if (live // 14) % 2 else 0.0)


def window_lift(t, base_t, p, rects, front, glyphs):
    window(rects, base_t, base_t + t)
    x, y = p["x"], p["y"]
    p.update(left="none", right="none", eyes="wide" if t < 6 else "right")
    shawl(front, x, y, 0.12 if (t // 3) % 2 else 0.0)
    glyphs.append((x + 4, 0.2, "the snow!", TXT_BLUE))


def window_pet(t, base_t, p, rects, front, glyphs):
    window(rects, base_t, base_t + t, star=(t - 1) / 9 if 1 <= t < 12 else None)
    x, y = p["x"], p["y"] + 0.6
    p.update(legs="tuck", left="none", right="none", glint="#fff6c8",
             eyes="big" if t < 11 else "closed" if t < 19 else "happy")
    shawl(front, x, y, 0.12 if 11 <= t < 19 else 0.0)
    if 9 <= t < 14:
        glyphs.append((34.6, 2.3, "✦", TXT_GOLD))
    float_hearts(glyphs, t, [(x + 17.6, 3.4)], start=17)


GINGER = ["..###..", ".#####.", ".#####.", "..###..", "#######", "#######", ".#####.", ".##.##.", "##...##"]
GINGER_BITES = [GINGER,
                ["..#....", ".##....", ".###...", "..###..", "#######", "#######", ".#####.", ".##.##.", "##...##"],
                [".......", ".......", ".......", ".......", "####...", "#####..", ".####..", ".##.##.", "##...##"]]
DOUGH, DOUGH_D = "#ecca92", "#c99a5b"
RAW, RAW_D = "#e8c084", "#b98a52"
GOLDEN, GOLDEN_D = "#cf8a45", "#9a5f2a"
BAKED, BAKED_D = "#a65a2c", "#6e3519"
ICING = "#ffffff"
PIN, PIN_L, PIN_D = "#c27f43", "#dea066", "#8f5a2c"
OVEN, OVEN_D, OVEN_EDGE = "#e9dcc3", "#d2c19f", "#6b5f52"
HAT_WHITE, HAT_SHADE, HAT_EDGE = "#fbf8f2", "#ddd5c7", "#bcb3a4"
FLOUR, FLOUR_EDGE = "#efe8da", "#c4baa8"
CUT_AT = (21.9, 5.3)
RACK_AT = (34.53, 5.82)
REST_AT = (26.3, 5.0)
HOP_AT = (28.9, 5.1)


def gingerbread(out, x, y, stage=3, bites=0, iced=False):
    """A gingerbread man: stage 0 cut in the dough, 1 raw, 2 golden, 3 baked."""
    rows = outline_of(GINGER_BITES[bites]) if bites < 3 else []
    fill, edge = [(DOUGH, RAW_D), (RAW, RAW_D), (GOLDEN, GOLDEN_D), (BAKED, BAKED_D)][stage]
    sprite(out, x, y, rows, {"#": fill, "e": edge})
    if iced and bites < 2:
        dot = (1 / 6, 1 / 13)
        if bites == 0:
            out += [(x + 2 * PX + 0.1, y + PY + 0.08, *dot, ICING), (x + 4 * PX + 0.07, y + PY + 0.08, *dot, ICING),
                    (x + 3 * PX + 0.08, y + 2 * PY + 0.08, *dot, ICING)]
        out += [(x + 3 * PX + 0.08, y + 4 * PY + 0.08, *dot, "#e5484d"), (x + 3 * PX + 0.08, y + 5 * PY + 0.08, *dot, "#3fbf6a"),
                (x + 0.08, y + 4 * PY + 0.04, 1 / 6, PY, ICING), (x + 0.2, y + 8 * PY + 0.04, 0.34, 1 / 13, ICING)]
        if bites == 0:
            out.append((x + 6 * PX + 0.08, y + 4 * PY + 0.04, 1 / 6, PY, ICING))
        out.append((x + 5 * PX + 0.1, y + 8 * PY + 0.04, 0.34, 1 / 13, ICING))


def cutter(out, x, y):
    sprite(out, x, y + 0.06, outline_of(GINGER), {"e": STEEL_DARK})
    sprite(out, x, y, outline_of(GINGER), {"e": STEEL})


def rolling_pin(out, px, py):
    out += [(px - 0.75, py + 0.11, 0.8, 0.22, WOOD_DARK), (px + 4.35, py + 0.11, 0.8, 0.22, WOOD_DARK),
            (px, py, 4.4, 0.44, PIN), (px, py, 4.4, 0.1, PIN_L), (px, py + 0.34, 4.4, 0.1, PIN_D)]


def chef_hat(out, x, y):
    out += [(x + 3.7, y - 2.1, 10.6, 2.12, HAT_EDGE), (x + 4.3, y - 2.5, 3.0, 0.5, HAT_EDGE), (x + 7.5, y - 2.66, 3.0, 0.6, HAT_EDGE),
            (x + 10.7, y - 2.5, 3.0, 0.5, HAT_EDGE),
            (x + 4.4, y - 2.42, 2.8, 0.45, HAT_WHITE), (x + 7.6, y - 2.58, 2.8, 0.6, HAT_WHITE), (x + 10.8, y - 2.42, 2.8, 0.45, HAT_WHITE),
            (x + 3.8, y - 2.0, 10.4, 1.25, HAT_WHITE), (x + 6.9, y - 2.0, 0.17, 1.1, HAT_SHADE), (x + 10.5, y - 2.1, 0.17, 1.2, HAT_SHADE),
            (x + 4.4, y - 0.75, 9.2, 0.75, HAT_WHITE), (x + 4.4, y - 0.75, 9.2, 0.1, HAT_SHADE), (x + 4.4, y - 0.15, 9.2, 0.15, HAT_SHADE)]


def oven(out, glowing, flicker, timer, door_open, man_stage=None):
    """A cream oven: knobs, a timer light, a glass door that glows while it bakes."""
    out += [(37.55, 2.45, 0.6, 0.6, STEEL_DARK), (37.62, 2.45, 0.46, 0.55, STEEL),
            (32.0, 3.0, 7.4, 5.75, OVEN_EDGE), (32.15, 3.12, 7.1, 5.5, OVEN), (32.15, 3.12, 7.1, 0.95, OVEN_D),
            (35.2, 3.3, 2.0, 0.55, "#3d3532"), (35.9, 3.42, 0.6, 0.2, FLAME_ORANGE if glowing else "#7a6a5a"),
            (38.05, 3.4, 0.55, 0.32, DONE if timer else "#8a3a30"),
            (32.4, 8.75, 0.7, 0.25, "#3d3532"), (38.3, 8.75, 0.7, 0.25, "#3d3532")]
    for kx in (32.6, 33.8):
        out += [(kx, 3.32, 0.8, 0.52, "#3d3532"), (kx + 0.3, 3.32, 0.2, 0.28, STEEL)]
    if door_open:
        out += [(32.5, 4.3, 6.4, 4.2, "#2a1d18"), (32.75, 4.5, 5.9, 0.12, FLAME_RED), (32.75, 8.05, 5.9, 0.12, FLAME_RED),
                (32.75, 7.2, 5.9, 0.1, STEEL_DARK), (32.75, 6.0, 5.9, 0.08, "#4a3a32"),
                (32.2, 8.42, 7.0, 0.34, OVEN_EDGE), (32.3, 8.42, 6.8, 0.24, OVEN)]
    else:
        light = ("#f0953a" if flicker else "#e07b28") if glowing else "#2b211d"
        out += [(32.5, 4.3, 6.4, 4.2, OVEN_EDGE), (32.62, 4.38, 6.16, 4.04, OVEN),
                (33.0, 4.55, 5.4, 0.25, STEEL), (33.0, 4.8, 5.4, 0.08, STEEL_DARK),
                (33.1, 5.2, 5.2, 2.75, OVEN_EDGE), (33.25, 5.32, 4.9, 2.5, light)]
        if glowing:
            out += [(33.25, 7.65, 4.9, 0.17, FLAME_YELLOW), (33.25, 5.32, 4.9, 0.12, "#f7b95a")]
        out.append((33.25, 7.2, 4.9, 0.1, "#5b4a40"))
    if man_stage is not None:
        gingerbread(out, *RACK_AT, man_stage)
    if not door_open:
        shine = "#fff2dc" if glowing else "#5a4a42"
        out += [(33.5, 5.5, 0.17, 0.7, shine), (33.75, 5.5, 0.17, 0.35, shine)]


def bake_settle(t):
    """For a click or a lift: skip the moments when something is in the air."""
    if 26 <= t < 42:
        return 26
    if 42 <= t < 58:
        return 58
    if 96 <= t < 106:
        return 106
    return t


def bake_props(rects, front, t, live, pin_in_paw=False):
    """The table, dough, pin, cutter and oven at moment t."""
    rects += [(19.0, 4.8, 12.4, 1.95, WOOD_TOP), (19.0, 6.75, 12.4, 0.45, WOOD), (19.0, 7.2, 12.4, 0.12, WOOD_DARK),
              (19.4, 7.32, 0.7, 1.68, WOOD_DARK), (30.3, 7.32, 0.7, 1.68, WOOD_DARK),
              (26.4, 5.2, 3.6, 0.08, "#99653f"), (27.0, 6.3, 3.8, 0.08, "#99653f")]
    rects += [(19.9, 4.9, 6.1, 1.8, DOUGH), (20.05, 4.84, 5.8, 0.08, DOUGH), (19.9, 6.58, 6.1, 0.12, DOUGH_D)]
    for i in range(7):
        rects.append((20.2 + (mix(i * 11) % 54) / 10, 5.0 + (mix(i * 7 + 1) % 15) / 10, 0.17, 0.08, "#fbf1dc"))
    if 36 <= t < 42:
        gingerbread(rects, *CUT_AT, 0)
    if not pin_in_paw:
        rolling_pin(rects, 20.6, 4.86 + 1.39 * tri(t, 26 / 3) if t < 26 else 4.86)
    if 26 <= t < 30:
        cutter(front, *arc(REST_AT[0], REST_AT[1], CUT_AT[0], 3.4, (t - 26) / 4, 0.6))
    elif 30 <= t < 33:
        cutter(front, CUT_AT[0], lerp(3.4, CUT_AT[1], (t - 30) / 3))
    elif 33 <= t < 36:
        cutter(front, CUT_AT[0], CUT_AT[1] + 0.06)
    elif 36 <= t < 39:
        cutter(front, CUT_AT[0], lerp(CUT_AT[1], 3.4, (t - 36) / 3))
    elif 39 <= t < 42:
        cutter(front, *arc(CUT_AT[0], 3.4, REST_AT[0], REST_AT[1], (t - 39) / 3, 0.6))
    else:
        cutter(rects, *REST_AT)
    door_open = 46 <= t < 58 or 96 <= t < 104
    stage = 1 if t < 68 else 2 if t < 78 else 3
    oven(rects, 58 <= t < 100, (live // 3) % 2, 88 <= t < 100, door_open, stage if 54 <= t < 99 else None)
    if 42 <= t < 46:
        gingerbread(front, CUT_AT[0], lerp(CUT_AT[1], 3.6, (t - 42) / 4), 1)
    elif 46 <= t < 54:
        gingerbread(front, *arc(CUT_AT[0], 3.6, RACK_AT[0], RACK_AT[1], (t - 46) / 8, 1.8), 1)
    if 58 <= t < 100:
        for i in range(3):
            phase = (live + i * 7) % 21
            front.append((37.6 + (0.15 if (phase // 4) % 2 else -0.1), 2.3 - phase * 0.08, 0.5, 0.25, SNOW_EDGE))
    if 96 <= t < 104:
        for i in range(4):
            front.append((33.4 + i * 1.3 + (0.2 if t % 2 else 0), 4.1 - (t - 96) * 0.25 - i % 2 * 0.3, 0.6, 0.28, SNOW_EDGE))


def bake_cookie(front, x, y, t):
    """The baked cookie: flying out of the oven into his paw, then nibbled."""
    hx, hy = x + 16.9, y + 0.62
    if 99 <= t < 106:
        cx, cy = arc(RACK_AT[0], RACK_AT[1], hx, hy, (t - 99) / 7, 2.0)
        gingerbread(front, cx, cy, 3)
    elif t >= 106:
        bites = 0 if t < 109 else 1 if t < 113 else 2 if t < 117 else 3
        gingerbread(front, hx, hy, 3, bites, True)
        if t >= 109:
            for i in range(3):
                phase = (t - 109 + i * 3) % 9
                cy = y + 2.1 + phase * 0.7
                if cy < 8.85:
                    front.append((hx + 0.4 + i * 0.6, cy, 0.17, 0.12, BAKED))


def bake_draw(t, live, p, rects, front, glyphs):
    x, y = p["x"] + 1, p["y"]
    p.update(x=x)
    bake_props(rects, front, t, live)
    right = "hold" if t < 26 or t >= 104 else "lift" if t < 42 else "side"
    eyes = "right"
    if 76 <= t < 86:
        eyes = "happy"
    elif 88 <= t < 96:
        eyes = "wide"
    elif t >= 106:
        eyes = "closed" if t in (108, 109, 112, 113, 116, 117) else "happy"
    p.update(right=right, eyes=eyes, mouth=t in (108, 109, 112, 113, 116, 117), blink=t in (14, 64))
    chef_hat(front, x, y)
    bake_cookie(front, x, y, t)
    if 88 <= t < 96:
        glyphs.append((31.6, 1.0, "ding!", TXT_BROWN))
    if 106 <= t < 109:
        glyphs.append((x + 19.6, 2.6, "✦", TXT_GOLD))


def bake_lift(t, base_t, p, rects, front, glyphs):
    bt = bake_settle(base_t)
    x, y = p["x"] + 1, p["y"]
    cookie = bt >= 106
    p.update(x=x, right="hold" if cookie else "out", eyes="wide" if t < 6 else "squint")
    bake_props(rects, front, bt, bt + t, pin_in_paw=not cookie)
    chef_hat(front, x, y)
    if cookie:
        bake_cookie(front, x, y, min(bt, 108))
    else:
        rolling_pin(front, x + 18.0, y + 1.3)
        for j in range(3):
            phase = (t * 0.35 + j * 1.1) % 3.3
            front.append((x + 18.4 + j * 1.3, y + 1.9 + phase, 0.17, 0.08, FLOUR_EDGE))
    glyphs.append((x + 19, 0.3, "cookies!", TXT_BROWN))


def bake_pet(t, base_t, p, rects, front, glyphs):
    """A click wakes a gingerbread man on the table: it hops up and down; he cheers."""
    bt = bake_settle(base_t)
    x, y = p["x"] + 1, p["y"]
    cookie = bt >= 106
    cheer = 4 <= t < 20 and not cookie
    p.update(x=x, eyes="wide" if t < 4 else "happy", right="hold" if cookie else "up" if cheer and t % 4 < 2 else "side",
             left="up" if cheer and t % 4 >= 2 else "side")
    bake_props(rects, front, bt, bt + t)
    chef_hat(front, x, y)
    if cookie:
        bake_cookie(front, x, y, min(bt, 108))
    hops = [0, 0, 0.3, 0.8, 1.1, 0.8, 0.3, 0, 0.4, 0.9, 1.2, 0.9, 0.4, 0, 0.5, 1.0, 1.3, 1.0, 0.5, 0, 0, 0, 0, 0, 0, 0]
    gingerbread(front, HOP_AT[0], HOP_AT[1] - (hops[t] if t < len(hops) else 0), 3, 0, True)
    if t in (7, 13, 19):
        front += [(HOP_AT[0] - 0.4, HOP_AT[1] + 1.25, 0.3, 0.1, FLOUR), (HOP_AT[0] + 2.4, HOP_AT[1] + 1.25, 0.3, 0.1, FLOUR)]
    if 2 <= t < 20 and t % 6 < 3:
        glyphs.append((HOP_AT[0] + 2.6, 2.6, "✦", TXT_GOLD))
    float_hearts(glyphs, t, [(x + 17.6, 3.4)], start=14)


LETTER_CYCLE = 128
PAPER = (15.2, 6.08, 6.4, 0.86)
INKPOT = (10.2, 6.05)
LETTER_LINES = [[(0.0, 0.9), (1.05, 1.45)],
                [(0.0, 1.0), (1.15, 0.7), (2.0, 1.5), (3.65, 0.9), (4.7, 0.8)],
                [(0.0, 1.3), (1.45, 0.8), (2.4, 1.2), (3.75, 0.6)]]
INK = "#2c3e66"
INK_RIM = "#8a8f99"
FEATHER, FEATHER_D, SHAFT = "#f1ece3", "#aaa08f", "#8f8574"
ENVELOPE, ENVELOPE_D = "#efe4d0", "#b8a582"
SEAL = "#c8414b"


def desk(front):
    front += [(9.4, 6.0, 18.0, 1.0, WOOD_TOP), (9.4, 7.0, 18.0, 0.5, WOOD), (9.4, 7.5, 18.0, 0.1, WOOD_DARK),
              (9.8, 7.6, 0.7, 1.4, WOOD_DARK), (26.3, 7.6, 0.7, 1.4, WOOD_DARK), (18.0, 7.12, 0.7, 0.22, GOLD_DARK),
              (9.4, 6.0, 18.0, 0.08, "#c48a62"), (11.0, 6.55, 3.4, 0.06, "#99653f"), (22.4, 6.3, 2.0, 0.06, "#99653f")]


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


def writing(out, progress):
    """The first `progress` (0-1) of the letter's lines; returns where the nib is."""
    px, py = PAPER[0], PAPER[1]
    total = sum(w for line in LETTER_LINES for _, w in line)
    left = progress * total
    nib = (px + 0.4, py + 0.17)
    for i, line in enumerate(LETTER_LINES):
        ly = py + 0.12 + i * 0.24
        for sx, w in line:
            if left <= 0:
                return nib
            d = min(w, left)
            out.append((px + 0.4 + sx, ly, d, 0.1, TXT_RED if i == 0 else INK))
            left -= d
            nib = (px + 0.4 + sx + d, ly + 0.05)
    return nib


def paper(front, progress, heart=False):
    px, py, pw, ph = PAPER
    front += [(px - 0.08, py - 0.04, pw + 0.16, ph + 0.08, "#cfc5b3"), (px, py, pw, ph, PAGE)]
    nib = writing(front, progress)
    if heart:
        sprite(front, px + pw - 1.6, py + 0.5, HEART_ROWS, {"#": SEAL}, 0.2, 0.08)
    return nib


def quill(out, nx, ny, dx=1.2, dy=-2.4):
    """A white quill whose nib is at (nx, ny)."""
    for i in range(12):
        k = i / 11
        if k > 0.28:
            half = max(0.1, 0.1 + 0.36 * (1 - ((k - 0.64) / 0.36) ** 2))
            sx, sy = nx + dx * k, ny + dy * k
            out += [(sx - half, sy, half * 2, 0.24, FEATHER), (sx - half, sy, 0.17, 0.24, FEATHER_D),
                    (sx + half - 0.17, sy, 0.17, 0.24, FEATHER_D)]
    rope(out, [(nx, ny), (nx + dx, ny + dy)], SHAFT, 0.17, 0.1)
    out.append((nx - 0.08, ny - 0.14, 0.17, 0.24, "#22252b"))


def envelope(out, ex, ey, w=3.4, h=0.86, seal=True):
    out += [(ex - 0.08, ey - 0.04, w + 0.16, h + 0.08, ENVELOPE_D), (ex, ey, w, h, ENVELOPE)]
    rope(out, [(ex + 0.1, ey + 0.05), (ex + w / 2, ey + h * 0.55), (ex + w - 0.1, ey + 0.05)], ENVELOPE_D, 0.2, 0.06)
    if seal:
        sprite(out, ex + w / 2 - 0.5, ey + h * 0.45, HEART_ROWS, {"#": SEAL}, 0.2, 0.08)


def letter_settle(t):
    if 90 <= t < 124:
        return 0
    return t


def letter_props(front, t, live, quill_free=True, holding=False):
    """Desk, ink pot, candle and the letter at moment t; returns the nib if he is writing."""
    desk(front)
    inkpot(front)
    candle(front, live)
    nib = None
    ix, iy = INKPOT[0] + 0.5, INKPOT[1] + 0.1
    if holding:
        pass
    elif t < 76:
        progress = clamp((t - 6) / 56)
        at = paper(front, progress, t >= 64)
        if t < 6:
            nib = (lerp(ix, at[0], t / 6), lerp(iy, at[1], t / 6))
        elif t < 62:
            nib = at
        elif t < 66:
            nib = (PAPER[0] + PAPER[2] - 1.1, PAPER[1] + 0.6)
        elif t < 72:
            k = (t - 66) / 6
            nib = (lerp(PAPER[0] + PAPER[2] - 1.1, ix, k), lerp(PAPER[1] + 0.6, iy, k))
    elif t < 80:
        w = lerp(PAPER[2], 3.3, (t - 76) / 4)
        front += [(PAPER[0] - 0.08, PAPER[1] - 0.04, w + 0.16, PAPER[3] + 0.08, "#cfc5b3"),
                  (PAPER[0], PAPER[1], w, PAPER[3], PAGE_2), (PAPER[0] + w - 0.17, PAPER[1], 0.17, PAPER[3], "#e3d9c6")]
    elif t < 90:
        envelope(front, 16.6, PAPER[1], seal=t >= 87)
    elif t >= 112:
        k = clamp((t - 112) / 10)
        front += [(PAPER[0] + 0.35 * (tri(t, 6) * 2 - 1) * (1 - k) - 0.08, lerp(3.2, PAPER[1], k) - 0.04, PAPER[2] + 0.16, PAPER[3] + 0.08, "#cfc5b3"),
                  (PAPER[0] + 0.35 * (tri(t, 6) * 2 - 1) * (1 - k), lerp(3.2, PAPER[1], k), PAPER[2], PAPER[3], PAGE)]
    if nib is None and quill_free:
        quill(front, ix, iy - 0.05)
    return nib


def writing_arm(front, x, y, nx, ny):
    quill(front, nx, ny)
    if nx > x + 14.5:
        front.append((x + 14.5, y + 1.85, nx - x - 14.2, 0.55, BODY))
    paw(front, nx - 0.25, y + 1.95)


def letter_draw(t, live, p, rects, front, glyphs):
    x, y = p["x"], p["y"] + 0.6
    nib = letter_props(front, t, live)
    eyes = "right"
    if 64 <= t < 76 or 84 <= t < 92:
        eyes = "happy"
    elif 92 <= t < 112:
        eyes = "up"
    p.update(legs="tuck", left="side", right="none" if nib or 84 <= t < 88 else "side", eyes=eyes, blink=t in (40, 118))
    if nib:
        writing_arm(front, x, y, *nib)
    if 84 <= t < 88:
        front.append((x + 14.5, y + 1.85, 3.2, 0.55, BODY))
        paw(front, 17.6, y + 1.95 + (0.25 if t >= 86 else 0))
    if 90 <= t < 110:
        k = (t - 90) / 20
        ex, ey = arc(16.6, PAPER[1], 35.4, 0.15, k, 1.0)
        envelope(front, ex, ey, 3.4, 0.86 if t % 4 < 2 else 0.72)
        for j in range(3):
            kk = k - 0.07 * (j + 1)
            if kk > 0:
                sx, sy = arc(16.6, PAPER[1], 35.4, 0.15, kk, 1.0)
                front.append((sx + 1.5, sy + 0.4, 0.34, 0.16, (GOLD, FLAME_YELLOW, "#fff2b0")[j]))
    if 94 <= t < 114:
        glyphs.append((x + 3.5, 1.4, "to Santa!", TXT_RED))
    if 108 <= t < 114:
        glyphs.append((36.6, 0.0, "✦", TXT_GOLD))


def letter_lift(t, base_t, p, rects, front, glyphs):
    bt = letter_settle(base_t)
    x, y = p["x"], p["y"]
    p.update(right="out", eyes="wide" if t < 6 else "squint")
    letter_props(front, bt, bt + t, quill_free=False)
    quill(front, x + 18.2, y + 1.55, 0.9, -2.2)
    phase = t % 10
    if phase < 7:
        front.append((x + 18.15, y + 1.75 + phase * 0.5, 0.17, 0.2, INK))
    glyphs.append((x + 20, 0.3, "my letter!", TXT_RED))


def letter_pet(t, base_t, p, rects, front, glyphs):
    """A click: he holds his letter up high to show you, signed with a heart."""
    bt = letter_settle(base_t)
    x, y = p["x"], p["y"] + 0.6
    up = smooth(t / 4) if t < 20 else smooth((24 - t) / 4)
    p.update(legs="tuck", right="up" if up > 0.5 else "side", eyes="happy" if up > 0.5 else "right")
    letter_props(front, bt, bt + t, holding=up > 0)
    if up > 0:
        lx, ly = lerp(PAPER[0], x + 16.1, up), lerp(PAPER[1], y - 1.6, up)
        lw, lh = lerp(PAPER[2], 4.4, up), lerp(PAPER[3], 3.0, up)
        front += [(lx - 0.1, ly - 0.06, lw + 0.2, lh + 0.12, "#cfc5b3"), (lx, ly, lw, lh, PAGE)]
        if up > 0.9:
            front.append((lx + 0.4, ly + 0.3, 2.4, 0.14, TXT_RED))
            for i, length in enumerate((3.4, 2.6, 3.2, 1.8)):
                front.append((lx + 0.4, ly + 0.75 + i * 0.42, length, 0.12, INK))
            sprite(front, lx + lw - 1.5, ly + lh - 0.75, HEART_ROWS, {"#": SEAL}, 0.24, 0.12)
            if (t // 2) % 2:
                glyphs.append((lx + lw + 0.3, ly - 0.2, "✦", TXT_GOLD))
    float_hearts(glyphs, t, [(x + 21.5, 3.4)], start=8)


GIFT_CYCLE = 112
BOX = (20.4, 6.45, 5.0, 2.55)
KRAFT, KRAFT_D, TAPE = "#c49563", "#8f653a", "#e3c79c"
WRAP, WRAP_D, WRAP_L, WRAP_DOT = "#c8414b", "#9e2f38", "#e0646c", "#f6e3c4"
RIBBON, RIBBON_D = "#f2c94c", "#c9962a"
SACK, SACK_D, SACK_L = "#a8743f", "#7f5530", "#c08b55"
BOW = [".GG.....GG.",
       "GggG...GggG",
       "GgggG.GgggG",
       ".GGggKggGG.",
       "...GGKGG...",
       "..GG...GG..",
       ".GG.....GG."]


def bow(out, cx, bottom, s=1.0):
    pw, ph = PX * s, PY * s
    sprite(out, cx - 5.5 * pw, bottom - 7 * ph, BOW, {"G": RIBBON_D, "g": RIBBON, "K": "#e2b23a"}, pw, ph)


def present(out, x, y, wrap, down, across, bow_s):
    """The box at (x, y): kraft card, then paper rising over it, the ribbon round it, the bow."""
    bw, bh = BOX[2], BOX[3]
    out += [(x - 0.32, y - 0.3, bw + 0.64, 0.68, KRAFT_D), (x - 0.08, y, bw + 0.16, bh, KRAFT_D),
            (x, y + 0.3, bw, bh - 0.3, KRAFT), (x - 0.24, y - 0.24, bw + 0.48, 0.55, KRAFT),
            (x + 2.2, y - 0.24, 0.6, 0.55, TAPE), (x, y + 0.3, bw, 0.1, KRAFT_D)]
    if wrap > 0:
        top = lerp(y + bh, y - 0.3, wrap)
        body_top = max(top, y + 0.38)
        out += [(x - 0.08, body_top, bw + 0.16, y + bh - body_top, WRAP_D), (x, body_top, bw, y + bh - body_top, WRAP)]
        if top < y + 0.38:
            out += [(x - 0.32, top, bw + 0.64, y + 0.38 - top, WRAP_D), (x - 0.24, max(top, y - 0.24), bw + 0.48, y + 0.31 - max(top, y - 0.24), WRAP)]
        for j in range(6):
            for i in range(5):
                dx, dy = x + 0.35 + i * 1.0 + (0.5 if j % 2 else 0), y + 0.55 + j * 0.36
                if dy > top + 0.05 and dx < x + bw - 0.3:
                    out.append((dx, dy, 0.34, 0.16, WRAP_DOT))
        if wrap < 1:
            out.append((x - 0.08, top, bw + 0.16, 0.12, WRAP_L))
    if down > 0:
        length = (bh + 0.3) * down
        out += [(x + 2.15, y - 0.3, 0.7, length, RIBBON), (x + 2.15, y - 0.3, 0.12, length, RIBBON_D),
                (x + 2.73, y - 0.3, 0.12, length, RIBBON_D)]
    if across > 0:
        out += [(x, y + 1.15, bw * across, 0.5, RIBBON), (x, y + 1.15, bw * across, 0.1, RIBBON_D),
                (x, y + 1.55, bw * across, 0.1, RIBBON_D)]
    if bow_s > 0:
        bow(out, x + 2.5, y + 0.25, bow_s)


def sack(out, wobble=0.0):
    """Santa's round burlap sack, tied with rope, presents and a candy cane peeking out."""
    w = wobble
    out += [(32.3 + w, 3.15, 2.0, 1.1, "#2f8f4e"), (33.15 + w, 3.15, 0.3, 1.1, "#c8414b"), (32.85 + w, 2.9, 0.5, 0.25, "#c8414b"),
            (33.35 + w, 2.9, 0.5, 0.25, "#c8414b"), (34.5 + w, 3.5, 1.8, 0.8, "#3b6ea8"), (35.25 + w, 3.5, 0.3, 0.8, "#efe9df"),
            (36.55 + w, 3.0, 0.32, 1.3, "#efe9df"), (36.55 + w, 3.2, 0.32, 0.18, "#c8414b"), (36.55 + w, 3.6, 0.32, 0.18, "#c8414b"),
            (36.55 + w, 2.85, 0.8, 0.26, "#c8414b"), (37.05 + w, 3.05, 0.3, 0.3, "#c8414b")]
    out += [(31.7 + w, 4.0, 5.8, 0.55, SACK), (32.0 + w, 4.0, 5.2, 0.16, "#5c3f22")]
    for k in range(10):
        out.append((31.7 + w + k * 0.6, 3.88, 0.3, 0.12, SACK))
    out += [(32.6 + w, 4.5, 4.0, 0.5, SACK_D), (32.4 + w, 4.6, 4.4, 0.2, "#e8d7a6"), (34.35 + w, 4.72, 0.5, 0.42, "#e8d7a6"),
            (34.3 + w, 5.1, 0.17, 0.6, "#e8d7a6"), (34.75 + w, 5.1, 0.17, 0.45, "#e8d7a6")]
    for k in range(5):
        out.append((32.9 + w + k * 0.8, 4.5, 0.17, 0.12, SACK))
    for i, width in enumerate((5.0, 6.4, 7.2, 7.7, 8.0, 8.1, 8.1, 8.0, 7.7, 7.0)):
        y = 4.95 + i * 0.405
        x0 = 34.6 + w - width / 2
        out += [(x0, y, width, 0.42, SACK), (x0, y, 0.45, 0.42, SACK_L), (x0 + width - 0.6, y, 0.6, 0.42, SACK_D)]
    out += [(33.0 + w, 5.6, 0.17, 2.6, SACK_D), (36.1 + w, 5.4, 0.17, 3.0, SACK_D), (34.4 + w, 6.6, 0.17, 2.0, SACK_D),
            (35.3 + w, 7.1, 1.3, 0.7, SACK_L), (31.6 + w, 5.9, 0.5, 0.17, SACK_L)]
    for k in range(4):
        out += [(35.35 + w + k * 0.33, 7.05, 0.17, 0.08, SACK_D), (35.35 + w + k * 0.33, 7.75, 0.17, 0.08, SACK_D)]


def gift_state(t):
    """(wrap, ribbon down, ribbon across, bow size) at moment t."""
    wrap = clamp((t - 6) / 24)
    down = clamp((t - 30) / 12)
    across = clamp((t - 42) / 10)
    pop = [0.3, 0.7, 1.25, 1.1, 1.0]
    bow_s = 0 if t < 52 else pop[t - 52] if t < 57 else 1.0
    return wrap, down, across, bow_s


def gift_draw(t, live, p, rects, front, glyphs):
    x = p["x"]
    busy = 6 <= t < 52
    p.update(right=("hold" if (t // 3) % 2 else "lift") if busy else "side", eyes="right", blink=t in (4, 70))
    if 58 <= t < 80:
        p["eyes"] = "happy"
        hop = [0, -0.4, -0.7, -0.7, -0.4, 0]
        if t - 58 < len(hop):
            p["y"] += hop[t - 58]
    rects += [(26.2, 8.35, 3.2, 0.65, WRAP), (26.2, 8.35, 3.2, 0.1, WRAP_L), (29.2, 8.3, 0.45, 0.7, "#e9d9b8"),
              (29.33, 8.55, 0.17, 0.2, KRAFT_D)]
    for i in range(3):
        rects.append((26.5 + i * 1.0, 8.6, 0.34, 0.16, WRAP_DOT))
    fly = (t - 80) / 12 if 80 <= t < 92 else None
    if fly is not None and fly >= 0.72:
        present(rects, *arc(BOX[0], BOX[1], 32.4, 4.6, fly, 3.0), 1, 1, 1, 1)
    sack(rects, (0.15 if t % 2 else -0.15) if 90 <= t < 96 else 0.0)
    if t < 80:
        present(rects, BOX[0], BOX[1], *gift_state(t))
    elif fly is not None and fly < 0.72:
        p["eyes"] = "up"
        present(front, *arc(BOX[0], BOX[1], 32.4, 4.6, fly, 3.0), 1, 1, 1, 1)
    elif t >= 92:
        present(rects, lerp(13.6, BOX[0], smooth((t - 92) / 14)), BOX[1], 0, 0, 0, 0)
    if 52 <= t < 60:
        for i, (gx, gy) in enumerate([(BOX[0] - 0.8, 4.4), (BOX[0] + 4.6, 4.2), (BOX[0] + 2.0, 3.3)]):
            if (t + i) % 3 < 2:
                glyphs.append((gx, gy, "✦", TXT_GOLD))
    if 58 <= t < 80:
        float_hearts(glyphs, t, [(x + 17, 3.4)], start=62)


def gift_settle(t):
    return t if t < 80 else 0


def gift_lift(t, base_t, p, rects, front, glyphs):
    bt = gift_settle(base_t)
    x, y = p["x"], p["y"]
    p.update(right="out", eyes="wink" if (t // 8) % 2 else "squint")
    sack(rects)
    present(rects, BOX[0], BOX[1], *gift_state(bt))
    sx, sy = x + 18.0, y + 1.2
    rope(front, sag(sx + 0.3, sy + 0.9, BOX[0] + 2.5, BOX[1] - 0.3, 0.6), RIBBON_D, 0.3, 0.14)
    front += [(sx - 0.1, sy, 0.9, 1.1, RIBBON_D), (sx, sy + 0.08, 0.7, 0.94, RIBBON), (sx + 0.25, sy + 0.4, 0.2, 0.3, "#8a6a2a")]
    glyphs.append((x + 20, 0.4, "no peeking", TXT_GREEN))


def gift_pet(t, base_t, p, rects, front, glyphs):
    bt = gift_settle(base_t)
    x = p["x"]
    p.update(eyes="open" if t < 3 else "wide" if t < 10 else "happy", squish=t in (10, 11))
    sack(rects)
    wrap, down, across, _ = gift_state(bt)
    present(rects, BOX[0], BOX[1], wrap, down, across, 0)
    spring = [0, 1.0, 2.0, 2.5, 2.3, 1.9, 2.2, 2.1, 1.9, 2.05, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0, 1.8, 1.4, 1.0, 0.6, 0.3, 0, 0, 0, 0]
    h = spring[t] if t < len(spring) else 0
    top = BOX[1] - 0.3
    for k in range(int(h / 0.25)):
        front.append((BOX[0] + 2.5 + (-0.3 if k % 2 else 0.0), top - (k + 1) * 0.25, 0.4, 0.12, STEEL))
    bow(front, BOX[0] + 2.5, top + 0.55 - h, 1.0)
    if 3 <= t < 14:
        for i, (gx, gy) in enumerate([(BOX[0] - 0.6, 2.6), (BOX[0] + 4.4, 2.3)]):
            if (t + i) % 4 < 2:
                glyphs.append((gx, gy, "✦", TXT_GOLD))
    float_hearts(glyphs, t, [(x + 17, 3.4)], start=12)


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
    kitten(front, kx, ky, 0.08 if (live // 12) % 2 else 0.0, [0, 1, 2, 1][(t // 4) % 4] if t % 48 < 16 else 0)
    paw(front, kx + 0.7 + 3.0 * tri(t, 24), ky - 0.05)
    phase = t % 32
    if phase < 22:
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
SPOKES = [[(-0.3, -0.04, 0.6, 0.08), (-0.08, -0.2, 0.17, 0.4)], [(-0.25, -0.17, 0.17, 0.08), (0.08, -0.17, 0.17, 0.08),
                                                                     (-0.25, 0.09, 0.17, 0.08), (0.08, 0.09, 0.17, 0.08)]]


def headphones(out, x, y, lifted=False, beat=0):
    out += [(x + 4.6, y - 1.05, 8.8, 0.42, HP), (x + 4.6, y - 0.68, 8.8, 0.1, HP_D), (x + 5.0, y - 0.97, 3.0, 0.1, HP_L),
            (x + 3.6, y - 0.8, 1.2, 0.5, HP), (x + 13.2, y - 0.8, 1.2, 0.5, HP),
            (x + 2.95, y - 0.45, 0.9, 0.7, HP), (x + 14.15, y - 0.45, 0.9, 0.7, HP)]
    cups = [(x + 2.0, y, False)]
    cups.append((x + 15.3, y - 1.4, True) if lifted else (x + 14.5, y, True))
    for cx, cy, right in cups:
        pad = cx - 0.2 if right else cx + 1.35
        cap = cx + 1.45 if right else cx - 0.4
        out += [(cx, cy + 0.15, 1.5, 1.9, HP_D), (cx + 0.12, cy + 0.25, 1.26, 1.7, HP), (cap, cy + 0.4, 0.45, 1.4, HP_D),
                (pad, cy + 0.25, 0.35, 1.7, PAD), (cx + (0.95 if right else 0.2), cy + 0.4, 0.3, 0.6, HP_L)]
    if not lifted:
        out.append((x + 15.0, y + 1.6, 0.3, 0.14, "#ff6b8b" if beat % 2 else "#7a2f4a"))


def radio(out, t, wobble=0.0, loud=False):
    """A red radio-cassette player: speaker, spinning reels, dancing level lights."""
    bx = 22.0 + wobble
    pulse = 0.25 if loud or t % 4 == 0 else 0.0
    out += [(bx + 1.6, 4.75, 5.8, 0.28, FRAME), (bx + 1.6, 4.75, 0.35, 0.85, FRAME), (bx + 7.05, 4.75, 0.35, 0.85, FRAME),
            (bx + 8.2, 3.3, 0.17, 2.3, STEEL_DARK), (bx + 8.08, 3.15, 0.4, 0.2, STEEL),
            (bx, 5.5, 9.0, 3.3, RADIO_D), (bx + 0.12, 5.58, 8.76, 3.1, RADIO), (bx + 0.12, 5.58, 8.76, 0.14, RADIO_L),
            (bx + 0.5, 8.8, 0.9, 0.2, FRAME), (bx + 7.6, 8.8, 0.9, 0.2, FRAME)]
    for k in range(3):
        out.append((bx + 5.2 + k * 0.9, 5.3 + (0.08 if k == 1 else 0), 0.7, 0.22, PAD if k != 1 else STEEL))
    disc(out, bx + 2.5, 7.15, 1.75, "#3a3f46")
    disc(out, bx + 2.5, 7.15, 1.2 + pulse, "#5b616b")
    disc(out, bx + 2.5, 7.15, 0.5, "#9aa1ab")
    out += [(bx + 5.0, 6.0, 3.5, 1.65, "#2b2f36"), (bx + 5.2, 6.15, 3.1, 0.42, PAD), (bx + 5.4, 6.27, 1.6, 0.08, RADIO)]
    for cx in (bx + 5.9, bx + 7.6):
        disc(out, cx, 7.12, 0.45, "#d7d2c8")
        for sx, sy, sw, sh in SPOKES[(t // 2) % 2]:
            out.append((cx + sx, 7.12 + sy, sw, sh, "#3a3f46"))
    for k in range(5):
        level = 4 if loud else 1 + mix((t // 2) * 5 + k) % 4
        for j in range(level):
            out.append((bx + 5.1 + k * 0.66, 8.35 - j * 0.16, 0.45, 0.12, (DONE, DONE, GOLD, "#e5484d")[j]))


def notes(glyphs, x, y, t):
    for i in range(4):
        phase = (t + i * 8) % 32
        if phase < 20:
            if i % 2:
                gx = x + 16.8 + phase * 0.12
            else:
                gx = x + 1.2 + phase * 0.06
            glyphs.append((gx, max(0.0, y + 0.1 - phase * 0.11), "♫" if i % 3 == 0 else "♪", TXT_LILAC if i % 2 else HP_D))


def music_draw(t, live, p, rects, front, glyphs):
    x = p["x"]
    beat = t // 4
    y = p["y"] + [0.3, 0.15, 0.0, 0.0][t % 4]
    chorus = 40 <= t < 64
    p.update(y=y, legs="stepA" if beat % 2 else "stepB", eyes="happy" if chorus else "closed",
             left=("hold" if beat % 2 else "side") if chorus else "side", right=("side" if beat % 2 else "hold") if chorus else "side")
    radio(rects, t)
    rope(rects, [(x + 16.3, y + 2.2), (x + 17.4, 8.6), (x + 19.0, 8.85), (21.0, 8.8), (22.1, 8.2)], CABLE, 0.3, 0.12)
    headphones(front, x, y, beat=beat)
    notes(glyphs, x, y, t)


def music_lift(t, base_t, p, rects, front, glyphs):
    x, y = p["x"], p["y"]
    beat = t // 4
    p.update(left="side", right="side", eyes="closed", legs="dangleA" if beat % 2 else "dangleB")
    radio(rects, t, 0.15 if t % 4 < 2 else -0.15)
    rope(rects, [(x + 16.3, y + 2.2), (22.1, 7.0)], CABLE, 0.3, 0.12)
    headphones(front, x, y, beat=beat)
    notes(glyphs, x, y, t)
    glyphs.append((x + 20, 0.3, "my jam!", TXT_LILAC))


BURST = [(1.0, -0.15), (0.9, -0.55), (0.55, -0.9), (0.15, -1.0), (1.0, 0.3), (0.7, -0.35), (0.35, -0.7), (0.8, 0.1)]


def music_pet(t, base_t, p, rects, front, glyphs):
    x, y = p["x"], p["y"]
    lifted = 2 <= t < 18
    p.update(right="up" if lifted else "side", eyes="wide" if t < 9 else "happy", mouth_o=2 <= t < 8)
    radio(rects, t, loud=lifted)
    rope(rects, [(x + 16.3, y + 2.2), (x + 17.4, 8.6), (x + 19.0, 8.85), (21.0, 8.8), (22.1, 8.2)], CABLE, 0.3, 0.12)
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


PUZ_CYCLE = 196
NC, NR = 25, 12
BOARD_TOP, BOARD_BOTTOM = 4.4, 8.8
TOP_X, BOTTOM_X = (22.4, 36.4), (20.6, 38.2)
EMPTY, EMPTY_SEAM = "#3c4658", "#55607a"
ORDER = [(0, 0), (4, 0), (0, 2), (4, 2), (1, 0), (2, 0), (3, 0), (0, 1), (4, 1), (1, 2), (2, 2), (3, 2), (1, 1), (3, 1), (2, 1)]
H_TAB = [[1, -1, 1], [-1, 1, -1], [1, 1, -1], [-1, -1, 1]]
V_TAB = [[1, -1], [-1, 1], [1, 1], [-1, 1], [1, -1]]
PUZ_BOX, PUZ_BOX_L = "#3d6bb3", "#6b93d6"


def picture(c, r):
    """The puzzle's picture: a snowy night, a decorated tree, a cottage with a lit window."""
    tree = {(6, 1): GOLD, (5, 4): "#e5484d", (7, 5): GOLD, (4, 6): "#5aa9ff", (8, 7): "#e5484d", (6, 7): GOLD}
    if (c, r) in tree:
        return tree[(c, r)]
    if 2 <= r <= 8 and abs(c - 6) <= (r - 1) * 0.6:
        return PINE if c <= 6 else PINE_DARK
    if c == 6 and r == 9:
        return TRUNK
    if 13 <= c <= 18 and 7 <= r <= 9:
        if (c, r) in ((14, 8), (15, 8)):
            return "#ffd54a"
        if c == 17 and r >= 8:
            return "#5a2f22"
        return "#b8343f"
    if (r == 5 and 14 <= c <= 17) or (r == 6 and 13 <= c <= 18):
        return "#f4f7fb"
    if c == 17 and r == 4:
        return "#6b3a30"
    if r >= 9 - (1 if 2 <= c <= 10 else 0) - (1 if 19 <= c <= 23 else 0):
        return "#eef3f9" if (c + r) % 5 else "#d3deea"
    if ((c - 20.5) / 1.8) ** 2 + ((r - 2.2) / 1.4) ** 2 <= 1:
        return "#f6e7b0"
    if (c, r) in ((2, 1), (9, 0), (12, 2), (15, 1), (23, 5), (11, 5)):
        return "#ffe08a"
    return "#2a4a7e" if r < 4 else "#36609a"


def owner(c, r):
    i, j = c // 5, r // 4
    cc, rr = c % 5, r % 4
    if cc == 0 and i > 0 and rr in (1, 2) and H_TAB[i - 1][j] > 0:
        return i - 1, j
    if cc == 4 and i < 4 and rr in (1, 2) and H_TAB[i][j] < 0:
        return i + 1, j
    if rr == 0 and j > 0 and cc == 2 and V_TAB[i][j - 1] > 0:
        return i, j - 1
    if rr == 3 and j < 2 and cc == 2 and V_TAB[i][j] < 0:
        return i, j + 1
    return i, j


def cell_box(c, r):
    v = (r + 0.5) / NR
    left, right = lerp(TOP_X[0], BOTTOM_X[0], v), lerp(TOP_X[1], BOTTOM_X[1], v)
    y0 = BOARD_TOP + r * (BOARD_BOTTOM - BOARD_TOP) / NR
    return lerp(left, right, c / NC), y0, lerp(left, right, (c + 1) / NC), y0 + (BOARD_BOTTOM - BOARD_TOP) / NR


def slot_centre(piece):
    i, j = piece
    x0, y0, x1, _ = cell_box(i * 5 + 2, j * 4 + 1)
    _, _, _, y1 = cell_box(i * 5 + 2, j * 4 + 2)
    return (x0 + x1) / 2, (y0 + y1) / 2


def darker(colour, f=0.62):
    r, g, b = (int(colour[k:k + 2], 16) for k in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


def board(rects, placed):
    rects += [(lerp(TOP_X[0], BOTTOM_X[0], 0) - 0.4, BOARD_TOP - 0.25, TOP_X[1] - TOP_X[0] + 0.8, 0.25, WOOD)]
    for r in range(NR):
        v0, v1 = r / NR, (r + 1) / NR
        y0 = BOARD_TOP + r * (BOARD_BOTTOM - BOARD_TOP) / NR
        h = (BOARD_BOTTOM - BOARD_TOP) / NR
        rects += [(lerp(TOP_X[0], BOTTOM_X[0], v0) - 0.4 - 0.15 * v1, y0, 0.45, h + 0.01, WOOD),
                  (lerp(TOP_X[1], BOTTOM_X[1], v0) - 0.05 + 0.15 * v1, y0, 0.45, h + 0.01, WOOD)]
        cells = []
        for c in range(NC):
            colour = picture(c, r) if owner(c, r) in placed else EMPTY
            cells.append(colour)
        c = 0
        while c < NC:
            end = c + 1
            while end < NC and cells[end] == cells[c]:
                end += 1
            x0, ya, _, yb = cell_box(c, r)
            _, _, x1, _ = cell_box(end - 1, r)
            rects.append((x0, ya, x1 - x0 + 0.01, yb - ya + 0.01, cells[c]))
            c = end
        for c in range(NC):
            here = owner(c, r)
            x0, ya, x1, yb = cell_box(c, r)
            seam = darker(cells[c]) if here in placed else EMPTY_SEAM
            if c < NC - 1 and owner(c + 1, r) != here:
                rects.append((x1 - 0.1, ya, 0.17, yb - ya + 0.01, seam))
            if r < NR - 1 and owner(c, r + 1) != here:
                rects.append((x0, yb - 0.05, x1 - x0 + 0.01, 0.08, seam))
    rects.append((BOTTOM_X[0] - 0.55, BOARD_BOTTOM, BOTTOM_X[1] - BOTTOM_X[0] + 1.1, 0.2, WOOD_DARK))


def loose_piece(out, cx, cy, colour, s=1.0):
    """A single jigsaw piece with a knob on top and one on the side, edged so it shows anywhere."""
    edge = "#efe9df" if colour != "#eef3f9" else "#8a97a8"
    out += [(cx - 0.72 * s, cy - 0.3 * s, 1.44 * s, 0.6 * s, edge), (cx - 0.22 * s, cy - 0.48 * s, 0.44 * s, 0.22 * s, edge),
            (cx + 0.7 * s, cy - 0.14 * s, 0.32 * s, 0.28 * s, edge),
            (cx - 0.6 * s, cy - 0.24 * s, 1.2 * s, 0.48 * s, colour), (cx - 0.14 * s, cy - 0.4 * s, 0.28 * s, 0.18 * s, colour),
            (cx + 0.6 * s, cy - 0.08 * s, 0.26 * s, 0.18 * s, colour), (cx - 0.6 * s, cy + 0.16 * s, 1.2 * s, 0.08 * s, darker(colour, 0.7))]


def piece_colour(piece):
    i, j = piece
    return picture(i * 5 + 2, j * 4 + 2)


def puzzle_box(rects):
    rects += [(16.7, 7.25, 3.4, 0.35, "#232833"), (17.0, 7.15, 0.6, 0.2, "#e5484d"), (17.9, 7.1, 0.6, 0.25, PINE),
              (18.8, 7.17, 0.6, 0.2, GOLD), (16.6, 7.55, 3.6, 1.45, PUZ_BOX), (16.6, 7.55, 3.6, 0.12, PUZ_BOX_L),
              (17.0, 7.85, 1.6, 0.85, "#eef3f9"), (17.5, 7.95, 0.6, 0.6, PINE), (17.72, 7.85, 0.17, 0.12, GOLD),
              (18.9, 7.95, 0.9, 0.12, PUZ_BOX_L), (18.9, 8.2, 0.7, 0.12, PUZ_BOX_L)]


def puzzle_state(t):
    """(pieces placed, piece in the air or None, how far it has flown)."""
    if t < 6:
        return 0, None, 0
    k, s = divmod(t - 6, 10)
    if k < 15:
        return k + (1 if s >= 8 else 0), (ORDER[k] if s < 8 else None), s
    if t < 180:
        return 15, None, 0
    return max(0, 15 - (t - 180) - 1), None, 0


PAW = (18.7, 6.0)


def puzzle_draw(t, live, p, rects, front, glyphs):
    x = p["x"]
    count, flying, s = puzzle_state(t)
    placed = set(ORDER[:count])
    puzzle_box(rects)
    board(rects, placed)
    p.update(legs="tuck", eyes="right", blink=t in (3, 170))
    if flying is not None:
        if s < 2:
            p["right"] = "down"
            loose_piece(front, 17.6, 7.3 - s * 0.3, piece_colour(flying))
        else:
            p["right"] = "out" if s < 4 else "side"
            gx, gy = slot_centre(flying)
            loose_piece(front, *arc(PAW[0], PAW[1], gx, gy, (s - 2) / 6, 1.6), piece_colour(flying))
    if flying is None and 0 < count < 15 and (t - 6) % 10 in (8, 9):
        gx, gy = slot_centre(ORDER[count - 1])
        glyphs.append((gx - 0.5, gy - 1.3, "✦", TXT_GOLD))
    if 156 <= t < 180:
        p["eyes"] = "happy"
        if t < 164:
            p.update(left="up", right="up")
        for i, (gx, gy) in enumerate([(24.0, 3.2), (33.5, 3.4), (29.0, 2.6)]):
            if (t + i * 3) % 8 < 4:
                glyphs.append((gx, gy, "✦", TXT_GOLD))
        float_hearts(glyphs, t, [(x + 17, 3.4)], start=160)
    if t >= 180:
        p["eyes"] = "right"
        gone = ORDER[count] if count < 15 else None
        if gone is not None:
            gx, gy = slot_centre(gone)
            loose_piece(front, *arc(gx, gy, 18.4, 7.4, 0.5, 1.0), piece_colour(gone))


def puzzle_settle(t):
    count, _, _ = puzzle_state(t)
    return count


def puzzle_lift(t, base_t, p, rects, front, glyphs):
    x, y = p["x"], p["y"]
    count = puzzle_settle(base_t)
    puzzle_box(rects)
    board(rects, set(ORDER[:count]))
    p.update(right="out", eyes="wide" if t < 6 else "squint")
    loose_piece(front, x + 18.4 + (0.15 if (t // 3) % 2 else 0), y + 1.45, piece_colour(ORDER[count % 15]))
    glyphs.append((x + 20, 0.3, "one more!", TXT_BLUE))


def puzzle_pet(t, base_t, p, rects, front, glyphs):
    """A click brings the picture to life: snow falls over it, its stars twinkle and he gazes."""
    x = p["x"]
    count = puzzle_settle(base_t)
    puzzle_box(rects)
    placed = set(ORDER[:count])
    board(rects, placed)
    p.update(legs="tuck", eyes="big" if t < 18 else "happy", glint="#ffe08a", mouth_o=4 <= t < 14)
    for f in range(14):
        fy = BOARD_TOP + 0.1 + ((mix(f * 13 + 5) % 400) / 100 + t * 0.16 * (1 + f % 2)) % 4.2
        v = (fy - BOARD_TOP) / (BOARD_BOTTOM - BOARD_TOP)
        left, right = lerp(TOP_X[0], BOTTOM_X[0], v), lerp(TOP_X[1], BOTTOM_X[1], v)
        fx = lerp(left + 0.3, right - 0.6, (mix(f * 29 + 1) % 100) / 100) + (0.2 if (t + f) % 6 < 3 else 0)
        rects.append((fx, fy, 0.34, 0.16, SNOW))
    for i, (c, r) in enumerate(((2, 1), (9, 0), (12, 2), (15, 1), (23, 5), (11, 5), (14, 8), (6, 1))):
        if (t + i * 3) % 6 < 3 and owner(c, r) in placed:
            x0, y0, x1, y1 = cell_box(c, r)
            rects.append((x0, y0, x1 - x0, y1 - y0, "#fffbe6"))
    for i, (gx, gy) in enumerate([(23.2, 3.0), (33.6, 3.2), (28.4, 2.6)]):
        if (t + i * 4) % 8 < 4:
            glyphs.append((gx, gy, "✦", TXT_GOLD))
    float_hearts(glyphs, t, [(x + 17, 3.4)], start=14)


SCENES = [
    {"key": "cozy_knit", "label": "Knitting a striped scarf", "group": "Cozy", "cycle": 104,
     "draw": knit_draw, "lift": knit_lift, "pet": knit_pet},
    {"key": "cozy_window", "label": "Watching the snow from the window", "group": "Cozy", "cycle": WIN_CYCLE,
     "draw": window_draw, "lift": window_lift, "pet": window_pet},
    {"key": "cozy_bake", "label": "Baking gingerbread cookies", "group": "Cozy", "cycle": 120,
     "draw": bake_draw, "lift": bake_lift, "pet": bake_pet},
    {"key": "cozy_letter", "label": "Writing a letter to Santa", "group": "Cozy", "cycle": LETTER_CYCLE,
     "draw": letter_draw, "lift": letter_lift, "pet": letter_pet},
    {"key": "cozy_present", "label": "Wrapping a present", "group": "Cozy", "cycle": GIFT_CYCLE,
     "draw": gift_draw, "lift": gift_lift, "pet": gift_pet},
    {"key": "cozy_kitten", "label": "A kitten asleep on his lap", "group": "Cozy", "cycle": 96,
     "draw": kitten_draw, "lift": kitten_lift, "pet": kitten_pet},
    {"key": "cozy_music", "label": "Listening to music", "group": "Cozy", "cycle": 96,
     "draw": music_draw, "lift": music_lift, "pet": music_pet},
    {"key": "cozy_puzzle", "label": "Doing a jigsaw puzzle", "group": "Cozy", "cycle": PUZ_CYCLE,
     "draw": puzzle_draw, "lift": puzzle_lift, "pet": puzzle_pet},
]
