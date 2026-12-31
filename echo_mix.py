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


from echo_cut import edits,tail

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
    seg *= (0.112 / rms(seg))
    # Gentle musical ducking (never buries it!): 0.85 during speech (~ -21.8 dBFS), 1.45 between/ending (~ -17 dBFS)
    duck = 1.25 - 0.40 * np.clip(venv, 0.0, 1.0)
    for j,(_,angle,*_) in enumerate(edits):
        if j+1<len(edits) and angle in ('waits','check','official','vanishRed','type','witness','fuse','bounty','whoPaid','buyer','strip','dropper'):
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
        if angle in ('pines','split','cutoff','plains','sip','bright','arrive','span','stairs','pyramid','collect','edgeTry','arena','back','secure','relocate','crater','oldHit'):
            for j in range(3):
                add(.06+.33*j,'step/grass1' if i<17 else 'step/wood2' if angle in ('arrive','span','collect','edgeTry') else 'step/stone2',.28,.93+j*.1)
                if angle in ('pines','split','stairs','pyramid','span'):add(.2+.33*j,'step/stone1',.22,.83)
        if angle in ('sip','bottle'):add(.43,'random/drink',.43,1.3)
        if angle in ('shine','flight','drawBow','aim','back','vanishRed','drop','swap','vanishing','fallFace','span','yeet','blastOff','underside','returning','official','buyer','plains','respawn','pyramid','water','green','pack','witness','poster','split','arrive','edgeTry','leap','arena'):
            add(.03,'entity/player/attack/sweep1',.24,1.16)
        if angle in ('aim','drawBow'):add(.68,'random/bow',.49,1.09)
        if angle in ('shine','blastOff','oldHit'):
            add(.34,'random/bowhit1' if angle!='oldHit' else 'damage/hit1',.57)
            add(.42,'damage/hit2',.46,.9)
        if angle in ('type','vanishRed','aloneTab','logout','poster','official','whoPaid','question','check','strip','chamber','underside','claimed','keepLoot'):
            add(.54,'random/click',.38,.81)
        if angle in ('green','handIn','swap','paid','yeet','spray','scatter','itemDrop','dust','timers','pack','stream','gold'):
            for j in range(3):add(.17+j*.29,'random/pop',.36,.8+.22*j)
        if angle in ('paid','respawn','buyer','bright','claimed','found','laugh'):add(.14,'random/orb',.46,1.1)
        if angle in ('collect','stream','water','secure'):add(.29,'random/splash',.47,.97)
        if angle in ('junk','find','type','bounty','hunter','waits','back'):add(.2,'random/chestopen' if angle=='junk' else 'mob/irongolem/walk1',.33,.93)
        if angle in ('plate','timers','dropper','dust','closeTrap','fuse'):add(.49,'random/click',.44,1.25)
        if angle=='dropper':add(.48,'random/click',.52)
        if angle=='fuse':add(.06,'random/fuse',.52,1.1,1.57)
        if angle in ('bang','burst') and (angle=='bang' or edits[i-1][1]!='burst'):
            add(.18,'random/explode1',.72,.86,1.55)
            add(.54,'dig/stone2',.35,.69)
        if angle in ('stairs','oldHit','plate','blastOff','drop','quit','vanishing'):add(.62,'damage/hit1',.34,.95)
        if angle in ('backHome','vanishing','respawn'):add(.36,'mob/endermen/portal',.46,1.12)
        if angle in ('strip','relocate','dust','spray','crater'):
            for j in range(4):add(.13+j*.21,'dig/stone2',.34,.8+.1*j)
        if angle=='closeTrap':add(.7,'random/wood_click',.36)
        if angle=='board' and i==0:add(.04,'random/click',.42,1.32)
        if angle=='buyer':
            add(.08,'random/levelup',.41,1.25)
        if angle=='chamber':add(.18,'random/splash',.35,1.29)
        if angle=='board' and i==len(edits)-1:
            add(.08,'random/levelup',.53)
            add(.6,'random/orb',.37)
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
