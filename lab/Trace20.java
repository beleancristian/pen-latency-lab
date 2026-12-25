package ro.cristian.ink;
import java.io.*;
class Trace20 {
 public static void main(String[] args)throws Exception{
  float[] x=new float[64],y=new float[64];long[] t=new long[64];
  InkFilter filter=new InkFilter();Preview19 ref=new Preview19();Motion20 f=new Motion20();
  int last=-1,stroke=-1;
  try(BufferedReader br=new BufferedReader(new FileReader(args[0]));PrintWriter out=new PrintWriter(args[1])){
   String line;while((line=br.readLine())!=null){
    String[] r=line.split(",");int n=Integer.parseInt(r[0]);long stamp=(long)(Double.parseDouble(r[1])*1000);
    if(n!=stroke){stroke=n;last=-1;ref.reset();}
    filter.update(Float.parseFloat(r[2])/10,Float.parseFloat(r[3])/10,stamp,last<0,true);
    int i=(++last)&63;x[i]=filter.x;y[i]=filter.y;t[i]=stamp;
    boolean drawn=ref.update(1,last,x,y,t),ok=f.sample(last,x,y,t);
    out.print(n+","+stamp+","+x[i]+","+y[i]+","+(drawn?ref.x:x[i])+","+(drawn?ref.y:y[i])+","+(ok?1:0)+","+f.ux+","+f.uy+","+f.scale);
    for(float a:f.f)out.print(","+a);
    out.println();
   }
  }
 }
}
