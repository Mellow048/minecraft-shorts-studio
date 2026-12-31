"""Story inserts in the same pixel type and Java materials as the action."""
from pathlib import Path
from PIL import Image
import numpy as np,cv2,json,math
cams={c['name']:c for f in Path('plans').glob('echo_*.json') for c in json.load(open(f))['cameras']}
head=Image.open("skins/hero.png").convert("RGBA")
face=head.crop((8,8,16,16))
if head.width>=64:face.alpha_composite(head.crop((40,8,48,16)))
face.save("items/red.png")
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
    if clip=='gold':
        card('64 BLOCKS','diamond_block','#57fcff',184)
    if clip=='bottle':
        icon(im,'glass_bottle',360,692+round(24*phase),93)
    if clip=='flight':icon(im,'spectral_arrow',360,598,97)
    if clip in ('bright','shine') and tick>=51:
        # Read the gold outline as a moving target, including clients with entity outlines disabled.
        for j in range(7):
            x=round(360+100*math.sin(phase*4+j*1.3))
            y=round(420+(j*59+phase*300)%388)
            cv2.drawMarker(im,(x,y),(35,249,255),cv2.MARKER_CROSS,14,3)
        sign(im,'GLOWING',168)
    if clip in ('vanishRed','aloneTab','logout'):
        roster(clip!='aloneTab' and (tick<110 if clip=='vanishRed' else tick<103))
    if clip=='type' and phase>=.1:
        if phase>.1:card('<Raze> nice try.','','#ffec91',208)
    if clip=='stream' and real>20:
        for j,item in enumerate(['iron_sword','iron_chestplate','golden_apple','iron_boots','red']):
            x=150+105*j;y=231
            cv2.rectangle(im,(x-49,y-49),(x+49,y+49),(32,33,36),-1)
            cv2.rectangle(im,(x-45,y-45),(x+45,y+45),(102,102,102) if j<4 else (39,34,127),-1)
            if j<4:icon(im,item,x,y,81)
            else:text(im,'?',x,y,7.1,'#ff766c')
    if clip in ('itemDrop','keepLoot','found','claimed','handIn','board','find','swap'):
        if clip=='board' and real>77:
            card('KILL VERIFIED','red','#79ff93',215)
        elif clip in ('found','keepLoot','swap'):card('Red\'s Head','red','#64ffff',195)
        elif clip in ('itemDrop','claimed','find','board'):card('Red\'s Head','red','#ffe16c',261 if real<2.6 else 188)
    if clip=='buyer':card('POSTED BY RED','red','#ffe576',209)
    if clip=='green':
        for j in range(3):
            if tick>=64+7*j:icon(im,'emerald',262+j*98,219,82)
    if clip=='timers' and real>61:sign(im,'+1 SECOND')
    if clip=='dust' and real>55:sign(im,'REDSTONE')
    if clip=='closeTrap':icon(im,'ender_pearl',360,264,95)
    if clip in ('bang','burst') and 151<=tick<=157:
        intensity=.53*(157-tick)/6
        im[:]=cv2.addWeighted(im,1-intensity,np.full_like(im,(195,243,255)),intensity,0)
    if clip in ('blastOff','oldHit') and ((clip=='blastOff' and 45<=tick<=49) or (clip=='oldHit' and 30<=tick<=34)):
        im[:]=cv2.addWeighted(im,.86,np.full_like(im,(0,0,208)),.14,0)
    if clip in ('paid','whoPaid') and real>71.1:
        card('BOUNTY PAID','diamond_block','#8cffff',205)
