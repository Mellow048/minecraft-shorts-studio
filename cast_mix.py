import json, math, subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000
PAYOFF_TAIL_S = 2.37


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


from cast_cut import edits,tail

def main():
    meta = json.loads(Path("voice/b.json").read_text())
    dur = (meta[-1]["offset"] + meta[-1]["duration"]) / 1e7 + PAYOFF_TAIL_S
    frames = math.ceil(dur * 60)
    n = frames * 800

    # 1. Voice front-and-center (RMS ~ -15 dBFS)
    v = raw("voice/main.wav")[:n]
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
        # Join on matching 4-bar boundaries using a short equal-power crossfade.
        jump = round(32*60/142*SR)
        point=int(51*SR); width=int(1.25*SR)
        if len(seg)>point+width:
            theta=np.linspace(0,np.pi/2,width)[:,None]
            bridge=seg[point:point+width]*np.cos(theta)+seg[point-jump:point-jump+width]*np.sin(theta)
            seg=np.concatenate((seg[:point],bridge,seg[point-jump+width:])).astype(np.float32)
        if len(seg)<n:seg=np.tile(seg,(reps,1))
    seg = seg[:n].copy()
    # Normalize music bed by RMS directly to 0.088 (~ -20.4 dBFS -> super audible under Brian!)
    seg *= (0.108 / rms(seg))
    # Gentle musical ducking (never buries it!): 0.85 during speech (~ -21.8 dBFS), 1.45 between/ending (~ -17 dBFS)
    duck = 1.25 - 0.40 * np.clip(venv, 0.0, 1.0)
    for j,(_,angle,*_) in enumerate(edits):
        if angle in ('pause','doubt','snag','myRod','buried','fear','think'):
            lo=int(edits[j][0]*SR)
            hi=int(edits[j+1][0]*SR)
            duck[lo:hi]*=.57
    c = int(tail*SR)
    duck[c:] = 1.28
    fi = min(n, int(0.25 * SR))
    duck[:fi] *= np.linspace(0.6, 1.0, fi)
    fo = min(n, int(0.65 * SR))
    duck[-fo:] *= np.linspace(1.0, 0.0, fo)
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
    # Event fractions are relative to the trimmed simulation, not guesses at narration length.
    events=[]
    def cue(index,progress,effect,gain=.47,rate=1,limit=.83):
        a=edits[index][0]; b=edits[index+1][0] if index+1<len(edits) else n/SR
        events.append((a+(b-a)*progress,effect,gain,rate,limit))
    for i,(_,angle,*_) in enumerate(edits):
        if angle in ('escape','hunt','low','sprint','hunter','blade','cliff','hide','peek','more','edge','leap','yank'):
            for f in (.09,.48,.83):
                cue(i,f,'step/wood2' if angle in ('more','edge','leap','yank') else 'step/grass1',.27,1.1-f*.25)
        if angle in ('melt','splash','sink','floatUp','survive','treasure','plummet','prize'):
            cue(i,.03,'liquid/lava',.31,.99,1.29)
            cue(i,.47,'liquid/lavapop',.43,1.04)
        if angle in ('leap','sprint','blind','under','survey','compare','side','castBack','cast','yank','three','rod','toss','sink'):
            cue(i,.03,'entity/player/attack/sweep1',.275,.92)
        if angle in ('cast','castBack'):cue(i,.28,'random/bow',.44,1.26)
        if angle in ('melt','splash','plummet'):cue(i,.61,'random/fizz',.6,.88)
        if angle in ('empty','quit','returning','over'):cue(i,.54 if angle!='returning' else .27,'random/click',.36,.87)
        if angle in ('dig','bore'):
            for f in (.13,.46,.81):cue(i,f,'dig/stone2',.43,.83+.51*f)
        if angle in ('bale','land','three'):cue(i,.53,'dig/grass2',.48,.78)
        if angle in ('plank','more'):cue(i,.31,'dig/wood2',.55)
        if angle in ('doubt','fear','edge','pause','hunter','think'):cue(i,.27,'mob/irongolem/walk1',.32,.8)
        if angle in ('floatUp','want','blade','survive','treasure','myRod','rod'):cue(i,.33,'random/pop',.36,1.13)
        if angle=='snag':cue(i,.34,'random/bowhit1',.63)
        if angle=='yank':cue(i,.2,'damage/hit2',.53)
        if angle=='plummet':cue(i,.86,'random/explode1',.51,1.18)
        if angle=='winner':
            cue(i,.05,'random/levelup',.54)
            cue(i,.52,'random/orb',.42)
    subs={}
    for t,key,gain,rate,duration in sorted(events):
        if find(key) is None:
            subs[key]='random/pop'
            key='random/pop'
        hit(t,key,gain,rate,duration)
    Path('result/foley.json').write_text(json.dumps(sorted(events),indent=1))
    Path('result/mix.json').write_text(json.dumps(dict(voice=db(v),music=db(bgm),effects=db(sfx_bus),hits=len(events),substitutions=subs)))
    sfx_bus = np.clip(sfx_bus, -0.78, 0.78)
    mix += sfx_bus
    mix = np.tanh(mix * 1.12) * 0.94

    # Log exact dB balance & guard against buried music!
    v_db = db(v)
    m_speech_db = db(bgm[:int(40.0 * SR)])
    m_tail_db = db(bgm[int(tail * SR):int((tail+1.86) * SR)])
    sfx_db = db(sfx_bus)
    print(f"AUDIO BALANCE -> voice={v_db} dBFS | bgm_speech={m_speech_db} dBFS | bgm_tail={m_tail_db} dBFS | sfx_bus={sfx_db} dBFS", flush=True)
    assert m_speech_db > -25.0, f"BGM too quiet during speech: {m_speech_db} dBFS"
    assert m_tail_db > -38.0, f"BGM too quiet on tail: {m_tail_db} dBFS"

    sf.write("siege.wav", mix, SR, subtype="PCM_24")


if __name__ == "__main__":
    main()
