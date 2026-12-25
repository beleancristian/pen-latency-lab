from clips import *
def track(k,a,b):
 out=[];imgs=[]
 for f,im in frames(k,a,b):
  g=c.cvtColor(im[650:1220],c.COLOR_BGR2GRAY);imgs.append(g)
  mask=c.erode((g[:,60:663]<90).astype('uint8'),np.ones((5,5),'uint8'))
  m=c.findNonZero(mask)
  if m is None:out.append((-1,-1));continue
  x,y=m.reshape(-1,2).T;x+=60
  j=np.argmin(y+.35*x)
  out.append((x[j]-2,y[j]-2))
 np.save(k+'track',out)
 np.save(k+'g',imgs)
for k,a,b in [('S',1410,2020),('T',3310,4650)]:
 track(k,a,b)
 r=np.load(k+'track.npy')
 print(k,[(i+a,*[int(t) for t in r[i]]) for i in range(0,len(r),30)])
