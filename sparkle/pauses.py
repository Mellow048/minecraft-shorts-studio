"""Add a little air for the phone and the underwater reveal."""
from pathlib import Path
import json
import subprocess
import numpy as np
import soundfile as sf
src=Path('voice/short.json')
words=json.loads(src.read_text())
assert len(words)==172, [x['text'] for x in words]
rate=48000
data=np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i','voice/short.mp3','-ar',str(rate),'-ac','1','-f','f32le','-']),'<f4').copy()
for i,extra in [(11,.18),(45,.14),(80,.27),(118,.43),(153,.33),(169,.83),(170,.32)]:
    left=(words[i-1]['offset']+words[i-1]['duration'])/1e7
    right=words[i]['offset']/1e7
    center=round(rate*(left+right)/2)
    cut=min(range(center-740,center+740,32),key=lambda a:np.mean(np.abs(data[a-50:a+50])))
    data[cut-126:cut]*=np.linspace(1,0,126)
    data[cut:cut+126]*=np.linspace(0,1,126)
    data=np.concatenate((data[:cut],np.zeros(round(extra*rate),dtype='f'),data[cut:]))
    for w in words[i:]:w['offset']+=round(extra*1e7)
sf.write('voice/shift.wav',data,rate,subtype='PCM_24')
src.write_text(json.dumps(words))
