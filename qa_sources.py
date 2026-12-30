import ast,json,sys
from pathlib import Path
cameras={}
for f in Path('plans').glob('*.json'):
    plan=json.loads(f.read_text())
    assert plan['export']['fps']==60 and (plan['export']['width'],plan['export']['height'])==(720,1280)
    for shot in plan['cameras']:
        name=shot['name']
        assert 0<=shot['from']<shot['to']<=plan['length'],(name,f)
        assert all(shot['from']<=x['t']<=shot['to'] for x in shot['keys'])
        cameras[name]=shot
tree=ast.parse(Path('edit.py').read_text())
for k in ['a','b']:
    seq=ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==k))
    for j,(start,cam,*_) in enumerate(seq):
        if j==len(seq)-1:break
        stop=seq[j+1][0];take=cameras[cam]
        assert start<stop
        assert stop-start<=(take['to']-take['from'])/20*1.105,(cam,stop-start)
    print(k,len(seq),'shots pass the duration check')
