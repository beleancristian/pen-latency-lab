import numpy as np
z=np.loadtxt('comparison18.csv',delimiter=',')
for group in [[8],[2,4,5,6,7],[10,11,12]]:
 out=[]
 for i in group:
  a=z[z[:,0]==i];t=(a[:,1]-a[0,1])*1000
  def pos(d):return np.array([np.interp(t+d,t,b) for b in a[:,2:4].T]).T
  w=pos(0); p=a[:,4:].reshape(-1,2,2)-w[:,None];f=pos(16)-w;L=np.linalg.norm(f,axis=1)
  valid=(t>40)&(t<t[-1]-40)&(L>2)
  u=f/np.maximum(L[:,None],.01)
  forward=(p*u[:,None]).sum(2)
  side=np.abs(p[:,:,0]*u[:,1,None]-p[:,:,1]*u[:,0,None])
  out.append(np.column_stack([L,forward,side,np.linalg.norm(p-f[:,None],axis=2),np.linalg.norm(p,axis=2)])[valid])
 b=np.vstack(out)
 print(group,len(b),'med',np.round(np.median(b,axis=0),2),'95',np.round(np.percentile(b,95,axis=0),2),'cap',np.mean(b[:,-1]>=29.9))
