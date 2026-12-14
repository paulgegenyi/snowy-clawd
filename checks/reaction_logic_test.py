"""Checks that a pickup and a click keep the scene Clawd was in, show that
scene's own reaction, and hand him back to the same scene afterwards, both
for a chosen scene and in "Surprise me". Run: python reaction_logic_test.py"""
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
            state = co.begin("pet", False, origin=co.origin_of(state))
        state = co.advance(state, False, dragging, mode, 273)
        label = state["act"] + (f"<{state['from']}>" if state.get("from") else "")
        if not seen or seen[-1] != label:
            seen.append(label)
    return " -> ".join(seen)


hold = [(False, False)] * 5
drag = [(True, False)] * 12
click = [(False, True)] + [(False, False)] * 30
for mode, start in (("bed", "bed"), ("auto", "cocoa_sip"), ("auto", "fireplace"), ("lights", "lights")):
    print(f"{mode:6s} starting in {start}: {run(mode, start, hold + drag + hold * 6 + click + hold)}")
