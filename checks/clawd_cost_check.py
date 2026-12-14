"""Measures the running Clawd's processor use in a few scenes (10 seconds each)
and saves a picture of his real window in each, then puts the scene that was
chosen back. Run while Clawd is running and showing: python clawd_cost_check.py [scene ...]"""
import ctypes
import ctypes.wintypes as wt
import importlib.util
import json
import os
import sys
import time

from PIL import ImageGrab

ctypes.windll.shcore.SetProcessDpiAwareness(2)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("snow_overlay", os.path.join(HERE, "snow_overlay.pyw"))
snow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snow)
STATUS = os.path.join(snow.DATA, "clawd_status.json")
kernel32 = ctypes.windll.kernel32


def cpu_seconds(pid):
    handle = kernel32.OpenProcess(0x1000, False, pid)
    times = [wt.FILETIME() for _ in range(4)]
    kernel32.GetProcessTimes(handle, *[ctypes.byref(t) for t in times])
    kernel32.CloseHandle(handle)
    return sum(((t.dwHighDateTime << 32) | t.dwLowDateTime) / 1e7 for t in times[2:])


def set_scene(key):
    settings = snow.load_settings()
    settings["clawd"]["scene"] = key
    snow.save_settings(settings)


pid = snow.read_pid_file(snow.CLAWD_PID_FILE)
chosen = snow.load_settings()["clawd"]["scene"]
for key in sys.argv[1:] or [chosen]:
    set_scene(key)
    time.sleep(2)
    start, began = cpu_seconds(pid), time.perf_counter()
    time.sleep(10)
    share = (cpu_seconds(pid) - start) / (time.perf_counter() - began)
    status = json.load(open(STATUS, encoding="utf-8"))
    x, y, w, h = status["window"]
    ImageGrab.grab(bbox=(x, y, x + w, y + h), include_layered_windows=True).save(os.path.join(OUT, f"live_{key}.png"))
    print(f"{key}: {share * 100:.1f}% of one core | showing {status['mode']} | problems {len(status.get('scene_problems', []))}")
set_scene(chosen)
print("scene put back to", chosen)
