"""The stonemasons. A hillside village, a daylight raid and a midnight heist."""
from build_b_v3 import init_plan,add_ev,add_fill,add_put,add_cam,save,give,add_item_arc
from random import Random

def fill(*a):add_fill(q,*a)
def put(*a):add_put(q,*a)
def ev(t,*a):add_ev(p,t,*a)
def act(t,v,**args):p['actions'].append(dict(t=t,do=v,**args))
def shot(p,n,a,b,i,k,f=69):add_cam(p,n,a,b,i[:3],i[3:],k[:3],k[3:],f)
def fx(t,k,x,y,z,n=18):
    ev(t,f'particle {k} ~{x} ~{y} ~{z} .28 .32 .28 .05 {n} force')
def unit(kind,x,y,z,tag,yaw=0,more=''):
    q.append(f'summon {kind} ~{x} ~{y} ~{z} {{Tags:["{tag}"],PersistenceRequired:1b,NoAI:1b,Silent:1b,Rotation:[{yaw}f,0f]{more}}}')
def worker(x,y,z,tag='mason',yaw=0):
    unit('villager',x,y,z,tag,yaw,',VillagerData:{profession:"minecraft:mason",type:"minecraft:plains",level:3}')
def target(k):return '@e[tag='+k+',limit=1]'
def path(t,n,d,*points):
    ev(t,f'!path tag:{n} {d} '+' '.join(str(i) for pt in points for i in pt))
def block(t,x,y,z,b):
    ev(t,f'setblock ~{x} ~{y} ~{z} {b}')
def box(t,x,y,z,X,Y,Z,b):
    ev(t,f'fill ~{x} ~{y} ~{z} ~{X} ~{Y} ~{Z} {b}')
def blink(t,x,y,z,tag):
    fx(t,'portal',x,y+1.25,z,70)
    ev(t+1,'tp '+target(tag)+' ~29 ~0 ~-8')
def ender(x,y,z,name,loaded=False,yaw=0):
    unit('enderman',x,y,z,name,yaw,',carriedBlockState:{Name:"minecraft:stone_bricks"}' if loaded else '')
def carry(t,n,b='stone_bricks'):
    ev(t,'data merge entity '+target(n)+' {carriedBlockState:{Name:"minecraft:'+b+'"}}')
def world(name,pos=(0,0,10),face=(0,1,0),length=164,clock=2350):
    global p,q
    p=init_plan('heist_'+name,list(pos),list(face),length,[],{})
    q=p['setup']
    q[0]='time set '+str(clock)
    p['export']['timeOfDay']=clock
    q+=['gamerule do_daylight_cycle false','gamerule do_fire_tick false','gamerule do_tile_drops false','team add story','team modify story collisionRule never','team join story @p']
    fill(-45,-1,-42,45,-1,40,'grass_block')
    fill(-2,-1,-18,2,-1,31,'dirt_path')
    fill(-2,-1,-8,2,-1,14,'packed_mud')
    for a in [-1,1]:
        for z in range(-25,27,7):
            x=a*14
            fill(x-2,-1,z-2,x+2,-1,z+2,'farmland[moisture=7]')
            fill(x-2,0,z-2,x+2,0,z+2,'wheat[age=7]')
            put(x,-1,z,'water')
        for n,z in enumerate([-16,-7,3,14,23]):
            x=(10+n%2)*a
            fill(x-3,0,z-3,x+3,3,z+3,'white_terracotta')
            for dx in [-3,3]:
                for dz in [-3,3]:fill(x+dx,0,z+dz,x+dx,4,z+dz,'spruce_log')
            for v in range(4):
                fill(x-4+v,4+v,z-4,x+4-v,4+v,z+4,'spruce_planks' if n%2 else 'bricks')
            for d in [-1,1]:
                fill(x-3*d,1,z-1,x-3*d,2,z+1,'glass')
                fill(x-1,1,z-3*d,x+1,2,z-3*d,'glass')
                put(x-d*4,3,z+1,'lantern')
                put(x-d*4,3,z-1,'lantern')
            fill(x+1,5,z, x+1,8,z,'stone_bricks')
            put(x+1,9,z,'campfire')
    fill(-39,0,-22,-24,12,-14,'air')
    fill(28,0,-14,42,14,-7,'air')
    rng=Random(413)
    for i in range(110):
        x,z=rng.randint(-35,35),rng.randint(-31,32)
        if abs(x)<18 and abs(z)<24 or x<-20 or x>22:continue
        h=rng.randint(4,8)
        fill(x,0,z,x,h,z,'oak_log')
        fill(x-2,h-2,z-2,x+2,h,z+2,'oak_leaves[persistent=true]')
        fill(x-1,h+1,z-1,x+1,h+1,z+1,'oak_leaves[persistent=true]')
    for x in (-5,5):
        for z in (7,14,21,-12):
            fill(x,0,z,x,2,z,'spruce_fence')
            put(x,3,z,'lantern')
            put(x,0,z+1,'poppy')
            put(x,0,z-1,'oxeye_daisy')
    for z in (-24,24):
        for y in range(6):
            fill(-18+y,y,z+y,18-y,y,z+y+1,'grass_block')
    return p

def shell(prefix):
    # Every return to the castle shares this geometry, including the roof silhouette and stairs.
    def F(x,y,z,X,Y,Z,b):
        prefix(f'fill ~{x} ~{y} ~{z} ~{X} ~{Y} ~{Z} {b}')
    def B(x,y,z,b):prefix(f'setblock ~{x} ~{y} ~{z} {b}')
    for side in (-1,1):
        F(2*side,0,0,5*side,4,0,'stone_bricks')
        F(6*side,0,-8,6*side,4,0,'stone_bricks')
        F(4*side,0,-2,6*side,7,0,'stone_bricks')
        F(4*side,4,0,6*side,4,0,'polished_andesite')
        F(5*side,2,0,5*side,3,0,'iron_bars')
        for i in (4,6):
            B(i*side,8,0,'stone_bricks')
            B(i*side,8,-2,'stone_bricks')
        F(5*side,8,-1,5*side,11,-1,'oak_fence')
        F(5*side,10,-1,5*side+2,11,-1,'red_wool')
        B(5*side,6,1,'red_wall_banner[facing=south]')
        B(3*side,5,0,'stone_bricks')
        B(3*side,2,1,'lantern[hanging=true]')
        B(3*side,3,1,'oak_planks')
        B(2*side,1,1,'wall_torch[facing=south]')
    F(-6,0,-9,6,5,-9,'stone_bricks')
    F(-2,3,0,2,5,0,'stone_bricks')
    for x in (-2,0,2):B(x,6,0,'stone_bricks')
    B(0,4,0,'chiseled_stone_bricks')
    B(0,4,1,'bell[attachment=single_wall,facing=south]')
    F(-1,0,0,1,2,0,'iron_bars')
    F(-3,0,-8,3,6,-6,'stone_bricks')
    for a in range(4):
        F(-4+a,7+a,-9,4-a,7+a,-5,'red_concrete')
    for n in range(3):F(-4,0,1+n,-3,2-n,1+n,'stone_brick_stairs[facing=north]')
def intro():
    world('steps',(0,0,0),(0,1,5),154)
    unit('iron_golem',0,0,5.84,'boss',180)
    q.append(give('@p','cobblestone'))
    for i in range(3):
        act(6+15*i,'jump')
        act(11+i*15,'swing')
        block(11+i*15,0,i,0,'cobblestone')
        fx(11+i*15,'cloud',0,i+.8,0,5)
    act(45,'look',at=[0,1.65,5.4])
    ev(46,'!walkmob tag:boss 0 4.83 .15')
    for i in range(3):
        box(59+i*6,-1,0,3-i,1,i,3-i,'stone_bricks')
        fx(59+i*6,'cloud',0,i+1,3-i,11)
    path(78,'boss',31,(0,0,4.37),(0,1,3.37),(0,2,2.3),(0,3,1.33))
    act(95,'swing')
    ev(112,'execute as @p run damage @s 1 generic','particle crit ~ ~4 ~0 .3 .5 .2 .2 17')
    act(111,'jump')
    act(112,'sprint',to=[0,3,-5])
    act(122,'look',at=[0,4,1])
    shot(p,'high',16,50,[4,4.5,5,0,2.2,1.8],[4.4,5,3.3,0,2.83,1.26],80)
    shot(p,'stack',1,47,[5.6,1.4,-2.6,0,1.4,0],[5.2,3.7,-2,0,3,0],74)
    shot(p,'safe',37,68,[4.64,4.36,-2.68,0,2.34,2.31],[5.82,3.81,1.48,0,2.39,2.44],87)
    shot(p,'stairs',49,85,[-6.39,3.26,3.78,0,1.91,2.36],[-6.09,3.92,2.6,0,2.01,2.08],80)
    shot(p,'climb',76,112,[-6.73,4.84,2.4,0,2.43,2.11],[-5.43,4.29,1.73,0,3.84,1.14],74)
    shot(p,'bash',97,135,[6,4.43,-.11,0,4.43,.8],[5.82,4.35,-3.06,0,3.21,-1.6],81)
    shot(p,'goFace',42,74,[.52,2.25,3.57,0,2.16,5.4],[-.47,1.89,3.66,0,2.24,4.92],72)
    shot(p,'above',46,90,[.1,11.51,2.09,0,.01,2.23],[.83,10.26,2,0,.27,2.32],78)
    save(p)
def build():
    world('build',(2,0,4),(0,2,0),176)
    worker(-1,0,2,'bob',180);worker(1,0,2,'jim',180)
    worker(3.3,0,1,'chief',140)
    ev(1,'!walkmob tag:bob -4 2 .11','!walkmob tag:jim 4 2 .11')
    cmds=[]
    shell(cmds.append)
    import re
    def level(line):
        return int(re.findall(r'~(-?\d+)',line)[1])
    for k,c in enumerate(sorted(cmds,key=level)):
        t=7+int(k*70/len(cmds))
        ev(t,c)
    for t in range(8,78,6):
        act(t,'swing')
        fx(t,'cloud',.2,1+t*.06,.3,9)
    ev(63,'!face tag:bob 1 1','!face tag:jim -2 1')
    ev(83,'!walkmob tag:bob -1.78 3.52 .099','!walkmob tag:jim 1.4 4.21 .13')
    shot(p,'brick',1,38,[-1,1.3,4.38,-1,1,1.83],[-3,1.56,5,-2.99,1.05,1.87],66)
    shot(p,'grow',3,84,[5.41,3.8,16,0,2.81,0],[.7,5.2,15.35,0,4.73,-.5],79)
    shot(p,'keep',76,115,[-3.37,3.12,15,0,4,0],[2.07,4.13,14.14,0,4.49,0],86)
    shot(p,'flag',68,98,[2.48,9.45,4.5,5.28,9.55,-1],[3.92,10.36,3.21,5.81,10,-.87],72)
    shot(p,'emptyLot',113,161,[-3.37,3.12,15,0,4,0],[2.07,4.13,14.14,0,3.1,0],86)
    ev(110,'fill ~-7 ~0 ~-10 ~8 ~14 ~3 air','time set 0','kill @e[type=item]')
    ev(119,'!walkmob tag:bob -1 0 .104','!walkmob tag:jim .25 -.82 .123')
    shot(p,'confused',127,166,[-.22,1.67,-4.8,0,1,1.7],[-.52,1.47,-3.6,-.21,1.31,.06],69)
    save(p)
intro()
build()
def raid():
    world('raid',(3.9,4,0),(.1,0,7),202,13300)
    shell(q.append)
    unit('iron_golem',-1.25,0,3.47,'guard',0)
    unit('skeleton',1,0,9.32,'sniper',187)
    unit('zombie',.1,0,6.66,'rush',180)
    worker(3.22,0,2.34,'chief',90)
    q.extend([give(target('sniper'),'bow'),give('@p','stone_button')])
    put(2,1,1,'oak_button[face=wall,facing=south]')
    def fire(t):
        ev(t,'!aim tag:sniper')
        ev(t+18,'!unaim tag:sniper','summon arrow ~1.04 ~1.57 ~8.67 {Motion:[0.16d,-0.017d,-1.10d],pickup:0b,NoGravity:1b}')
        fx(t+25,'crit',2,1.45,1,6)
    fire(8)
    ev(34,'kill @e[type=arrow]','summon arrow ~2 ~1.5 ~1.27 {Motion:[0d,0d,-0.22d],NoGravity:1b}')
    ev(136,'kill @e[type=arrow]','summon arrow ~2 ~1.5 ~1.32 {Motion:[0d,0d,-0.25d],NoGravity:1b}')
    block(33,2,1,1,'oak_button[face=wall,facing=south,powered=true]')
    for u in range(3):box(34+u*3,-1,u,0,1,u,0,'air')
    path(43,'rush',34,[0,0,6.56],[0,0,4],[0,0,1],[0,0,-1.5],[0,0,-4.45])
    ev(56,'!face tag:guard 0 -3','!face tag:chief 0 -1')
    fx(66,'angry_villager',-1.25,2.8,3.47,3)
    ev(80,'kill @e[type=arrow]','!walkmob tag:chief 3.07 2.28 .1','!face tag:guard 0 11')
    for h in range(3):box(78+h*2,-1,2-h,0,1,2-h,0,'iron_bars')
    block(91,2,1,1,'air')
    fx(91,'cloud',2,1.35,1,8)
    block(99,2,1,1,'stone_button[face=wall,facing=south]')
    ev(102,'!face tag:chief 1 9')
    ev(104,'tp '+target('chief')+' ~4.12 ~0 ~3.43 133 0')
    fire(110)
    ev(141,'!face tag:guard 1 10','!walkmob tag:guard -.8 5.8 .083')
    ev(153,'!walkmob tag:sniper 1 12 .1')
    ev(168,'!face tag:chief 2 1')
    shot(p,'draw',4,35,[-.45,1.17,7.47,1,1.31,9.3],[.23,1.49,7.3,1,1.41,9.27],63)
    shot(p,'miss',10,39,[1.11,2.5,11,.1,1.43,3.72],[1.31,2.02,10.62,1.34,1.56,2.1],75)
    shot(p,'whizz',23,37,[3.64,2.62,8.86,1.11,1.6,8.04],[2.62,2.34,3.81,1.94,1.45,1.05],72)
    shot(p,'button',20,49,[1.59,1.64,3.17,2,1.45,1.06],[2.27,1.45,2.87,2,1.47,1.11],58)
    shot(p,'guard',14,41,[-.34,1.54,6.44,-1.25,1.94,3.47],[-.81,1.74,6.26,-1.25,2.21,3.41],65)
    shot(p,'lift',27,54,[.34,1.6,6.07,0,1.24,.02],[-.03,1.38,4.63,0,1.43,0],72)
    shot(p,'breakin',43,75,[-.32,1.45,2,.1,1.1,6.05],[.21,1.49,-5,0,1.1,-3.1],76)
    shot(p,'inside',57,82,[2.46,1.47,-4.81,.01,1.23,0],[1.91,1.4,-5.02,.06,1.15,-3.81],76)
    shot(p,'repair',79,110,[.47,1.59,4.45,2.7,1.27,1.91],[.49,1.42,3.43,2,1.27,1.55],69)
    shot(p,'retry',108,139,[2.41,1.26,7.68,1.05,1.35,9.31],[1.48,1.81,7.44,1,1.34,9.32],62)
    shot(p,'stone',120,159,[1.59,1.64,3.17,2,1.45,1.06],[2.27,1.45,2.87,2,1.47,1.11],58)
    shot(p,'shut',134,171,[1.26,1.81,6.61,0,1.53,0],[1.39,2.24,5.74,.48,1.46,0],77)
    shot(p,'won',146,183,[1.16,3.56,1.89,1.69,1.35,8.8],[-.02,3.65,2.7,.99,1.26,9.63],70)
    save(p)
def theft():
    world('theft',(-2,0,5.15),(-2,1.56,0),175,16350)
    shell(q.append)
    ender(-1.12,0,5.44,'sneak',False,180)
    q.append(give('@p','stone_bricks'))
    for t in (3,74):
        ev(t,'!walkmob tag:sneak -.92 1.06 .133')
    def steal(t):
        block(t,-2,1,0,'air')
        carry(t,'sneak')
        ev(t,'!face tag:sneak -1 6')
        add_item_arc(p,'brick'+str(t),t,15,[-2,1.47,.46],[-1.06,1.02,1.61],size=.86,item='stone_bricks')
        fx(t+3,'end_rod',-1.11,1.1,1.48,8)
        fx(t,'portal',-1.89,1.18,.73,22)
        blink(t+16,-.92,1.2,1.06,'sneak')
    steal(39)
    act(45,'walk',to=[-2,0,2.52])
    act(57,'look',at=[-2,1.48,0])
    act(67,'swing')
    block(68,-2,1,0,'stone_bricks')
    fx(68,'cloud',-2,1.5,.7,6)
    ev(74,'tp '+target('sneak')+' ~-.93 ~0 ~2.85 180 0','data remove entity '+target('sneak')+' carriedBlockState')
    fx(74,'portal',-.93,1.21,2.85,45)
    steal(93)
    act(99,'look',at=[-.9,2.5,1.25])
    act(115,'look',at=[-2,1.31,0])
    act(122,'sneak',on=True)
    act(130,'sneak',on=False)
    act(135,'look',at=[1.25,6,1.33])
    for i,(x,y,z) in enumerate([(-4,8,0),(2,6,0),(4,8,0),(3,0,2),(-.48,0,3.8)]):
        ender(32+i,0,-12,'friend'+str(i))
        ev(125+i*5,'tp '+target('friend'+str(i))+f' ~{x} ~{y} ~{z} 0 0')
        fx(126+i*5,'portal',x,y+1,z,52)
        ev(133+i*5,'!face tag:friend'+str(i)+' -2 3')
    q.append('time set 13600')
    p['export']['timeOfDay']=13600
    shot(p,'visitor',2,38,[1.13,1.04,1.6,-1,1.43,5.31],[.41,1.1,.71,-1,1.45,1.82],78)
    shot(p,'reach',24,53,[-1.97,2.26,5.36,-1.29,1.49,.9],[-1.73,2,5.11,-1.49,1.37,.75],68)
    shot(p,'stoneLift',34,60,[.44,1.45,4.7,-1.41,1.42,.93],[.04,1.66,4.14,-1.27,1.37,1.18],71)
    shot(p,'blink',46,70,[1.5,1.95,4.26,-1.29,1.47,1],[.8,1.5,3.99,-1.62,1.3,.98],72)
    shot(p,'patch',54,83,[-.55,1.72,4.33,-2,1.51,.42],[-.89,1.66,3.86,-1.97,1.46,.26],68)
    shot(p,'back',70,100,[1.25,1.78,3.86,-1.21,1.48,2.09],[1.37,1.22,2.83,-1.33,1.44,1.1],78)
    shot(p,'again',82,115,[.78,2.58,4.8,-1.19,1.65,1],[.19,1.71,4.27,-1.24,1.61,1.12],75)
    shot(p,'shrug',108,137,[-1.23,1.56,.34,-2,1.29,2.61],[-1.7,1.74,.69,-2,1.54,2.51],72)
    shot(p,'backup',117,164,[.44,2.61,13,0,4,0],[-1.7,4.66,11.9,.07,4.9,0],84)
    shot(p,'heads',138,169,[2.05,2.17,8.16,-.29,1.75,3.67],[1.04,1.57,7.13,-.46,2.01,3.77],67)
    save(p)
raid()
theft()
def swarm():
    world('swarm',(2,0,9),(0,3,0),186,17500)
    shell(q.append)
    # The same frontal time lapse includes every contributing thief.
    for n in range(28):
        ender(-34+n%9,0,-18-n//9,'e'+str(n))
    def hop(n,t,x,y,z,bx,by,bz):
        who='e'+str(n)
        ev(t,f'tp {target(who)} ~{x} ~{y} ~{z} 180 0')
        fx(t,'portal',x,y+1.2,z,30)
        block(t+4,bx,by,bz,'air')
        carry(t+4,who)
        ev(t+4,'!face tag:'+who+' 0 9')
        add_item_arc(p,'haul'+str(n),t+4,7,[bx,by+.37,bz+.41],[x,1.04+y,z+.59],size=.95,item='stone_bricks')
        fx(t+4,'cloud',bx,by+.4,bz,7)
        blink(t+11,x,y,z,who)
    for n,(x,y) in enumerate([(-2,1),(-2,2),(-2,0),(2,1),(2,2),(2,0)]):
        hop(n,3+n*5,x*.61,0,1.33,x,y,0)
    for i in range(6):
        hop(6+i,34+3*i,(i-3)*.73,0,1.43,i-3,4 if i!=0 else 3,0)
    for yy in range(6,-1,-1):
        box(43+(6-yy)*3,-3,yy,0,3,yy,0,'air')
        if yy>0:box(43+(6-yy)*3,-3,yy,1,3,yy,1,'air')
    for i in range(6):
        side=1 if i%2 else -1
        hop(12+i,65+i*4,side*5,7-i//2,1,side*5,7-i//2,0)
    for y in range(12,-1,-1):
        for a in [-1,1]:
            box(68+(12-y)*3+int(a>0)*3,4*a,y,-2,6*a+2,y,1,'air')
            fx(68+(12-y)*3+int(a>0)*3,'portal',5*a,max(.3,y),0,30)
    for y in range(12,-1,-1):
        box(85+(12-y)*2,-7,y,-10,8,y,-1,'air')
    for i in range(5):
        hop(18+i,106+i*5,-2.09,0,2.36,-3-i%2,0,1+i%3)
    box(134,-6,0,-11,8,14,3,'air')
    ev(136,'kill @e[type=item]')
    ender(-2.15,0,6.4,'last',True,-90)
    ev(2,'tp '+target('last')+' ~20 ~0 ~8')
    ev(136,'tp '+target('last')+' ~-2 ~0 ~2 0 0')
    path(136,'last',44,[-2,0,2],[0,0,4.78],[.04,0,7.55],[-.2,0,10.74])
    for tick in range(137,179):
        f=(tick-137)/42
        ev(tick,'execute at '+target('last')+' run particle end_rod ~ ~1 ~.61 .04 .05 .04 0 1')
    act(144,'look',at=[-.16,1.51,8.32])
    q.append('time set 13950')
    p['export']['timeOfDay']=13950
    shot(p,'pair',1,37,[-.72,2.21,5.9,-1.19,1.41,.6],[.34,1.84,5.11,-.75,1.46,.5],78)
    shot(p,'theftLine',4,43,[-3,1.7,4.85,-.7,1.56,1.2],[2.25,1.43,4.65,1,1.48,.89],76)
    shot(p,'reverse',21,57,[.23,1.01,-3.99,-1.28,1.43,0],[-.61,1.44,-3.25,-1,1.45,.12],80)
    shot(p,'collapse',31,73,[1.64,3.14,11,0,2.36,.16],[-1.73,3.41,10.34,0,1.8,0],86)
    shot(p,'spire',59,98,[1.94,8.51,6.92,-4,7,-.11],[-.44,5.22,5.7,-4.54,2.82,-.02],78)
    shot(p,'vanish',63,110,[-.68,5.52,15.27,.2,4.15,-.07],[2.31,5.09,12.34,.12,1.17,-1],87)
    shot(p,'lastStep',106,141,[-2.48,4.29,8.16,-2.68,.74,1.88],[-2.81,3.37,6.89,-2.96,1.14,2.19],71)
    shot(p,'tracks',133,176,[1.57,5.55,9.17,0,1,3.65],[3.7,4.81,12.83,0,1.32,8.87],75)
    shot(p,'road',138,180,[2.44,1.89,7.69,-1.73,1.17,2.63],[2.3,1.26,15.46,-.4,1.51,10.14],72)
    save(p)
def resale():
    world('deal',(.53,2,27),(-.2,1.21,34),192,1500)
    shell(q.append)
    worker(-2.3,0,7.82,'buyer',180)
    ender(.65,0,3.67,'seller',False,0)
    ender(-4.18,0,7.04,'porter',True,180)
    put(-2,1,0,'air')
    for k in (-4,4):
        put(k,0,4,'barrel')
        put(k,1,4,'lantern')
    path(1,'porter',26,[-4,0,6.96],[-2,0,3.8],[-1.48,0,1.08])
    ev(27,'data remove entity '+target('porter')+' carriedBlockState')
    block(27,-2,1,0,'stone_bricks')
    fx(28,'happy_villager',-1.9,1.39,.6,16)
    blink(32,-1.53,1.37,1.09,'porter')
    ev(48,'!walkmob tag:buyer -.43 5.7 .109')
    ev(70,'!face tag:buyer .65 3.67','!face tag:seller -.43 5.7')
    add_item_arc(p,'fee',79,15,[-.48,1.21,5.47],[.68,1.26,3.75],size=.85,item='emerald')
    ev(94,give(target('seller'),'emerald'))
    ev(96,'!face tag:buyer 0 .27')
    fx(98,'happy_villager',-.42,1.89,5.8,9)
    ev(112,'!face tag:seller -1 6')
    # Only one stone block changes hands.
    add_item_arc(p,'purchase',125,16,[.65,1.4,3.71],[-.52,1.25,5.31],size=.89,item='stone_bricks')
    ev(141,give(target('buyer'),'stone_bricks'),'!face tag:buyer -1 10')
    ev(148,'!face tag:seller -.43 5.7')
    fx(151,'angry_villager',-.49,2.2,5.79,5)
    ev(158,'!walkmob tag:buyer -1.45 7.67 .055')
    ev(166,'!face tag:seller 0 10')
    shot(p,'crest',2,36,[.1,3.83,23.5,-.28,4,19],[.41,10.45,19.85,.1,3.7,0],82)
    shot(p,'delivery',3,28,[-5.05,1.54,4.69,-3.78,1.52,6.53],[-4.34,1.33,2.67,-1.74,1.37,1.02],76)
    shot(p,'lastBrick',17,44,[.62,1.54,3.01,-1.84,1.37,.78],[-.21,1.01,2.63,-2,1.41,0],73)
    shot(p,'reveal',27,75,[-3.26,3.16,15.62,0,4,0],[2.08,4.65,15.02,0,4.54,0],84)
    shot(p,'tour',34,74,[7.26,7.1,11.7,0,4.39,-1.37],[3.75,6.5,12.36,0,4.5,-1.17],90)
    shot(p,'bidder',48,79,[-1.17,1.59,3.45,-2.11,1.25,7.75],[-1.53,1.42,3.52,-.51,1.14,5.98],73)
    shot(p,'offer',72,101,[3.89,1.44,6.56,.1,1.31,4.88],[3.33,1.69,5.17,.21,1.37,4.59],79)
    shot(p,'cash',84,120,[-.4,1.23,6.63,.64,1.58,3.75],[.13,1.69,6.69,.59,1.5,3.75],72)
    shot(p,'dream',99,125,[-1.34,1.57,11.83,.12,3.43,.71],[-.91,1.45,12.85,.01,3.51,.73],93)
    shot(p,'oneBlock',119,148,[3.77,1.78,4.54,.11,1.27,4.64],[2.52,1.28,5.21,-.33,1.45,5.37],72)
    shot(p,'mad',140,177,[.18,1.34,8.54,-.49,1.28,5.52],[-.69,1.39,9.39,-1.07,1.45,7.14],70)
    shot(p,'landlord',156,191,[-.19,1.6,9.86,.04,1.29,5.38],[1.19,1.78,9.8,-.37,1.39,6.42],77)
    save(p)
swarm()
resale()
