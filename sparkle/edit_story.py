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
SHOTS=[(0,'spark_die'),(6,'spark_reveal'),(12,'spark_pouch'),(18,'spark_death'),(21,'spark_die'),(24,'spark_call'),(27,'spark_tp'),(31,'spark_sprinkle'),(34,'spark_reveal'),(38,'repeat1'),(48,'repeat2'),(56,'repeat3'),(60,'spark_pouch'),(63,'notice'),(69,'notice'),(72,'shoot_ret'),(78,'shoot_ret'),(84,'spark_phone'),(92,'empty'),(97,'spark_call'),(100,'empty'),(106,'spark_death'),(110,'spark_death'),(114,'return'),(120,'construct_ret'),(127,'construct_ret'),(132,'fall_ret'),(135,'blizzard'),(140,'spark_call'),(142,'spark_death'),(149,'return_ret'),(157,'spark_phone')]


def stamp(t):
 n=round(t*1000); return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
def main():
 Path('result').mkdir(exist_ok=True)
 words=json.loads(Path('voice/short.json').read_text())
 expected=Path('sparkle/script.txt').read_text().split()
 normalize=lambda x: ''.join(c.lower() for c in html.unescape(x) if c.isalnum() or c=="'")
 assert [normalize(w['text']) for w in words]==[normalize(w) for w in expected], 'Voice/script mismatch: inspect word timings before editing.'
 marks=[w['offset']/1e7 for w in words]; end=(words[-1]['offset']+words[-1]['duration'])/1e7; duration=end+2.5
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
  needed=round((t1-t0)*FPS)
  if j==0: cap.set(cv2.CAP_PROP_POS_FRAMES,0)
  last=None; read=-1
  for f in range(needed):
   pos=min(count-1,round(f*max(1,count-2)/max(1,needed-1)))
   while read<pos:
    ok,im=cap.read(); assert ok,(name,f)
    last=im; read+=1
   im=last.copy()
   t=t0+f/FPS
   if name=='spark_reveal' and f==8:
    cover=im.copy(); gfx.paste_center(cover,gfx.render_line(('WHO','DOES','THIS?'),1,5.0,'#ffe455',0),180); cv2.imwrite('result/SparkleDepartment-cover.jpg',cover)
   while idx+1<len(groups) and t>=groups[idx+1][0][0]-.03: idx+=1
   if name in ('spark_call',):
    gfx.paste_center(im,gfx.render_line(('INCOMING','CALL'),0,3.8,'#ffe455',0),170)
   if name=='empty':
    gfx.paste_center(im,gfx.render_line(('EMPTY!',),0,4.0,'#ff6666',0),170)
   if wi==69:
    gfx.paste_center(im,gfx.render_line(('LAVA.','PLEASE','STOP.'),1,3.8,'#ffe455',0),185)
   if wi==110:
    gfx.paste_center(im,gfx.render_line(('47','DEATHS'),0,4.2,'#ff6666',0),180)
   if wi==157:
    gfx.paste_center(im,gfx.render_line(('ON','HOLD'),1,4.0,'#ffe455',0),180)
   if t<=end+.15:
    line=groups[idx]; active=max(0,sum(x[0]<=t+.025 for x in line)-1); dt=max(0,t-line[active][0]); bounce=round(14*math.sin(min(1,dt/.16)*math.pi))
    gfx.paste_center(im,gfx.render_line(tuple(x[2] for x in line),active,5.0,'#ffe455',bounce),960)
   if f==needed//2:
    tile=Image.fromarray(cv2.resize(im,(144,256))[:,:,::-1]); x=(j%6)*144; y=(j//6)*256; grid.paste(tile,(x,y)); draw.rectangle((x,y,x+144,y+18),fill='black'); draw.text((x+3,y+2),f'{j+1:02} {name[6:]}',fill='white')
   enc.stdin.write(im.tobytes()); last=im
  cap.release(); shot_data.append({'shot':name,'start':t0,'end':t1,'source':clips[name]})
 enc.stdin.close(); assert enc.wait()==0
 grid.save('result/SparkleDepartment-review.jpg',quality=92)
 Path('result/cameras.json').write_text(json.dumps(shot_data,indent=2))
 with open('result/SparkleDepartment.srt','w') as srt:
  for i,line in enumerate(groups):
   stop=groups[i+1][0][0] if i+1<len(groups) else end
   srt.write(f'{i+1}\n{stamp(line[0][0])} --> {stamp(stop)}\n{" ".join(x[2] for x in line)}\n\n')
if __name__=='__main__':main()
