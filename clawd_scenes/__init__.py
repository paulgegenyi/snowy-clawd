"""Clawd's plug-in scenes.

Every module in this folder may define SCENES, a list of scene dicts; they are
collected here into ALL, in file-name order, and Clawd adds each one to his
menu (in its group), to "Surprise me", and to the settings panel. A module
that fails to load, or a scene that is malformed, is skipped and noted in
PROBLEMS, so one broken file never stops Clawd. How to write a scene is in
README.md beside this file; the room, the colours and the helpers are in
clawd_kit.py.
"""

import importlib
import os
import pkgutil

REQUIRED = ("key", "label", "group", "cycle", "draw", "lift", "pet")
ALL = []
PROBLEMS = []
_seen = set()
for _info in sorted(pkgutil.iter_modules([os.path.dirname(os.path.abspath(__file__))]), key=lambda m: m.name):
    try:
        _module = importlib.import_module(f"{__name__}.{_info.name}")
    except Exception as problem:  # a scene file with a mistake in it: skip it, keep the rest
        PROBLEMS.append(f"{_info.name}: {type(problem).__name__}: {problem}")
        continue
    for _scene in getattr(_module, "SCENES", []):
        _missing = [field for field in REQUIRED if field not in _scene]
        if _missing or _scene.get("key") in _seen:
            PROBLEMS.append(f"{_info.name}: scene {_scene.get('key')!r} skipped "
                            + (f"(lacks {', '.join(_missing)})" if _missing else "(key used twice)"))
            continue
        _seen.add(_scene["key"])
        ALL.append(_scene)
