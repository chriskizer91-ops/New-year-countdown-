// ================ WATER CLOSE UP.  pre.py hangs this file behind paint.ispc.  nothing in here is touched unless a moment holds near=, beads= or a clear body
// ---------- the whole sky with everything in it, as one square picture (looked up by direction), with smaller copies of itself
struct Env{const uniform float*uniform p;int n,lv;int off[14];float fr,fg,fb,r0,sx,sy,sz;float fake,pop;const uniform float*uniform cau;const uniform float*uniform flo;int cn,fn;float x0,z0,size,deep;};      // fr: what the salt sends up.  sx: where the light comes from
struct Mesh{const uniform float*uniform v;const uniform unsigned int*uniform t;const uniform float*uniform nd;};  // v: 14 floats like every body
struct Near{float x0,z0,size;int n;const uniform float*uniform h;const uniform float*uniform cau;             // moving water: height, light net and shade (2 floats)
  int fn,flv;int foff[14];const uniform float*uniform f;                                                     // floor under it: height slope slope colour
  float hi,lo,peak,deep,caus,glint,wetk,tr,tg,tb,sub,lk;};
static inline f3 env1(const uniform Env &e,int l,float u,float v){int n=e.n>>l;float x=clamp(u*n-.5f,0.f,n-1.001f);float y=clamp(v*n-.5f,0.f,n-1.001f);int xi=(int)x;int yi=(int)y;float a=x-xi;float b=y-yi;
  #pragma ignore warning(perf)
  int o=e.off[l];int i=o+(yi*n+xi)*3;int j=i+3;int k=i+n*3;int q=k+3;f3 r;
  #pragma ignore warning(perf)
  r.x=mix(mix(e.p[i],e.p[j],a),mix(e.p[k],e.p[q],a),b);
  #pragma ignore warning(perf)
  r.y=mix(mix(e.p[i+1],e.p[j+1],a),mix(e.p[k+1],e.p[q+1],a),b);
  #pragma ignore warning(perf)
  r.z=mix(mix(e.p[i+2],e.p[j+2],a),mix(e.p[k+2],e.p[q+2],a),b);return r;}
static inline f3 envmap(const uniform Env &e,f3 d,float ang){float y=max(d.y,0.f);float k=1.f/(abs(d.x)+y+abs(d.z)+1e-9f);float a=d.x*k;float b=d.z*k;float u=(a+b)*.5f+.5f;float v=(a-b)*.5f+.5f;float l=clamp(1.442695f*log(max(ang*e.n*.42f,1.f)),0.f,e.lv-1.01f);int li=(int)l;return mix3(env1(e,li,u,v),env1(e,li+1,u,v),l-li);}
export void env_pack(uniform float out[],uniform int n,const uniform float*uniform const uniform F[],const uniform Cam C5[],const uniform int fw[],const uniform int fh[]){
  for(uniform int y=0;y<n;y++)foreach(x=0...n){float a=((x+.5f)/n)*2-1;float b=((y+.5f)/n)*2-1;f3 d;d.x=(a+b)*.5f;d.z=(a-b)*.5f;d.y=1-abs(d.x)-abs(d.z);d=norm(d);float ax=abs(d.x);float az=abs(d.z);int f=d.y>=max(ax,az)?4:(ax>az?(d.x>0?0:1):(d.z>0?2:3));f3 o={0,0,0};
    for(uniform int q=0;q<5;q++){if(f==q){const uniform Cam &c=C5[q];float z=max(d.x*c.fx+d.y*c.fy+d.z*c.fz,.01f);float sx=c.cx+c.f*(d.x*c.rx+d.y*c.ry+d.z*c.rz)/z;float sy=c.cy-c.f*(d.x*c.ux+d.y*c.uy+d.z*c.uz)/z;o=samp3(F[q],fw[q],fh[q],sx,sy);}}
    int i=(y*n+x)*3;
    #pragma ignore warning(perf)
    out[i]=min(o.x,12.f);
    #pragma ignore warning(perf)
    out[i+1]=min(o.y,12.f);
    #pragma ignore warning(perf)
    out[i+2]=min(o.z,12.f);}}
// salt under p, along d: its colour, the light net on it and the shade of what stands there
static inline float cell(const uniform float*uniform G,uniform int n,uniform int st,float u,float v){float x=clamp(u*n-.5f,0.f,n-1.01f);float y=clamp(v*n-.5f,0.f,n-1.01f);int xi=(int)x;int yi=(int)y;float a=x-xi;float b=y-yi;int i=(yi*n+xi)*st;int j=i+st;int k=i+n*st;int l=k+st;
  #pragma ignore warning(perf)
  return mix(mix(G[i],G[j],a),mix(G[k],G[l],a),b);}
static inline float under_(const uniform Env &e,f3 p,f3 d){if(e.cau==NULL)return 1.f;float t=(p.y+e.deep)/max(-d.y,.12f);float u=(p.x+d.x*max(t,0.f)-e.x0)/e.size;float v=(p.z+d.z*max(t,0.f)-e.z0)/e.size;if(u<0||v<0||u>1||v>1)return 1.f;
  float c=min(cell(e.cau,e.cn,2,u,v),3.5f);float s=cell(e.cau+1,e.cn,2,u,v);float a=cell(e.flo+3,e.fn,4,u,v);float gx=cell(e.flo+1,e.fn,4,u,v);float gz=cell(e.flo+2,e.fn,4,u,v);float n=1.f/sqrt(1+gx*gx+gz*gz);return (.35f+.65f*c)*s*a*1.9f*(.25f+.75f*max((e.sy-gx*e.sx-gz*e.sz)*n/max(e.sy,.3f),0.f));}
// what a look sees that has left the water: the sky, or the mirror and the salt under it.  wet: it is still in the water and goes down to the salt
static inline f3 look(const uniform Env &e,f3 p,f3 d,float ang,bool wet){f3 fl={e.fr,e.fg,e.fb};
  float gr=.7f+.6f*(vn((p.x+d.x*.02f)*160.f,(p.z+d.z*.02f)*160.f)*.6f+vn((p.x+d.x*.02f)*420.f,(p.z+d.z*.02f)*420.f)*.4f);if(wet&&d.y<0){float q=under_(e,p,d);return fl*q;}if(d.y>=0)return envmap(e,d,ang);
  f3 r=d;r.y=-d.y;float F=e.r0+(1-e.r0)*pow(max(1-sat(-d.y),.0001f),3.2f);return envmap(e,r,ang)*F+fl*((1-F)*gr);}
static inline float fresnel(float c,float eta){float s2=eta*eta*(1-c*c);if(s2>=1)return 1.f;float ct=sqrt(1-s2);float a=(eta*c-ct)/(eta*c+ct);float b=(c-eta*ct)/(c+eta*ct);return .5f*(a*a+b*b);}
static inline f3 bend(f3 d,f3 N,float c,float eta){float s2=eta*eta*(1-c*c);float ct=sqrt(max(1-s2,0.f));return norm(d*eta+N*(eta*c-ct));}
static inline float turned(f3 a,uniform int k,float ok){f3 b={shuffle(a.x,programIndex^k),shuffle(a.y,programIndex^k),shuffle(a.z,programIndex^k)};float o=shuffle(ok,programIndex^k);f3 q=a-b;return (ok>.5f&&o>.5f)?len(q):.0f;}
// the picture itself, where a look goes nearly straight through (way: how far behind it stands): then truck, people and lanterns behind stand in the water in full sharpness
static inline f3 straight(const uniform Cam &c,const uniform float*uniform T,uniform int W,uniform int H,uniform float U,f3 p,f3 d,f3 d0,float &k,uniform float way){k=0;f3 o={0,0,0};if(T==NULL)return o;float far=d.y<0?min(p.y/max(-d.y,1e-4f),way):way;if(U<0&&d.y<0&&way>=40.f)return o;f3 q=p+d*far;f3 e={q.x-c.px,q.y*U-c.py,q.z-c.pz};float z=e.x*c.fx+e.y*c.fy+e.z*c.fz;float sx=c.cx+c.f*(e.x*c.rx+e.y*c.ry+e.z*c.rz)/max(z,.01f);float sy=c.cy-c.f*(e.x*c.ux+e.y*c.uy+e.z*c.uz)/max(z,.01f);
  float m=min(min(sx,W-sx),min(sy,H-sy));k=ss(2.f,40.f,m)*(way<40.f?1.f:ss(.30f,.12f,len(d-d0)));if(z<.05f)k=0;if(k>0)o=samp3(T,W,H,sx,sy);return o;}
// ---------- free drops.  every one a true lens: light bends going in and going out.  sprite of w x h dots, k*k blocks of four looks each
export void bead(uniform float out[],uniform int w,uniform int h,uniform float X0,uniform float Y0,uniform float step,uniform int kk,const uniform Cam &c,uniform float U,const uniform Env &e,const uniform float R[],uniform float tm,uniform float ior){ // R: x y z  axis(3) radius stretch wobble phase
  uniform f3 A={R[3],R[4],R[5]};uniform float s=R[7];uniform float ia=1.f/(R[6]*s*s);uniform float ib=sqrt(s)/R[6];uniform f3 O={c.px-R[0],c.py*U-R[1],c.pz-R[2]};uniform float wn=1.f/(4*kk*kk);uniform float wob=R[8];
  uniform f3 B1={A.y,-A.x,0};if(abs(A.z)>.9f){B1.x=0;B1.y=A.z;B1.z=-A.y;}uniform float il=1.f/sqrt(B1.x*B1.x+B1.y*B1.y+B1.z*B1.z+1e-12f);B1=B1*il;uniform f3 B2={A.y*B1.z-A.z*B1.y,A.z*B1.x-A.x*B1.z,A.x*B1.y-A.y*B1.x};
  for(uniform int i=0;i<w*h*4;i++)out[i]=0;
  for(uniform int y=0;y<h;y++)for(uniform int q=0;q<kk*kk;q++)foreach(i=0...w*4){int x=i>>2;uniform float bx=(q%kk);uniform float by=(q/kk);float jx=(bx+((i&1)+.5f)*.5f)/kk;float jy=(by+(((i>>1)&1)+.5f)*.5f)/kk;
    f3 d=ray(c,X0+(x+jx)*step,Y0+(y+jy)*step);d.y*=U;f3 d0=d;
    #define TO(v) v3(dot(v,A)*ia,dot(v,B1)*ib,dot(v,B2)*ib)
    #define BACK(v) (A*(v.x*ia)+B1*(v.y*ib)+B2*(v.z*ib))
    f3 o=TO(O);f3 v=TO(d);float a=dot(v,v);float b=dot(o,v);float cc=dot(o,o)-1;float D=b*b-a*cc;float ok=0;f3 De={0,1,0};f3 Dr={0,1,0};f3 D2={0,1,0};float F=0;float F2=0;f3 P={0,0,0};f3 Pe={0,0,0};float edge=0;
    if(D>0){float t=(-b-sqrt(D))/a;if(t>0){f3 n=o+v*t;f3 N=norm(BACK(n));
        if(wob>0){float an=atan2(n.z,n.y)*2.f+R[9];f3 T1={cos(an*1.f+n.x*3.f),sin(an+n.x*4.f),cos(n.x*5.f+R[9])};N=norm(N+T1*wob);}
        float cs=max(-dot(N,d),.001f);P=O+d*t;P=P+v3(R[0],R[1],R[2]);ok=1;F=fresnel(cs,1/ior);Dr=d+N*(2*cs);f3 dd=bend(d,N,cs,1/ior);f3 pp=n;edge=1-cs;
        for(uniform int k=0;k<3;k++){f3 vv=TO(dd);f3 nx=pp+vv*(-2*dot(pp,vv)/dot(vv,vv));f3 M=norm(BACK(nx));float cm=dot(M,dd);float f=fresnel(cm,ior);
          if(k==0){Pe=BACK(nx);De=dd;if(f<1){De=bend(dd,M*-1.f,cm,ior);}else{De=dd-M*(2*cm);}F2=f;dd=dd-M*(2*cm);pp=nx;}
          else if(k==1){D2=dd;if(f<1)D2=bend(dd,M*-1.f,cm,ior);}}}}
    float a1=max(turned(De,1,ok),turned(De,2,ok));float a2=max(turned(Dr,1,ok),turned(Dr,2,ok));
    if(ok>.5f){f3 C=look(e,P,De,a1,false)*((1-F)*(1-F2))+look(e,P,Dr,a2,false)*F+look(e,P,D2,.05f,false)*((1-F)*F2*(1-F2));
      // light that a drop gathers from every lantern round it: the bright crescent opposite the light
      f3 S={e.sx,e.sy,e.sz};float g=max(dot(norm(De),S),0.f);C=C+look(e,P,De,.6f,false)*(e.fake*ss(.35f,.95f,edge)*(1-F));
      float lu=max(C.x,C.y);C=C*(1+e.pop*ss(.30f,1.3f,lu));int j=x*4;
      foreach_active(l){uniform int m=(y*w)*4+extract(j,l);out[m]+=extract(C.x,l)*wn;out[m+1]+=extract(C.y,l)*wn;out[m+2]+=extract(C.z,l)*wn;out[m+3]+=wn;}}}}
// ---------- any clear shape: the triangles are searched for every look, in and out again
static bool find(const uniform Mesh &m,f3 o,f3 d,float t0,float &T,int &id,float &U_,float &V_){
  f3 iv={1.f/(abs(d.x)<1e-9f?1e-9f:d.x),1.f/(abs(d.y)<1e-9f?1e-9f:d.y),1.f/(abs(d.z)<1e-9f?1e-9f:d.z)};int st[36];int sp=0;int cur=0;bool got=false;
  while(cur>=0){
    #pragma ignore warning(perf)
    int a=intbits(m.nd[cur*8+6]);
    #pragma ignore warning(perf)
    int n=intbits(m.nd[cur*8+7]);
    if(n>0){for(int k=a;k<a+n;k++){
        #pragma ignore warning(perf)
        int i0=m.t[k*3]*14;
        #pragma ignore warning(perf)
        int i1=m.t[k*3+1]*14;
        #pragma ignore warning(perf)
        int i2=m.t[k*3+2]*14;
        #pragma ignore warning(perf)
        f3 A={m.v[i0],m.v[i0+1],m.v[i0+2]};
        #pragma ignore warning(perf)
        f3 B={m.v[i1],m.v[i1+1],m.v[i1+2]};
        #pragma ignore warning(perf)
        f3 C={m.v[i2],m.v[i2+1],m.v[i2+2]};
        f3 e1=B-A;f3 e2=C-A;f3 p={d.y*e2.z-d.z*e2.y,d.z*e2.x-d.x*e2.z,d.x*e2.y-d.y*e2.x};float det=dot(e1,p);if(abs(det)<1e-20f)continue;float id_=1.f/det;f3 s=o-A;float u=dot(s,p)*id_;if(u<-1e-5f||u>1.00001f)continue;f3 q={s.y*e1.z-s.z*e1.y,s.z*e1.x-s.x*e1.z,s.x*e1.y-s.y*e1.x};float v=dot(d,q)*id_;if(v<-1e-5f||u+v>1.00001f)continue;float t=dot(e2,q)*id_;if(t>t0&&t<T){T=t;id=k;U_=u;V_=v;got=true;}}
      if(sp>0){sp--;cur=st[sp];}else cur=-1;}
    else{float ta[2];
      for(uniform int c=0;c<2;c++){int j=(a+c)*8;
        #pragma ignore warning(perf)
        float x0=(m.nd[j]-o.x)*iv.x;
        #pragma ignore warning(perf)
        float x1=(m.nd[j+3]-o.x)*iv.x;
        #pragma ignore warning(perf)
        float y0=(m.nd[j+1]-o.y)*iv.y;
        #pragma ignore warning(perf)
        float y1=(m.nd[j+4]-o.y)*iv.y;
        #pragma ignore warning(perf)
        float z0=(m.nd[j+2]-o.z)*iv.z;
        #pragma ignore warning(perf)
        float z1=(m.nd[j+5]-o.z)*iv.z;
        float lo=max(max(min(x0,x1),min(y0,y1)),max(min(z0,z1),t0));float hi=min(min(max(x0,x1),max(y0,y1)),min(max(z0,z1),T));ta[c]=lo<=hi*1.00001f?lo:1e30f;}
      bool l=ta[0]<1e29f;bool r=ta[1]<1e29f;
      if(l&&r){int nearer=ta[0]<=ta[1]?a:a+1;int other=ta[0]<=ta[1]?a+1:a;if(sp<36){st[sp]=other;sp++;}cur=nearer;}
      else if(l)cur=a;else if(r)cur=a+1;else if(sp>0){sp--;cur=st[sp];}else cur=-1;}}
  return got;}
static inline f3 vat(const uniform Mesh &m,int i,uniform int k){f3 o;
  #pragma ignore warning(perf)
  o.x=m.v[i+k];
  #pragma ignore warning(perf)
  o.y=m.v[i+k+1];
  #pragma ignore warning(perf)
  o.z=m.v[i+k+2];return o;}
export void clearmesh(uniform float out[],uniform float zo[],uniform int w,uniform int h,uniform float X0,uniform float Y0,const uniform Cam &c,uniform float U,const uniform Env &e,const uniform Mesh &m,const uniform float*uniform T,uniform int W,uniform int H,uniform float ior,uniform int most,uniform float way){
  for(uniform int i=0;i<w*h*4;i++)out[i]=0;for(uniform int i=0;i<w*h;i++)zo[i]=0;uniform f3 O={c.px,c.py*U,c.pz};
  for(uniform int y=0;y<h;y++)foreach(i=0...w*4){int x=i>>2;float jx=((i&1)+.5f)*.5f;float jy=(((i>>1)&1)+.5f)*.5f;f3 d=ray(c,X0+x+jx,Y0+y+jy);d.y*=U;f3 d0=d;f3 o=O;
    float ok=0;float t1=0;float al=0;f3 Dr={0,1,0};f3 De={0,1,0};f3 Pr={0,0,0};f3 thr={1,1,1};float F0=0;bool wet=false;float bent=0;float okr=0;f3 ex={0,0,0};f3 hue={1,1,1};
    for(uniform int b=0;b<most;b++){float t=1e9f;int id=-1;float u=0;float v=0;if(!find(m,o,d,b==0?1e-4f:2e-5f,t,id,u,v))break;
      #pragma ignore warning(perf)
      int i0=m.t[id*3]*14;
      #pragma ignore warning(perf)
      int i1=m.t[id*3+1]*14;
      #pragma ignore warning(perf)
      int i2=m.t[id*3+2]*14;
      f3 A=vat(m,i0,0);f3 e1=vat(m,i1,0)-A;f3 e2=vat(m,i2,0)-A;f3 g={e1.y*e2.z-e1.z*e2.y,e1.z*e2.x-e1.x*e2.z,e1.x*e2.y-e1.y*e2.x};g=norm(g);bool ent=dot(d,g)<0;f3 N=norm(vat(m,i0,3)*(1-u-v)+vat(m,i1,3)*u+vat(m,i2,3)*v);if(dot(N,g)<0)N=N*-1.f;if(!ent){N=N*-1.f;g=g*-1.f;}
      float cs=-dot(N,d);if(cs<.02f){N=norm(N+g*(.03f-cs));cs=max(-dot(N,d),.01f);}
      o=o+d*t;if(way<40.f&&!ent){wet=false;break;}                                      // a thin skin of water: it lies on the paper, the light goes straight on into it
      if(b==0){t1=t;ok=1;f3 q=vat(m,i0,9)*(1-u-v)+vat(m,i1,9)*u+vat(m,i2,9)*v;al=q.y;if(way<40.f)hue=vat(m,i0,6)*(1-u-v)+vat(m,i1,6)*u+vat(m,i2,6)*v;}                        // ao carries how much of it is there, rgb how much more light wet paper lets through
      float eta=ent?1/ior:ior;float F=fresnel(cs,eta);if(ent&&way>=40.f){float w=ss(.034f,.004f,o.y)*ss(-.10f,.60f,N.y);F=mix(F,e.r0+(1-e.r0)*pow(max(1-cs,.0001f),3.2f),w);}
      if(F>=1){d=norm(d+N*(2*cs));continue;}
      f3 r=norm(d+N*(2*cs));if(ent){if(b==0){Dr=r;Pr=o;F0=F;okr=1;}else if(b<4){ex=ex+look(e,o,r,.02f,false)*(thr.x*F);}}else if(b<3){ex=ex+look(e,o,r,.06f,false)*(thr.x*F*.6f);}
      thr=thr*(1-F);d=bend(d,N,cs,eta);wet=ent;}
    De=d;float a1=max(turned(De,1,ok),turned(De,2,ok));float a2=max(turned(Dr,1,okr),turned(Dr,2,okr));
    if(ok>.5f){float k=0;f3 s=straight(c,T,W,H,U,o,De,d0,k,way);f3 C=look(e,o,De,a1,wet&&o.y<.03f);if(!wet)C=mix3(C,s,k);if(way<40.f){C.x*=hue.x;C.y*=hue.y;C.z*=hue.z;}C=C*thr.x+ex;if(okr>.5f)C=C+look(e,Pr,Dr,a2,false)*F0;al=sat(al);float z=1.f/max(t1*(d0.x*c.fx+d0.y*U*c.fy+d0.z*c.fz),1e-4f);
      foreach_active(l){uniform int p=y*w+extract(x,l);uniform float g=extract(al,l)*.25f;out[p*4]+=extract(C.x,l)*g;out[p*4+1]+=extract(C.y,l)*g;out[p*4+2]+=extract(C.z,l)*g;out[p*4+3]+=g;zo[p]=max(zo[p],extract(z,l));}}}}
// ---------- the water near the eye: it has a height, the light bends into it, and the salt under it stands up
static inline float gr1(const uniform float*uniform G,uniform int n,uniform int st,float u,float v){float x=clamp(u*n-.5f,0.f,n-1.01f);float y=clamp(v*n-.5f,0.f,n-1.01f);int xi=(int)x;int yi=(int)y;float a=x-xi;float b=y-yi;int i=(yi*n+xi)*st;int j=i+st;int k=i+n*st;int l=k+st;
  #pragma ignore warning(perf)
  return mix(mix(G[i],G[j],a),mix(G[k],G[l],a),b);}
static inline f4 fl1(const uniform Near &k,int l,float u,float v){int n=k.fn>>l;float x=clamp(u*n-.5f,0.f,n-1.01f);float y=clamp(v*n-.5f,0.f,n-1.01f);int xi=(int)x;int yi=(int)y;float a=x-xi;float b=y-yi;
  #pragma ignore warning(perf)
  int i=k.foff[l]+(yi*n+xi)*4;int j=i+4;int p=i+n*4;int q=p+4;f4 o;
  #pragma ignore warning(perf)
  o.x=mix(mix(k.f[i],k.f[j],a),mix(k.f[p],k.f[q],a),b);
  #pragma ignore warning(perf)
  o.y=mix(mix(k.f[i+1],k.f[j+1],a),mix(k.f[p+1],k.f[q+1],a),b);
  #pragma ignore warning(perf)
  o.z=mix(mix(k.f[i+2],k.f[j+2],a),mix(k.f[p+2],k.f[q+2],a),b);
  #pragma ignore warning(perf)
  o.w=mix(mix(k.f[i+3],k.f[j+3],a),mix(k.f[p+3],k.f[q+3],a),b);return o;}
static inline float flh(const uniform Near &k,float u,float v){return gr1(k.f+k.foff[1],k.fn>>1,4,u,v);}
static inline f4 flo(const uniform Near &k,float u,float v,float fm){float l=clamp(1.442695f*log(max(fm*k.fn/k.size,1.f)),0.f,k.flv-1.01f);int li=(int)l;f4 a=fl1(k,li,u,v);f4 b=fl1(k,li+1,u,v);return a+(b-a)*(l-li);}
// salt: f height slopes colour; g light of the lanterns and its direction.  wet 1 under water, 0 bone dry
static inline f3 salt_(const uniform Near &k,const uniform Wat &w,f4 f,varying float g[5],float cau,float shade,float wet,f3 V,float X,float Z){
  f3 n=norm(v3(-f.y,1,-f.z));f3 l;l.x=g[3];l.z=g[4];l.y=sqrt(max(1-l.x*l.x-l.z*l.z,.06f));l=norm(l);float nl=dot(n,l);float dif=max(nl*(1-k.sub)+k.sub*(nl*.5f+.5f),0.f)/max(l.y,.30f);f3 h=norm(l-V);float nh=max(dot(n,h),0.001f);
  float gl=k.glint*pow(nh,mix(70.f,160.f,wet))*mix(1.f,.22f,wet)*min(1.f/max(l.y,.3f),2.5f);float hu=.55f+.45f*n.y;float dry=1-wet;float a=f.w*mix(1.f,1.28f,dry);
  f3 o;o.x=a*(g[0]*(dif*cau)+w.ax*hu)+g[0]*gl;o.y=a*.94f*(g[1]*(dif*cau)+w.ay*hu)+g[1]*gl;o.z=a*.88f*(g[2]*(dif*cau)+w.az*hu)+g[2]*gl;return o*shade;}
export void water2(uniform float out[],uniform float ZO[],uniform int W,uniform int H,const uniform Cam &c,const uniform Wat &w,const uniform Near &k,const uniform Env &ev,
    const uniform float*uniform U,const uniform float*uniform UD,uniform int UW,uniform int UH,uniform int mx,uniform int my,
    const uniform float*uniform const uniform G[],uniform int levels,const uniform float*uniform const uniform salt[],uniform int sn,uniform int slev,
    const uniform float*uniform E,uniform int EW,uniform int EH,uniform float estep){
  uniform float is=1.f/k.size;
  for(uniform int y=0;y<H;y++)foreach(x=0...W){f3 d=ray(c,x+.5f,y+.5f);if(d.y>=-1e-4f)continue;float t=c.py/-d.y;f3 P={c.px+d.x*t,0,c.pz+d.z*t};float cs=-d.y;float fp=t/c.f;float fl=fp/max(cs,1e-3f);float fm=sqrt(fp*fl);
    float u=(P.x-w.x0)/w.size;float v=(P.z-w.z0)/w.size;float ins=ss(0.f,.08f,u)*ss(1.f,.92f,u)*ss(0.f,.08f,v)*ss(1.f,.92f,v);float dry=0;f3 X={0,0,0};
    if(ins>0){ // where does the look meet water, and does salt stand in its way before
      float top=max(k.hi,k.peak);float ta=max((c.py-top)/cs,.02f);float tb=(c.py-k.lo)/cs;uniform int N1=22;if(k.peak<=0&&k.hi-k.lo<=.004f)N1=7;if(k.hi-k.lo>.008f)N1=44;float dt=(tb-ta)/N1;float q=ta;float pr=1;float pq=ta;bool done=false;float hiq=ta;float hr_=-1;
      for(uniform int s=0;s<=N1;s++){float qq=ta+dt*s;float a=(c.px+d.x*qq-k.x0)*is;float b=(c.pz+d.z*qq-k.z0)*is;float hw=gr1(k.h,k.n,1,a,b);if(k.peak>0){float hs=flh(k,a,b);hw=max(hw,hs);}float df=c.py-cs*qq-hw*ins;if(df<=0){q=pq+(qq-pq)*sat(pr/(pr-df+1e-9f));hiq=qq;hr_=df;done=true;break;}pr=df;pq=qq;q=qq;}
      for(uniform int s=0;s<5;s++){float a=(c.px+d.x*q-k.x0)*is;float b=(c.pz+d.z*q-k.z0)*is;float hw=gr1(k.h,k.n,1,a,b);if(k.peak>0){float hs=flh(k,a,b);hw=max(hw,hs);}float df=c.py-cs*q-hw*ins;if(done){if(df>0){pq=q;pr=df;}else{hiq=q;hr_=df;}float e_=sat(pr/(pr-hr_+1e-9f));q=pq+(hiq-pq)*mix(e_,.5f,.35f);}else q+=clamp(df/cs*.7f,-dt,dt);}
      t=q;P.x=c.px+d.x*t;P.z=c.pz+d.z*t;P.y=c.py+d.y*t;u=(P.x-w.x0)/w.size;v=(P.z-w.z0)/w.size;fp=t/c.f;fl=fp/max(cs,1e-3f);fm=sqrt(fp*fl);}
    float gx=0;float gz=0;float lap=0;float lost=0;
    if(ins>0){float lv=clamp((1.442695f*log(max(fm*w.n/w.size,1e-4f)))+.0f,0.f,levels-1.01f);int li=(int)lv;f3 a={0,0,0};f3 b={0,0,0};for(uniform int q=0;q<levels;q++){if(li==q)a=grid(G[q],w.n>>q,u,v);if(li+1==q)b=grid(G[q],w.n>>q,u,v);}a=mix3(a,b,lv-li);gx=a.x*ins;gz=a.y*ins;lap=a.z*ins;}
    if(w.amp>0){static const uniform float kx[8]={3.1,-2.2,5.3,1.4,-7.7,9.6,12.9,-16.4};static const uniform float kz[8]={1.7,4.1,-3.6,7.9,5.2,-8.8,11.3,9.1};for(uniform int q=0;q<8;q++){uniform float kk=sqrt(kx[q]*kx[q]+kz[q]*kz[q]);float at=ex(-kk*kk*fl*fl*1.15f);lost+=w.amp*w.amp/kk*(1-at*at)*.5f;float s=cos(kx[q]*P.x+kz[q]*P.z-sqrt(9.8f*kk*.25f)*w.t+q*1.9f+1.3f*sin(.21f*P.x*kz[q]*.3f+.17f*P.z+q))*w.amp*at/sqrt(kk);gx+=s*kx[q]/kk;gz+=s*kz[q]/kk;}}
    float gap=.02f;f4 fs={0,0,0,.5f};
    if(ins>0){fs=flo(k,(P.x-k.x0)*is,(P.z-k.z0)*is,fm);float hw=gr1(k.h,k.n,1,(P.x-k.x0)*is,(P.z-k.z0)*is);gap=hw-fs.x;                                        // water climbs a little at everything that stands out of it
      if(k.peak>0){dry=ss(.0004f,-.0004f,gap)*ins;float me=ex(-max(gap,0.f)/.0013f)*ins*.85f*ss(.004f,.0012f,fm);gx=mix(gx,clamp(fs.y,-1.6f,1.6f),me);gz=mix(gz,clamp(fs.z,-1.6f,1.6f),me);}}
    f3 N={-gx,1,-gz};N=norm(N);float nd=dot(N,d);{float lim=min(.03f,cs*.5f);if(nd>-lim){N=norm(N-d*(nd+lim*1.3f));nd=dot(N,d);}}f3 r=d-N*(2*nd);r.y=max(r.y,.002f);r=norm(r);
    f3 D;D.x=r.x;D.y=-r.y;D.z=r.z;float sx=x+.5f+mx;float sy=y+.5f+my;int ui=((int)sy*UW+(int)sx);
    #pragma ignore warning(perf)
    float far=max(UD[ui]-t,.02f);
    for(uniform int it=0;it<5;it++){f3 Q=P+D*far;f3 e={Q.x-c.px,Q.y-c.py,Q.z-c.pz};float zz=max(e.x*c.fx+e.y*c.fy+e.z*c.fz,.01f);sx=c.cx+c.f*(e.x*c.rx+e.y*c.ry+e.z*c.rz)/zz+mx;sy=c.cy-c.f*(e.x*c.ux+e.y*c.uy+e.z*c.uz)/zz+my;
      if(sx<0||sy<0||sx>=UW||sy>=UH)break;int a=(int)sx;int b=(int)sy;
      #pragma ignore warning(perf)
      float f2_=max(UD[b*UW+a]-t,.02f);
      if(it==4){int a0=max(a-2,0);int a1=min(a+2,UW-1);int b0=max(b-2,0)*UW;int b1=min(b+2,UH-1)*UW;                          // the soft edge of something near does not count as sky
        #pragma ignore warning(perf)
        float m1=min(UD[b0+a],UD[b1+a]);
        #pragma ignore warning(perf)
        float m2=min(UD[b*UW+a0],UD[b*UW+a1]);f2_=min(f2_,max(min(m1,m2)-t,.02f));}
      if(it==0)far=min(far,f2_)*.5f+f2_*.5f;else if(it<4)far=mix(far,f2_,.6f);else if(abs(f2_-far)>.10f*max(min(far,f2_),.05f)){far=min(far,f2_);f3 Q2=P+D*far;f3 e2={Q2.x-c.px,Q2.y-c.py,Q2.z-c.pz};float z2=max(e2.x*c.fx+e2.y*c.fy+e2.z*c.fz,.01f);sx=c.cx+c.f*(e2.x*c.rx+e2.y*c.ry+e2.z*c.rz)/z2+mx;sy=c.cy-c.f*(e2.x*c.ux+e2.y*c.uy+e2.z*c.uz)/z2+my;}}
    bool on=false;if(w.hr>.5f){int j=clamp((int)sy,0,UH-1)*UW+clamp((int)sx,0,UW-1);
      #pragma ignore warning(perf)
      float b1=w.rim[j];on=b1<2999.f;}
    f3 M=samp3(U,UW,UH,sx,sy);float m_=min(min(sx,UW-sx),min(sy,UH-sy));float ko=max(ss(30.f,2.f,m_),ins*ss(.13f,.30f,sqrt(gx*gx+gz*gz)));if(ko>0){float cu=2*fm*abs(lap)+fp;M=mix3(M,envmap(ev,r,cu),ko);}
    if(w.rough>0){float sg=w.rough*sqrt(sat(fl*2.2f+.15f));sg=sqrt(sg*sg+lost*.55f);if(sg>.0015f){float jt=frac_((x+.5f)*.7548777f+(y+.5f)*.5698403f)*.36f-.18f;f3 a={0,0,0};float wt=0;bool nb=false;if(w.hr>.5f)nb=body_near(w,UW,my,c,P,D,far,sg,sx,sy);
      cif(nb){bool seam=seam_at(w,UW,UH,sx,sy,on);for(uniform int q=0;q<21;q++){float o=((uniform float)q-10.f+jt)*.24f;float g=ex(-.5f*o*o);f3 E1=D;E1.y=min(D.y+sg*o,-.0005f);E1=norm(E1);a=a+below_soft(U,UD,UW,UH,mx,my,c,w,P,E1,far,on,t,seam,sx,sy,q)*g;wt+=g;}}
      else for(uniform int q=0;q<21;q++){float o=((uniform float)q-10.f+jt)*.24f;float g=ex(-.5f*o*o);f3 E1=D;E1.y=min(D.y+sg*o,-.0005f);E1=norm(E1);f3 Q=P+E1*far;f3 e={Q.x-c.px,Q.y-c.py,Q.z-c.pz};float zz=max(e.x*c.fx+e.y*c.fy+e.z*c.fz,.01f);float ax=c.cx+c.f*(e.x*c.rx+e.y*c.ry+e.z*c.rz)/zz+mx;float ay=c.cy-c.f*(e.x*c.ux+e.y*c.uy+e.z*c.uz)/zz+my;a=a+samp3(U,UW,UH,ax,ay)*g;wt+=g;}M=mix3(a*(1.f/wt),M,ko);}}
    float F=w.r0+(1-w.r0)*pow(max(1-sat(-nd),.0001f),3.2f);F*=1-dry;f3 o=M*F;float fr=(1-F)*w.floor;
    if(fr>.001f){float ex_=clamp((x+.5f)/estep-.5f,0.f,EW-1.01f);float ey=clamp((y+.5f)/estep-.5f,0.f,EH-1.01f);int xi=(int)ex_;int yi=(int)ey;float fa=ex_-xi;float fb=ey-yi;uniform int n=EW*EH;int i=yi*EW+xi;float g[5];for(uniform int q=0;q<5;q++){
        #pragma ignore warning(perf)
        g[q]=mix(mix(E[i+q*n],E[i+1+q*n],fa),mix(E[i+EW+q*n],E[i+EW+1+q*n],fa),fb);}
      {float q=1+(k.lk-1)*ins;g[0]*=q;g[1]*=q;g[2]*=q;}
      f3 dr=bend(d,N,sat(-nd),.752f);f3 co={0,0,0};
      if(ins<1){float su=(P.x-gx*.15f)/20.f;float sv=(P.z-gz*.15f)/20.f;float lv=clamp((1.442695f*log(max(fm*sn/20.f,1e-4f))),0.f,slev-1.01f);int li=(int)lv;f4 a={0,0,0,0};f4 b={0,0,0,0};for(uniform int q=0;q<slev;q++){if(li==q)a=tex4(salt[q],sn>>q,su,sv);if(li+1==q)b=tex4(salt[q],sn>>q,su,sv);}a=a+(b-a)*(lv-li);
        float rel=max(.12f,1-1.25f*(a.y*g[3]+a.z*g[4]));float cau=clamp(1-lap*w.caus,.35f,3.2f);co.x=a.x*(g[0]*rel*cau+w.ax);co.y=a.x*.94f*(g[1]*rel*cau+w.ay);co.z=a.x*.86f*(g[2]*rel*cau+w.az);}
      if(ins>0){f3 S=P;float path=0;
        if(dry<1&&fm<.008f){float dn=1.f/max(-dr.y,.2f);float want=(P.y+k.deep*1.25f)*dn;float st=want/9;float pg=max(gap,0.f);float l0=0;path=0;for(uniform int s=1;s<=9;s++){float l1=st*s;float a=(P.x+dr.x*l1-k.x0)*is;float b=(P.z+dr.z*l1-k.z0)*is;float gp=P.y+dr.y*l1-flh(k,a,b);path=l1;if(gp<=0){path=l0+(l1-l0)*sat(pg/(pg-gp+1e-9f));break;}pg=gp;l0=l1;}S=P+dr*path;}
        float a=(S.x-k.x0)*is;float b=(S.z-k.z0)*is;f4 q=flo(k,a,b,fm);float ca=gr1(k.cau,k.n,2,a,b);float sh=gr1(k.cau+1,k.n,2,a,b);ca=max(mix(1.f,ca,k.caus*ins),.0f);float wet=dry>.5f?ss(.0065f,.0008f,-gap)*k.wetk:1.f;f3 z=salt_(k,w,q,g,mix(ca,1.f,dry),sh,wet,d,S.x,S.z);
        f3 ab={ex(-path*k.tr),ex(-path*k.tg),ex(-path*k.tb)};z=z*ab;
        if(dry>0&&wet>0){f3 n2=norm(v3(-q.y,1,-q.z));float nv=sat(-dot(n2,d));f3 r2=d+n2*(2*nv);r2.y=abs(r2.y);r2=norm(r2);float F2=.03f+.9f*pow(max(1-nv,.0001f),5.f);z=z+envmap(ev,r2,.06f)*(F2*dry*wet);}
        co=co*(1-ins)+z*ins;}
      o=o+co*fr;}
    int i=(y*W+x)*3;
    #pragma ignore warning(perf)
    out[i]=o.x;
    #pragma ignore warning(perf)
    out[i+1]=o.y;
    #pragma ignore warning(perf)
    out[i+2]=o.z;}}
