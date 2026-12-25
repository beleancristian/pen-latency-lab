package ro.cristian.ink;
final class Prediction {
 float x,y;
 static float clamp(float a){return Math.max(0,Math.min(1,a));}
 boolean update(int mode,int last,float[] px,float[] py,long[] pt){
  if(mode==0||last<3)return false;
  int end=last&63,mid=last,old=last,limit=Math.max(0,last-63);
  int window=mode==3?30:19;
  while(mid>limit && pt[end]-pt[mid&63]<8)mid--;
  while(old>limit && pt[end]-pt[old&63]<window)old--;
  int m=mid&63,o=old&63;
  float dt=pt[end]-pt[m],pre=pt[m]-pt[o];
  if(dt<5||dt>16||pre<5||pre>30||dt+pre<window)return false;
  float vx=(px[end]-px[m])/dt,vy=(py[end]-py[m])/dt;
  float ux=(px[m]-px[o])/pre,uy=(py[m]-py[o])/pre;
  float speed=(float)Math.hypot(vx,vy),prev=(float)Math.hypot(ux,uy);
  if(speed<.16f||prev<.12f)return false;
  float cos=(vx*ux+vy*uy)/(speed*prev);
  float braking=clamp((speed/prev-.52f)/.38f);
  float turn=clamp((cos-.86f)/.125f);
  if(mode==3){
   if(speed<1.15f||prev<1.05f||cos<.98f)return false;
   turn=clamp((cos-.98f)/.017f);
  }
  // Reject a new reversal even if it is hidden by the two mean velocities.
  for(int j=last;j>mid;j--){
   int l=j&63,r=(j-1)&63;
   float dx=px[l]-px[r],dy=py[l]-py[r];
   if(pt[l]-pt[r]>13 || dx*vx+dy*vy<-.3f*speed)return false;
  }
  float ms=mode==1?8:mode==2?16:20;
  float maxPx=mode==1?14:mode==2?26:40;
  float lead=Math.min(ms,maxPx/speed)*turn*braking*clamp((speed-.12f)/.48f);
  if(lead*speed<1)return false;
  x=px[end]+vx*lead;y=py[end]+vy*lead;
  return true;
 }
}
