"""Shared drawing kit for Clawd's scenes: the room, the colours and small helpers.

How a scene is drawn
--------------------
Clawd lives in a room 40 units wide and 9 units tall. One unit is 6 pixels
wide and 13 pixels tall at 100% display scale, so units are TALL: a square
pixel is w=1, h=0.46, and fine detail goes down to about w=0.17, h=0.08 (one
screen pixel). Everything is plain rectangles (x, y, w, h, colour) in units.

A scene function fills three lists:
    rects   drawn behind Clawd          (x, y, w, h, "#rrggbb")
    front   drawn in front of Clawd     (x, y, w, h, "#rrggbb")
    glyphs  text on top (Segoe UI Symbol, about 13 px bold)   (x, y, "text", "#rrggbb")
and sets Clawd's pose in the dict p. p arrives as
    {"x": CX, "y": CY, "eyes": "open", "left": "side", "right": "side", "legs": "stand"}
Pose keys:
    x, y     his top-left (CX=1, CY=3 by default); his body is (x+3, y, 12, 4),
             his legs are 1 wide at x+4, x+6, x+11, x+13 from y+4 to y+5,
             his eyes are 1x1 at (x+5, y+1) and (x+12, y+1).
    eyes     open, left, right, up, down, closed, happy, squint, wide, big, wink, sleepy
             (big uses p["glint"] as the colour shining in them); blink=True closes them
    left / right (arms)
             side  (x+1 | x+15, y+2, 2x1)      up   (x+2 | x+15, y-0.5, 1x3)
             out   (x | x+15, y+1.25, 3x1)     hold (x | x+15, y+2, 3x1)
             type  (x-1 | x+15, y+2.5, 4x1)    lift (x-1 | x+15, y+1.75, 4x1)
             down  (x+2 | x+15, y+2, 1x2)      none (no arm; draw paws yourself)
    legs     stand, tuck (sitting: the whole of him 0.6 lower, legs 0.4 tall),
             stepA, stepB, dangleA, dangleB
    squish   True: wider and flatter for a moment
    hat      True: red beanie (top at y-2.25); "night": blue nightcap
    mouth    True: open mouth;  mouth_o: True: small round "o"
Keep everything inside the room. Clawd at the default x=1 leaves x 19-39 free
for props; move him (p["x"]) when the props need the left side.

Helpers: mix, float_hearts, ball, disc; paw (one paw in front of him), turned, turn_point and oval
(rotate shapes smoothly, such as a cup tipped to his mouth) and along (where something moving between stops is at a tick).

A scene plugs in as a dict in a module of the scenes folder (see scenes/README.md).
"""

import math

TICK_MS = 110             # one animation step
ROOM_U = (40, 9)          # the room, in units
CX, CY = 1, 3             # Clawd's default top-left in the room

BODY = "#d97757"
BODY_SHADE = "#b8603f"        # the darker edge of a paw drawn in front of him
EYE = "#1f1e1d"
HAT = "#c8414b"
CUFF = "#9e2f38"
POM = "#efe9df"
STEEL = "#c9ced6"
STEEL_DARK = "#9aa1ab"
FRAME = "#4a505a"
SCREEN = "#1b2230"
WOOD = "#8b5a3c"
WOOD_TOP = "#a9714e"
WOOD_DARK = "#6e4630"
MUG = "#c8414b"
COFFEE = "#5a3420"
STEAM = "#b9c3cf"
BOOK = "#3b6ea8"
PAGE = "#f6f1e6"
PAGE_2 = "#fffaf0"
INK = "#8a8f99"
SNOW = "#f5f8fc"
SNOW_EDGE = "#9fb0c4"
CARROT = "#f08a24"
PINE = "#2f8f4e"
PINE_DARK = "#226b3a"
TRUNK = "#7a4a2a"
GOLD = "#f2c94c"
HEART = "#ff6b8b"
PINK = "#ff9bce"
ZZZ = "#8ab4f8"
NOTE = "#b48cf2"
DONE = "#5fb36b"
ICE = "#8fc1ea"
SKY_NIGHT = "#1d2433"
BRICK = "#a0503d"
MORTAR = "#c7a089"
SOOT = "#241816"
FIREBACK = "#3a2219"
HEARTH = "#6b6f78"
LOG = "#5c3a22"
LOG_LIGHT = "#7a4d2d"
FLAME_RED = "#e8552d"
FLAME_ORANGE = "#f59a23"
FLAME_YELLOW = "#ffd54a"
BLANKET = "#b8343f"
BLANKET_DARK = "#8f2731"
BLANKET_LINE = "#efe9df"
BLANKET_FOLD = "#d0505a"
TARTAN = "#e3b85e"
COCOA = "#6b3e26"
MARSH = "#fff7ef"
MUG_CREAM = "#f1e8da"
MUG_EDGE = "#b9a58e"
WIRE = "#2d3b2d"
SOCKET = "#5b616b"
CAP = "#5470c6"
CAP_CUFF = "#e9eefc"
QUILT_A = "#5470c6"
QUILT_B = "#7d97e0"
SHEET = "#f3efe6"
PILLOW = "#f3efe6"
PILLOW_SHADE = "#d9d2c3"
MATTRESS = "#e9e4da"
CODE = ["#7ee787", "#79c0ff", "#f2cc60", "#ff9bce", "#d2a8ff"]
CODE_CHARS = ["{", "}", ";", "<", ">", "/", "(", ")", "="]
ORNAMENTS = ["#e5484d", "#f2c94c", "#5aa9ff", "#e5484d", "#f2c94c", "#5aa9ff", "#ff9bce"]
ORNAMENT_SPOTS = [(26.5, 6), (30.5, 6.25), (28, 4.75), (29.75, 4.5), (27.5, 3.25), (29.5, 3.5), (28.75, 2)]
LIGHTS = ["#ff5a5f", "#ffd54a", "#4cd964", "#5aa9ff", "#ff9bce"]


def mix(n):
    """A repeatable pseudo-random number from an integer (for flicker, sparkle spots)."""
    n &= 0xFFFFFFFF
    n = ((n ^ 0x9E3779B9) * 0x85EBCA6B) & 0xFFFFFFFF
    n ^= n >> 13
    n = (n * 0xC2B2AE35) & 0xFFFFFFFF
    return n ^ (n >> 16)


def float_hearts(glyphs, t, spots, start=0):
    """Hearts that rise from each (x, y) spot, one after another, from tick `start`."""
    for i, (hx, hy) in enumerate(spots):
        phase = t - start - i * 5
        if 0 <= phase < 16:
            glyphs.append((hx, hy - phase / 5, "♥", HEART))


def ball(rects, x, y, w, h):
    """A snowball in the box (x, y, w, h): a blue-grey rim round a white middle,
    rounded off row by row."""
    rim_w, rim_h = min(0.4, w * 0.15), min(0.3, h * 0.15)
    for bx, by, bw, bh, colour in ((x, y, w, h, SNOW_EDGE), (x + rim_w, y + rim_h, w - 2 * rim_w, h - 2 * rim_h, SNOW)):
        rows = max(3, round(bh / 0.25))
        for i in range(rows):
            v = abs(2 * (i + 0.5) / rows - 1)
            half = bw / 2 * (1 - v ** 2.5) ** 0.4
            rects.append((bx + bw / 2 - half, by + i * bh / rows, half * 2, bh / rows + 0.01, colour))


def disc(rects, cx, cy, r, colour):
    """A roughly round blob of radius r (in units, width-wise) centred at (cx, cy),
    stacked from rows so it looks round despite the tall units."""
    rows = max(2, round(r * 2 * 6 / 13 / 0.25))
    height = r * 2 * 6 / 13
    for i in range(rows):
        dy = -height / 2 + (i + 0.5) * height / rows
        half = (max(0.0, r * r - (dy * 13 / 6) ** 2)) ** 0.5
        if half > 0.05:
            rects.append((cx - half, cy + dy - height / rows / 2, half * 2, height / rows + 0.01, colour))


def oval(cx, cy, r, colour, sides=28):
    """A smooth round shape for `turned` (r is its radius across, like disc's)."""
    return ("poly", [(cx + r * math.cos(2 * math.pi * k / sides), cy + r * 6 / 13 * math.sin(2 * math.pi * k / sides))
                     for k in range(sides)], colour)


def turned(shapes, px, py, degrees, row=1 / 13):
    """Shapes turned `degrees` clockwise on screen about the point (px, py),
    redrawn as strips one screen pixel tall, so a cup or a teapot tips smoothly
    instead of in steps. A shape is a rectangle (x, y, w, h, colour) or an
    outline ("poly", [(x, y), ...], colour) such as `oval` makes; outlines must
    have no dents. The turn is worked out in screen pixels (a unit is 6 x 13),
    so nothing gets squashed. Each shape's strips stay together and in order,
    so what was in front stays in front."""
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    out = []
    for shape in shapes:
        if shape[0] == "poly":
            points, colour = shape[1], shape[2]
        elif not degrees:
            out.append(shape)
            continue
        else:
            x, y, w, h, colour = shape
            points = ((x, y), (x + w, y), (x + w, y + h), (x, y + h))
        corners = []
        for cx, cy in points:
            dx, dy = (cx - px) * 6, (cy - py) * 13
            corners.append((px + (dx * c - dy * s) / 6, py + (dx * s + dy * c) / 13))
        ys = [q[1] for q in corners]
        for r in range(math.floor(min(ys) / row), math.ceil(max(ys) / row)):
            mid = (r + 0.5) * row
            xs = [x0 + (mid - y0) * (x1 - x0) / (y1 - y0)
                  for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]) if min(y0, y1) <= mid < max(y0, y1)]
            if len(xs) >= 2 and max(xs) - min(xs) > 0.05:
                out.append((min(xs), r * row, max(xs) - min(xs), row * 1.2, colour))  # a hair taller: no seams when scaled
    return out


def turn_point(x, y, px, py, degrees):
    """Where the point (x, y) ends up when turned like `turned` does."""
    a = math.radians(degrees)
    dx, dy = (x - px) * 6, (y - py) * 13
    return px + (dx * math.cos(a) - dy * math.sin(a)) / 6, py + (dx * math.sin(a) + dy * math.cos(a)) / 13


def paw(front, px, py):
    """One of his paws in front of him, with a darker edge so it shows on his body."""
    front += [(px - 0.12, py - 0.06, 1.44, 0.78, BODY_SHADE), (px, py, 1.2, 0.62, BODY)]


def along(t, keys):
    """Where a moving thing is at tick t: `keys` are (tick, value, value, ...)
    stops, and it moves in a straight line from one stop to the next."""
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0) if t1 > t0 else 1
            return [u + (v - u) * k for u, v in zip(a, b)]
    return list(keys[-1][1:])
