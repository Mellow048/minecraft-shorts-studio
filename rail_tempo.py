"""Leave room after the arrow, the builders' mistake, and the false ending."""
import json,subprocess as sub
from pathlib import Path
from scipy.io import wavfile
import numpy as np
path=Path('voice/b.json')
marks=json.loads(path.read_text())
rate=1.0
sub.run(["ffmpeg","-loglevel","error","-y","-i","voice/b.mp3","-af","atempo="+str(rate),"-ac", "1","-ar","48000","-c:a","pcm_s16le","voice/pass.wav"],check=True)
hz,v=wavfile.read('voice/pass.wav')
for w in marks:
    for k in ("offset","duration"):w[k]=round(w[k]/rate)
for i,space in [(8,.23),(17,.2),(24,.11),(27,.14),(32,.26),(37,.47),(40,.33),(46,.36),(56,.1),(59,.35),(66,.49),(68,.32),(72,.29),(73,.20),(74,.2),(75,.29),(84,.39),(86,.32),(88,.43),(89,.12),(96,.17),(98,.25),(101,.16),(107,.17),(112,.18),(117,.63),(118,.55),(119,.27),(125,.27),(136,.25),(139,.18),(147,.2),(154,.22),(160,.08),(166,.14),(170,.24),(173,.33),(174,.33),(177,.34),(181,.31),(183,.12),(188,.47),(189,.28),(190,1.26),(197,.32),(202,.55),(202,.3),(207,.3),(215,.19),(218,.18),(221,.31),(226,.3),(231,.32),(237,.34),(240,.33),(244,.19),(248,.27),(252,.48),(254,.25)]:
    start=marks[i]['offset']/1e7
    end=(marks[i-1]['offset']+marks[i-1]['duration'])/1e7
    where=round(hz*(start+end)*.5)
    if start-end<.055 and space<.22:continue
    radius=round(hz*.018)
    if start-end<.044:
        # Join near a low point, fading only the boundary.
        aa=max(0,where-radius); bb=min(len(v),where+radius)
        quiet=min(range(aa,bb,40),key=lambda j:np.mean(abs(v[j-32:j+32].astype(float))))
        where=quiet
        v[where-130:where]=(v[where-130:where]*np.linspace(1,0,130)).astype(v.dtype)
        v[where:where+130]=(v[where:where+130]*np.linspace(0,1,130)).astype(v.dtype)
    v=np.concatenate([v[:where],np.zeros(round(space*hz),dtype=v.dtype),v[where:]])
    for w in marks[i:]:w['offset']+=int(1e7*space)

# Preserve the opening four seconds. Match the later speed of the approved master.
def retime(samples,ratio=1.05):
 return np.frombuffer(sub.check_output(['ffmpeg','-v','error','-f','s16le','-ar','48000','-ac','1','-i','-','-af','atempo='+str(ratio),'-f','s16le','-'],input=samples.tobytes()),np.int16)
def timeof(m):return m['offset']/1e7
def joinpoint(i):
 left=round((marks[i-1]['offset']+marks[i-1]['duration'])*hz/1e7)
 right=round(timeof(marks[i])*hz)
 mid=(left+right)//2
 return min(range(mid-875,mid+875,32),key=lambda n:np.mean(abs(v[n-65:n+65].astype(float))))
before=joinpoint(46)
after=joinpoint(107)
cold=v[:4*hz+960].copy().astype(np.float64)
early=retime(v[4*hz:before]).astype(np.float64)
cold[-960:]=cold[-960:]*np.linspace(1,0,960)+early[:960]*np.linspace(0,1,960)
left=np.r_[cold,early[960:]]
right=retime(v[after:]).astype(float)
inside=json.loads(Path('voice/short.json').read_text())
sub.run(['ffmpeg','-v','error','-y','-i','voice/short.mp3','-af','atempo=1.05','-ar','48000','-ac','1','voice/mid.wav'],check=True)
hz,mid=wavfile.read('voice/mid.wav')
for m in inside:
 for field in ['offset','duration']:m[field]=round(m[field]/1.05)
for i,extra in [(5,.12),(10,.16),(13,.12),(17,.14),(24,.23),(31,.16),(34,.19),(36,.28),(41,.25),(42,.22),(47,.25),(52,.12),(59,.15),(64,.21),(68,.18)]:
 a=timeof(inside[i])
 b=timeof(inside[i-1])+inside[i-1]['duration']/1e7
 if a-b<.054:continue
 p=round((a+b)*hz*.5)
 mid=np.r_[mid[:p],np.zeros(round(extra*hz),np.int16),mid[p:]]
 for m in inside[i:]:m['offset']+=int(extra*1e7)
mid=mid[:round((timeof(inside[-1])+inside[-1]['duration']/1e7+.17)*hz)].astype(float)
for arr in [left,mid,right]:
 ramp=np.linspace(0,1,216)
 arr[-216:]*=ramp[::-1];arr[:216]*=ramp
for m in marks[:46]:
 if timeof(m)>4:m['offset']=round((4+(timeof(m)-4)/1.05)*1e7)
 m['duration']=round(m['duration']/1.05)
for m in inside:m['offset']+=round(len(left)*1e7/hz)
for m in marks[107:]:
 m['offset']=round(((len(left)+len(mid))/hz+(timeof(m)-after/hz)/1.05)*1e7)
 m['duration']=round(m['duration']/1.05)
out=np.r_[left,mid,right]
merged=marks[:46]+inside+marks[107:]
assert all(i['offset']<j['offset'] for i,j in zip(merged,merged[1:]))
wavfile.write('voice/main.wav',hz,out.astype(np.int16))
path.write_text(json.dumps(merged))
