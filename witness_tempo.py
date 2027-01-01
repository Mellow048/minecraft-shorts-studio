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
wavfile.write("voice/main.wav",hz,v)
path.write_text(json.dumps(marks))
