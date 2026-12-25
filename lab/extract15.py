import os;os.environ['OPENCV_LOG_LEVEL']='SILENT'
from clips15 import *
import subprocess as sp
c.setNumThreads(1)
def extract(k):
 path='videos/'+('Samsung' if k[0]=='S' else 'Teclast')+'15'+k[1]+'.mp4'
 pts=np.sort([float(i.split(',')[0]) for i in sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time','-of','csv=p=0',path]).decode().splitlines() if i.strip()])
 v=cap(k);v.set(c.CAP_PROP_CONVERT_RGB,0)
 n=len(pts);xy=np.zeros((n,2),int);p=np.zeros((n,37,35,3),np.uint8)
 box=np.ones((7,7),np.uint8)
 for i in range(n):
  ok,g=v.read()
  if not ok:break
  y0={'SA':390,'SB':342,'TA':347,'TB':268}[k] if i<1550 else 340
  x0=80 if k!='SB' else 95
  b=c.erode((g[y0:1120,x0:634]<91).astype('uint8'),box)
  col=b.max(0);j=col.argmax()
  if col[j]:
   yy,xx=np.nonzero(b[:,j:j+6]);x=x0+j-3;y=int(np.median(yy))+y0
   xy[i]=x,y
  inds=np.arange(max(0,i-29),min(i+8,n))
  inds=inds[xy[inds,0]>0]
  if len(inds):
   p[inds,7+i-inds]=g[xy[inds,1,None,None]+np.arange(-17,18)[None,:,None],xy[inds,0,None,None]+np.arange(-1,2)[None,None,:]]
  if xy[i,0]:
   for jj,prev in enumerate(last):p[i,7-len(last)+jj]=prev[y-17:y+18,x-1:x+2]
  last.append(g)
  if len(last)>7:last.pop(0)
 np.savez(k+'15.npz',xy=xy,pts=pts,p=p)
 print(k,i+1,flush=True)
for k in ['SA','SB','TA','TB']:
 last=[];extract(k)
