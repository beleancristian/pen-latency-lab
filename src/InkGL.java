package ro.cristian.ink;
import android.view.Surface;
import android.view.SurfaceControl;
import android.opengl.*;
import android.graphics.Bitmap;
import android.graphics.Rect;
import android.util.Log;
import java.nio.*;
import static android.opengl.EGL14.*;
import static android.opengl.GLES30.*;

final class InkGL {
 final int w,h;
 final SurfaceControl layer;
 final Surface surface;
 EGLDisplay display; EGLSurface win; EGLContext context;
 boolean ready;
 int ink,header,texture,buf,mode=-1;
 FloatBuffer vertices;
 InkGL(SurfaceControl parent,int width,int height){
  w=width;h=height;
  layer=new SurfaceControl.Builder().setName("PenLabGL").setParent(parent).setBufferSize(w,h).setOpaque(true).build();
  surface=new Surface(layer);
 }
 void visible(boolean on){
  try(SurfaceControl.Transaction tr=new SurfaceControl.Transaction()){
   tr.setLayer(layer,20).setVisibility(layer,on).apply();
  }
 }
 static void need(boolean ok,String label){if(!ok)throw new IllegalStateException(label+" EGL "+Integer.toHexString(eglGetError()));}
 static int shader(int type,String text){
  int sh=glCreateShader(type);glShaderSource(sh,text);glCompileShader(sh);
  int[] status={0};glGetShaderiv(sh,GL_COMPILE_STATUS,status,0);need(status[0]==1,glGetShaderInfoLog(sh));return sh;
 }
 static int program(String vertex,String fragment){
  int p=glCreateProgram();int a=shader(GL_VERTEX_SHADER,"#version 300 es\n"+vertex),b=shader(GL_FRAGMENT_SHADER,"#version 300 es\nprecision highp float;out vec4 color;\n"+fragment);
  glAttachShader(p,a);glAttachShader(p,b);glLinkProgram(p);glDeleteShader(a);glDeleteShader(b);
  int[] status={0};glGetProgramiv(p,GL_LINK_STATUS,status,0);need(status[0]==1,glGetProgramInfoLog(p));return p;
 }
 void init(){
  display=eglGetDisplay(EGL_DEFAULT_DISPLAY);
  int[] tmp=new int[2];need(eglInitialize(display,tmp,0,tmp,1),"initialize");
  EGLConfig[] cfg=new EGLConfig[1];
  int[] attr={EGL_SURFACE_TYPE,EGL_WINDOW_BIT,EGL_RENDERABLE_TYPE,0x40,EGL_RED_SIZE,8,EGL_GREEN_SIZE,8,EGL_BLUE_SIZE,8,EGL_ALPHA_SIZE,8,EGL_NONE};
  need(eglChooseConfig(display,attr,0,cfg,0,1,tmp,0)&&tmp[0]>0,"window config");
  context=eglCreateContext(display,cfg[0],EGL_NO_CONTEXT,new int[]{EGL_CONTEXT_CLIENT_VERSION,3,EGL_NONE},0);
  win=eglCreateWindowSurface(display,cfg[0],surface,new int[]{EGL_NONE},0);
  need(eglMakeCurrent(display,win,win,context),"current");
  glViewport(0,0,w,h);
  String quad="vec2 q=vec2(float(gl_VertexID&1),float(gl_VertexID>>1));";
  ink=program("layout(location=0) in vec4 ends;uniform vec2 size;out vec2 pos;flat out vec4 edge;void main(){"+quad+
   "edge=ends;pos=mix(min(ends.xy,ends.zw)-vec2(4.),max(ends.xy,ends.zw)+vec2(4.),q);gl_Position=vec4((pos/size*2.-1.)*vec2(1.,-1.),0.,1.);}",
   "in vec2 pos;flat in vec4 edge;uniform float radius;void main(){vec2 v=edge.zw-edge.xy;vec2 p=pos-edge.xy;float r=length(p-v*clamp(dot(p,v)/max(dot(v,v),.00001),0.,1.));color=vec4(vec3(22.,46.,72.)/255.,clamp(radius+.5-r,0.,1.));}");
  header=program("out vec2 uv;uniform float frac;void main(){"+quad+"uv=q;gl_Position=vec4(q.x*2.-1.,1.-2.*frac*q.y,0.,1.);}",
   "in vec2 uv;uniform sampler2D img;void main(){color=texture(img,uv);}");
  glGenTextures(1,tmp,0);texture=tmp[0];glBindTexture(GL_TEXTURE_2D,texture);
  glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);
  glGenBuffers(1,tmp,0);buf=tmp[0];glBindBuffer(GL_ARRAY_BUFFER,buf);
  glVertexAttribPointer(0,4,GL_FLOAT,false,16,0);glVertexAttribDivisor(0,1);
  glClearColor(1f,254/255f,250/255f,1f);glBlendFuncSeparate(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA,GL_ONE,GL_ONE_MINUS_SRC_ALPHA);
  ready=true;
 }
 void render(int wanted,Bitmap title,float[] segments,int n,Rect area,float radius){
  if(!ready)init();

  boolean switched=mode!=wanted;
  if(switched){
   need(eglSwapInterval(display,wanted==1?0:1),"swap interval");
   glBindTexture(GL_TEXTURE_2D,texture);GLUtils.texImage2D(GL_TEXTURE_2D,0,title,0);
  }
  glClear(GL_COLOR_BUFFER_BIT);
  if(title!=null){
   glDisable(GL_BLEND);glDisableVertexAttribArray(0);glUseProgram(header);glUniform1f(glGetUniformLocation(header,"frac"),title.getHeight()/(float)h);glDrawArrays(GL_TRIANGLE_STRIP,0,4);
  }
  if(n>0){
   if(vertices==null||vertices.capacity()<n)vertices=ByteBuffer.allocateDirect(Math.max(8192,n*8)).order(ByteOrder.nativeOrder()).asFloatBuffer();
   vertices.clear();vertices.put(segments,0,n);vertices.flip();
   glBufferData(GL_ARRAY_BUFFER,n*4,vertices,GL_STREAM_DRAW);
   glUseProgram(ink);glUniform2f(glGetUniformLocation(ink,"size"),w,h);glUniform1f(glGetUniformLocation(ink,"radius"),radius);
   glEnable(GL_BLEND);glEnableVertexAttribArray(0);glDrawArraysInstanced(GL_TRIANGLE_STRIP,0,4,n/4);
  }
  need(eglSwapBuffers(display,win),"swap");
  if(switched){

   int[] val={0};need(eglQuerySurface(display,win,EGL_RENDER_BUFFER,val,0)&&val[0]==EGL_BACK_BUFFER,"buffer check");
   need(glGetError()==GL_NO_ERROR,"GL state");
   Log.i("PenLab","GL mode="+wanted+" buffer="+val[0]+" requested interval="+(wanted==1?0:1));
  }

  mode=wanted;
 }
 void stop(){mode=-1;}
 void close(){
  if(display!=null){
   eglMakeCurrent(display,EGL_NO_SURFACE,EGL_NO_SURFACE,EGL_NO_CONTEXT);
   if(win!=null)eglDestroySurface(display,win);
   if(context!=null)eglDestroyContext(display,context);
   eglReleaseThread();eglTerminate(display);
  }
  surface.release();layer.release();
 }
}
