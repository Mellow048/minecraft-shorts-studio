"""Last Heart. Two performances of a single hit and one counterfactual rematch."""
import html, json, math, subprocess as sp
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter



cv2.setNumThreads(1)
W, H, FPS = 720, 1280, 60
PAYOFF_TAIL_S = 2.14

CUTS = json.loads(Path("duel.json").read_text())
def fetch_words():
    times = json.loads(Path("voice/b.json").read_text())
    pts = [(t["offset"] / 1e7 + 0.016, t["duration"] / 1e7, html.unescape(t["text"])) for t in times]
    total_f = math.ceil(((times[-1]["offset"] + times[-1]["duration"]) / 1e7 + PAYOFF_TAIL_S) * FPS)
    return pts, total_f


def locate(clip_name):
    paths = list(Path("raw").rglob(f"{clip_name}.mp4"))
    if not paths:
        avail = sorted(p.stem for p in Path("raw").rglob("*.mp4"))
        raise RuntimeError(f"Missing clip '{clip_name}'. Available: {avail}")
    return str(max(paths, key=lambda p: p.stat().st_size))


def chunk_words(ws):
    chunks=[]
    line=[]
    for t,dur,word in ws:
        if line and (len(line)>=3 or len(" ".join([x[2] for x in line]+[word]))>18 or t-line[-1][0]>.45):
            chunks.append(line)
            line=[]
        line.append((t,dur,word))
        if word.endswith((".", "?", "!", ",")):
            chunks.append(line)
            line=[]
    if line:
        chunks.append(line)
    return chunks


@lru_cache(maxsize=1200)
def render_line(words_tuple, active_idx, scale, active_hex, bounce_px=0, tight=False):
    glyph_runs = []
    x = 0
    space_w = max(12 if tight else 14, round(5.0 * scale))
    letter_gap = max(1 if tight else 2, round(1.0 * scale))
    for wi, word in enumerate(words_tuple):
        wg = []
        for ch in word:
            u = (ord(ch) % 16) * 8
            v = (ord(ch) // 16) * 8
            g = FONT.crop((u, v, u + 8, v + 8)).getchannel("A")
            box = g.getbbox()
            if not box:
                x += round(3 * scale); continue
            crop = g.crop((0, 0, box[2], 8)).resize((max(1, round(box[2] * scale)), round(8 * scale)), Image.Resampling.NEAREST)
            wg.append((x, crop))
            x += crop.width + letter_gap
        glyph_runs.append((wi, wg))
        if wi < len(words_tuple) - 1:
            x += space_w
    if x > 640 and scale > 2.6:
        return render_line(words_tuple, active_idx, round(scale - 0.4, 2), active_hex, bounce_px, tight)
    pad = 4 if tight else 14
    top_pad = 0 if tight else 22
    cv = Image.new("RGBA", (x + pad * 2, round(8 * scale) + pad * 2 + top_pad))
    for wi, wg in glyph_runs:
        col = active_hex if wi == active_idx else "white"
        dy = -bounce_px if wi == active_idx else 0
        for gx, gm in wg:
            cv.paste(col, (pad + gx, top_pad + pad + dy, pad + gx + gm.width, top_pad + pad + dy + gm.height), gm)
    outline = cv.getchannel("A").filter(ImageFilter.MaxFilter(5 if tight else 9))
    out = Image.new("RGBA", cv.size)
    out.paste("#0c0a18", (2 if tight else 3, 2 if tight else 4, cv.width + (2 if tight else 3), cv.height + (2 if tight else 4)), outline)
    out.paste("#0c0a18", (0, 0, cv.width, cv.height), outline)
    out.alpha_composite(cv)
    return np.array(out)


def paste_center(frame, arr, y_center):
    h, w = arr.shape[:2]
    x = max(0, (frame.shape[1] - w) // 2)
    y = max(0, min(H - h, round(y_center - h / 2)))
    dst = frame[y:y + h, x:x + w]
    alpha = arr[:, :, 3:4].astype(np.float32) / 255.0
    dst[:] = (dst.astype(np.float32) * (1.0 - alpha) + arr[:, :, :3][:, :, ::-1].astype(np.float32) * alpha).astype(np.uint8)



TEAL='#55ffe6'
GOLD='#ffda51'
RED='#ff5d52'
def icon(frame,name,x,y,size):
    if name not in ART:
        ART[name]=Image.open("items/"+name+".png").convert("RGBA")
    pix=np.asarray(ART[name].resize((size,size),Image.Resampling.NEAREST))
    dst=frame[y-size//2:y-size//2+size,x-size//2:x-size//2+size]
    a=pix[:,:,3:4].astype(np.float32)/255
    dst[:]=(1-a)*dst + a*pix[:,:,:3][:,:,::-1]
ART={}
def text_at(im,words,x,y,size=4.6,color=GOLD):
    layer=render_line((words,),0,size,color,0,True)
    x0=max(0,min(720-layer.shape[1],x-layer.shape[1]//2))
    paste_center(im[:,x0:x0+layer.shape[1]],layer,y)
def square(im,x,y,item,glow=False,size=106):
    half=size//2
    cv2.rectangle(im,(x-half,y-half),(x+half,y+half),(29,17,16),-1)
    cv2.rectangle(im,(x-half,y-half),(x+half,y+half),(225,255,100) if glow else (135,119,120),6)
    if item:icon(im,item,x,y,int(size*.78))
def hands(im,offhand,main,active):
    square(im,288,806,main,active==0)
    square(im,432,806,offhand,active==1)
    text_at(im,'MAIN',288,715,3.6,'#ffffff')
    text_at(im,'OFF',432,715,3.6,'#ffffff')
def letter(im,t):
    # Packet is still crossing the bridge at the hit. Clock remains visible across cuts.
    clock=np.clip((t-19.61)/8.26,0,1)
    panel=im[105:317,46:674]
    panel[:]=(panel*.18+np.array([26,14,12])).astype(np.uint8)
    text_at(im,"CLIENT",154,155,4.3,TEAL)
    text_at(im,"SERVER",560,155,4.3,GOLD)
    for x in range(149,570,22):
        cv2.rectangle(im,(x,230),(x+10,240),(126,106,94),-1)
    x=145+int(417*clock)
    cv2.rectangle(im,(146,230),(x,240),(190,239,77),-1)
    if t>=22.52:
        icon(im,'netherite_axe',564,234,77)
    if t<27.87:
        square(im,x,235,'totem_of_undying',True,78)
    else:
        text_at(im,"LATE!",559,238,5,RED)
    if t>=22.52:
        text_at(im,"HIT FIRST",510,292,3.25,RED)
    else:
        text_at(im,"SWAP SENT",196,292,3.25,TEAL)
def embellish(im,t,badge,t0):
    if .63<=t<2.52:
        size=round(130+44*min(1,(t-.63)/.21))
        icon(im,'totem_of_undying',360,234,size)
    if 3.91<=t<6.34:
        for h in range(10):
            x=144+h*48
            ink=(35,39,235) if h==0 else (55,41,58)
            for ox,oy,w in ((-13,-11,9),(3,-11,9),(-17,-5,34),(-13,4,26),(-9,10,18),(-4,15,8)):
                cv2.rectangle(im,(x+ox,162+oy),(x+ox+w,170+oy),(12,9,19),5)
                cv2.rectangle(im,(x+ox,162+oy),(x+ox+w,170+oy),ink,-1)
    if t<.62:
        text_at(im,"FREEZE!",360,176,6.3,GOLD)
    if .62<=t<3.06 or 6.34<=t<8.45 or 8.99<=t<10.17 or 16.42<=t<18.87:
        hands(im,None,'totem_of_undying' if t<6 or 6.92<=t<16 or t>=17.91 else 'diamond_sword',0)
    if 10.17<=t<12.98:
        hands(im,None,'totem_of_undying' if 12.98<=t<14.01 else 'diamond_sword',0)
    if 19.52<=t<29.4:
        if 24.76<=t<26.39:
            # Reframe portrait hand shots below the HUD, keeping eyes and inventory free.
            # The image fills the lower 9:12, leaving the packet timeline above it.
            height=1024
            im[256:]=cv2.resize(im[0:1024,:].copy(),(720,height))
            im[:256]=(25,17,14)
        letter(im,t)
    if 23.53<=t<26.44:
        if t>=24.76:
            square(im,288,782,'diamond_sword',t<25.65)
            square(im,432,782,None,t>=25.65)
            text_at(im,'MAIN',288,699,3.6,'#ffffff')
            text_at(im,'OFF',432,699,3.6,'#ffffff')
        else:
            hands(im,None,'diamond_sword',0)
    if 31.34<=t<33.57:
        text_at(im,"200 FPS",360,166,5.5,TEAL)
    if 37.34<=t<40.52:
        hands(im,'totem_of_undying','diamond_sword',1)
    if 40.52<=t<41.54:
        dt=t-40.52
        size=round(24+356*min(1,dt/.15)*(1-min(1,max(0,(dt-.54)/.38))))
        if size>10:
            icon(im,'totem_of_undying',360,round(616-218*dt),size)
        for i in range(38):
            r=dt*(320+(i%7)*64)
            x=360+int(r*math.cos(i*2.4))
            y=550+int(r*math.sin(i*2.4))+int(230*dt**2)
            cv2.rectangle(im,(x,y),(x+13,y+13),[(30,240,255),(67,248,84),(183,255,247)][i%3],-1)
    if badge and not 19.52<=t<29.4 and not 12.98<=t<15.12:
        col = TEAL if badge in ('MY REPLAY','MY CLIENT','ROUND 2') else RED if badge in ('HIS REPLAY','SWORD?!') else GOLD
        text_at(im,badge,360,138 if 17.46<=t<18.87 else 173,5.85+.6*max(0,1-(t-t0)/.13),col)
    if 3.06<=t<3.65 or 8.43<=t<8.99 or 26.51<=t<27.21 or 40.53<=t<41.2 or 42.11<=t<42.51:
        moment=max(x for x in (3.06,8.43,26.51,40.53,42.11) if x<=t)
        z=math.exp(-(t-moment)*11)
        im[:]=cv2.addWeighted(im,1-.32*z, np.full_like(im,(85,255,255) if moment==40.53 else (29,29,255)),.47*z,0)
    if t>=44.96:
        text_at(im,'GG!',360,179,5.9,GOLD)


def main():
    Path("result").mkdir(exist_ok=True)
    ws, n_frames = fetch_words()
    # Keep spoken phrases together and restore punctuation lost in word-boundary events.
    import re
    script=Path("last_heart.txt").read_text().split()
    if len(script)==len(ws):
        ws=[(tim,dur,w) for (tim,dur,_),w in zip(ws,script)]
    phrases = chunk_words(ws)
    pidx = 0

    raw_qa = {}
    for i, (t0, clip, _, _, _) in enumerate(CUTS):
        path = locate(clip)
        cap = cv2.VideoCapture(path)
        info = [round(cap.get(c), 3) for c in (3, 4, 5, 7)]
        cap.release()
        t1 = CUTS[i + 1][0] if i + 1 < len(CUTS) else n_frames / FPS
        raw_qa[f"{i:02d}_{clip}"] = {"path": path, "meta": info, "use_s": round(t1 - t0, 3)}
    print("VERIFIED ALL 47 SHOTS:", json.dumps(raw_qa, indent=1), flush=True)
    Path("result/cameras.json").write_text(json.dumps(raw_qa, indent=2))

    out_mp4 = "result/LastHeart.mp4"
    enc = sp.Popen([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "bgr24", "-video_size", f"{W}x{H}", "-framerate", str(FPS), "-i", "-",
        "-i", "duel.wav",
        "-c:v", "libx264", "-crf", "17", "-threads", "3", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=8,volume=0.85dB",
        "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart",
        out_mp4,
    ], stdin=sp.PIPE)

    cols = 6
    rows = math.ceil(len(CUTS) / cols)
    grid = Image.new("RGB", (cols * 144, rows * 256), (18, 18, 26))
    gdraw = ImageDraw.Draw(grid)
    sme_groups = [(i,min(i+12,len(CUTS)),f"LastHeart-sme-{i//12+1}.jpg") for i in range(0,len(CUTS),12)]
    sme_imgs = {name: Image.new("RGB", (3 * 144, (hi - lo) * 256), (18, 18, 26)) for lo, hi, name in sme_groups}
    sme_draws = {name: ImageDraw.Draw(img) for name, img in sme_imgs.items()}
    cover_saved = False
    key_stills = {t:f"st-{t}.jpg" for t in [.05,.55,1.65,2.89,3.26,5.15,6.94,8.41,9.57,10.78,12.6,17.89,20.95,22.89,25.33,26.87,27.99,38.1,40.82,42.35,43.77,44.36,45.35]}
    saved_stills = set()

    # The action occurs on precisely the same ticks in these two performances.
    paired=[]
    for view in ["handC","handS"]:
        vid=cv2.VideoCapture(locate(view))
        line=[]
        while True:
            ok,img=vid.read()
            if not ok:break
            line.append(img[320:840].copy())
        paired.append(line)
        vid.release()
    for j, (t0, clip, badge, off, _) in enumerate(CUTS):
        f0 = round(t0 * FPS)
        f1 = round(CUTS[j + 1][0] * FPS) if j + 1 < len(CUTS) else n_frames
        vid = cv2.VideoCapture(locate(clip))
        cnt = round(vid.get(cv2.CAP_PROP_FRAME_COUNT))
        hz = vid.get(cv2.CAP_PROP_FPS)
        assert cnt > 4 and hz >= 59.9, (clip, cnt, hz)
        start = min(cnt-2,round(float(off)*hz))
        stop = min(cnt-1,round(CUTS[j][4]*hz))
        assert stop>start, (clip,start,stop)
        read = -1
        last_good = None

        for f in range(f0, f1):
            phase = (f-f0)/max(1,f1-f0-1)
            if j==1:
                # Freeze the hand while the lens punches in.
                phase = .1+phase*.61
            if j==2:
                phase = .76*phase+.06

            if clip=="nearS" and 15<t0<16.4:
                phase=1-phase
            pos = round(start+(stop-start)*phase)
            if read>pos:
                vid.set(cv2.CAP_PROP_POS_FRAMES,pos)
                read=pos-1
            while read < pos:
                ok, frm = vid.read()
                assert ok, (clip, read, pos)
                read += 1
            if float(frm[::16, ::16].mean()) < 16 and last_good is not None:
                frm = last_good
            else:
                last_good = frm
            im = frm.copy()
            t = f / FPS

            # Punch into the evidence, and put the axe on the first syllable.
            zoom = 1
            if j in [0,1,12,13,14,15,16,19,25,26,37,38]:
                zoom=1+.18*phase
            if j==1:
                zoom=1.025+.18*(f-f0)/max(1,f1-f0-1)
            if zoom>1:
                ww,hh=int(360/zoom),int(640/zoom)
                im=cv2.resize(im[640-hh:640+hh,360-ww:360+ww],(720,1280))
            if j in (2,3,10,23,27,40,42,43,45):
                # One small recoil and immediate recovery on contact.
                for impact in (3.06,8.43,22.58,26.56,40.1,42.14):
                    dt=t-impact
                    if 0<=dt<.16:
                        amp=math.exp(-dt*21)
                        m=np.float32([[1,0,17*amp*math.cos(70*dt)],[0,1,-23*amp]])
                        im=cv2.warpAffine(im,m,(720,1280),borderMode=cv2.BORDER_REFLECT_101)
            if not cover_saved and t>=1.27:
                poster=im.copy()
                cv2.imwrite('result/LastHeart-clean.jpg',cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4))
                text_at(poster,'TOTEM',360,165,10.8,GOLD)
                text_at(poster,'FAILED?!',360,258,9.2,RED)
                cv2.imwrite('result/LastHeart-cover.jpg',cv2.resize(poster,(1080,1920),interpolation=cv2.INTER_LANCZOS4))
                cover_saved=True
            if 12.98<=t<15.12:
                # Pin both replays to tick 48, then creep in on the hand discrepancy.
                progress=(t-12.98)/2.14
                im[:]=(24,13,14)
                for row,(angle,caption,col,item) in enumerate(zip(paired,['MY REPLAY','HIS REPLAY'],[TEAL,RED],['totem_of_undying','diamond_sword'])):
                    sub=angle[min(len(angle)-1,round(21+progress*14))]
                    y=88+row*546
                    pad=int(55*progress)
                    im[y:y+520]=cv2.resize(sub[pad:520-pad,pad:720-pad],(720,520))
                    cv2.rectangle(im,(0,y),(720,y+5),(228,239,95) if row==0 else (82,94,250),-1)
                    text_at(im,caption,360,y+64,4.9,col)
                    square(im,107,y+265,item,True,104)
                text_at(im,"SAME HIT",360,620,5,GOLD)
            embellish(im,t,badge,t0)
            # Word-highlighted bouncing captions during Brian's speech; comment hook on payoff tail!
            if t <= 43.92:
                while pidx + 1 < len(phrases) and t >= phrases[pidx + 1][0][0] - 0.03:
                    pidx += 1
                ln = phrases[pidx]
                ai = max(0, sum(u <= t + 0.025 for u, _, _ in ln) - 1)
                dt = max(0.0, t - ln[ai][0])
                b_px = round(14 * math.sin(min(1.0, dt / 0.16) * math.pi))
                hot = ln[ai][2].lower().strip(".,!?")
                ink = (
                    "#68ffff" if hot in ("totem", "swap", "client", "pops", "immediately", "time")
                    else "#ff6565" if hot in ("die", "dead", "lag", "empty", "axe", "death", "hit", "sword")
                    else "#ffe455"
                )
                paste_center(im, render_line(tuple(x[2] for x in ln), ai, 6.3, ink, b_px), 1030 if 12.98<=t<15.12 else 950)
            else:
                # Warm ending payoff card -> drives comments!
                paste_center(im, render_line(("WOULD YOU SWAP?",), 0, 5.2, "#72ff80", 0), 960)

            # Review grid + start/mid/end strips + key stills
            f_mid = (f0 + f1) // 2
            f_start = f0 + min(2, max(0, (f1 - f0 - 1) // 4))
            f_end = max(f0, f1 - 3)
            if f == f_mid:
                tile = Image.fromarray(cv2.resize(im, (144, 256))[:, :, ::-1])
                tx, ty = (j % cols) * 144, (j // cols) * 256
                grid.paste(tile, (tx, ty))
                gdraw.rectangle([tx, ty, tx + 144, ty + 18], fill=(0, 0, 0))
                gdraw.text((tx + 4, ty + 3), f"{j+1:02d} {clip[:11]} {t0:.1f}", fill=(255, 255, 255))
            for col_i, (tag, target_f) in enumerate((("S", f_start), ("M", f_mid), ("E", f_end))):
                if f == target_f:
                    for lo, hi, sname in sme_groups:
                        if lo <= j < hi:
                            s_tile = Image.fromarray(cv2.resize(im, (144, 256))[:, :, ::-1])
                            sx, sy = col_i * 144, (j - lo) * 256
                            sme_imgs[sname].paste(s_tile, (sx, sy))
                            sd = sme_draws[sname]
                            sd.rectangle([sx, sy, sx + 144, sy + 18], fill=(0, 0, 0))
                            sd.text((sx + 4, sy + 3), f"{j+1:02d}{tag} {clip[:11]}", fill=(255, 255, 255))
            for kt, fn in key_stills.items():
                if kt not in saved_stills and t >= kt:
                    cv2.imwrite("result/" + fn, im, [cv2.IMWRITE_JPEG_QUALITY, 90])
                    saved_stills.add(kt)

            enc.stdin.write(im.tobytes())
        vid.release()
        print(f"CLIP {j+1:02d} {clip:18s} f={f0}..{f1} src_cnt={cnt}", flush=True)

    enc.stdin.close()
    assert enc.wait() == 0
    grid.save("result/LastHeart-review.jpg", quality=92)
    for sname, simg in sme_imgs.items():
        simg.save("result/" + sname, quality=88)

    with open("result/LastHeart.srt", "w") as srt:
        def tc(s):
            ms = round(s * 1000)
            return f"00:{ms//60000:02d}:{(ms//1000)%60:02d},{ms%1000:03d}"
        for idx, ln in enumerate(phrases):
            t_end = phrases[idx + 1][0][0] if idx + 1 < len(phrases) else 43.92
            srt.write(f"{idx+1}\n{tc(ln[0][0])} --> {tc(t_end)}\n{' '.join(x[2] for x in ln)}\n\n")
    print(f"DONE {out_mp4} ({n_frames/FPS:.2f}s, {len(CUTS)} shots, {len(phrases)} caption chunks)")


if __name__ == "__main__":
    FONT = Image.open("font.png").convert("RGBA")
    main()
