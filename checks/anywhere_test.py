"""Checks where Clawd may go, on a hidden test copy: inside the Claude window
normally, and anywhere on the screen with "on top of every window" on; a drop
in that mode is remembered in screen pixels, and switching the mode keeps him
where he is. Clawd's saved spot is backed up and put back.
Run: python anywhere_test.py"""
import ctypes
import importlib.util
import os
import shutil

ctypes.windll.shcore.SetProcessDpiAwareness(2)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("clawd_overlay", os.path.join(HERE, "clawd_overlay.pyw"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)

backup = co.SPOT_FILE + ".test-backup"
if os.path.exists(co.SPOT_FILE):
    shutil.copy(co.SPOT_FILE, backup)
c = co.Clawd()
c.root.withdraw()
hwnd, _ = co.snow.find_claude_window()
c.box = co.snow.window_rect(hwnd)


def drop_at(x, y):
    c.grab = {"moved": True}
    c.at = (x, y)
    c.at = c.place()
    c.on_release(None)
    return tuple(int(v) for v in c.place())


c.always = False
print("Claude window", c.box, "| whole screen", (lambda: (setattr(c, "always", True), c.bounds())[1])())
c.always = False
print("only over Claude: dropped at (5000, 5000) ->", drop_at(5000, 5000), "| saved from Claude's right/top:", c.spot)
print("only over Claude: dropped at (-500, 300)  ->", drop_at(-500, 300))
c.always = True
c.free = None
print("anywhere: dropped at (5000, 5000)         ->", drop_at(5000, 5000), "| saved on screen:", c.free)
print("anywhere: dropped at (200, 1000)          ->", drop_at(200, 1000), "| saved on screen:", c.free)
c.root.destroy()
if os.path.exists(backup):
    shutil.move(backup, co.SPOT_FILE)
print("spot file put back")
