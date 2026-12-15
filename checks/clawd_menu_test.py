"""Checks Clawd's right-click menu in a test copy of Clawd kept off screen: lists
the menu's entries, picks a scene through the menu's own command and confirms
it is saved and followed, then opens the real pop-up menu at a spot on the
screen, moves into the first group with the arrow keys (sent to the menu
itself, not to the keyboard), checks the preview card plays the hovered scene,
saves a picture of the menu and the card beside this script, and closes it.
Run: python clawd_menu_test.py
While the real Clawd is in use, set LEAVE_SCENE=1 to skip the scene pick, which
the real Clawd would otherwise follow for a few seconds."""
import ctypes
import ctypes.wintypes as wt
import importlib.util
import os
import threading
import time

from PIL import ImageGrab

ctypes.windll.shcore.SetProcessDpiAwareness(2)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("clawd_overlay", os.path.join(HERE, "clawd_overlay.pyw"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)
snow = co.snow
user32 = ctypes.windll.user32
user32.FindWindowW.restype = ctypes.c_void_p

before = snow.load_settings()
c = co.Clawd()
c.root.geometry("+-3000+-3000")
menu = c.build_menu()
entries = []
for i in range(menu.index("end") + 1):
    kind = menu.type(i)
    entries.append(kind if kind == "separator" else f"{kind}: {menu.entrycget(i, 'label')}")
print("menu entries:", entries)
print("groups:", [(group, len(items)) for group, items in co.GROUPS], "| scenes in all:", len(co.SCENES) - 1)

if not os.environ.get("LEAVE_SCENE"):
    c.scene_var.set("fireplace")
    c.choose_scene()
    print("saved scene:", snow.load_settings()["clawd"]["scene"], "| Clawd now follows:", c.mode)


def menu_window():
    return user32.FindWindowW("#32768", None)


def drive():
    time.sleep(1.0)
    keys = [0x28, 0x28, 0x27] + [0x28] * int(os.environ.get("EXTRA_DOWN", "0"))  # into the first group
    for key in keys:
        user32.PostMessageW(ctypes.c_void_p(menu_window()), 0x0100, key, 0)
        time.sleep(0.35)
    time.sleep(1.2)
    rects = []

    @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    def visit(hwnd, _):
        name = ctypes.create_unicode_buffer(16)
        user32.GetClassNameW(hwnd, name, 16)
        pid = wt.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        r = wt.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(r))
        ours = pid.value == os.getpid() and r.left > -1000 and 50 < r.right - r.left < 1200
        if user32.IsWindowVisible(hwnd) and (name.value == "#32768" or ours):
            rects.append((r.left, r.top, r.right, r.bottom))
        return True

    user32.EnumWindows(visit, 0)
    print("preview playing:", c.preview.key, "| frames drawn so far:", c.preview.at)
    if rects:
        box = (min(r[0] for r in rects), min(r[1] for r in rects), max(r[2] for r in rects), max(r[3] for r in rects))
        ImageGrab.grab(bbox=box, include_layered_windows=True).save(os.path.join(OUT, "clawd_menu.png"))
        print("menu and card pictured at", box)
    for _ in range(3):
        hwnd = menu_window()
        if hwnd:
            user32.PostMessageW(ctypes.c_void_p(hwnd), 0x0100, 0x1B, 0)
        time.sleep(0.3)


if os.environ.get("CLEAN_SHOT"):  # a plain backdrop behind the menu, for README pictures
    import tkinter as tk
    backdrop = tk.Toplevel(c.root)
    backdrop.overrideredirect(True)
    backdrop.attributes("-topmost", True)
    backdrop.configure(bg="#262624")
    backdrop.geometry("1320x760+640+60")
    backdrop.update()
threading.Thread(target=drive, daemon=True).start()
event = type("Event", (), {"x_root": 700, "y_root": 200})()
c.on_menu(event)
c.root.update()
time.sleep(0.6)
c.root.update()
print("menu closed again:", not menu_window(), "| preview hidden:", c.preview.key is None)
snow.save_settings(before)
print("settings put back to:", snow.load_settings()["clawd"])
c.root.destroy()
