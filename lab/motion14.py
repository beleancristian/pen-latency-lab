from clips14 import *
c.setNumThreads(1)
for k,name,ref,cx,cy in [('S','Samsung',815,272,622),('T','Teclast',1180,327,733)]:
 template=next(frames(k,ref,ref+1))[1][cy-46:cy+46,cx-51:cx-10,1].copy()
 out=[];X,Y=cx,cy
 for f,im in frames(k,0,3000):
  if f<380:
   X,Y=cx,cy
  dx=13 if f>=381 else 98
  x0=X-51-dx;y0=Y-46-dx
  reg=im[y0:Y+46+dx,x0:X-10+dx,1]
  mat=c.matchTemplate(reg,template,c.TM_CCOEFF_NORMED)
  _,cc,_,(x,y)=c.minMaxLoc(mat)
  if cc<.5:out.append([0]*10);continue
  X=x0+51+x;Y=y0+46+y
  def sub(v):return (v[0]-v[2])/(2*(v[0]+v[2]-2*v[1])+1e-10) if len(v)==3 else 0
  sy=sub(mat[y-1:y+2,x]);sx=sub(mat[y,x-1:x+2])
  lum=im[Y-8:Y+8,X-174:X-139,1].mean()
  g=im[Y-54:Y+54,X-15:X+80,1]
  binary=c.erode((g<87).astype('uint8'),np.ones((4,4),'uint8'))
  pts=c.findNonZero(binary)
  if pts is None:out.append([0]*10);continue
  xx,yy=pts.reshape(-1,2).T
  j=xx.min()
  def mid(start,end):
   t=g[:,start:end].astype(float)
   wt=np.clip((125-t)/75,0,1)
   return ((np.arange(108)-54)[:,None]*wt).sum()/max(.01,wt.sum())-sy
  out.append([cc,X+sx,Y+sy,lum,j-15-sx,yy[xx<=j+4].mean()-54-sy,mid(34,46),mid(63,79),mid(79,92),mid(j+6,j+14)])
 np.save(k+'motion',out)
 print(k,len(out),np.percentile(np.array(out)[400:,0],[0,10,90]),flush=True)
