"""Draws scenes at Clawd's real size for a look-over: for each scene, four
moments of its loop on one row and, below, carried twice and clicked twice.
Run: python sweep_sheet.py <output folder> <scenes per sheet> <scene key or clawd_scenes module or "builtin"> ..."""
import importlib.util
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("clawd_overlay", os.path.join(HERE, "clawd_overlay.pyw"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)

OUT, PER = sys.argv[1], int(sys.argv[2])
UW, UH = 6, 13
W, H = 40 * UW, 9 * UH
FONT = ImageFont.truetype("seguisym.ttf", 13)
LABEL = ImageFont.truetype("segoeui.ttf", 12)
LABELS = dict(co.SCENES)


def frame(state):
    image = Image.new("RGB", (W, H), "#262624")
    draw = ImageDraw.Draw(image)
    rects, glyphs = co.scene(state)
    for x, y, w, h, colour in rects:
        x0, y0, x1, y1 = round(x * UW), round(y * UH), round((x + w) * UW), round((y + h) * UH)
        if x1 > x0 and y1 > y0:
            draw.rectangle([x0, y0, x1 - 1, y1 - 1], fill=colour)
    for x, y, text, colour in glyphs:
        draw.text((round(x * UW), round(max(0, y) * UH)), text, fill=colour, font=FONT)
    return image


keys = []
for want in sys.argv[3:]:
    if want == "builtin":
        keys += [key for key, _ in co.SCENES if key != "auto" and key not in co.EXTRA]
    else:
        keys += [s["key"] for s in co.clawd_scenes.ALL if want in (s["key"], s["draw"].__module__.rsplit(".", 1)[-1])]
os.makedirs(OUT, exist_ok=True)
for n in range(0, len(keys), PER):
    chunk = keys[n:n + PER]
    sheet = Image.new("RGB", (4 * (W + 4), len(chunk) * (2 * (H + 4) + 18)), "#9a9a9a")
    draw = ImageDraw.Draw(sheet)
    for r, key in enumerate(chunk):
        cycle = co.LENGTH[key][0]
        top = r * (2 * (H + 4) + 18)
        draw.text((2, top + 2), f"{key}: {LABELS.get(key, key)}   (loop at 15/40/65/90%; carried 3, 12; clicked 4, 14)",
                  fill="#111", font=LABEL)
        base = {"act": key, "at": int(cycle * 0.4), "len": cycle, "working": False, "seed": 5}
        states = [dict(base, at=int(cycle * k)) for k in (0.15, 0.4, 0.65, 0.9)]
        states += [{"act": a, "at": at, "len": 999, "working": False, "seed": 5, "from": key, "resume": base}
                   for a, at in (("dangle", 3), ("dangle", 12), ("pet", 4), ("pet", 14))]
        for i, state in enumerate(states):
            sheet.paste(frame(state), ((i % 4) * (W + 4), top + 18 + (i // 4) * (H + 4)))
    name = os.path.join(OUT, f"sweep_{n // PER + 1:02d}.png")
    sheet.save(name)
    print(name, chunk)
