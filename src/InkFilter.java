package ro.cristian.ink;

// ArtPadAir_ROW, physical pixel coordinates. No look-ahead or sample queue.
final class InkFilter {
 float x,y,rx,ry,speed,weight,fx,fy;
 long prev;
 static float clamp(float x){return Math.max(0,Math.min(1,x));}
 static float gain(float speed){
  float g=clamp((1.38f-speed)/.73f);
  return .88f*g*g*(3-2*g);
 }
 void update(float a,float b,long t,boolean first,boolean smooth){
  long elapsed=t-prev;
  if(first||elapsed>65||elapsed<0){
   rx=a;ry=b;speed=0;weight=0;first=true;
  }
  float dt=Math.max(1,Math.min(24,elapsed));
  float dx=a-rx,dy=b-ry;
  float k=dt/(dt+15);
  if(first){fx=fy=0;}
  fx+=k*(dx/dt-fx);fy+=k*(dy/dt-fy);
  speed=(float)Math.hypot(fx,fy);
  float balance=2*Math.abs(fx*fy)/(.002f+fx*fx+fy*fy);
  weight+=Math.min(1,dt/35)*(gain(speed)*clamp((balance-.18f)/.42f)-weight);
  if(first)weight=0;
  double phaseX=a*(2*Math.PI/42.92),phaseY=b*(2*Math.PI/46.0);
  float cx=a+weight*(float)(1.411*Math.sin(phaseX)+1.579*Math.cos(phaseX));
  float cy=b+weight*(float)(2.391*Math.sin(phaseY)-.105*Math.cos(phaseY));
  if(!first && smooth){
   float dist=(float)Math.hypot(cx-x,cy-y);
   float ease=.54f*clamp((.9f-speed)/.68f)*Math.min(1,5f/dt);
   float hold=Math.min(ease,.85f/Math.max(.01f,dist));
   x=cx+(x-cx)*hold;y=cy+(y-cy)*hold;
  }else{x=cx;y=cy;}
  prev=t;rx=a;ry=b;
 }
}

