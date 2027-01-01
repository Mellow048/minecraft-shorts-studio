"""Give the wager, clutch and chat room to register."""
import json,subprocess as sub
from pathlib import Path
from scipy.io import wavfile
import numpy as np
path=Path('voice/b.json')
marks=json.loads(path.read_text())
rate=1.042
sub.run(["ffmpeg","-loglevel","error","-y","-i","voice/b.mp3","-af","atempo="+str(rate),"-ac", "1","-ar","48000","-c:a","pcm_s16le","voice/pass.wav"],check=True)
hz,v=wavfile.read('voice/pass.wav')
for w in marks:
    for k in ("offset","duration"):w[k]=round(w[k]/rate)
for i,space in [(12,.17),(16,.14),(36,.26),(42,.26),(62,.18),(66,.2),(68,.35),(71,.28),(77,.18),(85,.18),(90,.28),(98,.25),(109,.23),(113,.16),(121,.22),(128,.33),(130,.08),(133,.19),(144,.18),(149,.3),(155,.21),(165,.26),(172,.17),(178,.38),(180,.33),(189,.34),(193,.58),(198,.42),(203,.68),(209,.52),(210,.3),(215,.25),(217,.3)]:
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
wavfile.write("voice/main.wav",hz,v)
path.write_text(json.dumps(marks))
