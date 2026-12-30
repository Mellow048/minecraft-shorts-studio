from overlays import window
import cv2,sys,os,json,subprocess as sp,math,glob,io,zipfile,html
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
from functools import lru_cache
import numpy as np
cv2.setNumThreads(1)
W,H,FPS=720,1280,60
a=[
(0, 'salesman', 'SELLING MY DIAMOND?', 0),
(2.42, 'rename', '', 0),
(3.55, 'rename', 'Kevin', 'tail'),
(4.42, 'alley', '10 SECONDS AGO', 0),
(5.75, 'exchange', 'THE MARKET', 0),
(6.92, 'apple', '', 0),
(7.6, 'exchange', '+1 APPLE', 'tail'),
(8.04, 'pay', '', 0),
(9.35, 'testimony', '', 0),
(10.7, 'nameplate', 'KEVIN', 0.12),
(12.08, 'liar', '"You dropped it."', 0),
(13.79, 'test', '', 0.02),
(15.67, 'testimony', '', 0),
(17.14, 'floor', '', 0.02),
(18.39, 'liar', '', 0.05),
(19.05, 'wheels', '', 0.01),
(20.27, 'floor', '', 0.06),
(21.9, 'route', '', 0.01),
(23.27, 'owner', '', 0.33),
(24.06, 'receipt', 'HIS CHEST', 0),
(25.44, 'alley', '', 0.06),
(26.35, 'trapdoor', '', 0),
(27.87, 'receipt', '', 0),
(29.28, 'homecoming', 'BACK TO YOU', 0.1),
(30.27, 'money', '', 0),
(31.61, 'liar', '2 DIAMONDS', 'tail'),
(32.72, 'trapdoor', 'YOU HAVE 1', 0.04),
(33.76, 'one', '', 0),
(34.98, 'wheels', '', 0.05),
(35.95, 'receipt', '', 0.21),
(36.86, 'again', '', 0.08),
(37.65, 'homecoming', 'YOU STILL HAVE 1', 0.46),
(38.48, 'chest', '', 0),
(39.71, 'again', '', 0.14),
(40.53, 'twice', 'SAME DIAMOND', 0),
(41.71, 'win', 'KEVIN', 0),
(42.2, 'homecoming', '', 0),
(42.97, 'chest', '', 0.05),
(44.19, 'emptyshop', 'EMPTY CHEST', 0.01),
(45.12, 'owner', '', 0.83),
(45.93, 'emptyshop', '<Max> Where are my diamonds?', 'tail'),
]
b=[
(0, 'fare', '1 DIAMOND PER TRIP', 0),
(1.61, 'waterfront', '', 0),
(3.48, 'visitor', '', 0),
(4.93, 'argue', 'PAY AGAIN', 0),
(6.43, 'tree', '', 0),
(7.92, 'make', 'CRAFT', 0.04),
(9.07, 'sailing', '', 0),
(10.25, 'dock', '', 0),
(11.94, 'friendseat', 'FREE RIDES', 0),
(13.71, 'lines', '', 0),
(15.51, 'stranded', '0 CUSTOMERS', 0),
(17.54, 'offer', '5 DIAMONDS', 0.07),
(19.12, 'smash', '', 0),
(20.94, 'returns', '', 0),
(22.78, 'lonely', '', 0),
(23.4, 'tree', '', 0),
(24.56, 'two', 'BOAT #2', 0.09),
(26.01, 'more', '', 0.06),
(27.25, 'smash', '', 0),
(28.53, 'sale', '+5 DIAMONDS', 0.04),
(29.68, 'more', '', 0.13),
(31.07, 'broke', '0 DIAMONDS', 0),
(32.26, 'hands', 'BRIDGE FOR SALE', 0),
(33.44, 'hands', 'SOLD', 'tail'),
(34.43, 'demolish', '', 0.16),
(35.53, 'laugh', '', 0.05),
(36.39, 'broke', '"How will you get home?"', 0.15),
(37.61, 'five', '', 0.02),
(39.27, 'launch', '5 PLANKS', 0),
(40.54, 'passengers', '', .12),
(41.28, 'passengers', 'FREE RIDE', 'tail'),
]
def game_show(w,n):
    # Each shot is anchored to the spoken event in its own sentence.
    words=[v.lower().strip('.,!?') for u,v in w]
    order=[];p=0
    def cut(term,take,note='',trim=0):
        nonlocal p
        idx=next((j for j in range(p,len(words)) if words[j]==term),None)
        if idx is None:
            raise ValueError('Missing spoken cut point '+term+' after '+' '.join(words[max(0,p-4):p]))
        p=idx+1
        t=max(0,w[idx][0]-.044)
        order.append((t if order else 0,take,note,trim))
    cut("you","pressed","I CLICKED FIRST")
    cut("why","both","HE WON?!")
    cut("diamond","prize")
    cut("dad","judge")
    cut("first","reset","FIRST TO SERVER")
    cut("recorded","replay","REPLAY",.1)
    cut("clicked","reach","YOU CLICK",.06)
    cut("dad","reset")
    cut("wiring","symmetry","SAME WIRES")
    cut("another","server","THE OTHER RACE")
    cut("click","runone")
    cut("hundred","wire","YOU   100 ms")
    cut("his","fastwire","HIM   10 ms")
    cut("fifty","replay","YOU  0 + 100 = 100",.3)
    cut("message","scoreboard","HIM  50 + 10 = 60")
    cut("forty","glow","60 ms < 100 ms")
    cut("network","glance","NETWORK LAG")
    cut("turn","smooth")
    cut("two","reach","200 FPS",.13)
    cut("smooth","chair","",.31)
    cut("same","lose","SAME WINNER")
    cut("both","slowgame","BOTH WAIT")
    cut("sheep","goat")
    cut("slow","slowgame","SLOW TICKS")
    cut("server","judge","SERVER LAG",.3)
    cut("computer","runone")
    cut("dad","fix")
    cut("click","lighton")
    cut("finally","won")
    cut("brother","angry")
    cut("carries","answer")
    cut("ask","ask")
    cut("says","answer")
    cut("sitting","reveal","")
    bounds={c['name']:(c['to']-c['from'])/20 for fn in ('quiz','signal','clock','rack','button','rematch','serverchair') for c in json.loads(Path('plans/'+fn+'.json').read_text())['cameras']}
    for j in range(len(order)-1,-1,-1):
        start,src,note,q=order[j]
        end=order[j+1][0] if j+1<len(order) else n/FPS
        span=end-start
        if span>bounds[src]+.12:
            alt=next(x for x in ['both','reset','wire','prize','symmetry','seat','answer','reveal'] if x in bounds and x!=src and bounds[x]>=span*.5)
            if 'goat'==src:alt='slowgame'
            if 'reveal'==src:alt='answer'
            order.insert(j+1,(start+min(span*.58,bounds[src]-.025),alt,'',0))
    return order
def fetch(key):
    times=json.loads(Path('voice/'+key+'.json').read_text())
    assert times and len(times)>100
    pts=[(t['offset']/1e7+.016,html.unescape(t['text'])) for t in times]
    return pts,math.ceil(((times[-1]['offset']+times[-1]['duration'])/1e7+.31)*FPS)
def locate(n):
    paths=list(Path('raw').rglob(n+'.mp4'))
    if not paths:raise RuntimeError('Missing clip '+n)
    return str(max(paths,key=lambda p:p.stat().st_size))
def marks(key):
    w,n=fetch(key)
    shots={'a':a,'b':b}.get(key) or game_show(w,n)
    for i,(start,src,badge,offset) in enumerate(shots):
        f0=round(start*FPS);f1=round(shots[i+1][0]*FPS) if i+1<len(shots) else n
        yield f0,f1,src,badge,offset
def scaled(x,y,w,h):
    return (int((720-w)/2+x),int(y),int((720+w)/2+x),int(y+h))
def tokens(ws):
    lines=[]
    for t,word in ws:
        if not lines or len(lines[-1])>=3 or len(' '.join([v for _,v in lines[-1]]+[word]))>15 or t-lines[-1][-1][0]>.51:lines.append([])
        lines[-1].append((t,word))
    return lines
@lru_cache(maxsize=900)
def label(words,active,px,bright):
    widths=[sum(6 if a!=' ' else 4 for a in s) for s in words]
    z=min(px,(560-12*len(words)-10)/(sum(widths)+.01))
    coords=[];x=0
    for i,s in enumerate(words):
        for ch in s:
            u=ord(ch)%16*8;v=ord(ch)//16*8
            g=font.crop((u,v,u+8,v+8)).getchannel('A');r=g.getbbox()
            if not r:x+=round(4*z);continue
            h=g.crop((0,0,r[2],8)).resize((round(r[2]*z),round(z*8)),Image.Resampling.NEAREST)
            coords.append((x,h,i));x+=h.width+round(z)
        x+=round(z*.53)
    if x>581 and px>2.5:return label(words,active,px-.5,bright)
    m=Image.new('RGBA',(x+14,round(z*8)+24))
    for x,g,i in coords:m.paste(bright if i==active else 'white',(x+7,7,x+7+g.width,7+g.height),g)
    d=m.getchannel('A').filter(ImageFilter.MaxFilter(9))
    out=Image.new('RGBA',m.size)
    out.paste('#100d22',(3,5,m.width+3,m.height+5),d);out.paste('#100d22',(0,0,*m.size),d)
    out.alpha_composite(m)
    return np.array(out)
def paste(frame,a,y):
    h,w=a.shape[:2];x=(W-w)//2-14;y=round(y-h/2)
    assert 0<=x and x+w<=W and y>=0 and y+h<=H,(x,y,w,h)
    dest=frame[y:y+h,x:x+w];alpha=a[:,:,3,None].astype('f')/255
    dest[:]=dest+(a[:,:,:3][:,:,::-1].astype('f')-dest)*alpha
def assemble(k):
    groups,n=fetch(k);phrases=tokens(groups);idx=0
    target={'a':'Kevin','b':'Bridge','c':'Buzzer'}[k]
    Path('result').mkdir(exist_ok=True)
    raw_qa={}
    from datetime import timedelta
    for n0,n1,title,_,_ in marks(k):
        probe=cv2.VideoCapture(locate(title))
        report=[round(probe.get(cp),3) for cp in (3,4,5,7)]
        probe.release()
        raw_qa[title]=[report,n1-n0]
    print('Native takes',raw_qa,flush=True)
    Path('result/cameras.json').write_text(json.dumps(raw_qa))
    enc=sp.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr24','-video_size','720x1280','-framerate','60','-i','-','-i',k+'.wav','-c:v','libx264','-crf','17','-threads','3','-preset','veryfast','-pix_fmt','yuv420p','-af','loudnorm=I=-14:TP=-1.8:LRA=7','-c:a','aac','-ar','48000','-b:a','192k','-movflags','+faststart','result/'+target+'.mp4'],stdin=sp.PIPE)
    grid=Image.new('RGB',(720,224*math.ceil(len(list(marks(k)))/6)))
    for j,(f0,f1,src,badge,offset) in enumerate(marks(k)):
        video=cv2.VideoCapture(locate(src))
        count=round(video.get(cv2.CAP_PROP_FRAME_COUNT))
        hz=video.get(cv2.CAP_PROP_FPS)
        assert count>4 and hz>=59.9,(src,count,hz)
        start=max(0,count-(f1-f0)) if offset=='tail' else round(offset*hz)
        start=min(start,max(0,count-(f1-f0)))
        read=-1
        last_good=None
        for f in range(f0,f1):
            pos=start+round((f-f0)*min(1,(count-1-start)/max(1,f1-f0-1)))
            while read<pos:
                ok,frame=video.read();assert ok,(src,read,pos)
                read+=1
            light=float(frame[::16,::16].mean())
            if light<18:
                if last_good is not None:
                    frame=last_good
                else:
                    while light<18 and read+1<count:
                        ok,frame=video.read()
                        if not ok:break
                        read+=1
                        light=float(frame[::16,::16].mean())
                    if light<18:raise RuntimeError('Obscured camera '+src)
            else:last_good=frame
            im=frame.copy()
            assert im.shape==(1280,720,3)
            t=f/FPS
            typ=None
            if k=='a' and 3.48<=t<4.39:typ='named'
            if k=='a' and 43.34<=t<44.19:typ='empty'
            if k=='a' and 42.16<=t<43.07:typ='bag'
            if k=='b' and 7.92<=t<9.07:typ='craft'
            if k=='b' and 37.61<=t<39.27:typ='plank'
            if k=='b' and 39.27<=t<40.54:typ='craft'
            if typ:
                window(label,paste,im,typ,'Chest',(f-f0)/(f1-f0))
            if k=='a' and 37.41<=t<38.41:badge='BALANCE: 1'
            if k=='b' and 29.81<=t<30.99:badge='5 MORE DIAMONDS'
            if k=='c' and src=='closer':badge=''
            if badge:
                accent='#80fff9' if badge in ('Kevin','KEVIN','SOLD','FREE RIDES','FREE RIDE','SAME DIAMOND','BACK TO YOU') else '#ffda44'
                top=label((badge,),0,7.5,accent)
                paste(im,top,211)
            while idx+1<len(phrases) and t>=phrases[idx+1][0][0]-.028:idx+=1
            line=phrases[idx]
            i=max(0,sum(u<=t+.021 for u,w in line)-1)
            dt=max(0,t-line[i][0]);hot=line[i][1].lower()
            ink='#68ffff' if hot in ('kevin','diamonds','diamond','five','boat','free') else '#ff6565' if hot in ('gone','vanished','empty','steal','smashes','lost') else '#ffe455'
            s=label(tuple(w for u,w in line),i,7.5,ink)
            paste(im,s,861-10*max(0,1-dt/.135)**2)
            if f==(f0+f1)//2:
                img=Image.fromarray(cv2.resize(im,(120,214))[:,:,::-1]);grid.paste(img,(120*(j%6),224*(j//6)))
                if j==0:cv2.imwrite('result/'+target+'.jpg',im)
            enc.stdin.write(im.tobytes())
        video.release()
        print(src,f0,f1,count,flush=True)
    enc.stdin.close();assert enc.wait()==0
    grid.save('result/'+target+'-review.jpg',quality=92)
    with open('result/'+target+'.srt','w') as srt:
        def code(t):
            ms=round(t*1000)
            return '00:00:%02d,%03d'%(ms//1000,ms%1000)
        for i,line in enumerate(phrases):
            end=phrases[i+1][0][0] if i+1<len(phrases) else n/FPS
            print(i+1,code(line[0][0])+' --> '+code(end),' '.join(w for u,w in line)+'\n',sep='\n',file=srt)
if __name__=='__main__':
    font=Image.open('font.png').convert('RGBA')
    assemble(sys.argv[1])
