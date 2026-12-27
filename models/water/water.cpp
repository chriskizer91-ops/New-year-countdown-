// the sculptor for water: shapes grown together out of a sheet, threads and drops, cut into fine triangles; rings that run by the real law of water; light gathered by ripples; salt crystals
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
using namespace std;
typedef float F;
static inline F cl(F x,F a,F b){return x<a?a:x>b?b:x;}
static inline F ss(F a,F b,F x){F t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline F smin(F a,F b,F k){F h=max(k-fabsf(a-b),0.f)/k;return min(a,b)-h*h*k*.25f;}
// one shape.  sheet: nt angles x ns points of r y halfwidth.  cones: 8 numbers (a b ra rb), group number gi.  hr: height of the water over the radius
struct Shape{const F*sh;int nt,ns;F sr0,sr1,sy0,sy1;const F*co;const int*gi;int nc;const F*hr;int nr;F dr;F ks,kw;F water;};
static const int N3=729;
struct Pts{F x[N3],y[N3],z[N3],d[N3],w[N3];int n;};
static void eval(const Shape&S,Pts&p,const vector<int>&pick,bool sheet,int j0=0,int j1=9999,bool solid=false){int n=p.n;F*__restrict D=p.d;F g[N3];for(int i=0;i<n;i++)D[i]=1e3f;
  if(sheet)for(int i=0;i<n;i++){F x=p.x[i],z=p.z[i],y=p.y[i];F r=sqrtf(x*x+z*z),a=atan2f(z,x)*(.15915494f*S.nt);a-=floorf(a/S.nt)*S.nt;int i0=(int)a;F f=a-i0;i0%=S.nt;int i1=(i0+1)%S.nt;const F*A=S.sh+(size_t)i0*S.ns*3,*B=S.sh+(size_t)i1*S.ns*3;F q[3][96];int m=S.ns;j1=min(j1,m-1);for(int j=j0;j<=j1;j++){q[0][j]=A[j]+(B[j]-A[j])*f;q[1][j]=A[m+j]+(B[m+j]-A[m+j])*f;q[2][j]=A[2*m+j]+(B[2*m+j]-A[2*m+j])*f;}
      F best=1e3f;for(int j=j0;j<j1;j++){F ax=q[0][j],ay=q[1][j],bx=q[0][j+1]-ax,by=q[1][j+1]-ay,px=r-ax,py=y-ay;F t=(px*bx+py*by)/(bx*bx+by*by+1e-12f);t=t<0?0:t>1?1:t;F u=px-bx*t,v=py-by*t;F d=sqrtf(u*u+v*v)-(q[2][j]+(q[2][j+1]-q[2][j])*t);best=d<best?d:best;}D[i]=best;}
  int cur=-1;for(size_t c=0;c<=pick.size();c++){int k=c<pick.size()?pick[c]:-1;int gr=k>=0?S.gi[k]:-2;if(gr!=cur){if(cur>=0)for(int i=0;i<n;i++)D[i]=smin(D[i],g[i],S.ks);cur=gr;if(k<0)break;for(int i=0;i<n;i++)g[i]=1e3f;}
    const F*q=S.co+k*8;F ax=q[0],ay=q[1],az=q[2],bx=q[3]-ax,by=q[4]-ay,bz=q[5]-az,ra=q[6],rb=q[7]-ra,il=1/(bx*bx+by*by+bz*bz+1e-12f);for(int i=0;i<n;i++){F px=p.x[i]-ax,py=p.y[i]-ay,pz=p.z[i]-az;F t=(px*bx+py*by+pz*bz)*il;t=t<0?0:t>1?1:t;F u=px-bx*t,v=py-by*t,w=pz-bz*t;F d=sqrtf(u*u+v*v+w*w)-(ra+rb*t);g[i]=d<g[i]?d:g[i];}}
  if(solid)memcpy(p.w,D,n*4);
  if(S.water>0)for(int i=0;i<n;i++){F r=sqrtf(p.x[i]*p.x[i]+p.z[i]*p.z[i])/S.dr;int j=min((int)r,S.nr-2);F f=min(r-j,1.f);F h=S.hr[j]+(S.hr[j+1]-S.hr[j])*f,sl=(S.hr[j+1]-S.hr[j])/S.dr;F w=(p.y[i]-h)/sqrtf(1+sl*sl);D[i]=smin(D[i],w,S.kw);}}
static void near_(const Shape&S,F x,F y,F z,F R,vector<int>&o,bool&sheet){o.clear();for(int k=0;k<S.nc;k++){const F*q=S.co+k*8;F bx=q[3]-q[0],by=q[4]-q[1],bz=q[5]-q[2],px=x-q[0],py=y-q[1],pz=z-q[2];F t=cl((px*bx+py*by+pz*bz)/(bx*bx+by*by+bz*bz+1e-12f),0,1);F u=px-bx*t,v=py-by*t,w=pz-bz*t;if(sqrtf(u*u+v*v+w*w)-max(q[6],q[7])<R)o.push_back(k);}
  F r=sqrtf(x*x+z*z);sheet=S.nt>0&&r>S.sr0-R&&r<S.sr1+R&&y>S.sy0-R&&y<S.sy1+R;}
extern "C"{
// gives the number of points; V 14 floats a point, I triangles.  returns -1 when there is no room
int sculpt(const F*sh,int nt,int ns,const F*sb,const F*co,const int*gi,int nc,const F*hr,int nr,F dr,F ks,F kw,F water,const F*lo,const F*hi,F cell,F see0,F see1,F*V,int maxv,uint32_t*I,int maxi,int*ni){
  Shape S{sh,nt,ns,sb[0],sb[1],sb[2],sb[3],co,gi,nc,hr,nr,dr,ks,kw,water};const int B=8;F bs=B*cell;int bx=(int)ceilf((hi[0]-lo[0])/bs)+1,by=(int)ceilf((hi[1]-lo[1])/bs)+1,bz=(int)ceilf((hi[2]-lo[2])/bs)+1;vector<int>map_((size_t)bx*by*bz,-1);
  struct Bl{int i,j,k;vector<int>pick;bool sheet;int j0,j1;};vector<Bl>L;F hd=bs*.87f;vector<int>pk;bool st;
  static thread_local Pts q;
  for(int k=0;k<bz;k++)for(int j=0;j<by;j++)for(int i=0;i<bx;i++){F x=lo[0]+(i+.5f)*bs,y=lo[1]+(j+.5f)*bs,z=lo[2]+(k+.5f)*bs;near_(S,x,y,z,hd+ks*2+see1,pk,st);if(pk.empty()&&!st)continue;q.n=1;q.x[0]=x;q.y[0]=y;q.z[0]=z;eval(S,q,pk,st);if(fabsf(q.d[0])>hd*1.35f)continue;map_[((size_t)k*by+j)*bx+i]=L.size();int j0=0,j1=9999;if(st){j0=9999;j1=-1;F r=sqrtf(x*x+z*z),an=atan2f(z,x)*(.15915494f*S.nt);an-=floorf(an/S.nt)*S.nt;F R=hd+ks*2+see1+.0015f;int da=min((int)(R/max(r,.004f)*.159f*S.nt)+1,S.nt/2);for(int w=-da;w<=da;w+=max(1,da/3)){int c=(((int)an+w)%S.nt+S.nt)%S.nt;const F*A=S.sh+(size_t)c*S.ns*3;for(int e=0;e<S.ns-1;e++){F ax=A[e],ay=A[S.ns+e],bx=A[e+1]-ax,by=A[S.ns+e+1]-ay,px=r-ax,py=y-ay;F t=cl((px*bx+py*by)/(bx*bx+by*by+1e-12f),0,1);if(hypotf(px-bx*t,py-by*t)<R){j0=min(j0,e);j1=max(j1,e+1);}}}if(j1<0){st=false;if(pk.empty())continue;}else{j0=max(0,j0-1);j1=j1+1;}}
    L.push_back({i,j,k,pk,st,j0,j1});}
  vector<F>G(L.size()*N3);vector<int>id(L.size()*512,-1);int nv=0;*ni=0;
  for(size_t b=0;b<L.size();b++){Bl&l=L[b];q.n=N3;F x0=lo[0]+l.i*bs,y0=lo[1]+l.j*bs,z0=lo[2]+l.k*bs;int n=0;for(int k=0;k<9;k++)for(int j=0;j<9;j++)for(int i=0;i<9;i++,n++){q.x[n]=x0+i*cell;q.y[n]=y0+j*cell;q.z[n]=z0+k*cell;}eval(S,q,l.pick,l.sheet,l.j0,l.j1);memcpy(&G[b*N3],q.d,N3*4);const F*g=&G[b*N3];
    int first=nv;for(int k=0;k<8;k++)for(int j=0;j<8;j++)for(int i=0;i<8;i++){int o=(k*9+j)*9+i;static const int of[8]={0,1,9,10,81,82,90,91};int m=0;for(int c=0;c<8;c++)if(g[o+of[c]]<0)m|=1<<c;if(m==0||m==255)continue;
      F sx=0,sy=0,sz=0;int cn=0;static const int ed[12][2]={{0,1},{2,3},{4,5},{6,7},{0,2},{1,3},{4,6},{5,7},{0,4},{1,5},{2,6},{3,7}};for(int e=0;e<12;e++){int a=ed[e][0],c=ed[e][1];if(((m>>a)&1)==((m>>c)&1))continue;F ga=g[o+of[a]],gc=g[o+of[c]],t=ga/(ga-gc);F ax=a&1,ay=(a>>1)&1,az=(a>>2)&1;sx+=ax+((c&1)-ax)*t;sy+=ay+(((c>>1)&1)-ay)*t;sz+=az+(((c>>2)&1)-az)*t;cn++;}
      if(nv>=maxv)return -1;id[b*512+(k*8+j)*8+i]=nv;F*v=V+(size_t)nv*14;v[0]=x0+(i+sx/cn)*cell;v[1]=y0+(j+sy/cn)*cell;v[2]=z0+(k+sz/cn)*cell;nv++;}
    // on to the true surface, and its true direction
    for(int pass=0;pass<3;pass++)for(int a=first;a<nv;a+=180){int m=min(180,nv-a);const F e=cell*.35f;static const F T[4][3]={{1,-1,-1},{-1,-1,1},{-1,1,-1},{1,1,1}};q.n=m*4;for(int i=0;i<m;i++)for(int c=0;c<4;c++){const F*v=V+(size_t)(a+i)*14;q.x[c*m+i]=v[0]+T[c][0]*e;q.y[c*m+i]=v[1]+T[c][1]*e;q.z[c*m+i]=v[2]+T[c][2]*e;}eval(S,q,l.pick,l.sheet,l.j0,l.j1,true);
      for(int i=0;i<m;i++){F*v=V+(size_t)(a+i)*14;F nx=0,ny=0,nz=0,d=0,w=0;for(int c=0;c<4;c++){F u=q.d[c*m+i];nx+=T[c][0]*u;ny+=T[c][1]*u;nz+=T[c][2]*u;d+=u*.25f;w+=q.w[c*m+i]*.25f;}F ll=sqrtf(nx*nx+ny*ny+nz*nz)+1e-20f;nx/=ll;ny/=ll;nz/=ll;if(pass<2){d=cl(d/max(ll/(4*e),.4f),-cell*.7f,cell*.7f);v[0]-=nx*d;v[1]-=ny*d;v[2]-=nz*d;}v[3]=nx;v[4]=ny;v[5]=nz;v[6]=v[7]=v[8]=1;v[9]=0;v[10]=water>0?1-ss(see0,see1,w):1;v[11]=v[12]=v[13]=0;}}}
  auto at=[&](int b,int i,int j,int k)->int{const Bl&l=L[b];int bi=l.i,bj=l.j,bk=l.k;if(i<0){i+=8;bi--;}if(j<0){j+=8;bj--;}if(k<0){k+=8;bk--;}if(bi<0||bj<0||bk<0)return -1;int c=map_[((size_t)bk*by+bj)*bx+bi];return c<0?-1:id[(size_t)c*512+(k*8+j)*8+i];};
  for(size_t b=0;b<L.size();b++){const F*g=&G[b*N3];for(int k=0;k<8;k++)for(int j=0;j<8;j++)for(int i=0;i<8;i++){int o=(k*9+j)*9+i;bool s=g[o]<0;for(int ax=0;ax<3;ax++){bool s2=g[o+(ax==0?1:ax==1?9:81)]<0;if(s==s2)continue;int c[4];if(ax==0){c[0]=at(b,i,j-1,k-1);c[1]=at(b,i,j,k-1);c[2]=at(b,i,j,k);c[3]=at(b,i,j-1,k);}else if(ax==1){c[0]=at(b,i-1,j,k-1);c[1]=at(b,i-1,j,k);c[2]=at(b,i,j,k);c[3]=at(b,i,j,k-1);}else{c[0]=at(b,i-1,j-1,k);c[1]=at(b,i,j-1,k);c[2]=at(b,i,j,k);c[3]=at(b,i-1,j,k);}
        if(c[0]<0||c[1]<0||c[2]<0||c[3]<0)continue;F al=0;for(int e=0;e<4;e++)al=max(al,V[(size_t)c[e]*14+10]);if(al<=0)continue;if(*ni+6>maxi)return -1;uint32_t*t=I+*ni;if(!s)swap(c[1],c[3]);
        t[0]=c[0];t[1]=c[1];t[2]=c[2];t[3]=c[0];t[4]=c[2];t[5]=c[3];*ni+=6;}}}
  return nv;}
// rings: each event has its own table of heights over the radius
void rings(F*h,int n,F x0,F z0,F size,const F*ev,int ne,const F*tab,int nr,F dr){F c=size/n;for(int e=0;e<ne;e++){const F*q=ev+e*4,*T=tab+(size_t)e*nr;F R=min(q[2],(nr-2)*dr);int a=max(0,(int)((q[0]-R-x0)/c)),b=min(n,(int)((q[0]+R-x0)/c)+2),d=max(0,(int)((q[1]-R-z0)/c)),f=min(n,(int)((q[1]+R-z0)/c)+2);F id=1/dr,am=q[3];
    for(int y=d;y<f;y++){F dz=z0+(y+.5f)*c-q[1];F*o=h+(size_t)y*n;for(int x=a;x<b;x++){F dx=x0+(x+.5f)*c-q[0];F r=sqrtf(dx*dx+dz*dz);F w=r*id;int j=(int)w;j=j<nr-2?j:nr-2;F g=w-j;g=g<1?g:1;F ed=(R-r)/(.12f*R);ed=ed<0?0:ed>1?1:ed;o[x]+=am*ed*(T[j]+(T[j+1]-T[j])*g);}}}}
// where the ripples send the light on the salt: every little piece of water carries its share there.  out: 2 floats (light, shade)
void net(const F*h,int n,F cell,F k,F lx,F lz,const F*fl,int st,F*out){vector<F>a((size_t)n*n,0.f),b((size_t)n*n);F ic=1/cell;
  for(int y=1;y<n-1;y++)for(int x=1;x<n-1;x++){const F*p=h+(size_t)y*n+x;for(int s=0;s<2;s++){F o=s?.25f:-.25f;F gx=(p[1]-p[-1])*.5f*ic+(p[1]+p[-1]-2*p[0])*o*ic,gz=(p[n]-p[-n])*.5f*ic+(p[n]+p[-n]-2*p[0])*o*ic;F X=x+o-(gx*k)*ic,Y=y-o-(gz*k)*ic;int i=(int)floorf(X),j=(int)floorf(Y);if(i<0||j<0||i>=n-1||j>=n-1)continue;F u=X-i,v=Y-j;F*q=&a[(size_t)j*n+i];q[0]+=.5f*(1-u)*(1-v);q[1]+=.5f*u*(1-v);q[n]+=.5f*(1-u)*v;q[n+1]+=.5f*u*v;}}
  for(int r=0;r<4;r++){for(int y=1;y<n-1;y++)for(int x=1;x<n-1;x++){const F*p=&a[(size_t)y*n+x];b[(size_t)y*n+x]=.25f*p[0]+.125f*(p[1]+p[-1]+p[n]+p[-n])+.0625f*(p[n+1]+p[n-1]+p[1-n]+p[-1-n]);}for(int i=0;i<n;i++)b[i]=b[(size_t)(n-1)*n+i]=b[(size_t)i*n]=b[(size_t)i*n+n-1]=1;swap(a,b);}
  for(size_t i=0;i<(size_t)n*n;i++)out[i*2]=min(a[i],5.f);}
static inline uint32_t hs(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
struct Rg{uint32_t s;F u(){s=hs(s+0x9e3779b9u);return (s&0xffffff)*(1.f/16777216.f);}F g(){return sqrtf(-2*logf(u()+1e-7f))*cosf(6.2831853f*u());}};
static F bspl(const F*T,int n,int st,F u,F v){F x=u*n-.5f,y=v*n-.5f;int i=(int)floorf(x),j=(int)floorf(y);F a=x-i,b=y-j;auto W=[](F t,F*w){F s=1-t;w[0]=s*s*s/6;w[1]=(3*t*t*t-6*t*t+4)/6;w[2]=(3*s*s*s-6*s*s+4)/6;w[3]=t*t*t/6;};F p[4],q[4];W(a,p);W(b,q);F o=0;for(int e=0;e<4;e++){int yy=((j-1+e)%n+n)%n;for(int f=0;f<4;f++){int xx=((i-1+f)%n+n)%n;o+=T[((size_t)yy*n+xx)*st]*p[f]*q[e];}}return o;}
static F vn(F x,F y,uint32_t s){F ix=floorf(x),iy=floorf(y),a=x-ix,b=y-iy;a=a*a*(3-2*a);b=b*b*(3-2*b);auto H=[&](int i,int j){return (hs((uint32_t)i*73856093u^(uint32_t)j*19349663u^s)&0xffffff)*(1.f/16777216.f);};int i=(int)ix,j=(int)iy;return (H(i,j)*(1-a)+H(i+1,j)*a)*(1-b)+(H(i,j+1)*(1-a)+H(i+1,j+1)*a)*b;}
// the salt under the water: plates and ridges of the old ground (mh: height, al: colour, both 20 m), and on them every crystal by itself.  f: height slope slope colour
void ground(F*f,int n,F x0,F z0,F size,const F*mh,int mn,const F*al,F depth,F ridge,F crystals,F big,int seed){F c=size/n;vector<F>h((size_t)n*n),co((size_t)n*n),rd((size_t)n*n);
  for(int y=0;y<n;y++)for(int x=0;x<n;x++){F X=x0+(x+.5f)*c,Z=z0+(y+.5f)*c;F wx=X+.006f*(vn(X*55,Z*55,1)-.5f)+.0022f*(vn(X*190,Z*190,2)-.5f),wz=Z+.006f*(vn(X*55,Z*55,3)-.5f)+.0022f*(vn(X*190,Z*190,4)-.5f);F m=bspl(mh,mn,1,wx/20,wz/20);size_t k=(size_t)y*n+x;rd[k]=ss(.18f,.75f,m);F q=vn(X*38,Z*38,5)*.5f+vn(X*90,Z*90,6)*.3f+vn(X*230,Z*230,7)*.2f;h[k]=-depth+ridge*m*(.75f+.5f*q)+.0011f*(q-.5f)+.00035f*(vn(X*700,Z*700,8)-.5f)+.0002f*(vn(X*1500,Z*1500,9)-.5f);co[k]=bspl(al,mn,4,X/20,Z/20)*(.90f+.2f*q);}
  Rg R{(uint32_t)seed*7919u+13};int m=(int)(crystals*size*size);vector<F>base=h;
  for(int i=0;i<m;i++){F px=R.u()*size,pz=R.u()*size;int cx=min((int)(px/c),n-1),cz=min((int)(pz/c),n-1);size_t k=(size_t)cz*n+cx;F r=rd[k];F cloud=vn((x0+px)*9,(z0+pz)*9,11)*.6f+vn((x0+px)*31,(z0+pz)*31,12)*.4f;F lv=.30f+.70f*max(r,ss(.42f,.75f,cloud)*.9f);if(R.u()>lv)continue;F u=R.u();F s=big*(.13f+.22f*u*u+.65f*powf(R.u(),12.f)*(.35f+.65f*r))*(.50f+.50f*max(r,.55f*ss(.5f,.8f,cloud)));
    F ti=(.10f+.55f*r)*R.g(),tj=(.10f+.55f*r)*R.g(),ro=R.u()*6.2831853f;F sa=sinf(ti),ca=cosf(ti),sb=sinf(tj),cb=cosf(tj),sc=sinf(ro),cc=cosf(ro);F M[3][3]={{cb*cc,sb,-cb*sc},{-sb*cc*ca+sa*sc,ca*cb,sb*sc*ca+sa*cc},{sb*cc*sa+ca*sc,-sa*cb,-sb*sc*sa+ca*cc}};F ha=s*(.6f+.4f*R.u()),hb=s*(.55f+.45f*R.u()),hc=s*(.6f+.4f*R.u());F S3[3]={ha,hb,hc};F cy=base[k]+hb*(-.62f+.95f*R.u()*(.45f+.55f*r));F br=.90f+.35f*R.u()*R.u();
    F ex=ha+hb+hc;int e=(int)(ex/c)+1;for(int y=max(0,cz-e);y<=min(n-1,cz+e);y++)for(int x=max(0,cx-e);x<=min(n-1,cx+e);x++){F dx=(x+.5f)*c-px,dz=(y+.5f)*c-pz;F top=1e9f,bot=-1e9f;for(int a=0;a<3;a++){F ny=M[a][1],q=M[a][0]*dx+M[a][2]*dz;if(fabsf(ny)<1e-4f){if(fabsf(q)>S3[a]){top=-1e9f;}continue;}F u1=(S3[a]-q)/ny,u2=(-S3[a]-q)/ny;top=min(top,max(u1,u2));bot=max(bot,min(u1,u2));}if(top<bot)continue;F H=cy+top;size_t g=(size_t)y*n+x;if(H>h[g]){h[g]=H;co[g]=base[g]!=h[g]?bspl(al,mn,4,(x0+px)/20,(z0+pz)/20)*br:co[g];}}}
  for(int y=0;y<n;y++)for(int x=0;x<n;x++){size_t k=(size_t)y*n+x;size_t a=(size_t)y*n+max(x-1,0),b=(size_t)y*n+min(x+1,n-1),d=(size_t)max(y-1,0)*n+x,e=(size_t)min(y+1,n-1)*n+x;F*o=f+k*4;o[0]=h[k];o[1]=(h[b]-h[a])/(2*c);o[2]=(h[e]-h[d])/(2*c);int w=max(2,(int)(.0022f/c));F av=0;for(int q=0;q<8;q++){static const int ox[8]={1,-1,0,0,1,1,-1,-1},oy[8]={0,0,1,-1,1,-1,1,-1};av+=h[(size_t)min(max(y+oy[q]*w,0),n-1)*n+min(max(x+ox[q]*w,0),n-1)];}F cav=cl(1+(h[k]-av/8)/.0022f*.34f,.55f,1.2f);o[3]=min(co[k]*cav,1.05f);}}
}
