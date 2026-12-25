from analyze_probe import *
from calibrate15 import split,correct,unit
def lines(k='T16'):
 for i,t,z,r in strokes(k):
  if np.linalg.norm(z[-1]-z[0])>40:yield i,t,z,r
def rms(z):return np.std(split(z)[1])
if __name__=='__main__':
 for i,t,z,r in lines():
  print(i,len(t),round(t[-1],1),z[0].round(1),z[-1].round(1),'speed',round(np.linalg.norm(z[-1]-z[0])/t[-1]),'before, old',round(rms(z),3),round(rms(correct(z)),3))
