// the sculptor's hands: soft volumes pressed together into a block of distances, a fine net laid over them, a coarser net that keeps the shape,
// how open every spot is, and cloth that falls on a body.   sculpt.py is the sculptor.   g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC
#include <cmath>
#include <vector>
#include <cstring>
#include <algorithm>
#include <cstdint>
#include <queue>
#include <array>
using namespace std;
typedef float f;struct V{f x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}static inline V operator*(V a,f k){return{a.x*k,a.y*k,a.z*k};}
static inline f dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}static inline f len(V a){return sqrtf(dot(a,a));}static inline V unit(V a){return a*(1/(len(a)+1e-12f));}
static inline f cl(f x,f a,f b){return x<a?a:x>b?b:x;}
// a volume: type 0 egg, 1 tube of stations, 2 box, 3 half space.   op 0 add, 1 carve, 2 keep only what is inside
struct Pr{int type,op,i0,n;f k,pad0,pad1,pad2;};
// stations: 16 floats.  egg: centre3 radii3 R9.   tube: centre3 radius normal3 flat.   box: centre3 half3 R9 round.   half space: point3 normal3.   type 5 a head of level cuts.   type 4 the opening of an eye: centre3 halfwidth up down R9 lean
struct St{f v[16];};
static inline f egg2(f a,f b,f ra,f rb){f k0=sqrtf(a*a/(ra*ra)+b*b/(rb*rb))+1e-9f,k1=sqrtf(a*a/(ra*ra*ra*ra)+b*b/(rb*rb*rb*rb))+1e-9f;return k0<.02f?-min(ra,rb):k0*(k0-1)/k1;}
// a head: level cuts one above the other, evenly spaced.  a station: y, half width, front, back, where it is widest, how square in front and behind;  the first one also: lowest y, step
static inline f cut5(const f*s,int n,f x,f y,f z){f q=cl((y-s[7])/s[8],0,n-1.001f);int i=(int)q;q-=i;const f*a=s+16*max(i-1,0),*b=s+16*i,*c=s+16*(i+1),*d=s+16*min(i+2,n-1);f v[6];for(int k=0;k<6;k++){f B=b[k+1],C=c[k+1],m0=(C-a[k+1])*.5f,m1=(d[k+1]-B)*.5f;f q2=q*q,q3=q2*q;v[k]=(2*q3-3*q2+1)*B+(q3-2*q2+q)*m0+(-2*q3+3*q2)*C+(q3-q2)*m1;}
  f w=max(v[0],.0005f),h=z>v[3]?v[1]-v[3]:v[3]-v[2];h=max(h,.0005f);f nn=z>v[3]?v[4]:v[5];f u=fabsf(x)/w,t=fabsf(z-v[3])/h;return powf(powf(u+1e-6f,nn)+powf(t+1e-6f,nn),1/nn)-1;}
static f head5(const f*s,int n,V p){f y1=s[7]+s[8]*(n-1),yc=cl(p.y,s[7],y1),out=p.y-yc;const f e=.0006f;f F=cut5(s,n,p.x,yc,p.z);f ys=yc+e>y1?-e:e;f gx=(cut5(s,n,p.x+e,yc,p.z)-cut5(s,n,p.x-e,yc,p.z))/(2*e),gz=(cut5(s,n,p.x,yc,p.z+e)-cut5(s,n,p.x,yc,p.z-e))/(2*e),gy=(cut5(s,n,p.x,yc+ys,p.z)-F)/ys;f g2=gx*gx+gz*gz;f g=sqrtf(g2+min(gy*gy,g2*1.6f));f d=F/max(g,6.f);if(out!=0){f o=max(d,0.f);return sqrtf(o*o+out*out);}return d;}
static f vol(const Pr&P,const St*S,V p){const f*s=S[P.i0].v;
  if(P.type==0){V d=p-V{s[0],s[1],s[2]};f x=d.x*s[6]+d.y*s[7]+d.z*s[8],y=d.x*s[9]+d.y*s[10]+d.z*s[11],z=d.x*s[12]+d.y*s[13]+d.z*s[14];x/=s[3];y/=s[4];z/=s[5];f k0=sqrtf(x*x+y*y+z*z);x/=s[3];y/=s[4];z/=s[5];f k1=sqrtf(x*x+y*y+z*z);f m=min(s[3],min(s[4],s[5]));return k0<.05f?-m:max(k0*(k0-1)/k1,-m*2);}
  if(P.type==1){f best=1e9;for(int j=0;j<P.n-1||(j==0&&P.n==1);j++){const f*a=S[P.i0+j].v,*b=P.n>1?S[P.i0+j+1].v:a;V A{a[0],a[1],a[2]},B{b[0],b[1],b[2]},ba=B-A,pa=p-A;f l=dot(ba,ba)+1e-12f,h=cl(dot(pa,ba)/l,0,1);f r=a[3]+(b[3]-a[3])*h;V d=pa-ba*h;f fl=a[7]+(b[7]-a[7])*h;f q;
      if(fl>.985f&&fl<1.015f)q=len(d)-r;else{V n{a[4]+(b[4]-a[4])*h,a[5]+(b[5]-a[5])*h,a[6]+(b[6]-a[6])*h};n=unit(n);f u=dot(d,n),w=sqrtf(max(dot(d,d)-u*u,0.f));q=egg2(w,u,r,r*fl);}
      if(q<best)best=q;}return best;}
  if(P.type==2){V d=p-V{s[0],s[1],s[2]};f x=fabsf(d.x*s[6]+d.y*s[7]+d.z*s[8])-s[3]+s[15],y=fabsf(d.x*s[9]+d.y*s[10]+d.z*s[11])-s[4]+s[15],z=fabsf(d.x*s[12]+d.y*s[13]+d.z*s[14])-s[5]+s[15];f X=max(x,0.f),Y=max(y,0.f),Z=max(z,0.f);return sqrtf(X*X+Y*Y+Z*Z)+min(max(x,max(y,z)),0.f)-s[15];}
  if(P.type==4){V d=p-V{s[0],s[1],s[2]};f x=d.x*s[6]+d.y*s[7]+d.z*s[8],y=d.x*s[9]+d.y*s[10]+d.z*s[11],z=d.x*s[12]+d.y*s[13]+d.z*s[14],a=s[3];f u=cl(x/a,-.995f,.995f),q=1-u*u;f top=s[4]*powf(q,.60f)*(1+s[15]*u),bot=-s[5]*powf(q,.72f);f g1=cl(-2*u*.60f/q*top/a,-2.5f,2.5f),g2=cl(-2*u*.72f/q*bot/a,-2.5f,2.5f);f e=max((y-top)/sqrtf(1+g1*g1),(bot-y)/sqrtf(1+g2*g2));if(fabsf(x)>a*.995f)e=sqrtf((fabsf(x)-a)*(fabsf(x)-a)+y*y);return max(e,-z);}
  if(P.type==5)return head5(s,P.n,p);
  return dot(p-V{s[0],s[1],s[2]},V{s[3],s[4],s[5]});}
static inline f smin(f a,f b,f k){if(k<=1e-6f)return min(a,b);f h=max(k-fabsf(a-b),0.f)/k;return min(a,b)-h*h*k*.25f;}
static inline f join(f d,f e,int op,f k){return op==0?smin(d,e,k):op==1?-smin(-d,e,k):-smin(-d,-e,k);}
extern "C"{
void eval(int np,const Pr*P,const St*S,int n,const f*X,f*o){
  #pragma omp parallel for schedule(dynamic,512)
  for(int i=0;i<n;i++){V p{X[i*3],X[i*3+1],X[i*3+2]};f d=1e3;for(int j=0;j<np;j++)d=join(d,vol(P[j],S,p),P[j].op,P[j].k);o[i]=d;}}
void field(int np,const Pr*P,const St*S,const int*n,const f*lo,f h,f*F){
  const int B=8;int bx=(n[0]+B-1)/B,by=(n[1]+B-1)/B,bz=(n[2]+B-1)/B;
  #pragma omp parallel
  {vector<int>L;
  #pragma omp for schedule(dynamic,8) collapse(3)
  for(int a=0;a<bx;a++)for(int b=0;b<by;b++)for(int c=0;c<bz;c++){int x1=min(n[0],a*B+B),y1=min(n[1],b*B+B),z1=min(n[2],c*B+B);V m{lo[0]+(a*B+3.5f)*h,lo[1]+(b*B+3.5f)*h,lo[2]+(c*B+3.5f)*h};f R=6.2f*h;L.clear();f near=1e3;
    for(int j=0;j<np;j++){f d=vol(P[j],S,m);if(P[j].op==0){near=min(near,d);if(d<R*2.4f+P[j].k*2.f+.008f)L.push_back(j);}else if(P[j].op==1){if(d<R*2.4f+P[j].k*2.f+.008f)L.push_back(j);}else if(d>-R*1.6f-P[j].k*1.3f-.004f)L.push_back(j);}
    if(L.empty()||near>R*2.5f+.03f){f v=max(near,.004f);for(int x=a*B;x<x1;x++)for(int y=b*B;y<y1;y++)for(int z=c*B;z<z1;z++)F[((size_t)x*n[1]+y)*n[2]+z]=v;continue;}
    for(int x=a*B;x<x1;x++)for(int y=b*B;y<y1;y++)for(int z=c*B;z<z1;z++){V p{lo[0]+x*h,lo[1]+y*h,lo[2]+z*h};f d=1e3;for(int j:L)d=join(d,vol(P[j],S,p),P[j].op,P[j].k);F[((size_t)x*n[1]+y)*n[2]+z]=d>900?max(near,.004f):d;}}}}
static inline f at(const f*F,const int*n,const f*lo,f h,V p){f q[3]={(p.x-lo[0])/h,(p.y-lo[1])/h,(p.z-lo[2])/h};int i[3];for(int k=0;k<3;k++){q[k]=cl(q[k],0,n[k]-1.001f);i[k]=(int)q[k];q[k]-=i[k];}
  const f*g=F+((size_t)i[0]*n[1]+i[1])*n[2]+i[2];size_t dx=(size_t)n[1]*n[2],dy=n[2];f a=g[0]+(g[1]-g[0])*q[2],b=g[dy]+(g[dy+1]-g[dy])*q[2],c=g[dx]+(g[dx+1]-g[dx])*q[2],d=g[dx+dy]+(g[dx+dy+1]-g[dx+dy])*q[2];a+=(b-a)*q[1];c+=(d-c)*q[1];return a+(c-a)*q[0];}
static inline V grad(const f*F,const int*n,const f*lo,f h,V p,f e){return unit(V{at(F,n,lo,h,p+V{e,0,0})-at(F,n,lo,h,p-V{e,0,0}),at(F,n,lo,h,p+V{0,e,0})-at(F,n,lo,h,p-V{0,e,0}),at(F,n,lo,h,p+V{0,0,e})-at(F,n,lo,h,p-V{0,0,e})});}
void sample(const f*F,const int*n,const f*lo,f h,int m,const f*X,f*o,f*g){
  #pragma omp parallel for
  for(int i=0;i<m;i++){V p{X[i*3],X[i*3+1],X[i*3+2]};if(o)o[i]=at(F,n,lo,h,p);if(g){V q=grad(F,n,lo,h,p,h*.8f);g[i*3]=q.x;g[i*3+1]=q.y;g[i*3+2]=q.z;}}}
// a net over the place where the distance is nought: one point a cell, a quad across every grid line it crosses
static vector<f>NP;static vector<int>NQ;
void net(const f*F,const int*n,const f*lo,f h,int pull,int*cnt){
  size_t A=(size_t)n[1]*n[2];vector<int>id((size_t)(n[0]-1)*(n[1]-1)*(n[2]-1),-1);NP.clear();NQ.clear();auto I=[&](int x,int y,int z){return((size_t)x*(n[1]-1)+y)*(n[2]-1)+z;};
  for(int x=0;x<n[0]-1;x++)for(int y=0;y<n[1]-1;y++){const f*g=F+x*A+(size_t)y*n[2];for(int z=0;z<n[2]-1;z++){f v[8]={g[z],g[z+1],g[z+n[2]],g[z+n[2]+1],g[z+A],g[z+A+1],g[z+A+n[2]],g[z+A+n[2]+1]};int c=0;for(int k=0;k<8;k++)c+=v[k]<0;if(c==0||c==8)continue;f s[3]={0,0,0},w=0;
      static const int E[12][2]={{0,1},{2,3},{4,5},{6,7},{0,2},{1,3},{4,6},{5,7},{0,4},{1,5},{2,6},{3,7}};for(auto&e:E){f a=v[e[0]],b=v[e[1]];if((a<0)==(b<0))continue;f t=a/(a-b);int p=e[0],q=e[1];s[0]+=((p>>2)&1)+t*(((q>>2)&1)-((p>>2)&1));s[1]+=((p>>1)&1)+t*(((q>>1)&1)-((p>>1)&1));s[2]+=(p&1)+t*((q&1)-(p&1));w++;}
      id[I(x,y,z)]=NP.size()/3;NP.push_back(lo[0]+(x+s[0]/w)*h);NP.push_back(lo[1]+(y+s[1]/w)*h);NP.push_back(lo[2]+(z+s[2]/w)*h);}}
  auto q4=[&](int a,int b,int c,int d,bool fl){if(a<0||b<0||c<0||d<0)return;if(fl){NQ.push_back(a);NQ.push_back(d);NQ.push_back(c);NQ.push_back(b);}else{NQ.push_back(a);NQ.push_back(b);NQ.push_back(c);NQ.push_back(d);}};
  for(int x=0;x<n[0]-1;x++)for(int y=0;y<n[1]-1;y++)for(int z=0;z<n[2]-1;z++){const f*g=F+x*A+(size_t)y*n[2]+z;bool s=g[0]<0;
      if(y>0&&z>0&&(g[A]<0)!=s)q4(id[I(x,y-1,z-1)],id[I(x,y,z-1)],id[I(x,y,z)],id[I(x,y-1,z)],!s);
      if(x>0&&z>0&&(g[n[2]]<0)!=s)q4(id[I(x-1,y,z-1)],id[I(x-1,y,z)],id[I(x,y,z)],id[I(x,y,z-1)],!s);
      if(x>0&&y>0&&(g[1]<0)!=s)q4(id[I(x-1,y-1,z)],id[I(x,y-1,z)],id[I(x,y,z)],id[I(x-1,y,z)],!s);}
  int m=NP.size()/3;
  #pragma omp parallel for
  for(int i=0;i<m;i++){V p{NP[i*3],NP[i*3+1],NP[i*3+2]};for(int k=0;k<pull;k++){f d=cl(at(F,n,lo,h,p),-h*.4f,h*.4f);p=p-grad(F,n,lo,h,p,h*.75f)*d;}NP[i*3]=p.x;NP[i*3+1]=p.y;NP[i*3+2]=p.z;}
  cnt[0]=m;cnt[1]=NQ.size()/4;}
void net_get(f*P,int*Q){memcpy(P,NP.data(),NP.size()*4);memcpy(Q,NQ.data(),NQ.size()*4);}
// ---- how open every corner is: the whole body is looked at from many sides
void open_(int nv,const f*X,const f*N,int nt,const int*I,int nd,int res,const f*lo,const f*hi,f bias,f*o,f*bent){
  V c{(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2};f R=len(V{hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2]})/2;vector<double>s(nv,0),w(nv,0);vector<f>bn((size_t)nv*3,0.f);
  #pragma omp parallel
  {vector<f>Z((size_t)res*res),q((size_t)nv*3);vector<double>s1(nv,0),w1(nv,0);vector<f>b1((size_t)nv*3,0.f);
  #pragma omp for schedule(dynamic,1)
  for(int d=0;d<nd;d++){f y=1-2*(d+.5f)/nd,r=sqrtf(1-y*y),a=d*2.399963f;V D{r*cosf(a),y,r*sinf(a)},u=unit(cross(D,fabsf(D.y)<.9f?V{0,1,0}:V{1,0,0})),v=cross(u,D);fill(Z.begin(),Z.end(),-1e9f);f k=res/(2*R);
    for(int i=0;i<nv;i++){V p=V{X[i*3],X[i*3+1],X[i*3+2]}-c;q[i*3]=(dot(p,u)+R)*k;q[i*3+1]=(dot(p,v)+R)*k;q[i*3+2]=dot(p,D);}
    for(int t=0;t<nt;t++){const f*A=&q[I[t*3]*3],*B=&q[I[t*3+1]*3],*C=&q[I[t*3+2]*3];int x0=max(0,(int)ceilf(min(A[0],min(B[0],C[0]))-.5f)),x1=min(res-1,(int)floorf(max(A[0],max(B[0],C[0]))-.5f)),y0=max(0,(int)ceilf(min(A[1],min(B[1],C[1]))-.5f)),y1=min(res-1,(int)floorf(max(A[1],max(B[1],C[1]))-.5f));f ar=(B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0]);if(fabsf(ar)<1e-9f)continue;f ia=1/ar;
      for(int yy=y0;yy<=y1;yy++)for(int xx=x0;xx<=x1;xx++){f px=xx+.5f,py=yy+.5f,b=((px-A[0])*(C[1]-A[1])-(py-A[1])*(C[0]-A[0]))*ia,e=((B[0]-A[0])*(py-A[1])-(B[1]-A[1])*(px-A[0]))*ia;if(b<0||e<0||b+e>1)continue;f z=A[2]+(B[2]-A[2])*b+(C[2]-A[2])*e;f&g=Z[(size_t)yy*res+xx];if(z>g)g=z;}}
    for(int i=0;i<nv;i++){f nl=dot(V{N[i*3],N[i*3+1],N[i*3+2]},D);if(nl<=.02f)continue;V p=V{X[i*3],X[i*3+1],X[i*3+2]}+V{N[i*3],N[i*3+1],N[i*3+2]}*bias-c;int x=(int)((dot(p,u)+R)*k),y2=(int)((dot(p,v)+R)*k);w1[i]+=nl;if(x<0||y2<0||x>=res||y2>=res){s1[i]+=nl;b1[i*3]+=D.x*nl;b1[i*3+1]+=D.y*nl;b1[i*3+2]+=D.z*nl;continue;}f z=dot(p,D),h=Z[(size_t)y2*res+x]-z;f vis=h<=bias?1.f:cl((h-.25f)/.5f,0,.8f);s1[i]+=nl*vis;b1[i*3]+=D.x*nl*vis;b1[i*3+1]+=D.y*nl*vis;b1[i*3+2]+=D.z*nl*vis;}}
  #pragma omp critical
  for(int i=0;i<nv;i++){s[i]+=s1[i];w[i]+=w1[i];for(int k=0;k<3;k++)bn[i*3+k]+=b1[i*3+k];}}
  for(int i=0;i<nv;i++){o[i]=w[i]>0?s[i]/w[i]:0;V b=unit(V{bn[i*3],bn[i*3+1],bn[i*3+2]});if(bent){bent[i*3]=b.x;bent[i*3+1]=b.y;bent[i*3+2]=b.z;}}}
// ---- a coarser net that keeps the shape: edges fall together, cheapest first.  im: how much a corner matters.  -> kept corners stay where they are
struct Q4{double a[10];};static inline void addq(Q4&q,V n,double d,double w){double v[4]={n.x,n.y,n.z,d};int k=0;for(int i=0;i<4;i++)for(int j=i;j<4;j++)q.a[k++]+=w*v[i]*v[j];}
static inline double qe(const Q4&q,V p){double x=p.x,y=p.y,z=p.z;const double*a=q.a;return a[0]*x*x+2*a[1]*x*y+2*a[2]*x*z+2*a[3]*x+a[4]*y*y+2*a[5]*y*z+2*a[6]*y+a[7]*z*z+2*a[8]*z+a[9];}
int coarser(int nv,f*X,int nt,int*T,const f*im,const int*tag,int target,f len_w){
  vector<Q4>Q(nv);for(auto&q:Q)memset(&q,0,sizeof q);vector<vector<int>>vt(nv);auto P=[&](int i){return V{X[i*3],X[i*3+1],X[i*3+2]};};
  struct E3{int a,b,t;};vector<E3>es;es.reserve(nt*3);
  for(int t=0;t<nt;t++){int*q=T+t*3;V n=cross(P(q[1])-P(q[0]),P(q[2])-P(q[0]));f ar=len(n);n=unit(n);double d=-dot(n,P(q[0]));for(int k=0;k<3;k++){addq(Q[q[k]],n,d,ar*im[q[k]]);vt[q[k]].push_back(t);int a=q[k],b=q[(k+1)%3];es.push_back({min(a,b),max(a,b),t});}}
  sort(es.begin(),es.end(),[](const E3&a,const E3&b){return a.a!=b.a?a.a<b.a:a.b<b.b;});vector<char>edge(nv,0);
  for(size_t i=0;i<es.size();){size_t j=i;while(j<es.size()&&es[j].a==es[i].a&&es[j].b==es[i].b)j++;if(j-i==1){int*q=T+es[i].t*3;V n=unit(cross(P(q[1])-P(q[0]),P(q[2])-P(q[0]))),e=P(es[i].b)-P(es[i].a),m=unit(cross(e,n));double w=dot(e,e)*12.*im[es[i].a];addq(Q[es[i].a],m,-dot(m,P(es[i].a)),w);addq(Q[es[i].b],m,-dot(m,P(es[i].a)),w);edge[es[i].a]=edge[es[i].b]=1;}i=j;}
  struct H{f c;int a,b;unsigned va,vb;bool operator<(const H&o)const{return c>o.c;}};vector<unsigned>ver(nv,0);vector<char>dead(nv,0);vector<char>tdead(nt,0);priority_queue<H>pq;
  auto cost=[&](int a,int b){Q4 q=Q[a];for(int k=0;k<10;k++)q.a[k]+=Q[b].a[k];V d=P(b)-P(a);double w=len_w*dot(d,d)*dot(d,d)*(im[a]+im[b])*.5;if(tag[a]!=tag[b])w+=1e6;return (f)(max(qe(q,P(b)),0.)+w);};    // a goes to b
  auto push=[&](int a,int b){if((edge[a]&&!edge[b])){f c=cost(b,a);pq.push({c,b,a,ver[b],ver[a]});return;}f c1=edge[b]&&!edge[a]?cost(a,b):cost(a,b),c2=(edge[b]&&!edge[a])?1e30f:cost(b,a);if(c1<=c2)pq.push({c1,a,b,ver[a],ver[b]});else pq.push({c2,b,a,ver[b],ver[a]});};
  for(size_t i=0;i<es.size();i++)if(i==0||es[i].a!=es[i-1].a||es[i].b!=es[i-1].b)push(es[i].a,es[i].b);
  int live=nt;vector<int>na,nb;
  while(live>target&&!pq.empty()){H h=pq.top();pq.pop();int a=h.a,b=h.b;if(dead[a]||dead[b]||ver[a]!=h.va||ver[b]!=h.vb||h.c>1e5f)continue;
    // no triangle may turn over, and the net must stay a net
    na.clear();nb.clear();for(int t:vt[a])if(!tdead[t])for(int k=0;k<3;k++)na.push_back(T[t*3+k]);for(int t:vt[b])if(!tdead[t])for(int k=0;k<3;k++)nb.push_back(T[t*3+k]);sort(na.begin(),na.end());na.erase(unique(na.begin(),na.end()),na.end());sort(nb.begin(),nb.end());nb.erase(unique(nb.begin(),nb.end()),nb.end());int co=0,sh=0;for(int x:na)if(x!=a&&x!=b&&binary_search(nb.begin(),nb.end(),x))co++;for(int t:vt[a])if(!tdead[t]&&(T[t*3]==b||T[t*3+1]==b||T[t*3+2]==b))sh++;if(co!=sh||sh==0)continue;
    if((int)nb.size()+(int)na.size()>26)continue;
    bool bad=false;for(int t:vt[a]){if(tdead[t])continue;int*q=T+t*3;if(q[0]==b||q[1]==b||q[2]==b)continue;V p[3],r[3];for(int k=0;k<3;k++){p[k]=P(q[k]);r[k]=q[k]==a?P(b):p[k];}V n0=cross(p[1]-p[0],p[2]-p[0]),n1=cross(r[1]-r[0],r[2]-r[0]);f l0=len(n0),l1=len(n1);if(l1<1e-14f||dot(n0,n1)<.35f*l0*l1){bad=true;break;}f pe=max(len(r[1]-r[0]),max(len(r[2]-r[1]),len(r[0]-r[2])));if(l1<.10f*pe*pe){bad=true;break;}}
    if(bad)continue;
    for(int k=0;k<10;k++)Q[b].a[k]+=Q[a].a[k];dead[a]=1;for(int t:vt[a]){if(tdead[t])continue;int*q=T+t*3;if(q[0]==b||q[1]==b||q[2]==b){tdead[t]=1;live--;continue;}for(int k=0;k<3;k++)if(q[k]==a)q[k]=b;vt[b].push_back(t);}
    vt[a].clear();vt[a].shrink_to_fit();ver[b]++;nb.clear();for(int t:vt[b])if(!tdead[t])for(int k=0;k<3;k++)nb.push_back(T[t*3+k]);sort(nb.begin(),nb.end());nb.erase(unique(nb.begin(),nb.end()),nb.end());{vector<int>q;for(int t:vt[b])if(!tdead[t])q.push_back(t);vt[b].swap(q);}for(int x:nb)if(x!=b)push(min(b,x),max(b,x));}
  int o=0;for(int t=0;t<nt;t++)if(!tdead[t]){for(int k=0;k<3;k++)T[o*3+k]=T[t*3+k];o++;}return o;}
// ---- cloth: points joined by threads, pulled down by their weight, kept outside a block of distances (after cloth.c of the steel pan man)
void fall(int nv,f*x,const f*w,int ne,const int*e,const f*rest,const f*st,const f*F,const int*n,const f*lo,f h,const f*thick,f fric,f dt,int steps,int iters,f damp,const f*g,const f*blow,int calm){
  vector<f>v((size_t)nv*3,0.f),p((size_t)nv*3);
  for(int s=0;s<steps;s++){f late=s>steps-calm?.90f:damp;
    for(int i=0;i<nv;i++)for(int k=0;k<3;k++){v[i*3+k]=v[i*3+k]*late+(w[i]>0?(g[k]+blow[i*3+k])*dt:0);p[i*3+k]=x[i*3+k]+v[i*3+k]*dt;}
    for(int it=0;it<iters;it++){
      for(int c0=0;c0<ne;c0++){int c=(it&1)?ne-1-c0:c0;int a=e[c*2],b=e[c*2+1];f wa=w[a],wb=w[b],W=wa+wb;if(W<=0)continue;f*A=&p[a*3],*B=&p[b*3],d[3]={B[0]-A[0],B[1]-A[1],B[2]-A[2]},l=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2])+1e-9f;f sk=st[c];if(sk<0){sk=-sk;if(l>rest[c])continue;}f q=(l-rest[c])/l*sk/W;for(int k=0;k<3;k++){A[k]+=d[k]*q*wa;B[k]-=d[k]*q*wb;}}
      if(it%3==2||it==iters-1){
        #pragma omp parallel for
        for(int i=0;i<nv;i++){if(w[i]<=0)continue;V P{p[i*3],p[i*3+1],p[i*3+2]};f d=at(F,n,lo,h,P);if(d<thick[i]){V G=grad(F,n,lo,h,P,h*.8f);P=P+G*(thick[i]-d);V r=P-V{x[i*3],x[i*3+1],x[i*3+2]};r=r-G*dot(r,G);P=P-r*fric;p[i*3]=P.x;p[i*3+1]=P.y;p[i*3+2]=P.z;}}}}
    for(int i=0;i<nv*3;i++){v[i]=cl((p[i]-x[i])/dt,-4,4);x[i]=p[i];}}}
}
