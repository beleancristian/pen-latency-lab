package ro.cristian.ink;
final class Motion20 {
 final float[] f=new float[28];
 final float[] a=new float[5],b=new float[5];
 final int[] ages={5,10,17,26,40};
 float ux,uy,speed,scale;
 boolean sample(int n,float[] xs,float[] ys,long[] ts){
  if(n<3)return false;
  int i=n&63;
  if(ts[i]-ts[Math.max(0,n-63)&63]<16||ts[i]-ts[(n-1)&63]>14)return false;
  for(int j=0;j<5;j++){
   int m=Preview18.back(n,ts,ages[j])&63;
   float dt=ts[i]-ts[m];if(dt<=0||dt>ages[j]+18)return false;
   a[j]=(xs[i]-xs[m])/dt;b[j]=(ys[i]-ys[m])/dt;
  }
  speed=Preview18.len(a[1],b[1]);if(speed<.10f)return false;
  ux=a[1]/speed;uy=b[1]/speed;scale=Math.min(4,speed+.32f);
  f[0]=1;f[1]=Math.min(3,speed);f[2]=speed/scale;f[3]=ux;f[4]=uy;
  for(int j=0;j<5;j++){
   float z=Math.max(scale,Preview18.len(a[j],b[j])*.67f);
   float along=(a[j]*ux+b[j]*uy)/z,side=(b[j]*ux-a[j]*uy)/z;
   int k=5+j*4;
   f[k]=along;f[k+1]=side;f[k+2]=Math.abs(side);f[k+3]=side*along;
  }
  f[25]=Math.min(1,(ts[i]-ts[Math.max(0,n-63)&63])/40f);
  f[26]=ux*uy; f[27]=ux*ux-uy*uy;
  return true;
 }
}
