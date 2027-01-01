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


from rail_cut import edits,tail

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
    seg *= (0.109 / rms(seg))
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
        # A source tick is converted once, after the retime, to the master clock.
        def event(t,key,g=.4,rate=1,length=.88):
            left=edits[i][3]*20;right=edits[i][4]*20
            if left<=t<=right:add((t-left)/(right-left),key,g,rate,length)
        if angle in ('pines','cutoff','plains','hideBottle','entryRun','escaped','rushDoor','enterDoor','cottage','threshold','pyramid','stairs','back','inspectGear','landHome','witness','dogDoor','dogApproach'):
            for j in range(2):
                key='step/grass1' if angle in ('pines','cutoff','plains','hideBottle','cottage') else 'step/wood2' if angle in ('enterDoor','threshold','landHome','witness','dogApproach') else 'step/stone2'
                add(.09+j*.41,key,.21,.95+.07*j,.31)
        if angle=='entryRun':add(.95,'random/click',.32,.72)
        if angle=='frontCart':add(.03,'minecart/base',.38,1.14,1.27)
        if angle=='secondCart':event(37,'random/click',.33,1.26)
        if angle=='bothCarts':add(.02,'minecart/base',.35,1.2,.77)
        if angle=='switchIntro':add(.13,'minecart/base',.24,1.17,.83)
        if angle=='handLever':event(57,'random/click',.6,.81,.37)
        if angle=='switchAfter':add(.01,'minecart/base',.36,1.08,.82)
        if angle=='turnEast':add(.02,'minecart/base',.43,1.31,1.25)
        
        if angle=='goBack':add(.04,'minecart/base',.42,.89,1.42)
        if angle=='atStart':event(60,'random/click',.33,.64)
        if angle=='keepRunning':event(96,'random/click',.27,1.14)
        if angle=='wantHead':add(.03,'random/click',.32,.71)
        if angle=='swingForIt':event(25,'random/sweep',.33,1.2,.32)
        if angle=='redDrops':
            event(33,'damage/hit1',.49,.93,.47)
            event(44,'random/pop',.32,1.21)
        if angle=='canReturn':event(78,'random/orb',.44,1.2,.55)
        if angle=='onlyHead':event(73,'random/pop',.33,1.08)
        if angle=='soldIt':event(22,'random/pop',.34,1.19)
        if angle=='sellerFace':event(51,'random/orb',.36,1.1)
        if angle=='hideBottle':event(22,'random/drink',.34,1.2,.56)
        if angle=='downRange':event(0,'random/bow',.52,.94,.57)
        if angle=='revealGold':event(89,'random/bowhit1',.48)
        if angle=='witness':add(.15,'random/click',.24,.85)
        if angle=='blastOff':
            event(37,'random/bow',.5,1.1,.54)
            event(45,'damage/hit2',.49,.94,.38)
        if angle=='stream':
            for k in [91,96,101,106]:event(k,'random/splash',.29,1+(k-100)*.01,.36)
        if angle=='water':event(55,'random/splash',.36,1.1,.54)
        if angle=='type':add(.15,'random/click',.34,.95,.21)
        if angle in ('swordCheck','armorCheck','bootCheck'):
            add(.55,'random/pop',.42,{'swordCheck':.81,'armorCheck':1.02,'bootCheck':1.25}[angle],.34)
        if angle=='emptySlot':add(.11,'random/click',.38,.63)
        if angle in ('strip','relocate','dust'):
            for j in range(3):add(.16+.31*j,'dig/stone2',.32,.94+.1*j)
        if angle=='pack':
            for j in range(3):add(.12+.32*j,'dig/grass2',.42,.89+j*.1)
        if angle in ('blastOff','plate','backHome','itemDrop','jump'):
            if angle=='oldHit':event(30,'damage/hit1',.52)
            if angle=='plate':event(73,'random/click',.56,1.16)
            if angle=='itemDrop':event(40,'random/pop',.45,1.2)
        if angle in ('landHome','nameWolf','vanishRed','disconnect','oldHit'):
            if angle=='respawn':event(73,'random/orb',.49,1.18)
            if angle=='landHome':event(61,'mob/endermen/portal',.48,1.15,.82)
            if angle=='nameWolf':event(123,'random/orb',.44,.87,.53)
            if angle=='vanishRed':event(110,'random/click',.4,.8)
            if angle=='disconnect':event(143,'random/click',.36,.8)
        if angle=='eleven':add(.57,'random/click',.19,.66,.12)
        if angle=='tenOffer':add(.33,'random/pop',.39,1.15)
        if angle=='dealDone':event(126,'random/orb',.47,1.21)
        if angle=='faceTrade':event(157,'random/pop',.42,.96)
        if angle=='junk':event(12,'random/chestopen',.46)
        if angle=='dogClose':add(.23,'mob/wolf/panting',.29,1.16)
        if angle=='originalOwner':add(.31,'mob/wolf/bark1',.3,1.32,.43)
        if angle=='tabSafe':add(.08,'random/click',.31,1.23)
        if angle=='timers':add(.45,'random/click',.37,1.26)
        if angle=='foldDown':event(55,'random/wood_click',.46)
        if angle=='fuse' and i<next(n for n,z in enumerate(edits) if z[1]=='RW'):add(.08,'random/fuse',.47,1.0,1.22)
        if angle in ('bang','burst'):
            event(152,'random/explode1',.72,.95,1.35)
        if angle=='spray':
            for k in (13,22,29):event(k,'random/pop',.39,1.07+.015*(k-20))
        if angle=='paid':add(.24,'random/orb',.52,1.21)
        if angle=='buyer':add(.18,'random/levelup',.47,1.2)
        if angle=='board' and i==len(edits)-1:add(.21,'random/click',.44,1.13)
    subs={}
    for t,key,gain,rate,duration in sorted(events):
        if find(key) is None:
            subs[key]='random/pop'
            key='random/pop'
        hit(t,key,gain,rate,duration)
    Path('result/foley.json').write_text(json.dumps(sorted(events),indent=1))
    Path('result/mix.json').write_text(json.dumps(dict(voice=db(v),music=db(bgm),effects=db(sfx_bus),hits=len(events),substitutions=subs)))
    assert db(sfx_bus)>-51,'missing cues'
    sfx_bus = np.clip(sfx_bus, -0.78, 0.78)
    # Scrub the same fuse, footsteps, explosion and trap sounds backwards at the picture speed.
    rw=next(j for j,x in enumerate(edits) if x[1]=="RW")
    a=round(edits[rw][0]*SR);b=round(edits[rw+1][0]*SR)
    tape=mix[round((next(e[0] for e in edits if e[1]=='plate')-2.1)*SR):a]+sfx_bus[round((next(e[0] for e in edits if e[1]=='plate')-2.1)*SR):a]
    srch=np.arange(len(tape))
    u=np.linspace(0,1,b-a)
    pts=(len(tape)-1)*(1-u)
    rewind=np.stack([np.interp(pts,srch,tape[:,ch]) for ch in range(2)],axis=1)
    rewind-=np.mean(rewind,axis=0)
    rewind=np.tanh(rewind*.173/rms(rewind))
    shape=np.clip(np.minimum(u,1-u)*12,0,1)
    sfx_bus[a:b]+=rewind*shape[:,None]
    mix[a:b]-=bgm[a:b]*.72*shape[:,None]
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
