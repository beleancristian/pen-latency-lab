from analyze_probe import *
def line(z):
 q=z-z.mean(0);_,_,basis=np.linalg.svd(q,full_matrices=False)
 dx=basis[0]*np.sign(basis[0,0]);dy=np.array([-dx[1],dx[0]])
 a=q@dx;b=q@dy
 ix=np.argsort(a);u=np.arange(a.min()+4,a.max()-4,.1);v=np.interp(u,a[ix],b[ix])
 coords=z.mean(0)+u[:,None]*dx+v[:,None]*dy
 def detrend(x):
  X=np.column_stack([np.ones(len(u)),u,u**2]);return x-X@np.linalg.lstsq(X,x,rcond=None)[0]
 return coords,detrend(v),detrend
def model(z,axis,w):
 c,v,dt=line(z)
 A=dt(np.column_stack([np.sin(2*np.pi*c[:,axis]/w),np.cos(2*np.pi*c[:,axis]/w)]))
 b=np.linalg.lstsq(A,v,rcond=None)[0]
 return A,v,b
if __name__=='__main__':
 for k in 'ST':
  ss=[z for i,t,z,r in strokes(k) if i in ([2,3,4,5,6] if k=='S' else [2,4,5,6,7])]
  for ax in [0,1]:
   def fit(w):
    rows=[model(z,ax,w) for z in ss];A,v,b=[np.concatenate(col) for col in zip(*rows)]
    coef=np.linalg.lstsq(A,v,rcond=None)[0];r2=1-np.var(v-A@coef)/np.var(v)
    return r2,w,coef
   r2,w,coef=max(fit(w) for w in np.arange(4,13,.05))
   print(k,ax,round(w,3),round(r2,3),'amplitude',round(np.linalg.norm(coef),3))
   for z in ss:
    A,v,b=model(z,ax,w);print(np.round(b,3),round(np.std(v),3),round(np.std(v-A@coef),3))
