from curves23 import *
import struct
opt=json.load(open('shape23.json'))
data,truth,corner=generate(23)
rows=[]
for z in [data,corner,real(test)]:
 if z is not data and z is not corner:z=z[0]
 b,c,h,k=z
 p0=b-h[4]*h[6][:,None];p3=c+k[5]*k[7][:,None]
 cp=curve(z,opt)
 rows.append(np.column_stack([p0,b,c,p3,cp.reshape(len(cp),8)]))
np.vstack(rows).astype('>f4').tofile('curve23.bin')
print('geometry cases',list(map(len,rows)))
