"""Checks that a pickup and a click keep the scene Clawd was in, show that
scene's own reaction, and hand him straight back to the same scene, at the
same moment of its animation, both for a chosen scene and in "Surprise me".
Run: python reaction_logic_test.py"""
import importlib.util
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("clawd_overlay", os.path.join(HERE, "clawd_overlay.pyw"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)


def run(mode, start, steps):
    state = co.begin(start, False)
    seen = []
    for dragging, clicked in steps:
        if clicked:
            state = co.react("pet", state)
        before = state
        state = co.advance(state, False, dragging, mode, 273)
        label = state["act"] + (f"<{state['from']}>" if state.get("from") else "")
        if before["act"] in ("dangle", "pet") and state["act"] not in ("dangle", "pet"):
            label += f"@{state['at']} (left it at {before['resume']['at']}, ticks gone by {before['at'] + 1})"
        if not seen or seen[-1].split("@")[0] != label.split("@")[0]:
            seen.append(label)
    return " -> ".join(seen)


hold = [(False, False)] * 5
drag = [(True, False)] * 12
click = [(False, True)] + [(False, False)] * 30
for mode, start in (("bed", "bed"), ("auto", "cocoa_sip"), ("auto", "fireplace"), ("lights", "lights")):
    print(f"{mode:6s} starting in {start}: {run(mode, start, hold + drag + hold * 6 + click + hold)}")
