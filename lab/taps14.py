import numpy as np,csv
def get(k):
 d=np.load(k+'motion.npy');lum=d[:,3];pts=np.load(('Samsung' if k=='S' else 'Teclast')+'14.npz')['d'][:,0]
 v=.6*d[:,6]+.4*d[:,7]
 base=np.percentile(lum[400:],90);black=np.percentile(lum[400:],2)
 b=lum<((base+black)/2)
 rows=[]
 for t in (np.where(np.diff(b.astype(int))==1)[0]+1):
  if t<400:continue
  off=t+np.where(~b[t:])[0][0]
  r=np.arange(t-26,t+1)
  braking=v[r]-(v[r-2]+v[r+2])*.5
  idx=np.where((v[r]-v[r-4]>.92)&(v[r+2]-v[r]<.24)&(braking>.38)&(v[r]-v[r-8]>1.25))[0]
  if not len(idx):continue
  first=idx[0]
  hit=r[first+np.argmax(braking[first:first+3])]
  # first sustained withdrawal after contact
  m=np.arange(hit+5,off+4)
  up=[j for j in m if v[j]-v[j+4]>.95 and v[j]-v[j+7]>1.45 and v[j]-v[j+2]>.22 and max(v[j:j+5])-v[j]<.14]
  if not up:continue
  lift=up[0]
  rows.append([hit,t,lift,off,t-hit,off-lift,round(1000*(pts[t]-pts[hit]),1),round(1000*(pts[off]-pts[lift]),1)])
 return np.array(rows,dtype=float),d,pts
if __name__=='__main__':
 for k in 'ST':
  r,d,pts=get(k)
  print(k,len(r),np.percentile(r[:,4:],[25,50,75],axis=0))
  print(' '.join('%d:%d/%d'%(t,p,q) for h,t,l,o,p,q,*z in r))
  np.savetxt(k+'taps.csv',r,fmt='%g',delimiter=',',header='contact,dark,lift,light,on_frames,off_frames,on_ms,off_ms')
