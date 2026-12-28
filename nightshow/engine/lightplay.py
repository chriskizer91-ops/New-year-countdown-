"""LIVING LIGHT on, under and over the mirror.     from runner import *;from more import *;from lightplay import *        examples/lightplay_look.py shows every piece, look/21 to look/27 are its pictures
   every piece is a plain function of the film's own second T: any picture can be drawn alone.  a piece gives a small moment; lay them into one with lay():
       return lay(dict(cam=...,focus=...),ribbon(T,NOTES),breath(T,[41.2],eye=EYE),caustic(T))          lay is together() of more.py that also keeps brushes, waves and hooks
       if the act has moving water of its own:   W=Drive(poke);   @act(a,b,((x0,z0,side,dots,speed),W));   lay(...,over=W)
   ribbon(T,notes,...)      a line of light drawn through the air by a small bright point; through every note on its second
   swarm(T,n,way=,stops=)   200 to 3000 small lights that fly like starlings, gather slowly into shapes and pour on      figure('star',n,...) gives such shapes
   caustic(T,lamps=None)    the moving golden net that lanterns throw through rippled water on the salt
   breath(T,times,eye)      one line of ripples from the horizon over the whole lake to us
   bloom(T,times,kind=...)  lights on the mirror that open petal by petal: 'lotus' 'rose' 'sunflower' 'star' 'rings'
   L=paper(at,size,...);L(T,eye)      a paper lantern so close that one sees its fibres: lies folded on the water, takes in a light, rises
   dropstar(T,at,r)         a small star inside a drop of water that carries the whole Milky Way upside down
   colours: GOLD EMBER ROSE VIOLET ICE GREEN, or your own (r,g,b)"""
import hashlib
from kit import *
from more import together,soft_,unit,_CA,_CR,_CY,_CN,_prof
from scipy.interpolate import PchipInterpolator
import scipy.fft as sf
F32=np.float32;A32=lambda a:np.ascontiguousarray(np.asarray(a,F32))
GOLD,EMBER,ROSE,VIOLET,ICE,GREEN=V(1.,.62,.24),V(1.,.36,.08),V(1.,.30,.42),V(.52,.34,1.),V(.62,.84,1.28),V(.75,1.,.22)
# ================================================================ a little C++ for the net of light (made once, kept in build/)
CPP=r'''
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstring>
using namespace std;typedef float F;
struct Cam{F px,py,pz,rx,ry,rz,ux,uy,uz,fx,fy,fz,f,cx,cy;};
static inline F cl(F x,F a,F b){return x<a?a:x>b?b:x;}
extern "C"{
// a square of light (repeats) falls through waves: where its corners land (dx dz in cells), how bright each piece still is.  out m*m, 1 on average
void lp_net(const F*dx,const F*dz,int n,F*o,int m){memset(o,0,sizeof(F)*m*m);F k=(F)m/n;auto put=[&](F x,F y,F e){x-=.5f;y-=.5f;int i=(int)floorf(x),j=(int)floorf(y);F a=x-i,b=y-j;int i0=((i%m)+m)%m,i1=(i0+1)%m,j0=((j%m)+m)%m,j1=(j0+1)%m;o[j0*m+i0]+=e*(1-a)*(1-b);o[j0*m+i1]+=e*a*(1-b);o[j1*m+i0]+=e*(1-a)*b;o[j1*m+i1]+=e*a*b;};
  for(int y=0;y<n;y++)for(int x=0;x<n;x++){int x1=(x+1)%n,y1=(y+1)%n;F X[4]={x+dx[y*n+x],x+1+dx[y*n+x1],x+dx[y1*n+x],x+1+dx[y1*n+x1]},Y[4]={y+dz[y*n+x],y+dz[y*n+x1],y+1+dz[y1*n+x],y+1+dz[y1*n+x1]};
    for(int t=0;t<2;t++){int a=t?1:0,b=t?3:1,c=2;F ax=X[a]*k,ay=Y[a]*k,bx=X[b]*k,by=Y[b]*k,cx=X[c]*k,cy=Y[c]*k;F E=.5f*k*k,ar=fabsf((bx-ax)*(cy-ay)-(by-ay)*(cx-ax))*.5f;
      F x0=min(ax,min(bx,cx)),x2=max(ax,max(bx,cx)),y0=min(ay,min(by,cy)),y2=max(ay,max(by,cy));
      int s=(int)cl(ceilf(max(x2-x0,y2-y0)*1.25f),1,9);if(ar<.02f&&s>3)s=3;F e=E/(s*s);                       // the piece is laid down as s*s small grains, evenly
      for(int i=0;i<s;i++)for(int j=0;j<s;j++){F u=(i+.5f)/s,v=(j+.5f)/s;if(u+v>1){u=1-u;v=1-v;}F w=1-u-v;put(ax*w+bx*u+cx*v,ay*w+by*u+cy*v,e);}}}}
void lp_half(const F*s,int m,F*o){int h=m/2;for(int y=0;y<h;y++)for(int x=0;x<h;x++)o[y*h+x]=.25f*(s[2*y*m+2*x]+s[2*y*m+2*x+1]+s[(2*y+1)*m+2*x]+s[(2*y+1)*m+2*x+1]);}
static inline F rep(const F*T,int n,F u,F v){u=(u-floorf(u))*n-.5f;v=(v-floorf(v))*n-.5f;int x=(int)floorf(u),y=(int)floorf(v);F a=u-x,b=v-y;int x0=x<0?n-1:x,y0=y<0?n-1:y,x1=x0+1>=n?0:x0+1,y1=y0+1>=n?0:y0+1;return (T[y0*n+x0]*(1-a)+T[y0*n+x1]*a)*(1-b)+(T[y1*n+x0]*(1-a)+T[y1*n+x1]*a)*b;}
// the net on the salt, over the finished water.  P rows: x y z r g b reach.  salt: 4 floats a dot, 20 m, repeats.  G: slopes of the moving water (or null), its corner, side, dots
void lp_shine(F*B,const F*D,int W,int H,const Cam*c,const F*const*T,int m,int lv,F L,F sx,F sz,const F*P,int np,const F*const*salt,int sn,int slv,const F*G,F gx0,F gz0,F gs,int gn,F r0,F flo,F strong,F over){
  for(int y=0;y<H;y++){F b=(c->cy-y-.5f)/c->f;F yy0=c->fy+b*c->uy;if(yy0-fabsf(c->ry)*W/c->f>-1e-4f)continue;
    // the part of this line that any lamp reaches
    for(int x=0;x<W;x++){F a=(x+.5f-c->cx)/c->f;F dx=c->fx+a*c->rx+b*c->ux,dy=yy0+a*c->ry,dz=c->fz+a*c->rz+b*c->uz;if(dy>-1e-4f)continue;F t=c->py/-dy;F X=c->px+dx*t,Z=c->pz+dz*t;F ln=sqrtf(dx*dx+dy*dy+dz*dz),dist=t*ln;
      F e[3]={0,0,0},any=0;for(int k=0;k<np;k++){const F*p=P+k*7;F qx=p[0]-X,qz=p[2]-Z,r2=qx*qx+qz*qz,R=p[6];if(r2>R*R)continue;F h=max(p[1],.05f)+.10f;F w=1/(r2+h*h);w=h*w*sqrtf(w);F s=1-r2/(R*R);w*=s*s;any+=w;e[0]+=p[3]*w;e[1]+=p[4]*w;e[2]+=p[5]*w;}
      if(any<=0||D[(size_t)y*W+x]<dist-.02f)continue;
      F cs=-dy/ln,fp=dist/c->f,fl=fp/max(cs,1e-3f),fm=sqrtf(fp*fl);F ux=X,uz=Z;
      if(G){F gu=(X-gx0)/gs*gn-.5f,gv=(Z-gz0)/gs*gn-.5f;if(gu>1&&gv>1&&gu<gn-2&&gv<gn-2){int i=(int)gu,j=(int)gv;F p=gu-i,q=gv-j;const F*g=G+((size_t)j*gn+i)*3;F sx_=(g[0]*(1-p)+g[3]*p)*(1-q)+(g[gn*3]*(1-p)+g[gn*3+3]*p)*q,sz_=(g[1]*(1-p)+g[4]*p)*(1-q)+(g[gn*3+1]*(1-p)+g[gn*3+4]*p)*q;ux-=sx_*.12f;uz-=sz_*.12f;}}
      F l=cl(1.442695f*logf(max(fm*m/L,1e-4f))+.1f,0,lv-1.01f);int li=(int)l;F f=l-li;F nn=rep(T[li],m>>li,(ux+sx)/L,(uz+sz)/L)*(1-f)+rep(T[li+1],m>>(li+1),(ux+sx)/L,(uz+sz)/L)*f;
      F s=cl(1.442695f*logf(max(fm*sn/20.f,1e-4f)),0,slv-1.01f);int si=(int)(s+.5f);int q=sn>>si;F su=ux/20.f,sv=uz/20.f;su=(su-floorf(su))*q;sv=(sv-floorf(sv))*q;int sxi=min((int)su,q-1),syi=min((int)sv,q-1);F al=salt[si][((size_t)syi*q+sxi)*4];
      F F_=r0+(1-r0)*powf(1-cl(cs,0,1),3.2f),d=(nn-1);d=d>0?d*over:d*.75f;F k=strong*(1-F_)*flo*al*d;F*o=B+((size_t)y*W+x)*3;o[0]=max(o[0]+k*e[0],o[0]*.25f);o[1]=max(o[1]+k*.94f*e[1],o[1]*.25f);o[2]=max(o[2]+k*.86f*e[2],o[2]*.25f);}}}
}'''
_L=None
def _lib():
    global _L
    if _L is None:
        o=BUILD+'lightplay_'+hashlib.md5(CPP.encode()).hexdigest()[:8]+'.so'
        if not os.path.exists(o):
            t=o+f'.{os.getpid()}';open(t+'.cpp','w').write(CPP);subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-shared','-fPIC','-w','-o',t,t+'.cpp']);os.remove(t+'.cpp');os.replace(t,o)
        _L=ct.CDLL(o);_L.lp_net.argtypes=[p,p,i,p,i];_L.lp_half.argtypes=[p,i,p];_L.lp_shine.argtypes=[p,p,i,i,p,p,i,i,f,f,f,p,i,p,i,i,p,f,f,f,i,f,f,f,f]
    return _L
# ================================================================ laying moments into one
class Drive:
    """W=Drive(poke): give it to @act as the poke of its water, and to lay(...,over=W): then breath() runs through that water too"""
    def __init__(s,poke=None):s.poke=poke;s.w=None
    def __call__(s,w,t,dt):
        s.w=w
        if s.poke:s.poke(w,t,dt)
_VIEW=ct.POINTER(ct.c_float)
def _arr(X,Z,w,h,cc):n=np.ctypeslib.as_array;return n(ct.cast(X,_VIEW),(h,w,3)),n(ct.cast(Z,_VIEW),(h,w)),cc._obj
_SQ={}
def lay(*L,over=None,square=None):
    """moments and pieces into one.  over: a Drive.  square=(corner x, corner z, side[, dots]) of the water that breath() moves; without it breath brings its own, which travels with it"""
    q=together(*L)
    for h in('behind','afterU','after'):
        fs=[m[h] for m in L if m.get(h)]
        if len(fs)>1:q[h]=lambda *a,fs=fs:[g(*a) for g in fs] and None
    wv=[w for m in L for w in m.get('waves',())];br=[b for m in L for b in m.get('brush',())];q.pop('waves',None);q.pop('brush',None)
    if wv and over is not None:
        def shake(U,cu):
            w=over.w
            if w is None:return
            x0,z0,S,m=w.a;c=S/m;x=(x0+(np.arange(m)+.5)*c).astype(F32)[None];z=(z0+(np.arange(m)+.5)*c).astype(F32)[:,None];h=w.h.copy()
            for g in wv:h+=g[0](x,z)
            C.slopes(P(h),m,c,w.gp,7)
        old=q.get('afterU');q['afterU']=(lambda *a:(old(*a),shake(*a)) and None) if old else shake
    elif wv:
        sq=square or min((g[1] for g in wv),key=lambda a:a[2]);x0,z0,S=sq[:3];m=int(sq[3]) if len(sq)>3 else 1024;c=S/m;x=(x0+(np.arange(m)+.5)*c).astype(F32)[None];z=(z0+(np.arange(m)+.5)*c).astype(F32)[:,None];h=np.zeros((m,m),F32)
        for g in wv:h+=g[0](x,z)
        if m not in _SQ:G=[np.zeros((m>>l,m>>l,3),F32) for l in range(7)];_SQ[m]=(G,(ct.c_void_p*7)(*[g.ctypes.data for g in G]))
        G,gp=_SQ[m];C.slopes(P(h),m,c,gp,7);q['G']=G;q['patch']=(x0,z0,S,m)
    if br:
        old=q.get('truck');inner=(old or {}).get('own')
        if old is not None and not inner:q['after']=_late(q.get('after'),br)                         # the light truck of the kit paints itself: then the light comes last
        else:
            def own(layer,X,Z,w,h,cc,un,*r):
                k=1. if old else own.scene[3]['truck']['lamps']/1e-9                                    # settle() and rise_out() turn the lamps of a truck down: ours go with them
                if layer==0:[b(0,*_arr(X,Z,w,h,cc),un,own.scene,k) for b in br]
                if inner:inner.scene=own.scene;inner(layer,X,Z,w,h,cc,un,*r)
                if layer==1:[b(1,*_arr(X,Z,w,h,cc),un,own.scene,k) for b in br]
            q['truck']=dict(old,own=own) if old else dict(x=1e6,z=1e6,yaw=0.,lamps=1e-9,beam=0.,own=own)
    return q
def _late(old,br):
    def f(B,c):
        if old:old(B,c)
        far=np.full(B.shape[:2],3000.,F32)
        for b in br:b(0,B,far,c,0,None,1.)
    return f
rows_=lambda p,r,c,a=0.,p0=None:np.concatenate([p,p if p0 is None else p0,np.broadcast_to(np.asarray(r,float).reshape(-1,1),(len(p),1)),np.broadcast_to(np.asarray(c,float),(len(p),3)),np.full((len(p),1),float(a))],1)
quint=lambda x:(lambda t:t*t*t*(t*(t*6-15)+10))(np.clip(x,0,1))
def swell(T,t,up=.12,down=.5):
    """a breath of light: 0, 1 at second t, 0 again.  it sets off up seconds earlier, so that it is there on the sound"""
    u=np.asarray(T,float)-t;return np.where(u<0,quint(1+u/up),np.exp(-np.maximum(u,0)/down)*(1+np.maximum(u,0)/down))
def glint(p,c,size,k,D,halo=1.):
    """a small light as three rows each: core, shine, veil"""
    r=np.maximum(size,.0011*D)[:,None];c=np.asarray(c,float)*np.asarray(k,float).reshape(-1,1);w=c*.45+.55*c.max(1,keepdims=True)*[1.,.96,.94];o=[rows_(p,r,w*2.2)]
    if halo>0:o+=[rows_(p,r*3.2,c*.16*halo),rows_(p,r*10,c*.013*halo)]
    return np.concatenate(o)
# ================================================================ a line of light, drawn by a small bright point
_RT={}
def _route(notes,a,b,high,curl,lead,out,tilt,wait):
    """the way of the point: places at even steps, their seconds, and how fast it went there"""
    key=repr((np.asarray(notes,float).round(4).tolist(),list(a),list(b),high,curl,lead,out,tilt,wait))
    if key in _RT:return _RT[key]
    N=np.asarray(notes,float);t=N[:,0];a,b=np.asarray(a,float),np.asarray(b,float);n=len(t)
    if N.shape[1]>=4:Q=N[:,1:4]
    else:
        y=N[:,1].copy()
        if y.max()>20:y=(y-50)/36.                                                                   # tones: 60 is middle C
        u=(t-t[0])/max(t[-1]-t[0],1e-6);Q=a+(b-a)*u[:,None]+V(0,1,0)*(y*high)[:,None]
    d=(Q[-1]-Q[0])/max(np.linalg.norm(Q[-1]-Q[0]),1e-6);v=np.linalg.norm(b-a)/max(t[-1]-t[0],.5)
    t0=np.r_[t[0]-lead,t[0]-lead*.45,t,t[-1]+out*.5,t[-1]+out];q0=np.vstack([Q[0]-d*v*lead*.9+V(0,-.35*high,0)*0-V(0,Q[0][1]*.55,0),Q[0]-d*v*lead*.45-V(0,Q[0][1]*.20,0),Q,Q[-1]+d*v*out*.45+V(0,.25*high,0),Q[-1]+d*v*out*.8+V(0,.9*high,0)])
    f_=PchipInterpolator(t0,q0) if n>1 else (lambda s:np.stack([np.interp(s,t0,q0[:,k]) for k in range(3)],1));s=np.arange(t0[0],t0[-1],1/900.);p_=f_(s);ker=np.hanning(61);ker/=ker.sum();pad=np.pad(p_,((30,30),(0,0)),mode='edge');p_=np.stack([np.convolve(pad[:,k],ker,'valid') for k in range(3)],1)
    e=np.cross(d,[0,1,0]);e/=np.linalg.norm(e)+1e-9
    for j in range(len(t)-1):                                                                          # between two notes it turns once round itself, and is back on the line when the note sounds
        g=t[j+1]-t[j]
        if g<.16 or curl<=0:continue
        k=(s>t[j])&(s<t[j+1]);u=quint((s[k]-t[j])/g);h_=(j*.618+.31)%1;R=curl*min(g,1.1)*(.45+.85*h_);w=TAU*u*(1 if g<1.6 else 2);sg=1 if Q[j+1][1]>=Q[j][1] else -1;p_[k]+=R*(np.sin(w)[:,None]*d*(1.45-.5*h_)+(.22*np.sin(2*w))[:,None]*d+sg*(1-np.cos(w))[:,None]*V(0,1,0)*(.70+.35*h_)+np.sin(w)[:,None]*tilt*e*.9)
    p_[:,1]=np.maximum(p_[:,1],.05);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p_,axis=0),axis=1))];sp=np.gradient(l,s);_RT[key]=(s,p_,l,sp)
    if len(_RT)>12:_RT.pop(next(iter(_RT)))
    return _RT[key]
def ribbon(T,notes,a=(-4.6,.55,-9),b=(4.6,.55,-9),high=2.4,curl=.75,col=(GOLD,ROSE,VIOLET),life=4.5,strands=1,part=.30,drift=.10,size=1.,lead=1.2,out=1.6,tilt=.45,eye=(0,1.6,0),light=1.,seed=1,beads=True,till=None):
    """a line of light, as in a long exposure.  notes: rows (second, height 0..1) or (second, tone; 60 is middle C) or (second, x, y, z): the point is there exactly on that second
       a, b: from where to where it writes, high: metres between height 0 and 1.  curl: how large it turns round itself between notes (0: a plain line).  life: seconds until the line has faded, from its tail
       strands: 1 a line, 3 a braid, 12 to 40 a veil of silk; part: how wide it opens, metres.  drift: how far the air carries the line.  col: one colour, or three: fresh, later, last
       lead, out: seconds it comes before the first note and flies on after the last.  till: second by which everything has faded.  tilt: how much its loops lie in depth"""
    s,p_,l,sp=_route(tuple(map(tuple,np.asarray(notes,float))),a,b,high,curl,lead,out,tilt,0);E_=np.asarray(eye,float);ln=np.asarray(notes,float)[:,0]
    if T<=s[0] or T>s[-1]+life*1.6:return {}
    c=np.asarray(col,float);c=np.stack([c]*3) if c.ndim==1 else c;i0=np.searchsorted(s,T-life*1.6);i1=np.searchsorted(s,T);D0=float(np.median(np.linalg.norm(p_-E_,axis=1)));st=max(.00075*D0,.002)*size;l0,l1=l[i0],l[min(i1,len(l)-1)]
    g=np.arange(math.ceil(l0/st),math.floor(l1/st)+1)*st;q_=np.interp(g,l,s);X=np.stack([np.interp(g,l,p_[:,k]) for k in range(3)],1);v=np.interp(g,l,sp);age=np.maximum(T-q_,0);end=1. if till is None else float(ss(till,till-1.2,T));rng=np.random.default_rng(seed);ph=rng.uniform(0,TAU,8)
    wind=drift*(age**1.25)[:,None]*np.stack([np.sin(X[:,1]*.8+T*.4+ph[0])+.35*np.sin(X[:,0]*1.1-T*.5+ph[1]),.45*np.sin(X[:,0]*.75+T*.45+ph[2])+.45,np.sin(X[:,0]*.7-T*.4+ph[3])],1);X=X+wind
    slow=1/(.45+.55*v/max(np.median(sp),1e-3));fade=np.exp(-(age/(life*.52))**1.5)*ss(life*1.6,life*.8,age)*end;hot=np.exp(-age/.16);env=fade*(.42+.58*np.exp(-age/1.0))*slow
    m=np.clip(age/life*1.7,0,2)[:,None];cc=np.where(m<1,c[0]+(c[1]-c[0])*m,c[1]+(c[2]-c[1])*(m-1));cc=cc*(1-.55*hot[:,None])+.55*hot[:,None]*[1.,.93,.82]*cc.max(1,keepdims=True)
    Dk=np.linalg.norm(X-E_,axis=1);o=[];J=max(int(strands),1);open_=part*(1-np.exp(-age/1.5))*ss(0,.5,age)
    for j in range(J):
        z=(j-(J-1)/2)/max((J-1)/2,1) if J>1 else 0.
        if J>1:                                                                                        # neighbours lie side by side: together they are a cloth that turns and folds, bright where it is seen from the edge
            an=g*(.42/max(part,.05))*.30+T*.30+.55*np.sin(g*.9-T*.5);w_=z+.22*np.sin(g*1.7+z*2.6-T*.8);off=np.stack([.30*np.sin(an*.7+z*1.2),np.cos(an)*w_,np.sin(an)*w_*.95],1)*open_[:,None];w=(1.75 if j in(0,J-1) and J>4 else (.62+.38*np.sin(z*9+g*.8+T*.3)**2))/J**.50*(1+.9*(1-np.exp(-age/1.2))*(J>4));young=np.exp(-age/.4)/J**.38;w=w*(1-young)+young*(1.3/J**.38 if J>4 else 1.)
        else:off=0.;w=1.
        r=np.maximum(.0068*size*(1-.35*np.clip(age/life,0,1)),.00105*Dk)*(1.12 if J==1 else .80);k=env*w;f_=k>.003;stp=1 if J<9 else 2
        o.append(rows_((X[f_]+(off[f_] if J>1 else 0))[::stp],r[f_][::stp]*(1 if stp==1 else 1.1),cc[f_][::stp]*(k[f_][::stp]*(.32 if J==1 else .26)*stp**.8*light)[:,None]))
    q=slice(None,None,6);k=env[q];f_=k>.01;o.append(rows_(X[q][f_],np.maximum(.050*size,.0068*Dk[q][f_]),cc[q][f_]*(k[f_]*(.0068 if J==1 else .0045)*light)[:,None]))                       # a soft shine round the line
    out_=dict();L=[]
    if T<s[-1]:                                                                                        # the small bright point itself
        h=np.stack([np.interp(T,s,p_[:,k]) for k in range(3)]);D=np.linalg.norm(h-E_);e=float(ss(s[0],s[0]+.5,T)*ss(s[-1],s[-1]-.9,T))*end;pu=sum(float(swell(T,x,.05,.10)) for x in ln if -.05<T-x<1.2);h0=np.stack([np.interp(T-.012,s,p_[:,k]) for k in range(3)]);k=e*light*(1+.9*min(pu,1.5))
        o.append(glint(h[None],c[0][None],np.array([.015*size]),np.array([k]),np.array([D]),1.7));L.append([*h,*(c[0]*k*.016*size)])
    if beads:                                                                                          # every note leaves a small light on the line, which goes with it
        for x in ln:
            u=T-x
            if 0<=u<life:
                j=min(np.searchsorted(q_,x),len(q_)-1)
                if len(q_):h=X[j];o.append(glint(h[None],(cc[j]*.6+.4*c[0])[None],np.array([.0075*size]),np.array([light*end*(.35+1.0*math.exp(-u/.22))*float(ss(0,.03,u))*math.exp(-(u/(life*.6))**2)]),np.array([Dk[j]]),1.))
    if len(X):j=np.linspace(0,len(X)-1,6).astype(int);L+=[[*X[n],*(cc[n]*env[n]*.004*light*size)] for n in j]
    out_['parts']=np.concatenate(o)
    if L:out_['lights']=np.array(L)
    return out_
# ================================================================ small lights that fly like starlings
def figure(kind,n,at=(0,0,0),size=1.,yaw=0.,seed=3,**k):
    """n points that make a figure: ring star flower spiral ball lantern moon wave.  size: half its width in metres.  it stands upright and looks at us; flat=True lays it down on the water"""
    g=np.random.default_rng(seed);u=(np.arange(n)+.5)/n;a=TAU*u
    if kind=='ring':x,y,z=np.cos(a),np.sin(a),0*a
    elif kind=='star':
        m,j=k.get('n',12),k.get('k',5);w=u*m;i_=np.floor(w).astype(int);v=(w-i_);A_=TAU*(i_*j%m)/m+TAU/4;B_=TAU*((i_+1)*j%m)/m+TAU/4;x,y,z=np.cos(A_)*(1-v)+np.cos(B_)*v,np.sin(A_)*(1-v)+np.sin(B_)*v,0*a
    elif kind=='flower':m=k.get('petals',5);r=.18+.82*np.abs(np.cos(m*a/2));x,y,z=r*np.sin(a),r*np.cos(a),.18*r*r
    elif kind=='spiral':r=np.sqrt(u);b=np.arange(n)*2.399963;x,y,z=r*np.cos(b),r*np.sin(b),0*a
    elif kind=='ball':c=1-2*u;b=np.arange(n)*2.399963;s=np.sqrt(1-c*c);x,y,z=s*np.cos(b),c,s*np.sin(b)
    elif kind=='lantern':                                                                              # rim, hoop and eight lines of the paper
        w=g.random(n);h=np.where(w<.16,0.,np.where(w<.26,.60,g.random(n)));b=np.where((w<.26)|(w>.72),g.random(n)*TAU,np.floor(g.random(n)*8)*TAU/8);h=np.where(w>=.26,1-(1-h)**1.35,h);r=_prof(np.minimum(h,.9995));x,y,z=2*r*np.cos(b),2*h-1,2*r*np.sin(b)
    elif kind=='moon':
        b=np.pi*(g.random(n)-.5);c=g.random(n);q=k.get('full',.35);x=np.cos(b)*((1-2*q)*c+(1-c));y=np.sin(b);z=0*b
    else:x,y,z=2*u-1,.18*np.sin(u*TAU*2),0*u
    P_=np.stack([x,y,z],1)*size
    if k.get('flat'):P_=P_[:,[0,2,1]]*[1,1,-1]
    c,s=math.cos(yaw),math.sin(yaw);return P_@np.array([[c,0,s],[0,1,0],[-s,0,c]])+np.asarray(at,float)
_CL={}
def _cloud(n,seed):
    if (n,seed) not in _CL:
        g=np.random.default_rng(seed);q=g.normal(size=(n,3));q/=np.linalg.norm(q,axis=1)[:,None];q*=(g.random(n)**.42)[:,None];_CL[(n,seed)]=(q,g.random((n,6)))
        if len(_CL)>8:_CL.pop(next(iter(_CL)))
    return _CL[(n,seed)]
def _turned(p_,ax,an):
    """every point round the axis ax by its own angle"""
    ax=unit(np.asarray(ax,float));c,s=np.cos(an)[:,None],np.sin(an)[:,None];return p_*c+np.cross(ax,p_)*s+ax*(p_@ax)[:,None]*(1-c)
def murmur(T,q,way,size,stretch=1.1,fold=1.,speed=1.):
    """where a cloud of small things is that turns, folds and pours like starlings.  q (n,3) in a ball"""
    w=T*speed;p_=q.copy();p_=_turned(p_,(.3+.4*math.sin(w*.21),1,.35*math.cos(w*.17)),fold*1.5*np.sin(p_[:,0]*2.3+p_[:,2]*1.1-w*.83));p_=_turned(p_,(1,.25*math.sin(w*.27),.4),fold*1.25*np.sin(p_[:,2]*2.1-p_[:,1]*1.6+w*.61+1));p_=_turned(p_,(.2,.4,1),fold*.9*np.sin(p_[:,0]*3.1-w*.95+2)+.25*w)
    lag=stretch*(.5+.5*np.clip(p_[:,0],-1,1));t_=T-lag;k=np.linspace(T-stretch-1e-3,T+1e-3,9);W=np.array([np.asarray(way(x),float) for x in k]);c=np.stack([np.interp(t_,k,W[:,j]) for j in range(3)],1);S=np.asarray(size(T) if callable(size) else size,float);br=1+.22*np.sin(p_[:,0]*2.6-w*1.7);return c+p_*S*br[:,None]
def swarm(T,n=1200,way=(0,2.4,-9),size=(3.,1.3,1.8),stops=(),col=(GOLD,EMBER,ROSE),mix_=(.70,.22,.08),light=1.,dot=1.,pulse=(),shade=None,born=None,gone=None,stretch=1.1,fold=1.,speed=1.,eye=(0,1.6,0),seed=5,twinkle=.35,low=.10):
    """n small lights (200 to 3000).  way: the middle of the flock, a place or f(T); size: its half axes, metres, or f(T)
       stops: rows dict(at=points (m,3) or f(T), t=second they are all there, till=second they begin to leave, gather=3., pour=2.5, sway=.02): there they stand softly, then they pour on
       pulse: seconds on which a wave of light runs through them.  born=(a,b): they light up one after the other between a and b; gone=(a,b): they go out
       col, mix_: up to three colours and their share.   shade: three colours that a figure takes on from its foot to its crown while it stands, as (GOLD,ROSE,VIOLET)    figure() makes shapes"""
    q,g=_cloud(n,seed);f_=way if callable(way) else (lambda t,w=np.asarray(way,float):w+V(.5*math.sin(t*.4),.22*math.sin(t*.53),.3*math.cos(t*.37)));E_=np.asarray(eye,float)
    def at_(t):
        p_=murmur(t,q,f_,size,stretch,fold,speed);x_=np.zeros(n)
        for s in stops:
            a,b,ga,po=s['t'],s.get('till',1e9),s.get('gather',3.),s.get('pour',2.5)
            if not a-ga<t<b+po:continue
            B=np.asarray(s['at'](t) if callable(s['at']) else s['at'],float);m=len(B);key=('to',id(s['at']),n,seed,round(a,3))
            if key not in _CL:                                                                          # who goes where: neighbours stay neighbours, so that nobody has to cross the whole flock
                p0=murmur(a-ga*.45,q,f_,size,stretch,fold,speed);d=unit(p0.mean(0)-E_);r=unit(np.cross(d,V(0,1,0)));ord_=lambda X:np.argsort(np.round(np.argsort(np.argsort(X@r))/len(X)*max(2,int(len(X)**.5*.55))).astype(int)*1e4+X[:,1]+1e-3*(X@d),kind='stable')
                I=np.empty(n,int);I[ord_(p0)]=ord_(B)[(np.arange(n)*m//n)];_CL[key]=I
                if len(_CL)>24:_CL.pop(next(iter(_CL)))
            I=_CL[key];lat=g[:,0]*.35;x=quint((t-(a-ga)-lat*ga)/(ga*(1-.35)))*(1-quint((t-b-g[:,1]*.45*po)/(po*.55)));B=B[I]+(g[:,2:5]-.5)*s.get('wide',.012)*2+s.get('sway',.02)*np.stack([np.sin(t*1.1+g[:,2]*TAU),np.sin(t*.9+g[:,3]*TAU),np.cos(t*1.0+g[:,4]*TAU)],1)
            c=B.mean(0);y=1-x;an=1.15*y**1.4*np.sin(np.pi*np.clip(y,0,1)*.5);w=B-c;ca,sa=np.cos(an),np.sin(an);w=np.stack([w[:,0]*ca-w[:,2]*sa,w[:,1],w[:,0]*sa+w[:,2]*ca],1)+c;p_=p_*y[:,None]+w*x[:,None];p_[:,1]+=.28*np.sin(np.pi*x)*np.sin(g[:,5]*TAU);x_=np.maximum(x_,x)
        p_[:,1]=low+np.log1p(np.exp(np.clip((p_[:,1]-low)*9,-40,40)))/9;return p_,x_
    p1,still=at_(T);p0,_=at_(T-.006);D=np.linalg.norm(p1-E_,axis=1);k=np.full(n,1.)*(1-twinkle+twinkle*np.sin(T*(1.6+2.2*g[:,3])+g[:,4]*TAU))*(.24+1.30*g[:,5]**4)
    for t in pulse:
        u=T-t
        if -.3<u<2.4:c=p1.mean(0);r=np.linalg.norm((p1-c)/(np.abs(p1-c).max(0)+1e-6),axis=1);k=k*(1+2.6*swell(u-r*.55,0,.10,.20))
    if born:k=k*ss(0,.25,(T-born[0])/(born[1]-born[0])*1.25-g[:,0])
    if gone:k=k*ss(0,.25,(gone[1]-T)/(gone[1]-gone[0])*1.25-g[:,0])
    C_=np.asarray(col,float);C_=C_[None] if C_.ndim==1 else C_;w=np.cumsum(np.r_[0,np.asarray(mix_,float)[:len(C_)]]);w/=w[-1];cc=C_[np.clip(np.searchsorted(w,g[:,1],'right')-1,0,len(C_)-1)]
    if shade is not None and still.max()>.01:
        S_=np.asarray(shade,float);y=p1[:,1];a_,b_=np.percentile(y,[4,96]);m=np.clip((y-a_)/max(b_-a_,.05)*2,0,2)[:,None];cs=np.where(m<1,S_[0]+(S_[1]-S_[0])*m,S_[1]+(S_[2]-S_[1])*(m-1));cc=cc+(cs-cc)*(quint(still)*.9)[:,None]
    d=unit(p1.mean(0)-E_);r_=unit(np.cross(d,V(0,1,0)));u_=np.cross(r_,d);w=p1-E_;z=np.maximum(w@d,.3);gx,gy=(w@r_)/z/.022+64,(w@u_)/z/.022+64;H_=np.zeros((128,128),F32);gx,gy=np.clip(gx,1,126),np.clip(gy,1,126);ix,iy=gx.astype(int),gy.astype(int);fx,fy=gx-ix,gy-iy
    for a_,b_,e_ in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):np.add.at(H_,(iy+b_,ix+a_),e_*k)
    H_=cv2.GaussianBlur(H_,(0,0),1.1);k=k*(1+(cv2.remap(H_,gx.astype(F32)[None],gy.astype(F32)[None],cv2.INTER_LINEAR)[0]/3.2)**1.5)**-.42
    k=k*light*ss(.35,1.0,D);f_=k>.004;p1,p0,D,k,cc=p1[f_],p0[f_],D[f_],k[f_],cc[f_];r=np.maximum(.0055*dot,.00088*D)*(.85+.35*g[f_,5]**2);wh=cc*.90+.10*cc.max(1,keepdims=True)*[1.,.95,.88]
    j=k>.62;o=np.concatenate([rows_(p1,r,wh*(k*1.12)[:,None],0.,p0),rows_(p1[j],r[j]*.75,(wh[j]*.3+.7*V(1.,.92,.80))*(k[j]*.9)[:,None],0.,p0[j]),rows_(p1[j],r[j]*4.4,cc[j]*(k[j]*.085)[:,None])]);n_=min(48,len(p1));L=np.zeros((0,6))
    if n_:i_=np.arange(n_)*len(p1)//n_;L=np.concatenate([p1[i_],cc[i_]*k[i_,None]*.00045*len(p1)/n_*dot**2],1)
    return dict(parts=o,lights=L)
# ================================================================ the net of light
class _Net:
    """a square of ripples that repeats, and the light that has fallen through it"""
    def __init__(s,n=384,m=768,seed=9):
        g=np.random.default_rng(seed);s.n,s.m=n,m;k=sf.fftfreq(n,1./n);kx,kz=np.meshgrid(np.arange(n//2+1),k);kk=np.hypot(kx,kz);s.kx,s.kz=kx.astype(F32),kz.astype(F32);w=np.exp(-(np.log(np.maximum(kk,.5)/6.)/.78)**2)*(kk>0)/np.maximum(kk,1)**1.05;s.A=(w*np.sqrt(-np.log(g.random(kk.shape)+1e-9))*np.exp(1j*g.uniform(0,TAU,kk.shape))).astype(np.complex64);s.om=np.sqrt(kk).astype(F32);h=sf.irfft2(s.A*1j*s.kx,s=(n,n));s.A/=h.std();s.t=None
    def at(s,t,deep):
        if s.t==(t,deep):return s.L
        a=s.A*np.exp(-1j*s.om*F32(t));dx=A32(sf.irfft2(a*1j*s.kx,s=(s.n,s.n)))*F32(deep);dz=A32(sf.irfft2(a*1j*s.kz,s=(s.n,s.n)))*F32(deep);dx,dz=A32(dx),A32(dz);o=np.empty((s.m,s.m),F32);_lib().lp_net(P(dx),P(dz),s.n,P(o),s.m);L=[o]
        while L[-1].shape[0]>12:h=np.empty((L[-1].shape[0]//2,)*2,F32);_lib().lp_half(P(L[-1]),L[-1].shape[0],P(h));L.append(h)
        s.L,s.t=L,(t,deep);return L
_N=None
def caustic(T,lamps=None,strong=1.,mesh=.17,reach=2.6,pace=1.,sharp=1.,lights=True,most=10,crisp=1.5):
    """the moving golden net that a lantern or a star throws through the ripples on the salt, strong near the light
       lamps: rows (x,y,z,r,g,b), or None: the lanterns and lights of the moment themselves, the nearest and strongest first.   strong 1; mesh: how wide its meshes are, metres; reach: how far it goes from each light, metres
       not together with the truck of the kit in one picture (there it stays away).   pace: how fast it moves (1 calm); sharp: .6 soft, 1 crisp, 1.4 torn;  crisp: how much brighter than the pool of light the lines may get"""
    def brush(layer,B,D,c,un,sc,k):
        global _N
        if layer or un or strong*k<=0:return
        S=sc[2] if sc else None;q=sc[3] if sc else {};R=[]
        if lamps is not None:R=np.asarray(lamps,float).reshape(-1,6)
        else:
            from more import lamps_of
            R=lamps_of(sc[0],q.get('lampk',.085)) if sc and len(sc[0]) else np.zeros((0,6))
            if lights and q.get('lights') is not None and len(q['lights']):R=np.concatenate([R,np.asarray(q['lights'],float).reshape(-1,6)])
        if not len(R):return
        e=V(c.px,c.py,c.pz);w=R[:,3:].max(1)/(np.maximum(R[:,1],.05)+.3)**2/(((R[:,:3]-e)**2).sum(1)+4);R=R[np.argsort(-w)[:most]]
        if S is None:return
        _N=_N or _Net();L=_N.at(round(T*pace*.55,5),.62*sharp*_N.n/32./2.2);R=A32(np.concatenate([R,np.full((len(R),1),reach)*np.clip((np.maximum(R[:,1:2],.1)/.5)**.35,.7,2.)],1));G=q.get('G');pt=q.get('patch');g0=G[0] if G is not None and len(G)>1 and pt is not None else None;tile=mesh*7*1.15
        tp=(p*len(L))(*[a.ctypes.data for a in L]);sp=(p*len(S.salt))(*[a.ctypes.data for a in S.salt])
        _lib().lp_shine(P(B),P(D),B.shape[1],B.shape[0],ct.byref(c),tp,_N.m,len(L),tile,.11*math.sin(T*.21)*mesh*6,.09*math.cos(T*.17)*mesh*6,P(R),len(R),sp,S.sn,len(S.salt),P(g0) if g0 is not None else None,*( [float(x) for x in pt[:3]]+[int(pt[3])] if g0 is not None else [0.,0.,1.,0]),q.get('r0',.5),q.get('floor',1.),strong*k*1.0,crisp)
    return dict(brush=[brush])
# ================================================================ one breath over the lake
def breath(T,times,eye=(0,2.6,0),at=(0,0,-1),dur=6.5,far=240.,to=None,strong=1.,lines=.105,after=.55,seed=4):
    """one line of ripples comes from the horizon over the whole lake to us; the mirrored stars dance as it passes.  times: seconds on which it reaches us (or rows (second, strength))
       at: a place it comes from, or simply where the camera looks.  dur: seconds on its way; far: where it is first seen, metres; to: how near it comes, metres (as a rule 1.2 times the height of the eye)
       lines: how close its ripples stand (share of the distance: it looks the same all the way);  after: how long the water behind it stays uneasy"""
    E_=np.asarray(eye,float);d=(np.asarray(at,float)-E_)*[1,0,1] if np.linalg.norm(np.asarray(at,float))>1.01 else np.asarray(at,float)*[1,0,1];d=unit(d);r=V(-d[2],0,d[0]);W=[]
    near=to or max(1.2*E_[1],.4);g=np.random.default_rng(seed);ph=g.uniform(0,TAU,8)
    for t in times:
        t,s=(t[0],t[1]) if np.ndim(t) else (t,1.);x=(T-(t-dur))/dur
        if not 0<x<1.35:continue
        D=far*(near/far)**(x**.92);e=float(ss(0,.12,x)*ss(1.35,1.02,x))*s*strong
        def h(X,Z,D=D,e=e,x=x):
            X_,Z_=X-F32(E_[0]),Z-F32(E_[2]);a=np.maximum(X_*F32(d[0])+Z_*F32(d[2]),F32(D*.3));b=(X_*F32(r[0])+Z_*F32(r[2]))/a;u=np.log(a/F32(D))+F32(.060)*np.sin(b*F32(3.1)+F32(ph[0]))+F32(.026)*np.sin(b*F32(8.3)+F32(ph[1]))
            en=np.where(u<0,np.exp(-(u/F32(.050))**2),np.exp(-u/F32(after*.42)))*(F32(.72)+F32(.28)*np.sin(b*F32(5.2)+u*F32(7)+F32(ph[2])));p_=TAU*u/lines;w=T*3.4
            q_=np.clip(u*F32(5.5),0,1);S_=lambda k,c,v,f:np.sin((p_*F32(k)+b*F32(c)+F32(w*v+f)).astype(F32))                # in front it is one line; behind it the waves run through each other
            s1=S_(1,0,1,0)*(1-F32(.55)*q_)+(F32(.30)+F32(.42)*q_)*S_(1.73,24,1.5,ph[3])+(F32(.24)+F32(.44)*q_)*S_(1.31,-37,1.3,ph[4])+q_*(F32(.50)*S_(.83,46,.9,ph[5])+F32(.34)*S_(2.3,-71,1.8,ph[6]));return (F32(.062*e*lines/TAU)*a*en*s1).astype(F32)
        S=3.4*D;c=E_+d*D*2.05;W.append((h,(c[0]-S/2,c[2]-S/2,S,1536)))
    return dict(waves=W) if W else {}
# ================================================================ lights on the water that open like flowers
_PT={}
def _lines(kind,n,petals,seed):
    """the drawing of a flower, once.  rows: rho, angle, which petal, bright, bead 0/1; for the lotus: along the petal 0..1, across -1..1, petal, bright, bead, layer"""
    key=(kind,n,petals,seed)
    if key in _PT:return _PT[key]
    o=[];g=np.random.default_rng(seed);add=lambda r,a,k,b,e:o.append(np.stack(np.broadcast_arrays(np.atleast_1d(np.asarray(r,float)),a,k,b,e),1))
    if kind=='sunflower':
        k=np.arange(n)+.5;r=np.sqrt(k/n);f8=(np.arange(n)%8==0)|(np.arange(n)%13==0);add(r,k*2.39996323,np.minimum((r*petals).astype(int),petals-1),np.where(f8,1.,.42),1.)
    elif kind=='rose':
        m=max(40,n//(petals*3))
        for j in range(petals):
            for q,b,wd in((1.,1.,1.),(.80,.45,.62),(.55,.32,.34)):
                v=(np.arange(m)+.5)/m*2-1;x=v*np.pi/petals*.90*wd;r=.17+(q-.17)*np.cos(v*np.pi/2)**.55;add(r,TAU*j/petals+x,j,b*(.38+.34*r),0.);w_=np.linspace(0,m-1,17).astype(int)[1:-1];add(r[w_],TAU*j/petals+x[w_],j,b*.62,1.) if q>.7 else None
            add(1.,TAU*j/petals,j,1.,1.);add([.80,.55],TAU*j/petals,j,.7,1.);add([.36,.36],TAU*j/petals+np.array([-.5,.5])*np.pi/petals*.9,j,.6,1.)
        k=np.arange(21)+.5;add(.13*np.sqrt(k/21),k*2.39996323,0,.8,1.)
    elif kind=='star':
        def strap(m,k,R,b,w,off=0.):
            c=max(60,n//m);S_=math.sin(math.pi*k/m);H_=math.cos(math.pi*k/m);X=[H_*math.tan(math.pi*i_/m) for i_ in range(-(k-1),k) if i_];under=X[1::2]
            for j in range(m):
                v=((np.arange(c)+.5)/c*2-1)*S_;A_=TAU*(j+k/2)/m+off;gap=np.ones(c)
                for u in under:gap*=ss(.022,.040,np.abs(v-u))
                for sd in(-w,w):x,y=(H_+sd)*np.cos(A_)-v*np.sin(A_),(H_+sd)*np.sin(A_)+v*np.cos(A_);add(np.hypot(x,y)*R,np.arctan2(y,x),j*petals//m,b*gap,0.)
                u_=np.linspace(-S_,S_,2*max(3,int(round(S_*R/.105)))+1)[1:-1];add(np.hypot(H_*R,u_*R),np.arctan2(H_*np.sin(A_)+u_*np.cos(A_),H_*np.cos(A_)-u_*np.sin(A_)),j*petals//m,b*1.0,1.)
                add(R*1.0,TAU*j/m+off,j*petals//m,1.6,1.)
                for u in under:x,y=H_*np.cos(A_)-u*np.sin(A_),H_*np.sin(A_)+u*np.cos(A_);add(math.hypot(x,y)*R,math.atan2(y,x),j*petals//m,.55,1.)
        K1=max(petals-3,2);strap(petals*2,K1,1.,.40,.010);strap(petals,max(petals//2-1,2),.93*math.cos(math.pi*K1/petals/2),.40,.020,math.pi/petals/2)
    elif kind=='lotus':
        L=[(petals,1.,0.),(petals,.80,.5),(max(petals-2,5),.58,.25),(max(petals-3,4),.38,.6)];j0=0;tot=sum(q[0] for q in L);m=max(46,n//(tot*4))
        for l,(c,R,off) in enumerate(L):
            for j in range(c):
                A_=TAU*(j+off)/c+.04*g.normal();k=j0+j;v=(np.arange(m)+.5)/m
                for w_,b in((-1.,1.),(1.,1.),(0.,.42),(-.5,.20),(.5,.20)):
                    vv=v if abs(w_)==1. else .10+.82*v;o.append(np.stack(np.broadcast_arrays(vv,w_+0*vv,k,b*(.38+.62*vv)*(ss(0,.12,1-vv) if abs(w_)<1 else 1.),0.,A_,R,l),1))
                o.append(np.array([[1.,0.,k,1.,1.,A_,R,l]]))
            j0+=c
        k=np.arange(24)+.5;o.append(np.stack([0*k,np.sqrt(k/24)*.10,0*k,0*k+.8,0*k+1,k*2.39996323,0*k+1,0*k+4],1))
    else:
        for j in range(petals):m=max(6,int(n*(j+1)/(petals*(petals+1)/2)));a=np.arange(m)/m*TAU+j*.4;add((j+1)/petals,a,j,1.,1.)
    o=np.concatenate(o)
    if kind=='star':o[:,2]=np.minimum((o[:,0]*petals*.999).astype(int),petals-1)
    _PT[key]=o
    if len(_PT)>8:_PT.pop(next(iter(_PT)))
    return o
def bloom(T,times,at=(0,0,-8),size=2.6,kind='lotus',petals=8,n=None,stand=False,yaw=0.,col=(GOLD,ROSE,VIOLET),light=1.,dot=1.,up=1.3,close=None,spin=.03,eye=(0,2.6,0),seed=6,high=.022,cup=1.):
    """lights that lie on the mirror and open like a flower.  times: seconds on which the petals (the rings) are open, one after the other; fewer times than petals: several open together
       kind: 'lotus' petals of thin light that stand up out of the water (cup: how steeply, 0 flat), 'rose' flat petals in three lines, 'sunflower' seeds in spirals, 'star' a woven star, 'rings'.   size: its radius, metres
       stand=True: it stands in the air, half above, and its other half is the mirror's.  up: seconds a petal takes to open.  close=(a,b): it folds again.   col: middle, half way, tips.   n: how many points (as a rule 340 seeds, 5000 for lines: thin lines need many)"""
    n=n or {'sunflower':340,'rings':260}.get(kind,5200);d=_lines(kind,n,petals,seed);k_=d[:,2].astype(int);E_=np.asarray(eye,float);t_=np.asarray(times,float).ravel();M=int(k_.max())+1;t_=t_[np.minimum(k_*len(t_)//M,len(t_)-1)];x=quint((T-t_+up)/up);ph=(np.arange(len(d))*2.399963)%TAU
    if close:x=x*(1-quint((T-close[0]-(close[1]-close[0])*.4*k_/M)/((close[1]-close[0])*.6)))
    fl=sum(swell(T,s,.10,.42)*(np.abs(t_-s)<1e-6) for s in np.unique(t_));c=np.asarray(col,float);c=np.stack([c]*3) if c.ndim==1 else c;cy,sy=math.cos(yaw),math.sin(yaw)
    if kind=='lotus':
        v,w,b,e,A_,R,l=d[:,0],d[:,1],d[:,3],d[:,4],d[:,5]+spin*T,d[:,6],d[:,7];seed_=l==4;e1=np.array([.10,.38,.80,1.12,0.])[l.astype(int)]*cup;e2=np.array([.42,.82,1.20,1.45,0.])[l.astype(int)]*cup;x_=x**.9;e1=1.35*(1-x_)+e1*x_;e2=1.95*(1-x_)+e2*x_     # how steep a petal stands at its foot and at its tip: closed it is a bud
        de=np.where(np.abs(e2-e1)<1e-3,1e-3,e2-e1);ln=R*(.42+.58*x_);rad=.07*R+ln*(np.sin(e1+de*v)-np.sin(e1))/de;hy=ln*(np.cos(e1)-np.cos(e1+de*v))/de;wd=.36*R*np.sin(np.pi*np.minimum(v,1.)**.80)**.80*(.35+.65*x_)*w*(8/max(petals,1))**.8;hy=hy+.35*np.abs(wd)**1.6;rad=np.where(seed_,w,rad);hy=np.where(seed_,.05,hy);ca,sa=np.cos(A_),np.sin(A_);wd=np.where(seed_,0,wd)
        X=(rad*ca-wd*sa)*size;Z=(rad*sa+wd*ca)*size;p_=np.asarray(at,float)+np.stack([X*cy+Z*sy,high+hy*size+.006*size*np.sin(T*.9+A_*2)*v,-X*sy+Z*cy],1);r=np.clip(np.where(seed_,0,.25+.75*v)*(.55+.45*R),0,1);bud=.10+.90*ss(0,.5,x);bud=np.where(seed_,ss(0,.3,x),bud*ss(0,.06,x))
    else:
        r,a,b,e=d[:,0],d[:,1],d[:,3],d[:,4];R=r*(.04+.96*x**1.1);A_=a+(1-x)*1.15*(1-.4*r)+spin*T;X,Y=R*np.cos(A_)*size,R*np.sin(A_)*size;p_=np.asarray(at,float)+(np.stack([X*cy,Y,-X*sy],1) if stand else np.stack([X*cy+Y*sy,high+.10*size*np.sin(np.pi*x)*r+.003*np.sin(T*1.4+r*9),-X*sy+Y*cy],1));bud=ss(0,.30,x)
    m=np.clip(r*2,0,2)[:,None];cc=np.where(m<1,c[0]+(c[1]-c[0])*m,c[1]+(c[2]-c[1])*(m-1));wave=.72+.28*np.sin(r*7-T*1.7);k=light*b*bud*(wave+1.1*fl)*np.where(e>0,.92+.08*np.sin(T*(1.2+ph*.2)+ph),1.);v_=(k>.004)&(p_[:,1]>.004)
    if not v_.any():return {}
    s_=(size/2.6)**.5*dot;ds=np.linalg.norm(np.diff(p_,axis=0,append=p_[-1:]),axis=1);ds=np.minimum(np.maximum(ds,np.r_[ds[0],ds[:-1]]),.12*size)+1e-5;ds=np.minimum(ds,np.r_[ds[:1],ds[:-1]]+1e-4);p_,k,cc,e,ds=p_[v_],k[v_],cc[v_],e[v_]>0,ds[v_];D=np.linalg.norm(p_-E_,axis=1);k=np.where(e,k,k/np.maximum(1.,1.5*np.maximum(.0042*s_,.00085*D)/ds)**.85)*np.minimum(1.,size/D/.24)**.85;o=[]
    if (~e).any():q=~e;cl_=cc[q];per=size*TAU*2.2*(petals/8)/max(q.sum(),1)*400;r_=np.maximum(.0042*s_,.00085*D[q]);o+=[rows_(p_[q],r_,(cl_*.95+.05*cl_.max(1,keepdims=True)*[1.,.95,.9])*(k[q]*.31)[:,None]),rows_(p_[q][::3],np.maximum(.026*size,.0045*D[q][::3]),cl_[::3]*(k[q][::3]*(.0075 if kind!='lotus' else .0115))[:,None])]
    if e.any():o.append(glint(p_[e],cc[e],np.full(e.sum(),.0085*s_),k[e]*.75,D[e],.8))
    j=np.arange(0,len(p_),max(1,len(p_)//28));q=p_[j].copy();q[:,1]+=.20*size;return dict(parts=np.concatenate(o),lights=np.concatenate([q,cc[j]*k[j,None]*.0019*size**2*light],1))
# ================================================================ a paper lantern, so close that one sees the fibres
_FB={}
def _fibres(seed=2,w=3072,h=1792):
    """thickness of hand made paper: long threads that lie across each other, clouds, flecks.  closed all round.  1 on average"""
    if seed in _FB:return _FB[seed]
    g=np.random.default_rng(seed);o=np.zeros((h,w),F32);SH=3
    for wd,n,am,ln in((3,900,.16,(120,420)),(2,2600,.13,(60,260)),(1,5200,.12,(30,150)),(7,90,.10,(200,520))):
        L=np.zeros((h,w),np.uint8);Q=np.zeros((h,w),F32)
        for part in range(3):
            L[:]=0
            for _ in range(n//3):
                m=int(g.integers(5,9));l=g.uniform(*ln);a=g.normal(.0,.9);b=np.cumsum(np.r_[0,g.normal(0,.22,m)]);x=np.cumsum(np.r_[g.uniform(0,w),np.cos(a+b[1:])*l/m]);y=np.cumsum(np.r_[g.uniform(0,h),np.sin(a+b[1:])*l/m]);c=int(g.integers(70,255))
                for dx in(0,-w,w):
                    if x.max()+dx>-9 and x.min()+dx<w+9:cv2.polylines(L,[np.round(np.stack([x+dx,y],1)*2**SH).astype(np.int32)],False,c,wd,cv2.LINE_AA,SH)
            Q+=cv2.GaussianBlur(L,(0,0),.7+wd*.12).astype(F32)/255*(1. if part else -.8)
        o-=Q*am*1.25
    n=g.normal(size=(h//16,w//16)).astype(F32);n=np.hstack([n[:,-8:],n,n[:,:8]]);c=sum(cv2.GaussianBlur(n,(0,0),q)*q*k for q,k in((1.2,.05),(3.,.07),(7.,.10)));c=cv2.resize(c[:,8:-8],(w,h),interpolation=cv2.INTER_CUBIC);o=1+o-o.mean()+c;f_=np.zeros((h,w),np.uint8)
    for x,y,r in zip(g.uniform(0,w,260),g.uniform(0,h,260),g.uniform(1.2,4.2,260)):cv2.ellipse(f_,(int(x),int(y)),(int(r*2),int(r)),g.uniform(0,180),0,360,255,-1,cv2.LINE_AA)
    _FB[seed]=np.clip(o-cv2.GaussianBlur(f_,(0,0),1.).astype(F32)/255*.22,.35,1.6);return _FB[seed]
_DEEP,_MID,_HOT=V(1.,.170,.014),V(1.,.350,.055),V(1.,.66,.27)
class paper:
    """L=paper(at,size=.9,unfold=(3,9),light=5.,come='below',fire=((5.,.03),(6.5,.12),(9,1.)))        once.   q=lay(dict(cam=...),L(T,eye))
       at: the middle of its rim, x y z, or f(T) (then it may float up and away).   unfold: seconds between which it opens from a flat folded ring of paper to its full height; None: it stands already
       light: the second on which the small light is inside; come: 'below' out of the water, 'above' through the crown, or f(T) giving its place in heights of the lantern from the middle of the rim; travel: seconds it is on its way
       fire: rows (second, power): .02 a red point, .1 an ember, .4 a small flame, 1 full.    run=(a,b): seconds between which the first light climbs up the paper from rim to crown
       day: the moon of that night on the paper, without words, 0 to 364, or None.   tint as for lanterns().   rows, cols: how fine the paper is laid out.   nothing of it needs the picture before"""
    def __init__(s,at=(0,.004,-2.4),size=.9,unfold=(0.,6.),light=None,come='below',travel=2.2,fire=((0.,1.),),run=None,day=None,yaw=1.35,tint=(1,1,1),pleats=8,seed=2,rows=620,cols=780,lean=.05,fibre=1.,eye=(0,.6,0)):
        s.at=at if callable(at) else (lambda t,q=np.asarray(at,float):q);s.size,s.unfold,s.light,s.come,s.travel,s.run,s.tint,s.yaw,s.lean,s.day,s.seed=size,unfold,light,come,travel,run,np.asarray(tint,float),yaw,lean,day,seed;f_=np.array(fire,float).reshape(-1,2);f_=np.vstack([[f_[0,0]-1e3,f_[0,1]],f_,[f_[-1,0]+1e3,f_[-1,1]]]);lf=PchipInterpolator(f_[:,0],np.log(np.maximum(f_[:,1],1e-4)));s.fire=lambda T:float(np.exp(lf(T)));s.pl=pleats
        A=_CA[-1];a=np.linspace(0,A,rows);s.a=a.astype(F32);ra=A-a;s.R0=np.interp(ra,_CA,_CR);s.Y0=np.interp(ra,_CA,_CY);s.R0[-1]=0;s.da=a[1]-a[0];s.tr,s.ty=np.gradient(s.R0,s.da),np.gradient(s.Y0,s.da);l=np.hypot(s.tr,s.ty);s.tr/=l;s.ty/=l
        s.belly=float(np.interp(.80,s.Y0,a));s.jb=int(np.searchsorted(a,s.belly));s.eye0=None;s.cols=cols;s.f=fibre
        s.eye=np.asarray(eye,float)
    def _lay(s,eye,p0):
        """the net of dots on the paper: close together where we look at it.  everything that belongs to the paper itself is looked up once"""
        mid=math.atan2(eye[2]-p0[2],eye[0]-p0[0]);n=s.cols;k=int(n*.80);f1=np.linspace(-1.95,1.95,k);f2=np.linspace(1.95,TAU-1.95,n-k+2)[1:-1];th=np.r_[f1,f2]+mid;th=np.r_[th,th[0]+TAU];s.th=th.astype(F32);X=V(math.sin(s.yaw),0,-math.cos(s.yaw));Z=V(math.cos(s.yaw),0,math.sin(s.yaw));s.ph=np.arctan2(np.cos(th)*Z[0]+np.sin(th)*Z[2],np.cos(th)*X[0]+np.sin(th)*X[2]).astype(F32)
        T_=_fibres(s.seed);h,w=T_.shape;u=((s.ph[None]/TAU%1)*w).astype(F32);v=(s.a[:,None]/s.a[-1]*(h-2)).astype(F32);U=np.broadcast_to(u,(len(s.a),len(th))).copy();W_=np.broadcast_to(v,U.shape).copy();pad=np.hstack([T_,T_[:,:2]]);s.fib=1+(cv2.remap(pad,U,W_,cv2.INTER_LINEAR)-1)*s.f
        N=np.load(BUILD+'paper.npy',mmap_mode='r');N=np.asarray(N,F32);q=N.shape[0];r=s.R0[:,None].astype(F32);g=cv2.remap(N,(((s.ph[None]/TAU*2+s.seed*.37)%1)*q+0*r).astype(F32),((s.a[:,None]*.9%1)*q+0*s.ph[None]).astype(F32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);s.thick=g[...,0];s.wr=g[...,1:3]
        a4=s.ph[None]*.63661977;se=np.abs(a4-np.floor(a4)-.5)*2*np.maximum(r,.02)*.785;s.seam=1-.42*ss(.012,.005,se)*(1-.35*ss(.0032,.0012,np.abs(se-.0085)));s.seam=(s.seam*(1-.24*ss(.0045,.002,np.abs(s.Y0[:,None]-.60)))).astype(F32);s.st=(1-.22*ss(.0022,.0008,np.abs(se-.016))*(np.sin(s.a[:,None]*420)>-.2)).astype(F32)
        s.ink=None
        if s.day is not None:
            f_=BUILD+'plain.npy';D=np.load(f_ if os.path.exists(f_) else BUILD+'decals.npy',mmap_mode='r');D=np.asarray(D[s.day%len(D)],F32)/127.5;n_=D.shape[0];pf=s.ph*.31830989;pf=pf-np.floor(pf);u=(.5-pf)*math.pi*.352/.56+.5;v=(.875-s.Y0)/.56;U=np.broadcast_to((u*n_-.5)[None],s.fib.shape).astype(F32).copy();W_=np.broadcast_to((v*n_-.5)[:,None],s.fib.shape).astype(F32).copy();s.ink=cv2.remap(D,U,W_,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=1.)
        m,n=s.fib.shape;i_=(np.arange(m-1)[:,None]*n+np.arange(n-1)[None]).ravel();s.I=np.concatenate([np.stack([i_,i_+n,i_+1],1),np.stack([i_+1,i_+n,i_+n+1],1)]).astype(np.uint32).ravel();s.eye0=eye.copy()
    def shape(s,T):
        """radius and height of every dot of the paper, in heights of the lantern; and how far each place has opened"""
        a=s.a[:,None];th=s.th[None]
        if s.unfold is None:o=np.ones((len(s.a),len(s.th)),F32)
        else:t0,t1=s.unfold;x=(T-t0)/(t1-t0);lag=.55;o=quint(x*(1+lag+.05)-lag*(1-s.Y0[:,None])-.007*(1+np.sin(th*1.+s.seed))).astype(F32)
        jb=s.jb;p_=s.belly/s.pl;w=np.sin(TAU*a/p_)*7.;zig=np.tanh(w);win=ss(0,.35*p_,a)*ss(s.belly,s.belly-.35*p_,a);tilt=-(math.pi/2*.972)*(1-o)**.85*zig*win-(1-win)*0.
        c,si=np.cos(tilt),np.sin(tilt);dr=s.tr[:,None]*c+s.ty[:,None]*si;dy=s.ty[:,None]*c-s.tr[:,None]*si;lie=ss(s.belly*.97,s.belly*1.08,a);dy=dy*(1-lie*(1-o)*.93)*(1-.62*(1-o)*(1-lie));r=s.R0[0]+np.cumsum(dr,0)*s.da;y=np.cumsum(dy,0)*s.da
        q=s.R0/s.R0[jb];rb=r[jb:jb+1];r[jb:]=rb*q[jb:,None];ce=ss(.16,.0,s.R0)[:,None]*(s.Y0>.8)[:,None];y=y*(1-ce)+y.mean(1,keepdims=True)*ce;y=y+(1-o)*ss(.0,.3,r)*.006*np.sin(3*th+s.seed)*ss(0,.5*p_,a)+.004
        return np.maximum(r,1e-5).astype(F32),y.astype(F32),o,zig
    def spot(s,T):
        """where the small light is, in heights of the lantern"""
        wick=V(0,.085,0)
        if s.light is None:return wick,1.
        if callable(s.come):return np.asarray(s.come(T),float),float(ss(s.light-.10,s.light+.10,T))
        u=float(quint((T-s.light+s.travel)/s.travel));y=(-.55*(1-u)+.085*u) if s.come=='below' else (2.1*(1-u)+.085*u);w=.10*(1-u);return V(w*math.sin(T*2.1),y,w*math.cos(T*1.7)),1.
    def __call__(s,T,eye=None):
        eye=s.eye if eye is None else np.asarray(eye,float);p0=np.asarray(s.at(T),float)
        if s.eye0 is None or np.linalg.norm(unit((eye-p0)*[1,0,1])-unit((s.eye0-p0)*[1,0,1]))>.5:s._lay(eye,p0)
        S=s.size;r,y,o,zig=s.shape(T);c,si=np.cos(s.th)[None],np.sin(s.th)[None];sway=s.lean*(math.sin(T*.63+1)*.6+.4*math.sin(T*1.13))*y;X=np.stack([r*c+sway,y,r*si+sway*.4],2)
        da=np.empty_like(X);da[1:-1]=X[2:]-X[:-2];da[0]=X[1]-X[0];da[-1]=X[-1]-X[-2];dt=np.stack([-si+0*r,0*r,c+0*r],2);N=np.cross(dt,da);N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12;N=-N                                                       # outwards
        up=da/(np.linalg.norm(da,axis=2,keepdims=True)+1e-12);Nb=N+dt*(s.wr[...,:1]*.11)+up*(s.wr[...,1:]*.11)*1.;Nb/=np.linalg.norm(Nb,axis=2,keepdims=True)
        L,_=s.spot(T);f_=s.fire(T);fl=.6*math.sin(T*9+s.seed*1.7)+.4*math.sin(T*14.3+s.seed);e=(eye-p0)/S;l=X-L.astype(F32);d2=(l*l).sum(2);ld=l/np.sqrt(d2+1e-9)[...,None];ct_=(ld*N).sum(2);cb=(ld*Nb).sum(2);Yc=y
        top=float(y[-1,0]);inside=float(ss(top+.10,top-.03,L[1]))*float(ss(-.12,.0,L[1])*.65+.35);thin=np.clip(s.fib*(.55+.45*s.thick),.25,2.)*s.seam*s.st
        fold=np.exp(-((np.abs(((s.a/(s.belly/s.pl))*2+.5)%1-.5)*(s.belly/s.pl)/2)/.0032)**2)[:,None]*(s.a<s.belly*1.01)[:,None]                   # the creases stay in the paper
        thin=thin*(1-fold*(.075+.36*(1-o)))*(.60+.40*o);near=(.25+.75*np.abs(ct_))/(d2+.030);body_=near*.034+.155*np.exp(-Yc*2.)+.030
        q=X-e.astype(F32);q/=np.linalg.norm(q,axis=2,keepdims=True)
        # the fire itself, blurred by the paper: how near each look passes to it
        Lf=L+V(0,.030+.035*min(f_,1.),0);w=(e-Lf).astype(F32);t_=-(q@w);pc=(w+q*t_[...,None])*V(1,.52,1).astype(F32);fd=np.sqrt((pc*pc).sum(2));gl=np.exp(-fd*fd/.0040)*1.1+np.exp(-fd/.060)*.55
        run=1.
        if s.run:h=mix(-.10,1.25,float(quint((T-s.run[0])/(s.run[1]-s.run[0]))));v=s.a[:,None]/s.a[-1]+.035*np.sin(3*s.th[None]+1)+.02*np.sin(7*s.th[None]);run=ss(h+.10,h-.14,v)*(1+.8*np.exp(-((v-h+.10)/.07)**2)*float(ss(1.25,1.,h)))
        br=(body_*(1-1.05*(cb-ct_))+gl*.62)*thin*(f_*inside*(.92+.16*fl)*.62)*run
        ink=s.ink
        if ink is not None:lit=np.maximum(ink-1,0);sh=np.where(ink<1,np.maximum(ink,.02)**1.25,1+lit*1.75)
        k=np.clip(br*1.25,0,1)[...,None];hue=np.where(k<.5,_DEEP+(_MID-_DEEP)*(k*2),_MID+(_HOT-_MID)*(k*2-1))*s.tint
        if ink is not None:hue=hue+(V(1.,.90,.74)-hue)*(np.clip(lit*1.05,0,1)*.62)[...,None];br=br*sh
        C_=hue*br[...,None]
        out=1-inside if L[1]>.2 else 0.                                                              # while it still floats above, it shines on the paper from outside
        if out>0:C_=C_+(np.maximum(-cb,0)/(d2+.02)*.030*out*f_*np.clip(s.fib,.4,1.5))[...,None]*V(1.,.66,.34)*s.tint
        hu=(.5+.5*Nb[...,1])[...,None];amb=np.array([.006,.005,.014])*(1-hu)+np.array([.010,.009,.026])*hu;ab=.40*(1+1.1*(1-np.clip(s.fib,.4,1.5)))*(1-.45*fold)*(.70+.30*s.thick)*(.35+.65*s.seam)
        if ink is not None:ab=ab*np.minimum(ink,1.15)
        moon=np.maximum(Nb@unit(V(-.62,.55,-.35)),0)[...,None]*V(.030,.0125,.019)+np.maximum(Nb@unit(V(.45,.80,.40)),0)[...,None]*V(.0135,.0125,.0225);C_=C_+(amb+moon*np.exp(-np.minimum(br*95,40))[...,None])*ab[...,None];rim=ss(.026,.020,s.a)[:,None,None];C_=C_*(1-rim)+(amb*.4+V(.10,.055,.022)*(f_*inside*.5))*rim
        n=X.shape[0]*X.shape[1];V_=np.zeros((n,14),F32);V_[:,:3]=X.reshape(-1,3)*S+p0;V_[:,3:6]=N.reshape(-1,3);V_[:,6:9]=np.maximum(C_,0).reshape(-1,3);V_[:,10]=1.
        gl_=dict(bodies=[bodies.body(V_,s.I,[bodies.mat(.9,0.,0.,1000.)],key=(0,1,0,1.008,1.008,1.008),bl=0.,amb=0.,ss=2)])
        op=float(o.mean());P_L=p0+L*S;col=V(1.,.5,.17)*s.tint;po=.085*f_*S*S*(.35+.65*op);gl_['lights']=np.array([[P_L[0],max(abs(P_L[1]),.03)+.05,P_L[2],*(col*po)]])
        if s.light is not None and T<s.light+.4:                                                       # the small light on its way
            D=float(np.linalg.norm(eye-P_L));k_=float(ss(s.light-s.travel,s.light-s.travel+.5,T)*ss(s.light+.4,s.light-.1,T));g_=glint(P_L[None]*[1,1,1],GOLD[None],np.array([.010*S]),np.array([k_]),np.array([D]),1.3)
            if P_L[1]>0:gl_['parts']=g_
            else:gl_['partsU']=g_
        return gl_
# ================================================================ a star in a drop
def dropstar(T,at=(0,.30,-.4),r=.016,col=ICE,power=1.,eye=(0,.3,0),net=1.,seed=1,grow=None,more=None):
    """a small star inside a drop of water that hangs in the air (or rises: at may be f(T)); the whole night stands upside down in it.
       r: radius in metres (.012 to .03).  camera 15 to 40 cm away, focus on it, K 3 to 6.   col, power: the star.  net: the light it throws through the drop on the water.  grow=(a,b): the star lights up in it between a and b
       more: rows (x,y,z,radius) of further drops"""
    p_=np.asarray(at(T) if callable(at) else at,float);E_=np.asarray(eye,float);D=float(np.linalg.norm(p_-E_));g=1. if grow is None else float(quint((T-grow[0])/(grow[1]-grow[0])));w=T*.9+seed;B=np.zeros((1,11),F32);ax=unit(V(.10*math.sin(w*.7),1,.10*math.cos(w*.6)));B[0]=[*p_,*ax,r,1+.035*math.sin(w*2.3),.010,w*.8,1.]
    if more is not None and len(more):m=np.asarray(more,float).reshape(-1,4);b=np.zeros((len(m),11),F32);b[:,:3]=m[:,:3];b[:,4]=1;b[:,6]=m[:,3];b[:,7]=1+.03*np.sin(T*1.7+m[:,0]*50);b[:,8]=.01;b[:,9]=m[:,0]*90;b[:,10]=1;B=np.concatenate([B,b])
    c=np.asarray(col,float);k=power*g*(1+.08*math.sin(T*1.31)+.05*math.sin(T*2.3));s_=p_+r*V(.10*math.sin(T*.8),.06*math.sin(T*1.1)-.04,.10*math.cos(T*.7));o=[]
    if k>.003:
        f_=unit(E_-p_);rt=unit(np.cross(V(0,1,0),f_));up=np.cross(f_,rt);q=s_[None]
        for rr,a in((.045,2.6),(.11,.55),(.30,.045),(.80,.006)):o.append(rows_(q,r*rr,(c*.55+.45*c.max()*V(1,.98,1) if rr<.1 else c)[None]*(k*a)))
        n=260;a=np.arange(n)/n*TAU;th=.5+.5*np.sin(a*3+T*.7+seed)*np.sin(a*7-T*.5);R=r*.905;x=p_+(np.cos(a)[:,None]*rt+np.sin(a)[:,None]*up)*R+f_*r*.3;o.append(rows_(x,r*.026,c[None]*(k*.034*(.10+.9*th**2.2))[:,None]))                         # its light runs round inside the skin of the drop
        m=9;a=np.arange(m)*TAU/m+.3*np.sin(T*.23+np.arange(m));ln=.34+.14*np.sin(T*.9+np.arange(m)*2.4)
        for j in range(m):v=np.linspace(.05,ln[j],40);x=s_+(math.cos(a[j]+T*.05)*rt+math.sin(a[j]+T*.05)*up)*(v*r)[:,None];o.append(rows_(x,r*.012,c[None]*(k*.10*(1-v/ln[j])**2)[:,None]))
    out=dict(beads=B,envat=p_,lights=np.array([[p_[0],max(p_[1],.03),p_[2],*(c*k*.0045*(r/.016)**2)]]));P_=np.concatenate(o) if o else None
    if P_ is not None:out['parts']=P_
    return out
