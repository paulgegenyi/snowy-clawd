"""Measures the running snow: its CPU and Windows' compositor (dwm.exe) CPU over
a stretch of seconds, the smoothness numbers from status.json, which program
each point of the screen hands clicks to, and whether flakes really appear
on screen (two screen grabs a moment apart, counting small spots that changed).
Run: python snow_measure.py [seconds]"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import subprocess
import sys
import time

from PIL import ImageChops, ImageGrab

ctypes.windll.shcore.SetProcessDpiAwareness(2)  # real screen pixels, as the snow and Clawd use
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECONDS = float(sys.argv[1]) if len(sys.argv) > 1 else 15
user32 = ctypes.WinDLL("user32")
kernel32 = ctypes.WinDLL("kernel32")
user32.WindowFromPoint.argtypes = [wt.POINT]
user32.WindowFromPoint.restype = wt.HWND
user32.GetAncestor.argtypes = [wt.HWND, wt.UINT]
user32.GetAncestor.restype = wt.HWND
kernel32.OpenProcess.restype = wt.HANDLE


def pid_of(name):
    try:
        return int(open(os.path.join(HERE, name)).read().strip())
    except (OSError, ValueError):
        return 0


def cpu_seconds(pid):
    handle = kernel32.OpenProcess(0x1000, False, pid)
    if not handle:
        return None
    t = [wt.FILETIME() for _ in range(4)]
    kernel32.GetProcessTimes(handle, *[ctypes.byref(x) for x in t])
    kernel32.CloseHandle(handle)
    k = (t[2].dwHighDateTime << 32 | t[2].dwLowDateTime) / 1e7
    u = (t[3].dwHighDateTime << 32 | t[3].dwLowDateTime) / 1e7
    return k + u


def dwm_pid():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq dwm.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    return int(out.split(",")[1].strip('"')) if "dwm.exe" in out else 0


def exe_of(pid):
    handle = kernel32.OpenProcess(0x1000, False, pid)
    if not handle:
        return "?"
    buf = ctypes.create_unicode_buffer(1024)
    size = wt.DWORD(1024)
    kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size))
    kernel32.CloseHandle(handle)
    return os.path.basename(buf.value)


snow_pid, clawd_pid, dwm = pid_of("snow_overlay.pid"), pid_of("clawd_overlay.pid"), dwm_pid()
cores = os.cpu_count()
before = {p: cpu_seconds(p) for p in (snow_pid, dwm)}
start = time.perf_counter()
time.sleep(SECONDS)
elapsed = time.perf_counter() - start
for label, p in (("snow", snow_pid), ("dwm", dwm)):
    a, b = before[p], cpu_seconds(p)
    if a is None or b is None:
        print(f"{label}: cannot read CPU")
    else:
        share = (b - a) / elapsed
        print(f"{label} (pid {p}): {share * 100:.1f}% of one core = {share / cores * 100:.2f}% of the computer ({cores} cores)")

print("status:", open(os.path.join(HERE, "status.json")).read())

counts = {}
clawd_hits = 0
for gy in range(0, 1080, 30):
    for gx in range(0, 1920, 30):
        hwnd = user32.WindowFromPoint(wt.POINT(gx + 15, gy + 15))
        pid = wt.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        tag = "SNOW" if pid.value == snow_pid else ("CLAWD" if pid.value == clawd_pid else exe_of(pid.value))
        counts[tag] = counts.get(tag, 0) + 1
print("which program gets a click, over a 64x36 grid of points:", counts)

first = ImageGrab.grab(include_layered_windows=True)
time.sleep(0.05)
second = ImageGrab.grab(include_layered_windows=True)
diff = ImageChops.difference(first, second).convert("L").point(lambda v: 255 if v > 24 else 0)
box = diff.getbbox()
pixels = diff.load()
w, h = diff.size
seen = set()
spots = 0
for y in range(0, h):
    for x in range(0, w):
        if pixels[x, y] and (x, y) not in seen:
            stack = [(x, y)]
            seen.add((x, y))
            size = 0
            while stack:
                cx, cy = stack.pop()
                size += 1
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and pixels[nx, ny] and (nx, ny) not in seen:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            if size <= 150:
                spots += 1
print(f"small changed spots between two screen grabs 50 ms apart: {spots}")
out = os.path.dirname(os.path.abspath(__file__))
second.save(os.path.join(out, "snow_grab.png"))
print("grab size:", second.size)
