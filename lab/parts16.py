from lines16 import *
def parts():
 for i,t,z,r in strokes('T16'):
  q=z-z.mean(0);v=np.linalg.svd(q,full_matrices=False)[2][0]
  y=q@v
  starts=[0];sign=0;ext=0
  for j in range(len(t)):
   if not sign:
    if abs(y[j]-y[0])>12:sign=np.sign(y[j]-y[0]);ext=j
   elif sign*(y[j]-y[ext])>0:ext=j
   elif sign*(y[j]-y[ext])< -12:
    starts.append(ext);sign=-sign;ext=j
  starts.append(len(t))
  for j,(a,b) in enumerate(zip(starts,starts[1:])):
   if b-a>15 and np.linalg.norm(z[b-1]-z[a])>35:yield str(i)+'.'+str(j),t[a:b]-t[a],z[a:b],r[a:b]
if __name__=='__main__':
 for i,t,z,r in parts():
  print(i,round(t[-1],1),z[0].round(1),z[-1].round(1),'speed',round(np.linalg.norm(z[-1]-z[0])/t[-1]),'before, old',round(rms(z),3),round(rms(correct(z)),3))
