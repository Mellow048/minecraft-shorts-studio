#!/usr/bin/env python3
"""Generates the 4 clean, unobstructed Bridge-V2 Java filming plans:
  plans/b1_toll.json, plans/b2_boat.json, plans/b3_sales.json, plans/b4_end.json
All share identical geography, consistent custom skins, unobstructed cameras,
flying diamond/deed transfer props, and keep the chest far from both actors.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLANS = ROOT / "plans"
PLANS.mkdir(exist_ok=True)


def init_plan(name, hero_pos, hero_face, length, people_list, looks_people):
    setup = [
        "time set 1500",
        "weather clear",
        "gamerule do_weather_cycle false",
        "gamerule random_tick_speed 0",
        "gamerule mob_griefing false",
    ]
    return {
        "name": name,
        "length": length,
        "stage": {"type": "flat"},
        "player": {"pos": list(hero_pos), "face": list(hero_face), "protect": True},
        "looks": {
            "skin": "../skins/hero.png",
            "model": "wide",
            "people": {pid: f"../skins/{skin}.png" for pid, skin in looks_people.items()},
        },
        "setup": setup,
        "people": people_list,
        "events": [],
        "actions": [],
        "props": [],
        "cameras": [],
        "export": {"width": 720, "height": 1280, "fps": 60, "timeOfDay": 1500},
    }


def add_fill(s, x1, y1, z1, x2, y2, z2, b):
    s.append(f"fill ~{x1} ~{y1} ~{z1} ~{x2} ~{y2} ~{z2} {b}")


def add_put(s, x, y, z, b):
    s.append(f"setblock ~{x} ~{y} ~{z} {b}")


def give(who, what):
    return f"item replace entity {who} weapon.mainhand with {what}"


def world_town_and_bridge(s, with_bridge=True, with_chop_tree=False):
    # Ground & river
    add_fill(s, -27, -1, -24, 27, -1, 25, "grass_block")
    add_fill(s, -26, -2, -4, 26, -2, 4, "sand")
    add_fill(s, -26, -1, -4, 26, -1, 4, "water")
    # Paths (consistent village + home layout)
    add_fill(s, -18, -1, -8, 18, -1, -7, "dirt_path")
    add_fill(s, -18, -1, 8, 18, -1, 9, "dirt_path")
    add_fill(s, -1, -1, -21, 1, -1, -5, "cobblestone")
    add_fill(s, -1, -1, 5, 1, -1, 16, "cobblestone")
    # Ferry dock (east side, home bank z=+4..+11 + village bank z=-6..-4)
    add_fill(s, 2, -1, 4, 5, -1, 11, "oak_planks")
    add_fill(s, 2, -1, -6, 5, -1, -4, "oak_planks")
    add_put(s, 5, 0, 6, "crafting_table")
    # Chest FAR away on west side of bridge (never near actors or ferry dock!)
    add_put(s, -4, 0, 6, "chest[facing=south]")
    # Sugar cane lining shores
    for x in (-12, -9, -6, 8, 11, 14):
        add_put(s, x, 0, 5, "sugar_cane")
        add_put(s, x, 0, -5, "sugar_cane")
    # Cozy home house (+Z bank) + lived-in village houses (-Z bank)
    houses = [
        (0, 15, "oak", "dark_oak_planks"),        # Hero's home!
        (-8, -13, "spruce", "bricks"),
        (8, -13, "birch", "deepslate_tiles"),
        (0, -16, "oak", "bricks"),
        (-16, -10, "birch", "dark_oak_planks"),
        (16, -10, "spruce", "deepslate_tiles"),
        (-11, 15, "spruce", "bricks"),
        (11, 15, "birch", "dark_oak_planks"),
    ]
    for x, z, wood, roof in houses:
        add_fill(s, x - 3, 0, z - 2, x + 3, 3, z + 2, f"{wood}_planks")
        for dx in (-3, 3):
            for dz in (-2, 2):
                add_fill(s, x + dx, 0, z + dz, x + dx, 3, z + dz, "spruce_log")
        for dz in (-2, 2):
            add_put(s, x - 2, 1, z + dz, "glass")
            add_put(s, x + 2, 1, z + dz, "glass")
            add_put(s, x, 0, z + dz, "oak_door[half=lower]")
            add_put(s, x, 1, z + dz, "oak_door[half=upper]")
            add_put(s, x, 2, z + dz, "glowstone")
        for h in range(3):
            add_fill(s, x - 4 + h, 4 + h, z - 3, x + 4 - h, 4 + h, z + 3, roof)
        add_fill(s, x + 2, 4, z, x + 2, 7, z, "bricks")
        add_put(s, x + 2, 8, z, "campfire")
    # Background trees & flowers (kept off camera lines!)
    for tx, tz in [(-12, -8), (12, -8), (-13, 10), (14, 10)]:
        add_fill(s, tx, 0, tz, tx, 4, tz, "oak_log")
        add_fill(s, tx - 2, 3, tz - 2, tx + 2, 4, tz + 2, "oak_leaves[persistent=true]")
        add_fill(s, tx - 1, 5, tz - 1, tx + 1, 5, tz + 1, "oak_leaves[persistent=true]")
        add_put(s, tx + 1, 0, tz, "poppy")
        add_put(s, tx - 1, 0, tz, "dandelion")
    # Village market stalls + villagers on -Z shore
    for sx in (-6, 6):
        add_fill(s, sx - 1, 0, -6, sx + 1, 0, -6, "spruce_planks")
        add_put(s, sx - 1, 1, -6, "barrel")
        add_put(s, sx + 1, 1, -6, "lantern")
    for vx, vz in [(-5, -9), (5, -9), (-3, -11), (4, -10)]:
        s.append(f'summon villager ~{vx} ~0 ~{vz} {{PersistenceRequired:1b}}')
    # Streetlights along home dock
    add_fill(s, 5, 0, 10, 5, 2, 10, "oak_fence")
    add_put(s, 5, 3, 10, "lantern")
    if with_chop_tree:
        add_fill(s, 9, 0, 6, 9, 4, 6, "oak_log")
        add_fill(s, 7, 3, 4, 11, 4, 8, "oak_leaves[persistent=true]")
        add_fill(s, 8, 5, 5, 10, 5, 7, "oak_leaves[persistent=true]")
    if with_bridge:
        add_fill(s, -1, -1, -5, 1, -1, 5, "oak_planks")
        for bx in (-1, 1):
            add_fill(s, bx, 0, -4, bx, 0, 4, "oak_fence")
            for bz in (-4, 4):
                add_fill(s, bx, 0, bz, bx, 2, bz, "stripped_oak_log")
                add_put(s, bx, 3, bz, "lantern")
        add_put(s, 0, 0, 1, "oak_fence_gate[facing=south,open=false]")


def add_cam(p, name, t0, t1, pos0, look0, pos1=None, look1=None, fov=68):
    assert 0 <= t0 < t1 <= p["length"], (p["name"], name, t0, t1, p["length"])
    p["cameras"].append({
        "name": name,
        "from": t0,
        "to": t1,
        "keys": [
            {"t": t0, "pos": list(pos0), "look": list(look0), "fov": fov},
            {"t": t1, "pos": list(pos1 or pos0), "look": list(look1 or look0), "fov": fov},
        ],
    })


def add_ev(p, t, *cmds):
    p["events"].append({"t": t, "cmd": list(cmds)})


def add_diamond_arc(p, pid, t0, dur, a, b, size=0.42, item="diamond"):
    mid = [(a[0] + b[0]) / 2, max(a[1], b[1]) + 0.45, (a[2] + b[2]) / 2]
    p["props"].append({
        "id": pid, "item": item, "bright": True, "size": size,
        "at": list(a),
        "in": {"t": t0, "anim": "none"},
        "out": {"t": t0 + dur + 1, "anim": "none"},
        "keys": [
            {"t": 0, "offset": [0, 0, 0]},
            {"t": dur // 2, "offset": [mid[0] - a[0], mid[1] - a[1], mid[2] - a[2]]},
            {"t": dur, "offset": [b[0] - a[0], b[1] - a[1], b[2] - a[2]]},
        ],
    })


def bob_cmd(p, tag, t0, n=2, step=6):
    for i in range(n):
        add_ev(p, t0 + i * step * 2, f"!pose tag:{tag} CROUCHING")
        add_ev(p, t0 + i * step * 2 + step, f"!pose tag:{tag} STANDING")


def save(p):
    out = PLANS / f"{p['name']}.json"
    out.write_text(json.dumps(p, indent=2))
    print(f"WROTE {out} (len={p['length']}, cams={len(p['cameras'])})")


# ------------------------------------------------------------------ 1. b1_toll (0-6.66s)
def build_b1():
    people = [{"id": "owner", "at": [0.0, 0.0, 1.8], "yaw": 0, "skin": True}]
    p = init_plan("b1_toll", [0.0, 0.0, 3.6], [0.0, 1.4, 1.8], 190, people, {"owner": "owner"})
    world_town_and_bridge(p["setup"], with_bridge=True, with_chop_tree=True)
    p["setup"].append(give("@p", "diamond"))
    p["props"].append({
        "id": "sign_toll", "text": "TOLL: 1 DIAMOND", "color": "gold", "bold": True, "size": 0.28,
        "at": [0.0, 3.65, 4.0], "in": {"t": 0, "anim": "none"},
    })
    # Mid-payment right from t=0..28!
    add_ev(p, 2, "!walkmob tag:owner 0 2.0 0.08")
    bob_cmd(p, "owner", 4, n=1, step=4)
    p["actions"].append({"t": 0, "do": "look", "at": [0.0, 1.5, 1.8], "speed": 10})
    p["actions"].append({"t": 8, "do": "swing"})
    add_diamond_arc(p, "pay1", 8, 12, [0.0, 1.35, 3.25], [0.0, 1.35, 2.05], size=0.45)
    add_ev(p, 20, give("@p", "air"), give("@e[tag=owner,limit=1]", "diamond"),
           "particle happy_villager ~0 ~1.4 ~2.0 0.25 0.25 0.25 0.05 8")
    bob_cmd(p, "owner", 21, n=1, step=4)
    add_ev(p, 26, "setblock ~0 ~0 ~1 oak_fence_gate[facing=south,open=true]", "!walkmob tag:owner -0.7 0.2 0.14")
    p["actions"].append({"t": 30, "do": "walk", "to": [0.0, 0.0, 10.2], "speed": 0.9})
    # Hero comes back out of the house, owner slams gate shut!
    add_ev(p, 90, "setblock ~0 ~0 ~1 oak_fence_gate[facing=south,open=false]",
           "!walkmob tag:owner 0.0 1.8 0.18", give("@e[tag=owner,limit=1]", "diamond"))
    p["actions"].append({"t": 92, "do": "sprint", "to": [0.0, 0.0, 3.5], "speed": 1.0})
    p["actions"].append({"t": 118, "do": "look", "at": [0.0, 1.5, 1.8], "speed": 12})
    bob_cmd(p, "owner", 116, n=3, step=6)
    p["actions"].append({"t": 126, "do": "swing"})  # empty hand!
    p["actions"].append({"t": 134, "do": "look", "at": [-3.0, 1.5, 2.5], "speed": 14})
    p["actions"].append({"t": 144, "do": "look", "at": [3.0, 1.5, 2.5], "speed": 14})
    p["actions"].append({"t": 154, "do": "look", "at": [0.0, 1.5, 1.8], "speed": 12})
    # Unobstructed side 3/4 cameras (clear of gate pillars AND tree canopy!)
    add_cam(p, "open_pay", 0, 38, [5.4, 1.75, 1.5], [0.0, 1.3, 2.6], [4.7, 1.65, 1.6], [0.0, 1.25, 2.6], fov=66)
    add_cam(p, "bridge_wide", 36, 94, [-8.0, 6.4, 10.6], [0.6, 1.2, -1.2], [-4.8, 4.8, 3.6], [0.8, 1.1, -2.0], fov=74)
    add_cam(p, "pay_again", 110, 174, [-5.4, 1.75, 1.5], [0.0, 1.3, 2.6], [-4.7, 1.65, 1.6], [0.0, 1.25, 2.6], fov=66)
    save(p)


# ------------------------------------------------------------------ 2. b2_boat (6.66-17.55s)
def build_b2():
    people = [
        {"id": "owner", "at": [0.0, 0.0, 1.8], "yaw": 0, "skin": True},
        {"id": "girl", "at": [3.5, 0.0, -5.2], "yaw": 0, "model": "slim", "skin": True},
    ]
    looks = {"owner": "owner", "girl": "girl"}
    for i in range(5):
        people.append({"id": f"wait{i}", "at": [3.6, 0.0, 6.6 + i * 1.15], "yaw": 180, "skin": True})
        looks[f"wait{i}"] = f"town{i}"
    p = init_plan("b2_boat", [7.4, 0.0, 6.0], [9.0, 1.2, 6.0], 300, people, looks)
    world_town_and_bridge(p["setup"], with_bridge=True, with_chop_tree=True)
    p["setup"].append(give("@p", "iron_axe"))
    p["setup"].append('summon oak_boat ~3.5 ~-0.5 ~3.6 {Tags:["ferry"],Rotation:[180f,0f]}')
    # 1. Chop oak tree
    p["actions"].append({"t": 0, "do": "look", "at": [9.0, 1.2, 6.0], "speed": 10})
    for t in (4, 12, 20):
        p["actions"].append({"t": t, "do": "swing"})
    add_ev(p, 14, "setblock ~9 ~1 ~6 air destroy")
    add_ev(p, 24, "setblock ~9 ~0 ~6 air destroy")
    # 2. Move to crafting table & receive oak_boat in hand!
    p["actions"].append({"t": 28, "do": "walk", "to": [5.2, 0.0, 4.9], "speed": 1.0})
    p["actions"].append({"t": 44, "do": "look", "at": [5.0, 0.9, 6.0], "speed": 12})
    p["actions"].append({"t": 48, "do": "swing"})
    add_ev(p, 52, give("@p", "oak_boat"))
    # 3. Board real boat & sail past owner (head tracks boat!) to village dock
    add_ev(p, 64, "ride @p mount @e[tag=ferry,limit=1]", give("@p", "air"))
    add_ev(p, 68, "!path tag:ferry 50 3.5 -0.45 3.6 3.5 -0.45 0.0 3.5 -0.45 -4.0")
    add_ev(p, 72, "!face tag:owner 3.5 3.0")
    add_ev(p, 88, "!face tag:owner 3.5 0.0")
    add_ev(p, 108, "!face tag:owner 3.5 -4.0")
    # 4. Girl asks fare on village dock -> hero nods & invites -> girl boards AFTER invitation -> ride together!
    add_ev(p, 126, "!walkmob tag:girl 3.5 -4.9 0.08")
    bob_cmd(p, "girl", 132, n=3, step=6)
    p["actions"].append({"t": 128, "do": "look", "at": [3.5, 1.4, -4.9], "speed": 10})
    p["actions"].append({"t": 170, "do": "look", "at": [3.5, 0.7, -3.5], "speed": 12})  # nod to free seat
    p["actions"].append({"t": 174, "do": "swing"})
    p["actions"].append({"t": 178, "do": "look", "at": [3.5, 1.4, -4.9], "speed": 12})
    add_ev(p, 184, "ride @e[tag=girl,limit=1] mount @e[tag=ferry,limit=1]",
           "particle happy_villager ~3.5 ~1.2 ~-4.2 0.3 0.3 0.3 0.05 8")
    add_ev(p, 190, "!path tag:ferry 42 3.5 -0.45 -4.0 3.5 -0.45 -0.5 3.5 -0.45 3.2")
    # 5. Owner looks from empty bridge road to the busy queue!
    add_ev(p, 248, "!face tag:owner 3.6 7.5")
    add_ev(p, 274, "!face tag:owner 0.0 -6.0")
    # Cameras
    add_cam(p, "chop_tree", 0, 32, [6.2, 1.75, 9.2], [8.8, 1.35, 6.0], [6.6, 1.65, 8.7], [8.8, 1.25, 6.0], fov=64)
    add_cam(p, "craft_boat", 32, 64, [8.6, 1.95, 9.2], [5.2, 1.35, 5.4], [7.9, 1.85, 8.4], [5.2, 1.3, 5.5], fov=68)
    add_cam(p, "sail_past", 64, 122, [9.8, 2.8, 3.8], [2.2, 0.9, 3.2], [9.8, 2.6, -4.0], [2.2, 0.9, -4.0], fov=74)
    add_cam(p, "girl_ask", 124, 168, [7.4, 1.85, -3.0], [3.5, 1.15, -4.4], [6.7, 1.75, -3.3], [3.5, 1.15, -4.4], fov=66)
    add_cam(p, "girl_board", 168, 228, [8.0, 2.0, -3.2], [3.5, 0.95, -4.0], [8.0, 2.0, 2.8], [3.5, 0.95, 2.6], fov=70)
    add_cam(p, "village_queue", 228, 268, [6.9, 4.4, 2.6], [3.6, 1.0, 7.8], [6.3, 3.9, 3.8], [3.6, 1.0, 7.8], fov=74)
    add_cam(p, "empty_bridge", 256, 298, [-5.0, 3.3, -2.5], [1.2, 1.1, 3.8], [-4.2, 2.9, -1.4], [1.4, 1.1, 4.0], fov=74)
    save(p)


# ------------------------------------------------------------------ 3. b3_sales (17.55-34.52s)
def build_b3():
    people = [{"id": "owner", "at": [1.8, 0.0, 5.2], "yaw": -90, "skin": True}]
    looks = {"owner": "owner"}
    for i in range(5):
        people.append({"id": f"wait{i}", "at": [4.6, 0.0, 7.2 + i * 1.15], "yaw": 180, "skin": True})
        looks[f"wait{i}"] = f"town{i}"
    p = init_plan("b3_sales", [4.2, 0.0, 5.2], [1.8, 1.4, 5.2], 340, people, looks)
    world_town_and_bridge(p["setup"], with_bridge=True, with_chop_tree=True)
    p["setup"].extend([
        give("@e[tag=owner,limit=1]", "diamond"),
        give("@p", "oak_boat"),
        'summon oak_boat ~3.2 ~-0.5 ~3.2 {Tags:["sale1"]}',
    ])
    # Ownership sign above bridge entrance (sized to fit cleanly inside 9:16 frame!)
    p["props"].extend([
        {"id": "sign_before", "text": "TOLL: 1 DIAMOND", "color": "gold", "bold": True, "size": 0.28,
         "at": [0.0, 3.65, 4.0], "in": {"t": 0, "anim": "none"}, "out": {"t": 308, "anim": "none"}},
        {"id": "sign_after", "text": "OWNER: HERO", "color": "green", "bold": True, "size": 0.30,
         "at": [0.0, 3.65, 4.0], "in": {"t": 308, "anim": "pop"}},
        {"id": "offer_x5_a", "item": "diamond", "bright": True, "size": 0.36,
         "at": [2.75, 1.48, 5.2], "in": {"t": 4, "anim": "pop"}, "out": {"t": 34, "anim": "none"}},
        {"id": "offer_x5_b", "item": "diamond", "bright": True, "size": 0.36,
         "at": [3.02, 1.62, 5.1], "in": {"t": 8, "anim": "pop"}, "out": {"t": 34, "anim": "none"}},
        {"id": "offer_x5_c", "item": "diamond", "bright": True, "size": 0.36,
         "at": [2.48, 1.62, 5.1], "in": {"t": 12, "anim": "pop"}, "out": {"t": 34, "anim": "none"}},
    ])
    # Sale 1 offer + hero nod + 5-diamond transfer
    add_ev(p, 4, "!walkmob tag:owner 2.6 5.2 0.08")
    bob_cmd(p, "owner", 8, n=2, step=5)
    p["actions"].append({"t": 0, "do": "look", "at": [2.2, 1.45, 5.2], "speed": 10})
    p["actions"].append({"t": 28, "do": "look", "at": [2.2, 0.9, 5.2], "speed": 12})
    p["actions"].append({"t": 32, "do": "swing"})
    p["actions"].append({"t": 36, "do": "look", "at": [2.2, 1.45, 5.2], "speed": 12})
    add_diamond_arc(p, "sale1_pay", 34, 14, [2.6, 1.4, 5.2], [4.0, 1.4, 5.2], size=0.45)
    add_ev(p, 48, give("@p", "diamond"), "particle happy_villager ~4.1 ~1.4 ~5.2 0.25 0.25 0.25 0.05 8")
    # Owner switches to iron axe & smashes boat #1 on contact!
    add_ev(p, 58, give("@e[tag=owner,limit=1]", "iron_axe"), "!walkmob tag:owner 3.2 4.3 0.14")
    p["props"].append({
        "id": "axe_swing1", "item": "iron_axe", "bright": True, "size": 0.65,
        "at": [3.2, 1.7, 4.0], "in": {"t": 72, "anim": "none"}, "out": {"t": 84, "anim": "none"},
        "keys": [{"t": 0, "rot": [-30, 0, 0], "offset": [0, 0.2, 0.2]},
                 {"t": 8, "rot": [65, 0, 0], "offset": [0, -0.7, -0.5]}],
    })
    add_ev(p, 80, "kill @e[tag=sale1]", 'particle block{block_state:"oak_planks"} ~3.2 ~0.3 ~3.2 0.4 0.2 0.4 0.1 45')
    # Owner turns toward bridge, jumps for joy & crouches twice!
    add_ev(p, 96, "!walkmob tag:owner 2.2 5.0 0.12", "!face tag:owner 0.0 1.5")
    add_ev(p, 102, "data merge entity @e[tag=owner,limit=1] {Motion:[0.0d,0.42d,0.0d]}")
    bob_cmd(p, "owner", 112, n=2, step=5)
    # Boat #2 drops/splashes onto water -> owner stops celebrating & stares!
    add_ev(p, 134, 'summon oak_boat ~3.2 ~0.6 ~3.2 {Tags:["sale2"]}', give("@p", "oak_boat"))
    add_ev(p, 140, "particle splash ~3.2 ~0.0 ~3.2 0.6 0.2 0.6 0.1 30", "!face tag:owner 3.2 3.2")
    # Sale 2 + opposite-angle smash
    add_ev(p, 166, give("@e[tag=owner,limit=1]", "diamond"))
    add_diamond_arc(p, "sale2_pay", 170, 12, [2.4, 1.4, 5.0], [4.0, 1.4, 5.2], size=0.45)
    add_ev(p, 184, give("@e[tag=owner,limit=1]", "iron_axe"), "!walkmob tag:owner 3.2 4.3 0.14")
    add_ev(p, 195, "kill @e[tag=sale2]", 'particle block{block_state:"oak_planks"} ~3.2 ~0.3 ~3.2 0.4 0.2 0.4 0.1 45')
    # Sale 3 while queue stays at free ferry
    add_ev(p, 206, "!walkmob tag:owner 2.4 5.2 0.14", give("@e[tag=owner,limit=1]", "diamond"),
           'summon oak_boat ~3.2 ~-0.5 ~3.2 {Tags:["sale3"]}')
    add_diamond_arc(p, "sale3_pay", 214, 12, [2.4, 1.4, 5.2], [4.0, 1.4, 5.2], size=0.45)
    add_ev(p, 228, give("@e[tag=owner,limit=1]", "air"))
    # Empty chest beat (completely away from dock at x=-4, z=6!)
    add_ev(p, 244, "tp @e[tag=owner,limit=1] ~-2.8 ~0 ~6.0", "!face tag:owner -4 6", give("@e[tag=owner,limit=1]", "air"))
    bob_cmd(p, "owner", 252, n=1, step=12)
    # Buy bridge beat: BOTH players clear of chest at (0..2, 0, 5)!
    add_ev(p, 276, "tp @e[tag=owner,limit=1] ~0.2 ~0 ~5.2", "!face tag:owner 2.2 5.2",
           "tp @p ~2.2 ~0 ~5.2", give("@p", "diamond"))
    p["actions"].append({"t": 278, "do": "look", "at": [0.2, 1.45, 5.2], "speed": 12})
    p["actions"].append({"t": 284, "do": "swing"})
    add_diamond_arc(p, "buy_pay", 286, 12, [2.1, 1.4, 5.2], [0.4, 1.4, 5.2], size=0.45)
    bob_cmd(p, "owner", 296, n=1, step=5)
    add_diamond_arc(p, "deed_fly", 302, 12, [0.4, 1.4, 5.2], [2.1, 1.4, 5.2], size=0.45, item="paper")
    add_ev(p, 308, give("@p", "paper"), give("@e[tag=owner,limit=1]", "diamond"),
           "particle happy_villager ~0 ~4.0 ~4.0 0.6 0.4 0.4 0.05 14")
    # Cameras (every single angle clear of chest/posts!)
    add_cam(p, "sale1_offer", 0, 56, [3.4, 1.9, 9.0], [3.2, 1.25, 5.0], [3.3, 1.8, 8.2], [3.2, 1.2, 5.0], fov=66)
    add_cam(p, "sale1_smash", 56, 96, [6.6, 1.75, 1.4], [3.2, 0.85, 3.6], [6.0, 1.55, 1.8], [3.2, 0.8, 3.6], fov=68)
    add_cam(p, "owner_joy", 96, 132, [2.0, 1.95, 1.4], [2.2, 1.3, 5.0], [2.2, 1.85, 2.2], [2.2, 1.3, 5.0], fov=68)
    add_cam(p, "boat2_splash", 132, 166, [6.4, 1.85, 2.2], [3.0, 0.8, 3.8], [6.0, 1.75, 2.6], [3.0, 0.8, 3.6], fov=68)
    add_cam(p, "sale2_smash", 166, 206, [0.8, 1.9, 1.4], [3.2, 0.9, 4.2], [1.1, 1.75, 1.8], [3.2, 0.85, 4.0], fov=70)
    add_cam(p, "sale3_queue", 206, 244, [5.8, 3.4, 0.8], [3.8, 1.1, 6.2], [5.4, 3.0, 1.6], [3.8, 1.1, 6.2], fov=74)
    add_cam(p, "empty_chest", 244, 276, [-6.8, 2.0, 9.0], [-3.6, 0.9, 6.0], [-6.2, 1.8, 8.2], [-3.6, 0.9, 6.0], fov=64)
    add_cam(p, "buy_bridge", 276, 336, [1.2, 2.2, 10.6], [1.0, 2.15, 4.8], [1.2, 2.1, 9.8], [1.0, 2.1, 4.8], fov=74)
    save(p)


# ------------------------------------------------------------------ 4. b4_end (34.52-42.08s — RIVER STAYS 100% OPEN!)
def build_b4():
    people = [{"id": "owner", "at": [2.2, 0.0, 5.8], "yaw": 135, "skin": True}]
    p = init_plan("b4_end", [0.0, 0.0, 5.0], [0.0, 0.6, 1.0], 205, people, {"owner": "owner"})
    world_town_and_bridge(p["setup"], with_bridge=True, with_chop_tree=False)
    p["setup"].append(give("@p", "iron_axe"))
    p["props"].append({
        "id": "sign_sold", "text": "OWNER: HERO", "color": "green", "bold": True, "size": 0.30,
        "at": [0.0, 3.65, 4.0], "in": {"t": 0, "anim": "none"}, "out": {"t": 24, "anim": "none"},
    })
    # Hero tears down bridge completely (t=4..28) -> river stays 100% OPEN forever!
    for t in (4, 12, 20):
        p["actions"].append({"t": t, "do": "swing"})
    for i in range(9):
        z = 4 - i
        add_ev(p, 4 + i * 3,
               f"fill ~-1 ~-1 ~{z} ~1 ~3 ~{z} air destroy",
               f"fill ~-1 ~-1 ~{z} ~1 ~-1 ~{z} water")
    # Owner laughs, jumps & gestures across the wide open water gap!
    add_ev(p, 36, "data merge entity @e[tag=owner,limit=1] {Motion:[0.0d,0.42d,0.0d]}", "!face tag:owner 0 5")
    bob_cmd(p, "owner", 46, n=2, step=5)
    add_ev(p, 62, "!face tag:owner 0 -6", "data merge entity @e[tag=owner,limit=1] {Motion:[0.0d,0.34d,0.0d]}")
    # Hero shows 5 saved planks at crafting table & crafts boat
    p["actions"].append({"t": 72, "do": "walk", "to": [4.6, 0.0, 5.1], "speed": 1.0})
    add_ev(p, 82, give("@p", "oak_planks"))
    p["actions"].append({"t": 88, "do": "look", "at": [5.0, 1.0, 6.0], "speed": 12})
    p["actions"].append({"t": 96, "do": "swing"})
    p["actions"].append({"t": 106, "do": "swing"})
    add_ev(p, 112, give("@p", "oak_boat"))
    # Launch real boat -> stranded owner requests ride -> boards rear seat -> BOTH tracked toward home!
    add_ev(p, 124, 'summon oak_boat ~3.5 ~-0.5 ~3.4 {Tags:["final"],Rotation:[180f,0f]}', give("@p", "air"))
    add_ev(p, 128, "ride @p mount @e[tag=final,limit=1]", "!walkmob tag:owner 3.5 4.6 0.14")
    bob_cmd(p, "owner", 134, n=1, step=5)
    add_ev(p, 142, "ride @e[tag=owner,limit=1] mount @e[tag=final,limit=1]",
           "particle happy_villager ~3.5 ~1.2 ~3.4 0.3 0.3 0.3 0.05 8")
    add_ev(p, 146, "!path tag:final 50 3.5 -0.45 3.4 3.5 -0.45 -0.4 3.5 -0.45 -4.0")
    # Cameras
    add_cam(p, "demolish_span", 0, 34, [4.8, 4.2, 8.8], [0.0, 0.5, 1.0], [4.2, 3.6, 6.8], [0.0, 0.4, 0.6], fov=74)
    add_cam(p, "owner_laugh", 32, 80, [6.8, 2.0, 7.2], [1.6, 1.2, 2.6], [6.2, 1.9, 6.6], [1.6, 1.2, 2.4], fov=72)
    add_cam(p, "five_planks", 80, 124, [7.8, 2.1, 8.0], [4.9, 1.2, 5.7], [7.2, 1.95, 7.4], [4.9, 1.15, 5.7], fov=66)
    add_cam(p, "final_launch", 124, 150, [7.2, 2.2, 4.9], [3.5, 1.0, 4.0], [6.8, 2.0, 3.6], [3.5, 0.95, 3.4], fov=68)
    # Bow-ahead tracking camera locked step-for-step with boat path so BOTH faces stay centered!
    add_cam(p, "final_ride", 146, 200, [4.9, 2.1, -0.2], [3.5, 1.1, 3.4], [4.9, 2.1, -7.6], [3.5, 1.1, -4.0], fov=64)
    save(p)


if __name__ == "__main__":
    build_b1()
    build_b2()
    build_b3()
    build_b4()
