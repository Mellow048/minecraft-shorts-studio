"""Leave room after the arrow, the builders' mistake, and the false ending."""
import json,subprocess as sub
from pathlib import Path
from scipy.io import wavfile
import numpy as np
path=Path('voice/b.json')
marks=json.loads(path.read_text())
rate=.983
sub.run(["ffmpeg","-loglevel","error","-y","-i","voice/b.mp3","-af","atempo="+str(rate),"-ac", "1","-ar","48000","-c:a","pcm_s16le","voice/pass.wav"],check=True)
hz,v=wavfile.read('voice/pass.wav')
for w in marks:
    for k in ("offset","duration"):w[k]=round(w[k]/rate)
for i,space in [(10,.11),(24,.12),(33,.09),(43,.1),(47,.14),(51,.12),(59,.18),(70,.12),(81,.22),(87,.16),(89,.28),(93,.1),(101,.1),(107,.29),(117,.24),(125,.11),(130,.15),(140,.13),(146,.34),(151,.13),(158,.03),(164,.16),(169,.1),(176,.47),(177,.28),(183,.1),(188,.21),(191,.18),(194,.2),(200,.37),(204,.1),(212,.13),(217,.27),(225,.1),(228,.23),(236,.15),(240,.12),(249,.14),(255,.14),(261,.25),(268,.57),(269,.31)]:
    start=marks[i]['offset']/1e7
    end=(marks[i-1]['offset']+marks[i-1]['duration'])/1e7
    where=round(hz*(start+end)*.5)
    if start-end<.044 and i not in [89,107,146,176,177,200,217,268,269]:continue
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
wavfile.write("voice/main.wav",hz,v)
path.write_text(json.dumps(marks))
