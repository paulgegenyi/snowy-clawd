"""Checks the snow sits directly on top of the Claude window and nowhere else:
it is not an always-on-top window, the first visible window under it is
Claude, and a test window put in front of Claude (and made active for a
moment) covers the snow, while the snow keeps showing on the rest of Claude.
The window that was active before is made active again at the end.
Run while the snow and the Claude app are running: python snow_stacking_test.py"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import time
import tkinter as tk

from PIL import ImageGrab

ctypes.windll.shcore.SetProcessDpiAwareness(2)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
user32 = ctypes.WinDLL("user32")
user32.FindWindowW.restype = wt.HWND
user32.GetForegroundWindow.restype = wt.HWND
user32.GetWindow.restype = wt.HWND
user32.GetWindow.argtypes = [wt.HWND, wt.UINT]
user32.GetParent.restype = wt.HWND
user32.GetWindowLongW.restype = ctypes.c_long
STATUS = os.path.join(os.path.expanduser("~"), ".claude", "snowy-clawd", "status.json")
BLUE = (43, 108, 176)


def stack():
    """Visible top-level windows from the front to the back."""
    order, hwnd = [], user32.GetWindow(user32.GetForegroundWindow(), 0)  # GW_HWNDFIRST
    while hwnd:
        if user32.IsWindowVisible(hwnd):
            order.append(hwnd)
        hwnd = user32.GetWindow(hwnd, 2)
    return order


snow = user32.FindWindowW("ClaudeSnowOverlay", None)
status = json.load(open(STATUS, encoding="utf-8"))
claude_box = status["box"]
order = stack()
claude = next(h for h in order if user32.GetWindowTextLengthW(h) and "Claude" in (lambda b: (user32.GetWindowTextW(h, b, 64), b.value)[1])(ctypes.create_unicode_buffer(64)))
print("snow is an always-on-top window:", bool(user32.GetWindowLongW(snow, -20) & 0x8))
print("first visible window under the snow is Claude:", order[order.index(snow) + 1] == claude)

before = user32.GetForegroundWindow()
root = tk.Tk()
root.overrideredirect(True)
x, y = claude_box[0] + claude_box[2] // 2 - 300, claude_box[1] + claude_box[3] // 2 - 180
root.geometry(f"600x360+{x}+{y}")
root.configure(bg="#2b6cb0")
root.update()
test = user32.GetParent(root.winfo_id()) or root.winfo_id()
user32.SetForegroundWindow(test)
for _ in range(8):
    root.update()
    time.sleep(0.1)
order = stack()
print("front to back: test window", order.index(test), "| snow", order.index(snow), "| Claude", order.index(claude))
print("snow still showing while another window is active:", json.load(open(STATUS, encoding="utf-8"))["shown"])
inside = ImageGrab.grab(bbox=(x + 10, y + 10, x + 590, y + 350)).convert("RGB")
stray = sum(1 for p in inside.get_flattened_data() if abs(p[0] - BLUE[0]) + abs(p[1] - BLUE[1]) + abs(p[2] - BLUE[2]) > 30)
print("snow pixels drawn over the test window (should be 0):", stray)
root.destroy()
if before:
    user32.SetForegroundWindow(before)
time.sleep(0.6)
order = stack()
print("after closing it, the first visible window under the snow is Claude:", order[order.index(snow) + 1] == claude)
