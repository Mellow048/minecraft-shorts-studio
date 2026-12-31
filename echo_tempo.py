"""Leave room after the arrow, the builders' mistake, and the false ending."""
import json,subprocess as sub
from pathlib import Path
from scipy.io import wavfile
import numpy as np
path=Path('voice/b.json')
marks=json.loads(path.read_text())
rate=1.026
sub.run(["ffmpeg","-loglevel","error","-y","-i","voice/b.mp3","-af","atempo="+str(rate),"-ac", "1","-ar","48000","-c:a","pcm_s16le","voice/pass.wav"],check=True)
hz,v=wavfile.read('voice/pass.wav')
for w in marks:
    for k in ("offset","duration"):w[k]=round(w[k]/rate)
for i,space in [(3,.11),(14,.29),(18,.16),(23,.08),(27,.12),(34,.09),(37,.05),(41,.1),(54,.1),(65,.14),(69,.17),(71,.24),(73,.17),(75,.24),(87,.1),(90,.12),(99,.12),(102,.12),(107,.21),(112,.12),(119,.06),(125,.11),(129,.14),(132,.44),(133,.25),(139,.15),(143,.1),(147,.14),(154,.31),(155,.31),(156,.17),(164,.08),(170,.09),(176,.11),(180,.12),(185,.21),(187,.1),(194,.08),(203,.27),(207,.51),(209,.19)]:
    start=marks[i]['offset']/1e7
    end=(marks[i-1]['offset']+marks[i-1]['duration'])/1e7
    where=round(hz*(start+end)*.5)
    if start-end<.044 and i not in [14,69,71,75,107,132,133,154,155,185,203,207,209]:continue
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
