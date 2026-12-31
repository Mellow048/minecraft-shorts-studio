#!/usr/bin/env python3
"""The Diamond Doubler - McStoryTime Minecraft Short editor.

Native 720x1280 @ 60 fps, 43.567 s (32 punchy cuts):
  Hook: 1 diamond in -> 2 out, friend's "free diamonds" booth, whole stack.
  Under the floor: no machine, just a hopper chain into his hidden chest; my chest swap.
  Test: 55 of his own diamonds poured in and vanish -> his payout chest is empty,
        my chest has all 55, wall of 55, the machine doubled them after all!
  Tail: SWAP OR BAIT? comment hook.
"""
import html, json, math, re, subprocess as sp
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

cv2.setNumThreads(1)
W, H, FPS = 720, 1280, 60
PAYOFF_TAIL_S = 2.20
PLAN_START = {"doubler_hook": 0.0, "doubler_under": 9.0, "doubler_test": 25.3}
CUTS = json.loads(Path("doubler_cuts.json").read_text())

GOLD = "#ffe455"
CYAN = "#68ffff"
RED = "#ff5d52"
GREEN = "#72ff80"
WHITE = "#ffffff"
DARK = "#0c0a18"

FONT = None


def init_font():
    global FONT
    if FONT is None:
        FONT = Image.open("font.png").convert("RGBA")
    return FONT


def build_clip_meta():
    meta = {}
    for plan, start in PLAN_START.items():
        data = json.loads(Path(f"plans/{plan}.json").read_text())
        for cam in data["cameras"]:
            meta[cam["name"]] = (plan, round(start + cam["from"] / 20.0, 4))
    return meta


CLIP_META = build_clip_meta()


def fetch_words():
    times = json.loads(Path("voice/b.json").read_text())
    meta = [(t["offset"] / 1e7 + 0.016, t["duration"] / 1e7, html.unescape(t["text"])) for t in times]
    script = Path("doubler.txt").read_text().split()
    assert len(times) == 157, len(times)
    assert len(script) == len(meta) == 157, (len(script), len(meta))
    ws = [(off, dur, word) for (off, dur, _), word in zip(meta, script)]
    assert ws[0][2] == "Drop" and ws[-1][2] == "bait?", (ws[0], ws[-1])
    voice_end = (times[-1]["offset"] + times[-1]["duration"]) / 1e7
    total_f = math.ceil((voice_end + PAYOFF_TAIL_S) * FPS)
    return ws, total_f, voice_end


def locate(clip_name):
    paths = list(Path("raw").rglob(f"{clip_name}.mp4"))
    if not paths:
        avail = sorted(p.stem for p in Path("raw").rglob("*.mp4"))
        raise RuntimeError(f"Missing clip '{clip_name}'. Available: {avail}")
    return str(max(paths, key=lambda p: p.stat().st_size))


def chunk_words(ws):
    chunks, line = [], []
    for t, dur, word in ws:
        if line and (len(line) >= 3 or len(" ".join([x[2] for x in line] + [word])) > 18 or t - line[-1][0] > 0.45):
            chunks.append(line)
            line = []
        line.append((t, dur, word))
        if word.endswith((".", "?", "!", ",")):
            chunks.append(line)
            line = []
    if line:
        chunks.append(line)
    return chunks


def hex_bgr(color):
    c = color.lstrip("#")
    return (int(c[4:6], 16), int(c[2:4], 16), int(c[0:2], 16))


# ----------------------------------------------------------------------------
# Pixel-font text
# ----------------------------------------------------------------------------
@lru_cache(maxsize=8000)
def render_line(words_tuple, active_idx, scale, active_hex, bounce_px=0, tight=False,
                color_all=None, max_w=640, outline=None):
    if outline is None:
        outline = 5 if tight else 9
    outline = max(5, int(outline) | 1)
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
                x += max(2, round(3.2 * scale))
                continue
            crop = g.crop((0, 0, box[2], 8)).resize(
                (max(1, round(box[2] * scale)), max(1, round(8 * scale))), Image.Resampling.NEAREST
            )
            wg.append((x, crop))
            x += crop.width + letter_gap
        glyph_runs.append((wi, wg))
        if wi < len(words_tuple) - 1:
            x += space_w
    if x > max_w and scale > 2.0:
        return render_line(words_tuple, active_idx, round(scale - 0.3, 2), active_hex,
                           bounce_px, tight, color_all, max_w, outline)
    pad = 4 if tight else 14
    top_pad = 0 if tight else 22
    cv = Image.new("RGBA", (max(1, x + pad * 2), max(1, round(8 * scale) + pad * 2 + top_pad)))
    for wi, wg in glyph_runs:
        col = color_all if color_all is not None else (active_hex if wi == active_idx else "white")
        dy = -bounce_px if wi == active_idx else 0
        for gx, gm in wg:
            cv.paste(col, (pad + gx, top_pad + pad + dy, pad + gx + gm.width, top_pad + pad + dy + gm.height), gm)
    border = 2 if tight else 3
    if outline > 9:
        border = max(3, round(outline * 0.33))
    vshift = 0 if tight else 1
    dil = cv.getchannel("A").filter(ImageFilter.MaxFilter(outline))
    out = Image.new("RGBA", cv.size)
    out.paste(DARK, (border, border + vshift, cv.width + border, cv.height + border + vshift), dil)
    out.paste(DARK, (0, 0, cv.width, cv.height), dil)
    out.alpha_composite(cv)
    return np.array(out)


def blend_rgba(frame, arr, x, y):
    h, w = arr.shape[:2]
    fh, fw = frame.shape[:2]
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(fw, int(x) + w), min(fh, int(y) + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = arr[y0 - int(y):y1 - int(y), x0 - int(x):x1 - int(x)]
    dst = frame[y0:y1, x0:x1]
    alpha = sub[:, :, 3:4].astype(np.float32) / 255.0
    dst[:] = (dst.astype(np.float32) * (1.0 - alpha) + sub[:, :, :3][:, :, ::-1].astype(np.float32) * alpha).astype(np.uint8)


def paste_center(frame, arr, y_center):
    h, w = arr.shape[:2]
    fh, fw = frame.shape[:2]
    x = max(0, (fw - w) // 2) if fw >= w else 0
    y = max(0, min(fh - h, round(y_center - h / 2))) if fh >= h else 0
    blend_rgba(frame, arr, x, y)


def paste_at(frame, arr, cx, cy):
    h, w = arr.shape[:2]
    blend_rgba(frame, arr, round(cx - w / 2), round(cy - h / 2))


def scaled_rgba(arr, factor):
    if abs(factor - 1.0) < 0.015:
        return arr
    h, w = arr.shape[:2]
    nh, nw = max(1, round(h * factor)), max(1, round(w * factor))
    return cv2.resize(arr, (nw, nh), interpolation=cv2.INTER_NEAREST)


def pop_factor(t, t_start, dur=0.24):
    if t < t_start:
        return 0.0
    u = min(1.0, (t - t_start) / dur)
    c1 = 1.4
    c3 = c1 + 1.0
    return max(0.0, 1.0 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2)


def stamp(im, words, cx, cy, scale, color, active_idx=0, bounce=0, color_all=None,
          pop=None, max_w=640, outline=None):
    arr = render_line(tuple(words), active_idx, scale, color, bounce, False, color_all, max_w, outline)
    if pop is not None:
        if pop <= 0.0:
            return
        arr = scaled_rgba(arr, pop)
    paste_at(im, arr, cx, cy)


def text_at(im, words, cx, cy, scale=4.6, color=GOLD, color_all=None, max_w=640):
    arr = render_line(tuple(words), 0, scale, color, 0, True, color_all, max_w)
    paste_at(im, arr, cx, cy)


# ----------------------------------------------------------------------------
# Oak signs
# ----------------------------------------------------------------------------
@lru_cache(maxsize=96)
def oak_board(words):
    front = Image.open("items/oak.png").convert("RGBA").crop((0, 0, 16, 8))
    width = max(310, min(608, len(words) * 31 + 94))
    plank = front.resize((184, 92), Image.Resampling.NEAREST).convert("RGB")
    wood = Image.new("RGB", (width, 92))
    for offset in range(0, width, 184):
        wood.paste(plank, (offset, 0))
    patch = np.array(wood)[:, :, ::-1].copy()
    patch[:5] = np.minimum(patch[:5] * 1.23, 255).astype(np.uint8)
    patch[-7:] = (patch[-7:] * 0.55).astype(np.uint8)
    patch[:, :5] = (patch[:, :5] * 0.8).astype(np.uint8)
    patch[:, -5:] = (patch[:, -5:] * 0.55).astype(np.uint8)
    a = render_line((words,), 0, 4.85, "#ffffff", 0, True, "#ffffff", width - 70)
    keep = (a[:, :, 0] > 192) & (a[:, :, 3] > 160)
    yy, xx = np.where(keep)
    keep = keep[yy.min():yy.max() + 1, xx.min():xx.max() + 1]
    k, l = keep.shape
    y = round(42 - k / 2)
    x = round(width / 2 - l / 2)
    assert x >= 5 and y >= 3, (words, width, x, y, k, l)
    patch[y:y + k, x:x + l][keep] = (15, 22, 34)
    return patch


def sign(im, words, y=140):
    b = oak_board(words)
    h, w = b.shape[:2]
    x = (im.shape[1] - w) // 2
    yy = round(y - h / 2)
    cv2.rectangle(im, (x - 4, yy - 4), (x + w + 3, yy + h + 4), (15, 16, 24), -1)
    im[yy:yy + h, x:x + w] = b


# ----------------------------------------------------------------------------
# Callout
# ----------------------------------------------------------------------------
def zpt(x, y, z):
    return (360.0 + z * (x - 360.0), 640.0 + z * (y - 640.0))


def callout(im, words, label, target, color=GOLD, scale=4.8, arrow_width=6):
    arr = render_line((words,), 0, scale, color, 0, True, color, 480)
    lx, ly = label
    paste_at(im, arr, lx, ly)
    m = arr.shape[0]
    sx, sy = float(lx), float(ly + m * 0.24)
    tx, ty = float(target[0]), float(target[1])
    dx, dy = tx - sx, ty - sy
    length = math.hypot(dx, dy)
    if length < 1:
        return
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    sx2, sy2 = sx + ux * 12.0, sy + uy * 12.0
    ex, ey = tx - ux * 14.0, ty - uy * 14.0
    col = hex_bgr(color)
    dark = (20, 16, 12)
    cv2.line(im, (round(sx2), round(sy2)), (round(ex), round(ey)), dark, arrow_width + 6, cv2.LINE_AA)
    cv2.line(im, (round(sx2), round(sy2)), (round(ex), round(ey)), col, arrow_width, cv2.LINE_AA)
    head, half = 22.0, 13.0
    bx, by = tx - ux * head, ty - uy * head
    outer = np.array([
        [tx + ux * 6.0, ty + uy * 6.0],
        [bx + px * (half + 6.0) - ux * 4.0, by + py * (half + 6.0) - uy * 4.0],
        [bx - px * (half + 6.0) - ux * 4.0, by - py * (half + 6.0) - uy * 4.0],
    ], dtype=np.float32)
    inner = np.array([[tx, ty], [bx + px * half, by + py * half], [bx - px * half, by - py * half]], dtype=np.float32)
    cv2.fillPoly(im, [np.round(outer).astype(np.int32)], dark, cv2.LINE_AA)
    cv2.fillPoly(im, [np.round(inner).astype(np.int32)], col, cv2.LINE_AA)


# ----------------------------------------------------------------------------
# Real 26.3 chest GUI (generic_54.png) + pixel text
# ----------------------------------------------------------------------------
@lru_cache(maxsize=1)
def gui_tex():
    img = Image.open("items/generic_54.png").convert("RGBA").crop((0, 0, 176, 222)).resize((352, 444), Image.Resampling.NEAREST)
    return np.asarray(img)


@lru_cache(maxsize=1)
def diamond_sprite():
    return np.asarray(Image.open("items/diamond.png").convert("RGBA").resize((32, 32), Image.Resampling.NEAREST))


def mc_text_width(text, px=2.0):
    x = 0
    gap = max(1, round(1.0 * px))
    for ch in text:
        if ch == " ":
            x += round(4.0 * px)
            continue
        u, v = (ord(ch) % 16) * 8, (ord(ch) // 16) * 8
        g = FONT.crop((u, v, u + 8, v + 8)).getchannel("A")
        box = g.getbbox()
        if not box:
            x += round(3.0 * px)
            continue
        x += max(1, round(box[2] * px)) + gap
    return max(0, x - gap)


def draw_mc_text(im, text, x, y, px=2.0, rgb=(64, 64, 64), shadow=False):
    gap = max(1, round(1.0 * px))
    space = round(4.0 * px)
    cx = int(x)
    for ch in text:
        if ch == " ":
            cx += space
            continue
        u, v = (ord(ch) % 16) * 8, (ord(ch) // 16) * 8
        g = FONT.crop((u, v, u + 8, v + 8)).getchannel("A")
        box = g.getbbox()
        if not box:
            cx += round(3.0 * px)
            continue
        gw, gh = max(1, round(box[2] * px)), max(1, round(8 * px))
        gm = g.crop((0, 0, box[2], 8)).resize((gw, gh), Image.Resampling.NEAREST)
        mask = np.asarray(gm).astype(np.float32) / 255.0

        def put(tint, ox, oy):
            if ox < 0 or oy < 0 or ox + gw > im.shape[1] or oy + gh > im.shape[0]:
                return
            sub = im[oy:oy + gh, ox:ox + gw].astype(np.float32)
            col = np.array(tint[::-1], dtype=np.float32)
            im[oy:oy + gh, ox:ox + gw] = (sub * (1.0 - mask[:, :, None]) + col[None, None, :] * mask[:, :, None]).astype(np.uint8)

        if shadow:
            put(tuple(int(c * 0.25) for c in rgb), cx + round(px), int(y) + round(px))
        put(rgb, cx, int(y))
        cx += gw + gap


def gui_chest(im, gx, gy, title, item=False, count=None):
    blend_rgba(im, gui_tex(), gx, gy)
    # Vanilla container title at (8, 6) in the 176x222 texture, x2; top_pad=0.
    draw_mc_text(im, title, gx + 16, gy + 12, px=2.0, rgb=(64, 64, 64), shadow=False)
    if item:
        cx, cy = gx + 32, gy + 52
        blend_rgba(im, diamond_sprite(), cx - 16, cy - 16)
        if count is not None:
            s = str(count)
            tw = mc_text_width(s, 2.0)
            draw_mc_text(im, s, cx + 20 - tw, cy - 2, px=2.0, rgb=(255, 255, 255), shadow=True)


def flash(im, t, t0, color_bgr=(68, 228, 255), strength=0.24, decay=11.0, dur=0.22):
    dt = t - t0
    if 0.0 <= dt < dur:
        z = math.exp(-dt * decay)
        im[:] = cv2.addWeighted(im, 1.0 - strength * z, np.full_like(im, color_bgr), strength * z, 0)


# ----------------------------------------------------------------------------
# Pure overlay pass (no captions here so cover frames stay clean)
# ----------------------------------------------------------------------------
def embellish(im, t, clip, t0, zoom=1.0):
    # ---------------- HOOK (0.0 - 9.19) ----------------
    if 0.08 <= t < 1.10:
        sign(im, "DOUBLE YOUR DIAMONDS", 140)
    if 1.68 <= t < 2.42:
        sign(im, "IT DOUBLES!", 140)
        if t >= 1.74:
            stamp(im, ("x2!",), 580, 244, 8.2, GOLD, color_all=GOLD, pop=pop_factor(t, 1.74))
    if 3.42 <= t < 4.25:
        sign(im, "1 IN", 140)
    if 4.25 <= t < 5.13:
        sign(im, "2 OUT!", 140)
    if 5.13 <= t < 6.75:
        sign(im, "DOUBLE-DIAMOND BOOTH", 140)
    if 6.75 <= t < 7.84:
        sign(im, "FREE DIAMONDS!", 140)
    if 7.90 <= t < 9.19:
        sign(im, "MY WHOLE STACK", 140)

    # ---------------- UNDER THE FLOOR (9.19 - 25.40) ----------------
    if 11.06 <= t < 11.66:
        sign(im, "NO MACHINE...", 140)
    if 11.66 <= t < 12.18:
        sign(im, "JUST A HOPPER!", 140)
    if 12.28 <= t < 14.38:
        sign(im, "HIDDEN HOPPER", 140)
    if 14.86 <= t < 15.95:
        sign(im, "STRAIGHT IN!", 140)
    if 16.44 <= t < 17.32:
        sign(im, "FEEDS THE NEXT", 140)
    if 17.92 <= t < 18.30:
        sign(im, "SECRET CHEST", 140)
    if 18.30 <= t < 18.55:
        sign(im, "HIS CHEST", 140)
    if 18.55 <= t < 19.44:
        sign(im, "UNDER HIS BOOTH", 140)
    if 19.50 <= t < 20.90:
        sign(im, "HIS REAL STASH", 140)
    if 20.97 <= t < 22.32:
        sign(im, "THE 2 WERE BAIT!", 140)
    # MY CHEST callouts (arrow targets track the affine push-in)
    if 23.25 <= t < 23.75:
        sign(im, "I SWAPPED THE CHEST!", 140)
    if 23.75 <= t < 24.38:
        tgt = zpt(292, 585, zoom)
        callout(im, "MY CHEST", (270, 435), tgt, color=GOLD, scale=4.8)
        sign(im, "NOW IT GOES HERE", 140)
    if 24.38 <= t < 25.36:
        tgt = zpt(230, 520, zoom)
        callout(im, "MY CHEST", (205, 440), tgt, color=GOLD, scale=4.8)
        sign(im, "NOW IT GOES HERE", 140)

    # ---------------- TEST (25.40 - 43.57) ----------------
    if 26.12 <= t < 26.65:
        sign(im, "TEST THE SCAM", 140)
    if 27.02 <= t < 28.06:
        sign(im, "HIS OWN DIAMONDS", 140)
    # pour55 live counter (28.22 -> 29.62)
    if 28.22 <= t < 29.62:
        u = min(1.0, (t - 28.22) / 1.00)
        n = min(55, 1 + int(u * 55.0))
        ink = GREEN if n >= 55 else GOLD
        phase = ((t - 28.22) * 55.0) % 1.0
        b = round(9 * math.sin(phase * math.pi)) if n < 55 else round(6 * math.sin((t - 29.22) * 2 * math.pi * 2.5))
        arr = render_line((str(n), "/", "55", "DIAMONDS"), 0, 5.5, ink, b, False, None, 640)
        paste_center(im, arr, 132)
    if 29.63 <= t < 30.33:
        stamp(im, ("VANISHED!",), 360, 178, 8.2, RED, color_all=RED, pop=pop_factor(t, 29.63))
    if 30.35 <= t < 31.44:
        sign(im, "HIS PAYOUT CHEST", 140)
    # Empty GUI #1
    if 31.44 <= t < 32.14:
        gui_chest(im, 184, 250, "HIS CHEST")
        stamp(im, ("EMPTY!",), 360, 472, 8.8, RED, color_all=RED, pop=pop_factor(t, 31.52))
    if 32.31 <= t < 33.32:
        sign(im, "CHECKED TWICE", 140)
    # Empty GUI #2
    if 33.32 <= t < 34.21:
        gui_chest(im, 184, 250, "HIS CHEST")
        stamp(im, ("STILL", "EMPTY!"), 360, 472, 6.8, RED, color_all=RED, pop=pop_factor(t, 33.46), max_w=330)
    # MY CHEST GUI with diamond + 55 (held 34.21 -> 35.35 = 1.14 s)
    if 34.21 <= t < 35.35:
        gui_chest(im, 184, 4, "MY CHEST", item=True, count=55)
    # 55-diamond wall live counter -> gold stamp + flash
    if 35.35 <= t < 35.95:
        u = (t - 35.35) / 0.60
        n = min(55, 1 + int(u * 55.0))
        ink = GREEN if n >= 55 else GOLD
        phase = ((t - 35.35) * 55.0 / 0.60) % 1.0
        b = round(8 * math.sin(phase * math.pi))
        arr = render_line((str(n), "/", "55", "DIAMONDS"), 0, 5.6, ink, b, False, None, 640)
        paste_center(im, arr, 112)
    if 35.95 <= t < 37.71:
        stamp(im, ("HIS", "55", "DIAMONDS!"), 360, 112, 5.8, GOLD, active_idx=1, color_all=GOLD,
              pop=pop_factor(t, 35.95), max_w=680)
    flash(im, t, 35.95, color_bgr=(56, 216, 255), strength=0.22)
    # double joke
    if 37.71 <= t < 38.05:
        sign(im, "NOT DOUBLED...", 100)
    if 38.05 <= t < 39.75:
        sign(im, "STOLEN BACK!", 100)
    if 38.13 <= t < 39.75:
        stamp(im, ("HIS", "55!"), 360, 235, 7.8, GOLD, color_all=GOLD, pop=pop_factor(t, 38.13))
    flash(im, t, 38.13, color_bgr=(56, 216, 255), strength=0.22)


# ----------------------------------------------------------------------------
# Captions + payoff tail
# ----------------------------------------------------------------------------
CYAN_WORDS = {"diamond", "diamonds", "fifty-five", "stack", "hopper", "doubles", "doubled", "machine", "chest", "free"}
RED_WORDS = {"bait", "empty", "vanished", "hidden", "no"}


def caption_index(t, phrases):
    idx = 0
    for i in range(1, len(phrases)):
        if t >= phrases[i][0][0] - 0.03:
            idx = i
        else:
            break
    return idx


def draw_captions(im, t, voice_end, phrases):
    if t <= voice_end + 0.03:
        pidx = caption_index(t, phrases)
        ln = phrases[pidx]
        ai = max(0, sum(u <= t + 0.025 for u, _, _ in ln) - 1)
        dt = max(0.0, t - ln[ai][0])
        b_px = round(14 * math.sin(min(1.0, dt / 0.16) * math.pi))
        hot = ln[ai][2].lower().strip(".,!?")
        ink = CYAN if hot in CYAN_WORDS else RED if hot in RED_WORDS else GOLD
        paste_center(im, render_line(tuple(x[2] for x in ln), ai, 6.3, ink, b_px), 955)
    else:
        # Clearer end hook
        phase = (t - voice_end) % 0.5
        if phase < 0.25:
            active, local = 0, phase / 0.25
        else:
            active, local = 2, (phase - 0.25) / 0.25
        b_px = round(14 * math.sin(min(1.0, local) * math.pi))
        paste_center(im, render_line(("SCAM", "OR", "SMART?"), active, 6.3, GREEN, b_px, False, GREEN), 960)


def zoomin(im, z):
    if z <= 1.00001:
        return im
    mat = np.float32([[z, 0, 360 * (1 - z)], [0, z, 640 * (1 - z)]])
    return cv2.warpAffine(im, mat, (720, 1280), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


# ----------------------------------------------------------------------------
# Thumbnail
# ----------------------------------------------------------------------------
def build_thumbnail(clean_bgr, out_path):
    """9:16 1080x1920 hook thumbnail from the subtitle-free doubles_react cover frame."""
    pil = Image.fromarray(clean_bgr[:, :, ::-1])
    pil = ImageEnhance.Color(pil).enhance(1.14)
    pil = ImageEnhance.Contrast(pil).enhance(1.06)
    arr = np.asarray(pil)[:, :, ::-1].astype(np.float32)
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - (w - 1) / 2.0) / (w / 2.0)
    ny = (yy - (h - 1) / 2.0) / (h / 2.0)
    r = np.sqrt(nx * nx + ny * ny) / math.sqrt(2.0)
    tt = np.clip((r - 0.46) / (0.98 - 0.46), 0.0, 1.0)
    tt = tt * tt * (3.0 - 2.0 * tt)
    arr *= (1.0 - 0.26 * tt)[:, :, None]
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    line1 = render_line(("IT", "DOUBLES?!"), 0, 17.0, GOLD, 0, False, GOLD, 1010, 21)
    line2 = render_line(("OR", "DOES", "IT?"), 0, 12.5, "#8ff6ff", 0, False, "#8ff6ff", 1010, 17)
    paste_center(arr, line1, 200)
    paste_center(arr, line2, 372)
    cv2.imwrite(out_path, arr, [cv2.IMWRITE_JPEG_QUALITY, 94])


# ----------------------------------------------------------------------------
# Counts evidence
# ----------------------------------------------------------------------------
def write_counts():
    plan = json.loads(Path("plans/doubler_test.json").read_text())
    props = plan.get("props", [])
    win = [p for p in props if re.fullmatch(r"win\d+", str(p.get("id", "")))]
    pour = [p for p in props if re.fullmatch(r"s\d+", str(p.get("id", "")))]
    assert len(win) == 55, len(win)
    assert len(pour) == 55, len(pour)
    start = PLAN_START["doubler_test"]

    def tick_s(prop, key="in"):
        return round(start + prop[key]["t"] / 20.0, 3)

    win_in = [tick_s(p) for p in win]
    win_out = [tick_s(p, "out") for p in win]
    pour_in = [tick_s(p) for p in pour]
    doc = {
        "pour55": {
            "props": len(pour),
            "prop_pop_window_s": [min(pour_in), max(pour_in)],
            "live_counter_window_s": [28.22, 29.62],
            "counter_reaches_55_s": 29.22,
            "counter_55_held_s": round(29.62 - 29.22, 2),
            "caption": "55 DIAMONDS",
        },
        "open_my_chest_gui": {
            "item": "diamond",
            "count": 55,
            "gui": "generic_54.png 352x444 at x=184,y=4, header MY CHEST (top_pad=0)",
            "visible_window_s": [34.21, 35.35],
            "held_s": round(35.35 - 34.21, 2),
        },
        "diamond_wall_55": {
            "props": len(win),
            "prop_pop_window_s": [min(win_in), max(win_in)],
            "prop_out_s": min(win_out),
            "wall_cut_window_s": [35.35, 37.71],
            "live_counter_window_s": [35.35, 35.95],
            "gold_label": "55 DIAMONDS!",
            "gold_label_window_s": [35.95, 37.71],
            "gold_label_held_s": round(37.71 - 35.95, 2),
        },
        "simultaneous_counts_ge_1s": True,
        "notes": "All 55 wall diamonds are visible at once from 36.15 s until 37.60 s while the gold 55 DIAMONDS! label stays up 35.95-37.71 s; the MY CHEST GUI shows diamond x55 for 1.14 s.",
        "source_plans": ["plans/doubler_test.json"],
    }
    Path("result/counts.json").write_text(json.dumps(doc, indent=2))
    return doc


# ----------------------------------------------------------------------------
# Main render
# ----------------------------------------------------------------------------
def main():
    init_font()
    Path("result").mkdir(exist_ok=True)
    ws, n_frames, voice_end = fetch_words()
    phrases = chunk_words(ws)
    assert len(phrases) == 66, len(phrases)
    print(f"voice_end={voice_end:.4f}s total={(voice_end + PAYOFF_TAIL_S):.4f}s frames={n_frames} chunks={len(phrases)}", flush=True)

    raw_qa = {}
    cut_meta = []
    for i, (t0, clip) in enumerate(CUTS):
        if clip not in CLIP_META:
            raise RuntimeError(f"clip {clip} not in plans")
        plan, ast = CLIP_META[clip]
        path = locate(clip)
        cap = cv2.VideoCapture(path)
        info = [round(cap.get(c), 3) for c in (3, 4, 5, 7)]
        cnt = round(info[3])
        hz = info[2]
        cap.release()
        assert info[0] == W and info[1] == H and hz >= 59.9 and cnt > 4, (clip, info)
        f0 = round(t0 * FPS)
        f1 = round(CUTS[i + 1][0] * FPS) if i + 1 < len(CUTS) else n_frames
        src_start = round((t0 - ast) * FPS)
        src_end = src_start + (f1 - f0 - 1)
        assert src_start >= 0 and src_start < cnt and src_end <= cnt + 3, (clip, src_start, src_end, cnt, t0, ast, f0, f1)
        raw_qa[f"{i:02d}_{clip}"] = {
            "path": path, "meta": info, "plan": plan, "plan_abs_start_s": ast,
            "cut_start_s": t0, "use_s": round((f1 - f0) / FPS, 3),
            "src_start_frame": src_start, "src_end_frame": src_end,
            "held_tail_frames": max(0, src_end - (cnt - 1)),
        }
        cut_meta.append((t0, clip, plan, ast, path, cnt, src_start, f0, f1))
    print(f"VERIFIED ALL {len(CUTS)} SHOTS", flush=True)
    Path("result/cameras.json").write_text(json.dumps(raw_qa, indent=2))
    counts_doc = write_counts()
    print("COUNTS:", json.dumps(counts_doc["diamond_wall_55"]), flush=True)

    out_mp4 = "result/TheDiamondDoubler.mp4"
    enc = sp.Popen([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "bgr24", "-video_size", f"{W}x{H}", "-framerate", str(FPS), "-i", "-",
        "-i", "result/doubler.wav",
        "-c:v", "libx264", "-crf", "17", "-threads", "3", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=8",
        "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart",
        out_mp4,
    ], stdin=sp.PIPE)

    cols = 6
    rows = math.ceil(len(CUTS) / cols)
    grid = Image.new("RGB", (cols * 144, rows * 256), (18, 18, 26))
    gdraw = ImageDraw.Draw(grid)
    sme_groups = [(lo, min(lo + 12, len(CUTS)), f"TheDiamondDoubler-sme-{k + 1}.jpg")
                  for k, lo in enumerate(range(0, len(CUTS), 12))]
    sme_imgs = {name: Image.new("RGB", (3 * 144, (hi - lo) * 256), (18, 18, 26)) for lo, hi, name in sme_groups}
    sme_draws = {name: ImageDraw.Draw(img) for name, img in sme_imgs.items()}

    key_stills = [
        (0.50, "st-01-0.50-hook.jpg"),
        (1.90, "st-02-1.90-it-doubles.jpg"),
        (2.80, "st-03-2.80-watch.jpg"),
        (3.80, "st-04-3.80-one-in.jpg"),
        (4.75, "st-05-4.75-two-out.jpg"),
        (5.65, "st-06-5.65-booth-geography.jpg"),
        (7.05, "st-07-7.05-free-diamonds.jpg"),
        (8.55, "st-08-8.55-whole-stack.jpg"),
        (10.20, "st-09-10.20-under-floor.jpg"),
        (11.35, "st-10-11.35-no-machine.jpg"),
        (12.90, "st-11-12.90-hopper.jpg"),
        (15.10, "st-12-15.10-straight-in.jpg"),
        (16.90, "st-13-16.90-feeds-next.jpg"),
        (17.95, "st-14-17.95-hidden-chest.jpg"),
        (18.45, "st-15-18.45-his-chest.jpg"),
        (19.90, "st-16-19.90-his-stash.jpg"),
        (21.50, "st-17-21.50-bait.jpg"),
        (23.90, "st-18-23.90-my-chest-swap.jpg"),
        (24.88, "st-19-24.88-swap-close.jpg"),
        (26.35, "st-20-26.35-test-machine.jpg"),
        (27.35, "st-21-27.35-his-own-diamonds.jpg"),
        (28.80, "st-22-28.80-pour55.jpg"),
        (29.90, "st-23-29.90-vanished.jpg"),
        (30.90, "st-24-30.90-payout-chest.jpg"),
        (31.65, "st-25-31.65-his-chest-empty.jpg"),
        (32.80, "st-26-32.80-checked-twice.jpg"),
        (33.55, "st-27-33.55-still-empty.jpg"),
        (34.60, "st-28-34.60-my-chest-55.jpg"),
        (36.30, "st-29-36.30-wall-55.jpg"),
        (38.35, "st-30-38.35-doubled-x2.jpg"),
        (42.30, "st-31-42.30-swap-or-bait.jpg"),
    ]
    ks_i = 0
    cover_saved = False
    saved_counts = {"frames": 0, "stills": 0}

    for j, (t0, clip, plan, ast, path, cnt, src_start, f0, f1) in enumerate(cut_meta):
        vid = cv2.VideoCapture(path)
        read = -1
        last_good = None
        nf_cut = f1 - f0
        dur = nf_cut / FPS
        dz = min(0.115, max(0.055, 0.030 * dur))
        for f in range(f0, f1):
            pos = src_start + (f - f0)
            while read < pos and read < cnt - 1:
                ok, frm = vid.read()
                assert ok, (clip, read, pos)
                read += 1
            if float(frm[::16, ::16].mean()) < 16 and last_good is not None:
                frm = last_good
            else:
                last_good = frm
            t = f / FPS
            phase = (f - f0) / max(1, nf_cut - 1)
            z = 1.0 + dz * phase
            im = zoomin(frm.copy(), z)

            if not cover_saved and clip == "doubles_react" and t >= 1.45:
                clean1080 = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
                cv2.imwrite("result/TheDiamondDoubler-clean.jpg", clean1080, [cv2.IMWRITE_JPEG_QUALITY, 94])
                cv2.imwrite("result/TheDiamondDoubler-cover.jpg", clean1080, [cv2.IMWRITE_JPEG_QUALITY, 94])
                build_thumbnail(clean1080, "result/TheDiamondDoubler-thumbnail.jpg")
                cover_saved = True

            embellish(im, t, clip, t0, zoom=z)
            draw_captions(im, t, voice_end, phrases)

            # Review grid + S/M/E sheets
            f_mid = (f0 + f1) // 2
            f_start = f0 + min(2, max(0, (nf_cut - 1) // 4))
            f_end = max(f0, f1 - 3)
            if f == f_mid:
                tile = Image.fromarray(cv2.resize(im, (144, 256))[:, :, ::-1])
                tx, ty = (j % cols) * 144, (j // cols) * 256
                grid.paste(tile, (tx, ty))
                gdraw.rectangle([tx, ty, tx + 144, ty + 18], fill=(0, 0, 0))
                gdraw.text((tx + 4, ty + 3), f"{j + 1:02d} {clip[:11]} {t0:.1f}", fill=(255, 255, 255))
            for col_i, (tag, target_f) in enumerate((("S", f_start), ("M", f_mid), ("E", f_end))):
                if f == target_f:
                    for lo, hi, sname in sme_groups:
                        if lo <= j < hi:
                            s_tile = Image.fromarray(cv2.resize(im, (144, 256))[:, :, ::-1])
                            sx, sy = col_i * 144, (j - lo) * 256
                            sme_imgs[sname].paste(s_tile, (sx, sy))
                            sd = sme_draws[sname]
                            sd.rectangle([sx, sy, sx + 144, sy + 18], fill=(0, 0, 0))
                            sd.text((sx + 4, sy + 3), f"{j + 1:02d}{tag} {clip[:11]}", fill=(255, 255, 255))
            while ks_i < len(key_stills) and t >= key_stills[ks_i][0] - 1e-9:
                cv2.imwrite("result/" + key_stills[ks_i][1], im, [cv2.IMWRITE_JPEG_QUALITY, 90])
                ks_i += 1
                saved_counts["stills"] += 1

            enc.stdin.write(im.tobytes())
            saved_counts["frames"] += 1
        vid.release()
        print(f"CLIP {j + 1:02d}/{len(CUTS)} {clip:16s} f={f0}..{f1} src={src_start}..{src_start + nf_cut - 1}/{cnt} z+{dz:.3f}", flush=True)

    enc.stdin.close()
    assert enc.wait() == 0, "ffmpeg encode failed"
    assert saved_counts["frames"] == n_frames, (saved_counts["frames"], n_frames)
    assert cover_saved, "cover frame not saved"
    assert ks_i == len(key_stills), (ks_i, len(key_stills))
    grid.save("result/TheDiamondDoubler-review.jpg", quality=92)
    for sname, simg in sme_imgs.items():
        simg.save("result/" + sname, quality=88)

    # SRT
    with open("result/TheDiamondDoubler.srt", "w") as srt:
        def tc(s):
            ms = round(s * 1000)
            return f"00:{ms // 60000:02d}:{(ms // 1000) % 60:02d},{ms % 1000:03d}"
        for idx, ln in enumerate(phrases):
            t_end = phrases[idx + 1][0][0] if idx + 1 < len(phrases) else voice_end
            srt.write(f"{idx + 1}\n{tc(ln[0][0])} --> {tc(t_end)}\n{' '.join(x[2] for x in ln)}\n\n")
    print(f"DONE {out_mp4} ({n_frames / FPS:.3f}s, {len(CUTS)} shots, {len(phrases)} caption chunks, {saved_counts['stills']} key stills)", flush=True)


if __name__ == "__main__":
    main()
