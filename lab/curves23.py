import numpy as np,csv,itertools,json
from pathlib import Path
from lab22 import pos,id,train,test,d,t,norm,dot,future
def pack(inputs):
 a,b,c,e=inputs.transpose(1,0,2)
 return b,c,knot(a,b,c),knot(b,c,e)
def knot(a,b,c):
 r=b-a;s=c-b;l=norm(r);m=norm(s);lo=np.minimum(l,m);hi=np.maximum(l,m)
 r=r/np.maximum(.00001,l[:,None]);s=s/np.maximum(.00001,m[:,None])
 cos=dot(r,s);tangent=(r+s)*.5
 return tangent,cos,lo,hi,r,s,l,m
def end(b,q,kind,gain,soft,corner,start):
 tan,cos,lo,hi,r,s,l,m=q
 safe=np.clip((cos-corner)/.32,0,1)*np.clip((lo-.22)/.8,0,1)*np.clip((25-hi)/10,0,1)
 chord=s if start else r
 if kind==0:return b,chord
 if kind==1:v=tan
 elif kind==2:
  w=(np.sqrt(l)/np.maximum(.001,np.sqrt(l)+np.sqrt(m)))[:,None]
  v=r*(1-w)+s*w
 else:v=tan/np.maximum(.01,norm(tan)[:,None])
 diff=(s-r)*(.5*lo*soft*safe*np.clip((10-hi)/6,0,1))[:,None]
 diff*=np.minimum(1,.6/np.maximum(.001,norm(diff)))[:,None]
 return b+diff,chord+(v*gain-chord)*safe[:,None]
def curve(data,opt):
 b,c,h,k=data
 p,u=end(b,h,*opt,True);q,v=end(c,k,*opt,False)
 l=norm(q-p)[:,None]
 return np.stack([p,p+u*l/3,q-v*l/3,q],1)
def samples(cp,t):
 z=np.array(t)[None,:,None];p,a,b,q=[x[:,None] for x in cp.transpose(1,0,2)]
 return (1-z)**3*p+3*z*(1-z)**2*a+3*z**2*(1-z)*b+z**3*q
def generate(seed):
 rng=np.random.default_rng(seed);inp=[];truth=[];corn=[]
 for radius,shape,n in itertools.product([5,8,12,16,24,36],[.55,1],[9,13,19,27]):
  for noise in [0,.28]:
   phi=rng.uniform(0,6.28);r=np.array([radius,shape*radius])
   ts=np.arange(n)*2*np.pi/n+phi
   fn=lambda a:np.stack([np.cos(a),np.sin(a)],-1)*r
   dots=fn(ts)+rng.normal(0,noise,(n,2))
   inp.append(np.stack([np.roll(dots,j,axis=0) for j in [1,0,-1,-2]],1))
   truth.append(fn(ts[:,None]+np.arange(9)[None,:]*np.pi/(4*n)))
 for angle in [65,75,90,120,145]:
  for l,m in itertools.product([1.5,4,9],[2,5,12]):
   v=np.array([np.cos(np.deg2rad(angle)),np.sin(np.deg2rad(angle))])*m
   corn.extend([[[-2*l,0],[-l,0],[0,0],v],[[-l,0],[0,0],v,2*v]])
 return pack(np.vstack(inp)),np.vstack(truth),pack(np.array(corn))
def real(mask):
 idx=np.where(mask&(np.roll(id,3)==id)&(np.roll(id,-3)==id))[0]
 pts=pos[idx[:,None]+np.array([-3,-1,1,3])]
 speed=norm(pts[:,1]-pts[:,2])
 ok=(speed>2)&(speed<22)&(t[idx+1]-t[idx-1]<19)
 pts=pts[ok];idx=idx[ok]
 return pack(pts),pos[idx]
def score(fix,opt):
 circ,truth,corn,data,actual=fix
 s=samples(curve(circ,opt),np.arange(9)/8)
 radial=norm(s-truth)
 err=norm(samples(curve(data,opt),np.arange(17)/16)-actual[:,None]).min(1)
 corner=norm(samples(curve(corn,opt),np.arange(9)/8)-samples(curve(corn,(0,1,0,0)),np.arange(9)/8))
 return np.array([radial.mean(),np.percentile(radial,95),err.mean(),np.percentile(err,95),corner.max()])
if __name__=='__main__':
 fix=(*generate(22),*real(train));other=(*generate(23),*real(test))
 base=(0,1,0,0);ref=score(fix,base);rows=[]
 for opt in [base]+list(itertools.product([1,2,3],[.75,1,1.15,1.3],[0,.12,.25,.45],[.43,.57,.72])):
  r=score(fix,opt);loss=(r[:4]/ref[:4])@np.array([.25,.25,.3,.2])+r[-1]
  rows.append((loss,opt,r))
 rows.sort(key=lambda i:i[0])
 with open('curves23.csv','w',newline='') as fp:
  w=csv.writer(fp);w.writerow(['score','family','gain','smooth','corner','ellipse_mean','ellipse_p95','held_mean','held_p95','corner_max'])
  for loss,opt,r in rows:w.writerow([loss,*opt,*r])
 print('training',len(fix[-1]),'check',len(other[-1]))
 for i in range(4):
  loss,opt,r=next(j for j in rows if j[1][0]==i)
  print(opt,round(loss,4),r.round(4),score(other,opt).round(4))
 Path('shape23.json').write_text(json.dumps(rows[0][1]))
