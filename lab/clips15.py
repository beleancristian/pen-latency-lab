import cv2 as c,numpy as np,sys
def cap(k):return c.VideoCapture('videos/'+('Samsung' if k[0]=='S' else 'Teclast')+'15'+k[1]+'.mp4')
def frames(k,a,b,step=1):
 v=cap(k);v.set(1,a)
 for f in range(a,b,step):
  if step>100:v.set(1,f)
  elif f!=a:
   for _ in range(step-1):v.grab()
  ok,im=v.read()
  if not ok:break
  yield f,im
def sheet(k,a,b,s,w,cols,fn,crop=None):
 ims=[]
 for f,im in frames(k,a,b,s):
  if crop:
   x,y,u,v=crop;im=im[y:v,x:u]
  im=c.resize(im,(w,int(im.shape[0]*w/im.shape[1])),interpolation=c.INTER_AREA)
  c.putText(im,str(f),(3,17),0,.55,(0,0,230),2)
  ims.append(im)
 while len(ims)%cols:ims.append(ims[-1]*0)
 c.imwrite(fn+'.jpg',np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]))
if __name__=='__main__':
 for k in 'ST':
  v=cap(k);print(k,v.get(3),v.get(4));sheet(k,240,11100,720,200,6,k)
