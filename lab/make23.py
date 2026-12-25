from pathlib import Path
import json
assert json.load(open('shape23.json'))==[3,1,0,.43]
assert json.load(open('preview23.json'))==[1.5,1,0,.6]
p=Path('Preview22.java').read_text().replace('class Preview22','class Preview23')
p=p.replace('  side=Math.max(-forward*.55f,Math.min(forward*.55f,side))*0.8f;', '''  float angle=Math.abs((float)Math.atan2(model.f[18],model.f[17]));
  float turn=InkFilter.clamp((angle-.045f)/.28f)*InkFilter.clamp((model.f[25]-.4f)/.4f);
  float limit=forward*(.55f+.95f*turn);
  side=Math.max(-limit,Math.min(limit,side))*(.8f+.2f*turn);''')
p=p.replace('if(arc){cx=', 'if(arc){lateral*=1-.4f*turn;cx=')
Path('Preview23.java').write_text(p)
p=Path('Main-v22.txt').read_text(encoding='utf8').replace('Preview22','Preview23').replace('2.2    ','2.3    ').replace('B   Optimizat','B   Curbe')
p=p.replace('Piece(float xx,float yy){prevX','Piece(float xx,float yy){reset(xx,yy);}\n   void reset(float xx,float yy){path.rewind();n=0;prevX')
i=p.index('  final InkFilter filter=')
p=p[:i]+'''  final Curve23 curve=new Curve23();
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
'''+p[i:]
p=p.replace('if(points%32==0){part=new Piece(x,y);page.add(part);}', 'join(a,b);')
p=p.replace('x=a;y=b;part.add(a+(points==0?.01f:0),b);points++;','x=a;y=b;points++;')
Path('Main.java').write_text(p,encoding='utf8')
