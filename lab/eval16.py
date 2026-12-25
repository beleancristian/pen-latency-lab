from parts16 import *
for k in ['T16','T']:
 raw=np.loadtxt('probe_'+k+'.csv',delimiter=',')
 f=np.loadtxt('filtered_'+k+'.csv',delimiter=',')
 assert len(raw)==len(f)
 for i,t,z,r in (parts() if k=='T16' else lines('T')):
  if rms(z)>1:continue
  ix=np.searchsorted(raw[:,1],r[:,1]);u=f[ix];scale=[.125,unit]
  print(k,i,round(np.linalg.norm(z[-1]-z[0])/t[-1]),np.round([rms(z),rms(u[:,:2]*scale),rms(u[:,2:4]*scale),np.mean(u[:,4])],3))
