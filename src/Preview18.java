package ro.cristian.ink;

// Preview only. Measured points and committed paths are never modified here.
final class Preview18 {
 final Prediction reference=new Prediction();
 float x,y,cx,cy,priorLength,pace,confidence;
 boolean arc;
 int lastSeen;
 long lastTime;
 static float clamp(float a){return Math.max(0,Math.min(1,a));}
 static float len(float a,float b){return (float)Math.hypot(a,b);}
 static float angle(float ax,float ay,float bx,float by){
  return (float)Math.atan2(ax*by-ay*bx,ax*bx+ay*by);
 }
 static int back(int last,long[] t,int age){
  int i=last;
  while(i>Math.max(0,last-63)&&t[last&63]-t[i&63]<age)i--;
  return i;
 }
 void reset(){priorLength=0;pace=0;confidence=1;lastSeen=-1;lastTime=-1;arc=false;}
 boolean update(int mode,int last,float[] px,float[] py,long[] pt){
  arc=false;
  if(mode==2){
   if(!reference.update(2,last,px,py,pt))return false;
   x=reference.x;y=reference.y;return true;
  }
  int e=last&63;
  if(last<=lastSeen||pt[e]-lastTime>36)reset();
  float elapsed=lastTime<0?4:Math.max(1,pt[e]-lastTime);
  lastSeen=last;lastTime=pt[e];
  float previous=priorLength;priorLength=0;
  if(last<3)return false;
  int m=back(last,pt,8)&63,o=back(last,pt,19)&63,p=back(last,pt,31)&63;
  float t=pt[e]-pt[m],u=pt[m]-pt[o],v=pt[o]-pt[p];
  if(t<5||t>16||u<5||u>20||t+u<19)return false;
  float dx=(px[e]-px[m])/t,dy=(py[e]-py[m])/t;
  float ax=(px[m]-px[o])/u,ay=(py[m]-py[o])/u;
  float speed=len(dx,dy),old=len(ax,ay);
  if(speed<.15f||old<.12f)return false;
  float theta=angle(ax,ay,dx,dy);
  float lastAngle=angle(px[o]-px[p],py[o]-py[p],ax,ay);
  float change=Math.abs(theta);
  float ratio=speed/old;
  float recent=1;
  for(int j=last;j>Math.max(0,last-63)&&pt[e]-pt[j&63]<7;j--){
   int i=j&63,h=(j-1)&63;float dt=pt[i]-pt[h];
   float step=((px[i]-px[h])*dx+(py[i]-py[h])*dy)/speed;
   if(dt>13||step<-.3f)return false;
   if(dt>=3&&j==last)recent=clamp((step/dt+.12f)/speed);
  }
  // Estimate error of extending the preceding chord to the latest observation.
  float error=len(dx-ax,dy-ay)*t;
  float quality=1-clamp((error-1.6f)/(3+speed*3));
  confidence+=(quality-confidence)*clamp(elapsed/(quality<confidence?9:35));
  if(pace==0)pace=speed;
  pace+=(speed-pace)*clamp(elapsed/55);
  boolean steadyCurve=mode!=0&&v>=6&&v<=22&&theta*lastAngle>0&&
        Math.abs(lastAngle-theta)<.32f&&change>.032f&&change<.68f;
  float braking=mode==1?clamp((ratio-.52f)/.38f):clamp((ratio-.67f)/.28f)*recent;
  float turn=steadyCurve?clamp((.69f-change)/.37f):clamp((.48f-change)/.31f);
  float ms=mode==3?10+10*clamp((pace-.18f)/1.1f):16;
  float cap=mode==3?30:26;
  float ahead=Math.min(ms,cap/speed)*turn*braking*clamp((speed-.12f)/.48f);
  if(mode==3)ahead*=.45f+.55f*confidence;
  if(mode!=1)ahead=Math.min(ahead,(previous+Math.max(3,elapsed*1.35f))/speed);
  if(ahead*speed<1)return false;
  priorLength=ahead*speed;
  if(!steadyCurve){
   x=px[e]+dx*ahead;y=py[e]+dy*ahead;return true;
  }
  float omega=.7f*(2*theta/(t+u))+.3f*(2*lastAngle/(u+v));
  float a=Math.max(-.26f,Math.min(.26f,omega*t*.5f));
  float bend=Math.max(-.65f,Math.min(.65f,omega*ahead));
  float angle=a+.5f*bend;
  float scale=ahead*(1-bend*bend/24f);
  x=px[e]+scale*(dx*(float)Math.cos(angle)-dy*(float)Math.sin(angle));
  y=py[e]+scale*(dy*(float)Math.cos(angle)+dx*(float)Math.sin(angle));
  cx=px[e]+ahead*.5f*(dx*(float)Math.cos(a)-dy*(float)Math.sin(a));
  cy=py[e]+ahead*.5f*(dy*(float)Math.cos(a)+dx*(float)Math.sin(a));
  arc=true;return true;
 }
}
