"""Draws the plugin's 512 x 512 icon from Clawd's own drawing code: Clawd in
his beanie on a night-blue tile with a few snowflakes.
Run: python make_icon.py   (writes .claude-plugin/icon.png)"""
import importlib.util
import os
import random

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("clawd_overlay", os.path.join(HERE, "clawd_overlay.pyw"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)

SIZE = 512
icon = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
draw = ImageDraw.Draw(icon)
draw.rounded_rectangle([0, 0, SIZE - 1, SIZE - 1], 96, fill="#1d2433")
random.seed(3)
for _ in range(26):
    x, y, r = random.uniform(30, SIZE - 30), random.uniform(30, SIZE - 30), random.choice((3, 4, 5, 6))
    draw.ellipse([x - r, y - r, x + r, y + r], fill=(235, 242, 250, random.choice((120, 170, 230))))

p_rects = []
co.draw_clawd(p_rects, {"x": 0, "y": 0, "eyes": "happy", "left": "side", "right": "side", "legs": "stand", "hat": True})
left = min(r[0] for r in p_rects)
top = min(r[1] for r in p_rects)
right = max(r[0] + r[2] for r in p_rects)
bottom = max(r[1] + r[3] for r in p_rects)
uw = 340 / (right - left)
uh = uw * 13 / 6
ox = (SIZE - (right - left) * uw) / 2 - left * uw
oy = (SIZE - (bottom - top) * uh) / 2 - top * uh + 10
for x, y, w, h, colour in p_rects:
    draw.rectangle([round(ox + x * uw), round(oy + y * uh), round(ox + (x + w) * uw) - 1, round(oy + (y + h) * uh) - 1], fill=colour)
os.makedirs(os.path.join(HERE, ".claude-plugin"), exist_ok=True)
icon.save(os.path.join(HERE, ".claude-plugin", "icon.png"))
print("saved .claude-plugin/icon.png")
