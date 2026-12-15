"""Draws Clawd's scenes with the program's own drawing code, without showing a
window: one contact sheet (each scene at a few moments, on Claude's dark and
light backgrounds) and one animated GIF per scene, for checking and for the
README. Run: python clawd_preview.py <output folder> [scale]"""
import importlib.util
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("clawd_overlay", os.path.join(HERE, "clawd_overlay.pyw"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
SCALE = float(sys.argv[2]) if len(sys.argv) > 2 else 1.25
UW, UH = 6 * SCALE, 13 * SCALE
W, H = round(40 * UW), round(9 * UH)
DARK, LIGHT = "#262624", "#faf9f5"
FONT = ImageFont.truetype("seguisym.ttf", max(8, round(10 * SCALE * 1.33)))


def frame(act, at, background, working=False):
    image = Image.new("RGB", (W, H), background)
    draw = ImageDraw.Draw(image)
    rects, glyphs = co.scene({"act": act, "at": at, "len": 999, "working": working, "seed": 5})
    for x, y, w, h, colour in rects:
        x0, y0, x1, y1 = round(x * UW), round(y * UH), round((x + w) * UW), round((y + h) * UH)
        if x1 > x0 and y1 > y0:
            draw.rectangle([x0, y0, x1 - 1, y1 - 1], fill=colour)
    for x, y, text, colour in glyphs:
        draw.text((round(x * UW), round(max(0, y) * UH)), text, fill=colour, font=FONT)
    return image


SCENES = {
    "fireplace": [0, 12, 33], "cocoa_hold": [3, 20], "cocoa_sip": [10, 35, 55],
    "lights": [3, 12, 45], "bed": [5, 20], "type": [3, 70], "tree": [60, 115], "snowman": [100],
    "coffee": [35], "read": [20], "dance": [3], "sleep": [10], "catch": [45], "wave": [4],
}
os.makedirs(OUT, exist_ok=True)
rows = [(act, at) for act, moments in SCENES.items() for at in moments]
columns = 4
sheet = Image.new("RGB", (columns * (W * 2 + 18), ((len(rows) + columns - 1) // columns) * (H + 30)), "#9a9a9a")
label_font = ImageFont.truetype("segoeui.ttf", 14)
for n, (act, at) in enumerate(rows):
    x, y = (n % columns) * (W * 2 + 18), (n // columns) * (H + 30)
    sheet.paste(frame(act, at, DARK), (x, y + 20))
    sheet.paste(frame(act, at, LIGHT), (x + W + 4, y + 20))
    ImageDraw.Draw(sheet).text((x + 4, y + 2), f"{act} @ {at}", fill="#111111", font=label_font)
sheet.save(os.path.join(OUT, "clawd_sheet.png"))

for act, length in (("fireplace", 48), ("cocoa_sip", 70), ("cocoa_hold", 96), ("lights", 60), ("bed", 84),
                    ("type", 80), ("tree", 120), ("dance", 24), ("read", 60)):
    frames = [frame(act, at, DARK, working=act == "type") for at in range(length)]
    frames[0].save(os.path.join(OUT, f"clawd_{act}.gif"), save_all=True, append_images=frames[1:],
                   duration=co.TICK_MS, loop=0, optimize=True)
print("saved to", OUT)
