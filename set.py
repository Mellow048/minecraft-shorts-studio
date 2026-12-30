import json,sys,math,random
from pathlib import Path
root=Path('plans')
root.mkdir(exist_ok=True)
def save(p):
 (root/(p['name']+'.json')).write_text(json.dumps(p,indent=1))
def init(name,hero,face,n):
 global p,s,c,a,e,people
 s=['time set 1500','weather clear','gamerule do_weather_cycle false','gamerule random_tick_speed 0']
 a=[];e=[];c=[];people=[]
 p=dict(name=name,length=n,stage={'type':'flat'},player={'pos':hero,'face':face},setup=s,actions=a,events=e,people=people,cameras=c,export={'width':720,'height':1280,'fps':60,'timeOfDay':1500})
def fill(x,y,z,u,v,w,b):s.append(f'fill ~{x} ~{y} ~{z} ~{u} ~{v} ~{w} {b}')
def put(x,y,z,b):s.append(f'setblock ~{x} ~{y} ~{z} {b}')
def act(t,k,**kw):a.append(dict(t=t,do=k,**kw))
def ev(t,*cmd):e.append(dict(t=t,cmd=list(cmd)))
def actor(tag,x,z,yaw=0):people.append(dict(id=tag,at=[x,0,z],yaw=yaw))
def shot(n,t,d,eye,at,end=None,target=None,f=65):
 c.append({'name':n,'from':t,'to':t+d,'keys':[{'t':t,'pos':eye,'look':at,'fov':f},{'t':t+d,'pos':end or eye,'look':target or at,'fov':f}]})
def town(shore):
 fill(-27,-1,-24,27,-1,25,'grass_block')
 fill(-18,-1,7,18,-1,8,'dirt_path')
 fill(-2,-1,-22,2,-1,19,'cobblestone')
 for j,(x,z) in enumerate([(0,-14),(-8,-12),(8,-12),(-11,9),(10,9),(1,15),(-8,18),(9,19),(-15,-6),(16,-7),(-17,6),(19,6)]):
  wood=['oak','spruce','birch'][j%3]
  fill(x-3,0,z-2,x+3,4,z+2,wood+'_planks')
  for i in [-3,3]:
   for k in [-2,2]:fill(x+i,0,z+k,x+i,4,z+k,'spruce_log')
  for k in [-2,2]:
   for i in [-2,1]:fill(x+i,1,z+k,x+i+1,2,z+k,'glass')
   put(x,0,z+k,'oak_door[half=lower]');put(x,1,z+k,'oak_door[half=upper]')
   put(x,3,z+k,'glowstone')
  for h in range(4):fill(x-4+h,4+h,z-3,x+4-h,4+h,z+3,['dark_oak_planks','bricks','deepslate_tiles'][j%3])
  fill(x+2,4,z,x+2,8,z,'bricks');put(x+2,9,z,'campfire')
 for i in [-12,-6,6,12]:
  for z in [-8,10]:
   fill(i,0,z,i,5,z,'oak_log')
   fill(i-2,3,z-2,i+2,5,z+2,'oak_leaves[persistent=true]')
   fill(i-1,6,z-1,i+1,6,z+1,'oak_leaves[persistent=true]')
   put(i+1,0,z,'poppy');put(i-1,0,z,'dandelion')
 if shore:
  fill(-25,-2,-4,25,-1,4,'water')
  for x in [-9,-6,6,9,12]:
   put(x,0,5,'sugar_cane');put(x,0,-5,'sugar_cane')
  fill(2,-1,4,5,-1,6,'oak_planks');put(5,0,5,'crafting_table')
 else:
  for x in [-7,7]:
   for z in [0,6]:
    for u in [-2,2]:fill(x+u,0,z,x+u,2,z,'oak_log')
    fill(x-2,0,z,x+2,0,z,'spruce_planks')
    for i in range(-2,3):fill(x+i,3,z-1,x+i,3,z+1,('white' if i%2 else ('cyan' if x<0 else 'orange'))+'_wool')
    put(x,1,z,'cake');put(x+1,1,z,'lantern')
  for x,z in [(-5,4),(5,3),(-4,8),(4,7)]:
   s.append(f'summon villager ~{x} ~0 ~{z} {{"PersistenceRequired":1b}}')
def rail():
 init('tunnel',[4,0,3],[0,.5,0],182)
 fill(-9,-1,-5,9,-1,6,'stone_bricks')
 fill(-7,0,-2,7,4,-2,'deepslate_bricks');fill(-7,3,-1,7,3,4,'oak_planks')
 fill(-7,0,0,-7,3,3,'bricks');fill(7,0,0,7,3,3,'bricks')
 for x in range(-5,6):
  put(x,-1,0,'redstone_block');put(x,0,0,'powered_rail[shape=east_west,powered=true]')
  if x%2==0:put(x,1,-1,'lantern')
 put(-6,0,0,'stone');put(6,0,0,'stone')
 put(4,0,0,'hopper[facing=south]');put(4,0,1,'chest[facing=south]');put(4,1,0,'rail[shape=east_west]')
 railcar='summon minecraft:hopper_minecart ~-3.5 ~0.12 ~0.5 {Tags:["collector"],Motion:[0.19d,0d,0d]}'
 s.append(railcar)
 act(0,'look',at=[4,.47,1])
 for t in (8,67,122):
  ev(t,'kill @e[type=hopper_minecart]','setblock ~-5 ~0 ~0 rail[shape=east_west]','setblock ~-4 ~0 ~0 rail[shape=east_west]',railcar)
  ev(t+5,'summon item ~-3.05 ~1.45 ~0.5 {Item:{id:"minecraft:diamond",count:1},PickupDelay:40s}')
  ev(t+11,'setblock ~-4 ~0 ~0 powered_rail[shape=east_west,powered=true]')
  for i in range(24):
   ev(t+12+i,'tp @e[tag=collector,limit=1] ~%.3f ~0.1 ~.5 90 0'%(-3.5+i*.284))
  ev(t+36,'kill @e[tag=collector]','particle happy_villager ~4.5 ~1 ~1.5 .23 .15 .25 .1 9')
 shot('wheels',9,25,[-3,1.42,3.36],[-3,.52,0],[-.1,1.01,3.04],[-.35,.42,0],64)
 shot('route',76,29,[-4,2.13,4.53],[-3,.55,0],[4,1.7,4.28],[3.16,.57,0],72)
 shot('receipt',142,37,[2.14,2.2,4.2],[3.1,.5,.82],[3.82,1.29,3.53],[4,.54,1],74)
 save(p)
rail()
def finish():
 for person in people:person['skin']=False
 save(p)
def stall():
 town(False)
 fill(-5,-1,-4,5,-1,7,'oak_planks')
 for x in [-1,1]:
  fill(4*x,0,-2,4*x,3,-2,'spruce_log')
  fill(4*x,0,1,4*x,3,1,'spruce_log')
  put(3*x,0,1,'barrel');put(3*x,1,1,'lantern')
 for x in range(-4,5):
  fill(x,3,-2,x,3,2,'red_wool' if x%2 else 'white_wool')
 fill(-3,0,-2,3,2,-2,'spruce_planks')
 put(1,0,0,'chest[facing=south]')
 put(-2,0,0,'anvil')
 fill(-1,0,1,1,0,1,'oak_planks')
 actor('shopkeeper',0,0)
 actor('trader',2,3,135)
def give(who,what):return f'item replace entity {who} weapon.mainhand with {what}'
seller='@e[tag=shopkeeper,limit=1]'
buyer='@e[tag=trader,limit=1]'
def market():
 init('market',[0,0,5],[0,1,0],274)
 stall()
 s.extend([give(seller,'diamond'),give('@p','iron_axe'),give(buyer,'apple')])
 act(0,'walk',to=[0,0,2.5]);act(15,'look',at=[0,1.45,0]);act(25,'swing');act(35,'look',at=[-2,.6,0])
 act(41,'walk',to=[-2,0,1.6]);act(52,'look',at=[-2,.65,0]);ev(53,give('@p','diamond'));act(57,'swing');act(64,'swing')
 act(73,'walk',to=[0,0,2.36]);act(84,'look',at=[2,1.4,3])
 ev(84,give(buyer,'air'),'summon item ~2 ~1.43 ~3 {Item:{id:"minecraft:apple",count:1},Motion:[-0.27d,0.15d,-0.06d],PickupDelay:10s}')
 act(99,'look',at=[0,.6,1]);act(105,'swing')
 for t,item in [(105,'diamond'),(146,'stick')]:
  ev(t,give('@p','air'),f'summon item ~.5 ~1.4 ~2.28 {{Tags:["bait"],Item:{{id:"minecraft:{item}",count:1}},Motion:[0d,0.09d,-0.099d],PickupDelay:50s}}')
  ev(t+10,'kill @e[tag=bait]','particle poof ~.5 ~1.16 ~1.51 .08 .06 .07 .02 4')
 ev(127,give('@p','stick'));act(119,'look',at=[0,1.6,0]);act(133,'look',at=[0,.83,1]);act(146,'swing')
 act(158,'sneak',on=True);act(166,'look',at=[0,.53,1]);ev(172,give('@p','iron_axe'));act(175,'swing');act(183,'swing')
 ev(184,'setblock ~ ~ ~1 air destroy','setblock ~ ~-1 ~1 rail[shape=east_west]','summon hopper_minecart ~.5 ~-.9 ~1.5')
 act(203,'sneak',on=False);act(209,'look',at=[0,1.56,0]);ev(214,'!walkmob tag:shopkeeper 1.95 0 .081')
 act(237,'look',at=[2,1.5,0]);act(246,'look',at=[0,1.55,6]);act(254,'walk',to=[0,0,6])
 shot('auction',0,51,[.61,1.72,6.75],[0,1.03,1.49],[.13,1.45,4.7],[0,1.07,1.14],68)
 shot('thief',1,50,[-1.08,1.61,3.26],[0,1.3,.2],[-.36,1.39,2.94],[0,1.17,.24],59)
 shot('rename',38,77,[.1,1.56,1.38],[-2,1.04,.8],[.31,1.95,1.68],[-1.93,.93,.66],71)
 shot('trade',72,107,[1.17,1.56,6.21],[1,1,2.75],[1.29,1.29,5.72],[1,1.03,2.56],76)
 shot('apple',81,104,[.94,3.52,4.72],[.93,.86,2.7],[1.31,2.89,4.4],[.79,.86,2.77],79)
 shot('pay',99,126,[2.64,1.75,1.89],[0,1.09,1.46],[2.12,1.49,1.78],[0,1.18,1.44],72)
 shot('test',124,163,[-2.55,1.88,1.31],[0,1.22,1.34],[-2.24,1.22,1.54],[0,1.01,1.22],71)
 shot('listen',154,183,[.54,1.46,4.78],[0,1.02,2.28],[-.04,1.18,4.4],[0,1.05,2.28],68)
 shot('floor',169,208,[.22,3.29,1.92],[0,.87,1],[.12,2.18,1.62],[0,-.26,1],73)
 shot('shop',207,256,[.03,2.58,5.7],[0,1,1],[1,1.86,4.57],[1,.95,.3],68)
 shot('reaction',218,271,[2,1.53,3],[1.88,1.23,.04],[2,1.52,2.4],[1.95,1.36,.06],65)
 finish()
def refund():
 init('refund',[0,0,2.3],[0,1,0],249)
 stall();s.extend([give(seller,'diamond'),give('@p','hopper')])
 act(0,'look',at=[.9,.57,0]);act(10,'swing');ev(12,'setblock ~1 ~-1 ~0 hopper[facing=west]');act(27,'swing')
 ev(28,'setblock ~0 ~-1 ~0 hopper[facing=south]','setblock ~0 ~-1 ~1 hopper[facing=south]','setblock ~0 ~-1 ~2 barrel[facing=up]',give('@p','diamond'))
 act(35,'look',at=[0,1.49,0])
 for t in (54,110,140):
  act(t-4,'look',at=[0,.91,1]);act(t,'swing');ev(t,give('@p','air'),'summon item ~.5 ~1.37 ~2.15 {Tags:["coin"],Item:{id:"minecraft:diamond",count:1},Motion:[0d,.058d,-.09d],PickupDelay:40s}')
  ev(t+11,'kill @e[tag=coin]','particle poof ~.5 ~1.16 ~1.5 .08 .06 .08 .02 4')
  ev(t+21,give('@p','diamond'),'particle happy_villager ~.5 ~1 ~2.5 .1 .1 .12 .1 7')
  act(t+15,'look',at=[0,1.57,0])
 ev(75,'!walkmob tag:shopkeeper 1.95 0 .13');ev(93,'!walkmob tag:shopkeeper 0 0 .13')
 ev(161,give(seller,'air'),'summon item ~.5 ~1.49 ~.5 {Item:{id:"minecraft:diamond",count:1},Motion:[0d,.13d,.2d],PickupDelay:6s}')
 act(173,'look',at=[0,1.22,7]);act(183,'walk',to=[0,0,7]);ev(178,'!walkmob tag:shopkeeper 1.98 0 .12')
 act(211,'look',at=[0,1,0]);act(222,'sneak',on=True);act(235,'sneak',on=False)
 shot('fit',4,40,[-2.25,1.44,1.41],[.32,.65,1],[-1.78,1.61,1.2],[.39,.71,.91],77)
 shot('price',31,58,[.48,1.42,2.24],[0,1.44,0],[.03,1.59,2.03],[0,1.43,0],66)
 shot('one',47,77,[2.05,1.4,1.39],[0,1.23,1.23],[1.8,1.65,1.46],[0,1.2,1.4],83)
 shot('check',74,103,[.9,2.47,3.95],[.78,.98,0],[1.5,1.76,3.23],[1.36,.83,.05],70)
 shot('again',103,132,[.25,2.43,2.44],[0,1,.5],[.14,1.74,2],[0,1.19,.24],76)
 shot('twice',133,157,[-1.6,1.4,1.14],[0,1.21,1.21],[-2.36,1.6,1.4],[0,1.21,1],83)
 shot('win',155,181,[2.31,1.32,1.34],[0,1.25,1.04],[2.62,1.54,1.82],[0,1.22,1.33],79)
 shot('walk',177,216,[0,1.7,6.39],[0,1.05,2.3],[.42,1.67,10.2],[0,1.26,7],68)
 shot('mad',192,230,[1.32,1.33,2.79],[1.85,1.22,0],[2.06,1.58,2.25],[1.94,1.37,0],65)
 finish()
market()
refund()
