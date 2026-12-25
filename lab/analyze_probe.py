import numpy as np,sys
def strokes(k):
 try:d=np.loadtxt('probe_'+k+'.csv',delimiter=',',ndmin=2)
 except: return
 if not len(d):return
 scale=np.array([13536/1200*225.777,22560/2000*224.778] if k=='S' else [10*203.2,10*204.087])/25.4
 for num in np.unique(d[:,0]):
  r=d[d[:,0]==num];t=r[:,1]-r[0,1];xy=r[:,2:4]/scale
  if len(t)<3:continue
  yield int(num),t,xy,r
def calc(k):
 for num,t,z,r in strokes(k):
  q=z-z.mean(0);_,_,basis=np.linalg.svd(q,full_matrices=False)
  x,y=(q@basis.T).T
  if x[-1]<x[0]:x=-x
  L=np.ptp(x);dt=np.diff(t)*1e3
  dp=np.linalg.norm(np.diff(z,axis=0),axis=1)
  mid=(t>.25)&(t<t[-1]-.25)
  changes=dp>0
  print(k,num,len(t),'sec %.2f L%.2f x%.2f rate %.1f move %.1f maxdt %.1f stationary %.1f%%'%(t[-1],L,np.ptp(y),(len(t)-1)/t[-1],sum(changes)/t[-1],max(dt),100*np.mean(dp==0)), 'pressure',np.percentile(r[:,4],[5,50,95]).astype(int),'tilt',np.ptp(r[:,5:],axis=0),'grid',np.gcd.reduce(np.abs(np.diff(r[:,2:4].astype(int),axis=0)),axis=0))
  if L<6 and mid.any():
   print('  hold',np.percentile(np.linalg.norm(z[mid]-np.median(z[mid],0),axis=1),[50,95,100]))
  if L>30 and np.ptp(y)<10:
   ix=np.argsort(x);xx,idx=np.unique(x[ix],return_index=True);u=np.arange(xx.min()+3,xx.max()-3,.1);v=np.interp(u,xx,y[ix][idx])
   print('  line RMS',round(np.std(y),3),'p95 local residual 2,5,10,20mm',end=' ')
   for n in (10,25,50,100):
    resid=v[n:-n]-(v[:-2*n]+v[2*n:])/2
    print(round(np.percentile(abs(resid),95),3),end=' ')
   print('gap>20ms',sum(dt>20))
if __name__=='__main__':
 for k in 'ST':calc(k)
