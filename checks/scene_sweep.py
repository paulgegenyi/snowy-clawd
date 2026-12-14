"""Runs every frame of every scene, built-in and plug-in, plus each scene's
pickup (60 ticks) and click (26 ticks) from three moments in its loop, and
reports drawing errors, anything outside the 40 x 9 room, and the most
rectangles one frame needs. Run: python scene_sweep.py"""
import importlib.util
import os
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("clawd_overlay", os.path.join(HERE, "clawd_overlay.pyw"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)

errors, outside, heaviest, frames = [], {}, (0, ""), 0
started = time.perf_counter()
for key, _ in co.SCENES[1:]:
    cycle = co.LENGTH[key][0]
    states = [{"act": key, "at": at, "len": 999, "working": False, "seed": 5} for at in range(cycle + 5)]
    for moment in (0, cycle // 3, (2 * cycle) // 3):
        base = {"act": key, "at": moment, "len": cycle, "working": False, "seed": 5}
        states += [{"act": "dangle", "at": at, "len": 999, "working": False, "seed": 5, "from": key, "resume": base} for at in range(60)]
        states += [{"act": "pet", "at": at, "len": 26, "working": False, "seed": 5, "from": key, "resume": base} for at in range(26)]
    for state in states:
        frames += 1
        try:
            rects, glyphs = co.scene(state)
        except Exception as problem:
            errors.append(f"{key} {state['act']}@{state['at']}: {type(problem).__name__}: {problem}")
            continue
        if len(rects) > heaviest[0]:
            heaviest = (len(rects), f"{key} {state['act']}@{state['at']}")
        for x, y, w, h, _ in rects:
            if x < -0.5 or y < -0.5 or x + w > 40.5 or y + h > 9.5:
                outside[key] = outside.get(key, 0) + 1
                break
seconds = time.perf_counter() - started
print(f"scenes: {len(co.SCENES) - 1} in {len(co.GROUPS)} groups: " + ", ".join(f"{g} {len(i)}" for g, i in co.GROUPS))
print(f"frames drawn: {frames} in {seconds:.1f}s ({seconds / frames * 1000:.2f} ms each)")
print("errors:", errors[:10] or "none", f"({len(errors)})" if errors else "")
print("frames reaching outside the room, by scene:", outside or "none")
print("most rectangles in one frame:", heaviest)
print("skipped modules:", co.clawd_scenes.PROBLEMS or "none")
