import numpy as np
d=np.loadtxt('features20.csv',delimiter=',')
base=np.loadtxt('comparison20.csv',delimiter=',')
exec(open('train20.py').read().split('def at(ms):')[1].split('goal=at')[0].join(['def at(ms):','']))
m=(d[:,6]==1)&(d[:,0]<63);q=d[:,0]>=63
X=d[m,10:];group=d[m,0].astype(int)
w=np.minimum(1,180/np.bincount(group)[group]);W=w[:,None]*X
u=d[:,7:9];v=np.column_stack([-u[:,1],u[:,0]])
pos=d[:,2:4];latest=pos-np.roll(pos,1,axis=0)
norm=lambda a:np.linalg.norm(a,axis=-1)
dot=lambda a,b:(a*b).sum(-1)
def model(ms):
 g=at(ms)-pos
 y=np.column_stack((dot(g,u),dot(g,v)))/np.maximum(.001,d[:,9,None])
 coef=np.linalg.solve(W.T@X+np.eye(X.shape[1]),W.T@y[m])
 a,b=((d[:,10:]@coef)*d[:,9,None]).T
 valid=(dot(latest,u)>=-.25)&(a>=.5)
 a=np.clip(a,0,d[:,11]*(ms+3));b=np.clip(b,-.55*a,.55*a)
 delta=a[:,None]*u+b[:,None]*v
 delta*=np.minimum(1,26/np.maximum(.001,norm(delta)))[:,None]
 delta[(norm(delta)<1)|~valid]=0
 delta[d[:,6]==0]=(base[:,6:8]-pos)[d[:,6]==0]
 return delta
pred={ms:model(ms) for ms in [8,16,24,32]}
print('check',np.max(norm(pred[16][q]-(base[:,8:10]-pos)[q])))
p=pos[q];future=np.array([at(j)[q]-p for j in range(34)])
straight=(d[:,6]==1)&(d[:,11]>.5)&(d[:,35]>.65)&(abs(d[:,24])<.09)&(abs(d[:,20])<.07)&(d[:,23]>.35)
adapt=np.where(straight[:,None],pred[24],pred[16])
for key,z in [('B',base[:,6:8]-pos),*pred.items(),('adaptive',adapt)]:
 z=z[q];h=np.full(len(p),1e5)
 for j in range(33):
  v0=future[j+1]-future[j];d0=z-future[j]
  h=np.minimum(h,norm(d0-v0*np.clip(dot(d0,v0)/np.maximum(.00001,dot(v0,v0)),0,1)[:,None]))
 print(key,'length',round(np.median(norm(z)),2),'lateral95',round(np.percentile(h,95),2),'over4',round(np.mean(h>4)*100,1),'error24',round(np.median(norm(z-future[24])),2))
print(straight[q].sum(),len(p))
