from parts16 import *
from calibrate15 import design,w
def assess(z,t):
 A,v=design(z,w)
 b=np.linalg.lstsq(A,v,rcond=None)[0]
 speed=np.linalg.norm(z[-1]-z[0])/t[-1]
 print(round(speed),round((z[-1]-z[0])[1]/t[-1]),np.round([np.std(v),rms(correct(z)),*b],3))
for i,t,z,r in parts():
 if not i.startswith(('1.','2.')):
  print(i,z[0].round(1),z[-1].round(1),end=' ');assess(z,t)
