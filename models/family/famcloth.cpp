// a coat hung on a pose.   no memory, no chance: the same pose always gives the same cloth, and a slightly different pose a slightly different one
#include <cmath>
#include <algorithm>
#include <cstring>
#include <vector>
using namespace std;typedef float f;
struct V{f x,y,z;};static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}static inline V operator*(V a,f k){return{a.x*k,a.y*k,a.z*k};}static inline f dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}static inline f len(V a){return sqrtf(dot(a,a)+1e-16f);}
static inline f soft(f d,f e){return d>6*e?d:d<-6*e?0.f:e*log1pf(expf(d/e));}                    // max(d,0) with a round corner
extern "C"{
// x places (come in as the bones put them), g the same, nn which way cloth looks there, ow for each cap the way out of it (what is deep inside a leg goes that way), fr how free, hg how much it falls; e pairs, l their length, kd 0 a thread 1 across a bend, gv how firmly it pulls, ps how firmly it pushes: hardly at all, for cloth that pushes back buckles, and buckling jumps; cap rows a3 b3 ra rb; ground; seat: height and how far ahead it ends; sc size of the person
void hang(int n,V*x,const V*g,const V*nn,const V*ow,const f*fr,const f*hg,int ne,const int*e,const f*l,const int*kd,const f*gv,const f*ps,int nc,const f*cap,f ground,f seat,f edge,f sc,int it){
  for(int k=0;k<it;k++){f late=k>it*2/3?.12f:1.f;
    for(int i=0;i<n;i++){x[i].y-=.0022f*sc*hg[i]*late;f a=.30f*(1-fr[i])+.004f;x[i]=x[i]+(g[i]-x[i])*a;}
    for(int s=0;s<2;s++)for(int i=0;i<ne;i++){int a=e[i*2],b=e[i*2+1];V d=x[b]-x[a];f L=len(d),r=l[i],c=L>r?gv[i]:ps[i];f q=c*(L-r)/L;x[a]=x[a]+d*q;x[b]=x[b]-d*q;}
    for(int i=0;i<n;i++){f h=hg[i];
      if(h>.01f){f m=min(1.f,h*2.5f);for(int c=0;c<nc;c++){const f*q=cap+c*8;V A{q[0],q[1],q[2]},B{q[3],q[4],q[5]},v=B-A,p=x[i]-A;f t=min(1.f,max(0.f,dot(p,v)/(dot(v,v)+1e-9f)));V d=p-v*t;f L=len(d),R=q[6]+(q[7]-q[6])*t;f u=soft(R-L,.010f*sc);if(u>1e-5f){f in=1-L/R;in=in<.12f?0:min(1.f,(in-.12f)/.5f);V o=ow[c*n+i];if(dot(o,o)<1e-10f)o=nn[i];o=o-v*(dot(o,v)/(dot(v,v)+1e-9f));d=d*((1-in)/L)+o*(in/(len(o)+1e-3f));x[i]=x[i]+d*(u*m/(len(d)+1e-3f)*(in>0?.6f+.4f*(1-in):1.f));f h2=min(1.f,u/(.010f*sc))*.18f*m;x[i]=x[i]+(g[i]-x[i])*h2;}}              // what lies on a leg stays where it lies
        
        if(seat>-5){f fl=seat-4.f*max(x[i].z-edge,0.f);f u=soft(fl-x[i].y,.004f*sc);x[i].y+=u*m;}}
      f u=soft(ground-x[i].y,.003f*sc);x[i].y+=u;}}}
static void polar(f*R,const f*A){
    for(int k=0;k<40;k++){V o{0,0,0};f d=0;for(int c=0;c<3;c++){V r{R[c],R[3+c],R[6+c]},s{A[c],A[3+c],A[6+c]};o=o+cross(r,s);d+=dot(r,s);}o=o*(1/(fabsf(d)+1e-9f));f an=len(o);if(an<1e-5f)break;V ax=o*(1/an);f C=cosf(an),S=sinf(an),T=1-C;f M[9]={C+ax.x*ax.x*T,ax.x*ax.y*T-ax.z*S,ax.x*ax.z*T+ax.y*S,ax.y*ax.x*T+ax.z*S,C+ax.y*ax.y*T,ax.y*ax.z*T-ax.x*S,ax.z*ax.x*T-ax.y*S,ax.z*ax.y*T+ax.x*S,C+ax.z*ax.z*T},B[9];for(int r=0;r<3;r++)for(int c=0;c<3;c++)B[r*3+c]=M[r*3]*R[c]+M[r*3+1]*R[3+c]+M[r*3+2]*R[6+c];memcpy(R,B,36);}}
// how every corner of the net has turned: the turn that suits its neighbours best, sought from the one the bones gave it
void turns(int n,const V*X,const V*x,const V*N,int nt,const int*I,const int*st,const int*nb,f*Q){
  vector<f>z(n*9);f*Z=z.data();
  vector<V>m(n,V{0,0,0});vector<V>m0(n,V{0,0,0});for(int t=0;t<nt;t++){int a=I[t*3],b=I[t*3+1],c=I[t*3+2];V u=cross(x[b]-x[a],x[c]-x[a]),v=cross(X[b]-X[a],X[c]-X[a]);for(int k=0;k<3;k++){int j=I[t*3+k];m[j]=m[j]+u;m0[j]=m0[j]+v;}}
  for(int i=0;i<n;i++){f A[9]={0};f s2=0;for(int k=st[i];k<st[i+1];k++){V a=X[nb[k]]-X[i],b=x[nb[k]]-x[i];const f*p=&a.x,*q=&b.x;s2+=dot(a,a);for(int r=0;r<3;r++)for(int c=0;c<3;c++)A[r*3+c]+=q[r]*p[c];}
    f l0=len(m0[i])+1e-12f,l1=len(m[i])+1e-12f;V a=m0[i]*(1/l0),b=m[i]*(1/l1);f w=s2*.6f*std::min(1.f,l1/(.5f*l0));{const f*p=&a.x,*q=&b.x;for(int r=0;r<3;r++)for(int c=0;c<3;c++)A[r*3+c]+=w*q[r]*p[c];}
    f*R=Q+i*9;for(int k=0;k<9;k++)A[k]+=.30f*s2*R[k];                                            // where cloth is crumpled its own turn means little: then the bones have a say, so that nothing flips
    memcpy(Z+i*9,R,36);polar(R,A);}
  // and what one alone turns to is evened with its neighbours, so that none flips by itself
  for(int p=0;p<2;p++){vector<f>O(Q,Q+n*9);for(int i=0;i<n;i++){f A[9];for(int c=0;c<9;c++)A[c]=O[i*9+c]*1.5f+.5f*Z[i*9+c];for(int k=st[i];k<st[i+1];k++)for(int c=0;c<9;c++)A[c]+=O[nb[k]*9+c];polar(Q+i*9,A);}}}
}
