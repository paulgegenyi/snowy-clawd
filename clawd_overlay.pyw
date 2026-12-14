"""Clawd on the Claude desktop app.

A little pixel Clawd in a see-through window of his own over the Claude app's
window. He starts in the top right, you can drag him anywhere over the Claude
window, and a right-click opens his menu: pick what he does, turn the snow on
or off, or open the settings panel. Picking him up and clicking him each get a
reaction matched to what he was doing (picked_up() and petted()), after which
he goes back to it.

What he does:
  - "Surprise me" (the default): a bit of everything. While Claude Code is
    working in any chat (one of its conversation files is being written) he
    types on his laptop and celebrates when it stops; otherwise he switches
    between all his activities, keeping each one for the time set in the panel.
  - Or one scene kept on a loop: by the fireplace in a blanket, sipping or
    holding hot chocolate, watching the Christmas lights, asleep in bed, or any
    of his other activities.
He shows while Claude (or the settings panel, or his menu) is the window in
front, and stays inside the Claude window; with "on top of every window" on he
shows whatever is in front and can be dragged anywhere on the screen. Clicks
anywhere but on him go to the window beneath. While he is carried, his scene
(fireplace, lights, bed...) comes along, so you see the room he will take, and
when he is put down he is straight back in it. It stops by itself when Claude
has been closed for 30 seconds.

Run (no console window):
    pythonw clawd_overlay.pyw          turn Clawd on, or off if he is already on
    pythonw clawd_overlay.pyw start    turn him on (does nothing if already on)
    pythonw clawd_overlay.pyw stop     turn him off
His spot is kept in clawd_spot.json, his scene in settings.json and what he is
doing in clawd_status.json, all in %USERPROFILE%\\.claude\\snowy-clawd. Window
helpers come from snow_overlay.pyw beside this file.
"""

import ctypes
import ctypes.wintypes as wt
import importlib.util
import json
import os
import random
import subprocess
import sys
import time
import tkinter as tk

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECTS = os.path.expanduser("~/.claude/projects")

_spec = importlib.util.spec_from_file_location("snow_overlay", os.path.join(HERE, "snow_overlay.pyw"))
snow = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(snow)

PID_FILE = snow.CLAWD_PID_FILE
SPOT_FILE = os.path.join(snow.DATA, "clawd_spot.json")
STATUS_FILE = os.path.join(snow.DATA, "clawd_status.json")

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
GWL_EXSTYLE = -20
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
GA_ROOT = 2
CREATE_NO_WINDOW = 0x08000000

KEY = "#0a0b0c"
TICK_MS = 110
ROOM_U = (40, 9)          # his room, in his pixels (u)
CX, CY = 1, 3             # his own top-left in the room, in u
WORKING_SECONDS = 20      # a conversation file written this recently means Claude is working

BODY = "#d97757"
EYE = "#1f1e1d"
HAT = "#c8414b"
CUFF = "#9e2f38"
POM = "#efe9df"
STEEL = "#c9ced6"
FRAME = "#4a505a"
SCREEN = "#1b2230"
WOOD = "#8b5a3c"
WOOD_TOP = "#a9714e"
MUG = "#c8414b"
COFFEE = "#5a3420"
STEAM = "#b9c3cf"
BOOK = "#3b6ea8"
PAGE = "#f6f1e6"
PAGE_2 = "#fffaf0"
SNOW = "#f5f8fc"
SNOW_EDGE = "#9fb0c4"
CARROT = "#f08a24"
PINE = "#2f8f4e"
PINE_DARK = "#226b3a"
TRUNK = "#7a4a2a"
GOLD = "#f2c94c"
HEART = "#ff6b8b"
ZZZ = "#8ab4f8"
NOTE = "#b48cf2"
DONE = "#5fb36b"
ICE = "#8fc1ea"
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

# What the menu and the panel offer: the first six in the menu itself, the rest under "More".
SCENES = [
    ("auto", "Surprise me (a bit of everything)"),
    ("fireplace", "By the fireplace, in a blanket"),
    ("cocoa_sip", "Sipping hot chocolate"),
    ("cocoa_hold", "Holding hot chocolate"),
    ("lights", "Watching the Christmas lights"),
    ("bed", "Asleep in bed"),
    ("type", "Typing on his laptop"),
    ("tree", "Decorating the tree"),
    ("snowman", "Building a snowman"),
    ("catch", "Catching a snowflake"),
    ("coffee", "Drinking coffee"),
    ("read", "Reading a book"),
    ("dance", "Dancing"),
    ("sleep", "Napping in his beanie"),
    ("wave", "Waving"),
]
IDLE = [
    ("wave", 1), ("sleep", 1), ("hop", 1), ("coffee", 1.2), ("read", 1.2), ("dance", 1.1),
    ("catch", 1.1), ("snowman", 1.2), ("tree", 1.4), ("think", 0.7), ("walk", 1.1), ("yawn", 0.5),
    ("fireplace", 1.5), ("cocoa_sip", 1.4), ("cocoa_hold", 1.2), ("lights", 1.4), ("bed", 1.1),
]
LENGTH = {
    "look": (18, 35), "wave": (28, 34), "sleep": (80, 120), "hop": (28, 28), "coffee": (64, 64),
    "read": (70, 100), "dance": (54, 72), "catch": (60, 60), "snowman": (96, 96), "tree": (110, 110),
    "think": (40, 40), "walk": (45, 45), "yawn": (30, 30), "type": (80, 80), "celebrate": (36, 36),
    "pet": (26, 26), "dangle": (10**9, 10**9),
    "fireplace": (48, 48), "cocoa_sip": (70, 70), "cocoa_hold": (40, 40), "lights": (60, 60), "bed": (84, 84),
}
HOLD = {"snowman", "tree", "catch"}          # these build up, then keep the finished picture
ONCE = {"look", "celebrate", "pet", "dangle"}  # these play once, never on a loop


def mix(n):
    n &= 0xFFFFFFFF
    n = ((n ^ 0x9E3779B9) * 0x85EBCA6B) & 0xFFFFFFFF
    n ^= n >> 13
    n = (n * 0xC2B2AE35) & 0xFFFFFFFF
    return n ^ (n >> 16)


def begin(act, working, ticks=None):
    low, high = LENGTH[act]
    length = random.randint(low, high)
    if ticks and act not in ONCE:
        length = max(ticks, low) if act in HOLD else ticks
    return {"act": act, "at": 0, "len": length, "working": working, "seed": random.randint(0, 9999)}


def react(kind, state):
    """Start a pickup ("dangle") or a click ("pet") that keeps the scene he was
    in, frozen where it was, so he can go straight back into it."""
    base = state.get("resume") if state["act"] in ("pet", "dangle") else state
    base = base or begin("look", state["working"])
    low, high = LENGTH[kind]
    return {"act": kind, "at": 0, "len": random.randint(low, high), "working": state["working"],
            "seed": base["seed"], "from": base["act"], "resume": base}


def origin_of(state):
    """The scene he is in, also while picked up or clicked."""
    if state["act"] in ("pet", "dangle"):
        return state.get("from") or "look"
    return state["act"]


def resume(state, working, mode):
    """Back into the scene a pickup or a click interrupted, where it left off."""
    base = state.get("resume")
    if base is None or (mode != "auto" and base["act"] != mode):
        return begin(mode if mode != "auto" else "look", working)
    return dict(base, working=working)


def scene_time(state):
    """Where a scene's own animation is: looping scenes wrap, building ones
    (snowman, tree) keep their finished picture."""
    act, at = state["act"], state["at"]
    cycle = LENGTH[act][0]
    if act in ONCE or act == "type":
        return at
    return min(at, cycle - 1) if act in HOLD else at % cycle


def pick_idle(previous):
    if previous != "look":
        return "look"
    roll = random.random() * sum(weight for _, weight in IDLE)
    for act, weight in IDLE:
        roll -= weight
        if roll <= 0:
            return act
    return "wave"


def advance(state, working, dragging, mode="auto", change_ticks=None):
    nxt = dict(state, at=state["at"] + 1)
    if dragging:
        return nxt if nxt["act"] == "dangle" else react("dangle", state)
    if nxt["act"] == "dangle":
        return resume(state, working, mode)
    if nxt["act"] == "pet":
        return nxt if nxt["at"] < nxt["len"] else resume(state, working, mode)
    if mode != "auto":
        if nxt["act"] != mode:
            return begin(mode, working)
        nxt["working"] = working
        return nxt
    if working and nxt["act"] != "type":
        return begin("type", working)
    if not working and state["working"]:
        return begin("celebrate", working)
    if nxt["at"] >= nxt["len"]:
        if working:
            return dict(begin("type", working), seed=state["seed"] + 3)
        return begin(pick_idle(nxt["act"]), working, change_ticks)
    nxt["working"] = working
    return nxt


# ---- Drawing: the same Clawd as the in-app add-on, in his tall pixels ----

def draw_clawd(rects, p):
    x = p["x"]
    y = p["y"] + (0.6 if p["legs"] == "tuck" else 0)
    s = 0.75 if p.get("squish") else 0

    def push(rx, ry, w, h, color=BODY):
        rects.append((rx, ry, w, h, color))

    for lx in (4, 6, 11, 13):
        first = lx in (4, 11)
        h = 1
        if p["legs"] == "tuck":
            h = 0.4
        elif (p["legs"] == "stepA" and first) or (p["legs"] == "stepB" and not first):
            h = 0.5
        elif p["legs"] == "dangleA":
            h = 1.6 if first else 1
        elif p["legs"] == "dangleB":
            h = 1 if first else 1.6
        push(x + lx, y + 4, 1, h)

    if s:
        push(x + 2, y + s, 14, 4 - s)
    else:
        push(x + 3, y, 12, 4)

    def arm(right, kind):
        near = x + 15 if right else x + 2
        if kind == "side":
            push(x + 15 if right else x + 1, y + 2 + s / 2, 2, 1)
        elif kind == "up":
            push(near, y - 0.5 + s, 1, 3)
        elif kind == "out":
            push(x + 15 if right else x, y + 1.25 + s / 2, 3, 1)
        elif kind == "type":
            push(x + 15 if right else x - 1, y + 2.5, 4, 1)
        elif kind == "lift":
            push(x + 15 if right else x - 1, y + 1.75, 4, 1)
        elif kind == "hold":
            push(x + 15 if right else x, y + 2, 3, 1)
        elif kind == "down":
            push(near, y + 2 + s / 2, 1, 2)

    arm(False, p["left"])
    arm(True, p["right"])

    e1, e2, ey = x + 5, x + 12, y + 1 + s

    def eye(ex, eyy, w=1, h=1):
        push(ex, eyy, w, h, EYE)

    eyes = "closed" if p.get("blink") else p["eyes"]
    if eyes == "open":
        eye(e1, ey); eye(e2, ey)
    elif eyes == "left":
        eye(e1 - 1, ey); eye(e2 - 1, ey)
    elif eyes == "right":
        eye(e1 + 1, ey); eye(e2 + 1, ey)
    elif eyes == "up":
        eye(e1, ey - 0.6); eye(e2, ey - 0.6)
    elif eyes == "down":
        eye(e1, ey + 0.75); eye(e2, ey + 0.75)
    elif eyes == "closed":
        eye(e1 - 0.5, ey + 0.55, 2, 0.4); eye(e2 - 0.5, ey + 0.55, 2, 0.4)
    elif eyes == "happy":
        for ex in (e1, e2):
            eye(ex - 0.75, ey + 0.5, 0.75, 0.5); eye(ex, ey, 1, 0.5); eye(ex + 1, ey + 0.5, 0.75, 0.5)
    elif eyes == "squint":
        eye(e1 - 0.5, ey - 0.25, 0.75, 0.45); eye(e1 + 0.25, ey + 0.25, 0.75, 0.45); eye(e1 - 0.5, ey + 0.75, 0.75, 0.45)
        eye(e2 + 0.75, ey - 0.25, 0.75, 0.45); eye(e2, ey + 0.25, 0.75, 0.45); eye(e2 + 0.75, ey + 0.75, 0.75, 0.45)
    elif eyes == "wide":
        eye(e1 - 0.25, ey - 0.25, 1.5, 1.5); eye(e2 - 0.25, ey - 0.25, 1.5, 1.5)
    elif eyes == "wink":
        eye(e1 - 0.5, ey + 0.55, 2, 0.4); eye(e2, ey + 0.2, 1, 0.8)
    elif eyes == "sleepy":
        eye(e1, ey + 0.45, 1, 0.55); eye(e2, ey + 0.45, 1, 0.55)
    elif eyes == "big":
        for ex in (e1, e2):
            eye(ex - 0.4, ey - 0.5, 1.8, 1.6)
            push(ex - 0.2, ey - 0.35, 0.55, 0.45, "#ffffff")
            push(ex + 0.75, ey + 0.6, 0.5, 0.4, p.get("glint", GOLD))
    if p.get("mouth"):
        push(x + 8, y + 2.5, 2, 1, EYE)
    if p.get("mouth_o"):
        push(x + 8.5, y + 2.75, 1, 0.55, EYE)
    if p.get("hat") == "night":
        push(x + 5, y - 1.5 + s, 8, 1.25, CAP)
        push(x + 4, y - 0.5 + s, 10, 0.75, CAP_CUFF)
        push(x + 12.5, y - 1.2 + s, 2.2, 0.6, CAP)
        push(x + 14.5, y - 1.0 + s, 1, 0.6, POM)
    elif p.get("hat"):
        push(x + 5, y - 1.5 + s, 8, 1.25, HAT)
        push(x + 4, y - 0.5 + s, 10, 0.75, CUFF)
        push(x + 8, y - 2.25 + s, 2, 0.75, POM)


def draw_laptop(rects, glyphs, t, seed, typing):
    rects += [(20, 6.75, 10, 1.25, WOOD), (20, 6.75, 10, 0.4, WOOD_TOP), (19.5, 6.25, 11, 0.5, STEEL),
              (21, 2, 8, 4.25, FRAME), (21.75, 2.6, 6.5, 3.05, SCREEN)]
    line = t // 5 + seed
    for row in range(4):
        n = line + row
        indent = (mix(n * 5) % 3) * 0.75
        length = 1 + mix(n) % 4
        if row == 3 and typing:
            length = min(length, t % 5 + 1)
        rects.append((22.25 + indent, 2.9 + row * 0.65, min(length, 5.5 - indent), 0.4, CODE[mix(n * 7) % len(CODE)]))
    if typing:
        phase, which = t % 16, t // 16 + seed
        if phase < 10:
            glyphs.append((22 + which % 5, 1.3 - phase * 0.13, CODE_CHARS[mix(which) % len(CODE_CHARS)], CODE[mix(which * 3) % len(CODE)]))


def ball(rects, x, y, w, h):
    rects += [(x, y, w, h, SNOW_EDGE), (x + 0.4, y + 0.35, w - 0.8, h - 0.7, SNOW)]


def draw_snowman(rects, stage):
    if stage >= 1:
        ball(rects, 21, 5, 8, 3)
    if stage >= 2:
        ball(rects, 22, 2.75, 6, 2.6)
    if stage >= 3:
        ball(rects, 23, 0.75, 4, 2.3)
    if stage >= 4:
        rects += [(23.75, 1.4, 0.75, 0.6, EYE), (25.5, 1.4, 0.75, 0.6, EYE), (26.25, 2, 1.25, 0.5, CARROT),
                  (24.6, 3.4, 0.8, 0.6, EYE), (24.6, 4.4, 0.8, 0.6, EYE)]


def draw_tree(rects, glyphs, ornaments, star, t):
    rects += [(28, 7.25, 1.5, 0.75, TRUNK), (24.75, 5.5, 8, 1.75, PINE), (25.75, 3.75, 6, 1.75, PINE),
              (26.75, 2, 4, 1.75, PINE), (27.75, 0.75, 2, 1.25, PINE), (24.75, 6.85, 8, 0.4, PINE_DARK),
              (25.75, 5.1, 6, 0.4, PINE_DARK), (26.75, 3.35, 4, 0.4, PINE_DARK)]
    for i in range(ornaments):
        ox, oy = ORNAMENT_SPOTS[i]
        rects.append((ox, oy, 0.75, 0.6, ORNAMENTS[i]))
    if star:
        rects.append((28.25, 0, 1, 0.75, GOLD))
        if t % 8 < 4:
            glyphs.append((30, 0, "✦", GOLD))


def draw_fireplace(rects, t):
    rects.append((22, 2.0, 14, 7.0, BRICK))
    for band in range(7):
        top = 2.0 + band
        rects.append((22, top + 0.88, 14, 0.12, MORTAR))
        start = 23.4 if band % 2 else 24.9
        joint = start
        while joint < 36:
            rects.append((joint, top, 0.18, 0.88, MORTAR))
            joint += 3
    rects += [(24.5, 3.9, 9, 5.1, SOOT), (25, 4.3, 8, 4.7, FIREBACK),
              (21, 1.2, 16, 0.55, WOOD_TOP), (21.4, 1.75, 15.2, 0.35, WOOD), (21.5, 8.7, 15, 0.3, HEARTH)]
    for sx, colour in ((22.6, HAT), (34.0, PINE)):
        rects += [(sx, 2.1, 1.3, 1.5, colour), (sx, 3.35, 2.0, 0.65, colour), (sx - 0.1, 2.1, 1.5, 0.45, POM)]
    rects += [(25.6, 8.15, 6.8, 0.55, LOG), (26.6, 7.75, 4.8, 0.45, LOG_LIGHT)]
    for i, fx in enumerate((25.9, 27.4, 28.9, 30.4)):
        h = 1.5 + (mix((t // 2) * 13 + i * 7) % 6) * 0.3
        base = 7.8
        rects += [(fx, base - h, 1.5, h, FLAME_RED), (fx + 0.35, base - h * 0.68, 0.8, h * 0.68, FLAME_ORANGE),
                  (fx + 0.55, base - h * 0.36, 0.4, h * 0.36, FLAME_YELLOW)]
    if (t // 4) % 2 == 0:
        rects.append((26.5 + mix(t // 4) % 5, 4.7 - (t % 4) * 0.2, 0.3, 0.2, FLAME_YELLOW))


def draw_blanket(front, x, y, breathe=False, swing=0):
    """A red plaid blanket wrapped round him like a hood, his face peeking out,
    his paws holding it shut at the front, a fringe along the hem."""
    lift = 0.15 if breathe else 0.0
    hood = y - 0.85 - lift
    front += [(x + 3.6, hood, 10.8, 0.5, BLANKET), (x + 2.4, hood + 0.4, 13.2, 0.85, BLANKET),
              (x + 1.6, hood + 1.1, 2.3, 2.4, BLANKET), (x + 14.1, hood + 1.1, 2.3, 2.4, BLANKET),
              (x + 3.6, hood, 10.8, 0.18, BLANKET_FOLD), (x + 3.9, y + 0.3 - lift, 10.2, 0.16, BLANKET_DARK)]
    for top, bottom, inset in ((y + 2.15 - lift, y + 3.05, 1.4), (y + 3.0, y + 4.0, 0.9), (y + 3.95, y + 5.0, 0.4)):
        front.append((x + inset, top, 18 - 2 * inset, bottom - top, BLANKET))
    for gx in (x + 2.8, x + 5.6, x + 12.4, x + 15.2):
        front.append((gx, y + 2.3 - lift, 0.3, 2.45 + lift, BLANKET_DARK))
    for gy in (y + 2.9, y + 3.9):
        front.append((x + 1.0, gy, 16, 0.14, BLANKET_DARK))
    for gx in (x + 4.2, x + 13.8):
        front.append((gx, y + 2.3 - lift, 0.18, 2.45 + lift, TARTAN))
    front.append((x + 0.9, y + 3.42, 16.2, 0.1, TARTAN))
    front += [(x + 4.6, hood + 0.55, 0.18, 0.7, TARTAN), (x + 13.2, hood + 0.55, 0.18, 0.7, TARTAN)]
    for k, edge in enumerate((y + 2.2, y + 3.0, y + 3.8)):
        front.append((x + 9.0 + k * 0.35, edge, 0.35, 0.85, BLANKET_FOLD))
    front += [(x + 7.7, y + 2.35 - lift, 0.9, 0.55, BODY), (x + 9.8, y + 2.35 - lift, 0.9, 0.55, BODY),
              (x + 0.4, y + 4.8, 17.2, 0.22, BLANKET_LINE)]
    for k in range(14):
        front.append((x + 0.8 + k * 1.2 + swing * (0.25 if k % 2 else 0.15), y + 5.02, 0.32, 0.4 if k % 2 else 0.3, BLANKET_LINE))


def draw_cocoa(front, mx, my, t, steaming):
    """A cream Christmas mug with red stripes, hot chocolate and two marshmallows."""
    front += [(mx - 0.2, my - 0.1, 3.9, 2.75, MUG_EDGE), (mx, my, 3.5, 2.5, MUG_CREAM),
              (mx, my + 0.95, 3.5, 0.3, HAT), (mx, my + 1.65, 3.5, 0.3, HAT),
              (mx + 3.5, my + 0.45, 0.9, 0.35, MUG_EDGE), (mx + 4.05, my + 0.45, 0.35, 1.4, MUG_EDGE),
              (mx + 3.5, my + 1.5, 0.9, 0.35, MUG_EDGE),
              (mx + 0.25, my, 3.0, 0.45, COCOA), (mx + 0.45, my - 0.2, 0.8, 0.4, MARSH), (mx + 1.9, my - 0.15, 0.8, 0.35, MARSH)]
    if steaming:
        for i in range(3):
            phase = (t + i * 11) % 33
            if phase < 26:
                front.append((mx + 0.3 + i * 1.1 + (0.4 if (phase // 5) % 2 else 0), my - 0.6 - phase * 0.09, 0.6, 0.35, STEAM))


def wire_y(x):
    k = (x % 20) / 20
    return 0.3 + 1.3 * 4 * k * (1 - k)


def draw_lights(rects, glyphs, t, flash=None):
    for step in range(80):
        x = step * 0.5
        rects.append((x, wire_y(x + 0.25), 0.5, 0.2, WIRE))
    for i in range(15):
        bx = 1.5 + 2.6 * i
        by = wire_y(bx + 0.4) + 0.15
        rects += [(bx + 0.1, by, 0.6, 0.3, SOCKET), (bx, by + 0.3, 0.8, 0.8, flash or LIGHTS[(i + t // 5) % len(LIGHTS)])]
        if (i * 5 + t // 3) % 9 == 0:
            rects.append((bx + 0.15, by + 0.4, 0.3, 0.25, "#ffffff"))
    which = (t // 4) % 15
    if (t // 4) % 3 == 0:
        glyphs.append((1.5 + 2.6 * which + 0.9, wire_y(1.5 + 2.6 * which) + 0.6, "✦", LIGHTS[(which + t // 5) % len(LIGHTS)]))


def draw_bed(rects, front, breathe, snug=False, empty=False):
    """The bed; `empty` while he is lifted out of it hugging his pillow: no
    pillow, and the quilt drawn behind him."""
    rects += [(1.2, 1.8, 1.6, 7.2, WOOD), (1.0, 1.4, 2.0, 0.5, WOOD_TOP), (31, 4.6, 1.6, 4.4, WOOD),
              (30.8, 4.2, 2.0, 0.5, WOOD_TOP)]
    if not empty:
        rects += [(3.4, 2.9, 6.0, 2.2, PILLOW), (3.4, 4.8, 6.0, 0.3, PILLOW_SHADE)]
    else:
        front = rects
    top = 5.45 - (0.2 if breathe else 0) - (0.3 if snug else 0)
    front += [(2.8, 6.6, 28.2, 0.9, MATTRESS), (2.8, 7.5, 28.2, 0.8, WOOD), (3.2, 8.3, 0.8, 0.7, WOOD),
              (29.8, 8.3, 0.8, 0.7, WOOD), (5.4, top, 25.6, 6.9 - top, QUILT_A)]
    patch = 5.4
    while patch < 30:
        front.append((patch, top + 0.4, 1.6, 6.9 - top - 0.4, QUILT_B))
        patch += 3.2
    front.append((5.4, top, 25.6, 0.4, SHEET))


def float_hearts(glyphs, t, spots, start=0):
    for i, (hx, hy) in enumerate(spots):
        phase = t - start - i * 5
        if 0 <= phase < 16:
            glyphs.append((hx, hy - phase / 5, "♥", HEART))


def tree_progress(t):
    return min(len(ORNAMENT_SPOTS), max(0, (t - 10) // 11)), t >= 92


def snowman_stage(t):
    return 1 if t < 18 else 2 if t < 36 else 3 if t < 54 else 4


def picked_up(base, t, p, rects, front, glyphs):
    """Dangling from the pointer, matched to the scene he was lifted out of.
    The scene itself (fireplace, lights, bed, desk, tree, snowman) comes along,
    so it is clear how much room he will take where he is put down."""
    origin, live, bt = base["act"], base["at"] + t, scene_time(base)
    x, y = p["x"], p["y"]
    p.update(left="up", right="up", eyes="squint", legs="dangleA" if (t // 2) % 2 else "dangleB")
    slow_legs = "dangleA" if (t // 6) % 2 else "dangleB"
    if origin == "fireplace":
        draw_fireplace(rects, live)
        p.update(x=x + 2 + ((0.25 if t % 2 else -0.25) if t < 10 else 0), left="none", right="none",
                 eyes="wide" if t < 6 else "closed")
        draw_blanket(front, p["x"], y, swing=1 if (t // 3) % 2 else -1)
        glyphs.append((x + 15, 0.4, "brr!", ICE))
    elif origin == "cocoa_sip":
        p.update(left="side", right="hold", eyes="closed", legs=slow_legs, hat=True)
        draw_cocoa(front, x + 17.0, y + 0.5, t, False)
        for i in range(2):
            phase = (t + i * 6) % 12
            front.append((x + 17.6 + i * 1.6, y + 3.1 + phase * 0.35, 0.4, 0.35, COCOA))
        glyphs.append((x + 22.5, 0.4, "slurp", COCOA))
    elif origin == "cocoa_hold":
        p.update(eyes="up", hat=True)
        draw_cocoa(front, x + 7.2 + (0.3 if (t // 3) % 2 else -0.3), y - 2.65, t, True)
        glyphs.append((x + 17.5, 1.0, "my cocoa!", HAT))
    elif origin == "coffee":
        p.update(left="side", right="hold")
        mx, my = x + 17.5, y + 1.25
        front += [(mx, my, 3, 2.25, MUG), (mx, my, 3, 0.55, COFFEE), (mx + 3, my + 0.5, 0.75, 1, MUG)]
        for i in range(2):
            phase = (t + i * 5) % 10
            front.append((mx + 0.4 + i * 1.4, my + 2.4 + phase * 0.35, 0.4, 0.35, COFFEE))
        glyphs.append((x + 22, 0.3, "careful!", BODY))
    elif origin == "lights":
        draw_lights(rects, glyphs, live)
        x += 10
        p.update(x=x, right="out", eyes="big", glint=LIGHTS[t % len(LIGHTS)])
        sway = 0.4 if (t // 3) % 2 else -0.4
        for k in range(7):
            wx, wy = x + 18 + k * 0.5 + sway * k / 6, y + 1.6 + k * 0.6
            front.append((wx, wy, 0.5, 0.2, WIRE))
            if k % 2:
                front += [(wx, wy + 0.2, 0.6, 0.25, SOCKET), (wx - 0.1, wy + 0.45, 0.8, 0.75, LIGHTS[(k + t) % len(LIGHTS)])]
    elif origin == "bed":
        draw_bed(rects, front, False, empty=True)
        x += 2
        p.update(x=x, eyes="closed", hat="night", left="none", right="none", legs=slow_legs)
        front += [(x + 2.4, y + 1.9, 13.2, 2.0, PILLOW), (x + 2.4, y + 3.6, 13.2, 0.3, PILLOW_SHADE),
                  (x + 1.8, y + 2.4, 1.0, 0.7, BODY), (x + 15.2, y + 2.4, 1.0, 0.7, BODY)]
        for i in range(3):
            phase = (t + i * 14) % 42
            if phase < 30:
                glyphs.append((x + 17 + phase / 8, 2.4 - phase / 12, "z" if phase < 15 else "Z", ZZZ))
    elif origin == "sleep":
        p.update(eyes="sleepy" if (t // 8) % 2 else "closed", hat=True, left="down", right="down", legs=slow_legs)
        glyphs.append((x + 17, 0.8, "huh?", ZZZ))
    elif origin in ("type", "celebrate"):
        draw_laptop(rects, glyphs, live, base["seed"], False)
        p.update(left="up", right="out", eyes="wide")
        glyphs.append((x + 15.5, 0.4, "brb!", CODE[0]))
    elif origin == "tree":
        ornaments, _ = tree_progress(bt)
        draw_tree(rects, glyphs, ornaments, False, live)
        p.update(left="side", right="up", hat=True)
        front.append((x + 14.9, y - 1.6, 1.2, 0.9, GOLD))
        if t % 6 < 3:
            glyphs.append((x + 16.4, 0.2, "✦", GOLD))
        glyphs.append((x + 17.5, 0.0, "the star!", GOLD))
    elif origin == "snowman":
        draw_snowman(rects, snowman_stage(bt))
        p.update(left="out", right="out", eyes="wide", hat=True)
        ball(front, x - 0.7, y + 0.9, 1.6, 1.1)
        ball(front, x + 17.1, y + 0.9, 1.6, 1.1)
        glyphs.append((x + 16.5, 0.0, "eep!", ICE))
    elif origin == "catch":
        p.update(left="out", right="out", eyes="up", hat=True)
        front.append((x + 8.75 + (0.25 if (t // 4) % 2 else -0.25), y - 2.9, 0.75, 0.6, ICE))
        glyphs.append((x + 17.5, 0.6, "whoa!", ICE))
    elif origin == "read":
        p.update(eyes="up")
        front += [(x + 2, y - 1.3, 14, 0.55, BOOK), (x + 3, y - 1.6, 5.6, 0.45, PAGE),
                  (x + 9.4, y - 1.6, 5.6, 0.45, PAGE_2), (x + 8.6, y - 1.6, 0.8, 0.85, BOOK)]
        glyphs.append((x + 17.5, 0.6, "hey!", BOOK))
    elif origin == "dance":
        p.update(legs="dangleA" if t % 2 else "dangleB", left="up" if (t // 2) % 2 else "out",
                 right="out" if (t // 2) % 2 else "up", eyes="happy")
        for i in range(2):
            phase = (t + i * 7) % 14
            glyphs.append((x + 18 + i * 3, 2.5 - phase / 7, "♫" if i else "♪", NOTE))
        glyphs.append((x + 17.5, 0.2, "wheee", NOTE))
    elif origin == "wave":
        p.update(left="up" if (t // 2) % 2 else "out", right="side", eyes="happy")
        glyphs.append((x + 17, 0.5, "bye!", BODY))
    elif origin == "hop":
        p.update(legs="tuck", squish=(t // 3) % 2 == 1, eyes="happy")
        glyphs.append((x + 17, 0.5, "boing!", BODY))
    elif origin == "think":
        p.update(eyes="up", left="side", right="up")
        glyphs.append((x + 16, 0.5, "hmm?", ZZZ))
    elif origin == "walk":
        p.update(legs="stepA" if t % 2 else "stepB", eyes="left" if (t // 4) % 2 else "right", left="side", right="side")
        glyphs.append((x + 17, 0.5, "...?", BODY))
    elif origin == "yawn":
        p.update(eyes="closed", mouth=True, legs=slow_legs)
        glyphs.append((x + 17, 0.8, "yawn~", ZZZ))
    else:
        glyphs.append((x + 17, 0.5, "!" if t < 8 else "wee!", BODY))


def petted(base, t, st, p, rects, front, glyphs):
    """What a click on him does, matched to the scene he is in."""
    origin, bt = base["act"], scene_time(base)
    x, y = p["x"], p["y"]
    hop = [0, -0.75, -1.5, -1.5, -0.75, 0]
    lift = hop[t] if t < len(hop) else 0
    if origin == "fireplace":
        p.update(x=x + 2, legs="tuck", left="none", right="none", eyes="happy")
        draw_fireplace(rects, t * 2)
        draw_blanket(front, p["x"], y + 0.6, breathe=t % 4 < 2)
        float_hearts(glyphs, t, [(x + 8, 2.3), (x + 11, 2.1), (x + 14, 2.3)])
    elif origin == "cocoa_sip":
        sipping = t < 14
        p.update(hat=True, right="hold", eyes="closed" if sipping else "happy")
        draw_cocoa(front, x + 17.0, y + 1.25 - (0.75 if sipping else 0), t, not sipping)
        if not sipping:
            front.append((x + 7.2, y + 2.15, 3.6, 0.3, COCOA))
            glyphs.append((x + 22, 0.5, "mmm", COCOA))
        float_hearts(glyphs, t, [(x + 24, 2.6)], start=12)
    elif origin == "cocoa_hold":
        mx, my = x + 17.5, y + 1.25
        p.update(hat=True, right="hold", eyes="up" if t < 11 else "happy")
        draw_cocoa(front, mx, my, t, True)
        arc = [0, -0.8, -1.5, -2.0, -2.3, -2.4, -2.3, -2.0, -1.5, -0.8, 0]
        if t < len(arc):
            front.append((mx + 1.3, my - 0.35 + arc[t], 0.8, 0.4, MARSH))
        float_hearts(glyphs, t, [(x + 23, 2.2), (x + 16, 0.8)], start=10)
    elif origin == "coffee":
        mx, my = x + 17.5, y + 1.25
        p.update(right="hold", eyes="happy")
        front += [(mx, my, 3, 2.25, MUG), (mx, my, 3, 0.55, COFFEE), (mx + 3, my + 0.5, 0.75, 1, MUG)]
        if t < 22:
            glyphs.append((mx + 0.6, my - 1.6 - t * 0.07, "♥", STEAM))
    elif origin == "lights":
        colour = LIGHTS[(t // 2) % len(LIGHTS)]
        p.update(x=x + 10, eyes="big", glint=colour, mouth_o=True, y=y + lift)
        draw_lights(rects, glyphs, t, flash=colour)
        for i, (sx, sy) in enumerate([(x + 9.5, 1.8), (x + 27.5, 2.0), (x + 18.5, 0.9)]):
            if (t + i * 3) % 8 < 4:
                glyphs.append((sx, sy, "✦", colour))
    elif origin == "bed":
        p.update(x=x + 2, y=y - 0.4, eyes="wink" if 4 <= t < 16 else "closed", hat="night",
                 left="none", right="none", legs="tuck")
        draw_bed(rects, front, False, snug=True)
        if 6 <= t < 24:
            glyphs.append((x + 19, 2.4 - (t - 6) / 9, "♥", HEART))
    elif origin == "sleep":
        p.update(eyes="sleepy" if 4 <= t < 14 else "closed", hat=True, legs="tuck", squish=t in (2, 3, 16, 17))
        glyphs.append((x + 17, 2.2, "mm…" if t < 16 else "z", ZZZ))
        float_hearts(glyphs, t, [(x + 19, 2.0)], start=6)
    elif origin in ("type", "celebrate"):
        draw_laptop(rects, glyphs, 0, st["seed"], False)
        rects += [(21.75, 2.6, 6.5, 3.05, SCREEN), (23.2, 3.1, 1.3, 0.6, HEART), (25.0, 3.1, 1.3, 0.6, HEART),
                  (23.2, 3.6, 3.1, 0.6, HEART), (23.8, 4.15, 1.9, 0.5, HEART), (24.4, 4.6, 0.7, 0.4, HEART)]
        p.update(y=y + lift, eyes="happy")
        glyphs.append((x + 29, 0, "✓", DONE))
    elif origin == "tree":
        ornaments, star = tree_progress(bt)
        draw_tree(rects, glyphs, ornaments, star, t)
        for i, (ox, oy) in enumerate(ORNAMENT_SPOTS[:ornaments]):
            rects.append((ox, oy, 0.75, 0.6, ORNAMENTS[(i + t // 2) % len(ORNAMENTS)]))
        for i, (sx, sy) in enumerate([(24.5, 2.5), (31.5, 4.0), (26.0, 5.5)]):
            if (t + i * 2) % 6 < 3:
                glyphs.append((sx, sy, "✦", GOLD))
        p.update(hat=True, y=y + lift, left="up", right="up", eyes="happy")
    elif origin == "snowman":
        draw_snowman(rects, snowman_stage(bt))
        p.update(hat=True, right="out" if (t // 3) % 2 else "side", eyes="happy")
        float_hearts(glyphs, t, [(27.5, 3.4), (23.5, 1.6)], start=2)
    elif origin == "catch":
        p.update(hat=True, eyes="happy", squish=t in (3, 4, 12, 13))
        front.append((x + 8.75, y - 2.9, 0.75, 0.6, ICE))
        if t % 6 < 3:
            glyphs.append((x + 10, 0, "✦", ICE))
        float_hearts(glyphs, t, [(x + 17, 2.6)], start=4)
    elif origin == "read":
        p.update(eyes="happy", left="down", right="down")
        front += [(x + 5, y + 2.4, 8, 1.9, BOOK), (x + 5.4, y + 2.75, 7.2, 0.25, PAGE)]
        float_hearts(glyphs, t, [(x + 6, 2.0), (x + 12, 1.8)], start=2)
    elif origin == "dance":
        p.update(eyes=["right", "open", "left", "open"][(t // 2) % 4] if t < 14 else "happy",
                 x=x + [0, 0.5, 0, -0.5][(t // 2) % 4], legs="stepA" if t % 2 else "stepB", left="up", right="up")
        for i in range(3):
            phase = (t + i * 5) % 15
            glyphs.append((x + 17 + i * 2, 2.5 - phase / 7, "♪♫♪"[i], NOTE))
        float_hearts(glyphs, t, [(x + 8, 0.6)], start=10)
    elif origin == "wave":
        p.update(left="up" if (t // 2) % 2 else "out", right="out" if (t // 2) % 2 else "up", eyes="happy")
        glyphs.append((x + 15.5, 0.5, "hi!!", BODY))
        float_hearts(glyphs, t, [(x + 20, 2.4)], start=6)
    elif origin == "hop":
        bounce = [0, -1, -2, -2.5, -2, -1, 0, 0, -0.75, -1.25, -0.75, 0]
        k = t % len(bounce)
        p.update(y=y + bounce[k], squish=k in (0, 6), eyes="happy", left="up" if bounce[k] < 0 else "side",
                 right="up" if bounce[k] < 0 else "side")
        float_hearts(glyphs, t, [(x + 17, 2.6)], start=4)
    elif origin == "think":
        p.update(eyes="wide" if t >= 6 else "up", right="up" if t >= 6 else "side")
        glyphs.append((x + 16, 0.5, "!" if t >= 6 else "?", GOLD if t >= 6 else ZZZ))
        if t >= 6 and t % 4 < 2:
            glyphs.append((x + 18, 0.2, "✦", GOLD))
    elif origin == "walk":
        p.update(eyes="open" if t < 6 else "happy", left="out" if (t // 3) % 2 else "up", legs="stand")
        glyphs.append((x + 16, 0.6, "oh, hi!", BODY))
    elif origin == "yawn":
        p.update(mouth=t < 10, eyes="closed" if t < 10 else "happy", left="up" if t < 10 else "side",
                 right="up" if t < 10 else "side")
        float_hearts(glyphs, t, [(x + 17, 2.4)], start=10)
    else:
        p.update(y=y + lift, eyes="happy")
        float_hearts(glyphs, t, [(x + 17, 3), (x, 3), (x + 19, 3)])


def scene(st):
    rects, front, glyphs = [], [], []
    raw, act = st["at"], st["act"]
    cycle = LENGTH[act][0]
    t = raw if act in ONCE or act == "type" else (min(raw, cycle - 1) if act in HOLD else raw % cycle)
    p = {"x": CX, "y": CY, "eyes": "open", "left": "side", "right": "side", "legs": "stand"}

    if act == "look":
        c = t % 40
        p["eyes"] = "open" if c < 10 else "left" if c < 18 else "open" if c < 24 else "right" if c < 32 else "open"
        p["blink"] = c in (36, 37)
    elif act == "wave":
        p["left"] = "up" if (t // 3) % 2 == 0 else "out"
        p["eyes"] = "happy"
        if t > 2:
            glyphs.append((CX + 15, 0.5, "hi!", BODY))
    elif act == "sleep":
        p.update(eyes="closed", hat=True, legs="tuck", squish=(t // 12) % 2 == 1)
        for i in range(3):
            phase = (t + i * 14) % 42
            if phase < 30:
                glyphs.append((CX + 17 + phase / 8, 3 - phase / 10, "z" if phase < 15 else "Z", ZZZ))
    elif act == "hop":
        arc = [0, 0, -0.5, -1, -1.5, -2, -2, -1.5, -1, -0.5, 0, 0, 0, 0]
        k = t % len(arc)
        p.update(y=CY + arc[k], squish=k == 11, eyes="happy")
        if p["y"] < CY:
            p.update(left="up", right="up")
    elif act == "coffee":
        sip = 30 <= t < 46
        mx, my = CX + 17.5, CY + 1.25 - (0.75 if sip else 0)
        p.update(right="hold", eyes="closed" if sip else "right" if t < 30 else "happy")
        front += [(mx, my, 3, 2.25, MUG), (mx, my, 3, 0.55, COFFEE), (mx + 3, my + 0.5, 0.75, 1, MUG)]
        puff = (t // 4) % 2
        front += [(mx + 1, my - 1, 0.75, 0.6, STEAM), (mx + (0.25 if puff else 1.75), my - 1.8, 0.75, 0.6, STEAM)]
        if 38 <= t < 56:
            glyphs.append((CX + 21.5, 2 - (t - 38) / 9, "♥", HEART))
    elif act == "read":
        p.update(eyes="down", left="down", right="down", blink=t % 40 == 37)
        front += [(CX + 3, CY + 3.25, 13, 1.75, BOOK), (CX + 4, CY + 2.75, 5, 1.5, PAGE),
                  (CX + 9, CY + 2.75, 0.75, 1.75, BOOK), (CX + 9.75, CY + 2.75, 5, 1.5, PAGE_2)]
        flip = t % 24
        if flip >= 18:
            front.append((CX + 14 - (flip - 18) * 0.9, CY + 2.25, 1, 0.5, PAGE_2))
    elif act == "dance":
        beat = t // 3
        p.update(x=CX + [0, 1, 0, -1][beat % 4], legs="stepA" if beat % 2 else "stepB",
                 left="up" if beat % 2 else "side", right="side" if beat % 2 else "up", eyes="happy")
        for i in range(2):
            phase = (t + i * 11) % 22
            glyphs.append((CX + 22 if i else CX + 19, 2.5 - phase / 10, "♫" if i else "♪", NOTE))
    elif act == "catch":
        land = 32
        p["hat"] = True
        if t < land:
            p["eyes"] = "right" if t < 16 else "up"
            k = t / land
            front.append((CX + 26 - k * 17 + ((t // 4) % 2) * 0.5, 0.2 + k * 0.4, 0.75, 0.6, ICE))
        else:
            front.append((CX + 8.75, CY - 2.9, 0.75, 0.6, ICE))
            p["eyes"] = "happy" if t < land + 22 else "up"
            if t < land + 14:
                glyphs.append((CX + 13, 0, "✦", GOLD))
    elif act == "snowman":
        stage = 1 if t < 18 else 2 if t < 36 else 3 if t < 54 else 4
        p.update(hat=True, right="out" if t < 54 and (t // 3) % 2 else "side", eyes="right" if t < 54 else "happy")
        draw_snowman(rects, stage)
        if raw % 18 < 6:
            glyphs.append((30, 0.5, "✦", GOLD))
    elif act == "tree":
        ornaments = min(len(ORNAMENT_SPOTS), max(0, (t - 10) // 11))
        star = t >= 92
        reaching = 10 <= t < 92 and (t - 10) % 11 < 4
        p.update(hat=True, right="out" if reaching else "side", eyes="happy" if star else "right" if reaching else "open")
        if star and raw % 10 < 5 and raw < 130:
            p.update(left="up", right="up")
        draw_tree(rects, glyphs, ornaments, star, raw)
    elif act == "think":
        p["eyes"] = "up" if t < 26 else "wide"
        glyphs.append((CX + 16, 0.5, "?" if t < 26 else "!", ZZZ if t < 26 else GOLD))
    elif act == "walk":
        path = [0, -1, 0, 1, 2, 3, 2, 1, 0]
        i = min(len(path) - 1, t // 5)
        here, ahead = path[i], path[min(len(path) - 1, i + 1)]
        p.update(x=CX + here, eyes="left" if ahead < here else "right" if ahead > here else "open",
                 legs="stepA" if (t // 2) % 2 else "stepB")
    elif act == "yawn":
        p.update(left="up", right="up", eyes="closed", mouth=t < 22)
        if 6 < t < 24:
            glyphs.append((CX + 17, 1, "~", ZZZ))
    elif act == "type":
        phase = t % 80
        thinking = phase >= 64
        draw_laptop(rects, glyphs, t, st["seed"], not thinking)
        if thinking:
            p["eyes"] = "up" if phase < 74 else "wide"
            glyphs.append((CX + 13, 0, "?" if phase < 74 else "!", ZZZ if phase < 74 else GOLD))
        else:
            p.update(right="type" if (t // 2) % 2 else "lift", eyes="right", blink=t % 31 == 30)
    elif act == "celebrate":
        arc = [0, -0.75, -1.5, -2, -2, -1.5, -0.75, 0, 0, 0, 0, 0]
        p.update(y=CY + arc[t % len(arc)], left="up", right="up", eyes="happy")
        draw_laptop(rects, glyphs, 0, st["seed"], False)
        for i, (gx, gy) in enumerate([(CX - 0.5, 1), (CX + 9, 0), (CX + 17, 0.5)]):
            if (t + i * 4) % 12 < 6:
                glyphs.append((gx, gy, "✦", GOLD))
        glyphs.append((CX + 29, 0, "✓", DONE))
    elif act in ("pet", "dangle"):
        base = st.get("resume") or {"act": st.get("from") or "look", "at": 0, "seed": st["seed"]}
        if act == "pet":
            petted(base, t, st, p, rects, front, glyphs)
        else:
            picked_up(base, t, p, rects, front, glyphs)
    elif act == "fireplace":
        p.update(x=CX + 2, legs="tuck", left="none", right="none", eyes="happy" if 30 <= t < 44 else "right",
                 blink=t in (20, 21))
        draw_fireplace(rects, raw)
        draw_blanket(front, p["x"], CY + 0.6, (raw // 12) % 2 == 1)
        if 30 <= t < 46 and mix(raw // 48) % 2 == 0:  # some of his happy moments, not all
            float_hearts(glyphs, t, [(p["x"] + 8, 2.3), (p["x"] + 11, 2.1)], start=30)
    elif act in ("cocoa_hold", "cocoa_sip"):
        lift, sipping = 0.0, False
        if act == "cocoa_sip":
            lift = (t - 24) * 0.15 if 25 <= t < 30 else 0.75 if 30 <= t < 44 else (48 - t) * 0.19 if 44 <= t < 48 else 0.0
            sipping = 28 <= t < 46
            eyes = "closed" if sipping else "happy" if t >= 48 else "right"
        else:
            eyes = "right" if t < 12 else "happy"
        p.update(hat=True, right="hold", eyes=eyes, blink=t == 8)
        draw_cocoa(front, CX + 17.5 - (0.5 if sipping else 0), CY + 1.25 - lift, raw, not sipping)
        if act == "cocoa_sip" and 48 <= t < 66:
            front.append((CX + 7.2, CY + 2.15, 3.6, 0.3, COCOA))
        if act == "cocoa_sip" and 50 <= t < 66:
            glyphs.append((CX + 23, 2.2 - (t - 50) / 9, "♥", HEART))
    elif act == "lights":
        p.update(x=CX + 10, eyes="big", glint=LIGHTS[(raw // 5 + 2) % len(LIGHTS)], mouth_o=t % 60 >= 40,
                 blink=t % 60 == 33)
        draw_lights(rects, glyphs, raw)
    elif act == "bed":
        breathe = (raw // 14) % 2 == 1
        p.update(x=CX + 2, y=CY - 0.4, eyes="closed", hat="night", left="none", right="none", legs="tuck")
        draw_bed(rects, front, breathe)
        for i in range(3):
            phase = (raw + i * 14) % 42
            if phase < 30:
                glyphs.append((CX + 19 + phase / 8, 2.6 - phase / 10, "z" if phase < 15 else "Z", ZZZ))
        glyphs.append((35, 0, "☾", GOLD))
        if (raw // 6) % 2:
            glyphs.append((37.5, 1.4, "✦", GOLD))

    draw_clawd(rects, p)
    return rects + front, glyphs


# ---- Is Claude working? ----

def claude_is_working():
    """True while any Claude Code conversation file was written in the last few seconds."""
    now = time.time()
    try:
        for folder in os.scandir(PROJECTS):
            if not folder.is_dir():
                continue
            for entry in os.scandir(folder.path):
                if entry.name.endswith(".jsonl") and now - entry.stat().st_mtime < WORKING_SECONDS:
                    return True
    except OSError:
        pass
    return False


# ---- One instance at a time, and starting the others ----

def read_pid():
    try:
        with open(PID_FILE, encoding="utf-8") as file:
            return int(file.read().strip())
    except (OSError, ValueError):
        return 0


def is_running(pid):
    if pid <= 0 or "python" not in os.path.basename(snow.process_path(pid)).lower():
        return False
    started = snow.process_started(pid)
    try:
        written = os.path.getmtime(PID_FILE)
    except OSError:
        return False
    return started is not None and abs(written - started) < 15


def stop_running():
    pid = read_pid()
    if is_running(pid):
        handle = kernel32.OpenProcess(0x0001, False, pid)
        if handle:
            kernel32.TerminateProcess(handle, 0)
            kernel32.CloseHandle(handle)
    try:
        os.remove(PID_FILE)
    except OSError:
        pass


def launch(script, *args):
    """Start one of the programs beside this file without a console window."""
    windowless = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    runner = windowless if os.path.exists(windowless) else sys.executable
    subprocess.Popen([runner, os.path.join(HERE, script), *args], cwd=HERE, creationflags=CREATE_NO_WINDOW)


# ---- The window ----

class Clawd:
    def __init__(self):
        before = user32.GetForegroundWindow()
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.overrideredirect(True)
        self.root.configure(bg=KEY)
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", KEY)
        self.scale = max(1.0, user32.GetDpiForSystem() / 96)
        self.uw, self.uh = 6 * self.scale, 13 * self.scale
        self.w, self.h = round(ROOM_U[0] * self.uw), round(ROOM_U[1] * self.uh)
        self.canvas = tk.Canvas(self.root, width=self.w, height=self.h, bg=KEY, highlightthickness=0, bd=0)
        self.canvas.pack()
        self.font = ("Segoe UI Symbol", max(8, round(10 * self.scale)), "bold")
        self.root.geometry(f"{self.w}x{self.h}+-3000+-3000")
        self.root.update_idletasks()
        self.hwnd = user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
        style = user32.GetWindowLongW(self.hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(self.hwnd, GWL_EXSTYLE, style | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE)
        self.root.deiconify()
        self.root.update_idletasks()
        if before and user32.GetForegroundWindow() == self.hwnd:
            user32.SetForegroundWindow(before)

        self.spot = self.load_spot()      # (from the Claude window's right edge, from its top), in screen pixels
        self.free = self.load_free()      # where he sits on the screen when he may go anywhere
        self.always = False               # shown over every window, anywhere on the screen
        self.last_front = None
        self.before_menu = None
        self.claude = None
        self.box = (0, 0, 0, 0)
        self.shown = False
        self.last_seen = time.time()
        self.last_search = 0.0
        self.working = False
        self.last_work_check = 0.0
        self.settings_seen = -1.0
        self.mode = "auto"
        self.change_ticks = None
        self.follow_settings()
        self.state = begin("look" if self.mode == "auto" else self.mode, False)
        self.sig = None
        self.grab = None
        self.at = None                    # where he is while being dragged, in screen pixels
        self.menu_open = False
        self.scene_var = tk.StringVar(value=self.mode)
        self.snow_var = tk.BooleanVar(value=False)
        self.snow_always_var = tk.BooleanVar(value=False)
        self.always_var = tk.BooleanVar(value=self.always)

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<ButtonPress-3>", self.on_menu)
        self.root.after(0, self.track)
        self.root.after(0, self.tick)

    # -- where he sits --

    def default_spot(self):
        return 24 * self.scale, 96 * self.scale

    def load_spot(self):
        try:
            with open(SPOT_FILE, encoding="utf-8") as file:
                spot = json.load(file)
            return float(spot["right"]), float(spot["top"])
        except (OSError, ValueError, KeyError, TypeError):
            return self.default_spot()

    def load_free(self):
        try:
            with open(SPOT_FILE, encoding="utf-8") as file:
                x, y = json.load(file)["screen"]
            return float(x), float(y)
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def save_spot(self):
        try:
            with open(SPOT_FILE, "w", encoding="utf-8") as file:
                json.dump({"right": self.spot[0], "top": self.spot[1], "screen": self.free}, file)
        except OSError:
            pass

    def bounds(self):
        """Where he may go: the Claude window, or with "anywhere" every screen."""
        if self.always:
            left, top = user32.GetSystemMetrics(76), user32.GetSystemMetrics(77)  # the virtual screen
            return left, top, left + user32.GetSystemMetrics(78), top + user32.GetSystemMetrics(79)
        bx, by, bw, bh = self.box
        return bx, by, bx + bw, by + bh

    def place(self):
        bx, by, bw, bh = self.box
        if self.at is not None:
            x, y = self.at
        elif self.always and self.free is not None:
            x, y = self.free
        else:
            x = bx + bw - self.spot[0] - self.w
            y = by + self.spot[1]
        left, top, right, bottom = self.bounds()
        x = min(max(x, left), right - self.w)
        y = min(max(y, top), bottom - self.h)
        self.root.geometry(f"+{int(x)}+{int(y)}")
        return x, y

    def follow_settings(self):
        try:
            changed = os.path.getmtime(snow.SETTINGS_FILE)
        except OSError:
            changed = 0.0
        if changed == self.settings_seen:
            return
        self.settings_seen = changed
        clawd = snow.load_settings()["clawd"]
        mode = clawd["scene"] if clawd["scene"] in dict(SCENES) else "auto"
        self.change_ticks = max(20, round(max(3, clawd["change_every"]) * 1000 / TICK_MS))
        if mode != self.mode:
            self.mode = mode
            if hasattr(self, "state"):
                self.state = begin("look" if mode == "auto" else mode, self.working)
        if clawd["always"] != self.always:
            x, y = self.root.winfo_x(), self.root.winfo_y()
            if self.shown and clawd["always"]:
                self.free = (x, y)               # stays right where he is
            elif self.shown and self.box[2] > 0:
                bx, by, bw, _ = self.box
                self.spot = (bx + bw - x - self.w, y - by)
            self.always = clawd["always"]
            self.save_spot()
            if self.shown:
                self.place()

    def track(self):
        now = time.time()
        if self.claude is None or not user32.IsWindow(self.claude) or now - self.last_search > 5:
            self.claude, _ = snow.find_claude_window()
            self.last_search = now
        if self.claude is None:
            self.set_shown(False)
            if now - self.last_seen > snow.CLAUDE_GONE_SECONDS:
                self.root.destroy()
                return
        else:
            self.last_seen = now
            front = user32.GetForegroundWindow()
            if front == self.hwnd and not self.menu_open:
                user32.SetForegroundWindow(self.last_front or self.claude)
                front = self.last_front or self.claude
            elif front and snow.window_pid(front) != os.getpid():
                self.last_front = front
            if not user32.IsIconic(self.claude):
                box = snow.window_rect(self.claude)
                if box != self.box:
                    self.box = box
                    if self.shown and (not self.always or self.free is None):
                        self.place()
            in_front = (front == self.claude or user32.GetAncestor(front, GA_ROOT) == self.claude
                        or snow.window_pid(front) == os.getpid() or snow.ours_in_front(front))
            if self.always:
                self.set_shown(True)
            elif (in_front or self.grab is not None or self.menu_open) and not user32.IsIconic(self.claude):
                self.set_shown(True)
            else:
                self.set_shown(False)
        if now - self.last_work_check > 1.5:
            self.working = claude_is_working()
            self.last_work_check = now
        self.follow_settings()
        self.write_status()
        self.root.after(250, self.track)

    def set_shown(self, shown):
        if shown == self.shown:
            return
        self.shown = shown
        if shown:
            self.place()
        else:
            self.root.geometry("+-3000+-3000")

    # -- the pointer --

    def on_press(self, event):
        x, y = self.root.winfo_x(), self.root.winfo_y()
        self.grab = {"dx": event.x_root - x, "dy": event.y_root - y, "sx": event.x_root, "sy": event.y_root, "moved": False}

    def on_drag(self, event):
        if self.grab is None:
            return
        if not self.grab["moved"] and abs(event.x_root - self.grab["sx"]) + abs(event.y_root - self.grab["sy"]) < 4:
            return
        self.grab["moved"] = True
        self.at = (event.x_root - self.grab["dx"], event.y_root - self.grab["dy"])
        self.at = self.place()

    def on_release(self, event):
        grab, self.grab = self.grab, None
        if grab is None:
            return
        if grab["moved"] and self.at is not None:
            bx, by, bw, _ = self.box
            x, y = self.at
            if self.always:
                self.free = (x, y)
            else:
                self.spot = (bx + bw - x - self.w, y - by)
            self.at = None
            self.save_spot()
            self.place()
        else:
            self.state = react("pet", self.state)

    # -- his menu --

    def on_menu(self, event):
        menu = self.build_menu()
        self.menu_open = True
        self.before_menu = user32.GetForegroundWindow()
        try:
            user32.SetForegroundWindow(self.hwnd)
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
            self.root.after(300, self.menu_closed)

    def build_menu(self):
        menu = tk.Menu(self.root, tearoff=0)
        self.scene_var.set(self.mode)
        for key, label in SCENES[:6]:
            menu.add_radiobutton(label=label, variable=self.scene_var, value=key, command=self.choose_scene)
        more = tk.Menu(menu, tearoff=0)
        for key, label in SCENES[6:]:
            more.add_radiobutton(label=label, variable=self.scene_var, value=key, command=self.choose_scene)
        menu.add_cascade(label="More activities", menu=more)
        menu.add_separator()
        self.snow_var.set(snow.is_running(snow.read_pid()))
        menu.add_checkbutton(label="Snow falling", variable=self.snow_var, command=self.toggle_snow)
        settings = snow.load_settings()
        self.snow_always_var.set(settings["snow"]["always"])
        self.always_var.set(settings["clawd"]["always"])
        menu.add_checkbutton(label="Snow over the whole screen, always", variable=self.snow_always_var,
                             command=lambda: self.set_setting("snow", "always", bool(self.snow_always_var.get())))
        menu.add_checkbutton(label="Clawd on top of every window", variable=self.always_var,
                             command=lambda: self.set_setting("clawd", "always", bool(self.always_var.get())))
        menu.add_command(label="Snow & Clawd settings…", command=lambda: launch("panel.pyw"))
        menu.add_separator()
        menu.add_command(label="Back to the top-right corner", command=self.back_to_corner)
        menu.add_command(label="Hide Clawd", command=self.hide)
        return menu

    def remember(self, part, on):
        settings = snow.load_settings()
        settings["startup"][part] = on
        snow.save_settings(settings)

    def hide(self):
        self.remember("clawd", False)
        self.root.destroy()

    def menu_closed(self):
        self.menu_open = False
        if user32.GetForegroundWindow() == self.hwnd:
            user32.SetForegroundWindow(self.before_menu or self.claude)

    def set_setting(self, part, key, value):
        settings = snow.load_settings()
        settings[part][key] = value
        snow.save_settings(settings)
        self.follow_settings()

    def choose_scene(self):
        settings = snow.load_settings()
        settings["clawd"]["scene"] = self.scene_var.get()
        snow.save_settings(settings)
        self.follow_settings()

    def toggle_snow(self):
        self.remember("snow", bool(self.snow_var.get()))
        launch("snow_overlay.pyw", "start" if self.snow_var.get() else "stop")

    def back_to_corner(self):
        self.spot = self.default_spot()
        self.free = None
        x, y = self.place()
        if self.always and self.box[2] > 0:
            self.free = (x, y)
        self.save_spot()

    # -- the animation --

    def tick(self):
        self.state = advance(self.state, self.working, self.grab is not None and self.grab["moved"],
                             self.mode, self.change_ticks)
        if self.shown:
            rects, glyphs = scene(self.state)
            sig = (rects, glyphs)
            if sig != self.sig:
                self.sig = sig
                self.draw(rects, glyphs)
        self.root.after(TICK_MS, self.tick)

    def draw(self, rects, glyphs):
        c, uw, uh = self.canvas, self.uw, self.uh
        c.delete("all")
        for x, y, w, h, color in rects:
            x0, y0 = round(x * uw), round(y * uh)
            x1, y1 = round((x + w) * uw), round((y + h) * uh)
            if x1 > x0 and y1 > y0:
                c.create_rectangle(x0, y0, x1, y1, fill=color, outline="")
        for x, y, text, color in glyphs:
            c.create_text(round(x * uw), round(max(0, y) * uh), text=text, fill=color, font=self.font, anchor="nw")

    def write_status(self):
        try:
            with open(STATUS_FILE, "w", encoding="utf-8") as file:
                json.dump({
                    "time": time.strftime("%H:%M:%S"),
                    "claude_found": self.claude is not None,
                    "shown": self.shown,
                    "window": [self.root.winfo_x(), self.root.winfo_y(), self.w, self.h],
                    "claude_box": self.box,
                    "working": self.working,
                    "mode": self.mode,
                    "on_top_of_everything": self.always,
                    "change_every_s": round(self.change_ticks * TICK_MS / 1000) if self.change_ticks else None,
                    "act": self.state["act"],
                }, file)
        except OSError:
            pass

    def run(self):
        self.root.mainloop()


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "toggle"
    running = is_running(read_pid())
    if command == "stop" or (command == "toggle" and running):
        stop_running()
        return
    if running or not snow.claim_single_instance("clawd"):
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except OSError:
        user32.SetProcessDPIAware()
    with open(PID_FILE, "w", encoding="utf-8") as file:
        file.write(str(os.getpid()))
    try:
        Clawd().run()
    finally:
        if read_pid() == os.getpid():
            try:
                os.remove(PID_FILE)
            except OSError:
                pass


if __name__ == "__main__":
    main()
