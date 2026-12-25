package ro.cristian.ink;
import java.io.*;
class Compare18{
 public static void main(String[] args)throws Exception{
  float[] x=new float[64],y=new float[64];long[] t=new long[64];
  Prediction base=new Prediction();InkFilter filter=new InkFilter();
  Preview18[] pred={new Preview18(),new Preview18(),new Preview18(),new Preview18()};
  int[] count=new int[4],arc=new int[4];int last=-1,stroke=-1,total=0;
  try(BufferedReader br=new BufferedReader(new FileReader(args[0]))){
   String line;while((line=br.readLine())!=null){
    String[] r=line.split(",");int n=Integer.parseInt(r[0]);long stamp=(long)(Double.parseDouble(r[1])*1000);
    if(n!=stroke){stroke=n;last=-1;for(Preview18 p:pred)p.reset();}
    filter.update(Float.parseFloat(r[2])/10,Float.parseFloat(r[3])/10,stamp,last<0,true);
    int i=(++last)&63;x[i]=filter.x;y[i]=filter.y;t[i]=stamp;total++;
    System.out.print(n+","+r[1]+","+x[i]+","+y[i]);boolean expected=base.update(2,last,x,y,t);
    for(int j=0;j<4;j++){
     Preview18 p=pred[j];boolean drawn=p.update(j,last,x,y,t);
     if(j==2&&(expected!=drawn||drawn&&(p.x!=base.x||p.y!=base.y)))throw new AssertionError("C");
     if(j>=2)System.out.print(","+(drawn?p.x:x[i])+","+(drawn?p.y:y[i]));if(!drawn)continue;
     if(!Float.isFinite(p.x+p.y)||Math.hypot(p.x-x[i],p.y-y[i])>30.01)throw new AssertionError("limit");
     count[j]++;if(p.arc)arc[j]++;
    }
    System.out.println();
   }
  }
  System.err.println(total+" events, predictions "+java.util.Arrays.toString(count)+" curves "+java.util.Arrays.toString(arc));
 }
}
