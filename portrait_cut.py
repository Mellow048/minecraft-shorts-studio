from pathlib import Path
import json,ast
p=Path('edit.py')
source=p.read_text()
node=next(x for x in ast.parse(source).body if isinstance(x,ast.Assign) and getattr(x.targets[0],'id','')=='b')
b=ast.literal_eval(node.value)
def update(t,name,badge=None,pos=0):
 idx=next(i for i,c in enumerate(b) if c[0]==t)
 b[idx]=(t,name,b[idx][2] if badge==None else badge,pos)
update(0,'fare')
update(1.61,'waterfront','')
update(3.48,'visitor','')
update(4.93,'argue')
update(9.07,'sailing')
update(11.94,'friendseat')
update(13.71,'lines')
update(15.51,'stranded')
update(22.78,'lonely')
update(32.26,'hands','BRIDGE FOR SALE')
update(33.44,'hands','SOLD','tail')
update(40.54,'passengers','')
update(41.13,'paid','FREE RIDE',.03)
b=[(t,n,s,q) if t not in (41.13,40.54) else (41.21 if t==41.13 else 40.54,n,s,q) for t,n,s,q in b]
src=source.splitlines()
src[node.lineno-1:node.end_lineno]=['b=[']+[repr(v)+',' for v in b]+[']']
p.write_text('\n'.join(src)+'\n')
