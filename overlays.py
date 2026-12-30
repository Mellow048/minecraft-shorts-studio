from PIL import Image,ImageDraw
from pathlib import Path
import functools
import numpy as np

@functools.lru_cache(None)
def sprite(name,size):
    return Image.open('items/'+name+'.png').convert('RGBA').resize((size,size),0)
def window(label,paste,target,kind,words,q):
    lay=Image.new('RGBA',(500,178))
    dr=ImageDraw.Draw(lay)
    def box(x,y,w,h,shade):
        dr.rectangle((x,y,x+w-1,y+h-1),fill=shade)
    def put(img,x,y):
        if isinstance(img,np.ndarray):img=Image.fromarray(img)
        lay.alpha_composite(img,(x-img.width//2,y-img.height//2))
    def grid(x,y,name,size=70):
        r=size//2
        box(x-r,y-r,size,size,'#26242d')
        box(x-r+4,y-r+4,size-4,size-4,'#f6f6fa')
        box(x-r+4,y-r+4,size-8,size-8,'#8b8b8f')
        if name:put(sprite(name,size-10),x,y)
    box(0,0,500,178,'#150f20')
    box(4,4,492,170,'#51515d')
    box(5,5,485,163,'white')
    box(11,11,480,157,'#c6c6c6')
    if kind=='craft':
        for i in range(6):grid(150+i%3*55,62+i//3*55,'oak_planks' if i!=1 and q>=.087*i else '',54)
        put(label(('->',),0,5,'#fff8bf'),319,92)
        grid(400,91,'oak_boat' if q>.53 else '',85)
    elif kind=='bag':
        for i,name in enumerate(['diamond','diamond','','','']):
            grid(82+i*84,103,name)
        put(label(('Kevin',),0,3.7,'#72ffff'),82,37)
        put(label(('Yours',),0,3.7,'#72ffff'),169,37)
    elif kind=='plank':
        for i in range(5):grid(84+i*82,93,'oak_planks' if q>.103*i else '')
    elif kind=='empty':
        put(label((words,),0,4,'#ffbe67'),250,42)
        for i in range(6):grid(70+72*i,106,'',67)
    elif kind=='named':
        put(label(('Repair & Name',),0,4.5,'white'),250,42)
        grid(122,108,'diamond',81)
        put(label(('->',),0,5,'#fff8bf'),222,108)
        grid(316,108,'diamond',81)
        put(label(('Kevin',),0,4,'#82ffff'),414,108)
    paste(target,np.asarray(lay),457)
