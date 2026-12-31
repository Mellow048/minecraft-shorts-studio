#!/usr/bin/env python3
"""Audio mix for Bridge-V3 (44.30s — includes +2.2s warm payoff tail after Brian finishes!):
  - Approved Brian narration (voice/b.mp3, en-US-BrianNeural +24%)
  - Original CC0/creator-owned 118 BPM marimba + Rhodes + bass + shaker instrumental
    (audible frame 0, ducked under voice, dipped on laugh reveal, warm swell & chime on payoff!)
  - Synced Mojang 26.3 SFX including 1-2-3-4-5 diamond pop countdown!
"""
import json, math, subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000
PAYOFF_TAIL_S = 2.54  # extends total runtime from 41.76s -> 44.30s!


def raw(name):
    return np.frombuffer(
        sp.check_output(["ffmpeg", "-loglevel", "error", "-i", str(name), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]),
        "<f4",
    )


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))) + 1e-9)


def make_original_instrumental(n, voice_env):
    beat = 60.0 / 118.0
    bar = beat * 4.0
    chords = [
        [261.63, 329.63, 392.00],  # C
        [196.00, 246.94, 293.66],  # G
        [220.00, 261.63, 329.63],  # Am
        [174.61, 220.00, 261.63],  # F
    ]
    bass_notes = [130.81, 98.00, 110.00, 87.31]
    mel_offsets = [0, 2, 1, 2, 0, 1, 2, 1]
    L = np.zeros(n, dtype=np.float32)
    R = np.zeros(n, dtype=np.float32)

    def add_tone(t0, dur, freq, amp, pan=0.0, decay=6.0, warm=False):
        i0 = int(t0 * SR)
        if i0 >= n:
            return
        ln = min(n - i0, int(dur * SR))
        tt = np.arange(ln, dtype=np.float32) / SR
        env = np.minimum(1.0, tt / 0.006) * np.exp(-tt * decay)
        if warm:
            sig = (np.sin(2 * math.pi * freq * tt) + 0.22 * np.sin(4 * math.pi * freq * tt)) * env * amp
        else:
            sig = (np.sin(2 * math.pi * freq * tt) + 0.18 * np.sin(2 * math.pi * freq * 3.98 * tt) * np.exp(-tt * 28.0)) * env * amp
        L[i0:i0 + ln] += sig * math.sqrt(max(0.0, 0.5 - pan * 0.45))
        R[i0:i0 + ln] += sig * math.sqrt(max(0.0, 0.5 + pan * 0.45))

    rng = np.random.default_rng(42)
    nbars = int(math.ceil(n / SR / bar)) + 1
    for bi in range(nbars):
        tb = bi * bar
        ci = bi % 4
        chord = chords[ci]
        for k, f in enumerate(chord):
            add_tone(tb, bar * 0.98, f, 0.036, pan=-0.25 + 0.25 * k, decay=1.45, warm=True)
        add_tone(tb, beat * 1.9, bass_notes[ci], 0.075, pan=0.0, decay=3.6, warm=True)
        add_tone(tb + beat * 2.0, beat * 1.8, bass_notes[ci] * 1.5 if bi % 2 else bass_notes[ci], 0.055, pan=0.0, decay=4.2, warm=True)
        for s in range(8):
            f = chord[mel_offsets[s]] * 2.0
            add_tone(tb + s * (beat * 0.5), 0.34, f, 0.048 if s % 2 == 0 else 0.034, pan=-0.35 if s % 2 == 0 else 0.35, decay=9.5)
        for s in range(4):
            i0 = int((tb + s * beat + beat * 0.5) * SR)
            ln = min(n - i0, int(0.045 * SR))
            if i0 < n and ln > 0:
                tt = np.arange(ln, dtype=np.float32) / SR
                sh = rng.standard_normal(ln).astype(np.float32) * np.exp(-tt * 75.0) * 0.012
                sh[1:] = sh[1:] - 0.85 * sh[:-1]
                L[i0:i0 + ln] += sh
                R[i0:i0 + ln] += sh

    # Resolve warmly on final C major chord chime during payoff tail!
    add_tone(42.2, 2.0, 523.25, 0.055, pan=-0.15, decay=1.4, warm=True)
    add_tone(42.2, 2.0, 659.25, 0.045, pan=0.15, decay=1.4, warm=True)
    add_tone(42.2, 2.0, 783.99, 0.040, pan=0.0, decay=1.4, warm=True)

    duck = 0.72 - 0.38 * np.clip(voice_env, 0.0, 1.0)
    a, b = int(35.3 * SR), int(37.5 * SR)
    if b < n:
        duck[a:b] *= 0.62
    c = int(41.5 * SR)
    if c < n:
        duck[c:] = np.clip(duck[c:] * 1.25, 0.0, 1.05)
    fo = min(n, int(0.55 * SR))
    duck[-fo:] *= np.linspace(1.0, 0.0, fo)
    return np.clip(np.stack([L * duck, R * duck], axis=1), -0.65, 0.65)


def main():
    meta = json.loads(Path("voice/b.json").read_text())
    dur = (meta[-1]["offset"] + meta[-1]["duration"]) / 1e7 + PAYOFF_TAIL_S
    frames = math.ceil(dur * 60)
    n = frames * 800

    v = raw("voice/b.mp3")[:n]
    v = v * (0.175 / rms(v))
    mix = np.zeros((n, 2), dtype=np.float32)
    mix[:len(v)] += v[:, None]

    vp = np.zeros(n, dtype=np.float32)
    vp[:len(v)] = np.abs(v)
    win = int(0.18 * SR)
    venv = np.convolve(vp, np.ones(win, dtype=np.float32) / win, mode="same")
    venv = np.clip(venv / max(1e-5, np.percentile(venv, 85)), 0.0, 1.0)
    mix += make_original_instrumental(n, venv) * 1.15

    def find(key):
        p = Path("sound") / (key + ".ogg")
        return raw(str(p)) if p.exists() else None

    def hit(t_s, key, g=0.14, rate=1.0, secs=0.80):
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
        fx *= np.minimum(1.0, np.arange(ln)[::-1] / max(1, min(int(0.12 * SR), ln // 3)))
        mix[j:j + ln] += fx[:, None] * (g / max(0.01, float(np.abs(fx).max())))

    hits = [
        (0.42, "random/orb", 0.16, 1.05),        # opening diamond handoff
        (1.18, "random/click", 0.15, 1.0),       # toll gate opens
        (4.62, "random/click", 0.17, 0.88),      # gate slams shut!
        (5.12, "note/bass", 0.14, 0.92),         # PAY AGAIN? beat
        (6.95, "dig/wood1", 0.16, 1.0),          # chop tree
        (7.35, "dig/wood2", 0.16, 1.08),
        (8.42, "random/pop", 0.15, 1.12),        # craft boat
        (9.32, "random/splash", 0.14, 1.0),
        (12.82, "random/orb", 0.13, 1.18),       # girl boards free
        (14.55, "step/wood2", 0.08, 1.0),
        (16.70, "mob/villager/no2", 0.12, 1.0),  # empty bridge sigh
        # 1-2-3-4-5 diamond pop countdown!
        (17.65, "random/pop", 0.11, 0.95),
        (17.85, "random/pop", 0.11, 1.03),
        (18.05, "random/pop", 0.11, 1.11),
        (18.25, "random/pop", 0.11, 1.19),
        (18.45, "random/pop", 0.13, 1.28),
        (19.65, "random/orb", 0.17, 1.05),       # sale #1 accepted (+5!)
        (21.45, "dig/wood4", 0.19, 0.88),        # smash #1!
        (22.45, "step/wood1", 0.09, 1.12),       # owner joy jump
        (24.08, "dig/wood1", 0.16, 1.05),
        (25.18, "random/splash", 0.15, 1.06),
        (26.20, "random/orb", 0.15, 1.08),       # sale #2
        (26.85, "dig/wood4", 0.18, 0.92),        # smash #2
        (27.55, "random/orb", 0.14, 1.12),       # sale #3 trade
        (28.95, "dig/wood4", 0.18, 0.90),        # smash #3
        (31.25, "random/chestopen", 0.17, 0.95), # empty chest!
        (33.62, "random/levelup", 0.16, 1.0),    # SOLD! deed handed over
        (34.72, "dig/wood3", 0.18, 0.90),        # tear bridge down!
        (35.05, "dig/wood2", 0.17, 0.98),
        (35.75, "mob/villager/no2", 0.10, 1.26), # laughing beat
        (36.45, "step/wood1", 0.09, 1.20),       # jump-crouch laugh bounce
        (37.98, "random/pop", 0.13, 1.0),        # 5 saved planks
        (39.32, "random/pop", 0.16, 1.18),
        (39.95, "random/splash", 0.14, 1.0),     # launch final boat
        (41.15, "random/orb", 0.15, 1.15),       # owner hops in!
        (42.20, "note/bell", 0.16, 1.00),        # warm payoff chime!
        (42.65, "note/bell", 0.13, 1.26),        # happy high resolve!
    ]
    for t_s, key, g, r in hits:
        hit(t_s, key, g, r)
    for wt in (9.2, 25.2, 34.7, 40.0, 42.1):
        hit(wt, "liquid/water", 0.04, 1.0, secs=1.8)

    mix = np.tanh(mix * 1.15) * 0.92
    sf.write("b_v3.wav", mix, SR, subtype="PCM_24")
    print(f"WROTE b_v3.wav ({n/SR:.2f}s, {len(hits)} SFX, original marimba/Rhodes instrumental)")


if __name__ == "__main__":
    main()
