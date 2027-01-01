from rail_fx import motion, cams
import html, json, math, subprocess as sp
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter



cv2.setNumThreads(1)
W, H, FPS = 720, 1280, 60
PAYOFF_TAIL_S = 2.37

CUTS = json.loads(Path("rail_edl.json").read_text())
def fetch_words():
    times = json.loads(Path("voice/b.json").read_text())
    pts = [(t["offset"] / 1e7 + 0.016, t["duration"] / 1e7, html.unescape(t["text"])) for t in times]
    total_f = math.ceil(((times[-1]["offset"] + times[-1]["duration"]) / 1e7 + PAYOFF_TAIL_S) * FPS)
    return pts, total_f


def locate(clip_name):
    if clip_name=="RW":clip_name="underside"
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
    a=render_line((words,),0,4.4,'#ffffff',0,True)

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

def main():
    starts={z[1]:z[0] for z in CUTS}
    Path("result").mkdir(exist_ok=True)
    tape=[]
    ws, n_frames = fetch_words()
    # Keep spoken phrases together and restore punctuation lost in word-boundary events.
    import re
    script=Path("red_take.txt").read_text().split()
    if len(script)==len(ws):
        ws=[(tim,dur,w) for (tim,dur,_),w in zip(ws,script)]
    phrases = chunk_words(ws)
    spoken_end=ws[-1][0]+ws[-1][1]+.10
    pidx = 0

    raw_qa = {}
    for i, (t0, clip, _, _, _) in enumerate(CUTS):
        path = locate(clip)
        cap = cv2.VideoCapture(path)
        info = [round(cap.get(c), 3) for c in (3, 4, 5, 7)]
        cap.release()
        t1 = CUTS[i + 1][0] if i + 1 < len(CUTS) else n_frames / FPS
        raw_qa[f"{i:02d}_{clip}"] = {"path": path, "meta": info, "use_s": round(t1 - t0, 3)}
    print("VERIFIED CASTLE SHOTS:", json.dumps(raw_qa, indent=1), flush=True)
    Path("result/cameras.json").write_text(json.dumps(raw_qa, indent=2))

    out_mp4 = "result/TheWitnessRails.mp4"
    enc = sp.Popen([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "bgr24", "-video_size", f"{W}x{H}", "-framerate", str(FPS), "-i", "-",
        "-i", "siege.wav",
        "-c:v", "libx264", "-crf", "17", "-threads", "3", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=8,volume=0.15dB",
        "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart",
        out_mp4,
    ], stdin=sp.PIPE)

    cols = 6
    rows = math.ceil(len(CUTS) / cols)
    grid = Image.new("RGB", (cols * 144, rows * 256), (18, 18, 26))
    gdraw = ImageDraw.Draw(grid)
    sme_groups = [(i,min(i+12,len(CUTS)),f"TheWitnessRails-sme-{i//12+1}.jpg") for i in range(0,len(CUTS),12)]
    sme_imgs = {name: Image.new("RGB", (3 * 144, (hi - lo) * 256), (18, 18, 26)) for lo, hi, name in sme_groups}
    sme_draws = {name: ImageDraw.Draw(img) for name, img in sme_imgs.items()}
    cover_saved = False
    key_stills = {t:f"st-{t}.jpg" for t in [4.19,4.96,5.88,6.54,6.99,7.44,8.28,9.49,10.69,11.31,13.94,19.87,22.11,27.82,34.21,35.45,.05,.55,1.65,2.89,3.26,5.15,6.94,8.41,9.57,10.78,12.6,17.89,20.95,22.89,25.33,26.87,27.99,38.1,40.82,42.35,43.77,44.36,45.35]}
    saved_stills = set()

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
            t=real
            tick=cams["underside" if clip=="RW" else clip]["from"]+pos/hz*20
            if clip in ("switchAfter","entryRun","frontCart","secondCart","bothCarts","switchIntro","switchView","handLever","turnEast","fasterBack","goBack","atStart","keepRunning","wantHead","escaped","theIdea","fuse","plate","underside","strip","claimed","spray","crater","find","burst","aloneTab","secure","vanishing","water","scatter","bang","fallFace"):
                im=cv2.LUT(im,np.minimum(255,9+246*(np.arange(256)/255.)**.68).astype(np.uint8))
            if starts['plate']-2.1<real<starts['RW']-.04 and f%4==0 and clip!='RW':
                tape.append(cv2.resize(im,(360,640),interpolation=cv2.INTER_AREA))
            if clip=='RW':
                k=int((len(tape)-1)*(1-phase))
                im=cv2.resize(tape[k],(720,1280),interpolation=cv2.INTER_LINEAR)
                im=cv2.convertScaleAbs(im,alpha=.88,beta=12)
                im[::4]//=2
                y=int(phase*1500-200)
                if 0<y<1170:im[y:y+80]=np.roll(im[y:y+80],round(19*math.sin(phase*53)),axis=1)
                for x in (296,410):
                    cv2.fillConvexPoly(im,np.array([(x-61,540),(x+45,480),(x+45,600)],np.int32),(233,245,255))
                sign(im,'REWIND',195)
            # A small push frames the proof item at the counter.
            if clip=="board":
                z=1.18+.24*phase
                x,y=360,round(570+42*phase)
                ww,hh=round(360/z),round(640/z)
                y=max(hh,min(1280-hh,y))
                im=cv2.resize(im[y-hh:y+hh,x-ww:x+ww],(720,1280),interpolation=cv2.INTER_LINEAR)
            if clip=='lastPlace' and real>65.86:
                crop=im[33:879,119:595]
                im=cv2.resize(crop,(720,1280),interpolation=cv2.INTER_LINEAR)
            if clip in ('leaveSmp','sponsor','invoice','grin','tabSafe'):
                im=cv2.resize(im[:960,90:630],(W,H),interpolation=cv2.INTER_LINEAR)
            if not cover_saved and clip=="aliveHunter" and phase>=.66:
                poster=im.copy()
                cv2.imwrite("result/TheWitnessRails-clean.jpg",cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4))
                sign(poster,"FAKE MY DEATH",172)
                cv2.imwrite("result/TheWitnessRails-cover.jpg",cv2.resize(poster,(1080,1920),interpolation=cv2.INTER_LANCZOS4))
                cover_saved=True
            if badge:sign(im,badge,170)
            motion(im,clip,tick,phase,real,text_at,icon,sign)
            # Word-highlighted bouncing captions during Brian's speech; comment hook on payoff tail!
            if real <= spoken_end+.19:
                while pidx + 1 < len(phrases) and real >= phrases[pidx + 1][0][0] - 0.03:
                    pidx += 1
                ln = phrases[pidx]
                ai = max(0, sum(u <= real + 0.025 for u, _, _ in ln) - 1)
                dt = max(0.0, real - ln[ai][0])
                b_px = round(14 * math.sin(min(1.0, dt / 0.16) * math.pi))
                hot = ln[ai][2].lower().strip(".,!?")
                ink = (
                    "#68ffff" if hot in ("head","blocks","diamond","emeralds","pearl","home","trophy","bounty","confirm")
                    else "#ff6565" if hot in ("hardcore","death","witness","boom","glow","sweat","tnt","explosion","lava","life","jump","sweat","burn","steals","enderman","mistake","block","shut","disappears","zombie","digging","creepers","hole")
                    else "#ffe455"
                )
                visible_until=ln[-1][0]+ln[-1][1]+.245
                if (clip=='RW' and phase<.43) or (clip!='RW' and real<=visible_until):
                    paste_center(im,render_line(tuple(x[2] for x in ln),ai,5.85,ink,b_px),967)

            else:
                # Warm ending payoff card -> drives comments!
                paste_center(im, render_line(("CASE CLOSED.",), 0, 4.6, "#72ff80", 0), 960)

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
    grid.save("result/TheWitnessRails-review.jpg", quality=92)
    for sname, simg in sme_imgs.items():
        simg.save("result/" + sname, quality=88)

    with open("result/TheWitnessRails.srt", "w") as srt:
        def tc(s):
            ms = round(s * 1000)
            return f"00:{ms//60000:02d}:{(ms//1000)%60:02d},{ms%1000:03d}"
        for idx, ln in enumerate(phrases):
            t_end = phrases[idx + 1][0][0] if idx + 1 < len(phrases) else spoken_end
            srt.write(f"{idx+1}\n{tc(ln[0][0])} --> {tc(t_end)}\n{' '.join(x[2] for x in ln)}\n\n")
    print(f"DONE {out_mp4} ({n_frames/FPS:.2f}s, {len(CUTS)} shots, {len(phrases)} caption chunks)")


if __name__ == "__main__":
    FONT = Image.open("font.png").convert("RGBA")
    main()
