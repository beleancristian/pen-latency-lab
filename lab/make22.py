from pathlib import Path
import numpy as np,json
params=np.load('params22.npz')
k,h,side,brake,cap=json.load(open('metrics22.json'))['choice']
assert k==48 and not brake
mu,sd,w,b,c,e=[params['arr_'+str(i)] for i in range(6)]
idx=[10,12,14,16,18,20].index(h)*2
s='package ro.cristian.ink;\nfinal class Weights22 {\n'
for key,a in [('MEAN',mu),('SD',sd),('W',w.T),('BIAS',b),('FWD',c[:,idx]),('SIDE',c[:,idx+1]),('OUT',e[idx:idx+2])]:
 s+='static final float[] '+key+'={'+','.join('%.9gf'%v for v in a.ravel())+'};\n'
Path('Weights22.java').write_text(s+'}\n')
s=Path('Preview20.java').read_text().replace('class Preview20','class Preview22').replace('final Motion20 model','final float[] features=new float[28];\n final Motion20 model').replace('mode==1 || !model.sample','!model.sample')
i=s.index('  for(int j=0;');j=s.index('  forward*=model.scale',i)
s=s[:i]+'''  forward=Weights22.OUT[0];side=Weights22.OUT[1];
  for(int j=0;j<28;j++)features[j]=Math.max(-4,Math.min(4,(model.f[j]-Weights22.MEAN[j])/Weights22.SD[j]));
  int offset=0;
  for(int r=0;r<48;r++){
   float z=Weights22.BIAS[r];
   for(int j=0;j<28;j++)z+=Weights22.W[offset++]*features[j];
   float val=(float)Math.tanh(z);
   forward+=val*Weights22.FWD[r];side+=val*Weights22.SIDE[r];
  }
'''+s[j:]
s=s.replace('speed*19','speed*'+str(h+3)).replace('Math.min(forward*.55f,side));','Math.min(forward*.55f,side))*'+str(side)+'f;').replace('cap=mode==3?22:26','cap='+str(cap))
s=s[:s.index('  float bx=')]+s[s.index('  if(len<1)'):]
Path('Preview22.java').write_text(s)
s=Path('Main-v21.txt').read_text(encoding='utf8').replace('2.1    ','2.2    ').replace('Preview20 predictor=new Preview20','Preview22 predictor=new Preview22')
s=s.replace('int mode=0;', 'int mode=1;').replace('page=direct; Piece part','page=calibrated; Piece part').replace('B   GL liber','B   Optimizat').replace('C   Reper 2.0','C   Canvas')
Path('Main.java').write_text(s,encoding='utf8')
