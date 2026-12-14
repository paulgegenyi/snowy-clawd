"""Draws every scene's pickup (dangle) and click (pet) reaction, plus the
fireplace scene, on one contact sheet, with the program's own drawing code.
Run: python reactions_preview.py <output.png> [scale]"""
import importlib.util
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("clawd_overlay", os.path.join(HERE, "clawd_overlay.pyw"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)

OUT = sys.argv[1] if len(sys.argv) > 1 else "reactions.png"
SCALE = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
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


ORIGINS = ["fireplace", "cocoa_sip", "cocoa_hold", "coffee", "lights", "bed", "sleep", "type", "tree",
           "snowman", "catch", "read", "dance", "wave", "hop", "think", "walk", "yawn", "look"]
COLUMNS = [("picked up", "dangle", 3), ("picked up", "dangle", 13), ("clicked", "pet", 6), ("clicked", "pet", 16)]
if len(sys.argv) > 3 and sys.argv[3] == "readme":  # the short version shown in the README
    ORIGINS = ["fireplace", "cocoa_hold", "lights", "bed", "type", "tree"]
    COLUMNS = [("picked up", "dangle", 13), ("clicked", "pet", 8)]
README = len(sys.argv) > 3 and sys.argv[3] == "readme"
NAMES = {"fireplace": "Fireplace", "cocoa_hold": "Hot chocolate", "lights": "Lights", "bed": "Bed", "type": "Laptop",
         "tree": "Tree"}
LEFT = 120 if README else 90
sheet = Image.new("RGB", (len(COLUMNS) * (W + 8) + LEFT, 24 + len(ORIGINS) * (H + 8)), "#9a9a9a")
draw = ImageDraw.Draw(sheet)
for c, (label, act, at) in enumerate(COLUMNS):
    draw.text((LEFT + c * (W + 8), 4), label.capitalize() if README else f"{label} @ {at}", fill="#111", font=LABEL)
for r, origin in enumerate(ORIGINS):
    y = 24 + r * (H + 8)
    draw.text((6, y + H // 2 - 8), NAMES.get(origin, origin) if README else origin, fill="#111", font=LABEL)
    for c, (_, act, at) in enumerate(COLUMNS):
        sheet.paste(frame({"act": act, "at": at, "len": 999, "working": False, "seed": 5, "from": origin}),
                    (LEFT + c * (W + 8), y))
sheet.save(OUT)
fire = Image.new("RGB", (W * 4 + 24, H), "#9a9a9a")
for i, at in enumerate((5, 33, 38, 41)):
    fire.paste(frame({"act": "fireplace", "at": at, "len": 999, "working": False, "seed": 5, "from": None}), (i * (W + 8), 0))
fire.save(OUT.replace(".png", "_fireplace.png"))
print("saved", OUT)
