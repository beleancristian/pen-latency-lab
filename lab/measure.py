from clips import *
import csv
runs={'S':[(1440,1505),(1557,1623),(1658,1720),(1774,1831),(1884,1944)],'T':[(3385,3440),(3536,3588),(3658,3691),(3770,3804),(3864,3912),(3996,4060),(4152,4210),(4296,4356),(4442,4495)]}
def measure(k):
 a={'S':1410,'T':3310}[k]
 g=np.load(k+'g.npy',mmap_mode='r')
 r=np.load('S2.npy' if k=='S' else 'Ttrack.npy')
 for l,h in runs[k]:
  for f in range(l,h+1):
   i=f-a;x,y=r[i]
   if not 135<x<600:continue
   v=(r[i+4,0]-r[i-4,0])/8
   if not 3.5<=abs(v)<=8:continue
   dark=g[i-8:i+26,y-11:y+14,x-1:x+2].mean(2).min(1)
   bg=np.median(dark[10:12] if v>0 else dark[:5])
   if bg<175 or dark[8]>125:continue
   start=2 if v>0 else 4
   end=14 if k=='S' else 24
   line=np.median(dark[8+end-3:8+end+1])
   if line<85 or bg-line<38:continue
   if v<0:
    if max(dark[11:16])<bg-15:continue
    start=3+np.argmax(dark[11:16])
   elif min(dark[10:12])<bg-15:continue
   delays=[]
   for threshold in (.3,.5,.7):
    ok=dark[8:]<bg-(bg-line)*threshold
    hit=next((j for j in range(start,end) if all(ok[j:j+3])),None)
    if hit==None:break
    delays.append(hit)
   if len(delays)<3:continue
   yield [k,l,f,int(x),int(y)+650,v,*delays]
with open('points.csv','w',newline='') as file:
 w=csv.writer(file);w.writerow(['device','run','frame','x','y','vx','f30','f50','f70'])
 for k in 'ST':
  pts=list(measure(k));w.writerows(pts)
  for l in [a for a,b in runs[k]]+['right','left','all']:
   p=np.array([row[2:] for row in pts if l==row[1] or l=='all' or (l=='right' and row[5]>0) or (l=='left' and row[5]<0)])
   if len(p):print(k,l,len(p),'speed',np.median(p[:,3]),'med',np.median(p[:,4:],0),'quart',np.percentile(p[:,5],[25,75]))
