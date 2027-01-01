import json, math, subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000
PAYOFF_TAIL_S = 1.32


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


from mine_cut import edits,tail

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
    seg *= (0.104 / rms(seg))
    # Gentle musical ducking (never buries it!): 0.85 during speech (~ -21.8 dBFS), 1.45 between/ending (~ -17 dBFS)
    duck = 1.25 - 0.40 * np.clip(venv, 0.0, 1.0)
    for j,(_,angle,*_) in enumerate(edits):
        if j+1<len(edits) and angle in ('whatBack','mad','evidence','gotcha','intact','stop','official','freeFall','burning','seed'):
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
    for i,(ts,angle,*_) in enumerate(edits):
        def add(f,key,gain=.38,pitch=1,limit=.88):cue(i,f,key,gain,pitch,limit)
        # A source tick is converted once, after the retime, to the master clock.
        def event(t,key,g=.4,rate=1,length=.88):
            left=edits[i][3]*20;right=edits[i][4]*20
            if left<=t<=right:add((t-left)/(right-left),key,g,rate,length)

        if angle in ('rich','woods','follow','left','eyeFloor'):
            key='step/grass1' if angle=='woods' else 'step/stone2'
            for stride in range(2):add(.13+.45*stride,key,.2,1+.06*stride,.22)
        if angle=='barely':add(.07,'random/anvil_use',.25,1.4,.41)
        if angle=='flex':add(.14,'random/orb',.32,1.16)
        if angle=='village':add(.24,'random/levelup',.31,1.19,.84)
        if angle=='tuition':
            for t in (70,76,82):event(t,'random/pop',.32,1.16)
        if angle=='mineIn':
            for t in [30,39,51]:event(t,'dig/stone2',.32,1.14,.36)
        if angle=='lastOfMany':
            event(19,'dig/stone2',.39)
            event(24,'random/pop',.27,1.19)
        if angle=='revealPick':
            event(45,'dig/stone2',.39)
            
            event(53,'random/orb',.41,1.26)
        if angle=='seeInside':add(.03,'random/click',.38,.82)
        if angle=='wagerTen':add(.16,'random/click',.27,1.12,.24)
        if angle in ('tied','nineToo'):event(15,'dig/stone1',.39)
        if angle=='timeLeft':add(.12,'random/click',.27)
        if angle=='seed':event(25,'dig/stone2',.45,.83)
        if angle in ('chop','digDown'):
            for t in range(39,90,10):event(t,'dig/stone2',.4,1.04-t*.001,.27)
        
        if angle=='burning':event(103,'random/fizz',.42,.88,.53)
        if angle=='clutch':
            event(111,'bucket/empty1',.48,1.06,.59)
            event(112,'random/fizz',.49,1.25,.7)
        if angle=='replaceOre':event(49,'dig/stone1',.52,.76,.58)
        if angle in ('mad','whatBack','evidence'):add(.03,'random/click',.25,1.15)
        if angle=='myShop':add(.22,'random/levelup',.36,1.06)
        if angle=='student':add(.62,'random/pop',.31,.93)
    subs={}
    for t,key,gain,rate,duration in sorted(events):
        if find(key) is None:
            subs[key]='random/pop'
            key='random/pop'
        hit(t,key,gain,rate,duration)
    assert db(sfx_bus)>-50,'Silent effect track'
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
