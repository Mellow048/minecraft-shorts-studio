"""Native Java footage with Minecraft chat, player list and inventory inserts."""
from pathlib import Path
from PIL import Image
import numpy as np,cv2,json,math
cams={c['name']:c for f in list(Path('plans').glob('echo_*.json'))+list(Path('plans').glob('proof_*.json')) for c in json.load(open(f))['cameras']}
for name,skin in [('red','hero'),('raze','owner'),('shop','girl')]:
    src=Image.open('skins/'+skin+'.png').convert('RGBA')
    face=src.crop((8,8,16,16))
    if src.width>=64:face.alpha_composite(src.crop((40,8,48,16)))
    face.save('items/'+name+'.png')
cuts=json.loads(Path("witness_edl.json").read_text())
final=cuts[-1][0]-.01
at={k:s for s,k,*_ in cuts}

def move(a,b,t):
    return int(round(a+(b-a)*t))

def motion(im,clip,tick,phase,real,text,icon,sign):
    def line(label,y=231,tint='#fffdf6',size=4.6):
        half=min(320,max(117,int(len(label)*size*3.4+18)))
        m=im[y-36:y+36,360-half:360+half]
        m[:]=(m*.24).astype(np.uint8)
        text(im,label,360,y,min(size,600/(len(label)*6.7)),tint)
    def card(label,item,y=195,tint='#ffe988'):
        d=im[y-49:y+49,93:627];d[:]=(d*.235).astype(np.uint8)
        icon(im,item,155,y,72)
        text(im,label,402,y,min(5,392/max(1,len(label)*6.5)),tint)
    def chat(who,words,y=205):
        line('<'+who+'> '+words,y,'#ffed97' if who=='Raze' else '#ffffff',4.25)
    def tab(showRed=True):
        names=[('Raze','raze')]+([('Red','red')] if showRed else [])
        y=163
        for name,skin in names:
            im[y-31:y+30,151:569]=(im[y-31:y+30,151:569]*.19).astype(np.uint8)
            icon(im,skin,189,y,45)
            text(im,name,314,y,4.96,'#fffcec')
            for i in range(5):
                cv2.rectangle(im,(468+i*13,y+12-6*i),(478+i*13,y+19),(61,228,102),-1)
            y+=65
    def loot(active=-1,head=False,total=3,y=737):
        things=['iron_sword','iron_chestplate','iron_boots']
        if total==4:things.append('red' if head else '?')
        for i,a in enumerate(things):
            x=360+int(117*(i-(len(things)-1)/2))
            cv2.rectangle(im,(x-57,y-57),(x+57,y+57),(30,32,35),-1)
            cv2.rectangle(im,(x-52,y-52),(x+52,y+52),(80,79,78) if a!='?' else (31,36,105),-1)
            if i==active:cv2.rectangle(im,(x-55,y-55),(x+55,y+55),(70,78,255) if a=='?' else (57,240,247),5)
            if a=='?':text(im,'?',x,y,7.4,'#ff6c63')
            else:icon(im,a,x,y,89)
    def marker(label,y):
        y=int(y)
        a=im[y-27:y+27,292:428]
        a[:]=(a*.2).astype(np.uint8)
        text(im,label,360,y,4.6,'#ffffff')
    if clip=='notDead':
        sign(im,'FAKE MY DEATH',177)
    if clip=='hunter':sign(im,'HUNTER',169)
    if clip=='gold':card('64 BLOCKS','diamond_block',180,'#70faff')
    if clip in ('board','poster'):
        if real>=final:
            card('KILL VERIFIED','red',179,'#83ff96')
            line('<Raze> I saw him die.',747,'#ffffff')
        elif clip=='poster' or real<9:card("Red's Head",'red',179)
        else:card('BOUNTY CLAIMED','red',198)
    if clip=='droppedGlass':card('GLASS BOTTLE','glass_bottle')
    if clip=='releaseOne':card('SPECTRAL ARROW','spectral_arrow')
    if clip=='revealGold' and 89<=tick<93:
        im[:]=cv2.addWeighted(im,.84,np.full_like(im,(14,223,255)),.16,0)
    if clip in ('followGhost','peekOak','stayOak','stayOak','peekOak','followGhost'):
        sign(im,'GLOWING',164)
        # Bring the recorded glowing outline up to three phone pixels.
        roi=im[263:914,90:630]
        wh=(roi.min(2)>193)&(roi.max(2)-roi.min(2)<29)
        narrow=(~wh)|(cv2.erode(wh.astype('uint8'),np.ones((5,5),np.uint8))==0)
        mask=cv2.dilate((wh&narrow).astype('uint8'),np.ones((3,3),np.uint8))>0
        roi[mask]=[51,249,255]
    if clip=='vanishRed':tab(tick<110)
    if clip=='collect' and real<19.75:sign(im,'DEATH = KICK')
    if clip=='type':chat('Raze','Nice try.')
    if clip=='auditIn':sign(im,'RIVER LOOT')
    if clip in ('swordCheck','armorCheck','bootCheck'):
        ix=['swordCheck','armorCheck','bootCheck'].index(clip)
        loot(ix,False,4,780)
    if clip=='emptySlot':
        sign(im,'MISSING HEAD')
        loot(3,False,4,763)
    if clip=='smirk':chat('Raze','No head. No pay.')
    if clip in ('oldHit','itemDrop','keepLoot','found','swap','faceTrade','takeHead','claimed'):
        if clip=='itemDrop' or clip=='keepLoot' or clip=='found' or clip=='takeHead' or clip=='claimed' or clip=='faceTrade':
            card("Red's Head",'red',188)
    if clip=='respawn':sign(im,'RESPAWN',157)
    if clip=='tenOffer':card('10 DIAMONDS?','diamond',210)
    if clip=='eleven':card('11.','diamond',205,'#ffce53')
    if clip=='dealDone':card('11 DIAMONDS','diamond',219,'#7dff90')
    if clip=='originalOwner':card('WOLF OWNER: RAZE','raze',189)
    if clip=='nameWolf':card('Red','name_tag',181)
    if clip in ('dogClose','aloneDog','stayPup'):marker('Red',319)
    if clip=='myName':card('RED','red',195,'#ff9279')
    if clip=='aliveHunter':tab()
    if clip=='waits':
        sign(im,'HIS SCREEN',155)
        line('Red blew up',697,'#fff9ec',5.68)
    if clip=='tabSafe' or (clip=='lastPlace' and real>=at['lastPlace']-1.5 and real<at['RW']):tab(False)
    if clip=='plate' and real>70:sign(im,'TRIGGER',187)
    if clip=='splitPower':sign(im,'TWO SIGNALS',161)
    if clip=='chamber' or clip=='pearlBob':card('STASIS','ender_pearl',183,'#69f5ff')
    if clip in ('foldDown','closeTrap') and tick>54:
        line('TRAPDOOR SHUT',164,'#83ff96')
    if clip=='leaveSmp':
        # Show the disconnect interface over the lower body during the final click.
        if tick<143:
            box=im[651:,0:720]
            box[:]=(box*.14).astype('uint8')
            cv2.rectangle(im,(96,713),(624,791),(39,39,39),-1)
            cv2.rectangle(im,(101,718),(619,786),(107,104,102),-1)
            text(im,'Disconnect',360,756,4.95,'#fffedf')
        tab(tick<143)
    if clip=='burst' and real>80:sign(im,'BLAST FIRST')
    if clip=='timers':sign(im,'DELAY')
    if clip=='dropper':loot(3,True,4,247)
    if clip in ('spray','scatter'):sign(im,'AFTER BLAST',169)
    if clip=='handIn':card("Red's Head",'red',198)
    if clip=='paid':card('BOUNTY PAID','diamond_block',187,'#70ffe9')
    if clip=='whoPaid':chat('Raze','Who paid?')
    if clip in ('buyer','sponsor'):card('POSTED BY RED','red',190,'#ffd84c')
    if clip=='bounty' and real>85:chat('Raze','Confirmed.')
    if clip in ('bang','burst') and 151<=tick<=157:
        v=.42*(157-tick)/6
        im[:]=cv2.addWeighted(im,1-v,np.full_like(im,(196,241,255)),v,0)
    if clip=='landHome' and 58<=tick<64:
        im[:]=cv2.addWeighted(im,.82,np.full_like(im,(207,47,207)),.18,0)
    if clip in ('oldHit','blastOff') and ((clip=='oldHit' and 30<=tick<=34) or (clip=='blastOff' and 45<=tick<=49)):
        im[:]=cv2.addWeighted(im,.88,np.full_like(im,(0,0,242)),.12,0)
