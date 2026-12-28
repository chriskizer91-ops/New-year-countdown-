// one colour per dot.  sky, still water over salt, paper lanterns, the truck's skin, the development of the picture
typedef float<2> f2; typedef float<3> f3; typedef float<4> f4;

static inline float dot(f3 a,f3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline float len(f3 a){return sqrt(dot(a,a));}
static inline f3 norm(f3 a){return a*rsqrt(dot(a,a)+1e-20f);}
static inline f3 v3(float x,float y,float z){f3 o={x,y,z};return o;}
static inline float sat(float x){return clamp(x,0.f,1.f);}
static inline float mix(float a,float b,float t){return a+(b-a)*t;}
static inline f3 mix3(f3 a,f3 b,float t){return a+(b-a)*t;}
static inline float frac_(float x){return x-floor(x);}
static inline float ss(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3-2*t);}
static inline float ex(float x){return exp(x);}
// atan2, but straight up has a direction, too.  atan2(0,0) is not a number here: one dot of the truck that mirrored exactly the zenith stopped a whole film
static inline float ang(float z,float x){return atan2(z,abs(x)+abs(z)<1e-12f?1e-6f:x);}
struct Cam{float px,py,pz,rx,ry,rz,ux,uy,uz,fx,fy,fz,f,cx,cy;};
static inline f3 ray(const uniform Cam &c,float x,float y){float a=(x-c.cx)/c.f,b=(c.cy-y)/c.f;f3 d={c.fx+a*c.rx+b*c.ux,c.fy+a*c.ry+b*c.uy,c.fz+a*c.rz+b*c.uz};return norm(d);}
// ---------- the sky: picture all round, 4 half floats, x = atan2(z,x)/2pi + turn, y = sqrt(height/90)
struct Sky{const uniform float*uniform p;int w,h;float turn,gain;};
static inline f3 skyat(const uniform Sky &S,f3 d){
  float e=asin(clamp(d.y,0.f,1.f))*.63661977f;float u=ang(d.z,d.x)*.1591549431f+S.turn;u-=floor(u);float x=u*S.w-.5f,y=sqrt(e)*S.h-.5f;y=clamp(y,0.f,(float)(S.h-1.001f));
  int xi=clamp((int)floor(x),-1,S.w-1),yi=(int)y;float fx=x-xi,fy=y-yi;int x0=xi<0?xi+S.w:xi,x1=xi+1>=S.w?xi+1-S.w:xi+1;
  #pragma ignore warning(perf)
  int a=(yi*S.w+x0)*3,b=(yi*S.w+x1)*3,c=a+S.w*3,e2=b+S.w*3;f3 o;
  #pragma ignore warning(perf)
  o.x=mix(mix(S.p[a],S.p[b],fx),mix(S.p[c],S.p[e2],fx),fy);
  #pragma ignore warning(perf)
  o.y=mix(mix(S.p[a+1],S.p[b+1],fx),mix(S.p[c+1],S.p[e2+1],fx),fy);
  #pragma ignore warning(perf)
  o.z=mix(mix(S.p[a+2],S.p[b+2],fx),mix(S.p[c+2],S.p[e2+2],fx),fy);
  return o*S.gain;}
export void sky_fill(uniform float out[],uniform int W,uniform int H,const uniform Cam &c,const uniform Sky &S,uniform int y0,uniform int y1,uniform int under){
  for(uniform int y=y0;y<y1;y++)foreach(x=0...W){f3 d=ray(c,x+.5f,y+.5f);bool use=under?d.y<.03f:d.y>-.01f;f3 o={0,0,0};cif(use){d.y=abs(d.y);o=skyat(S,d);}
    int i=(y*W+x)*3;
    #pragma ignore warning(perf)
    out[i]=o.x;
    #pragma ignore warning(perf)
    out[i+1]=o.y;
    #pragma ignore warning(perf)
    out[i+2]=o.z;}}
// ---------- a paper lantern.  its own space: y 0 (rim) to 1 (top), everything in heights of the lantern
struct Lan{float x,y,z;float m[9];     // place of the rim's middle; rows of m: its own axes in the world
  float size,fire,flick,seed;float tr,tg,tb;float dark;   // dark: how black the paper is when nothing burns
  float side;                         // +1: only what stands above the water, -1: only below, 0: all
  float ar,ag,ab,br,bg,bb;            // light from above, from below
  float wet,moonk,fade;};
static inline float prof(float y){float a=.265f+.095f*sin(1.5707963f*min(y/.60f,1.f));float t=sat((y-.60f)/.40f);float q=t*t;return a*sqrt(max(0.f,1-q*t*sqrt(t+1e-6f)*(1.f))) ;}
static inline float radius(float y,float c4){return prof(y)*(1.f+.030f*c4*ss(1.02f,.75f,y));}
static inline f4 tex4(const uniform float*uniform T,uniform int n,float u,float v){ // repeats
  u=(u-floor(u))*n;v=(v-floor(v))*n;int x=clamp((int)u,0,n-1),y=clamp((int)v,0,n-1);float a=u-x,b=v-y;int x1=x+1>=n?0:x+1,y1=y+1>=n?0:y+1;int i=(y*n+x)*4,j=(y*n+x1)*4,k=(y1*n+x)*4,l=(y1*n+x1)*4;f4 o;
  #pragma ignore warning(perf)
  o.x=mix(mix(T[i],T[j],a),mix(T[k],T[l],a),b);
  #pragma ignore warning(perf)
  o.y=mix(mix(T[i+1],T[j+1],a),mix(T[k+1],T[l+1],a),b);
  #pragma ignore warning(perf)
  o.z=mix(mix(T[i+2],T[j+2],a),mix(T[k+2],T[l+2],a),b);
  #pragma ignore warning(perf)
  o.w=mix(mix(T[i+3],T[j+3],a),mix(T[k+3],T[l+3],a),b);return o;}
static inline float dec(const uniform unsigned int8*uniform D,uniform int n,float u,float v){
  float x=clamp(u*n-.5f,0.f,n-1.01f),y=clamp(v*n-.5f,0.f,n-1.01f);int xi=(int)x,yi=(int)y;float a=x-xi,b=y-yi;int i=yi*n+xi;
  #pragma ignore warning(perf)
  float p=mix(mix((float)D[i],(float)D[i+1],a),mix((float)D[i+n],(float)D[i+n+1],a),b);return p*(1.f/127.5f);}
// rgba for a rectangle of dots; step = how many picture dots one of ours is
export void lantern(uniform float out[],uniform int w,uniform int h,uniform float X0,uniform float Y0,uniform float step,uniform int n,const uniform Cam &c,const uniform Lan &L,
    const uniform float*uniform paper,uniform int pn,const uniform unsigned int8*uniform D,uniform int dn){
  uniform float ox=c.px-L.x,oy=c.py-L.y,oz=c.pz-L.z,is=1.f/L.size;uniform f3 O={(L.m[0]*ox+L.m[1]*oy+L.m[2]*oz)*is,(L.m[3]*ox+L.m[4]*oy+L.m[5]*oz)*is,(L.m[6]*ox+L.m[7]*oy+L.m[8]*oz)*is};
  uniform float wn=1.f/(n*n);
  for(uniform int j=0;j<h;j++)foreach(i=0...w){f3 col={0,0,0};float al=0;
    for(uniform int s=0;s<n*n;s++){uniform float jx=((s%n)+.5f)/n,jy=((s/n)+.5f)/n;if(n>1){uniform float t=jx;jx=jx+(jy-.5f)*.45f/n;jy=jy-(t-.5f)*.45f/n;}
      f3 wd=ray(c,X0+(i+jx)*step,Y0+(j+jy)*step);f3 d={L.m[0]*wd.x+L.m[1]*wd.y+L.m[2]*wd.z,L.m[3]*wd.x+L.m[4]*wd.y+L.m[5]*wd.z,L.m[6]*wd.x+L.m[7]*wd.y+L.m[8]*wd.z};
      // cylinder and slab round it
      float A=d.x*d.x+d.z*d.z+1e-9f,B=O.x*d.x+O.z*d.z,C=O.x*O.x+O.z*O.z-.1521f;float q=B*B-A*C;if(q<=0)continue;q=sqrt(q);float t0=(-B-q)/A,t1=(-B+q)/A;float iy=1.f/(abs(d.y)<1e-6f?1e-6f:d.y);float ya=-O.y*iy,yb=(1.f-O.y)*iy;
      t0=max(t0,min(ya,yb));t1=min(t1,max(ya,yb));t0=max(t0,.02f);if(t1<=t0)continue;
      f3 p=O+d*t0;float r=sqrt(p.x*p.x+p.z*p.z);bool ins=(p.y<.004f)&&(r<.262f);float t=t0,sg=ins?-1.f:1.f;bool hit=false;
      for(uniform int k=0;k<22;k++){p=O+d*t;float r2=p.x*p.x+p.z*p.z+1e-9f;r=sqrt(r2);float cc=(p.x*p.x-p.z*p.z)/r2;float c4=2*cc*cc-1;float f=(r-radius(p.y,c4))*sg;if(f<.0011f){hit=true;break;}t+=max(f*.74f,.0008f);if(t>t1)break;}
      // the flame, wherever the look passes close to it
      f3 fl0={0,.045f,0};float fh=.115f*(.85f+.3f*L.flick);float yy=clamp(-(dot(O,d)-0.f),0.f,1e6f);
      // closest approach between the look and the wick's line
      float bb=d.y,oyy=O.y;float dn2=1.f-bb*bb;float od=dot(O,d);float sc=(dn2>1e-5f)?clamp((oyy-bb*od)/dn2,.03f,.05f+fh):.06f;float tc=bb*sc-od;f3 pc=O+d*tc;float dx=pc.x,dy=pc.y-sc,dz=pc.z;float fd=sqrt(dx*dx+dy*dy+dz*dz);
      if(!hit)continue;
      float wy=L.y+L.size*(L.m[1]*p.x+L.m[4]*p.y+L.m[7]*p.z);if(L.side>.5f&&wy<0)continue;if(L.side<-.5f&&wy>0)continue;
      // the skin
      float phi=ang(p.z,p.x),rp=max(r,.02f);float c4=cos(4*phi);float e=.004f;float slope=(prof(min(p.y+e,.999f))-prof(p.y-e))/(2*e);slope=clamp(slope,-6.f,2.f);f3 N={p.x/rp,-slope,p.z/rp};N=norm(N);
      f4 P=tex4(paper,pn,phi*.1591549f*1.9f+L.seed,p.y*.85f+L.seed*3.7f);f4 P2=tex4(paper,pn,phi*.1591549f*6.f+L.seed*1.7f,p.y*2.7f);
      f3 T1={-p.z/rp,0,p.x/rp};float crump=.11f;f3 Nb=N+T1*(P.y*crump)+v3(0,1,0)*(P.z*crump);Nb=norm(Nb);
      float thin=max(.25f,P.x*.55f+P2.x*.45f);
      // seams, hoops
      float a4=phi*.63661977f;float se=abs(a4-floor(a4)-.5f)*2.f*rp*.785f;thin*=1-.42f*ss(.012f,.006f,se);thin*=1-.24f*ss(.0045f,.002f,abs(p.y-.60f));
      float rim=ss(.026f,.020f,p.y);
      // the painted moon, on two sides
      float pf=phi*.31830989f;pf=pf-floor(pf);float u=(.5f-pf)*PI*.352f/.56f+.5f,v=(.875f-p.y)/.56f;float ink=1;
      if(D!=NULL&&u>.002f&&u<.998f&&v>.002f&&v<.998f){ink=dec(D,dn,u,v);if(L.moonk>2.5f){if(ink>1)ink=1+(ink-1)*sat(L.moonk-3);}else ink=mix(1.f,ink,min(L.moonk,1.f));}   // moonk 3 to 4: a ring of fire that can be turned up
      if(ins)ink=mix(1.f,ink,.5f);
      // light of the fire on the inside of the paper
      f3 lp={p.x,p.y-.085f,p.z};float d2=dot(lp,lp);f3 ld=lp*rsqrt(d2);float ct=abs(dot(ld,Nb));float near=(.25f+.75f*ct)/(d2+.030f);
      float body=near*.034f+.155f*ex(-p.y*2.0f)+.030f;
      // the fire itself, blurred by the paper
      float gl=ex(-fd*fd/(.0040f))*1.1f+ex(-fd/.060f)*.55f;
      float bright=(body*(1+1.05f*(dot(ld,Nb)-dot(ld,N))+.10f*P.y)+(ins?0.f:gl*.55f))*thin*L.fire*(.92f+.16f*L.flick)*.62f;
      // deeper paper is redder: hue follows how much gets through
      float k=sat(bright*1.25f);f3 deep={1.f,.170f,.014f},mid={1.f,.350f,.055f},hot={1.f,.66f,.27f};f3 hue=k<.5f?mix3(deep,mid,k*2):mix3(mid,hot,k*2-1);
      f3 tint={L.tr,L.tg,L.tb};float lit=max(ink-1.f,0.f);f3 white={1.f,.90f,.74f};hue=hue*tint;uniform float copper=L.moonk<=2.5f?clamp(L.moonk-1.f,0.f,1.f):0.f;hue=mix3(hue,white,sat(lit*1.05f)*.62f*(1-copper));if(copper>0){f3 cu=mix3(v3(1.f,.050f,.016f),v3(1.f,.30f,.10f),sat(lit*1.15f));float on=copper*sat(lit*14.f);hue=mix3(hue,cu,on);bright*=1-on*(.66f-.16f*sat(lit));}   // moonk 1 to 2: the moon in the shadow of the earth
      float shade=ink<1.f?pow(max(ink,.02f),1.25f):1.f+lit*1.75f*(1-.55f*copper);f3 o=hue*(bright*shade);
      if(ink<1.f){o.z+=bright*(1-ink)*.05f;o.y+=bright*(1-ink)*.012f;}
      if(ins)o=o*2.1f;
      // light from outside on the paper
      f3 Nw={L.m[0]*Nb.x+L.m[3]*Nb.y+L.m[6]*Nb.z,L.m[1]*Nb.x+L.m[4]*Nb.y+L.m[7]*Nb.z,L.m[2]*Nb.x+L.m[5]*Nb.y+L.m[8]*Nb.z};float hu=.5f+.5f*Nw.y;float ab=(.40f+.10f*P.w)*min(ink,1.15f)*(1-.35f*L.wet);
      f3 amb={mix(L.br,L.ar,hu),mix(L.bg,L.ag,hu),mix(L.bb,L.ab,hu)};o=o+amb*(ab*(ins?.5f:1.f));
      float ndv=abs(dot(N,d));if(!ins&&L.wet>0){float F=.04f+.5f*pow(1-ndv,4.f);o=o+amb*(F*L.wet*2.2f);}
      if(!ins)o=o*(1+.35f*pow(1-ndv,3.f)*0.f)*(.80f+.20f*sqrt(ndv));      // at a slant there is more paper to get through
      if(rim>0){f3 bam={.10f,.055f,.022f};f3 q2=amb*.4f+bam*(L.fire*(ins?1.6f:.5f));o=mix3(o,q2,rim);}
      // the open flame, seen through the mouth
      if(ins){float ty=sat((sc-.03f)/fh);float fr=.030f*(1-ty*ty*.9f)*(.6f+.8f*sqrt(ty+.05f));float core=ex(-min(pow(max(fd/max(fr,.004f),.001f),2.2f),40.f));f3 fc={1.f,.70f,.34f};o=o+fc*(core*7.f*L.fire)+v3(1.f,.45f,.12f)*(ex(-fd/.05f)*.9f*L.fire);
        float ty2=(.028f-O.y)*iy;f3 pw=O+d*ty2;float rw=sqrt(pw.x*pw.x+pw.z*pw.z);if(ty2>t0&&ty2<t){float wire=max(ss(.004f,.002f,abs(pw.x)),ss(.004f,.002f,abs(pw.z)));wire=max(wire,ss(.044f,.040f,rw));if(rw<.262f)o=o*(1-.85f*wire);}}
      col=col+o;al+=1;}
    f4 v={col.x*wn*L.fade,col.y*wn*L.fade,col.z*wn*L.fade,al*wn*L.fade};int q=(j*w+i)*4;
    #pragma ignore warning(perf)
    out[q]=v.x;
    #pragma ignore warning(perf)
    out[q+1]=v.y;
    #pragma ignore warning(perf)
    out[q+2]=v.z;
    #pragma ignore warning(perf)
    out[q+3]=v.w;}}
// ---------- light of all lanterns on points of the ground (flat list of points x,z): r g b and the direction it comes from
export void ground_light(const uniform float xs[],const uniform float zs[],uniform int n,uniform float out[],const uniform float L[],uniform int m){ // L: x y z r g b (power)
  foreach(i=0...n){float X=xs[i],Z=zs[i];f3 e={0,0,0};float lx=0,lz=0,lw=0;for(uniform int k=0;k<m;k++){uniform const float*uniform q=L+k*6;float dx=q[0]-X,dz=q[2]-Z;uniform float y=max(q[1],.05f)+.10f;float d2=dx*dx+dz*dz+y*y;float id=rsqrt(d2);float w=y*id*id*id;e.x+=q[3]*w;e.y+=q[4]*w;e.z+=q[5]*w;float u=w*q[4];lx+=dx*id*u;lz+=dz*id*u;lw+=u;}
    lw=1.f/(lw+1e-9f);out[i]=e.x;out[i+n]=e.y;out[i+2*n]=e.z;out[i+3*n]=lx*lw;out[i+4*n]=lz*lw;}}
// ---------- the water: two centimetres over salt
struct Wat{float x0,z0,size;int n;float amp;   // the moving patch: corner, side, dots; amp of the breath of wind
  float t,r0,floor,ax,ay,az;float caus,haze,hr,hg,hb;float tx,tz,tc,ts,shade,rough;const uniform float*uniform rim;const uniform float*uniform col;};  // tx.. the truck, for the shadow under it
static inline f3 grid(const uniform float*uniform G,uniform int n,float u,float v){float x=clamp(u*n-.5f,0.f,n-1.01f),y=clamp(v*n-.5f,0.f,n-1.01f);int xi=(int)x,yi=(int)y;float a=x-xi,b=y-yi;int i=(yi*n+xi)*3,j=i+3,k=i+n*3,l=k+3;f3 o;
  #pragma ignore warning(perf)
  o.x=mix(mix(G[i],G[j],a),mix(G[k],G[l],a),b);
  #pragma ignore warning(perf)
  o.y=mix(mix(G[i+1],G[j+1],a),mix(G[k+1],G[l+1],a),b);
  #pragma ignore warning(perf)
  o.z=mix(mix(G[i+2],G[j+2],a),mix(G[k+2],G[l+2],a),b);return o;}
static inline f3 samp3(const uniform float*uniform U,uniform int W,uniform int H,float x,float y){x=clamp(x-.5f,0.f,W-1.01f);y=clamp(y-.5f,0.f,H-1.01f);int xi=(int)x,yi=(int)y;float a=x-xi,b=y-yi;int i=(yi*W+xi)*3,j=i+3,k=i+W*3,l=k+3;f3 o;
  #pragma ignore warning(perf)
  o.x=mix(mix(U[i],U[j],a),mix(U[k],U[l],a),b);
  #pragma ignore warning(perf)
  o.y=mix(mix(U[i+1],U[j+1],a),mix(U[k+1],U[l+1],a),b);
  #pragma ignore warning(perf)
  o.z=mix(mix(U[i+2],U[j+2],a),mix(U[k+2],U[l+2],a),b);return o;}
// one look into the world below, from P the way E.  far: how far we think it goes.  w.rim: how far the bodies are (3000: none).  if a body begins or ends where the look arrives, it is asked again: so the outline of a mirrored truck stays whole, however the water shakes it
static inline f3 below(const uniform float*uniform U,const uniform float*uniform UD,uniform int UW,uniform int UH,uniform int mx,uniform int my,const uniform Cam &c,const uniform Wat &w,f3 P,f3 E,float far,bool on,float t,float ox,float oy){
  f3 Q=P+E*far;f3 e={Q.x-c.px,Q.y-c.py,Q.z-c.pz};float zz=max(e.x*c.fx+e.y*c.fy+e.z*c.fz,.01f);float ax=c.cx+c.f*(e.x*c.rx+e.y*c.ry+e.z*c.rz)/zz+mx+ox;float ay=c.cy-c.f*(e.x*c.ux+e.y*c.uy+e.z*c.uz)/zz+my+oy;int j=clamp((int)ay,0,UH-1)*UW+clamp((int)ax,0,UW-1);
  #pragma ignore warning(perf)
  float b1=w.rim[j];bool on1=b1<2999.f;float g0=t/(t+far);
  if(on1!=on||on&&abs(t/max(b1,t)-g0)>.05f){
    #pragma ignore warning(perf)
    float f1=max(UD[j]-t,.02f);if(on1)f1=max(b1-t,.02f);Q=P+E*f1;e=v3(Q.x-c.px,Q.y-c.py,Q.z-c.pz);zz=max(e.x*c.fx+e.y*c.fy+e.z*c.fz,.01f);float bx=c.cx+c.f*(e.x*c.rx+e.y*c.ry+e.z*c.rz)/zz+mx+ox;float by=c.cy-c.f*(e.x*c.ux+e.y*c.uy+e.z*c.uz)/zz+my+oy;j=clamp((int)by,0,UH-1)*UW+clamp((int)bx,0,UW-1);
    #pragma ignore warning(perf)
    float b2=w.rim[j];if(f1<far||(b2<2999.f)==on1){ax=bx;ay=by;}}
  return samp3(U,UW,UH,ax,ay);}
// does a body begin or end at the dots beside this one?  then every look asks at a place of its own, up to one dot away, and the border falls softly
static inline bool seam_at(const uniform Wat &w,uniform int UW,uniform int UH,float sx,float sy,bool on){int a=clamp((int)sx,1,UW-2),b=clamp((int)sy,1,UH-2)*UW;
  #pragma ignore warning(perf)
  float m1=w.rim[b+a-1],m2=w.rim[b+a+1];
  #pragma ignore warning(perf)
  float m3=w.rim[b-UW+a],m4=w.rim[b+UW+a];return (m1<2999.f)!=on||(m2<2999.f)!=on||(m3<2999.f)!=on||(m4<2999.f)!=on;}
static inline f3 below_soft(const uniform float*uniform U,const uniform float*uniform UD,uniform int UW,uniform int UH,uniform int mx,uniform int my,const uniform Cam &c,const uniform Wat &w,f3 P,f3 E,float far,bool on,float t,bool seam,float sx,float sy,uniform int k){
  float ox=0,oy=0;if(seam){uniform float jx=k*.7548777f+.5f,jy=k*.5698403f+.5f;jx=2*(jx-floor(jx))-1;jy=2*(jy-floor(jy))-1;ox=jx;oy=jy;int j=clamp((int)(sy+oy),0,UH-1)*UW+clamp((int)(sx+ox),0,UW-1);
    #pragma ignore warning(perf)
    float b=w.rim[j];on=b<2999.f;
    #pragma ignore warning(perf)
    float f=UD[j];far=max((on?b:f)-t,.02f);}
  return below(U,UD,UW,UH,mx,my,c,w,P,E,far,on,t,ox,oy);}
// do the looks of this dot come past a body at all?  if not, everything stays as simple as it was
static inline bool body_near(const uniform Wat &w,uniform int UW,uniform int my,const uniform Cam &c,f3 P,f3 D,float far,float sg,float sx,float sy){int b=clamp((int)sx,0,UW-1)>>5;
  #pragma ignore warning(perf)
  float lo=w.col[b*2],hi=w.col[b*2+1];if(lo>hi)return false;float r0=sy,r1=sy;
  for(uniform int k=0;k<2;k++){f3 E1=D;E1.y=min(D.y+sg*(k*2-1)*2.45f,-.0005f);E1=norm(E1);f3 e={P.x+E1.x*far-c.px,P.y+E1.y*far-c.py,P.z+E1.z*far-c.pz};float zz=max(e.x*c.fx+e.y*c.fy+e.z*c.fz,.01f);float y=c.cy-c.f*(e.x*c.ux+e.y*c.uy+e.z*c.uz)/zz+my;r0=min(r0,y);r1=max(r1,y);}
  return r1>=lo-3&&r0<=hi+3;}
export void water(uniform float out[],uniform int W,uniform int H,uniform int y0,uniform int y1,const uniform Cam &c,const uniform Wat &w,
    const uniform float*uniform U,const uniform float*uniform UD,uniform int UW,uniform int UH,uniform int mx,uniform int my,    // the world below, with a margin
    const uniform float*uniform const uniform G[],uniform int levels,const uniform float*uniform const uniform salt[],uniform int sn,uniform int slev,
    const uniform float*uniform E,uniform int EW,uniform int EH,uniform float estep){
  for(uniform int y=y0;y<y1;y++)foreach(x=0...W){f3 d=ray(c,x+.5f,y+.5f);if(d.y>=-1e-4f)continue;float t=c.py/-d.y;f3 P={c.px+d.x*t,0,c.pz+d.z*t};float cs=-d.y;
    float fp=t/c.f,fl=fp/max(cs,1e-3f);float fm=sqrt(fp*fl);
    // slopes: the patch that moves, and a breath of wind everywhere
    float gx=0,gz=0,lap=0,lost=0;float u=(P.x-w.x0)/w.size,v=(P.z-w.z0)/w.size;float ins=ss(0.f,.06f,u)*ss(1.f,.94f,u)*ss(0.f,.06f,v)*ss(1.f,.94f,v);
    if(ins>0){float lv=clamp((1.442695f*log(max(fm*w.n/w.size,1e-4f)))+.2f,0.f,levels-1.01f);int li=(int)lv;f3 a={0,0,0},b={0,0,0};for(uniform int q=0;q<levels;q++){if(li==q)a=grid(G[q],w.n>>q,u,v);if(li+1==q)b=grid(G[q],w.n>>q,u,v);}a=mix3(a,b,lv-li);gx=a.x*ins;gz=a.y*ins;lap=a.z*ins;}
    if(w.amp>0){static const uniform float kx[8]={3.1,-2.2,5.3,1.4,-7.7,9.6,12.9,-16.4},kz[8]={1.7,4.1,-3.6,7.9,5.2,-8.8,11.3,9.1};uniform float ph=0;for(uniform int q=0;q<8;q++){uniform float k=sqrt(kx[q]*kx[q]+kz[q]*kz[q]);float at=ex(-k*k*fl*fl*1.15f);lost+=w.amp*w.amp/k*(1-at*at)*.5f;float s=cos(kx[q]*P.x+kz[q]*P.z-sqrt(9.8f*k*.25f)*w.t+q*1.9f+1.3f*sin(.21f*P.x*kz[q]*.3f+.17f*P.z+q))*w.amp*at/sqrt(k);gx+=s*kx[q]/k;gz+=s*kz[q]/k;}}
    f3 N={-gx,1,-gz};N=norm(N);float nd=dot(N,d);f3 r=d-N*(2*nd);r.y=max(r.y,.002f);r=norm(r);
    // look the same way into the world below
    f3 D;D.x=r.x;D.y=-r.y;D.z=r.z;float sx=x+.5f+mx,sy=y+.5f+my;int ui=((int)sy*UW+(int)sx);
    #pragma ignore warning(perf)
    float far=max(UD[ui]-t,.02f);float far0=far;float farm=far;int jm=ui;
    for(uniform int it=0;it<2;it++){f3 Q=P+D*far;f3 e={Q.x-c.px,Q.y-c.py,Q.z-c.pz};float zz=max(e.x*c.fx+e.y*c.fy+e.z*c.fz,.01f);sx=c.cx+c.f*(e.x*c.rx+e.y*c.ry+e.z*c.rz)/zz+mx;sy=c.cy-c.f*(e.x*c.ux+e.y*c.uy+e.z*c.uz)/zz+my;
      if(it==0){int a=clamp((int)sx,0,UW-1),b=clamp((int)sy,0,UH-1);
        #pragma ignore warning(perf)
        float f2_=max(UD[b*UW+a]-t,.02f);farm=f2_;jm=b*UW+a;far=min(far,f2_)*.5f+f2_*.5f;}}
    bool on=false;bool rim=false;if(w.hr>.5f){                                                  // does this dot see a body, and is it near where one ends
      #pragma ignore warning(perf)
      float b0=w.rim[ui];on=b0<2999.f;int j=clamp((int)sy,0,UH-1)*UW+clamp((int)sx,0,UW-1);
      #pragma ignore warning(perf)
      float b1=w.rim[j];
      #pragma ignore warning(perf)
      float b2=w.rim[jm];rim=(b1<2999.f)!=on||(b2<2999.f)!=on||on&&abs(t/(t+farm)-t/(t+far0))>.05f;if(rim)far=far0;}
    f3 M;if(rim)M=below(U,UD,UW,UH,mx,my,c,w,P,D,far,on,t,0.f,0.f);else M=samp3(U,UW,UH,sx,sy);if(w.rough>0){float sg=w.rough*sqrt(sat(fl*2.2f+.15f));sg=sqrt(sg*sg+lost*.55f);float jt=frac_((x+.5f)*.7548777f+(y+.5f)*.5698403f)*.36f-.18f;f3 a={0,0,0};float wt=0;bool nb=false;if(w.hr>.5f)nb=body_near(w,UW,my,c,P,D,far,sg,x+.5f+mx,y+.5f+my);
      cif(nb){bool seam=seam_at(w,UW,UH,x+.5f+mx,y+.5f+my,on);for(uniform int k=0;k<21;k++){float o=((uniform float)k-10.f+jt)*.24f;float g=ex(-.5f*o*o);f3 E1=D;E1.y=min(D.y+sg*o,-.0005f);E1=norm(E1);a=a+below_soft(U,UD,UW,UH,mx,my,c,w,P,E1,far,on,t,seam,x+.5f+mx,y+.5f+my,k)*g;wt+=g;}}
      else for(uniform int k=0;k<21;k++){float o=((uniform float)k-10.f+jt)*.24f;float g=ex(-.5f*o*o);f3 E1=D;E1.y=min(D.y+sg*o,-.0005f);E1=norm(E1);f3 Q=P+E1*far;f3 e={Q.x-c.px,Q.y-c.py,Q.z-c.pz};float zz=max(e.x*c.fx+e.y*c.fy+e.z*c.fz,.01f);float ax=c.cx+c.f*(e.x*c.rx+e.y*c.ry+e.z*c.rz)/zz+mx;float ay=c.cy-c.f*(e.x*c.ux+e.y*c.uy+e.z*c.uz)/zz+my;a=a+samp3(U,UW,UH,ax,ay)*g;wt+=g;}M=a*(1.f/wt);}float F=w.r0+(1-w.r0)*pow(1-sat(-nd),3.2f);
    // the salt under it
    f3 o=M*F;float fr=(1-F)*w.floor;
    if(fr>.001f){float su=(P.x-gx*.15f)/20.f,sv=(P.z-gz*.15f)/20.f;float lv=clamp((1.442695f*log(max(fm*sn/20.f,1e-4f))),0.f,slev-1.01f);int li=(int)lv;f4 a={0,0,0,0},b={0,0,0,0};for(uniform int q=0;q<slev;q++){if(li==q)a=tex4(salt[q],sn>>q,su,sv);if(li+1==q)b=tex4(salt[q],sn>>q,su,sv);}float m=lv-li;a=a+(b-a)*m;
      float ex_=clamp((x+.5f)/estep-.5f,0.f,EW-1.01f),ey=clamp((y+.5f)/estep-.5f,0.f,EH-1.01f);int xi=(int)ex_,yi=(int)ey;float fa=ex_-xi,fb=ey-yi;uniform int n=EW*EH;int i=yi*EW+xi;float g[5];for(uniform int q=0;q<5;q++){
        #pragma ignore warning(perf)
        g[q]=mix(mix(E[i+q*n],E[i+1+q*n],fa),mix(E[i+EW+q*n],E[i+EW+1+q*n],fa),fb);}
      float rel=max(.12f,1-1.25f*(a.y*g[3]+a.z*g[4]));float cau=clamp(1-lap*w.caus,.35f,3.2f);
      float bx=(P.x-w.tx)*w.tc+(P.z-w.tz)*w.ts,bz=-(P.x-w.tx)*w.ts+(P.z-w.tz)*w.tc;float qx=max(abs(bx)-1.9f,0.f)/.8f,qz=max(abs(bz)-.75f,0.f)/.6f;float sh=1-w.shade*ex(-(qx*qx+qz*qz));
      o.x+=fr*a.x*(g[0]*rel*cau+w.ax)*sh;o.y+=fr*a.x*.94f*(g[1]*rel*cau+w.ay)*sh;o.z+=fr*a.x*.86f*(g[2]*rel*cau+w.az)*sh;}
    // a little breath over the water, far away
    float hz=(1-ex(-t*w.haze))*ex(-cs*30.f)*0.f;o.x=mix(o.x,w.hr,hz);o.y=mix(o.y,w.hg,hz);o.z=mix(o.z,w.hb,hz);
    int i=(y*W+x)*3;
    #pragma ignore warning(perf)
    out[i]=o.x;
    #pragma ignore warning(perf)
    out[i+1]=o.y;
    #pragma ignore warning(perf)
    out[i+2]=o.z;}}
// ---------- the truck's skin.  G: per dot N(3) P(3) albedo(3) ao, mat; props per material: metal rough clear clearR emr emg emb spec
export void skin(uniform float out[],const uniform float G[],uniform int n,const uniform int mat[],const uniform float props[],const uniform Cam &c,const uniform Sky &S,const uniform Sky &S2,const uniform Sky &S3,const uniform float L[],uniform int m,const uniform float sh[],uniform float under,uniform float mirror){
  foreach(i=0...n){int id=mat[i];if(id<0)continue;
    #pragma ignore warning(perf)
    f3 N={G[i*10],G[i*10+1],G[i*10+2]},P={G[i*10+3],G[i*10+4],G[i*10+5]},al={G[i*10+6],G[i*10+7],G[i*10+8]};
    #pragma ignore warning(perf)
    float ao=G[i*10+9];
    #pragma ignore warning(perf)
    float metal=props[id*8],rough=props[id*8+1],clr=props[id*8+2],cr=props[id*8+3],er=props[id*8+4],eg=props[id*8+5],eb=props[id*8+6],spec=props[id*8+7];
    // everything is lit in the world above; the copy under the water is only looked at from below
    f3 V={P.x-c.px,P.y-under*c.py,P.z-c.pz};V=norm(V);float nv=-dot(N,V);if(nv<0){N=N*-1.f;nv=-nv;}
    f3 r=V+N*(2*nv);float low=r.y<0?1.f:0.f;f3 R=r;R.y=abs(R.y);
    f3 dif={0,0,0},sp={0,0,0},cc={0,0,0};float k1=1.f/(rough*rough*rough*rough*.5f+.0025f),k2=1.f/(cr*cr*cr*cr*.5f+.0006f);
    for(uniform int q=0;q<m;q++){uniform const float*uniform l=L+q*6;f3 e={l[0]-P.x,l[1]+.35f-P.y,l[2]-P.z};float d2=dot(e,e)+.12f;float id2=1.f/d2;e=e*sqrt(id2);float nl=dot(N,e);float w=(max(nl,0.f)*.85f+.15f*max(nl*.5f+.5f,0.f))*id2;dif.x+=w*l[3];dif.y+=w*l[4];dif.z+=w*l[5];
      f3 e2={l[0]-P.x,(low>.5f?l[1]+.35f+P.y:l[1]+.35f-P.y),l[2]-P.z};float d3=dot(e2,e2)+.12f;float i3=1.f/d3;e2=e2*sqrt(i3);float cd=1-dot(R,e2);float ang=.10f*i3;float a1=1.f/(1.f/k1+ang),a2=1.f/(1.f/k2+ang);float x1=ex(-min(cd*a1,60.f))*a1*i3,x2=ex(-min(cd*a2,60.f))*a2*i3;sp.x+=x1*l[3];sp.y+=x1*l[4];sp.z+=x1*l[5];cc.x+=x2*l[3];cc.y+=x2*l[4];cc.z+=x2*l[5];}
    float lk=low>.5f?mirror:1.f;
    f3 ir={sh[0]+sh[3]*N.y+sh[6]*N.x+sh[9]*N.z,sh[1]+sh[4]*N.y+sh[7]*N.x+sh[10]*N.z,sh[2]+sh[5]*N.y+sh[8]*N.x+sh[11]*N.z};ir.x=max(ir.x,0.f);ir.y=max(ir.y,0.f);ir.z=max(ir.z,0.f);
    f3 s1=skyat(S,R),s2=skyat(S2,R),s3=skyat(S3,R);float q1=sat(rough*2.5f);f3 es=q1<.5f?mix3(s1,s2,q1*2):mix3(s2,s3,q1*2-1);
    float F0=.04f*spec;float fz=pow(1-sat(nv),5.f);f3 f0={mix(F0,al.x,metal),mix(F0,al.y,metal),mix(F0,al.z,metal)};f3 fr=f0+(1-f0)*(fz*(1-rough)*(1-rough));float so=sat(ao*1.3f);
    f3 o=al*(1-metal)*(dif*(.32f*ao)+ir*ao)+fr*(es+sp*.16f)*(lk*so);float cf=clr*(.04f+.96f*fz);o=o*(1-cf)+(s1+cc*.16f)*(cf*lk*so);
    o.x+=er;o.y+=eg;o.z+=eb;out[i*3]=o.x;out[i*3+1]=o.y;out[i*3+2]=o.z;}}
// ---------- developing: light to a picture
static inline float film(float x){x=max(x,0.f);return (x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f);}
static inline unsigned int hash(unsigned int x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
export void develop(const uniform float src[],uniform int W,uniform int H,uniform int y0,uniform int y1,const uniform float*uniform B,uniform int BW,uniform int BH,uniform unsigned int8 out[],uniform float ex_,uniform float glow,uniform float vig,uniform float grain,uniform unsigned int seed,uniform float fade,uniform float satu,uniform float lift){
  uniform float sx=(uniform float)BW/W,sy=(uniform float)BH/H;
  for(uniform int y=y0;y<y1;y++)foreach(x=0...W){int i=(y*W+x)*3;f3 c;
    #pragma ignore warning(perf)
    c.x=src[i];
    #pragma ignore warning(perf)
    c.y=src[i+1];
    #pragma ignore warning(perf)
    c.z=src[i+2];
    f3 b=samp3(B,BW,BH,(x+.5f)*sx,(y+.5f)*sy);c=c*(1-glow*.35f)+b*glow;float u=(x+.5f)/W-.5f,v=((y+.5f)/H-.5f)*.72f;float r2=u*u+v*v;c=c*(ex_*(1-vig*ss(.02f,.40f,r2)));
    float l=dot(c,v3(.25f,.65f,.10f));c=mix3(v3(1,1,1)*l,c,satu);
    // bright colours go towards white the way film does it
    f3 o={film(c.x*.98f+.012f*c.y+l*.012f),film(c.y*.965f+.030f*c.x+l*.010f),film(c.z*.955f+.020f*c.x+.020f*c.y+l*.012f)};
    o.x=sat(o.x);o.y=sat(o.y);o.z=sat(o.z);float lu=.3f*o.x+.6f*o.y+.1f*o.z;
    unsigned int h1=hash((unsigned int)i+seed*7919u),h2=hash(h1),h3=hash(h2);float g1=((h1&0xffff)+(h1>>16))*(1.f/65535.f)-1.f,g2=((h2&0xffff)+(h2>>16))*(1.f/65535.f)-1.f,g3=((h3&0xffff)+(h3>>16))*(1.f/65535.f)-1.f;float ga=grain*(.35f+1.3f*sqrt(lu)*(1-lu*.8f));
    f3 p={pow(o.x+lift*(1-o.x),.45454545f),pow(o.y+lift*(1-o.y),.45454545f),pow(o.z+lift*(1-o.z),.45454545f)};p=p*fade;
    int R=clamp((int)(p.x*255.f+(g1*.8f+g2*.2f)*ga+g1*.5f+.5f),0,255),Gg=clamp((int)(p.y*255.f+(g1*.8f+g2*.2f)*ga+g2*.5f+.5f),0,255),Bb=clamp((int)(p.z*255.f+(g1*.8f+g3*.2f)*ga+g3*.5f+.5f),0,255);
    #pragma ignore warning(perf)
    out[i]=(unsigned int8)R;
    #pragma ignore warning(perf)
    out[i+1]=(unsigned int8)Gg;
    #pragma ignore warning(perf)
    out[i+2]=(unsigned int8)Bb;}}

// ---------- the whale: a wet animal with the night inside.  G per dot: N P along round kind
static inline float h1(int a,int b){unsigned int x=hash((unsigned int)a*73856093u^(unsigned int)b*19349663u);return (x&0xffffff)*(1.f/16777216.f);}
static inline float vn(float x,float y){float ix=floor(x),iy=floor(y);float a=x-ix;float b=y-iy;a=a*a*(3-2*a);b=b*b*(3-2*b);int i=(int)ix;int j=(int)iy;return mix(mix(h1(i,j),h1(i+1,j),a),mix(h1(i,j+1),h1(i+1,j+1),a),b);}
export void whaleskin(uniform float out[],const uniform float G[],uniform int n,const uniform int mat[],const uniform Cam &c,const uniform Sky &S,const uniform Sky &S2,const uniform float L[],uniform int m,const uniform float sh[],uniform float under,uniform float scale,uniform float glow,uniform float t,uniform float wave,uniform float lit,const uniform float hue[]){
  foreach(i=0...n){if(mat[i]<0)continue;
    #pragma ignore warning(perf)
    f3 N={G[i*9],G[i*9+1],G[i*9+2]};
    #pragma ignore warning(perf)
    f3 P={G[i*9+3],G[i*9+4],G[i*9+5]};
    #pragma ignore warning(perf)
    float s=G[i*9+6];
    #pragma ignore warning(perf)
    float th=G[i*9+7];
    #pragma ignore warning(perf)
    float kind=G[i*9+8];
    f3 V={P.x-c.px,P.y-under*c.py,P.z-c.pz};float dist=len(V);V=norm(V);float nv=-dot(N,V);if(nv<0){N=N*-1.f;nv=-nv;}
    f3 r=V+N*(2*nv);f3 R=r;R.y=abs(R.y);float low=r.y<0?.5f:1.f;
    bool body=kind<.5f;float belly=body?ss(1.75f,2.35f,abs(th)):(kind<1.5f?.75f*ss(.45f,.55f,th)+.15f:.25f);float px=dist/(c.f*scale);
    // the hide: slate on top, pale below, scars and grooves
    float g1=vn(s*2.1f+kind*17,th*3.1f);float g2=vn(s*9.f,th*13.f+kind*5);float pl=0;if(body){float w=cos(th*30.f);pl=belly*ss(7.5f,5.f,s)*ss(-4.7f,-3.9f,s)*w;}
    float alb=mix(.035f,.24f,belly)*(.72f+.40f*g1+.25f*g2)*(1+.35f*pl);f3 al={alb*.86f,alb*.95f,alb*1.12f};
    f3 dif={0,0,0};f3 sp={0,0,0};
    for(uniform int q=0;q<m;q++){uniform const float*uniform l=L+q*6;f3 e={l[0]-P.x,l[1]+.35f-P.y,l[2]-P.z};float d2=dot(e,e)+.3f;float id2=1.f/d2;e=e*sqrt(id2);float nl=dot(N,e);float w=max(nl*.8f+.2f,0.f)*id2;dif.x+=w*l[3];dif.y+=w*l[4];dif.z+=w*l[5];float cd=1-dot(R,e);float x1=ex(-min(cd*60.f,60.f))*60.f*id2;sp.x+=x1*l[3];sp.y+=x1*l[4];sp.z+=x1*l[5];}
    f3 ir={sh[0]+sh[3]*N.y,sh[1]+sh[4]*N.y,sh[2]+sh[5]*N.y};float fz=pow(max(1-sat(nv),.001f),4.f);f3 es=mix3(skyat(S2,R),skyat(S,R),.35f);
    f3 o=al*(dif*.32f*lit+ir*(1+1.2f*belly))+(es*low+sp*.05f*lit)*(.05f+.75f*fz);
    // the night inside: stars that sit in the hide, a milky way along the flank
    float u=s*1.25f;float v=(body?th*2.6f:th*3.4f)+kind*31;float dark=1-.55f*belly;f3 em={0,0,0};
    for(uniform int o_=0;o_<3;o_++){uniform float f_=o_==0?1.6f:o_==1?3.7f:8.2f;float x=u*f_+o_*7.3f;float y=v*f_+o_*3.1f;int a=(int)floor(x);int b=(int)floor(y);float k=h1(a+o_*131,b);float cx=a+.2f+.6f*h1(a,b+977);float cy=b+.2f+.6f*h1(a+313,b);float d2=((x-cx)*(x-cx)+(y-cy)*(y-cy))/(f_*f_);float rr=.010f+.017f*k*k*k*(o_==0?1.7f:1.f);float r2=rr*rr+px*px*.45f;float amp=ss(o_==0?.62f:.70f,1.f,k)*(o_==0?2.0f:o_==1?.85f:.45f)*rr*rr/r2;float tw=.65f+.35f*sin(t*(1.5f+3*k)+k*60);float e=amp*tw*ex(-d2/r2);float w=h1(a+71,b+5);em.x+=e*(.62f+.38f*w);em.y+=e*(.82f+.05f*w);em.z+=e*(1.05f-.35f*w);}
    float way=vn(u*.55f+3,v*.9f)*.55f+vn(u*1.6f,v*2.3f)*.30f+vn(u*4.1f,v*5.7f)*.15f;float bq=(abs(th)-1.25f)/.55f;float band=ex(-bq*bq);way=ss(.38f,.80f,way)*(body?band*.8f+.2f:.35f);em.x+=way*.085f*hue[0];em.y+=way*.085f*hue[1];em.z+=way*.085f*hue[2];
    // light that runs along her with the music, in the grooves and along the edges of the fins
    float rq=(s-wave)/1.1f;float run=ex(-min(rq*rq,60.f));float gr=body?belly*ss(7.5f,5.f,s)*ss(-4.8f,-3.6f,s)*pow(max(.5f-.5f*cos(th*30.f),.001f),6.f):ss(.80f,1.f,abs(th*2-1))*.8f;em.x+=gr*(.018f+.42f*run)*hue[3];em.y+=gr*(.018f+.42f*run)*hue[4];em.z+=gr*(.018f+.42f*run)*hue[5];
    float rim=pow(max(1-sat(nv),.001f),3.2f);em.x+=rim*(.13f+.4f*run)*hue[3];em.y+=rim*(.13f+.4f*run)*hue[4];em.z+=rim*(.13f+.4f*run)*hue[5];
    // her mouth is a harp: between the lips hang the strings his whale was built around
    float at=abs(th);if(body&&s<-1.32f&&at>1.5715f&&at<1.6177f){float v_=(at-1.5715f)/.0462f;float w=max(cos(s*(6.2831853f/.145f)),0.f);float st=pow(max(w,.001f),7.f);float sh_=.35f+.65f*ss(0.f,.25f,v_);float fl=.55f+.45f*sin(t*9+floor(s/.145f)*2.4f);float k_=st*(.20f+1.3f*run)*fl;o=o*(.10f+.25f*st);em.x=k_*1.f;em.y=k_*.70f;em.z=k_*.34f;o=o*sh_;dark=1;}
    // the eye
    if(body){float ds=(s+1.04f);float dt=abs(th)-1.356f;float e2=(ds*ds+dt*dt*2.2f);float ball=ss(.030f,.022f,e2);float gl_=ex(-((ds+.045f)*(ds+.045f)+(dt+.045f)*(dt+.045f)*2.2f)/.0005f);float iris=ex(-pow(max(abs(sqrt(e2)-.085f)/.030f,.001f),2.f));o=o*(1-.95f*ball);em=em*(1-ball*.97f);em.x+=gl_*1.5f+iris*.30f;em.y+=gl_*1.6f+iris*.19f;em.z+=gl_*1.8f+iris*.07f;}
    o=o+em*(glow*dark);out[i*3]=o.x;out[i*3+1]=o.y;out[i*3+2]=o.z;}}

// ---------- the whale close up (models/whale).  the same animal as whaleskin, light for light, with real skin on her: maps of slopes, scars and openness, a real eye, real strings, water that runs off.
// G per dot (16): N P along round kind S(3: her own forward) ao e(3).  kind 0 body 1 flipper 2 flukes 3 round the eye 4 eyeball 5 string 6 inside of the mouth 7 barnacle
// maps: rgba 8 bit = slope along S, slope across, pale(128 = nothing), openness; every level half as big
struct LMap{const uniform unsigned int32*uniform p[12];int w,h,n,wrap;float u0,ku,v0,kv,texel,pad;};
static inline f4 ltex(const uniform LMap &M,uniform int l,float u,float v){
  uniform int w=M.w>>l;uniform int h=M.h>>l;const uniform unsigned int32*uniform T=M.p[l];float x=clamp(u*w-.5f,0.f,w-1.001f);float y=v*h-.5f;int xi=(int)x;float fx=x-xi;int y0;int y1;float fy;
  if(M.wrap){float yf=floor(y);fy=y-yf;y0=(int)yf;y0=y0<0?y0+h:y0>=h?y0-h:y0;y1=y0+1>=h?0:y0+1;}else{y=clamp(y,0.f,h-1.001f);y0=(int)y;fy=y-y0;y1=y0+1;}
  #pragma ignore warning(perf)
  unsigned int32 a=T[y0*w+xi];
  #pragma ignore warning(perf)
  unsigned int32 b=T[y0*w+xi+1];
  #pragma ignore warning(perf)
  unsigned int32 c=T[y1*w+xi];
  #pragma ignore warning(perf)
  unsigned int32 d=T[y1*w+xi+1];
  float wa=(1-fx)*(1-fy);float wb=fx*(1-fy);float wc=(1-fx)*fy;float wd=fx*fy;f4 o;
  o.x=(a&255)*wa+(b&255)*wb+(c&255)*wc+(d&255)*wd;o.y=((a>>8)&255)*wa+((b>>8)&255)*wb+((c>>8)&255)*wc+((d>>8)&255)*wd;o.z=((a>>16)&255)*wa+((b>>16)&255)*wb+((c>>16)&255)*wc+((d>>16)&255)*wd;o.w=(a>>24)*wa+(b>>24)*wb+(c>>24)*wc+(d>>24)*wd;return o;}
static inline float slope8(float x){float a=(x-128.f)*(1.f/127.f);return a*abs(a)*2.f;}
static inline f4 lmap(const uniform LMap &M,float s,float t,float px){ // slopes, pale -1..1, openness
  float u=(s-M.u0)*M.ku;float v=(t-M.v0)*M.kv;if(M.wrap)v-=floor(v);float l=clamp(1.442695f*log(max(px*.62f/M.texel,1e-4f)),0.f,M.n-1.001f);int li=(int)l;float lf=l-li;f4 o={128,128,128,255};
  foreach_unique(k in li){f4 a=ltex(M,k,u,v);f4 b=ltex(M,k+1,u,v);o=a+(b-a)*lf;}
  f4 r;r.x=slope8(o.x);r.y=slope8(o.y);r.z=(o.z-128.f)*(1.f/127.f);r.w=o.w*(1.f/255.f);return r;}
static inline f3 cross3(f3 a,f3 b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
// one layer of stars that sit in the hide: x y in star cells.  only the eye still uses this one (the night in her pupil)
static inline float lstar(float x,float y,uniform int o_,uniform float f_,float px,float small,float t,float vr,float &w){int a=(int)floor(x);int b=(int)floor(y);float k=h1(a+o_*131,b);float cx=a+.2f+.6f*h1(a,b+977);float cy=b+.2f+.6f*h1(a+313,b);float d2=((x-cx)*(x-cx)+(y-cy)*(y-cy)*vr*vr)/(f_*f_);float rr=(.010f+.017f*k*k*k*(o_==0?1.7f:1.f))*(o_<3?1.f:o_==3?.42f:.20f);float r0=rr*small;float r2=r0*r0+px*px*.45f;float amp=ss(o_==0?.62f:.70f,1.f,k)*(o_==0?2.0f:o_==1?.85f:o_==2?.45f:.30f);float tw=.65f+.35f*sin(t*(1.5f+3*k)+k*60);w=h1(a+71,b+5);
  float edge=min(min(x-a,a+1-x),min(y-b,b+1-y)*vr)/f_;float core=r0*r0/r2*ex(-min(d2/r2,60.f));float halo=(1-small)*.13f*ex(-min(d2/(rr*rr*2.f+px*px),60.f))*ss(0,.07f*8/max(f_,8.f),edge);return amp*tw*(core*(1+1.2f*(1-small))+halo);}
// a star in her skin is a round point of light from wherever it is seen: its distance is measured on the picture, not on the skin.  mu mv: metres that one step of u and v is worth, va vb: how far skin directions run away from the eye
// far away the many small ones melt together and only the few bright ones are left, each one always as wide as the dots of the picture need it: nothing blinks when she moves
static inline float wstar(float x,float y,uniform int o_,uniform float f_,float mu,float mv,float va,float vb,float px,uniform float t,float &w){
  float af=floor(x);float bf=floor(y);int a=(int)af;int b=(int)bf;float k=h1(a+o_*131,b);uniform float dens=o_==0?.40f:o_==1?.32f:.26f;float q=(k-1+dens)/dens;if(q<=0)return 0;
  float lod=1-ss(.16f,.42f,px*f_/max(min(mu,mv),.015f));if(lod<=0)return 0;
  float cx=af+.28f+.44f*h1(a,b+977);float cy=bf+.28f+.44f*h1(a+313,b);float mx=(x-cx)/f_*mu;float my=(y-cy)/f_*mv;float p=mx*va+my*vb;float d2=max(mx*mx+my*my-p*p*.90f,0.f);
  float q2=q*q;float q8=q2*q2*q2*q;uniform float sz=o_==0?1.f:o_==1?.72f:o_==2?.42f:o_==3?.21f:.11f;uniform float br=o_==0?1.f:o_==1?.75f:o_==2?.55f:o_==3?.42f:.34f;
  float r=(.0036f+.0026f*q2+.0050f*q8)*sz+px*(.10f+.22f*q8);float r2=r*r+px*px*.62f;float amp=(.11f+.30f*q2+1.15f*q8)*br;float tw=.80f+.20f*sin(t*(.9f+1.7f*k)+k*60);w=h1(a+71,b+5);
  float halo=q8*.10f*ex(-min(d2/(r2*12.f),60.f));float ed=min(min(x-af,af+1-x),min(y-bf,bf+1-y));return amp*tw*lod*(r*r/r2*ex(-min(d2/r2,60.f))+halo)*ss(0.f,.16f,ed);}
// prm: 0 scale 1 glow 2 time 3 wave 4 lit 5 stars 6 relief 7 scars 8 wet 9 seconds the water has run 10 how strongly fins let light through 11 eye light 12 0 13 sharp near
//      14 a dark warm eye (the calf) 15 metres along her that one step of s is worth at the eye 16 blaze: she stands in front of bright fire 17 singing 18 light in the eye 19 how wide her bright edge is, metres.   edge: 1 on her outline, 0 inside
export void leviskin(uniform float out[],const uniform float G[],uniform int n,const uniform Cam &c,const uniform Sky &S,const uniform Sky &S2,const uniform float L[],uniform int m,const uniform float sh[],uniform float under,const uniform float prm[],const uniform float hue[],const uniform LMap M[],uniform float sub,const uniform float edge[]){
  uniform float scale=prm[0];uniform float glow=prm[1];uniform float t=prm[2];uniform float wave=prm[3];uniform float lit=prm[4];uniform float wetp=prm[8];uniform float iss=1.f/scale;uniform float blaze=prm[16];
  foreach(i=0...n){
    float g_[16];for(uniform int j=0;j<16;j++){
      #pragma ignore warning(perf)
      g_[j]=G[i*16+j];}
    f3 N={g_[0],g_[1],g_[2]};f3 P={g_[3],g_[4],g_[5]};float s=g_[6];float th=g_[7];float kf=g_[8];f3 Sd={g_[9],g_[10],g_[11]};float ao=g_[12];float e0=g_[13];float e1=g_[14];float e2_=g_[15];int kd=(int)(kf+.5f);float edg=edge[i];
    f3 V={P.x-c.px,P.y-under*c.py,P.z-c.pz};float dist=len(V);V=norm(V);float nv=-dot(N,V);if(nv<0){N=N*-1.f;nv=-nv;}float px=dist/(c.f*scale)*sub;
    Sd=norm(Sd-N*dot(Sd,N));f3 Bd=cross3(N,Sd);f3 Nb=N;                                    // Nb: the big shape, N: with every wrinkle
    bool skin_=kd<4;bool body=kd==0||kd==3;float kind=kd==3?0:kf;float ath=abs(th);
    float seam=kd==0?sat(e1):kd==1?sat(e2_):0.f;                                          // 1 where a flipper grows out of her
    float pale=0;float open=1;
    if(skin_){f4 q={0,0,0,1};if(body){float w=ss(.48f,.72f,s);if(w<1)q=lmap(M[0],s,th,px);if(w>0){f4 qb=lmap(M[1],s,th,px);q=q+(qb-q)*w;}}else if(kd==1)q=lmap(M[2],s,th,px);else q=lmap(M[3],s,th,px);if(!body)q.y=q.y*(e1<0?-1.f:1.f);
      float qk=(1-ss(.25f,.95f,seam))*(body?ss(0.f,mix(.50f,1.0f,prm[14]),s+4.86f):1.f);q.x=q.x*qk;q.y=q.y*qk;q.z=q.z*qk;q.w=mix(1.f,q.w,qk);
      if(kd==3){f4 q2=lmap(M[4],e0,e1,px);float w=1-ss(.80f,1.f,e1);q.x=q.x+q2.x*w;q.y=q.y+q2.y*(th<0?-w:w);q.w=q.w*mix(1.f,q2.w,w);q.z=q.z+q2.z*w;}
      uniform float rl=prm[6];N=norm(N-Sd*(q.x*rl)-Bd*(q.y*rl));pale=q.z>0?q.z*prm[7]:q.z;open=mix(1.f,q.w,min(rl,1.f));
      // finer than any map: the grain of living skin
      float nr=1-ss(.0012f,.0045f,px);if(nr>.01f&&kd!=3||nr>.01f){float a=(body?s:s)*58.f;float b=(body?th*2.05f:kd==1?th*2.2f:th*1.6f)*58.f;float h0=vn(a,b)*.6f+vn(a*2.7f+5,b*2.7f)*.4f;float ha=vn(a+.12f,b)*.6f+vn((a+.12f)*2.7f+5,b*2.7f)*.4f;float hb=vn(a,b+.12f)*.6f+vn(a*2.7f+5,(b+.12f)*2.7f)*.4f;float k=nr*.020f/.12f*min(rl,1.f);N=norm(N-Sd*((ha-h0)*k)-Bd*((hb-h0)*k));}}
    // water that runs off her: threads that follow the pull of the earth over her skin
    float wet=0;float flm=0;
    if(wetp>.001f&&skin_){f3 g={0,-under*0-1,0};float gs=dot(g,Sd);float gb=dot(g,Bd);float gl=sqrt(gs*gs+gb*gb)+1e-3f;float ws=abs(gs)/gl;float tb=body?th*2.05f:th*2.2f;float T_=prm[9];
      float a1=tb*7.f+2.1f*vn(s*1.3f,tb*1.7f);float b1=s*.55f-(gs<0?-1.f:1.f)*T_*(1.1f+.5f*vn(tb*5.f,3.f));float a2=s*7.f+2.1f*vn(tb*1.3f,s*1.7f);float b2=tb*.55f-(gb<0?-1.f:1.f)*T_*(1.1f+.5f*vn(s*5.f,7.f));
      #define RIV(a,b) (vn(a,b)*.55f+vn((a)*2.3f+3,(b)*1.7f)*.30f+vn((a)*5.1f,(b)*2.9f+9)*.15f)
      float r1=RIV(a1,b1);float r2=RIV(a2,b2);float lev=mix(.62f,.34f,sat(wetp));float ra=RIV(a1+.18f,b1);float rb=RIV(a2+.18f,b2);
      float th1=ss(lev,lev+.20f,r1);float th2=ss(lev,lev+.20f,r2);flm=mix(th2,th1,ss(.35f,.65f,ws))*sat(wetp*1.5f);wet=max(flm,.55f*sat(wetp));
      float k=flm*.62f*(1-ss(.012f,.05f,px));N=norm(N+Bd*((ra-r1)*k*ws*3)*-1.f+Sd*((rb-r2)*k*(1-ws)*3)*-1.f);}
    nv=-dot(N,V);nv=max(nv,.015f);f3 r=V+N*(2*nv);r=norm(r);f3 R=r;R.y=abs(R.y);float low=r.y<0?.5f:1.f;
    float belly=body?ss(1.75f,2.35f,ath):(kd==1?.18f+.52f*(.5f+.5f*cos((th-.75f)*6.2832f)):.22f);belly=mix(belly,.42f,ss(0.f,1.f,seam));if(body)belly=mix(belly,.30f,1-ss(mix(.0f,.25f,prm[14]),mix(.35f,1.9f,prm[14]),s+4.86f));
    float g1=vn(s*2.1f+kind*17,th*3.1f);float g2=vn(s*9.f,th*13.f+kind*5);if(body){float w=ss(.1f,mix(.8f,1.6f,prm[14]),s+4.86f);g1=mix(.5f,g1,w);g2=mix(.5f,g2,w);}{float w=ss(.2f,.9f,seam);g1=mix(g1,.5f,w);g2=mix(g2,.5f,w);}float pl=0;if(body){float w=cos(th*30.f);pl=belly*ss(7.5f,5.f,s)*ss(-4.7f,-3.9f,s)*w*(1-seam);}
    float alb=mix(.030f,.128f,belly)*(.72f+.40f*g1+.25f*g2)*(1+.35f*pl);f3 al={alb*mix(.42f,.80f,belly),alb*mix(.60f,.86f,belly),alb*mix(1.62f,1.36f,belly)};
    float pp=max(pale,0.f);al=mix3(al,v3(.24f,.26f,.34f),pp*.60f);al=al*(1+.75f*min(pale,0.f));float dark=1-.34f*belly;float thin=0;
    if(kd==1||kd==2)thin=ex(-e0*prm[10])*(1-seam);
    if(kd==4){al=v3(.012f,.008f,.006f);}else if(kd==5){al=v3(.24f,.16f,.07f);}else if(kd==6){al=mix3(v3(.012f,.006f,.014f),v3(.014f,.013f,.038f),ss(.55f,.98f,ao));al=al+v3(.012f,.004f,.010f)*e1;}else if(kd==7){al=v3(.215f,.205f,.195f)*(.55f+.6f*g2+.25f*vn(s*90.f,th*150.f));}
    float occ=ao*open;
    f3 dif={0,0,0};f3 sp={0,0,0};f3 bk={0,0,0};uniform float tight=60.f+360.f*prm[13];float gw=.16f+.84f*wet;
    for(uniform int q=0;q<m;q++){uniform const float*uniform l=L+q*6;f3 e={l[0]-P.x,l[1]+.35f-P.y,l[2]-P.z};float d2=dot(e,e)+.3f;float id2=1.f/d2;e=e*sqrt(id2);float nl=dot(N,e);float w=max(nl*.8f+.2f,0.f)*id2;dif.x+=w*l[3];dif.y+=w*l[4];dif.z+=w*l[5];
      if(thin>.01f||blaze>0){float b=max(-dot(Nb,e)*.8f+.2f,0.f)*id2;bk.x+=b*l[3];bk.y+=b*l[4];bk.z+=b*l[5];}
      float cd=1-dot(R,e);float x1=(ex(-min(cd*60.f,60.f))*60.f+ex(-min(cd*tight,60.f))*tight*.35f*gw*prm[13])*id2;sp.x+=x1*l[3];sp.y+=x1*l[4];sp.z+=x1*l[5];}
    {float q=1.f/(1+2.f*(bk.x*.3f+bk.y*.5f+bk.z*.2f));bk=bk*q;}                              // however bright the fire behind her: it shines through, it never bleaches her
    f3 ir={sh[0]+sh[3]*N.y,sh[1]+sh[4]*N.y,sh[2]+sh[5]*N.y};float nvm=skin_?mix(nv,max(-dot(Nb,V),.015f),.55f):nv;float fz=pow(max(1-sat(nvm),.001f),5.f);float crisp=max(.12f,wet*.9f);f3 es=mix3(skyat(S2,R),skyat(S,R),crisp);
    if(skin_){float le=es.x*.3f+es.y*.5f+es.z*.2f;es=mix3(es,v3(le*.55f,le*.74f,le*1.50f),.80f);}                       // the glass is violet: gold of the milky way turns blue in it, never brown
    uniform float tint=.75f*(1-.6f*wetp);{f3 q={(sp.x*.3f+sp.y*.5f+sp.z*.2f)*.95f,(sp.x*.3f+sp.y*.5f+sp.z*.2f)*.74f,(sp.x*.3f+sp.y*.5f+sp.z*.2f)*1.15f};if(skin_)sp=mix3(sp,q,tint)*(1-.45f*tint);}      // lantern light on her folds is rose, not sand
    float so=.35f+.65f*occ;if(kd==3)so=mix(.06f+.94f*occ,so,ss(.45f,1.f,e1));f3 o=al*(dif*(.32f*lit*occ)+ir*((1+1.2f*belly)*occ))+(es*low+sp*((.034f+.016f*wet)*lit))*((.045f+.60f*fz*(1-.7f*seam))*so*(1+.5f*wet));
    if(thin>.01f){f3 back=skyat(S2,v3(V.x,abs(V.y),V.z));o=o+(bk*(.13f*lit)+back*.21f)*v3(.42f,.50f,.86f)*(thin*(1-.6f*fz));}
    if(flm>.01f){f3 s1=skyat(S,R);float ff=.02f+.98f*pow(max(1-sat(nv),.001f),5.f);o=o*(1-.18f*flm)+(s1*low+sp*.10f*lit)*(ff*flm*so);}
    f3 em={0,0,0};float rq=(s-wave)/1.1f;float run=ex(-min(rq*rq,60.f));float nvs=sat(-dot(Nb,V));float nvr=sat(mix(nvs,nv,.35f));
    if(skin_){
      // the night inside.  stars sit at fixed places in her, some deeper than others, so they slide a little against each other as she passes
      float near=1-ss(.0022f,.0120f,px);float u=s*1.25f;float v=(body?th*2.6f:th*3.4f)+kind*31;f3 Vt=V-Nb*dot(V,Nb);float iv=1.f/max(nvs,.40f)*.75f*near;float mt=kd==0?clamp(e0,.06f,5.f):clamp(e2_,.06f,5.f);
      if(kd==1){float K_=s*.2f;float a_=th*6.2832f;float x_=(.55f-.42f*ss(.55f,1.f,K_))*sin(a_);float y_=mix(.32f,.07f,ss(0.f,.55f,K_))*cos(a_);mt=6.2832f*sqrt(x_*x_+y_*y_)*mix(1.f,.86f,prm[14]);}else if(kd==2)mt=max(1.28f-1.0f*ss(.25f,1.f,s*.3333f),.12f);float mv=mt/(body?2.6f:3.4f);float mu=kd==3?prm[15]*.8f:kd==1?.8f*mix(1.f,.62f,prm[14]):.8f;float du=dot(Vt,Sd)*iv*1.25f;float dv=dot(Vt,Bd)*iv*(body?2.6f:3.4f)/max(mt,.45f)*(body?-1.f:1.f);
      float va=dot(V,Sd);float vb=body?-dot(V,Bd):dot(V,Bd);float sk=kd==1?(1-ss(.03f,.45f,seam))*(.45f+.55f*ss(.10f,.32f,s*.2f)):1-.6f*ss(.80f,1.f,seam);f3 st={0,0,0};
      for(uniform int o_=0;o_<5;o_++){uniform float f_=o_==0?1.6f:o_==1?3.7f:o_==2?8.2f:o_==3?17.f:37.f;uniform float dp=o_==0?.03f:o_==1?.09f:o_==2?.17f:o_==3?.28f:.40f;float w=.5f;float e=wstar((u+du*dp)*f_+o_*7.3f,(v+dv*dp)*f_+o_*3.1f,o_,f_,mu,mv,va,vb,px,t,w);st.x+=e*(.62f+.38f*w);st.y+=e*(.82f+.05f*w);st.z+=e*(1.05f-.35f*w);}
      em=st*(sk*(1-.66f*blaze)*(.35f+.65f*ss(.02f,.30f,nvs))*(body?ss(.05f,mix(.40f,.70f,prm[14]),s+4.86f):1.f));
      float uu=u+du*.22f;float vv=v+dv*.22f;float tw_=0;float tn=.45f;if(body){tw_=1-ss(mix(.10f,.20f,prm[14]),mix(1.05f,1.6f,prm[14]),s+4.86f);if(tw_>0){float r_=(s+4.86f)*mix(1.5f,1.2f,prm[14]);float a=9+r_*sin(th);float b=4+r_*cos(th);tn=.12f+.42f*vn(a*1.3f,b*1.3f)+.24f*vn(a*3.7f+2,b*3.7f);}}     // at the very tip of her nose all lines meet: there the mist lies flat over it
      {float wx=vn(uu*1.9f+17,vv*2.3f)-.5f;float wy=vn(uu*2.1f,vv*1.9f+23)-.5f;uu+=wx*.42f;vv+=wy*.42f;}float n1=vn(uu*.55f+3,vv*.9f)*.55f+vn(uu*1.6f,vv*2.3f)*.30f+vn(uu*4.1f,vv*5.7f)*.15f;float fine=0;if(near>.01f){fine=(vn(uu*10.3f,vv*13.1f)-.5f)*.16f+(vn(uu*25.f+4,vv*31.f)-.5f)*.10f+(vn(uu*61.f,vv*77.f+2)-.5f)*.06f;n1+=fine*near;}
      em=em*(.40f+1.15f*ss(.34f,.74f,n1));                                                                              // stars gather where the mist is, and leave dark places between
      n1=mix(n1,.44f,ss(.25f,.95f,seam));

      n1=mix(n1,tn,tw_);float bq=(ath-1.25f)/.55f;float band=ex(-bq*bq);float way=ss(.43f,.86f,n1)*mix(body?mix(band*.75f+.25f,.45f,tw_):.55f,.45f,ss(0.f,1.f,seam));float dust=(1-ss(.25f,.95f,seam))*near*ss(.52f,.66f,vn(uu*2.7f+9,vv*4.1f)+fine*1.6f)*.55f*(1-tw_);way=way*(1-dust);float ros=ss(.45f,.80f,mix(vn(uu*.9f+31,vv*1.3f+7),.55f,tw_));
      em.x+=way*.066f*mix(hue[0],hue[0]*1.45f,ros)*(1+.25f*dust);em.y+=way*.066f*mix(hue[1],hue[1]*.80f,ros)*(1-.2f*dust);em.z+=way*.066f*hue[2];
      float deep_=(.55f+.75f*n1)*(1-.62f*blaze);em.x+=.0015f*deep_;em.y+=.0021f*deep_;em.z+=.0082f*deep_;                                          // and never black: the blue of the night itself
      if(body&&prm[14]>0){float a=(s+.98f)*2.6f;float b=(ath-1.30f)*4.2f;em=em+v3(.0160f,.0052f,.0105f)*(prm[14]*ex(-min(a*a+b*b,60.f)));}                 // the calf has rosy cheeks
      em=em*(prm[5]*(1-.75f*pp)*(.55f+.45f*open)*(1+.8f*blaze));
      float gr=body?belly*(1-seam)*ss(7.5f,5.f,s)*ss(-4.8f,-3.6f,s)*pow(max(.5f-.5f*cos(th*30.f),.001f),6.f):ss(.80f,1.f,abs(th*2-1))*.35f*(1-seam);em.x+=gr*(.012f+.42f*run)*hue[3];em.y+=gr*(.012f+.42f*run)*hue[4];em.z+=gr*(.012f+.42f*run)*hue[5];
      // her bright edge: thin, and only where she ends.  inside of it the night goes on
      float lk=kd==3?.45f+.55f*ss(.80f,1.f,e1):1.f;float f1=1-nvr;float rim=edg*(.12f+.88f*f1*f1)*(.068f+.40f*run)*(1+3.0f*blaze)*lk;float soft_=f1*f1*f1*(.35f+.65f*occ)*(.012f+.030f*ss(.0030f,.0010f,px)+.16f*run+.050f*blaze)*lk;            // close by, the folds of her skin catch a cool light
      rim=rim/(1+3.4f*blaze*glow*rim);                    // in front of fire it is bright, but not so bright that it eats its own soft border
      em.x+=rim*hue[3]+soft_*mix(hue[0],hue[3],.3f);em.y+=rim*hue[4]+soft_*mix(hue[1],hue[4],.3f);em.z+=rim*hue[5]+soft_*mix(hue[2],hue[5],.3f);
      if(blaze>0)o=o+bk*v3(.62f,.50f,1.05f)*(.060f*blaze*(.10f+.90f*f1*f1));                                                             // the fire behind her shines through her
      if(kd==3)em=em*(1-.9f*ss(.35f,1.f,1-ao));}
    else if(kd==4){
      // the eye: a ball with a bright ring of amber round a long soft pupil, and a lantern in the wet of it.  e = which way this dot looks, in the eye's own frame (x out)
      uniform float dk=prm[14];uniform float ia=1.f/(.285f+.255f*dk);uniform float ib=1.f/(.195f+.335f*dk);
      float rr=sqrt(e1*e1+e2_*e2_);float an=ang(e2_,e1);float ir_=rr*(1.f/mix(.53f,.74f,dk));
      float pw=sqrt((e1*e1)*(ia*ia)+(e2_*e2_+.0004f)*(ib*ib));float pu=ss(1.10f,.90f,pw);if(dk>.5f)pu=ss(1.30f,.80f,pw);
      float fib=.5f+.5f*sin(an*46.f+5*vn(an*4.f,rr*9.f));float fib2=vn(an*22.f+40,rr*14.f);float fur=.42f+.30f*fib2*fib+.42f*fib2+.35f*vn(an*9.f+11,rr*30.f);float iris=ss(1.02f,.90f,ir_)*(1-pu);float lim=ss(.62f,1.0f,ir_);float col=ss(1.10f,1.55f,pw);
      f3 am=mix3(v3(.56f,.245f,.070f),v3(.165f,.074f,.032f),col)*fur*(1-.88f*lim);am=am+v3(.75f,.46f,.17f)*(ex(-min((pw-1.20f)*(pw-1.20f)*100.f,60.f))*.08f);
      am=mix3(am,v3(.30f,.105f,.030f)*fur*(1-.55f*lim),dk);
      float od=max(occ,.05f);f3 lt=dif*(.32f*lit)+ir;float lg=(lt.x+lt.y+lt.z)*.333f;o=al*lt*od+am*(iris*od)*(lt*.35f+v3(1,.8f,.6f)*lg*.25f);em=am*(iris*mix(.105f,.085f,dk)*prm[11]*od*(mix(.55f,.22f,dk)+mix(.75f,2.3f,dk)*ss(.10f,-.45f,e2_)));
      // the white of it, dark and veined; the night far down in the pupil
      float scl=ss(1.0f,1.12f,ir_);f3 sc=v3(.020f,.013f,.013f)*(.6f+.8f*vn(an*7,rr*16.f));float ve=1-abs(2*vn(an*9.f+3*vn(rr*20.f,an*4.f),rr*7.f)-1);sc.x+=.007f*pow(max(ve,.001f),3.f);o=o+sc*lt*(scl*od);
      float st=0;for(uniform int o_=0;o_<2;o_++){uniform float f_=o_==0?22.f:51.f;float w;st+=lstar((e1+V.x*.06f)*f_,(e2_+V.y*.06f)*f_,o_,f_*(o_==0?.55f:.40f),px*4.f,.35f,t,1.f,w);}em=em+v3(.55f,.62f,1.f)*(st*pu*.03f*(1-.6f*dk))+v3(.0020f,.0016f,.0060f)*pu*(.2f+1.3f*vn(e1*9,e2_*11));
      if(dk>0)em=em+v3(.0042f,.0014f,.0007f)*(dk*od*pu*ss(.10f,-.50f,e2_)*(1-ss(.5f,1.2f,pw)*.4f));                               // warmth from below in the dark of the calf's eye
      // the wet: sky, water and every lantern, sharp
      f3 s1=skyat(S,R);if(r.y<0)s1=s1*.45f;float ff=.030f+.97f*pow(max(1-sat(nv),.001f),5.f);o=o*(1-ff)+s1*(ff*so*1.6f);
      f3 la={0,0,0};for(uniform int q=0;q<m*2;q++){uniform const float*uniform l=L+(q>>1)*6;uniform bool lo=(q&1)==1;f3 e={l[0]-P.x,(lo?-l[1]-.38f:l[1]+.38f)-P.y,l[2]-P.z};float d=dot(e,r);if(d<=0)continue;f3 q_=r*d-e;if(lo)q_.y=-q_.y;float sq=1.f/.34f;float ax=(q_.x*q_.x+q_.z*q_.z)*sq*sq;float ay=q_.y*(1.f/.50f);float el=sqrt(ax+ay*ay);float aa=min(.10f+px*scale*3.f/d*8.f,.7f);float nar=1.12f-.20f*ay;float k=ss(1+aa,1-aa,pow(ax*ax*nar*nar*nar*nar+ay*ay*ay*ay+1e-9f,.25f));uniform float pk=max(l[3],max(l[4],l[5]))+1e-6f;float hot=.42f+.50f*ss(.9f,-.7f,ay)+3.2f*ex(-min((ay+.62f)*(ay+.62f)*9.f+ax*14.f,60.f));float ga=ex(-min((1-d*rsqrt(dot(e,e)))*900.f,60.f))*.07f;uniform float a_=min(pk*14.f,1.f)*(lo?.35f:1.f);la.x+=(k*hot+ga)*l[3]/pk*a_;la.y+=(k*hot+ga)*l[4]/pk*a_;la.z+=(k*hot+ga)*l[5]/pk*a_;}
      o=o+v3(la.x,la.y*.80f,la.z*.62f)*(.36f*so*mix(1.f,.55f,ss(.3f,1.f,ff)));
      // a kind light in it that can be seen from far away
      {float a=e1+.17f;float b=e2_-.23f;float k1=ss(.155f,.095f,sqrt(a*a+b*b*1.1f));a=e1-.19f;b=e2_+.22f;float k2=ss(.090f,.030f,sqrt(a*a+b*b))*.30f;float k=(k1+k2)*prm[18]*ss(.30f,.62f,ao)*mix(.70f*ss(1.7f,3.4f,dist*iss),1.f,dk);o=o+v3(.30f,.235f,.185f)*k;}
      dark=1;}
    else if(kd==5){float fl=.55f+.45f*sin(t*9+floor(-s/.145f+.5f)*-2.4f);float cov=min(1.f,e1/(.62f*px*scale));float k_=(.0015f+.205f*prm[17]+1.1f*run*(.25f+.75f*prm[17]))*mix(1.f,fl,sat(run*2+prm[17]*.6f))*(.30f+.70f*nvr*nvr)*(.05f+.95f*ss(.01f,.16f,min(e0,1-e0)))*e2_*(.25f+.75f*cov);em.x=k_*1.f;em.y=k_*.70f;em.z=k_*.34f;o=o*(.45f*cov*(.08f+.92f*prm[17]));dark=1;}
    else if(kd==6){                                                                                                                 // the mouth: soft dark that goes round, far back in it a little warmth, and the light of the strings on the round of the gum
       float th_=e0*e0*e0*ex(-min((s+2.45f)*(s+2.45f)*1.5f,60.f));float k_=th_*(.0008f+.0060f*prm[17]+.008f*run);em.x=k_*1.f;em.y=k_*.42f;em.z=k_*.50f;
       // a few small stars, far inside her
       {float st=0;for(uniform int o_=0;o_<3;o_++){uniform float f_=o_==0?2.2f:o_==1?4.6f:9.f;float w;st+=lstar(s*f_,e2_*f_,o_,f_,px,.45f,t,1.f,w)*(o_==0?1.f:.7f);}em=em+v3(.80f,.72f,1.f)*(st*.10f*e0*(1-ao)*prm[17]);}
       em=em+v3(.0014f,.0007f,.0026f)*(e0*prm[17]);em=em+v3(.0022f,.0018f,.0078f)*(.15f+.85f*ao)+v3(.0060f,.0034f,.0050f)*((prm[17]+run)*ss(.60f,.95f,ao)*nvr*nvr);o=o*(.10f+.90f*ao);float rm=pow(max(1-nvr,.001f),3.2f)*ss(.75f,1.f,ao)*(.030f+.2f*run);em.x+=rm*hue[3];em.y+=rm*hue[4];em.z+=rm*hue[5];dark=1;}
    else if(kd==7){float rim=pow(max(1-nvr,.001f),3.2f)*occ;em.x=rim*(.05f+.2f*run)*hue[3];em.y=rim*(.05f+.2f*run)*hue[4];em.z=rim*(.05f+.2f*run)*hue[5];dark=1;}
    o=o+em*(glow*dark);out[i*3]=o.x;out[i*3+1]=o.y;out[i*3+2]=o.z;}}
// ---------- people: soft shapes grown together, in winter clothes.  R rows of 16: a(3) b(3) ra rb mat k zflat type . . . .   M rows of 8: rgb, cloth, sheen
static inline float wavy(float x){return sin(x);}
static inline float cloth(int kind,f3 p,float d){
  if(kind==1){float q=abs(sin(p.y*41.f+.35f*sin(p.x*9.f)));d-=.012f*sqrt(q+.001f)-.006f;d-=.0022f*sin(p.x*70.f+p.y*23.f)*sin(p.z*60.f);}                        // quilted
  else if(kind==2){float a=atan2(p.x,p.z);float lo=ss(1.25f,.80f,p.y);d-=.0065f*lo*sin(a*7.f+1.7f*sin(p.y*5.f));d-=.0030f*sin(p.y*38.f+p.x*21.f)*sin(p.x*30.f-p.y*9.f);}  // wool, falling in folds
  else if(kind==3){d-=.0045f*sin(p.x*150.f+2.f*sin(p.y*17.f))+.0040f*sin(p.x*61.f+3.f*sin(p.y*9.f+1.f));}                                                         // hair
  else if(kind==4){float a=atan2(p.x,p.z);d-=.0016f*abs(sin(a*24.f))+.0006f*sin(p.y*330.f);}                                                                   // knitted
  else if(kind==5){d-=.0022f*sin(p.y*39.f+2.6f*sin(p.x*23.f+p.y*4.f)+p.z*20.f)*(.4f+.6f*ss(.75f,.45f,p.y));}                                                                                         // trousers
  else if(kind==6){d-=.0070f*sin(p.x*190.f)*sin(p.y*170.f+1.f)*sin(p.z*180.f);}                                                                                 // pompom
  return d;}
static float body(f3 p,const uniform float R[],uniform int nr,const uniform float M[],int &id){
  float best=1e3f;id=0;float g=1e3f;uniform int cur=-1;
  for(uniform int i=0;i<=nr;i++){uniform int m=i<nr?(int)R[i*16+8]:-2;
    if(m!=cur){if(cur>=0){float d=g;uniform int kind=(int)M[cur*8+3];cif(d<.05f)d=cloth(kind,p,d);if(d<best){best=d;id=cur;}}cur=m;g=1e3f;}
    if(i==nr)break;uniform const float*uniform r=R+i*16;uniform int ty=(int)r[11];float d;
    if(ty==0){uniform float zs=r[10],iz=1.f/zs;f3 q={p.x-r[0],p.y-r[1],(p.z-r[2])*iz};uniform f3 e={r[3]-r[0],r[4]-r[1],(r[5]-r[2])*iz};uniform float il=1.f/(e.x*e.x+e.y*e.y+e.z*e.z+1e-9f);float t=sat((q.x*e.x+q.y*e.y+q.z*e.z)*il);f3 w=q-e*t;d=(len(w)-mix(r[6],r[7],t))*min(1.f,zs);}
    else if(ty==1){uniform float c=cos(r[6]),s=sin(r[6]);f3 q={p.x-r[0],p.y-r[1],p.z-r[2]};f3 w={q.x,c*q.y-s*q.z,s*q.y+c*q.z};f3 u={w.x/r[3],w.y/r[4],w.z/r[5]};f3 v={u.x/r[3],u.y/r[4],u.z/r[5]};float k0=len(u),k1=len(v)+1e-6f;d=k0*(k0-1)/k1;}
    else if(ty==2){d=0;g=max(g,(r[1]+r[7]*sin(atan2(p.x,p.z)*5.f)-p.y)*r[6]);continue;}       // cut: what lies under (ra 1) or over (ra -1) a height goes
    else d=1e3f;
    uniform float k=r[9];if(k>0){float h=max(k-abs(g-d),0.f)/k;g=min(g,d)-h*h*k*.25f;}else g=min(g,d);}
  return best;}
export void folk(uniform float out[],uniform int w,uniform int h,uniform float X0,uniform float Y0,uniform int n,const uniform Cam &c,uniform float under,const uniform float at[],const uniform float R[],uniform int nr,const uniform float M[],const uniform float L[]){ // at: x y z yaw size.  L: front light rgb, its dir, sky rgb, water rgb, back rgb
  uniform float cy=cos(at[3]),sy=sin(at[3]),is=1.f/at[4];uniform float ox=c.px-at[0],oy=c.py*under-at[1],oz=c.pz-at[2];uniform f3 O={(cy*ox+sy*oz)*is,oy*is,(-sy*ox+cy*oz)*is};uniform float wn=1.f/(n*n);
  uniform f3 F={cy*L[3]+sy*L[5],L[4],-sy*L[3]+cy*L[5]};
  for(uniform int j=0;j<h;j++)foreach(i=0...w){f3 col={0,0,0};float al=0;
    for(uniform int s=0;s<n*n;s++){uniform float jx=((s%n)+.5f)/n,jy=((s/n)+.5f)/n;if(n>1){uniform float t=jx;jx=jx+(jy-.5f)*.5f/n;jy=jy-(t-.5f)*.5f/n;}
      f3 wd=ray(c,X0+i+jx,Y0+j+jy);wd.y*=under;f3 d={cy*wd.x+sy*wd.z,wd.y,-sy*wd.x+cy*wd.z};
      float A=d.x*d.x+d.z*d.z+1e-9f,B=O.x*d.x+O.z*d.z,C=O.x*O.x+O.z*O.z-.42f;float q=B*B-A*C;if(q<=0)continue;q=sqrt(q);float t=max((-B-q)/A,.05f),t1=(-B+q)/A;bool hit=false;int id=0;f3 p;
      for(uniform int k=0;k<56;k++){p=O+d*t;if(p.y>2.3f||p.y<-.03f){if(p.y>2.3f&&d.y>=0||p.y<-.03f&&d.y<=0)break;}float f=body(p,R,nr,M,id);if(f<.0016f){hit=true;break;}t+=f*.78f;if(t>t1)break;}
      if(!hit||p.y<-.004f)continue;
      uniform float e=.0028f;int z;f3 N;{float a=body(p+v3(e,-e,-e),R,nr,M,z),b=body(p+v3(-e,-e,e),R,nr,M,z),g=body(p+v3(-e,e,-e),R,nr,M,z),l=body(p+v3(e,e,e),R,nr,M,z);N.x=a-b-g+l;N.y=-a-b+g+l;N.z=-a+b-g+l;N=norm(N);}
      float ao=sat(.35f+body(p+N*.09f,R,nr,M,z)*7.2f);
      #pragma ignore warning(perf)
      f3 alb={M[id*8],M[id*8+1],M[id*8+2]};
      #pragma ignore warning(perf)
      float sheen=M[id*8+4];
      float nf=dot(N,F),nv=sat(-dot(N,d));float wrap=max(nf*.75f+.25f,0.f);float hu=.5f+.5f*N.y;float rim=pow(max(1-nv,.001f),2.6f);float side=ss(-.55f,.35f,nf);
      f3 li={L[0]*wrap+L[6]*hu+L[9]*(1-hu)+L[12]*nv,L[1]*wrap+L[7]*hu+L[10]*(1-hu)+L[13]*nv,L[2]*wrap+L[8]*hu+L[11]*(1-hu)+L[14]*nv};float wet=ss(.16f,.0f,p.y);
      f3 o={alb.x*li.x*ao,alb.y*li.y*ao,alb.z*li.z*ao};float r2=rim*side*sheen;o.x+=L[0]*r2;o.y+=L[1]*r2;o.z+=L[2]*r2;o=o*(1-.35f*wet);
      col=col+o;al+=1;}
    f4 v={col.x*wn,col.y*wn,col.z*wn,al*wn};int q2=(j*w+i)*4;
    #pragma ignore warning(perf)
    out[q2]=v.x;
    #pragma ignore warning(perf)
    out[q2+1]=v.y;
    #pragma ignore warning(perf)
    out[q2+2]=v.z;
    #pragma ignore warning(perf)
    out[q2+3]=v.w;}}

// ---------- any sculpted body: people, cranes, guests.  G per dot (13): N P rgb ao s t e.   props per material (16):
// 0 rough 1 spec 2 sheen 3 soft (light creeps round, red first: skin) 4 thru (light from behind comes through: feathers, ears) 5 wet (a clear coat that mirrors the sky)
// 6 stars (the night inside) 7 rim 8 9 10 its own light (times e) 11 grain kind (1 knit 2 woven 3 hair 4 pores 5 feather 6 hide) 12 grain per metre 13 grain depth 14 silk (long highlight across t) 15 metal
static inline float grain(int k,float s,float t){
  if(k==1){float a=s-floor(s)-.5f;float b=t+abs(a)*1.1f;b=b-floor(b)-.5f;return .5f+.5f*cos(a*6.2831853f)-abs(b)*.9f;}        // knitted: rows of little v
  if(k==2)return .5f*sin(s*6.2831853f)*sin(t*6.2831853f)+.35f*vn(s*.31f,t*.31f);
  if(k==3)return .55f*sin(s*6.2831853f+1.8f*vn(s*.21f,t*.05f)*6.f)+.6f*vn(s*.9f,t*.06f);
  if(k==4)return .6f*vn(s,t)+.4f*vn(s*2.7f+9.f,t*2.7f);
  if(k==5){float a=s-floor(s)-.5f;return .7f*sin((t+abs(a)*1.6f)*31.f)*.25f+.8f*(1-4*a*a);}                                    // barbs either side of a quill
  return vn(s,t)*.6f+vn(s*3.1f,t*3.1f)*.3f+.2f*sin(s*6.2831853f+3*vn(s*.3f,t*.3f));}
export void bodyskin(uniform float out[],const uniform float G[],uniform int n,const uniform int mat[],const uniform float pr[],const uniform Cam &c,const uniform Sky &S,const uniform Sky &S2,const uniform Sky &S3,const uniform float L[],uniform int m,const uniform float sh[],uniform float under,const uniform float key[],uniform float tm,uniform float glow){
  uniform f3 K={key[0],key[1],key[2]};uniform float ki=1.f/sqrt(K.x*K.x+K.y*K.y+K.z*K.z+1e-9f);K=K*ki;
  foreach(i=0...n){int id=mat[i];if(id<0)continue;
    #pragma ignore warning(perf)
    f3 N={G[i*13],G[i*13+1],G[i*13+2]};
    #pragma ignore warning(perf)
    f3 P={G[i*13+3],G[i*13+4],G[i*13+5]};
    #pragma ignore warning(perf)
    f3 al={G[i*13+6],G[i*13+7],G[i*13+8]};
    #pragma ignore warning(perf)
    float ao=G[i*13+9];
    #pragma ignore warning(perf)
    float s=G[i*13+10];
    #pragma ignore warning(perf)
    float t=G[i*13+11];
    #pragma ignore warning(perf)
    float e_=G[i*13+12];
    float q_[16];for(uniform int j=0;j<16;j++){
      #pragma ignore warning(perf)
      q_[j]=pr[id*16+j];}
    float rough=max(q_[0],.05f);float spec=q_[1];float sheen=q_[2];float soft=q_[3];float thru=q_[4];float wet=q_[5];float star=q_[6];float rimk=q_[7];int gk=(int)q_[11];float gf=q_[12];float gd=q_[13];float silk=q_[14];float metal=q_[15];thru=thru*(1+min(e_,0.f));
    f3 V={P.x-c.px,P.y-under*c.py,P.z-c.pz};float dist=len(V);V=norm(V);float nv=-dot(N,V);if(nv<0){N=N*-1.f;nv=-nv;}
    f3 up={0,1,0};if(abs(N.y)>.96f){up.x=1;up.y=0;}f3 T1={up.y*N.z-up.z*N.y,up.z*N.x-up.x*N.z,up.x*N.y-up.y*N.x};T1=norm(T1);f3 T2={N.y*T1.z-N.z*T1.y,N.z*T1.x-N.x*T1.z,N.x*T1.y-N.y*T1.x};
    float px=dist/c.f;float gv=0;
    if(gk>0&&gd>0){float see=1-ss(.30f,.75f,px*gf);if(see>.01f){float a=s*gf;float b=t*gf;float h0=grain(gk,a,b);float hs=grain(gk,a+.06f,b);float ht=grain(gk,a,b+.06f);float k=gd*gf*see/.06f;N=norm(N-T1*((hs-h0)*k)-T2*((ht-h0)*k));gv=(h0-.4f)*see;nv=max(-dot(N,V),.02f);al=al*max(1+.55f*gv,.2f);}}
    f3 r=V+N*(2*nv);f3 R=r;R.y=abs(R.y);float low=r.y<0?.55f:1.f;
    f3 dif={0,0,0};f3 sp={0,0,0};f3 cc={0,0,0};f3 bk={0,0,0};float k1=1.f/(rough*rough*rough*rough*.5f+.0025f);float w0=soft;float w1=soft*.42f;float w2=soft*.28f;
    for(uniform int q=0;q<=m;q++){f3 e;float id2;uniform float cr;uniform float cg;uniform float cb;
      if(q<m){uniform const float*uniform l=L+q*6;e.x=l[0]-P.x;e.y=l[1]+.20f-P.y;e.z=l[2]-P.z;float d2=dot(e,e)+.06f;id2=1.f/d2;e=e*sqrt(id2);cr=l[3];cg=l[4];cb=l[5];}else{e.x=K.x;e.y=K.y;e.z=K.z;id2=3.1f;cr=key[3];cg=key[4];cb=key[5];}
      float nl=dot(N,e);float a0=max((nl+w0)/(1+w0),0.f);float a1=max((nl+w1)/(1+w1),0.f);float a2=max((nl+w2)/(1+w2),0.f);dif.x+=a0*id2*cr;dif.y+=a1*id2*cg;dif.z+=a2*id2*cb;
      float th=max(-nl*.8f+.2f,0.f)*id2;bk.x+=th*cr;bk.y+=th*cg;bk.z+=th*cb;
      float cd=1-dot(R,e);float x1;if(silk>.01f){f3 H=norm(e-V);float th_=dot(T2,H);float st=sqrt(max(1-th_*th_,.0001f));x1=pow(st,60.f/(.2f+rough))*9.f*silk*max(nl*.7f+.3f,0.f)*id2+(1-min(silk,1.f))*ex(-min(cd*k1,60.f))*k1*id2;}else x1=ex(-min(cd*k1,60.f))*k1*id2;
      sp.x+=x1*cr;sp.y+=x1*cg;sp.z+=x1*cb;if(wet>.001f){float x2=ex(-min(cd*420.f,60.f))*420.f*id2;cc.x+=x2*cr;cc.y+=x2*cg;cc.z+=x2*cb;}}
    f3 ir={max(sh[0]+sh[3]*N.y+sh[6]*N.x+sh[9]*N.z,0.f),max(sh[1]+sh[4]*N.y+sh[7]*N.x+sh[10]*N.z,0.f),max(sh[2]+sh[5]*N.y+sh[8]*N.x+sh[11]*N.z,0.f)};
    f3 s2=skyat(S2,R);f3 s3=skyat(S3,R);f3 s1=s2;if(wet>.001f||rough<.35f)s1=skyat(S,R);float q1=sat(rough*2.2f);f3 es=q1<.5f?mix3(s1,s2,q1*2):mix3(s2,s3,q1*2-1);
    float fz=pow(max(1-sat(nv),.0001f),5.f);float F0=.04f*spec;f3 f0={mix(F0,al.x,metal),mix(F0,al.y,metal),mix(F0,al.z,metal)};f3 fr=f0+(1-f0)*(fz*(1-rough)*(1-rough)*min(spec,1.f));float so=sat(ao*1.3f);
    f3 o=al*(1-metal)*(dif*(.32f*ao)+ir*ao+bk*(.32f*thru*(.4f+.6f*ao)))+fr*(es*low+sp*.16f)*so;
    float ed=pow(max(1-sat(nv),.001f),2.6f);f3 fz_=(dif*.32f+bk*.10f+ir*1.4f);o=o+(al*.6f+.4f*(al.x+al.y+al.z)*.333f+.02f)*fz_*(ed*sheen*(.35f+.65f*ao));
    if(wet>.001f){float cf=wet*(.04f+.96f*fz);o=o*(1-cf)+(s1*low+cc*.16f)*(cf*so);}
    f3 em={q_[8]*e_,q_[9]*e_,q_[10]*e_};
    if(star>.001f){for(uniform int k_=0;k_<3;k_++){uniform float f_=k_==0?5.f:k_==1?11.f:24.f;float x=s*f_+k_*7.3f;float y=t*f_+k_*3.1f;int a=(int)floor(x);int b=(int)floor(y);float k=h1(a+k_*131,b);float cx=a+.2f+.6f*h1(a,b+977);float cy=b+.2f+.6f*h1(a+313,b);float d2=((x-cx)*(x-cx)+(y-cy)*(y-cy))/(f_*f_);float rr=(.010f+.017f*k*k*k)*.33f;float r2=rr*rr+px*px*.45f;float amp=ss(k_==0?.62f:.70f,1.f,k)*(k_==0?2.0f:k_==1?.95f:.5f)*rr*rr/r2;float tw=.65f+.35f*sin(tm*(1.5f+3*k)+k*60);float e=amp*tw*ex(-min(d2/r2,60.f))*star;float w=h1(a+71,b+5);em.x+=e*(.62f+.38f*w);em.y+=e*(.82f+.05f*w);em.z+=e*(1.05f-.35f*w);}
      float way=vn(s*2.1f+3,t*3.4f)*.55f+vn(s*6.1f,t*8.7f)*.30f+vn(s*15.f,t*21.f)*.15f;way=ss(.38f,.80f,way)*.06f*star;em.x+=way*.60f;em.y+=way*.55f;em.z+=way;}
    float rim=pow(max(1-sat(nv),.001f),3.2f)*rimk;em.x+=rim*q_[8];em.y+=rim*q_[9];em.z+=rim*q_[10];
    o=o+em*glow;out[i*3]=o.x;out[i*3+1]=o.y;out[i*3+2]=o.z;}}
// ---------- a machine with a lit cabin and water on its skin (rig.inc).  G per dot (25): N P albedo ao cabin, place and direction in its own space, kind (1 wheel), its x and y axes in the world, how much the skin bends inside the dot
// q: colour of the cabin light (0-2) lamps wet mud mudheight line time | arches: x x z radius width - | three lamps in the roof
// drops standing on a skin: slope of the water (own plane), how much of the dot is drop
static inline f3 beads(float x,float y,uniform float f,float r0,float dens,float px,float long_,uniform int seed){f3 o={0,0,0};float a=x*f;float b=y*f;int ia=(int)floor(a);int ib=(int)floor(b);float vis=1-ss(.35f,1.1f,px*f/r0);if(vis<=0||dens<=0)return o;
  for(uniform int j=-1;j<=1;j++)for(uniform int i=-1;i<=1;i++){int u=ia+i;int v=ib+j;float k=h1(u+seed,v);if(k>dens)continue;float cx=u+.15f+.7f*h1(u,v+seed+917);float cy=v+.15f+.7f*h1(u+seed+313,v);float r=r0*(.35f+.65f*h1(u+77,v+seed));float dx=a-cx;float dy=b-cy;dy*=dy>0?1.f/long_:1.f;dx*=1+.25f*(h1(u+5,v+seed)-.5f)*sin(dy/r*3);float d2=(dx*dx+dy*dy)/(r*r);if(d2<1){float d=sqrt(d2);float s=d*(1.15f-.25f*d2)/max(d,1e-3f)/r;o.x=dx*s;o.y=dy*s;o.z=ss(1.f,.80f,d2)*vis;}}
  o.x*=vis;o.y*=vis;return o;}
// a drop standing on a skin.  gives the place inside it (-1..1 across and up), how much of the dot is drop, its radius in metres.   drops smaller than a few dots are not drawn at all: they would only flicker
static inline f4 pearl(float x,float y,uniform float f,uniform float r0,float dens,float px,float sag,uniform int seed){f4 o={0,0,0,0};float a=x*f;float b=y*f;int ia=(int)floor(a);int ib=(int)floor(b);if(dens<=0||px*f>r0*.9f)return o;
  for(uniform int j=-1;j<=1;j++)for(uniform int i=-1;i<=1;i++){int u=ia+i;int v=ib+j;float k=h1(u+seed,v);if(k>dens)continue;float cx=u+.2f+.6f*h1(u,v+seed+917);float cy=v+.2f+.6f*h1(u+seed+313,v);float g=h1(u+77,v+seed);float r=r0*(.42f+.58f*g*g);float aa=clamp(px*f/r,.02f,1.f);float vis=ss(.42f,.16f,px*f/r);if(vis<=0)continue;float dx=(a-cx)/r;float dy=(b-cy)/r;dy*=dy>0?1.f/sag:1.02f;dx*=1+.10f*(h1(u+5,v+seed)-.5f)*dy;float d2=dx*dx+dy*dy;if(d2>2.2f)continue;float d=sqrt(d2);float c=ss(1+aa*.8f,1-aa*.8f,d)*vis;if(c>o.z){o.x=dx;o.y=dy;o.z=c;o.w=r/f;}}
  return o;}
// drops that run down, stop, and run on: one in every lane.  x across, y up (metres), tm seconds
static inline f4 runner(float x,float y,float w,float px,uniform float tm,uniform int seed,varying float &trail){f4 o={0,0,0,0};trail=0;uniform float f=7.f;float a=x*f;int k=(int)floor(a);float h=h1(k,seed);if(h>.62f*w)return o;float T=24.f+16.f*h1(k,seed+3);float s=tm/T+h1(k,seed+7);float n=floor(s);s-=n;int m=k*31+(int)n;float top=1.15f+.75f*h1(m,seed+11);float go=s+.72f/(6.2831853f*4)*sin(6.2831853f*4*s);float yc=top-.55f*go;
  float xc=(k+.25f+.5f*h1(m,seed+5))/f;float wob=.0040f*sin(y*31.f+m)+.0018f*sin(y*83.f+2.f*m);float r=.0034f*ss(0.f,.10f,s)*ss(1.f,.90f,s)+1e-5f;float aa=clamp(px/r,.02f,1.f);float vis=ss(.42f,.16f,px/r);if(vis<=0)return o;float dx=(x-xc-wob)/r;float dy=(y-yc)/r;float e=dy>0?dy/1.35f:dy;float d=sqrt(dx*dx+e*e);if(d<1.8f){o.x=dx;o.y=e;o.z=ss(1+aa*.8f,1-aa*.8f,d)*vis;o.w=r;}
  if(dy>0&&dy<34.f)trail=ss(.62f+aa,.30f,abs(dx))*ss(34.f,3.f,dy)*vis*ss(0.f,.08f,s)*ss(1.f,.88f,s);return o;}
// a paper lantern as a smooth skin or a drop shows it: taller than wide, brighter at its foot.   d: where the look goes on, e: towards the lantern, hw hh: half its width and height as seen from here (radians), s: how soft
static inline float seen(f3 d,f3 e,float hw,float hh,float s,float edge){float c=dot(d,e);if(c<.35f)return 0.f;f3 q=d-e*c;float sl=max(sqrt(e.x*e.x+e.z*e.z),.06f);float h=(q.z*e.x-q.x*e.z)/sl;float v=q.y/sl;float a=hw+s;float b=hh+s;float r=h*h/(a*a)+v*v/(b*b);if(r>1.7f)return 0.f;float t=v/b+.60f;return ss(1+.65f*edge,1-.65f*edge,r)*(hw*hh)/(a*b)*(.72f-.30f*clamp(v/b,-1.f,1.f)+2.1f*ex(-(h*h/(a*a*.13f)+t*t/.10f)));}
export void rigskin(uniform float out[],const uniform float G[],uniform int n,const uniform int mat[],const uniform float props[],const uniform Cam &c,const uniform Sky &S,const uniform Sky &S2,const uniform Sky &S3,const uniform float L[],uniform int m,const uniform float sh[],uniform float under,uniform float mirror,const uniform float q_[],const uniform float F[],const uniform float m_[]){
  uniform float wet0=q_[4];uniform float tm=q_[8];uniform float skyk=m_[5];uniform float edgek=m_[6];uniform float dropk=m_[7];uniform float lsize=m_[8];uniform float paneK=m_[9];uniform float mud0=q_[5];uniform float mudh=q_[6];
  foreach(i=0...n){int id=mat[i];if(id<0)continue;bool wind=id==126;if(wind)id=3;float g[25];for(uniform int j=0;j<25;j++){
      #pragma ignore warning(perf)
      g[j]=G[i*25+j];}
    float pr[8];for(uniform int j=0;j<8;j++){
      #pragma ignore warning(perf)
      pr[j]=props[id*8+j];}
    f3 own;
    #pragma ignore warning(perf)
    own.x=props[1024+id*3];
    #pragma ignore warning(perf)
    own.y=props[1025+id*3];
    #pragma ignore warning(perf)
    own.z=props[1026+id*3];
    f3 N={g[0],g[1],g[2]};f3 P={g[3],g[4],g[5]};f3 al={g[6],g[7],g[8]};float ao=g[9];float ca=g[10];f3 Q={g[11],g[12],g[13]};f3 M={g[14],g[15],g[16]};float wheel=g[17];f3 X={g[18],g[19],g[20]};f3 Y={g[21],g[22],g[23]};f3 Z={X.y*Y.z-X.z*Y.y,X.z*Y.x-X.x*Y.z,X.x*Y.y-X.y*Y.x};
    al.x=own.x>=0?own.x:-own.x*al.x;al.y=own.y>=0?own.y:-own.y*al.y;al.z=own.z>=0?own.z:-own.z*al.z;
    float metal=pr[0];float rough=pr[1];float clr=pr[2];float cr=pr[3];float spec=pr[7];
    f3 V={P.x-c.px,P.y-under*c.py,P.z-c.pz};float dist=len(V);V=norm(V);float nv=max(-dot(N,V),.001f);float px=dist/c.f;
    f3 B={F[0]*P.x+F[1]*P.y+F[2]*P.z+F[3],F[4]*P.x+F[5]*P.y+F[6]*P.z+F[7],F[8]*P.x+F[9]*P.y+F[10]*P.z+F[11]};             // the same place, seen from the machine
    // wheels turn, so what the arch keeps from them is reckoned here
    if(wheel>.5f){float ax=min(abs(B.x-q_[9]),abs(B.x-q_[10]));float inn=ss(q_[11]+.24f,q_[11]-.05f,abs(B.z));ao*=mix(1.f,.30f,ss(.50f,.92f,B.y)*(.35f+.65f*inn))*mix(1.f,.55f,ss(q_[11]-.02f,q_[11]-.14f,abs(B.z)))*mix(1.f,.7f,ss(.30f,.02f,B.y)*inn);}
    bool dryroom=id==73||id==74||id==75||id==84||id==85||id==86||id==107||id==110||id==111||id==127;float ex_=dryroom?0.f:ss(.10f,.38f,ao);
    // the flat plane the pattern lies on
    f3 am={abs(M.x),abs(M.y),abs(M.z)};int pl=am.y>.62f?1:am.z>am.x?2:0;float u=pl==0?Q.z:Q.x;float v=pl==1?Q.z:Q.y;f3 Tu=pl==0?Z:X;f3 Tv=pl==1?Z:Y;Tu=norm(Tu-N*dot(Tu,N));Tv=norm(Tv-N*dot(Tv,N));
    // ---- mud: pale salt clay, thick low down, thrown up behind the wheels
    float s=0;if(mud0>0&&!dryroom){float n1=vn(u*7.f+3,v*7.f);float n2=vn(u*23.f,v*19.f+7);float n3=vn(u*71.f,v*67.f);float nn=n1*.5f+n2*.32f+n3*.18f;float bx=min(abs(B.x-(q_[9]-.72f)),abs(B.x-(q_[10]-.66f)));float th=exp(-bx*bx*5.f);float top=mudh*(.72f+.55f*th);float hh=B.y/top;s=ss(.62f+.5f*(1-hh)-.45f,1.10f,n1*.30f+n2*.40f+n3*.30f+(1-hh)*.95f)*ss(1.10f,.35f,hh);
      if(px<.02f){float th_=.8f*ss(1.35f,.3f,hh)*(.35f+.65f*th);f3 a=beads(u+v*.18f,v,34.f,.19f,th_*.40f,px,1.9f,71);f3 b=beads(u-v*.1f,v,90.f,.24f,th_*.6f,px,1.6f,23);s=max(s,max(a.z,b.z)*.7f*ss(.30f,.50f,nn+.1f));}
      if(wheel>.5f){float rr=sqrt(Q.x*Q.x+Q.y*Q.y);s=ss(.30f,.85f,nn+.5f*ss(.30f,.44f,rr)*(1.1f-ao))*mix(.55f,1.f,ss(.24f,.34f,rr));}
      s=sat(s*mud0)*(.35f+.65f*ss(.0f,.22f,ao));if(id==2||id==3)s*=.0f;if(pr[4]>0)s*=.15f;}
    // ---- water: runs down the sides, stands in drops, a dark wet line where it stands in the mirror
    float w=wet0*ex_;float wl=ss(.105f,.012f,P.y+.022f*vn(u*31,v*3))*(q_[7]>0?1.f:0.f);
    f4 pe_={0,0,0,0};float trl=0;bool pane=id==2||id==3||id==70||id==108||id==97;
    float grow=dropk*w*(rough<.42f||clr>.5f?1.f:id==95||id==13||id==72?.30f:0.f)*(wheel>.5f||id==90||id==71||id==8||id==9||id==96?0.f:1.f)*(id==97||id==108||id==70?.35f:1.f);
    if(grow>.01f&&px<.0022f){float pg=px/max(nv,.22f);float sag=pl==1?1.f:1.16f;float patch=.40f+.85f*vn(u*4.1f+9,v*3.3f);pe_=pearl(u,v,13.f,.120f,.46f*grow*patch,pg,sag,11);f4 p2=pearl(u,v,27.f,.150f,.26f*grow*patch,pg,sag,37);if(p2.z>pe_.z)pe_=p2;if(pl!=1&&(id==1||id==2||id==3)){f4 p3=runner(u,v,grow,pg,tm,33,trl);if(p3.z>pe_.z)pe_=p3;}}
    s*=1-.75f*wl;f3 mc={.58f,.51f,.45f};mc=mc*((.80f+.35f*vn(u*53,v*53))*(1-.22f*max(w,wl)));al=mix3(al,mc,s);rough=mix(rough,.78f,s);metal*=1-s;clr*=1-s;spec=mix(spec,.8f,s);
    float por=(rough>.42f&&metal<.4f)?1.f:0.f;float wt=max(w*.85f,wl)*(1-.55f*s);al=al*(1-.42f*wt*por);clr=max(clr,.75f*wt*(id==1?1.f:.8f));cr=mix(cr,max(cr,.075f),wt*(id==1||id==2||id==3?0.f:1.f));
    f3 Nc=N;f3 Nd=N;if(trl>0){Nc=norm(N+Tu*(trl*.10f));}
    // hide, dash and carpet have a grain; lenses have ribs
    if(dryroom&&px<.004f&&id!=110&&id!=111){float see=ss(.004f,.0008f,px);float f_=id==84?420.f:id==74?700.f:900.f;float h0=vn(u*f_,v*f_)+.5f*vn(u*f_*2.3f,v*f_*2.3f);float hu=vn(u*f_+.35f,v*f_)+.5f*vn(u*f_*2.3f+.8f,v*f_*2.3f);float hv=vn(u*f_,v*f_+.35f)+.5f*vn(u*f_*2.3f,v*f_*2.3f+.8f);float dp=(id==84?.34f:id==74?.8f:.26f)*see;N=norm(N-(Tu*(hu-h0)+Tv*(hv-h0))*dp);Nc=N;Nd=N;al=al*(1+(id==74?.55f:.16f)*see*(h0-.75f));}
    if(id==84)al=al*(.90f+.22f*vn(u*7.f,v*7.f+3));
    if(id==112){float k=ss(1.850f,1.765f,Q.y);k=.30f+1.5f*k*k;pr[4]*=k;pr[5]*=k*(.8f+.25f*k);pr[6]*=k;}
    if((id==83||id==82||id==7||id==10)&&px<.02f){float see=ss(.012f,.003f,px);float rb=.5f+.5f*cos(v*6.2831853f*42.f);float rc_=.5f+.5f*cos(u*6.2831853f*42.f);float ribs=(.35f+.65f*rb*rc_)*1.5f;float bulb=.55f+.75f*exp(-pow(frac_(v*5.2f+.1f)-.5f,2)*14.f);float k=mix(1.f,ribs*bulb,see);pr[4]*=k;pr[5]*=k;pr[6]*=k;}
    if(id==1&&px<.0025f){float o_=ss(.0025f,.0008f,px);f3 pe={vn(u*310,v*310)-.5f,vn(u*310+40,v*310+9)-.5f,0};Nc=norm(Nc+(Tu*pe.x+Tv*pe.y)*(.010f*o_));}                                         // lacquer is never quite flat
    f3 r=V+N*(2*nv);float low=r.y<0?1.f:0.f;f3 R=r;R.y=abs(R.y);float nvc=max(-dot(Nc,V),.02f);f3 rc=V+Nc*(2*nvc);float lowc=rc.y<0?1.f:0.f;f3 Rc=rc;Rc.y=abs(Rc.y);
    // inside a drop: where one looks through it (the night stands upside down there) and where its own dome throws the look
    f3 dI={0,1,0};f3 dR={0,1,0};float dF=0;float dlow=0;float drl=0;bool drop=pe_.z>.004f;if(drop){f3 q=Tu*pe_.x+Tv*pe_.y;float d2=min(pe_.x*pe_.x+pe_.y*pe_.y,1.f);f3 nD=norm(N*sqrt(max(1-.86f*d2,.03f))+q*.93f);dI=pane?norm(V-q*1.15f):norm(N*.66f-V*.12f-q*1.32f);dlow=dI.y<0?1.f:0.f;dI.y=abs(dI.y);float c_=sat(-dot(nD,V));dF=.03f+.97f*pow(1-c_,5.f);dR=V+nD*(2*max(-dot(nD,V),0.f));drl=dR.y<0?1.f:0.f;dR.y=abs(dR.y);dR=norm(dR);}
    f3 lens={0,0,0};f3 glim={0,0,0};
    bool shine=clr>.02f&&cr<.09f;f3 rim={0,0,0};float soft_=cr*.55f+sqrt(g[24]*.5f+q_[24]*.5f)*.6f+px*.0f;
    f3 dif={0,0,0};f3 sp={0,0,0};f3 cc={0,0,0};f3 pic={0,0,0};float k1=1.f/(rough*rough*rough*rough*.5f+.0025f+g[24]*.5f+q_[24]);float k2=1.f/(cr*cr*cr*cr*.5f+.0006f+g[24]*.5f+q_[24]);
    for(uniform int q=0;q<m;q++){uniform const float*uniform l=L+q*6;f3 e={l[0]-P.x,l[1]+.35f-P.y,l[2]-P.z};float d2=dot(e,e)+.12f;float id2=1.f/d2;e=e*sqrt(id2);float nl=dot(Nd,e);float w_=(max(nl,0.f)*.85f+.15f*max(nl*.5f+.5f,0.f))*id2;dif.x+=w_*l[3];dif.y+=w_*l[4];dif.z+=w_*l[5];
      float wr=id2*sat(nl*.8f+.30f)*(.22f+.78f*sat(dot(V,e)*.9f+.25f));rim.x+=wr*l[3];rim.y+=wr*l[4];rim.z+=wr*l[5];
      f3 e2={l[0]-P.x,(low>.5f?l[1]+.35f+P.y:l[1]+.35f-P.y),l[2]-P.z};float d3=dot(e2,e2)+.12f;float i3=1.f/d3;e2=e2*sqrt(i3);float cd=1-dot(R,e2);float ang=.10f*i3;float a1=1.f/(1.f/k1+ang);float x1=ex(-min(cd*a1,60.f))*a1*i3;sp.x+=x1*l[3];sp.y+=x1*l[4];sp.z+=x1*l[5];
      uniform float big=max(l[3],max(l[4],l[5]));uniform float sz=sqrt(big*lsize);uniform float ih=1.f/max(big,1e-9f);uniform float hot=max(1.f,sz/1.3f);uniform float s_=min(sz,1.3f);
      if(shine||drop){float yy=l[1]+.42f*s_;f3 e4={l[0]-P.x,(lowc>.5f?yy+P.y:yy-P.y),l[2]-P.z};float i4=rsqrt(dot(e4,e4)+.01f);e4=e4*i4;float hw=.33f*s_*i4;float hh=.47f*s_*i4;
        if(shine){float x2=seen(Rc,e4,hw,hh,pane?.004f+soft_*.25f:soft_,pane?.35f:1.f)*hot*(pane?.26f:1.f);pic.x+=x2*l[3]*ih;pic.y+=x2*l[4]*ih;pic.z+=x2*l[5]*ih;}
        if(drop){f3 e5={l[0]-P.x,(dlow>.5f?yy+P.y:yy-P.y),l[2]-P.z};e5=norm(e5);float x3=seen(dI,e5,hw,hh,.10f,1.f)*hot;lens.x+=x3*l[3]*ih;lens.y+=x3*l[4]*ih;lens.z+=x3*l[5]*ih;f3 e6={l[0]-P.x,(drl>.5f?yy+P.y:yy-P.y),l[2]-P.z};e6=norm(e6);float x4=seen(dR,e6,hw,hh,.13f,1.f)*hot;glim.x+=x4*l[3]*ih;glim.y+=x4*l[4]*ih;glim.z+=x4*l[5]*ih;}}}
    float lk=low>.5f?mirror:1.f;float lkc=lowc>.5f?mirror:1.f;
    f3 ir={sh[0]+sh[3]*Nd.y+sh[6]*Nd.x+sh[9]*Nd.z,sh[1]+sh[4]*Nd.y+sh[7]*Nd.x+sh[10]*Nd.z,sh[2]+sh[5]*Nd.y+sh[8]*Nd.x+sh[11]*Nd.z};ir.x=max(ir.x,0.f);ir.y=max(ir.y,0.f);ir.z=max(ir.z,0.f);
    {f3 sn={Nd.x,abs(Nd.y)+.22f,Nd.z};f3 sl=skyat(S3,norm(sn));ir=ir+sl*(skyk*(Nd.y<-.05f?.62f:1.f));if(id==1){float y_=ir.x*.3f+ir.y*.5f+ir.z*.2f;f3 yy_={y_*1.08f,y_*1.0f,y_*1.10f};ir=mix3(ir,yy_,m_[10]);}}                    // soft light of the whole sky, and of the sky in the lake
    f3 s1=skyat(S,Rc);f3 s0=skyat(S,R);f3 s2=skyat(S2,R);f3 s3=skyat(S3,R);float q1=sat(rough*2.5f);f3 es=q1<.5f?mix3(s0,s2,q1*2):mix3(s2,s3,q1*2-1);
    // ---- the lamps in the roof
    float gls=(id==2||id==3||id==91)?.30f:1.f;{float x=max(sp.x,max(sp.y,sp.z));sp=sp*(1/(1+x*.10f));x=max(pic.x,max(pic.y,pic.z));pic=pic*(1/(1+x*.35f));pic.y*=.74f;pic.z*=.50f;}                      // a glint is small: it may not outshine a lantern
    f3 cb={q_[0],q_[1],q_[2]};float cs=0;float cs2=0;if(ca>.01f){f3 r1={F[0]*r.x+F[1]*r.y+F[2]*r.z,F[4]*r.x+F[5]*r.y+F[6]*r.z,F[8]*r.x+F[9]*r.y+F[10]*r.z};for(uniform int j=0;j<3;j++){f3 e={q_[15+j*3]-B.x,q_[16+j*3]-B.y,q_[17+j*3]-B.z};float i2=1.f/(dot(e,e)+.02f);e=e*sqrt(i2);float cd=1-dot(r1,e);float a1=1.f/(1.f/k1+.02f*i2);float a2=1.f/(1.f/k2+.02f*i2);cs+=ex(-min(cd*a1,60.f))*a1*i2;cs2+=ex(-min(cd*a2,60.f))*a2*i2;}cs*=.30f*sat(ca*1.6f);cs2*=.30f*sat(ca*1.6f);}
    float F0=.04f*spec;float fz=pow(1-sat(nv),5.f);f3 f0={mix(F0,al.x,metal),mix(F0,al.y,metal),mix(F0,al.z,metal)};f3 fr=f0+(1-f0)*(fz*(1-rough)*(1-rough));float so=sat(ao*1.3f);
    f3 cd_=cb*ca;f3 o=al*(1-metal)*(dif*(.32f*ao)+ir*ao+cd_)+fr*((es+sp*.16f)*(lk*so)+(cd_*.35f+cb*cs)*gls);
    if(id==90)o=al*(es*(lk*so)+sp*.10f);                                                         // a mirror far away: its picture of sky.  near: rig.inc lays the true one over it
    // ---- the thin edge: violet from the sky, warm where a lantern stands beyond it
    if(!dryroom&&!pane&&metal<.5f){float ed=pow(1-sat(nv),2.6f)*(.25f+.75f*so);float dark=1-sat((al.x+al.y+al.z)*1.1f);f3 e3=skyat(S3,norm(v3(R.x,R.y+.15f,R.z)));o=o+(rim*(.55f*edgek)+e3*(.30f*skyk))*(ed*(.35f+.65f*dark)*(1-.4f*clr));}
    if(wind){s1=s1*(1-m_[11]);pic=pic*(1-m_[11]);}float fc=pow(1-sat(nvc),5.f);float cf=pane?clr*(.075f+.925f*fc)*min(paneK,1.6f):clr*(.04f+.96f*fc);cf=min(cf,1.f);o=o*(1-cf)+((s1+pic*.62f)*(lkc*so)+(cd_*.20f+cb*cs2)*gls)*cf;
    if(trl>0)o=o*(1-.16f*trl)+s1*(.05f*trl);
    if(drop){float d=sqrt(min(pe_.x*pe_.x+pe_.y*pe_.y,1.f));f3 inn=skyat(S,dI)*(dlow>.5f?mirror*1.15f:1.f)+lens*(.62f/(1+.25f*max(lens.x,lens.y)));f3 up=skyat(S,dR)*(drl>.5f?mirror:1.f);float ring=1-.80f*ss(.66f,1.f,d);float foot=ss(.25f,.92f,d)*sat(-pe_.y*1.25f);
      f3 thr=pane?inn:o*(.34f+1.00f*foot)+inn*.95f;f3 w2=thr*ring+up*(dF*.9f)+glim*(min(dF*1.4f+.03f,.45f)/(1+.4f*max(glim.x,glim.y)));o=mix3(o,w2,pe_.z*(pane?.80f:.94f));}
    o.x+=pr[4];o.y+=pr[5];o.z+=pr[6];out[i*3]=o.x;out[i*3+1]=o.y;out[i*3+2]=o.z;}}
