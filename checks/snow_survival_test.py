"""Checks the snow stays on the Claude window through the things that used to
lose it, on the real Claude window (so the Claude app briefly minimises and
hides itself during the test, and is shown again at the end):
  1. another window comes in front of Claude and Claude comes back
  2. the snow is shoved to the back of all windows
  3. the swap the snow uses when Claude is the first ordinary window
  4. Claude is minimised and restored
  5. Claude's window is hidden (as in the tray) for longer than the old
     30-second quit, then shown again
After each: is the snow (and Clawd) still running, and is the snow directly on
top of Claude with nothing in between? Run while the snow, Clawd and the Claude
app are running: python snow_survival_test.py"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import time
import tkinter as tk

ctypes.windll.shcore.SetProcessDpiAwareness(2)
u = ctypes.windll.user32
k = ctypes.windll.kernel32
u.GetWindow.restype = wt.HWND
u.GetWindow.argtypes = [wt.HWND, wt.UINT]
u.FindWindowW.restype = wt.HWND
u.GetForegroundWindow.restype = wt.HWND
u.GetParent.restype = wt.HWND
u.SetWindowPos.argtypes = [wt.HWND, wt.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.UINT]
k.OpenProcess.restype = wt.HANDLE
DATA = os.path.join(os.path.expanduser("~"), ".claude", "snowy-clawd")
FLAGS = 0x1 | 0x2 | 0x10  # no move, no size, no activate
results = []


def alive(pid_file):
    try:
        pid = int(open(os.path.join(DATA, pid_file)).read())
    except (OSError, ValueError):
        return False
    handle = k.OpenProcess(0x1000, False, pid)
    if not handle:
        return False
    code = wt.DWORD()
    k.GetExitCodeProcess(handle, ctypes.byref(code))
    k.CloseHandle(handle)
    return code.value == 259  # still running


def snow_hwnd():
    return u.FindWindowW("ClaudeSnowOverlay", None)


def claude_hwnd():
    return json.load(open(os.path.join(DATA, "status.json"), encoding="utf-8")), None


def find_claude():
    import importlib.util
    spec = importlib.util.spec_from_file_location("s", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "snow_overlay.pyw"))
    s = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(s)
    return s.find_claude_window()[0]


def directly_on_claude(claude):
    below = u.GetWindow(snow_hwnd(), 2)
    while below and below != claude and not u.IsWindowVisible(below):
        below = u.GetWindow(below, 2)
    return below == claude and bool(u.IsWindowVisible(snow_hwnd()))


def wait_until(test, seconds):
    end = time.time() + seconds
    while time.time() < end:
        if test():
            return round(seconds - (end - time.time()), 2)
        time.sleep(0.05)
    return None


def report(name, ok, detail=""):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""))


claude = find_claude()
print("Claude window:", claude, "| snow running:", alive("snow_overlay.pid"), "| Clawd running:", alive("clawd_overlay.pid"))

# 1. another window in front, then Claude back in front
root = tk.Tk()
root.overrideredirect(True)
root.geometry("500x300+700+350")
root.configure(bg="#2b6cb0")
root.update()
test = u.GetParent(root.winfo_id()) or root.winfo_id()
u.SetForegroundWindow(test)
root.update()
time.sleep(0.5)
root.update()
report("1a. a window in front of Claude covers the snow too", directly_on_claude(claude) and u.GetWindow(test, 2) is not None)
root.destroy()
u.SetForegroundWindow(claude)
took = wait_until(lambda: directly_on_claude(claude), 2.0)
report("1b. Claude back in front: snow directly on Claude", took is not None, f"after {took} s")

# 2. switching quickly back and forth between another window and Claude, 10 times
other = tk.Tk()
other.overrideredirect(True)
other.geometry("900x600+300+200")
other.configure(bg="#2b6cb0")
other.update()
other_hwnd = u.GetParent(other.winfo_id()) or other.winfo_id()
times = []
for _ in range(10):
    u.SetForegroundWindow(other_hwnd)
    other.update()
    time.sleep(0.3)
    other.update()
    u.SetForegroundWindow(claude)
    other.update()
    times.append(wait_until(lambda: directly_on_claude(claude), 2.0))
other.destroy()
report("2. ten quick switches: snow back directly on Claude every time", None not in times,
       f"slowest {max(t for t in times if t is not None) if any(t is not None for t in times) else '-'} s, missed {times.count(None)}")

# 3. the swap, done from a program that is not in front
u.SetWindowPos(snow_hwnd(), claude, 0, 0, 0, 0, FLAGS)
u.SetWindowPos(claude, snow_hwnd(), 0, 0, 0, 0, FLAGS)
report("3. the swap puts the snow directly on Claude", directly_on_claude(claude))

# 4. minimise and restore
u.ShowWindow(claude, 6)  # SW_MINIMIZE
hidden = wait_until(lambda: not u.IsWindowVisible(snow_hwnd()), 2.0)
report("4a. Claude minimised: snow hides", hidden is not None, f"after {hidden} s")
time.sleep(2)
u.ShowWindow(claude, 9)  # SW_RESTORE
u.SetForegroundWindow(claude)
took = wait_until(lambda: directly_on_claude(claude), 3.0)
report("4b. Claude restored: snow back directly on Claude", took is not None, f"after {took} s")

# 5. Claude's window hidden for 40 seconds (longer than the old 30-second quit)
try:
    u.ShowWindow(claude, 0)  # SW_HIDE
    time.sleep(40)
    report("5a. after 40 s with Claude's window hidden: snow still running", alive("snow_overlay.pid"))
    report("5b. ... and Clawd still running", alive("clawd_overlay.pid"))
finally:
    u.ShowWindow(claude, 5)  # SW_SHOW
    u.SetForegroundWindow(claude)
took = wait_until(lambda: directly_on_claude(claude), 4.0)
report("5c. Claude shown again: snow back directly on Claude", took is not None, f"after {took} s")
clawd = json.load(open(os.path.join(DATA, "clawd_status.json"), encoding="utf-8"))
report("5d. ... and Clawd showing again", wait_until(lambda: json.load(open(os.path.join(DATA, "clawd_status.json"), encoding="utf-8"))["shown"], 4.0) is not None)

log = os.path.join(DATA, "errors.log")
report("6. no errors logged by the snow or Clawd", not os.path.exists(log), open(log, encoding="utf-8").read()[-600:] if os.path.exists(log) else "")
print(f"\n{sum(results)} of {len(results)} passed")
