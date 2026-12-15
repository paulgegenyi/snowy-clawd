# Writing a Clawd scene

A scene is a dict in the `SCENES` list of any `.py` module in this folder. Clawd
picks it up on his next start: it appears in his right-click menu under its group
(with a live preview on hover), in "Surprise me", and in the settings window.

```python
SCENES = [{
    "key": "tea",                  # unique, snake_case
    "label": "Pouring a cup of tea",   # what the menu shows
    "group": "Cozy",               # Cozy, Cute, Funny or Winter fun
    "cycle": 72,                   # ticks in one loop (one tick = 110 ms)
    "draw": draw,                  # the scene itself
    "lift": lift,                  # while you carry him
    "pet": pet,                    # when you click him
    "weight": 1.0,                 # optional: how often in "Surprise me"
    "hold": False,                 # optional: True for scenes that build up once and then keep the finished picture
}]
```

## The three functions

```python
def draw(t, live, p, rects, front, glyphs): ...
def lift(t, base_t, p, rects, front, glyphs): ...
def pet(t, base_t, p, rects, front, glyphs): ...
```

- `draw`: `t` is the loop position (0 to cycle-1), `live` the ticks since the scene began (for things
  that should never visibly repeat, like flicker). Draw the props and set his pose in `p`.
- `lift`: he is being carried. `p` already holds the carried pose (arms up, squinting, legs dangling,
  at x=1, y=3); `t` counts ticks since he was picked up and `base_t` is where the scene was when he was
  lifted. **Draw the scene's props** (they move with him, so the person sees the room he takes), change
  his pose to suit the scene, and add one short word ("my tea!"). Never the plain "wee!".
- `pet`: a click; `t` runs 0 to 25 (about 3 seconds), then he goes back into the scene. Draw the props
  and a reaction of this scene's own (a teapot lid that pops, a cat that purrs...). Every scene's click
  and lift must be different from every other scene's.

The coordinates, his pose keys, the colours and the helpers (`mix`, `float_hearts`, `ball`, `disc`, `paw`,
`turned`, `turn_point`, `oval`, `along`) are described at the top of `clawd_kit.py`; `from clawd_kit import *`
brings them in. `turned` really rotates shapes, at one-screen-pixel detail, so a cup can tip to his mouth
and a teapot can pour.
When he uses something (drinks, pours, writes), let his paw do it: bring the cup to his mouth, the teapot
up by its handle. A prop that moves by itself while he stands beside it looks wrong.

## The bar

- Recognisable at a glance at 100% size: a teapot must read as a teapot, a book as a book. Use as
  many small rectangles as it takes; units are tall (6 x 13 px), so a square pixel is w=1, h=0.46,
  and detail goes down to about w=0.17, h=0.08.
- Cozy, cute or funny, never creepy. Animate something every second or two; loop seamlessly.
- Keep his eyes uncovered (unless closing them is the joke) and everything inside the 40 x 9 room.
- Words are short (at most about 10 characters) and sparing.
- Look at it: `python checks/scene_preview.py <module> <folder>` writes a contact sheet and GIFs, and
  `python checks/filmstrip.py <key> <draw|dangle|pet> <out.png>` shows a motion frame by frame.
