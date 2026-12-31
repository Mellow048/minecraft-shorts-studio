"""Leave room after the arrow, the builders' mistake, and the false ending."""
import json,subprocess as sub
from pathlib import Path
from scipy.io import wavfile
import numpy as np
path=Path('voice/b.json')
marks=json.loads(path.read_text())
rate=.957
sub.run(["ffmpeg","-loglevel","error","-y","-i","voice/b.mp3","-af","atempo="+str(rate),"-ac", "1","-ar","48000","-c:a","pcm_s16le","voice/pass.wav"],check=True)
hz,v=wavfile.read('voice/pass.wav')
for w in marks:
    for k in ("offset","duration"):w[k]=round(w[k]/rate)
for i,space in [(16,.18),(19,.27),(45,.13),(53,.15),(75,.14),(83,.11),(110,.39),(116,.23),(131,.26),(138,.32),(147,.28),(163,.29),(167,.34),(177,.22),(183,1.37),(219,.21),(241,.65)]:
    start=marks[i]['offset']/1e7
    end=(marks[i-1]['offset']+marks[i-1]['duration'])/1e7
    where=round(hz*(start+end)*.5)
    if start-end<.044 and i not in [110,131,138,147,163,167,177,183,241]:continue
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
# Move the complete sunrise line, cutting in the two sentence gaps.
def gap(i):
    return round(hz*(marks[i-1]['offset']+marks[i-1]['duration']+marks[i]['offset'])/2e7)
a,b,c=map(gap,[27,32,83])
v=np.concatenate([v[:a],v[b:c],v[a:b],v[c:]])
for m in marks[27:32]:m['offset']+=round((c-b)*1e7/hz)
for m in marks[32:83]:m['offset']-=round((b-a)*1e7/hz)
marks[27:83]=marks[32:83]+marks[27:32]
wavfile.write("voice/main.wav",hz,v)
path.write_text(json.dumps(marks))
