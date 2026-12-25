package ro.cristian.ink;
final class Preview23 {
 final Preview19 ref=new Preview19();
 final float[] features=new float[28];
 final Motion20 model=new Motion20();
 float x,y,cx,cy;
 boolean arc;
 int extensions;
 void reset(){ref.reset();arc=false;extensions=0;}
 boolean update(int mode,int last,float[] px,float[] py,long[] pt){
  final boolean base=ref.update(1,last,px,py,pt);
  arc=ref.arc;x=ref.x;y=ref.y;cx=ref.cx;cy=ref.cy;
  if(!model.sample(last,px,py,pt))return base;
  int i=last&63;
  float ox=px[i],oy=py[i],vx=model.ux,vy=model.uy,forward=0,side=0;
  forward=Weights22.OUT[0];side=Weights22.OUT[1];
  for(int j=0;j<28;j++)features[j]=Math.max(-4,Math.min(4,(model.f[j]-Weights22.MEAN[j])/Weights22.SD[j]));
  int offset=0;
  for(int r=0;r<48;r++){
   float z=Weights22.BIAS[r];
   for(int j=0;j<28;j++)z+=Weights22.W[offset++]*features[j];
   float val=(float)Math.tanh(z);
   forward+=val*Weights22.FWD[r];side+=val*Weights22.SIDE[r];
  }
  forward*=model.scale;side*=model.scale;
  float latestX=ox-px[(last-1)&63],latestY=oy-py[(last-1)&63];
  if(latestX*vx+latestY*vy<-.25f || forward<.5f)return false;
  float speed=model.speed;
  forward=Math.min(forward,speed*15);
  float angle=Math.abs((float)Math.atan2(model.f[18],model.f[17]));
  float turn=InkFilter.clamp((angle-.045f)/.28f)*InkFilter.clamp((model.f[25]-.4f)/.4f);
  float limit=forward*(.55f+.95f*turn);
  side=Math.max(-limit,Math.min(limit,side))*(.8f+.2f*turn);
  float dx=forward*vx-side*vy,dy=forward*vy+side*vx;
  float len=Preview18.len(dx,dy),cap=26;
  if(len>cap){dx*=cap/len;dy*=cap/len;}
  if(len<1)return false;
  x=ox+dx;y=oy+dy;
  float lateral=dy*vx-dx*vy;
  arc=Math.abs(lateral)>.65f;
  if(arc){lateral*=1-.4f*turn;cx=ox+.5f*(dx+lateral*vy);cy=oy+.5f*(dy-lateral*vx);}
  extensions++;
  return true;
 }
}
