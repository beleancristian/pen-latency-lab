from lab22 import *
params=np.load('params22.npz')
pred=apply([params['arr_'+str(j)] for j in range(6)],X)
a0,b0=(pred[:,2:4]*scale[:,None]).T
ok=(dot(pos-np.roll(pos,1,axis=0),u)>=-.25)&(a0>=.5)
a=np.clip(a0,0,speed*15)
# Difference in direction between the last ~10 ms and the last ~26 ms.
angle=np.abs(np.arctan2(X[:,18],X[:,17]))
turn=np.clip((angle-.045)/.28,0,1)*np.clip((X[:,25]-.4)/.4,0,1)
curve=use&(angle>.15)&(speed>.15)&(speed<2.5)&(age>22)&(left>12)
def build(par):
 cap,scaleSide,short,control=par
 maxSide=a*(.55+(cap-.55)*turn)
 side=np.clip(b0,-maxSide,maxSide)*(.8+(scaleSide-.8)*turn)
 delta=u*(a*(1-short*turn))[:,None]+v*side[:,None]
 delta*=np.minimum(1,26/np.maximum(.001,norm(delta)))[:,None]
 delta[~ok|(norm(delta)<1)]=0
 delta[~use]=(d[~use,4:6]-pos[~use])
 lat=dot(delta,v)
 bend=v*(lat*(1+turn*(control-1)))[:,None]
 bend[(np.abs(lat)<=.65)|~use]=0
 return delta,bend
def score(mask,delta,bend):
 ii=mask&curve
 dist=norm(delta-future[:,12])
 shape=np.mean([norm(r*delta-r*(1-r)*bend-future[:,round(12*r)]) for r in [1/3,2/3,1]],axis=0)
 stop=mask&(left<=12)&(age>=16)
 e=norm(delta[:,None]-future[:,:21:2]).min(1)
 return np.array([shape[ii].mean(),np.percentile(shape[ii],95),dist[mask].mean(),np.percentile(e[mask],95),dist[stop].mean()])
base=(.55,.8,0,1)
ref=score(train,*build(base));rows=[]
for par in itertools.product([.55,.8,1.1,1.5],[.8,1,1.2],[0,.1,.2],[.6,1,1.45,1.85]):
 vals=score(train,*build(par))
 rows.append(((vals/ref)@np.array([.35,.20,.15,.15,.15]),par,vals))
rows.sort(key=lambda r:r[0])
with open('preview23.csv','w',newline='') as fp:
 wr=csv.writer(fp);wr.writerow(['score','sideLimit','sideScale','brake','bend','curveMean','curveP95','overall','path95','stop'])
 for s,p,r in rows:wr.writerow([s,*p,*r])
print('samples',sum(train&curve),sum(test&curve))
print('baseline',ref,score(test,*build(base)))
print('best',rows[0],score(test,*build(rows[0][1])))
print('maxdiff ref',norm(pos+build(base)[0]-np.loadtxt('gold22.csv',delimiter=',')).max())
Path('preview23.json').write_text(json.dumps(rows[0][1]))
np.savetxt('gold23.csv',pos+build(rows[0][1])[0],delimiter=',')
