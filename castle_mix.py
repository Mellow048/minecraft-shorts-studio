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


from heist_cut import edits,tail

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

    full_bgm = raw_stereo("coop.wav")
    start_idx = 0
    seg = full_bgm[start_idx:]
    if len(seg) < n:
        reps = int(math.ceil(n / len(seg)))
        seg = np.tile(seg, (reps, 1))
    seg = seg[:n].copy()
    # Normalize music bed by RMS directly to 0.088 (~ -20.4 dBFS -> super audible under Brian!)
    seg *= (0.093 / rms(seg))
    # Gentle musical ducking (never buries it!): 0.85 during speech (~ -21.8 dBFS), 1.45 between/ending (~ -17 dBFS)
    duck = 1.25 - 0.40 * np.clip(venv, 0.0, 1.0)
    for shot in (6,10,18,30,32,49,50):
        lo=int(edits[shot][0]*SR)
        hi=int(edits[shot+1][0]*SR)
        duck[lo:hi] *= .54 if shot in (30,49) else .79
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
    for i in [0,2,5,9,11,13,17,18,19,24,27,30,34,39,40,42,45,47]:
        cue(i,.04,'step/stone2',.20)
        cue(i,.55,'step/stone1',.21,.94)
    for i in [1,3,4,6,8,10,14,15,16,20,21,22,28,31,36,38,41,44,46,49,50]:
        cue(i,.01,'entity/player/attack/sweep1',.22,1.07)
    for frac in [.21,.55,.87]:
        cue(2,frac,'dig/stone1',.53,.82+frac*.24)
    for frac in [.21,.43,.66]:
        cue(4,frac,'dig/stone2',.53,.98)
    cue(0,.1,'mob/irongolem/throw',.42,.8)
    cue(3,.39,'mob/irongolem/walk1',.38)
    for f in [.1,.42,.76]:cue(5,f,'mob/irongolem/walk2',.5,.9)
    cue(6,.56,'damage/hit1',.59)
    cue(7,.12,'mob/villager/idle1',.31)
    for i in range(11):cue(8,i/11,'dig/stone3',.37,.83+.053*i)
    cue(9,.21,'block/bell/bell_use01',.33)
    cue(10,.026,'random/explode1',.37,.75)
    cue(10,.57,'mob/villager/no2',.38,.9)
    cue(11,.15,'mob/skeleton/say1',.44)
    for i in [12,20]:cue(i,.71,'random/bow',.47)
    cue(13,.31,'mob/irongolem/walk1',.3)
    cue(14,.11,'entity/player/attack/sweep2',.35)
    for i in [15,21]:cue(i,.43,'random/bowhit1',.53)
    cue(15,.49,'random/click',.45)
    for f in [.24,.43,.63]:cue(16,f,'tile/piston/out',.29,.94)
    cue(17,.13,'mob/zombie/say2',.4)
    cue(18,.2,'mob/irongolem/throw',.38)
    cue(19,.43,'dig/wood1',.5);cue(19,.73,'dig/stone1',.46)
    cue(22,.18,'random/click',.31,.7);cue(22,.63,'mob/villager/yes1',.24)
    cue(23,.27,'mob/endermen/idle1',.41,1,1.4)
    for i,f in [(24,.54),(28,.27),(32,.25),(32,.59),(32,.86),(33,.17),(33,.48),(34,.35),(34,.8),(35,.25),(35,.8),(36,.16),(36,.68),(37,.29),(37,.87)]:
        cue(i,f,'dig/stone4',.49,.91+.23*f)
    for i,f in [(25,.87),(27,.25),(28,.8),(31,.29),(31,.54),(31,.85),(32,.64),(33,.8),(34,.41),(35,.24),(35,.74),(36,.41),(36,.82),(37,.69),(42,.66)]:
        cue(i,f,'mob/endermen/portal',.34,.85+.38*f)
    cue(26,.57,'dig/stone2',.54);cue(29,.26,'random/pop',.26)
    cue(30,.18,'ambient/cave/cave1',.18,1.17,1.35)
    cue(38,.3,'step/grass2',.32);cue(40,.19,'step/grass3',.38)
    cue(42,.41,'dig/stone1',.51)
    cue(43,.13,'random/levelup',.46,1,1.45)
    cue(44,.17,'mob/villager/idle2',.39)
    cue(45,.36,'random/orb',.46)
    cue(46,.29,'random/pop',.38)
    cue(47,.1,'mob/villager/yes1',.37)
    cue(48,.54,'step/grass1',.21)
    cue(49,.46,'dig/stone3',.5)
    cue(50,.08,'random/pop',.49)
    cue(51,.02,'mob/villager/no2',.39)
    cue(51,.47,'random/orb',.38,1.22)
    cue(51,.67,'mob/endermen/idle1',.28,1.32)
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
