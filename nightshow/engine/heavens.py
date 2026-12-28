"""HEAVENS: what the sky itself can do.  the stars draw circles, threads of light join them into figures, a great comet, the black sun of 12 August 2026, the moon coming out of the water, a rain of shooting stars.
     from runner import *;from more import *;import heavens as H                 examples/heavens_look.py shows every one of them, look/15 to look/20 are its pictures
     q=dict(cam=...,...)                                                         your moment as always
     return H.into(q,H.trails(T,...),H.figures(T,...))                           lays any number of pieces behind everything else, first one furthest away.  do this last, after together() and settle()
   directions are (az,el) in degrees: az to the right of straight ahead (-z), el over the horizon.  the fixed camera (fov 48) sees az -38..38 and el up to 25.   sizes are degrees too: the picture is 48 high
   everything stands in the mirror below by itself.  nothing is reckoned from the picture before: every second can be drawn at once, in any order
"""
import os,sys,math,subprocess,hashlib,ctypes as ct
import numpy as np,cv2
from stage import C as _C,Cam,Sky,P,BUILD,E_,H_ as _B
from more import soft_
from kit import BASE
from scipy.interpolate import PchipInterpolator
F32=np.float32;TAU=2*math.pi;rad=math.radians
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t;unit=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def look(az,el):
    """the direction az degrees to the right of straight ahead and el degrees up"""
    a,e=rad(az),rad(el);return np.array([math.sin(a)*math.cos(e),math.sin(e),-math.cos(a)*math.cos(e)])
def frame(c,roll=0.):
    """right and up of the sky at a direction; roll in degrees, turning left"""
    c=unit(c);r=np.cross(c,[0,1,0]);r=unit(r) if np.linalg.norm(r)>1e-6 else np.array([1.,0,0]);u=np.cross(r,c);k,s=math.cos(rad(roll)),math.sin(rad(roll));return r*k+u*s,u*k-r*s
# ================================================================ the brush
SRC=r'''
#include <cmath>
#include <cstring>
#include <algorithm>
#include <immintrin.h>
#include <cstdint>
using namespace std;
struct Cam{float px,py,pz,rx,ry,rz,ux,uy,uz,fx,fy,fz,f,cx,cy;};
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float sm(float t){t=cl(t,0,1);return t*t*(3-2*t);}
static inline bool pj(const Cam&c,float x,float y,float z,float&sx,float&sy){float d=x*c.fx+y*c.fy+z*c.fz;if(d<.04f)return false;sx=c.cx+c.f*(x*c.rx+y*c.ry+z*c.rz)/d;sy=c.cy-c.f*(x*c.ux+y*c.uy+z*c.uz)/d;return true;}
// a piece of a soft line.  its two ends are cut so that the next piece goes on without a seam: light is only added
static inline float F(float t){t=cl(t+.5f,0,1);return t*t*(3-2*t);}
static inline void seg(float*T,int W,int H,float ax,float ay,float bx,float by,const float*c0,const float*c1,float s){
  float R=s*2.45f,dx=bx-ax,dy=by-ay,L=sqrtf(dx*dx+dy*dy);if(L<1e-4f)return;float ux=dx/L,uy=dy/L,e=s*3.2f,ie=1/e,iR=1/(R*R),iL=1/L,pad=R+e*.5f;
  int y0=max(0,(int)ceilf(min(ay,by)-pad-.5f)),y1=min(H-1,(int)floorf(max(ay,by)+pad-.5f));float xa=min(ax,bx)-pad,xb=max(ax,bx)+pad;if(xb<0||xa>W-2||y1<y0)return;
  __m128 A=_mm_setr_ps(c0[0],c0[1],c0[2],0),D=_mm_setr_ps(c1[0]-c0[0],c1[1]-c0[1],c1[2]-c0[2],0);
  for(int y=y0;y<=y1;y++){float v=y+.5f-ay;float lo=xa,hi=xb;if(fabsf(uy)>.02f){float m=ax+v*ux/uy,h=R/fabsf(uy);lo=max(lo,m-h);hi=min(hi,m+h);}   // where the row crosses the line
    int x0=max(0,(int)ceilf(lo-.5f)),x1=min(W-2,(int)floorf(hi-.5f));float*o=T+((size_t)y*W+x0)*3;
    for(int x=x0;x<=x1;x++,o+=3){float u=x+.5f-ax,d=u*uy-v*ux,g=1-d*d*iR;if(g<=0)continue;float t=u*ux+v*uy,w=F(t*ie)-F((t-L)*ie);if(w<=0)continue;w*=g*g*g;__m128 k=_mm_set1_ps(w),q=_mm_set1_ps(cl(t*iL,0,1));_mm_storeu_ps(o,_mm_add_ps(_mm_loadu_ps(o),_mm_mul_ps(k,_mm_add_ps(A,_mm_mul_ps(q,D)))));}}}
struct Gap{const float*p;int w,h;float turn;};                                                        // how much the clouds let through
static inline float gap(const Gap&g,float x,float y,float z,float el){if(!g.p)return 1;float u=atan2f(z,x)*.1591549431f+g.turn;u-=floorf(u);float X=u*g.w-.5f,Y=cl(sqrtf(el)*g.h-.5f,0,g.h-1.01f);int i=(int)floorf(X),j=(int)Y;float a=X-i,b=Y-j;int i1=(i+1)%g.w;i=(i+g.w)%g.w;const float*p=g.p+(size_t)j*g.w,*q=p+g.w;float v=(p[i]*(1-a)+p[i1]*a)*(1-b)+(q[i]*(1-a)+q[i1]*a)*b;v=cl(v,0,1);return v*v;}
static inline float air(float y){return y<=0?0:1-expf(-asinf(min(y,1.f))*.63661977f*9.f);}
extern "C"{
// arcs round a pole.  S: direction 3, light 3, spread, from angle, to angle, soft tail (angle)
void arcs(float*T,int W,int H,const Cam*c,int un,const float*S,int n,const float*pole,const Gap*G){
  float px=pole[0],py=pole[1],pz=pole[2];float hx=max(c->cx,W-c->cx)+20,hy=max(c->cy,H-c->cy)+20,half=atanf(sqrtf(hx*hx+hy*hy)/c->f),ch=cosf(half);float U=un?-1.f:1.f;
  for(int i=0;i<n;i++){const float*s=S+i*10;float k=s[0]*px+s[1]*py+s[2]*pz,ax=s[0]-k*px,ay=s[1]-k*py,az=s[2]-k*pz,rho=sqrtf(ax*ax+ay*ay+az*az);if(rho<1e-5f)continue;float bx=py*s[2]-pz*s[1],by=pz*s[0]-px*s[2],bz=px*s[1]-py*s[0];
    float a0=s[7],a1=s[8],ta=max(s[9],1e-5f);if(a1<=a0)continue;float st=min(min(9.f/(c->f*rho),sqrtf(.24f/(c->f*rho))),.06f),a=a0;float lx=0,ly=0,l0[3];bool on=false;
    for(;;){float C=cosf(a),D=sinf(a),x=k*px+ax*C+bx*D,y=k*py+ay*C+by*D,z=k*pz+az*C+bz*D;float w=x*c->fx+y*U*c->fy+z*c->fz;float sx,sy;bool ok=y>0&&w>ch&&pj(*c,x,y*U,z,sx,sy);
      if(!ok){on=false;if(a>=a1)break;float j=st;if(y<=0)j=max(j,-y/rho*.98f);if(w<ch)j=max(j,(acosf(cl(w,-1,1))-half)/rho*.98f);a=min(a+j,a1);if(j>st&&a<a1&&y>0)a=max(a-st*.5f,a0);continue;}
      float g=air(y)*gap(*G,x,y,z,asinf(min(y,1.f))*.63661977f)*(a1-a0>6.2829f?1.f:sm((a-a0)/ta));float l1[3]={s[3]*g,s[4]*g,s[5]*g};
      if(on)seg(T,W,H,lx,ly,sx,sy,l0,l1,s[6]);on=true;lx=sx;ly=sy;memcpy(l0,l1,12);if(a>=a1)break;a=min(a+st,a1);}}}
// threads along great circles.  R: direction 3, direction 3, light 3, light 3, spread
void threads(float*T,int W,int H,const Cam*c,int un,const float*R,int n){float U=un?-1.f:1.f;
  for(int i=0;i<n;i++){const float*r=R+i*13;float d=cl(r[0]*r[3]+r[1]*r[4]+r[2]*r[5],-1,1),an=acosf(d);if(an<1e-6f)continue;int m=max(1,(int)(an/.012f));float is=1/sinf(an),lx=0,ly=0,l0[3];bool on=false;
    for(int j=0;j<=m;j++){float t=(float)j/m,a=sinf((1-t)*an)*is,b=sinf(t*an)*is,x=r[0]*a+r[3]*b,y=r[1]*a+r[4]*b,z=r[2]*a+r[5]*b,sx,sy;float g=air(y);float l1[3]={(r[6]+(r[9]-r[6])*t)*g,(r[7]+(r[10]-r[7])*t)*g,(r[8]+(r[11]-r[8])*t)*g};
      if(y<=0||!pj(*c,x,y*U,z,sx,sy)){on=false;continue;}if(on)seg(T,W,H,lx,ly,sx,sy,l0,l1,r[12]);on=true;lx=sx;ly=sy;memcpy(l0,l1,12);}}}
// the Milky Way out of the sky (as much as `out`) and its long exposure N (distance from the pole, angle round it) back in.  M: the painter's own, half floats.  B: pole and two directions square to it
void river(float*T,int W,int H,const Cam*c,int un,const uint16_t*M,int w,int h,const float*N,int nr,int na,const float*B,const float*gain,float out,float in,const Gap*G,const float*F4,int w4,int h4,const float*F1,int w1,int h1){
  const int Q=8;int gw=W/Q+2,gh=H/Q+2;const int K=10;float*N0=new float[(size_t)gw*gh*K];float U=un?-1.f:1.f;
  for(int j=0;j<gh;j++)for(int i=0;i<gw;i++){float a=(i*Q-c->cx)/c->f,b=(c->cy-j*Q)/c->f,l=1/sqrtf(1+a*a+b*b);float x=(c->fx+a*c->rx+b*c->ux)*l,y=(c->fy+a*c->ry+b*c->uy)*l*U,z=(c->fz+a*c->rz+b*c->uz)*l;float*o=N0+((size_t)j*gw+i)*K;float ya=fabsf(y),el=asinf(min(ya,1.f))*.63661977f;
    float u=atan2f(z,x)*.1591549431f+G->turn;u-=floorf(u);o[0]=u*w-.5f;o[1]=sqrtf(el)*h-.5f;float g=sqrtf(gap(*G,x,ya,z,el));o[9]=g;g*=expf(-.105f/(ya+.040f));float q=1/(ya+.035f);o[2]=g*gain[0];o[3]=g*gain[1]*expf(-.012f*q);o[4]=g*gain[2]*expf(-.042f*q);o[5]=o[6]=o[7]=0;o[8]=y;
    if(N&&in>0){float d=x*B[0]+ya*B[1]+z*B[2],e=x*B[3]+ya*B[4]+z*B[5],f=x*B[6]+ya*B[7]+z*B[8];float r=acosf(cl(d,-1,1))*.318309886f*nr-.5f,p=atan2f(f,e)*.1591549431f;p-=floorf(p);p=p*na-.5f;r=cl(r,0,nr-1.01f);int I=(int)floorf(p),J=(int)r;p-=I;r-=J;int I1=(I+1)%na;I=(I+na)%na;for(int m=0;m<3;m++){const float*n=N+(size_t)J*na*3,*n1=n+na*3;o[5+m]=in*(m==0?1.f:m==1?.76f:1.12f)*((n[I*3+m]*(1-p)+n[I1*3+m]*p)*(1-r)+(n1[I*3+m]*(1-p)+n1[I1*3+m]*p)*r);}}}
  for(int y=0;y<H;y++){int j=y/Q;float t=(y+.5f)/Q-j;for(int i=0;i<gw-1;i++){int x0=i*Q,x1=min(W,x0+Q);if(x0>=W)break;const float*a=N0+((size_t)j*gw+i)*K,*b=a+gw*K;if(a[8]<-.02f&&b[8]<-.02f&&a[K+8]<-.02f&&b[K+8]<-.02f)continue;float L_[K],R_[K];
      float wr=[&](float v)->float{return v-a[0]>w*.5f?v-w:v-a[0]<-w*.5f?v+w:v;}(b[0]),wr1=[&](float v)->float{return v-a[0]>w*.5f?v-w:v-a[0]<-w*.5f?v+w:v;}(a[K]),wr2=[&](float v)->float{return v-a[0]>w*.5f?v-w:v-a[0]<-w*.5f?v+w:v;}(b[K]);
      for(int m=0;m<K;m++){L_[m]=a[m]+(b[m]-a[m])*t;R_[m]=a[K+m]+(b[K+m]-a[K+m])*t;}L_[0]=a[0]+(wr-a[0])*t;R_[0]=wr1+(wr2-wr1)*t;
      for(int x=x0;x<x1;x++){float s=(x+.5f-x0)/Q,v[K];for(int m=0;m<K;m++)v[m]=L_[m]+(R_[m]-L_[m])*s;if(v[8]<0)continue;float X=v[0],Y=cl(v[1],0,h-1.01f);int I=(int)floorf(X),J=(int)Y;X-=I;Y-=J;int I1=((I+1)%w+w)%w;I=(I%w+w)%w;const uint16_t*p=M+(size_t)J*w*3,*q=p+(size_t)w*3;auto H4=[](const uint16_t*k){uint64_t z=(uint64_t)k[0]|((uint64_t)k[1]<<16)|((uint64_t)k[2]<<32);return _mm_cvtph_ps(_mm_cvtsi64_si128(z));};
        __m128 e=_mm_add_ps(_mm_mul_ps(_mm_add_ps(_mm_mul_ps(H4(p+I*3),_mm_set1_ps(1-X)),_mm_mul_ps(H4(p+I1*3),_mm_set1_ps(X))),_mm_set1_ps(1-Y)),_mm_mul_ps(_mm_add_ps(_mm_mul_ps(H4(q+I*3),_mm_set1_ps(1-X)),_mm_mul_ps(H4(q+I1*3),_mm_set1_ps(X))),_mm_set1_ps(Y)));float E[4];_mm_storeu_ps(E,e);
        float*o=T+((size_t)y*W+x)*3;for(int m=0;m<3;m++)o[m]+=(v[5+m]-E[m]*out)*v[2+m];
        if(F4){auto at=[&](const float*F,int fw,int fh,float*r){float X=(v[0]+.5f)*fw/w-.5f,Y=cl((v[1]+.5f)*fh/h-.5f,0,fh-1.01f);int I=(int)floorf(X),J=(int)Y;X-=I;Y-=J;int I1=((I+1)%fw+fw)%fw;I=(I%fw+fw)%fw;const float*p=F+(size_t)J*fw*3,*q=p+(size_t)fw*3;for(int m=0;m<3;m++)r[m]=(p[I*3+m]*(1-X)+p[I1*3+m]*X)*(1-Y)+(q[I*3+m]*(1-X)+q[I1*3+m]*X)*Y;};float a4[3],a1[3];at(F4,w4,h4,a4);at(F1,w1,h1,a1);for(int m=0;m<3;m++)o[m]+=(a1[m]-a4[m])*gain[m]*out*v[9];}       // the finer detail of the 4K sky goes with it
        for(int m=0;m<3;m++)o[m]=max(o[m],0.f);}}}
  delete[]N0;}
void ras(const float*V,int k,const uint32_t*I,int nt,float*Z,float*A,int W,int H){int s=3+k;
 for(int t=0;t<nt;t++){const float*a=V+(size_t)I[t*3]*s,*b=V+(size_t)I[t*3+1]*s,*c=V+(size_t)I[t*3+2]*s;float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(ar)<1e-9f)continue;float ia=1/ar;
  int x0=max(0,(int)ceilf(min(a[0],min(b[0],c[0]))-.5f)),x1=min(W-1,(int)floorf(max(a[0],max(b[0],c[0]))-.5f)),y0=max(0,(int)ceilf(min(a[1],min(b[1],c[1]))-.5f)),y1=min(H-1,(int)floorf(max(a[1],max(b[1],c[1]))-.5f));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f,w1=((px-a[0])*(c[1]-a[1])-(py-a[1])*(c[0]-a[0]))*ia,w2=((b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]))*ia,w0=1-w1-w2;if(w0<-1e-5f||w1<-1e-5f||w2<-1e-5f)continue;float z=w0*a[2]+w1*b[2]+w2*c[2];size_t i=(size_t)y*W+x;if(z<=Z[i])continue;Z[i]=z;for(int m=0;m<k;m++)A[i*k+m]=w0*a[3+m]+w1*b[3+m]+w2*c[3+m];}}}
// a picture (red green blue cover) laid on the sky round direction c0, half its width = hw (2 tan(angle/2)).  over: how much of its cover hides what is behind.  A: -1 no clouds before it, else how strongly
void lay(float*T,int W,int H,const Cam*c,int un,const float*X,int w,int h,const float*D,float hw,float hh,const float*gain,float over,const Gap*G,float A,float thin){
  float U=un?-1.f:1.f;const float*q=D,*r=D+3,*u=D+6;float x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;bool all=false;
  for(int j=0;j<=12;j++)for(int i=0;i<=12;i++){float a=(i/6.f-1)*hw,b=(j/6.f-1)*hh,m=a*a+b*b,k=1/(1+m*.25f);float dx=(q[0]*(1-m*.25f)+r[0]*a+u[0]*b)*k,dy=(q[1]*(1-m*.25f)+r[1]*a+u[1]*b)*k,dz=(q[2]*(1-m*.25f)+r[2]*a+u[2]*b)*k,sx,sy;if(!pj(*c,dx,dy*U,dz,sx,sy)){all=true;continue;}x0=min(x0,sx);x1=max(x1,sx);y0=min(y0,sy);y1=max(y1,sy);}
  if(all){if(x1<x0)return;x0=y0=0;x1=W;y1=H;}int X0=max(0,(int)x0-2),X1=min(W,(int)x1+3),Y0=max(0,(int)y0-2),Y1=min(H,(int)y1+3);float ihw=.5f*w/hw,ihh=.5f*h/hh;
  for(int y=Y0;y<Y1;y++){float*o=T+((size_t)y*W+X0)*3;for(int x=X0;x<X1;x++,o+=3){float a=(x+.5f-c->cx)/c->f,b=(c->cy-y-.5f)/c->f,l=1/sqrtf(1+a*a+b*b);float dx=(c->fx+a*c->rx+b*c->ux)*l,dy=(c->fy+a*c->ry+b*c->uy)*l*U,dz=(c->fz+a*c->rz+b*c->uz)*l;if(dy<=-.003f)continue;
      float k=1+dx*q[0]+dy*q[1]+dz*q[2];if(k<.05f)continue;k=2/k;float s=(dx*r[0]+dy*r[1]+dz*r[2])*k*ihw+.5f*w-.5f,t=.5f*h-.5f-(dx*u[0]+dy*u[1]+dz*u[2])*k*ihh;if(s<0||t<0||s>=w-1||t>=h-1)continue;int i=(int)s,j=(int)t;s-=i;t-=j;const float*p=X+((size_t)j*w+i)*4,*e=p+w*4;
      float v[4];for(int m=0;m<4;m++)v[m]=(p[m]*(1-s)+p[m+4]*s)*(1-t)+(e[m]*(1-s)+e[m+4]*s)*t;float g=1;if(A>0){float el=asinf(cl(dy,0,1))*.63661977f;g=1+(gap(*G,dx,max(dy,0.f),dz,el)-1)*A;}if(thin>0)g*=1-expf(-max(dy,0.f)*thin);
      float z=1-cl(v[3]*over*g,0,1);o[0]=o[0]*z+v[0]*gain[0]*g;o[1]=o[1]*z+v[1]*gain[1]*g;o[2]=o[2]*z+v[2]*gain[2]*g;}}}
}
'''
def _brush():
    n=hashlib.md5(SRC.encode()).hexdigest()[:8];so=BUILD+f'heavens_{n}.so'
    if not os.path.exists(so):s=BUILD+f'heavens_{n}.{os.getpid()}.cpp';open(s,'w').write(SRC);t=so+f'.{os.getpid()}';subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-shared','-fPIC','-w','-o',t,s]);os.replace(t,so);os.remove(s)
    return ct.CDLL(so)
class _Gap(ct.Structure):_fields_=[('p',ct.c_void_p),('w',ct.c_int),('h',ct.c_int),('turn',ct.c_float)]
_p,_i,_f=ct.c_void_p,ct.c_int,ct.c_float;L=_brush();L.arcs.argtypes=[_p,_i,_i,_p,_i,_p,_i,_p,_p];L.threads.argtypes=[_p,_i,_i,_p,_i,_p,_i];L.ras.argtypes=[_p,_i,_p,_i,_p,_p,_i,_i];L.river.argtypes=[_p,_i,_i,_p,_i,_p,_i,_i,_p,_i,_i,_p,_p,_f,_f,_p,_p,_i,_i,_p,_i,_i];L.lay.argtypes=[_p,_i,_i,_p,_i,_p,_i,_i,_p,_f,_f,_p,_f,_p,_f,_f]
c32=lambda a:np.ascontiguousarray(np.asarray(a,F32))
# ================================================================ the painter's own stars, with their other half that is under the horizon now
class _Stars:
    def __init__(s):
        def make(seed,up):                                                                          # the recipe of stage.py, word for word
            r=np.random.default_rng(seed);n=15000+90000;d=r.standard_normal((n,3));d/=np.linalg.norm(d,axis=1)[:,None];d[:,1]=np.abs(d[:,1])*up;mag=np.minimum((1-r.random(n))**(-1/1.35)*.10,14);mag[15000:]=.018+.075*r.random(n-15000)**2.5;t=r.random(n)[:,None];col=np.where(t<.5,np.array([1.,.80,.62])*(1-2*t)+np.array([1.,.97,.95])*2*t,np.array([1.,.97,.95])*(2-2*t)+np.array([.68,.80,1.])*(2*t-1));return d,col,mag,r.uniform(2,7,n),r.random(n)*7
        A,B=make(77,1),make(78,-1);s.n=15000+90000;s.d,s.col,s.mag,s.w,s.ph=[np.concatenate([a,b]) for a,b in zip(A,B)];s.t=np.concatenate([np.zeros(s.n),np.ones(s.n)])
        s.big=np.nonzero(s.mag>=.0999)[0];b=np.memmap(os.environ.get('SKY',_B+'skies/stars.bin'),np.float16,'r',shape=(1024,8192,4));s.map=b;f=_B+'heavens_gap.npy'
        if not os.path.exists(f):t=_B+f'heavens_gap.{os.getpid()}.npy';np.save(t,cv2.resize(np.asarray(b[...,3],F32),(2048,512),interpolation=cv2.INTER_AREA));os.replace(t,f)
        s.gap=np.load(f)
    def gapof(s,turn):return _Gap(s.gap.ctypes.data,2048,512,turn)
    def rows(s,d,k,t,turn,H):
        """rows for the painter's star brush: stars k, standing at d now"""
        el=np.arcsin(np.clip(d[:,1],0,1))/(math.pi/2);u=np.arctan2(d[:,2],d[:,0])/TAU+turn;x=((u%1)*8192).astype(int)%8192;y=np.clip(np.sqrt(el)*1024,0,1023).astype(int);g=np.clip(np.asarray(s.map[y,x,3],F32),0,1)**2
        tw=1+.22*np.sin(t*s.w[k]+s.ph[k])*(1-.6*el);o=np.empty((len(k),7),F32);o[:,:3]=d;o[:,3:6]=s.col[k]*(s.mag[k]*g*tw*(1-np.exp(-el*9.)))[:,None];o[:,6]=np.maximum(H/1080*.62*(1+.10*np.log1p(s.mag[k]*2)),.5);return o
_S=None
def stars():
    global _S
    if _S is None:_S=_Stars()
    return _S
def turned(d,pole,a):
    """directions turned round the pole, as the painter does it"""
    if not a:return np.asarray(d,float)
    ax=unit(pole);c,s=math.cos(a),math.sin(a);d=np.asarray(d,float);return d*c+np.cross(ax,d)*s+np.outer(d@ax,ax)*(1-c)
# ================================================================ laying pieces into a moment
class Piece:
    """one thing in the sky.  first(q): what it changes in the moment;  paint(k): what it draws"""
    def first(s,q):return q
    def paint(s,k):pass
class _K:
    """where a piece draws: X picture, c camera, un 1 in the mirror, q the moment"""
    def __init__(s,X,c,un,q):s.X,s.c,s.un,s.q,s.W,s.H=X,c,un,q,X.shape[1],X.shape[0];s.cr=ct.byref(c);s.u=2*c.cy*(.9 if un else 1.)/1080.;K,fo=q.get('K',0.)*s.u,q.get('focus',60.);s.sb=min(max(K*abs(1/3000-1/fo),0),q.get('maxc',70.)*s.u);s.turn=q.get('turn',.889);s.gap=stars().gapof(s.turn);s.pole=q.get('pole',(.25,.62,-.74));s.wheel=q.get('wheel') or 0.
    def soft(s,g):return np.sqrt((np.asarray(g,float)*s.u)**2+(s.sb*.5)**2)                          # out of focus everything is wider
    def points(s,d,c,g):
        """soft points: direction, light in the middle of the point, spread in dots of a 1080 picture"""
        d=np.asarray(d,float).reshape(-1,3);g0=np.broadcast_to(np.asarray(g,float),len(d));w=s.soft(g0);o=np.empty((len(d),7),F32);o[:,:3]=d;o[:,3:6]=np.asarray(c,float).reshape(-1,3)*(6.2832*(g0*s.u)**2)[:,None];o[:,6]=np.maximum(w,.5);o=o[d[:,1]>0];_C.stars(P(s.X),s.W,s.H,s.cr,P(o),len(o),s.un,1.) if len(o) else None
    def glow(s,d,c,g):
        """one wide soft light: direction, light in its middle, spread in dots of a 1080 picture at fov 48 (it grows with the picture when one looks closer)"""
        if not hasattr(_K,'g'):v=(np.arange(48)+.5)/24-1;v=v*v*4.8;v=np.exp(-v[:,None]-v[None])-math.exp(-4.8);v=np.maximum(v,0)/(1-math.exp(-4.8));_K.g=c32(np.stack([v,v,v,0*v],-1))
        r,u=frame(d);s.lay(_K.g,unit(d),r,u,math.degrees(g/1213.)*3.1,gain=c)
    def lines(s,a,b,ca,cb,g):
        """threads from direction a to b with their light, spread in dots"""
        a=np.asarray(a,float).reshape(-1,3);n=len(a)
        if not n:return
        w=s.soft(np.broadcast_to(np.asarray(g,float),n));f=np.broadcast_to(np.asarray(g,float),n)*s.u/w;o=np.empty((n,13),F32);o[:,:3]=a;o[:,3:6]=b;o[:,6:9]=np.broadcast_to(ca,(n,3))*f[:,None];o[:,9:12]=np.broadcast_to(cb,(n,3))*f[:,None];o[:,12]=np.maximum(w,.5);L.threads(P(s.X),s.W,s.H,s.cr,s.un,P(o),n)
    def lay(s,X,c,r,u,hw,hh=None,gain=1.,over=0.,clouds=0.,thin=0.):
        """a picture (h,w,4) on the sky: middle c, right r, up u, half its width hw degrees"""
        X=c32(X);hw=2*math.tan(rad(hw)/2);hh=hw*X.shape[0]/X.shape[1] if hh is None else 2*math.tan(rad(hh)/2);D=c32(np.concatenate([c,r,u]));g=c32(np.broadcast_to(gain,3));L.lay(P(s.X),s.W,s.H,s.cr,s.un,P(X),X.shape[1],X.shape[0],P(D),hw,hh,P(g),over,ct.byref(s.gap),clouds,thin)
    def river(s,out=1.,pole=None,length=0.,back=1.):
        """takes the painter's Milky Way out of the sky (out: how much of it); with a pole its long exposure comes back, drawn out over `length` radians"""
        M=_milky()
        if M is None or out<=0:return
        N,B=(None,np.zeros(9)) if pole is None else _long(pole,length);g=c32(np.full(3,s.q.get('gsky',BASE['gsky'])));N=c32(N) if N is not None else None;L.river(P(s.X),s.W,s.H,s.cr,s.un,P(M),M.shape[1],M.shape[0],P(N) if N is not None else None,*(N.shape[:2] if N is not None else (0,0)),P(c32(B)),P(g),out,out*back,ct.byref(s.gap),*_fine())
_MI=[None,0]
def _milky():
    """the Milky Way by itself, as sky/make.py keeps it"""
    if not _MI[1]:
        import glob;f=sorted(glob.glob(_B+'milky-8192-*.npy'));_MI[1]=1
        if f and 'SKY' not in os.environ:m=np.load(f[-1],mmap_mode='r');_MI[0]=m if m.dtype==np.float16 and m.ndim==3 and m.shape[2]==3 else None
    return _MI[0]
_FI=[]
def _fine():
    """the painter's 4K sky and the plain one: what the finer one has more"""
    if not _FI:
        a,b=_B+'sky4k.npy',_B+'sky.npy';o=[None,0,0,None,0,0]
        if os.path.exists(a) and os.path.exists(b):
            x,y=np.load(a,mmap_mode='r'),np.load(b,mmap_mode='r')
            if x.dtype==y.dtype==np.float32 and x.ndim==3 and x.flags.c_contiguous and y.flags.c_contiguous:o=[P(x),x.shape[1],x.shape[0],P(y),y.shape[1],y.shape[0]];_KEEP.extend((x,y))
        _FI.append(o)
    return _FI[0]
_KEEP=[];_LO={}
def _long(pole,a,nr=900,na=1440):
    """the Milky Way round a pole, exposed while the sky turned by a.  what is under the horizon is the far side of the band"""
    pole=unit(pole);key=tuple(np.round(pole,6))
    if key not in _LO:
        e1=unit(np.cross(pole,[0,1.,.013]) if abs(pole[1])<.9 else np.cross(pole,[1.,0,0]));e2=np.cross(pole,e1);t=(np.arange(nr)+.5)/nr*math.pi;f=(np.arange(na)+.5)/na*TAU;S,C=np.sin(t)[:,None],np.cos(t)[:,None];d=C[...,None]*pole+S[...,None]*(np.cos(f)[None,:,None]*e1+np.sin(f)[None,:,None]*e2);d=np.where(d[...,1:2]<0,-d,d)
        m=cv2.resize(np.asarray(_milky(),F32),(2048,512),interpolation=cv2.INTER_AREA);u=(np.arctan2(d[...,2],d[...,0])/TAU+stars_turn())%1;v=np.sqrt(np.arcsin(np.clip(d[...,1],0,1))/(math.pi/2));m=np.hstack([m,m[:,:2]]);z=cv2.remap(m,np.maximum(u*2048-.5,0).astype(F32),np.maximum(v*512-.5,0).astype(F32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);c=np.concatenate([np.zeros((nr,1,3)),np.cumsum(z,1,dtype=np.float64)],1);_LO.clear();_LO[key]=(z.astype(F32),c,np.concatenate([pole,e1,e2]))
    z,c,B=_LO[key];n=min(a/TAU,1.)*na
    if n>=na-1e-6:return np.broadcast_to((c[:,-1:]/na),z.shape),B
    if n<1.:return z,B
    i=np.arange(na)+.5                                                                             # from here back over the angle a, with soft ends
    def at(x):x=np.asarray(x);w=np.floor(x/na);y=x-w*na;j=y.astype(int);r=(y-j)[None,:,None];return c[:,j]*(1-r)+c[:,np.minimum(j+1,na)]*r+w[None,:,None]*c[:,-1:]
    return (at(i+n+.5)-at(i-.5))/(n+1),B
def stars_turn():return BASE['turn']
def into(q,*pieces):
    """lays the pieces into the moment q, the first one furthest away.  hooks the moment already has stay.   a film with a base of its own: into(dict(film.base,**q),...)"""
    q=dict(q);pieces=[a for p in pieces if p is not None for a in(p if isinstance(p,(list,tuple)) else (p,))]
    for p in pieces:q=p.first(q)
    old=q.get('behind');tr=[p for p in pieces if isinstance(p,trails)];own=bool(q.get('wheel',0.)) or bool(tr);gs=q.get('gstar',BASE['gstar'])
    if own:q['gstar'],q['trail']=0.,None                                                            # then the stars are drawn here: also those that rise, and clouds stay in front of them
    def beh(X,c,un):
        k=_K(X,c,un,q);k.gs=gs
        if own and not tr:_sky(k,gs)
        if old:old(X,c,un)
        for p in pieces:p.paint(k)
    q['behind']=beh;return q
def _sky(k,gs,dim=1.):
    """the painter's stars where they stand now"""
    S=stars();d=turned(S.d,k.pole,k.wheel) if k.wheel else S.d[:S.n];j=np.nonzero(d[:,1]>0)[0];o=S.rows(d[j],j,k.q.get('t',0.),k.turn,k.u*1080);o[:,3:6]*=np.where(S.mag[j]<.0999,dim,1.)[:,None] if np.ndim(dim)==0 else dim[j][:,None];o[:,6]=k.soft(o[:,6]/k.u);o=c32(o);_C.stars(P(k.X),k.W,k.H,k.cr,P(o),len(o),k.un,gs*.055*k.u**2)

# ================================================================ (a) the stars draw circles
POLE=look(0,0)
def steps(T,rows,ease=1.4,creep=.25):
    """a number that arrives on given seconds: rows (second, value), the first one is where it starts.  it swells before each second and is there on it, and never quite stands still between"""
    r=np.asarray(rows,float);o=r[0,1]
    for (a,x),(b,y) in zip(r[:-1],r[1:]):d=min(b-a,ease);o+=(y-x)*(creep*np.clip((T-a)/(b-a),0,1)+(1-creep)*soft_((T-b+d)/d))
    return float(o)
class trails(Piece):
    """every star of the sky draws an arc round a pole, longer and longer, until sky and mirror together make whole circles with the horizon as their middle line.
       trails(T,t0,t1)                     grows from second t0, whole circles on t1
       steps=((t,share),...)               instead: how long they are (0..1) on given seconds.  they swell before and arrive on it:  trails(T,10,20,steps=((10,0),(12.5,.1),(15,.3),(17.5,.6),(20,1)))
       let=(t2,t3)                         they let go: the tails run back into the stars, which stand again where they always stood.   on=90: the stars run on so many degrees while they do
       pole=look(0,0)                      what they turn round.  on the horizon: circles, half sky, half water.   full=360 degrees at share 1; 30 is a long exposure of two hours
       speed=2.                            degrees a second the sky turns meanwhile (0: the stars stand still and the tails grow out of them)
       light=1. many=None                  how bright, how many (None: 9000 short ones, fewer and fewer while they grow, or the night drowns in them; 1. = 9000 always).   colour=1.8 how strong the colours.   river=1. the Milky Way is drawn out with them"""
    def __init__(s,T,t0,t1,steps=None,full=360.,pole=POLE,let=None,on=0.,speed=2.,light=1.,many=None,colour=1.8,river=1.):
        s.river=river;s.T,s.pole,s.light,s.many,s.colour=T,unit(pole),light,many,colour;r=steps or ((t0,0.),(t1,1.));x=globals()['steps'](T,r,ease=1.4 if steps else 1e9,creep=.25 if steps else 0.);s.grow=x**1.5*full if not steps else x*full
        ramp=lambda t,a,d:0. if t<a else (t-a)**2/(2*d) if t<a+d else t-a-d/2                       # an even turn that sets off softly
        w=speed*ramp(T,t0,2.5);s.out=1.
        if let:
            t2,t3=let;e=float(soft_((T-t2)/(t3-t2)));s.grow*=1-e;s.out=1-e
            if full>=355:                                                                           # while the circles are whole nobody sees where the stars stand: there they go to a place from which they come home
                m=(t1+t2)/2
                if T>m:w=-(speed*ramp(t3-T,0,min(2.5,t3-m)) if T<t3 else 0.)-on*(1-e)
            else:w+=on*e
        s.turn=rad(w)
    def first(s,q):s.home=q.get('wheel') or 0.;return dict(q,wheel=s.home+s.turn if s.turn else s.home,pole=tuple(s.pole))
    def paint(s,k):
        S=stars();A=s.grow;whole=float(ss(250,358,A));far=float(ss(0,40,A));gs=k.gs
        k.wheel=s.home+s.turn;_sky(k,gs*(1-whole),1-.75*far)
        if A>1. and s.river>0:k.river(s.river*float(ss(1,14,A)),s.pole,rad(min(A,360.)))
        if A<.02:return
        j=S.big;m=S.mag[j];o_=np.argsort(-m,kind='stable');N=int(9000*(1. if s.many is None else s.many));j,m=j[o_[:N]],m[o_[:N]];thin=1.
        if s.many is None:n1=9000*math.exp(-1.75*min(A/360,1)**.62);thin=np.clip((n1*1.15-np.arange(len(j)))/(n1*.30),0,1);q=thin>0;j,m,thin=j[q],m[q],thin[q]          # the faintest ones go first, softly
        c=S.col[j]**(1+1.6*s.colour);c=c/(c@[.3,.55,.15])[:,None];I=np.clip(m,0,6)**.80*.0135*gs*s.light*float(ss(0,1.2,A))*thin
        o=np.empty((len(j),10),F32);o[:,:3]=turned(S.d[j],s.pole,k.wheel);o[:,3:6]=c*I[:,None];g=.60+.16*np.log1p(m*1.5);w=k.soft(g);o[:,3:6]*=(g*k.u/w)[:,None];o[:,6]=np.maximum(w,.5);A=min(A,360.);o[:,7]=-rad(A);o[:,8]=0;o[:,9]=rad(max(min(A*.35,14.)*(1-whole),.01))
        o=c32(o);L.arcs(P(k.X),k.W,k.H,k.cr,k.un,P(o),len(o),P(c32(s.pole)),ct.byref(k.gap))
# ================================================================ (b) threads of light join the stars into a figure
# every figure: p its stars (x to the right, y up, 2 wide), s strokes in the order they are drawn, via: threads that bend, and where they pass, small: stars that stay small, big: stars that shine (an eye), ring: loops without stars (x,y,half width,half height,after how many threads)
FIG=dict(
 whale=dict(p=[(-.995,-.46),(-.90,-.33),(-.70,-.205),(-.24,-.07),(.04,-.01),(.25,.095),(.29,.05),(.50,.13),(.725,.30),(.74,.70),(.80,.37),(.998,.505),(.735,.225),(.50,-.12),(.20,-.42),(.0,-.59),(-.28,-.69),(-.86,-.585),(-.16,-.56),(.155,-.62),(-.12,-.695),(-.545,-.415),(-.585,-.475),(-.97,.0),(-.39,.02),(-.69,.16)],
   s=[(0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15),(18,19,20,16,17,0),(0,22),(2,23),(2,24),(2,25)],big=(21,),small=(1,6,18,20,22,25),
   via={(16,17):[(-.42,-.688),(-.60,-.645),(-.75,-.603)],(0,22):[(-.90,-.480),(-.76,-.508),(-.66,-.500)],(2,23):[(-.705,-.07),(-.745,.06),(-.84,.125),(-.93,.085)],(2,24):[(-.69,-.07),(-.64,.07),(-.545,.14),(-.44,.10)],(18,19):[(-.10,-.61),(.02,-.632)],(19,20):[(.09,-.665),(-.01,-.69)]}),
 crane=dict(p=[(.998,-.52),(.77,-.44),(.42,-.40),(.05,-.335),(.235,.12),(.285,.59),(.155,.605),(.03,.505),(-.075,.33),(-.16,.13),(-.32,-.11),(-.06,-.38),(-.42,-.09),(-.60,.15),(-.75,.16),(-.76,.09),(-.63,-.11),(-.69,-.30),(.12,-.53),(-.18,-.61),(-.46,-.49),(-.86,-.485),(-.998,-.42),(-.71,-.43)],
   s=[(0,1,2,3,4,5),(4,6),(4,7),(4,8,9,10),(11,12,13),(12,14),(12,15,16,17,11),(3,18,19,20,21,22),(20,23,11,3)],big=(1,),small=(11,16,17,23,9)),
 turtle=dict(p=[(.17,.46),(-.09,.505),(-.29,.475),(-.56,.29),(-.72,.02),(-.73,-.28),(-.66,-.58),(-.48,-.71),(-.18,-.70),(.12,-.65),(.36,-.46),(.52,-.16),(.51,.04),(.41,.27),(.29,.60),(.40,.69),(.55,.68),(.60,.54),(.53,.39),(-.16,.71),(-.36,.87),(-.69,.95),(-.47,.69),(.73,.0),(.90,-.15),(.995,-.36),(.79,-.28),(-1.0,-.30),(-.16,-.95),(.06,.28),(-.13,.14),(-.28,.05),(-.41,-.14),(-.59,-.41),(.21,.12),(.08,-.05),(-.10,-.21),(-.27,-.385),(-.37,-.58)],
   s=[(0,1,2,3,4,5,6,7,8,9,10,11,12,13,0),(0,14,15,16,17,18,13),(1,19,20,21,22,2),(12,23,24,25,26,11),(5,27),(8,28),(0,29,30,31,32,33,6),(29,34,35,36,37,38,7),(13,34),(30,35),(31,36),(32,37)],big=(15,17),small=(29,30,31,32,33,34,35,36,37,38,14,18,2,12)),
 umbrella=dict(p=[(-.70,.42),(-.63,.64),(-.44,.79),(-.18,.885),(.07,.90),(.31,.86),(.52,.755),(.66,.61),(.715,.42),(-.655,.255),(-.52,.165),(-.31,.10),(-.05,.09),(.21,.12),(.45,.165),(.645,.21),(-.475,.39),(-.235,.44),(.055,.475),(.36,.46),(.57,.38),(-.56,-.16),(-.49,-.50),(-.36,-.26),(-.29,-.72),(-.02,-.34),(-.10,-.92),(.17,-.25),(.27,-.74),(.51,-.14),(.42,-.52),(-.12,-.10),(.12,-.05)],
   via={(4,16):[(-.24,.74),(-.41,.56)],(4,17):[(-.10,.76),(-.20,.60)],(4,19):[(.24,.75),(.33,.60)],(4,20):[(.37,.70),(.52,.53)],(10,21):[(-.49,.05)],(21,22):[(-.605,-.30),(-.52,-.42)],(11,23):[(-.29,-.06)],(23,24):[(-.405,-.42),(-.30,-.58)],(12,25):[(-.09,-.10)],(25,26):[(.045,-.55),(-.08,-.74)],(13,27):[(.23,-.05)],(27,28):[(.13,-.43),(.25,-.58)],(14,29):[(.43,.03)],(29,30):[(.555,-.28),(.45,-.40)]},
   s=[(0,1,2,3,4,5,6,7,8,15,14,13,12,11,10,9,0),(4,16),(4,17),(4,18),(4,19),(4,20),(0,16,17,18,19,20,8),(10,21,22),(11,23,24),(12,25,26),(13,27,28),(14,29,30)],big=(4,),small=(16,17,18,19,20,21,23,25,27,29,9,15),keep=(31,32)),
 frog=dict(p=[(-.80,.50),(-.72,.72),(-.52,.785),(-.19,.65),(.0,.77),(.18,.84),(.36,.76),(.44,.56),(.45,.12),(.42,-.02),(.72,.06),(.83,-.18),(.80,-.44),(.76,-.58),(.998,-.66),(.59,-.37),(.35,-.71),(.10,-.79),(.46,-.80),(.31,-.50),(.0,-.575),(-.33,-.42),(-.49,-.45),(-.52,-.66),(-.77,-.755),(-.41,-.77),(-.72,-.32),(-.68,-.08),(-.78,.22),(-.40,.125),(.05,.20),(.40,.32),(-.66,.51),(.21,.59),(.62,-.69)],
   s=[(28,0,1,2,3,4,5,6,7,31,8,9,27,28),(28,31),(8,10,11,12,13,14),(13,34),(9,15,16,17),(16,18),(16,19,20,21,22,23,24),(23,25),(23,26,27)],big=(32,33),small=(24,25,17,18,14,34,19,22,8),keep=(29,30),via={(28,31):[(-.62,.140),(-.35,.122),(-.10,.155),(.12,.215)],(9,27):[(.26,-.125),(-.08,-.185),(-.46,-.165)]},ring=[(-.655,.54,.115,.175,4),(.20,.61,.185,.175,8)]),
 lantern=dict(p=[(-.40,-.86),(-.62,-.20),(-.64,.30),(-.45,.70),(.0,.88),(.45,.70),(.64,.30),(.62,-.20),(.40,-.86),(.0,-.94),(.0,-.38),(-.13,-.64),(.13,-.64)],s=[(0,1,2,3,4,5,6,7,8,9,0),(9,11,10,12,9)],big=(10,),small=(11,12),ring=[(.0,.22,.33,.33,6)]),
 truck=dict(p=[(.92,-.26),(.855,-.09),(.38,-.04),(.04,.175),(-.80,.185),(-.88,-.05),(-.93,-.33),(-.70,-.345),(-.32,-.355),(.36,-.355),(.77,-.345),(-.785,.585),(-.77,.29),(-.06,.28),(-.40,-.07),(-.05,-.075),(-.41,.15),(-.505,-.415),(.56,-.415),(.865,-.165)],
   s=[(0,1,2,3,4,5,6,7),(8,9),(10,0),(5,14,15,2),(14,16),(15,3),(4,12,13,3),(12,11)],big=(19,),small=(14,15,16,7,8,9,10,13),ring=[(-.505,-.415,.172,.172,8),(.56,-.415,.172,.172,10)]))
def _other(name):
    """a model out of models/, several of them have files of the same name"""
    import importlib.util as il
    k='_heavens_'+name
    if k not in sys.modules:
        d=os.path.realpath(os.path.join(E_,'..','..','models',name));own={x[:-3] for x in os.listdir(d) if x.endswith('.py')};had={n:sys.modules.pop(n) for n in own if n in sys.modules};sp=il.spec_from_file_location(k,d+'/model.py');m=il.module_from_spec(sp);sys.modules[k]=m;sys.path.insert(0,d)
        try:sp.loader.exec_module(m)
        except BaseException:sys.modules.pop(k);raise
        finally:
            sys.path.remove(d)
            for n in own:sys.modules.pop(n,None)
            sys.modules.update(had)
    return sys.modules[k]
def _round(yaw,pitch):a,b=rad(yaw),rad(pitch);return np.array([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]])@np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
def _engrave(V,I,M,n=1536,alb=.8,deep=.012,calm=1.2):
    """a sculpted model, seen through M, as an old engraving: soft form and lines.  V: pos nrm rgb"""
    p,N=V[:,:3]@M.T,V[:,3:6]@M.T;lo,hi=p.min(0),p.max(0);s=max(hi[0]-lo[0],hi[1]-lo[1])*1.06;m=(lo+hi)/2;q=np.empty((len(p),10),F32);q[:,0]=((p[:,0]-m[0])/s+.5)*n;q[:,1]=(.5-(p[:,1]-m[1])/s)*n;q[:,2]=(p[:,2]-m[2])/s+2;q[:,3:6]=N;q[:,6:9]=V[:,6:9];q[:,9]=1;I=np.ascontiguousarray(np.asarray(I).astype(np.uint32)).ravel();Z=np.zeros((n,n),F32);A=np.zeros((n,n,7),F32);L.ras(P(q),7,P(I),len(I)//3,P(Z),P(A),n,n)
    a=A[...,6];N=A[...,:3];N=N/(np.linalg.norm(N,axis=2,keepdims=True)+1e-9);g=lambda x,s:cv2.GaussianBlur(x.astype(F32),(0,0),s);nz=np.clip(np.abs(N[...,2]),0,1);d=np.maximum(cv2.dilate(Z,np.ones((3,3)))-Z,0);jump=np.clip(d/deep-.35,0,1);b=g(N,max(1.,calm*.75));c=sum(np.abs(np.gradient(b,axis=x)).sum(2) for x in(0,1));crease=np.clip(c*3.2-.25,0,1)*cv2.erode(a,np.ones((5,5)))
    l=g(A[...,3:6]@np.array([.3,.6,.1],F32),calm)**.5;t=np.clip(np.hypot(*np.gradient(l))*18*alb-.25,0,1)*cv2.erode(a,np.ones((7,7)));line=np.maximum(jump,np.maximum(crease*.55,t*.6));lit=np.clip(N@np.array([-.45,.62,.64],F32),0,1);return np.stack([g(a*(.10+.55*(1-nz)**1.6+.55*lit**2),1.),g(line,.8),g(a,1.)],-1)
def _bodies(bs):
    V,I,o=[],[],0
    for b in bs:V.append(b['V'][:,:9]);I.append(np.asarray(b['I']).reshape(-1,3).astype(int)+o);o+=len(b['V'])
    return np.concatenate(V),np.concatenate(I)
def _bake(name,n=1536):
    ph=lambda V,I,yaw,pit,**k:_engrave(V,I,_round(yaw,pit),n,**k)
    if name=='whale':nq=_other('whale').whale(3.,[(-60,26,0),(-34,6,0),(0,-3,0),(30,-2,0),(60,3,0)],66,1.,.5,amp=.9,roll=0,fine=1)['near'];V=np.concatenate([nq['V'][:,:6],np.full((len(nq['V']),3),.3,F32)],1);M=_round(205,14);V[:,:3]=V[:,:3]@M.T*[.8,1.18,1];V[:,3:6]=V[:,3:6]@M.T;return _engrave(V,nq['I'],np.eye(3),n)
    if name=='crane':return ph(*_bodies(_other('crane').crane(.1,((-5,-7.5,1.5,0),(0,0,1.5,0),(5,7.5,1.5,0)),'fly',rate=1.5)),-25,15)
    if name=='turtle':G=_other('guests');return ph(*_bodies(G.into({},G.salt(1.,(0,-12,-3),-.35,30.,cam=np.array([0,5,30.])))['bodies']),-20,70,alb=1.1,calm=2.6)
    if name=='frog':G=_other('guests');return ph(*_bodies(G.into({},G.frog(3.,(0,0,0),0.,1.,4,[],cam=np.array([0,1,5.])))['bodies']),-12,10)
    if name=='truck':
        M=_other('truck');m=M.model();V,I,o=[],[],0
        for k,R,t,wh in M.matrices(dict(x=0,z=0,yaw=0.)):v=m.V[k][:,:9].copy();v[:,:3]=v[:,:3]@R.T+t;v[:,3:6]=v[:,3:6]@R.T;V.append(v);I.append(m.I[k].reshape(-1,3).astype(int)+o);o+=len(v)
        return ph(np.concatenate(V).astype(F32),np.concatenate(I),0,4,alb=.25)
    if name=='umbrella':                                                                            # her bell is the model, her threads are drawn here: long, with beads
        G=_other('guests');D=ph(*_bodies(G.into({},G.umbrella(3.,(0,26,-46),29.,eye=np.array([0,2.,0])))['bodies']),0,-14);k=.72;M=np.float32([[k,0,n*.5*(1-k)],[0,k,n*.5*(1-k)-.46/1.06*.5*n]]);D=cv2.warpAffine(D,M,(n,n),flags=cv2.INTER_AREA);px=lambda q:((np.asarray(q)*[1,-1]/1.06*.5+.5)*n*16).astype(np.int32);l=np.zeros((n,n),F32);g=np.random.default_rng(6);y=np.linspace(0,1,90)
        for x,y0 in zip(np.linspace(-.62,.62,25),.13+.10*np.linspace(-1,1,25)**2):
            e=g.uniform(.55,1.12)*(1.05-.35*abs(x));w=g.uniform(.015,.05);a,b=g.uniform(0,6,2);q=np.stack([x*(1+.05*y)+w*y**.7*np.sin(y*g.uniform(6,11)+a),y0-e*y],1);cv2.polylines(l,[px(q)],False,.55,1,cv2.LINE_AA,4)
            for i in range(4,90,g.integers(5,10)):cv2.circle(l,tuple(int(v) for v in px(q[i])),int(16*g.uniform(1.6,3.2)),float(g.uniform(.5,1)),-1,cv2.LINE_AA,4)
        Y=np.linspace(1.06,-1.06,n)[:,None];l=l*(1-ss(-.35,-1.02,Y))*1.;D[...,1]=np.maximum(D[...,1],cv2.GaussianBlur(l.astype(F32),(0,0),.8));return D
    x,y=np.meshgrid(np.linspace(-1.06,1.06,n),np.linspace(1.06,-1.06,n));g=lambda v,s:cv2.GaussianBlur(v.astype(F32),(0,0),s)                                # the paper lantern: its own outline, its moon, its flame
    from more import _prof
    h=(y+.90)/1.78;w=_prof(h)*1.78;a=((np.abs(x)<w)&(h>0)&(h<1)).astype(F32);u=np.clip(np.abs(x)/np.maximum(w,1e-3),0,1);e=np.abs(np.gradient(g(a,1.2)))[0]+np.abs(np.gradient(g(a,1.2)))[1];rib=sum(np.exp(-((x-w*math.sin(t))/.006)**2)*a for t in(-1.05,-.62,.62,1.05));r=np.hypot(x,y-.22)/.33;m=cv2.remap(moonface()[...,0],((x/.33*.985*.5+.5)*1024).astype(F32),((.5-(y-.22)/.33*.985*.5)*1024).astype(F32),cv2.INTER_LINEAR)*(r<1);fl=np.exp(-(x/(.055+.05*np.clip(-(y+.38)/.3,0,1)))**2)*ss(-.72,-.60,y)*ss(-.36,-.46,y)
    return np.stack([g(a*(.20+.9*np.exp(-np.maximum(h,0)*2.2)+.25*u**4)*(r>1)+m*.95+fl*1.2,1.),g(np.clip(e*2.4,0,1)+rib*.30+np.exp(-((r-1)*.33/.006)**2)*.6+a*np.exp(-((y+.86+.05*np.sqrt(np.maximum(1-u*u,0)))/.007)**2)*.5,.8),g(a,1.)],-1)
_DRAW={}
def _drawing(name):
    if name not in _DRAW:
        f=_B+f'heavens_fig5_{name}.npy'
        if not os.path.exists(f):
            try:D=_bake(name)
            except Exception as e:
                print('heavens: no model for',name,'only its outline',repr(e)[:90],flush=True);n=768;o=np.zeros((n,n),F32);cv2.fillPoly(o,[((np.array([FIG[name]['p'][i] for i in FIG[name]['s'][0]])*[1,-1]/1.06*.5+.5)*n).astype(np.int32)],1.,cv2.LINE_AA);_DRAW[name]=np.stack([cv2.GaussianBlur(o,(0,0),2)*.3,0*o,o],-1);return _DRAW[name]
            t=f+f'.{os.getpid()}.npy';np.save(t,np.asarray(D,np.float16));os.replace(t,f)
        _DRAW[name]=np.load(f).astype(F32)
    return _DRAW[name]
_FIT={}
def _fit(name,c,size,roll,flip):
    """moves, turns and stretches the figure a little until its corners stand on real stars"""
    key=(name,tuple(np.round(c,5)),size,roll,flip)
    if key in _FIT:return _FIT[key]
    from scipy.spatial import cKDTree
    S=stars();j=np.nonzero(S.mag[:S.n]>.045)[0];r,u=frame(c);d=S.d[j];dc=d@c;ok=dc>math.cos(rad(size*.85));j,d,dc=j[ok],d[ok],dc[ok];k=2/(1+dc);xy=np.stack([(d@r)*k,(d@u)*k],1);un=math.tan(rad(size)/4)*2;w=.026*np.log1p(np.minimum(S.mag[j],3)*6);tr=cKDTree(xy);p=np.array(FIG[name]['p'],float)*[-1 if flip else 1,1];best=None;g=np.random.default_rng(1);K=7
    def place(x):a=rad(roll+x[2]);R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]);return p@R.T*un*x[3]+x[:2]
    def cost(x):e,i=tr.query(place(x).astype(float),k=K);v=e/un-w[i];n=v.argmin(1);q=np.arange(len(v));return float(np.minimum(v[q,n],.03).sum()),i[q,n],e[q,n]/un
    X=np.concatenate([g.uniform(-.06,.06,(900,2))*un*2,g.uniform(-3.5,3.5,(900,1)),g.uniform(.95,1.06,(900,1))],1);X[0]=[0,0,0,1];C0=np.array([cost(x)[0] for x in X])
    for x in X[np.argsort(C0)[:5]]:
        b=cost(x)[0]
        for it in range(140):
            y=x+g.normal(size=4)*np.array([.012*un,.012*un,.6,.008])*(.98**it);v=cost(y)[0]
            if v<b:x,b=y,v
        if best is None or b<best[0]:best=(b,x)
    _,i,e=cost(best[1]);used=set();star=np.full(len(p),-1);q=place(best[1]);pos=q.copy()
    for m in np.argsort(e):                                                                         # each star once; where none is near a new faint one is born
        o=tr.query_ball_point(q[m],.050*un);o=[a for a in o if a not in used]
        if o:a=max(o,key=lambda a:w[a]-np.linalg.norm(xy[a]-q[m])/un);used.add(a);star[m]=j[a];pos[m]=xy[a]
    o=dict(pos=pos,star=star,x=best[1],c=c,r=r,u=u,un=un,size=size,plan=q,found=float((star>=0).mean()));_FIT[key]=o;return o
def _soft(P_,V_,q):
    """small pushes V_ at the places P_, spread softly over all places q; exact where they are given, nothing far away"""
    k=lambda a,b:np.exp(-((a[:,None]-b[None])**2).sum(2)/(2*.13**2));return k(q,P_)@np.linalg.solve(k(P_,P_)+.04*np.eye(len(P_)),V_)
def _bent(name,f,flip,roll):
    """the drawing, bent a little so that its lines run through the stars that are really there"""
    if 'tex' not in f:
        D=_drawing(name);n=D.shape[0];m=48;x=f['x'];a=rad(roll+x[2]);R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]);h=1.16;g=np.linspace(-h,h,m);X,Y=np.meshgrid(g,-g);Q=np.stack([X,Y],-1).reshape(-1,2);un=f['un'];A,B=f['plan']/un,f['pos']/un;c0=x[:2]/un;q=Q+c0                      # where on the sky; from there back to the drawing
        s=(q+_soft(B,A-B,q)-c0)@R/x[3];s[:,0]*=-1 if flip else 1
        mp=cv2.resize((s.reshape(m,m,2)).astype(F32),None,fx=20,fy=20,interpolation=cv2.INTER_CUBIC);mx=(mp[...,0]/1.06*.5+.5)*n-.5;my=(.5-mp[...,1]/1.06*.5)*n-.5;E=cv2.remap(cv2.GaussianBlur(D,(0,0),.7),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
        v=E[...,0]*.42+E[...,1]*1.0;f['tex']=np.ascontiguousarray(np.stack([v,v,v,E[...,2]],-1).astype(F32));f['mid'],f['half']=c0*un,h
    return f['tex']
class figures(Piece):
    """threads of light join real stars into a figure:  figures(T,'whale',ts,at=(-12,13),size=30)      whale crane turtle umbrella (the jellyfish) frog lantern truck
       ts: seconds.  on each of them a thread arrives and its star lights up.  fewer seconds than threads: the threads between share out the time.  start: when the first one sets out (.9 s before it arrives)
       at=(az,el) its middle, size: how wide in degrees (whale 1.4:1, crane 1.6:1, turtle frog lantern umbrella about as high as wide, truck 1.7:1), roll: turned, flip=True: looks the other way.  as drawn whale looks left, crane truck turtle right
       off=(t0,t1): the threads let go and the stars go on.  col: colour of the thread, col2: of the light that runs along it.  body=1. how much of the drawn animal one sees (a breath).  light=1.7
       .stars: directions of its stars, .n: how many threads, .b: the second on which each arrives, .done: 0..1 how far it is"""
    def __init__(s,T,name,ts,at=(0,14),size=30.,roll=0.,flip=False,off=None,col=(1.,.76,.46),col2=(1.,.95,.86),body=1.,light=1.7,start=None,run=.9):
        s.T,s.name,s.col,s.col2,s.body,s.light,s.flip,s.roll=T,name,np.array(col,float),np.array(col2,float),body,light,flip,roll;s.G=G=FIG[name];c=look(*at);s.fit=f=_fit(name,c,size,roll,flip);s.D=s.up(f['pos']);E=[(a,b) for q in G['s'] for a,b in zip(q[:-1],q[1:])];s.E=np.array(E);s.n=n=len(E);ts=np.sort(np.atleast_1d(np.asarray(ts,float)));t0=start if start is not None else ts[0]-run
        x=(np.arange(n)+1)/n*len(ts);b=np.interp(x,np.arange(len(ts)+1),np.concatenate([[t0],ts]));first=np.zeros(n,bool);k=0
        for q in G['s']:first[k]=True;k+=len(q)-1
        a=np.where(first,b-run,np.maximum(np.concatenate([[t0],b[:-1]]),b-run*1.2));a=np.minimum(a,b-.12);a[0]=min(t0,b[0]-.12);s.a,s.b=a,b;s.stars=s.D;s.bend={};s.lit=np.full(len(s.D),1e9);k=0
        for q in G['s']:s.lit[q[0]]=min(s.lit[q[0]],a[k]);k+=len(q)-1
        for (i,j),w in zip(E,b):s.lit[j]=min(s.lit[j],w)
        for i in G.get('big',()):s.lit[i]=min(s.lit[i],b[-1])                                       # the eye lights up last
        for q,v in G.get('via',{}).items():                                                        # they pass where the drawing says, moved like the stars at their ends
            j=E.index(q);v=np.array(v,float);x_,y_=f['x'],f['un'];z=rad(roll+x_[2]);R=np.array([[math.cos(z),-math.sin(z)],[math.sin(z),math.cos(z)]]);v=(v*[-1 if flip else 1,1])@R.T*y_*x_[3]+x_[:2];d0,d1=[f['pos'][i]-f['plan'][i] for i in q];t=np.linspace(0,1,len(v)+2)[1:-1,None];v=np.concatenate([[f['pos'][q[0]]],v+d0*(1-t)+d1*t,[f['pos'][q[1]]]]);l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]);from scipy.interpolate import CubicSpline
            w=CubicSpline(l/l[-1],v)(np.linspace(0,1,41));l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(w,axis=0),axis=1))]);s.bend[j]=s.up(np.stack([np.interp(np.linspace(0,l[-1],41),l,w[:,i]) for i in(0,1)],1))
        s.off=off;s.out=0. if off is None else float(np.clip((T-off[0])/(off[1]-off[0]),0,1));s.done=float(np.clip((T-a[0])/(b[-1]-a[0]),0,1))*(1-s.out)
    def up(s,p):
        """from the plane of the figure to the sky"""
        f=s.fit;p=np.asarray(p,float).reshape(-1,2);m=(p**2).sum(1)/4;return ((1-m)[:,None]*f['c']+p[:,:1]*f['r']+p[:,1:]*f['u'])/(1+m)[:,None]
    def paint(s,k):
        T=s.T
        if T<s.a.min() or s.out>=1:return
        far=lambda d:turned(d,k.pole,k.wheel) if k.wheel else d;D=far(s.D);g=np.random.default_rng(3);n=s.n;I=.034*s.light;full=float(np.clip((T-s.a[0])/(s.b[-1]-s.a[0]),0,1));b=s.body*float(ss(.10,1.,full))*(1-float(ss(0,.55,s.out)))
        if b>.003:
            X=_bent(s.name,s.fit,s.flip,s.roll);f=s.fit;c=far(s.up(f['mid']))[0];r=far(s.up(f['mid']+np.array([1e-3,0])))[0]-c;r=unit(r-c*(r@c));u=np.cross(r,c);k.lay(X,c,r,u,hw=math.degrees(2*math.atan(f['half']*f['un']/2)),gain=np.array([.62,.60,1.])*.0188*b*s.light,over=.50*b)
        x=np.clip((T-s.a)/np.maximum(s.b-s.a,1e-3),0,1);x=.5*x+.5*x*x*(3-2*x);A,B=D[s.E[:,0]],D[s.E[:,1]];go=x>0
        dl=g.random(n)*.45;y=np.clip((s.out-dl)/.55,0,1);y=y*y*(3-2*y);age=np.exp(-np.maximum(T-s.b,0)/.5);bend={j:far(v) for j,v in s.bend.items()};on=lambda j,t:unit_(np.stack([np.interp(np.atleast_1d(t)*40,np.arange(41),bend[j][:,i]) for i in range(3)],1))
        def P0(t):
            o=unit_(A*(1-t[:,None])+B*t[:,None])
            for j in bend:o[j]=on(j,t[j])[0]
            return o
        still=~np.isin(np.arange(n),list(bend));sm=np.isin(np.arange(len(s.D)),s.G.get('small',()));w=np.where(sm[s.E].all(1),.45,1.);cc=s.col[None]*(I*w*(1+1.1*age)*(1+.16*np.sin(T*1.1-np.arange(n)*.55)))[:,None]      # letting go: every thread parts in its middle and runs back into its two stars
        for lo,hi in((0*x,np.minimum(x,.5*(1-y))),(.5*(1+y),x)):
            m=go&(hi-lo>1e-3)&still;p,q,c=P0(lo)[m],P0(hi)[m],cc[m]
            for j in bend:
                if go[j] and hi[j]-lo[j]>1e-3:e=on(j,np.linspace(lo[j],hi[j],19));p,q,c=np.concatenate([p,e[:-1]]),np.concatenate([q,e[1:]]),np.concatenate([c,np.tile(cc[j],(18,1))])
            if len(p):k.lines(p,q,c,c,.74);k.lines(p,q,c*.13,c*.13,3.2)
        for X0,Y0,rx,ry,i in s.G.get('ring',()):                                                    # an eye, a wheel: a loop without stars, drawn after thread i
            t1=s.b[min(i,n-1)]+.8;v=float(soft_((T-t1+.8)/.8))*(1-float(ss(0,.5,s.out)))
            if v>0:
                f=s.fit;z=rad(s.roll+f['x'][2]);a=np.linspace(0,TAU*v,int(40*v)+2)+1.9;q=np.stack([(X0+rx*np.cos(a))*(-1 if s.flip else 1),Y0+ry*np.sin(a)],1);q=q@np.array([[math.cos(z),math.sin(z)],[-math.sin(z),math.cos(z)]])*f['un']*f['x'][3]+f['x'][:2]
                j=[i for e in s.G['s'] for i in e]+list(s.G.get('big',()));un=f['un'];q=q+_soft(f['plan']/un,(f['pos']-f['plan'])/un,q/un)*un;q=far(s.up(q));k.lines(q[:-1],q[1:],s.col*I*.55*min(v*3,1),s.col*I*.55*min(v*3,1),.62)
        r=(x>0)&(x<1)
        if r.any():h=P0(x)[r];t=P0(np.maximum(x-.18,0))[r];k.lines(t,h,s.col2*0,s.col2*I*3.6,1.05);e=(np.minimum(x[r]*8,1)*np.minimum((1-x[r])*14+.45,1))[:,None];k.points(h,s.col2*I*11.*e,1.7);k.points(h,s.col*I*1.5*e,7.);k.points(h,s.col*I*.20*e,22.)
        # its stars swell
        st=s.fit['star'];big=np.isin(np.arange(len(s.D)),s.G.get('big',()));v=np.maximum(T-s.lit,0);l=np.where(T>=s.lit,np.minimum(v/.05,1),0)*(1+1.5*np.exp(-v/.45))*(1-float(ss(.45,1,s.out)))*np.where(sm,.42,np.where(big,1.7,1.));m=l>0;S=stars();sc=np.where(st[:,None]>=0,S.col[np.maximum(st,0)],1.);sc=mix(sc,s.col2[None],.35);l=l*(1+.10*np.sin(T*3+np.arange(len(l))*2.1))*np.where(st>=0,.8+.25*np.log1p(S.mag[np.maximum(st,0)]*3),.75)
        if m.any():k.points(D[m],sc[m]*(l*I*5.2)[m][:,None],1.30+.35*big[m]);k.points(D[m],sc[m]*(l*I*.52)[m][:,None],5.2)
unit_=lambda v:v/np.linalg.norm(v,axis=1,keepdims=True)

# ================================================================ (c) a great comet
_CT=None
def _comet_sheets():
    """its dust, reckoned once: grains leave the head all the time, sunlight drives the small ones away faster, and the head runs on, so the tail bends and frays into bands.  head at x=.06, y=.80 of the sheet, away from the sun to the right"""
    global _CT
    if _CT is None:
        f=_B+'heavens_comet4.npy'
        if not os.path.exists(f):
            g=np.random.default_rng(12);W_,H_=1792,1024;D=np.zeros((H_,W_),F32);kn=np.sort(g.uniform(.25,3.0,26));ks=g.uniform(.3,1.3,26);kw=g.uniform(.006,.030,26)
            for _ in range(10):
                m=1500000;t=g.random(m)**.72*3.1;be=np.exp(g.normal(-.62,.62,m));q=np.zeros(m,F32)
                for a,b,c in zip(kn,ks,kw):q+=b*np.exp(-((t-a)/(c*(1+a)))**2)                           # now and then the head breathes out more: those are the bands
                w=(.30+1.05*q)*np.exp(-t*.28)*be**.35;r=.0035+.0060*t;x=be*t*t*.150+g.normal(size=m)*r*.8;y=be*t**3*.026+g.normal(size=m)*r;X=((x+.12)/2.0*W_);Y=(.80-y/1.143)*H_;D+=np.histogram2d(Y,X,bins=(H_,W_),range=((0,H_),(0,W_)),weights=w)[0].astype(F32)
            D=cv2.GaussianBlur(D,(0,0),1.8)*.8+cv2.GaussianBlur(D,(0,0),9)*.25;x=(np.arange(W_)+.5)/W_;y=(np.arange(H_)+.5)/H_;D*=(ss(1,.80,x))[None]*ss(0,.12,y)[:,None];D=D/np.percentile(D[:,int(W_*.25)],99.);D=(D/(1+D*.55)).astype(F32);t=f+f'.{os.getpid()}.npy';np.save(t,D);os.replace(t,f)
        _CT=np.load(f)
    return _CT
class comet(Piece):
    """a great comet, slow, over the whole sky:  comet(T,t0,t1,a=(-30,8),b=(24,19))      its head goes from a to b
       tail: which way the tail points, degrees from the horizon (25: up and to the right, 155: up and to the left).  long=46 degrees.  side=1 or -1: to which side the dust bends (1: left of the tail).   quiet=.6: how much the Milky Way steps back for it.   light=1.   it fades in over the first and out over the last `soft` seconds"""
    def __init__(s,T,t0,t1,a=(-24,5),b=(-8,8),tail=25.,long=46.,light=1.,soft=2.5,dust=(1.,.74,.50),ion=(.26,.50,1.),side=1,quiet=.6):
        s.quiet=quiet;s.T=T;x=np.clip((T-t0)/(t1-t0),0,1);s.at=(mix(a[0],b[0],x),mix(a[1],b[1],x));s.tail,s.long,s.dust,s.ion,s.side=tail,long,np.array(dust),np.array(ion),side;s.l=light*float(ss(t0,t0+soft,T)*ss(t1,t1-soft,T)) if t0<T<t1 else 0.
    def paint(s,k):
        if s.l<=0:return
        c=look(*s.at);r,u=frame(c,s.tail);u=u*s.side;D=_comet_sheets();h,w=D.shape;hw=s.long*.62;hh=hw*h/w
        def sheet(X,x,y,hw,gain):                                                                    # lays a sheet so that its dot (x,y), -1..1 from its middle, lies on the head
            h_,w_=X.shape[:2];a_=2*math.tan(rad(hw)/2);x,y=x*a_,y*a_*h_/w_;p=math.hypot(x,y);an=2*math.atan(p/2);e=unit(-r*x-u*y);n_=np.cross(c,e);e1=e*math.cos(an)-c*math.sin(an);t=lambda v:(v@e)*e1+(v@n_)*n_;k.lay(np.stack([X,X,X,0*X],-1),c*math.cos(an)+e*math.sin(an),t(r),t(u),hw,gain=gain,clouds=1.,thin=9.)
        k.river(s.quiet*s.l);sheet(D,-.88,-.60,hw,s.dust*.085*s.l);sheet(cv2.GaussianBlur(cv2.resize(D,(w//8,h//8),interpolation=cv2.INTER_AREA),(0,0),3),-.88,-.60,hw,np.array([.75,.36,.60])*.030*s.l)
        # the blue one: straight away from the sun, threads that flicker outwards
        n=768;y,x=np.mgrid[0:n//4,0:n].astype(F32);x=x/n;y=(y/(n//4-1)*2-1);o=0
        for i,(a,b_,v) in enumerate(((0,.045,1.),(.20,.030,.55),(-.24,.035,.5),(.09,.020,.7),(-.11,.024,.7),(.36,.035,.28),(-.40,.04,.22))):z=y-a*x**.85-.035*x*np.sin(x*8-s.T*.55+i*2)-.012*x*np.sin(x*31-s.T*1.3+i*3);o=o+v*np.exp(-(z/(b_*(.22+1.5*x)))**2)*(1+.35*np.sin(x*(13+3*i)-s.T*1.1+i)*x**.3)
        o=o*np.exp(-x*1.75)*np.clip(x*60,0,1)*(1-x)**.8;hi=s.long*.56;sheet(np.ascontiguousarray(o[::-1]),-1.,-.10,hi,s.ion*.080*s.l)
        # the head: a green veil round a white point, drawn out a little towards the tail
        for a,g_,v,cc in((.55,30.,.030,(.40,.95,.80)),(.2,11.,.11,(.62,1.,.88)),(0,4.2,.55,(.90,1.,.95)),(0,1.7,2.6,(1.,.99,.95))):(k.points if g_<20 else k.glow)(unit(c+(r+.12*u)*rad(a)),np.array(cc)*v*s.l,g_)
# ================================================================ (e) the moon comes out of the water
_MOON=None
def moonface():
    """the film's own moon (assets.py), 1024 dots: how bright its face is, 0..1, and its cover"""
    global _MOON
    if _MOON is None:
        f=_B+'heavens_moon.npy'
        if not os.path.exists(f):
            import assets;a,bu,x,y,z,r2=assets.face(1024);r=np.sqrt(r2);v=np.clip(a,.25,1.6);v=v/np.percentile(v[r<.9],97);e=1-ss(.985,1.,r);o=np.stack([np.clip(v,0,1.25)*(.80+.20*np.sqrt(np.maximum(1-r2,0))),e],-1).astype(F32);t=f+f'.{os.getpid()}.npy';np.save(t,o);os.replace(t,f)
        _MOON=np.load(f)
    return _MOON
def glitter(cam,T,az,el,colour,size=11.,slope=.075,most=150.,seed=5):
    """the road of a low light on the water: thousands of small waves, each shines for the moment in which it throws the light into the eye.  they lie in the world, so a moving camera glides over them.  rows for parts
       az el size: the light, in degrees.  slope: how rough the water is (longer and wider road)"""
    eye=np.array(cam[0],float);h=eye[1];m=look(az,max(el,.4));f=np.array([m[0],m[2]]);f/=np.linalg.norm(f);r=np.array([-f[1],f[0]]);R_=[];w=max(rad(size)*.22,.012)
    for lv in range(-6,22):                                                                          # sheets of waves, each finer than the one behind it, blending into one another
        s=.12*1.32**lv;d0,d1=70*s,70*s*1.32**2
        if d0>most or d1<h*.9:continue
        half=d1*.34;P0=eye[[0,2]]+f*(d0+d1)/2;n=int((d1-d0)/s/2)+2;mm=int(half/s)+2;gi=np.round(P0/s);nn=int(math.hypot(n,mm))+2;I,J=np.meshgrid(np.arange(-nn,nn+1),np.arange(-nn,nn+1));I=(I+gi[0]).ravel().astype(np.int64);J=(J+gi[1]).ravel().astype(np.int64)
        def H(k):x=(I*73856093^J*19349663^(lv+50)*83492791^k*2654435761^seed*97)&0xffffffff;x=((x^(x>>15))*2246822519)&0xffffffff;x=((x^(x>>13))*3266489917)&0xffffffff;return ((x^(x>>16))&0xffffffff)/4294967296.
        x,z=(I+H(1))*s-eye[0],(J+H(2))*s-eye[2];d=np.hypot(x,z);fo=x*f[0]+z*f[1];si=x*r[0]+z*r[1];k=np.clip((d-d0)/(d1-d0),0,1);bl=np.sin(np.pi*k)**2*(fo>0)*(np.abs(si)<d*.32);v=bl>.01
        if not v.any():continue
        x,z,d,bl=x[v],z[v],d[v],bl[v];e=[H(j)[v] for j in range(3,10)];L_=np.sqrt(d*d+h*h);hx,hy,hz=m[0]-x/L_,m[1]+h/L_,m[2]-z/L_;sx,sz=hx/hy,hz/hy
        w1,w2=.8+1.7*e[0],.7+1.5*e[1];ax=slope*1.0*(np.sin(T*w1+e[2]*TAU)+.8*np.sin(T*w1*1.63+e[3]*TAU));az_=slope*1.0*(np.sin(T*w2+e[4]*TAU)+.8*np.sin(T*w2*1.71+e[5]*TAU))
        q=np.exp(-((sx-ax)**2+(sz-az_)**2)/(2*w*w))*bl;v=q>.03
        if v.any():R_.append(np.stack([x[v]+eye[0],z[v]+eye[2],d[v],q[v]*(.4+1.1*e[6][v]),e[0][v]],1))
    if not R_:return np.zeros((0,11),F32)
    R_=np.concatenate(R_);d=R_[:,2];L_=d*(.0014+.0034*R_[:,4]);o=np.empty((len(R_),11),F32);o[:,0]=R_[:,0]-r[0]*L_;o[:,2]=R_[:,1]-r[1]*L_;o[:,3]=R_[:,0]+r[0]*L_;o[:,5]=R_[:,1]+r[1]*L_;o[:,[1,4]]=.004+.0002*d[:,None];o[:,6]=.00062*np.sqrt(d*d+h*h);o[:,7:10]=np.asarray(colour,float)[None]*(R_[:,3]*np.exp(-d/most*1.2))[:,None];o[:,10]=0;return o
class moonrise(Piece):
    """the true full moon comes out of the water, flattened by the air, copper to white:  moonrise(T,t0,t1,az=8,size=11,to=14)      its edge appears on t0, on t1 it stands `to` degrees high
       size: how wide in degrees (the real one: .5; 11 is a dream and still believable).   up=T->height of its middle: your own way instead.   road=1.: its road of light on the water (glittering waves, they lie in parts)"""
    def __init__(s,T,t0,t1,az=6.,size=11.,to=14.,up=None,light=1.,road=1.):
        s.T,s.az,s.size,s.light,s.road=T,az,size,light,road;x=np.clip((T-t0)/(t1-t0),0,1);s.h=up(T) if up else mix(-size*.44,to,float(x*(.35+.65*x**.6)))
        s.up=float(ss(-size*.45,size*.55,s.h));s.high=float(ss(size*.2,size*1.7,s.h));w=np.clip(max(s.h,0)/(size*1.3),0,1);s.col=np.array(mix(np.array([.95,.30,.13]),np.array([1.,.60,.30]),w*2) if w<.5 else mix(np.array([1.,.60,.30]),np.array([1.,.88,.72]),w*2-1))
    def first(s,q):
        e=q.get('expo',BASE['expo']);q=dict(q,rough=max(q.get('rough',0.),.030*s.road*s.up),amp=max(q.get('amp',.0016),.0016+.006*s.road*s.up),gstar=q.get('gstar',1.)*(1-.45*s.high),expo=e*(1-.18*s.up))
        if s.road>0 and s.up>.01:g=glitter(q['cam'],s.T,s.az,s.h,s.col*(.55*s.road*s.light*s.up),s.size);q['parts']=np.concatenate([np.asarray(q['parts'],F32).reshape(-1,11),g]) if q.get('parts') is not None and len(q['parts']) else g
        return q
    def paint(s,k):
        z=s.size/2
        if s.h<-z*1.1:return
        k.river(.65*s.up*min(s.light,1.))
        M=moonface();n=640;half=z*1.12;yy,xx=np.mgrid[0:n,0:n].astype(F32);xx=(xx+.5)/n*2-1;yy=1-(yy+.5)/n*2;el=s.h+yy*half                  # where on the sky each dot stands
        # its glow in the air, behind it
        g=np.array(mix(np.array([.95,.30,.20]),np.array([.60,.48,.62]),s.high));b=look(s.az,max(s.h,.5));m_=128;Y,X=np.mgrid[0:m_,0:m_]/(m_-1)*2-1;r_=np.hypot(X,Y);a=(1/(1+(r_/.16)**2)-1/(1+(1/.16)**2))*(r_<1);r,u=frame(b);k.lay(np.stack([a,a,a,0*a],-1),b,r,u,min(s.size*3.2,58),gain=g*.040*s.up*s.light,clouds=.35)
        # the air lifts and squeezes what is low, in layers: the edge gets steps
        q=np.maximum(el,0);lift=z*.30*np.exp(-q/(z*.62))+z*.030*np.sin(q/z*13+s.T*.25)*np.exp(-q/(z*.7));tr=(el-lift-(s.h-z*.30*math.exp(-max(s.h,0)/(z*.62))*.35))/z;wob=.010*np.sin(q/z*31+s.T*1.7)*np.exp(-q/(z*.45))
        mx=((xx*half/z+wob)*.985*.5+.5)*1024-.5;my=(.5-tr*.985*.5)*1024-.5;m=cv2.remap(M,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
        w=np.clip(el/(z*2.8),0,1)[...,None];c=np.where(w<.5,mix(np.array([.92,.20,.09]),np.array([1.,.52,.22]),w*2),mix(np.array([1.,.52,.22]),np.array([1.,.88,.70]),w*2-1))*(.30+.70*np.clip(w*1.5,0,1)**.8)
        rd=np.clip(np.hypot(xx*half/z,tr),0,1)[...,None];v=m[...,:1];v=np.clip(v,0,1.2)**2.1*(1-.30*rd**3);o=np.concatenate([c*v*m[...,1:]*(.27+.13*(1-s.high))*s.light,m[...,1:]],-1);c0=look(s.az,max(s.h,-20));r,u=frame(c0)
        if k.un and s.road>0:o=cv2.GaussianBlur(cv2.resize(o,(160,160),interpolation=cv2.INTER_AREA),(0,0),sigmaX=6,sigmaY=11);k.lay(o,c0,r,u,half,hh=half*(1+.9*s.high),gain=.80-.25*s.high,over=1.,clouds=.85)          # the shaken water draws it long
        else:k.lay(o,c0,r,u,half,gain=.8 if k.un else 1.,over=1.,clouds=.85)
# ================================================================ (d) 12 August 2026
_CO=None
def corona():
    """the crown of the black sun, 1536 dots, 4.5 radii to each side: light of the crown, light of the flames at the edge"""
    global _CO
    if _CO is None:
        f=_B+'heavens_corona5.npy'
        if not os.path.exists(f):
            n=1536;y,x=np.mgrid[0:n,0:n].astype(F32);x=((x+.5)/n*2-1)*4.5;y=(1-(y+.5)/n*2)*4.5;r=np.hypot(x,y);a=np.arctan2(y,x);g=np.random.default_rng(812);R=np.maximum(r,1.);h=R-1
            def around(b,lo,hi,p):
                k=np.arange(lo,hi);A=(g.normal(size=len(k))+1j*g.normal(size=len(k)))*k**-p;t=np.arange(8192)/8192*TAU;v=np.real(np.exp(1j*np.outer(t,k))@A);v/=v.std();return cv2.remap(v.astype(F32)[None],((b/TAU%1)*8192).astype(F32),np.zeros_like(b,F32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
            st=0;push=0;arch=0
            # helmets: wide at the foot, drawn together to a point, and a long thin ray on top.   where, half width at the foot, height of the point, length of the ray, light, leaning
            for c,w,cu,l,s_,b in((.16,.50,1.00,4.2,1.,.05),(-.52,.30,.62,2.7,.62,-.06),(.80,.30,.70,2.3,.60,.07),(2.98,.54,1.10,4.6,1.,-.05),(3.68,.32,.70,3.1,.72,.06),(2.36,.26,.55,2.0,.50,-.05),(1.50,.17,.38,1.2,.30,.0),(4.42,.22,.46,1.6,.42,.03),(5.00,.24,.52,2.1,.46,-.04)):
                d=np.angle(np.exp(1j*(a-c-b*h)));wd=w*np.exp(-(h/cu)**1.35)+.045+.010*h;p=np.abs(d)/wd;st=st+s_*np.exp(-p**2.6)*np.exp(-h/(l*.40))*R**-.9;push=push+.42*w*np.tanh(d/(w*.9))*np.exp(-(d/(w*2.6))**2)*np.exp(-h/(cu*1.1));e=(d/w)**2+(h/cu)**1.2;arch=arch+s_*np.sin(np.sqrt(np.maximum(e,1e-6))*23)*np.exp(-(e/.65)**2)
            b=a-push;fine=around(b,34,330,.45);mid=around(b,7,50,.7);I=(.62*R**-7.+.28*R**-2.9+st*.78)*np.exp((.24*mid+.10*fine)*np.clip(h*4,0,1)*(1-.45*np.clip(st,0,1))+.13*arch*np.clip(h*9,0,1));I*=ss(4.5,2.9,r);I[r<1]=0
            fl=.55*np.exp(-((r-1.003)/.009)**2)
            for c,h_,b in((.55,.070,.045),(1.62,.040,.028),(2.62,.100,.030),(3.95,.05,.045),(5.35,.075,.034)):d=np.angle(np.exp(1j*(a-c)));fl=fl+1.2*np.exp(-(d/b)**2-(np.maximum(r-1,0)/(h_*.6))**2)*(.7+.3*np.sin(d*160))
            fl[r<.985]=0;o=np.stack([I/(1+1.25*I),fl],-1).astype(F32);t=f+f'.{os.getpid()}.npy';np.save(t,o);os.replace(t,f)
        _CO=np.load(f)
    return _CO
_EV={};_EC={}
class eclipse(Piece):
    """12 August 2026: the moon goes before the sun.  eclipse(T,t2,t3,at=(0,13),size=7.)      t2: the last bead goes out (diamond ring just before), dark, crown.  t3: the first bead comes back
       t1: second of the first bite (default 30 s before t2).   size: the black disc in degrees.   day=1.: evening light before and after, the shadow runs over the sky from the left, the Milky Way waits; day=0: it happens in the middle of the night"""
    def __init__(s,T,t2,t3,at=(0,13),size=7.,t1=None,light=1.,day=1.):
        s.T,s.t2,s.t3,s.at,s.size,s.light,s.day=T,t2,t3,at,size,light,day;t1=t2-30. if t1 is None else t1;R=1.035;s.R=R;d0=R-1                                   # sun 1, moon 1.035; how far the middles are apart
        v=(2.+d0*2)/(t2-t1);s.x=-d0-(t2-T)*v if T<t2 else d0+(T-t3)*v if T>t3 else mix(-d0,d0,(T-t2)/(t3-t2));u=abs(s.x);s.open=float(np.clip((u-d0)/2.,0,1))                          # how much of the sun is free, across
        s.total=float(ss(t2-.25,t2+.9,T)*ss(t3+.12,t3-.5,T));s.dark=float(ss(t2-2.5,t2+.35,T)*ss(t3+1.8,t3-.15,T));s.dia=float((np.exp(-max(t2-T,0)/.55) if T<=t2 else max(1-(T-t2)/.22,0)) if T<(t2+t3)/2 else (np.exp(-max(T-t3,0)/.8) if T>=t3 else max(1-(t3-T)/.12,0)))
    def first(s,q):return dict(q,gstar=q.get('gstar',1.)*(.02+.98*s.dark*(1-.35*s.day)))
    def evening(s,k,c,r,u):
        """the light of the last minutes, and the shadow that runs over it"""
        key=(tuple(s.at),)
        if key not in _EV:
            n=384;v=np.linspace(-1,1,n)*2*math.tan(rad(89)/2);X,Y=np.meshgrid(v,-v);m=(X*X+Y*Y)/4;d=((1-m)[...,None]*c+X[...,None]*r+Y[...,None]*u)/(1+m)[...,None];el=np.degrees(np.arcsin(np.clip(d[...,1],0,1)));az=np.degrees(np.arctan2(d[...,0],-d[...,2]));az=(az-s.at[0]+180)%360-180
            z=np.exp(-el/7.)[...,None];y=np.exp(-el/26.)[...,None];_EV.clear();_EV[key]=[np.asarray(a,F32) for a in(np.clip(az/55,-1.3,1.3),np.array([.005,.008,.034])+np.array([.016,.010,.026])*y+np.array([.075,.026,.016])*z,np.exp(-(el/4.6)**1.2)[...,None]*np.array([.085,.030,.026])*(.75+.25*np.cos(np.radians(az*2+40)))[...,None])]
        run,o,ring=_EV[key];k.river(.93*s.day);t=s.T-1.1*run*(1 if s.T<(s.t2+s.t3)/2 else .8);sm=lambda a,b:(lambda x:x*x*(3-2*x))(np.clip((t-a)/(b-a),0,1));D=sm(s.t2-2.6,s.t2+.1)*sm(s.t3+1.9,s.t3+.1);l=((1-D)*(1-.55*(1-min(s.open*4,1.))))[...,None];k.lay(np.concatenate([o*l+ring*D[...,None],.62*l],-1),c,r,u,89,gain=s.day,over=s.day,clouds=.75)
    def paint(s,k):
        c=look(*s.at);r,u=frame(c);z=s.size/2;sg=1 if s.x>0 else -1;l=1-s.dark;p=unit(c-r*sg*math.tan(rad(z)));d=s.dia*s.light
        if s.day>0:s.evening(k,c,r,u)
        half=4.5;C0=corona();e=s.total
        if e>.004 or s.dark>.5:
            if 'c' not in _EC:R=np.hypot(*np.meshgrid(*[np.linspace(-half,half,C0.shape[0])]*2))[...,None];tint=mix(np.array([1.,.965,.95]),np.array([.80,.80,1.06]),np.clip((R-1)/2.6,0,1));fade=1-ss(2.1,4.35,R);_EC['c']=c32(np.concatenate([C0[...,:1]**.76*tint*fade*.235+C0[...,1:]*np.array([1.,.10,.20])*.42,0*C0[...,:1]],-1))
            k.lay(_EC['c'],c,r,u,z*half,gain=s.light*max(e,.22*float(ss(.5,.9,s.dark))))                                       # only when the moon is black already, or it would shine through her
        if d>.01:
            for g_,v in((8.,.8),(24.,.20),(70.,.040)):(k.points if g_<20 else k.glow)(p,np.array([1.,.93,.80])*v*d,g_*s.size/7)                 # its glare lies behind the black disc, only the bead itself before it
        if getattr(s,'disc',None) is None:                                                          # the same above and in the mirror
            n=int(np.clip(z*2.6*56,320,900));y,x=np.mgrid[0:n,0:n].astype(F32);x=((x+.5)/n*2-1)*1.3;y=(1-(y+.5)/n*2)*1.3;px=2.6/n*1.1;ro=np.hypot(x,y);a=np.arctan2(y,x);hills=(.0045*np.sin(a*23+1)+.0040*np.sin(a*57)+.0032*np.sin(a*111+2)+.0022*np.sin(a*197))*(.22+.78*(1-s.total)*np.exp(-(np.angle(np.exp(1j*(a-(math.pi if sg>0 else 0.))))/.75)**2));sun=1-ss(1-px,1+px,ro);mo=1-ss(-px,px,np.hypot(x-s.x,y)-s.R-hills+.006)
            f=sun*(1-mo);lum=f*np.sqrt(np.maximum(1-.6*np.clip(ro,0,1)**2,.1))*mix(3.2,.62,min(s.open*7,1.)) *s.light;es=.0004*s.dark*moonface_small(n)*mo
            o=np.stack([lum*1.+es*.8,lum*.84+es*.85,lum*.58+es*1.1,mo*float(ss(.06,.50,s.dark))],-1)-np.array([1,1,1,0])*(.0016*s.total*s.light*(mo>.98)[...,None]).astype(F32);s.disc=o
        k.lay(s.disc,c,r,u,z*1.3,over=1.)
        if s.dia>.01 or s.open>0:
            for g_,v in((2.6,4.),(6.,.9),(13.,.10)):k.points([p],[np.array([1.,.93,.80])*v*d],g_*s.size/7)
            if s.open>.004:
                for g_,v in((60.,.030),(170.,.014)):k.glow(unit(c-r*sg*math.tan(rad(z*(1-s.open)))),np.array([1.,.78,.58])*v*min(s.open*8,1)*l*s.light,g_)
def moonface_small(n):
    m=moonface()[...,0];k=int(round(n/1.3/1.0*1.035));m=cv2.resize(m,(min(k,n),min(k,n)),interpolation=cv2.INTER_AREA);o=np.zeros((n,n),F32);a=(n-m.shape[0])//2;o[a:a+m.shape[0],a:a+m.shape[0]]=m;return o
# ================================================================ (f) a rain of shooting stars
class shower(Piece):
    """shooting stars out of one point of the sky, as in August:  shower(T,ts,radiant=(-20,38))      on every second of ts one flares up at the end of its way; green first, then white, and a thread of smoke light that stays
       some=0.: how many small ones between, for each second.   between=(t0,t1) when those fall.   big: how strong each one of ts is (1.)   seed"""
    def __init__(s,T,ts,radiant=(-24,40),some=0.,between=None,big=1.,seed=4,light=1.,view=((-34,34),(4,24))):
        g=np.random.default_rng(seed);R0=look(*radiant);o=[];ts=np.atleast_1d(np.asarray(ts,float));big=np.broadcast_to(np.asarray(big,float),len(ts))
        def one(t,b,g):
            for _ in range(60):
                e=look(g.uniform(*view[0]),g.uniform(*view[1]));an=math.degrees(math.acos(np.clip(e@R0,-1,1)))
                if 14<an<75:break
            L_=rad(min(an*.62,8+16*b*g.uniform(.6,1.)));w=unit(R0-e*(e@R0));a=e*math.cos(L_)+w*math.sin(L_);return (t,.30+.30*b,a,e,b)
        for t,b in zip(ts,big):o.append(one(t,b,g))
        if some:
            a,b=between or (ts.min(),ts.max());m=int((b-a)*some);t=np.sort(g.uniform(a,b,m));o+=[one(x,.10+.35*g.random()**3,g) for x in t]
        s.o=[x for x in o if -x[1]<T-x[0]<4.];s.T,s.light=T,light
    def paint(s,k):
        for t,d,a,b,big in s.o:
            u=(s.T-t)/d+1;n=56;w=(np.arange(n+1))/n;p=turned_on(a,b,w);c=np.array([[.35,1.,.62]])*(1-w[:,None])+np.array([[1.,.97,.92]])*w[:,None];age=(u-w)*d;env=ss(0,.25,w)*(.35+.65*w)+1.2*np.exp(-((w-.93)/.045)**2);env=env*ss(1.,.985,w);I=.16*(.25+big)*s.light
            hot=np.where(age>0,np.exp(-np.maximum(age,0)/.07),ss(-.010,0,age));glow=np.where(age>0,.20*np.exp(-np.maximum(age,0)/.35)+.05*big*np.exp(-np.maximum(age,0)/1.3),0);v=c*(env*(hot+glow)*I)[:,None];q=(v.max(1)>.0004);j=np.nonzero(q[:-1]|q[1:])[0]
            if len(j):k.lines(p[j],p[j+1],v[j],v[j+1],.7+.5*big);k.lines(p[j],p[j+1],v[j]*.10,v[j+1]*.10,4.)
            if 0<u<1:h=turned_on(a,b,np.array([u]));e=float(np.interp(u,w,env));k.points(h,np.array([[.9,1.,.95]])*I*3.2*e,1.3+.6*big);k.points(h,np.array([[.5,.9,.8]])*I*.35*e,6.)
            fl=math.exp(-max(s.T-t,0)/.10) if s.T>=t else math.exp(-(t-s.T)/.03)
            if fl>.01 and big>.5:h=turned_on(a,b,np.array([.95]));k.points(h,np.array([[1.,.98,.95]])*I*3.*fl*big,2.);k.points(h,np.array([[.7,.8,1.]])*I*.30*fl*big,14.)
def turned_on(a,b,w):
    """places on the great circle from a to b"""
    an=math.acos(float(np.clip(np.dot(a,b),-1,1)));w=np.asarray(w,float)[:,None];return (np.sin((1-w)*an)*a+np.sin(w*an)*b)/math.sin(an)
figure=figures
