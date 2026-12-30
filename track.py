import json,re
from pathlib import Path
file=Path('plans/tunnel.json')
d=json.loads(file.read_text())
for key in ('setup',):
 d[key]=[s.replace('powered_rail[shape=east_west,powered=true]','rail[shape=east_west]').replace('Motion:[0.19d,0d,0d]','Motion:[0d,0d,0d]') for s in d[key]]
for event in d['events']:
 event['cmd']=[s.replace('powered_rail[shape=east_west,powered=true]','rail[shape=east_west]').replace('Motion:[0.19d,0d,0d]','Motion:[0d,0d,0d]') for s in event['cmd']]
for shot in d['cameras']:
 if shot['name']=='wheels':
  shot['from']=10;shot['to']=41
  shot['keys']=[dict(t=t,pos=[x-.26,1.46,3.36],look=[x,.51,0],fov=64) for t,x in [(10,-3.5),(19,-3.5),(23,-2.94),(29,-1.24),(36,.75),(41,2.16)]]
 if shot['name']=='route':
  shot['from']=79;shot['to']=108
  shot['keys']=[dict(t=t,pos=[x-.79,2.18,4.09],look=[x,.48,0],fov=68) for t,x in [(79,-3.5),(86,-2.94),(98,.46),(108,3.3)]]
file.write_text(json.dumps(d,indent=1))
