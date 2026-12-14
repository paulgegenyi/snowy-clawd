"""Makes an animated GIF of the snow for the README, without showing anything:
the snow's own flake pictures and motion (fall, sway, turning crystals) over a
plain mock-up of an app window, with the calm middle "reading area".
Run: python snow_preview.py <output.gif>"""
import importlib.util
import math
import os
import random
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("snow_overlay", os.path.join(HERE, "snow_overlay.pyw"))
snow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snow)

OUT = sys.argv[1] if len(sys.argv) > 1 else "snow.gif"
W, H, SCALE, FPS, SECONDS = 720, 420, 1.25, 25, 4
random.seed(7)
settings = dict(snow.DEFAULTS["snow"], amount=34, opacity=70)


def picture(size, pixels):
    image = Image.frombuffer("RGBA", (size, size), bytes(pixels), "raw", "BGRA", 0, 1)
    r, g, b, a = image.split()
    unpremultiplied = [Image.frombuffer("L", (size, size), bytes(
        min(255, round(c * 255 / av)) if av else 0 for c, av in zip(ch.get_flattened_data(), a.get_flattened_data())),
        "raw", "L", 0, 1) for ch in (r, g, b)]
    return Image.merge("RGBA", (*unpremultiplied, a))


sprites = {}
strength = settings["opacity"] / 100
for name, (radius, colour, solid, shadow) in snow.DISCS.items():
    r = radius * SCALE
    size = int(2 * (r + 2)) | 1
    inside = (lambda r: lambda x, y: x * x + y * y <= r * r)(r)
    sprites[name] = [picture(size, snow.render(size, inside, colour, solid, shadow, strength * k)) for k in (1, snow.FAINT)]
for name, arm in snow.CRYSTALS.items():
    a = arm * SCALE
    size = int(2 * (a + 2)) | 1
    sprites[name] = [picture(size, snow.render(size, snow.crystal_shape(a, SCALE), (255, 255, 255), 1.0, 0.42, strength * k))
                     for k in (1, snow.FAINT)]

background = Image.new("RGBA", (W, H), "#262624")
draw = ImageDraw.Draw(background)
draw.rectangle([0, 0, 150, H], fill="#1f1e1d")
for i in range(7):
    draw.rounded_rectangle([16, 60 + i * 34, 130 - (i * 13) % 40, 74 + i * 34], 5, fill="#30302e")
for i, (x0, x1) in enumerate([(240, 610), (300, 640), (240, 560), (240, 630), (240, 590)]):
    draw.rounded_rectangle([x0, 50 + i * 56, x1, 76 + i * 56], 8, fill="#30302e")
draw.rounded_rectangle([230, H - 70, 650, H - 22], 12, fill="#30302e", outline="#3d3d3a")

flakes = []
left, right = snow.READING_AREA[0] * W, snow.READING_AREA[1] * W
for _ in range(settings["amount"]):
    roll = random.random()
    for share, layer, speeds, sways in snow.LAYERS:
        if roll < share:
            break
        roll -= share
    name = layer
    if layer == "near" and random.random() < 0.35:
        name = "small"
    elif layer == "big" and random.random() < 0.6:
        name = "large"
    x = random.uniform(0, W)
    flakes.append({
        "sprite": sprites[name][1 if left < x < right else 0], "x": x, "y": random.uniform(0, H),
        "fall": random.uniform(*speeds) * SCALE * settings["speed"] / 100 * 1.6,
        "sway": random.uniform(*sways) * SCALE * 0.6, "pace": random.uniform(0.15, 0.4), "phase": random.uniform(0, math.tau),
        "spin": random.choice((-1, 1)) * random.uniform(8, 18) if name in ("small", "large") else 0,
    })

frames = []
for n in range(FPS * SECONDS):
    t = n / FPS
    frame = background.copy()
    for f in flakes:
        size = f["sprite"].width
        y = (f["y"] + f["fall"] * t) % (H + size * 2) - size
        x = f["x"] + math.sin(t * f["pace"] * math.tau + f["phase"]) * f["sway"] - size / 2
        sprite = f["sprite"].rotate(f["spin"] * t, resample=Image.BICUBIC) if f["spin"] else f["sprite"]
        frame.alpha_composite(sprite, (round(x), round(y)))
    frames.append(frame.convert("RGB"))
frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=round(1000 / FPS), loop=0, optimize=True)
print("saved", OUT, f"{os.path.getsize(OUT) // 1024} KB")
