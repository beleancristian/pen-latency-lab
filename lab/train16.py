from axes16 import *
train=[z for i,t,z,r in parts() if i in ['3.0','4.0']]
def model(zs,p):
 A,v=[np.concatenate(col) for col in zip(*[both(z,p) for z in zs])]
 b=np.linalg.lstsq(A,v,rcond=None)[0];return np.std(v-A@b),p,b
s,p,b=min(model(train,p) for p in np.arange(42,44,.01))
print(p,b)
for i,t,z,r in list(parts())+list(lines('T')):
 A,v=both(z,p)
 if rms(z)>1:continue
 print(i,round(np.linalg.norm(z[-1]-z[0])/t[-1]),np.round([np.std(v),np.std(v-A@b),np.std(v-A@(.75*b))],3))
