"""The Last Heart | Java reconstruction of two views of the same hotbar change."""
from build_b_v3 import init_plan,add_ev,add_fill,add_put,add_cam,save,give,add_item_arc,bob_cmd
from random import Random

runner='@e[tag=fox,limit=1]'
def setpiece(name,z=-6,x=.46,length=140):
    p=init_plan(name,[-.43,0,z-2.36],[x,1.25,z],length,
        [{"id":"fox","at":[x,0,z],"yaw":0}],{"fox":"hero"})
    p['looks']['skin']='../skins/owner.png'
    p['rules']={'freezeFluids':True,'deadPlayerStays':True}
    s=p['setup']
    s[0]='time set 11950'
    p['export']['timeOfDay']=11950
    fill=lambda *a:add_fill(s,*a)
    put=lambda *a:add_put(s,*a)
    fill(-29,-6,-38,29,-1,38,'air')
    fill(-29,-6,-38,29,-6,38,'lava')
    for xx in (-1,1):
        fill(xx*24-2,-6,-36,xx*24+2,6,36,'blackstone')
        for zz in range(-33,34,9):
            fill(xx*21,-6,zz,xx*21,10,zz,'lava')
            fill(xx*22,0,zz,xx*22,10,zz,'polished_blackstone')
    for zz in (-35,35):
        fill(-21,-6,zz,21,14,zz,'blackstone')
        fill(-2,0,zz,2,5,zz,'crying_obsidian')
    fill(-2,-2,-35,2,-1,35,'polished_blackstone_bricks')
    fill(-1,-1,-35,1,-1,35,'deepslate_tiles')
    for i in range(-33,34,4):
        for side in (-2,2):
            put(side,-1,i,'ochre_froglight')
            fill(side,-5,i,side,-2,i,'chiseled_polished_blackstone')
        put(0,-1,i,'cracked_deepslate_tiles')
    rng=Random(804)
    for side in [-1,1]:
        for k in range(-34,35,3):
            x0=side*rng.randint(14,19)
            y0=rng.randint(3,17)
            fill(x0-3,-6,k-2,x0+3,y0,k+2,'basalt')
            fill(x0-2,y0+1,k-1,x0+1,y0+2,k+1,'blackstone')
            if k%3==2 and rng.random()<.45:
                fill(x0-side*4,-6,k,x0-side*4,y0,k,'lava')
            for x1 in [side*10,side*12]:
                h=rng.randint(-5,1)
                fill(x1,-6,k,x1,h,k,'polished_basalt')
                if k%2:put(x1,h+1,k,'magma_block')
        for zz in [-19,15]:
            x0=side*5
            fill(x0-2,-5,zz-2,x0+2,10,zz+2,'polished_blackstone_bricks')
            fill(x0-2,8,zz-2,x0+2,8,zz+2,'warped_planks')
            fill(x0-1,1,zz-3,x0+1,6,zz-3,'red_concrete')
            fill(x0,3,zz-3,x0,5,zz-3,'gold_block')
            for dx in (-2,2):
                for dz in (-2,2):
                    fill(x0+dx,10,zz+dz,x0+dx,12,zz+dz,'chiseled_polished_blackstone')
                    put(x0+dx,13,zz+dz,'soul_campfire')
            fill(x0-1,11,zz-1,x0+1,11,zz+1,'lava')
            fill(x0-side*3,7,zz,x0-side*3,8,zz,'iron_bars')
            put(x0-side*3,6,zz,'soul_lantern[hanging=true]')
            fill(-5,9,zz,5,10,zz,'warped_planks')
            fill(-2,8,zz,2,8,zz,'gilded_blackstone')
        for zz in [-11,9]:
            fill(5*side,-6,zz,5*side,2,zz,'polished_blackstone_bricks')
            put(5*side,3,zz,'fire')
    s.extend([give('@p','netherite_axe'),
      'item replace entity @p armor.head with netherite_helmet',
      'item replace entity @p armor.chest with netherite_chestplate',
      'item replace entity @p armor.feet with netherite_boots',
      'team add duel','team modify duel collisionRule never','team join duel @p'])
    # SceneEngine summons extras after setup, so equip Fox on the first simulation tick.
    add_ev(p,1,give(runner,'diamond_sword'),'team join duel '+runner)
    return p
def act(p,t,what,**kw):
    p['actions'].append(dict(t=t,do=what,**kw))
def move(p,t,x,z,speed=.25):
    add_ev(p,t,f'!walkmob tag:fox {x} {z} {speed}')
def cam(p,n,a,b,start,end,fov=65):
    add_cam(p,n,a,b,start[:3],start[3:],end[:3],end[3:],fov)
def fx(p,t,kind,x,y,z,num=16):
    add_ev(p,t,f'particle {kind} ~{x} ~{y} ~{z} 0.32 0.47 0.26 0.08 {num} force')
def chase(name,local):
    p=setpiece(name,-9)
    move(p,1,.46,2,.23)
    act(p,0,'sprint',to=[-.43,0,.18])
    act(p,14,'swing')
    act(p,35,'swing')
    act(p,41,'look',at=[.46,1.15,2])
    act(p,53,'swing')
    for i in range(4,47,4):
        add_ev(p,i,'execute at '+runner+' run particle sprint ~ ~0.1 ~ .1 .1 .1 .02 3' if False else 'execute at '+runner+' run particle smoke ~ ~0.1 ~ .1 .05 .1 .01 3')
    if local:
        add_ev(p,44,give(runner,'totem_of_undying'))
        move(p,54,.46,10,.23)
    else:
        add_ev(p,54,'damage '+runner+' 7 player_attack by @p')
        fx(p,54,'damage_indicator',.46,1,2,10)
        add_ev(p,56,'kill '+runner)
        fx(p,66,'poof',.46,.8,2,33)
        add_ev(p,58,'kill @e[type=item]')
        for j,item in enumerate(['diamond_sword','totem_of_undying','golden_apple','diamond','ender_pearl']):
            add_ev(p,65+j,'summon item ~.46 ~.8 ~2 {Item:{id:"'+item+'",count:1},PickupDelay:200,Motion:['+str((j-2)*.075)+'d,0.26d,'+str((j%3-1)*.1)+'d]}')
        act(p,74,'walk',to=[0,0,2.2])
        act(p,90,'look',at=[.25,0,2.8])
        act(p,106,'swing')
        act(p,115,'sneak',on=True)
        act(p,126,'sneak',on=False)
    suf='C' if local else 'S'
    def take(n,*a):cam(p,n+suf,*a)
    take('rush',3,43,[1.13,1.32,-3.54,.21,1.14,-8.99],[1.2,1.7,5.94,.18,1.13,.04],73)
    take('heel',4,39,[-2.4,.39,-10.8,-.1,.88,-9.6],[-2.36,.74,-2,-.15,.95,-1.7],78)
    take('sky',2,50,[.4,9.5,-8.7,0,0,-10],[.65,8.7,2,0,0,.73],72)
    take('hunt',7,42,[.46,1.8,-15.6,0,1.2,-8.8],[.26,2.4,-6.2,0,.9,-.78],72)
    take('near',31,62,[4.45,1.47,-3.1,0,1,-3.25],[4.12,1.07,2.42,0,1,1.28],77)
    take('hand',39,59,[-.49,1.36,3.6,.28,1,-.08],[-.54,1.05,4.51,.29,1.01,2],63)
    take('axe',39,66,[-3.19,1.3,-.05,-.28,1.3,-.78],[-3.56,1.76,1.7,0,1.12,1.08],74)
    take('match',38,73,[-.18,1.49,5.75,.15,1.09,.63],[-.21,1.2,5.12,.12,1.08,1.7],65)
    if local:
        take('escape',53,87,[1.55,1.8,6.1,.42,1.05,2.52],[.89,1.06,13.15,.49,1.05,9.17],61)
    else:
        take('death',50,85,[4.38,1.6,2.95,.31,.88,1.56],[3.66,2.46,3.3,.31,.68,2.27],71)
        take('drops',68,111,[.77,4.82,3.45,.16,.26,2.66],[1.92,3.95,2.13,.32,.3,2.32],76)
        take('gloat',83,130,[1.11,1.36,5.96,0,1,2],[.86,1.05,5.22,0,1.04,2.04],66)
    save(p)
chase('ember_run',True)
chase('ember_hit',False)
def duel(name,win):
    p=setpiece(name,0,.35,166)
    def ev(t,*args):add_ev(p,t,*args)
    def take(n,*a):cam(p,n+('B' if win else 'A'),*a)
    ev(1,'!face tag:fox 0 -4')
    act(p,1,'look',at=[.35,1.25,0])
    if win:
        ev(12,'item replace entity '+runner+' weapon.offhand with totem_of_undying')
        bob_cmd(p,'fox',18,2,5)
        ev(39,'!face tag:fox 0 -4')
    else:
        ev(15,give(runner,'totem_of_undying'))
        ev(35,give(runner,'diamond_sword'))
        ev(43,'!face tag:fox 0 -4')
    act(p,37,'swing')
    act(p,62,'swing')
    ev(63,'damage '+runner+' 3 player_attack by @p')
    fx(p,64,'crit',0,1,0,21)
    if win:
        ev(64,'item replace entity '+runner+' weapon.offhand with air')
        fx(p,65,'totem_of_undying',.4,1,0,150)
        fx(p,68,'happy_villager',.4,1,0,32)
        fx(p,69,'totem_of_undying',.4,1,0,90)
        move(p,75,-.34,-1.45,.165)
        ev(85,'!face tag:fox -.43 -3')
        ev(87,"!slash tag:fox")
        ev(88,"particle sweep_attack ~-.45 ~1.22 ~-2.1 0 0 0 0 1 force")
        fx(p,89,'crit',-.46,1.2,-2.32,32)
        act(p,90,'swing')
        act(p,91,'walk',to=[-5.6,0,-2.65],look='keep')
        ev(92,'execute as @p run data get entity @s Health')
        act(p,93,'jump')
        act(p,100,'look',at=[.32,1.25,-1.45])
        ev(106,'!face tag:fox -6 -2.4')
        fx(p,119,'lava',-4,-4,-2.45,42)
        fx(p,121,'large_smoke',-4,-4,-2.45,32)
        ev(135,'!face tag:fox 0 4')
        bob_cmd(p,'fox',135,n=2,step=5)
    else:
        ev(65,'kill '+runner)
        fx(p,72,'poof',.35,1,0,28)
        for j,item in enumerate(['diamond_sword','totem_of_undying','diamond','cooked_beef','golden_apple']):
            ev(67+j,'summon item ~.35 ~.8 ~0 {Item:{id:"'+item+'",count:1},PickupDelay:200,Motion:['+str((j-2)*.065)+'d,0.23d,'+str((j%3-1)*.08)+'d]}')
        act(p,81,'walk',to=[.32,0,-.35])
        act(p,100,'look',at=[.35,0,.71])
        act(p,116,'swing')
        act(p,120,'sneak',on=True)
        act(p,126,'sneak',on=False)
        act(p,136,'look',at=[-2,1.6,2])
        act(p,149,'swing')
    take('choice',2,37,[-2.14,1.25,-1.24,.35,1,0],[-1.51,1.04,-1.09,.13,.91,0],60)
    take('grip',8,43,[1.65,1.08,-1.68,.58,1,0],[1.39,1.17,-1.3,.63,.93,0],59)
    take('eyes',12,48,[.52,1.64,-1.54,.35,1.45,0],[-.04,1.48,-1.32,.31,1.39,0],61)
    take('enemy',17,49,[1.01,1.17,-.38,-.45,1.2,-2.38],[.43,1.54,-.58,-.47,1.29,-2.36],62)
    take('standoff',23,68,[5.08,2.46,1,0,1,-1.11],[4.16,1.32,-1,0,1.08,-1.06],73)
    take('empty',34,64,[-1.52,.91,-1.93,.21,.89,0],[-1.17,1.05,-1.28,.11,.97,0],67)
    take('blade',38,69,[1.86,1.39,-1.79,.61,1,0],[1.46,.74,-1.31,.67,.96,0],64)
    take('strike',47,81,[-5.18,1.39,-1,0,1,-1.18],[-4.87,.79,-.63,0,1.12,-1.05],76)
    take('pop',55,91,[-.41,1.1,-3.77,.26,.95,-.06],[1.98,1.52,-4,.06,1.29,-.67],76) if False else take('pop',55,91,[2.98,1.1,-2.88,.23,1,-.3],[2.35,1.56,-3.76,.02,1.18,-.68],67)
    if win:
        take('counter',73,105,[4.98,2.03,-1.07,-.17,1.18,-1.56],[5.31,1.24,-2.09,-1.02,1.14,-2],78)
        take('cliff',87,131,[-2.38,6.63,-2.81,-1,0,-2.16],[-3.99,6.45,-2.04,-3,-1.37,-2.31],80)
        take('fall',99,144,[-8.8,3.5,.29,-3.24,.3,-2.35],[-8.5,2.51,-.46,-4.61,-4.24,-2.67],78)
        take('burn',119,162,[-5.61,-3.6,-.48,-4.21,-4.3,-2.72],[-6.63,-3.18,-2.6,-4.14,-4.3,-2.41],79)
        take('victory',133,165,[-.19,1.37,2.43,-.34,1.06,-1.45],[-.55,.96,1.55,-.31,1.23,-1.38],65)
    else:
        take('stuff',76,119,[-1.69,.37,2.33,.21,.6,.19],[-.4,.72,2.58,.48,.52,.37],75)
        take('looter',92,133,[1.22,1.1,3.56,.24,1,-.34],[.73,1.44,2.73,.21,1.05,-.41],67)
        take('laugh',127,165,[-1.68,1.03,2.26,.21,1.15,-.46],[-1.15,.99,1.58,.23,1.17,-.45],68)
    save(p)
duel('ember_duel',False)
duel('ember_save',True)
