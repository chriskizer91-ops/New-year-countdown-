"""the whale close up, and her calf.   needs the painter with painter.patch in it (an older painter draws the old whale instead: nothing breaks)
     from model import whale,calf,pair,runoff,wet_since
     moment: whales=[whale(T,way,d,scale,stroke,amp=,roll=,glow=,wave=,lit=)]      the same arguments as kit.whale, and more: see whale()
   see NOTES.md"""
import sys,os,math,ctypes as ct,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));ENG=os.environ.get('NIGHTSHOW_ENGINE') or os.path.normpath(HERE+'/../../nightshow/engine')
if 'stage2' not in sys.modules:sys.path.insert(0,ENG)
import stage2 as S2_
from stage2 import levi,C,P as ptr,whale_mesh,world2whale
WA=levi.WA;unit=WA.unit;TAU=math.tau;HP=math.pi/2;F32=np.float32
NEW=hasattr(S2_.Stage2,'near_whale');EYE_S,EYE_T=WA.EYE_S,WA.EYE_T
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
class LMap(ct.Structure):_fields_=[('p',ct.c_void_p*12),('w',ct.c_int),('h',ct.c_int),('n',ct.c_int),('wrap',ct.c_int)]+[(k,ct.c_float) for k in('u0','ku','v0','kv','texel','pad')]
# ═════ what the two of them look like
MOTHER=dict(calf=False,f=lambda s:s,arm=1.,fluke=1.,eye=1.,prm=dict(stars=1.,relief=1.,scars=1.),barn=True)
_g=np.linspace(-6,15,2101);_d=np.interp(_g,[-6,-.4,1.2,7.,9.5,15],[1.,.97,.68,.55,.50,.55]);_F=np.r_[0,np.cumsum((_d[1:]+_d[:-1])*.5*np.diff(_g))];_F-=np.interp(0,_g,_F)
CALF=dict(calf=True,f=lambda s:np.interp(s,_g,_F),arm=.80,fluke=.76,eye=1.44,prm=dict(stars=.55,relief=.50,scars=0.),barn=False)
# ═════ her cross section: the same curves as the engine's skin(), without the painted grooves (those are sculpted now)
def spread(a,b,n,dens):
    """n places from a to b, closer together where dens is high"""
    g=np.linspace(a,b,4001);c=np.r_[0,np.cumsum((dens(g[1:])+dens(g[:-1]))*.5)];return np.interp(np.linspace(0,c[-1],n),c,g)
class Rows:
    """everything about her that depends only on the place along her, s"""
    def __init__(s,sv,calf=False):
        s.s=sv;s.calf=calf;x=s.x=-sv;s.o=WA.outline(sv).T.copy();w,top,mid,bot=s.o
        if calf:                                                                                   # rounder, a smaller throat, a thicker tail
            k=ss(-1.5,1.5,sv);w*=1+.03*k;top*=1+.16*k*ss(9.5,5.,sv);bot*=1-.20*k*ss(6.5,3.,sv);q=1+.26*ss(6.5,10.,sv)*ss(13.8,12.9,sv)
            for v in(w,top,bot):v*=q
        s.yu,s.zu,s.yl0,s.zl0=WA.lips(sv,0.);s.zl1=WA.lips(sv,1.)[3]-s.zl0;s.k=s.zl1/-math.sin(math.radians(1.)) # what a degree of open mouth does
        if calf:
            for a in(s.yu,s.yl0):b=ss(-.3,1.,sv);a[:]=a*(1-b)+w*b
        if calf:h=ss(-1.4,-2.2,sv);s.zu=s.zu-(s.zu-s.zl0)*.20*h                                     # her mouth is not yet so high, her forehead is rounder
        s.w=w;s.mid=mid;t=np.array([WA.arch(min(max(q,0),4.5)) for q in x])+.12+.05*np.exp(-((x-1.1)/.5)**2)-np.clip(x-4.45,0,1)*.35+.035*np.clip((x-3.9)/.4,0,1);j=ss(.35,1.45,x);t=top*(1-j)+t*j;tp=np.clip((x-4.44)/.42,0,1);s.top=s.zu+(t-s.zu)*np.sqrt(np.clip(1-tp*tp,0,1));s.bot0=bot
        if calf:s.top=s.top+.20*np.exp(-((sv+2.5)/1.25)**2)
        s.sag=(.55 if calf else 1.)*-.30*np.clip((x-.2)/1.5,0,1)*np.clip((4.95-x)/.7,.10,1)-.16*np.clip((3.6-x)/2,0,1)*np.clip(x/1.,0,1);s.narrow=.42*np.clip((x-.9)/1.6,0,1);d=.62 if calf else 1.
        s.fin=(np.exp(-((sv-7.35)/.34)**2)*.24+np.exp(-((sv-7.0)/.9)**2)*.09+np.exp(-((sv-7.62)/.16)**2)*.16)*d
        s.puff=np.exp(-((sv-2.6)/2.9)**2)
    def pose(s,gape=0.,breath=0.):
        g=-math.sin(math.radians(gape));s.yl=s.yl0;s.zl=s.zl0+s.k*g;s.bot=np.minimum(s.bot0,s.zl+s.sag);s.br=breath*s.puff;s.gap=np.maximum(s.zu-s.zl,0);return s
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
def wing(cv,sgn,J,t,a,k_=1.,up=None):
    """a flipper.  t (n,) metres from the shoulder, a (m,) round it: 0 the front edge, pi the back edge, sin>0 on top.   gives points (m,n,3), k, thickness"""
    k=t/5.15;K=np.clip(k,0,1);lead=np.interp(K,[0,.12,.35,.6,.85,.96,1.],[.40,.48,.53,.47,.18,-.16,-.505]);tail=np.interp(K,[0,.12,.35,.6,.85,.96,1.],[-.66,-.62,-.62,-.68,-.70,-.62,-.515]);thk=np.interp(K,[0,.12,.2,.38,.6,.85,1.],[.44,.30,.245,.195,.125,.065,.012])
    g=lambda v:np.convolve(np.pad(v,6,'edge'),np.hanning(15)[1:-1]/np.hanning(15).sum(),'valid') if len(v)>40 else v
    lead,tail,thk=g(lead),g(tail),g(thk);kn=sum((.058*(1-.35*q))*np.exp(-np.abs((K-q)/(.021*(1.1-.35*q)))**2.4) for q in KNOB);lead=lead+kn*(1.05-.5*K);tail=tail+.010*np.sin(K*61+1)*ss(.2,.4,K)*ss(1,.9,K)
    e=np.zeros((len(t),3));F=np.zeros((len(t),3,3))
    for i,q in enumerate(t):e[i],F[i]=cv.at(q*k_)
    p,Rv=J['v'][WA.NC+2];out=-F[:,:,0];fr=F[:,:,1];fr=fr*np.sign(fr[2]@Rv[:,0]);n_=np.cross(out,fr);c,q=np.cos(a)[:,None],np.sin(a)[:,None];mid=(lead+tail)/2;hw=(lead-tail)/2*np.sqrt(1-(1-np.clip((1-K)/.055,0,1))**2)
    x=np.sign(c)*np.abs(c)**.92;prof=np.sqrt(np.clip(1-x*x,0,1))*np.sign(q)*(.66+.34*x)*(.16+.84*ss(-1.08,-.05,x));bump=1+.55*np.clip(kn/.055,0,1)*np.exp(-((x-.80)/.24)**2);th=prof*thk*bump
    return (e[None]+(mid+hw*x)[...,None]*k_*fr[None]+(th*k_)[...,None]*n_[None]).astype(F32),k,np.abs(th)*2
def flukes(c,flex,lift,pitch,r,a,k_=1.):
    """the tail, two leaves with a notch between them.  r (n,) 0 root 1 tip, a (m,) 0 front edge 1 back edge.   four sheets (4,m,n,3): right top, right under, left top, left under; and thickness (m,n)"""
    from scipy.interpolate import PchipInterpolator as Pc
    p,F=c.at(13.22);F=F@WA.rot('y',pitch);x,y,z=F[:,0],F[:,1],F[:,2];k=[0,.10,.30,.50,.70,.88,1.];le=Pc(k,[.72,.36,-.04,-.47,-1.00,-1.55,-2.02]);tr=Pc([0,.05,.13,.30,.50,.70,.88,1.],[-.50,-.80,-1.02,-1.24,-1.38,-1.52,-1.77,-2.04]);r_=r**.92;a=a[:,None]
    A=a+.05*np.sin(a*9+r_[None]*3)*a*(1-a)*2.;lx=le(r_)[None]*(1-A)+tr(r_)[None]*A;w=np.clip((A-.75)*4,0,1)*np.clip(r_*5,0,1)*(1-r_);lx=lx+(.022*np.sin(r_*47)+.015*np.sin(r_*83+1)+.010*np.abs(np.sin(r_*71+2)))[None]*w
    ey=2.75*(r_+.035*np.sin(r_*math.pi))[None]*np.ones_like(lx);Z=lift*r_+flex*r_**2*1.3+.06*np.sin(r_*4.2);A_=np.clip(A,0,1);th=.150*(np.sqrt(A_)*(1-A_)*2.4)*(1-r_)[None]**1.1*(1-.3*r_)[None]+.012*np.sqrt(np.clip(A_*30,0,1))*np.sqrt(np.clip((1-A_)*30,0,1))*np.sqrt(np.clip((1-r_)*12,0,1))[None]
    q=np.clip(1-r_/.13,0,1)[None]**1.6;lx=lx*(1-q)+(.85-1.25*a)*q;ey=ey+.05*q;L=[]
    for g in(1,-1):
        for side in(1,-1):t=th*(1-q)+.13*np.sin(np.clip(a,0,1)*math.pi)*q;L.append(p+(lx*k_)[...,None]*x+(g*ey*k_)[...,None]*y+((Z[None]+side*t)*k_)[...,None]*z)
    return np.stack(L).astype(F32),th*2*(1-q)+.26*q
# ═════ round the eye: a (tailwards) and b (up) are metres on her skin
SA,ST=1.00,1.30                                                                                    # metres a step of s and of th is worth there
def reach_(phi):
    """how far the finer patch of skin goes, in each direction"""
    d=lambda c,w:np.exp(-(np.angle(np.exp(1j*(phi-c)))/w)**2);return .52-.245*d(3.96,.62)-.05*d(4.7,.8)
def opening(phi,o,ez=1.):
    """the edge of the lids.  o 0 shut 1 open"""
    c,s=np.cos(phi),np.sin(phi);up=s>0;bu=-.056+.119*o;bl=-.050-.026*o;x=.166*np.sign(c)*np.abs(c)**.96;y=np.where(up,bu*np.abs(s)**1.12*(1+.12*c),0)+np.where(~up,bl*np.abs(s)**1.25,0)
    y=np.where(up&(bu<0),-np.abs(y),y);t=-.20;return (x*math.cos(t)-y*math.sin(t))*ez,(x*math.sin(t)+y*math.cos(t))*ez
RB=.205;OUTB=.052                                                                                  # the ball, and how far it stands out of her
def ballh(a,b,ez=1.):R=RB*ez;return np.sqrt(np.clip(R*R-a*a-b*b,(.35*R)**2,None))-R+OUTB*ez
def lidh(phi,t,o):
    """how the folds round the eye stand out.  t 0 the edge of the lid, 1 where the patch ends"""
    up=ss(-.05,.80,np.sin(phi));dn=ss(-.05,.80,-np.sin(phi));sd=1-np.maximum(up,dn);w=.010*np.sin(phi*3+1)+.012*np.sin(phi*5+2);T=t+(w+.075*np.cos(phi)*up)*ss(.08,.4,t)
    g=lambda c,s_:np.exp(-((T-c)/s_)**2);cut=lambda c,s_:np.exp(-np.abs((T-c)/s_)**1.6)
    h=up*(.050*g(.10,.10)-.030*cut(.235,.030)+.040*g(.33,.085)-.024*cut(.455,.030)+.024*g(.56,.10)-.012*cut(.70,.03))+dn*(.026*g(.09,.085)-.013*cut(.20,.028)+.015*g(.30,.08)-.010*cut(.42,.030)+.009*g(.54,.09)-.004*cut(.66,.03))+sd*(.030*g(.12,.11)-.012*cut(.27,.03)+.014*g(.40,.10))
    return (h+.030*g(.28,.26))*ss(1.,.72,t)
class Body:
    """one animal, ready to be posed.  fine 1: 0.74 million triangles, for the film; 2: 2.7 million, for the whole picture high; 0: 0.25 million, small and far"""
    def __init__(s,look,fine=1,pack=None,bare=False):
        s.look=look;s.fine=fine;cf=look['calf'];q={0:.55,1:1.,2:1.95}[fine];n_=lambda v:int(round(v*q))
        s.sv=spread(WA.OUT[0,0],13.80,n_(500),lambda s_:.55+1.35*ss(.9,-.2,s_)+5*np.exp(-((s_+4.86)/.06)**2)+1.0*np.exp(-((s_+1.04)/.55)**2)+.9*np.exp(-((s_-7.45)/.6)**2)+.5*np.exp(-((s_+1.5)/.3)**2));s.n=len(s.sv);s.R=Rows(s.sv,cf)
        d=lambda t:1+.9*np.exp(-((np.abs(t)-EYE_T)/.22)**2)+3.*np.exp(-((np.abs(t)-HP)/.035)**2)+1.2*np.exp(-(t/.10)**2);k=n_(105)*2+1;s.tu=spread(-HP,HP,k,d);s.tu=(s.tu-s.tu[::-1])/2
        d=lambda t:1+3.*np.exp(-((np.abs(t-math.pi)-HP)/.035)**2);k=n_(150)*2+1;s.tl=spread(HP,3*HP,k,d);s.tl[k//2]=math.pi;s.kl=k//2
        s.wt=spread(-.30,5.15,n_(230),lambda t:1+1.2*ss(4.2,5.1,t));s.wa=spread(0,TAU,n_(60)+1,lambda a:1+2.2*np.exp(-(np.sin(a/2)/.22)**2)+2.*np.exp(-(np.cos(a/2)/.18)**2))
        s.fr=spread(0,1,n_(130),lambda r:1+1.5*np.exp(-(r/.06)**2)+1.*np.exp(-((r-1)/.05)**2));s.fa=spread(0,1,n_(56),lambda a:1+3*np.exp(-(a/.05)**2)+3*np.exp(-((a-1)/.05)**2))
        if bare:return
        s.pack=pack or packed();s.build(q)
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
        eyeR=lambda S_,T_:(lambda a,b:np.hypot(a,b)<.955*reach_(np.arctan2(b,a))*ez)((S_-EYE_S)*SA,-(np.abs(T_)-EYE_T)*ST)
        m,n=len(s.tu),s.n;g=grid(m,n);S_,T_=np.broadcast_to(s.sv,(m,n)),np.broadcast_to(s.tu[:,None],(m,n));ins=eyeR(S_,T_).ravel();g=g[~ins[g].all(1)];put('up',m,n,g,c6=S_,c7=T_,c8=0,c12=1)
        th=np.r_[s.tl[:s.kl+1],s.tl[s.kl:]-TAU];m=len(th);g=grid(m,n);g=g[~((g//n).min(1)==s.kl)|((g//n).max(1)!=s.kl+1)];S_,T_=np.broadcast_to(s.sv,(m,n)),np.broadcast_to(th[:,None],(m,n));ins=eyeR(S_,T_).ravel();g=g[~ins[g].all(1)];put('down',m,n,g,c6=S_,c7=T_,c8=0,c12=1)
        # the lining of the mouth, left and right
        s.ml=np.nonzero(s.sv<-1.30)[0];K=34;s.K=K;v=np.linspace(0,1,K)
        for sd in(1,-1):put('mouth',K,len(s.ml),grid(K,len(s.ml)),c6=s.sv[s.ml][None],c7=sd*HP,c8=6)
        # her strings, one every .145 m, as many as were painted
        s.ks=np.arange(10,34);s.sk=-.145*s.ks;na=10;s.va=np.linspace(0,1,15);
        for sd in(1,-1):
            for k in range(len(s.sk)):put('string',na,15,grid(na,15,True),c6=s.sk[k],c7=sd*HP,c8=5,c12=1,c13=s.va[None])
        # flippers and tail
        m,n=len(s.wa),len(s.wt)
        for sd in(0,1):put('wing',m,n,grid(m,n),c6=(np.clip(s.wt/5.15,0,1)*5)[None],c7=(s.wa/TAU if sd else 1-s.wa/TAU)[:,None],c8=1,c12=1,c14=1 if sd else -1)
        m,n=len(s.fa),len(s.fr)
        for k in range(4):put('fluke',m,n,grid(m,n),c6=(s.fr*3)[None],c7=s.fa[:,None],c8=2,c12=1,c14=(1,-1,-1,1)[k])
        # round the eyes: rings from the lid outwards; the first ones roll in under the lid, onto the ball
        s.ph=np.linspace(0,TAU,int(150*q)+1);s.rt=np.r_[-.10,-.045,0,spread(0,1,int(64*q),lambda t:1+1.6*np.exp(-(t/.2)**2))[1:]];m,n=len(s.ph),len(s.rt);s.edge=ss(-.10,.0,s.rt)
        for sd in(1,-1):put('lid',m,n,grid(m,n),c8=3,c13=(s.ph)[:,None],c14=np.clip(s.rt,0,1)[None],c15=1.35,c12=(.10+.90*ss(-.03,.13,s.rt))[None])
        s.ba=np.linspace(0,HP*1.02,int(36*q));s.bb=np.linspace(0,TAU,int(72*q)+1);m,n=len(s.ba),len(s.bb)
        for sd in(1,-1):put('ball',m,n,grid(m,n),c6=EYE_S,c7=sd*EYE_T,c8=4,c12=1)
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
            if nm in('up','down','wing','fluke'):S_=s.V0[o0:o0+m*n,6];T_=s.V0[o0:o0+m*n,7];s.h[e]=(height(pk,{'up':0,'down':0,'wing':2,'fluke':3}[nm],S_,T_)*k*(ss(-4.86,-4.80,S_) if nm in('up','down') else 1.)).astype(F32)
        r0=s.R.pose(5.)
        for (nm,o0,m,n),t in zip(s.at[:2],(s.tu,s.tl)):
            y,z=section(r0,t)[:2];g=np.hypot(np.gradient(y,t,axis=0),np.gradient(z,t,axis=0));g=g if nm=='up' else g[np.r_[0:s.kl+1,s.kl:len(t)]];s.V0[o0:o0+m*n,13]=g.ravel()
        s.mr=[];s.maps=pk['maps'];s.prm=s.look['prm']
    # ---- her, in one pose
    def __call__(s,P,eye=1.,look=(0.,0.),T=0.,wave=-99.):
        """P from levi.swim -> V (n,16) in her own space (x forward y left z up)"""
        f=s.look['f'];cf=s.look['calf']
        P=short(P,s.look)
        J=place(P);c=P['curve'];s.J=J;s.c=c;V=s.V;V[:]=s.V0;r=s.R.pose(P['gape'],P.get('breath',0.));Q,Rm=WA.frames(J,c,s.sv);s.Q,s.Rm=Q,Rm;X={}
        if cf:Q=s.Q=snout(Q,Rm,s.sv)
        for e,(nm,o0,m,n) in enumerate(s.at):
            if nm in('up','down'):
                if nm=='up':y,z,l=section(r,s.tu);Y=lay(Q,Rm,y,z,l);s.sheet(e,Y,-1.)
                else:
                    y,z,l=section(r,s.tl);Y=lay(Q,Rm,y,z);t=np.zeros((len(s.tl)*n,16),F32);i=np.r_[0:s.kl+1,s.kl:len(s.tl)];h=s.h[e].reshape(m,n)[np.r_[0:s.kl+1,s.kl+2:m]];h=np.ascontiguousarray(h);C.levi_sheet(ptr(Y),ptr(h),len(s.tl),n,ct.c_float(-1.),ptr(t));t=t.reshape(len(s.tl),n,16)[i].reshape(-1,16);v=V[o0:o0+m*n];v[:,:6]=t[:,:6];v[:,9:12]=t[:,9:12]
        (o1,m1),(o2,m2)=[(a[1],a[2]) for a in s.at[:2]];k=np.nonzero(r.gap<1e-4)[0]
        for a,b in((o1+k,o2+(m2-1)*s.n+k),(o1+(m1-1)*s.n+k,o2+k)):q=unit(V[a,3:6]+V[b,3:6]);V[a,3:6]=V[b,3:6]=q;x=(V[a,:3]+V[b,:3])*.5;V[a,:3]=V[b,:3]=x
        w=[e for e,a in enumerate(s.at) if a[0]=='wing']
        for e,(cv,sg) in zip(w,J['arm']):
            Y,k,th=wing(cv,sg,J,s.wt,s.wa,s.look['arm']);m,n=Y.shape[:2];o0=s.at[e][1];s.sheet(e,np.ascontiguousarray(Y),1.);v=V[o0:o0+m*n];cen=np.repeat(Y.mean(0)[None],m,0).reshape(-1,3)
            if ((v[:,:3]-cen)*v[:,3:6]).sum()<0:s.sheet(e,np.ascontiguousarray(Y),-1.)
            v[:,13]=th.ravel()
        F,th=flukes(c,P.get('flex',.35),P.get('lift',.10),P.get('pitch',0.),s.fr,s.fa,s.look['fluke']);pz=c.at(13.22)[1][:,2];w=[e for e,a in enumerate(s.at) if a[0]=='fluke']
        for q_,e in enumerate(w):
            Y=np.ascontiguousarray(F[q_]);o0,m,n=s.at[e][1:];a,b=Y[m//2,n//2],None;nn=np.cross(Y[m//2+1,n//2]-Y[m//2-1,n//2],Y[m//2,n//2+1]-Y[m//2,n//2-1])@pz;s.sheet(e,Y,math.copysign(1,nn)*(-1 if q_%2==0 else 1));V[o0:o0+m*n,13]=th.ravel()
        s.mouth(r,Q,Rm,T,wave);s.eyes(r,Q,Rm,eye,look)
        if len(s.bn):
            for j,(i,o0,b) in enumerate(zip(s.bi,s.bo,s.bn)):
                q=s.bq[int(b[5])%len(s.bq)];p,N,S_=V[i,:3],V[i,3:6],V[i,9:12];B_=np.cross(N,S_);a=b[6];U=S_*math.cos(a)+B_*math.sin(a);W=np.cross(N,U);M=np.stack([U,W,N]);k=len(q[0]);v=V[o0:o0+k];v[:,:3]=q[0]@(M*b[3])+p-N*b[3]*.10;v[:,3:6]=q[3]@M;v[:,9:12]=U
        return V
    def sheet(s,e,X,sg):
        nm,o0,m,n=s.at[e];h=s.h[e];C.levi_sheet(ptr(X),ptr(h),m,n,ct.c_float(sg),s.V.ctypes.data+o0*64)
    def mouth(s,r,Q,Rm,T,wave):
        j=s.ml;yu,zu,yl,zl,gap=(q[j] for q in(r.yu,r.zu,r.yl,r.zl,r.gap));g=np.clip(gap/.30,0,1);R_=np.minimum(np.minimum(.046,.40*gap),yu*.40);a=np.linspace(0,math.pi,9)[:,None];b=yu*.40;up=.13*g
        A=[yu-R_+R_*np.cos(a),zu-R_*np.sin(a)];l=[(yu-2*R_-.01*g,zu+up*.35),(yu*.90-2*R_-.02*g,zu+up*.9),(yu*.75-R_,zu+up),(b*1.15,zu+up*.6),(b,zu*.75+zl*.25),(b*.96,zu*.5+zl*.5),(b,zu*.25+zl*.75),(b*1.15,zl-up*.5)];l2=[(yl*.75-R_,zl-up),(yl*.90-2*R_-.02*g,zl-up*.9),(yl-2*R_-.01*g,zl-up*.35)]
        B=[yl-R_+R_*np.cos(a[::-1]),zl+R_*np.sin(a[::-1])];y=np.concatenate([A[0]]+[q[0][None] for q in l+l2]+[B[0]]);z=np.concatenate([A[1]]+[q[1][None] for q in l+l2]+[B[1]]);u=np.linspace(0,1,len(y));K=s.K;v=np.r_[u[:9],np.linspace(u[8],u[-9],K-16)[1:-1],u[-9:]]
        from scipy.interpolate import CubicSpline
        y=np.stack([np.interp(v,u,y[:,k]) for k in range(len(j))],1);z=np.stack([np.interp(v,u,z[:,k]) for k in range(len(j))],1)
        ao=np.interp(v,[0,u[6],u[8],u[11],.5,u[-12],u[-9],u[-7],1],[1,.75,.40,.10,.05,.10,.40,.75,1]);wm=np.interp(v,[0,u[4],u[8],u[10],.5,u[-11],u[-9],u[-5],1],[0,.25,1.,.7,.30,.7,1.,.25,0]);s.mg=(yu,zu,yl,zl,R_)
        wu=np.interp(v,[0,u[8],u[12]],[1,1,0])[:,None,None];n_=s.n;(o1,m1),(o2,m2)=[(a_[1],a_[2]) for a_ in s.at[:2]];E=[e for e,a_ in enumerate(s.at) if a_[0]=='mouth'];back=np.interp(v,[0,u[5],u[11],u[-12],u[-6],1],[0,0,1,1,0,0])[:,None]*(.42*ss(-3.9,-4.86,s.sv[j]))[None]
        for e,sd in zip(E,(1,-1)):
            Y=lay(Q[j],Rm[j],y*sd,z,back);o0,m,n=s.at[e][1:]                                       # the lining begins exactly where the skin of the lips ends
            for row,yy,zz,w_ in((o1+(m1-1)*n_ if sd>0 else o1,yu,zu,wu),(o2 if sd>0 else o2+(m2-1)*n_,yl,zl,wu[::-1])):Y+=(w_*(s.V[row+j,:3]-(Q[j]+yy[:,None]*sd*Rm[j][:,:,1]+zz[:,None]*Rm[j][:,:,2]))[None]).astype(F32)
            zero=np.zeros((m,n),F32);C.levi_sheet(ptr(Y),ptr(zero),m,n,ct.c_float(-1.*sd),s.V.ctypes.data+o0*64);s.V[o0:o0+m*n,12]=np.repeat(ao,n);s.V[o0:o0+m*n,13]=(wm[:,None]*g[None]).ravel()
        # the strings: tuned tight, thicker where they are tied; each one trembles while the light runs past
        sv=s.sv;I_=lambda q:np.interp(s.sk,sv[j],q);yu,zu,yl,zl,R_=(I_(q) for q in s.mg);p=np.stack([np.interp(s.sk,sv,Q[:,k]) for k in range(3)],1);Rk=np.stack([[np.interp(s.sk,sv,Rm[:,a_,b_]) for b_ in range(3)] for a_ in range(3)]).transpose(2,0,1);gp=zu-zl;top=np.stack([yu-1.9*R_,zu+.05*np.clip(gp/.3,0,1)],1);bot=np.stack([yl-1.9*R_,zl-.05*np.clip(gp/.3,0,1)],1);u=s.va
        run=np.exp(-np.clip(((s.sk-wave)/1.1)**2,0,60));E=[e for e,a_ in enumerate(s.at) if a_[0]=='string'];na=10;an=np.arange(na)/na*TAU;rad=np.linspace(.0145,.0075,len(s.sk))*np.clip(gp/.25,.35,1);prof=1+1.5*np.exp(-(u/.05)**2)+1.5*np.exp(-((1-u)/.05)**2)
        for q_,sd in enumerate((1,-1)):
            yy=top[:,:1]*(1-u)+bot[:,:1]*u;zz=top[:,1:]*(1-u)+bot[:,1:]*u;sh=(.012*run*np.sin(T*31+s.ks*1.9))[:,None]*np.sin(u*math.pi);Y=p[:,None]+(yy*sd)[...,None]*Rk[:,None,:,1]+zz[...,None]*Rk[:,None,:,2]+sh[...,None]*Rk[:,None,:,0]
            t=unit(Y[:,-1]-Y[:,0]);a1=Rk[:,:,0]-t*(Rk[:,:,0]*t).sum(1,keepdims=True);a1=unit(a1);a2=np.cross(t,a1);d=np.cos(an)[None,:,None]*a1[:,None]+np.sin(an)[None,:,None]*a2[:,None];X=Y[:,None]+d[:,:,None]*(rad[:,None]*prof[None])[:,None,:,None];o0=s.at[E[q_*len(s.sk)]][1];k=len(s.sk)*na*15;v=s.V[o0:o0+k];v[:,:3]=X.reshape(-1,3);v[:,3:6]=np.repeat(d[:,:,None],15,2).reshape(-1,3);v[:,9:12]=np.repeat(t[:,None],na*15,1).reshape(-1,3)
        s.S=[(top_,bot_) for top_,bot_ in zip(Y[:,0],Y[:,-1])]
    def base(s,S_,T_,r,Q,Rm):
        """points of her smooth body anywhere, for a whole (m,n) field of places on the head"""
        sh=S_.shape;a=S_.ravel();o=np.zeros((a.size,3));ix=np.clip(np.searchsorted(s.sv,a)-1,0,s.n-2);f=((a-s.sv[ix])/(s.sv[ix+1]-s.sv[ix]));L=lambda q:q[ix]*(1-f)+q[ix+1]*f;th=T_.ravel();b=np.abs(th);c,q=np.abs(np.cos(b)),np.abs(np.sin(b));sg=np.sign(th);y=np.where(b<=HP,L(r.yu)*q**.95*(1-L(r.narrow)*c**1.6),L(r.yl)*q**.72)*sg;z=np.where(b<=HP,L(r.zu)+(L(r.top)-L(r.zu))*c**1.02,L(r.zl)+(L(r.bot)-L(r.zl))*c)
        for k in range(3):o[:,k]=L(Q[:,k])+y*L(Rm[:,k,1])+z*L(Rm[:,k,2])
        return o.reshape(*sh,3)
    def eyes(s,r,Q,Rm,op,look):
        ez=s.ez;m,n=len(s.ph),len(s.rt);ph=s.ph[:,None];t=s.rt[None];tc=np.clip(t,0,1);ea,eb=opening(ph,op*(1.06 if s.look['calf'] else 1.),ez);ro=reach_(ph)*ez;oa,ob=ro*np.cos(ph),ro*np.sin(ph);k=tc;a=ea*(1-k)+oa*k;b=eb*(1-k)+ob*k;q=np.where(t<0,1+t*1.4,1.);a,b=a*q,b*q                    # under the lid the skin goes on inwards
        h=lidh(ph,tc,op)*ez*(.68 if s.look['calf'] else 1.);edge=ballh(ea,eb,ez)+.014*ez;w=np.exp(-(tc/.10)**2);hf=np.where(t<0,ballh(a,b,ez)-.012+(.026*ez)*(1+t*10)*(t>-.06),edge*w+h*(1-.0*w)+edge*(1-w)*np.exp(-(tc/.30)**2)*.6+.0045*ss(.6,.9,tc));lo_=ballh(a,b,ez)+.010*ez;hf=np.where((t>=0)&(a*a+b*b<(RB*ez)**2*.90),lo_+np.logaddexp(0,(hf-lo_)/.006)*.006,hf)      # and the skin never sinks into the ball, not even when the eye is shut
        E=[e for e,q_ in enumerate(s.at) if q_[0]=='lid'];G=[e for e,q_ in enumerate(s.at) if q_[0]=='ball'];hb=None;s.eye=[]
        for e,g,sd in zip(E,G,(1,-1)):
            S_=EYE_S+a/SA;T_=(EYE_T-b/ST)*sd;X=s.base(S_,T_,r,Q,Rm);dS,dT=(s.base(S_+x,T_+y,r,Q,Rm)-s.base(S_-x,T_-y,r,Q,Rm) for x,y in((.14,0),(0,.06)))
            p0=s.base(np.array([[EYE_S-.05,EYE_S,EYE_S+.05]]),np.array([[EYE_T*sd]*3]),r,Q,Rm)[0];p1=s.base(np.array([[EYE_S]*2]),np.array([[(EYE_T-.04)*sd,(EYE_T+.04)*sd]]),r,Q,Rm)[0];A=unit(p0[2]-p0[0]);B=unit(p1[0]-p1[1]);B=unit(B-A*(A@B));N=np.cross(A,B);N*=np.sign(N@Rm[np.searchsorted(s.sv,EYE_S)][:,1]*sd);O_=p0[1]
            Nf=unit(np.cross(dS,dT));Nf*=np.sign((Nf@N).mean());Y=np.ascontiguousarray((X+Nf*hf[...,None]).astype(F32));o0=s.at[e][1];v0=ring(Y);v=s.V[o0:o0+m*n];k_=np.sign((v0[:,3:6]*Nf.reshape(-1,3)).sum(1).mean())
            if len(s.mr)<2:                                                                    # kept from one fixed pose, never from the picture that happens to come first
                e9=opening(ph,.90,ez);a9,b9=(q*(x*(1-tc)+y*tc) for x,y in zip(e9,(oa,ob)));S9,T9=EYE_S+a9/SA,(EYE_T-b9/ST)*sd;Q9=np.stack([-s.sv,0*s.sv,0*s.sv],1);R9=np.broadcast_to(np.eye(3),(s.n,3,3));s.mr.append((np.linalg.norm(s.base(S9,T9+.06,r,Q9,R9)-s.base(S9,T9-.06,r,Q9,R9),axis=2)/.12).ravel())
                s.h.setdefault('lid',[]).append((height(s.pack,0,S9.ravel(),T9.ravel())*(1. if not s.look['calf'] else .75)).astype(F32)*ss(.0,.5,np.broadcast_to(tc,(m,n)).ravel()).astype(F32))
            hh=s.h['lid'][0 if sd==1 else 1][:,None];v[:,3:6]=v0[:,3:6]*k_;v[:,:3]=Y.reshape(-1,3)+v[:,3:6]*hh;v[:,6]=S_.ravel();v[:,7]=T_.ravel();v[:,15]=s.mr[0 if sd==1 else 1];v[:,9:12]=unit(dS).reshape(-1,3)
            # the ball itself, and where it looks: look = (forward, up) in radians
            ca=np.cos(s.ba)[:,None];sa=np.sin(s.ba)[:,None];d=np.stack([ca*np.ones(len(s.bb)),sa*np.cos(s.bb)[None],sa*np.sin(s.bb)[None]],2);W=np.stack([N,A,B]);o0=s.at[g][1];k=d.shape[0]*d.shape[1];v=s.V[o0:o0+k];Rb=RB*ez;cor=1+.045*ss(.70,.95,d@self_dir(look));v[:,:3]=(O_+N*(OUTB*ez-Rb)+(d*cor[...,None]*Rb)@W).reshape(-1,3);v[:,3:6]=(d@W).reshape(-1,3);v[:,9:12]=A
            G_=gaze(look);l=d@G_.T;v[:,13:16]=l.reshape(-1,3);da,db=d[...,1]*Rb,d[...,2]*Rb;v[:,12]=.55+.45*ss(.0,.05,(np.interp(np.arctan2(db,da)%TAU,s.ph,np.hypot(ea,eb)[:,0])-np.hypot(da,db))).ravel()-.34*ss(-.02,.075,db).ravel();s.eye.append((O_+N*OUTB*ez,N,A,B))
def short(P,look):
    """the calf is the same swimmer with a shorter back: every bend is kept, the bones between are shorter"""
    if not look['calf']:return P
    c=P['curve'];f=look['f'];L=c.L;k=np.gradient(f(L),L);d=np.diff(c.C,axis=0)*((k[1:]+k[:-1])*.5)[:,None];C_=np.r_[np.zeros((1,3)),np.cumsum(d,0)];i=int(np.searchsorted(L,3.2));c2=levi._m.Curve.made(C_+c.C[i]-C_[i],c.F);c2.L=L;return dict(P,curve=c2,arm=[a*look['arm'] for a in P['arm']])
def snout(Q,Rm,sv):x=np.clip(-1.0-sv,0,None);return Q-Rm[:,:,0]*(.20*x*x/(x+.8))[:,None]
def ring(Y):
    """a sheet whose first and last row are the same: normals without a seam"""
    m,n=Y.shape[:2];Y=np.ascontiguousarray(np.concatenate([Y[-2:-1],Y,Y[1:2]]));o=np.zeros(((m+2)*n,16),F32);z=np.zeros((m+2,n),F32);C.levi_sheet(ptr(Y),ptr(z),m+2,n,ct.c_float(1.),ptr(o));return o[n:-n]
def gaze(l):
    a,b=l;ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b);f=np.array([ca*cb,-sa*cb,sb]);u=np.array([0,0,1.]);x=np.cross(u,f);x/=np.linalg.norm(x);return np.stack([f,x,np.cross(f,x)])
def self_dir(l):return gaze(l)[0]
def place(P):
    """head, jaw and shoulders: the part of the engine's place() that her skin needs"""
    c=P['curve'];J={};p0,R0=c.at(-.06);h=P['head'];RS=R0@WA.rot('y',-h[0])@WA.rot('z',h[1])@WA.rot('x',h[2]);J['skull']=(RS,p0+RS@np.array([.05,0,.03]));AT=levi._m.AT;J['v']={i:(lambda q:(q[0],q[1]))(c.at(AT[i])) for i in(WA.NC+2,WA.NC+4)};J['arm']=[];p,R=J['v'][WA.NC+2]
    for q,s in enumerate((1,-1)):sh=p+R@np.array([-.02,1.36*s,-1.30]);W=np.array(P['arm'][q],float)*[1,s,1];W=sh+W@R.T;cv=levi._m.Curve(W,200,up=R@np.array(P['armup'][q])*1.);cv.L0=cv.L;J['arm'].append((cv,s))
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
    z=np.load(f);o=dict(barn=z['barn'].astype(F32),H={},ref=[]);M=(LMap*5)()
    for k in range(5):
        if f'g{k}' not in z:continue
        im=[cv2.imdecode(z[f'{c}{k}'],cv2.IMREAD_GRAYSCALE) for c in 'gtpo'];h,w=im[0].shape;im=[q if q.shape==(h,w) else cv2.resize(q,(w,h),interpolation=cv2.INTER_LINEAR) for q in im];u0,u1,v0,v1,texel=z[f'r{k}'];wrap=k<2;m=M[k];m.w,m.h,m.wrap=w,h,wrap;m.u0,m.ku,m.v0,m.kv,m.texel=u0,1/(u1-u0),v0,1/(v1-v0),texel;l=0
        dec=lambda x:(lambda a:a*np.abs(a)*2)((x.astype(F32)-128)/127);enc=lambda g:np.clip(128.5+127*np.sign(g)*np.sqrt(np.abs(g)*.5),1,255).astype(np.uint8);L=[dec(im[0]),dec(im[1]),im[2].astype(F32),im[3].astype(F32)]
        while True:
            q=np.stack([enc(L[0]),enc(L[1]),np.clip(L[2]+.5,0,255).astype(np.uint8),np.clip(L[3]+.5,0,255).astype(np.uint8)],2) if l else np.stack(im,2);q=np.ascontiguousarray(q);o['ref'].append(q);m.p[l]=q.ctypes.data;l+=1
            if min(L[0].shape)<=16 or l>=10 or L[0].shape[0]%2 or L[0].shape[1]%2:break
            L=[cv2.resize(x,(x.shape[1]//2,x.shape[0]//2),interpolation=cv2.INTER_AREA) for x in L]
        m.n=l
    for k in(0,1,2,3):
        if f'h{k}' in z:h=z[f'h{k}'].astype(F32)*.001;o['H'][k]=(cv2.GaussianBlur(np.vstack([h[-8:],h,h[:8]]) if k<2 else h,(0,0),1.)[8:-8] if k<2 else cv2.GaussianBlur(h,(0,0),1.),z[f'r{k}'])
    o['maps']=M;_K[f]=o;return o
def height(pk,k,S_,T_):
    """how far the sculpted skin stands out at places s, th.  k 0 body, 2 flipper, 3 tail"""
    def one(k):
        if k not in pk['H']:return np.zeros(len(S_),F32)
        h,r=pk['H'][k];H_,W_=h.shape;x=np.clip((S_-r[0])/(r[1]-r[0])*W_-.5,0,W_-1.001);y=(T_-r[2])/(r[3]-r[2])*H_-.5
        if k<2:h=np.vstack([h[-1:],h,h[:2]]);y=np.mod(y,H_)+1
        else:y=np.clip(y,0,H_-1.001)
        return cv2.remap(h,x.astype(F32).reshape(-1,1) if len(x)<30000 else x.astype(F32).reshape(1,-1)[:, :].reshape(-1,1)[:30000],y.astype(F32).reshape(-1,1)[:30000],cv2.INTER_LINEAR).ravel() if len(x)<=30000 else np.concatenate([cv2.remap(h,x[i:i+30000].astype(F32).reshape(-1,1),y[i:i+30000].astype(F32).reshape(-1,1),cv2.INTER_LINEAR).ravel() for i in range(0,len(x),30000)])
    if k!=0:return one(k)
    w=ss(.48,.72,S_);return one(0)*(1-w)+one(1)*w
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
    kw=dict(gape=0. if not calf else 0.);kw.update({a:k.pop(a) for a in('amp','roll','breath','bend','coast','wings','gape','up','arms','seed') if a in k});only=k.pop('only',None);fine=k.pop('fine',1);eye=k.pop('eye',None);look=k.pop('look',None);wet=float(k.pop('wet',0.));run=k.pop('wet_run',T);see=k.pop('see',None);stars=k.pop('stars',1.);sharp=k.pop('sharp',1.);eye_light=k.pop('eye_light',1.);seed=kw.get('seed',0)+(5 if calf else 0)
    pose=levi.swim(levi.Path(world2whale(pts,scale)),d,stroke,t=T,**kw);q=dict(scale=scale)
    if only=='pose':return dict(q,pose=pose,calf=calf)
    B=body(calf,fine) if NEW else None
    if not NEW or not calf:q['V'],q['S']=whale_mesh(pose,scale)                                    # the old, simple shape goes along: films ask it where she is, and an older painter draws it
    if NEW:
        if look is None:look=gaze_of(T,seed)
        eye=lids_of(T,seed) if eye is None else eye;X=B(pose,eye,look,T,k.get('wave',-99.));o=np.empty((len(X),16),F32);w3=lambda a,b,m=1.:(o.__setitem__((slice(None),b),X[:,a]*m),o.__setitem__((slice(None),b+1),X[:,a+2]*m),o.__setitem__((slice(None),b+2),-X[:,a+1]*m));w3(0,0,scale);w3(3,3);w3(9,9);o[:,6:9]=X[:,6:9];o[:,12:]=X[:,12:]
        pr=B.prm;q['near']=dict(V=np.ascontiguousarray(o),I=B.I,M=B.maps,prm=[pr['stars']*stars,pr['relief'],pr['scars'],wet,run,16.,eye_light,0.,sharp]);q['eyes']=[tuple(np.array([v[0]*m,v[2]*m,-v[1]*m]) for v,m in((p,scale),(n,1),(a,1),(b,1))) for p,n,a,b in B.eye]
        if calf:q['V']=np.ascontiguousarray(o[:,:9])
    q.update(k);return q
def whale(T,pts,d,scale,stroke,**k):
    """the mother.  the same arguments as kit.whale (amp roll breath bend coast wings gape up | glow wave lit hue fade mirror), and:
       fine   0 far away, 1 the film (default), 2 when her head or more fills the picture
       eye    0 shut .. 1 open (by itself: heavy lids, a slow blink every 7 s).   look=(forward,up) radians: where she looks (by itself: slowly round)
       wet    0..1 water running over her skin, 1 just after she came up.   stars: how many (1).   eye_light: how much the amber glows by itself (1)"""
    return _animal(False,T,pts,d,scale,stroke,k)
def calf(T,pts,d,scale,stroke,**k):
    """her calf: shorter, rounder, bigger head, eyes and fins, smooth skin, fewer stars.   scale .46 of the mother's looks right (pair() does it all); give it a quicker stroke (1.6 times)"""
    k.setdefault('hue',(.80,.47,.86,.55,.80,1.));return _animal(True,T,pts,d,scale,stroke,k)       # a rosier night than the mother's
def beside(pts,side=1.,up=0.,out=5.):
    """a way for the calf: out metres to one side of the mother's way (1 her left, -1 her right), up metres higher"""
    P=np.asarray(pts,float);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;l=np.cross([0,1.,0],t);l/=np.linalg.norm(l,axis=1)[:,None]+1e-9;return P+l*side*out+np.array([0,up,0])
def pair(T,pts,d,scale,stroke,small=.46,side=-1.,out=2.6,up=-3.0,back=.8,quick=1.6,calf_={},**k):
    """[mother, calf]: the calf swims close at her side, under her flipper, on the way she swims.  where it is now they never touch, through whole beats of the tail (about a metre stays free at scale 2.1); nearer or higher her flipper goes through it.  out, up, back in units of the mother's scale: metres / scale.   small: how big next to her.   quick: how much faster it beats its tail.   calf_: settings only for the calf"""
    c=dict(k);[c.pop(a,None) for a in('look','eye','gape','wave')];c.update(calf_);m=whale(T,pts,d,scale,stroke,**k);w=levi.Path(world2whale(pts,scale)).L[-1];P=beside(pts,side,up*scale,out*scale);r=levi.Path(world2whale(P,scale)).L[-1]/w
    return [m,calf(T,P,(d-back)*r/small,scale*small,stroke*quick,**c)]
def way_length(pts,scale):return float(levi.Path(world2whale(pts,scale)).L[-1])

# ═════ the water that runs off her when she comes up
_A={}
class Edge:
    """the places where water leaves her: lips, chin, folds of the throat, belly, the back edges of the flippers and of the tail"""
    def __init__(s,look,n=1.):
        g=np.random.default_rng(6);s.look=look;m=int(420*n);sv=g.uniform(-4.7,12.9,m);a=np.where(g.random(m)<.42,g.normal(1.66,.10,m),g.uniform(1.7,3.1,m));a=np.where(sv>7.5,g.uniform(1.5,3.1,m),a);o=np.argsort(sv);s.sv=sv[o];s.th=(a*np.where(g.random(m)<.5,-1,1))[o];s.R=Rows(s.sv,look['calf']);k=int(84*n);s.wt=np.sort(g.uniform(.5,5.12,k));k=int(66*n);s.fr=np.sort(g.uniform(.05,.995,k));s.n=m+2*len(s.wt)+2*len(s.fr);s.big=np.r_[g.uniform(.6,1.,m),np.full(s.n-m,1.)]
    def __call__(s,P):
        P=short(P,s.look);J=place(P);c=P['curve'];r=s.R.pose(P['gape'],P.get('breath',0.));Q,Rm=WA.frames(J,c,s.sv)
        if s.look['calf']:Q=snout(Q,Rm,s.sv)
        b=np.abs(s.th);co,q=np.abs(np.cos(b)),np.abs(np.sin(b));lo=b>HP;y=np.where(lo,r.yl*q**.72,r.yu*q**.95*(1-r.narrow*co**1.6))*np.sign(s.th);z=np.where(lo,r.zl+(r.bot-r.zl)*co,r.zu+(r.top-r.zu)*co**1.02);o=[Q+y[:,None]*Rm[:,:,1]+z[:,None]*Rm[:,:,2]]
        for cv,sg in J['arm']:o.append(wing(cv,sg,J,s.wt,np.array([math.pi]),s.look['arm'])[0][0])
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
    wob=lambda k,q:(.55*np.sin(k*step*(3.1+2*q_)+I*(1.7+q)+q*5)+.35*np.sin(k*step*7.3+I*2.9*q)+.9*(h(k*.01,I*.013,q+3)-.5)*r2**2)*sc*.22
    def at_(j,w):                                                                                  # a bead of water let go at step j, w seconds later
        return X[kk+j]+V_[kk+j]*(.80*(1-np.exp(-.9*w))/.9)[...,None]+np.stack([wob(K+j,1.)*w,-4.9*w*w,wob(K+j,2.)*w],2)
    U1=np.maximum(U,0);U0=np.maximum(U-step,0);a=at_(0,U1);nx=np.where((U-step>0)[...,None],at_(1,U0),X[k1-need[0]]*(1-(T/step-k1))+X[k1+1-need[0]]*(T/step-k1))                                              # the thread goes from each bead to the next
    tear=ss(.18+.55*r2,.42+.80*r2,U1);R0,R1=thick(0),thick(1);rr=r*(sc/2.1);fade=ss(0,.05,U1)*np.exp(-U1*.55);col=np.asarray(col);O=[]
    def rows(p,q,ra,li,al):
        ok=(U>0)&(ra>rr*.05)&(p[...,1]>0)&(q[...,1]>0);O.append(np.concatenate([p,q,ra[...,None],col*.33*(li*fade)[...,None],(al*fade)[...,None]],2)[ok])
    ln_=np.linalg.norm(nx-a,axis=2)
    for t in(0,1,2,3):                                                                             # the thread: four short pieces, thinnest in the middle when it is about to tear
        x=(t+.5)/4;ra=rr*(R0*(1-x)+R1*x)*np.clip(1-tear*(1.05+1.1*math.sin(math.pi*x)),0,1);e=np.minimum(.79*ra/np.maximum(ln_,1e-6),.124)[...,None];rows(a+(nx-a)*(t/4+e),a+(nx-a)*((t+1)/4-e),ra,.50+.45*along(K,4.,3.),.26)   # pieces end where the next one begins, so the joints are no brighter
    sp=.72+.40*np.sin(U*17+I*3+K);dr=ss(.15,.8,tear);back_=at_(0,np.maximum(U1-.012,0));rows(a,back_,rr*R0**.6*(.50+.95*r1**2)*dr,sp,.42);m=.5*(a+nx);rows(m,m+(back_-a),rr*R0**.6*(.22+.30*r2)*dr,sp,.40)          # and the drops: one big, one small between two big ones
    return np.concatenate(O)
def wet_since(T,t0,dry=7.):
    """how wet her skin is, for wet=: t0 is when she came up"""
    return float(ss(t0-.4,t0+.1,T)*np.exp(-max(T-t0-.8,0)/dry))
