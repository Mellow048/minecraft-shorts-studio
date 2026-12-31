"""Story inserts in the same pixel type and Java materials as the action."""
from pathlib import Path
from PIL import Image
import numpy as np,cv2,json,math
cams={c['name']:c for f in Path('plans').glob('echo_*.json') for c in json.load(open(f))['cameras']}
head=Image.open("skins/hero.png").convert("RGBA")
face=head.crop((8,8,16,16))
if head.width>=64:face.alpha_composite(head.crop((40,8,48,16)))
face.save("items/red.png")
end_time=json.loads(Path("echo_edl.json").read_text())[-1][0]-.01
def motion(im,clip,tick,phase,real,text,icon,sign):
    def card(label,asset='',tint='#fffcec',y=261):
        x=360
        l=98;r=622
        im[y-48:y+48,l:r]=(im[y-48:y+48,l:r]*.21).astype('uint8')
        if asset:
            icon(im,asset,l+60,y,76)
            x+=38
        text(im,label,x,y,min(4.8,423/(len(label)*6.7)),tint)
    def roster(show):
        for i,name in enumerate(['Raze','Red'] if show else ['Raze']):
            y=152+64*i
            im[y-29:y+29,148:572]=(im[y-29:y+29,148:572]*.26).astype('uint8')
            text(im,name,311,y,4.88,'#fffcea')
            for col in range(5):
                cv2.rectangle(im,(476+col*11,y+15-col*7),(483+col*11,y+20),(70,231,95),-1)
    def inspect(items,focus=-1,y=236):
        for slot,asset in enumerate(items):
            x=360+105*slot-105*(len(items)-1)//2
            cv2.rectangle(im,(x-49,y-49),(x+49,y+49),(25,25,31),-1)
            color=(48,38,151) if asset=='?' else (102,102,102)
            cv2.rectangle(im,(x-45,y-45),(x+45,y+45),color,-1)
            if slot==focus:cv2.rectangle(im,(x-48,y-48),(x+48,y+48),(35,234,255),5)
            if asset=='?':text(im,'?',x,y,7.1,'#ff766c')
            else:icon(im,asset,x,y,81)
    def message(line,y=211):
        a=120;b=600
        im[y-33:y+33,a:b]=(im[y-33:y+33,a:b]*.23).astype(np.uint8)
        text(im,line,360,y,min(4.3,435/(len(line)*6.7)),'#fffbea')
    if clip=='gold' and real<6:card('64 BLOCKS','diamond_block','#57fcff',184)
    if clip=='board':
        if real<2.7: card("Red's Head",'red','#ffe16c',203)
        elif real<end_time: card("Red's Head",'red','#ffe16c',181)
        else:
            card('KILL VERIFIED','red','#79ff93',181)
            message('<Raze> I saw him die.',737)
    if clip=='type' and tick<166:message('<Raze> Nice try.')
    
    if clip in ('shine','bright') and tick>=51:
        for j in range(7):
            x=int(360+100*math.sin(phase*4+j*1.31))
            y=int(420+(j*53+phase*306)%383)
            cv2.drawMarker(im,(x,y),(35,249,255),cv2.MARKER_CROSS,13,3)
        sign(im,'GLOWING',175)
    if clip in ('vanishRed','aloneTab','logout'):
        roster(clip!='aloneTab' and (tick<110 if clip=='vanishRed' else tick<103))
    if (clip=='type' and tick>=166) or (clip=='stream' and real>14.2):
        inspect(['iron_sword','iron_chestplate','golden_apple','iron_boots','?'],4)
    if clip in ('itemDrop','keepLoot','found','claimed','handIn','find','swap','bounty'):
        if clip=='bounty' and real>44:message('<Raze> Confirmed.')
        else:card("Red's Head",'red','#ffe16c',196)
    if clip=='poster':card('HEAD REQUIRED','red','#ffe16c',194)
    if clip=='buyer' and real<7:sign(im,'STILL ALIVE',180)
    if clip=='green' and tick>=64:
        for j in range(3):
            if tick>=64+j*7:icon(im,'emerald',265+j*95,216,81)
    if clip=='buyer' and real>45:card('POSTED BY RED','red','#ffe576',199)
    if clip=='whoPaid':message('<Raze> Who paid?')
    if clip=='paid' and real>47:card('BOUNTY PAID','diamond_block','#91ebff',201)
    if clip=='timers':sign(im,'DELAY')
    if clip=='closeTrap':sign(im,'TRAPDOOR')
    if clip=='dropper':
        inspect(['iron_chestplate','red','iron_sword'],1)
    if clip in ('bang','burst') and 151<=tick<=157:
        k=.57*(157-tick)/6
        im[:]=cv2.addWeighted(im,1-k,np.full_like(im,(195,243,255)),k,0)
    if clip in ('blastOff','oldHit') and ((clip=='blastOff' and 45<=tick<=49) or (clip=='oldHit' and 30<=tick<=34)):
        im[:]=cv2.addWeighted(im,.86,np.full_like(im,(0,0,208)),.14,0)
    if clip=='backHome' and 55<tick<61:
        im[:]=cv2.addWeighted(im,.85,np.full_like(im,(205,38,201)),.15,0)
