import ast,json,pathlib,string
from pathlib import Path
src=ast.parse(Path('edit.py').read_text())
func=next(u for u in src.body if getattr(u,'name','')=='game_show')
exec(ast.unparse(func))
voice=Path('voice/c.json')
if voice.exists():
 w=json.load(open(voice));points=[(q['offset']/1e7,q['text']) for q in w]
else:points=[(j*.248,t.strip('!?.,')) for j,t in enumerate(Path('c.txt').read_text().split())]
FPS=60
shots=game_show(points,round((points[-1][0]+.76)*FPS))
print(len(shots),len(points))
for i,(t,src,txt,offset) in enumerate(shots):
 assert i==0 or t>shots[i-1][0]
