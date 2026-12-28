// where a body cuts the water, how far every spot of water is from it, and the thin wet line and the soft shade round it
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
#include <unordered_map>
using namespace std;
typedef float F;
static inline F cl(F x,F a,F b){return x<a?a:x>b?b:x;}
static inline F ss(F a,F b,F x){F t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline uint32_t hs(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
static F vn(F x,F y){F ix=floorf(x),iy=floorf(y),a=x-ix,b=y-iy;a=a*a*(3-2*a);b=b*b*(3-2*b);auto H=[](int i,int j){return (hs((uint32_t)i*73856093u^(uint32_t)j*19349663u)&0xffffff)*(1.f/16777216.f);};int i=(int)ix,j=(int)iy;return (H(i,j)*(1-a)+H(i+1,j)*a)*(1-b)+(H(i,j+1)*(1-a)+H(i+1,j+1)*a)*b;}
struct Cam{F px,py,pz,rx,ry,rz,ux,uy,uz,fx,fy,fz,f,cx,cy;};
extern "C"{
// the line in which triangles pass through the height h, as points s metres apart (x z).  returns how many
// ap: area inside and length of the line
int cut(const F*V,int st,const uint32_t*I,int nt,F h,F s,F*o,int most,F*ap){double ar=0,pe=0;F x0=nt?V[(size_t)I[0]*st]:0,z0=nt?V[(size_t)I[0]*st+2]:0;unordered_map<uint64_t,int>M;M.reserve(4096);vector<F>w;int n=0;F is=1/s;
  auto put=[&](F x,F z){int64_t a=(int64_t)floorf(x*is),b=(int64_t)floorf(z*is);uint64_t k=((uint64_t)(a+(1<<30))<<32)|(uint32_t)(b+(1<<30));auto it=M.find(k);if(it==M.end()){if(n>=most)return;M.emplace(k,n);o[n*2]=x;o[n*2+1]=z;w.push_back(1);n++;}else{int i=it->second;o[i*2]+=x;o[i*2+1]+=z;w[i]+=1;}};
  for(int t=0;t<nt;t++){const F*p[3]={V+(size_t)I[t*3]*st,V+(size_t)I[t*3+1]*st,V+(size_t)I[t*3+2]*st};bool a=p[0][1]>h,b=p[1][1]>h,c=p[2][1]>h;if(a==b&&b==c)continue;F q[4];int m=0;for(int e=0;e<3&&m<2;e++){const F*u=p[e],*v=p[(e+1)%3];if((u[1]>h)==(v[1]>h))continue;F k=(h-u[1])/(v[1]-u[1]);q[m*2]=u[0]+(v[0]-u[0])*k;q[m*2+1]=u[2]+(v[2]-u[2])*k;m++;}
    if(m<2)continue;F L=hypotf(q[2]-q[0],q[3]-q[1]);{F ax=p[1][0]-p[0][0],ay=p[1][1]-p[0][1],az=p[1][2]-p[0][2],bx=p[2][0]-p[0][0],by=p[2][1]-p[0][1],bz=p[2][2]-p[0][2];F nx=ay*bz-az*by,nz=ax*by-ay*bx,k=1/sqrtf(nx*nx+nz*nz+1e-20f);ar+=.5*((q[0]+q[2])*.5f-x0)*nx*k*L+.5*((q[1]+q[3])*.5f-z0)*nz*k*L;pe+=L;}int k=min((int)(L*is)+1,400);for(int i=0;i<=k;i++){F f=(F)i/k;put(q[0]+(q[2]-q[0])*f,q[1]+(q[3]-q[1])*f);}}
  for(int i=0;i<n;i++){o[i*2]/=w[i];o[i*2+1]/=w[i];}ap[0]=(F)fabs(ar);ap[1]=(F)pe;return n;}
// for every cell the nearest point: distance, how high the water climbs there, and the direction away from it (4 floats).  P: x z climb
void nearest(const F*P,int np,F reach,F x0,F z0,F size,int n,F*o){F c=size/n;size_t N=(size_t)n*n;for(size_t i=0;i<N;i++){o[i*4]=1e6f;o[i*4+1]=o[i*4+2]=o[i*4+3]=0;}
  for(int k=0;k<np;k++){F X=(P[k*4]-x0)/c-.5f,Z=(P[k*4+1]-z0)/c-.5f,a=P[k*4+2];int R=(int)(reach/c)+1,xa=max(0,(int)X-R),xb=min(n-1,(int)X+R+1),ya=max(0,(int)Z-R),yb=min(n-1,(int)Z+R+1);for(int y=ya;y<=yb;y++){F dz=y-Z,z2=dz*dz;F*q=o+((size_t)y*n)*4;for(int x=xa;x<=xb;x++){F dx=x-X,d=dx*dx+z2;if(d<q[x*4]){q[x*4]=d;q[x*4+1]=a;q[x*4+2]=dx;q[x*4+3]=dz;}}}}
  F r2=reach*reach/(c*c);for(size_t i=0;i<N;i++){F d=o[i*4];if(d>r2){o[i*4]=reach;o[i*4+1]=0;o[i*4+2]=o[i*4+3]=0;continue;}d=sqrtf(d);F l=1/max(d,.3f);o[i*4]=d*c;o[i*4+2]*=l;o[i*4+3]*=l;}}
// what the fine net does not reach comes from a coarse one (m = n/4)
void widen(F*D,int n,const F*E,int m,F near_){F k=(F)m/n;for(int y=0;y<n;y++){F v=cl((y+.5f)*k-.5f,0,m-1.01f);int j=(int)v;F b=v-j;for(int x=0;x<n;x++){F*o=D+((size_t)y*n+x)*4;if(o[0]<near_*.75f)continue;F u=cl((x+.5f)*k-.5f,0,m-1.01f);int i=(int)u;F a=u-i;const F*q=E+((size_t)j*m+i)*4,*r=q+m*4;F t=ss(near_*.75f,near_*.98f,o[0]);for(int c=0;c<4;c++){F w=(q[c]*(1-a)+q[c+4]*a)*(1-b)+(r[c]*(1-a)+r[c+4]*a)*b;o[c]+=(w-o[c])*t;}}}}
// the water that climbs, as height
void climb(const F*D,int n,F lam,F*h){size_t N=(size_t)n*n;F l=-1/lam;for(size_t i=0;i<N;i++)if(D[i*4+1]>0)h[i]+=D[i*4+1]*expf(D[i*4]*l);}
// the finished water of a piece of the picture (crop, or nothing) goes over the old one, and round everything that stands in it: a dark seam, a thin bright line with the lanterns in it, a soft shade
//   prm: line shade seam wide(line, m) soft(shade, m) focus K maxc edge   L: x y z r g b (r g b already with the size of the light)
void wetline(F*B,int W,int H,const Cam*c,const F*D,int n,F x0,F z0,F size,const F*crop,int cx0,int cy0,int cw,int ch,int skip,const F*L,int nl,const F*sky,const F*prm,F reach,const F*ring){
  F ic=n/size,line=prm[0],shade=prm[1],seam=prm[2],wide=prm[3],soft=prm[4],edge=prm[8];
  for(int y=max(cy0+(cy0>0?skip:0),0);y<min(cy0+ch,H);y++)for(int x=max(cx0+(cx0>0?skip:0),0);x<min(cx0+cw,W);x++){F a=(x+.5f-c->cx)/c->f,b=(c->cy-y-.5f)/c->f;F dx=c->fx+c->rx*a+c->ux*b,dy=c->fy+c->ry*a+c->uy*b,dz=c->fz+c->rz*a+c->uz*b;if(dy>-1e-4f)continue;F z=c->py/-dy;F X=c->px+dx*z,Z=c->pz+dz*z;F u=(X-x0)*ic-.5f,v=(Z-z0)*ic-.5f;if(u<0||v<0||u>=n-1.01f||v>=n-1.01f)continue;
    F*o=B+((size_t)y*W+x)*3;F e=min(min(u,v),min(n-1-u,n-1-v))/n;if(crop){F k=ss(.012f,edge,e);const F*q=crop+((size_t)(y-cy0)*cw+x-cx0)*3;for(int m=0;m<3;m++)o[m]+=(q[m]-o[m])*k;}
    int i=(int)u,j=(int)v;F fu=u-i,fv=v-j;
    if(ring){F hl=1/sqrtf(dx*dx+dz*dz+1e-9f),fl_=z*sqrtf(dx*dx+dy*dy+dz*dz)/c->f/max(-dy/sqrtf(dx*dx+dy*dy+dz*dz),.03f),st=max(1.2f,.5f*fl_*ic);F sx=dx*hl*st,sz=dz*hl*st;auto at=[&](F a,F b){a=cl(a,0,n-1.01f);b=cl(b,0,n-1.01f);int p=(int)a,q=(int)b;F f=a-p,g=b-q;const F*r=ring+(size_t)q*n+p;return (r[0]*(1-f)+r[1]*f)*(1-g)+(r[n]*(1-f)+r[n+1]*f)*g;};
      // the side of a ring that leans towards the eye mirrors higher, darker sky, the other one the rose light over the horizon
      F s=(at(u+sx,v+sz)-at(u-sx,v-sz))/(2*st)*ic*ss(.012f,edge,e);F t=s*prm[9];t=t/(1+fabsf(t));if(t>0)for(int m=0;m<3;m++)o[m]+=sky[m+3]*t;else for(int m=0;m<3;m++)o[m]*=1+.42f*t;}
    const F*q=D+((size_t)j*n+i)*4,*r=q+n*4;F d=(q[0]*(1-fu)+q[4]*fu)*(1-fv)+(r[0]*(1-fu)+r[4]*fu)*fv;if(d>=reach*.98f)continue;F cl_=max(max(q[1],q[5]),max(r[1],r[5]))/.0026f;if(cl_<=0)continue;cl_=min(cl_,1.f);
    F nx=(q[2]*(1-fu)+q[6]*fu)*(1-fv)+(r[2]*(1-fu)+r[6]*fu)*fv,nz=(q[3]*(1-fu)+q[7]*fu)*(1-fv)+(r[3]*(1-fu)+r[7]*fu)*fv;F ln=1/sqrtf(nx*nx+nz*nz+1e-8f);nx*=ln;nz*=ln;
    F dl=sqrtf(dx*dx+dy*dy+dz*dz),t=z*dl,fp=z/c->f,cs=-dy/dl,fl=fp/max(cs,.02f);F hl=1/sqrtf(dx*dx+dz*dz+1e-9f),vx=dx*hl,vz=dz*hl;F al=nx*vx+nz*vz;al*=al;F co=prm[6]>0?min(prm[6]*fabsf(1/z-1/prm[5]),prm[7]):0.f;F k2=.11f+.25f*co*co;F s2=(al*fl*fl+(1-al)*fp*fp)*k2;
    F out=ss(reach*.98f,reach*.55f,d);
    // the soft shade and the dark seam
    F s1=sqrtf(soft*soft+s2),s3=sqrtf(.0045f*.0045f+s2);F sh=shade*(soft/s1)*expf(-d/s1)*out+seam*powf(.0045f/s3,.62f)*expf(-(d*d)/(s3*s3));sh=cl(sh*cl_,0,.92f);for(int m=0;m<3;m++)o[m]*=1-sh;
    // the climbing water is a small round edge: somewhere on it every lantern is seen, as a thin line
    F w2=wide*wide+s2,am=powf(wide*wide/w2,.40f)*expf(-.5f*(d-wide*1.7f)*(d-wide*1.7f)/w2)*line*cl_;if(cl_<.6f){F k=ss(.6f,.2f,cl_);am*=1-k+k*(.18f+.82f*ss(.38f,.72f,.6f*vn(X*47+5,Z*47)+.4f*vn(X*131+2,Z*131+4)));}if(am<.004f)continue;                      // round thin toes the line comes and goes
    F br=ss(.12f,.80f,.62f*vn(X*21+7,Z*21)+.38f*vn(X*63+3,Z*63+9));br=.16f+1.05f*br;F g[3]={sky[0]*br,sky[1]*br,sky[2]*br};F ex=-dx/dl,ey=-dy/dl,ez=-dz/dl;
    for(int k=0;k<nl;k++){const F*l=L+k*6;F lx=l[0]-X,ly=l[1],lz=l[2]-Z;F D2=lx*lx+ly*ly+lz*lz,iD=1/sqrtf(D2);F hx=lx*iD+ex,hy=ly*iD+ey,hz=lz*iD+ez;F hh=sqrtf(hx*hx+hz*hz);F tl=hh/max(hy,.02f);F az=(hx*nx+hz*nz)/max(hh,1e-5f);F w=expf((az-1)*11.f)*ss(3.2f,1.2f,tl)*ss(-.02f,.10f,tl)*iD;w*=.25f+.75f*br;g[0]+=l[3]*w;g[1]+=l[4]*w;g[2]+=l[5]*w;}
    for(int m=0;m<3;m++)o[m]+=g[m]/(1+g[m]*.42f)*am;}}
}
