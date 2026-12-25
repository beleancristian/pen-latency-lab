package ro.cristian.ink;
import java.io.*;
class Check23 {
 public static void main(String[] args)throws Exception{
  float[] x=new float[64],y=new float[64];long[] t=new long[64];
  InkFilter filter=new InkFilter();Preview23 p=new Preview23();
  int last=-1,stroke=-1,total=0;double worst=0;
  try(BufferedReader br=new BufferedReader(new FileReader("probe_T20.csv")); BufferedReader gold=new BufferedReader(new FileReader("gold23.csv"))){
   String line;while((line=br.readLine())!=null){
    String[] r=line.split(",");int n=Integer.parseInt(r[0]);long stamp=(long)(Double.parseDouble(r[1])*1000);
    if(n!=stroke){stroke=n;last=-1;p.reset();}
    filter.update(Float.parseFloat(r[2])/10,Float.parseFloat(r[3])/10,stamp,last<0,true);
    int i=(++last)&63;x[i]=filter.x;y[i]=filter.y;t[i]=stamp;total++;
    boolean drawn=p.update(2,last,x,y,t);
    String[] q=gold.readLine().split(",");
    worst=Math.max(worst,Math.hypot((drawn?p.x:x[i])-Double.parseDouble(q[0]),(drawn?p.y:y[i])-Double.parseDouble(q[1])));
   }
   if(gold.readLine()!=null||total!=9700||!(worst<.01))throw new AssertionError(worst);
   System.out.println("PASS "+total+" samples, max diff px "+worst);
  }
 }
}

