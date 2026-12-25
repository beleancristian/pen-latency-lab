import numpy as np,sys,subprocess as sp
from pathlib import Path
sp.run(['java','-cp','replay20','ro.cristian.ink.Trace20','probe_T20.csv','features20.csv'],check=True)
d=np.loadtxt('features20.csv',delimiter=',')
def at(ms):
 out=np.zeros_like(d[:,2:4])
 for n in np.unique(d[:,0]):
  ix=d[:,0]==n;t=d[ix,1]
  out[ix]=np.stack([np.interp(t+ms,t,x) for x in d[ix,2:4].T],1)
 return out
goal=at(16)-d[:,2:4]
if __name__=='__main__':
 split=int(sys.argv[1])
 m=(d[:,6]==1)&(d[:,0]<split)
 X=d[m,10:];group=d[m,0].astype(int)
 u=d[m,7:9];v=np.column_stack([-u[:,1],u[:,0]])
 Y=np.column_stack([(goal[m]*u).sum(1),(goal[m]*v).sum(1)])/d[m,9,None]
 w=np.minimum(1,180/np.bincount(group)[group])
 def fit(i,reg):
  Z=X[i];W=w[i,None]*Z;return np.linalg.solve(Z.T@W+np.eye(Z.shape[1])*reg,W.T@Y[i])
 def cv(reg):
  est=np.zeros_like(Y)
  for fold in range(5):
   val=(group%5==fold);est[val]=X[val]@fit(~val,reg)
  return np.average(np.linalg.norm(est-Y,axis=1),weights=w)
 loss,reg=min((cv(a),a) for a in [.1,1,3,10,30,100])
 beta=fit(np.ones(len(Y),bool),reg)
 print('train',m.sum(),'reg',reg,'valid',sum(d[:,0]>=split))
 src='package ro.cristian.ink;\nfinal class Weights20 {\n'
 for k,col in zip(['FWD','SIDE'],beta.T):src+=' static final float[] '+k+'={'+','.join('%.9gf'%a for a in col)+'};\n'
 Path('Weights20.java').write_text(src+'}\n')
 Path('split20.txt').write_text(str(split))
