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
 words=json.loads(Path('voice/short.json').read_text()); times=[w['offset']/1e7 for w in words]; end=(words[-1]['offset']+words[-1]['duration'])/1e7+2.5; n=math.ceil(end*SR)
 voice=read('voice/short.mp3',1); voice*=.16/rms(voice)
 music=read('sparkle/music.wav',2); music=np.tile(music,(math.ceil(n/len(music)),1))[:n]; music*=.085/rms(music)
 fade=min(n,int(.7*SR)); music[-fade:]*=np.linspace(1,0,fade)[:,None]
 out=music.copy(); out[:min(len(voice),n)]+=voice[:n]
 cues=[(6,'random/pop'),(24,'random/orb'),(28,'mob/endermen/portal'),(32,'random/pop'),(57,'random/pop'),(61,'random/pop'),(69,'random/orb'),(79,'random/bow'),(82,'random/bowhit1'),(85,'random/orb'),(98,'random/orb'),(112,'random/pop'),(115,'mob/endermen/portal'),(133,'random/pop'),(136,'random/pop'),(141,'random/orb'),(157,'random/orb')]
 cache={}
 for i,key in cues:
  p=Path('sound')/(key+'.ogg'); assert p.exists(),f'missing sfx: {key}'
  fx=cache.setdefault(key,read(p,1)); fx=fx[:SR]; a=int(times[i]*SR); length=min(len(fx),n-a)
  if length>0:out[a:a+length]+=fx[:length]*(.13/max(.03,rms(fx)))
 peak=float(np.max(np.abs(out))); out*=min(1.,.92/peak)
 sf.write('sparkle-mix.wav',out,SR)
 print('voice rms',round(20*math.log10(rms(voice)),1),'music rms',round(20*math.log10(rms(music)),1),'mix peak',peak,'sound cues',len(cues))
if __name__=='__main__':main()
