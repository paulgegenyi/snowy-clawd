"""Shows a test copy of Clawd for a few seconds over a plain backdrop, light on
the left and dark on the right, in two scenes, and saves a picture of each so
his drop shadow can be judged on both. Run: python shadow_check.py [scene[:tick] ...]
(default: fireplace and cozy_kitten; coffee:30 shows the coffee scene at tick 30)."""
import ctypes
import importlib.util
import os
import sys
import time
import tkinter as tk

from PIL import ImageGrab

ctypes.windll.shcore.SetProcessDpiAwareness(2)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("clawd_overlay", os.path.join(HERE, "clawd_overlay.pyw"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)

c = co.Clawd()
backdrop = tk.Toplevel(c.root)
backdrop.overrideredirect(True)
backdrop.attributes("-topmost", True)
backdrop.geometry(f"{c.w * 2 + 60}x{c.h + 40}+60+60")
canvas = tk.Canvas(backdrop, width=c.w * 2 + 60, height=c.h + 40, highlightthickness=0, bg="#faf9f5")
canvas.pack()
canvas.create_rectangle(c.w + 30, 0, c.w * 2 + 60, c.h + 40, fill="#262624", outline="")
backdrop.update()
c.root.lift()
c.root.attributes("-topmost", True)
c.always, c.mode = True, "fireplace"
picks = sys.argv[1:] or ["fireplace", "cozy_kitten"]
for pick, x in [(pick, 80) for pick in picks] + [(pick, 110 + c.w) for pick in picks]:
    scene, _, tick = pick.partition(":")
    c.mode = scene
    c.state = co.begin(scene, False)
    if tick:
        c.state.update(at=int(tick), len=10**6)
        c.tick = lambda: None  # hold this moment still for the picture
    c.free = (x, 80)
    c.set_shown(True)
    c.place()
    c.draw(*co.safe_scene(c.state))
    for _ in range(20):
        c.root.update()
        time.sleep(0.05)
    side = "light" if x < 100 else "dark"
    ImageGrab.grab(bbox=(x - 10, 70, x + c.w + 10, 80 + c.h + 12)).save(os.path.join(OUT, f"shadow_{pick.replace(':', '_')}_{side}.png"))
c.root.destroy()
print("saved shadow pictures beside this script")
