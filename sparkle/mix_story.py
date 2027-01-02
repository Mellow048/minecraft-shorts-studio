"""Hosted mix: original Sound music, Brian speech and Minecraft sound effects."""
import json,math,subprocess as sp
from pathlib import Path
import numpy as np
import soundfile as sf
SR=48000

def read(p,channels):
 data=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(p),'-ar',str(SR),'-ac',str(channels),'-f','f32le','-']),dtype='<f4')
 return data.reshape(-1,channels).copy()
def rms(x):return float(np.sqrt(np.mean(x*x))+1e-9)
def main():
 words=json.loads(Path('voice/short.json').read_text()); times=[w['offset']/1e7 for w in words]; end=(words[-1]['offset']+words[-1]['duration'])/1e7+1.75; n=math.ceil(end*SR)
 voice=read('voice/shift.wav',1); voice*=.16/rms(voice)
 music=read('sparkle/music.wav',2); music=np.tile(music,(math.ceil(n/len(music)),1))[:n]; music*=.085/rms(music)
 fade=min(n,int(.7*SR)); music[-fade:]*=np.linspace(1,0,fade)[:,None]
 out=music.copy(); out[:min(len(voice),n)]+=voice[:n]
 cues=[(5,'random/pop'),(11,'random/click'),(24,'random/click'),(26,'random/orb'),(28,'mob/endermen/portal'),(45,'random/pop'),(63,'random/orb'),(68,'random/fizz'),(71,'mob/endermen/portal'),(74,'random/pop'),(80,'random/orb'),(84,'random/fizz'),(90,'random/orb'),(94,'random/pop'),(105,'random/pop'),(110,'random/orb'),(117,'random/fizz'),(128,'random/pop'),(137,'random/splash'),(142,'random/splash'),(153,'random/orb'),(171,'random/pop')]
 music_stop=int(times[165]*SR)
 out[music_stop:]*=0.06
 for mark in (26,63,80,153):
  for offset,pitch in [(0,880),(.12,1160),(.24,880)]:
   a=round((times[mark]+offset)*SR)
   x=np.arange(round(.098*SR))/SR
   tone=.093*np.sin(2*np.pi*pitch*x)*np.sin(np.pi*x/.098)
   out[a:a+len(x)]+=tone[:,None]
 cache={}
 for i,key in cues:
  p=Path('sound')/(key+'.ogg'); assert p.exists(),f'missing sfx: {key}'
  fx=cache.setdefault(key,read(p,1)); fx=fx[:SR]; a=int(times[i]*SR); length=min(len(fx),n-a)
  if length>0:out[a:a+length]+=fx[:length]*(.13/max(.03,rms(fx)))
 peak=float(np.max(np.abs(out))); out*=min(1.,.92/peak)
 sf.write('sparkle-mix.wav',out,SR)
 print('voice rms',round(20*math.log10(rms(voice)),1),'music rms',round(20*math.log10(rms(music)),1),'mix peak',peak,'sound cues',len(cues))
if __name__=='__main__':main()
