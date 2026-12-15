"""Snow over the Claude desktop app.

Softly falling snow over the Claude app's window. It always falls there while
Claude is open (not minimised), also when another app is the active one, and
it sits in the window stacking order directly on top of Claude and nowhere
else: a window in front of Claude covers the snow too, so it never shows above
other windows. The program draws each kind of flake once, then hands
Windows' own screen compositor (DirectComposition) a description of every
flake's endless fall: where it starts, how fast it falls, how it sways, how a
crystal turns. Windows plays that loop on the graphics chip by itself, so this
program uses almost no processor: it only wakes a few times a second to follow
Claude's window. Clicks, typing and scrolling pass straight through to Claude.
Minimising Claude only hides the snow; it stops by itself when Claude has been
closed for 30 seconds.

How it looks (amount, opacity, speed, size, crystals, and whether the reading
area in the middle stays calm) comes from settings.json in
%USERPROFILE%\\.claude\\snowy-clawd, which panel.pyw, Clawd's right-click menu
and the /snowy command write. Changes show within a second. That folder also
holds the state files, so updating the plugin never loses them.

Run (no console window):
    pythonw snow_overlay.pyw          turn the snow on, or off if it is already on
    pythonw snow_overlay.pyw start    turn it on (does nothing if already on)
    pythonw snow_overlay.pyw stop     turn it off
While it runs, status.json in that folder says what it found and what it shows.

clawd_overlay.pyw, panel.pyw and snowy.py borrow helpers from this file
(process_path, process_started, find_claude_window, window_rect, window_pid,
load_settings, save_settings, claim_single_instance, DATA and more): keep those
names, and keep the file safe to import (nothing runs until main()).
Needs Windows 10 or 11.
"""

import ctypes
import ctypes.wintypes as wt
import json
import math
import os
import random
import sys
import time
import traceback
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.expanduser("~"), ".claude", "snowy-clawd")  # settings and state, kept across updates
os.makedirs(DATA, exist_ok=True)
PID_FILE = os.path.join(DATA, "snow_overlay.pid")
STATUS_FILE = os.path.join(DATA, "status.json")
ERROR_LOG = os.path.join(DATA, "errors.log")
SETTINGS_FILE = os.path.join(DATA, "settings.json")
CLAWD_PID_FILE = os.path.join(DATA, "clawd_overlay.pid")
PANEL_TITLE = "Snow & Clawd"
CLAUDE_GONE_SECONDS = 30

DEFAULTS = {
    "startup": {
        "with_claude_code": True,  # start what is switched on below whenever a Claude Code session starts
        "snow": True,
        "clawd": True,
    },
    "snow": {
        "amount": 45,        # flakes on screen
        "opacity": 45,       # percent
        "speed": 60,         # percent of a brisk snowfall
        "size": 100,         # percent
        "crystals": True,    # some big flakes are turning six-armed crystals
        "reading_area": "faint",  # the middle of the window: "same", "faint" or "clear"
    },
    "clawd": {
        "scene": "auto",     # "auto" = a bit of everything, or one scene kept on a loop
        "change_every": 30,  # seconds, in "auto": how long he keeps one activity
        "always": False,     # "Always on top": over every window, and anywhere on the screen
    },
}
READING_AREA = (0.28, 0.78)   # share of the window's width where the chat column usually sits
FAINT = 0.3                   # how visible flakes in the reading area are, when "faint"

SHADOW = (70, 92, 122)
# share of flakes, look, speed range and sway range in pixels a second at 100% display scale
LAYERS = [
    (0.40, "far", (20, 32), (6, 12)),
    (0.35, "mid", (32, 50), (10, 18)),
    (0.17, "near", (50, 72), (14, 24)),
    (0.08, "big", (66, 90), (18, 30)),
]
# radius at 100% scale, colour, how solid, how strong the shadow
DISCS = {
    "far": (1.0, (214, 225, 239), 0.8, 0.40),
    "mid": (1.45, (232, 240, 249), 0.92, 0.48),
    "near": (2.0, (240, 246, 252), 1.0, 0.52),
    "big": (2.6, (244, 248, 253), 1.0, 0.55),
}
CRYSTALS = {"small": 5.0, "large": 6.6}  # arm length at 100% scale

# Shared with clawd_overlay.pyw: only the settings it has always had here.
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
dwmapi = ctypes.windll.dwmapi
user32.GetWindowLongW.restype = ctypes.c_long
user32.SetWindowLongW.restype = ctypes.c_long
user32.GetForegroundWindow.restype = wt.HWND
user32.GetAncestor.restype = wt.HWND
user32.GetParent.restype = wt.HWND

# Private copies, so the argument types set below never touch Clawd's calls.
u32 = ctypes.WinDLL("user32")
k32 = ctypes.WinDLL("kernel32")

PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
GWL_EXSTYLE = -20
WS_POPUP = 0x80000000
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
WS_EX_TOPMOST = 0x00000008
WS_EX_NOREDIRECTIONBITMAP = 0x00200000
LWA_ALPHA = 0x2
DWMWA_EXTENDED_FRAME_BOUNDS = 9
GA_ROOT = 2
SW_HIDE = 0
SW_SHOWNOACTIVATE = 4
HWND_TOPMOST = -1
SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
PM_REMOVE = 0x0001


class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wt.UINT), ("style", wt.UINT), ("lpfnWndProc", ctypes.c_void_p),
        ("cbClsExtra", ctypes.c_int), ("cbWndExtra", ctypes.c_int), ("hInstance", wt.HINSTANCE),
        ("hIcon", wt.HICON), ("hCursor", wt.HICON), ("hbrBackground", wt.HBRUSH),
        ("lpszMenuName", wt.LPCWSTR), ("lpszClassName", wt.LPCWSTR), ("hIconSm", wt.HICON),
    ]


class WINDOWPLACEMENT(ctypes.Structure):
    _fields_ = [
        ("length", wt.UINT), ("flags", wt.UINT), ("showCmd", wt.UINT),
        ("ptMinPosition", wt.POINT), ("ptMaxPosition", wt.POINT), ("rcNormalPosition", wt.RECT),
    ]


class GUID(ctypes.Structure):
    _fields_ = [("bytes", ctypes.c_ubyte * 16)]


class D3D11_BOX(ctypes.Structure):
    _fields_ = [(name, wt.UINT) for name in ("left", "top", "front", "right", "bottom", "back")]


INT = ctypes.c_int
k32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
k32.GetModuleHandleW.restype = wt.HMODULE
u32.RegisterClassExW.argtypes = [ctypes.POINTER(WNDCLASSEXW)]
u32.RegisterClassExW.restype = wt.ATOM
u32.CreateWindowExW.argtypes = [wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD, INT, INT, INT, INT,
                                wt.HWND, wt.HMENU, wt.HINSTANCE, wt.LPVOID]
u32.CreateWindowExW.restype = wt.HWND
u32.DestroyWindow.argtypes = [wt.HWND]
u32.ShowWindow.argtypes = [wt.HWND, INT]
u32.SetWindowPos.argtypes = [wt.HWND, wt.HWND, INT, INT, INT, INT, wt.UINT]
u32.SetLayeredWindowAttributes.argtypes = [wt.HWND, wt.DWORD, ctypes.c_ubyte, wt.DWORD]
u32.PeekMessageW.argtypes = [ctypes.POINTER(wt.MSG), wt.HWND, wt.UINT, wt.UINT, wt.UINT]
u32.TranslateMessage.argtypes = [ctypes.POINTER(wt.MSG)]
u32.DispatchMessageW.argtypes = [ctypes.POINTER(wt.MSG)]
u32.GetForegroundWindow.restype = wt.HWND
u32.SetForegroundWindow.argtypes = [wt.HWND]
u32.GetAncestor.argtypes = [wt.HWND, wt.UINT]
u32.GetAncestor.restype = wt.HWND
u32.IsWindow.argtypes = [wt.HWND]
u32.IsIconic.argtypes = [wt.HWND]
u32.GetWindowLongW.argtypes = [wt.HWND, INT]
u32.GetWindowLongW.restype = ctypes.c_long
u32.GetWindowTextW.argtypes = [wt.HWND, wt.LPWSTR, INT]
GW_HWNDNEXT, GW_HWNDPREV = 2, 3
EVENT_SYSTEM_FOREGROUND = 0x0003
WINEVENT_OUTOFCONTEXT = 0x0000
QS_ALLINPUT = 0x04FF
WINEVENTPROC = ctypes.WINFUNCTYPE(None, wt.HANDLE, wt.DWORD, wt.HWND, ctypes.c_long, ctypes.c_long, wt.DWORD, wt.DWORD)
u32.GetWindow.argtypes = [wt.HWND, wt.UINT]
u32.GetWindow.restype = wt.HWND
u32.IsWindowVisible.argtypes = [wt.HWND]
u32.SetWinEventHook.argtypes = [wt.DWORD, wt.DWORD, wt.HMODULE, WINEVENTPROC, wt.DWORD, wt.DWORD, wt.DWORD]
u32.SetWinEventHook.restype = wt.HANDLE
u32.UnhookWinEvent.argtypes = [wt.HANDLE]
u32.MsgWaitForMultipleObjects.argtypes = [wt.DWORD, ctypes.c_void_p, wt.BOOL, wt.DWORD, wt.DWORD]

DEFAULT_WINDOW_PROC = ctypes.cast(u32.DefWindowProcW, ctypes.c_void_p).value
CLASS_NAME = "ClaudeSnowOverlay"


# ---- helpers Clawd and the panel use too ----

def process_path(pid):
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not handle:
        return ""
    try:
        size = wt.DWORD(1024)
        buffer = ctypes.create_unicode_buffer(1024)
        if kernel32.QueryFullProcessImageNameW(handle, 0, buffer, ctypes.byref(size)):
            return buffer.value
        return ""
    finally:
        kernel32.CloseHandle(handle)


def window_pid(hwnd):
    pid = wt.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value


def window_rect(hwnd):
    rect = wt.RECT()
    if dwmapi.DwmGetWindowAttribute(hwnd, DWMWA_EXTENDED_FRAME_BOUNDS, ctypes.byref(rect), ctypes.sizeof(rect)) != 0:
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
    return rect.left, rect.top, rect.right - rect.left, rect.bottom - rect.top


def window_title(hwnd):
    buffer = ctypes.create_unicode_buffer(128)
    user32.GetWindowTextW(hwnd, buffer, 128)
    return buffer.value


def window_size(hwnd):
    """A window's size, also while it is minimised (then its normal size)."""
    if user32.IsIconic(hwnd):
        placement = WINDOWPLACEMENT()
        placement.length = ctypes.sizeof(placement)
        user32.GetWindowPlacement(hwnd, ctypes.byref(placement))
        rect = placement.rcNormalPosition
        return rect.right - rect.left, rect.bottom - rect.top
    return window_rect(hwnd)[2:]


def find_claude_window():
    """The Claude desktop app's main window: the largest visible window of a
    claude.exe, minimised or not."""
    found = []
    titles = {}

    @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    def visit(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return True
        path = process_path(window_pid(hwnd))
        if os.path.basename(path).lower() != "claude.exe":
            return True
        w, h = window_size(hwnd)
        if w > 300 and h > 200:
            found.append((w * h, hwnd))
            title = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, title, length + 1)
            titles[hwnd] = title.value
        return True

    user32.EnumWindows(visit, 0)
    if not found:
        return None, ""
    hwnd = max(found)[1]
    return hwnd, titles.get(hwnd, "")


def claude_app_open():
    """True while the Claude desktop app runs, also with its window hidden or in the tray."""
    found = []

    @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    def visit(hwnd, _):
        if user32.GetWindowTextLengthW(hwnd) and os.path.basename(process_path(window_pid(hwnd))).lower() == "claude.exe":
            found.append(hwnd)
            return False
        return True

    user32.EnumWindows(visit, 0)
    return bool(found)


_last_logged = [""]


def log_error(where, text=None):
    """Write an unexpected error to errors.log in the settings folder (once per
    distinct error), so a problem leaves a trace instead of ending the program."""
    text = text or traceback.format_exc()
    if text == _last_logged[0]:
        return
    _last_logged[0] = text
    try:
        if os.path.exists(ERROR_LOG) and os.path.getsize(ERROR_LOG) > 200_000:
            os.replace(ERROR_LOG, ERROR_LOG + ".old")
        with open(ERROR_LOG, "a", encoding="utf-8") as file:
            file.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {where}\n{text}\n")
    except OSError:
        pass


def read_pid_file(path):
    try:
        with open(path, encoding="utf-8") as file:
            return int(file.read().strip())
    except (OSError, ValueError):
        return 0


def clawd_window():
    """Clawd's window, if he is showing, so the snow can sit just under him."""
    pid = read_pid_file(CLAWD_PID_FILE)
    if not pid:
        return None
    found = []

    @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    def visit(hwnd, _):
        if (window_pid(hwnd) == pid and user32.IsWindowVisible(hwnd)
                and user32.GetWindowLongW(hwnd, GWL_EXSTYLE) & WS_EX_TOPMOST):
            found.append(hwnd)
            return False
        return True

    user32.EnumWindows(visit, 0)
    return found[0] if found else None


def ours_in_front(front):
    """True when the window in front is the settings panel or Clawd's menu,
    so the snow and Clawd stay visible while you change them."""
    if not front:
        return False
    if window_title(user32.GetAncestor(front, GA_ROOT) or front) == PANEL_TITLE:
        return True
    pid = window_pid(front)
    return pid != 0 and pid == read_pid_file(CLAWD_PID_FILE)


def load_settings():
    settings = json.loads(json.dumps(DEFAULTS))
    try:
        with open(SETTINGS_FILE, encoding="utf-8-sig") as file:  # also when an editor added a byte-order mark
            stored = json.load(file)
        for part in settings:
            if isinstance(stored.get(part), dict):
                for key, value in stored[part].items():
                    if key in settings[part] and type(value) is type(settings[part][key]):
                        settings[part][key] = value
    except (OSError, ValueError):
        pass
    return settings


def save_settings(settings):
    temporary = SETTINGS_FILE + ".tmp"
    with open(temporary, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=2)
    os.replace(temporary, SETTINGS_FILE)


def process_started(pid):
    """When a process started, in seconds since 1970, or None."""
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not handle:
        return None
    try:
        times = [wt.FILETIME() for _ in range(4)]
        if not kernel32.GetProcessTimes(handle, *[ctypes.byref(t) for t in times]):
            return None
        created = (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime
        return created / 1e7 - 11644473600
    finally:
        kernel32.CloseHandle(handle)


def is_running(pid, pid_file=PID_FILE):
    """True only for the program's own process: a Python process that started
    when its pid file was written, never another Python job that later got
    the same number."""
    if pid <= 0 or "python" not in os.path.basename(process_path(pid)).lower():
        return False
    started = process_started(pid)
    try:
        written = os.path.getmtime(pid_file)
    except OSError:
        return False
    return started is not None and abs(written - started) < 15


def read_pid():
    return read_pid_file(PID_FILE)


_instance_locks = []


def claim_single_instance(name):
    """True if this process is the only one holding `name`: two Claude Code
    sessions starting at the same moment cannot start two copies."""
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateMutexW.argtypes = [ctypes.c_void_p, wt.BOOL, wt.LPCWSTR]
    k.CreateMutexW.restype = wt.HANDLE
    handle = k.CreateMutexW(None, False, "Local\\SnowyClawd-" + name)
    if not handle or ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
        return False
    _instance_locks.append(handle)
    return True


def stop_running():
    pid = read_pid()
    if is_running(pid):
        handle = kernel32.OpenProcess(0x0001, False, pid)  # PROCESS_TERMINATE
        if handle:
            kernel32.TerminateProcess(handle, 0)
            kernel32.CloseHandle(handle)
    try:
        os.remove(PID_FILE)
    except OSError:
        pass


# ---- the flakes' pictures, drawn once ----

def segment_distance(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def crystal_shape(arm, scale):
    """A six-armed snow crystal: the test whether a point lies on it."""
    width = 0.42 * scale
    segments = []
    for k in range(6):
        a = k * math.pi / 3
        segments.append((0.0, 0.0, math.cos(a) * arm, math.sin(a) * arm, width))
        bx, by = math.cos(a) * arm * 0.6, math.sin(a) * arm * 0.6
        for side in (-1, 1):
            b = a + side * math.radians(42)
            segments.append((bx, by, bx + math.cos(b) * arm * 0.3, by + math.sin(b) * arm * 0.3, width * 0.9))
    middle = 0.75 * scale

    def inside(x, y):
        if x * x + y * y <= middle * middle:
            return True
        for ax, ay, bx, by, wd in segments:
            if segment_distance(x, y, ax, ay, bx, by) <= wd:
                return True
        return False

    return inside


def render(size, inside, colour, solid, shadow, strength):
    """One flake picture as premultiplied blue-green-red-alpha bytes: the
    shape smoothed by 3x3 samples per pixel, over a soft shadow one pixel
    wider, all scaled by strength (the opacity setting)."""
    middle = size / 2
    cover = [[0.0] * size for _ in range(size)]
    for j in range(size):
        for i in range(size):
            hits = 0
            for sy in (-1 / 3, 0, 1 / 3):
                for sx in (-1 / 3, 0, 1 / 3):
                    if inside(i + 0.5 + sx - middle, j + 0.5 + sy - middle):
                        hits += 1
            cover[j][i] = hits / 9
    pixels = bytearray(size * size * 4)
    for j in range(size):
        for i in range(size):
            near = 0.0
            for dj in (-1, 0, 1):
                for di in (-1, 0, 1):
                    if 0 <= j + dj < size and 0 <= i + di < size:
                        near += cover[j + dj][i + di]
            core = cover[j][i] * solid
            halo = min(1.0, near / 3.5) * shadow * (1 - core)
            at = (j * size + i) * 4
            pixels[at] = round((colour[2] * core + SHADOW[2] * halo) * strength)
            pixels[at + 1] = round((colour[1] * core + SHADOW[1] * halo) * strength)
            pixels[at + 2] = round((colour[0] * core + SHADOW[0] * halo) * strength)
            pixels[at + 3] = round(255 * (core + halo) * strength)
    return pixels


# ---- Windows' compositor, reached through its COM interfaces ----

HRESULT = ctypes.c_long
OUT = ctypes.POINTER(ctypes.c_void_p)
P = ctypes.c_void_p
F = ctypes.c_float
D = ctypes.c_double


def guid(text):
    value = GUID()
    ctypes.memmove(value.bytes, uuid.UUID(text).bytes_le, 16)
    return value


IID_IDXGIDevice = guid("54ec77fa-1377-44e6-8c32-88fd5f44c84c")
IID_IDCompositionDevice = guid("c37ea93a-e7aa-450d-b16f-9746cb0407f3")
IID_ID3D11Texture2D = guid("6f15aaf2-d208-4e89-9ab4-489535d34f9c")


def com(obj, index, argtypes, *args, restype=HRESULT):
    """Call method number `index` of a COM object, raising on a failure code."""
    table = ctypes.cast(P(obj), ctypes.POINTER(ctypes.POINTER(P))).contents
    result = ctypes.WINFUNCTYPE(restype, P, *argtypes)(table[index])(obj, *args)
    if restype is HRESULT and result < 0:
        raise OSError(f"Windows compositor call {index} failed with 0x{result & 0xFFFFFFFF:08X}")
    return result


def make(obj, index, argtypes, *args):
    out = P()
    com(obj, index, list(argtypes) + [OUT], *args, ctypes.byref(out))
    return out.value


def release(obj):
    if obj:
        com(obj, 2, [], restype=ctypes.c_ulong)


class Compositor:
    """A tree of flake pictures that Windows' compositor moves on its own."""

    def __init__(self, hwnd):
        d3d11 = ctypes.WinDLL("d3d11")
        dcomp = ctypes.WinDLL("dcomp")
        d3d11.D3D11CreateDevice.argtypes = [P, ctypes.c_uint, P, ctypes.c_uint, P, ctypes.c_uint,
                                            ctypes.c_uint, OUT, ctypes.POINTER(ctypes.c_uint), OUT]
        dcomp.DCompositionCreateDevice.argtypes = [P, ctypes.POINTER(GUID), OUT]
        device, context = P(), P()
        level = ctypes.c_uint()
        for driver in (1, 5):  # the graphics chip, else Windows' software renderer
            if d3d11.D3D11CreateDevice(None, driver, None, 0x20, None, 0, 7, ctypes.byref(device),
                                       ctypes.byref(level), ctypes.byref(context)) >= 0:
                break
        else:
            raise OSError("no Direct3D device")
        self.device, self.context = device.value, context.value
        dxgi = make(self.device, 0, [ctypes.POINTER(GUID)], ctypes.byref(IID_IDXGIDevice))
        out = P()
        if dcomp.DCompositionCreateDevice(dxgi, ctypes.byref(IID_IDCompositionDevice), ctypes.byref(out)) < 0:
            raise OSError("no DirectComposition device")
        release(dxgi)
        self.dcomp = out.value
        self.target = make(self.dcomp, 6, [wt.HWND, wt.BOOL], hwnd, True)
        self.root = make(self.dcomp, 7, [])
        com(self.root, 11, [ctypes.c_int], 1)   # smooth (linear) sampling, for sub-pixel motion
        com(self.target, 3, [P], self.root)
        self.surfaces = []

    def surface(self, size, pixels):
        surface = make(self.dcomp, 8, [ctypes.c_uint, ctypes.c_uint, ctypes.c_uint, ctypes.c_uint], size, size, 87, 1)
        offset = wt.POINT()
        texture = P()
        com(surface, 3, [P, ctypes.POINTER(GUID), OUT, ctypes.POINTER(wt.POINT)],
            None, ctypes.byref(IID_ID3D11Texture2D), ctypes.byref(texture), ctypes.byref(offset))
        box = D3D11_BOX(offset.x, offset.y, 0, offset.x + size, offset.y + size, 1)
        data = (ctypes.c_ubyte * len(pixels)).from_buffer_copy(pixels)
        com(self.context, 48, [P, ctypes.c_uint, ctypes.POINTER(D3D11_BOX), P, ctypes.c_uint, ctypes.c_uint],
            texture, 0, ctypes.byref(box), ctypes.cast(data, P), size * 4, 0, restype=None)
        release(texture.value)
        com(surface, 4, [])
        self.surfaces.append(surface)
        return surface

    def animation(self):
        return make(self.dcomp, 25, [])

    def add_flake(self, surface, size, x_bias, sway, pace, phase, y_start, y_top, y_bottom, speed, spin):
        visual = make(self.dcomp, 7, [])
        com(visual, 15, [P], surface)
        sideways = self.animation()
        com(sideways, 6, [D, F, F, F, F], 0.0, x_bias, sway, pace, phase)
        # In these interfaces each "animate" form sits just before its "set a value" form.
        com(visual, 3, [P], sideways)
        falling = self.animation()
        first = (y_bottom - y_start) / speed
        loop = (y_bottom - y_top) / speed
        com(falling, 5, [D, F, F, F, F], 0.0, y_start, speed, 0.0, 0.0)
        com(falling, 5, [D, F, F, F, F], first, y_top, speed, 0.0, 0.0)
        com(falling, 7, [D, D], first + loop, loop)
        com(visual, 5, [P], falling)
        made = [sideways, falling]
        if spin:
            turn = make(self.dcomp, 14, [])
            com(turn, 6, [F], size / 2)
            com(turn, 8, [F], size / 2)
            turning = self.animation()
            period = 60 / abs(spin)
            com(turning, 5, [D, F, F, F, F], 0.0, random.uniform(0, 60), spin, 0.0, 0.0)
            com(turning, 7, [D, D], period, period)
            com(turn, 3, [P], turning)
            com(visual, 7, [P], turn)
            made += [turn, turning]
        com(self.root, 16, [P, wt.BOOL, P], visual, True, None)
        for obj in made + [visual]:
            release(obj)

    def clear(self):
        com(self.root, 18, [])
        old, self.surfaces = self.surfaces, []
        return old

    def commit(self):
        com(self.dcomp, 3, [])


class Snow:
    def __init__(self):
        self.scale = max(1.0, user32.GetDpiForSystem() / 96)
        self.hinst = k32.GetModuleHandleW(None)
        wc = WNDCLASSEXW()
        wc.cbSize = ctypes.sizeof(wc)
        wc.lpfnWndProc = DEFAULT_WINDOW_PROC
        wc.hInstance = self.hinst
        wc.lpszClassName = CLASS_NAME
        if not u32.RegisterClassExW(ctypes.byref(wc)):
            raise ctypes.WinError()
        self.hwnd = u32.CreateWindowExW(
            WS_EX_NOREDIRECTIONBITMAP | WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW
            | WS_EX_NOACTIVATE,
            CLASS_NAME, "Snow", WS_POPUP, -32000, -32000, 1, 1, None, None, self.hinst, None,
        )
        if not self.hwnd:
            raise ctypes.WinError()
        u32.SetLayeredWindowAttributes(self.hwnd, 0, 255, LWA_ALPHA)
        self.compositor = Compositor(self.hwnd)
        self._on_front_change = WINEVENTPROC(self.front_changed)
        self.front_hook = u32.SetWinEventHook(EVENT_SYSTEM_FOREGROUND, EVENT_SYSTEM_FOREGROUND, None,
                                              self._on_front_change, 0, 0, WINEVENT_OUTOFCONTEXT)

        self.settings = load_settings()
        self.settings_seen = self.settings_time()
        self.claude = None
        self.title = ""
        self.box = (0, 0, 0, 0)
        self.shown = False
        self.done = False
        self.last_seen = time.perf_counter()
        self.last_search = -10.0
        self.flakes_placed = 0
        self.faint_flakes = 0
        self.built_at = None
        self.error = None

    def settings_time(self):
        try:
            return os.path.getmtime(SETTINGS_FILE)
        except OSError:
            return 0.0

    # -- building the loop that Windows plays --

    def build(self):
        w, h = self.box[2], self.box[3]
        if w <= 0 or h <= 0:
            return
        snow = self.settings["snow"]
        s = self.scale * max(0.3, snow["size"] / 100)
        strength = max(0.05, min(1.0, snow["opacity"] / 100))
        speed_share = max(0.1, snow["speed"] / 100)
        area = snow["reading_area"]
        old = self.compositor.clear()

        pictures = {}
        for name, (radius, colour, solid, shadow) in DISCS.items():
            r = radius * s
            size = int(2 * (r + 2)) | 1
            inside = (lambda r: lambda x, y: x * x + y * y <= r * r)(r)
            pictures[name] = (size, [render(size, inside, colour, solid, shadow, strength * k) for k in (1, FAINT)])
        if snow["crystals"]:
            for name, arm in CRYSTALS.items():
                a = arm * s
                size = int(2 * (a + 2)) | 1
                shape = crystal_shape(a, s)
                pictures[name] = (size, [render(size, shape, (255, 255, 255), 1.0, 0.42, strength * k) for k in (1, FAINT)])
        surfaces = {name: (size, [self.compositor.surface(size, p) for p in pics]) for name, (size, pics) in pictures.items()}

        left, right = READING_AREA[0] * w, READING_AREA[1] * w
        placed = faint = 0
        for _ in range(max(0, min(400, int(snow["amount"])))):
            roll = random.random()
            for share, layer, speeds, sways in LAYERS:
                if roll < share:
                    break
                roll -= share
            name, spin = layer, 0.0
            if snow["crystals"] and layer == "near" and random.random() < 0.25:
                name = "small"
            elif snow["crystals"] and layer == "big" and random.random() < 0.5:
                name = "large"
            if name in ("small", "large"):
                spin = random.choice((-1, 1)) * random.uniform(6, 16)  # degrees a second
            size, (normal, dim) = surfaces[name]
            x = random.uniform(0, w)
            middle = left < x < right
            if middle and area == "clear":
                x = random.uniform(0, left) if random.random() < left / (left + w - right) else random.uniform(right, w)
                middle = False
            surface = dim if middle and area == "faint" else normal
            faint += surface is dim
            fall = random.uniform(*speeds) * self.scale * speed_share
            sway = random.uniform(*sways) * self.scale * (0.5 + speed_share / 2)
            pace = random.uniform(0.06, 0.25) * (0.5 + speed_share / 2)
            top, bottom = -size - 4, h + 4
            self.compositor.add_flake(surface, size, x - size / 2, sway, pace, random.uniform(0, 360),
                                      random.uniform(top, bottom), top, bottom, fall, spin)
            placed += 1
        self.compositor.commit()
        for surface in old:
            release(surface)
        self.flakes_placed, self.faint_flakes = placed, faint
        self.built_at = time.strftime("%H:%M:%S")

    # -- following Claude's window --

    def place(self, box):
        old = self.box
        self.box = box
        x, y, w, h = box
        u32.SetWindowPos(self.hwnd, None, x, y, w, h, SWP_NOZORDER | SWP_NOACTIVATE)
        if (w, h) != old[2:]:
            self.build()

    def set_shown(self, shown):
        if shown == self.shown:
            return
        self.shown = shown
        if shown:
            u32.ShowWindow(self.hwnd, SW_SHOWNOACTIVATE)
            self.keep_above_claude()
        else:
            u32.ShowWindow(self.hwnd, SW_HIDE)

    def right_above_claude(self):
        below = u32.GetWindow(self.hwnd, GW_HWNDNEXT)
        while below and below != self.claude and not u32.IsWindowVisible(below):
            below = u32.GetWindow(below, GW_HWNDNEXT)
        return below == self.claude

    def keep_above_claude(self):
        """Sit directly above the Claude window in the stacking order, so the
        snow covers Claude and nothing else: any window in front of Claude
        covers the snow too."""
        if not self.shown or self.claude is None or self.right_above_claude():
            return
        flags = SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE
        # Windows quietly ignores "to the top" from a program that isn't in front,
        # so the snow goes right after the window just above Claude (hidden or not).
        above = u32.GetWindow(self.claude, GW_HWNDPREV)
        if above and above != self.hwnd and not u32.GetWindowLongW(above, GWL_EXSTYLE) & WS_EX_TOPMOST:
            u32.SetWindowPos(self.hwnd, above, 0, 0, 0, 0, flags)
        if not self.right_above_claude():
            # Claude is the first ordinary window: step in just under Claude,
            # then let Claude step under the snow.
            u32.SetWindowPos(self.hwnd, self.claude, 0, 0, 0, 0, flags)
            u32.SetWindowPos(self.claude, self.hwnd, 0, 0, 0, 0, flags)

    def front_changed(self, *_):
        try:
            self.keep_above_claude()
        except Exception:
            log_error("snow, after a window change")

    def track(self, now):
        if self.claude is not None and not u32.IsWindow(self.claude):
            self.claude = None
        hidden = self.claude is not None and not u32.IsWindowVisible(self.claude)
        if (self.claude is None or hidden) and now - self.last_search >= 1.0:
            self.last_search = now
            found, title = find_claude_window()
            if found:
                self.claude, self.title, hidden = found, title, False
        if self.claude is None or hidden:
            self.set_shown(False)
            if now - self.last_seen > CLAUDE_GONE_SECONDS:
                if claude_app_open():
                    self.last_seen = now  # its window is hidden or in the tray: wait for it
                else:
                    self.done = True
            return
        self.last_seen = now
        if u32.GetForegroundWindow() == self.hwnd:
            u32.SetForegroundWindow(self.claude)
        if u32.IsIconic(self.claude):
            self.set_shown(False)
            return
        box = window_rect(self.claude)
        if box != self.box:
            self.place(box)
        self.set_shown(True)
        self.keep_above_claude()

    def follow_settings(self):
        changed = self.settings_time()
        if changed != self.settings_seen:
            self.settings_seen = changed
            fresh = load_settings()
            if fresh["snow"] != self.settings["snow"]:
                self.settings = fresh
                self.build()
            else:
                self.settings = fresh

    def write_status(self):
        style = u32.GetWindowLongW(self.hwnd, GWL_EXSTYLE)
        status = {
            "time": time.strftime("%H:%M:%S"),
            "claude_found": self.claude is not None,
            "claude_title": self.title,
            "box": self.box,
            "shown": self.shown,
            "flakes": self.flakes_placed,
            "faint_in_reading_area": self.faint_flakes,
            "moved_by": "Windows compositor (DirectComposition)",
            "built_at": self.built_at,
            "settings": self.settings["snow"],
            "click_through": bool(style & WS_EX_TRANSPARENT) and bool(style & WS_EX_LAYERED),
            "error": self.error,
        }
        try:
            with open(STATUS_FILE, "w", encoding="utf-8") as file:
                json.dump(status, file)
        except OSError:
            pass

    def run(self):
        msg = wt.MSG()
        next_status = 0.0
        try:
            while not self.done:
                while u32.PeekMessageW(ctypes.byref(msg), None, 0, 0, PM_REMOVE):
                    u32.TranslateMessage(ctypes.byref(msg))
                    u32.DispatchMessageW(ctypes.byref(msg))
                now = time.perf_counter()
                try:
                    self.track(now)
                    self.follow_settings()
                except Exception as problem:  # never let one bad moment end the snow
                    self.error = repr(problem)
                    log_error("snow")
                if now >= next_status:
                    self.write_status()
                    next_status = now + 1.0
                u32.MsgWaitForMultipleObjects(0, None, False, 200, QS_ALLINPUT)  # wakes early for window changes
        finally:
            u32.UnhookWinEvent(self.front_hook)
            u32.DestroyWindow(self.hwnd)


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "toggle"
    running = is_running(read_pid())
    if command == "stop" or (command == "toggle" and running):
        stop_running()
        return
    if running or not claim_single_instance("snow"):
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except OSError:
        user32.SetProcessDPIAware()
    with open(PID_FILE, "w", encoding="utf-8") as file:
        file.write(str(os.getpid()))
    try:
        Snow().run()
    finally:
        if read_pid() == os.getpid():
            try:
                os.remove(PID_FILE)
            except OSError:
                pass


if __name__ == "__main__":
    main()
