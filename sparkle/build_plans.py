import json
from pathlib import Path
P=Path('plans'); P.mkdir(exist_ok=True)
base=['time set 1500','weather clear','gamerule do_weather_cycle false','gamerule do_mob_spawning false','fill ~-18 ~-1 ~-18 ~18 ~-1 ~18 grass_block','fill ~-8 ~-1 ~-8 ~8 ~-1 ~8 dirt_path']
def prop(id,item,at,t=0,**kw): return dict(id=id,item=item,at=at,size=kw.pop('size',1.1),**{'in':{'t':t,'anim':'pop'}},**kw)
def cams(spec):
 return [{'name':n,'from':a,'to':b,'keys':[{'t':a,'pos':p,'look':look,'fov':55},{'t':b,'pos':[p[0]+0.22,p[1],p[2]-0.18],'look':look,'fov':55}]} for n,a,b,p,look in spec]
def save(name,setup,events,props,cameras,people=[],actions=[],length=240):
 d={'name':name,'length':length,'stage':{'type':'flat'},'player':{'pos':[0,0,0],'face':[0,1,4],'protect':True},'setup':base+setup,'people':people,'events':events,'actions':actions,'props':props,'cameras':cams(cameras),'export':{'width':720,'height':1280,'fps':60,'timeOfDay':1500}}
 (P/(name+'.json')).write_text(json.dumps(d,indent=2))
# In each setup, the focal action is around the stage origin, camera looks south.
save('spark_hook',[
 'fill ~-6 ~-1 ~-5 ~6 ~-1 ~6 grass_block','setblock ~-4 ~0 ~-4 oak_log','fill ~-6 ~2 ~-6 ~-2 ~4 ~-2 oak_leaves[persistent=true]',
 'summon zombie ~0 ~0 ~-1 {NoAI:1b,Silent:1b,Tags:["attacker"]}'
 ],[
 {'t':20,'cmd':['particle minecraft:poof ~0 ~1 ~0 .35 .5 .35 .08 80 force','effect give @a minecraft:invisibility 3 0 true']},
 {'t':65,'cmd':['particle minecraft:poof ~0 ~1 ~0 .4 .5 .4 .1 90 force']},
 {'t':120,'cmd':['particle minecraft:happy_villager ~0 ~1 ~0 .3 .5 .3 .05 35 force']}
 ],[prop('pouch','bundle',[1,1.3,0],42,keys=[{'t':0,'offset':[0,0,0]},{'t':20,'offset':[-.7,.3,0],'rot':[0,0,70]}]),prop('phone','clock',[1.5,1.8,0],100)],
 [('spark_die',0,40,[2.6,2.2,4.6],[0,1,0]),('spark_reveal',42,92,[2.6,1.8,4.2],[.4,1.25,0]),('spark_pouch',95,140,[2.8,2,4.0],[.6,1.4,0]),('spark_phone',142,190,[2.4,1.8,4.0],[1,1.4,0])],
 actions=[{'t':2,'do':'swing'},{'t':5,'do':'walk','to':[0,0,-.4]}],length=200)
save('spark_dispatch',[
 'fill ~-8 ~-1 ~-8 ~8 ~-1 ~8 polished_deepslate','fill ~-6 ~0 ~-4 ~6 ~5 ~-4 deepslate_bricks','fill ~-3 ~0 ~-1 ~3 ~0 ~-1 dark_oak_planks',
 'setblock ~-3 ~1 ~-1 candle','setblock ~3 ~1 ~-1 lantern','summon skeleton ~0 ~0 ~-2 {NoAI:1b,Silent:1b,Tags:["death"],HandItems:[{id:"minecraft:iron_hoe",count:1},{}]}'
 ],[{'t':38,'cmd':['particle minecraft:portal ~0 ~1 ~1 .4 .5 .3 .2 80 force']},{'t':100,'cmd':['particle minecraft:poof ~1 ~1 ~1 .4 .5 .3 .08 60 force']}],
 [prop('dispatch_phone','clock',[.4,1.3,-.5]),prop('bag2','bundle',[1.1,1.3,1],30,keys=[{'t':0,'offset':[0,0,0]},{'t':30,'offset':[-.5,.3,0],'rot':[0,0,60]}])],
 [('spark_death',0,48,[2.1,2.1,3.7],[0,1.2,-1]),('spark_call',48,100,[-2.2,1.8,3.3],[.2,1.3,-1]),('spark_tp',100,150,[2.3,1.9,4],[.7,1,1]),('spark_sprinkle',150,200,[-2.2,1.8,4],[.6,1,1])],length=210)
save('spark_farm',[
 'fill ~-5 ~-1 ~-5 ~5 ~-1 ~5 grass_block','fill ~-4 ~0 ~-4 ~4 ~0 ~-4 oak_fence','fill ~-4 ~0 ~3 ~4 ~0 ~3 oak_fence','fill ~-4 ~0 ~-3 ~-4 ~0 ~2 oak_fence','fill ~4 ~0 ~-3 ~4 ~0 ~2 oak_fence',
 *[f'summon chicken ~{x} ~0 ~{z} {{NoAI:1b,Silent:1b,Tags:["flock"]}}' for x,z in [(-2,-2),(-1,-1),(0,-2),(1,-1),(2,-2),(-2,1),(0,1),(2,1)]],
 'summon cow ~2 ~0 ~1 {NoAI:1b,Silent:1b,Tags:["cow"]}'
 ],[{'t':45,'cmd':['particle minecraft:poof ~0 ~1 ~-1 .8 .5 .8 .07 55 force']},{'t':85,'cmd':['particle minecraft:portal ~1 ~1 ~0 .4 .6 .4 .4 100 force']},{'t':120,'cmd':['particle minecraft:poof ~2 ~1 ~1 .5 .6 .5 .08 60 force']},{'t':165,'cmd':['particle minecraft:happy_villager ~2 ~1 ~1 .5 .7 .5 .08 45 force']}],
 [prop('farm_phone','clock',[-1,1.6,0]),prop('farm_bag','bundle',[1,1.5,1],60,keys=[{'t':0,'offset':[0,0,0]},{'t':28,'offset':[1,0,0]}])],
 [('spark_farmwide',0,50,[4,4,7],[0,.8,-1]),('spark_ring',50,95,[-2.8,2,4.8],[-.5,1,0]),('spark_rush',95,140,[3.5,2.4,5.8],[1,1,0]),('spark_cow',140,195,[4.5,1.8,4.8],[2,1,1])],length=205)
save('spark_law',[
 'fill ~-6 ~-1 ~-5 ~6 ~-1 ~5 grass_block','fill ~-5 ~-1 ~-3 ~-2 ~-1 ~2 farmland[moisture=7]','fill ~-5 ~0 ~-3 ~-2 ~0 ~2 wheat[age=1]',
 'summon cow ~1 ~0 ~0 {NoAI:1b,Silent:1b,Tags:["lawcow"]}',
 'fill ~-1 ~0 ~-3 ~3 ~0 ~-3 dark_oak_planks','setblock ~1 ~1 ~-3 lectern'
 ],[{'t':50,'cmd':['particle minecraft:happy_villager ~-3 ~1 ~0 .8 .5 .8 .08 60 force','fill ~-5 ~0 ~-3 ~-2 ~0 ~2 wheat[age=7]']},
 {'t':95,'cmd':['particle minecraft:poof ~1 ~1 ~0 .4 .7 .4 .1 70 force','fill ~0 ~0 ~-1 ~2 ~3 ~1 oak_leaves[persistent=true]']},
 {'t':155,'cmd':['fill ~0 ~0 ~-1 ~2 ~3 ~1 air','particle minecraft:happy_villager ~1 ~1 ~0 .3 .5 .3 .1 40 force']}],
 [prop('emptybag','bundle',[-.5,1.3,1]),prop('bone','bone_meal',[-1.5,1.4,0],25,size=1.5),prop('lawphone','clock',[.4,1.5,1],160)],
 [('spark_empty',0,45,[-2.5,1.8,4],[-.5,1.3,0]),('spark_grow',45,90,[-5,3,5],[-3,1,0]),('spark_tree',90,145,[3,2.3,5],[1,1.4,0]),('spark_lawyer',155,220,[2.8,1.8,4.5],[1,1,0])],length=230)
# Visibility pass: Gary has no body; the pouch and phone are his only visible possessions.
from PIL import Image,ImageDraw
im=Image.new('RGBA',(16,16),(0,0,0,0)); d=ImageDraw.Draw(im)
d.rounded_rectangle((3,0,12,15),radius=2,fill=(22,25,30,255),outline=(110,116,121,255))
d.rectangle((4,2,11,12),fill=(66,194,207,255)); d.rectangle((6,4,9,5),fill=(234,255,244,255)); d.point((7,14),fill=(230,230,230,255))
im.save('sparkle/phone.png')
for path in P.glob('spark_*.json'):
 d=json.loads(path.read_text()); d['player']['pos']=[14,0,14]; d['player']['face']=[0,1,0]
 d['setup']=[x.replace('time set 1500','time set 18000') for x in d['setup']]
 d['looks']={'textures':{'item/paper':'../sparkle/phone.png'}}
 for p in d['props']:
  p['size']=.52
  if p['item']=='clock': p['item']='paper'; p['size']=.68
  if p['item']=='bone_meal': p['size']=.85
 if path.stem=='spark_hook':
  d['people']=[{'id':'victim','at':[0,0,0],'yaw':0,'skin':False}]
  d['actions']=[]
  d['events'][0]['cmd']=['particle minecraft:poof ~0 ~1 ~0 .35 .5 .35 .08 80 force','kill @e[tag=victim,limit=1]']
  d['events'].append({'t':25,'cmd':['kill @e[type=zombie,tag=attacker]']})
 if path.stem=='spark_farm':
  d['events'][0]['cmd'].append('kill @e[type=chicken,tag=flock,limit=4]')
  d['cameras']+=cams([('spark_disappear',30,80,[4,4,7],[0,.8,-1])])
 if path.stem=='spark_law':
  d['events'][1]['cmd']=['particle minecraft:poof ~1 ~1 ~0 .4 .7 .4 .1 70 force','fill ~0 ~2 ~-2 ~2 ~3 ~0 oak_leaves[persistent=true]','setblock ~1 ~0 ~-1 oak_log','setblock ~1 ~1 ~-1 oak_log']
  d['events'][2]['cmd']=['fill ~0 ~2 ~-2 ~2 ~3 ~0 air','setblock ~1 ~0 ~-1 air','setblock ~1 ~1 ~-1 air','particle minecraft:happy_villager ~1 ~1 ~0 .3 .5 .3 .1 40 force']
 path.write_text(json.dumps(d,indent=2))
# Revision 2: a visible ghost performer and wooded backgrounds.
from PIL import Image, ImageDraw
skin=Image.new('RGBA',(64,64),(0,0,0,0)); draw=ImageDraw.Draw(skin)
# Standard wide Minecraft skin: cover base-layer body/limb surfaces with a pale ghost palette.
for box in [(0,0,31,15),(16,16,39,31),(0,16,15,31),(40,16,55,31),(16,48,31,63),(32,48,47,63)]: draw.rectangle(box,fill=(180,224,228,255))
draw.rectangle((8,8,15,15),fill=(199,239,237,255));draw.rectangle((9,10,10,11),fill=(26,64,77,255));draw.rectangle((13,10,14,11),fill=(26,64,77,255));draw.rectangle((11,13,12,14),fill=(35,81,91,255))
skin.save('sparkle/ghost.png')
for path in P.glob('spark_*.json'):
 d=json.loads(path.read_text())
 if path.stem!='spark_dispatch':
  for x,z,h in [(-11,-8,5),(-7,-11,6),(0,-13,7),(7,-11,6),(11,-8,5),(-13,1,6),(13,1,7)]:
   d['setup'] += [f'fill ~{x} ~0 ~{z} ~{x} ~{h} ~{z} oak_log',f'fill ~{x-2} ~{h-2} ~{z-2} ~{x+2} ~{h} ~{z+2} oak_leaves[persistent=true]']
 d.setdefault('looks',{}).setdefault('people',{})['gary']='../sparkle/ghost.png'
 d.setdefault('people',[]).append({'id':'gary','at':[1.2,0,.2],'yaw':0})
 d['events'].extend([{'t':5,'cmd':['!face tag:gary 0 4','!walkmob tag:gary .6 1.0 .08']},{'t':45,'cmd':['!face tag:gary 1 0']},{'t':85,'cmd':['!walkmob tag:gary 1.6 1.0 .07']}])
 path.write_text(json.dumps(d,indent=2))
# Hook: a player walks into a lava hazard, dies, then Gary arrives.
p=P/'spark_hook.json'; d=json.loads(p.read_text())
d['setup'] += ['fill ~-2 ~-1 ~-2 ~2 ~-1 ~-1 magma_block','fill ~-2 ~0 ~-2 ~2 ~0 ~-1 lava']
for person in d['people']:
 if person['id']=='victim': person['at']=[0,0,1.0]
 if person['id']=='gary': person['at']=[15,0,15]
d['events']=[e for e in d['events'] if not any('tag:gary' in c for c in e.get('cmd',[]))]
d['events'] += [{'t':0,'cmd':['!walkmob tag:victim 0 -1 .12']},{'t':30,'cmd':['tp @e[tag=gary,limit=1] ~1.2 ~0 ~0.2','!face tag:gary 0 4']},{'t':45,'cmd':['!walkmob tag:gary .6 1 .08']},{'t':85,'cmd':['!face tag:gary 0 0']}]
d['events'].sort(key=lambda x:x.get('t',0)); p.write_text(json.dumps(d,indent=2))
p=P/'spark_hook.json'; d=json.loads(p.read_text()); d['setup']=[x for x in d['setup'] if not x.startswith('summon zombie')]; d['events']=[e for e in d['events'] if not any('tag=attacker' in c for c in e.get('cmd',[]))]; p.write_text(json.dumps(d,indent=2))
# Keep the hazard contained, and keep the ghost clear of the cow at the payoff.
p=P/'spark_hook.json'; d=json.loads(p.read_text()); d['rules']={'freezeFluids':True}; p.write_text(json.dumps(d,indent=2))
for name in ['spark_farm','spark_law']:
 p=P/(name+'.json'); d=json.loads(p.read_text())
 for person in d['people']:
  if person['id']=='gary': person['at']=[-1.8,0,1.2]
 d['events']=[e for e in d['events'] if not any('tag:gary' in c for c in e.get('cmd',[]))]
 d['events'] += [{'t':5,'cmd':['!face tag:gary 1 0','!walkmob tag:gary -1.2 1.0 .05']},{'t':85,'cmd':['!face tag:gary 1 0']}]
 d['events'].sort(key=lambda e:e.get('t',0));p.write_text(json.dumps(d,indent=2))
