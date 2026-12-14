"""Says which program has the keyboard, and whether Clawd's window sits above
the snow's (top-level windows are listed front to back).
Run: python zorder_check.py"""
import ctypes
import ctypes.wintypes as wt
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
user32 = ctypes.WinDLL("user32")
user32.GetForegroundWindow.restype = wt.HWND
pids = {name: int(open(os.path.join(HERE, f"{name}_overlay.pid")).read()) for name in ("snow", "clawd")}
order = []


@ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
def visit(hwnd, _):
    pid = wt.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    for name, p in pids.items():
        if pid.value == p and user32.IsWindowVisible(hwnd):
            order.append(name)
    return True


user32.EnumWindows(visit, 0)
print("front-to-back order of their visible windows:", order)
fg = user32.GetForegroundWindow()
pid = wt.DWORD()
user32.GetWindowThreadProcessId(fg, ctypes.byref(pid))
print("keyboard is with pid", pid.value, "(snow is", pids["snow"], ", clawd is", pids["clawd"], ")")
