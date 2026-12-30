from pathlib import Path
import numpy as np,json,sys,subprocess as sp,cv2
from scipy.signal import correlate
k=sys.argv[1]
src='result/'+{'a':'Kevin','b':'Bridge','c':'Buzzer'}[k]+'.mp4'
def samples(p):return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',p,'-vn','-ac','1','-ar','12000','-f','f32le','-']),'<f4')
v=samples('voice/'+k+'.mp3');out=samples(src)
sync=[]
for j in (1,int(len(v)/24000),int(len(v)/12000)-2):
 f=v[12000*j:12000*j+10200]
 sync.append(round(float(np.argmax(correlate(out,f,mode='valid'))/12000-j),4))
cap=cv2.VideoCapture(src)
width,height,fps=[cap.get(i) for i in [3,4,5]]
assert (width,height,fps)==(720,1280,60)
bad=[];count=0;still=0;longest=0;prev=None
while True:
 ok,pic=cap.read()
 if not ok:break
 view=cv2.resize(pic,(90,160),interpolation=cv2.INTER_AREA)
 if view.mean()<14:bad.append(count)
 if prev is not None and cv2.absdiff(view,prev).mean()<.085:still+=1
 else:still=0
 longest=max(still,longest)
 prev=view;count+=1
report={'frames':count,'fps':fps,'size':[width,height],'length':count/fps,'dark':bad,'longest_static_seconds':longest/fps,'voice_offset':sync}
print(report);Path('result/qa.json').write_text(json.dumps(report))
assert not bad and max(map(abs,sync))<.055 and abs(count/fps-len(out)/12000)<.05
