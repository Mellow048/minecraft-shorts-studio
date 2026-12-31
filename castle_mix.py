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
    seg *= (0.093 / rms(seg))
    # Gentle musical ducking (never buries it!): 0.85 during speech (~ -21.8 dBFS), 1.45 between/ending (~ -17 dBFS)
    duck = 1.25 - 0.40 * np.clip(venv, 0.0, 1.0)
    for shot in [j for j,z in enumerate(edits) if z[1] in ("bash","emptyLot","ironBolt","insideDirt","crack","nope","oops","oneBlock")]:
        lo=int(edits[shot][0]*SR)
        hi=int(edits[shot+1][0]*SR)
        duck[lo:hi] *= .54 if edits[shot][1] in ("ironBolt","oneBlock","nope") else .79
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
    cue(25,.026,'random/explode1',.37,.75)
    cue(25,.57,'mob/villager/no2',.38,.9)
    def raid_cue(i,*args):cue(i-1,*args)
    raid_cue(11,.15,'mob/skeleton/say1',.44)
    for i in [12,20]:raid_cue(i,.71,'random/bow',.47)
    raid_cue(13,.31,'mob/irongolem/walk1',.3)
    raid_cue(14,.11,'entity/player/attack/sweep2',.35)
    for i in [15,21]:raid_cue(i,.43,'random/bowhit1',.53)
    raid_cue(15,.49,'random/click',.45)
    for f in [.24,.43,.63]:raid_cue(16,f,'tile/piston/out',.29,.94)
    raid_cue(17,.13,'mob/zombie/say2',.4)
    raid_cue(18,.2,'mob/irongolem/throw',.38)
    raid_cue(19,.43,'dig/wood1',.5);raid_cue(19,.73,'dig/stone1',.46)
    raid_cue(22,.18,'random/click',.31,.7);raid_cue(22,.63,'mob/villager/yes1',.24)
    raid_cue(23,.27,'mob/endermen/idle1',.41,1,1.4)
    raid_cue(24,.57,'dig/stone4',.52)
    raid_cue(25,.86,'mob/endermen/portal',.42,.95)
    # Each take is tied to the spoken phrase by its own simulation range.
    by={k:i for i,(_,k,*_) in enumerate(edits)}
    def sound(angle_id,f,key,gain=.41,speed=1,secs=.91):
        cue(by[angle_id],f,key,gain,speed,secs)
    for name in ('placeBoat','leapOut','bowDraw','incoming','boltRun','revealGun','night','lid','rush','hole','castRod','swimOff','guardCat','greenLight','lonelyStone','follow','reveal','bidder','oneBlock'):
        sound(name,.04,'entity/player/attack/sweep1',.165,1.14)
    sound('approach',.12,'step/grass1',.34)
    sound('approach',.32,'step/grass2',.31)
    sound('approach',.73,'dig/wood2',.42)
    sound('sitting',.28,'mob/villager/idle2',.4)
    sound('leapOut',.25,'step/wood2',.47)
    sound('leapOut',.82,'step/grass2',.36)
    sound('bowDraw',.34,'random/click',.39)
    sound('incoming',.34,'random/bow',.62)
    sound('incoming',.68,'random/bowhit1',.44)
    for segment in ['boltRun','findHelp','follow','tracks','delivery']:
        for i in range(5):sound(segment,.02+i*.19,['step/grass2','step/grass1'][i%2],.31,.94+(i%3)*.08)
    sound('revealGun',.32,'mob/irongolem/walk2',.4)
    sound('revealGun',.52,'item/crossbow/loading_end',.55)
    sound('ironBolt',.51,'item/crossbow/shoot1',.53)
    sound('ironBolt',.72,'damage/hit2',.46)
    sound('night',.19,'ambient/cave/cave1',.158,.9,1.76)
    for i,f in enumerate([.12,.37,.62,.87]):
        sound('mine',f,['dig/grass1','dig/grass2','dig/grass3','dig/grass4'][i],.58,.88+i*.08)
    sound('lid',.49,'dig/grass1',.51)
    for angle_id in ('insideDirt','digging'):
        for f in (.11,.52,.85):sound(angle_id,f,'dig/grass3',.37,.71)
    sound('crack',.41,'dig/grass4',.63)
    sound('crack',.61,'mob/zombie/say2',.39,1.1)
    for segname in ('rush','pile','hole'):
        sound(segname,.1,'mob/zombie/say1',.33,.83+by[segname]%4*.11)
        sound(segname,.49,'mob/zombie/say3',.31,1.24)
        sound(segname,.75,'step/grass1',.37)
    for t in [.13,.45,.72]:
        sound('feast',t,'random/eat1',.54,1.15)
        sound('feast',t+.04,'damage/hit1',.33)
    sound('castRod',.02,'random/levelup',.29,1.09)
    sound('castRod',.43,'random/bow',.29,1.32)
    sound('bobber',.34,'random/splash',.39)
    for c in ('bobber','sniff','noSide','nope','swimOff'):
        sound(c,.02,'liquid/water',.11,1.04)
    sound('nope',.26,'mob/villager/no2',.48,1.41)
    sound('nope',.7,'random/pop',.31,.8)
    sound('swimOff',.1,'random/splash',.4,1.24)
    sound('swimOff',.31,'random/bow',.28,.67)
    sound('guardCat',.18,'mob/cat/meow1',.46)
    sound('scared',.24,'step/grass3',.38)
    sound('fishArc',.29,'random/pop',.51)
    sound('dinner',.39,'random/eat2',.49)
    sound('dinner',.72,'mob/cat/purr1',.33)
    sound('greenLight',.49,'random/fuse',.45)
    sound('oops',.51,'random/explode1',.51)
    sound('lonelyStone',.43,'mob/endermen/idle1',.4)
    sound('finalPick',.65,'dig/stone4',.51)
    sound('haul',.23,'mob/endermen/portal',.33)
    for c in ('collapse','spire'):
        for j in range(6):
            sound(c,j/6,'dig/stone3',.4,1.1+j*.09)
            if j%2==0:sound(c,j/6,'mob/endermen/portal',.24,1.12)
    for angle,key,frac in [('lastBrick','dig/stone1',.5),('reveal','random/levelup',.11),('bidder','mob/villager/idle2',.13),('offer','random/orb',.44),('cash','random/pop',.21),('dream','mob/villager/yes1',.23),('tour','step/grass1',.53),('oneBlock','dig/stone3',.52),('mad','random/pop',.06),('landlord','mob/villager/no2',.02),('landlord','random/orb',.5),('landlord','mob/endermen/idle1',.69)]:
        sound(angle,frac,key,.395)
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
