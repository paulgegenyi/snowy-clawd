"""Draws one scene of Clawd's as a strip of frames, built-in or plug-in, as it
plays, while carried or while clicked, with the program's own drawing code.
Use it to see a motion frame by frame.
Run: python filmstrip.py <scene key> <draw|dangle|pet> <output.png> [first] [last] [step] [scale] [lifted at]
"lifted at" is where the scene was when he was picked up or clicked (default: 40% of its loop)."""
import importlib.util
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("clawd_overlay", os.path.join(HERE, "clawd_overlay.pyw"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)

key, mode, out = sys.argv[1], sys.argv[2], sys.argv[3]
cycle = co.LENGTH[key][0]
first = int(sys.argv[4]) if len(sys.argv) > 4 else 0
last = int(sys.argv[5]) if len(sys.argv) > 5 else (cycle - 1 if mode == "draw" else 25)
step = int(sys.argv[6]) if len(sys.argv) > 6 else 1
SCALE = float(sys.argv[7]) if len(sys.argv) > 7 else 1.5
lifted_at = int(sys.argv[8]) if len(sys.argv) > 8 else int(cycle * 0.4)
UW, UH = 6 * SCALE, 13 * SCALE
W, H = round(40 * UW), round(9 * UH)
FONT = ImageFont.truetype("seguisym.ttf", max(8, round(10 * SCALE * 1.33)))
LABEL = ImageFont.truetype("segoeui.ttf", 12)


def frame(state, background="#262624"):
    image = Image.new("RGB", (W, H), background)
    draw = ImageDraw.Draw(image)
    rects, glyphs = co.scene(state)
    for x, y, w, h, colour in rects:
        x0, y0, x1, y1 = round(x * UW), round(y * UH), round((x + w) * UW), round((y + h) * UH)
        if x1 > x0 and y1 > y0:
            draw.rectangle([x0, y0, x1 - 1, y1 - 1], fill=colour)
    for x, y, text, colour in glyphs:
        draw.text((round(x * UW), round(max(0, y) * UH)), text, fill=colour, font=FONT)
    return image


ticks = list(range(first, last + 1, step))
columns = 3
rows = (len(ticks) + columns - 1) // columns
sheet = Image.new("RGB", (columns * (W + 50), rows * (H + 6)), "#9a9a9a")
draw = ImageDraw.Draw(sheet)
base = {"act": key, "at": lifted_at, "len": cycle, "working": False, "seed": 5}
for n, at in enumerate(ticks):
    if mode == "draw":
        state = dict(base, at=at)
    else:
        state = {"act": mode, "at": at, "len": 999, "working": False, "seed": 5, "from": key, "resume": base}
    cx, cy = (n % columns) * (W + 50), (n // columns) * (H + 6)
    draw.text((cx + 2, cy + 2), str(at), fill="#111", font=LABEL)
    sheet.paste(frame(state), (cx + 46, cy))
sheet.save(out)
print(f"{key} {mode}: {len(ticks)} frames -> {out}")
