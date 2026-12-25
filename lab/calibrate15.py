from fit15 import *
unit=25.4/204.087
def split(z):
 q=z-z.mean(0);_,_,basis=np.linalg.svd(q,full_matrices=False)
 dx=basis[0]*np.sign(basis[0,0]);dy=np.array([-dx[1],dx[0]])
 t=q@dx;v=q@dy
 keep=(t>t.min()+4)&(t<t.max()-4)
 t=t[keep];v=v[keep];A=np.column_stack([np.ones(len(t)),t,t**2])
 def dt(m):return m-A@np.linalg.lstsq(A,m,rcond=None)[0]
 return z[keep],dt(v),dt,dy
def design(z,period):
 c,v,dt,dy=split(z);phase=c[:,1]/unit*2*np.pi/period
 return dt(np.column_stack([np.sin(phase),np.cos(phase)]))*dy[1],v
def train(zs,period):
 A,v=[np.concatenate(col) for col in zip(*[design(z,period) for z in zs])]
 b=np.linalg.lstsq(A,v,rcond=None)[0]
 return np.std(v-A@b),period,b
trainset=[(i,z) for i,t,z,r in strokes('T') if i in (2,4,5,6,7)]
err,w,coef=min(train([z for i,z in trainset],w) for w in np.arange(45,47,.005))
def correct(z):
 p=z[:,1]/unit*2*np.pi/w
 zz=z.copy();zz[:,1]-=np.column_stack([np.sin(p),np.cos(p)])@coef;return zz
if __name__=='__main__':
 print('period, coef',w,coef)
 for i,t,z,r in strokes('T'):
  if len(z)<50 or np.linalg.norm(z[-1]-z[0])<35: continue
  _,v,_,_=split(z);_,u,_,_=split(correct(z))
  print(i,round(t[-1],1),np.round(z[-1]-z[0],2),'before/after',np.round([np.std(v),np.std(u)],3))
