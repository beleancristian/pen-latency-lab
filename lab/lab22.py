import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np,itertools,csv,json
from pathlib import Path
d=np.loadtxt('features20.csv',delimiter=',')
id=d[:,0].astype(int);t=d[:,1];pos=d[:,2:4];X=d[:,10:];use=d[:,6]>0
norm=lambda a:np.sqrt((a*a).sum(-1))
dot=lambda a,b:(a*b).sum(-1)
u=d[:,7:9];v=np.column_stack([-u[:,1],u[:,0]])
scale=d[:,9];speed=X[:,1].copy()
for j in np.flatnonzero(speed==3):
 b=j
 while b>0 and id[b-1]==id[j] and t[j]-t[b]<10:b-=1
 speed[j]=norm(pos[j]-pos[b])/max(t[j]-t[b],1)
train=id<63; test=~train
future=np.empty((len(d),26,2));left=np.zeros(len(d));age=left.copy()
for n in np.unique(id):
 m=id==n;ts=t[m];left[m]=ts[-1]-ts;age[m]=ts-ts[0]
 for j in range(2):future[m,:,j]=np.interp(ts[:,None]+np.arange(26),ts,pos[m,j])-pos[m,j,None]
horizons=[10,12,14,16,18,20]
goal=future[:,horizons,:]
Y=np.stack([dot(goal,u[:,None]),dot(goal,v[:,None])],2).reshape(len(d),-1)/np.maximum(.1,scale[:,None])
weights=np.minimum(1,180/np.maximum(1,np.bincount(id[use],minlength=92)[id]))
families=[0,24,48]
def fit(k,m):
 rng=np.random.default_rng(42+k)
 x=X[m];y=Y[m];w=weights[m,None]
 if not k:return [np.linalg.solve(x.T@(x*w)+np.eye(x.shape[1]),x.T@(y*w))]
 mu=x.mean(0);sd=np.maximum(x.std(0),.12)
 x=np.clip((x-mu)/sd,-4,4);y=y/10
 a=rng.normal(size=(28,k))*.13;b=np.zeros(k);c=rng.normal(size=(k,12))*.07;e=np.zeros(12)
 params=[a,b,c,e];M=[0]*4;V=[0]*4;step=0
 for epoch in range(32):
  idx=rng.permutation(len(x))
  for start in range(0,len(x),160):
   j=idx[start:start+160];z=x[j];h=np.tanh(z@a+b);err=h@c+e-y[j]
   dy=w[j]*np.clip(err,-.45,.45)/len(j)
   dh=(dy@c.T)*(1-h*h)
   grads=[z.T@dh+.0007*a,dh.sum(0),h.T@dy+.0007*c,dy.sum(0)]
   step+=1
   for i,g in enumerate(grads):
    M[i]=.9*M[i]+.1*g;V[i]=.999*V[i]+.001*g*g
    params[i]-=(.004 if epoch<24 else .001)*(M[i]/(1-.9**step))/(np.sqrt(V[i]/(1-.999**step))+1.e-8)
 return [mu,sd,a,b,c*10,e*10]
def apply(params,x):
 if len(params)==1:return x@params[0]
 mu,sd,a,b,c,e=params
 return np.tanh(np.clip((x-mu)/sd,-4,4)@a+b)@c+e
def variant(pred,h,side,brake,cap):
 f,l=(pred[:,2*horizons.index(h):2*horizons.index(h)+2]*scale[:,None]).T
 valid=(dot(pos-np.roll(pos,1,axis=0),u)>=-.25)&(f>=.5)
 f=np.clip(f,0,speed*(h+3))
 l=np.clip(l,-.55*f,.55*f)*side
 if brake:
  factor=np.clip((X[:,5]-.04)*2.1,0,1)
  f=f*factor;l=l*factor
 delta=u*f[:,None]+v*l[:,None]
 delta*=np.minimum(1,cap/np.maximum(.001,norm(delta)))[:,None]
 delta[~valid|(norm(delta)<1)]=0
 delta[~use]=(d[~use,4:6]-pos[~use])
 return delta
class Judge:
 def __init__(self,m):
  self.m=m
  self.goal=future[m,16]
  self.a=future[m,:25:2];self.b=np.diff(self.a,axis=1);self.a=self.a[:,:-1]
  self.den=np.maximum(.00001,dot(self.b,self.b))
  self.stop=(left[m]<=12)&(age[m]>=16)
  self.same=(np.diff(id[m])==0)&(np.diff(t[m])<12)
 def evaluate(self,delta):
  p=delta[self.m];dist=norm(p-self.goal)
  z=p[:,None]-self.a
  frac=np.clip(dot(z,self.b)/self.den,0,1)
  dev=norm(z-self.b*frac[:,:,None]).min(1)
  jump=norm(np.diff(p,axis=0))[self.same]
  return np.array([dist.mean(),np.median(dist),np.percentile(dist,95),np.percentile(dev,95),np.mean(dist[self.stop]),np.percentile(jump,95),np.median(norm(p))])
def run():
 grid=list(itertools.product(families,horizons,[.5,.8,1.],[0,1],[18,26]))
 oof={}
 for k in families:
  pred=np.zeros_like(Y)
  for fold in range(5):
   val=(id%5==fold)&train
   pred[val]=apply(fit(k,train&~val&use),X[val])
  oof[k]=pred
  print('trained',k,flush=True)
 judge=Judge(train)
 ref=judge.evaluate(variant(oof[0],16,1.,0,26))
 def score(r):return float((r[:6]/ref[:6])@np.array([.30,.15,.10,.20,.15,.10]))
 rows=[]
 for args in grid:
  k,*a=args
  r=judge.evaluate(variant(oof[k],*a));rows.append((score(r),args,r))
 rows.sort(key=lambda z:z[0])
 with open('lab22.csv','w',newline='') as fp:
  w=csv.writer(fp);w.writerow(['score','hidden','ms','lateral','brake','limit','mean16','median16','p95_16','p95_path','stop','changes95','lead'])
  for loss,args,r in rows:w.writerow([loss,*args,*r])
 print('cv baseline',ref.round(3))
 for fam in families:
  loss,args,r=next(i for i in rows if i[1][0]==fam);print(round(loss,4),args,r.round(3))
 _,args,_=rows[0];k,*a=args
 params=fit(k,train&use);out=variant(apply(params,X),*a)
 baseline=np.loadtxt('comparison20.csv',delimiter=',')[:,8:10]-pos
 check=variant(apply(fit(0,train&use),X),16,1.,0,26)
 print('baseline error',norm(check-baseline).max())
 assert norm(check-baseline).max()<.01
 np.savetxt('gold22.csv',pos+out,delimiter=',')
 reports={}
 for name,m in [('all',test),('row1',test&(id<76)),('row2',id>=76)]:
  j=Judge(m);base=j.evaluate(baseline);best=j.evaluate(out)
  print(name,'2.1',base.round(3),'new',best.round(3),'score',score(best)/score(base))
  reports[name]=[base.tolist(),best.tolist()]
 np.savez('params22.npz',*params)
 Path('metrics22.json').write_text(json.dumps(dict(choice=args,results=reports),indent=2))
if __name__=='__main__':run()
