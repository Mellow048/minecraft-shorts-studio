import json, math, subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000
PAYOFF_TAIL_S = 2.14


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


from clarify import when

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

    full_bgm = raw_stereo("chase.wav")
    start_idx = 0
    seg = full_bgm[start_idx:]
    if len(seg) < n:
        reps = int(math.ceil(n / len(seg)))
        seg = np.tile(seg, (reps, 1))
    seg = seg[:n].copy()
    # Normalize music bed by RMS directly to 0.088 (~ -20.4 dBFS -> super audible under Brian!)
    seg *= (0.088 / rms(seg))
    # Gentle musical ducking (never buries it!): 0.85 during speech (~ -21.8 dBFS), 1.45 between/ending (~ -17 dBFS)
    duck = 1.25 - 0.40 * np.clip(venv, 0.0, 1.0)
    # Brief dramatic dip right on the laughing reveal (35.5-37.3s), then warm lift on payoff!
    a, b = int(when(25.1) * SR), int(when(27.64) * SR)
    if b < n:
        duck[a:b] *= 0.65
    c = int(when(43.92) * SR)
    if c < n:
        duck[c:] = 1.32
    fi = min(n, int(0.25 * SR))
    duck[:fi] *= np.linspace(0.6, 1.0, fi)
    fo = min(n, int(0.65 * SR))
    duck[-fo:] *= np.linspace(1.0, 0.0, fo)
    duck[int(3.05*SR):int(3.6*SR)] *= .26
    duck[int(when(40.46)*SR):int(when(41.51)*SR)] *= .58
    bgm = seg * duck[:, None]
    mix += bgm

    # 3. Real, LOUD, punchy Mojang 26.3 SFX (normalized by blended peak+RMS so short wood snaps really hit!)
    sfx_bus = np.zeros((n, 2), dtype=np.float32)

    from functools import lru_cache
    @lru_cache(maxsize=48)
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

    # Prefer the event-specific sound. Related asset names differ between builds.
    cues=[
      (["entity/player/attack/sweep1","entity/player/attack/sweep2"],[.12,2.89,4.49,7.78,8.26,10.37,12.82,14.96,22.34,26.33,33.53,35.84,39.92,42.01,42.46],.39),
      (["step/stone1","step/stone2","step/stone3","step/stone4"],[3.65,3.84,4.03,4.23,4.43,4.65,4.85,5.04,5.24,5.44,5.65,5.86,6.07,6.28,7.51,7.74,8.11,16.5,16.77,17.03,17.34,19,19.25,20.13,20.6,21.15,28.85,30.49,30.72,30.97,31.2,31.41,31.6,31.81,32,32.25,32.44,32.67,32.91,33.14,33.37,34.8,35.06,35.32,39,39.27,41.73,41.94],.28),
      (["damage/hit1","damage/hit2","damage/hit3"],[3.07,8.3,22.58,26.62,40.10,42.17],.57),
      (["entity/player/attack/strong1","entity/player/attack/crit1","dig/stone1"],[3.1,8.32,22.62,26.65,40.16,42.18],.4),
      (["random/click"],[.11,.69,1.84,6.92,9.02,10.19,11.16,12.2,13,14.02,15.16,17.91,19.6,23.54,25.08,25.73,27.86,30.47,31.31,37.62],.34),
      (["random/pop"],[.89,6.95,16.5,17.93,19.69,27.96,37.65,38.69],.265),
      (["random/orb"],[1.85,7.06,9.09,17.96,28.08,37.75,40.62,44.91],.315),
      (["random/break"],[3.22,8.62,26.8,40.5],.40),
      (["random/fizz"],[3.39,8.79,26.94,44.01,44.36],.375),
      (["liquid/lavapop","liquid/lava"],[.49,4.26,5.7,8.33,13.92,20.07,23.67,28.1,34.88,39.2,43.74,44.44],.205),
      (["item/totem/use","random/totem","random/levelup"],[40.55],.59),
      (["random/splash"],[44.03],.38),
      (["random/levelup"],[44.73],.28)
    ]
    cues.extend([
        (["item/book/page_turn1","item/book/page_turn2","item/book/page_turn3"],[9.04,10.34,11.25],.49),
        (["entity/player/attack/sweep1"],[4.91,7.98,35.24],.42),
        (["random/click"],[6.87,9.82,10.94,19.62,20.07,20.53,21,21.45,21.9,27.79],.41),
        (["step/stone2","step/stone3"],[3.8,4.26,4.61,5.09,5.47,5.79,6.21,33.7,34.35,34.81,35.3],.32),
        (["random/pop"],[6.95,9.87,11.03,19.86,27.91],.32)
    ])
    hits=[]
    fallbacks=[]
    for options,ts,gain in cues:
        choices=[key for key in options if find(key) is not None]
        if not choices:
            fallbacks.append(options[0])
            choices=["random/pop"]
        for i,t in enumerate(ts):
            key=choices[i%len(choices)]
            hit(when(t),key,gain,.89+.06*(i%4),1.75 if t==40.55 else .67)
            hits.append((when(t),key))
    Path('result/foley.json').write_text(json.dumps(sorted(hits),indent=2))
    Path("result/mix.json").write_text(json.dumps(dict(voice=db(v),music=db(bgm),effects=db(sfx_bus),hits=len(hits),substitutions=fallbacks)))
    sfx_bus = np.clip(sfx_bus, -0.78, 0.78)
    mix += sfx_bus
    mix = np.tanh(mix * 1.12) * 0.94

    # Log exact dB balance & guard against buried music!
    v_db = db(v)
    m_speech_db = db(bgm[:int(40.0 * SR)])
    m_tail_db = db(bgm[int(when(43.92) * SR):int(when(45.6) * SR)])
    sfx_db = db(sfx_bus)
    print(f"AUDIO BALANCE -> voice={v_db} dBFS | bgm_speech={m_speech_db} dBFS | bgm_tail={m_tail_db} dBFS | sfx_bus={sfx_db} dBFS", flush=True)
    assert m_speech_db > -25.0, f"BGM too quiet during speech: {m_speech_db} dBFS"
    assert m_tail_db > -38.0, f"BGM too quiet on tail: {m_tail_db} dBFS"

    sf.write("duel.wav", mix, SR, subtype="PCM_24")


if __name__ == "__main__":
    main()
