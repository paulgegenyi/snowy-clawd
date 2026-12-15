"""Clawd on the Claude desktop app.

A little pixel Clawd in a see-through window of his own over the Claude app's
window. He starts in the top right, you can drag him anywhere over the Claude
window, and a right-click opens his menu: pick what he does from the groups
(Cozy, Cute, Funny, Winter fun, Working; hovering a scene plays a preview of
it beside the menu), turn the snow on or off, or open the settings panel.
Scenes beyond the built-in ones live as plug-in modules in the clawd_scenes
folder (see its README.md); the shared colours and helpers are in clawd_kit.py. Picking him up and clicking him each get a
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
front, and stays inside the Claude window; with "Always on top" on he shows
whatever is in front and can be dragged anywhere on the screen. Clicks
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
import difflib
import importlib.util
import json
import math
import os
import random
import subprocess
import sys
import time
import tkinter as tk
import traceback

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

sys.path.insert(0, HERE)
from clawd_kit import *  # noqa: E402,F403  the room, the colours and the small drawing helpers
import clawd_scenes  # noqa: E402  the scene modules in the clawd_scenes folder

KEY = "#0a0b0c"
WORKING_SECONDS = 20      # a conversation file written this recently means Claude is working
SHADOW_COLOUR = "#000000"  # his very slight drop shadow: black, drawn in a 25% dot pattern so the rest stays see-through
SHADOW_DOTS = "gray25"
SHADOW_MIN = 5             # pixels: specks smaller than this (snowflakes, sparkles) cast no shadow
SCREEN_GLOW = "#9fc3e8"
LID_SHINE = "#e3e7ec"
KEY_EDGE = "#7d838c"
LEATHER = "#7a3b2e"
LEATHER_DARK = "#5c2a20"
GUTTER = "#d8cdb8"

# The scenes the menu and the panel offer, by group; the clawd_scenes folder adds more.
GROUPS = [
    ("Cozy", [("fireplace", "By the fireplace, in a blanket"), ("cocoa_sip", "Sipping hot chocolate"),
              ("cocoa_hold", "Holding hot chocolate"), ("bed", "Asleep in bed"), ("read", "Reading a book"),
              ("coffee", "Drinking coffee"), ("sleep", "Napping in his beanie")]),
    ("Cute", [("lights", "Watching the Christmas lights"), ("catch", "Catching a snowflake"),
              ("wave", "Waving"), ("dance", "Dancing")]),
    ("Funny", []),
    ("Winter fun", [("tree", "Decorating the tree"), ("snowman", "Building a snowman")]),
    ("Working", [("type", "Typing on his laptop")]),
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
    "fireplace": (48, 48), "cocoa_sip": (70, 70), "cocoa_hold": (96, 96), "lights": (60, 60), "bed": (84, 84),
}
HOLD = {"snowman", "tree", "catch"}          # these build up, then keep the finished picture
ONCE = {"look", "celebrate", "pet", "dangle"}  # these play once, never on a loop

EXTRA = {}                                   # the plug-in scenes, by key
for _scene in clawd_scenes.ALL:
    EXTRA[_scene["key"]] = _scene
    _group = next((items for name, items in GROUPS if name == _scene["group"]), None)
    if _group is None:
        GROUPS.append((_scene["group"], []))
        _group = GROUPS[-1][1]
    _group.append((_scene["key"], _scene["label"]))
    LENGTH[_scene["key"]] = (_scene["cycle"], _scene["cycle"])
    IDLE.append((_scene["key"], _scene.get("weight", 1.0)))
    if _scene.get("hold"):
        HOLD.add(_scene["key"])
GROUPS = [(name, items) for name, items in GROUPS if items]
SCENES = [("auto", "Surprise me (a bit of everything)")] + [item for _, items in GROUPS for item in items]
GROUP_OF = {key: name for name, items in GROUPS for key, _ in items}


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


def heart_shape(rects, cx, cy, size, colour):
    """A pixel heart about 2.8 x size units wide, its top at cy."""
    s = size
    rects += [(cx - 1.4 * s, cy, 1.1 * s, 0.5 * s, colour), (cx + 0.3 * s, cy, 1.1 * s, 0.5 * s, colour),
              (cx - 1.4 * s, cy + 0.45 * s, 2.8 * s, 0.55 * s, colour), (cx - 0.9 * s, cy + 0.95 * s, 1.8 * s, 0.45 * s, colour),
              (cx - 0.35 * s, cy + 1.35 * s, 0.7 * s, 0.35 * s, colour)]


def draw_lap_laptop(front, glyphs, x, y, t, seed, typing):
    """His little silver laptop on his lap, seen from behind its lid (with a
    heart sticker), both paws on the keys taking turns while he types, and the
    screen's glow on his face."""
    front += [(x + 5, y + 1.8, 8, 0.12, SCREEN_GLOW),
              (x + 4.6, y + 1.95, 8.8, 2.35, STEEL), (x + 4.6, y + 1.95, 8.8, 0.14, LID_SHINE),
              (x + 4.6, y + 1.95, 0.2, 2.35, STEEL_DARK), (x + 13.2, y + 1.95, 0.2, 2.35, STEEL_DARK),
              (x + 4.2, y + 4.3, 9.6, 0.3, STEEL_DARK), (x + 4.2, y + 4.55, 9.6, 0.12, KEY_EDGE)]
    heart_shape(front, x + 9.0, y + 2.75, 0.45, PINK)
    left_up = typing and mix(t * 3 + seed) % 3 == 0
    right_up = typing and not left_up and mix(t * 5 + seed + 1) % 2 == 0
    for px, up in ((x + 4.4, left_up), (x + 12.4, right_up)):
        py = y + 3.5 - (0.35 if up else 0)
        front += [(px - 0.12, py - 0.06, 1.44, 0.78, BODY_SHADE), (px, py, 1.2, 0.62, BODY),
                  (px + 0.38, py + 0.5, 0.1, 0.12, BODY_SHADE), (px + 0.76, py + 0.5, 0.1, 0.12, BODY_SHADE)]
    if typing:
        phase, which = t % 16, t // 16 + seed
        if phase < 10:
            glyphs.append((x + 16 + which % 3, y + 0.8 - phase * 0.13, CODE_CHARS[mix(which) % len(CODE_CHARS)],
                           CODE[mix(which * 3) % len(CODE)]))


def draw_small_laptop(rects, x, y, screen="code", t=0, seed=0):
    """A small open laptop facing you: screen on top (code, a heart or a green
    tick), keyboard deck below. About 7.4 wide and 4 tall."""
    rects += [(x, y, 6.4, 3.4, FRAME), (x + 0.35, y + 0.3, 5.7, 2.75, SCREEN), (x + 3.1, y + 0.1, 0.2, 0.1, KEY_EDGE),
              (x - 0.5, y + 3.4, 7.4, 0.45, STEEL), (x - 0.5, y + 3.85, 7.4, 0.14, STEEL_DARK)]
    for k in range(7):
        rects.append((x - 0.1 + k * 1.0, y + 3.52, 0.6, 0.12, STEEL_DARK))
    if screen == "code":
        line = t // 5 + seed
        for row in range(4):
            n = line + row
            indent = (mix(n * 5) % 3) * 0.6
            rects.append((x + 0.75 + indent, y + 0.55 + row * 0.6, min(1 + mix(n) % 4, 4.6 - indent), 0.32,
                          CODE[mix(n * 7) % len(CODE)]))
    elif screen == "heart":
        heart_shape(rects, x + 3.2, y + 0.75, 1.0, HEART)
    elif screen == "check":
        rects += [(x + 1.6, y + 1.5, 0.6, 0.45, DONE), (x + 2.2, y + 1.9, 0.6, 0.45, DONE), (x + 2.8, y + 1.45, 0.6, 0.5, DONE),
                  (x + 3.4, y + 1.0, 0.6, 0.5, DONE), (x + 4.0, y + 0.6, 0.6, 0.45, DONE)]


def draw_open_book(front, x, y, page, flip=None):
    """An open book held up in both paws: leather cover, two pages of text and
    a ribbon bookmark. `flip` from 0 to 11 turns the right page over to the left."""
    front += [(x + 3.5, y + 2.05, 11, 2.75, LEATHER), (x + 3.5, y + 4.62, 11, 0.18, LEATHER_DARK),
              (x + 3.9, y + 2.2, 5.0, 2.45, PAGE), (x + 9.1, y + 2.2, 5.0, 2.45, PAGE_2),
              (x + 3.9, y + 4.5, 10.2, 0.15, PILLOW_SHADE), (x + 8.75, y + 2.2, 0.5, 2.45, GUTTER),
              (x + 10.9, y + 4.65, 0.32, 0.7, HAT)]
    for side, sx in ((0, x + 4.3), (1, x + 9.5)):
        for row in range(5):
            n = page * 11 + side * 5 + row
            front.append((sx, y + 2.5 + row * 0.38, min(2.6 + (mix(n) % 15) / 10, 4.2), 0.09, INK))
    if flip is not None:
        turn = flip / 11
        reach = 5.0 * math.cos(math.pi * turn)
        curl = 0.45 * math.sin(math.pi * turn)
        left, width = x + 9.0 + min(0.0, reach), max(0.3, abs(reach))
        edge = left if reach < 0 else left + width - 0.2
        front += [(left, y + 2.2 - curl, width, 2.45 + curl * 0.4, PAGE_2), (edge, y + 2.2 - curl, 0.2, 2.45 + curl * 0.4, PILLOW_SHADE)]
    front += [(x + 3.0, y + 3.9, 1.0, 0.65, BODY), (x + 14.0, y + 3.9, 1.0, 0.65, BODY)]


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


def mug_in_paw(front, p, x, y, mx, my, turn, mug, handle):
    """His right paw holding a mug: at his side on his arm; anywhere else by the
    handle (turned with the mug), his arm reaching there from his shoulder."""
    if abs(mx - (x + 17.5)) < 0.01 and abs(my - (y + 1.25)) < 0.01 and not turn:
        p["right"] = "hold"
        mug()
        return
    p["right"] = "none"
    px, py = turn_point(mx + handle[0] + 0.6, my + handle[1] + 0.31, mx, my, turn)
    px, py = px - 0.6, py - 0.31
    if px > x + 14.6:
        front.append((x + 15, py - 0.05, px - x - 14.6, 0.75, BODY))
    mug()
    paw(front, px, py)


def draw_cocoa(front, mx, my, t, steaming, turn=0, inside=True):
    """A cream Christmas mug with red stripes, hot chocolate and two marshmallows;
    turned `turn` degrees about its rim's left corner (mx, my) to tip it to his
    mouth; seen from the side, its inside out of sight, when `inside` is off."""
    mug = [(mx - 0.2, my - 0.1, 3.9, 2.75, MUG_EDGE), (mx, my, 3.5, 2.5, MUG_CREAM),
           (mx, my + 0.95, 3.5, 0.3, HAT), (mx, my + 1.65, 3.5, 0.3, HAT),
           (mx + 3.5, my + 0.45, 0.9, 0.35, MUG_EDGE), (mx + 4.05, my + 0.45, 0.35, 1.4, MUG_EDGE),
           (mx + 3.5, my + 1.5, 0.9, 0.35, MUG_EDGE)]
    if turn:
        front += turned(mug, mx, my, turn)
        return
    front += mug
    if inside:
        front += [(mx + 0.25, my, 3.0, 0.45, COCOA), (mx + 0.45, my - 0.2, 0.8, 0.4, MARSH),
                  (mx + 1.9, my - 0.15, 0.8, 0.35, MARSH)]
    if steaming:
        for i in range(3):
            phase = (t + i * 11) % 33
            if phase < 26:
                front.append((mx + 0.3 + i * 1.1 + (0.4 if (phase // 5) % 2 else 0), my - 0.6 - phase * 0.09, 0.6, 0.35, STEAM))


def draw_coffee(front, mx, my, t, steaming, turn=0):
    """His red coffee mug; turned `turn` degrees about its rim's left corner (mx, my) to tip it to his mouth."""
    mug = [(mx, my, 3, 2.25, MUG), (mx + 3, my + 0.5, 0.75, 1, MUG)]
    if turn:
        front += turned(mug + [(mx, my, 3, 0.3, COFFEE)], mx, my, turn)
        return
    front += mug + [(mx, my, 3, 0.55, COFFEE)]
    if steaming:
        puff = (t // 4) % 2
        front += [(mx + 1, my - 1, 0.75, 0.6, STEAM), (mx + (0.25 if puff else 1.75), my - 1.8, 0.75, 0.6, STEAM)]


# Where each mug is over a loop: (tick, its rim's left corner across from him and down from his top,
# degrees it is turned; minus tips the rim to his mouth).
COFFEE_SIP = [(0, 17.5, 1.25, 0), (19, 17.5, 1.25, 0), (21, 14.0, 2.2, 0), (23, 9.6, 2.8, -20), (25, 8.8, 3.0, -50),
              (35, 8.8, 3.0, -50), (37, 9.6, 2.8, -20), (39, 14.0, 2.2, 0), (41, 17.5, 1.25, 0)]
COCOA_SIP = [(0, 17.5, 1.25, 0), (15, 17.5, 1.25, 0), (17, 14.6, 2.6, 0), (19, 11.3, 2.6, 0), (27, 11.3, 2.6, 0),
             (29, 9.4, 2.8, -20), (31, 8.6, 3.0, -48), (41, 8.6, 3.0, -48), (43, 9.4, 2.8, -20), (45, 14.0, 2.2, 0),
             (47, 17.5, 1.25, 0)]
COCOA_HANDLE, COFFEE_HANDLE = (3.45, 0.8), (2.85, 0.65)


def hold_cocoa(front, p, x, y, t):
    """Both paws round the warm mug in front of his tummy, the steam curling up past his face."""
    mx, my = x + 7.25, y + 2.3
    p.update(left="none", right="none")
    draw_cocoa(front, mx, my, t, True, inside=False)
    paw(front, mx - 0.75, my + 1.0)
    paw(front, mx + 3.3, my + 0.85)


def wire_y(x):
    k = (x % 20) / 20
    return 0.3 + 1.3 * 4 * k * (1 - k)


def draw_lights(rects, glyphs, t, chase=None):
    """The string of fairy lights; `chase` is the bulb a white glint is running along."""
    for step in range(80):
        x = step * 0.5
        rects.append((x, wire_y(x + 0.25), 0.5, 0.2, WIRE))
    for i in range(15):
        bx = 1.5 + 2.6 * i
        by = wire_y(bx + 0.4) + 0.15
        rects += [(bx + 0.1, by, 0.6, 0.3, SOCKET),
                  (bx, by + 0.3, 0.8, 0.8, "#fff6d5" if i == chase else LIGHTS[(i + t // 5) % len(LIGHTS)])]
        if i != chase and (i * 5 + t // 3) % 9 == 0:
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


def tree_progress(t):
    """Ornaments on the tree at tick t, and whether the star is up: he tosses
    one from his paw every 11 ticks from tick 10, and it counts once it lands
    four ticks later; the star goes up last, at 91."""
    return min(len(ORNAMENT_SPOTS), max(0, (t - 3) // 11)), t >= 91


def tossed(front, t):
    """The ornament (or, last, the star) flying from his paw to its spot on the tree."""
    n, k = (t - 10) // 11, (t - 10) % 11
    if not 10 <= t < 91 or k > 3:
        return
    sx, sy = CX + 17.6, CY + 1.4
    tx, ty = ORNAMENT_SPOTS[n] if n < len(ORNAMENT_SPOTS) else (28.25, 0.0)
    f = k / 4
    x, y = sx + (tx - sx) * f, sy + (ty - sy) * f - 2.5 * f * (1 - f)
    front.append((x, y, 0.75, 0.6, ORNAMENTS[n]) if n < len(ORNAMENT_SPOTS) else (x, y, 1, 0.75, GOLD))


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
    if origin in EXTRA:
        EXTRA[origin]["lift"](t, bt, p, rects, front, glyphs)
    elif origin == "fireplace":
        draw_fireplace(rects, live)
        p.update(x=x + 2 + ((0.25 if t % 2 else -0.25) if t < 10 else 0), left="none", right="none",
                 eyes="wide" if t < 6 else "closed")
        draw_blanket(front, p["x"], y, swing=1 if (t // 3) % 2 else -1)
        glyphs.append((x + 15, 0.4, "brr!", ICE))
    elif origin == "cocoa_sip":
        p.update(eyes="closed", legs=slow_legs, hat=True)  # carried off mid-sip, and still sipping
        mug_in_paw(front, p, x, y, x + 8.6, y + 3.0, -48, lambda: draw_cocoa(front, x + 8.6, y + 3.0, t, False, -48),
                   COCOA_HANDLE)
        glyphs.append((x + 17, 0.8, "slurp", "#e6a77d"))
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
        p.update(x=x, eyes="big", glint=LIGHTS[(live // 5 + 2) % len(LIGHTS)], mouth_o=True, legs=slow_legs)
        glyphs.append((x + 17, 3.2, "so pretty!", GOLD))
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
        p.update(left="none", right="none", eyes="wide")
        front += [(x + 4.4, y + 2.3, 9.2, 0.55, STEEL), (x + 4.4, y + 2.3, 9.2, 0.1, LID_SHINE),
                  (x + 4.4, y + 2.8, 9.2, 0.16, STEEL_DARK)]
        heart_shape(front, x + 9.0, y + 2.4, 0.25, PINK)
        front += [(x + 3.6, y + 2.25, 1.1, 0.65, BODY), (x + 13.3, y + 2.25, 1.1, 0.65, BODY)]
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
        front += [(x + 2.6, y - 1.25, 12.8, 0.5, LEATHER), (x + 3.1, y - 1.6, 5.6, 0.4, PAGE),
                  (x + 9.3, y - 1.6, 5.6, 0.4, PAGE_2), (x + 8.7, y - 1.6, 0.6, 0.85, LEATHER_DARK)]
        glyphs.append((x + 17.5, 0.6, "hey!", "#e6a77d"))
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
    if origin in EXTRA:
        EXTRA[origin]["pet"](t, bt, p, rects, front, glyphs)
        return
    if origin == "fireplace":
        p.update(x=x + 2, legs="tuck", left="none", right="none", eyes="happy")
        draw_fireplace(rects, t * 2)
        draw_blanket(front, p["x"], y + 0.6, breathe=t % 4 < 2)
        float_hearts(glyphs, t, [(x + 8, 2.3), (x + 11, 2.1), (x + 14, 2.3)])
    elif origin == "cocoa_sip":
        p.update(hat=True, eyes="happy")  # raises his mug to you
        if t < 20:
            mx, my = x + 14.3, y - 2.9 - (0.3 if t in (2, 3) else 0)
            p["right"] = "up"
            draw_cocoa(front, mx, my, t, False)
            glyphs.append((x + 19.5, 0.6, "cheers!", "#e6a77d"))
            if 2 <= t < 8 and t % 2 == 0:
                glyphs.append((mx - 1.2, my - 0.2, "✦", GOLD))
        else:
            mug_in_paw(front, p, x, y, x + 17.5, y + 1.25, 0, lambda: draw_cocoa(front, x + 17.5, y + 1.25, t, True),
                       COCOA_HANDLE)
        float_hearts(glyphs, t, [(x + 23, 2.6)], start=8)
    elif origin == "cocoa_hold":
        mx, my = x + 7.25, y + 2.3
        p.update(hat=True, eyes="up" if t < 11 else "happy")
        hold_cocoa(front, p, x, y, t)
        arc = [0, -0.8, -1.5, -2.0, -2.3, -2.4, -2.3, -2.0, -1.5, -0.8, 0]
        if t < len(arc):
            front.append((mx + 1.3, my - 0.35 + arc[t], 0.8, 0.4, MARSH))
        float_hearts(glyphs, t, [(x + 17, 2.2), (x + 20, 1.2)], start=10)
    elif origin == "coffee":
        mx, my = x + 17.5, y + 1.25
        p.update(right="hold", eyes="happy")
        front += [(mx, my, 3, 2.25, MUG), (mx, my, 3, 0.55, COFFEE), (mx + 3, my + 0.5, 0.75, 1, MUG)]
        if t < 22:
            glyphs.append((mx + 0.6, my - 1.6 - t * 0.07, "♥", STEAM))
    elif origin == "lights":
        live = base["at"] + t  # the bulbs carry on as they were; a white glint runs along them
        p.update(x=x + 10, eyes="big", glint=LIGHTS[(live // 5 + 2) % len(LIGHTS)], mouth_o=True, y=y + lift)
        draw_lights(rects, glyphs, live, chase=t * 15 // 25 if t < 25 else None)
        if 10 <= t < 22:
            glyphs.append((x + 27, 3.2, "ooh!", GOLD))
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
        p.update(y=y + lift, eyes="happy", left="none", right="none")
        draw_small_laptop(front, x + 5.8, p["y"] + 1.95, "heart")
        front += [(x + 4.9, p["y"] + 3.3, 1.0, 0.65, BODY), (x + 12.7, p["y"] + 3.3, 1.0, 0.65, BODY)]
        float_hearts(glyphs, t, [(x + 16, 2.4)], start=6)
    elif origin == "tree":
        ornaments, star = tree_progress(bt)
        draw_tree(rects, glyphs, ornaments, star, t)
        for i, (ox, oy) in enumerate(ORNAMENT_SPOTS[:ornaments]):
            rects.append((ox, oy, 0.75, 0.6, ORNAMENTS[(i + t // 4) % len(ORNAMENTS)]))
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
        p.update(eyes="happy", left="none", right="none", legs="tuck")
        by = y + 0.6
        front += [(x + 5, by + 2.1, 8, 2.4, LEATHER), (x + 5, by + 2.1, 0.35, 2.4, LEATHER_DARK),
                  (x + 12.6, by + 2.25, 0.3, 2.1, PAGE), (x + 6.6, by + 2.8, 4.6, 0.14, GOLD), (x + 7.2, by + 3.15, 3.4, 0.1, GOLD),
                  (x + 4.2, by + 3.0, 1.1, 0.7, BODY), (x + 12.7, by + 3.0, 1.1, 0.7, BODY)]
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
        waving = t < 16
        p["left"] = ("up" if (t // 3) % 2 == 0 else "out") if waving else "side"
        p["eyes"] = "happy" if waving else "open"
        p["blink"] = t == 22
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
        # Sleepy, lifts the mug to his mouth for a long sip, and is content.
        dx, dy, turn = along(t, COFFEE_SIP)
        mx, my = CX + dx, CY + dy
        resting = t < 19 or t >= 41
        p.update(eyes="closed" if 23 <= t < 37 else "happy" if 41 <= t < 58 else "sleepy", blink=t == 10)
        mug_in_paw(front, p, CX, CY, mx, my, turn, lambda: draw_coffee(front, mx, my, raw, resting, turn), COFFEE_HANDLE)
        if 44 <= t < 58:
            glyphs.append((CX + 21.5, 2 - (t - 44) / 9, "♥", HEART))
    elif act == "read":
        moment = raw % 60
        flipping = moment >= 48
        p.update(legs="tuck", left="none", right="none", blink=moment == 30,
                 eyes=("right" if moment < 54 else "left") if flipping else ("left" if moment % 24 < 12 else "right"))
        draw_open_book(front, CX, CY + 0.6, raw // 60, moment - 48 if flipping else None)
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
        ornaments, star = tree_progress(t)
        reaching = 10 <= t < 91 and (t - 10) % 11 < 4
        p.update(hat=True, right="out" if reaching else "side", eyes="happy" if star else "right" if reaching else "open")
        if star and raw % 10 < 5 and raw < 130:
            p.update(left="up", right="up")
        draw_tree(rects, glyphs, ornaments, star, raw)
        tossed(front, t)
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
        p.update(legs="tuck", left="none", right="none", eyes="open", blink=t % 31 == 30)
        draw_lap_laptop(front, glyphs, CX, CY + 0.6, t, st["seed"], not thinking)
        if thinking:
            p["eyes"] = "up" if phase < 74 else "wide"
            glyphs.append((CX + 16, 0.6, "?" if phase < 74 else "!", ZZZ if phase < 74 else GOLD))
    elif act == "celebrate":
        arc = [0, -0.75, -1.5, -2, -2, -1.5, -0.75, 0, 0, 0, 0, 0]
        p.update(y=CY + arc[t % len(arc)], left="up", right="up", eyes="happy")
        draw_small_laptop(rects, 22, 4.8, "check")
        for i, (gx, gy) in enumerate([(CX - 0.5, 1), (CX + 17, 0.5)]):
            if (t + i * 4) % 12 < 6:
                glyphs.append((gx, gy, "✦", GOLD))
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
    elif act == "cocoa_sip":
        # Lifts it, blows on it, sips, and comes away with a chocolate moustache.
        dx, dy, turn = along(t, COCOA_SIP)
        mx, my = CX + dx, CY + dy
        blowing = 19 <= t < 28
        p.update(hat=True, blink=t == 8, mouth_o=blowing,
                 eyes="closed" if 29 <= t < 43 else "happy" if 47 <= t < 66 else "right")
        mug_in_paw(front, p, CX, CY, mx, my, turn, lambda: draw_cocoa(front, mx, my, raw, t < 19 or t >= 47, turn),
                   COCOA_HANDLE)
        if blowing:
            for i in range(3):
                phase = (t - 19 + i * 3) % 9
                front.append((mx + 0.8 + i * 0.9 + phase * 0.45, my - 0.5 - phase * 0.12, 0.6, 0.3, STEAM))
        if 47 <= t < 66:
            front.append((CX + 7.2, CY + 2.15, 3.6, 0.3, COCOA))
        if 50 <= t < 66:
            glyphs.append((CX + 23, 2.2 - (t - 50) / 9, "♥", HEART))
    elif act == "cocoa_hold":
        # Warming both paws on the mug: no drinking, just cosy.
        p.update(hat=True, eyes="closed" if 24 <= t < 40 or 72 <= t else "open" if 62 <= t < 72 else "happy",
                 blink=t == 66)
        hold_cocoa(front, p, CX, CY, raw)
        if 44 <= t < 60:
            glyphs.append((CX + 17, 2.4 - (t - 44) / 8, "♥", HEART))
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
    elif act in EXTRA:
        EXTRA[act]["draw"](t, raw, p, rects, front, glyphs)

    draw_clawd(rects, p)
    return rects + front, glyphs


# ---- Is Claude working? ----

def shape_heights(boxes):
    """How tall the shape each box belongs to is, in pixels. A round or turned
    thing (a snowball, a tipped cup) is drawn as a stack of thin strips of one
    colour; the stack counts as one shape, so it casts a shadow like a box of
    the same size would, while real specks stay shadowless."""
    heights = [0] * len(boxes)
    start = 0
    for i in range(1, len(boxes) + 1):
        if i < len(boxes):
            (a0, b0, a1, b1, colour, _), (x0, y0, x1, y1, c, _) = boxes[i - 1], boxes[i]
            if c == colour and b0 <= y0 <= b1 and x0 < a1 and x1 > a0:
                continue
        top = min(box[1] for box in boxes[start:i])
        bottom = max(box[3] for box in boxes[start:i])
        for k in range(start, i):
            heights[k] = bottom - top
        start = i
    return heights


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


SCENE_PROBLEMS = []


def safe_scene(state):
    """scene(), but a scene that fails to draw shows him looking around instead
    of stopping him; the problem is kept for his status file."""
    try:
        return scene(state)
    except Exception as problem:
        note = f"{state.get('from') or state['act']}: {type(problem).__name__}: {problem}"
        if note not in SCENE_PROBLEMS:
            SCENE_PROBLEMS.append(note)
        return scene({"act": "look", "at": state["at"], "len": 30, "working": False, "seed": 1})


# ---- The preview card beside his right-click menu ----

LABEL_KEYS = {label: key for key, label in SCENES}
CARD = "#1d1c1a"
CARD_INNER = "#262624"


def open_menu_rect():
    """The screen rectangle of the deepest open pop-up menu, or None."""
    found = []

    @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    def visit(hwnd, _):
        name = ctypes.create_unicode_buffer(16)
        user32.GetClassNameW(hwnd, name, 16)
        if name.value == "#32768" and user32.IsWindowVisible(hwnd):
            rect = wt.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rect))
            found.append((rect.left, rect.top, rect.right, rect.bottom))
            return False
        return True

    user32.EnumWindows(visit, 0)
    return found[0] if found else None


class ScenePreview:
    """A small card that plays the scene under the pointer in his right-click
    menu, beside the menu."""

    def __init__(self, owner):
        self.owner = owner
        self.top = None
        self.key = None
        self.at = 0
        self.job = None

    def build(self):
        owner = self.owner
        self.top = tk.Toplevel(owner.root)
        self.top.withdraw()
        self.top.overrideredirect(True)
        self.top.attributes("-topmost", True)
        self.top.configure(bg=CARD)
        self.title = tk.Label(self.top, bg=CARD, fg="#f3efe6", anchor="w",
                              font=("Segoe UI Semibold", max(9, round(8 * owner.scale))))
        self.title.pack(fill="x", padx=10, pady=(8, 4))
        self.canvas = tk.Canvas(self.top, width=owner.w, height=owner.h, bg=CARD_INNER, highlightthickness=0, bd=0)
        self.canvas.pack(padx=10, pady=(0, 10))
        self.top.update_idletasks()
        hwnd = user32.GetParent(self.top.winfo_id()) or self.top.winfo_id()
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, user32.GetWindowLongW(hwnd, GWL_EXSTYLE) | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE)

    def show(self, key, label):
        if key == self.key:
            return
        if self.top is None:
            self.build()
        self.key, self.at = key, 0
        self.title.configure(text=f"{GROUP_OF.get(key, '')}  ·  {label}")
        rect = open_menu_rect()
        self.top.update_idletasks()
        width = self.top.winfo_reqwidth()
        if rect:
            left, top, right, _ = rect
            screen_right = user32.GetSystemMetrics(76) + user32.GetSystemMetrics(78)
            x = right + 6 if right + 6 + width <= screen_right else left - 6 - width
            self.top.geometry(f"+{int(x)}+{int(top)}")
        self.top.deiconify()
        if self.job is None:
            self.step()

    def step(self):
        if self.key is None:
            self.job = None
            return
        cycle = LENGTH[self.key][0]
        if self.key in HOLD and self.at > cycle + 15:
            self.at = 0
        rects, glyphs = safe_scene({"act": self.key, "at": self.at, "len": 999, "working": False, "seed": 7})
        self.owner.draw(rects, glyphs, self.canvas)
        self.at += 1
        self.job = self.owner.root.after(TICK_MS, self.step)

    def hide(self):
        self.key = None
        if self.top is not None:
            self.top.withdraw()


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
        self.always_var = tk.BooleanVar(value=self.always)
        self.preview = ScenePreview(self)
        self.drawn = {}                   # per canvas: the shapes on it now, so a frame only changes what moved
        self.shadow_offset = (max(1, round(1.6 * self.scale)), max(1, round(2.4 * self.scale)))

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<ButtonPress-3>", self.on_menu)
        self.root.report_callback_exception = lambda kind, value, trace: snow.log_error(
            "clawd", "".join(traceback.format_exception(kind, value, trace)))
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
        """Where he may go: the Claude window, or with "Always on top" every screen."""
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
        self.root.after(250, self.track)  # first, so one bad moment can't stop him following Claude
        now = time.time()
        if (self.claude is None or not user32.IsWindow(self.claude) or now - self.last_search > 5
                or (not user32.IsWindowVisible(self.claude) and now - self.last_search > 1)):
            self.claude, _ = snow.find_claude_window()
            self.last_search = now
        if self.claude is None:
            self.set_shown(False)
            if now - self.last_seen > snow.CLAUDE_GONE_SECONDS:
                if snow.claude_app_open():
                    self.last_seen = now  # Claude's window is hidden or in the tray: wait for it
                else:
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
        key, label = SCENES[0]
        menu.add_radiobutton(label=label, variable=self.scene_var, value=key, command=self.choose_scene)
        for group, items in GROUPS:
            sub = tk.Menu(menu, tearoff=0)
            for key, label in items:
                sub.add_radiobutton(label=label, variable=self.scene_var, value=key, command=self.choose_scene)
            sub.bind("<<MenuSelect>>", self.hovered)
            menu.add_cascade(label=f"{group}   ({len(items)})", menu=sub)
        menu.bind("<<MenuSelect>>", self.hovered)
        menu.add_separator()
        snowing = snow.is_running(snow.read_pid())
        menu.add_command(label="Stop the snow" if snowing else "Start the snow", command=lambda: self.set_snow(not snowing))
        self.always_var.set(snow.load_settings()["clawd"]["always"])
        menu.add_checkbutton(label="Clawd always on top", variable=self.always_var,
                             command=lambda: self.set_setting("clawd", "always", bool(self.always_var.get())))
        menu.add_command(label="Snow & Clawd settings…", command=lambda: launch("panel.pyw"))
        menu.add_separator()
        menu.add_command(label="Back to the top-right corner", command=self.back_to_corner)
        menu.add_command(label="Stop Clawd", command=self.hide)
        if snowing:
            menu.add_command(label="Stop the snow and Clawd", command=self.stop_both)
        return menu

    def remember(self, part, on):
        settings = snow.load_settings()
        settings["startup"][part] = on
        snow.save_settings(settings)

    def hide(self):
        self.remember("clawd", False)
        self.root.destroy()

    def hovered(self, event):
        try:
            label = event.widget.entrycget("active", "label")
        except tk.TclError:
            label = ""
        key = LABEL_KEYS.get(label)
        if key and key != "auto":
            self.preview.show(key, label)
        else:
            self.preview.hide()

    def menu_closed(self):
        self.preview.hide()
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

    def set_snow(self, on):
        self.remember("snow", on)
        launch("snow_overlay.pyw", "start" if on else "stop")

    def stop_both(self):
        self.set_snow(False)
        self.hide()

    def back_to_corner(self):
        self.spot = self.default_spot()
        self.free = None
        x, y = self.place()
        if self.always and self.box[2] > 0:
            self.free = (x, y)
        self.save_spot()

    # -- the animation --

    def tick(self):
        self.root.after(TICK_MS, self.tick)
        self.state = advance(self.state, self.working, self.grab is not None and self.grab["moved"],
                             self.mode, self.change_ticks)
        if self.shown:
            rects, glyphs = safe_scene(self.state)
            sig = (rects, glyphs)
            if sig != self.sig:
                self.sig = sig
                self.draw(rects, glyphs)

    def draw(self, rects, glyphs, canvas=None):
        """Bring the canvas to this frame, touching only the shapes that changed
        since the last one (most of a scene's props stay put from frame to frame)."""
        c, uw, uh = canvas or self.canvas, self.uw, self.uh
        cache = self.drawn.setdefault(str(c), {"boxes": [], "ids": [], "texts": [], "tids": []})
        boxes = []
        for x, y, w, h, colour in rects:
            x0, y0 = round(x * uw), round(y * uh)
            x1, y1 = round((x + w) * uw), round((y + h) * uh)
            if x1 > x0 and y1 > y0:
                boxes.append((x0, y0, x1, y1, colour, ""))
        dx, dy = self.shadow_offset
        boxes = [(x0 + dx, y0 + dy, x1 + dx, y1 + dy, SHADOW_COLOUR, SHADOW_DOTS)
                 for (x0, y0, x1, y1, _, _), tall in zip(boxes, shape_heights(boxes))
                 if x1 - x0 >= SHADOW_MIN and tall >= SHADOW_MIN] + boxes
        texts = [(round(x * uw), round(max(0, y) * uh), text, colour) for x, y, text, colour in glyphs]
        old, ids = cache["boxes"], cache["ids"]
        kept = []
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, boxes, autojunk=False).get_opcodes():
            if tag == "equal":
                kept += ids[i1:i2]
                continue
            spare = ids[i1:i2]
            for k, box in enumerate(boxes[j1:j2]):
                if k < len(spare):
                    if old[i1 + k][:4] != box[:4]:
                        c.coords(spare[k], *box[:4])
                    if old[i1 + k][4:] != box[4:]:
                        c.itemconfigure(spare[k], fill=box[4], stipple=box[5])
                    kept.append(spare[k])
                else:
                    item = c.create_rectangle(*box[:4], fill=box[4], outline="", stipple=box[5])
                    if kept:
                        c.tag_raise(item, kept[-1])
                    else:
                        c.tag_lower(item)
                    kept.append(item)
            for item in spare[j2 - j1:]:
                c.delete(item)
        cache["ids"] = ids = kept
        cache["boxes"] = boxes
        old, tids = cache["texts"], cache["tids"]
        for i, text in enumerate(texts):
            if i >= len(tids):
                tids.append(c.create_text(text[0], text[1], text=text[2], fill=text[3], font=self.font, anchor="nw"))
            elif old[i] != text:
                c.coords(tids[i], text[0], text[1])
                c.itemconfigure(tids[i], text=text[2], fill=text[3])
        for item in tids[len(texts):]:
            c.delete(item)
        del tids[len(texts):]
        cache["texts"] = texts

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
                    "always_on_top": self.always,
                    "change_every_s": round(self.change_ticks * TICK_MS / 1000) if self.change_ticks else None,
                    "act": self.state["act"],
                    "scene_problems": SCENE_PROBLEMS + clawd_scenes.PROBLEMS,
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
