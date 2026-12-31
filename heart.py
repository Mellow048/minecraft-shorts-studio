"""Last Heart. Two performances of a single hit and one counterfactual rematch."""
import html, json, math, subprocess as sp
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter



cv2.setNumThreads(1)
W, H, FPS = 720, 1280, 60
PAYOFF_TAIL_S = 2.14

CUTS = json.loads(Path("recut.json").read_text())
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
"""Material and hotbar borrowed directly from Java's active resource pack."""
from functools import lru_cache

@lru_cache(maxsize=72)
def oak_board(words):
    # Two plank courses, at source pixel boundaries.
    front=Image.open("items/oak.png").convert("RGBA").crop((0,0,16,8))
    width=max(310,min(608,len(words)*31+94))
    plank=front.resize((184,92),Image.Resampling.NEAREST).convert('RGB')
    wood=Image.new("RGB",(width,92))
    for offset in range(0,width,184):wood.paste(plank,(offset,0))
    patch=np.array(wood)[:,:,::-1].copy()
    patch[:5]=np.minimum(patch[:5]*1.23,255).astype(np.uint8)
    patch[-7:]=patch[-7:]*.55
    patch[:,:5]=patch[:,:5]*.8
    patch[:,-5:]=patch[:,-5:]*.55
    # Use only the solid fill from a white Minecraft-font mask.
    a=render_line((words,),0,4.85,'#ffffff',0,True)

    keep=(a[:,:,0]>192) & (a[:,:,3]>160)
    yy,xx=np.where(keep)
    keep=keep[yy.min():yy.max()+1,xx.min():xx.max()+1]
    k,l=keep.shape
    y=round(42-k/2); x=round(width/2-l/2)
    assert x>=5 and y>=3
    patch[y:y+k,x:x+l][keep]=(15,22,34)
    return patch

def sign(im,words,y=172):
    b=oak_board(words)
    h,w=b.shape[:2]
    x=(720-w)//2
    y=round(y-h/2)
    cv2.rectangle(im,(x-4,y-4),(x+w+3,y+h+4),(15,16,24),-1)
    im[y:y+h,x:x+w]=b

@lru_cache(maxsize=24)
def sprite(name,w,h):
    return np.asarray(Image.open("items/"+name+".png").convert('RGBA').resize((w,h),Image.Resampling.NEAREST))
def blit(im,item,x,y,w,h):
    arr=sprite(item,w,h)
    alpha=arr[:,:,3:4].astype(np.float32)/255
    sub=im[y:y+h,x:x+w]
    sub[:]=(1-alpha)*sub+alpha*arr[:,:,2::-1]
def belt(im,t,selected,off=False):
    # The first two slots are adjacent; the separate slot at left is the offhand.
    scale=3
    y=795
    x=103
    blit(im,'hotbar',x,y,182*scale,22*scale)
    if off:
        blit(im,'hotbar_offhand_left',x-91,y-3,87,72)
        icon(im,'totem_of_undying',x-45,y+33,54)
    for i,item in enumerate(['diamond_sword',None if off else 'totem_of_undying']):
        if item:icon(im,item,x+33+i*60,y+33,51)
    blit(im,'hotbar_selection',x-3+selected*60,y-3,72,69)
def compare_slot(im,t):

    if 6.23<=t<8.50 or 16.43<=t<18.88:
        click=6.88 if t<10 else 17.91
        slot=int(t>=click)
        belt(im,t,slot)
        if click<=t<click+.32:
            u=(t-click)/.32
            size=round(68+48*math.sin(u*math.pi))
            icon(im,'totem_of_undying',196,round(727-88*u),size)
    elif 37.34<=t<40.43:
        belt(im,t,0,True)

def embellish(im,t,badge,t0):
    compare_slot(im,t)
    if 16.43<=t<17.46:
        # A momentary first-person angle, framed by the standard crosshair.
        im[640-2:640+2,345:375]=255-im[638:642,345:375]
        im[625:655,358:362]=255-im[625:655,358:362]
    if 3.66<=t<6.21:
        for i in range(10):
            icon(im,'full' if i==0 else 'container',169+i*42,165,41)
    if .1<=t<.78:
        sign(im,"FREEZE!")
    if 1.71<=t<2.54:
        icon(im,"totem_of_undying",360,190,156)
    if badge and not 12.98<=t<15.12:
        sign(im,badge,148)
    if False and 24.92<=t<26.38:
        for x in (291,429):
            im[731:837,x-53:x+53]=sprite('hotbar',910,110)[2:108,:106,2::-1]
        blit(im,'hotbar_selection',231 if t<25.62 else 369,727,120,115)
        icon(im,'diamond_sword',291,785,83)
        text_at(im,'MAIN',291,699,3.6,'#ffffff')
        text_at(im,'OFF',429,699,3.6,'#ffffff')
    if 8.21<t<8.89:
        strength=min(1,(t-8.21)/.15)
        im[:,:,2]=cv2.addWeighted(im[:,:,2],1-.33*strength,np.full_like(im[:,:,2],255),.33*strength,0)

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
    if 3.06<=t<3.65 or 8.43<=t<8.99 or 26.51<=t<27.21 or 40.1<=t<40.47 or 40.53<=t<41.2 or 42.11<=t<42.51:
        moment=max(x for x in (3.06,8.43,26.51,40.1,40.53,42.11) if x<=t)
        z=math.exp(-(t-moment)*11)
        im[:]=cv2.addWeighted(im,1-.32*z, np.full_like(im,(85,255,255) if moment==40.53 else (29,29,255)),.47*z,0)
    if t>=44.96:
        sign(im,'GG!')


from clarify import when, original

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
    key_stills = {t:f"st-{t}.jpg" for t in [4.19,4.96,5.88,6.54,6.99,7.44,8.28,9.49,10.69,11.31,13.94,19.87,22.11,27.82,34.21,35.45,.05,.55,1.65,2.89,3.26,5.15,6.94,8.41,9.57,10.78,12.6,17.89,20.95,22.89,25.33,26.87,27.99,38.1,40.82,42.35,43.77,44.36,45.35]}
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
        f0 = round(when(t0) * FPS)
        f1 = round(when(CUTS[j + 1][0]) * FPS) if j + 1 < len(CUTS) else n_frames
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
            if j==40:
                # Source hit is at .85. Put that exact frame on the spoken word.
                phase=np.interp(f/FPS,[when(39.51),when(40.1),when(40.48)],[0,.55,1])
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
            real = f / FPS
            t = original(real)

            # Punch into the evidence, and put the axe on the first syllable.
            zoom = 1
            if j in [0,1,15,16,37]:
                zoom=1+.18*phase
            if j==1:
                zoom=1.025+.18*(f-f0)/max(1,f1-f0-1)
            if j==4:
                zoom=1.34+.17*phase
            if j==6:
                zoom=1+.10*phase
            if j==11:
                zoom=1.14+.10*math.sin(phase*math.pi)
            if j==12:
                zoom=1.1+.28*phase
            if j==21:
                zoom=1+.22*phase
            if j==18:
                zoom=1
            if j==35:
                zoom=1.12+phase*.11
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
                sign(poster,'TOTEM FAILED?!',171)
                cv2.imwrite('result/LastHeart-cover.jpg',cv2.resize(poster,(1080,1920),interpolation=cv2.INTER_LANCZOS4))
                cover_saved=True
            if 6.23<=t<7.19:
                # Focus on the item in hand.
                size=round(360-72*min(1,max(0,t-6.62)/.34))
                im=cv2.resize(im[650-round(size*16/9):650+round(size*16/9),360-size:360+size],(720,1280),interpolation=cv2.INTER_LINEAR)
            if 12.98<=t<15.12:
                # Pin both replays to tick 48, then creep in on the hand discrepancy.
                progress=(t-12.98)/2.14
                im[:]=(24,13,14)
                for row,(angle,caption,col,item) in enumerate(zip(paired,['MY REPLAY','HIS REPLAY'],[TEAL,RED],['totem_of_undying','diamond_sword'])):
                    sub=angle[min(len(angle)-1,round(21+progress*14))]
                    y=88+row*546
                    pad=int(55*progress)
                    im[y:y+520]=cv2.resize(sub[pad:520-pad,pad:720-pad],(720,520))

                    sign(im,caption,y+57)
                    icon(im,item,107,y+259,108)
                text_at(im,"SAME HIT",360,614,4.5,GOLD)
            embellish(im,t,badge,t0)
            # Word-highlighted bouncing captions during Brian's speech; comment hook on payoff tail!
            if real <= when(43.92):
                while pidx + 1 < len(phrases) and real >= phrases[pidx + 1][0][0] - 0.03:
                    pidx += 1
                ln = phrases[pidx]
                ai = max(0, sum(u <= real + 0.025 for u, _, _ in ln) - 1)
                dt = max(0.0, real - ln[ai][0])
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
            t_end = phrases[idx + 1][0][0] if idx + 1 < len(phrases) else when(43.92)
            srt.write(f"{idx+1}\n{tc(ln[0][0])} --> {tc(t_end)}\n{' '.join(x[2] for x in ln)}\n\n")
    print(f"DONE {out_mp4} ({n_frames/FPS:.2f}s, {len(CUTS)} shots, {len(phrases)} caption chunks)")


if __name__ == "__main__":
    FONT = Image.open("font.png").convert("RGBA")
    main()
