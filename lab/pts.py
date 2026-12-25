from clips import *
import subprocess,csv
rows=list(csv.DictReader(open('points.csv')))
for k,a in [('S',1410),('T',3310)]:
 p=[r for r in rows if r['device']==k and 5<=float(r['vx'])<=6]
 print(k,len(p),np.percentile([int(r['f50']) for r in p],[25,50,75]))
 print([r for r in p if float(r['vx'])==5.5 and int(r['f50'])==(7 if k=='S' else 16)][:3])
 pts=np.array([float(i.split(",")[0]) for i in subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time','-of','csv=p=0','videos/'+('Samsung' if k=='S' else 'Teclast')+'.mp4']).decode().splitlines() if i.strip()])
 pts.sort();np.save(k+'pts',pts);print(len(pts),np.percentile(np.diff(pts),[0,50,100]),pts[a])
 g=np.load(k+'g.npy',mmap_mode='r')
 v=cap(k)
 for j in range(a+20):
  v.grab()
  if j>=a-12:
   im=c.cvtColor(v.retrieve()[1][650:1220],c.COLOR_BGR2GRAY)
   if np.array_equal(im,g[0]):print('match',j)
