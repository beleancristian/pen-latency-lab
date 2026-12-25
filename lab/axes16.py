from parts16 import *
def both(z,P):
 c,v,dt,dy=split(z);phase=c/np.array([.125,unit])*2*np.pi/[P,46.]
 A=dt(np.column_stack([np.sin(phase[:,0]),np.cos(phase[:,0]),np.sin(phase[:,1]),np.cos(phase[:,1])]))*np.repeat(dy,2)
 return A,v
if __name__=='__main__':
 for i,t,z,r in parts():
  if i[0] in '12':continue
  def fit(p):
   A,v=both(z,p);b=np.linalg.lstsq(A,v,rcond=None)[0];return np.std(v-A@b),p,b
  s,p,b=min(fit(p) for p in np.arange(30,65,.2))
  print(i,round(np.linalg.norm(z[-1]-z[0])/t[-1]),np.round([rms(z),p,s,*b],3))
