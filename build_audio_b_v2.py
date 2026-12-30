#!/usr/bin/env python3
"""Audio mix for Bridge-V2:
  - Approved Brian narration (voice/b.mp3, en-US-BrianNeural +24%)
  - ORIGINAL cleared playful Minecraft-style marimba + electric piano + bass + shaker
    instrumental (100% synthesized in NumPy — CC0/creator-owned, zero copyright risk!)
  - Audible immediately on frame 0, gently ducked under Brian, lifting between lines
  - Synced Mojang 26.3 SFX tied to gate, diamonds, axe strikes, splashes, chest, deed & ride!
"""
import json, math, subprocess as sp, sys
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000


def raw(name):
    return np.frombuffer(
        sp.check_output(["ffmpeg", "-loglevel", "error", "-i", str(name), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]),
        "<f4",
    )


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))) + 1e-9)


def make_original_instrumental(n, voice_env):
    """Warm, upbeat, playful C-G-Am-F storybook marimba + soft Rhodes + plucked bass + shaker (118 BPM)."""
    t = np.arange(n, dtype=np.float32) / SR
    beat = 60.0 / 118.0  # ~0.508s per beat
    bar = beat * 4.0

    # Friendly chord progression: Cmaj, Gmaj, Amin, Fmaj
    chords = [
        [261.63, 329.63, 392.00],  # C4 E4 G4
        [196.00, 246.94, 293.66],  # G3 B3 D4
        [220.00, 261.63, 329.63],  # A3 C4 E4
        [174.61, 220.00, 261.63],  # F3 A3 C4
    ]
    bass_notes = [130.81, 98.00, 110.00, 87.31]  # C3 G2 A2 F2
    mel_offsets = [0, 2, 1, 2, 0, 1, 2, 1]       # playful 8th-note marimba pattern

    L = np.zeros(n, dtype=np.float32)
    R = np.zeros(n, dtype=np.float32)

    def add_tone(t0, dur, freq, amp, pan=0.0, decay=6.0, warm=False):
        i0 = int(t0 * SR)
        if i0 >= n:
            return
        ln = min(n - i0, int(dur * SR))
        tt = np.arange(ln, dtype=np.float32) / SR
        att = np.minimum(1.0, tt / 0.006)
        env = att * np.exp(-tt * decay)
        if warm:
            sig = (np.sin(2 * math.pi * freq * tt) + 0.22 * np.sin(4 * math.pi * freq * tt)) * env * amp
        else:
            # Wooden marimba overtone + crisp mallet click
            sig = (np.sin(2 * math.pi * freq * tt) + 0.18 * np.sin(2 * math.pi * freq * 3.98 * tt) * np.exp(-tt * 28.0)) * env * amp
        L[i0:i0 + ln] += sig * math.sqrt(max(0.0, 0.5 - pan * 0.45))
        R[i0:i0 + ln] += sig * math.sqrt(max(0.0, 0.5 + pan * 0.45))

    rng = np.random.default_rng(42)
    nbars = int(math.ceil(n / SR / bar)) + 1
    for bi in range(nbars):
        tb = bi * bar
        ci = bi % 4
        chord = chords[ci]
        # Soft sustained Rhodes chord pad
        for k, f in enumerate(chord):
            add_tone(tb, bar * 0.98, f, 0.036, pan=-0.25 + 0.25 * k, decay=1.45, warm=True)
        # Warm plucked bass on beats 1 and 3
        add_tone(tb, beat * 1.9, bass_notes[ci], 0.075, pan=0.0, decay=3.6, warm=True)
        add_tone(tb + beat * 2.0, beat * 1.8, bass_notes[ci] * 1.5 if bi % 2 else bass_notes[ci], 0.055, pan=0.0, decay=4.2, warm=True)
        # Bright marimba eighth-notes (audible on tiny phone speakers!)
        for s in range(8):
            idx = mel_offsets[s]
            f = chord[idx] * 2.0
            add_tone(tb + s * (beat * 0.5), 0.34, f, 0.048 if s % 2 == 0 else 0.034, pan=-0.35 if s % 2 == 0 else 0.35, decay=9.5)
        # Light subtle shaker on off-beats
        for s in range(4):
            i0 = int((tb + s * beat + beat * 0.5) * SR)
            ln = min(n - i0, int(0.045 * SR))
            if i0 < n and ln > 0:
                tt = np.arange(ln, dtype=np.float32) / SR
                sh = rng.standard_normal(ln).astype(np.float32) * np.exp(-tt * 75.0) * 0.012
                # Simple high-pass feel via first difference
                sh[1:] = sh[1:] - 0.85 * sh[:-1]
                L[i0:i0 + ln] += sh
                R[i0:i0 + ln] += sh

    # Duck gently under Brian's voice, lift naturally between lines & on ending!
    duck = 0.72 - 0.38 * np.clip(voice_env, 0.0, 1.0)
    # Give brief playful space right on the bridge demolition laugh/reveal (35.5-37.6s)
    a, b = int(35.3 * SR), int(37.5 * SR)
    if b < n:
        duck[a:b] *= 0.65
    # Warm ending lift for final boat ride
    c = int(39.7 * SR)
    if c < n:
        duck[c:] *= 1.18
    # Smooth fade-out last 0.45s
    fo = min(n, int(0.45 * SR))
    duck[-fo:] *= np.linspace(1.0, 0.0, fo)

    music = np.stack([L * duck, R * duck], axis=1)
    # Soft phone-friendly warmth (slight high-mid clarity)
    return np.clip(music, -0.65, 0.65)


def main():
    meta = json.loads(Path("voice/b.json").read_text())
    dur = (meta[-1]["offset"] + meta[-1]["duration"]) / 1e7 + 0.31
    frames = math.ceil(dur * 60)
    n = frames * 800  # 48000 / 60 = 800 samples per frame

    v = raw("voice/b.mp3")[:n]
    v = v * (0.175 / rms(v))  # crisp front-and-center voice
    mix = np.zeros((n, 2), dtype=np.float32)
    mix[:len(v)] += v[:, None]

    # Build smooth voice-activity envelope for musical ducking
    vp = np.zeros(n, dtype=np.float32)
    vp[:len(v)] = np.abs(v)
    win = int(0.18 * SR)
    kern = np.ones(win, dtype=np.float32) / win
    venv = np.convolve(vp, kern, mode="same")
    venv = np.clip(venv / max(1e-5, np.percentile(venv, 85)), 0.0, 1.0)

    # Audible ORIGINAL cleared instrumental from frame 0!
    bgm = make_original_instrumental(n, venv)
    mix += bgm * 1.15

    # Synced Mojang 26.3 SFX keyed to Brian's exact action beats!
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
        (4.62, "random/click", 0.16, 0.90),      # gate slams shut again!
        (5.12, "note/bass", 0.13, 0.92),         # PAY AGAIN? beat
        (6.95, "dig/wood1", 0.16, 1.0),          # chop tree
        (7.35, "dig/wood2", 0.16, 1.08),         # chop log 2
        (8.42, "random/pop", 0.15, 1.12),        # 5 planks -> boat craft!
        (9.32, "random/splash", 0.14, 1.0),      # boat hits water
        (12.82, "random/orb", 0.13, 1.18),       # girl boards free ride
        (14.55, "step/wood2", 0.08, 1.0),        # village queue
        (16.70, "mob/villager/no2", 0.12, 1.0),  # empty bridge sigh
        (18.95, "random/orb", 0.16, 1.02),       # sale #1 5 diamonds received
        (21.15, "dig/wood4", 0.19, 0.88),        # axe smashes boat #1!
        (22.45, "step/wood1", 0.08, 1.1),        # owner jumps for joy
        (24.08, "dig/wood1", 0.16, 1.05),        # still have a tree chop
        (25.18, "random/splash", 0.15, 1.06),    # boat #2 splashes!
        (26.20, "random/orb", 0.15, 1.08),       # sale #2 diamond
        (26.85, "dig/wood4", 0.17, 0.92),        # smash #2
        (28.55, "random/orb", 0.14, 1.12),       # sale #3 diamond
        (31.25, "random/chestopen", 0.16, 0.95), # empty chest opens!
        (33.62, "random/levelup", 0.16, 1.0),    # bridge SOLD! deed handed over
        (34.72, "dig/wood3", 0.18, 0.90),        # tear bridge down!
        (35.05, "dig/wood2", 0.17, 0.98),        # tear bridge down #2
        (35.75, "mob/villager/no2", 0.09, 1.25), # cheeky laugh beat
        (37.98, "random/pop", 0.13, 1.0),        # 5 saved planks reveal
        (39.32, "random/pop", 0.16, 1.18),       # boat crafted again!
        (39.95, "random/splash", 0.14, 1.0),     # launch final boat
        (41.22, "note/bell", 0.15, 1.05),        # friendly ending chime!
    ]
    for t_s, key, g, r in hits:
        hit(t_s, key, g, r)

    # Gentle water bed under the river crossings
    for wt in (9.2, 19.6, 25.2, 34.7, 40.0):
        hit(wt, "liquid/water", 0.04, 1.0, secs=1.8)

    # Soft limiter keeping transients crisp without clipping before loudnorm
    mix = np.tanh(mix * 1.15) * 0.92
    sf.write("b_v2.wav", mix, SR, subtype="PCM_24")
    print(f"WROTE b_v2.wav ({n/SR:.2f}s, {len(hits)} SFX, original marimba/Rhodes instrumental)")


if __name__ == "__main__":
    main()
