// rays for the truck: how open a spot is, what the cabin lamps give it, who can ever be seen.   g++ -O3 -march=native -shared -fPIC bake.cpp -lembree4
#include <embree4/rtcore.h>
#include <cmath>
#include <vector>
#include <thread>
#include <atomic>
#include <cstring>
using namespace std;struct V{float x,y,z;};
static RTCDevice dev=nullptr;static RTCScene sc=nullptr;static vector<float>vtx;static vector<unsigned>idx;static vector<V>dirs,sph;static int NT=2;
static inline V ad(V a,V b,float t){return{a.x+b.x*t,a.y+b.y*t,a.z+b.z*t};}
static inline float dt(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
template<class F>static void par(long n,F f){atomic<long>c{0};vector<thread>t;for(int k=0;k<NT;k++)t.emplace_back([&]{for(;;){long a=c.fetch_add(512);if(a>=n)return;for(long i=a;i<min(n,a+512);i++)f(i);}});for(auto&x:t)x.join();}
extern "C"{
void threads(int n){NT=n;}
// triangles: v (n,3), i (k,3)
void scene(const float*v,long n,const unsigned*i,long k){if(!dev)dev=rtcNewDevice("threads=2");if(sc)rtcReleaseScene(sc);sc=rtcNewScene(dev);vtx.assign(v,v+n*3);vtx.resize(n*3+4);idx.assign(i,i+k*3);RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,vtx.data(),0,12,n);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,idx.data(),0,12,k);rtcCommitGeometry(g);rtcAttachGeometry(sc,g);rtcReleaseGeometry(g);rtcSetSceneBuildQuality(sc,RTC_BUILD_QUALITY_HIGH);rtcCommitScene(sc);}
void fan(int n){dirs.resize(n);sph.resize(n);for(int k=0;k<n;k++){float u=(k+.5f)/n,a=k*2.39996323f,r=sqrtf(u);dirs[k]={r*cosf(a),r*sinf(a),sqrtf(1-u)};float z=1-2*u,q=sqrtf(1-z*z);sph[k]={q*cosf(a),z,q*sinf(a)};}}
}
static void frame(V n,V&a,V&b){float s=n.z<0?-1.f:1.f,k=-1/(s+n.z),c=n.x*n.y*k;a={1+s*n.x*n.x*k,s*c,-s*n.x};b={c,s+n.y*n.y*k,-n.y};}
static bool hit(V o,V d,float far,unsigned&prim,float&u,float&v,float&t){RTCRayHit r;r.ray={o.x,o.y,o.z,.0f,d.x,d.y,d.z,0,far,0xffffffffu,0,0};r.hit.geomID=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(sc,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;prim=r.hit.primID;u=r.hit.u;v=r.hit.v;t=r.ray.tfar;return true;}
static bool shut(V o,V d,float far){RTCRay r={o.x,o.y,o.z,.0f,d.x,d.y,d.z,0,far,0xffffffffu,0,0};rtcOccluded1(sc,&r);return r.tfar<0;}
// under the truck the water is dark
static float under(V o,V d){float t=-o.y/d.y;float x=o.x+d.x*t,z=o.z+d.z*t;float a=max(fabsf(x)-1.9f,0.f),b=max(fabsf(z)-.72f,0.f),r=sqrtf(a*a+b*b)/.75f;return .5f*min(r,1.f);}
extern "C"{
// share of the sky (and of the mirror below) each point sees
void open_(const float*p,const float*n,long k,float*o){par(k,[&](long i){V P{p[i*3],p[i*3+1],p[i*3+2]},N{n[i*3],n[i*3+1],n[i*3+2]},A,B;frame(N,A,B);V O=ad(P,N,.0012f);float s=0;for(auto&d:dirs){V D{A.x*d.x+B.x*d.y+N.x*d.z,A.y*d.x+B.y*d.y+N.y*d.z,A.z*d.x+B.z*d.y+N.z*d.z};bool dn=D.y<-1e-3f;float far=dn?-O.y/D.y:6.f;if(far<=0)continue;if(!shut(O,D,far))s+=dn?under(O,D):1.f;}o[i]=s/dirs.size();});}
// lamps: (m,8) x y z half sizes hx hz, power, normal is down (dy=-1).   first light only
void lamp(const float*p,const float*n,long k,const float*L,int m,float*o){par(k,[&](long i){V P{p[i*3],p[i*3+1],p[i*3+2]},N{n[i*3],n[i*3+1],n[i*3+2]};V O=ad(P,N,.0012f);float s=0;for(int j=0;j<m;j++){const float*l=L+j*8;for(int a=0;a<4;a++)for(int b=0;b<4;b++){V q{l[0]+l[3]*((a+.5f)/2-1),l[1],l[2]+l[4]*((b+.5f)/2-1)};V d=ad(q,O,-1);float r2=dt(d,d)+.004f,r=1/sqrtf(r2);d={d.x*r,d.y*r,d.z*r};float c=dt(N,d),e=d.y;if(c<=0||e<=0)continue;if(shut(O,d,sqrtf(r2)-.03f))continue;s+=l[5]*c*(.25f+.75f*e)/r2/16;}}o[i]=s;});}
// light that comes from other surfaces.  e: what every corner of the scene sends out
void gather(const float*p,const float*n,long k,const float*e,float*o){par(k,[&](long i){V P{p[i*3],p[i*3+1],p[i*3+2]},N{n[i*3],n[i*3+1],n[i*3+2]},A,B;frame(N,A,B);V O=ad(P,N,.0012f);float s=0;for(auto&d:dirs){V D{A.x*d.x+B.x*d.y+N.x*d.z,A.y*d.x+B.y*d.y+N.y*d.z,A.z*d.x+B.z*d.y+N.z*d.z};unsigned q;float u,v,t;if(!hit(O,D,4.f,q,u,v,t))continue;const unsigned*x=&idx[q*3];s+=e[x[0]]*(1-u-v)+e[x[1]]*u+e[x[2]]*v;}o[i]=s/dirs.size();});}
// from which side is it seen, from outside or from one of the eyes inside?  p: middles of triangles, n: their directions, o: how often front and back
void seen(const float*p,const float*n,long k,const float*eyes,int m,int*o){par(k,[&](long i){V P{p[i*3],p[i*3+1],p[i*3+2]},N{n[i*3],n[i*3+1],n[i*3+2]};int c[2]={0,0};for(auto&d:sph){bool f=dt(d,N)>0;V O=ad(P,N,f?.0008f:-.0008f);if(!shut(O,d,7.f))c[f?0:1]++;}for(int j=0;j<m;j++){V q{eyes[j*3],eyes[j*3+1],eyes[j*3+2]};V d=ad(q,P,-1);float r=sqrtf(dt(d,d));d={d.x/r,d.y/r,d.z/r};bool f=dt(d,N)>0;V O=ad(P,N,f?.0008f:-.0008f);if(!shut(O,d,r))c[f?0:1]+=2;}o[i*2]=c[0];o[i*2+1]=c[1];});}
}
