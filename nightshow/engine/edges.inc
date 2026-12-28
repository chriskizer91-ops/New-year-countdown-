// soft edges.  only between edges_open and edges_close (stage2 opens them for every picture it paints); without that everything is painted as before
//  1  a dot at the rim of a body is counted in 64 small places instead of 4, so the outline has no steps
//  2  what covers only part of a dot waits in a layer of its own until everything behind it is there: a lantern, a spark, a seat behind a head shines through the open part of the dot and never leaves a saw-tooth line
//  3  the two are mixed as the eye sees them, not as light adds up: otherwise a bright rim eats the soft dots beside it, and bright fire eats into a dark head
struct EdgeS{size_t j;float v[3],a,d,k;};                                  // which dot, its light (times a), how much of the dot is covered, how far away, how much of rule 3
static float*ET=nullptr,*EDp=nullptr;static float EK=0;static vector<int>EM;static vector<float>EB,EBc;static int EBw=0,EBh=0;static bool EBon=false;static vector<EdgeS>ES;
// the fine depths of the machine (rig.inc), four in every dot: whoever sits in it is cut off by its seats a quarter of a dot at a time
static struct{const float*z,*d;int w,h,x,y,s;}EZ={nullptr,nullptr,0,0,0,0,0};
static inline void edge_body(size_t j,float d){if(EBon)EB[j]=d;}                    // how far the bodies are, and only they: the water asks
static inline float lumi(const float*c){return .3f*c[0]+.6f*c[1]+.1f*c[2];}
static inline void lay(float*t,const float*v,float a,float k){
  if(k<=0||a<=0||a>=1){float b=1-cl(a,0,1);t[0]=t[0]*b+v[0];t[1]=t[1]*b+v[1];t[2]=t[2]*b+v[2];return;}
  float wf=1/(1+k*max(lumi(v),0.f)/a),wb=(1-a)/(1+k*max(lumi(t),0.f)),s=1/(a*wf+wb);for(int c=0;c<3;c++)t[c]=(v[c]*wf+t[c]*wb)*s;}
static inline EdgeS*edge_at(const float*T,size_t j){if(T!=ET||EM[j]<0)return nullptr;return &ES[EM[j]];}
static void edge_down(EdgeS&e){size_t j=e.j;if(EM[j]<0)return;EM[j]=-1;if(EDp[j]<e.d-.02f)return;lay(ET+j*3,e.v,e.a,e.k);if(e.a>.4f&&e.d<EDp[j]){EDp[j]=e.d;edge_body(j,e.d);}}      // somebody has put something nearer there: then the edge is hidden
static void edges_down(){for(EdgeS&e:ES)if(EM[e.j]>=0&&&ES[EM[e.j]]==&e)edge_down(e);ES.clear();}
extern "C" void edges_open(float*T,float*D,int W,int H,float k,int bodies){size_t n=(size_t)W*H;EBon=bodies;if(bodies){EB.assign(n,3000.f);EBw=W;EBh=H;}if(ET)edges_down();if(EM.size()<n)EM.resize(n,-1);ET=T;EDp=D;EK=k;EZ.z=nullptr;ES.clear();}
// between which rows a body stands, for every strip of 32 dots and the one on either side: where there is none the water need not ask
static void edge_strips(){int n=(EBw+31)/32;static vector<float>q;q.resize(n*2);EBc.resize(n*2);for(int b=0;b<n;b++){q[b*2]=1e9f;q[b*2+1]=-1e9f;}
  for(int y=0;y<EBh;y++){const float*r=&EB[(size_t)y*EBw];for(int b=0;b<n;b++){float m=3000.f;for(int x=b*32,e=min(EBw,b*32+32);x<e;x++)m=min(m,r[x]);if(m<2999.f){q[b*2]=min(q[b*2],(float)y);q[b*2+1]=max(q[b*2+1],(float)y);}}}
  for(int b=0;b<n;b++){float lo=1e9f,hi=-1e9f;for(int k=max(0,b-1);k<=min(n-1,b+1);k++){lo=min(lo,q[k*2]);hi=max(hi,q[k*2+1]);}EBc[b*2]=lo;EBc[b*2+1]=hi;}}
extern "C" const float*edges_strips(){return EBc.data();}
extern "C" void edges_close(){if(!ET)return;edges_down();if(EBon)edge_strips();ET=EDp=nullptr;EK=0;EBon=false;EZ.z=nullptr;}
extern "C" const float*edges_bodies(){return EB.data();}
// how much of dot X,Y of the picture a body at distance z (straight ahead) may show in front of the machine.  -1: the machine does not divide this dot
static inline float edge_part(int X,int Y,float z,float dd){
  if(!EZ.z||z<=0)return -1;int x=X-EZ.x,y=Y-EZ.y;if(x<0||y<0||x>=EZ.w||y>=EZ.h||EZ.d[(size_t)y*EZ.w+x]!=dd)return -1;
  int s=EZ.s,w2=EZ.w*s,h2=EZ.h*s;float lim=1/max(z-.02f,.01f);int hid=0;for(int j=0;j<s;j++)for(int i=0;i<s;i++)hid+=EZ.z[((size_t)y*s+j)*w2+x*s+i]>lim;if(!hid||hid==s*s)return -1;
  float a=0,n=0;for(int j=-1;j<=s;j++)for(int i=-1;i<=s;i++){int v=y*s+j,u=x*s+i;if(u<0||v<0||u>=w2||v>=h2)continue;float g=(i<0||i==s?1.f:3.f)*(j<0||j==s?1.f:3.f);n+=g;if(EZ.z[(size_t)v*w2+u]<=lim)a+=g;}return a/n;}
// the same for a body the lens blurs: first what the machine hides of it is taken away, then it is blurred.  true: something was hidden
static bool edge_cut(float*s,const float*zz,int w,int h,int ax,int ay){
  if(!EZ.z)return false;int S=EZ.s,w2=EZ.w*S;bool any=false;int x0=max(ax,EZ.x),x1=min(ax+w,EZ.x+EZ.w),y0=max(ay,EZ.y),y1=min(ay+h,EZ.y+EZ.h);
  for(int Y=y0;Y<y1;Y++)for(int X=x0;X<x1;X++){size_t k=(size_t)(Y-ay)*w+X-ax;if(zz[k]<=0||s[k*4+3]<=0)continue;float lim=1/max(1/zz[k]-.02f,.01f);int hid=0;for(int j=0;j<S;j++)for(int i=0;i<S;i++)hid+=EZ.z[((size_t)(Y-EZ.y)*S+j)*w2+(X-EZ.x)*S+i]>lim;if(!hid)continue;any=true;float a=1-hid/(float)(S*S);for(int c=0;c<4;c++)s[k*4+c]*=a;}
  return any;}
static inline bool edge_mine(int X,int Y,float dd){int x=X-EZ.x,y=Y-EZ.y;return EZ.z&&x>=0&&y>=0&&x<EZ.w&&y<EZ.h&&EZ.d[(size_t)y*EZ.w+x]==dd;}      // is it the machine that stands nearest at this dot
// one dot of a body goes into the picture.  v: light times cover, cover.  hz: its depth is known.  own: it may wait in the layer.   true: it stands there now
static inline bool edge_put(float*T,float*D,size_t j,const float*v,float d,bool hz,float k,bool own){
  float*t=T+j*3;float a=v[3];EdgeS*e=edge_at(T,j);
  if(e){if(d<e->d-.02f)edge_down(*e);else{if(D[j]<d-.02f)return false;lay(t,v,a,k);if(hz&&a>.4f&&d<D[j]){D[j]=d;if(T==ET)edge_body(j,d);}return false;}}
  if(D[j]<d-.02f)return false;
  if(own&&T==ET&&a<.9995f){EM[j]=(int)ES.size();ES.push_back({j,{v[0],v[1],v[2]},a,d,k});return true;}
  lay(t,v,a,0);if(hz&&a>.4f&&d<D[j]){D[j]=d;if(T==ET)edge_body(j,d);}return true;}
// something without a body of its own (light, paper, a drop) at one dot that has a waiting edge: in front of it it covers both, behind it only what is behind
static inline void edge_over(EdgeS&e,const float*v,float a,float g){float k=1-cl(a,0,1);for(int c=0;c<3;c++)e.v[c]=e.v[c]*k+v[c]*g*e.a;}
// ---------- how much of a dot is covered
static vector<int>FL;static vector<uint64_t>CM;static vector<size_t>CP;static vector<uint8_t>CN,Cb;
// CN: how many of the `full` fine dots of every dot are covered.  asks for all dots at the rim and their neighbours
static bool edge_ask(int w,int h,int full){
  size_t n=(size_t)w*h;FL.assign(n,-1);CP.clear();Cb.resize(n*2);uint8_t*lo=Cb.data(),*hi=lo+n;const uint8_t*c=CN.data();
  for(int y=0;y<h;y++){const uint8_t*q=c+(size_t)y*w;uint8_t*a=lo+(size_t)y*w,*b=hi+(size_t)y*w;for(int x=0;x<w;x++){a[x]=b[x]=q[x];}for(int x=1;x<w;x++){a[x]=min(a[x],q[x-1]);b[x]=max(b[x],q[x-1]);}for(int x=0;x<w-1;x++){a[x]=min(a[x],q[x+1]);b[x]=max(b[x],q[x+1]);}}
  for(int y=0;y<h;y++){const uint8_t*a0=lo+(size_t)max(y-1,0)*w,*a1=lo+(size_t)y*w,*a2=lo+(size_t)min(y+1,h-1)*w,*b0=hi+(size_t)max(y-1,0)*w,*b1=hi+(size_t)y*w,*b2=hi+(size_t)min(y+1,h-1)*w;int*f=&FL[(size_t)y*w];
    for(int x=0;x<w;x++){int a=min(a0[x],min(a1[x],a2[x])),b=max(b0[x],max(b1[x],b2[x]));if(b>0&&a<full){f[x]=(int)CP.size();CP.push_back((size_t)y*w+x);}}}
  CM.assign(CP.size(),0);return !CP.empty();}
// which triangles need to be looked at.  every corner is told its place in fine dots, and (1) whether a rim lies in its square of 8 dots or in one beside it, (2) whether it is on the wrong side of the water.   Y: the corners' heights (every st-th float), null: nothing is there
static vector<uint32_t>EV;static vector<uint8_t>EF,Et,Eu;
static void edge_near(const float*vs,int nv,int ax,int ay,int w,int h,const float*Y=nullptr,int st=0,int side=0){int tw=w/8+18,th=h/8+18;Et.assign((size_t)tw*th,0);Eu.assign((size_t)tw*th,0);for(size_t k:CP)Et[(k/w/8+8)*tw+k%w/8+8]=1;
  for(int y=1;y<th-1;y++)for(int x=1;x<tw-1;x++)if(Et[(size_t)y*tw+x])for(int b=-1;b<=1;b++)for(int a=-1;a<=1;a++)Eu[(size_t)(y+b)*tw+x+a]=1;
  EV.resize(nv);EF.resize(nv);for(int k=0;k<nv;k++){const float*v=vs+k*3;int x=(int)cl((v[0]-ax)*8+512.5f,0,65535.f),y=(int)cl((v[1]-ay)*8+512.5f,0,65535.f),tx=x>>6,ty=y>>6;EV[k]=(uint32_t)x|(uint32_t)y<<16;EF[k]=v[2]<=0||tx<8||ty<8||tx>=tw-9||ty>=th-9||Eu[(size_t)ty*tw+tx];}
  if(Y)for(int k=0;k<nv;k++)if(side*Y[(size_t)k*st]<=0)EF[k]|=2;}
// 0: look at it.  1: look at it, and cut it at the water.  2: leave it.   it is left if no fine dot lies between its corners, or if they all say no in squares that touch: then it cannot reach a rim dot
static inline int edge_skip(uint32_t a,uint32_t b,uint32_t e){
  uint32_t p=EV[a],q=EV[b],r=EV[e],d=(p^q)|(p^r);if(!(d&0xffff)||!(d>>16))return 2;int fa=EF[a],fb=EF[b],fe=EF[e];if(fa&fb&fe&2)return 2;
  if(!((fa|fb|fe)&1)){int x0=p>>6&1023,x1=q>>6&1023,x2=r>>6&1023,y0=p>>22,y1=q>>22,y2=r>>22;if(abs(x0-x1)<=1&&abs(x0-x2)<=1&&abs(x1-x2)<=1&&abs(y0-y1)<=1&&abs(y0-y2)<=1&&abs(y1-y2)<=1)return 2;}
  return ((fa|fb|fe)&2)>>1;}
// one triangle.  corners: x y in dots, 1/distance.  side 0, or: only what is above (1) or below (-1) the water; ya yb ye: how high the corners stand
static inline void edge_tri(const float*a,const float*b,const float*e,int w,int h,float ya,float yb,float ye,int side){
  float nx=min(a[0],min(b[0],e[0])),mx=max(a[0],max(b[0],e[0])),ny=min(a[1],min(b[1],e[1])),my=max(a[1],max(b[1],e[1]));if(mx<0||my<0||nx>w||ny>h)return;
  int r0=(int)ceilf(ny*8-.58f),r1=(int)floorf(my*8-.42f);if(r0>r1||ceilf(nx*8-.58f)>floorf(mx*8-.42f))return;                        // so small that it lies between the fine dots
  if(side){if(side*ya<=0&&side*yb<=0&&side*ye<=0)return;if(side*ya>=0&&side*yb>=0&&side*ye>=0)side=0;}
  int X0=max(0,(int)floorf(nx-.01f)),X1=min(w-1,(int)floorf(mx+.01f)),Y0=max(0,(int)floorf(ny-.01f)),Y1=min(h-1,(int)floorf(my+.01f));if(X0>X1||Y0>Y1)return;
  float ar=(b[0]-a[0])*(e[1]-a[1])-(b[1]-a[1])*(e[0]-a[0]);if(fabsf(ar)<1e-7f)return;float s=ar>0?1.f:-1.f;bool ready=false;float A[4],B[4],Cc[4];int m=side?4:3;
  for(int y=Y0;y<=Y1;y++){const int*f=&FL[(size_t)y*w];for(int x=X0;x<=X1;x++){int i=f[x];if(i<0||CM[i]==~0ull)continue;
    if(!ready){ready=true;const float*p[3]={a,b,e};for(int k=0;k<3;k++){const float*u=p[k],*v=p[(k+1)%3];A[k]=-s*(v[1]-u[1]);B[k]=s*(v[0]-u[0]);Cc[k]=-(A[k]*u[0]+B[k]*u[1]);}
      if(side){float ha=ya*a[2],hb=yb*b[2],he=ye*e[2],ia=side/ar;A[3]=((hb-ha)*(e[1]-a[1])-(he-ha)*(b[1]-a[1]))*ia;B[3]=((he-ha)*(b[0]-a[0])-(hb-ha)*(e[0]-a[0]))*ia;Cc[3]=side*ha-A[3]*a[0]-B[3]*a[1];}}
    uint64_t bits=0;for(int r=max(0,r0-y*8),re=min(7,r1-y*8);r<=re;r++){float py=y+(r+.5f)*.125f,l=0,g=1;bool no=false;for(int k=0;k<m;k++){float q=A[k]*x+B[k]*py+Cc[k];          // q + A*u >= 0 along the row, u 0..1
          if(A[k]>1e-9f)l=max(l,-q/A[k]);else if(A[k]<-1e-9f)g=min(g,-q/A[k]);else if(q<0)no=true;}if(no||l>g+.004f)continue;
        int c0=max(0,(int)ceilf(l*8-.5f-.03f)),c1=min(7,(int)floorf(g*8-.5f+.03f));if(c0<=c1)bits|=(uint64_t)((0xffu>>(7-c1))&(0xffu<<c0))<<(r*8);}
    CM[i]|=bits;}}}
// the answer goes into the piece: s light times cover and cover, zz 1/distance
static void edge_answer(float*s,float*zz,int w,int h,int full){
  for(size_t i=0;i<CP.size();i++){size_t k=CP[i];if(CN[k]||!CM[i])continue;int x=k%w,y=k/w;float v[4]={0,0,0,0},n=0,z=0;for(int b=max(0,y-1);b<=min(h-1,y+1);b++)for(int a=max(0,x-1);a<=min(w-1,x+1);a++){size_t j=(size_t)b*w+a;if(!CN[j])continue;float q=(float)full/CN[j];for(int c=0;c<4;c++)v[c]+=s[j*4+c]*q;z=max(z,zz[j]);n++;}if(n<=0)continue;n=__builtin_popcountll(CM[i])*(1/64.f)/n;for(int c=0;c<4;c++)s[k*4+c]=v[c]*n;zz[k]=z;}
  for(size_t i=0;i<CP.size();i++){size_t k=CP[i];if(!CN[k])continue;int m=__builtin_popcountll(CM[i]);if(!m||(m==64&&CN[k]==full))continue;float q=m*(1/64.f)*full/CN[k];for(int c=0;c<4;c++)s[k*4+c]*=q;}}
// a body made of light has no hard border: its rim melts over one dot (times: twice for a picture twice as large)
static void edge_melt(float*s,float*zz,int w,int h,int times){static vector<float>q;q.resize(CP.size()*4);static const float g[3]={.25f,.5f,.25f};
  for(;times>0;times--){for(size_t i=0;i<CP.size();i++){int x=CP[i]%w,y=CP[i]/w;float v[4]={0,0,0,0},z=0;for(int b=-1;b<=1;b++)for(int a=-1;a<=1;a++){size_t j=(size_t)min(max(y+b,0),h-1)*w+min(max(x+a,0),w-1);float k=g[a+1]*g[b+1];for(int c=0;c<4;c++)v[c]+=s[j*4+c]*k;z=max(z,zz[j]);}memcpy(&q[i*4],v,16);if(zz[CP[i]]<=0&&v[3]>0)zz[CP[i]]=-z;}
    for(size_t i=0;i<CP.size();i++){size_t k=CP[i];memcpy(s+k*4,&q[i*4],16);zz[k]=fabsf(zz[k]);}}}
static inline float edge_k(float co){return EK*cl(1.5f-co,0,1);}           // what the lens has blurred is light that really adds up
