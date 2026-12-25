package ro.cristian.ink;
import java.io.*;
class VerifyCurve23{
 public static void main(String[] args)throws Exception{
  Curve23 c=new Curve23();float[] f=new float[16];int n=0;double worst=0;
  try(DataInputStream a=new DataInputStream(new BufferedInputStream(new FileInputStream("curve23.bin")))){
   while(a.available()>0){
    for(int j=0;j<16;j++)f[j]=a.readFloat();
    int steps=c.set(f[0],f[1],f[2],f[3],f[4],f[5],f[6],f[7]);
    float[] g={c.ax,c.ay,c.bx,c.by,c.cx,c.cy,c.dx,c.dy};
    for(int j=0;j<8;j++)worst=Math.max(worst,Math.abs(g[j]-f[j+8]));
    if(c.x(0)!=f[2]||c.y(0)!=f[3]||c.x(1)!=f[4]||c.y(1)!=f[5])throw new AssertionError();
    for(int j=1;j<=steps;j++){float t=(float)j/steps;if(!Float.isFinite(c.x(t)+c.y(t)))throw new AssertionError();}
    n++;
   }
  }
  System.out.println("count "+n+" max px "+worst);if(worst>.01)throw new AssertionError();
 }
}
