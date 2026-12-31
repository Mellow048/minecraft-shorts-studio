#!/usr/bin/env python3
"""Projection + crude occlusion checker for Doubler plan cameras."""
import json, math, sys
from pathlib import Path

W, H, ASPECT = 720, 1280, 720 / 1280


def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def add(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def mul(a, s): return (a[0]*s, a[1]*s, a[2]*s)
def dot(a, b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def norm(a):
    l = math.sqrt(dot(a, a)) or 1.0
    return (a[0]/l, a[1]/l, a[2]/l)


def project(pos, look, fov, p):
    f = norm(sub(look, pos))
    r = norm(cross(f, (0, 1, 0)))
    u = cross(r, f)
    d = sub(p, pos)
    z = dot(d, f)
    if z <= 0.01:
        return None
    t = math.tan(math.radians(fov) / 2)
    nx = dot(d, r) / (z * t * ASPECT)
    ny = dot(d, u) / (z * t)
    return round((nx*0.5+0.5)*W), round((0.5-ny*0.5)*H), round(nx, 2), round(ny, 2), round(z, 2)


def ray_box(o, d, box, tmax):
    # box = (x1,y1,z1,x2,y2,z2)
    tmin, tmax_ = 0.0, tmax
    for i in range(3):
        if abs(d[i]) < 1e-9:
            if o[i] < box[i] or o[i] > box[i+3]:
                return None
        else:
            t1 = (box[i]-o[i])/d[i]
            t2 = (box[i+3]-o[i])/d[i]
            if t1 > t2: t1, t2 = t2, t1
            tmin = max(tmin, t1)
            tmax_ = min(tmax_, t2)
            if tmin > tmax_:
                return None
    return tmin


def hero_box(x, z, y0=0.0, sneak=False):
    top = y0 + (1.5 if sneak else 1.85)
    return (x-0.3, y0, z-0.25, x+0.3, top, z+0.25)


def friend_box(x=0.0, z=-0.75, y0=0.0):
    return (x-0.3, y0, z-0.25, x+0.3, y0+1.9, z+0.25)


# static occluders: (name, box)
def blockers(hero=None, friend=None, extra=()):
    B = [("counter", (-2, 0, 0, 3, 1, 1)),
         ("awning", (-3, 4, -2, 4, 5, 2)),
         ("valance", (-2, 3, 1, 3, 4, 2)),
         ("backwall", (-3, 0, -2, 4, 5, -1)),
         ("postW", (-3, 0, 1, -2, 3, 2)),
         ("postE", (3, 0, 1, 4, 3, 2))]
    if hero: B.append(("HERO", hero))
    if friend: B.append(("FRIEND", friend))
    B += list(extra)
    return B


def check_cam(name, pos, look, fov, targets, hero=None, friend=None, extra=(), skip=()):
    out = []
    for label, p in targets:
        pr = project(pos, look, fov, p)
        if pr is None:
            out.append(f"{label}:BEHIND")
            continue
        sx, sy, nx, ny, z = pr
        inside = abs(nx) <= 1 and abs(ny) <= 1
        d = norm(sub(p, pos))
        dist = math.sqrt(dot(sub(p, pos), sub(p, pos)))
        hit = None
        for bn, box in blockers(hero, friend, extra):
            if bn in skip or bn.upper() in label.upper() or label.upper().startswith(bn.upper()):
                continue
            t = ray_box(pos, d, box, dist-0.05)
            if t is not None:
                hit = bn
                break
        flag = "" if inside else "OUT"
        if hit: flag += f" BLOCKED:{hit}"
        out.append(f"{label}({nx:+.2f},{ny:+.2f}){flag}")
    print(f"  {name}: " + " | ".join(out))
    return out


def cam_keys(c, t):
    k0, k1 = c["keys"][0], c["keys"][1]
    w = 0.0 if k1["t"] == k0["t"] else max(0.0, min(1.0, (t - k0["t"]) / (k1["t"] - k0["t"])))
    pos = tuple(k0["pos"][i] + (k1["pos"][i]-k0["pos"][i])*w for i in range(3))
    look = tuple(k0["look"][i] + (k1["look"][i]-k0["look"][i])*w for i in range(3))
    fov = k0["fov"] + (k1["fov"]-k0["fov"])*w
    return pos, look, fov


if __name__ == "__main__":
    plan = json.loads(Path(sys.argv[1]).read_text())
    hero = plan["player"]["pos"]
    hb = hero_box(hero[0], hero[2])
    fb = friend_box()
    # targets from env-style default
    T = [("heroHead", (hero[0], 1.62, hero[2])), ("heroChest", (hero[0], 1.2, hero[2])),
         ("hole", (0.5, 0.05, 2.5)), ("friendHead", (0, 1.62, -0.75))]
    for c in plan["cameras"]:
        n = c.get("name", "?")
        t0, t1 = c["from"], c["to"]
        for tag, t in (("in", t0), ("mid", (t0+t1)//2), ("out", t1)):
            pos, look, fov = cam_keys(c, t)
            print(f"{n} {tag} t={t} pos=({pos[0]:.2f},{pos[1]:.2f},{pos[2]:.2f})")
            check_cam(n, pos, look, fov, T, hb, fb)
