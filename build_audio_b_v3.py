#!/usr/bin/env python3
"""Audio mix for Bridge-V3 (44.32s):
  - Approved Brian narration (voice/b.mp3, en-US-BrianNeural +24%)
  - Real Minecraft Java 26.3 background music (music/game/wet_hands.ogg from 14.0s)
    mixed LOUD & unmistakably audible (RMS-calibrated ~6 dB under Brian, swelling to
    full warmth on the 2.5s ending payoff!)
  - Real punchy Mojang 26.3 SFX (fence gate open/close, axe sweep, layered wood break
    for chopping & boat smashing, crafting table take_result + wood_click, boat paddle
    & splash, empty chest open, diamond orb, levelup deed fanfare, villager cues, bells!)
  - Prints exact dB levels of voice, music-under-speech, and music-only tail so quiet
    mixes can NEVER pass silently!
"""
import json, math, subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000
PAYOFF_TAIL_S = 2.54


def raw(name):
    return np.frombuffer(
        sp.check_output(["ffmpeg", "-loglevel", "error", "-i", str(name), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]),
        "<f4",
    )


def raw_stereo(name):
    arr = np.frombuffer(
        sp.check_output(["ffmpeg", "-loglevel", "error", "-i", str(name), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]),
        "<f4",
    )
    return arr.reshape(-1, 2)


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))) + 1e-9)


def db(x):
    return round(20.0 * math.log10(max(1e-6, rms(x))), 1)


def main():
    meta = json.loads(Path("voice/b.json").read_text())
    dur = (meta[-1]["offset"] + meta[-1]["duration"]) / 1e7 + PAYOFF_TAIL_S
    frames = math.ceil(dur * 60)
    n = frames * 800

    # 1. Voice front-and-center (RMS ~ -15 dBFS)
    v = raw("voice/b.mp3")[:n]
    v = v * (0.175 / rms(v))
    mix = np.zeros((n, 2), dtype=np.float32)
    mix[:len(v)] += v[:, None]

    vp = np.zeros(n, dtype=np.float32)
    vp[:len(v)] = np.abs(v)
    win = int(0.16 * SR)
    venv = np.convolve(vp, np.ones(win, dtype=np.float32) / win, mode="same")
    venv = np.clip(venv / max(1e-5, np.percentile(venv, 85)), 0.0, 1.0)

    # 2. REAL Minecraft background music: wet_hands.ogg starting at 14.0s (warm piano enters immediately!)
    bgm_key = "music/game/wet_hands"
    bgm_path = Path("sound") / (bgm_key + ".ogg")
    assert bgm_path.exists(), f"Missing Minecraft music: {bgm_path}"
    full_bgm = raw_stereo(str(bgm_path))
    start_idx = int(14.0 * SR)
    seg = full_bgm[start_idx:]
    if len(seg) < n:
        reps = int(math.ceil(n / len(seg)))
        seg = np.tile(seg, (reps, 1))
    seg = seg[:n].copy()
    # Normalize music bed by RMS directly to 0.095 (~ -20.4 dBFS -> super audible under Brian!)
    seg *= (0.095 / rms(seg))
    # Gentle musical ducking (never buries it!): 0.85 during speech (~ -21.8 dBFS), 1.45 between/ending (~ -17 dBFS)
    duck = 1.25 - 0.40 * np.clip(venv, 0.0, 1.0)
    # Brief dramatic dip right on the laughing reveal (35.5-37.3s), then warm lift on payoff!
    a, b = int(35.5 * SR), int(37.3 * SR)
    if b < n:
        duck[a:b] *= 0.65
    c = int(41.5 * SR)
    if c < n:
        duck[c:] = 2.15
    fi = min(n, int(0.25 * SR))
    duck[:fi] *= np.linspace(0.6, 1.0, fi)
    fo = min(n, int(0.65 * SR))
    duck[-fo:] *= np.linspace(1.0, 0.0, fo)
    bgm = seg * duck[:, None]
    mix += bgm

    # 3. Real, LOUD, punchy Mojang 26.3 SFX (normalized by blended peak+RMS so short wood snaps really hit!)
    sfx_bus = np.zeros((n, 2), dtype=np.float32)

    def find(key):
        p = Path("sound") / (key + ".ogg")
        return raw(str(p)) if p.exists() else None

    def hit(t_s, key, gain=0.45, rate=1.0, secs=0.95):
        dat = find(key)
        if dat is None:
            print("missing sfx:", key, flush=True)
            return
        fx = np.interp(np.arange(0, min(len(dat), secs * SR), rate), np.arange(len(dat)), dat).astype(np.float32)
        j = int(round(t_s * SR))
        if j < 0 or j >= n:
            return
        fx = fx[:n - j]
        ln = len(fx)
        fx *= np.minimum(1.0, np.arange(ln)[::-1] / max(1, min(int(0.10 * SR), ln // 3)))
        # Normalize punchy transients strongly so phone speakers feel every chop/smash/click!
        denom = max(0.02, 0.55 * float(np.abs(fx).max()) + 0.45 * rms(fx) * 3.0)
        sfx_bus[j:j + ln] += (fx[:, None] * (gain / denom))

    def smash(t_s, g=0.58):
        # Real axe swing whoosh + triple-layered crunching oak boat break!
        hit(max(0.0, t_s - 0.14), "entity/player/attack/sweep1", g * 0.72, 1.05, 0.45)
        hit(t_s, "dig/wood4", g, 0.88, 0.55)
        hit(t_s + 0.03, "dig/wood2", g * 0.85, 0.76, 0.55)
        hit(t_s + 0.08, "dig/wood3", g * 0.70, 1.15, 0.50)

    def chop(t_s, g=0.52):
        hit(max(0.0, t_s - 0.10), "entity/player/attack/weak1", g * 0.65, 1.1, 0.35)
        hit(t_s, "dig/wood1", g, 1.0, 0.45)

    def craft(t_s, g=0.50):
        hit(t_s, "random/wood_click", g * 0.85, 1.05, 0.35)
        hit(t_s + 0.06, "ui/loom/take_result1", g, 1.0, 0.55)
        hit(t_s + 0.10, "random/pop", g * 0.70, 1.15, 0.30)

    hits = [
        # 0.00-4.55: opening diamond + real fence gate open!
        (0.38, "random/orb", 0.48, 1.05),
        (1.08, "block/fence_gate/open1", 0.58, 1.00),
        (1.85, "step/wood1", 0.28, 1.05),
        (2.15, "step/wood2", 0.28, 1.00),
        # 4.55-6.66: gate slams shut!
        (4.60, "block/fence_gate/close1", 0.64, 0.92),
        (5.12, "note/bass", 0.44, 0.92),
        # 6.66-9.18: chop tree + craft boat!
        (6.88, "dig/wood1", 0.52, 1.00),
        (7.24, "dig/wood2", 0.54, 1.06),
        (7.52, "dig/wood3", 0.50, 0.92),
        # 9.18-14.13: splash, paddle around, girl boards!
        (9.28, "random/splash", 0.54, 1.00),
        (9.65, "entity/boat/paddle_water1", 0.38, 1.00),
        (10.00, "entity/boat/paddle_water2", 0.36, 1.05),
        (12.82, "random/orb", 0.44, 1.18),
        (13.20, "entity/boat/paddle_water1", 0.34, 1.08),
        # 14.13-17.55: queue footsteps + empty bridge sigh
        (14.55, "step/wood2", 0.28, 1.00),
        (14.90, "step/wood1", 0.28, 1.08),
        (16.65, "mob/villager/no2", 0.42, 1.00),
        # 17.55-19.44: fast 1-2-3-4-5 diamond pop countdown!
        (17.58, "random/pop", 0.36, 0.94),
        (17.68, "random/pop", 0.36, 1.02),
        (17.78, "random/pop", 0.38, 1.10),
        (17.88, "random/pop", 0.38, 1.18),
        (17.98, "random/pop", 0.42, 1.28),
        # 19.44: hero accepts (+5 diamonds!)
        (19.60, "random/orb", 0.52, 1.05),
        (19.72, "random/orb", 0.42, 1.26),
        # 22.08: owner joy jump
        (22.42, "step/wood1", 0.34, 1.12),
        # 24.85: boat #2 splash
        (25.12, "random/splash", 0.54, 1.05),
        # 26.15: sale #2
        (26.15, "random/orb", 0.46, 1.08),
        # 27.55: sale #3
        (27.55, "random/orb", 0.46, 1.12),
        # 31.12: REAL empty chest open!
        (31.22, "block/chest/open", 0.60, 0.96),
        (31.55, "mob/villager/no2", 0.38, 0.90),
        # 33.48: SOLD! bridge deed fanfare
        (33.58, "random/levelup", 0.54, 1.00),
        # 35.52: cheeky laugh + jump bounce!
        (35.72, "mob/villager/no2", 0.36, 1.28),
        (36.42, "step/wood1", 0.34, 1.20),
        # 37.62: 5 saved planks + launch final boat!
        (39.92, "random/splash", 0.52, 1.00),
        (41.10, "random/orb", 0.48, 1.15),
        (41.60, "entity/boat/paddle_water1", 0.38, 1.00),
        (42.20, "note/bell", 0.48, 1.00),
        (42.65, "note/bell", 0.42, 1.26),
    ]
    for t_s, key, g, r in hits:
        hit(t_s, key, g, r)

    # Dedicated signature Minecraft action sounds!
    chop(6.88, 0.56)
    craft(8.22, 0.56)
    smash(21.40, 0.64)     # boat #1 smashed!
    chop(24.06, 0.54)      # still has a tree chop!
    craft(24.85, 0.48)     # craft boat #2!
    smash(26.82, 0.62)     # boat #2 smashed!
    smash(28.92, 0.62)     # boat #3 smashed!
    # Bridge demolition rapid wood breaking!
    for dt in (34.62, 34.78, 34.96, 35.14, 35.30):
        chop(dt, 0.52)
    craft(39.18, 0.56)     # final 5-plank boat craft!

    # Gentle water bed under river crossings
    for wt in (9.2, 25.2, 34.7, 40.0, 42.1):
        hit(wt, "liquid/water", 0.14, 1.0, secs=1.8)

    # Soft clip SFX bus & combine cleanly
    sfx_bus = np.clip(sfx_bus, -0.78, 0.78)
    mix += sfx_bus
    mix = np.tanh(mix * 1.12) * 0.94

    # Log exact dB balance & guard against buried music!
    v_db = db(v)
    m_speech_db = db(bgm[:int(40.0 * SR)])
    m_tail_db = db(bgm[int(42.1 * SR):int(44.0 * SR)])
    sfx_db = db(sfx_bus)
    print(f"AUDIO BALANCE -> voice={v_db} dBFS | bgm_speech={m_speech_db} dBFS | bgm_tail={m_tail_db} dBFS | sfx_bus={sfx_db} dBFS", flush=True)
    assert m_speech_db > -25.0, f"BGM too quiet during speech: {m_speech_db} dBFS"
    assert m_tail_db > -24.0, f"BGM too quiet on tail: {m_tail_db} dBFS"

    sf.write("b_v3.wav", mix, SR, subtype="PCM_24")
    print(f"WROTE b_v3.wav ({n/SR:.2f}s, real wet_hands.ogg + {len(hits)+13} punchy Mojang 26.3 SFX)")


if __name__ == "__main__":
    main()
