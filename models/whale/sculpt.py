"""her skin, sculpted: 21 million places on her, each pushed in or out by hand-made rules, then baked into maps of slopes for the painter.
   python3 sculpt.py [body] [fins] [lids]     about two minutes;  writes whale.npz (light) and keeps the fine sculpture in nightshow/build/whale_fine/"""
import sys,os,math,time,numpy as np,cv2
import model as M
from model import ss,TAU,HP,F32,EYE_S,EYE_T,WA,Rows,section
FINE=os.environ.get('WHALE_FINE',os.path.normpath(M.HERE+'/../../nightshow/build/whale_fine'))+'/';os.makedirs(FINE,exist_ok=True)
R=np.random.default_rng(2027);bl=lambda a,r:cv2.GaussianBlur(a,(0,0),r) if r<14 else cv2.resize(cv2.GaussianBlur(cv2.resize(a,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),r/4),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)
def noise(h,w,cy,cx,seed,wrap=True):
    """soft random hills, cy by cx of them, round 0 +-1"""
    g=np.random.default_rng(seed).normal(size=(int(cy),int(cx)+3)).astype(F32);
    if wrap:g=np.vstack([g[-3:],g,g[:3]]);p=int(round(3*h/int(cy)));q=cv2.resize(g,(int(w*(cx+3)/cx),h+2*p),interpolation=cv2.INTER_CUBIC);return q[p:p+h,:w]
    return cv2.resize(g,(int(w*(cx+3)/cx),h),interpolation=cv2.INTER_CUBIC)[:,:w]
arc=lambda U:np.sin(np.clip(U,0,1)*math.pi).clip(0,1)
class Skin:
    """a sheet of skin laid flat.  X its places in metres; H how far it stands out; Z pale marks (-1 dark .. 1 white)"""
    def __init__(s,X,s_,th,wrap=0,split=None,corner=-1.33):
        s.corner=corner;s.X=X.astype(F32);s.s=s_;s.th=th;s.h,s.w=X.shape[:2];s.wrap=wrap;s.split=split;s.H=np.zeros((s.h,s.w),F32);s.Z=np.zeros((s.h,s.w),F32);s.O=np.ones((s.h,s.w),F32);Xs=np.gradient(s.X,axis=1);Xt=s.dv(s.X);s.ls=np.linalg.norm(Xs,axis=2);s.S=Xs/(s.ls[...,None]+1e-9);N=np.cross(Xs,Xt);N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12;s.N=N;s.fix=None;s.Xt=Xt
    def dv(s,A):
        if s.split is None:return np.gradient(A,axis=0)
        o=np.concatenate([np.gradient(A[:s.split],axis=0),np.gradient(A[s.split:],axis=0)]);k=s.split;m=s.s>s.corner                 # behind the mouth her skin goes round without a break
        for i in(0,k-1,k,s.h-1):o[i][m]=((A[(i+1)%s.h]-A[i-1])*.5)[m]
        return o
    def orient(s,ref):
        k=np.sign((s.N*ref).sum(2).mean()) if s.split is None else None
        if k is not None:s.N*=k
        else:
            for a,b in((0,s.split),(s.split,s.h)):s.N[a:b]*=np.sign((s.N[a:b]*ref[a:b]).sum(2).mean())
        s.B=np.cross(s.N,s.S);s.a=(s.Xt*s.S).sum(2);s.b=(s.Xt*s.B).sum(2);s.lt=np.linalg.norm(s.Xt,axis=2);return s
    def rc(s,p):return int(np.clip((p[1]-s.th[0])%(TAU if s.wrap else 1e9)/(s.th[1]-s.th[0])+.5,0,s.h-1)),int(np.clip((p[0]-s.s[0])/(s.s[1]-s.s[0])+.5,0,s.w-1))
    def near(s,p,r):
        """a window round a place: slices, distance, and local x (along her) y (across)"""
        i,j=s.rc(p);di=int(r/max(s.lt[i,j],1e-4)*2.6)+2;dj=int(r/max(s.ls[i,j],1e-4)*1.8)+2;ii=np.arange(i-di,i+di+1);ii=ii%s.h if s.wrap else ii[(ii>=0)&(ii<s.h)]
        if s.split is not None and p[0]<s.corner-.09:ii=ii[(ii<s.split)==(i<s.split)]
        ii=np.unique(ii) if len(ii)<=s.h else np.arange(s.h);jj=slice(max(0,j-dj),min(s.w,j+dj+1));ix=np.ix_(ii,np.arange(s.w)[jj]);d=s.X[ix]-s.X[i,j];return ix,np.sqrt((d*d).sum(2)),(d*s.S[i,j]).sum(2),(d*s.B[i,j]).sum(2)
    def dist(s,P,r):
        """distance to a line drawn over places P: window array with r beyond"""
        P=np.asarray(P,float);l=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,1])*(1.6 if s.wrap else 2.2)))];q=np.stack([np.interp(np.linspace(0,l[-1],200),l,P[:,k]) for k in(0,1)],1);x=np.array([s.X[s.rc(p)] for p in q]);l2=np.linalg.norm(x[1:]-x[:-1],axis=1).sum();m=int(max(len(P),min(l2/max(r*.03,.002),900)));P=np.stack([np.interp(np.linspace(0,l[-1],m),l,P[:,k]) for k in(0,1)],1);D=np.full((s.h,s.w),r*1.0,F32);U=np.zeros((s.h,s.w),F32);n=len(P)
        for k,p in enumerate(P):
            ix,d,x,y=s.near(p,r);q=D[ix];b=d<q;q=np.where(b,d,q);D[ix]=q;u=U[ix];U[ix]=np.where(b,k/max(n-1,1),u)
        U=np.where(D<r*.999,U,0);W=(D<r*.999).astype(F32);W2=cv2.GaussianBlur(W,(0,0),2.);U=np.where(W>0,cv2.GaussianBlur(U,(0,0),2.)/np.maximum(W2,1e-3),0).astype(F32);D=cv2.GaussianBlur(D,(0,0),1.6) if r>.05 else D;return D,U
    def done(s,ao=(.020,.05,.14,.30),ak=(1.6,1.3,1.0,.6)):
        """slopes along and across, and how open each place is"""
        hs=np.gradient(s.H,axis=1)/s.ls;ht=s.dv(s.H);gb=(ht-s.a*hs)/np.where(np.abs(s.b)<1e-5,1e-5,s.b);t=float(np.median(s.ls)*.5+np.median(s.lt)*.5);o=np.ones_like(s.H);pad=64;H=np.vstack([s.H[-pad:],s.H,s.H[:pad]]) if s.wrap else np.pad(s.H,((pad,pad),(0,0)),'edge')
        for r,k in zip(ao,ak):
            d=(bl(H,r/t)[pad:-pad]-s.H)/r;d=np.clip(d,0,None);o*=1/(1+k*2.6*d*d/(d+.12))
        s.gs,s.gb,s.ao,s.t=np.clip(hs,-1.95,1.95),np.clip(gb,-1.95,1.95),np.clip(o*s.O,.03,1),t;return s
def smooth_path(P,n):from sculptor import spline;return spline(np.array(P,float),n)
sys.path.insert(0,M.ENG+'/whale')
KN=[(-4.62,0.),(-4.33,.0),(-4.02,.0),(-3.70,.0),(-3.36,.0),(-3.02,.0),(-2.66,0.),(-2.30,.0)]
KN+=[(-4.52+.40*k+.06*math.sin(k*2.1+g),g*(1.00+.05*k-.03*(k>4)*(k-4)+.05*math.sin(k*3.3+g))) for k in range(7) for g in(1,-1)]                       # along the edge of the upper jaw
KN+=[(-4.30+.55*k+.05*math.sin(k*4+g),g*(.52+.05*k+.05*math.sin(k*2.7+2*g))) for k in range(4) for g in(1,-1)]
KN+=[(-4.60+.40*k+.05*math.sin(k*1.7+g),g*(1.93+.06*(k%2)+.02*k)) for k in range(8) for g in(1,-1)]                                                     # along the lower jaw
KN+=[(-4.66,2.45),(-4.66,-2.45),(-4.40,2.62),(-4.38,-2.70),(-4.72,3.1)]
def pleats(k,s_,th,X):
    """the long folds of her throat: 28 furrows, round between, narrow and deep, each with its own beginning and end"""
    H=k.H;up=np.abs((th+math.pi)%TAU-math.pi);r=np.random.default_rng(5);lt=k.lt/(th[1]-th[0]) if 0 else None
    metre=k.lt/abs(k.th[1]-k.th[0]);S=s_[None];O=np.zeros_like(H);r0=np.random.default_rng(12)
    for j in range(8,15):
        for g in(1,-1):
            c=(2*j+1)*math.pi/30*g;c=c%TAU;a=-4.60+.62*(14-j)*.45+r0.uniform(-.12,.22);b=np.interp(j,[8,10,14],[4.7,6.3,7.2])+r0.uniform(-.7,.4);w=.010*np.sin(s_*1.1+r0.uniform(0,6))+.006*np.sin(s_*2.9+r0.uniform(0,6));rows=np.abs((k.th-c+math.pi)%TAU-math.pi)<.20;i=np.nonzero(rows)[0]
            t=((k.th[i]-c+math.pi)%TAU-math.pi)[:,None]-w[None];d=np.abs(t)*metre[i];e=ss(a,a+.7,s_)*ss(b,b-1.3,s_);dep=(.088*(.75+.25*np.interp(j,[8,14],[0,1])))*e;wd=.026+.014*e;v=1/(1+(d/wd)**2.2);sh=np.exp(-((d-.085)/.055)**2)*.016*e;fa=ss(.198,.12,np.abs(t));v=v*fa;sh=sh*fa;H[i]+=(-dep*v+sh).astype(F32);k.Z[i]-=(v**2*.35*e).astype(F32)
    for j in range(8,14):                                                                         # thinner ones that come and go on the crests
        for g in(1,-1):
            for q in range(2):
                c=((2*j+2)*math.pi/30*g+r0.uniform(-.018,.018))%TAU;a=r0.uniform(-3.6,2.6);b=a+r0.uniform(1.6,4.2);w=.012*np.sin(s_*1.4+r0.uniform(0,6));i=np.nonzero(np.abs((k.th-c+math.pi)%TAU-math.pi)<.075)[0];t=((k.th[i]-c+math.pi)%TAU-math.pi)[:,None]-w[None];d=np.abs(t)*metre[i];e=ss(a,a+.6,s_)*ss(b,b-.8,s_)*ss(5.8,4.6,s_);H[i]-=(.024*e/(1+(d/.018)**2.2)*ss(.074,.045,np.abs(t))).astype(F32)
def base(s_,th,split):
    r=Rows(s_).pose(0.,0.,.3);y=[];tt=(th+math.pi)%TAU-math.pi
    a=section(r,th[:split]);b=section(r,th[split:]);y=np.concatenate([a[0],b[0]]);z=np.concatenate([a[1],b[1]]);x=np.repeat(-s_[None],len(th),0);x=x.astype(float);x[:split]-=a[2];return np.stack([x,y,z],2),r
def common(k,s_,th,body):
    """what is all over her: folds, muscle, the grain of old skin"""
    h,w=k.h,k.w;L=(s_[-1]-s_[0]);n=lambda m,seed,ax=1.:noise(h,w,max(8/m,4),max(L/m/ax,3),seed);k.H+=.0085*n(1.1,1)+.0040*n(.42,2)+.0016*n(.16,3,1.6);f=n(.055,4,2.2);k.H+=.0011*f-.0009*np.abs(n(.034,5,2.6));k.H+=0.
    k.Z+=.10*np.clip(n(.5,7)-.9,0,1)+.05*n(.09,8)
def scars(k,seed,n1,n2,n3,rng,shy=None):
    r=np.random.default_rng(seed)
    def ok(p):return shy is None or shy(p)
    for _ in range(n1):                                                                           # long thin lines, now and then two or three side by side
        p=np.array([r.uniform(*rng),r.uniform(-HP*.95,HP*1.9)]);
        if not ok(p):continue
        a=r.uniform(0,TAU);l=r.uniform(.15,.9);c=r.normal()*1.2;m=1 if r.random()<.6 else r.integers(2,5);of=r.uniform(.035,.06);u=np.linspace(0,1,int(l/.012)+4)
        for q in range(m):
            x=np.cumsum(np.cos(a+c*u))*l/len(u);y=np.cumsum(np.sin(a+c*u))*l/len(u);P=np.c_[p[0]+x-math.sin(a)*of*q,p[1]+(y+math.cos(a)*of*q)*.55]
            P=P[(P[:,0]>k.s[0])&(P[:,0]<k.s[-1])]
            if len(P)<4:continue
            w=r.uniform(.0035,.008);D,U=k.dist(P,.03);e=arc(U)**.5;v=np.exp(-(D/w)**2)*(D<.03)*e;b=r.uniform(.35,.95);k.Z=np.maximum(k.Z,b*v);k.H+=(-.0022*np.exp(-(D/w)**2)+.0010*np.exp(-((D-w*2)/w)**2))*(D<.03)*e
    for _ in range(n2):                                                                           # rings where barnacles sat, and round bites that healed
        p=(r.uniform(*rng),r.uniform(-HP*.98,HP*1.95))
        if not ok(p):continue
        q=r.uniform(.016,.042);ix,d,x,y=k.near(p,q*2.4);b=r.uniform(.35,.9);v=np.exp(-((d-q)/(q*.22))**2);k.Z[ix]=np.maximum(k.Z[ix],b*v+.30*b*(d<q));k.H[ix]+=.0022*v-.003*np.exp(-(d/(q*.75))**4)
    for _ in range(n3):                                                                           # specks
        p=(r.uniform(*rng),r.uniform(-math.pi,math.pi))
        if not ok(p):continue
        q=r.uniform(.004,.012);ix,d,x,y=k.near(p,q*2.5);k.Z[ix]=np.maximum(k.Z[ix],r.uniform(.2,.7)*np.exp(-(d/q)**2))
def head():
    s_=np.linspace(-4.9,.75,2049)[:-1]+.5*5.65/2048;th=-HP+(np.arange(3072)+.5)/3072*TAU;X,r=base(s_,th,1536);k=Skin(X,s_,th,1,1536);c=X.mean(0,keepdims=True)*[1,0,0]+[0,0,-.5];k.orient(X-c);common(k,s_,th,False);S,T=s_[None],((th+math.pi)%TAU-math.pi)[:,None];A=np.abs(T);H=k.H
    pleats(k,s_,th,X);dl=np.minimum(np.abs(X[...,2]-r.zu[None]),9)*(A<=HP)+np.minimum(np.abs(X[...,2]-r.zl[None]),9)*(A>HP)         # metres above or below the lip
    m=ss(-1.36,-1.75,S)*ss(-4.88,-4.7,S);H*=1-(1-ss(.0,.10,dl))*m*.9
    # lips: a full round edge, a furrow behind it, and small folds that cross it
    H+=m*(.020*np.exp(-((dl-.050)/.045)**2)-.013*np.exp(-((dl-.135)/.020)**2)+.012*np.exp(-((dl-.20)/.05)**2))*np.where(A<HP,1.,1.25);n1=noise(k.h,k.w,60,90,21);cr=np.sin(S*52+2.2*n1+A*3);H+=(-.0045*np.clip(cr-.45,0,1)*np.exp(-((dl-.07)/.055)**2)*m).astype(F32)
    # the corner of the mouth goes on as a line that runs under the eye and rises behind it: a very small smile
    for P_,dep,wd in(([(-1.42,1.566),(-1.22,1.578),(-1.0,1.602),(-.78,1.596),(-.60,1.555),(-.48,1.485)],.040,.024),([(-1.10,1.70),(-.88,1.735),(-.66,1.715),(-.48,1.64)],.012,.024),([(-.70,1.80),(-.48,1.79),(-.30,1.73)],.009,.026)):
        for g in(1,-1):P=smooth_path(P_,70);P[:,1]*=g;D,U=k.dist(P,.16);e=arc(U*.92+.06)**.6*(D<.158);H+=e*(-dep*np.exp(-(D/wd)**1.7)+dep*.42*np.exp(-((D-wd*2.4)/(wd*1.5))**2));k.Z-=.3*e*np.exp(-(D/wd)**2)
    # brow, cheek, and the long ridge down her nose
    for p,q,a in(((EYE_S+.04,EYE_T-.36),.42,.030),((-.72,1.45),.30,.022),((-.55,1.98),.55,.045),((-1.75,1.05),.55,.018)):
        for g in(1,-1):ix,d,x,y=k.near((p[0],p[1]*g),q*2.2);H[ix]+=a*np.exp(-(d/q)**2)
    y=X[...,1];H+=(A<HP)*(.028*np.exp(-(y/.075)**2)-.012*np.exp(-((np.abs(y)-.20)/.07)**2))*ss(-4.75,-4.5,S)*ss(-1.95,-2.35,S)
    # folds round the eye that reach past the finer patch
    for q,(a0,a1) in enumerate(((.62,.88),(.74,.96))):
        for g in(1,-1):u=np.linspace(-.9,.95,60);P=np.c_[EYE_S+q*.02+a0*np.sin(u),(EYE_T-.52*(a1*np.cos(u)-.10))*g];D,U=k.dist(P,.10);e=arc(U)**.8*(D<.099);H+=e*(-.006*np.exp(-(D/.024)**1.8)+.004*np.exp(-((D-.055)/.035)**2))
    # two nostrils behind a raised guard
    for g in(1,-1):
        P=smooth_path([(-1.98,.030*g),(-1.86,.052*g),(-1.70,.105*g),(-1.52,.190*g)],60);D,U=k.dist(P,.22);e=arc(U*.9+.05)**.55*(D<.215);H+=e*(-.070*np.exp(-(D/.017)**1.8)+.050*np.exp(-((D-.060)/.038)**2));k.Z-=.7*e*np.exp(-(D/.018)**2);k.O*=1-.85*e*np.exp(-(D/.016)**2)
    P=smooth_path([(-1.78,-.30),(-1.98,-.21),(-2.10,0.),(-1.98,.21),(-1.78,.30)],80);D,U=k.dist(P,.24);H+=arc(U)**.6*.052*np.exp(-(D/.075)**2)*(D<.235)
    # the knuckles: each one had a single hair
    r_=np.random.default_rng(9)
    for i,p in enumerate(KN):
        q=r_.uniform(.082,.118)*(1. if i<8 else .92);a=q*r_.uniform(.52,.66);ix,d,x,y=k.near(p,q*2.2);d2=np.sqrt((x*r_.uniform(.88,1.))**2+(y*r_.uniform(.92,1.08))**2);dome=np.exp(-(d2/(q*.70))**2.5);H[ix]+=a*dome-.0010*np.exp(-((d2-q*1.22)/(q*.20))**2)-.006*np.exp(-(d2/.011)**2)+.002*np.exp(-((d2-.021)/.010)**2);k.Z[ix]+=.20*dome*r_.uniform(.4,1.)-.5*np.exp(-(d2/.009)**2)
    # folds of the neck
    for q in range(4):s0=-.24+.19*q+.05*math.sin(q*3);D=np.abs(S-s0-.13*np.cos(T*1.2+q)-.04*np.sin(T*4+q*2)-.02*np.sin(T*11+q));e=.62*ss(1.75,1.35,A)*ss(.25,.7,A)*np.clip(.25+noise(k.h,k.w,7,4,30+q),0,1);H+=(e*(-.012*np.exp(-(D/.018)**1.8)+.006*np.exp(-((D-.05)/.03)**2))).astype(F32)
    far=lambda p:(p[0]-EYE_S)**2+((abs(p[1])-EYE_T)*1.3)**2>.30**2 and not(p[0]<-1.3 and abs(abs(p[1])-HP)<.07)
    k.O*=(1-.65*np.exp(-(dl/.030)**2)*ss(-1.36,-1.75,S)).astype(F32)
    scars(k,41,22,40,420,(-4.6,.70),far);a=float(np.abs(H).max());H*=1-(1-ss(0,.03,dl))*m;return k.done(ak=(1.2,1.,.7,.4)),a
def baby():
    """the calf's head: hardly anything on it.  round cheeks, a smile, a few soft folds, a row of buttons on the nose"""
    s_=np.linspace(-4.85,.75,1537)[:-1]+.5*5.60/1536;th=-HP+(np.arange(2048)+.5)/2048*TAU;r=Rows(s_,True).pose(0.,0.,.3);a,b=section(r,th[:1024]),section(r,th[1024:]);x=np.repeat(-M.CALF['f'](s_)[None],2048,0);X=np.stack([x,np.concatenate([a[0],b[0]]),np.concatenate([a[1],b[1]])],2)
    k=Skin(X,s_,th,1,1024,-1.62);c=X.mean(0,keepdims=True)*[1,0,0]+[0,0,-.42];k.orient(X-c+np.array([-.6,0,0])*(s_<-4.4)[None,:,None]);S,T=s_[None],((th+math.pi)%TAU-math.pi)[:,None];A=np.abs(T);H=k.H;h,w=H.shape;n=lambda m,seed,ax=1.:noise(h,w,max(6/m,4),max(3.8/m/ax,3),seed)
    tip=ss(-4.80,-4.05,S);H+=(tip*(.0050*n(1.1,1)+.0016*n(.42,2)+.0006*n(.16,3,1.6))).astype(F32);dl=np.minimum(np.abs(X[...,2]-r.zu[None]),9)*(A<=HP)+np.minimum(np.abs(X[...,2]-r.zl[None]),9)*(A>HP);m=ss(-1.62,-2.0,S)
    H+=m*(.014*np.exp(-((dl-.060)/.050)**2)-.006*np.exp(-((dl-.165)/.035)**2))
    at=lambda p,g:(p[0],p[1]*g);es,et=M.CALF['at']
    for g in(1,-1):
        P=smooth_path([(-1.78,1.571),(-1.55,1.575),(-1.28,1.560),(-1.03,1.505),(-.86,1.415)],70);P[:,1]*=g;D,U=k.dist(P,.24);e=arc(U*.90+.09)**.7*(D<.238);H+=e*(-.030*np.exp(-(D/.034)**1.7)+.012*np.exp(-((D-.095)/.055)**2));k.Z-=.25*e*np.exp(-(D/.03)**2)       # the smile
        for p,q,a_ in(((-1.05,1.36),.34,.050),((es,et-.42),.50,.030),((-2.6,1.98),.75,.030)):ix,d,x_,y_=k.near(at(p,g),q*2.2);H[ix]+=a_*np.exp(-(d/q)**2)
        P=smooth_path([(es-.36,et-.30),(es-.05,et-.385),(es+.30,et-.30)],60);P[:,1]*=g;D,U=k.dist(P,.16);H+=arc(U)*(D<.158)*(-.007*np.exp(-(D/.030)**1.8)+.005*np.exp(-((D-.07)/.04)**2))
        P=smooth_path([(-2.05,.045*g),(-1.92,.075*g),(-1.76,.15*g)],40);D,U=k.dist(P,.16);e=arc(U*.9+.05)**.55*(D<.158);H+=e*(-.034*np.exp(-(D/.018)**1.8)+.022*np.exp(-((D-.060)/.038)**2));k.Z-=.6*e*np.exp(-(D/.018)**2)
    for i,p in enumerate([(-4.02,0),(-3.62,0.),(-3.22,0.)]+[(-3.95+.44*q,g*(.62+.03*q)) for q in range(4) for g in(1,-1)]):q=.10-.004*(i>2);ix,d,x_,y_=k.near(p,q*2.2);H[ix]+=.020*np.exp(-(d/(q*.80))**2.2);k.Z[ix]+=.10*np.exp(-(d/q)**2)
    y=X[...,1];up=np.abs((th+math.pi)%TAU-math.pi);metre=k.lt/abs(th[1]-th[0]);g_=np.random.default_rng(3)                                       # throat: fewer and much softer than her mother's
    for j in range(5,8):
        for g in(1,-1):c=(2*j+1)*math.pi/16*g*1.;t=(T-c+math.pi)%TAU-math.pi;a_=-3.7+g_.uniform(-.2,.3);D=np.abs(t-.012*np.sin(S*1.3+j))*metre;H-=(.017*ss(a_,a_+1.2,S)*np.exp(-(D/.045)**1.8)*ss(.45,.25,np.abs(t))).astype(F32)
    for q in range(3):D=np.abs(S+.34-.26*q-.10*np.cos(T*1.2+q)-.03*np.sin(T*4+q*2));H+=(ss(1.7,1.2,A)*ss(.30,.8,A)*(-.007*np.exp(-(D/.03)**1.8)+.005*np.exp(-((D-.07)/.04)**2))).astype(F32)
    k.O*=(1-.80*np.exp(-(dl/.030)**2)*ss(-1.62,-1.85,S)).astype(F32)                                                       # the line of the mouth stays dark, also at the tip of the nose where the lips lie on each other
    H*=tip;H*=1-(1-ss(0,.03,dl))*m;H[:]=bl(np.vstack([H[-32:],H,H[:32]]),1.5)[32:-32];return k.done(ao=(.03,.08,.2),ak=(.8,.7,.5)),float(np.abs(H).max())
def root():
    """where a flipper leaves the body, at rest"""
    return np.array([-(WA.NC*0+levi_at(9))-.02,1.36,-1.30])
def levi_at(i):return M.levi._m.AT[i]
def trunk():
    s_=np.linspace(.45,13.80,2049)[:-1]+.5*13.35/2048;th=-HP+(np.arange(2048)+.5)/2048*TAU;X,r=base(s_,th,1024);k=Skin(X,s_,th,1,1024);c=X.mean(0,keepdims=True)*[1,0,0]+[0,0,-.4];c[0,:,2]=X[...,2].mean(0);k.orient(X-c);common(k,s_,th,True);S,T=s_[None],((th+math.pi)%TAU-math.pi)[:,None];A=np.abs(T);H=k.H;pleats(k,s_,th,X)
    y=X[...,1];up=A<HP
    # knuckles down the back of the tail, getting smaller
    for q in range(11):s0=8.35+.40*q;r_=.15-.007*q;ix,d,x,yy=k.near((s0,0.),r_*2.2);H[ix]+=(.052-.0034*q)*np.exp(-np.sqrt((x/r_)**2+(yy/(r_*.75))**2)**2.4)
    H+=up*.020*np.exp(-(y/.07)**2)*ss(8.,8.8,S)*ss(13.2,12.6,S);H+=(~up)*.018*np.exp(-(y/.08)**2)*ss(8.8,10,S)*ss(13.2,12.6,S);H+=-.012*np.exp(-((A-1.35)/.16)**2)*ss(7.5,10,S)*ss(13.4,12.4,S)       # sinews
    k.H=H
    # folds where the flipper joins, fuller towards the back
    p=root()
    for g in(1,-1):
        d=np.linalg.norm(X-p*[1,g,1],axis=2);an=np.arctan2(X[...,2]-p[2],-(X[...,0]-p[0]));H+=(.030*np.exp(-(d/.62)**2)).astype(F32)
        for q,rr in enumerate((1.12,1.34)):e=ss(.35,1.,np.cos(an-2.75+.25*q))*(.8-.3*q);D=np.abs(d-rr-.05*np.sin(an*2.3+q*2));H+=(e*(-.016*np.exp(-(D/.040)**1.8)+.010*np.exp(-((D-.10)/.06)**2))).astype(F32)      # only in her armpit, two soft ones
    for q in range(2):s0=.95+.27*q;D=np.abs(S-s0-.13*np.cos(T*1.2+q+5)-.04*np.sin(T*4+q*2+1));e=.55*ss(1.7,1.3,A)*ss(.25,.7,A)*np.clip(.2+noise(k.h,k.w,7,4,60+q),0,1);H+=(e*(-.012*np.exp(-(D/.018)**1.8)+.006*np.exp(-((D-.05)/.03)**2))).astype(F32)*(S>.6)
    scars(k,43,60,90,700,(.8,13.));H*=ss(13.78,13.5,S)*ss(0,1,1.);return k.done(),float(np.abs(H).max())
def straight(sg=-1):
    """one flipper stretched out sideways"""
    W=np.c_[np.zeros(40),np.linspace(0,5.3,40)*sg,np.zeros(40)];cv=M.levi._m.Curve(W,200);return cv,{'v':{WA.NC+2:(np.zeros(3),np.eye(3))}}
def flipper():
    w,h=1536,512;kk=(np.arange(w)+.5)/w;t=kk*5.15;a=(np.arange(h)+.5)/h*TAU;cv,J=straight();X,_,th=M.wing(cv,-1,J,t,a);k=Skin(X,kk*5,a/TAU);c=X.mean(0,keepdims=True);k.orient(X-c);H=k.H;K=kk[None];x=np.cos(a)[:,None]
    n=lambda m,seed,ax=1.:noise(h,w,max(2.6/m,4),max(5.15/m/ax,3),seed);H+=.004*n(.35,1)+.0018*n(.12,2,1.8)+.0009*n(.05,3,2)-.0006*np.abs(n(.028,4,3));k.Z+=.25*np.clip(n(.45,5)-.5,0,1)+.05*n(.08,6)
    H+=(-.0016*np.clip(np.sin((x*9+.6*n(.6,7))*TAU*.6+K*3)-.5,0,1)*ss(.3,-.2,x)*ss(.05,.2,K)).astype(F32)                       # sinews that run out to the thin edge
    for i,q in enumerate(M.KNOB):                                                                 # the knuckles
        for g in(1,-1):
            p=(q*5,(.055 if g>0 else .945));r_=.115-.004*i;ix,d,xx,yy=k.near(p,r_*2.);H[ix]+=.020*np.exp(-(d/(r_*.75))**2.4)-.0018*np.exp(-((d-r_*1.25)/(r_*.2))**2);k.Z[ix]+=.25*np.clip(1-(d/r_)**2,0,1)
    r=np.random.default_rng(77)
    for _ in range(46):p=(r.uniform(.4,4.8),r.random());q=r.uniform(.010,.030);ix,d,xx,yy=k.near(p,q*2.4);v=np.exp(-((d-q)/(q*.25))**2);k.Z[ix]=np.maximum(k.Z[ix],r.uniform(.3,.8)*v)
    for _ in range(22):
        p=(r.uniform(.6,4.5),r.random());a0=r.uniform(-.7,.7);l=r.uniform(.2,.8);u=np.linspace(0,1,50);P=np.c_[p[0]+l*u*math.cos(a0),p[1]+l*u*math.sin(a0)*.35];P=P[(P[:,1]>0)&(P[:,1]<1)&(P[:,0]<5)]
        if len(P)>5:D,U=k.dist(P,.02);v=np.exp(-(D/.0045)**2)*(D<.0199)*arc(U)**.5;k.Z=np.maximum(k.Z,r.uniform(.4,.9)*v);k.H-=.0015*v
    return k.done(ao=(.015,.04,.10),ak=(1.4,1.1,.8)),float(np.abs(k.H).max())
def tail():
    w,h=1024,512;r_=(np.arange(w)+.5)/w;a=(np.arange(h)+.5)/h;C=np.c_[-np.linspace(0,14.2,60),np.zeros(60),np.zeros(60)];cv=M.levi._m.Curve(C,400);F,th=M.flukes(cv,0.,0.,0.,r_,a);X=F[0];k=Skin(X,r_*3,a);k.orient(np.broadcast_to(np.array([0,0,1.]),X.shape));H=k.H;K=r_[None];A=a[:,None];n=lambda m,seed,ax=1.:noise(h,w,max(1.4/m,4),max(2.8/m/ax,3),seed,False)
    H+=.003*n(.35,1)+.0015*n(.12,2)+.0008*n(.05,3)-.0005*np.abs(n(.025,4));rib=np.sin(A*5.5+K*46+1.2*n(.5,5));H+=(-.0030*np.clip(rib-.35,0,1)*ss(.12,.4,A)*ss(.02,.15,K)*ss(1.,.8,K)).astype(F32)       # fine ribs, outward from the root like the barbs of a feather
    k.Z+=.35*np.clip(n(.35,8)-.4,0,1)*ss(.3,.9,A)+.05*n(.07,9);r=np.random.default_rng(78)
    for _ in range(26):
        p=(r.uniform(.3,2.7),r.uniform(.1,.95));a0=r.uniform(-1.2,1.2);l=r.uniform(.15,.7);u=np.linspace(0,1,50);P=np.c_[p[0]+l*u*math.cos(a0),p[1]+l*u*math.sin(a0)*.8];P=P[(P[:,1]>0)&(P[:,1]<1)&(P[:,0]<2.95)]
        if len(P)>5:D,U=k.dist(P,.02);v=np.exp(-(D/.0045)**2)*(D<.0199)*arc(U)**.5;k.Z=np.maximum(k.Z,r.uniform(.4,.95)*v);k.H-=.0015*v
    for _ in range(40):p=(r.uniform(.2,2.8),r.random());q=r.uniform(.008,.028);ix,d,xx,yy=k.near(p,q*2.4);v=np.exp(-((d-q)/(q*.25))**2);k.Z[ix]=np.maximum(k.Z[ix],r.uniform(.3,.8)*v)
    return k.done(ao=(.015,.04,.10),ak=(1.4,1.1,.8)),float(np.abs(k.H).max())
def lid(cf=False):
    """the skin round the eye, as rings: turned along phi, outwards along t.  slopes are written along her and across her"""
    w,h=1024,512;ph=(np.arange(w)+.5)/w*TAU;t=(np.arange(h)+.5)/h;ea,eb=M.opening(ph,1.,1.,cf);ro=M.reach_(ph,cf);a=ea*(1-t[:,None])+ro*np.cos(ph)*t[:,None];b=eb*(1-t[:,None])+ro*np.sin(ph)*t[:,None];H=np.zeros((h,w),F32);T=t[:,None];r=np.random.default_rng(3)
    n=lambda cy,cx,seed:(lambda g:cv2.resize(np.hstack([g[:,-2:],g,g[:,:2]]),(int(w*(cx+4)/cx),h),interpolation=cv2.INTER_CUBIC)[:,int(2*w/cx):int(2*w/cx)+w])(np.random.default_rng(seed).normal(size=(cy,cx)).astype(F32))
    d=np.hypot(a-ea,b-eb);wv=.10*n(5,9,1)
    for c,dep,wd in((.055,.0040,.0075),(.085,.0035,.006),(.125,.0050,.008),(.165,.0032,.006),(.27,.0050,.008),(.31,.0030,.006),(.385,.0045,.008),(.43,.0030,.006),(.505,.0040,.009),(.60,.0035,.009),(.66,.0025,.008),(.76,.0025,.010)):e=np.clip(.65+.6*n(3,7,int(c*1000)),0,1)*(.6+.4*ss(.9,.3,T));H-=(dep*e*np.exp(-(np.abs(T+wv*T*.5+.02*n(4,16,int(c*999))-c)/(wd/.36))**1.7)).astype(F32)
    for q in range(70):                                                                           # little crossing lines
        p=r.uniform(0,TAU);u=np.angle(np.exp(1j*(ph-p-.25*(T-.4)*r.normal())))*(.18+.36*T);c=r.uniform(.05,.75);e=np.exp(-((T-c)/r.uniform(.03,.10))**2);H-=(r.uniform(.0010,.0026)*e*np.exp(-(np.abs(u)/.0045)**1.6)).astype(F32)
    H+=.0007*n(40,120,5);H=cv2.GaussianBlur(H,(0,0),3.0)*.55;H*=ss(1.,.85,T)*ss(0,.02,T)*(1-.80*np.clip(np.abs(np.cos(ph))-.35,0,1)[None]/.65)*(.12 if cf else .80*ss(1.05,.35,T));Z=np.zeros((h,w),F32)-.30*np.exp(-(T/.035)**2)+.10*n(12,30,7)*ss(.05,.3,T)
    at,ap,bt,bp=np.gradient(a,axis=0),np.gradient(a,axis=1),np.gradient(b,axis=0),np.gradient(b,axis=1);ap[:,[0,-1]]=ap[:,[1,-2]];bp[:,[0,-1]]=bp[:,[1,-2]];Hw=np.hstack([H[:,-1:],H,H[:,:1]]);hp=((Hw[:,2:]-Hw[:,:-2])*.5);ht=np.gradient(H,axis=0);D=at*bp-ap*bt;D=np.where(np.abs(D)<1e-9,1e-9,D);ga=(ht*bp-hp*bt)/D;gb=(hp*at-ht*ap)/D
    class K:pass
    k=K();k.gs,k.gb=np.clip(ga,-1.9,1.9),np.clip(gb,-1.9,1.9);o=np.ones_like(H)
    for q in(5,14,34):o*=1/(1+4.*np.clip((cv2.GaussianBlur(H,(0,0),q)-H)/(q*.0011),0,None))
    k.ao=np.clip(o,.08,1);k.Z=Z;k.H=H;k.t=.0024;return k,float(np.abs(H).max())
def babylid():return lid(True)
def barnacles():
    """where they sit: chin, lips, knuckles, the front edge of the flippers, the tips of the tail.  kind of skin (0 body 1 flipper 2 tail), s, th, how wide, 0, which, turn, side"""
    r=np.random.default_rng(31);B=[]
    def group(k,s0,t0,n,sp,big=.045,side=0,st=1.):
        P=[]
        for _ in range(n*12):
            if len(P)>=n:break
            z=big*r.uniform(.45,1.);p=np.array([s0+r.normal()*sp,t0+r.normal()*sp*st])
            if all(math.hypot(p[0]-q[0],(p[1]-q[1])/st)>1.02*(z+q[2]) for q in P):P.append((*p,z))
        B.extend([(k,p[0],p[1],p[2],0,r.integers(0,3),r.uniform(0,TAU),side) for p in P])
    for s0,t0,n,sp in((-4.30,2.50,5,.10),(-4.25,-2.62,6,.11),(-4.05,2.75,3,.07),(-3.55,1.86,4,.07),(-3.9,-1.90,5,.08),(-4.30,.95,3,.06),(-3.4,-1.13,4,.07),(-3.02,.10,2,.05),(-2.1,1.88,3,.06),(-.9,-2.1,3,.07)):group(0,s0,t0,n,sp,st=.6)
    for sd in(0,1):
        for k,n in((2,3),(4,2),(6,4),(8,3),(10,3)):group(1,M.KNOB[k]*5+.03,.045 if (k+sd)%4 else .955,n,.055,.034,sd,.30)
    for sd in(0,1,2,3):group(2,2.72,.35,3,.06,.026,sd,.5)
    group(2,1.5,.06,2,.05,.028,0,.4);return np.array(B,F32)
def main():
    z=dict(barn=barnacles());tri=0;enc=lambda g:np.clip(128.5+127*np.sign(g)*np.sqrt(np.abs(g)*.5),1,255).astype(np.uint8);t0=time.time()
    for i,(f,r,q,hs) in enumerate(((head,(-4.9,.75,-HP,3*HP),80,3),(trunk,(.45,13.80,-HP,3*HP),72,4),(flipper,(0,5,0,1),80,4),(tail,(0,3,0,1),80,4),(lid,(0,TAU,0,1),86,0),(baby,(-4.85,.75,-HP,3*HP),80,3),(babylid,(0,TAU,0,1),86,0))):
        k,a=f();h,w=k.H.shape;tri+=2*h*w;np.save(FINE+f'{f.__name__}.npy',np.stack([k.H,k.Z,k.ao],2).astype(np.float16));e=lambda im,ql:np.frombuffer(cv2.imencode('.webp',im,[cv2.IMWRITE_WEBP_QUALITY,ql])[1],np.uint8);z[f'g{i}']=e(enc(k.gs),q);z[f't{i}']=e(enc(k.gb),q);half=lambda im:cv2.resize(im,(w//2,h//2),interpolation=cv2.INTER_AREA);z[f'p{i}']=e(np.clip(128.5+127*np.clip(k.Z,-1,1),1,255).astype(np.uint8),62);z[f'o{i}']=e(half(np.clip(k.ao*255,0,255).astype(np.uint8)),70);z[f'r{i}']=np.array([*r,k.t],F32)
        if hs:z[f'h{i}']=np.clip(cv2.resize(k.H,(w//hs,h//hs),interpolation=cv2.INTER_AREA)*1000+.0,-127,127).round().astype(np.int8)
        cv2.imwrite(FINE+f.__name__+'.jpg',np.vstack([np.hstack([np.clip(k.H*1200+128,0,255),np.clip(k.Z*127+128,0,255)]),np.hstack([np.clip(k.ao*255,0,255),enc(k.gb)])]).astype(np.uint8)[::2,::2]);print(f.__name__,h,w,'highest',round(a,3),'m; dots',round(k.t*1000,1),'mm;',{c:len(z[f'{c}{i}'])//1024 for c in 'gtpo'},'kB',round(time.time()-t0,1),'s',flush=True)
    np.savez_compressed(M.HERE+'/whale.npz',**z);print(f'{tri:,} triangles sculpted;',os.path.getsize(M.HERE+'/whale.npz')//1024,'kB')
if __name__=='__main__':main()
