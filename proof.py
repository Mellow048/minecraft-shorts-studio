"""One contact sheet for every camera group on the runner."""
from pathlib import Path
from PIL import Image,ImageDraw
import cv2,os
name=os.environ['SCENE']
films=sorted((Path('out')/name).glob('*.mp4'))
if films:
    board=Image.new('RGB',(5*144,len(films)*273),'#101320')
    pen=ImageDraw.Draw(board)
    for i,f in enumerate(films):
        cap=cv2.VideoCapture(str(f))
        n=int(cap.get(7))
        for j in range(5):
            cap.set(1,round((n-1)*(.06+j*.219)))
            ok,im=cap.read()
            if ok:
                board.paste(Image.fromarray(cv2.resize(im,(144,256))[:,:,::-1]),(j*144,i*273+16))
        pen.text((5,i*273),f.stem+' '+str(n),fill='white')
        cap.release()
    Path('proofs').mkdir(exist_ok=True)
    board.save('proofs/'+name+'.jpg',quality=90)
