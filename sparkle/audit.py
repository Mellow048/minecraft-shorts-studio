import json,re,subprocess as sp
from pathlib import Path
import cv2
import numpy as np
from scipy.signal import correlate
from PIL import Image, ImageDraw
base=Path('result')
video=str(base/'SparkleDepartment.mp4')
shots=json.loads((base/'cameras.json').read_text())
def audio(path):
    return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',path,'-vn','-ac','1','-ar','12000','-f','f32le','-']),dtype='<f4')
v=audio('voice/shift.wav')
out=audio(video)
sync=[]
for t in (1,int(len(v)/24000),int(len(v)/12000)-3):
    line=v[t*12000:t*12000+12000]
    sync.append(round(float(correlate(out,line,mode='valid').argmax()/12000-t),4))
cap=cv2.VideoCapture(video)
w,h,fps=[cap.get(i) for i in (3,4,5)]
bad=[]
longest=still=frames=0
prev=None
while True:
    ok,pic=cap.read()
    if not ok:break
    small=cv2.resize(pic,(90,160),interpolation=cv2.INTER_AREA)
    if small.mean()<14:bad.append(frames)
    still=still+1 if prev is not None and cv2.absdiff(prev,small).mean()<.07 else 0
    longest=max(still,longest)
    prev=small
    frames+=1
cap.release()
for start in range(0,len(shots),10):
    grid=Image.new('RGB',(1080,5*347))
    for j,shot in enumerate(shots[start:start+10]):
        x=j%2*540
        y=j//2*347
        ImageDraw.Draw(grid).text((x+4,y+3),str(start+j)+' '+shot['shot'],fill='white')
        for col,first in ((0,True),(2,False)):
            f=next(base.glob(f'cut{start+j:02}-{first}.jpg'))
            grid.paste(Image.open(f),(x+col*180,y+21))
        ref=Image.open(base/'SparkleDepartment-review.jpg')
        x0=((j+start)%6)*144
        y0=((j+start)//6)*256
        grid.paste(ref.crop((x0,y0,x0+144,y0+256)).resize((180,320)),(x+180,y+21))
    grid.save(base/f'actions-{start}.jpg',quality=91)
report=dict(frames=frames,fps=fps,width=w,height=h,duration=frames/fps,sync=sync,black=bad,longest_still=longest/fps,cuts=len(shots))
print(report)
(base/'qa.json').write_text(json.dumps(report,indent=2))
assert (w,h,fps)==(720,1280,60)
assert max(map(abs,sync))<.06 and not bad
assert abs(frames/fps-shots[-1]['end'])<.03
