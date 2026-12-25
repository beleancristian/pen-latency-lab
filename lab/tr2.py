import numpy as np,cv2 as c
c.setNumThreads(1)
for k,a in [('S',1410),('T',3310)]:
 r=np.load(k+'track.npy');g=np.load(k+'g.npy',mmap_mode='r')
 if k=='S':
  for i,im in enumerate(g):
   m=c.findNonZero(c.erode((im[:,115:625]<90).astype('uint8'),np.ones((6,6),'uint8')))
   if m is None:continue
   x,y=m.reshape(-1,2).T;x+=115;j=np.argmin(y+.35*x);r[i]=x[j]-3,y[j]-3
  np.save('S2',r)
 for i,(x,y) in enumerate(r):
  if i%30 or x<120 or x>590 or y<25 or i<10:continue
  t=g[i-8:i+31,y-13:y+14,x-1:x+2].mean(2)
  print(a+i,x,y,','.join(str(round(x)) for x in t.min(1)[::2]),'dy',t[-1].argmin()-13)
