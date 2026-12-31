"""Second unit: a full-speed pursuit, the handoff, and the signal at the gate."""
exec(open("duel_plans.py").read().split("def chase(")[0])
import math
def pursuit():
    p=setpiece('blaze_run',-11,.34,115)
    p['player']['pos']=[-.32,0,-16.7]
    p['player']['face']=[.34,1.2,-11]
    act(p,0,'sprint',to=[-.28,0,9.6])
    for t in [4,17,30,43,56,69]:act(p,t,'jump')
    for t in [10,35,58,80]:act(p,t,'swing')
    # Vanilla airborne heights at successive ticks. Pause between landings.
    h=[0,.42,.75,1.,1.16,1.25,1.25,1.18,1.02,.79,.49,.12,0,0]
    path=[]
    for t in range(0,57,2):
        path.extend([round(.34+.38*math.sin(t*.116),2),h[t%14],round(-11+.298*t,3)])
    add_ev(p,1,'!path tag:fox 56 '+' '.join(map(str,path)))
    add_ev(p,54,give(runner,'totem_of_undying'))
    for t in [14,28,42,56]:
        fx(p,t,'smoke',.34,.08,round(-11+.298*t,2),6)
    for t in [12,37]:
        add_ev(p,t,'execute at @p run particle sweep_attack ^ ^1 ^1.75 0 0 0 0 1 force')
    act(p,79,'look',at=[.34,1,5.6])
    move(p,86,.4,11,.26)
    cam(p,'sprintLead',3,49,[1.14,1.3,-5.52,0,1.62,-11.13],[-.89,1.78,8.47,.1,1.63,2.68],75)
    cam(p,'flySide',5,45,[9.85,1.35,-12.4,0,1.54,-12.92],[8.85,2.31,-1,.1,1.5,-.85],83)
    cam(p,'axeMiss',20,46,[4.73,1.39,-12.18,-.22,1.25,-9.54],[5.6,1.92,-5.44,0,1.54,-1.8],87)
    cam(p,'pounce',7,42,[-.01,2.65,-20.35,.28,1.36,-11.62],[.2,3.12,-9.76,.14,1.41,-.29],74)
    cam(p,'track',5,49,[-4.38,7.85,-12,.15,.26,-12.32],[-4.45,6.35,.8,.14,.38,1.6],76)
    cam(p,'huntPOV',16,47,[-.3,2.65,-9.6,.33,1.89,-5.62],[-.1,2.38,-.56,.19,1.45,3.3],80)
    cam(p,'closing',54,82,[7.4,2.26,3.6,0,1.2,3.36],[5.2,1.47,5.39,.1,1.18,5],80)
    cam(p,'bridgeDive',7,47,[.14,11.6,-15.51,.15,0,-10.59],[3.11,5.15,-.52,.06,.49,.94],84)
    save(p)
def lodge():
    p=init_plan('blaze_books',[1.91,0,0],[-1.98,1.45,0],122,
        [{'id':'fox','at':[-1.91,0,0],'yaw':-90}],{'fox':'hero'})
    p['looks']['skin']='../skins/owner.png'
    s=p['setup']
    fill=lambda *a:add_fill(s,*a)
    put=lambda *a:add_put(s,*a)
    fill(-9,-1,-8,9,-1,10,'spruce_planks')
    fill(-8,0,-5,8,6,-5,'oak_planks')
    fill(-8,0,-4,8,6,-4,'bookshelf')
    fill(-2,1,-4,2,4,-4,'tinted_glass')
    fill(-7,6,-5,7,6,7,'spruce_planks')
    for x0 in (-6,6):
        fill(x0,0,-4,x0,6,7,'stripped_spruce_log')
        for z in (-2,1,4):put(x0,2,z,'shroomlight')
    for x0 in (-4,4,-2,2):
        fill(x0,0,-3,x0,6,-3,'spruce_log')
        put(x0,3,-2,'lantern')
        put(x0,2,-2,'oak_planks')
    for x0,b in [(-3,'red'),(3,'black')]:
        fill(x0-1,-1,-1,x0+1,-1,1,b+'_wool')
        put(x0,0,-2,'barrel')
        put(x0,1,-2,'lantern')
    fill(-1,0,0,1,0,0,'spruce_slab[type=top]')
    put(0,0,0,'cartography_table')
    for side in (-1,1):put(side,0,0,'bookshelf')
    for x0 in (-1,1):
        fill(x0,2,-3,x0,3,-3,'sea_lantern')
    s+=[give('@p','air'),'item replace entity @p armor.head with netherite_helmet',
        'item replace entity @p armor.chest with netherite_chestplate']
    add_ev(p,1,'!face tag:fox 2 0',give(runner,'writable_book'))
    act(p,1,'look',at=[-1.92,1.12,0])
    add_ev(p,12,give(runner,'air'))
    add_item_arc(p,'myBook',12,16,[-1.5,1.45,.23],[1.48,1.36,.23],size=.74,item='writable_book')
    add_ev(p,29,give('@p','writable_book'))
    act(p,29,'swing')
    act(p,34,'look',at=[-1.91,1.6,0])
    add_ev(p,38,give('@p','enchanted_book'))
    act(p,47,'swing')
    add_ev(p,48,give('@p','air'))
    add_item_arc(p,'hisBook',48,17,[1.52,1.5,.23],[-1.48,1.34,.23],size=.81,item='enchanted_book')
    add_ev(p,66,give(runner,'enchanted_book'))
    bob_cmd(p,'fox',68,n=2,step=6)
    act(p,77,'look',at=[-1.86,1.14,0])
    act(p,89,'swing')
    cam(p,'exchange',6,35,[-1.31,1.71,5.34,-.84,1.33,0],[1.21,1.56,5.04,.97,1.32,0],85)
    cam(p,'reply',42,72,[-2.75,2.8,4.5,.82,1.31,.22],[-3.3,1.82,3.31,-1.24,1.34,.18],77)
    cam(p,'receipt',67,97,[.15,1.18,2.58,-1.79,1.04,.12],[-.16,1.12,1.87,-1.78,1.31,.05],64)
    cam(p,'send',8,33,[-2.59,2.26,3.3,-.94,1.21,.14],[1.88,2.03,3.28,1.09,1.22,.12],74)
    cam(p,'taunt',31,56,[-.79,1.21,2.1,1.86,1.28,.11],[.08,1.49,1.83,1.83,1.25,.2],61)
    save(p)
def link():
    p=init_plan('blaze_signal',[0,0,-13],[0,1,0],120,[],{})
    s=p['setup']
    fill=lambda *a:add_fill(s,*a)
    put=lambda *a:add_put(s,*a)
    fill(-12,-1,-18,12,-1,21,'deepslate_tiles')
    for x in (-5,5):
        fill(x,0,-14,x,9,16,'polished_blackstone_bricks')
        for z in range(-13,16,4):
            fill(x,1,z,x,7,z,'lava')
            fill(x-(1 if x>0 else -1),0,z,x-(1 if x>0 else -1),8,z,'iron_bars')
            fill(x,9,z,-x,9,z,'copper_block') if x<0 else None
    fill(-1,0,-8,1,0,8,'smooth_stone')
    fill(0,0,-8,0,0,8,'redstone_lamp')
    fill(-3,0,9,3,6,12,'polished_blackstone_bricks')
    for x in (-2,0,2):
        fill(x,1,8,x,5,8,'observer[facing=north]')
        put(x,6,8,'redstone_lamp')
    for z in range(-8,9):
        add_ev(p,5+4*(z+8),f'setblock ~0 ~-1 ~{z} redstone_block')
        for x in (-1,1):put(x,1,z,'redstone_wire')
    add_item_arc(p,'packet',5,64,[0,1.61,-8],[0,1.61,8],size=1.16,item='totem_of_undying')
    add_ev(p,32,'setblock ~-2 ~6 ~7 redstone_block')
    add_ev(p,69,'setblock ~0 ~6 ~7 redstone_block')
    add_item_arc(p,'axe',24,8,[-1.89,1.8,5],[-1.89,2,7],size=.94,item='netherite_axe')
    fx(p,33,'crit',-1.9,2,7,22)
    fx(p,69,'happy_villager',0,1.63,7.3,23)
    cam(p,'inFlight',4,39,[2.94,2.55,-9.57,0,1.73,-8],[2.88,2.16,-.8,0,1.84,.42],78)
    cam(p,'patient',13,46,[0,3.11,-10,0,1.2,-2],[.11,2.56,-2.46,0,1.33,5],76)
    cam(p,'over',21,63,[.3,6.9,-1,0,0,-.6],[.32,6.38,6.6,0,0,5.9],79)
    cam(p,'tooLate',51,87,[3.03,2.74,2.78,0,1.86,4],[2.14,1.96,4.86,0,1.5,7.6],75)
    cam(p,'endOn',43,78,[.1,1.82,1,.1,1.54,7],[.23,1.49,3.35,0,1.5,8],69)
    save(p)
pursuit()
lodge()
link()
