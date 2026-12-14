"""Checks the timing rules without any window: a chosen scene stays on a loop
even while Claude is working; in "Surprise me" each activity lasts about the
"switch every" time; and the running snow rebuilds when settings.json changes.
Run: python logic_test.py"""
import collections
import importlib.util
import json
import os
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("clawd_overlay", os.path.join(HERE, "clawd_overlay.pyw"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)
snow = co.snow

state = co.begin("bed", False)
acts = collections.Counter()
for n in range(2000):
    state = co.advance(state, working=n % 400 < 200, dragging=False, mode="bed", change_ticks=273)
    acts[state["act"]] += 1
print("chosen 'bed', Claude working half the time, 2000 ticks:", dict(acts))

for seconds in (10, 60):
    ticks = round(seconds * 1000 / co.TICK_MS)
    state = co.begin("look", False)
    runs, current, length = [], state["act"], 0
    for _ in range(40000):
        state = co.advance(state, working=False, dragging=False, mode="auto", change_ticks=ticks)
        if state["act"] == current:
            length += 1
        else:
            if current != "look":
                runs.append(length * co.TICK_MS / 1000)
            current, length = state["act"], 1
    print(f"'Surprise me', switch every {seconds} s: {len(runs)} activities, average {sum(runs) / len(runs):.1f} s each, "
          f"shortest {min(runs):.1f} s")

status = lambda: json.load(open(os.path.join(HERE, "status.json")))
before = snow.load_settings()
built = status()["built_at"]
changed = json.loads(json.dumps(before))
changed["snow"]["amount"] = before["snow"]["amount"] + 1
time.sleep(1.1)
snow.save_settings(changed)
time.sleep(2.5)
after = status()
print("snow rebuilt after a settings change:", after["built_at"] != built, "| flakes now:", after["flakes"])
snow.save_settings(before)
time.sleep(2.5)
print("put back:", status()["flakes"], "flakes")
