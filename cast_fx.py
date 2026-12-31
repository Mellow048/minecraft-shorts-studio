"""Reproject the two fishing lines through the animated Java cameras."""
import numpy as np,cv2,json,math
from pathlib import Path
cams={c['name']:c for f in Path('plans').glob('cast_*.json') for c in json.load(open(f))['cameras']}
def project(clip,tick,point):
 cam=cams[clip]
 a,b=cam['keys']
 u=(tick-a['t'])/(b['t']-a['t'])
 at=lambda k:np.array(a[k])*(1-u)+np.array(b[k])*u
 eye=at('pos')
 direction=at('look')-eye
 direction/=np.linalg.norm(direction)
 right=np.cross(direction,[0,1,0])
 right/=np.linalg.norm(right)
 up=np.cross(right,direction)
 rel=point-eye
 z=rel@direction
 if z<.1:return None
 return np.round([360,640]+np.array([rel@right,-rel@up])*640/(math.tan(math.radians(a['fov']/2))*z)).astype(int)
def line(im,clip,t,A,B,slack):
 pts=[]
 for u in np.linspace(0,1,22):
  pt=np.array(A)*(1-u)+np.array(B)*u
  pt[1]-=4*u*(1-u)*slack
  v=project(clip,t,pt)
  if v is not None:pts.append(v)
 if len(pts)>1:
  cv2.polylines(im,[np.array(pts)],False,(15,13,23),4,cv2.LINE_AA)
  cv2.polylines(im,[np.array(pts)],False,(140,160,180),1,cv2.LINE_AA)
def motion(im,clip,t):
 if clip in ['cast','prize','oblivious'] and t>=11:
  u=min(1,(t-11)/25)
  line(im,clip,t,[-.45,1.38,4.43],[-.37*(1-u),.95-10.79*u+.45*min(2*u,2-2*u),4.34+1.6*u],.09)
 if clip in ['castBack','snag','yank'] and 101<=t<=122:
  u=min(1,(t-101)/9)
  k=max(0,(t-115)/7)
  line(im,clip,t,[.44,-1.59,1.45],[.34-.07*u+1.22*k,-1.92+2.75*u+.45*min(2*u,2-2*u)+.07*k,1.45+2.67*u-.42*k],.34*(1-u)+.04)
 if clip in ('low','hunter','sprint'):
  for j in range(10):
   x=106+52*j
   for y,row in enumerate(['0110110','1221221','1222221','0122210','0012100','0001000']):
    for b,c in enumerate(row):
     if c!='0':cv2.rectangle(im,(x+b*7,779+y*7),(x+b*7+6,785+y*7),(6,7,14) if c=='1' else (34,40,246) if j==0 and b<3 else (46,45,58),-1)

