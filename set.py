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
