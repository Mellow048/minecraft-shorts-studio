"""The Diamond Doubler audio mix: hosted Brian voice + wet_hands BGM + Mojang 26.3 SFX."""
import json, math, subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000
PAYOFF_TAIL_S = 2.20
BGM_START_S = 14.0
BGM_KEY = "music/game/wet_hands"

# Literal sound keys (the workflow asset fetcher greps this file for these quoted keys).
SFX_KEYS = (
    "entity/player/attack/sweep1",
    "random/click", "random/pop", "random/orb", "random/levelup", "random/fizz", "random/wood_click",
    "note/pling", "note/bell",
    "step/wood1", "step/wood2", "step/wood3", "step/wood4", "step/wood5", "step/wood6",
    "block/vault/insert", "block/chest/open", "block/chest/close1",
    "block/wooden_trapdoor/close1", "block/iron_trapdoor/close1",
    "block/end_portal/eyeplace1", "block/end_portal/eyeplace2",
    "item/bundle/insert2", "item/bundle/insert3", "item/bundle/drop_contents3",
    "item/bundle/remove_one1", "item/bundle/remove_one2", "item/bundle/remove_one3",
    "tile/piston/in",
    "ui/toast/in", "ui/toast/challenge_complete",
)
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
    assert len(meta) == 157, len(meta)
    voice_end = (meta[-1]["offset"] + meta[-1]["duration"]) / 1e7
    dur = voice_end + PAYOFF_TAIL_S
    frames = math.ceil(dur * 60)
    n = frames * 800
    print(f"voice_end={voice_end:.3f}s total={dur:.3f}s frames={frames}", flush=True)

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

    # 2. Real wet_hands BGM from 14.0 s, bed at ~-20 dBFS with gentle ducking
    full_bgm = raw_stereo(Path("sound") / (BGM_KEY + ".ogg"))
    seg = full_bgm[int(BGM_START_S * SR):]
    if len(seg) < n:
        reps = int(math.ceil(n / len(seg)))
        seg = np.tile(seg, (reps, 1))
    seg = seg[:n].copy()
    seg *= (0.100 / rms(seg))
    duck = 1.25 - 0.40 * np.clip(venv, 0.0, 1.0)          # ~0.85 during speech (~ -21.4 dB), ~1.25 in gaps
    tail_s = voice_end + 0.08
    tail_idx = int(tail_s * SR)
    duck[tail_idx:] = 1.27                                 # payoff tail lift (~ -17.9 dBFS)
    fi = min(n, int(0.25 * SR))
    duck[:fi] *= np.linspace(0.55, 1.0, fi)
    fo = min(n, int(0.70 * SR))
    duck[-fo:] *= np.linspace(1.0, 0.0, fo)
    bgm = seg * duck[:, None]

    # The track's quiet passage under the payoff tail needs a little extra lift so
    # the finished BGM stem lands at -18.0 dBFS RMS between 41.5 s and 43.35 s.
    base_tail_db = db(bgm[int(41.5 * SR):int(43.35 * SR)])
    bgm[tail_idx:] *= 10.0 ** ((-18.0 - base_tail_db) / 20.0)
    mix += bgm

    # 3. Punchy Mojang 26.3 SFX (literal keys; fetched by workflow scan)
    sfx_bus = np.zeros((n, 2), dtype=np.float32)
    from functools import lru_cache

    @lru_cache(maxsize=64)
    def find(key):
        p = Path("sound") / (key + ".ogg")
        return raw(str(p)) if p.exists() else None

    hits = []
    missing = set()

    def hit(t_s, key, gain=0.32, rate=1.0, secs=0.75):
        dat = find(key)
        if dat is None:
            missing.add(key)
            print("missing sfx:", key, flush=True)
            return
        fx = np.interp(np.arange(0, min(len(dat), secs * SR), rate), np.arange(len(dat)), dat).astype(np.float32)
        j = int(round(t_s * SR))
        if j < 0 or j >= n:
            return
        fx = fx[:n - j]
        ln = len(fx)
        fx *= np.minimum(1.0, np.arange(ln)[::-1] / max(1, min(int(0.08 * SR), ln // 3)))
        denom = max(0.02, 0.55 * float(np.abs(fx).max()) + 0.45 * rms(fx) * 3.0)
        sfx_bus[j:j + ln] += (fx[:, None] * (gain / denom))
        hits.append((round(t_s, 3), key))

    # ---------------- PLAN A: hook + demo (0.0 - 9.5) ----------------
    hit(0.05, "entity/player/attack/sweep1", 0.36, 0.97)
    hit(0.10, "random/click", 0.24, 1.00)
    hit(0.10, "random/pop", 0.30, 1.02)
    hit(0.70, "random/orb", 0.34, 0.98)
    hit(0.70, "random/pop", 0.28, 1.05)
    hit(1.65, "random/orb", 0.34, 1.04)
    hit(1.65, "random/pop", 0.28, 1.08)
    hit(1.74, "random/levelup", 0.30, 0.95, 1.1)
    hit(1.74, "note/pling", 0.26, 1.00)
    hit(2.30, "random/click", 0.24, 0.98)
    hit(3.75, "entity/player/attack/sweep1", 0.36, 0.99)
    hit(3.85, "random/pop", 0.32, 0.96)
    hit(4.05, "block/vault/insert", 0.30, 1.00)
    hit(4.05, "random/orb", 0.36, 0.96)
    hit(4.20, "block/vault/insert", 0.30, 1.04)
    hit(4.20, "random/orb", 0.38, 1.02)
    hit(4.20, "note/pling", 0.24, 1.06)
    hit(4.40, "entity/player/attack/sweep1", 0.34, 1.01)
    hit(4.65, "random/click", 0.26, 1.02)
    hit(4.65, "random/orb", 0.32, 1.00)
    hit(4.75, "entity/player/attack/sweep1", 0.34, 0.95)
    for i, t in enumerate([5.60, 5.90, 6.40, 6.70, 7.10, 7.50]):
        hit(t, f"step/wood{1 + i % 6}", 0.15, 0.92 + 0.03 * (i % 3), 0.4)
    hit(6.95, "random/click", 0.20, 1.05)
    # whole stack pops (ticks 158 + 2i)
    for i in range(12):
        t = 7.90 + i * 0.10
        key = "random/orb" if i % 3 != 2 else "random/pop"
        hit(t, key, 0.26, 0.94 + 0.02 * (i % 4), 0.55)
    hit(7.90, "random/click", 0.22, 1.00)

    # ---------------- PLAN B: under the floor (9.0 - 25.7) ----------------
    for i, t in enumerate([9.08, 9.22, 9.36, 9.50]):
        hit(t, f"step/wood{2 + i % 4}", 0.20, 0.95 + 0.03 * (i % 3), 0.4)
    hit(9.80, "random/wood_click", 0.20, 1.00)
    hit(10.50, "step/wood1", 0.16, 1.00, 0.4)
    hit(10.72, "note/pling", 0.20, 0.92)
    hit(12.40, "block/vault/insert", 0.30, 0.98)
    hit(12.40, "random/click", 0.26, 0.95)
    hit(13.06, "random/pop", 0.26, 1.00)
    hit(14.55, "random/fizz", 0.26, 1.00)
    hit(14.55, "random/orb", 0.30, 0.94)
    hit(14.78, "tile/piston/in", 0.22, 1.05, 0.5)
    hit(14.95, "random/orb", 0.26, 0.90)
    hit(16.15, "item/bundle/insert2", 0.28, 1.00)
    hit(16.15, "random/pop", 0.26, 1.02)
    hit(16.72, "random/orb", 0.28, 1.00)
    hit(17.42, "item/bundle/insert3", 0.28, 1.00)
    hit(17.42, "random/pop", 0.26, 0.98)
    hit(17.95, "random/orb", 0.30, 0.96)
    hit(18.45, "block/vault/insert", 0.28, 1.00)
    hit(18.45, "random/orb", 0.32, 1.05)
    hit(19.50, "block/chest/open", 0.42, 1.00, 0.9)
    hit(19.55, "random/orb", 0.34, 1.00)
    hit(19.80, "random/orb", 0.34, 1.06)
    hit(19.80, "note/pling", 0.24, 1.10)
    hit(20.90, "random/pop", 0.20, 1.10)
    for i, t in enumerate([21.05, 21.20, 21.55, 21.70]):
        hit(t, f"step/wood{2 + i % 5}", 0.14, 0.94 + 0.03 * (i % 3), 0.4)
    hit(21.90, "random/orb", 0.26, 1.00)
    for i, t in enumerate([22.40, 22.52, 22.68, 22.80, 22.95, 23.07]):
        hit(t, f"step/wood{4 + i % 3}", 0.14, 0.92 + 0.04 * (i % 3), 0.4)
    hit(22.85, "random/orb", 0.24, 1.04)
    hit(23.26, "random/click", 0.24, 0.96)
    hit(23.36, "entity/player/attack/sweep1", 0.36, 0.98)
    hit(23.76, "tile/piston/in", 0.36, 0.95, 0.55)
    hit(23.76, "random/wood_click", 0.30, 1.05)
    hit(23.76, "note/pling", 0.22, 0.90)
    hit(23.95, "entity/player/attack/sweep1", 0.34, 1.02)
    hit(24.42, "random/orb", 0.34, 0.98)
    hit(24.50, "entity/player/attack/sweep1", 0.34, 0.96)
    hit(25.00, "block/vault/insert", 0.34, 1.00)
    hit(25.00, "random/levelup", 0.26, 1.05, 1.0)
    hit(25.30, "random/pop", 0.24, 1.02)

    # ---------------- PLAN C: test, empty chest, my chest, wall, joke (25.3 - 43.6) ----------------
    for i, t in enumerate([25.60, 25.90, 26.05]):
        hit(t, f"step/wood{5 - i % 3}", 0.14, 0.94 + 0.03 * i, 0.4)
    hit(26.00, "entity/player/attack/sweep1", 0.34, 1.00)
    for i in range(10):
        hit(26.72 + i * 0.05, "random/pop", 0.22, 0.95 + 0.015 * (i % 4), 0.45)
    hit(26.90, "random/orb", 0.28, 1.02)
    hit(27.00, "random/orb", 0.28, 0.96)
    hit(27.45, "step/wood3", 0.14, 1.00, 0.4)
    hit(27.60, "step/wood4", 0.14, 0.97, 0.4)
    # 55-diamond pour cascade (28.22 - 29.22)
    hit(28.22, "block/vault/insert", 0.32, 1.00)
    for i in range(9):
        hit(28.24 + i * 0.115, "random/pop", 0.24, 0.93 + 0.02 * (i % 5), 0.45)
    for i, t in enumerate([28.26, 28.50, 28.74, 28.98, 29.20]):
        hit(t, f"item/bundle/remove_one{1 + i % 3}", 0.30, 0.95 + 0.03 * (i % 3))
    for i, t in enumerate([28.45, 28.75, 29.05, 29.35, 29.62, 29.85]):
        hit(t, "random/fizz", 0.20, 0.96 + 0.02 * (i % 3))
    for i, t in enumerate([28.60, 28.90, 29.20, 29.50]):
        hit(t, "random/orb", 0.28, 0.92 + 0.04 * i)
    hit(28.40, "step/wood1", 0.14, 1.00, 0.4)
    hit(29.15, "step/wood2", 0.14, 0.96, 0.4)
    # vanished
    hit(29.62, "item/bundle/drop_contents3", 0.34, 0.98)
    hit(30.04, "block/end_portal/eyeplace1", 0.36, 1.00, 0.9)
    hit(30.04, "random/pop", 0.26, 1.05)
    # his payout chest
    hit(30.25, "random/pop", 0.22, 0.95)
    hit(30.38, "block/chest/open", 0.46, 0.98, 0.9)
    hit(30.42, "step/wood2", 0.14, 1.00, 0.4)
    hit(30.72, "step/wood3", 0.14, 0.96, 0.4)
    hit(31.20, "step/wood4", 0.14, 1.00, 0.4)
    # Empty. (GUI + stamp)
    hit(31.44, "ui/toast/in", 0.30, 1.00, 0.5)
    hit(31.55, "block/wooden_trapdoor/close1", 0.40, 0.95, 0.6)
    hit(31.55, "random/click", 0.28, 0.92)
    # He checked it twice.
    hit(32.22, "block/chest/open", 0.34, 1.04, 0.8)
    hit(32.30, "step/wood5", 0.14, 1.00, 0.4)
    hit(32.62, "step/wood1", 0.14, 0.96, 0.4)
    hit(32.68, "block/chest/close1", 0.32, 1.00, 0.7)
    hit(32.95, "step/wood2", 0.14, 1.00, 0.4)
    hit(33.25, "step/wood3", 0.14, 0.96, 0.4)
    # Still empty. (GUI + stamp again)
    hit(33.32, "ui/toast/in", 0.30, 0.95, 0.5)
    hit(33.32, "block/chest/open", 0.32, 0.96, 0.8)
    hit(33.46, "block/iron_trapdoor/close1", 0.36, 0.95, 0.6)
    hit(33.46, "random/click", 0.28, 0.95)
    hit(33.85, "step/wood4", 0.14, 1.00, 0.4)
    hit(33.95, "step/wood5", 0.14, 0.96, 0.4)
    # I opened my chest.
    hit(34.25, "block/chest/open", 0.46, 1.02, 0.9)
    hit(34.38, "entity/player/attack/sweep1", 0.34, 0.98)
    hit(34.45, "block/vault/insert", 0.32, 1.00)
    hit(34.45, "random/orb", 0.34, 0.96)
    for i in range(8):
        key = "random/orb" if i % 2 == 0 else "random/pop"
        hit(34.55 + i * 0.05, key, 0.26, 0.95 + 0.02 * (i % 4), 0.5)
    hit(34.68, "step/wood1", 0.14, 1.00, 0.4)
    hit(34.85, "random/levelup", 0.28, 1.02, 1.0)
    # 55 diamond wall
    hit(35.35, "random/levelup", 0.34, 0.98, 1.1)
    hit(35.35, "note/bell", 0.22, 1.05, 0.9)
    hit(35.35, "block/end_portal/eyeplace2", 0.26, 1.00, 0.9)
    for i in range(14):
        hit(35.36 + i * 0.06, "random/orb", 0.24, 0.88 + 0.025 * i, 0.5)
    hit(35.90, "entity/player/attack/sweep1", 0.34, 1.00)
    hit(36.74, "step/wood2", 0.20, 0.95, 0.45)
    hit(36.70, "random/orb", 0.28, 1.02)
    hit(36.95, "note/pling", 0.24, 1.00)
    hit(37.22, "note/pling", 0.24, 1.05)
    for i, t in enumerate([36.98, 37.20, 37.42]):
        hit(t, f"step/wood{3 + i % 3}", 0.13, 0.96 + 0.03 * i, 0.35)
    # The machine doubled my diamonds after all.
    hit(37.72, "random/click", 0.24, 1.00)
    for i, t in enumerate([37.98, 38.15, 38.35]):
        hit(t, f"step/wood{2 + i % 3}", 0.14, 0.96 + 0.02 * i, 0.4)
    hit(38.40, "random/orb", 0.28, 1.00)
    hit(38.62, "entity/player/attack/sweep1", 0.34, 1.00)
    hit(38.80, "random/orb", 0.26, 1.05)
    # Would you swap the chest, or fall for the bait?
    hit(39.74, "random/pop", 0.28, 1.00)
    hit(39.76, "random/pop", 0.22, 1.08)
    for i, t in enumerate([40.60, 40.72, 40.85, 41.15, 41.25]):
        hit(t, f"step/wood{5 - i % 3}", 0.14, 0.94 + 0.03 * (i % 3), 0.4)
    hit(41.50, "random/orb", 0.28, 1.00)
    hit(41.60, "ui/toast/challenge_complete", 0.30, 1.00, 1.2)
    hit(41.95, "step/wood1", 0.22, 0.95, 0.45)
    hit(42.20, "random/orb", 0.28, 1.04)
    hit(42.40, "step/wood2", 0.22, 0.98, 0.45)
    hit(42.55, "entity/player/attack/sweep1", 0.34, 0.98)
    hit(42.90, "note/pling", 0.22, 1.08)

    assert not missing, f"missing sfx: {sorted(missing)}"
    unknown = sorted({k for _, k in hits if k not in SFX_KEYS})
    assert not unknown, f"hits use keys outside SFX_KEYS manifest: {unknown}"
    hits.sort()
    # Exact dB balance of the finished stems (bgm measured before master saturation)
    v_db = db(v)
    m_speech_db = db(bgm[int(0.20 * SR):int(41.00 * SR)])
    m_tail_db = db(bgm[int(41.50 * SR):int(43.35 * SR)])
    sfx_db = db(sfx_bus)
    Path("result/foley.json").write_text(json.dumps(hits, indent=1))
    Path("result/mix.json").write_text(json.dumps(dict(
        voice=v_db, music=db(bgm), effects=sfx_db, hits=len(hits), missing=sorted(missing),
        bgm_key=BGM_KEY, bgm_start_s=BGM_START_S, total_s=round(dur, 3), frames=frames,
        bgm_speech_dbfs=m_speech_db, bgm_tail_dbfs=m_tail_db), indent=2))
    print(f"AUDIO BALANCE -> voice={v_db} dBFS | bgm_speech={m_speech_db} dBFS | bgm_tail={m_tail_db} dBFS | sfx_bus={sfx_db} dBFS | hits={len(hits)} | missing=0", flush=True)
    assert -21.0 <= m_speech_db <= -19.0, f"BGM speech level out of range (-21..-19): {m_speech_db}"
    assert -19.0 <= m_tail_db <= -17.0, f"BGM tail level out of range (-19..-17): {m_tail_db}"
    sfx_bus = np.clip(sfx_bus, -0.78, 0.78)
    mix += sfx_bus
    mix = np.tanh(mix * 1.12) * 0.94

    sf.write("result/doubler.wav", mix, SR, subtype="PCM_24")
    print(f"WROTE result/doubler.wav ({len(mix) / SR:.2f}s)", flush=True)


if __name__ == "__main__":
    main()
