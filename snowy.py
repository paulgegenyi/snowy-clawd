"""Snowy Clawd's launcher: what the Claude Code plugin runs, and handy by hand.

    python snowy.py session-start     start what is switched on, if "Start with Claude Code" is on
    python snowy.py on                switch the snow and Clawd on (and keep them on at the next start)
    python snowy.py off               switch both off (and keep them off at the next start)
    python snowy.py panel             open the settings panel
    python snowy.py autostart on|off  start with Claude Code, or not
    python snowy.py ontop on|off      Always on top: over every window, or only over Claude
                                      ("always on top on|off" works too)
    python snowy.py status            say what is running and what starts with Claude Code

It starts the snow and Clawd as programs of their own, detached, and exits at
once, so Claude Code never waits on it. Each run prints one line beginning
"SNOWY:", which the plugin shows as the /snowy command's answer.
"""

import importlib.util
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("snow_overlay", os.path.join(HERE, "snow_overlay.pyw"))
snow = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(snow)

DETACHED_PROCESS = 0x00000008
CREATE_NEW_PROCESS_GROUP = 0x00000200
CREATE_BREAKAWAY_FROM_JOB = 0x01000000
PROGRAMS = {"snow": ("snow_overlay.pyw", snow.PID_FILE), "clawd": ("clawd_overlay.pyw", snow.CLAWD_PID_FILE)}
NAMES = {"snow": "the snow", "clawd": "Clawd"}
HELP = ("Type /snowy for the settings, /snowy on or /snowy off to switch the snow and Clawd on or off, "
        "/snowy ontop on or off for Always on top (over every window, or only over Claude), "
        "/snowy autostart on or off to choose whether they start with Claude Code, /snowy status to see what runs.")


def say(text):
    print("SNOWY: " + text, flush=True)


def windowless_python():
    folder = os.path.dirname(sys.executable)
    for name in ("pythonw.exe", "python.exe"):
        if os.path.exists(os.path.join(folder, name)):
            return os.path.join(folder, name)
    return sys.executable


def launch(script, *args):
    """Start a program beside this file on its own: no console, and not tied
    to Claude Code, so it keeps running after this launcher exits."""
    argv = [windowless_python(), os.path.join(HERE, script), *args]
    base = DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    for flags in (base | CREATE_BREAKAWAY_FROM_JOB, base):
        try:
            subprocess.Popen(argv, cwd=HERE, creationflags=flags, close_fds=True,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
        except OSError:
            continue


def running(part):
    _, pid_file = PROGRAMS[part]
    return snow.is_running(snow.read_pid_file(pid_file), pid_file)


def stop(part):
    _, pid_file = PROGRAMS[part]
    pid = snow.read_pid_file(pid_file)
    if snow.is_running(pid, pid_file):
        handle = snow.kernel32.OpenProcess(0x0001, False, pid)  # PROCESS_TERMINATE
        if handle:
            snow.kernel32.TerminateProcess(handle, 0)
            snow.kernel32.CloseHandle(handle)
    try:
        os.remove(pid_file)
    except OSError:
        pass


def remember(**startup):
    settings = snow.load_settings()
    settings["startup"].update(startup)
    snow.save_settings(settings)
    return settings["startup"]


def main(args):
    if args[:3] == ["always", "on", "top"]:
        args = ["ontop", *args[3:]]
    elif args[:1] in (["alwaysontop"], ["always-on-top"], ["everywhere"]):
        args = ["ontop", *args[1:]]
    command = args[0] if args else "panel"
    startup = snow.load_settings()["startup"]
    if command == "session-start":
        if not startup["with_claude_code"]:
            say("Start with Claude Code is off. Type /snowy on to start the snow and Clawd now.")
            return
        started = [part for part in ("snow", "clawd") if startup[part]]
        for part in started:
            if not running(part):
                launch(PROGRAMS[part][0], "start")
        say(("Started " + " and ".join(NAMES[part] for part in started) + ".") if started
            else "The snow and Clawd are both switched off. Type /snowy on to bring them back.")
    elif command == "on":
        remember(snow=True, clawd=True)
        for part in ("snow", "clawd"):
            if not running(part):
                launch(PROGRAMS[part][0], "start")
        say("Snow and Clawd are on. They show while the Claude app is the window in front "
            "(/snowy ontop on keeps them always on top). Type /snowy for the settings, /snowy off to switch them off.")
    elif command == "off":
        remember(snow=False, clawd=False)
        for part in ("snow", "clawd"):
            stop(part)
        say("Snow and Clawd are off, and stay off when Claude Code starts. Type /snowy on to bring them back.")
    elif command == "panel":
        launch("panel.pyw")
        say("Opened the Snow & Clawd settings window. " + HELP)
    elif command == "ontop" and len(args) > 1 and args[1] in ("on", "off"):
        settings = snow.load_settings()
        settings["snow"]["always"] = settings["clawd"]["always"] = args[1] == "on"
        snow.save_settings(settings)
        if args[1] == "on":
            say("Always on top is on: the snow falls over the whole screen and Clawd stays over every window, "
                "whatever is in front. Drag him anywhere.")
        else:
            say("Always on top is off: the snow and Clawd show only while the Claude app is in front.")
    elif command == "autostart" and len(args) > 1 and args[1] in ("on", "off"):
        startup = remember(with_claude_code=args[1] == "on")
        if startup["with_claude_code"]:
            say("The snow and Clawd now start with Claude Code (whichever are switched on).")
        else:
            say("The snow and Clawd no longer start with Claude Code. Type /snowy on to start them by hand.")
    elif command == "status":
        state = lambda part: "on" if running(part) else "off"
        starts = [NAMES[part] for part in ("snow", "clawd") if startup[part]]
        when = ("starting with Claude Code: " + (" and ".join(starts) or "nothing")) if startup["with_claude_code"] \
            else "start with Claude Code is off"
        say(f"The snow is {state('snow')}, Clawd is {state('clawd')}; {when}.")
    else:
        say(HELP)


if __name__ == "__main__":
    main([word.lower() for word in sys.argv[1:]])
