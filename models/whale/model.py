"""the whale close up, and her calf.   needs the painter with painter2.patch in it (see NOTES.md; with an older one she is drawn too, but with the wrong skin, and says so)
     from model import whale,calf,pair,runoff,wet_since
     moment: whales=[whale(T,way,d,scale,stroke,amp=,roll=,glow=,wave=,lit=)]      the same arguments as kit.whale, and more: see whale()
   see NOTES.md"""
import sys,os,math,ctypes as ct,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));ENG=os.environ.get('NIGHTSHOW_ENGINE') or os.path.normpath(HERE+'/../../nightshow/engine')
if 'stage2' not in sys.modules:sys.path.insert(0,ENG)
import stage2 as S2_
from stage2 import levi,C,P as ptr,whale_mesh,world2whale
WA=levi.WA;unit=WA.unit;TAU=math.tau;HP=math.pi/2;F32=np.float32
if not hasattr(C,'leviathan_version'):print('whale: this painter is older than her skin.  cd nightshow/engine && patch -p1 < ../../models/whale/painter2.patch && sh build.sh',file=sys.stderr)
NEW=hasattr(S2_.Stage2,'near_whale');EYE_S,EYE_T=WA.EYE_S,WA.EYE_T
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
class LMap(ct.Structure):_fields_=[('p',ct.c_void_p*12),('w',ct.c_int),('h',ct.c_int),('n',ct.c_int),('wrap',ct.c_int)]+[(k,ct.c_float) for k in('u0','ku','v0','kv','texel','pad')]
# ═════ what the two of them look like
MOTHER=dict(calf=False,f=lambda s:s,arm=1.,armw=1.,knob=1.,fluke=1.,eye=.98,at=(EYE_S,EYE_T),corner=-1.30,folds=.74,dark=0.,along=1.,prm=dict(stars=1.,relief=1.,scars=.6),barn=True)
# the calf is an animal of its own: its head is short and round, so the places s along it lie closer together.  HX: how many metres one step of s is worth
_g=np.linspace(-4.86,15,2487);HL=2.05;_hp=lambda s:np.clip((s+4.86)/3.86,0,1)*HP                    # 0 the tip of the nose, a quarter turn at the corner of the mouth
_d=np.where(_g<-1.,HL*HP/3.86*np.sin(_hp(_g))**.92,np.interp(_g,[-1.,1.2,4.,7.,9.5,15],[HL*HP/3.86,.68,.56,.50,.46,.46]));_F=np.r_[0,np.cumsum((_d[1:]+_d[:-1])*.5*np.diff(_g))];_F-=np.interp(0,_g,_F)
CALF=dict(calf=True,f=lambda s:np.interp(s,_g,_F),arm=.60,armw=.86,knob=.35,fluke=.66,eye=2.30,at=(-1.40,HP-.47),corner=-1.62,folds=.42,dark=1.,along=.80,prm=dict(stars=.8,relief=.55,scars=0.),barn=False)
CORNER=lambda look:look['corner']
# ═════ her cross section: the same curves as the engine's skin(), without the painted grooves (those are sculpted now)
def spread(a,b,n,dens):
    """n places from a to b, closer together where dens is high"""
    g=np.linspace(a,b,4001);c=np.r_[0,np.cumsum((dens(g[1:])+dens(g[:-1]))*.5)];return np.interp(np.linspace(0,c[-1],n),c,g)
class Rows:
    """everything about her that depends only on the place along her, s"""
    def __init__(s,sv,calf=False):
        s.s=sv;s.calf=calf;x=s.x=-sv;s.o=WA.outline(sv).T.copy();w,top,mid,bot=s.o
        if calf:                                                                                   # round and short, a small throat, a thick tail
            k=ss(-1.5,1.5,sv);q=1+.30*ss(6.,10.,sv)*ss(13.8,12.9,sv)
            for v in(w,top,bot):v*=q
            I=lambda *kv:_pc([p[0] for p in kv],[p[1] for p in kv],sv);u=_hp(sv);si=np.sin(u);b=ss(-1.05,.6,sv)
            line=I((-4.86,-.44),(-4.2,-.50),(-3.4,-.555),(-2.6,-.52),(-2.1,-.44),(-1.62,-.33),(-1.2,-.34),(0,-.52),(1.5,-.70))      # her mouth goes up at the corner
            mid[:]=line*(1-b)+mid*b;wi=1.78*si**.80;w[:]=wi*(1-b)+w*1.05*b;top[:]=(-.44+1.62*si**.72)*(1-b)+top*(1.13+.16*np.exp(-((sv-.7)/1.1)**2))*b;bot[:]=(-.44-1.16*si**.80)*(1-b)+(bot*.84+.13*np.exp(-((sv-2.2)/1.5)**2))*b
            s.yu=w.copy();s.yl0=w.copy();s.zu=mid.copy();s.zl0=mid.copy();o=ss(-1.62,-2.5,sv);s.k=o*np.sin(np.clip(u,0,HP))**.35*2.0;s.w=w;s.mid=mid
            e=o*ss(-4.86,-4.3,sv);s.yuc=s.yu-.02*e;s.ylc=s.yl0+.012*e;s.zuc=s.zu+.020*e;s.zlc=s.zl0-.018*e;s.yu1=s.yu-.03*e;s.yl1=s.yl0+.01*e;s.zu1=s.zu+.13*e;s.zl1=s.zl0-.20*e
            s.top0=top.copy();s.bot0=bot;s.tip=None;s.sag=None;s.narrow=.16*np.clip(ss(-1.,-2.6,sv),0,1)
            d=.62
        else:
            s.yu1,s.zu1,s.yl1,s.zl1=WA.lips(sv,0.);f_=np.sqrt(np.clip(1-np.clip((x-4.42)/.44,0,1)**2.4,0,1));s.yu1,s.yl1=s.yu1*f_,s.yl1*f_;s.k=(WA.lips(sv,1.)[3]-s.zl1)/-math.sin(math.radians(1.)) # what a degree of open mouth does
            # singing: the mouth is a long leaf.   the upper lip rises in one bow from the corner and comes down again to the front, where the lips meet in a round end
            a=ss(1.18,1.45,x);b=np.sqrt(np.clip(1-np.clip((x-3.70)/1.16,0,1)**2.2,0,1));gz=lambda k,v:_soft(_pc(k,v,x),x)
            zu=gz([1.0,1.25,1.5,1.8,2.15,2.55,2.95,3.35,3.75,4.15,4.5,4.86],[-.47,-.41,-.325,-.13,.13,.325,.385,.35,.25,.11,-.02,-.10]);zl=gz([1.0,1.25,1.5,1.9,2.4,3.0,3.6,4.1,4.86],[-.47,-.42,-.425,-.465,-.515,-.555,-.59,-.615,-.63]);me=-.44+.05*ss(3.7,4.86,x)
            zu=me+(zu-me)*b;zl=me+(zl-me)*b;s.zu1=s.zu1*(1-a)+zu*a;s.zl1=s.zl1*(1-a)+zl*a;s.k=s.k*(1-.94*(1-b))
            # calm: her lips lie almost on each other along one soft line that goes up a little at its end; a thread of light stays between them
            c=ss(1.02,1.40,x);line=_pc([.9,1.05,1.2,1.35,1.5,1.75,2.2,2.8,3.4,3.9,4.4,4.86],[-.483,-.447,-.424,-.416,-.430,-.478,-.545,-.565,-.525,-.455,-.395,-.375],x);gp=.050*ss(1.42,2.2,x)*(1-.55*ss(3.6,4.7,x))*ss(4.86,4.55,x)
            yc=_pc([1.0,1.3,1.8,2.2,2.6,3.0,3.4,3.8,4.2,4.5,4.7,4.86],[1.67,1.655,1.61,1.555,1.46,1.33,1.165,.99,.83,.73,.68,.66],x)*np.sqrt(np.clip(1-np.clip((x-3.95)/.91,0,1)**2.6,0,1))
            s.yuc=s.yu1*(1-c)+(yc-.045*ss(1.5,2.2,x)*ss(4.86,4.2,x))*c;s.ylc=s.yl1*(1-c)+yc*c;s.zuc=s.zu1*(1-c)+(line+gp)*c;s.zlc=s.zl1*(1-c)+(line-gp)*c
            s.w=w;s.mid=mid;t=np.array([WA.arch(min(max(q,0),4.5)) for q in x])+.12+.05*np.exp(-((x-1.1)/.5)**2)-np.clip(x-4.45,0,1)*.35+.035*np.clip((x-3.9)/.4,0,1);j=ss(.35,1.45,x);s.top0=top*(1-j)+t*j;s.tip=np.clip((x-4.44)/.42,0,1);s.chin=np.sqrt(np.clip(1-np.clip((x-4.12)/.74,0,1)**2.2,0,1));s.bot0=bot
            s.sag=-.30*np.clip((x-.2)/1.5,0,1)*np.clip((4.95-x)/.7,.10,1)-.16*np.clip((3.6-x)/2,0,1)*np.clip(x/1.,0,1);s.narrow=.42*np.clip((x-.9)/1.6,0,1);d=1.
        s.fin=(np.exp(-((sv-7.35)/.34)**2)*.24+np.exp(-((sv-7.0)/.9)**2)*.09+np.exp(-((sv-7.62)/.16)**2)*.16)*d
        s.puff=np.exp(-((sv-2.6)/2.9)**2)
    def pose(s,gape=0.,breath=0.,sing=1.):
        g=-math.sin(math.radians(gape));m=lambda a,b:a+(b-a)*sing;s.yu=m(s.yuc,s.yu1);s.zu=m(s.zuc,s.zu1);s.yl=m(s.ylc,s.yl1);s.zl=m(s.zlc,s.zl1)+s.k*g
        if s.calf:s.top=s.top0;s.bot=np.minimum(s.bot0,s.zl-.30*np.sqrt(np.clip((s.s+4.86)/1.5,0,1)))
        else:s.top=s.zu+(s.top0-s.zu)*np.sqrt(np.clip(1-s.tip*s.tip,0,1));s.bot=np.minimum(s.bot0,s.zl+s.sag);s.bot=s.zl+(s.bot-s.zl)*s.chin
        s.br=breath*s.puff;s.gap=np.maximum(s.zu-s.zl,0);return s
def _soft(v,x,w=.10):
    """takes the last corners out of a line"""
    k=np.exp(-((x[:,None]-x[None])/w)**2)*np.abs(np.gradient(x))[None];return k@v/k.sum(1)
def _pc(k,v,x):
    from scipy.interpolate import PchipInterpolator as Pc
    return Pc(k,v)(np.clip(x,k[0],k[-1]))
def section(r,th):
    """(m,n) points y,z round her at the angles th (m,): 0 back, pi/2 lips, pi belly.  up: th<=pi/2.   and how far the dorsal fin leans back"""
    a=np.abs(th)[:,None];c,q=np.abs(np.cos(a)),np.abs(np.sin(a));sg=np.where(np.sin(th)>=0,1.,-1.)[:,None]
    if np.abs(th).max()<=HP+1e-6:
        fin=r.fin*np.exp(-(q/.16)**2);y=r.yu*q**.95*(1-r.narrow*c**1.6);z=r.zu+(r.top-r.zu)*c**1.02+fin;lean=fin**1.5*.75
    else:y=r.yl*q**.72;z=r.zl+(r.bot-r.zl)*c-c*.13*r.br;lean=None
    return y*sg*(1+.045*r.br),z,lean
def lay(P,R,y,z,lean=None):
    X=P[None].astype(F32)+y[...,None].astype(F32)*R[None,:,:,1].astype(F32)+z[...,None].astype(F32)*R[None,:,:,2].astype(F32)
    if lean is not None:X-=lean[...,None].astype(F32)*R[None,:,:,0].astype(F32)
    return np.ascontiguousarray(X)
# ═════ fins
KNOB=np.array([.150,.235,.33,.425,.515,.60,.68,.752,.815,.868,.912,.948])                             # the knuckles along the front edge of a flipper
def _wingshape(K,knob=1.):
    """front edge, back edge, half thickness of a flipper, K 0 shoulder .. 1 tip"""
    k=[0,.10,.30,.50,.68,.82,.92,1.];lead=_pc(k,[.46,.48,.53,.50,.38,.19,-.02,-.24],K);tail=_pc(k,[-.62,-.60,-.61,-.655,-.685,-.67,-.60,-.44],K);thk=_pc([0,.12,.2,.38,.6,.85,1.],[.42,.33,.265,.20,.130,.075,.050],K)
    kn=sum((.052*(1-.40*q))*np.exp(-np.abs((K-q)/(.021*(1.1-.35*q)))**2.) for q in KNOB)*ss(1.,.90,K)*knob;tail=tail+.010*np.sin(K*41+1)*ss(.2,.4,K)*ss(.9,.7,K)*knob;return lead+kn*(1.05-.5*K),tail,thk,kn,np.sqrt(np.clip(1-np.clip((K-.84)/.16,0,1)**2.1,0,1))
def _wingframe(cv,J,t,k_):
    e=np.zeros((len(t),3));F=np.zeros((len(t),3,3))
    for i,q in enumerate(t):e[i],F[i]=cv.at(q*k_)
    p,Rv=J['v'][WA.NC+2];out=-F[:,:,0];fr=F[:,:,1];fr=fr*np.sign(fr[2]@Rv[:,0]);return e,out,fr,np.cross(out,fr)
def wing(cv,sgn,J,t,a,k_=1.,kw=None,knob=1.):
    """a flipper.  t (n,) metres from the shoulder, a (m,) round it: 0 the front edge, pi the back edge, sin>0 on top.  k_ how long, kw how wide.   gives points (m,n,3), k, thickness"""
    kw=k_ if kw is None else kw;k=t/5.15;K=np.clip(k,0,1);lead,tail,thk,kn,end=_wingshape(K,knob);e,out,fr,n_=_wingframe(cv,J,t,k_);c,q=np.cos(a)[:,None],np.sin(a)[:,None];mid=(lead+tail)/2;hw=(lead-tail)/2*end;w=ss(.03,.30,K)
    x=np.sign(c)*np.abs(c)**(1-.08*w);prof=np.sqrt(np.clip(1-x*x,0,1))*np.sign(q)*(1+w*((.66+.34*x)*(.16+.84*ss(-1.08,-.05,x))-1));bump=1+.55*np.clip(kn/.055,0,1)*np.exp(-((x-.80)/.24)**2);th=prof*thk*bump*(.25+.75*end)*end**.35
    return (e[None]+(mid+hw*x)[...,None]*kw*fr[None]+(th*kw)[...,None]*n_[None]).astype(F32),k,np.abs(th)*2
class Shoulder:
    """how a flipper grows out of her: near the root both skins are laid on one common soft surface, so that there is no edge between them"""
    def __init__(s,cv,J,k_,kw,k):
        s.t=np.linspace(-.42/k_,min(2.6/k_,5.),64);lead,tail,thk,_,_=_wingshape(np.clip(s.t/5.15,0,1),0.);e,s.out,s.fr,s.n=_wingframe(cv,J,s.t,k_);s.c=e+((lead+tail)/2*kw)[:,None]*s.fr;s.a=(lead-tail)/2*kw;s.b=thk*kw;s.k_=k_;s.k=k
        from scipy.spatial import cKDTree;s.tree=cKDTree(s.c)
    def wing(s,X):
        """distance to the flipper, and outwards from it"""
        i=s.tree.query(X)[1];dt=(s.t[1]-s.t[0])*s.k_;x=i.astype(float)
        for _ in range(3):x=np.clip(x,0,len(s.t)-1.001);j=x.astype(int);f=(x-j)[:,None];L=lambda A:A[j]*(1-f)+A[j+1]*f;x=x+((X-L(s.c))*L(s.out)).sum(1)/dt*.95      # the place on its middle line that is level with X, the same whichever corner was nearest
        x=np.clip(x,0,len(s.t)-1.001);j=x.astype(int);f=(x-j)[:,None];L=lambda A:A[j]*(1-f)+A[j+1]*f;c,fr,n=L(s.c),L(s.fr),L(s.n);a,b=L(s.a[:,None])[:,0],L(s.b[:,None])[:,0]
        D=X-c;u=(D*fr).sum(1);v=(D*n).sum(1);k0=np.sqrt((u/a)**2+(v/b)**2)+1e-6;gu,gv=u/a**2,v/b**2;k1=np.sqrt(gu**2+gv**2)+1e-6;return k0*(k0-1)/k1,(gu/k1)[:,None]*fr+(gv/k1)[:,None]*n
    def body(s,P,N):
        from scipy.spatial import cKDTree
        T=cKDTree(P)
        def f(X):
            d,i=T.query(X,k=4);w=1/(d*d+4e-4);w/=w.sum(1,keepdims=True);n=(w[...,None]*N[i]).sum(1);return (w*((X[:,None]-P[i])*N[i]).sum(2)).sum(1),unit(n)
        return f
    def lift(s,X,N,fb,own):
        """moves places X outwards along N until they lie on the common surface.   gives how far, how near the seam they are (1 on it and beyond), and which way the common surface looks there"""
        d=np.zeros(len(X));k=s.k
        for _ in range(7 if own=='body' else 4):
            x=X+N*d[:,None];db,nb=(d,N) if own=='body' else fb(x);dw,nw=s.wing(x) if own=='body' else (d,N);h=np.clip(.5+.5*(db-dw)/k,0,1);F=db*(1-h)+dw*h-k*h*(1-h);n=unit(nb*(1-h)[:,None]+nw*h[:,None]);d=np.clip(d-F/(1. if own=='body' else np.maximum((n*N).sum(1),.45)),0,k*.42)      # her own skin goes out in short safe steps, so it never jumps
        h=h if own=='body' else 1-h;return d*(1-.85*ss(.60,1.,h))-.07*ss(.50,.64,h),np.clip(2*h,0,1),unit(N*(1-(v:=ss(-.88,-.35,(nb*nw).sum(1))[:,None]))+n*v)
def flukes(c,flex,lift,pitch,r,a,k_=1.):
    """the tail, two leaves with a notch between them.  r (n,) 0 root 1 tip, a (m,) 0 front edge 1 back edge.   four sheets (4,m,n,3): right top, right under, left top, left under; and thickness (m,n)"""
    from scipy.interpolate import PchipInterpolator as Pc
    p,F=c.at(13.22);F=F@WA.rot('y',pitch);x,y,z=F[:,0],F[:,1],F[:,2];k=[0,.10,.30,.50,.70,.88,1.];le=Pc(k,[.72,.36,-.04,-.47,-1.00,-1.50,-1.82]);tr=Pc([0,.04,.10,.20,.34,.50,.70,.88,1.],[-.66,-.70,-.83,-1.05,-1.24,-1.35,-1.50,-1.75,-2.03]);r_=r**.92;a=a[:,None];en=np.sqrt(np.clip(1-np.clip((r_-.90)/.10,0,1)**2.2,0,1))
    A=a+.05*np.sin(a*9+r_[None]*3)*a*(1-a)*2.;l1,l2=le(r_),tr(r_);lm=l1*.35+l2*.65;l1,l2=lm+(l1-lm)*en,lm+(l2-lm)*en;lx=l1[None]*(1-A)+l2[None]*A;w=ss(.70,1.,A)*ss(.12,.32,r_)*ss(1.,.7,r_);lx=lx+(.022*np.sin(r_*23)+.013*np.sin(r_*41+1))[None]*w
    ey=2.75*(r_+.035*np.sin(r_*math.pi))[None]*np.ones_like(lx);Z=lift*r_+flex*r_**2*1.3+.06*np.sin(r_*4.2);A_=np.clip(A,0,1);th=.150*(np.sqrt(A_)*(1-A_)*2.4)*(1-r_)[None]**1.1*(1-.3*r_)[None]+.018*np.sqrt(np.clip(A_*14,0,1))*np.sqrt(np.clip((1-A_)*14,0,1))*en[None]
    q=np.clip(1-r_/.13,0,1)[None]**1.6;lx=lx*(1-q)+(.85-1.25*a)*q;ey=ey+.05*q;L=[]
    for g in(1,-1):
        for side in(1,-1):t=th*(1-q)+.13*np.sin(np.clip(a,0,1)*math.pi)*q;L.append(p+(lx*k_)[...,None]*x+(g*ey*k_)[...,None]*y+((Z[None]+side*t)*k_)[...,None]*z)
    return np.stack(L).astype(F32),th*2*(1-q)+.26*q
# ═════ round the eye: a (tailwards) and b (up) are metres on her skin
SA,ST=1.00,1.30                                                                                    # metres a step of s and of th is worth there (the mother)
def reach_(phi,cf=False):
    """how far the finer patch of skin goes, in each direction"""
    d=lambda c,w:np.exp(-(np.angle(np.exp(1j*(phi-c)))/w)**2);return .335-.055*d(4.4,.9) if cf else .52-.245*d(3.96,.62)-.05*d(4.7,.8)
def opening(phi,o,ez=1.,cf=False):
    """the edge of the lids.  o 0 shut 1 open.   round and kind: the upper lid is lifted, most of all at its outer end (cos>0, tailwards), the lower one lies in a soft bow"""
    wx,u,l,lift,t=(.150,.106,.104,.10,-.05) if cf else (.158,.100,.080,.17,-.075)
    c,s=np.cos(phi),np.sin(phi);up=s>0;bu=-.056+(.056+u)*o;bl=-.050-(l-.050)*o;x=wx*c;y=np.where(up,bu*np.abs(s)**1.04*(1+lift*c),0)+np.where(~up,bl*np.abs(s)**1.08,0)
    y=np.where(up&(bu<0),-np.abs(y),y);return (x*math.cos(t)-y*math.sin(t))*ez,(x*math.sin(t)+y*math.cos(t))*ez
RB=.205;OUTB=.052                                                                                  # the ball, and how far it stands out of her
def ballh(a,b,ez=1.):R=RB*ez;return np.sqrt(np.clip(R*R-a*a-b*b,(.35*R)**2,None))-R+OUTB*ez
def lidh(phi,t,o,cf=False):
    """how the folds round the eye stand out.  t 0 the edge of the lid, 1 where the patch ends"""
    up=ss(-.05,.80,np.sin(phi));dn=ss(-.05,.80,-np.sin(phi));sd=1-np.maximum(up,dn);w=.010*np.sin(phi*3+1)+.012*np.sin(phi*5+2);T=t+(w+.075*np.cos(phi)*up)*ss(.08,.4,t)
    g=lambda c,s_:np.exp(-((T-c)/s_)**2);cut=lambda c,s_:np.exp(-np.abs((T-c)/s_)**1.6)
    if cf:return (up*(.052*g(.13,.12)-.020*cut(.32,.05)+.030*g(.50,.15))+dn*(.030*g(.12,.11)-.006*cut(.27,.05)+.010*g(.42,.14))+sd*.034*g(.13,.12)+.030*g(.28,.26))*ss(1.,.72,t)      # one soft fold over the calf's eye, nothing hanging
    h=up*(.050*g(.10,.10)-.030*cut(.235,.030)+.040*g(.33,.085)-.024*cut(.455,.030)+.024*g(.56,.10)-.012*cut(.70,.03))+dn*(.026*g(.09,.085)-.013*cut(.20,.028)+.015*g(.30,.08)-.010*cut(.42,.030)+.009*g(.54,.09)-.004*cut(.66,.03))+sd*(.030*g(.12,.11)-.012*cut(.27,.03)+.014*g(.40,.10))
    return (h+.030*g(.28,.26))*ss(1.,.72,t)
class Body:
    """one animal, ready to be posed.  fine 1: 0.74 million triangles, for the film; 2: 2.7 million, for the whole picture high; 0: 0.25 million, small and far"""
    def __init__(s,look,fine=1,pack=None,bare=False):
        s.look=look;s.fine=fine;cf=look['calf'];q={0:.55,1:1.,2:1.95}[fine];n_=lambda v:int(round(v*q))
        s.sv=spread(WA.OUT[0,0],13.80,n_(500),lambda s_:.55+1.35*ss(.9,-.2,s_)+(3 if cf else 5)*np.exp(-((s_+4.86)/(.3 if cf else .06))**2)+1.0*np.exp(-((s_-look['at'][0])/.55)**2)+.9*np.exp(-((s_-7.45)/.6)**2)+.5*np.exp(-((s_+1.5)/.3)**2));s.n=len(s.sv);s.R=Rows(s.sv,cf);s.es,s.et=look['at'];s.xf=-look['f'](s.sv);s.SA=float(np.interp(s.es,_g,_d)) if cf else SA;s.ST=ST if not cf else s.metre()
        d=lambda t:1+.9*np.exp(-((np.abs(t)-s.et)/.22)**2)+3.*np.exp(-((np.abs(t)-HP)/.035)**2)+1.2*np.exp(-(t/.10)**2);k=n_(105)*2+1;s.tu=spread(-HP,HP,k,d);s.tu=(s.tu-s.tu[::-1])/2
        d=lambda t:1+3.*np.exp(-((np.abs(t-math.pi)-HP)/.035)**2);k=n_(150)*2+1;s.tl=spread(HP,3*HP,k,d);s.tl[k//2]=math.pi;s.kl=k//2
        s.wt=spread(-.30,5.15,n_(240),lambda t:1+.8*ss(1.7,.9,t)+1.*ss(4.0,4.7,t)+3.*ss(4.95,5.14,t));s.wa=spread(0,TAU,n_(60)+1,lambda a:1+2.2*np.exp(-(np.sin(a/2)/.22)**2)+2.*np.exp(-(np.cos(a/2)/.18)**2))
        s.fr=spread(0,1,n_(140),lambda r:1+1.5*np.exp(-(r/.06)**2)+3.*np.exp(-((r-1)/.04)**2));s.fa=spread(0,1,n_(56),lambda a:1+3*np.exp(-(a/.05)**2)+3*np.exp(-((a-1)/.05)**2))
        if bare:return
        s.pack=pack or packed();s.build(q)
    def metre(s):e=.02;r=Rows(np.array([s.es-.01,s.es,s.es+.01]),True).pose(0.,0.,0.);y,z,_=section(r,np.array([s.et-e,s.et+e]));return float(np.hypot(y[1,1]-y[0,1],z[1,1]-z[0,1])/(2*e))
    # ---- what never changes: triangles, and the numbers that say what is what
    def build(s,q):
        cf=s.look['calf'];I=[];V=[];s.at=[];o=0;pk=s.pack;ez=s.ez=s.look['eye']
        def grid(a,b,wrap=False,flip=False):
            i,j=np.meshgrid(np.arange(a if wrap else a-1),np.arange(b-1),indexing='ij');p=i*b+j;q_=((i+1)%a)*b+j;t=np.stack([p,q_,p+1,q_,q_+1,p+1],-1).reshape(-1,3);return t
        def put(name,m,n,tri,**k):
            nonlocal o
            v=np.zeros((m*n,16),F32);s.at.append((name,o,m,n))
            for c,x in k.items():v[:,int(c[1:])]=np.broadcast_to(np.asarray(x,F32),(m,n)).ravel()
            V.append(v);I.append(tri+o);o+=m*n
        eyeR=lambda S_,T_:(lambda a,b:np.hypot(a,b)<.955*reach_(np.arctan2(b,a),cf)*ez)((S_-s.es)*s.SA,-(np.abs(T_)-s.et)*s.ST)
        m,n=len(s.tu),s.n;g=grid(m,n);S_,T_=np.broadcast_to(s.sv,(m,n)),np.broadcast_to(s.tu[:,None],(m,n));ins=eyeR(S_,T_).ravel();g=g[~ins[g].all(1)];put('up',m,n,g,c6=S_,c7=T_,c8=0,c12=1)
        th=np.r_[s.tl[:s.kl+1],s.tl[s.kl:]-TAU];m=len(th);g=grid(m,n);g=g[~((g//n).min(1)==s.kl)|((g//n).max(1)!=s.kl+1)];S_,T_=np.broadcast_to(s.sv,(m,n)),np.broadcast_to(th[:,None],(m,n));ins=eyeR(S_,T_).ravel();g=g[~ins[g].all(1)];put('down',m,n,g,c6=S_,c7=T_,c8=0,c12=1)
        # the lining of the mouth, left and right
        s.ml=np.nonzero(s.sv<s.look['corner'])[0];K=46;s.K=K
        for sd in(1,-1):put('mouth',K,len(s.ml),grid(K,len(s.ml)),c6=s.sv[s.ml][None],c7=sd*HP,c8=6)
        # her strings: thin, no two quite alike, none quite where a machine would put it
        g_=np.random.default_rng(7 if not cf else 11);s.va=np.linspace(0,1,15);s.st=[]
        for sd in(1,-1):
            n=9 if cf else 23;x=(np.linspace(-4.15,-2.15,n) if cf else -1.47-3.06*(np.arange(n)/(n-1))**.97)+g_.normal(size=n)*(.014 if not cf else .02);b=.62+.55*g_.random(n)**1.5;rd=(.0050 if not cf else .0046)*(.72+.62*g_.random(n));rd[g_.random(n)<.16]*=1.35
            s.st.append(dict(s0=x+g_.normal(size=n)*.016,s1=x+g_.normal(size=n)*.016,r=rd,b=b,bow=g_.normal(size=n)*.010,k=np.arange(n)))
        s.sk=s.st[0]['s0'];na=8
        for sd,q_ in zip((1,-1),s.st):
            for k in range(len(q_['r'])):put('string',na,15,grid(na,15,True),c6=q_['s0'][k],c7=sd*HP,c8=5,c12=1,c13=s.va[None],c14=q_['r'][k],c15=q_['b'][k])
        # flippers and tail
        m,n=len(s.wa),len(s.wt)
        for sd in(0,1):put('wing',m,n,grid(m,n),c6=(np.clip(s.wt/5.15,0,1)*5)[None],c7=(s.wa/TAU if sd else 1-s.wa/TAU)[:,None],c8=1,c12=1,c14=1 if sd else -1)
        m,n=len(s.fa),len(s.fr)
        for k in range(4):put('fluke',m,n,grid(m,n),c6=(s.fr*3)[None],c7=s.fa[:,None],c8=2,c12=1,c14=(1,-1,-1,1)[k])
        # round the eyes: rings from the lid outwards; the first ones roll in under the lid, onto the ball
        s.ph=np.linspace(0,TAU,int(150*q)+1);s.rt=np.r_[-.10,-.045,0,spread(0,1,int(64*q),lambda t:1+1.6*np.exp(-(t/.2)**2))[1:]];m,n=len(s.ph),len(s.rt);s.edge=ss(-.10,.0,s.rt)
        for sd in(1,-1):put('lid',m,n,grid(m,n),c8=3,c13=(s.ph)[:,None],c14=np.clip(s.rt,0,1)[None],c15=1.35,c12=(.10+.90*ss(-.03,.13,s.rt))[None])
        s.ba=np.linspace(0,HP*1.02,int(36*q));s.bb=np.linspace(0,TAU,int(72*q)+1);m,n=len(s.ba),len(s.bb)
        for sd in(1,-1):put('ball',m,n,grid(m,n),c6=s.es,c7=sd*s.et,c8=4,c12=1)
        # barnacles
        s.bn=pk['barn'] if s.look['barn'] else np.zeros((0,8),F32)
        s.V0=np.concatenate(V);v=s.V0
        if len(s.bn):
            Q=barnacle(s.fine);s.bq=Q;B=[];O=[];s.bi=[]
            for r in s.bn:
                kd=int(r[0]);cand={0:('up','down'),1:('wing',),2:('fluke',)}[kd];best=(1e9,0,0);side=int(r[7])
                for e,(nm,o0,m,n) in enumerate(s.at):
                    if nm not in cand or (kd==1 and e!=[z for z,w in enumerate(s.at) if w[0]=='wing'][side]) or (kd==2 and e!=[z for z,w in enumerate(s.at) if w[0]=='fluke'][side]):continue
                    d=((v[o0:o0+m*n,6]-r[1])*1.)**2+((v[o0:o0+m*n,7]-r[2])*(1.8 if kd==0 else 3.))**2;i=int(d.argmin())
                    if d[i]<best[0]:best=(d[i],o0+i,o0)
                s.bi.append(best[1]);k=int(r[5])%len(Q);z=np.zeros((len(Q[k][0]),16),F32);z[:,6]=r[1];z[:,7]=r[2]+Q[k][0][:,0]*r[3];z[:,8]=7;z[:,12]=Q[k][2];B.append(z);I.append(Q[k][1]+o);O.append(o);o+=len(z)
            s.bo=O;s.V0=np.concatenate([s.V0,*B])
        s.bi=np.array(getattr(s,'bi',[]),int);s.I=np.ascontiguousarray(np.concatenate(I).astype(np.uint32)).ravel();s.V=s.V0.copy();s.nt=len(s.I)//3
        # how far the skin stands out, where the corners are
        s.h={};k=s.look['prm']['relief'];k=1. if k==1 else .55+.45*k
        for e,(nm,o0,m,n) in enumerate(s.at):
            if nm in('up','down','wing','fluke'):S_=s.V0[o0:o0+m*n,6];T_=s.V0[o0:o0+m*n,7];s.h[e]=(height(pk,{'up':'c0' if cf else 0,'down':'c0' if cf else 0,'wing':2,'fluke':3}[nm],S_,T_)*k*(ss(-4.86,-4.72,S_) if nm in('up','down') else ss(5.,4.75,S_) if nm=='wing' else ss(3.,2.8,S_))).astype(F32)
        r0=s.R.pose(0.,0.,.3)
        for (nm,o0,m,n),t in zip(s.at[:2],(s.tu,s.tl)):
            y,z=section(r0,t)[:2];g=np.hypot(np.gradient(y,t,axis=0),np.gradient(z,t,axis=0));g=g if nm=='up' else g[np.r_[0:s.kl+1,s.kl:len(t)]];s.V0[o0:o0+m*n,13]=g.ravel()
        s.mr=[];s.maps=pk['calf'] if cf and 'calf' in pk else pk['maps'];s.prm=s.look['prm']
    # ---- her, in one pose
    def __call__(s,P,eye=1.,look=(0.,0.),T=0.,wave=-99.,sing=0.):
        """P from levi.swim -> V (n,16) in her own space (x forward y left z up)"""
        f=s.look['f'];cf=s.look['calf']
        P=short(P,s.look)
        J=place(P);c=P['curve'];s.J=J;s.c=c;V=s.V;V[:]=s.V0;r=s.R.pose(P['gape'],P.get('breath',0.),sing);Q,Rm=WA.frames(J,c,s.sv);s.Q,s.Rm=Q,Rm;Y_={}
        if cf:Q=s.Q=snout(Q,Rm,s.sv)
        for e,(nm,o0,m,n) in enumerate(s.at):
            if nm in('up','down'):y,z,l=section(r,s.tu if nm=='up' else s.tl);Y_[e]=lay(Q,Rm,y,z,l)
        sh=s.shoulders(J,Y_)
        for e,(nm,o0,m,n) in enumerate(s.at):
            if nm in('up','down'):
                Y=Y_[e]
                if nm=='up':s.sheet(e,Y,-1.)
                else:
                    t=np.zeros((len(s.tl)*n,16),F32);i=np.r_[0:s.kl+1,s.kl:len(s.tl)];h=s.hs[e].reshape(m,n)[np.r_[0:s.kl+1,s.kl+2:m]];h=np.ascontiguousarray(h);C.levi_sheet(ptr(Y),ptr(h),len(s.tl),n,ct.c_float(-1.),ptr(t));t=t.reshape(len(s.tl),n,16)[i].reshape(-1,16);v=V[o0:o0+m*n];v[:,:6]=t[:,:6];v[:,9:12]=t[:,9:12]
        (o1,m1),(o2,m2)=[(a[1],a[2]) for a in s.at[:2]];k=np.nonzero(r.gap<1e-4)[0]
        for a,b in((o1+k,o2+(m2-1)*s.n+k),(o1+(m1-1)*s.n+k,o2+k)):q=unit(V[a,3:6]+V[b,3:6]);V[a,3:6]=V[b,3:6]=q;x=(V[a,:3]+V[b,:3])*.5;V[a,:3]=V[b,:3]=x
        s.common(s.nn);w=[e for e,a in enumerate(s.at) if a[0]=='wing']
        for e,(cv,sg) in zip(w,J['arm']):
            Y,k,th=wing(cv,sg,J,s.wt,s.wa,s.look['arm'],s.look['armw'],s.look['knob']);m,n=Y.shape[:2];o0=s.at[e][1];cen=np.repeat(Y.mean(0)[None],m,0).reshape(-1,3);h_=sh[sg](Y,e);s.sheet(e,np.ascontiguousarray(Y),1.,h_);v=V[o0:o0+m*n]
            if ((v[:,:3]-cen)*v[:,3:6]).sum()<0:s.sheet(e,np.ascontiguousarray(Y),-1.,h_)
            v[:,13]=th.ravel();q=unit(v[:n,3:6]+v[-n:,3:6]);v[:n,3:6]=v[-n:,3:6]=q;x=(v[:n,:3]+v[-n:,:3])*.5;v[:n,:3]=v[-n:,:3]=x          # round the front edge the skin closes without a line
        s.common(s.nw)
        F,th=flukes(c,P.get('flex',.35),P.get('lift',.10),P.get('pitch',0.),s.fr,s.fa,s.look['fluke']);pz=c.at(13.22)[1][:,2];w=[e for e,a in enumerate(s.at) if a[0]=='fluke']
        for q_,e in enumerate(w):
            Y=np.ascontiguousarray(F[q_]);o0,m,n=s.at[e][1:];a,b=Y[m//2,n//2],None;nn=np.cross(Y[m//2+1,n//2]-Y[m//2-1,n//2],Y[m//2,n//2+1]-Y[m//2,n//2-1])@pz;s.sheet(e,Y,math.copysign(1,nn)*(-1 if q_%2==0 else 1));V[o0:o0+m*n,13]=th.ravel()
        s.mouth(r,Q,Rm,T,wave,sing);s.eyes(r,Q,Rm,eye,look)
        if len(s.bn):
            for j,(i,o0,b) in enumerate(zip(s.bi,s.bo,s.bn)):
                q=s.bq[int(b[5])%len(s.bq)];p,N,S_=V[i,:3],V[i,3:6],V[i,9:12];B_=np.cross(N,S_);a=b[6];U=S_*math.cos(a)+B_*math.sin(a);W=np.cross(N,U);M=np.stack([U,W,N]);k=len(q[0]);v=V[o0:o0+k];v[:,:3]=q[0]@(M*b[3])+p-N*b[3]*.10;v[:,3:6]=q[3]@M;v[:,9:12]=U
        return V
    def common(s,l):
        """near a seam both skins look the way their common surface looks: so light goes over it without an edge"""
        for i,n,w in l:w=ss(.15,.75,w)[:,None];s.V[i,3:6]=unit(s.V[i,3:6]*(1-w)+n*w)
    def shoulders(s,J,Y_):
        """lets the flippers grow out of her sides.  changes the skins of the body, and gives for each side a function that does the same to the flipper"""
        o={};lo=s.look;k=.98*lo['armw'];a=max(0,np.searchsorted(s.sv,-1.2));b=np.searchsorted(s.sv,4.4);E=[e for e,q in enumerate(s.at) if q[0] in('up','down')];s.hs={e:s.h[e].copy() for e in E};s.nn=[];s.nw=[];q_=1 if s.fine<2 else 2
        for cv,sg in J['arm']:
            S=Shoulder(cv,J,lo['arm'],lo['armw'],k);p0=S.c[8]+S.out[8]*.25;P=[];N=[];W=[];Pt=[];Nt=[]
            for e in E:
                t=(s.tu if s.at[e][0]=='up' else np.where(s.tl>math.pi,s.tl-TAU,s.tl))*sg;i0=np.nonzero(t>.35)[0];i0=np.arange(i0[0],i0[-1]+1);Y=Y_[e][i0[0]:i0[-1]+1,a:b].astype(float);d=((Y-p0)**2).sum(2);rd=2.35*(.35+.65*lo['armw']);near=d<rd**2;c=np.nonzero(near.any(0))[0]
                if not len(c):continue
                c0,c1=max(c[0]-1,0),c[-1]+2;Y=Y[:,c0:c1];near=near[:,c0:c1];n=np.cross(np.gradient(Y,axis=1),np.gradient(Y,axis=0));n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-12;n=n*np.sign((n[len(n)//2]@s.Rm[a+c0,:,1]).sum()*sg);i,j=np.nonzero(near);P.append(Y[i,j]);N.append(n[i,j]);W.append((e,i+i0[0],j+a+c0));i,j=np.nonzero(near[::q_,::q_]);Pt.append(Y[::q_,::q_][i,j]);Nt.append(n[::q_,::q_][i,j])
            f=S.body(np.concatenate(Pt),np.concatenate(Nt))
            for p,q,(e,i,j) in zip(P,N,W):
                dw=S.wing(p)[0];kw=lo['armw'];z=(dw>-.27*kw)&(dw<k*1.02);dw=dw+0.;off=np.linalg.norm(p-p0,axis=1)[z];p,q,i,j,dw=p[z],q[z],i[z],j[z],dw[z]
                if not len(p):continue
                d,w,nn=S.lift(p,q,None,'body');d=d*ss(-.16*kw,-.01*kw,dw)*ss(rd,rd*.84,off);Y_[e][i,j]+=(q*d[:,None]).astype(F32);n=s.at[e][3]
                if s.at[e][0]=='down':x=i==s.kl;i=np.r_[np.where(i>s.kl,i+1,i),i[x]+1];j=np.r_[j,j[x]];w=np.r_[w,w[x]];nn=np.r_[nn,nn[x]]
                s.V[s.at[e][1]+i*n+j,14]=w;s.nn.append((s.at[e][1]+i*n+j,nn,w));s.hs[e][i*n+j]*=1-ss(.1,.9,w).astype(F32)
            def grow(Y,ew,S=S,f=f):                                                               # what lies deep inside her is let go softly
                t=np.nonzero(s.wt*lo['arm']<2.1)[0];t0,t1=t[0],t[-1]+1;o0,m,n=s.at[ew][1:];X=Y[:,t0:t1].reshape(-1,3).astype(float);db=f(X)[0];z=(db<k*1.02)&(db>-.55);W=np.where(db<=-.55,1.,0.);x=X[z];q=S.wing(x)[1];d,w,nn=S.lift(x,q,f,'wing');d=d*ss(-.55,-.28,db[z]);i=np.nonzero(z)[0];s.nw.append((o0+i//(t1-t0)*n+t0+i%(t1-t0),nn,w));X[z]=x+q*d[:,None];W[z]=w;Y[:,t0:t1]=X.reshape(m,t1-t0,3);W=W.reshape(m,t1-t0);s.V[o0:o0+m*n].reshape(m,n,16)[:,t0:t1,15]=W;h=s.h[ew].reshape(m,n).copy();h[:,t0:t1]*=1-ss(.1,.9,W).astype(F32);return h.ravel()
            o[sg]=grow
        return o
    def sheet(s,e,X,sg,h=None):
        nm,o0,m,n=s.at[e];h=(s.hs[e] if e in s.hs else s.h[e]) if h is None else h;C.levi_sheet(ptr(X),ptr(h),m,n,ct.c_float(sg),s.V.ctypes.data+o0*64)
    def mouth(s,r,Q,Rm,T,wave,sing):
        """the inside: round gums, a soft tongue, and a wall that goes round behind the strings, also in front, so that nobody can look through her"""
        j=s.ml;yu,zu,yl,zl,gap=(q[j] for q in(r.yu,r.zu,r.yl,r.zl,r.gap));g=np.clip(gap/.30,0,1);x=s.xf[j];ym=np.minimum(yu,yl);tx,ty=np.gradient(x),np.gradient(ym);l=np.hypot(tx,ty)+1e-9;ix,iy=-np.abs(ty)/l,np.abs(tx)/l      # inwards, seen from above
        from scipy.ndimage import gaussian_filter1d as gf
        ix,iy=gf(ix,3,mode='nearest'),gf(iy,3,mode='nearest');R_=np.minimum(np.minimum(.042,.42*gap),.5*ym/np.maximum(iy,.05)+.006);D=np.minimum(np.minimum(.56,1.7*gap+.02),np.maximum(ym/np.maximum(iy,.02),.34*np.clip(gap/.35,0,1)));D=np.minimum(D,.17-.10*ss(2.6,3.9,-s.sv[j]));D=np.maximum(D,2.1*R_);a=np.linspace(0,math.pi,10)[:,None];b=np.linspace(0,math.pi,s.K-18)[1:-1][:,None];zm,up=(zu+zl)/2,.11*g;C_=np.concatenate;up=up*np.clip(D/.35,0,1)
        cav=np.sin(b)**.62;tg=np.exp(-((b/math.pi-.72)/.15)**2)*.34*g;w=C_([R_*(1-np.cos(a)),2*R_+(D-2*R_)*cav*(1-tg),R_*(1-np.cos(a[::-1]))]);z=C_([zu-R_*np.sin(a),zm+.5*gap*np.cos(b)+up*np.sin(2*b),zl+R_*np.sin(a[::-1])]);wu=C_([np.ones((10,1)),(1+np.cos(b))/2,np.zeros((10,1))]);y0=yu*wu+yl*(1-wu);y=np.maximum(y0-w*iy,0.)
        n0=np.ones_like(yu)[None];ao=C_([(1-.50*(a/math.pi))*n0,.46*(1-.93*np.sin(b)**.55)*n0+.05*tg,(.50+.50*(1-a[::-1]/math.pi)[::1])*n0]);ao[-10:]=ao[:10][::-1];ao*=1-.35*(1-g);deep=ss(-4.7,-2.6,s.sv[j]);e0=C_([0*a*n0,np.sin(b)**2*(.25+.75*deep)*g,0*a*n0]);e1=C_([0*a*n0,tg/.34*n0,0*a*n0]);wy=np.concatenate([[0],np.cumsum(np.linspace(1,1,s.K-1)*.035)]);s.mg=(yu,zu,yl,zl,R_,ix,iy)
        wv=np.linspace(0,1,s.K);cu,cl=ss(.5,.10,wv)[:,None,None],ss(.5,.90,wv)[:,None,None];n_=s.n;(o1,m1),(o2,m2)=[(a_[1],a_[2]) for a_ in s.at[:2]];E=[e for e,a_ in enumerate(s.at) if a_[0]=='mouth']
        for e,sd in zip(E,(1,-1)):
            Y=lay(Q[j],Rm[j],y*sd,z,-w*ix);o0,m,n=s.at[e][1:]                                       # the lining begins exactly where the skin of the lips ends
            for row,yy,zz,w_ in((o1+(m1-1)*n_ if sd>0 else o1,yu,zu,cu),(o2 if sd>0 else o2+(m2-1)*n_,yl,zl,cl)):Y+=(w_*(s.V[row+j,:3]-(Q[j]+yy[:,None]*sd*Rm[j][:,:,1]+zz[:,None]*Rm[j][:,:,2]))[None]).astype(F32)
            zero=np.zeros((m,n),F32);C.levi_sheet(ptr(Y),ptr(zero),m,n,ct.c_float(-1.*sd),s.V.ctypes.data+o0*64);v=s.V[o0:o0+m*n];v[:,12]=ao.ravel();v[:,13]=e0.ravel();v[:,14]=e1.ravel();v[:,15]=np.repeat(wy,n)
        # the strings, from gum to gum; each one trembles while the light runs past
        E=[e for e,a_ in enumerate(s.at) if a_[0]=='string'];na=8;an=np.arange(na)/na*TAU;u=s.va;sv=s.sv;prof=np.ones_like(u);s.S=[];k0=0;sc=s.look['armw'] if s.look['calf'] else 1.
        def at(q):I_=lambda v_:np.interp(q,sv[j],v_);return np.stack([np.interp(q,sv,Q[:,k]) for k in range(3)],1),np.stack([[np.interp(q,sv,Rm[:,a_,b_]) for b_ in range(3)] for a_ in range(3)]).transpose(2,0,1),*[I_(v_) for v_ in s.mg]
        for sd,q_ in zip((1,-1),s.st):
            p,Rk,yu,zu,yl,zl,R0,ix,iy=at(q_['s0']);gp=zu-zl;up=.05*np.clip(gp/.3,0,1);A=p+((yu-1.7*R0*iy)*sd)[:,None]*Rk[:,:,1]+(zu+up)[:,None]*Rk[:,:,2]+(1.7*R0*ix)[:,None]*Rk[:,:,0];gt=np.clip(gp/.05,0,1)*np.clip(.45+gp/.35,0,1)
            p,R2,yu,zu,yl,zl,R0,ix,iy=at(q_['s1']);gp=zu-zl;up=.05*np.clip(gp/.3,0,1);B=p+((yl-1.7*R0*iy)*sd)[:,None]*R2[:,:,1]+(zl-up)[:,None]*R2[:,:,2]+(1.7*R0*ix)[:,None]*R2[:,:,0]
            run=np.exp(-np.clip(((q_['s0']-wave)/1.1)**2,0,60));sh=((.010*run*np.sin(T*31+q_['k']*1.9)+q_['bow']*np.clip(gp/.4,0,1))[:,None]*np.sin(u*math.pi));Y=A[:,None]*(1-u)[None,:,None]+B[:,None]*u[None,:,None]+sh[...,None]*Rk[:,None,:,0];rad=q_['r']*sc*gt
            t=unit(Y[:,-1]-Y[:,0]+1e-6*Rk[:,:,2]);a1=unit(Rk[:,:,0]-t*(Rk[:,:,0]*t).sum(1,keepdims=True));a2=np.cross(t,a1);d=np.cos(an)[None,:,None]*a1[:,None]+np.sin(an)[None,:,None]*a2[:,None];X=Y[:,None]+d[:,:,None]*(rad[:,None]*prof[None])[:,None,:,None];o0=s.at[E[k0]][1];n=len(rad);k0+=n;k=n*na*15;v=s.V[o0:o0+k];v[:,:3]=X.reshape(-1,3);v[:,3:6]=np.repeat(d[:,:,None],15,2).reshape(-1,3);v[:,9:12]=np.repeat(t[:,None],na*15,1).reshape(-1,3);v[:,14]=np.repeat(rad,na*15);s.S+=[(a_,b_) for a_,b_ in zip(Y[:,0],Y[:,-1])]
    def base(s,S_,T_,r,Q,Rm):
        """points of her smooth body anywhere, for a whole (m,n) field of places on the head"""
        sh=S_.shape;a=S_.ravel();o=np.zeros((a.size,3));ix=np.clip(np.searchsorted(s.sv,a)-1,0,s.n-2);f=((a-s.sv[ix])/(s.sv[ix+1]-s.sv[ix]));L=lambda q:q[ix]*(1-f)+q[ix+1]*f;th=T_.ravel();b=np.abs(th);c,q=np.abs(np.cos(b)),np.abs(np.sin(b));sg=np.sign(th);y=np.where(b<=HP,L(r.yu)*q**.95*(1-L(r.narrow)*c**1.6),L(r.yl)*q**.72)*sg;z=np.where(b<=HP,L(r.zu)+(L(r.top)-L(r.zu))*c**1.02,L(r.zl)+(L(r.bot)-L(r.zl))*c)
        for k in range(3):o[:,k]=L(Q[:,k])+y*L(Rm[:,k,1])+z*L(Rm[:,k,2])
        return o.reshape(*sh,3)
    def eyes(s,r,Q,Rm,op,look):
        cf=s.look['calf'];ez=s.ez;EYE_S,EYE_T,SA,ST=s.es,s.et,s.SA,s.ST;m,n=len(s.ph),len(s.rt);ph=s.ph[:,None];t=s.rt[None];tc=np.clip(t,0,1);ea,eb=opening(ph,op,ez,cf);ro=reach_(ph,cf)*ez;oa,ob=ro*np.cos(ph),ro*np.sin(ph);k=tc;a=ea*(1-k)+oa*k;b=eb*(1-k)+ob*k;q=np.where(t<0,1+t*1.4,1.);a,b=a*q,b*q                    # under the lid the skin goes on inwards
        h=lidh(ph,tc,op,cf)*ez*s.look['folds'];edge=ballh(ea,eb,ez)+.014*ez;w=np.exp(-(tc/.10)**2);hf=np.where(t<0,ballh(a,b,ez)-.012+(.026*ez)*(1+t*10)*(t>-.06),edge*w+h*(1-.0*w)+edge*(1-w)*np.exp(-(tc/.30)**2)*.6+.0045*ss(.6,.9,tc));lo_=ballh(a,b,ez)+.010*ez;hf=np.where((t>=0)&(a*a+b*b<(RB*ez)**2*.90),lo_+np.logaddexp(0,(hf-lo_)/.006)*.006,hf)      # and the skin never sinks into the ball, not even when the eye is shut
        E=[e for e,q_ in enumerate(s.at) if q_[0]=='lid'];G=[e for e,q_ in enumerate(s.at) if q_[0]=='ball'];hb=None;s.eye=[]
        for e,g,sd in zip(E,G,(1,-1)):
            S_=EYE_S+a/SA;T_=(EYE_T-b/ST)*sd;X=s.base(S_,T_,r,Q,Rm);dS,dT=(s.base(S_+x,T_+y,r,Q,Rm)-s.base(S_-x,T_-y,r,Q,Rm) for x,y in((.14,0),(0,.06)))
            p0=s.base(np.array([[EYE_S-.05,EYE_S,EYE_S+.05]]),np.array([[EYE_T*sd]*3]),r,Q,Rm)[0];p1=s.base(np.array([[EYE_S]*2]),np.array([[(EYE_T-.04)*sd,(EYE_T+.04)*sd]]),r,Q,Rm)[0];A=unit(p0[2]-p0[0]);B=unit(p1[0]-p1[1]);B=unit(B-A*(A@B));N=np.cross(A,B);N*=np.sign(N@Rm[np.searchsorted(s.sv,EYE_S)][:,1]*sd);O_=p0[1]
            Nf=unit(np.cross(dS,dT));Nf*=np.sign((Nf@N).mean());Y=np.ascontiguousarray((X+Nf*hf[...,None]).astype(F32));o0=s.at[e][1];v0=ring(Y);v=s.V[o0:o0+m*n];k_=np.sign((v0[:,3:6]*Nf.reshape(-1,3)).sum(1).mean())
            if len(s.mr)<2:                                                                    # kept from one fixed pose, never from the picture that happens to come first
                e9=opening(ph,.95,ez,cf);a9,b9=(q*(x*(1-tc)+y*tc) for x,y in zip(e9,(oa,ob)));S9,T9=EYE_S+a9/SA,(EYE_T-b9/ST)*sd;Q9=np.stack([-s.sv,0*s.sv,0*s.sv],1);R9=np.broadcast_to(np.eye(3),(s.n,3,3));s.mr.append((np.linalg.norm(s.base(S9,T9+.06,r,Q9,R9)-s.base(S9,T9-.06,r,Q9,R9),axis=2)/.12).ravel())
                s.h.setdefault('lid',[]).append((height(s.pack,'c0' if cf else 0,S9.ravel(),T9.ravel())*(1. if not cf else .75)).astype(F32)*ss(.0,.5,np.broadcast_to(tc,(m,n)).ravel()).astype(F32))
            hh=s.h['lid'][0 if sd==1 else 1][:,None];v[:,3:6]=v0[:,3:6]*k_;v[:,:3]=Y.reshape(-1,3)+v[:,3:6]*hh;v[:,6]=S_.ravel();v[:,7]=T_.ravel();v[:,15]=s.mr[0 if sd==1 else 1];v[:,9:12]=unit(dS).reshape(-1,3)
            # the ball itself, and where it looks: look = (forward, up) in radians
            ca=np.cos(s.ba)[:,None];sa=np.sin(s.ba)[:,None];d=np.stack([ca*np.ones(len(s.bb)),sa*np.cos(s.bb)[None],sa*np.sin(s.bb)[None]],2);W=np.stack([N,A,B]);o0=s.at[g][1];k=d.shape[0]*d.shape[1];v=s.V[o0:o0+k];Rb=RB*ez;cor=1+.045*ss(.70,.95,d@self_dir(look));v[:,:3]=(O_+N*(OUTB*ez-Rb)+(d*cor[...,None]*Rb)@W).reshape(-1,3);v[:,3:6]=(d@W).reshape(-1,3);v[:,9:12]=A
            G_=gaze(look);l=d@G_.T;v[:,13:16]=l.reshape(-1,3);da,db=d[...,1]*Rb,d[...,2]*Rb;v[:,12]=.55+.45*ss(.0,.05,(np.interp(np.arctan2(db,da)%TAU,s.ph,np.hypot(ea,eb)[:,0])-np.hypot(da,db))).ravel()-.34*ss(-.02,.075,db).ravel();s.eye.append((O_+N*OUTB*ez,N,A,B))
def short(P,look):
    """the calf is the same swimmer with a shorter back: every bend is kept, the bones between are shorter"""
    if not look['calf']:return P
    c=P['curve'];f=look['f'];L=c.L;k=np.gradient(f(L),L);d=np.diff(c.C,axis=0)*((k[1:]+k[:-1])*.5)[:,None];C_=np.r_[np.zeros((1,3)),np.cumsum(d,0)];i=int(np.searchsorted(L,3.2));c2=levi._m.Curve.made(C_+c.C[i]-C_[i],c.F);c2.L=L;return dict(P,curve=c2,root=(-.02,1.42,-1.16),arm=[a*look['arm'] for a in P['arm']])
def snout(Q,Rm,sv):x=np.clip(-sv,0,None);return Q+Rm[:,:,0]*(-CALF['f'](-x)-x)[:,None]                # how much shorter its head is
def ring(Y):
    """a sheet whose first and last row are the same: normals without a seam"""
    m,n=Y.shape[:2];Y=np.ascontiguousarray(np.concatenate([Y[-2:-1],Y,Y[1:2]]));o=np.zeros(((m+2)*n,16),F32);z=np.zeros((m+2,n),F32);C.levi_sheet(ptr(Y),ptr(z),m+2,n,ct.c_float(1.),ptr(o));return o[n:-n]
def gaze(l):
    a,b=l;ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b);f=np.array([ca*cb,-sa*cb,sb]);u=np.array([0,0,1.]);x=np.cross(u,f);x/=np.linalg.norm(x);return np.stack([f,x,np.cross(f,x)])
def self_dir(l):return gaze(l)[0]
def place(P):
    """head, jaw and shoulders: the part of the engine's place() that her skin needs"""
    c=P['curve'];J={};p0,R0=c.at(-.06);h=P['head'];RS=R0@WA.rot('y',-h[0])@WA.rot('z',h[1])@WA.rot('x',h[2]);J['skull']=(RS,p0+RS@np.array([.05,0,.03]));AT=levi._m.AT;J['v']={i:(lambda q:(q[0],q[1]))(c.at(AT[i])) for i in(WA.NC+2,WA.NC+4)};J['arm']=[];p,R=J['v'][WA.NC+2]
    for q,s in enumerate((1,-1)):sh=p+R@(np.array(P.get('root',(-.02,1.36,-1.30)))*[1,s,1]);W=np.array(P['arm'][q],float)*[1,s,1];W=sh+W@R.T;cv=levi._m.Curve(W,200,up=R@np.array(P['armup'][q])*1.);cv.L0=cv.L;J['arm'].append((cv,s))
    return J
def barnacle(fine):
    """three acorn barnacles: a ribbed cone with an open mouth and two little doors.   [(points, triangles, openness, directions)], as wide as 1"""
    o=[];na={0:12,1:24,2:60}[fine];R=np.random.default_rng(4)
    for k in range(3):
        a=np.arange(na)/na*TAU;pr=np.array([(1.,0.),(.97,.10),(.86,.30),(.70,.52),(.56,.68),(.47,.74),(.40,.71),(.35,.58),(.30,.40),(.16,.44),(.02,.50)]);rib=1+.10*np.abs(np.sin(a*(3+k*.5)+k))**.6-.05*np.exp(-((np.mod(a*6/TAU+k*.3,1)-.5)/.10)**2)+.03*np.sin(a*17);q=np.array([.8,1,1,.9,.7,.4,.2,.1,0,0,0]);r=pr[:,0][None]*(1+(rib[:,None]-1)*q[None]);tilt=.10*np.cos(a-k)[:,None]*(pr[:,1]>.3);X=np.stack([r*np.cos(a)[:,None],r*np.sin(a)[:,None]*(.9+.05*k),pr[:,1][None]*(1.+.12*k)*np.ones_like(r)+tilt],2);n=len(pr)
        i,j=np.meshgrid(np.arange(na),np.arange(n-1),indexing='ij');p=i*n+j;q_=((i+1)%na)*n+j;I=np.stack([p,q_,p+1,q_,q_+1,p+1],-1).reshape(-1,3);X=X.reshape(-1,3).astype(F32);f=np.cross(X[I[:,1]]-X[I[:,0]],X[I[:,2]]-X[I[:,0]]);N=np.zeros_like(X)
        for c in range(3):np.add.at(N,I[:,c],f)
        N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;N*=np.sign((N*(X-[0,0,.2])).sum(1).mean());ao=np.tile(np.array([.35,.6,.85,1,1,1,.8,.35,.12,.10,.10]),na);o.append((X,I,ao.astype(F32),N))
    return o
# ═════ what was sculpted, packed
_K={}
def packed(f=HERE+'/whale.npz'):
    """maps of slopes, pale marks and openness, heights, barnacles.  from sculpt.py"""
    if f in _K:return _K[f]
    z=np.load(f);o=dict(barn=z['barn'].astype(F32),H={},ref=[]);M=(LMap*7)();o['L']={}
    for k in range(7):
        if f'g{k}' not in z:continue
        im=[cv2.imdecode(z[f'{c}{k}'],cv2.IMREAD_GRAYSCALE) for c in 'gtpo'];h,w=im[0].shape;im=[q if q.shape==(h,w) else cv2.resize(q,(w,h),interpolation=cv2.INTER_LINEAR) for q in im];u0,u1,v0,v1,texel=z[f'r{k}'];wrap=k<2 or k==5;m=M[k];o['L'][k]=m;m.w,m.h,m.wrap=w,h,wrap;m.u0,m.ku,m.v0,m.kv,m.texel=u0,1/(u1-u0),v0,1/(v1-v0),texel;l=0
        dec=lambda x:(lambda a:a*np.abs(a)*2)((x.astype(F32)-128)/127);enc=lambda g:np.clip(128.5+127*np.sign(g)*np.sqrt(np.abs(g)*.5),1,255).astype(np.uint8);L=[dec(im[0]),dec(im[1]),im[2].astype(F32),im[3].astype(F32)]
        while True:
            q=np.stack([enc(L[0]),enc(L[1]),np.clip(L[2]+.5,0,255).astype(np.uint8),np.clip(L[3]+.5,0,255).astype(np.uint8)],2) if l else np.stack(im,2);q=np.ascontiguousarray(q);o['ref'].append(q);m.p[l]=q.ctypes.data;l+=1
            if min(L[0].shape)<=16 or l>=10 or L[0].shape[0]%2 or L[0].shape[1]%2:break
            L=[cv2.resize(x,(x.shape[1]//2,x.shape[0]//2),interpolation=cv2.INTER_AREA) for x in L]
        m.n=l
    for k in(0,1,2,3,5):
        if f'h{k}' in z:h=z[f'h{k}'].astype(F32)*.001;o['H'][k]=(cv2.GaussianBlur(np.vstack([h[-8:],h,h[:8]]),(0,0),1.)[8:-8] if k<2 or k==5 else cv2.GaussianBlur(h,(0,0),1.),z[f'r{k}'])
    o['maps']=M
    if 5 in o['L']:c=(LMap*5)(*[M[q] for q in range(5)]);c[0]=o['L'][5];c[4]=o['L'].get(6,M[4]);o['calf']=c;o['H']['c0']=o['H'].get(5,o['H'][0])
    _K[f]=o;return o
def height(pk,k,S_,T_):
    """how far the sculpted skin stands out at places s, th.  k 0 body, 2 flipper, 3 tail"""
    def one(k):
        if k=='c0' and k not in pk['H']:k=0
        if k not in pk['H']:return np.zeros(len(S_),F32)
        h,r=pk['H'][k];H_,W_=h.shape;x=np.clip((S_-r[0])/(r[1]-r[0])*W_-.5,0,W_-1.001);y=(T_-r[2])/(r[3]-r[2])*H_-.5
        if k in(0,1,'c0'):h=np.vstack([h[-1:],h,h[:2]]);y=np.mod(y,H_)+1
        else:y=np.clip(y,0,H_-1.001)
        return cv2.remap(h,x.astype(F32).reshape(-1,1) if len(x)<30000 else x.astype(F32).reshape(1,-1)[:, :].reshape(-1,1)[:30000],y.astype(F32).reshape(-1,1)[:30000],cv2.INTER_LINEAR).ravel() if len(x)<=30000 else np.concatenate([cv2.remap(h,x[i:i+30000].astype(F32).reshape(-1,1),y[i:i+30000].astype(F32).reshape(-1,1),cv2.INTER_LINEAR).ravel() for i in range(0,len(x),30000)])
    if k not in(0,'c0'):return one(k)
    w=ss(.48,.72,S_);return one(k)*(1-w)+one(1)*w
# ═════ what a film calls
_B={};_LAST={}
def body(calf,fine):
    k=(calf,fine)
    if k not in _B:_B[k]=Body(CALF if calf else MOTHER,fine)
    return _B[k]
def lids_of(T,seed=0,every=7.3):
    """how open the eye is: heavy lids, and now and then a slow blink"""
    o=.90+.05*math.sin(T*.41+seed)
    for k in range(int(T/every)-1,int(T/every)+2):
        u=(T-(k+.5+.28*math.sin(k*2.4+seed))*every)/1.25
        if 0<u<1:o*=1-float(np.sin(math.pi*u**.8)**2)
    return o
def gaze_of(T,seed=0):
    """where she looks by herself: slowly from one thing to the next"""
    n=lambda r,k:sum(a*math.sin(T*r*w+k*q+seed) for a,w,q in((.6,1.,1.),(.4,1.7,2.3)));return .16*n(.31,1.)+.04,.10*n(.23,5.)-.02
def _animal(calf,T,pts,d,scale,stroke,k):
    kw=dict(gape=0. if not calf else 0.);kw.update({a:k.pop(a) for a in('amp','roll','breath','bend','coast','wings','gape','up','arms','seed') if a in k});only=k.pop('only',None);fine=k.pop('fine',1);eye=k.pop('eye',None);look=k.pop('look',None);wet=float(k.pop('wet',0.));run=k.pop('wet_run',T);see=k.pop('see',None);stars=k.pop('stars',1.);sharp=k.pop('sharp',1.);eye_light=k.pop('eye_light',1.);sing=float(k.pop('sing',0.));blaze=float(k.pop('blaze',0.));rim=k.pop('rim',.026);spark=k.pop('spark',1.);seed=kw.get('seed',0)+(5 if calf else 0)
    pose=levi.swim(levi.Path(world2whale(pts,scale)),d,stroke,t=T,**kw);q=dict(scale=scale)
    if only=='pose':return dict(q,pose=pose,calf=calf)
    B=body(calf,fine) if NEW else None
    if not NEW or not calf:q['V'],q['S']=whale_mesh(pose,scale)                                    # the old, simple shape goes along: films ask it where she is, and an older painter draws it
    if NEW:
        if look is None:look=gaze_of(T,seed)
        eye=lids_of(T,seed) if eye is None else eye;X=B(pose,eye,look,T,k.get('wave',-99.),sing);o=np.empty((len(X),16),F32);w3=lambda a,b,m=1.:(o.__setitem__((slice(None),b),X[:,a]*m),o.__setitem__((slice(None),b+1),X[:,a+2]*m),o.__setitem__((slice(None),b+2),-X[:,a+1]*m));w3(0,0,scale);w3(3,3);w3(9,9);o[:,6:9]=X[:,6:9];o[:,12:]=X[:,12:];z_=[a for a in B.at if a[0]=='string'];z_=slice(z_[0][1],z_[-1][1]+z_[-1][2]*z_[-1][3]);o[z_,14]*=scale
        pr=B.prm;q['near']=dict(V=np.ascontiguousarray(o),I=B.I,M=B.maps,prm=[pr['stars']*stars,pr['relief'],pr['scars'],wet,run,16.,eye_light,0.,sharp,B.look['dark'],B.look['along'],blaze,sing,spark,rim]);q['eyes']=[tuple(np.array([v[0]*m,v[2]*m,-v[1]*m]) for v,m in((p,scale),(n,1),(a,1),(b,1))) for p,n,a,b in B.eye]
        if calf:q['V']=np.ascontiguousarray(o[:,:9])
    q.update(k);return q
def whale(T,pts,d,scale,stroke,**k):
    """the mother.  the same arguments as kit.whale (amp roll breath bend coast wings gape up | glow wave lit hue fade mirror), and:
       fine   0 far away, 1 the film (default), 2 when her head or more fills the picture
       eye    0 shut .. 1 open (by itself: heavy lids, a slow blink every 7 s).   look=(forward,up) radians: where she looks (by itself: slowly round)
       wet    0..1 water running over her skin, 1 just after she came up.   stars: how many (1).   eye_light: how much the amber glows by itself (1)
       sing   0 her mouth is calm (default) .. 1 open, the harp glows.  use singing(T,notes): it opens before the note and closes softly.   wave=rolling(T,notes) lets a light run down her with each note
       blaze  0 .. 1 she stands in front of bright fire: her edge glows pale, light shines through her, she never turns into a dark cut-out
       rim    how wide her bright edge is, metres (.026).   spark: the kind light in her eye (1)"""
    return _animal(False,T,pts,d,scale,stroke,k)
def calf(T,pts,d,scale,stroke,**k):
    """her calf: shorter, rounder, bigger head, eyes and fins, smooth skin, fewer stars.   scale .46 of the mother's looks right (pair() does it all); give it a quicker stroke (1.6 times)"""
    k.setdefault('hue',(.80,.47,.86,.55,.80,1.));return _animal(True,T,pts,d,scale,stroke,k)       # a rosier night than the mother's
def beside(pts,side=1.,up=0.,out=5.):
    """a way for the calf: out metres to one side of the mother's way (1 her left, -1 her right), up metres higher"""
    P=np.asarray(pts,float);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;l=np.cross([0,1.,0],t);l/=np.linalg.norm(l,axis=1)[:,None]+1e-9;return P+l*side*out+np.array([0,up,0])
def pair(T,pts,d,scale,stroke,small=.46,side=-1.,out=2.9,up=-3.3,back=.3,quick=1.6,calf_={},**k):
    """[mother, calf]: the calf swims close at her side, under her flipper, on the way she swims.  where it is now they never touch, through whole beats of the tail (about a metre stays free at scale 2.1); nearer or higher her flipper goes through it.  out, up, back in units of the mother's scale: metres / scale.   small: how big next to her.   quick: how much faster it beats its tail.   calf_: settings only for the calf"""
    c=dict(k);[c.pop(a,None) for a in('look','eye','gape','wave')];c.update(calf_);m=whale(T,pts,d,scale,stroke,**k);w=levi.Path(world2whale(pts,scale)).L[-1];P=beside(pts,side,up*scale,out*scale);r=levi.Path(world2whale(P,scale)).L[-1]/w
    return [m,calf(T,P,(d-back)*r/small,scale*small,stroke*quick,**c)]
def way_length(pts,scale):return float(levi.Path(world2whale(pts,scale)).L[-1])

def singing(T,notes,lead=.9,hold=.35,gone=1.3,most=1.):
    """sing= for a tune: her mouth opens before each note (seconds in notes), is open when it sounds, and closes slowly.  never a jump, also not when notes follow each other quickly"""
    q=1.
    for n in np.atleast_1d(notes):q*=1-float(ss(n-lead,n,T)*(1-ss(n+hold,n+hold+gone,T)))
    return most*(1-q)
def rolling(T,notes,quick=5.2):
    """wave= for a tune: with each note a light runs from her nose to her tail.  quick: places along her in a second"""
    n=[t for t in np.atleast_1d(notes) if t<=T+.25];return -99. if not n else -6.+(T+.25-max(n))*quick*1.6
# ═════ the water that runs off her when she comes up
_A={}
class Edge:
    """the places where water leaves her: lips, chin, folds of the throat, belly, the back edges of the flippers and of the tail"""
    def __init__(s,look,n=1.):
        g=np.random.default_rng(6);s.look=look;m=int(420*n);sv=g.uniform(-4.7,12.9,m);a=np.where(g.random(m)<.42,g.normal(1.66,.10,m),g.uniform(1.7,3.1,m));a=np.where(sv>7.5,g.uniform(1.5,3.1,m),a);o=np.argsort(sv);s.sv=sv[o];s.th=(a*np.where(g.random(m)<.5,-1,1))[o];s.R=Rows(s.sv,look['calf']);k=int(84*n);s.wt=np.sort(g.uniform(.5,5.12,k));k=int(66*n);s.fr=np.sort(g.uniform(.05,.995,k));s.n=m+2*len(s.wt)+2*len(s.fr);s.big=np.r_[g.uniform(.6,1.,m),np.full(s.n-m,1.)]
    def __call__(s,P):
        P=short(P,s.look);J=place(P);c=P['curve'];r=s.R.pose(P['gape'],P.get('breath',0.),0.);Q,Rm=WA.frames(J,c,s.sv)
        if s.look['calf']:Q=snout(Q,Rm,s.sv)
        b=np.abs(s.th);co,q=np.abs(np.cos(b)),np.abs(np.sin(b));lo=b>HP;y=np.where(lo,r.yl*q**.72,r.yu*q**.95*(1-r.narrow*co**1.6))*np.sign(s.th);z=np.where(lo,r.zl+(r.bot-r.zl)*co,r.zu+(r.top-r.zu)*co**1.02);o=[Q+y[:,None]*Rm[:,:,1]+z[:,None]*Rm[:,:,2]]
        for cv,sg in J['arm']:o.append(wing(cv,sg,J,s.wt,np.array([math.pi]),s.look['arm'],s.look['armw'],s.look['knob'])[0][0])
        F=flukes(c,P.get('flex',.35),P.get('lift',.10),P.get('pitch',0.),s.fr,np.array([1.]),s.look['fluke'])[0];return np.concatenate(o+[F[0,0],F[2,0]])
def _where(f):
    c=f.__closure__ or ();return (f.__code__.co_filename,f.__code__.co_firstlineno,repr(f.__defaults__),tuple(repr(q.cell_contents) if isinstance(q.cell_contents,(int,float,str,tuple)) else id(q.cell_contents) for q in c))
def runoff(T,f,start=-1e9,name=None,much=1.,dry=1.5,col=(.46,.56,.80),r=.034,back=3.2,step=.05):
    """water that falls off her, as rows for parts: threads and curtains that tear into drops.
       f(t,**k): her, as a function of time, for example  her=lambda t,**k:whale(t,WAY,d(t),2.05,stroke(t),amp=1.,**k)
       it starts by itself wherever a part of her comes out of the water and dries up in a few seconds (dry: how slowly).  much: how much water (1).  start: before this second f is not asked (when the way she swims has a beginning).  name: a different one for each whale, if two of them are written on the same line"""
    key=(name or _where(f),step);A=_A.setdefault(key,{});k1=math.floor(T/step);n0=int(back/step);need=range(k1-n0*2,k1+2);X=[];q=None
    for k in need:
        if k not in A:
            q=f(max(k*step,start),only='pose');lk=CALF if q['calf'] else MOTHER;e=_A.setdefault(('edge',q['calf'],much),None) or Edge(lk,much);_A[('edge',q['calf'],much)]=e;p=e(q['pose']);A[k]=(np.stack([p[:,0],p[:,2],-p[:,1]],1)*q['scale'],q['scale'],e.big)
        X.append(A[k][0])
    for k in [k for k in A if k<k1-n0*4]:del A[k]
    X=np.stack(X);sc,big=A[k1][1:];M,N=X.shape[:2];y=X[:,:,1];up=y>.0;since=np.zeros((M,N));                                       # seconds out of the water, at every step
    for i in range(1,M):since[i]=np.where(up[i],np.where(up[i-1],since[i-1]+step,np.clip(y[i]/np.maximum(y[i]-y[i-1],1e-6),0,1)*step),0)
    since[:, :]=np.where(np.cumprod(up,0)>0,9.,since);V_=np.gradient(X,step,axis=0);b0=n0;kk=np.arange(b0,M-1);u=T-(np.array(need)[kk]*step);i=np.arange(N);kn=np.array(need)[kk]
    h=lambda a,b,c:np.modf(np.abs(np.sin(a*127.1+b*311.7+c*74.7)*43758.5453))[0]
    K,I=np.meshgrid(kn,i,indexing='ij');r2=h(K*.01,I*.013,2.);r1=h(K*.01,I*.013,1.);U=np.broadcast_to(u[:,None],K.shape);q_=h(I,1.,9.)
    def along(k,q,L):                                                                              # chance that changes slowly along a thread
        x=k/L+7.3*h(I,2.,q);a=np.floor(x);b=ss(0,1,x-a);return h(a*.01,I*.013,q)*(1-b)+h((a+1)*.01,I*.013,q)*b
    W=lambda j:np.exp(-since[kk+j]/dry)*up[kk+j]*(since[kk+j]>0)
    def thick(j):                                                                                  # how thick the thread is at bead K+j: it swells and it runs out, never in a step
        k=K+j;pulse=.5+.5*np.sin(k*step*(5+6*h(I,1.,5.))+I*2.4);return ss(0,.30,W(j)*big[None]*(.45+.9*pulse)-.06-.60*along(k,1.,5.))*(.42+.95*along(k,3.,7.)**2)
    wob=lambda k,q:(.55*np.sin(k*step*(3.1+2*q_)+I*(1.7+q)+q*5)+.35*np.sin(k*step*6.1+I*2.9*q)+.9*(along(k,q+3,4.)-.5))*sc*.20
    X0,X1,D0,D1=X[kk],X[kk+1],V_[kk]*step,V_[kk+1]*step;ag=lambda f:f*f*(3-2*f)
    def at_(f,w):                                                                                  # water let go a part f of a step after K, w seconds later: her own way is a curve, so the thread is one too
        f=f if np.ndim(f)==0 else f[...,None];x=X0*(1-ag(f))+X1*ag(f)+D0*(f*(1-f)**2)-D1*(f*f*(1-f));v=(V_[kk]*(1-f)+V_[kk+1]*f)*.80;f=f if np.ndim(f)==0 else f[...,0];return x+v*((1-np.exp(-.9*w))/.9)[...,None]+np.stack([wob(K+f,1.)*w,-4.9*w*w,wob(K+f,2.)*w],2)
    tear=ss(.12+.36*r2,.34+.60*r2,np.maximum(U,0));R0,R1=thick(0),thick(1);rr=r*(sc/2.1);col=np.asarray(col);O=[]
    def rows(p,q,ra,li,al,u_):
        fade=ss(0,.05,u_)*np.exp(-u_*.55);ok=(u_>0)&(ra>rr*.05)&(p[...,1]>0)&(q[...,1]>0);O.append(np.concatenate([p,q,ra[...,None],col*.33*(li*fade)[...,None],(al*fade)[...,None]],2)[ok])
    n=5;P_=[at_(t/n,np.maximum(U-t/n*step,0)) for t in range(n+1)];li=.50+.45*along(K,4.,3.)
    for t in range(n):                                                                             # the thread, thinnest between two drops when it is about to tear
        x=(t+.5)/n;ra=rr*(R0*(1-x)+R1*x)*np.clip(1-tear*(.80+1.6*math.sin(math.pi*x)**1.5),0,1);d=P_[t+1]-P_[t];e=np.minimum(.79*ra/np.maximum(np.linalg.norm(d,axis=2),1e-6),.49)[...,None];rows(P_[t]+d*e,P_[t+1]-d*e,ra,li,.26,U-(t+1)/n*step)   # pieces end where the next one begins, so the joints are no brighter
    a=P_[0];w=np.maximum(U,0);sp=.78+.34*np.sin(U*17+I*3+K);dr=ss(.10,.75,tear);back_=at_(0.,np.maximum(w-.010,0));rows(a,back_,rr*R0**.6*(.55+1.05*r1**2)*dr,sp,.42,U);f=.32+.36*r1;m=at_(f,np.maximum(U-f*step,0));rows(m,m+(back_-a),rr*R0**.6*(.22+.34*r2)*dr,sp,.40,U-f*step)          # and the drops: one big, one small between two big ones
    return np.concatenate(O)
def wet_since(T,t0,dry=7.):
    """how wet her skin is, for wet=: t0 is when she came up"""
    return float(ss(t0-.4,t0+.1,T)*np.exp(-max(T-t0-.8,0)/dry))
