#!/usr/bin/env python3
"""The Diamond Doubler - generates three Java filming plans for the hopper scam short.
World: market booth over a hidden hopper chamber.  Stage coords: ground top y=0.
Chamber: floor top y=-4, hoppers/chests cells at y=-4, ceiling bottom y=-1.
"""
import json
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parent
PLANS = ROOT / "plans"
PLANS.mkdir(exist_ok=True)

PLAN_START = {"doubler_hook": 0.0, "doubler_under": 9.0, "doubler_test": 25.3}
PLAN_LEN = {"doubler_hook": 190, "doubler_under": 334, "doubler_test": 366}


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
            "gamerule do_weather_cycle false",
            "gamerule random_tick_speed 0",
            "gamerule mob_griefing false",
            "gamerule do_mob_spawning false",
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
    # front (+z) windows and door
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
    # small market stall centered at x, z (uses cells x-1..x+1, z)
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
    # subtle plaza pattern (polished andesite band)
    fill(s, -12, -1, 6, 12, -1, 6, "polished_andesite")
    fill(s, -12, -1, 8, 12, -1, 8, "polished_andesite")
    # ---------------- hidden chamber (under plaza) ----------------
    # carve interior: x -7..8, z 1..8, y -4..-2
    fill(s, -7, -4, 1, 8, -2, 8, "air")
    fill(s, -8, -5, 0, 9, -5, 9, "stone_bricks")
    fill(s, -8, -4, 0, 9, -2, 0, "deepslate_bricks")
    fill(s, -8, -4, 9, 9, -2, 9, "deepslate_bricks")
    fill(s, -8, -4, 1, -8, -2, 8, "deepslate_bricks")
    fill(s, 9, -4, 1, 9, -2, 8, "deepslate_bricks")
    # floor accent under hoppers
    fill(s, -1, -5, 1, 3, -5, 3, "polished_deepslate")
    # ceiling = surface y=-1 cells over the chamber
    fill(s, -8, -1, 0, 9, -1, 9, "stone_bricks")
    # wall lights
    for lx in (-6, -2, 5, 8):
        put(s, lx, -2, 0, "sea_lantern")
    put(s, -8, -2, 4, "sea_lantern")
    put(s, 9, -2, 4, "sea_lantern")
    # hanging lanterns in chamber
    put(s, -3, -2, 5, "lantern[hanging=true]")
    put(s, 4, -2, 5, "lantern[hanging=true]")
    # ---------------- booth ----------------
    # wooden platform
    fill(s, -4, -1, -2, 4, -1, 5, "oak_planks")
    # drop hole with gold/polished blackstone rim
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
    # shelf deco on back wall sides
    put(s, -2, 1, -1, "barrel")
    put(s, 2, 1, -1, "barrel")
    put(s, -3, 2, 0, "lantern")
    put(s, 3, 2, 0, "lantern")
    # counter
    fill(s, -2, 0, 0, 2, 0, 0, "dark_oak_planks")
    put(s, -2, 1, 0, "flower_pot")
    # fix flower pot: needs block below; counter top at y=1 means setblock at y=1 sits on counter.
    # front fence posts + lanterns
    for dx in (-3, 3):
        fill(s, dx, 0, 1, dx, 2, 1, "oak_fence")
        put(s, dx, 3, 1, "lantern")
    # striped awning roof at y=4 (z -2..1) and valance at y=3, z=1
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
    # backdrop market row behind booth sides
    stall(s, -6, -8, "green", 3)
    stall(s, 6, -8, "orange", 3)
    # trees sealing the skyline
    for tx, tz, th, kind in [(-7, -12, 7, "spruce"), (7, -12, 7, "oak"), (0, -13, 8, "spruce"),
                             (-14, -14, 8, "oak"), (14, -14, 8, "spruce"), (-18, 2, 7, "spruce"),
                             (18, 2, 7, "oak"), (-10, 16, 7, "oak"), (10, 16, 7, "spruce"), (0, 16, 8, "oak")]:
        tree(s, tx, tz, th, kind)
    # lamp posts framing plaza (clear of camera lanes)
    for lx, lz in [(-5, 6), (6, 7), (-5, 0), (6, 0)]:
        fill(s, lx, 0, lz, lx, 2, lz, "oak_fence")
        put(s, lx, 3, lz, "lantern")
    # crates and produce near sides
    for x, z, b in [(-6, 2, "barrel"), (-6, 3, "melon"), (7, 2, "hay_block"), (7, 3, "barrel"),
                    (-4, -4, "composter"), (4, -4, "composter")]:
        put(s, x, 0, z, b)
    # villagers / customers in the background (far from camera lanes)
    s.append('summon villager ~-8 ~0 ~1 {PersistenceRequired:1b,NoAI:1b,Rotation:[90f,0f]}')
    s.append('summon villager ~8 ~0 ~2 {PersistenceRequired:1b,NoAI:1b,Rotation:[-90f,0f]}')

    # ---------------- static in-world text props ----------------
    P = p["props"]
    P.append({"id": "sign_top", "text": "DOUBLE YOUR", "color": "gold", "bold": True, "size": 0.205,
              "at": [0.0, 3.72, -1.55], "in": {"t": 0, "anim": "none"}})
    P.append({"id": "sign_bottom", "text": "DIAMONDS", "color": "aqua", "bold": True, "size": 0.245,
              "at": [0.0, 3.18, -1.55], "in": {"t": 0, "anim": "none"}})
    P.append({"id": "sign_drop", "text": "DROP 1 -> GET 2", "color": "yellow", "bold": True, "size": 0.105,
              "at": [0.0, 0.64, 0.56], "in": {"t": 0, "anim": "none"}})


def add_ev(p, t, *cmds):
    if not cmds:
        return
    p["events"].append({"t": int(t), "cmd": list(cmds)})


def act(p, t, what, **kw):
    p["actions"].append({"t": int(t), "do": what, **kw})


def cam(p, name, t0, t1, pos0, look0, pos1=None, look1=None, fov=64):
    assert 0 <= t0 < t1 <= p["length"], (p["name"], name, t0, t1, p["length"])
    p["cameras"].append({
        "name": name, "from": t0, "to": t1,
        "keys": [
            {"t": t0, "pos": list(pos0), "look": list(look0), "fov": fov},
            {"t": t1, "pos": list(pos1 or pos0), "look": list(look1 or look0), "fov": fov},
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


def label_prop(pid, text, at, t_in, color="gold", size=0.15, out=None, anim="pop"):
    d = {"id": pid, "text": text, "color": color, "bold": True, "size": size,
         "at": list(at), "in": {"t": int(t_in), "anim": anim}}
    if out: d["out"] = out
    return d


def add_hanger(p, t0, z=-0.75, n=2, step=4):
    """Crouch-bob (bragging/laughing) for the friend mannequin."""
    for i in range(n):
        add_ev(p, t0 + i * step * 2, "!pose tag:friend CROUCHING")
        add_ev(p, t0 + i * step * 2 + step, "!pose tag:friend STANDING")


# =====================================================================================
# PLAN A: hook + demo (abs 0.0 - 9.5 s)
# =====================================================================================
def build_hook():
    p = init_plan("doubler_hook", PLAN_LEN["doubler_hook"])
    build_world(p, b_facing="east")
    s = p["setup"]
    s.append(give("@p", "diamond"))
    s.append(give("@e[tag=friend,limit=1]", "air"))

    # Hero looks at the drop hole at first, arm swing, diamond falls in on "Drop" (0.10s)
    act(p, 0, "look", at=[0.0, 0.35, 2.0], speed=14)
    act(p, 1, "swing")
    add_ev(p, 2, give("@p", "air"),
           'summon item ~0.05 ~0.85 ~2.0 {Item:{id:"minecraft:diamond",count:1},PickupDelay:32767s,Age:-32768s,Motion:[0.0d,0.02d,0.0d]}')
    # soft swirl as it vanishes into the hopper
    add_ev(p, 14, "particle portal ~0 ~-0.15 ~2 0.16 0.18 0.16 0.04 18",
           "particle smoke ~0 ~0.05 ~2 0.12 0.06 0.12 0.01 6")
    # "Watch closely." hero leans in; new diamond in hand for the demo
    add_ev(p, 46, give("@p", "diamond"))
    act(p, 47, "look", at=[0.0, 0.25, 2.0], speed=10)
    # Friend gestures to the hole / nods
    add_ev(p, 50, "!face tag:friend 0.95 3.15")
    add_ev(p, 54, "!pose tag:friend CROUCHING")
    add_ev(p, 60, "!pose tag:friend STANDING")
    # demo drop on "goes" (3.87s = tick 77)
    act(p, 75, "swing")
    add_ev(p, 77, give("@p", "air"),
           'summon item ~0.0 ~0.85 ~2.0 {Item:{id:"minecraft:diamond",count:1},PickupDelay:32767s,Age:-32768s,Motion:[0.0d,0.02d,0.0d]}')
    add_ev(p, 90, "particle portal ~0 ~-0.15 ~2 0.16 0.18 0.16 0.04 18")
    # friend holds up a diamond and tosses two back
    add_ev(p, 82, give("@e[tag=friend,limit=1]", "diamond"), "!face tag=friend 0.95 3.15")
    p["props"].append(diamond_prop("give1", [0.05, 1.28, 0.20], 84, "pop", 0.30, keys=[
        {"t": 0, "offset": [0.0, 0.0, 0.0]},
        {"t": 4, "offset": [0.45, 0.36, 1.25]},
        {"t": 9, "offset": [0.88, 0.05, 2.72]}], out={"t": 93, "anim": "none"}))
    p["props"].append(diamond_prop("give2", [0.05, 1.28, 0.20], 87, "pop", 0.30, keys=[
        {"t": 0, "offset": [0.0, 0.0, 0.0]},
        {"t": 4, "offset": [0.45, 0.42, 1.25]},
        {"t": 9, "offset": [0.88, 0.08, 2.72]}], out={"t": 98, "anim": "none"}))
    add_ev(p, 93, give("@p", "diamond"), "particle happy_villager ~0.95 ~1.35 ~3.05 0.25 0.2 0.2 0.05 10")
    add_ev(p, 97, "particle happy_villager ~0.95 ~1.35 ~3.05 0.25 0.2 0.2 0.05 10")
    act(p, 98, "look", at=[0.0, 1.45, -0.75], speed=8)
    # "My friend built this booth and swears it prints free diamonds." friend brags / gestures
    add_ev(p, 104, "!face tag=friend 0.65 4.2")
    add_ev(p, 112, "!pose tag=friend CROUCHING")
    add_ev(p, 118, "!pose tag:friend STANDING")
    add_ev(p, 128, "!pose tag:friend CROUCHING")
    add_ev(p, 134, "!pose tag:friend STANDING")
    add_ev(p, 140, "particle happy_villager ~0.0 ~1.75 ~-0.55 0.35 0.25 0.25 0.05 14")
    # friend smug at camera
    add_ev(p, 137, "!face tag:friend 0.35 5.2")
    add_ev(p, 150, "!pose tag:friend CROUCHING")
    add_ev(p, 156, "!pose tag:friend STANDING")
    # "So I brought my whole stack." - 12 diamonds pop up above hero's hand/counter
    rng = Random(77)
    for i in range(12):
        col, row = i % 4, i // 4
        x = 0.95 + (col - 1.5) * 0.34 + rng.uniform(-0.04, 0.04)
        y = 1.78 + row * 0.36 + rng.uniform(-0.03, 0.03)
        z = 3.05 + rng.uniform(-0.08, 0.08)
        p["props"].append(diamond_prop(f"stack{i}", [x, y, z], 158 + i * 2, "pop", 0.28, idle="bob", out={"t": 190, "anim": "none"}))
    add_ev(p, 158, give("@p", "diamond"))
    act(p, 158, "look", at=[0.0, 1.3, -0.75], speed=8)
    act(p, 166, "sneak", on=True)
    act(p, 170, "sneak", on=False)
    act(p, 178, "sneak", on=True)
    act(p, 182, "sneak", on=False)

    # labels on surface
    p["props"].append(label_prop("lbl_drop", "DROP HERE", [0.0, 0.48, 1.38], 0, "yellow", 0.10, anim="none"))
    p["props"].append(label_prop("lbl_stack", "MY STACK", [0.95, 2.86, 3.05], 160, "gold", 0.13, out={"t": 190, "anim": "none"}))

    # cameras (start 0.0)
    cam(p, "drop_close", 0, 28, [-0.72, 1.05, 3.62], [0.18, 0.55, 2.15], [-0.42, 0.95, 3.30], [0.15, 0.45, 2.10], 60)
    cam(p, "doubles_react", 22, 54, [1.95, 1.78, 5.45], [0.15, 1.32, 0.45], [1.55, 1.68, 4.90], [0.15, 1.32, 0.45], 58)
    cam(p, "watch_close", 46, 70, [-0.82, 1.52, 4.35], [0.75, 1.36, 2.95], [-0.58, 1.42, 4.00], [0.78, 1.34, 2.90], 54)
    cam(p, "demo_drop", 65, 92, [0.82, 1.20, 3.95], [0.05, 0.50, 2.10], [0.58, 1.05, 3.50], [0.05, 0.42, 2.10], 56)
    cam(p, "two_out", 80, 104, [1.95, 1.68, 4.45], [0.35, 1.28, 1.15], [1.65, 1.60, 4.05], [0.35, 1.25, 1.25], 58)
    cam(p, "booth_wide", 100, 140, [2.70, 2.15, 7.00], [0.0, 2.10, 0.0], [2.05, 2.02, 6.10], [0.0, 2.08, 0.0], 62)
    cam(p, "friend_smug", 132, 160, [0.50, 1.68, 2.65], [0.0, 1.50, -0.75], [0.36, 1.62, 2.25], [0.0, 1.50, -0.75], 50)
    cam(p, "hero_stack", 155, 190, [2.15, 1.95, 5.35], [0.85, 1.72, 2.85], [1.80, 1.85, 4.80], [0.88, 1.70, 2.85], 58)
    return p


# =====================================================================================
# PLAN B: what's under the floor + hopper chain + bait + reroute (abs 9.0 - 25.7 s)
# =====================================================================================
def build_under():
    p = init_plan("doubler_under", PLAN_LEN["doubler_under"])
    build_world(p, b_facing="east")
    S = PLAN_START["doubler_under"]

    def A(t):
        """local tick from absolute seconds"""
        return int(round((t - S) * 20))

    # Surface: hero inspects the drop hole (abs 9.19-10.6)
    act(p, A(9.10), "walk", to=[0.48, 0, 2.92], speed=0.55)
    act(p, A(9.48), "look", at=[0.0, 0.05, 2.0], speed=12)
    act(p, A(9.75), "sneak", on=True)
    act(p, A(10.42), "sneak", on=False)
    # friend stays behind counter; face the hole as hero checks
    add_ev(p, A(9.2), "!face tag:friend 0.45 3.0")

    # chamber reveal cameras handle 10.6..12.18; hopper label appears on "It's a hopper."
    p["props"].append(label_prop("lbl_hopper", "HOPPER", [0.0, -2.02, 2.42], A(12.30), "aqua", 0.14, out={"t": A(15.9), "anim": "none"}))
    p["props"].append(label_prop("lbl_suck", "SUCKS ITEMS IN", [0.0, -1.62, 2.42], A(14.55), "yellow", 0.105, out={"t": A(15.9), "anim": "none"}))
    # real hopper chain labels
    p["props"].append(label_prop("lbl_his", "HIS HIDDEN CHEST", [2.0, -2.02, 2.45], A(17.92), "red", 0.115, out={"t": A(21.0), "anim": "none"}))
    p["props"].append(label_prop("lbl_stash", "HIS STASH", [2.0, -1.62, 2.55], A(20.20), "gold", 0.13, out={"t": A(21.0), "anim": "none"}))
    p["props"].append(label_prop("lbl_my", "MY CHEST", [1.0, -1.95, 1.28], A(24.38), "aqua", 0.14, out={"t": 334, "anim": "none"}))

    # 13.03 "Dropped items fall on top": diamond drops through the ceiling shaft into hopper A
    p["props"].append(diamond_prop("drop_demo", [0.0, -2.88, 2.0], A(13.06), "drop", 0.32,
                                   keys=None, out={"t": A(14.76), "anim": "melt", "ticks": 8},
                                   height=1.55, ticks=13, idle=None))
    # swirl at hopper mouth as it sinks in, on "sucks" (14.85)
    add_ev(p, A(14.55), "particle portal ~0 ~-2.75 ~2 0.15 0.18 0.15 0.04 16",
           "particle smoke ~0 ~-2.72 ~2 0.12 0.08 0.12 0.01 6")
    add_ev(p, A(14.95), "particle portal ~0 ~-2.78 ~2 0.10 0.12 0.10 0.03 12")

    # 15.95 "This hopper feeds the next one": item slides from A to B
    p["props"].append(diamond_prop("feed_demo", [0.0, -2.58, 2.0], A(16.15), "pop", 0.30,
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 6, "offset": [0.5, 0.14, 0.0]},
                                         {"t": 12, "offset": [1.0, 0.0, 0.0]},
                                         {"t": 18, "offset": [1.0, 0.0, 0.0]}]))
    # 17.32 "all the way into a hidden chest": item slides from B into HIS chest
    p["props"].append(diamond_prop("to_chest", [1.0, -2.58, 2.0], A(17.42), "pop", 0.30,
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 5, "offset": [0.52, 0.16, 0.0]},
                                         {"t": 10, "offset": [1.0, -0.34, 0.0]}],
                                   out={"t": A(18.55), "anim": "melt", "ticks": 8}))
    add_ev(p, A(18.45), "particle happy_villager ~2.0 ~-2.8 ~2.0 0.25 0.2 0.25 0.05 14")
    # remove feed_demo / drop_demo leftovers cleanly
    add_ev(p, A(17.92), "particle portal ~2.0 ~-2.82 ~2 0.18 0.2 0.18 0.04 14")

    # 19.44 "Those two diamonds he paid me?": two diamonds pop out of HIS chest
    p["props"].append(diamond_prop("bait1", [2.0, -2.88, 2.05], A(19.55), "pop", 0.30, idle="bob",
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 6, "offset": [-0.25, 0.55, 0.30]},
                                         {"t": 13, "offset": [-0.42, 0.42, 0.50]}],
                                   out={"t": A(21.02), "anim": "none"}))
    p["props"].append(diamond_prop("bait2", [2.0, -2.88, 2.05], A(19.80), "pop", 0.30, idle="bob",
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 6, "offset": [0.10, 0.62, 0.30]},
                                         {"t": 13, "offset": [0.18, 0.48, 0.52]}],
                                   out={"t": A(21.02), "anim": "none"}))
    add_ev(p, A(19.5), "particle happy_villager ~2.0 ~-2.7 ~2.0 0.2 0.2 0.2 0.05 10")

    # 20.96 "Bait from his own stash." surface close-up: friend smug with two diamond props bobbing in front of him
    p["props"].append(diamond_prop("bait_s1", [0.30, 1.25, 0.35], A(20.88), "pop", 0.28, idle="bob", out={"t": A(22.42), "anim": "none"}))
    p["props"].append(diamond_prop("bait_s2", [0.62, 1.38, 0.42], A(20.93), "pop", 0.28, idle="bob", out={"t": A(22.42), "anim": "none"}))
    add_ev(p, A(20.9), give("@e[tag=friend,limit=1]", "diamond"), "!face tag:friend 0.55 4.5")
    add_ev(p, A(21.05), "!pose tag:friend CROUCHING")
    add_ev(p, A(21.20), "!pose tag:friend STANDING")
    add_ev(p, A(21.55), "!pose tag:friend CROUCHING")
    add_ev(p, A(21.70), "!pose tag:friend STANDING")
    add_ev(p, A(21.9), "particle happy_villager ~0.0 ~1.7 ~-0.55 0.35 0.25 0.25 0.05 12")

    # 22.32 "While he was bragging," surface: friend keeps bobbing, hero sneaks left toward the booth side
    add_ev(p, A(22.35), "!face tag:friend 0.1 4.8")
    add_ev(p, A(22.4), "!pose tag:friend CROUCHING")
    add_ev(p, A(22.52), "!pose tag:friend STANDING")
    add_ev(p, A(22.68), "!pose tag:friend CROUCHING")
    add_ev(p, A(22.80), "!pose tag:friend STANDING")
    add_ev(p, A(22.95), "!pose tag:friend CROUCHING")
    add_ev(p, A(23.07), "!pose tag:friend STANDING")
    act(p, A(22.25), "look", at=[0.0, 1.4, -0.75], speed=10)
    act(p, A(22.48), "walk", to=[-1.85, 0, 2.55], speed=0.72, look="keep")
    # cut to chamber at 23.25: hero appears in chamber on the tick of the cut
    add_ev(p, A(23.25), "tp @p ~-0.55 ~-4 ~4.35", "!face tag:friend 0 4")
    act(p, A(23.25), "look", at=[1.0, -2.55, 2.0], speed=16)
    # 23.28 "pointed": arm swing; 23.75 reroute hopper B to face north into MY CHEST
    act(p, A(23.36), "swing")
    add_ev(p, A(23.76), "setblock ~1 ~-4 ~2 hopper[facing=north]",
           "particle poof ~1.0 ~-3.2 ~2.0 0.22 0.22 0.22 0.02 14",
           "particle cloud ~1.0 ~-3.25 ~2.0 0.18 0.15 0.18 0.01 8")
    # 24.38 "my own chest": MY CHEST accepts the diamond
    p["props"].append(diamond_prop("swap_demo", [1.0, -2.58, 2.0], A(24.42), "pop", 0.30,
                                   keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                         {"t": 5, "offset": [0.0, 0.14, -0.48]},
                                         {"t": 10, "offset": [0.0, -0.32, -0.95]}],
                                   out={"t": A(25.32), "anim": "melt", "ticks": 8}))
    add_ev(p, A(25.0), "particle happy_villager ~1.0 ~-2.75 ~1.15 0.24 0.2 0.24 0.05 14",
           "particle portal ~1.0 ~-2.8 ~1.2 0.16 0.18 0.16 0.04 12")
    act(p, A(25.05), "look", at=[1.0, -2.5, 1.0], speed=8)

    # cameras
    cam(p, "inspect_floor", A(9.0), A(10.72), [-0.75, 0.98, 3.58], [0.48, 0.72, 2.38], [-0.40, 0.86, 3.25], [0.45, 0.62, 2.3], 58)
    cam(p, "reveal_wide", A(10.52), A(12.35), [4.60, -1.70, 7.15], [0.75, -2.62, 1.90], [4.05, -1.74, 6.55], [0.72, -2.62, 1.90], 62)
    cam(p, "hopper_close", A(12.0), A(14.55), [1.72, -1.85, 4.05], [0.05, -2.64, 2.05], [1.38, -1.80, 3.65], [0.05, -2.66, 2.05], 52)
    cam(p, "suck_close", A(14.18), A(16.10), [-1.48, -1.72, 3.75], [0.02, -2.70, 2.02], [-1.18, -1.78, 3.45], [0.02, -2.72, 2.02], 52)
    cam(p, "feed_pair", A(15.78), A(17.52), [1.95, -1.74, 5.15], [0.58, -2.48, 2.0], [1.62, -1.78, 4.72], [0.62, -2.50, 2.0], 58)
    cam(p, "chest_wide", A(17.12), A(18.42), [3.85, -1.68, 6.85], [1.30, -2.55, 1.95], [3.35, -1.74, 6.25], [1.32, -2.56, 1.95], 58)
    cam(p, "chest_close", A(18.02), A(19.62), [3.08, -1.90, 4.38], [1.92, -2.66, 2.04], [2.72, -1.95, 3.98], [1.92, -2.68, 2.04], 50)
    cam(p, "stash_diamonds", A(19.28), A(21.02), [2.96, -1.85, 4.58], [1.86, -2.64, 2.08], [2.66, -1.90, 4.18], [1.86, -2.62, 2.08], 50)
    cam(p, "friend_bait", A(20.78), A(22.48), [0.58, 1.68, 2.52], [0.0, 1.48, -0.72], [0.44, 1.62, 2.18], [0.0, 1.48, -0.72], 50)
    cam(p, "brag_sneak", A(22.22), A(23.32), [2.12, 1.86, 5.25], [-0.30, 1.32, 1.20], [1.68, 1.76, 4.72], [-0.52, 1.30, 1.48], 60)
    cam(p, "swap_hero", A(23.18), A(25.70), [3.42, -1.65, 5.80], [0.52, -2.55, 1.82], [2.92, -1.76, 5.22], [0.62, -2.55, 1.74], 60)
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
    act(p, A(26.0), "swing")  # hero gestures at the machine
    act(p, A(26.15), "look", at=[0.0, 0.4, 2.0], speed=12)
    act(p, A(26.45), "look", at=[0.0, 1.35, -0.75], speed=10)
    add_ev(p, A(25.6), "!face tag:friend 0.95 3.15")
    add_ev(p, A(25.9), "!pose tag=friend CROUCHING")
    add_ev(p, A(26.05), "!pose tag:friend STANDING")
    # Friend pulls out his own diamonds: 10 props fan around him + one in hand
    for i in range(10):
        ang = i * 0.63
        r = 0.42 + 0.10 * (i % 2)
        x = 0.0 + r * (0.85 if i % 2 else -0.55) * (i % 3) * 0.55
        y = 1.45 + 0.13 * (i % 4) + 0.06 * i
        z = -0.55 + 0.22 * (i % 2)
        p["props"].append(diamond_prop(f"own{i}", [x, y, z], A(26.72) + i, "pop", 0.26, idle="bob",
                                       out={"t": A(28.20), "anim": "none"}))
    add_ev(p, A(26.7), give("@e[tag:friend,limit=1]", "diamond"))
    add_ev(p, A(27.0), "particle happy_villager ~0.0 ~1.7 ~-0.55 0.4 0.3 0.3 0.05 16")
    add_ev(p, A(27.45), "!pose tag=friend CROUCHING")
    add_ev(p, A(27.6), "!pose tag:friend STANDING")
    p["props"].append(diamond_prop("own_hand", [0.22, 1.22, 0.18], A(26.9), "pop", 0.30, idle="bob", out={"t": A(28.2), "anim": "none"}))

    # ---------------- B. 55 diamonds pour into the hole (28.08 - 30.0) ----------------
    rng = Random(550)
    t0 = A(28.22)
    n = 55
    span = 20  # ticks to release all 55
    for i in range(n):
        rel = t0 + int(round(i * span / (n - 1)))
        dur = rng.randint(8, 11)
        sx = 0.18 + rng.uniform(-0.22, 0.22)
        sy = 1.42 + rng.uniform(-0.08, 0.10)
        sz = 0.12 + rng.uniform(-0.10, 0.10)
        tx, ty, tz = rng.uniform(-0.12, 0.12), 0.16 + rng.uniform(-0.05, 0.05), 2.0 + rng.uniform(-0.10, 0.10)
        mx = (sx + tx) / 2 + rng.uniform(-0.25, 0.35)
        my = max(sy, ty) + rng.uniform(0.45, 0.85)
        p["props"].append(diamond_prop(f"s{i}", [sx, sy, sz], rel, "pop", 0.235,
                                       keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                             {"t": dur // 2, "offset": [mx - sx, my - sy, (sz + tz) / 2 - sz]},
                                             {"t": dur, "offset": [tx - sx, ty - sy, tz - sz]}],
                                       out={"t": rel + dur + 1, "anim": "none"}))
    # portal swirls at drop hole during the pour
    for tt in (28.45, 28.75, 29.05, 29.35, 29.62, 29.85):
        add_ev(p, A(tt), "particle portal ~0 ~0.12 ~2 0.20 0.18 0.20 0.05 16",
               "particle smoke ~0 ~0.22 ~2 0.16 0.08 0.16 0.01 6")
    act(p, A(28.15), "look", at=[0.0, 0.35, 2.0], speed=14)
    # friend drops the whole stack, arms following it down
    add_ev(p, A(28.2), "!face tag:friend 0.15 3.0")
    add_ev(p, A(28.4), "!pose tag:friend CROUCHING")
    add_ev(p, A(29.15), "!pose tag:friend STANDING")
    add_ev(p, A(29.05), give("@e[tag=friend,limit=1]", "air"))
    # hero smirks at hole during hole_swallow
    act(p, A(29.7), "look", at=[0.0, 0.25, 2.0], speed=8)

    # ---------------- C. empty payout chest (30.33 - 34.21) ----------------
    # Move friend into the chamber on the cut, at HIS chest
    add_ev(p, A(30.25), "tp @e[tag=friend,limit=1] ~3.15 ~-4 ~2.72",
           "!face tag:friend 2.0 2.0", "!pose tag:friend STANDING", give("@e[tag=friend,limit=1]", "air"))
    p["props"].append(label_prop("lbl_payout", "HIS PAYOUT CHEST", [2.0, -2.05, 2.42], A(30.40), "red", 0.115, out={"t": A(34.2), "anim": "none"}))
    # opening crouch / arm gesture
    add_ev(p, A(30.42), "!pose tag=friend CROUCHING")
    add_ev(p, A(30.72), "!pose tag=friend STANDING")
    add_ev(p, A(30.5), "particle poof ~2.0 ~-2.95 ~2.35 0.12 0.10 0.12 0.01 5")
    # "He checked it twice" (32.14 - 33.32): friend leans in and opens it again
    add_ev(p, A(32.3), "!pose tag=friend CROUCHING")
    add_ev(p, A(32.62), "!pose tag=friend STANDING")
    add_ev(p, A(32.52), "!face tag:friend 2.0 2.0")
    add_ev(p, A(32.95), "!pose tag=friend CROUCHING")
    add_ev(p, A(33.25), "!pose tag=friend STANDING")
    # Move friend back to the booth, hero into chamber for MY CHEST (cut at 34.21)
    add_ev(p, A(34.15), "tp @e[tag=friend,limit=1] ~0.0 ~0 ~-0.75", "!face tag:friend 0.5 4.5",
           "tp @p ~1.88 ~-4 ~3.48")
    act(p, A(34.16), "look", at=[1.0, -2.55, 1.0], speed=16)
    act(p, A(34.38), "swing")
    act(p, A(34.5), "sneak", on=True)
    act(p, A(34.68), "sneak", on=False)
    p["props"].append(label_prop("lbl_my2", "MY CHEST", [1.0, -2.0, 1.28], A(34.26), "aqua", 0.14, out={"t": A(35.4), "anim": "none"}))
    # sparkle burst from MY chest
    add_ev(p, A(34.45), "particle happy_villager ~1.0 ~-2.75 ~1.2 0.3 0.25 0.3 0.05 20",
           "particle portal ~1.0 ~-2.8 ~1.2 0.25 0.2 0.25 0.05 18",
           "particle end_rod ~1.0 ~-2.55 ~1.25 0.35 0.3 0.35 0.08 18")
    add_ev(p, A(34.85), "particle happy_villager ~1.0 ~-2.7 ~1.2 0.3 0.25 0.3 0.05 18")
    # a handful of preview diamonds rise from MY chest
    for i in range(8):
        ang = i * 0.785
        rr = 0.18 + 0.06 * i
        dx, dz = rr * 0.7 * (1 if i % 2 else -1), rr * 0.35
        p["props"].append(diamond_prop(f"myb{i}", [1.0 + dx * 0.5, -2.62, 1.15 + dz * 0.5], A(34.55) + i, "pop", 0.26, idle="bob",
                                       keys=[{"t": 0, "offset": [0.0, 0.0, 0.0]},
                                             {"t": 8, "offset": [dx, 0.55 + 0.1 * (i % 3), dz]}],
                                       out={"t": A(35.36), "anim": "none"}))

    # ---------------- D. diamond wall of 55 (35.35 - 37.71) ----------------
    # teleport hero back to the surface just before the cut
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
    # 55 diamonds: 11 columns x 5 rows in front of the booth, popping in fast on "Fifty-five diamonds"
    wall_t0 = A(35.35)
    for idx in range(55):
        row, col = divmod(idx, 11)
        x = 0.62 + (col - 5) * 0.32
        y = 1.86 + (4 - row) * 0.345
        z = 1.55 + 0.02 * ((idx * 7) % 5 - 2)
        p["props"].append(diamond_prop(f"win{idx}", [x, y, z], wall_t0 + (idx * 17) // 55, "pop", 0.215,
                                       glint=True, idle="bob", out={"t": A(37.60), "anim": "none"}))
    add_ev(p, A(35.12), "particle happy_villager ~0.6 ~2.4 ~1.6 1.2 0.7 0.2 0.05 30")
    add_ev(p, A(36.7), "particle happy_villager ~0.95 ~1.5 ~3.1 0.4 0.3 0.3 0.05 18")

    # ---------------- E. "The machine doubled my diamonds after all." (37.71 - 39.75) ----------------
    # friend slumps behind counter, hero shrugs with a diamond
    add_ev(p, A(37.72), "!face tag:friend 0.95 4.8", give("@p", "diamond"))
    add_ev(p, A(37.98), "!pose tag:friend CROUCHING")
    add_ev(p, A(38.35), "!pose tag:friend STANDING")
    act(p, A(37.75), "look", at=[0.25, 1.35, 6.5], speed=10)  # hero faces camera-ish
    act(p, A(37.78), "sneak", on=False)
    act(p, A(38.15), "sneak", on=True)
    act(p, A(38.23), "sneak", on=False)
    act(p, A(38.62), "swing")
    add_ev(p, A(38.4), "particle happy_villager ~0.95 ~1.4 ~3.0 0.35 0.25 0.25 0.05 14")
    add_ev(p, A(38.8), "particle happy_villager ~0.0 ~1.4 ~-0.4 0.25 0.2 0.25 0.05 8")

    # ---------------- F. role swap + final prompt (39.75 - 43.6) ----------------
    # at the cut: hero is now behind the counter (new owner), friend is the customer in front
    add_ev(p, A(39.74), "tp @p ~0.0 ~0 ~-0.75", give("@p", "diamond"),
           "tp @e[tag=friend,limit=1] ~-1.25 ~0 ~2.35",
           "!face tag=friend 0.4 6.0", "!pose tag:friend STANDING", give("@e[tag=friend,limit=1]", "air"))
    act(p, A(39.76), "look", at=[0.35, 1.75, 6.5], speed=14)
    add_ev(p, A(40.6), "!pose tag=friend CROUCHING")
    add_ev(p, A(40.85), "!pose tag:friend STANDING")
    act(p, A(40.72), "sneak", on=True)
    act(p, A(40.82), "sneak", on=False)
    act(p, A(41.15), "sneak", on=True)
    act(p, A(41.25), "sneak", on=False)
    act(p, A(41.68), "jump")
    act(p, A(42.12), "jump")
    act(p, A(42.55), "swing")
    add_ev(p, A(41.5), "particle happy_villager ~0.0 ~1.55 ~-0.3 0.4 0.3 0.3 0.05 16")
    add_ev(p, A(42.2), "particle happy_villager ~0.0 ~1.6 ~-0.3 0.4 0.3 0.3 0.05 16")
    act(p, A(40.0), "sneak", on=False)

    # cameras (local = abs - 25.4)
    cam(p, "ask", A(25.30), A(26.72), [1.88, 1.72, 5.10], [0.35, 1.35, 1.00], [1.58, 1.66, 4.62], [0.35, 1.35, 1.00], 56)
    cam(p, "own_stack", A(26.55), A(28.14), [0.66, 1.76, 3.42], [0.0, 1.55, -0.35], [0.52, 1.67, 2.95], [0.0, 1.55, -0.35], 50)
    cam(p, "pour55", A(27.98), A(29.70), [2.50, 1.95, 5.55], [0.10, 1.10, 1.55], [2.02, 1.80, 4.92], [0.05, 0.92, 1.65], 58)
    cam(p, "hole_swallow", A(29.54), A(30.40), [0.96, 1.06, 3.82], [0.05, 0.40, 2.00], [0.70, 0.96, 3.46], [0.05, 0.32, 2.00], 52)
    cam(p, "open_payout", A(30.18), A(31.52), [4.72, -1.66, 5.42], [2.10, -2.50, 2.05], [4.22, -1.76, 4.92], [2.10, -2.50, 2.05], 56)
    cam(p, "empty_chest", A(31.30), A(34.42), [3.06, -2.00, 4.16], [2.00, -2.78, 2.05], [2.78, -2.06, 3.78], [2.00, -2.78, 2.05], 48)
    cam(p, "check_twice", A(32.02), A(33.44), [4.02, -1.90, 4.32], [2.78, -2.55, 2.50], [3.60, -1.96, 4.00], [2.78, -2.55, 2.50], 48)
    cam(p, "open_my_chest", A(34.08), A(35.44), [2.82, -1.76, 5.22], [1.06, -2.55, 1.62], [2.44, -1.82, 4.76], [1.06, -2.55, 1.62], 54)
    cam(p, "diamond_wall", A(35.20), A(37.82), [1.36, 2.05, 7.20], [0.55, 1.65, 2.30], [1.00, 2.26, 7.85], [0.55, 1.55, 2.40], 64)
    cam(p, "double_joke", A(37.62), A(39.80), [1.72, 1.72, 5.06], [0.30, 1.44, 1.00], [1.36, 1.68, 4.56], [0.30, 1.44, 1.00], 56)
    cam(p, "final_two", A(39.68), A(43.62), [1.25, 1.68, 5.25], [0.00, 1.55, 1.00], [0.76, 1.62, 4.50], [0.00, 1.55, 1.00], 56)
    return p


def save(p):
    out = PLANS / f"{p['name']}.json"
    out.write_text(json.dumps(p, indent=2))
    print(f"WROTE {out.name} len={p['length']} props={len(p['props'])} cams={len(p['cameras'])} events={len(p['events'])}")


if __name__ == "__main__":
    for fn in (build_hook, build_under, build_test):
        save(fn())
