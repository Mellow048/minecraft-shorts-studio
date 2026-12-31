"""Map the cut, captions and foley to the new word boundaries."""
from pathlib import Path
import json, numpy as np
marks=json.loads(Path('voice/b.json').read_text())
tokens=[m['text'].lower().strip(".,?!") for m in marks]
def on(phrase):
    group=phrase.lower().split()
    import re
    flat=lambda a:re.sub('[^a-z]','',a)
    i=next(i for i in range(len(tokens)) if flat(''.join(tokens[i:i+8])).startswith(flat(phrase)))
    return marks[i]['offset']/1e7+.016
end=(marks[-1]['offset']+marks[-1]['duration'])/1e7
pivots=[(0,0),(3.66,on("i was")),(6.23,on("i switched")),(8.93,on("i sent")),(10.14,on("he sent")),(12.98,on("how can")),(15.12,on('watch it')),(16.43,on('here is')),(17.46,on("i press")),(18.87,on("right away")),(19.5,on("think of")),(21.14,on("that message")),(22.34,on("before it")),(23.46,on("the server decides")),(24.92,on("as far")),(25.62,on("still holding")),(26.33,on("so the")),(27.19,on("only then")),(28.48,on("too late")),(29.43,on("that delay")),(30.45,on("more frames")),(31.34,on("look smoother")),(32.19,on("can't speed")),(33.57,on("so we")),(36.55,on("except this")),(37.34,on("i put")),(39.51,on("he lands")),(40.1,on("hit my")),(40.48,on("my totem pops")),(41.54,on("i get")),(42.44,on("he should've")),(43.92,end+.09),(46,end+2.14)]
old,new=zip(*pivots)
assert min(np.diff(new))>0,pivots
def when(t):return float(np.interp(t,old,new))
def original(t):return float(np.interp(t,new,old))
