"""WONDERS OF PART 2: what this part draws with light and has nowhere else.   T is the song's own second, every piece is a plain function of T
     fireflies that flow like a river, sit down on the water one by one, and carry a lantern:  FLIES(T,rim) -> rows, lights ...
     weave(...)     365 rings that run into each other and are woven: at every crossing one line goes under the other
     window(T,eye,frame)          the rose window of light in the middle of the wheel, one row of petals on each drum (shot 14)
     opening(T,eye,rows_,mid)     rows of petals of light that open on the lake, each on its drum (shot 17)"""
import sys,os,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[q for q in(HERE,os.environ.get('ENGINE',os.path.join(HERE,'..','nightshow','engine'))) if q not in sys.path]
import numpy as np
from scipy.interpolate import PchipInterpolator,CubicSpline
from kit import ss,mix,V,TAU,hit
import year as Y
near,smooth,keys,unit=Y.near,Y.smooth,Y.keys,Y.unit
def rows(p,r,c,a=0.,p0=None):
    """rows for parts=: soft dots (or streaks from p0 to p), radius, colour, alpha"""
    p=np.asarray(p,float).reshape(-1,3);n=len(p);return np.concatenate([p,p if p0 is None else np.asarray(p0,float).reshape(-1,3),np.broadcast_to(np.asarray(r,float),n)[:,None],np.broadcast_to(np.asarray(c,float),(n,3)),np.broadcast_to(np.asarray(a,float),n)[:,None]],1)
def under(p):
    """their mirror image"""
    p=np.array(p,float);p[:,[1,4]]*=-1;return p
# ================================================================ the fireflies of the night without a moon
SPOT=V(-1.33,0,-24.5)                                                                                  # here the little one comes up
SIT=[near(t) for t in(59.70,60.04,60.38,60.68,61.67,62.66,63.16)]                                       # one firefly sits down on the water on every tick
LIFT=near(67.14);SLIP=near(66.14)
class Flies:
    def __init__(s,n=560,seed=12):
        g=np.random.default_rng(seed);s.n=n;P=np.array([(17,2.6,-62),(10,2.0,-49),(3.0,1.9,-40),(-3.8,1.5,-33.5),(-4.6,1.1,-28.8),(-3.1,.85,-25.9),(-1.6,.85,-24.4),(-.2,.75,-23.55),(1.0,.75,-23.1),(1.9,.95,-21.9),(1.3,1.0,-20.2),(-1.5,1.4,-18.6)],float)
        d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);s.L=d[-1];s.way=CubicSpline(d,P);s.u0=g.random(n);s.v=g.uniform(.38,.78,n);s.o=g.normal(size=(n,3))*[.62,.42,.62];s.w1,s.w2=g.uniform(.25,.7,(n,3)),g.uniform(.8,1.7,(n,3));s.p1,s.p2=g.uniform(0,TAU,(n,3)),g.uniform(0,TAU,(n,3))
        s.per=g.uniform(2.6,4.8,n);s.ph=g.random(n);h=g.random(n)[:,None];s.col=np.array([1.,.80,.24])*h+np.array([.74,1.,.26])*(1-h);s.r=g.uniform(.75,1.35,n)
        s.a=g.uniform(0,TAU,n);s.h=g.random(n);s.om=g.uniform(1.1,2.1,n)*np.where(g.random(n)<.9,1,-1);s.h2=g.random(n);s.h3=g.random(n)
        d=np.linalg.norm(s.river(65.2)-SPOT-V(0,.4,0),axis=1);k=np.argsort(d);s.come=np.full(n,1e9);m=230;t=64.55+2.75*np.sort(g.random(m))**.8;s.come[k[:m]]=t                 # when each of the nearest sets out for the lantern
        s.seven=k[m:m+7] if False else np.argsort(np.abs(d-2.2))[:7];s.come[s.seven]=1e9;s.sit=np.array(SIT);a=np.array([200,75,320,140,20,255,110])*math.pi/180;s.seat=SPOT+np.stack([.50*np.cos(a),0*a+.012,.50*np.sin(a)],1);s.sa=a
    def river(s,T):
        d=(s.u0*s.L+s.v*(T-60))%s.L;w=.55+1.1*ss(16,34,s.L-d)+.5*np.sin(d*.31+1);p=s.way(d)+s.o*w[:,None]+.16*np.sin(T*s.w1+s.p1)+.05*np.sin(T*s.w2+s.p2);p[:,1]=.10+np.logaddexp(0,(p[:,1]-.10)*7)/7;return p
    def places(s,T,rim):
        """where everybody is, how bright, and how far each has come under the lantern"""
        p=s.river(T);d=(s.u0*s.L+s.v*(T-60))%s.L;L=(.07+.93*np.maximum(np.sin(TAU*(T/s.per+s.ph)),0)**2.2)*ss(0,3,d)*ss(s.L,s.L-3,d);y=max(float(rim[1]),0.);up=float(ss(.0,.45,y));g=smooth((T-s.come)/1.15)*(s.come<1e8)
        a=s.a+s.om*(T-60)+0*g;deep=.03+.80*s.h2**1.7;r=mix(.30+.34*s.h**1.5,(.07+.30*s.h3**.8)*(1-.35*s.h2)+.05*np.sin(T*1.3+s.h*TAU),up)*(1+1.1*(1-g));q=np.stack([rim[0]+r*np.cos(a),np.maximum(y-up*deep+(1-up)*(.02+.20*(s.h*7%1)**2),.014)+.35*np.sin(np.pi*np.clip(g,0,1)),rim[2]+r*np.sin(a)],1);p=mix(p,q,g[:,None]);L=mix(L,.20+.62*np.sin(TAU*(T/s.per*1.3+s.ph))**2,g)
        for j,i in enumerate(s.seven):
            e=float(smooth((T-(s.sit[j]-1.7))/1.7));u=T-s.sit[j];t=s.seat[j]+V(0,.006*math.sin(T*2.1+j),0);k=float(smooth((T-SLIP+.45)/.55));sa=s.sa[j]+.9*max(T-SLIP+.45,0)**1.5
            t=mix(t,V(rim[0]+.17*math.cos(sa),max(y-.02*up-.05*up*(j%3),.012),rim[2]+.17*math.sin(sa)),k);p[i]=mix(p[i]*[1,1,1]+V(0,.5,0)*(1-e),t,e);L[i]=mix(L[i]*.5+.3,.72+.12*math.sin(T*1.9+j),e)+(1.6*math.exp(-u/.22) if u>=0 else 1.6*float(ss(-.06,0,u)))
        return p,L,g
    def __call__(s,T,rim,eye):
        """rows above, rows below, lamps, and how much light stands under the lantern (0..1)"""
        p,L,g=s.places(T,rim);D=np.linalg.norm(p-eye,axis=1);c=s.col*L[:,None];r=np.maximum(.0062*s.r,.00085*D);k=np.minimum(1,(.0062*s.r/r))**.9;o=[rows(p,r,c*[1.7,1.7,1.5]*k[:,None]),rows(p,.022*s.r,c*.13),rows(p,.075*s.r,c*.012)];o=np.concatenate(o);o=o[o[:,7:10].max(1)>.0015]
        w=float((L*g).sum()/110.);j=np.argsort(-(L/(D+1)))[:26];l=np.concatenate([p[j],s.col[j]*(L[j]*.0026)[:,None]],1);l=np.concatenate([l,np.concatenate([p[s.seven],s.col[s.seven]*(L[s.seven]*.0042)[:,None]],1)]);return o,under(o),l,w
    def rings(s,T):
        """a thin ring of light where each of the seven sits down"""
        o=[np.zeros((0,11))]
        for j,t in enumerate(s.sit):
            u=T-t
            if 0<u<2.6:
                for b,k in((0,1.),(.16,.45)):
                    q=u-b
                    if q>0:r=.02+.42*q**.9;n=int(90+260*r);a=np.arange(n)/n*TAU;P=np.stack([s.seat[j][0]+r*np.cos(a),0*a+.004,s.seat[j][2]+r*np.sin(a)],1);o.append(rows(np.roll(P,-1,0),.0016+.0012*q,s.col[s.seven[j]]*(.13*k*math.exp(-q/.55)*np.clip(.6+.4*np.sin(a*3+j)*np.sin(a*5),.1,1))[:,None],0.,P))
        return np.concatenate(o)
    def poke(s,w,t,dt):
        for j,x in enumerate(s.sit):
            if hit(x,t,dt):w.drop(s.seat[j][0],s.seat[j][2],.035,-.0045)
FLIES=Flies()
# the little one: it comes up inside their ring, gets up a hand's breadth, sinks back, and is carried
WAY7=keys((59,*(SPOT+V(0,-2.6,0))),(61.67,*(SPOT+V(0,-1.45,0))),(62.66,*(SPOT+V(0,-.90,0))),(63.16,*(SPOT+V(0,-.60,0))),(near(63.35),*(SPOT+V(0,-.50,0))),(64.65,*(SPOT+V(0,-.21,0))),(near(65.16),*(SPOT+V(0,.0005,0))),(65.45,*(SPOT+V(0,.020,0))),(65.78,*(SPOT+V(0,.085,0))),(66.14,*(SPOT+V(0,.004,0))),(66.7,*(SPOT+V(0,.012,0))),(66.95,*(SPOT+V(-.004,.035,0))),(LIFT,*(SPOT+V(-.01,.10,0))),(67.4,*(SPOT+V(-.02,.34,0))),(67.63,*(SPOT+V(-.03,.70,0))),(68.2,*(SPOT+V(-.05,1.9,0))))
def followers(T,way,eye,t0=67.63,till=71.4,n=46,seed=3):
    """some of the fireflies fly after it for a while: they swing round it, fall back one by one, and go out"""
    g=np.random.default_rng(seed);a=g.uniform(0,TAU,n)+(T-t0)*g.uniform(.9,1.9,n);h=g.random(n);lag=(.02+.30*h)*(1+1.3*np.maximum(T-t0,0)*h);p=np.array([way(T-l) for l in lag]);r=.16+.22*g.random(n)+.10*h*(T-t0);p=p+np.stack([r*np.cos(a),-.05-.30*h+.05*np.sin(T*1.7+a),r*np.sin(a)],1)
    k=(.30+.70*np.sin(T*g.uniform(1.6,2.8,n)+a)**2)*ss(t0+1.2+(till-t0-1.2)*(1-h),t0+.6+(till-t0-1.2)*(1-h),T);d=np.linalg.norm(p-eye,axis=1);c=(np.array([1.,.80,.24])*h[:,None]+np.array([.74,1.,.26])*(1-h[:,None]))*k[:,None]*ss(.3,.7,d)[:,None];w=np.maximum(.0062,.00085*d);return np.concatenate([rows(p,w,c*1.6),rows(p,.022,c*.15),rows(p,.075,c*.014)])
# ================================================================ lines of light
from more import H
def _seg(P,Q,w,col,eye):
    """pieces of a line of light from P to Q, w wide.  each is a little shorter than it should be, so that the soft ends add up to one even line and not to a row of beads"""
    d=np.linalg.norm(.5*(P+Q)-eye,axis=1);l=np.linalg.norm(Q-P,axis=1);g=np.sqrt(w*w+.35*(d/(1.2*H))**2);c=np.minimum(.79*g/np.maximum(l,1e-6),.45)[:,None];b=(Q-P)*c;return np.concatenate([P+b,Q-b,w[:,None],col,np.zeros((len(P),1))],1)
def _line(P,eye,col,k,thin=.0009,least=.012):
    """a closed line of light through the points P, the same strength near and far.  k: how bright at each point"""
    d=np.linalg.norm(P-eye,axis=1);return _seg(P,np.roll(P,-1,0),np.maximum(least,thin*d),np.asarray(col)[None]*(np.asarray(k)*np.ones(len(P))*ss(1.5,4.,d))[:,None],np.asarray(eye,float))
# ================================================================ 365 rings, woven
def _hood(c,most=9.6,K=26):
    """for every ring the rings round it: which way and how far"""
    d=np.linalg.norm(c[:,None]-c[None],axis=2);np.fill_diagonal(d,1e9);j=np.argsort(d,1)[:,:K];r=np.arange(len(c))[:,None];v=c[j]-c[r];return np.arctan2(v[...,1],v[...,0]),np.where(d[r,j]<most,d[r,j],1e9)
_HOOD=None
def spread(u):
    """how far the rings have run, u seconds after all of them set out: they meet after half a second, and go on slowly through each other"""
    return .20+2.45*(1-math.exp(-u/.42))+.30*(1-math.exp(-max(u-.35,0)/2.2))
def weave(T,down,meet,eye,strong=1.):
    """every lantern sends out one ring of light, all in the same moment.  where two of them cross, one goes over and the other under it, by turns: so out of 365 rings comes one woven cloth.  each ring keeps the colour of its night"""
    global _HOOD
    u=T-down
    if not 0<u<5.5:return np.zeros((0,11))
    c=Y.CARPET
    if _HOOD is None:_HOOD=_hood(c)
    AN,DI=_HOOD;e=np.asarray(eye,float);r0=spread(u);far=np.hypot(c[:,0]-e[0],c[:,1]-e[2]);col=Y.TINT*[1.,.5,.17];col=col/col.max(1,keepdims=True);col=mix(col,np.ones(3)*col.mean(1,keepdims=True),.12)
    I=1.15*math.exp(-u/.30)+(.62+.75*float(Y.ring(T,meet,.45)))*float(ss(.05,.5,u))*math.exp(-max(T-meet-.4,0)/3.0);own=np.ones(365)
    for n,t in zip(Y.STEPS,(167.47,167.77,168.28,168.78,169.28)):own+=1.5*float(Y.ring(T,near(t),.7))*np.exp(-(np.linalg.norm(c-c[n],axis=1)/3.2)**2)     # the tune walks over the cloth towards us
    own[Y.LITTLE]+=2.2*float(Y.ring(T,near(169.78),.5)+Y.ring(T,near(170.62),.6));o=[]
    for who,n in((far<10,420),((far>=10)&(far<22),190),((far>=22)&(far<60),76)):
        q=np.nonzero(who)[0]
        if not len(q):continue
        a=np.arange(n)/n*TAU
        two=[(r_,k_) for r_,k_ in((r0,1.),(r0-.30*float(ss(.1,.7,u)),.62)) if r_>.2]
        for r,k0 in two:
            hide=np.ones((len(q),n));d_=DI[q]
            for r_,_ in two:                                                                           # the crossings on its right hand: there it goes under, and one sees a small clean gap
                x_=(d_*d_+r*r-r_*r_)/(2*d_*r);fi=np.arccos(np.clip(x_,-1,1));g=ss(0,.30,fi)*(np.abs(x_)<1);turn=np.clip(d_*np.sin(fi)/r_,.30,1);w=(.085+.0065*far[q])[:,None]/turn
                x=(a[None,:,None]-(AN[q]-fi)[:,None,:]+np.pi)%TAU-np.pi;hide=np.minimum(hide,1-(g[:,None,:]*np.exp(-(x*r/w[:,None,:])**4)).max(2))
            P=np.stack([c[q,0,None]+r*np.cos(a),np.full((len(q),n),.008),c[q,1,None]+r*np.sin(a)],2);Q=np.roll(P,-1,1).reshape(-1,3);P=P.reshape(-1,3);D=np.hypot(P[:,0]-e[0],P[:,2]-e[2]);L_=np.sqrt(D*D+e[1]**2);wd=np.maximum(.010,.0011*L_)
            k=.19*strong*I*k0*hide.reshape(-1)*np.repeat(own[q],n)*np.minimum(1,.012/wd)**.45*ss(1.,2.6,L_)*(.45+.55*ss(46,16,D))
            o.append(_seg(P,Q,wd,np.repeat(col[q],n,0)*k[:,None],e))
    o=np.concatenate(o);return o[o[:,7:10].max(1)>.0012]
# ================================================================ the rose window: the whole year as lace of light
_WF=np.arange(1440)/1440*TAU;_MC=None
def _months(f):
    """the colour at an angle of the wheel: every month its own, and soft between two"""
    global _MC
    if _MC is None:c=np.array([Y.TINT[int(np.nonzero(Y.MONTH==m)[0][0])] for m in range(1,13)])*[1.,.52,.20];_MC=c/c.max(1,keepdims=True)
    x=(np.pi/2-f)/TAU*12-1;i=np.floor(x).astype(int);k=ss(.30,.70,x-i)[:,None];return _MC[i%12]*(1-k)+_MC[(i+1)%12]*k
def _on(T,t,flash=.34,rest=1.,kick=2.4):
    """a light that is there on its sound: brightest at once, then it stays"""
    u=T-t;return 0. if u<-1e-6 else (rest+kick*math.exp(-u/flash))*float(ss(-.034,.02,u))
def window(T,eye,frame):
    """twelve chains of almonds round the twelve arms of the wheel.  one row of almonds for every deep drum, from the heart outwards, and at last the rim: scallops and twenty-four rays.   frame: gives places on the wheel for (radius, angle)"""
    o=[];rows_=[(near(t),R) for t,R in((123.15,10.4),(125.23,17.5),(127.15,24.6),(129.10,31.7),(129.51,38.8))];A=3.55
    for n,(t,R) in enumerate(rows_):
        k=_on(T,t)
        if k<=0:continue
        for side in(1,-1):
            r=R+side*A*np.cos(6*_WF);P=frame(r,_WF-np.radians(18*r/42));g=.75+.25*np.cos(12*_WF)+.55*np.exp(-(((_WF/TAU*3-side*(T-123)*.11-n*.17)%1-.5)/.07)**2);c=_months(_WF);o.append((P,np.roll(P,-1,0),c*(.085*k*g)[:,None]))
        for q,t2 in((0,129.10),(1,129.51),(2,129.94),(3,130.43)):                                       # four times a light runs from the heart to the rim: every row of almonds flares as it passes
            u=(T-near(t2))/.62-R/42
            if o and 0<u+.25<1.2:
                e=1.1*math.exp(-((u+.02)/.13)**2)
                for m in(-2,-1):P,Q,c=o[m];o[m]=(P,Q,c*(1+e))
    k=_on(T,near(129.94))
    if k>0:
        for h,n in((1.5,24),(2.6,12)):r=43.2+h*np.abs(np.sin(n/2*_WF))**.8;P=frame(r,_WF-np.radians(18.4));o.append((P,np.roll(P,-1,0),_months(_WF)*(.075*k)))
        P=frame(np.full(1440,43.0),_WF);o.append((P,np.roll(P,-1,0),_months(_WF)*(.065*k)))
    k=_on(T,near(130.43))
    if k>0:
        for j in range(24):
            f=np.full(24,j/24*TAU);x=np.linspace(0,1,24);P=frame(46.2+(7.5 if j%2 else 12.)*x,f-np.radians(18.4)-.05*x);c=_months(f)*(.10*k*(1-x)**1.3)[:,None];o.append((P[:-1],P[1:],c[:-1]))
    if not o:return np.zeros((0,11))
    P,Q,c=[np.concatenate(x) for x in zip(*o)];d=np.linalg.norm(P-eye,axis=1);return _seg(P,Q,np.maximum(.02,.00085*d),c*ss(2,8,d)[:,None],np.asarray(eye,float))
# ================================================================ the flower that the lake adds to the flower of the year
def opening(T,eye,rows_,mid=(0,0,-24)):
    """petals of light on the water, row behind row.  rows_: (second, how many, half a petal turned?, from, to, how wide, colour, how bright).  each row grows out from under the one before, and stands on its sound"""
    o=[];t_=np.linspace(0,1,40);W=(np.sin(np.pi*t_**1.15)**.85+.10*(1-t_))
    for t,n,turn,a,b,wd,col,k in rows_:
        u=T-near(t);g=float(ss(-.75,0,u))
        if g<=0:continue
        l=(b-a)*(.35+.65*g+.05*(1-math.exp(-max(u,0)/1.4)));lit=k*(.10*g if u<0 else .55+1.8*math.exp(-u/.38));an=(np.arange(n)+.5*turn)/n*TAU
        for s_,kk in((1.,1.),(-1.,1.),(.52,.42),(-.52,.42),(0.,.30)):
            x=a+l*t_;y=s_*wd*l*W*(.45+.55*g);X=np.cos(an)[:,None]*x-np.sin(an)[:,None]*y;Z=np.sin(an)[:,None]*x+np.cos(an)[:,None]*y;P=np.stack([mid[0]+X,0*X+.05,mid[2]+Z],2);sh=kk*lit*(.35+.65*t_+.5*np.exp(-((t_-(u*.9)%1.6)/.10)**2)*(u>0));c=np.asarray(col)[None,None]*np.broadcast_to(sh,(n,40))[...,None];o.append((P[:,:-1].reshape(-1,3),P[:,1:].reshape(-1,3),c[:,:-1].reshape(-1,3)))
    if not o:return np.zeros((0,11))
    P,Q,c=[np.concatenate(x) for x in zip(*o)];d=np.linalg.norm(P-eye,axis=1);return _seg(P,Q,np.maximum(.02,.0010*d),c,np.asarray(eye,float))
