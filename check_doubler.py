#!/usr/bin/env python3
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import doubler_plans as DP
from camcheck import check_cam, cam_keys, hero_box, friend_box

plans = {p["name"]: p for p in DP.build_all()}

CHAMBER = [
    ("A", (0.0, -4.0, 2.0, 1.0, -3.0, 3.0)),
    ("B", (1.0, -4.0, 2.0, 2.0, -3.0, 3.0)),
    ("HIS", (2.0, -4.0, 2.0, 3.0, -3.0, 3.0)),
    ("MY", (1.0, -4.0, 1.0, 2.0, -3.0, 2.0)),
]
STATIC = {"static": CHAMBER}  # boxes added by name

# actor staging per camera name
def actors(name):
    if name in ("reveal_wide", "hopper_close", "suck_close", "feed_pair", "chest_wide", "chest_close", "stash_diamonds"):
        return None, None
    if name == "swap_hero":
        return hero_box(3.10, 3.55, -4.0), None
    if name == "swap_close":
        return hero_box(3.10, 3.55, -4.0), None
    if name == "inspect_floor":
        return hero_box(0.80, 3.25, 0.0, sneak=False), friend_box()
    if name in ("open_payout", "empty_chest", "check_twice"):
        return None, friend_box(3.35, 3.35, -4.0)
    if name == "open_my_chest":
        return hero_box(3.05, 1.55, -4.0), None
    if name == "final_two":
        return hero_box(0.0, -0.75), friend_box(-0.5, 2.4)
    if name in ("booth_wide", "pour55", "diamond_wall", "double_joke"):
        return hero_box(0.95, 3.15), friend_box()
    return hero_box(0.95, 3.15), friend_box()


only = set(sys.argv[1:])
for pname, p in plans.items():
    if only and pname not in only and not any(c["name"] in only for c in p["cameras"]):
        continue
    print("=====", pname)
    dbg = DP.DEBUG[pname]
    for c in p["cameras"]:
        n = c["name"]
        if only and pname not in only and n not in only:
            continue
        hb, fb = actors(n)
        targets = dbg.get(n, [])
        for tag, t in (("in", c["from"]), ("mid", (c["from"]+c["to"])//2), ("out", c["to"])):
            pos, look, fov = cam_keys(c, t)
            print(f"{n} {tag} t={t} pos=({pos[0]:.2f},{pos[1]:.2f},{pos[2]:.2f}) look=({look[0]:.2f},{look[1]:.2f},{look[2]:.2f}) fov={fov:.0f}")
            check_cam(n, pos, look, fov, targets, hb, fb, extra=CHAMBER)
