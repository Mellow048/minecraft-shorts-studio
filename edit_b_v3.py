#!/usr/bin/env python3
"""Bridge-V3 editor: native 720x1280 @ 60fps, 44.30s (30 punchy storytelling cuts!).
  - Every complaint fixed: 5 diamonds counted on screen, no overlapping open badge,
    grounded center walk + HOME/VILLAGE geography split, 3-cut sale #3 progression,
    tight front-facing laughing owner with HA HA!/HOW U GET HOME? pops,
    extended 2.5s final boat ride payoff with FREE RIDE. + WOULD YOU LET HIM ON? comment hook!
"""
import html, json, math, subprocess as sp
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter

from overlays import window

cv2.setNumThreads(1)
W, H, FPS = 720, 1280, 60
PAYOFF_TAIL_S = 2.54

# (start_s, clip_name, top_badge, offset_s_or_tail)
SHOTS_B_V3 = [
    (0.00,  "open_pay",         "",                       0.00),  # clean in-world TOLL: 1 DIAMOND!
    (1.62,  "bridge_sweep",     "",                       0.00),  # in-world TOLL: 1 DIAMOND stays crisp with zero overlap!
    (3.15,  "house_to_village", "HOME  <->  VILLAGE",     0.00),
    (4.55,  "pay_again",        "PAY AGAIN?",             0.00),
    (6.66,  "chop_tree",        "",                       0.00),
    (7.71,  "craft_boat",       "5 PLANKS = 1 BOAT",      0.00),
    (9.18,  "sail_past",        "AROUND THE TOLL",        0.00),
    (10.27, "girl_ask",         "\"HOW MUCH?\"",          0.00),
    (12.23, "girl_board",       "IT'S FREE!",             0.00),
    (14.13, "village_queue",    "FREE FERRY LINE",        0.00),
    (16.36, "empty_bridge",     "0 CUSTOMERS",            0.00),
    (17.55, "sale1_offer",      "5 DIAMONDS!",            0.00),
    (19.44, "sale1_yes",        "+5 DIAMONDS",            0.00),
    (20.40, "sale1_smash",      "SMASH!",                 0.00),
    (22.08, "owner_joy",        "",                       0.00),
    (23.75, "chop_tree",        "STILL HAS A TREE",       0.15),
    (24.85, "boat2_splash",     "BOAT #2",                0.00),
    (25.92, "sale2_smash",      "BUYS #2 TOO",            0.00),
    (27.23, "sale3_trade",      "BOAT #3  (-5)",          0.00),
    (28.55, "smash3_splinter",  "OWNER: -15",             0.00),
    (29.75, "owner_broke_queue","HERO: +15",              0.00),
    (31.12, "empty_chest",      "0 DIAMONDS",             0.00),
    (32.20, "buy_bridge",       "BUY HIS BRIDGE",         0.00),
    (33.48, "buy_bridge",       "SOLD!",                  "tail"),
    (34.52, "demolish_span",    "",                       0.00),
    (35.52, "owner_laugh",      "\"HA HA!\"",             0.00),
    (37.62, "five_planks",      "SAVED 5 PLANKS",         0.00),
    (39.74, "final_launch",     "\"WAIT!\"",              0.00),
    (40.82, "owner_beg_board",  "\"NEED A RIDE?\"",       0.00),
    (42.10, "final_payoff_ride","FREE RIDE.",             0.00),
]


def fetch_words():
    times = json.loads(Path("voice/b.json").read_text())
    pts = [(t["offset"] / 1e7 + 0.016, t["duration"] / 1e7, html.unescape(t["text"])) for t in times]
    total_f = math.ceil(((times[-1]["offset"] + times[-1]["duration"]) / 1e7 + PAYOFF_TAIL_S) * FPS)
    return pts, total_f


def locate(clip_name):
    paths = list(Path("raw").rglob(f"{clip_name}.mp4"))
    if not paths:
        avail = sorted(p.stem for p in Path("raw").rglob("*.mp4"))
        raise RuntimeError(f"Missing clip '{clip_name}'. Available: {avail}")
    return str(max(paths, key=lambda p: p.stat().st_size))


def chunk_words(ws):
    lines = []
    for t0, dur, w in ws:
        end_p = w.endswith((".", "?", "!", ","))
        if not lines or len(lines[-1]) >= 3 or len(" ".join([x[2] for x in lines[-1]] + [w])) > 18 or t0 - lines[-1][-1][0] > 0.45:
            lines.append([])
        lines[-1].append((t0, dur, w))
        if end_p:
            lines.append([])
    return [ln for ln in lines if ln]


@lru_cache(maxsize=1200)
def render_line(words_tuple, active_idx, scale, active_hex, bounce_px=0, tight=False):
    glyph_runs = []
    x = 0
    space_w = max(12 if tight else 14, round(5.0 * scale))
    letter_gap = max(1 if tight else 2, round(1.0 * scale))
    for wi, word in enumerate(words_tuple):
        wg = []
        for ch in word:
            u = (ord(ch) % 16) * 8
            v = (ord(ch) // 16) * 8
            g = FONT.crop((u, v, u + 8, v + 8)).getchannel("A")
            box = g.getbbox()
            if not box:
                x += round(3 * scale); continue
            crop = g.crop((0, 0, box[2], 8)).resize((max(1, round(box[2] * scale)), round(8 * scale)), Image.Resampling.NEAREST)
            wg.append((x, crop))
            x += crop.width + letter_gap
        glyph_runs.append((wi, wg))
        if wi < len(words_tuple) - 1:
            x += space_w
    if x > 640 and scale > 2.6:
        return render_line(words_tuple, active_idx, round(scale - 0.4, 2), active_hex, bounce_px, tight)
    pad = 4 if tight else 14
    top_pad = 0 if tight else 22
    cv = Image.new("RGBA", (x + pad * 2, round(8 * scale) + pad * 2 + top_pad))
    for wi, wg in glyph_runs:
        col = active_hex if wi == active_idx else "white"
        dy = -bounce_px if wi == active_idx else 0
        for gx, gm in wg:
            cv.paste(col, (pad + gx, top_pad + pad + dy, pad + gx + gm.width, top_pad + pad + dy + gm.height), gm)
    outline = cv.getchannel("A").filter(ImageFilter.MaxFilter(5 if tight else 9))
    out = Image.new("RGBA", cv.size)
    out.paste("#0c0a18", (2 if tight else 3, 2 if tight else 4, cv.width + (2 if tight else 3), cv.height + (2 if tight else 4)), outline)
    out.paste("#0c0a18", (0, 0, cv.width, cv.height), outline)
    out.alpha_composite(cv)
    return np.array(out)


def paste_center(frame, arr, y_center):
    h, w = arr.shape[:2]
    x = max(0, min(W - w, (W - w) // 2))
    y = max(0, min(H - h, round(y_center - h / 2)))
    dst = frame[y:y + h, x:x + w]
    alpha = arr[:, :, 3:4].astype(np.float32) / 255.0
    dst[:] = (dst.astype(np.float32) * (1.0 - alpha) + arr[:, :, :3][:, :, ::-1].astype(np.float32) * alpha).astype(np.uint8)


def main():
    Path("result").mkdir(exist_ok=True)
    ws, n_frames = fetch_words()
    phrases = chunk_words(ws)
    pidx = 0

    raw_qa = {}
    for i, (t0, clip, _, _) in enumerate(SHOTS_B_V3):
        path = locate(clip)
        cap = cv2.VideoCapture(path)
        info = [round(cap.get(c), 3) for c in (3, 4, 5, 7)]
        cap.release()
        t1 = SHOTS_B_V3[i + 1][0] if i + 1 < len(SHOTS_B_V3) else n_frames / FPS
        raw_qa[f"{i:02d}_{clip}"] = {"path": path, "meta": info, "use_s": round(t1 - t0, 3)}
    print("VERIFIED ALL 30 SHOTS:", json.dumps(raw_qa, indent=1), flush=True)
    Path("result/cameras.json").write_text(json.dumps(raw_qa, indent=2))

    out_mp4 = "result/Bridge-V3.mp4"
    enc = sp.Popen([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "bgr24", "-video_size", f"{W}x{H}", "-framerate", str(FPS), "-i", "-",
        "-i", "b_v3.wav",
        "-c:v", "libx264", "-crf", "17", "-threads", "3", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=8",
        "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart",
        out_mp4,
    ], stdin=sp.PIPE)

    cols = 6
    rows = math.ceil(len(SHOTS_B_V3) / cols)
    grid = Image.new("RGB", (cols * 144, rows * 256), (18, 18, 26))
    gdraw = ImageDraw.Draw(grid)
    sme_groups = [(0, 10, "Bridge-V3-sme-1.jpg"), (10, 20, "Bridge-V3-sme-2.jpg"), (20, len(SHOTS_B_V3), "Bridge-V3-sme-3.jpg")]
    sme_imgs = {name: Image.new("RGB", (3 * 144, (hi - lo) * 256), (18, 18, 26)) for lo, hi, name in sme_groups}
    sme_draws = {name: ImageDraw.Draw(img) for name, img in sme_imgs.items()}
    cover_saved = False
    key_stills = {
        0.55: "st_0_5.jpg", 2.35: "st_bridge_sweep.jpg", 3.85: "st_home_village.jpg",
        18.60: "st_5diamonds.jpg", 22.80: "st_owner_joy.jpg", 29.10: "st_smash3.jpg",
        33.00: "st_buy.jpg", 36.20: "st_laugh.jpg", 41.30: "st_board.jpg", 43.30: "st_end.jpg",
    }
    saved_stills = set()

    for j, (t0, clip, badge, off) in enumerate(SHOTS_B_V3):
        f0 = round(t0 * FPS)
        f1 = round(SHOTS_B_V3[j + 1][0] * FPS) if j + 1 < len(SHOTS_B_V3) else n_frames
        vid = cv2.VideoCapture(locate(clip))
        cnt = round(vid.get(cv2.CAP_PROP_FRAME_COUNT))
        hz = vid.get(cv2.CAP_PROP_FPS)
        assert cnt > 4 and hz >= 59.9, (clip, cnt, hz)
        start = max(0, cnt - (f1 - f0)) if off == "tail" else round(float(off) * hz)
        start = min(start, max(0, cnt - (f1 - f0)))
        read = -1
        last_good = None

        for f in range(f0, f1):
            pos = start + round((f - f0) * min(1.0, (cnt - 1 - start) / max(1, f1 - f0 - 1)))
            while read < pos:
                ok, frm = vid.read()
                assert ok, (clip, read, pos)
                read += 1
            if float(frm[::16, ::16].mean()) < 16 and last_good is not None:
                frm = last_good
            else:
                last_good = frm
            im = frm.copy()
            t = f / FPS

            if not cover_saved and j == 0 and t >= 0.55:
                cv2.imwrite("result/Bridge-V3-cover.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 94])
                cover_saved = True

            # Crafting / empty chest UI windows
            win_kind = None
            if clip == "craft_boat":
                win_kind = "craft"
            elif clip == "empty_chest":
                win_kind = "empty"
            elif clip == "five_planks":
                win_kind = "plank" if (f - f0) < (f1 - f0) * 0.55 else "craft"
            if win_kind:
                q = (f - f0) / max(1, f1 - f0 - 1)
                if clip == "five_planks":
                    q = ((f - f0) / max(1, f1 - f0 - 1)) * 1.8 % 1.0
                window(
                    lambda wds, act, px, br: render_line(wds, act, max(3.2, px * 0.72), br, 0, True),
                    lambda target, arr, yc: paste_center(target, arr, yc),
                    im, win_kind, "Empty Chest", q,
                )

            # Dynamic badge text (live 1..5 diamond counter & laugh quote swap!)
            dyn_badge = badge
            if clip == "sale1_offer":
                step = min(5, 1 + int((t - 17.55) / 0.12))
                dyn_badge = f"{step} / 5 DIAMONDS" if step < 5 else "5 DIAMONDS!"
            elif clip == "owner_laugh" and t >= 36.35:
                dyn_badge = "\"HOW U GET HOME?\""

            if dyn_badge:
                col = "#72ff80" if any(k in dyn_badge for k in ("FREE", "SOLD", "HERO", "+5", "+15")) else "#ffda44"
                if any(k in dyn_badge for k in ("PAY AGAIN", "0 DIAMONDS", "0 CUSTOMERS", "-15", "SMASH", "WAIT")):
                    col = "#ff6868"
                paste_center(im, render_line((dyn_badge,), 0, 5.0, col, 0), 178)

            # Word-highlighted bouncing captions during Brian's speech; comment hook on payoff tail!
            if t <= 41.88:
                while pidx + 1 < len(phrases) and t >= phrases[pidx + 1][0][0] - 0.03:
                    pidx += 1
                ln = phrases[pidx]
                ai = max(0, sum(u <= t + 0.025 for u, _, _ in ln) - 1)
                dt = max(0.0, t - ln[ai][0])
                b_px = round(14 * math.sin(min(1.0, dt / 0.16) * math.pi))
                hot = ln[ai][2].lower().strip(".,!?")
                ink = (
                    "#68ffff" if hot in ("diamond", "diamonds", "five", "boat", "free", "planks")
                    else "#ff6565" if hot in ("smashes", "empty", "down", "laughs", "again", "runs", "out")
                    else "#ffe455"
                )
                paste_center(im, render_line(tuple(x[2] for x in ln), ai, 5.5, ink, b_px), 960)
            else:
                # Warm ending payoff card -> drives comments!
                paste_center(im, render_line(("WOULD", "YOU", "LET", "HIM", "ON?"), 2, 4.4, "#72ff80", 0), 960)

            # Review grid + start/mid/end strips + key stills
            f_mid = (f0 + f1) // 2
            f_start = f0 + min(2, max(0, (f1 - f0 - 1) // 4))
            f_end = max(f0, f1 - 3)
            if f == f_mid:
                tile = Image.fromarray(cv2.resize(im, (144, 256))[:, :, ::-1])
                tx, ty = (j % cols) * 144, (j // cols) * 256
                grid.paste(tile, (tx, ty))
                gdraw.rectangle([tx, ty, tx + 144, ty + 18], fill=(0, 0, 0))
                gdraw.text((tx + 4, ty + 3), f"{j+1:02d} {clip[:11]} {t0:.1f}", fill=(255, 255, 255))
            for col_i, (tag, target_f) in enumerate((("S", f_start), ("M", f_mid), ("E", f_end))):
                if f == target_f:
                    for lo, hi, sname in sme_groups:
                        if lo <= j < hi:
                            s_tile = Image.fromarray(cv2.resize(im, (144, 256))[:, :, ::-1])
                            sx, sy = col_i * 144, (j - lo) * 256
                            sme_imgs[sname].paste(s_tile, (sx, sy))
                            sd = sme_draws[sname]
                            sd.rectangle([sx, sy, sx + 144, sy + 18], fill=(0, 0, 0))
                            sd.text((sx + 4, sy + 3), f"{j+1:02d}{tag} {clip[:11]}", fill=(255, 255, 255))
            for kt, fn in key_stills.items():
                if kt not in saved_stills and t >= kt:
                    cv2.imwrite("result/" + fn, im, [cv2.IMWRITE_JPEG_QUALITY, 90])
                    saved_stills.add(kt)

            enc.stdin.write(im.tobytes())
        vid.release()
        print(f"CLIP {j+1:02d} {clip:18s} f={f0}..{f1} src_cnt={cnt}", flush=True)

    enc.stdin.close()
    assert enc.wait() == 0
    grid.save("result/Bridge-V3-review.jpg", quality=92)
    for sname, simg in sme_imgs.items():
        simg.save("result/" + sname, quality=88)

    with open("result/Bridge-V3.srt", "w") as srt:
        def tc(s):
            ms = round(s * 1000)
            return f"00:{ms//60000:02d}:{(ms//1000)%60:02d},{ms%1000:03d}"
        for idx, ln in enumerate(phrases):
            t_end = phrases[idx + 1][0][0] if idx + 1 < len(phrases) else 41.88
            srt.write(f"{idx+1}\n{tc(ln[0][0])} --> {tc(t_end)}\n{' '.join(x[2] for x in ln)}\n\n")
    print(f"DONE {out_mp4} ({n_frames/FPS:.2f}s, {len(SHOTS_B_V3)} shots, {len(phrases)} caption chunks)")


if __name__ == "__main__":
    FONT = Image.open("font.png").convert("RGBA")
    main()
