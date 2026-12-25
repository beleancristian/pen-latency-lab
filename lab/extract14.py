from clips14 import *
import subprocess as sp
c.setNumThreads(1)
for k,name in zip('ST',['Samsung14','Teclast14']):
 path='videos/'+name+'.mp4'
 pts=sorted(float(i.split(',')[0]) for i in sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time','-of','csv=p=0',path]).decode().splitlines() if i.strip())
 audio=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',path,'-vn','-ac','1','-ar','48000','-f','f32le','-']),np.float32)
 print(name,len(pts),np.std(audio),np.max(abs(audio)))
 d=[]
 for i,im in frames(k,0,len(pts)):
  y=500 if k=='S' else 610
  g=im[y:y+300,:,1].copy()
  reg=c.erode((g[:,185:500]<92).astype('uint8'),np.ones((7,7),'uint8'))
  m=c.findNonZero(reg)
  if m is None:d.append([pts[i],0,0,0,0,0]);continue
  x0,y0=m.reshape(-1,2).T;x=int(x0.min());yy=np.mean(y0[x0==x])
  q=g[:,x+14:x+24].mean(1);b=np.where((q<96)&(abs(np.arange(len(q))-yy)<42))[0]
  sy=np.mean(b) if len(b) else yy
  r=round(sy);z=g[max(0,r-10):r+10,100:170]
  d.append([pts[i],x+182,yy+y,sy+y,np.median(z),np.percentile(z,10)])
 np.savez(name+'.npz',d=d,audio=audio)
