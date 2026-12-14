"""Tries the compositor snow in a test copy over the Claude window for a few
seconds (stop the real snow first): builds the flakes, shows them, counts
small spots that move between two screen grabs, measures this process's
processor use while Windows animates, and saves a grab beside this script.
Run: python compositor_test.py [amount] [opacity]"""
import ctypes
import importlib.util
import os
import sys
import time

from PIL import ImageChops, ImageGrab

ctypes.windll.shcore.SetProcessDpiAwareness(2)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("snow_overlay", os.path.join(HERE, "snow_overlay.pyw"))
snow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snow)
snow.CLASS_NAME = "ClaudeSnowCompositorTest"

s = snow.Snow()
if len(sys.argv) > 1:
    s.settings["snow"]["amount"] = int(sys.argv[1])
if len(sys.argv) > 2:
    s.settings["snow"]["opacity"] = int(sys.argv[2])
hwnd, _ = snow.find_claude_window()
t = time.perf_counter()
s.place(snow.window_rect(hwnd))
print(f"built {s.flakes_placed} flakes ({s.faint_flakes} faint) in {time.perf_counter() - t:.2f}s over {s.box}")
s.set_shown(True)
msg = snow.wt.MSG()


def pump(seconds):
    end = time.perf_counter() + seconds
    while time.perf_counter() < end:
        while snow.u32.PeekMessageW(ctypes.byref(msg), None, 0, 0, snow.PM_REMOVE):
            snow.u32.TranslateMessage(ctypes.byref(msg))
            snow.u32.DispatchMessageW(ctypes.byref(msg))
        time.sleep(0.2)


pump(1.5)
a = ImageGrab.grab(include_layered_windows=True)
time.sleep(0.25)
b = ImageGrab.grab(include_layered_windows=True)
diff = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 12 else 0)
print("changed pixels between two grabs 0.25 s apart:", sum(1 for v in diff.get_flattened_data() if v))
b.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "compositor_grab.png"))
cpu = time.process_time()
wall = time.perf_counter()
pump(6)
print(f"this process while Windows animates: {(time.process_time() - cpu) / (time.perf_counter() - wall) * 100:.2f}% of one core")
snow.u32.DestroyWindow(s.hwnd)
