#!/usr/bin/env python3
"""The Diamond Doubler - generates three Java filming plans for the hopper scam short.
World: market booth over a hidden hopper chamber.  Stage coords: ground top y=0.
Chamber: floor top y=-4, hoppers/chests cells at y=-4 (top y=-3), ceiling bottom y=-1.
Block centres: hopper A (0.5,2.5), hopper B (1.5,2.5), HIS chest (2.5,2.5), MY chest (1.5,1.5).
"""
import json
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parent
PLANS = ROOT / "plans"
PLANS.mkdir(exist_ok=True)

PLAN_START = {"doubler_hook": 0.0, "doubler_under": 9.0, "doubler_test": 25.3}
PLAN_LEN = {"doubler_hook": 190, "doubler_under": 334, "doubler_test": 366}

# key points used by camcheck (not written to the plan json)
DEBUG = {}


def T(sec):
    return int(round(sec * 20))


def init_plan(name, length, hero_pos=(0.95, 0, 3.15), hero_face=(0.0, 1.35, 0.0)):
    return {
        "name": name,
        "length": length,
        "stage": {"type": "flat"},
        "player": {"pos": list(hero_pos), "face": list(hero_face), "protect": True},
        "looks": {
            "skin": "../skins/hero.png",
            "model": "wide",
            "people": {"friend": "../skins/friend.png"},
        },
        "setup": [
            "time set 1500",
            "weather clear",
            "gamerule random_tick_speed 0",
            "gamerule mob_griefing false",
        ],
        "people": [{"id": "friend", "at": [0.0, 0.0, -0.75], "yaw": 0.0, "skin": True}],
        "events": [],
        "actions": [],
        "props": [],
        "cameras": [],
        "export": {"width": 720, "height": 1280, "fps": 60, "timeOfDay": 1500},
    }


def fill(s, x1, y1, z1, x2, y2, z2, b):
    s.append(f"fill ~{x1} ~{y1} ~{z1} ~{x2} ~{y2} ~{z2} {b}")


def put(s, x, y, z, b):
    s.append(f"setblock ~{x} ~{y} ~{z} {b}")


def give(who, what):
    return f"item replace entity {who} weapon.mainhand with {what}"


def tree(s, x, z, h=6, kind="oak"):
    log = f"{kind}_log"
    leaf = f"{kind}_leaves[persistent=true]"
    fill(s, x, 0, z, x, h - 1, z, log)
    fill(s, x - 2, h - 2, z - 2, x + 2, h - 1, z + 2, leaf)
    fill(s, x - 1, h, z - 1, x + 1, h + 1, z + 1, leaf)
    put(s, x, h + 2, z, leaf)


def house(s, x0, z0, w=5, d=5, wood="oak", roof="bricks", h=4):
    x1, z1 = x0 + w - 1, z0 + d - 1
    fill(s, x0, 0, z0, x1, h - 1, z1, f"{wood}_planks")
    for dx in (x0, x1):
        for dz in (z0, z1):
            fill(s, dx, 0, dz, dx, h - 1, dz, "spruce_log")
    xm = (x0 + x1) // 2
    put(s, xm, 0, z1, "oak_door[half=lower]")
    put(s, xm, 1, z1, "oak_door[half=upper]")
    for dx in (x0 + 1, x1 - 1):
        if dx != xm:
            put(s, dx, 1, z1, "glass")
            put(s, dx, 1, z0, "glass")
    put(s, x1, 1, z0 + d // 2, "glass")
    put(s, x0, 1, z0 + d // 2, "glass")
    for i in range(3):
        fill(s, x0 - 1 + i, h - 1 + i, z0 - 1, x1 + 1 - i, h - 1 + i, z1 + 1, roof)
    fill(s, x1 - 1, h + 2, z0 + d // 2, x1 - 1, h + 3, z0 + d // 2, "bricks")
    put(s, x1 - 1, h + 4, z0 + d // 2, "campfire")
    put(s, xm, h - 1 + 3, z1, "lantern[hanging=true]")


def stall(s, x, z, color="blue", awning_y=3):
    fill(s, x - 1, 0, z, x + 1, 0, z, "spruce_planks")
    put(s, x - 1, 1, z, "barrel")
    put(s, x + 1, 1, z, "hay_block")
    for dx in (-1, 1):
        for dz in (-1, 1):
            fill(s, x + dx, 0, z + dz, x + dx, awning_y - 1, z + dz, "oak_fence")
    for xi in range(x - 2, x + 3):
        b = f"{color}_wool" if (xi - x) % 2 == 0 else "white_wool"
        fill(s, xi, awning_y, z - 1, xi, awning_y, z + 1, b)
    put(s, x, awning_y - 1, z, "lantern[hanging=true]")
    put(s, x - 1, 1, z - 1, "melon")
    put(s, x + 1, 1, z - 1, "pumpkin")


def build_world(p, b_facing="east"):
    s = p["setup"]
    # ---------------- surface ground & plaza ----------------
    fill(s, -30, -1, -30, 30, -1, 30, "grass_block")
    fill(s, -12, -1, -8, 12, -1, 14, "stone_bricks")
    fill(s, -12, -1, 6, 12, -1, 6, "polished_andesite")
    fill(s, -12, -1, 8, 12, -1, 8, "polished_andesite")
    # ---------------- hidden chamber (under plaza) ----------------
    fill(s, -7, -4, 1, 8, -2, 8, "air")
    fill(s, -8, -5, 0, 9, -5, 9, "stone_bricks")
    fill(s, -8, -4, 0, 9, -2, 0, "deepslate_bricks")
    fill(s, -8, -4, 9, 9, -2, 9, "deepslate_bricks")
    fill(s, -8, -4, 1, -8, -2, 8, "deepslate_bricks")
    fill(s, 9, -4, 1, 9, -2, 8, "deepslate_bricks")
    fill(s, -1, -5, 1, 3, -5, 3, "polished_deepslate")
    fill(s, -8, -1, 0, 9, -1, 9, "stone_bricks")
    # flush wall lights (no hanging lanterns: they blocked the cameras)
    for lx in (-6, -2, 5, 8):
        put(s, lx, -2, 0, "sea_lantern")
    put(s, -8, -2, 4, "sea_lantern")
    put(s, 9, -2, 4, "sea_lantern")
    put(s, -4, -2, 9, "sea_lantern")
    put(s, 5, -2, 9, "sea_lantern")
    # ---------------- booth ----------------
    fill(s, -4, -1, -2, 4, -1, 5, "oak_planks")
    fill(s, -1, -1, 1, 1, -1, 3, "polished_blackstone")
    for dx, dz in ((-1, 1), (1, 1), (-1, 3), (1, 3)):
        put(s, dx, -1, dz, "gold_block")
    put(s, 0, -1, 2, "air")
    # chamber contents
    put(s, 0, -4, 2, "hopper[facing=east]")
    put(s, 1, -4, 2, f"hopper[facing={b_facing}]")
    put(s, 2, -4, 2, "chest[facing=south]")
    put(s, 1, -4, 1, "chest[facing=south]")
    # booth back wall + sign panel
    fill(s, -3, 0, -2, 3, 1, -2, "spruce_planks")
    fill(s, -3, 2, -2, 3, 4, -2, "dark_oak_planks")
    for dx in (-3, 3):
        fill(s, dx, 0, -2, dx, 4, -2, "spruce_log")
    put(s, -2, 1, -1, "barrel")
    put(s, 2, 1, -1, "barrel")
    put(s, -3, 2, 0, "lantern")
    put(s, 3, 2, 0, "lantern")
    # counter
    fill(s, -2, 0, 0, 2, 0, 0, "dark_oak_planks")
    put(s, -2, 1, 0, "flower_pot")
    # front fence posts + lanterns
    for dx in (-3, 3):
        fill(s, dx, 0, 1, dx, 2, 1, "oak_fence")
        put(s, dx, 3, 1, "lantern")
    # striped awning roof at y=4 and valance at y=3, z=1
    for xi in range(-3, 4):
        c = "red_wool" if xi % 2 == 0 else "white_wool"
        fill(s, xi, 4, -2, xi, 4, 1, c)
    for xi in range(-2, 3):
        c = "red_wool" if xi % 2 == 0 else "white_wool"
        put(s, xi, 3, 1, c)
    # ---------------- surrounding market (sealed horizon) ----------------
    house(s, -14, -7, 6, 6, "oak", "bricks", 4)
    house(s, 9, -7, 6, 6, "birch", "deepslate_tiles", 4)
    house(s, -15, 6, 6, 5, "spruce", "bricks", 3)
    house(s, 10, 7, 6, 5, "oak", "deepslate_tiles", 3)
    stall(s, -7, 4, "blue", 3)
    stall(s, 7, 5, "yellow", 3)
    stall(s, -6, -8, "green", 3)
    stall(s, 6, -8, "orange", 3)
    for tx, tz, th, kind in [(-7, -12, 7, "spruce"), (7, -12, 7, "oak"), (0, -13, 8, "spruce"),
                             (-14, -14, 8, "oak"), (14, -14, 8, "spruce"), (-18, 2, 7, "spruce"),
                             (18, 2, 7, "oak"), (-10, 16, 7, "oak"), (10, 16, 7, "spruce"), (0, 16, 8, "oak")]:
        tree(s, tx, tz, th, kind)
    for lx, lz in [(-5, 6), (6, 7), (-5, 0), (6, 0)]:
        fill(s, lx, 0, lz, lx, 2, lz, "oak_fence")
        put(s, lx, 3, lz, "lantern")
    for x, z, b in [(-6, 2, "barrel"), (-6, 3, "melon"), (7, 2, "hay_block"), (7, 3, "barrel"),
                    (-4, -4, "composter"), (4, -4, "composter")]:
        put(s, x, 0, z, b)
    s.append('summon villager ~-8 ~0 ~1 {PersistenceRequired:1b,NoAI:1b,Rotation:[90f,0f]}')
    s.append('summon villager ~8 ~0 ~2 {PersistenceRequired:1b,NoAI:1b,Rotation:[-90f,0f]}')


def add_ev(p, t, *cmds):
    if not cmds:
        return
    p["events"].append({"t": int(t), "cmd": list(cmds)})


def act(p, t, what, **kw):
    p["actions"].append({"t": int(t), "do": what, **kw})


def cam(p, name, t0, t1, pos0, look0, pos1=None, look1=None, fov=64, fov1=None):
    assert 0 <= t0 < t1 <= p["length"], (p["name"], name, t0, t1, p["length"])
    p["cameras"].append({
        "name": name, "from": t0, "to": t1,
        "keys": [
            {"t": t0, "pos": list(pos0), "look": list(look0), "fov": fov},
            {"t": t1, "pos": list(pos1 or pos0), "look": list(look1 or look0), "fov": fov1 or fov},
        ],
    })


def diamond_prop(pid, at, t_in, anim="pop", size=0.30, bright=True, glint=True, idle=None, keys=None, out=None, **kw):
    d = {"id": pid, "item": "diamond", "size": size, "at": list(at),
         "in": {"t": int(t_in), "anim": anim}}
    if bright: d["bright"] = True
    if glint: d["glint"] = True
    if idle: d["idle"] = idle
    if keys: d["keys"] = keys
    if out: d["out"] = out
    d.update(kw)
    return d


# =====================================================================================
# PLAN A: hook + demo (abs 0.0 - 9.5 s)
# =====================================================================================
def build_hook():
    p = init_plan("doubler_hook", PLAN_LEN["doubler_hook"])
    build_world(p, b_facing="east")
    s = p["setup"]
    s.append(give("@p", "diamond"))
    HOLE = (0.5, 0.05, 2.5)

    # Drop one diamond into the hole (0.10s)
    act(p, 0, "look", at=[0.5, 0.25, 2.5], speed=14)
    act(p, 1, "swing")
    add_ev(p, 2, give("@p", "air"),
           'summon item ~0.5 ~0.95 ~2.5 {Item:{id:"minecraft:diamond",count:1},PickupDelay:32767s,Age:-32768s,Motion:[0.0d,0.02d,0.0d]}')
    add_ev(p, 14, "particle portal ~0.5 ~-0.10 ~2.5 0.16 0.16 0.16 0.04 16",
           "particle happy_villager ~0.5 ~0.25 ~2.5 0.20 0.18 0.20 0.04 8")

    # "and it doubles" (1.74s): two diamonds pop out of the hole and hover in front of the hero
    p["props"].append(diamond_prop("hook_d1", [0.5, 0.22, 2.5], 14, "pop", 0.30, idle="bob",
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 8, "offset": [0.0, 0.88, 0.30]}],
                                   out={"t": 54, "anim": "none"}))
    p["props"].append(diamond_prop("hook_d2", [0.5, 0.22, 2.5], 33, "pop", 0.30, idle="bob",
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 8, "offset": [0.30, 0.94, 0.26]}],
                                   out={"t": 54, "anim": "none"}))
    add_ev(p, 33, "particle portal ~0.5 ~-0.10 ~2.5 0.16 0.16 0.16 0.04 16",
           "particle happy_villager ~0.5 ~0.25 ~2.5 0.20 0.18 0.20 0.04 8")
    # hero reaction: looks up at the friend/camera, gestures, watches the two diamonds
    act(p, 20, "look", at=[0.12, 1.55, 1.55], speed=12)
    act(p, 30, "swing")
    act(p, 35, "look", at=[0.78, 1.38, 2.85], speed=12)
    act(p, 42, "look", at=[0.12, 1.52, 1.60], speed=12)
    act(p, 45, "swing")
    add_ev(p, 25, "particle happy_villager ~0.95 ~1.55 ~3.05 0.22 0.18 0.18 0.04 6")

    # "Watch closely." (2.42) hero leans in with a fresh diamond
    add_ev(p, 46, give("@p", "diamond"))
    act(p, 52, "look", at=[0.5, 0.82, 2.2], speed=10)
    add_ev(p, 50, "!face tag:friend 0.95 3.15")
    add_ev(p, 54, "!pose tag:friend CROUCHING")
    add_ev(p, 60, "!pose tag:friend STANDING")

    # demo drop on "goes" (3.87s = tick 77)
    act(p, 71, "look", at=[0.5, 0.5, 2.4], speed=12)
    act(p, 75, "swing")
    add_ev(p, 77, give("@p", "air"),
           'summon item ~0.5 ~0.95 ~2.5 {Item:{id:"minecraft:diamond",count:1},PickupDelay:32767s,Age:-32768s,Motion:[0.0d,0.02d,0.0d]}')
    add_ev(p, 90, "particle portal ~0.5 ~-0.10 ~2.5 0.16 0.16 0.16 0.04 16")

    # two diamonds come out (4.25-5.13): pop from the hole and fly into the hero's hands
    p["props"].append(diamond_prop("give1", [0.5, 0.20, 2.5], 81, "pop", 0.30,
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 4, "offset": [0.05, 0.95, 0.15]},
                                         {"t": 10, "offset": [0.20, 1.10, 0.42]}],
                                   out={"t": 98, "anim": "none"}))
    p["props"].append(diamond_prop("give2", [0.5, 0.20, 2.5], 84, "pop", 0.30,
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 4, "offset": [0.15, 1.05, 0.20]},
                                         {"t": 10, "offset": [0.40, 1.18, 0.38]}],
                                   out={"t": 102, "anim": "none"}))
    add_ev(p, 81, "particle portal ~0.5 ~-0.10 ~2.5 0.16 0.16 0.16 0.04 14")
    add_ev(p, 84, "particle happy_villager ~0.5 ~0.25 ~2.5 0.2 0.18 0.2 0.04 8")
    act(p, 82, "look", at=[0.5, 0.3, 2.5], speed=14)
    act(p, 88, "swing")
    act(p, 91, "look", at=[0.72, 1.32, 2.9], speed=12)
    add_ev(p, 93, give("@p", "diamond"), "particle happy_villager ~0.95 ~1.55 ~3.05 0.22 0.18 0.18 0.04 6")
    act(p, 95, "swing")
    act(p, 99, "look", at=[0.0, 1.45, -0.75], speed=10)

    # "My friend built this booth and swears it prints free diamonds."
    add_ev(p, 104, "!face tag:friend 0.95 3.15")
    add_ev(p, 112, "!pose tag:friend CROUCHING")
    add_ev(p, 118, "!pose tag:friend STANDING")
    add_ev(p, 128, "!pose tag:friend CROUCHING")
    add_ev(p, 134, "!pose tag:friend STANDING")
    add_ev(p, 111, "particle happy_villager ~0.0 ~1.75 ~-0.45 0.30 0.22 0.22 0.04 8")
    # friend smug at camera
    add_ev(p, 137, "!face tag:friend 0.35 5.2")
    add_ev(p, 150, "!pose tag:friend CROUCHING")
    add_ev(p, 156, "!pose tag:friend STANDING")
    add_ev(p, 151, "particle happy_villager ~0.0 ~1.72 ~-0.5 0.28 0.2 0.2 0.04 6")

    # "So I brought my whole stack." - 12 diamonds pile up in front of the hero
    rng = Random(77)
    for i in range(12):
        col, row = i % 4, i // 4
        x = 0.30 + col * 0.20 + rng.uniform(-0.02, 0.02)
        y = 0.86 + row * 0.21 + rng.uniform(-0.02, 0.02)
        z = 2.62 + rng.uniform(-0.04, 0.04)
        p["props"].append(diamond_prop(f"stack{i}", [x, y, z], 158 + i * 2, "pop", 0.24, idle="bob",
                                       out={"t": 190, "anim": "none"}))
    add_ev(p, 158, give("@p", "diamond"))
    act(p, 158, "look", at=[0.0, 1.3, -0.75], speed=8)
    act(p, 166, "sneak", on=True)
    act(p, 170, "sneak", on=False)
    act(p, 178, "sneak", on=True)
    act(p, 182, "sneak", on=False)
    act(p, 174, "look", at=[0.12, 1.52, 1.55], speed=10)
    add_ev(p, 172, "particle happy_villager ~0.95 ~1.5 ~2.95 0.25 0.2 0.2 0.04 6")

    # cameras (plan starts at 0.0)
    cam(p, "drop_close", 0, 30, [-0.80, 1.25, 3.80], [0.45, 0.70, 2.55], [-0.55, 1.05, 3.42], [0.48, 0.50, 2.52], 58)
    cam(p, "doubles_react", 22, 48, [0.02, 1.52, 1.50], [0.92, 1.55, 3.15], [0.14, 1.45, 1.76], [0.90, 1.52, 3.15], 50)
    cam(p, "watch_close", 46, 68, [0.28, 1.58, 1.62], [0.92, 1.34, 3.10], [0.46, 1.48, 1.86], [0.93, 1.34, 3.10], 52)
    cam(p, "demo_drop", 66, 86, [2.15, 1.30, 3.05], [0.50, 0.55, 2.52], [1.80, 1.12, 2.95], [0.52, 0.42, 2.52], 54)
    cam(p, "two_out", 80, 104, [0.10, 1.48, 1.60], [0.84, 1.38, 3.00], [0.25, 1.40, 1.82], [0.86, 1.36, 3.00], 58)
    cam(p, "booth_wide", 100, 140, [-2.90, 2.65, 9.10], [0.40, 1.65, 0.45], [-2.35, 2.50, 8.30], [0.38, 1.60, 0.40], 62)
    cam(p, "friend_smug", 134, 158, [-0.25, 2.18, 3.02], [0.0, 1.52, -0.72], [-0.12, 2.08, 2.72], [0.0, 1.50, -0.72], 42)
    cam(p, "hero_stack", 156, 190, [-1.05, 1.88, 0.95], [0.72, 1.34, 2.85], [-0.75, 1.80, 1.25], [0.78, 1.34, 2.85], 44)
    DEBUG[p["name"]] = {
        "drop_close": [("hole", (0.5, 0.05, 2.5)), ("diamondTop", (0.5, 0.95, 2.5))],
        "doubles_react": [("heroHead", (0.95, 1.62, 3.15)), ("d1", (0.50, 1.10, 2.80)), ("d2", (0.80, 1.16, 2.76)), ("hole", (0.5, 0.05, 2.5))],
        "watch_close": [("heroHead", (0.95, 1.62, 3.15)), ("heroHand", (0.9, 0.95, 3.05))],
        "demo_drop": [("hole", (0.5, 0.05, 2.5)), ("heroHead", (0.95, 1.62, 3.15))],
        "two_out": [("hole", (0.5, 0.05, 2.5)), ("heroHead", (0.95, 1.62, 3.15)), ("heroChest", (0.95, 1.15, 3.15)), ("d1", (0.70, 1.30, 2.92)), ("d2", (0.90, 1.38, 2.88))],
        "booth_wide": [("friendHead", (0, 1.62, -0.75)), ("heroHead", (0.95, 1.62, 3.15)), ("hole", (0.5, 0.05, 2.5)), ("awningL", (-3, 4, 1)), ("awningR", (3, 4, 1))],
        "friend_smug": [("friendHead", (0, 1.62, -0.75)), ("friendChest", (0, 1.25, -0.75)), ("counterTop", (0, 1.0, 0.2))],
        "hero_stack": [("heroHead", (0.95, 1.62, 3.15)), ("stackBL", (0.30, 0.86, 2.62)), ("stackTR", (0.90, 1.28, 2.62))],
    }
    return p


# =====================================================================================
# PLAN B: what's under the floor + hopper chain + bait + reroute (abs 9.0 - 25.7 s)
# =====================================================================================
def build_under():
    p = init_plan("doubler_under", PLAN_LEN["doubler_under"])
    build_world(p, b_facing="east")
    S = PLAN_START["doubler_under"]

    def A(t):
        return int(round((t - S) * 20))

    # Surface: hero walks to the hole and crouches to inspect it (abs 9.19-10.6)
    act(p, A(9.0), "walk", to=[0.45, 0, 3.42], speed=1.0)
    act(p, A(9.55), "look", at=[0.5, 0.72, 2.55], speed=12)
    act(p, A(9.80), "sneak", on=True)
    act(p, A(10.50), "sneak", on=False)
    add_ev(p, A(9.2), "!face tag:friend 0.45 3.4")

    # 13.03 "Dropped items fall on top": diamond drops through the shaft into hopper A
    p["props"].append(diamond_prop("drop_demo", [0.5, -2.80, 2.5], A(13.06), "drop", 0.32,
                                   out={"t": A(14.76), "anim": "melt", "ticks": 8},
                                   height=1.6, ticks=14))
    add_ev(p, A(14.55), "particle portal ~0.5 ~-2.72 ~2.5 0.15 0.16 0.15 0.04 16",
           "particle smoke ~0.5 ~-2.70 ~2.5 0.12 0.08 0.12 0.01 6")
    add_ev(p, A(14.95), "particle portal ~0.5 ~-2.78 ~2.5 0.10 0.12 0.10 0.03 12")

    # 15.95 "This hopper feeds the next one": item slides from A to B
    p["props"].append(diamond_prop("feed_demo", [0.5, -2.58, 2.5], A(16.15), "pop", 0.30,
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 6, "offset": [0.5, 0.14, 0.0]},
                                         {"t": 12, "offset": [1.0, 0.0, 0.0]},
                                         {"t": 18, "offset": [1.0, 0.0, 0.0]}],
                                   out={"t": A(17.40), "anim": "none"}))
    # 17.32 "all the way into a hidden chest": item slides from B into HIS chest
    p["props"].append(diamond_prop("to_chest", [1.5, -2.58, 2.5], A(17.42), "pop", 0.30,
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 5, "offset": [0.52, 0.16, 0.0]},
                                         {"t": 10, "offset": [1.0, -0.34, 0.0]}],
                                   out={"t": A(18.55), "anim": "melt", "ticks": 8}))
    add_ev(p, A(18.45), "particle happy_villager ~2.5 ~-2.82 ~2.5 0.24 0.2 0.24 0.04 10",
           "particle portal ~2.5 ~-2.84 ~2.5 0.16 0.18 0.16 0.04 12")

    # 19.44 "Those two diamonds he paid me?": two diamonds pop out of HIS chest
    p["props"].append(diamond_prop("bait1", [2.5, -2.80, 2.55], A(19.55), "pop", 0.30, idle="bob",
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 4, "offset": [-0.15, 0.42, 0.25]},
                                         {"t": 9, "offset": [-0.35, 0.62, 0.55]}],
                                   out={"t": A(20.98), "anim": "none"}))
    p["props"].append(diamond_prop("bait2", [2.5, -2.80, 2.55], A(19.80), "pop", 0.30, idle="bob",
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 4, "offset": [-0.10, 0.46, 0.28]},
                                         {"t": 9, "offset": [-0.05, 0.70, 0.62]}],
                                   out={"t": A(20.98), "anim": "none"}))
    add_ev(p, A(19.5), "particle happy_villager ~2.5 ~-2.72 ~2.6 0.20 0.18 0.20 0.04 8")

    # 20.96 "Bait from his own stash." surface close-up: friend smug, two diamond props bobbing over the counter
    p["props"].append(diamond_prop("bait_s1", [0.18, 1.28, 0.42], A(20.88), "pop", 0.26, idle="bob",
                                   out={"t": A(22.40), "anim": "none"}))
    p["props"].append(diamond_prop("bait_s2", [0.48, 1.42, 0.50], A(20.93), "pop", 0.26, idle="bob",
                                   out={"t": A(22.40), "anim": "none"}))
    add_ev(p, A(20.9), "!face tag:friend 0.55 4.5")
    add_ev(p, A(21.05), "!pose tag:friend CROUCHING")
    add_ev(p, A(21.20), "!pose tag:friend STANDING")
    add_ev(p, A(21.55), "!pose tag:friend CROUCHING")
    add_ev(p, A(21.70), "!pose tag:friend STANDING")
    add_ev(p, A(21.9), "particle happy_villager ~0.0 ~1.72 ~-0.45 0.30 0.22 0.22 0.04 8")

    # 22.32 "While he was bragging," surface: friend keeps bobbing; hero slips away out of frame
    add_ev(p, A(22.35), "!face tag:friend 0.1 4.8")
    add_ev(p, A(22.4), "!pose tag:friend CROUCHING")
    add_ev(p, A(22.52), "!pose tag:friend STANDING")
    add_ev(p, A(22.68), "!pose tag:friend CROUCHING")
    add_ev(p, A(22.80), "!pose tag:friend STANDING")
    add_ev(p, A(22.95), "!pose tag:friend CROUCHING")
    add_ev(p, A(23.07), "!pose tag:friend STANDING")
    add_ev(p, A(22.85), "particle happy_villager ~0.0 ~1.7 ~-0.45 0.3 0.2 0.2 0.04 6")

    # 23.25 cut to chamber: hero is beside the chain, points at hopper B, reroutes it north into MY chest
    # (v4: no surface sneak-walk before the teleport: the stale walk kept crossing the swap_close lens)
    add_ev(p, A(23.26), "tp @p ~2.80 ~-4 ~3.45")
    act(p, A(23.24), "sneak", on=False)
    act(p, A(23.26), "look", at=[1.0, -3.15, 2.0], speed=16)
    act(p, A(23.36), "swing")
    add_ev(p, A(23.76), "setblock ~1 ~-4 ~2 hopper[facing=north]",
           "particle poof ~1 ~-3.2 ~2 0.22 0.22 0.22 0.02 14",
           "particle cloud ~1 ~-3.25 ~2 0.18 0.15 0.18 0.01 8")
    act(p, A(23.95), "swing")
    # 24.38 "my own chest": diamond slides from B into MY chest
    # v5: block centres are integer cells in the camera frame, so stage the diamond from
    # hopper B centre (1,-3.0,2.0) over MY chest centre (1,-3.0,1.14) instead of the old +0.5 corner.
    p["props"].append(diamond_prop("swap_demo", [1.0, -3.00, 2.0], A(24.42), "pop", 0.30,
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 7, "offset": [0.0, 0.14, -0.42]},
                                         {"t": 14, "offset": [0.0, 0.0, -0.86]}],
                                   out={"t": A(25.30), "anim": "melt", "ticks": 8}))
    add_ev(p, A(25.0), "particle happy_villager ~1.0 ~-2.9 ~1.05 0.24 0.2 0.24 0.04 14",
           "particle portal ~1.0 ~-2.95 ~1.05 0.16 0.18 0.16 0.04 12")
    act(p, A(24.36), "look", at=[1.0, -2.95, 1.2], speed=8)
    act(p, A(24.5), "swing")

    # cameras
    cam(p, "inspect_floor", A(9.08), A(10.72), [-0.18, 1.20, 1.30], [0.45, 1.05, 3.42], [0.05, 1.08, 1.55], [0.45, 1.00, 3.42], 50)
    cam(p, "reveal_wide", A(10.52), A(12.35), [4.95, -1.62, 7.45], [1.30, -2.70, 2.30], [4.35, -1.70, 6.75], [1.28, -2.72, 2.32], 62)
    cam(p, "hopper_close", A(12.0), A(14.55), [-1.05, -1.78, 4.15], [0.50, -2.72, 2.52], [-0.72, -1.86, 3.72], [0.50, -2.74, 2.52], 50)
    cam(p, "suck_close", A(14.18), A(16.10), [0.55, -1.75, 4.55], [0.52, -2.72, 2.52], [0.52, -1.86, 4.15], [0.52, -2.86, 2.52], 50)
    cam(p, "feed_pair", A(15.78), A(17.52), [0.30, -1.62, 5.60], [1.00, -2.70, 2.55], [0.70, -1.70, 5.05], [1.00, -2.74, 2.55], 56)
    cam(p, "chest_wide", A(17.12), A(18.42), [4.35, -1.62, 7.20], [1.55, -2.68, 2.35], [3.85, -1.70, 6.60], [1.55, -2.70, 2.35], 58)
    cam(p, "chest_close", A(18.02), A(19.62), [3.20, -1.72, 5.15], [2.45, -3.02, 2.80], [2.85, -1.82, 4.65], [2.45, -3.04, 2.80], 48)
    cam(p, "stash_diamonds", A(19.28), A(21.02), [1.35, -1.50, 4.98], [2.35, -3.00, 2.65], [1.55, -1.60, 4.62], [2.35, -2.98, 2.65], 50)
    cam(p, "friend_bait", A(20.82), A(22.40), [0.32, 2.20, 2.98], [0.05, 1.50, -0.70], [0.24, 2.10, 2.70], [0.05, 1.50, -0.70], 42)
    cam(p, "brag_sneak", A(22.22), A(23.32), [0.75, 2.08, 2.88], [0.02, 1.50, -0.72], [0.60, 2.00, 2.58], [0.02, 1.50, -0.72], 44)
    cam(p, "swap_hero", A(23.18), A(25.70), [-3.70, -1.72, 6.90], [1.35, -2.72, 2.85], [-3.10, -1.84, 6.30], [1.30, -2.78, 2.75], 58)
    cam(p, "swap_close", A(23.68), A(25.70), [-2.25, -1.25, 3.45], [0.82, -3.02, 1.22], [-1.72, -1.33, 2.92], [0.84, -3.05, 1.44], 44)

    DEBUG[p["name"]] = {
        "inspect_floor": [("heroHead", (0.45, 1.45, 3.42)), ("heroHeadStand", (0.45, 1.75, 3.42)), ("heroChest", (0.45, 1.0, 3.42))],
        "reveal_wide": [("A", (0.5, -2.7, 2.5)), ("B", (1.5, -2.7, 2.5)), ("HIS", (2.5, -2.7, 2.5)), ("floorNear", (-2, -4, 6)), ("wallL", (-6, -2, 1)), ("wallR", (7, -2, 1))],
        "hopper_close": [("A", (0.5, -2.75, 2.5)), ("Atop", (0.5, -3.0, 2.5)), ("floor", (0.5, -4.0, 3.3)), ("dropStart", (0.5, -1.3, 2.5))],
        "suck_close": [("A", (0.5, -2.8, 2.5)), ("Atop", (0.5, -3.0, 2.5))],
        "feed_pair": [("A", (0.5, -2.75, 2.5)), ("B", (1.5, -2.75, 2.5)), ("feedMid", (1.0, -2.5, 2.5))],
        "chest_wide": [("A", (0.5, -2.75, 2.5)), ("B", (1.5, -2.75, 2.5)), ("HIS", (2.5, -2.75, 2.5))],
        "chest_close": [("HISfront", (2.5, -3.2, 3.0)), ("HISbottom", (2.5, -4.0, 3.0)), ("HISback", (2.5, -3.125, 2.1)), ("B", (1.5, -2.9, 2.6))],
        "stash_diamonds": [("HISfront", (2.5, -3.2, 3.0)), ("HISbottom", (2.5, -4.0, 3.0)), ("HISback", (2.5, -3.125, 2.1)), ("bait1", (2.15, -2.18, 3.10)), ("bait2", (2.45, -2.10, 3.17))],
        "friend_bait": [("friendHead", (0, 1.62, -0.75)), ("friendChest", (0, 1.25, -0.75)), ("bait1", (0.18, 1.28, 0.42)), ("bait2", (0.48, 1.42, 0.50))],
        "brag_sneak": [("friendHead", (0, 1.62, -0.75)), ("friendChest", (0, 1.25, -0.75))],
        "swap_hero": [("heroHead", (2.80, -2.40, 3.45)), ("heroChest", (2.80, -2.8, 3.45)), ("B", (1.0, -2.9, 2.0)), ("HIS", (2.0, -2.9, 2.0)), ("MY", (1.0, -3.0, 1.0)), ("A", (0.0, -2.9, 2.0))],
        "swap_close": [("Btop", (1.0, -3.375, 2.0)), ("MYtop", (1.0, -3.125, 1.0)), ("diamond_start", (1.0, -3.0, 2.0)), ("diamond_end", (1.0, -3.0, 1.14)), ("heroHead", (2.80, -2.40, 3.45))],
    }
    return p


# =====================================================================================
# PLAN C: test with 55, empty payout, my chest, diamond wall, joke, final prompt
# =====================================================================================
def build_test():
    p = init_plan("doubler_test", PLAN_LEN["doubler_test"])
    build_world(p, b_facing="north")
    S = PLAN_START["doubler_test"]

    def A(t):
        return int(round((t - S) * 20))

    # ---------------- A. ask + own stack (25.4 - 28.08) ----------------
    act(p, A(25.35), "look", at=[0.0, 1.35, -0.75], speed=10)
    act(p, A(26.0), "swing")
    act(p, A(26.15), "look", at=[0.5, 0.9, 2.2], speed=12)
    act(p, A(26.45), "look", at=[0.0, 1.35, -0.75], speed=10)
    add_ev(p, A(25.6), "!face tag:friend 0.95 3.15")
    add_ev(p, A(25.9), "!pose tag:friend CROUCHING")
    add_ev(p, A(26.05), "!pose tag:friend STANDING")
    # Friend's own diamonds fan out around him
    for i in range(10):
        r = 0.42 + 0.08 * (i % 2)
        x = r * (0.80 if i % 2 else -0.55) * ((i % 3) * 0.55)
        y = 1.45 + 0.13 * (i % 4) + 0.06 * i
        z = -0.55 + 0.20 * (i % 2)
        p["props"].append(diamond_prop(f"own{i}", [round(x, 2), round(y, 2), round(z, 2)], A(26.72) + i, "pop", 0.25, idle="bob",
                                       out={"t": A(28.20), "anim": "none"}))
    add_ev(p, A(27.0), "particle happy_villager ~0.0 ~1.72 ~-0.45 0.32 0.24 0.24 0.04 8")
    add_ev(p, A(27.45), "!pose tag:friend CROUCHING")
    add_ev(p, A(27.6), "!pose tag:friend STANDING")
    p["props"].append(diamond_prop("own_hand", [0.24, 1.22, 0.26], A(26.9), "pop", 0.28, idle="bob", out={"t": A(28.2), "anim": "none"}))

    # ---------------- B. 55 diamonds pour into the hole (28.08 - 30.0) ----------------
    rng = Random(550)
    t0 = A(28.22)
    n = 55
    span = 20
    for i in range(n):
        rel = t0 + int(round(i * span / (n - 1)))
        dur = rng.randint(8, 11)
        sx = 0.18 + rng.uniform(-0.22, 0.22)
        sy = 1.42 + rng.uniform(-0.08, 0.10)
        sz = 0.16 + rng.uniform(-0.10, 0.10)
        tx, ty, tz = 0.5 + rng.uniform(-0.13, 0.13), 0.12 + rng.uniform(-0.04, 0.04), 2.5 + rng.uniform(-0.10, 0.10)
        mx = (sx + tx) / 2 + rng.uniform(-0.25, 0.35)
        my = max(sy, ty) + rng.uniform(0.45, 0.85)
        p["props"].append(diamond_prop(f"s{i}", [round(sx, 2), round(sy, 2), round(sz, 2)], rel, "pop", 0.235,
                                       keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                             {"t": dur // 2, "offset": [round(mx - sx, 2), round(my - sy, 2), round((sz + tz) / 2 - sz, 2)]},
                                             {"t": dur, "offset": [round(tx - sx, 2), round(ty - sy, 2), round(tz - sz, 2)]}],
                                       out={"t": rel + dur + 1, "anim": "none"}))
    for tt in (28.45, 28.75, 29.05, 29.35, 29.62, 29.85):
        add_ev(p, A(tt), "particle portal ~0.5 ~0.12 ~2.5 0.20 0.16 0.20 0.05 16",
               "particle smoke ~0.5 ~0.22 ~2.5 0.16 0.08 0.16 0.01 6")
    act(p, A(28.15), "look", at=[0.5, 0.3, 2.5], speed=14)
    add_ev(p, A(28.2), "!face tag:friend 0.4 3.3")
    add_ev(p, A(28.4), "!pose tag:friend CROUCHING")
    add_ev(p, A(29.15), "!pose tag:friend STANDING")
    act(p, A(29.7), "look", at=[0.5, 0.2, 2.5], speed=8)

    # ---------------- C. empty payout chest (30.33 - 34.21) ----------------
    add_ev(p, A(30.25), "tp @e[tag=friend,limit=1] ~3.35 ~-4 ~3.35",
           "!face tag:friend 2.4 2.9", "!pose tag:friend STANDING")
    add_ev(p, A(30.42), "!pose tag:friend CROUCHING")
    add_ev(p, A(30.72), "!pose tag:friend STANDING")
    add_ev(p, A(30.5), "particle poof ~2.5 ~-2.95 ~3.05 0.12 0.10 0.12 0.01 5")
    add_ev(p, A(31.2), "!face tag:friend 1.0 6.0")
    add_ev(p, A(32.2), "!face tag:friend 2.4 2.9")
    add_ev(p, A(32.3), "!pose tag:friend CROUCHING")
    add_ev(p, A(32.62), "!pose tag:friend STANDING")
    add_ev(p, A(32.95), "!pose tag:friend CROUCHING")
    add_ev(p, A(33.25), "!pose tag:friend STANDING")
    add_ev(p, A(33.85), "!face tag:friend 1.0 6.0")
    add_ev(p, A(33.95), "!pose tag:friend CROUCHING")
    add_ev(p, A(34.08), "!pose tag:friend STANDING")
    # Move friend back to the booth, hero into chamber for MY CHEST
    add_ev(p, A(34.15), "tp @e[tag=friend,limit=1] ~0.0 ~0 ~-0.75", "!face tag:friend 0.5 4.5",
           "tp @p ~3.05 ~-4 ~1.55")
    act(p, A(34.16), "look", at=[1.5, -3.0, 1.5], speed=16)
    act(p, A(34.38), "swing")
    act(p, A(34.5), "sneak", on=True)
    act(p, A(34.68), "sneak", on=False)
    add_ev(p, A(34.45), "particle happy_villager ~1.5 ~-2.95 ~1.6 0.25 0.18 0.25 0.04 8",
           "particle portal ~1.5 ~-2.95 ~1.6 0.22 0.16 0.22 0.04 8")
    add_ev(p, A(34.85), "particle happy_villager ~1.5 ~-2.9 ~1.55 0.25 0.18 0.25 0.04 6")
    for i in range(8):
        dz = ((i % 2) * 2 - 1) * (0.18 + 0.04 * i)
        dy = 0.42 + 0.11 * (i % 4)
        dx = (0.10 if i % 2 else -0.10)
        p["props"].append(diamond_prop(f"myb{i}", [1.5, -3.05, 1.5], A(34.55) + i, "pop", 0.24, idle="bob",
                                       keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                             {"t": 8, "offset": [dx, dy, dz]}],
                                       out={"t": A(35.36), "anim": "none"}))

    # ---------------- D. diamond wall of 55 (35.35 - 37.71) ----------------
    add_ev(p, A(35.26), "tp @p ~0.95 ~0 ~3.15")
    act(p, A(35.28), "look", at=[1.15, 1.75, 6.5], speed=16)
    act(p, A(35.9), "swing")
    act(p, A(36.68), "jump")
    act(p, A(36.95), "sneak", on=True)
    act(p, A(37.03), "sneak", on=False)
    act(p, A(37.16), "sneak", on=True)
    act(p, A(37.24), "sneak", on=False)
    act(p, A(37.38), "sneak", on=True)
    act(p, A(37.46), "sneak", on=False)
    wall_t0 = A(35.35)
    for idx in range(55):
        row, col = divmod(idx, 11)
        x = 0.62 + (col - 5) * 0.32
        y = 1.86 + (4 - row) * 0.345
        z = 1.55 + 0.02 * ((idx * 7) % 5 - 2)
        p["props"].append(diamond_prop(f"win{idx}", [x, y, z], wall_t0 + (idx * 17) // 55, "pop", 0.215,
                                       glint=True, idle="bob", out={"t": A(37.60), "anim": "none"}))
    add_ev(p, A(35.12), "particle happy_villager ~0.6 ~2.4 ~1.6 1.2 0.7 0.2 0.05 24")
    add_ev(p, A(36.7), "particle happy_villager ~0.95 ~1.55 ~3.1 0.35 0.28 0.28 0.04 10")

    # ---------------- E. "The machine doubled my diamonds after all." (37.71 - 39.75) ----------------
    add_ev(p, A(37.72), "!face tag:friend 0.95 4.8", give("@p", "diamond"))
    add_ev(p, A(37.98), "!pose tag:friend CROUCHING")
    add_ev(p, A(38.35), "!pose tag:friend STANDING")
    act(p, A(37.75), "look", at=[0.35, 1.5, 5.4], speed=10)
    act(p, A(37.78), "sneak", on=False)
    act(p, A(38.15), "sneak", on=True)
    act(p, A(38.23), "sneak", on=False)
    act(p, A(38.62), "swing")
    add_ev(p, A(38.4), "particle happy_villager ~0.95 ~1.55 ~3.0 0.32 0.24 0.24 0.04 8")
    add_ev(p, A(38.8), "particle happy_villager ~0.0 ~1.4 ~-0.4 0.25 0.2 0.25 0.04 6")

    # ---------------- F. role swap + final prompt (39.75 - 43.6) ----------------
    add_ev(p, A(39.74), "tp @p ~0.0 ~0 ~-0.75", give("@p", "diamond"),
           "tp @e[tag=friend,limit=1] ~-0.5 ~0 ~2.4",
           "!face tag:friend -2.0 5.0", "!pose tag:friend STANDING")
    act(p, A(39.76), "look", at=[-3.2, 1.70, 4.2], speed=14)
    add_ev(p, A(40.6), "!pose tag:friend CROUCHING")
    add_ev(p, A(40.85), "!pose tag:friend STANDING")
    act(p, A(40.72), "sneak", on=True)
    act(p, A(40.82), "sneak", on=False)
    act(p, A(41.15), "sneak", on=True)
    act(p, A(41.25), "sneak", on=False)
    act(p, A(41.68), "jump")
    act(p, A(42.12), "jump")
    act(p, A(42.55), "swing")
    add_ev(p, A(41.5), "particle happy_villager ~0.0 ~1.6 ~-0.3 0.35 0.28 0.28 0.04 10")
    add_ev(p, A(42.2), "particle happy_villager ~0.0 ~1.65 ~-0.3 0.35 0.28 0.28 0.04 10")

    # cameras (ticks local = abs - 25.3)
    cam(p, "ask", A(25.30), A(26.72), [0.0, 1.60, 1.42], [0.90, 1.45, 3.10], [0.16, 1.50, 1.70], [0.92, 1.44, 3.10], 50)
    cam(p, "own_stack", A(26.55), A(28.14), [0.35, 1.95, 2.90], [0.0, 1.55, -0.70], [0.26, 1.86, 2.62], [0.0, 1.55, -0.70], 44)
    cam(p, "pour55", A(27.98), A(29.70), [-1.25, 2.45, 4.75], [0.25, 1.15, 1.35], [-0.80, 2.35, 4.35], [0.25, 1.05, 1.45], 58)
    cam(p, "hole_swallow", A(29.54), A(30.40), [0.05, 1.20, 1.35], [0.5, 0.10, 2.55], [0.25, 1.00, 1.60], [0.5, 0.0, 2.55], 52)
    cam(p, "open_payout", A(30.18), A(31.52), [1.00, -1.72, 6.75], [2.62, -2.92, 3.00], [1.30, -1.83, 6.20], [2.62, -2.96, 3.00], 54)
    cam(p, "empty_chest", A(31.30), A(34.42), [2.20, -1.88, 5.55], [2.45, -3.05, 2.90], [2.32, -1.96, 5.20], [2.45, -3.05, 2.90], 46)
    cam(p, "check_twice", A(32.02), A(33.44), [3.95, -1.85, 5.55], [2.72, -2.85, 2.85], [3.76, -1.91, 5.24], [2.72, -2.88, 2.85], 48)
    cam(p, "open_my_chest", A(34.08), A(35.44), [-3.40, -1.62, 2.05], [1.85, -2.55, 1.60], [-2.70, -1.72, 1.86], [1.85, -2.60, 1.55], 38)
    cam(p, "diamond_wall", A(35.20), A(37.82), [1.36, 2.05, 7.20], [0.55, 1.65, 2.30], [1.00, 2.26, 7.85], [0.55, 1.55, 2.40], 64)
    cam(p, "double_joke", A(37.62), A(39.80), [1.72, 1.72, 5.06], [0.30, 1.44, 1.00], [1.36, 1.68, 4.56], [0.30, 1.44, 1.00], 56)
    cam(p, "final_two", A(39.68), A(43.62), [-3.60, 2.05, 5.20], [0.20, 1.42, 0.90], [-3.15, 1.97, 4.65], [0.25, 1.42, 0.90], 54)

    DEBUG[p["name"]] = {
        "ask": [("heroHead", (0.95, 1.62, 3.15)), ("heroChest", (0.95, 1.15, 3.15))],
        "own_stack": [("friendHead", (0, 1.62, -0.75)), ("friendChest", (0, 1.25, -0.75)), ("dTop", (0.0, 2.25, -0.45))],
        "pour55": [("friendHead", (0, 1.62, -0.75)), ("counterMid", (0, 1.0, 0.5)), ("hole", (0.5, 0.05, 2.5)), ("src", (0.2, 1.42, 0.16))],
        "hole_swallow": [("hole", (0.5, 0.05, 2.5)), ("diamondIn", (0.5, 0.2, 2.5))],
        "open_payout": [("friendHead", (3.35, -2.38, 3.35)), ("friendChest", (3.35, -2.8, 3.35)), ("HISfront", (2.5, -3.2, 3.0)), ("HISbottom", (2.5, -4.0, 3.0)), ("B", (1.5, -2.9, 2.6))],
        "empty_chest": [("HISfront", (2.5, -3.2, 3.0)), ("HISbottom", (2.5, -4.0, 3.0)), ("HISback", (2.5, -3.125, 2.1)), ("friendHead", (3.35, -2.38, 3.35))],
        "check_twice": [("friendHead", (3.35, -2.38, 3.35)), ("friendChest", (3.35, -2.8, 3.35)), ("HISfront", (2.5, -3.2, 3.0)), ("HISbottom", (2.5, -4.0, 3.0))],
        "open_my_chest": [("heroHead", (3.05, -2.38, 1.55)), ("heroChest", (3.05, -2.8, 1.55)), ("MYtop", (1.5, -3.0, 1.5)), ("MYfront", (1.5, -3.4, 2.0))],
        "diamond_wall": [("heroHead", (0.95, 1.62, 3.15)), ("wallBL", (-0.98, 1.86, 1.55)), ("wallTR", (1.98, 3.24, 1.55)), ("friendHead", (0, 1.62, -0.75))],
        "double_joke": [("heroHead", (0.95, 1.62, 3.15)), ("heroChest", (0.95, 1.15, 3.15))],
        "final_two": [("heroHead", (0.0, 1.62, -0.75)), ("heroChest", (0.0, 1.25, -0.75)), ("friendHead", (-0.5, 1.62, 2.4)), ("friendChest", (-0.5, 1.2, 2.4))],
    }
    return p


def save(p):
    out = PLANS / f"{p['name']}.json"
    out.write_text(json.dumps(p, indent=2))
    print(f"WROTE {out.name} len={p['length']} props={len(p['props'])} cams={len(p['cameras'])} events={len(p['events'])}")


def build_all():
    return [build_hook(), build_under(), build_test()]


if __name__ == "__main__":
    for fn in build_all():
        save(fn)
