import subprocess as sp, numpy as np, soundfile as sf,sys,math,random
from pathlib import Path
import json,hashlib
from scipy.signal import resample_poly
from scipy.ndimage import uniform_filter1d
from edit import fetch
sr=48000
def raw(name):
 return np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',str(name),'-ac','1','-ar',str(sr),'-f','f32le','-']),'<f4')
def rms(x):return np.sqrt(np.mean(np.square(x)))
def mix(k):
 frames=fetch(k)[1];n=frames*800
 v=raw('voice/'+k+'.mp3')
 mix=np.zeros((n,2),'f')
 v=v[:n];mix[:len(v)]+=v[:,None]*(.142/rms(v))
 def find(key):
  path=Path('sound')/(key+'.ogg')
  if path.exists():return raw(str(path))
 def hit(t,key,g=.15,rate=1,secs=.86):
  dat=find(key)
  if dat is None:
   print('missing',key);return
  fx=np.interp(np.arange(0,min(len(dat),secs*sr),rate),np.arange(len(dat)),dat)
  j=round(sr*t);fx=fx[:n-j];l=len(fx)
  fx*=np.minimum(1,np.arange(l)[::-1]/max(1,min(.12*sr,l//3)))
  mix[j:j+l]+=(fx[:,None]*g/max(.01,abs(fx).max()))
 if k=='a':
  hits=[(.04,'random/pop'),(1.51,'random/orb'),(3.6,'random/anvil_use'),(4.53,'step/wood2'),(7.55,'random/pop'),(8.67,'random/click'),(10.7,'note/bell'),(12.4,'mob/villager/no1'),(14.93,'random/pop'),(15.54,'random/click'),(17.4,'minecart/base'),(18.35,'dig/wood3'),(19.45,'minecart/base'),(22.44,'minecart/base'),(24.19,'random/chestopen'),(26.77,'dig/stone1'),(28.2,'step/stone2'),(30.75,'random/pop'),(31.82,'note/bass'),(33.96,'random/pop'),(35.12,'minecart/base'),(36.11,'random/chestopen'),(37.87,'random/orb'),(40.8,'random/pop'),(42.35,'random/levelup'),(43.58,'random/chestopen'),(45.16,'note/pling')]
 else:
  hits=[(.06,'random/orb'),(1.71,'step/wood1'),(4.33,'random/click'),(5.12,'note/bass'),(7.21,'dig/wood1'),(8.59,'random/pop'),(9.41,'random/splash'),(12.58,'random/orb'),(14,'step/wood2'),(16.45,'mob/villager/no2'),(17.91,'random/orb'),(19.63,'random/pop'),(20.83,'dig/wood1'),(22.44,'step/wood1'),(24.02,'dig/wood4'),(25.33,'random/splash'),(26.24,'random/orb'),(27.83,'dig/wood4'),(28.97,'random/orb'),(31.49,'random/click'),(33.8,'random/levelup'),(34.8,'dig/wood3'),(35.17,'dig/wood2'),(37.85,'step/wood4'),(39.92,'random/splash'),(41.19,'note/bell')]
 if k=='c':
  from edit import marks
  fx={'buzzer':'random/click','bluewins':'note/pling','prize':'random/orb','reset':'step/wood2','tap':'random/click','wire':'step/stone2','fastwire':'step/stone1','glow':'note/pling','sheep':'mob/sheep/say1','red':'random/click','award':'random/levelup','carry':'step/wood1','closer':'random/pop'}
  hits=[(x/60+.15,fx[cam]) for x,y,cam,*_ in marks('c') if cam in fx and y-x>12]
 for i,(t,s) in enumerate(hits):
  hit(t,s,.126 if 'step' not in s else .074,1.05+(i%3)*.105,1.2 if s.startswith('minecart') else .59)
 amb='liquid/water' if k=='b' else 'ambient/cave/cave1'
 for t in ([1.7,9.15,14.5,19.62,27.7,34.61,40.27] if k=='b' else [18,23,35]):
  hit(t,amb,.044,1.02,2)
 for j in range(2):
  hit(.08+j*.25,'step/wood'+str(j+1),.047,1.07,.32)
 sf.write(k+'.wav',np.tanh(mix),sr,subtype='PCM_24')
if __name__=='__main__':mix(sys.argv[1])
