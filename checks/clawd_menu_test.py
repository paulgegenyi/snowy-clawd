"""Checks Clawd's right-click menu in a test copy of Clawd kept off screen: lists
the menu's entries, picks a scene through the menu's own command and confirms
it is saved and followed, then opens the real pop-up menu at a spot on the
screen for a moment, saves a picture of it beside this script and closes it
by sending Escape to the menu itself (not to the keyboard).
Run: python clawd_menu_test.py"""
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

c.scene_var.set("fireplace")
c.choose_scene()
print("saved scene:", snow.load_settings()["clawd"]["scene"], "| Clawd now follows:", c.mode, "| doing:", c.state["act"])


def close_menu():
    time.sleep(1.2)
    found = user32.FindWindowW("#32768", None)
    if found:
        rect = wt.RECT()
        user32.GetWindowRect(ctypes.c_void_p(found), ctypes.byref(rect))
        ImageGrab.grab(bbox=(rect.left, rect.top, rect.right, rect.bottom), include_layered_windows=True).save(
            os.path.join(OUT, "clawd_menu.png"))
        print("pop-up menu was open at", (rect.left, rect.top, rect.right, rect.bottom))
        user32.PostMessageW(ctypes.c_void_p(found), 0x0100, 0x1B, 0)
    else:
        print("no pop-up menu window found")


threading.Thread(target=close_menu, daemon=True).start()
event = type("Event", (), {"x_root": 1100, "y_root": 260})()
c.on_menu(event)
c.root.update()
time.sleep(0.6)
print("menu closed again:", not user32.FindWindowW("#32768", None))
snow.save_settings(before)
print("settings put back to:", snow.load_settings()["clawd"])
c.root.destroy()
