package ro.cristian.ink;
import android.app.Activity;
import androidx.graphics.surface.SurfaceControlCompat;
import android.os.*;
import android.graphics.*;
import android.view.*;
import android.hardware.HardwareBuffer;
import android.util.Log;
import androidx.graphics.CanvasBufferedRenderer;
import java.util.concurrent.*;
import java.util.ArrayList;

public class Main extends Activity {
 static final int PAPER=0xfffffefa,INK=0xff162e48;
 void hide(){
  WindowInsetsController c=getWindow().getInsetsController();
  if(c!=null){c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);c.hide(WindowInsets.Type.systemBars());}
 }
 public void onWindowFocusChanged(boolean f){super.onWindowFocusChanged(f);if(f)hide();}
 public void onCreate(Bundle b){
  super.onCreate(b);getWindow().setDecorFitsSystemWindows(false);
  getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
  pad=new Pad();setContentView(pad);hide();
 }
 Pad pad;
 @Override public boolean dispatchKeyEvent(KeyEvent key){
  if(key.getKeyCode()==KeyEvent.KEYCODE_VOLUME_UP && pad!=null){
   if(key.getAction()==KeyEvent.ACTION_DOWN && key.getRepeatCount()==0){
    pad.switchMode((pad.mode+1)%5);
    Log.i("PenLab","test="+pad.test);
   }
   return true;
  }
  if(key.getKeyCode()==KeyEvent.KEYCODE_VOLUME_DOWN && pad!=null){
   if(key.getAction()==KeyEvent.ACTION_DOWN && key.getRepeatCount()==0){
    pad.clearPage();
    Log.i("PenLab","cleared");
   }
   return true;
  }
  return super.dispatchKeyEvent(key);
 }
 class Pad extends SurfaceView implements SurfaceHolder.Callback {
  final Paint brush=new Paint(Paint.ANTI_ALIAS_FLAG);
  final class Piece {
   Path path=new Path(); RectF box=new RectF();
   float[] seg=new float[128];int n;float prevX,prevY;
   Piece(float xx,float yy){reset(xx,yy);}
   void reset(float xx,float yy){path.rewind();n=0;prevX=xx;prevY=yy;path.moveTo(xx,yy);box.set(xx-5,yy-5,xx+5,yy+5);}
   void add(float xx,float yy){seg[n++]=prevX;seg[n++]=prevY;seg[n++]=xx;seg[n++]=yy;prevX=xx;prevY=yy;path.lineTo(xx,yy);box.union(xx-5,yy-5,xx+5,yy+5);}
  }
  final ArrayList<Piece> direct=new ArrayList<>(),calibrated=new ArrayList<>(),smooth=new ArrayList<>(),adaptive=new ArrayList<>();
  ArrayList<Piece> page=calibrated; Piece part; int begin;
  int mode=1;
  final String[] names={"A   GL standard","B   Curbe","C   Canvas","D   GL sincronizat"};
  final class Stats {
   int[][] h=new int[5][501];int[] total=new int[5];
   synchronized void put(int j,long ms){h[j][(int)Math.min(500,Math.max(0,ms))]++;total[j]++;}
   int med(int j){int n=0;for(int i=0;i<501;i++){n+=h[j][i];if(2*n>=total[j])return i;}return 500;}
   synchronized String summary(String name){
    if(total[0]==0)return name+"    ·    fără date";
    String line=name+"    ·    "+total[0]+" cadre    ·    ";
    for(int j=0;j<5;j++)line+=(total[j]==0?"–":String.valueOf(med(j)))+(j==4?" ms":"  /  ");
    return line;
   }
  }
  Stats[] stats={new Stats(),new Stats(),new Stats(),new Stats(),new Stats()};
  long arrived;
  RectF damage=new RectF();
  final float[] px=new float[64],py=new float[64];
  final long[] pt=new long[64];int last;
  float tipX,tipY;boolean predicted;
  final Runnable retract=()->{if(predicted){predicted=false;event=0;dirty=true;if(this.board!=null)this.board.draw();}};
  void cancelStroke(){
   removeCallbacks(retract);
   if(active!=-1&&!test)while(page.size()>begin)page.remove(page.size()-1);
   active=-1;part=null;predicted=false;damage.setEmpty();
  }
  void switchMode(int m){
   cancelStroke();if(board!=null&&board.failed&&m!=4)m=2;mode=m;test=m==4;page=m==1?calibrated:m==2?smooth:m==3?adaptive:direct;
   Log.i("PenLab","mode="+mode+" "+stats[0].summary("A")+" "+stats[1].summary("B"));
   redraw();
  }
  void clearPage(){cancelStroke();if(test){hits=0;stats=new Stats[]{new Stats(),new Stats(),new Stats(),new Stats(),new Stats()};}else page.clear();redraw();}
  final Preview23 predictor=new Preview23();
  final Path previewPath=new Path();
  int arcs;
  int previews;
  void predict(){
   predicted=false;removeCallbacks(retract);
   if(active==-1 || !predictor.update(2,last,px,py,pt))return;
   tipX=predictor.x;tipY=predictor.y;predicted=true;previews++;
   if(predictor.arc){
    arcs++;previewPath.rewind();previewPath.moveTo(x,y);previewPath.quadTo(predictor.cx,predictor.cy,tipX,tipY);
   }
   postDelayed(retract,16);
  }
  void title(Canvas c){
   float u=Math.min(getWidth(),getHeight())/100f;
   label.setStyle(Paint.Style.FILL);label.setTextAlign(Paint.Align.LEFT);label.setTextSize(2*u);label.setColor(0xff3f605f);
   c.drawText(names[mode],3*u,4*u,label);
   label.setTextAlign(Paint.Align.RIGHT);label.setTextSize(1.6f*u);
   c.drawText("Pen Lab 2.3     ·     Volum +   Mod     /     Volum −   Șterge",getWidth()-3*u,4*u,label);
  }
  void paper(Canvas c,boolean full){
   if(!full){
    if(predicted){damage.union(x-5,y-5,x+5,y+5);damage.union(tipX-5,tipY-5,tipX+5,tipY+5);if(predictor.arc)damage.union(predictor.cx-5,predictor.cy-5,predictor.cx+5,predictor.cy+5);}
    if(damage.isEmpty())return;
    c.save();c.clipRect((int)Math.floor(damage.left),(int)Math.floor(damage.top),(int)Math.ceil(damage.right),(int)Math.ceil(damage.bottom));
   }
   c.drawColor(PAPER);
   for(Piece p:page)if(full||RectF.intersects(damage,p.box))c.drawPath(p.path,brush);
   title(c);
   if(predicted){if(predictor.arc)c.drawPath(previewPath,brush);else c.drawLine(x,y,tipX,tipY,brush);}
   if(!full)c.restore();
   damage.setEmpty();
   if(predicted){damage.union(x-5,y-5,x+5,y+5);damage.union(tipX-5,tipY-5,tipX+5,tipY+5);if(predictor.arc)damage.union(predictor.cx-5,predictor.cy-5,predictor.cx+5,predictor.cy+5);}
  }
  int active=-1,points;float x,y;long event;
  boolean repaint=true,dirty=true;
  Board board;
  boolean test=false;
  int hits=0;
  final Paint label=new Paint(Paint.ANTI_ALIAS_FLAG);
  void target(Canvas c){
   float w=getWidth(),h=getHeight(),x=w/2,y=h/2,u=Math.min(w,h)/100f;
   c.drawColor(0xffe6e8e8);
   label.setStyle(Paint.Style.FILL);label.setTextAlign(Paint.Align.CENTER);
   label.setColor(active<0?Color.WHITE:Color.BLACK);
   for(int side:new int[]{-1,1}){
    float cx=x+side*17*u;
    c.drawRect(cx-7*u,y-7*u,cx+7*u,y+7*u,label);
   }
   label.setColor(INK);label.setStyle(Paint.Style.STROKE);label.setStrokeWidth(.34f*u);
   c.drawCircle(x,y,4.3f*u,label);
   label.setStyle(Paint.Style.FILL);c.drawCircle(x,y,.5f*u,label);
   label.setTextSize(2.1f*u);c.drawText("PEN LAB  2.3    /    "+Build.MODEL,x,y-21*u,label);
   label.setTextSize(3.1f*u);c.drawText("Atinge punctul cu pixul",x,y-14*u,label);
   label.setTextSize(2.5f*u);c.drawText("Atingeri   "+hits,x,y+16*u,label);
   label.setTextSize(1.95f*u);c.drawText("Volum +   Înapoi la A       ·       Volum −   Resetare date",x,y+23*u,label);
   label.setTextSize(1.8f*u);
   c.drawText("Mediane (ms)   ·   Intrare / coadă / pregătire / trimitere / confirmare*",x,y+30*u,label);
   c.drawText("* Confirmarea Android este disponibilă doar în C.",x,y+27*u,label);
   c.drawText(stats[0].summary("A"),x,y+34*u,label);
   c.drawText(stats[1].summary("B"),x,y+38*u,label);
   c.drawText(stats[2].summary("C"),x,y+42*u,label);
   c.drawText(stats[3].summary("D"),x,y+46*u,label);
  }
  boolean testTouch(MotionEvent e,int a,int i){
   if(a==MotionEvent.ACTION_DOWN||a==MotionEvent.ACTION_POINTER_DOWN){
    if(active!=-1||e.getToolType(i)!=MotionEvent.TOOL_TYPE_STYLUS)return true;
    active=e.getPointerId(i);hits++;requestUnbufferedDispatch(e);
   }else if(active!=-1 && (a==MotionEvent.ACTION_CANCEL||
     ((a==MotionEvent.ACTION_UP||a==MotionEvent.ACTION_POINTER_UP)&&e.getPointerId(i)==active))){
    active=-1;
   }else return true;
   event=e.getEventTime();repaint=dirty=true;if(board!=null)board.draw();
   Log.i("PenLab","tap="+hits+" down="+(active!=-1)+" age_ms="+(SystemClock.uptimeMillis()-event));
   return true;
  }
  Pad(){
   super(Main.this);setZOrderOnTop(true);getHolder().setFormat(PixelFormat.OPAQUE);getHolder().addCallback(this);
   brush.setStrokeWidth(Math.round(2.2f*getResources().getDisplayMetrics().density));brush.setColor(INK);
   brush.setStyle(Paint.Style.STROKE);brush.setStrokeCap(Paint.Cap.ROUND);brush.setStrokeJoin(Paint.Join.ROUND);
  }
  public void surfaceCreated(SurfaceHolder h){}
  public void surfaceChanged(SurfaceHolder h,int fmt,int w,int height){
   if(board!=null)board.dispose();
   board=new Board(w,height);redraw();
  }
  public void surfaceDestroyed(SurfaceHolder h){if(board!=null)board.dispose();board=null;cancelStroke();}
  void redraw(){repaint=true;dirty=true;event=0;if(board!=null)board.draw();}
  class Board {
   final SurfaceControlCompat layer;
   final InkGL gl;
   boolean scheduled=false,glVisible=false,failed=false;
   Bitmap banner;int bannerMode=-1;
   float[] batch=new float[4096];int used;
   void append(float[] src,int n){
    if(used+n>batch.length)batch=java.util.Arrays.copyOf(batch,(used+n)*2);
    System.arraycopy(src,0,batch,used,n);used+=n;
   }
   void gpu(boolean full){
    final int m=mode;final Stats stat=stats[m];long start=SystemClock.uptimeMillis(),stamp=event,received=arrived;
    if(m!=bannerMode){
     bannerMode=m;banner=Bitmap.createBitmap(getWidth(),100,Bitmap.Config.ARGB_8888);
     Canvas top=new Canvas(banner);top.drawColor(PAPER);title(top);full=true;
    }
    if(predicted){
     damage.union(x-5,y-5,x+5,y+5);damage.union(tipX-5,tipY-5,tipX+5,tipY+5);
     if(predictor.arc)damage.union(predictor.cx-5,predictor.cy-5,predictor.cx+5,predictor.cy+5);
    }
    Rect area=new Rect();damage.roundOut(area);
    area.set(0,0,getWidth(),getHeight());
    used=0;
    for(Piece p:page)append(p.seg,p.n);
    damage.setEmpty();
    if(predicted){
     int steps=predictor.arc?6:1;
     float lx=x,ly=y;
     for(int j=1;j<=steps;j++){
      float r=j/(float)steps,k=1-r;
      float tx=j==steps?tipX:k*k*x+2*k*r*predictor.cx+r*r*tipX;
      float ty=j==steps?tipY:k*k*y+2*k*r*predictor.cy+r*r*tipY;
      append(new float[]{lx,ly,tx,ty},4);lx=tx;ly=ty;
     }
     damage.union(x-5,y-5,x+5,y+5);damage.union(tipX-5,tipY-5,tipX+5,tipY+5);
     if(predictor.arc)damage.union(predictor.cx-5,predictor.cy-5,predictor.cx+5,predictor.cy+5);
    }
    long prepared=SystemClock.uptimeMillis();
    worker.execute(()->{
     boolean success=false;
     try{
      gl.render(m,banner,batch,used,area,brush.getStrokeWidth()/2);
      long end=SystemClock.uptimeMillis();
      if(stamp>0){stat.put(0,received-stamp);stat.put(1,start-received);stat.put(2,prepared-start);stat.put(3,end-prepared);}
      success=true;
     }catch(RuntimeException exc){Log.e("PenLab","GL unavailable",exc);}
     final boolean ok=success;
     getMainExecutor().execute(()->{
      busy=false;if(closed){finishBoard();return;}
      if(!ok){failed=true;cancelStroke();mode=2;page=smooth;test=false;redraw();return;}
      if(!glVisible&&mode==m){gl.visible(true);glVisible=true;}
      draw();
     });
    });
   }
   final RenderNode node=new RenderNode("Ink");
   final ExecutorService worker=Executors.newSingleThreadExecutor();
   final CanvasBufferedRenderer renderer;
   boolean busy,closed;int count;
   Board(int w,int h){
    gl=new InkGL(getSurfaceControl(),w,h);
    layer=new SurfaceControlCompat.Builder().setName("PenLabOpaque").setParent(Pad.this).build();
    long flags=HardwareBuffer.USAGE_GPU_COLOR_OUTPUT|HardwareBuffer.USAGE_GPU_SAMPLED_IMAGE|HardwareBuffer.USAGE_COMPOSER_OVERLAY;
    if(HardwareBuffer.isSupported(w,h,HardwareBuffer.RGBA_8888,1,flags|HardwareBuffer.USAGE_FRONT_BUFFER))flags|=HardwareBuffer.USAGE_FRONT_BUFFER;
    renderer=new CanvasBufferedRenderer.Builder(w,h).setMaxBuffers(1).setUsageFlags(flags).build();
    node.setPosition(0,0,w,h);renderer.setContentRoot(node);
    Log.i("PenLab","opaque "+w+"x"+h+" front="+((flags&HardwareBuffer.USAGE_FRONT_BUFFER)!=0));
   }
   synchronized void dispose(){closed=true;try(SurfaceControlCompat.Transaction t=new SurfaceControlCompat.Transaction()){t.reparent(layer,(SurfaceControlCompat)null).commit();}layer.release();if(!busy)finishBoard();}
   void finishBoard(){renderer.close();worker.execute(gl::close);worker.shutdown();}
   void draw(){
    if(closed||busy||!dirty)return;
    if(mode==3&&!repaint&&!failed){
     if(!scheduled){scheduled=true;postOnAnimation(()->{scheduled=false;if(mode==3)render();else draw();});}
     return;
    }
    render();
   }
   void render(){
    if(closed||busy||!dirty)return;
    if(mode!=2&&!test&&!failed){busy=true;dirty=false;boolean full=repaint;repaint=false;gpu(full);return;}
    if(glVisible||bannerMode!=-1){gl.visible(false);glVisible=false;bannerMode=-1;worker.execute(gl::stop);}
    busy=true;dirty=false;boolean full=repaint;repaint=false;long stamp=event;
    long received=arrived,started=SystemClock.uptimeMillis();Stats stat=stats[mode];
    RecordingCanvas c=node.beginRecording();
    if(test)target(c);else paper(c,full);
    node.endRecording();
    long prepared=SystemClock.uptimeMillis();
    boolean sample=stamp>0&&(full||count%8==0);
    renderer.obtainRenderRequest().preserveContents(!full).drawAsync(worker,result->{
     // Submit the acquire fence with the buffer instead of blocking the UI or worker.
     try {
      synchronized(Board.this){
       if(!closed && result.getStatus()==0){
        try(SurfaceControlCompat.Transaction t=new SurfaceControlCompat.Transaction()){
         if(sample)t.addTransactionCommittedListener(getMainExecutor(),()->stat.put(4,SystemClock.uptimeMillis()-stamp));
         t.setLayer(layer,1).setOpaque(layer,true).setBuffer(layer,result.getHardwareBuffer(),result.getFence()).setVisibility(layer,true).commit();
        }
        long submitted=SystemClock.uptimeMillis(),ms=submitted-stamp;
        if(stamp>0){stat.put(0,received-stamp);stat.put(1,started-received);stat.put(2,prepared-started);stat.put(3,submitted-prepared);}
        if(full||++count%120==0)Log.i("PenLab","frames="+count+" full="+full+" async_submit_ms="+(stamp==0?-1:ms)+" fence="+(result.getFence()!=null));
       }else if(!closed)Log.e("PenLab","render error");
      }
     } finally {
      if(result.getFence()!=null)result.getFence().close();
      getMainExecutor().execute(()->{
       busy=false;
       if(closed){finishBoard();return;}
       draw();
      });
     }
    });
   }
  }
  final Curve23 curve=new Curve23();
  Piece pending;
  int knots;
  float x0,y0,x1,y1,x2,y2;
  void join(float a,float b){
   if(points==0){
    knots=1;x0=x1=x2=a;y0=y1=y2=b;
    part=new Piece(a,b);part.add(a+.01f,b);page.add(part);pending=new Piece(a,b);
    return;
   }
   if(a==x2 && b==y2)return;
   if(knots>1){
    // Replace just the provisional span when its outgoing tangent becomes known.
    damage.union(pending.box);page.remove(page.size()-1);
    int steps=curve.set(x0,y0,x1,y1,x2,y2,a,b);
    if(part.n+steps*4>part.seg.length){part=new Piece(x1,y1);page.add(part);}
    for(int j=1;j<=steps;j++){float t=j/(float)steps;part.add(curve.x(t),curve.y(t));}
    damage.union(part.box);
   }
   x0=x1;y0=y1;x1=x2;y1=y2;x2=a;y2=b;knots++;
   // Always show the newest point immediately, including when the pen lifts.
   pending.reset(x1,y1);
   int steps=curve.set(x0,y0,x1,y1,x2,y2,x2,y2);
   for(int j=1;j<=steps;j++){float t=j/(float)steps;pending.add(curve.x(t),curve.y(t));}
   page.add(pending);damage.union(pending.box);
  }
  final InkFilter filter=new InkFilter();
  void point(float a,float b,long t){
   if(Build.MODEL.equals("ArtPadAir_ROW") && getWidth()==1280 && getHeight()==1840 && getDisplay().getRotation()==Surface.ROTATION_0){
    filter.update(a,b,t,points==0,true);
    a=filter.x;b=filter.y;
    if(points==0){x=a;y=b;}
   }
   join(a,b);
   damage.union(x-5,y-5,x+5,y+5);damage.union(a-5,b-5,a+5,b+5);
   x=a;y=b;points++;last++;px[last&63]=x;py[last&63]=y;pt[last&63]=t;
  }
  public boolean onTouchEvent(MotionEvent e){
   long received=SystemClock.uptimeMillis();
   int a=e.getActionMasked(),i=e.getActionIndex();
   if(test){arrived=received;return testTouch(e,a,i);}
   if(a==MotionEvent.ACTION_CANCEL){cancelStroke();redraw();return true;}
   if(a==MotionEvent.ACTION_DOWN||a==MotionEvent.ACTION_POINTER_DOWN){
    if(active!=-1||e.getToolType(i)!=MotionEvent.TOOL_TYPE_STYLUS)return true;
    requestUnbufferedDispatch(e);active=e.getPointerId(i);points=0;previews=0;arcs=0;predictor.reset();x=e.getX(i);y=e.getY(i);
    last=-1;begin=page.size();point(x,y,e.getEventTime());
   }else if(active==-1)return true;
   else if(a==MotionEvent.ACTION_MOVE){
    i=e.findPointerIndex(active);if(i<0)return true;
    for(int j=0;j<e.getHistorySize();j++)point(e.getHistoricalX(i,j),e.getHistoricalY(i,j),e.getHistoricalEventTime(j));
    point(e.getX(i),e.getY(i),e.getEventTime());
   }else if((a==MotionEvent.ACTION_UP||a==MotionEvent.ACTION_POINTER_UP)&&e.getPointerId(i)==active){
    if((e.getFlags()&MotionEvent.FLAG_CANCELED)!=0){cancelStroke();redraw();return true;}
    point(e.getX(i),e.getY(i),e.getEventTime());active=-1;
    Log.i("PenLab","mode="+mode+" previews="+previews+" extensions="+predictor.extensions+" arcs="+arcs+" points="+points+" "+stats[mode].summary("stroke"));
   }else return true;
   predict();arrived=received;event=e.getEventTime();dirty=true;if(board!=null)board.draw();return true;
  }
 }
}
