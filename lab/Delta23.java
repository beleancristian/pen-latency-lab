package ro.cristian.ink;
import java.io.*;
class Delta23{
 public static void main(String[] args)throws Exception{
 Curve23 c=new Curve23();InkFilter filter=new InkFilter();int old=-1,n=0;
 float[] x=new float[4],y=new float[4];
 try(BufferedReader br=new BufferedReader(new FileReader("probe_T20.csv"));PrintWriter out=new PrintWriter("delta23.csv")){
 String l;while((l=br.readLine())!=null){
 String[] r=l.split(",");int id=Integer.parseInt(r[0]);if(id<63)continue;
 filter.update(Float.parseFloat(r[2])/10,Float.parseFloat(r[3])/10,(long)(Double.parseDouble(r[1])*1000),old!=id,true);
 if(old!=id)n=0;old=id;if(n>0&&filter.x==x[3]&&filter.y==y[3])continue;
 for(int j=0;j<3;j++){x[j]=x[j+1];y[j]=y[j+1];}x[3]=filter.x;y[3]=filter.y;
 if(++n<4)continue;
 int steps=c.set(x[0],y[0],x[1],y[1],x[2],y[2],x[3],y[3]);double worst=0;
 double dx=x[2]-x[1],dy=y[2]-y[1];
 for(int j=1;j<steps;j++){float t=(float)j/steps;double a=c.x(t)-x[1],b=c.y(t)-y[1];double s=Math.max(0,Math.min(1,(a*dx+b*dy)/(dx*dx+dy*dy)));worst=Math.max(worst,Math.hypot(a-s*dx,b-s*dy));}
 out.println(worst);
 }}}
}
