"""Renders Clawd's scenes with his own drawing code, without showing a window:
a contact sheet (each scene at several moments, carried and clicked, on dark
and light backgrounds) and an animated GIF of each scene's loop.
Run: python scene_preview.py <scene key, module name of clawd_scenes, or "all"> <output folder> [scale]"""
import importlib.util
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("clawd_overlay", os.path.join(HERE, "clawd_overlay.pyw"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)

WANT = sys.argv[1] if len(sys.argv) > 1 else "all"
OUT = sys.argv[2] if len(sys.argv) > 2 else "."
SCALE = float(sys.argv[3]) if len(sys.argv) > 3 else 1.25
UW, UH = 6 * SCALE, 13 * SCALE
W, H = round(40 * UW), round(9 * UH)
FONT = ImageFont.truetype("seguisym.ttf", max(8, round(10 * SCALE * 1.33)))
LABEL = ImageFont.truetype("segoeui.ttf", 13)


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


def chosen():
    for scene in co.clawd_scenes.ALL:
        module = scene["draw"].__module__.rsplit(".", 1)[-1]
        if WANT in ("all", scene["key"], module):
            yield scene


os.makedirs(OUT, exist_ok=True)
for problem in co.clawd_scenes.PROBLEMS:
    print("SKIPPED:", problem)
picked = list(chosen())
if not picked:
    sys.exit(f"no scene matches {WANT!r}")
columns = [(f"t={k}", "draw", k) for k in (0.1, 0.35, 0.6, 0.85)] + [("carried", "dangle", 6), ("clicked", "pet", 8)]
sheet = Image.new("RGB", (len(columns) * (W + 6) + 150, len(picked) * 2 * (H + 6) + 24), "#9a9a9a")
draw = ImageDraw.Draw(sheet)
for c, (label, _, _) in enumerate(columns):
    draw.text((150 + c * (W + 6), 4), label, fill="#111", font=LABEL)
for r, scene in enumerate(picked):
    key, cycle = scene["key"], scene["cycle"]
    for b, background in enumerate(("#262624", "#faf9f5")):
        y = 24 + (r * 2 + b) * (H + 6)
        if b == 0:
            draw.text((4, y + 4), f"{scene['group']}\n{scene['label']}", fill="#111", font=LABEL)
        for c, (_, act, at) in enumerate(columns):
            base = {"act": key, "at": int(cycle * 0.4), "len": cycle, "working": False, "seed": 5}
            if act == "draw":
                state = dict(base, at=int(cycle * at))
            else:
                state = {"act": act, "at": at, "len": 999, "working": False, "seed": 5, "from": key, "resume": base}
            sheet.paste(frame(state, background), (150 + c * (W + 6), y))
    frames = [frame({"act": key, "at": at, "len": cycle, "working": False, "seed": 5}) for at in range(cycle)]
    frames[0].save(os.path.join(OUT, f"{key}.gif"), save_all=True, append_images=frames[1:],
                   duration=co.TICK_MS, loop=0, optimize=True)
name = "sheet_all.png" if WANT == "all" else f"sheet_{WANT}.png"
sheet.save(os.path.join(OUT, name))
print(f"{len(picked)} scene(s) -> {os.path.join(OUT, name)} and one GIF each")
