exec(open('compare_replay18.py').read().split('for group')[0])
for group in [[8],[2,4,5,6,7],[10,11,12]]:
 out=[]
 for i in group:
  a=z[z[:,0]==i];t=(a[:,1]-a[0,1])*1000
  def pos(d):return np.array([np.interp(t+d,t,b) for b in a[:,2:4].T]).T
  w=pos(0); p=a[:,4:].reshape(-1,2,2)-w[:,None];f=pos(16)-w;L=np.linalg.norm(f,axis=1)
  valid=(t>40)&(t<t[-1]-40)&(L>2)
  u=f/np.maximum(L[:,None],.01)
  l=np.linalg.norm(p,axis=2)
  # modestly scale only with directional agreement and sustained travel
  mag=np.minimum(np.maximum(0,l[:,0]-l[:,1])*.7,np.minimum(l[:,1]*.32,26-l[:,1]))
  ok=(l[:,1]>3)&(np.sum(p[:,0]*p[:,1],axis=1)>.96*l[:,0]*l[:,1])
  q=p[:,1]*(1+np.where(ok,mag/np.maximum(.01,l[:,1]),0))[:,None]
  p=np.concatenate([p,q[:,None]],axis=1)
  forward=(p*u[:,None]).sum(2)
  err=np.full(forward.shape,999.)
  for j in range(0,25):
   v=pos(j)-w;d=pos(j+1)-pos(j);h=p-v[:,None]
   r=np.clip((h*d[:,None]).sum(2)/np.maximum(.00001,(d*d).sum(1))[:,None],0,1)
   err=np.minimum(err,np.linalg.norm(h-d[:,None]*r[:,:,None],axis=2))
  out.append(np.column_stack([forward,err,np.linalg.norm(p-f[:,None],axis=2)])[valid])
 b=np.vstack(out)
 print(group,len(b),'med',np.round(np.median(b,axis=0),2),'95',np.round(np.percentile(b,95,axis=0),2))
