import numpy as np
x=np.loadtxt('comparison20.csv',delimiter=',')
threshold=int(open('split20.txt').read())
x=x[x[:,0]>=threshold];x[:,1]=np.floor(x[:,1]*1000)
def at(ms):
 out=np.zeros_like(x[:,2:4])
 for n in np.unique(x[:,0]):
  ix=x[:,0]==n;t=x[ix,1]
  out[ix]=np.stack([np.interp(t+ms,t,b) for b in x[ix,2:4].T],1)
 return out
p=x[:,4:].reshape(-1,4,2)
w=x[:,2:4]
f=at(16)
err=np.linalg.norm(p-f[:,None],axis=2)
dist=np.linalg.norm(p-w[:,None],axis=2)
path=np.full(err.shape,999.)
for i in range(24):
 a=at(i);v=at(i+1)-a;delta=p-a[:,None]
 r=np.clip((delta*v[:,None]).sum(2)/np.maximum(.00001,(v*v).sum(1))[:,None],0,1)
 path=np.minimum(path,np.linalg.norm(delta-v[:,None]*r[:,:,None],axis=2))
for mask in [np.ones(len(x),bool),np.linalg.norm(f-w,axis=1)>2]:
 print(len(x[mask]),'events',len(np.unique(x[mask,0])),'strokes')
 for label,m in [('error',err),('lateral',path),('length',dist)]:
  print(label,np.round(np.percentile(m[mask],[50,95],axis=0),2))
