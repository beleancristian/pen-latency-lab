package ro.cristian.ink;

// Keep C and D unchanged. Only the ephemeral tip can be extended.
final class Preview19 {
 final Preview18 natural=new Preview18();
 final Prediction straight=new Prediction();
 float x,y,cx,cy,extra;
 boolean arc;
 int extensions;
 void reset(){natural.reset();extra=0;extensions=0;arc=false;}
 boolean update(int mode,int last,float[] px,float[] py,long[] pt){
  arc=false;
  if(mode==2){
   if(!straight.update(2,last,px,py,pt))return false;
   x=straight.x;y=straight.y;return true;
  }
  if(!natural.update(3,last,px,py,pt)){extra=0;return false;}
  x=natural.x;y=natural.y;cx=natural.cx;cy=natural.cy;arc=natural.arc;
  if(mode==3)return true;
  int i=last&63;
  float ox=px[i],oy=py[i],dx=x-ox,dy=y-oy;
  float d=Preview18.len(dx,dy);
  if(d<=3||!straight.update(2,last,px,py,pt)){extra=0;return true;}
  float sx=straight.x-ox,sy=straight.y-oy,s=Preview18.len(sx,sy);
  float agreement=(dx*sx+dy*sy)/(d*s);
  if(agreement<=.96f){extra=0;return true;}
  float amount=Math.min(Math.max(0,s-d)*.70f,Math.min(d*.32f,26-d));
  if(mode==1){
   float goal=Math.min(4,Math.max(0,amount))*Preview18.clamp((agreement-.96f)/.035f);
   float dt=Math.max(0,Math.min(12,pt[i]-pt[(last-1)&63]));
   amount=Math.min(goal,extra+dt*.30f);
  }
  extra=amount;
  if(Math.abs(amount)<.001f)return true;
  float scale=1+amount/d;
  x=ox+dx*scale;y=oy+dy*scale;
  if(arc){cx=ox+(cx-ox)*scale;cy=oy+(cy-oy)*scale;}
  extensions++;return true;
 }
}
