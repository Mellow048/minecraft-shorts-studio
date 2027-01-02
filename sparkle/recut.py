from pathlib import Path
import re
p=Path('sparkle/edit_story.py')
s=p.read_text()
s=s[:s.index('SHOTS=')]+"""SHOTS=[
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
"""+s[s.index('def stamp'):]
s=s.replace('duration=end+2.5','duration=end+1.75').replace('round((t1-t0)*FPS)','round(t1*FPS)-round(t0*FPS)')
s=s.replace("   if name=='spark_reveal' and f==8:","""   phase=f/max(1,needed-1)
   if wi==11:
    im=cv2.resize(im[101:1181,56:664],(720,1280))
   if wi==6 and phase>.53:
    im=cv2.convertScaleAbs(im,alpha=1.06,beta=4)
   if name=='bagHere' and wi==11 and f==needed//2:""")
s=s.replace("('WHO','DOES','THIS?')","('WHO','IS','GARY?')")
i=s.index("   if name in ('spark_call'")
j=s.index('   if t<=end+.15:',i)
s=s[:i]+"""   def label(words,color='#ffe455'):
    gfx.paste_center(im,gfx.render_line(tuple(words.split()),0,4.0,color,0),186)
   if wi==11:label('PAUSED')
   if wi==16:label('GARY')
   if wi==22:label('DEATH')
   if wi in (26,63,80,153):label('DEATH CALLING')
   if wi==50:label('LUNCH BREAK')
   if wi==108:label('<Steve> Thanks!')
   if wi==143:label('SAVED!', '#77ff94')
   if wi==170 and phase>.2:
    bubbles=max(0,int(8*(.85-phase)))
    for jx in range(bubbles):
     x=360+(jx-2)*50
     cv2.circle(im,(x,235),17,(192,84,19),-1)
     cv2.circle(im,(x,235),14,(253,224,129),3)
     cv2.circle(im,(x-4,231),4,(255,255,255),-1)
"""+s[j:]
s=s.replace('   enc.stdin.write(im.tobytes()); last=im','   enc.stdin.write(im.tobytes())')
s=s.replace('   enc.stdin.write(im.tobytes())',"""   if f==0 or f==needed-1:
    cv2.imwrite(f'result/cut{j:02}-{f==0}.jpg',cv2.resize(im,(180,320)))
   enc.stdin.write(im.tobytes())""")
s=s.replace("   pos=min(count-1,round(f*max(1,count-2)/max(1,needed-1)))","""   first,limit={11:(.18,.86),38:(.31,.92),42:(.08,.66),45:(.02,.82),73:(.32,.97),143:(.06,.68),170:(.12,.93)}.get(wi,(0.,1.))
   pos=min(count-1,round((first+(limit-first)*f/max(1,needed-1))*(count-2)))""")
p.write_text(s)
p=Path('sparkle/mix_story.py')
s=p.read_text().replace('+2.5;', '+1.75;')
a=s.index(' cues=');b=s.index(' cache=',a)
s=s[:a]+""" cues=[(5,'random/pop'),(11,'random/click'),(24,'random/click'),(26,'random/orb'),(28,'mob/endermen/portal'),(45,'random/pop'),(63,'random/orb'),(68,'random/fizz'),(71,'mob/endermen/portal'),(74,'random/pop'),(80,'random/orb'),(84,'random/fizz'),(90,'random/orb'),(94,'random/pop'),(105,'random/pop'),(110,'random/orb'),(117,'random/fizz'),(128,'random/pop'),(137,'liquid/splash'),(142,'random/splash'),(153,'random/orb'),(171,'random/pop')]
 music_stop=int(times[165]*SR)
 out[music_stop:]*=0.06
 for mark in (26,63,80,153):
  for offset,pitch in [(0,880),(.12,1160),(.24,880)]:
   a=round((times[mark]+offset)*SR)
   x=np.arange(round(.098*SR))/SR
   tone=.093*np.sin(2*np.pi*pitch*x)*np.sin(np.pi*x/.098)
   out[a:a+len(x)]+=tone[:,None]
"""+s[b:]
s=s.replace("'liquid/splash'","'random/splash'")
p.write_text(s)
p=Path('.github/workflows/post_b_v3.yml')
s=p.read_text().replace("keys=['random/pop','random/orb','mob/endermen/portal','random/bow','random/bowhit1']","keys=['random/pop','random/orb','mob/endermen/portal','random/click','random/fizz','random/splash']").replace('cp plans/spark_*.json','cp plans/dust_*.json')
p.write_text(s)
