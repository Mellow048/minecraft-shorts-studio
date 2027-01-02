"""Draft hosted editor; requires captured camera clips and Brian word boundaries."""
import html,json,math,subprocess as sp
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import cv2,numpy as np
from PIL import Image,ImageDraw
import edit_b_v3 as gfx

FPS=60; W=720; H=1280
# Word-boundary indices are checked against the script before use.
SHOTS=[
 (0,'opening'),(6,'reverse'),(11,'bagHere'),(16,'silence'),(18,'idea'),
 (20,'stepIn'),(22,'bossDesk'),(24,'dial'),(26,'incoming'),(27,'arrival'),
 (31,'morePowder'),(34,'lift'),(38,'bagHere'),(42,'spray'),(45,'dustOff'),
 (50,'desk'),(56,'bite'),(63,'incoming'),(66,'oops'),(70,'arrival'),
 (73,'spray'),(75,'lunchBack'),(80,'againCall'),(81,'stepIn'),(83,'reverse'),
 (85,'running'),(88,'loot'),(91,'lift'),(97,'deliver'),(102,'dropGem'),
 (108,'thanks'),(111,'turn'),(113,'backwards'),(118,'silence'),(122,'idea'),
 (127,'bucket'),(131,'pour'),(136,'lake'),(139,'jump'),(143,'safe'),
 (147,'desk'),(150,'finally'),(153,'interrupt'),(156,'answer'),(158,'explain'),
 (162,'surface'),(165,'pause'),(169,'reaper'),(170,'depth')]
def stamp(t):
 n=round(t*1000); return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
def main():
 Path('result').mkdir(exist_ok=True)
 words=json.loads(Path('voice/short.json').read_text())
 expected=Path('sparkle/script.txt').read_text().split()
 normalize=lambda x: ''.join(c.lower() for c in html.unescape(x) if c.isalnum() or c=="'")
 assert [normalize(w['text']) for w in words]==[normalize(w) for w in expected], 'Voice/script mismatch: inspect word timings before editing.'
 marks=[w['offset']/1e7 for w in words]; end=(words[-1]['offset']+words[-1]['duration'])/1e7; duration=end+1.75
 gfx.FONT=Image.open('font.png').convert('RGBA')
 groups=gfx.chunk_words([(marks[i],w['duration']/1e7,html.unescape(w['text'])) for i,w in enumerate(words)])
 clips={}
 for _,name in SHOTS:
  found=list(Path('raw').rglob(name+'.mp4'))
  if not found: raise RuntimeError('Missing filmed camera: '+name)
  clips[name]=str(max(found,key=lambda p:p.stat().st_size))
 enc=sp.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','-','-i','sparkle-mix.wav','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-af','loudnorm=I=-14:TP=-1.5:LRA=8','-c:a','aac','-b:a','192k','-movflags','+faststart','result/SparkleDepartment.mp4'],stdin=sp.PIPE)
 grid=Image.new('RGB',(6*144,math.ceil(len(SHOTS)/6)*256)); draw=ImageDraw.Draw(grid)
 shot_data=[]; idx=0
 for j,(wi,name) in enumerate(SHOTS):
  t0=marks[wi] if wi else 0.; t1=marks[SHOTS[j+1][0]] if j+1<len(SHOTS) else duration
  cap=cv2.VideoCapture(clips[name]); hz=cap.get(cv2.CAP_PROP_FPS); count=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); assert count>1 and hz>=59, (name,count,hz)
  needed=round(t1*FPS)-round(t0*FPS)
  if j==0: cap.set(cv2.CAP_PROP_POS_FRAMES,0)
  last=None; read=-1
  for f in range(needed):
   first,limit={11:(.18,.86),38:(.31,.92),42:(.08,.66),45:(.02,.82),73:(.32,.97),143:(.06,.68),170:(.12,.93)}.get(wi,(0.,1.))
   pos=min(count-1,round((first+(limit-first)*f/max(1,needed-1))*(count-2)))
   while read<pos:
    ok,im=cap.read(); assert ok,(name,f)
    last=im; read+=1
   im=last.copy()
   t=t0+f/FPS
   phase=f/max(1,needed-1)
   if wi==11:
    im=cv2.resize(im[101:1181,56:664],(720,1280))
    if phase>.16:
     cv2.arrowedLine(im,(188,448),(335,546),(24,22,20),18,tipLength=.3)
     cv2.arrowedLine(im,(188,448),(335,546),(55,227,255),8,tipLength=.3)
   if wi==6 and phase>.53:
    im=cv2.convertScaleAbs(im,alpha=1.06,beta=4)
   if name=='bagHere' and wi==11 and f==needed//2:
    cover=im.copy(); gfx.paste_center(cover,gfx.render_line(('WHO','DID','THAT?'),1,5.0,'#ffe455',0),180); cv2.imwrite('result/SparkleDepartment-cover.jpg',cover)
   while idx+1<len(groups) and t>=groups[idx+1][0][0]-.03: idx+=1
   def label(words,color='#ffe455'):
    gfx.paste_center(im,gfx.render_line(tuple(words.split()),0,4.0,color,0),186)
   if wi==11:label('PAUSED')
   if wi==16:label('GARY')
   if wi==22:label('DEATH')
   if wi in (26,63,80,153):label('DEATH CALLING')
   if wi==50:label('LUNCH BREAK')
   if wi==108:label('<Steve> Thanks!')
   if wi==143:label('SAVED!', '#77ff94')
   if wi==170 and phase>.12:
    bubbles=max(0,int(8*(.85-phase)))
    for jx in range(bubbles):
     x=360+(jx-2)*50
     cv2.circle(im,(x,235),17,(192,84,19),-1)
     cv2.circle(im,(x,235),14,(253,224,129),3)
     cv2.circle(im,(x-4,231),4,(255,255,255),-1)
   if t<=end+.15:
    line=groups[idx]; active=max(0,sum(x[0]<=t+.025 for x in line)-1); dt=max(0,t-line[active][0]); bounce=round(14*math.sin(min(1,dt/.16)*math.pi))
    gfx.paste_center(im,gfx.render_line(tuple(x[2] for x in line),active,5.0,'#ffe455',bounce),960)
   if wi==170 and phase>.92:
    label('CALLING GARY...')
   if f==needed//2:
    tile=Image.fromarray(cv2.resize(im,(144,256))[:,:,::-1]); x=(j%6)*144; y=(j//6)*256; grid.paste(tile,(x,y)); draw.rectangle((x,y,x+144,y+18),fill='black'); draw.text((x+3,y+2),f'{j+1:02} {name[6:]}',fill='white')
   if f==0 or f==needed-1:
    cv2.imwrite(f'result/cut{j:02}-{f==0}.jpg',cv2.resize(im,(180,320)))
   enc.stdin.write(im.tobytes())
  cap.release(); shot_data.append({'shot':name,'start':t0,'end':t1,'source':clips[name]})
 enc.stdin.close(); assert enc.wait()==0
 grid.save('result/SparkleDepartment-review.jpg',quality=92)
 Path('result/cameras.json').write_text(json.dumps(shot_data,indent=2))
 with open('result/SparkleDepartment.srt','w') as srt:
  for i,line in enumerate(groups):
   stop=groups[i+1][0][0] if i+1<len(groups) else end
   srt.write(f'{i+1}\n{stamp(line[0][0])} --> {stamp(stop)}\n{" ".join(x[2] for x in line)}\n\n')
if __name__=='__main__':main()
