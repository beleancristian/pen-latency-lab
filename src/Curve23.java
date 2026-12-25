package ro.cristian.ink;

// Cubic Hermite with unit bisectors. Preserve measured endpoints and sharp corners.
final class Curve23 {
 float ax,ay,bx,by,cx,cy,dx,dy;
 float ease(float x){return Math.max(0,Math.min(1,x));}
 void handle(boolean start,float ux,float uy,float len,float vx,float vy,float other){
  float dot=ux*vx+uy*vy;
  float blend=ease((dot-.43f)/.32f)*ease((Math.min(len,other)-.22f)/.8f)*ease((25-Math.max(len,other))/10);
  float qx=ux+vx,qy=uy+vy,mag=Math.max(.02f,(float)Math.hypot(qx,qy));
  float hx=len/3*(ux+(qx/mag-ux)*blend),hy=len/3*(uy+(qy/mag-uy)*blend);
  if(start){bx=ax+hx;by=ay+hy;}else{cx=dx-hx;cy=dy-hy;}
 }
 int set(float x0,float y0,float x1,float y1,float x2,float y2,float x3,float y3){
  ax=x1;ay=y1;dx=x2;dy=y2;
  float l=Math.max(.00001f,(float)Math.hypot(dx-ax,dy-ay));
  float p=Math.max(.00001f,(float)Math.hypot(ax-x0,ay-y0)),q=Math.max(.00001f,(float)Math.hypot(x3-dx,y3-dy));
  float ux=(dx-ax)/l,uy=(dy-ay)/l;
  handle(true,ux,uy,l,(ax-x0)/p,(ay-y0)/p,p);
  handle(false,ux,uy,l,(x3-dx)/q,(y3-dy)/q,q);
  float dev=Math.max(Math.abs((bx-ax)*uy-(by-ay)*ux),Math.abs((cx-dx)*uy-(cy-dy)*ux));
  return dev<.035f?1:dev<.5f?4:8;
 }
 float x(float t){float k=1-t;return k*k*k*ax+3*k*k*t*bx+3*k*t*t*cx+t*t*t*dx;}
 float y(float t){float k=1-t;return k*k*k*ay+3*k*k*t*by+3*k*t*t*cy+t*t*t*dy;}
}
