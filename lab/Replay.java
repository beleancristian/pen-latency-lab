package ro.cristian.ink;
import java.io.*;
public class Replay {
 public static void main(String[] args)throws Exception{
  InkFilter b=new InkFilter(),c=new InkFilter();
  try(BufferedReader in=new BufferedReader(new FileReader(args[0]));PrintWriter out=new PrintWriter(args[1])){
   String l;int previous=-1;
   while((l=in.readLine())!=null){
    String[] row=l.split(",");int n=Integer.parseInt(row[0]);long t=(long)(Double.parseDouble(row[1])*1000);
    float x=Float.parseFloat(row[2])/10,y=Float.parseFloat(row[3])/10;
    b.update(x,y,t,n!=previous,false);c.update(x,y,t,n!=previous,true);previous=n;
    if(!Float.isFinite(b.x+c.x+b.y+c.y)||Math.hypot(c.x-b.x,c.y-b.y)>1.101)throw new AssertionError();
    out.println(b.x+","+b.y+","+c.x+","+c.y+","+b.weight);
   }
  }
 }
}
