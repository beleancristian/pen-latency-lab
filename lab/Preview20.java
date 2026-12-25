package ro.cristian.ink;
final class Preview20 {
 final Preview19 ref=new Preview19();
 final Motion20 model=new Motion20();
 float x,y,cx,cy;
 boolean arc;
 int extensions;
 void reset(){ref.reset();arc=false;extensions=0;}
 boolean update(int mode,int last,float[] px,float[] py,long[] pt){
  final boolean base=ref.update(1,last,px,py,pt);
  arc=ref.arc;x=ref.x;y=ref.y;cx=ref.cx;cy=ref.cy;
  if(mode==1 || !model.sample(last,px,py,pt))return base;
  int i=last&63;
  float ox=px[i],oy=py[i],vx=model.ux,vy=model.uy,forward=0,side=0;
  for(int j=0;j<model.f.length;j++){
   forward+=model.f[j]*Weights20.FWD[j];
   side+=model.f[j]*Weights20.SIDE[j];
  }
  forward*=model.scale;side*=model.scale;
  float latestX=ox-px[(last-1)&63],latestY=oy-py[(last-1)&63];
  if(latestX*vx+latestY*vy<-.25f || forward<.5f)return false;
  float speed=model.speed;
  forward=Math.min(forward,speed*19);
  side=Math.max(-forward*.55f,Math.min(forward*.55f,side));
  float dx=forward*vx-side*vy,dy=forward*vy+side*vx;
  float len=Preview18.len(dx,dy),cap=mode==3?22:26;
  if(len>cap){dx*=cap/len;dy*=cap/len;}
  float bx=base?ref.x-ox:0,by=base?ref.y-oy:0;
  float mix=mode==0?.50f:1f;
  if(mode==3){
   float mismatch=Preview18.len(dx-bx,dy-by);
   mix=.8f/(1+mismatch/9f);
   if(!base)mix*=.40f;
  }
  dx=bx+(dx-bx)*mix;dy=by+(dy-by)*mix;
  len=Preview18.len(dx,dy);
  if(len<1)return false;
  x=ox+dx;y=oy+dy;
  float lateral=dy*vx-dx*vy;
  arc=Math.abs(lateral)>.65f;
  if(arc){cx=ox+.5f*(dx+lateral*vy);cy=oy+.5f*(dy-lateral*vx);}
  extensions++;
  return true;
 }
}
