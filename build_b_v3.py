#!/usr/bin/env python3
"""Generates Bridge-V3 Java filming plans (overwrites plans/b1_toll..b4_end):
  - Slender oak_fence toll posts (no solid stripped-oak walls blocking actors!)
  - Grounded center-lane hero walk in b1_toll (never jumps/floats!)
  - Split weak beats into punchy 1.2-1.5s retention cuts (bridge_sweep + house_to_village;
    sale1_offer + sale1_yes; sale3_trade + smash3_splinter + owner_broke_queue)
  - EXACTLY FIVE (5) glowing diamonds pop in 1-2-3-4-5 on sale1_offer!
  - Front-facing owner_joy & tight front-facing owner_laugh (4 jump+crouch cycles!)
  - Extended 44.3s ending payoff: final_launch -> owner_beg_board -> final_payoff_ride
    with hero look turned toward camera/bow so BOTH faces read clearly!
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
    # Expanded flat world + endless river stretching far past camera horizon!
    add_fill(s, -46, -1, -34, 46, -1, 34, "grass_block")
    add_fill(s, -46, -2, -4, 46, -2, 4, "sand")
    add_fill(s, -46, -1, -4, 46, -1, 4, "water")
    # Consistent village & home paths
    add_fill(s, -18, -1, -8, 18, -1, -7, "dirt_path")
    add_fill(s, -18, -1, 8, 18, -1, 9, "dirt_path")
    add_fill(s, -1, -1, -21, 1, -1, -5, "cobblestone")
    add_fill(s, -1, -1, 5, 1, -1, 16, "cobblestone")
    # Ferry dock (east side, home bank z=+4..+11 + village bank z=-6..-4)
    add_fill(s, 2, -1, 4, 5, -1, 11, "oak_planks")
    add_fill(s, 2, -1, -6, 5, -1, -4, "oak_planks")
    add_put(s, 5, 0, 6, "crafting_table")
    # Chest FAR west away from both actors & ferry dock
    add_put(s, -4, 0, 6, "chest[facing=south]")
    # Shore sugar cane (clear of camera lines)
    for x in (-16, -12, -9, -6, 11, 14, 17):
        add_put(s, x, 0, 5, "sugar_cane")
        add_put(s, x, 0, -5, "sugar_cane")
    # Dense tall forest + rocky cliff boulders sealing BOTH ends of the river (no walking around!)
    forest_trees = [
        # West river wall / end (visible straight down the river in open_pay & house_to_village!)
        (-19, -7, 6, "spruce"), (-22, -4, 7, "oak"), (-23, 0, 7, "spruce"), (-22, 4, 6, "oak"),
        (-19, 7, 6, "spruce"), (-26, -6, 8, "oak"), (-27, -1, 8, "spruce"), (-27, 3, 7, "oak"),
        (-25, 8, 7, "spruce"), (-31, -4, 8, "spruce"), (-32, 0, 9, "oak"), (-31, 4, 8, "spruce"),
        (-35, -2, 8, "oak"), (-35, 2, 8, "spruce"), (-20, -13, 6, "oak"), (-25, -13, 7, "spruce"),
        (-20, 13, 6, "spruce"), (-25, 13, 7, "oak"),
        # East river wall / end (visible straight down the river from the dock & boat rides!)
        (19, -7, 6, "oak"), (22, -4, 7, "spruce"), (23, 0, 7, "oak"), (22, 4, 6, "spruce"),
        (19, 7, 6, "oak"), (26, -6, 8, "spruce"), (27, -1, 8, "oak"), (27, 3, 7, "spruce"),
        (25, 8, 7, "oak"), (31, -4, 8, "oak"), (32, 0, 9, "spruce"), (31, 4, 8, "oak"),
        (35, -2, 8, "spruce"), (35, 2, 8, "oak"), (20, -13, 6, "spruce"), (25, -13, 7, "oak"),
        (20, 13, 6, "oak"), (25, 13, 7, "spruce"),
        # Far north & south horizon tree line
        (-10, -23, 7, "spruce"), (0, -24, 7, "oak"), (10, -23, 7, "spruce"),
        (-10, 23, 7, "oak"), (0, 24, 7, "spruce"), (10, 23, 7, "oak"),
    ]
    for fx, fz, fh, kind in forest_trees:
        log = "spruce_log" if kind == "spruce" else "oak_log"
        leaf = "spruce_leaves[persistent=true]" if kind == "spruce" else "oak_leaves[persistent=true]"
        add_fill(s, fx, 0, fz, fx, fh - 1, fz, log)
        add_fill(s, fx - 2, fh - 3, fz - 2, fx + 2, fh - 2, fz + 2, leaf)
        add_fill(s, fx - 1, fh - 1, fz - 1, fx + 1, fh, fz + 1, leaf)
        add_put(s, fx, fh + 1, fz, leaf)
    # Stone / mossy cliff ledges blocking riverbanks beyond x=±24
    for sx in (-25, 25):
        add_fill(s, sx - 2, 0, -9, sx + 2, 1, -5, "cobblestone")
        add_fill(s, sx - 2, 0, 5, sx + 2, 1, 9, "cobblestone")
        add_fill(s, sx - 1, 2, -8, sx + 1, 2, -6, "mossy_cobblestone")
        add_fill(s, sx - 1, 2, 6, sx + 1, 2, 8, "mossy_cobblestone")
        # Low wooden fallen logs / rocks right across end of river so nobody walks past!
        add_fill(s, sx, 0, -4, sx, 0, 4, "spruce_log")
        add_fill(s, sx + (-1 if sx < 0 else 1), 0, -4, sx + (-1 if sx < 0 else 1), 1, 4, "cobblestone")
    # Cozy home house (+Z bank) + lived-in village (-Z bank)
    houses = [
        (0, 15, "oak", "dark_oak_planks"),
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
    # Background trees & flowers (kept off camera paths!)
    for tx, tz in [(-12, -8), (12, -8), (-13, 10), (14, 10)]:
        add_fill(s, tx, 0, tz, tx, 4, tz, "oak_log")
        add_fill(s, tx - 2, 3, tz - 2, tx + 2, 4, tz + 2, "oak_leaves[persistent=true]")
        add_fill(s, tx - 1, 5, tz - 1, tx + 1, 5, tz + 1, "oak_leaves[persistent=true]")
        add_put(s, tx + 1, 0, tz, "poppy")
        add_put(s, tx - 1, 0, tz, "dandelion")
    # Market stalls + background villagers
    for sx in (-6, 6):
        add_fill(s, sx - 1, 0, -6, sx + 1, 0, -6, "spruce_planks")
        add_put(s, sx - 1, 1, -6, "barrel")
        add_put(s, sx + 1, 1, -6, "lantern")
    for vx, vz in [(-5, -9), (5, -9), (-3, -11), (4, -10)]:
        s.append(f'summon villager ~{vx} ~0 ~{vz} {{PersistenceRequired:1b}}')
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
            # Slender oak_fence posts with lanterns (NO giant stripped-oak log walls!)
            for bz in (-4, 4):
                add_fill(s, bx, 0, bz, bx, 2, bz, "oak_fence")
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


def add_item_arc(p, pid, t0, dur, a, b, size=0.42, item="diamond"):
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


def bob_cmd(p, tag, t0, n=2, step=5):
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
    p = init_plan("b1_toll", [0.0, 0.0, 3.6], [0.0, 1.4, 1.8], 200, people, {"owner": "owner"})
    world_town_and_bridge(p["setup"], with_bridge=True, with_chop_tree=True)
    p["setup"].append(give("@p", "diamond"))
    p["props"].append({
        "id": "sign_toll", "text": "TOLL: 1 DIAMOND", "color": "gold", "bold": True, "size": 0.25,
        "at": [0.0, 3.65, 3.2], "in": {"t": 0, "anim": "none"},
    })
    # Mid-payment opening (0..38)
    add_ev(p, 2, "!walkmob tag:owner 0 2.0 0.08")
    bob_cmd(p, "owner", 4, n=1, step=4)
    p["actions"].append({"t": 0, "do": "look", "at": [0.0, 1.5, 1.8], "speed": 10})
    p["actions"].append({"t": 8, "do": "swing"})
    add_item_arc(p, "pay1", 8, 12, [0.0, 1.35, 3.25], [0.0, 1.35, 2.05], size=0.45)
    add_ev(p, 20, give("@p", "air"), give("@e[tag=owner,limit=1]", "diamond"),
           "particle happy_villager ~0 ~1.4 ~2.0 0.25 0.25 0.25 0.05 8")
    bob_cmd(p, "owner", 21, n=1, step=4)
    # Gate opens, owner moves clear north along bridge (so hero NEVER collides/jumps!)
    add_ev(p, 25, "setblock ~0 ~0 ~1 oak_fence_gate[facing=south,open=true]",
           "!walkmob tag:owner 0.0 0.0 0.14")
    # Grounded straight center walk toward home (feet flat on oak planks/cobblestone!)
    p["actions"].append({"t": 34, "do": "walk", "to": [0.0, 0.0, 10.6], "speed": 0.85})
    # Hero returns to bridge, gate slams shut right in his face!
    add_ev(p, 102, "setblock ~0 ~0 ~1 oak_fence_gate[facing=south,open=false]",
           "!walkmob tag:owner 0.0 1.8 0.18", give("@e[tag=owner,limit=1]", "diamond"))
    p["actions"].append({"t": 104, "do": "sprint", "to": [0.0, 0.0, 3.6], "speed": 1.0})
    p["actions"].append({"t": 130, "do": "look", "at": [0.0, 1.5, 1.8], "speed": 12})
    bob_cmd(p, "owner", 128, n=3, step=5)
    p["actions"].append({"t": 138, "do": "swing"})  # empty hand shock!
    p["actions"].append({"t": 146, "do": "look", "at": [-3.0, 1.5, 2.5], "speed": 14})
    p["actions"].append({"t": 156, "do": "look", "at": [3.0, 1.5, 2.5], "speed": 14})
    p["actions"].append({"t": 166, "do": "look", "at": [0.0, 1.5, 1.8], "speed": 12})
    # 4 crisp unobstructed cameras:
    # 1. open_pay (side 3/4 through slender fence posts!)
    add_cam(p, "open_pay", 0, 38, [5.4, 1.75, 1.8], [0.0, 1.35, 2.6], [4.6, 1.65, 2.0], [0.0, 1.3, 2.6], fov=66)
    # 2. bridge_sweep (dynamic low-angle glide past gate & grounded walking hero!)
    add_cam(p, "bridge_sweep", 36, 74, [-5.6, 3.2, 0.8], [0.0, 1.3, 4.4], [-4.8, 2.9, 6.2], [0.0, 1.2, 5.2], fov=70)
    # 3. house_to_village (high wide connecting HOME house +Z, bridge center, VILLAGE -Z!)
    add_cam(p, "house_to_village", 72, 114, [-13.5, 8.2, 2.5], [0.0, 1.2, 0.5], [-12.0, 7.6, -1.0], [0.0, 1.2, -0.5], fov=76)
    # 4. pay_again (gate slam + empty hand shock!)
    add_cam(p, "pay_again", 122, 188, [-5.6, 1.8, 1.8], [0.0, 1.35, 2.6], [-4.4, 1.65, 2.2], [0.0, 1.3, 2.6], fov=66)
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
    # 1. Chop tree
    p["actions"].append({"t": 0, "do": "look", "at": [9.0, 1.2, 6.0], "speed": 10})
    for t in (4, 12, 20):
        p["actions"].append({"t": t, "do": "swing"})
    add_ev(p, 14, "setblock ~9 ~1 ~6 air destroy")
    add_ev(p, 24, "setblock ~9 ~0 ~6 air destroy")
    # 2. Craft boat at table
    p["actions"].append({"t": 28, "do": "walk", "to": [5.2, 0.0, 4.9], "speed": 1.0})
    p["actions"].append({"t": 44, "do": "look", "at": [5.0, 0.9, 6.0], "speed": 12})
    p["actions"].append({"t": 48, "do": "swing"})
    add_ev(p, 52, give("@p", "oak_boat"))
    # 3. Board real boat & sail past owner (head tracks!)
    add_ev(p, 64, "ride @p mount @e[tag=ferry,limit=1]", give("@p", "air"))
    add_ev(p, 68, "!path tag:ferry 50 3.5 -0.45 3.6 3.5 -0.45 0.0 3.5 -0.45 -4.0")
    add_ev(p, 72, "!face tag:owner 3.5 3.0")
    add_ev(p, 88, "!face tag:owner 3.5 0.0")
    add_ev(p, 108, "!face tag:owner 3.5 -4.0")
    # 4. Girl asks fare -> hero invites -> she boards AFTER invite -> ride together!
    add_ev(p, 126, "!walkmob tag:girl 3.5 -4.9 0.08")
    bob_cmd(p, "girl", 132, n=3, step=6)
    p["actions"].append({"t": 128, "do": "look", "at": [3.5, 1.4, -4.9], "speed": 10})
    p["actions"].append({"t": 170, "do": "look", "at": [3.5, 0.7, -3.5], "speed": 12})
    p["actions"].append({"t": 174, "do": "swing"})
    p["actions"].append({"t": 178, "do": "look", "at": [3.5, 1.4, -4.9], "speed": 12})
    add_ev(p, 184, "ride @e[tag=girl,limit=1] mount @e[tag=ferry,limit=1]",
           "particle happy_villager ~3.5 ~1.2 ~-4.2 0.3 0.3 0.3 0.05 8")
    add_ev(p, 190, "!path tag:ferry 42 3.5 -0.45 -4.0 3.5 -0.45 -0.5 3.5 -0.45 3.2")
    # 5. Owner looks between queue and empty bridge
    add_ev(p, 248, "!face tag:owner 3.6 7.5")
    add_ev(p, 274, "!face tag:owner 0.0 -6.0")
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
    p = init_plan("b3_sales", [4.2, 0.0, 5.2], [1.8, 1.4, 5.2], 360, people, looks)
    world_town_and_bridge(p["setup"], with_bridge=True, with_chop_tree=True)
    p["setup"].extend([
        give("@e[tag=owner,limit=1]", "diamond"),
        give("@p", "oak_boat"),
        'summon oak_boat ~3.2 ~-0.5 ~3.2 {Tags:["sale1"]}',
    ])
    # Ownership sign (sized cleanly to fit inside 9:16 frame!)
    p["props"].extend([
        {"id": "sign_before", "text": "TOLL: 1 DIAMOND", "color": "gold", "bold": True, "size": 0.25,
         "at": [0.0, 3.65, 4.0], "in": {"t": 0, "anim": "none"}, "out": {"t": 326, "anim": "none"}},
        {"id": "sign_after", "text": "OWNER: HERO", "color": "green", "bold": True, "size": 0.26,
         "at": [0.0, 3.65, 4.0], "in": {"t": 326, "anim": "pop"}},
    ])
    # EXACTLY FIVE (5) glowing diamonds pop in FAST (t=1,3,5,7,9) so ALL 5 shine together > 1 full second!
    five_pts = [
        (1,  [2.42, 1.50, 5.15]),
        (3,  [2.68, 1.76, 5.10]),
        (5,  [2.98, 1.88, 5.05]),
        (7,  [3.28, 1.76, 5.10]),
        (9,  [3.54, 1.50, 5.15]),
    ]
    for idx, (tin, pos) in enumerate(five_pts):
        p["props"].append({
            "id": f"five_d_{idx+1}", "item": "diamond", "bright": True, "size": 0.34,
            "at": pos, "in": {"t": tin, "anim": "pop"}, "out": {"t": 36, "anim": "none"},
        })
    # Sale 1 offer + hero says YES -> ALL 5 diamonds fly to hero!
    add_ev(p, 4, "!walkmob tag:owner 2.4 5.2 0.08")
    bob_cmd(p, "owner", 6, n=2, step=5)
    p["actions"].append({"t": 0, "do": "look", "at": [2.2, 1.45, 5.2], "speed": 10})
    p["actions"].append({"t": 32, "do": "look", "at": [2.2, 0.9, 5.2], "speed": 12})
    p["actions"].append({"t": 36, "do": "swing"})
    p["actions"].append({"t": 40, "do": "look", "at": [2.2, 1.45, 5.2], "speed": 12})
    for idx, (_, pos) in enumerate(five_pts):
        add_item_arc(p, f"five_fly_{idx+1}", 36 + idx * 2, 11, pos, [4.05, 1.38, 5.2], size=0.34)
    add_ev(p, 52, give("@p", "diamond"), "particle happy_villager ~4.1 ~1.4 ~5.2 0.3 0.3 0.3 0.05 10")
    # Owner switches to iron axe & smashes boat #1 on contact!
    add_ev(p, 62, give("@e[tag=owner,limit=1]", "iron_axe"), "!walkmob tag:owner 3.2 4.3 0.16")
    p["props"].append({
        "id": "axe_swing1", "item": "iron_axe", "bright": True, "size": 0.65,
        "at": [3.2, 1.7, 4.0], "in": {"t": 74, "anim": "none"}, "out": {"t": 88, "anim": "none"},
        "keys": [{"t": 0, "rot": [-35, 0, 0], "offset": [0, 0.25, 0.2]},
                 {"t": 9, "rot": [70, 0, 0], "offset": [0, -0.7, -0.5]}],
    })
    add_ev(p, 84, "kill @e[tag=sale1]", 'particle block{block_state:"oak_planks"} ~3.2 ~0.3 ~3.2 0.45 0.25 0.45 0.1 50')
    # Owner joy: faces RIGHT toward camera at [1.2, 1.9, 2.0], jumps & crouches happily!
    add_ev(p, 98, "!walkmob tag:owner 2.2 5.0 0.12", "!face tag:owner 1.2 2.0")
    add_ev(p, 104, "data merge entity @e[tag=owner,limit=1] {Motion:[0.0d,0.44d,0.0d]}", "!face tag:owner 1.2 2.0")
    bob_cmd(p, "owner", 112, n=2, step=4)
    # Boat #2 splashes in!
    add_ev(p, 134, 'summon oak_boat ~3.2 ~0.6 ~3.2 {Tags:["sale2"]}', give("@p", "oak_boat"))
    add_ev(p, 140, "particle splash ~3.2 ~0.0 ~3.2 0.6 0.2 0.6 0.1 30", "!face tag:owner 3.2 3.2")
    # Sale 2 + opposite-angle smash
    add_ev(p, 166, give("@e[tag=owner,limit=1]", "diamond"))
    add_item_arc(p, "sale2_pay", 170, 12, [2.4, 1.4, 5.0], [4.0, 1.4, 5.2], size=0.45)
    add_ev(p, 184, give("@e[tag=owner,limit=1]", "iron_axe"), "!walkmob tag:owner 3.2 4.3 0.15")
    add_ev(p, 195, "kill @e[tag=sale2]", 'particle block{block_state:"oak_planks"} ~3.2 ~0.3 ~3.2 0.45 0.25 0.45 0.1 50')
    # Sale 3 split into 3 hilarious beats (trade -> smash #3 -> broke owner vs rich queue!)
    add_ev(p, 206, "!walkmob tag:owner 2.4 5.2 0.16", give("@e[tag=owner,limit=1]", "diamond"),
           'summon oak_boat ~3.2 ~-0.5 ~3.2 {Tags:["sale3"]}')
    for idx in range(3):
        add_item_arc(p, f"sale3_pay_{idx}", 210 + idx * 3, 11, [2.4, 1.35 + idx * 0.18, 5.2], [4.0, 1.35 + idx * 0.12, 5.2], size=0.35)
    add_ev(p, 224, give("@e[tag=owner,limit=1]", "iron_axe"), "!walkmob tag:owner 3.2 4.3 0.16")
    add_ev(p, 236, "kill @e[tag=sale3]", 'particle block{block_state:"oak_planks"} ~3.2 ~0.3 ~3.2 0.5 0.25 0.5 0.12 55')
    # Owner slumps broke (246..266) while queue thrives behind hero
    add_ev(p, 246, "!walkmob tag:owner 1.8 5.4 0.12", give("@e[tag=owner,limit=1]", "air"),
           "!pose tag:owner CROUCHING", "!face tag:owner -4 6")
    # Empty chest FAR away at (-4, 0, 6)
    add_ev(p, 266, "tp @e[tag=owner,limit=1] ~-2.8 ~0 ~6.0", "!pose tag:owner STANDING",
           "!face tag:owner -4 6", give("@e[tag=owner,limit=1]", "air"))
    bob_cmd(p, "owner", 274, n=1, step=10)
    # Buy bridge: BOTH clear of chest, 5 diamonds fly hero -> owner, deed flies back!
    add_ev(p, 294, "tp @e[tag=owner,limit=1] ~0.2 ~0 ~5.2", "!face tag:owner 2.2 5.2",
           "tp @p ~2.2 ~0 ~5.2", give("@p", "diamond"))
    p["actions"].append({"t": 296, "do": "look", "at": [0.2, 1.45, 5.2], "speed": 12})
    p["actions"].append({"t": 302, "do": "swing"})
    for idx in range(3):
        add_item_arc(p, f"buy_pay_{idx}", 304 + idx * 3, 11, [2.1, 1.35 + idx * 0.16, 5.2], [0.4, 1.35 + idx * 0.12, 5.2], size=0.36)
    bob_cmd(p, "owner", 316, n=1, step=5)
    add_item_arc(p, "deed_fly", 320, 12, [0.4, 1.4, 5.2], [2.1, 1.4, 5.2], size=0.45, item="paper")
    add_ev(p, 326, give("@p", "paper"), give("@e[tag=owner,limit=1]", "diamond"),
           "particle happy_villager ~0 ~3.7 ~4.0 0.55 0.35 0.35 0.05 14")
    # 10 punchy unobstructed cameras:
    add_cam(p, "sale1_offer", 0, 42, [3.0, 1.85, 8.8], [2.98, 1.45, 5.1], [3.0, 1.8, 8.2], [2.98, 1.45, 5.1], fov=66)
    add_cam(p, "sale1_yes", 34, 64, [1.8, 1.8, 7.6], [3.6, 1.35, 5.2], [2.2, 1.75, 7.2], [3.7, 1.35, 5.2], fov=64)
    add_cam(p, "sale1_smash", 62, 98, [6.4, 1.7, 1.4], [3.2, 0.85, 3.6], [5.8, 1.5, 1.8], [3.2, 0.8, 3.6], fov=68)
    add_cam(p, "owner_joy", 98, 134, [1.2, 1.9, 2.0], [2.2, 1.35, 5.0], [1.4, 1.85, 2.4], [2.2, 1.35, 5.0], fov=66)
    add_cam(p, "boat2_splash", 134, 166, [6.4, 1.85, 2.2], [3.0, 0.8, 3.8], [6.0, 1.75, 2.6], [3.0, 0.8, 3.6], fov=68)
    add_cam(p, "sale2_smash", 166, 206, [0.8, 1.9, 1.4], [3.2, 0.9, 4.2], [1.1, 1.75, 1.8], [3.2, 0.85, 4.0], fov=70)
    add_cam(p, "sale3_trade", 206, 234, [3.2, 1.85, 8.6], [3.2, 1.3, 5.1], [3.2, 1.75, 8.0], [3.2, 1.3, 5.1], fov=66)
    add_cam(p, "smash3_splinter", 224, 252, [6.2, 1.75, 1.6], [3.2, 0.9, 3.6], [5.7, 1.6, 2.0], [3.2, 0.85, 3.6], fov=68)
    add_cam(p, "owner_broke_queue", 244, 274, [5.6, 3.4, 1.2], [3.4, 1.1, 6.6], [5.2, 3.1, 1.8], [3.2, 1.1, 6.6], fov=74)
    add_cam(p, "empty_chest", 266, 294, [-6.8, 2.0, 9.0], [-3.6, 0.9, 6.0], [-6.1, 1.8, 8.0], [-3.6, 0.9, 6.0], fov=64)
    add_cam(p, "buy_bridge", 294, 356, [1.0, 2.15, 11.4], [1.0, 2.1, 4.6], [1.0, 2.05, 10.6], [1.0, 2.05, 4.6], fov=74)
    save(p)


# ------------------------------------------------------------------ 4. b4_end (34.52-44.30s — RIVER OPEN, VIRAL PAYOFF!)
def build_b4():
    people = [{"id": "owner", "at": [2.2, 0.0, 5.8], "yaw": 180, "skin": True}]
    p = init_plan("b4_end", [0.0, 0.0, 5.0], [0.0, 0.6, 1.0], 260, people, {"owner": "owner"})
    world_town_and_bridge(p["setup"], with_bridge=True, with_chop_tree=False)
    p["setup"].append(give("@p", "iron_axe"))
    p["props"].append({
        "id": "sign_sold", "text": "OWNER: HERO", "color": "green", "bold": True, "size": 0.26,
        "at": [0.0, 3.65, 4.0], "in": {"t": 0, "anim": "none"}, "out": {"t": 24, "anim": "none"},
    })
    # 1. Tear bridge down completely (stays wide open forever!)
    for t in (4, 12, 20):
        p["actions"].append({"t": t, "do": "swing"})
    for i in range(9):
        z = 4 - i
        add_ev(p, 4 + i * 3,
               f"fill ~-1 ~-1 ~{z} ~1 ~3 ~{z} air destroy",
               f"fill ~-1 ~-1 ~{z} ~1 ~-1 ~{z} water")
    # Clear dropped demolition debris before owner_laugh so no stray fence item sits under captions!
    add_ev(p, 31, "kill @e[type=item]")
    # 2. Owner LAUGHS STRAIGHT AT CAMERA: 4 energetic jump + crouch cycles!
    add_ev(p, 32, "!face tag:owner 0.9 2.4")
    for jt in (34, 48, 62):
        add_ev(p, jt, "data merge entity @e[tag=owner,limit=1] {Motion:[0.0d,0.44d,0.0d]}", "!face tag:owner 0.9 2.4")
    bob_cmd(p, "owner", 36, n=6, step=3)  # rapid crouch-spam laughing!
    # 3. Hero shows 5 saved planks at crafting table
    p["actions"].append({"t": 76, "do": "walk", "to": [4.6, 0.0, 5.1], "speed": 1.0})
    add_ev(p, 86, give("@p", "oak_planks"))
    p["actions"].append({"t": 92, "do": "look", "at": [5.0, 1.0, 6.0], "speed": 12})
    p["actions"].append({"t": 100, "do": "swing"})
    p["actions"].append({"t": 110, "do": "swing"})
    add_ev(p, 116, give("@p", "oak_boat"))
    # 4. Launch real boat -> stranded owner jumps/waves begging for ride!
    add_ev(p, 128, 'summon oak_boat ~3.5 ~-0.5 ~3.4 {Tags:["final"],Rotation:[180f,0f]}', give("@p", "air"))
    add_ev(p, 132, "ride @p mount @e[tag=final,limit=1]", "!walkmob tag:owner 3.5 4.8 0.14", "!face tag:owner 3.5 3.4")
    add_ev(p, 144, "data merge entity @e[tag=owner,limit=1] {Motion:[0.0d,0.40d,0.0d]}", "!face tag:owner 3.5 3.4")
    bob_cmd(p, "owner", 152, n=2, step=4)
    # 5. Owner climbs into rear seat -> happy sparkles!
    add_ev(p, 168, "ride @e[tag=owner,limit=1] mount @e[tag=final,limit=1]",
           "particle happy_villager ~3.5 ~1.3 ~3.4 0.35 0.35 0.35 0.05 12")
    # 6. Smooth payoff glide across open river with HERO's head turned toward camera so BOTH faces show!
    add_ev(p, 178, "!path tag:final 72 3.5 -0.45 3.4 3.5 -0.45 -0.4 3.5 -0.45 -4.0")
    for lt, tz in ((180, -0.4), (198, -2.2), (216, -4.0), (234, -5.8), (248, -7.2)):
        p["actions"].append({"t": lt, "do": "look", "at": [5.1, 1.9, tz], "speed": 14})
        add_ev(p, lt, f"!face tag:owner 5.1 {tz:.1f}")
    # Cameras
    add_cam(p, "demolish_span", 0, 34, [5.2, 4.4, 9.2], [0.0, 0.7, 1.2], [4.6, 3.8, 7.2], [0.0, 0.6, 0.8], fov=74)
    # Tight owner_laugh locked on owner's face + open bridge-less river beside him!
    add_cam(p, "owner_laugh", 32, 82, [0.9, 1.75, 2.4], [2.2, 1.28, 5.8], [1.2, 1.7, 2.8], [2.2, 1.28, 5.8], fov=62)
    add_cam(p, "five_planks", 82, 128, [7.8, 2.1, 8.0], [4.9, 1.2, 5.7], [7.2, 1.95, 7.4], [4.9, 1.15, 5.7], fov=66)
    add_cam(p, "final_launch", 128, 158, [7.0, 2.2, 2.2], [3.5, 1.1, 4.2], [6.6, 2.05, 2.4], [3.5, 1.1, 4.4], fov=68)
    add_cam(p, "owner_beg_board", 154, 184, [5.6, 1.85, 1.0], [3.5, 1.15, 4.0], [5.4, 1.85, 1.0], [3.5, 1.1, 3.5], fov=66)
    add_cam(p, "final_payoff_ride", 178, 250, [5.1, 2.05, -0.4], [3.5, 1.15, 3.4], [5.1, 2.05, -7.8], [3.5, 1.15, -4.0], fov=62)
    save(p)


if __name__ == "__main__":
    build_b1()
    build_b2()
    build_b3()
    build_b4()
