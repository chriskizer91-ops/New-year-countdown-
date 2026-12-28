"""THE CRANE, alive.     from model import crane,rings,ripples,drops
     crane(T, way=..., act='fly'|'glide'|'takeoff'|'land'|'journey'|'wade'|'walk'|'stand'|'dance', phase=, size=1.)  ->  a list of bodies for a moment:   dict(bodies=crane(...), ...)
   what `way` is:   fly, glide: rows (t,x,y,z) or a function t -> (x,y,z).    stand, takeoff, land: (x,z,yaw).    wade: points (x,z), walked from second t0 on.    walk: points (x,z) and on=[seconds]: a foot comes down at each of them.    dance: (x,z,yaw) of the middle between the two
   NOTES.md says the rest.  metres, seconds; yaw turns her like the truck: 0 looks along x, pi/2 towards the viewer"""
import numpy as np,math,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[p for p in(HERE,os.environ.get('NIGHTSHOW_ENGINE',os.path.join(HERE,'..','..','nightshow','engine'))) if p not in sys.path]
import bird as B,bodies,contact as _contact
from bird import ss,lerp,TAU,D2R,TIBIA,TARSUS
from scipy.interpolate import PchipInterpolator,CubicSpline
_BIRDS={}
def the_bird(detail=0,ends=0.):
    k=(detail,ends)
    if k not in _BIRDS:_BIRDS[k]=B.Bird(detail,ends)
    return _BIRDS[k]
# ------------------------------------------------ what a pose is made of
REST=dict(pos=(0.,.738,0.),yaw=0.,pitch=22.,roll=0.,size=1.,
 neck=[22,46,76,97,100,86,36,-8],nyaw=[0.]*8,tilt=0.,jaw=0.,blink=0.,                               # neck: how steep it stands (degrees, 0 level, 90 straight up) at 8 places from chest to head;  nyaw: turned to her right, same places
 open=(0.,0.),hand=(0.,0.),el=(8.,8.),tw=(3.,3.),b1=(0.,0.),b2=(0.,0.),t1=(0.,0.),t2=(0.,0.),load=(0.,0.),spread=(1.,1.),alula=(0.,0.),   # wings, right and left: open 0..1, hand 0..1, raised, twisted, bent up at elbow and wrist, twist there, bend of the feathers, fingers, thumb
 tail=.1,tpitch=-20.)
NECK=dict(stand=[22,46,76,97,100,86,36,-8],tall=[28,58,86,96,95,88,46,0],fly=[-2,-4,-1,4,6,4,0,-5],wade=[16,36,66,93,101,92,42,-12],run=[8,16,28,38,38,26,6,-8],land=[16,26,42,54,50,28,2,-14],bow=[6,-2,-19,-37,-51,-60,-65,-69],sky=[30,62,90,99,96,91,87,84],arch=[26,58,92,116,118,96,40,-20])
AIR=dict(pitch=1.,neck=NECK['fly'],tail=.30,tpitch=2.,open=(1.,1.),hand=(1.,1.),el=(8.,8.),b1=(-3.,-3.),b2=(-5.,-5.),load=(.30,.30),tw=(2.,2.))
def blend(a,b,t):
    """a pose between two poses.  only what stands in b is changed"""
    if t<=0:return dict(a)
    o=dict(a)
    for k,v in b.items():
        if k in('yaw','size','feet'):o[k]=v if t>.5 else a.get(k,v);continue
        o[k]=lerp(np.asarray(a[k],float),np.asarray(v,float),t)
    return o
class Key:
    """a value that glides through its marks without ever overshooting: rows (t, value)"""
    def __init__(s,*r):t=[q[0] for q in r];s.a,s.b=t[0],t[-1];s.f=PchipInterpolator(t,np.array([q[1] for q in r],float))
    def __call__(s,T):return s.f(min(max(T,s.a),s.b))
def slow(T,k):
    """slow wandering between -1 and 1, never the same"""
    return .5*math.sin(T*.61+k*2.1)+.32*math.sin(T*1.07+k*4.7)+.18*math.sin(T*1.83+k*1.3)
def blink(T,k=0.):
    u=(T+k*1.7+.6*math.sin(T*.31+k))%4.3;return float(ss(0,.07,u)*ss(.22,.10,u))
def living(p,T,k=0.,look=1.):
    """breath, small turns of the head, a blink"""
    p=dict(p);n=np.array(p['neck'],float);n=n+np.array([.4,1,1.6,1.6,1.4,1.2,2,3])*math.sin(T*1.25+k)*.45+np.array([0,.6,1.5,2.5,2.5,1,-2,-5])*slow(T*.8,k+3);p['neck']=n;y=look*28*(lambda q:q*abs(q)**.5)(slow(T*.55,k+7));p['nyaw']=np.asarray(p['nyaw'],float)+np.array([0,0,.05,.15,.35,.6,.9,1.])*y;p['tilt']=p['tilt']+look*7*slow(T*.7,k+11);p['pitch']=p['pitch']+.35*math.sin(T*1.25+k);p['blink']=max(p['blink'],blink(T,k));return p
# ------------------------------------------------ one beat of the wings
def beat(ph,amp=1.,quick=.36):
    """ph: TAU a beat, 0 = highest.   the way down is quicker than the way up (quick 0: the same).  the wrist goes ahead, the feathers follow late"""
    u=(ph/TAU)%1.;v=TAU*(u+quick*(1-math.cos(TAU*u))/TAU);c,s=math.cos(v),math.sin(v);up=.5-.5*math.sin(v-.25);f=up**1.6
    w=dict(open=1-.26*f*amp,hand=1-.40*f**1.2*amp,el=9+36*c*amp,b1=-2+13*math.sin(v-.25)*amp-5*f*amp,b2=-3+21*math.sin(v-.62)*amp-8*f*amp,tw=2-8*math.sin(v-.1)*amp,t1=-3*s*amp,t2=(-9*math.sin(v-.45)+3)*amp,load=.16+.62*math.sin(v-.80)*amp,spread=1+.10*math.sin(v-.6)*amp,alula=0.)
    return {k:(float(q),float(q)) for k,q in w.items()},-.040*math.cos(v-.75)*amp,v
# ------------------------------------------------ feet
FLAT=-.0040                                                                                            # how high her heel bone ends above the water: the toes lie in it
class Steps:
    """where each foot stands and when: rows (from, to, x, z).   between two rows it swings"""
    def __init__(s,right,left,lift=.15,fold=1.):s.r=[sorted(right),sorted(left)];s.lift=lift;s.fold=fold
    def at(s,k,T,air=None):
        """air(T): where the foot hangs when it stands nowhere -> place, toe.    gives place, on the ground 0..1, toe"""
        R=s.r[k]
        for i,(a,b,x,z) in enumerate(R):
            if a<=T<=b:
                e=float(ss(b-.10,b,T)) if i<len(R)-1 or b<1e8 else 0.;return np.array([x,FLAT+.012*e,z]),1-.35*e,(0.,20*e)
            if T<a:
                P1=np.array([x,FLAT,z])
                if i==0:q,to=air(T);w=float(ss(a-.30,a,T));return q*(1-w)+P1*w,float(ss(a-.16,a,T)),(to[0]*(1-w),to[1]*(1-w))
                a0,b0,x0,z0=R[i-1];u=(T-b0)/max(a-b0,1e-6);P0=np.array([x0,FLAT+.012,z0]);d=math.hypot(x-x0,z-z0);h=s.lift*float(ss(.01,.16,d)) if s.lift<9 else 0
                if air is not None and a-b0>.75:q,to=air(T);w0,w1=float(ss(0,.45,u)),float(ss(.62,1,u));q=(P0*(1-w0)+q*w0)*(1-w1)+P1*w1;return q,float(max(.65*ss(.12,0,u),ss(.90,1,u))),(to[0]*w0*(1-w1),20*(1-w0)+to[1]*w0*(1-w1))
                e=u*u*u*(u*(u*6-15)+10);fa=float(ss(1.,3.5,d/max(a-b0,.05)));e=lerp(e,float(ss(0,1,u**.70)),fa);y=math.sin(math.pi*u)**1.15*h*(1+.35*math.cos(math.pi*u));c=math.sin(math.pi*min(u*1.08,1))**.8*float(ss(.01,.16,d));P=P0*(1-e)+P1*e;P[1]+=y;return P,float(max(.65*ss(.18,0,u),ss(.84,1,u))) if d>.02 else 1.,(s.fold*c,20*(1-u)*ss(.01,.1,d)+58*c)
        q,to=air(T);b=R[-1][1];x,z=R[-1][2:];w=float(ss(b,b+.26,T));P=np.array([x,FLAT+.012+.20*math.sin(math.pi*w),z]);return P*(1-w)+q*w,.65*float(ss(b+.10,b,T)),(to[0]*w,20*(1-w)+to[1]*w)
def _frame(p):
    cy,sy=math.cos(p['yaw']),math.sin(p['yaw']);a,b=float(p['pitch'])*D2R,float(p['roll'])*D2R;f=np.array([cy,0,sy]);r=np.array([-sy,0,cy]);u=np.array([0,1.,0]);T=math.cos(a)*f+math.sin(a)*u;U=math.cos(a)*u-math.sin(a)*f;return np.stack([T,math.cos(b)*U+math.sin(b)*r,math.cos(b)*r-math.sin(b)*U],1),f,r
def hang(p,k,al,ln,wide=0.):
    """a foot in the air, seen from her knee: al degrees (0 straight down, 90 straight back, minus forward), ln how far.   size 1"""
    M,f,r=_frame(p);sd=1-2*k;K=np.asarray(p['pos'],float)+M@np.array([.026,-.088,.052*sd]);a=al*D2R;return K+ln*(-math.sin(a)*M[:,0]-math.cos(a)*M[:,1])+M[:,2]*wide*sd
# ================================================= the acts
class Plan:
    """one act, thought through once.   .pose(T) and .steps (moments her feet touch the water: t x z how hard)"""
    steps=[];_s=None;span=(0.,1.)
    def sink(s,T):
        """felt before it is needed: the need of the next and last tenth of a second, smoothed"""
        if s._s is None:
            s._s=(np.zeros(2),np.zeros(2));q=np.arange(s.span[0],s.span[1],1/60.);d=np.zeros(len(q))
            for i,t in enumerate(q):p=s.pose(float(t));d[i]=_reach(p,p['feet'])
            n=7;d=np.max([np.pad(d,n)[k:k+len(q)] for k in range(2*n+1)],0);w=np.hanning(2*n+3)[1:-1];d=np.convolve(np.pad(d,n,mode='edge'),w/w.sum(),'valid');s._s=(q,d)
        return float(np.interp(T,*s._s))
def _way(way):
    if callable(way):return lambda T:np.asarray(way(T),float)
    W=np.asarray(way,float);W=W[np.argsort(W[:,0])];f=CubicSpline(W[:,0],W[:,1:]) if len(W)>2 else (lambda T:np.array([np.interp(T,W[:,0],W[:,c]) for c in(1,2,3)]));return lambda T:np.asarray(f(T),float)
def _head(P,T,yaw0=None):
    """from a way: speed, where she looks, how she leans"""
    h=.08;a,b,c=P(T-h),P(T),P(T+h);v=(c-a)/(2*h);v1,v0=(c-b)/h,(b-a)/h;sp=math.hypot(v[0],v[2]);yw=math.atan2(v[2],v[0]);d=math.atan2(v1[2],v1[0])-math.atan2(v0[2],v0[0]);d=(d+math.pi)%TAU-math.pi;return b,v,sp,yw,d/h
class Fly(Plan):
    def __init__(s,way,rate=1.5,glide=0.,amp=1.,k=0.,**_):s.P=_way(way);s.rate,s.g,s.amp,s.k=rate,glide,amp,k
    def pose(s,T,phase=None):
        b,v,sp,yw,tr=_head(s.P,T);g=float(s.g(T) if callable(s.g) else s.g);p=dict(REST);p=blend(p,AIR,1.);ph=TAU*s.rate*T+s.k if phase is None else phase;w,h,_=beat(ph,s.amp*(1-g));q={k:tuple(lerp(np.array(w[k]),np.array(AIR.get(k,REST[k])),g)) for k in w};p.update(q);k=s.k
        for c,f in(('el',1.6),('b2',2.2),('tw',1.2)):p[c]=(p[c][0]+f*slow(T*2.3,k+1),p[c][1]+f*slow(T*2.3,k+5))              # the air is never quite still
        cl=math.atan2(v[1],max(sp,.5))/D2R;bank=math.degrees(math.atan(sp*tr/9.8))*.9;bank=45*math.tanh(bank/45);p['roll']=bank+1.5*slow(T*1.2,k+2);p['pitch']=np.clip(cl*.75,-28,34)+2.;p['yaw']=yw;p['pos']=b+np.array([0,h,0]);n=np.array(NECK['fly'],float)+np.array([1,1,1,1,1,.95,.8,.6])*float(p['pitch'])*.92;n=n+np.array([0,-3,-6,-5,-1,3,4,3])*(h/.04);p['neck']=n;p['nyaw']=np.array([0,.02,.08,.2,.4,.65,.9,1.])*(np.clip(tr*14,-24,24)+6*slow(T*.5,k+9));p['tilt']=-bank*.55;p['tail']=.40+.25*g+.012*abs(bank);p['tpitch']=2-.15*float(p['pitch']);p['blink']=blink(T,k)
        p['feet']=[dict(at=hang(p,i,88.5+1.2*slow(T*1.1,k+i),.657,-.028),g=0.,toe=(1.,84.)) for i in(0,1)];return p
def _legs(p,st,T,air,yaw,plan=None):
    if plan is not None:p['pos']=np.asarray(p['pos'],float)-np.array([0,plan.sink(T),0])
    o=[]
    for i in(0,1):
        P,g,toe=st.at(i,T,(lambda T,i=i:air(p,i,T)) if air else None);w=float(ss(.35,0,g))
        if w>0:P=np.array(P,float);m=-.004+.105*math.sin(min(max(toe[1],0.),90.)*D2R)*(1-.45*toe[0]);P[1]+=w*.018*math.log1p(math.exp(min((m-P[1])/.018,30.)))                  # a foot in the air does not drag its toes through the water
        o.append(dict(at=P,g=g,toe=toe,yaw=yaw))
    p['feet']=o;return p
def _reach(p,o,most=.972*(TIBIA+TARSUS)):
    """how much she must sink so that no standing leg is pulled straight"""
    M,f,r=_frame(p);d=0.
    for i in(0,1):
        if o[i]['g']>.45:K=np.asarray(p['pos'],float)+M@np.array([.026,-.088,.052*(1-2*i)]);q=K-o[i]['at'];d=max(d,q[1]-math.sqrt(max(most**2-q[0]**2-q[2]**2,.01)))
    return d
STANCE=[(.045,.052),(-.010,-.052)]                                                              # right foot, left foot: forward, to the side
def _spot(x,z,yaw,k):f,l=STANCE[k];c,s=math.cos(yaw),math.sin(yaw);return x+c*f-s*l,z+s*f+c*l
class Stand(Plan):
    def __init__(s,way=(0,0,0),one=None,look=1.,k=0.,neck='stand',**_):
        """one=(from,to): stands on her left leg between these seconds;  one=True: always"""
        s.x,s.z,s.yaw=way;s.one=(-1e9,1e9) if one is True else one;s.look,s.k,s.n=look,k,neck;s.F=[_spot(s.x,s.z,s.yaw,i) for i in(0,1)]
        if s.one:s.steps=[(s.one[1]+1.2,*s.F[0],.5)]
    def pose(s,T,phase=None):
        p=dict(REST,neck=NECK[s.n]);p=living(p,T,s.k,s.look);u=float(ss(s.one[0],s.one[0]+1.5,T)*ss(s.one[1]+1.2,s.one[1]-.3,T)) if s.one else 0.;c,q=math.cos(s.yaw),math.sin(s.yaw);sh=-.046*u+.004*slow(T,s.k);f=.018*u;p['pos']=np.array([s.x-q*sh+c*f,.738+.0025*math.sin(T*1.25+s.k)-.004*u,s.z+c*sh+q*f]);p['yaw']=s.yaw;p['roll']=-2.2*u+.5*slow(T*.9,s.k+4);p['pitch']=p['pitch']+3*u;F=[dict(at=(a,FLAT,b),g=1.,toe=(0.,0.),yaw=s.yaw) for a,b in s.F]
        if u>0:e=float(ss(0,.35,u));P=np.array([*s.F[0]]);P=np.array([P[0],FLAT,P[1]]);H=hang(p,0,lerp(0,14,u),lerp(.60,.135,u),-.022*u);w=float(ss(0,.45,u));at=P*(1-w)+H*w;at[1]+=.05*math.sin(math.pi*w);F[0]=dict(at=at,g=1-e,toe=(e,lerp(20,122,u)),yaw=s.yaw)
        p['feet']=F;return p
class Wade(Plan):
    def __init__(s,way,t0=0.,speed=.34,stride=2.05,neck='wade',k=0.,look=.6,lift=.17,**_):
        W=np.asarray(way,float).reshape(-1,2);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(W,axis=0),axis=1))];s.L=d[-1];s.f=CubicSpline(d,W) if len(W)>2 else (lambda q:np.stack([np.interp(q,d,W[:,0]),np.interp(q,d,W[:,1])],-1));s.t0,s.v,s.C,s.k,s.look,s.n=t0,speed,stride,k,look,neck;s.t1=t0+s.L/speed+1.2;s.ph0=.18;R=[[],[]];n=int((s.t1-t0)/stride)+3;s.steps=[]
        for i in(0,1):
            L=[]
            for j in range(-1,n):
                a=t0+(j+.5*i+s.ph0)*stride-.2;b=a+.57*stride;m=.5*(a+b);x,z,y=s.root(np.clip(m,t0-9,s.t1+9));f,l=STANCE[i];c,q=math.cos(y),math.sin(y);fw=.022;L.append([a,b,x+c*fw-q*l,z+q*fw+c*l])
            L[0][0]=-1e9
            for u in range(1,len(L)):
                if math.hypot(L[u][2]-L[u-1][2],L[u][3]-L[u-1][3])<.012:L[u][2:]=L[u-1][2:];L[u][0]=L[u-1][1]=.5*(L[u][0]+L[u-1][1])
                else:s.steps.append((L[u][0],L[u][2],L[u][3],.55));s.steps.append((L[u-1][1],L[u-1][2],L[u-1][3],.25))
            L[-1][1]=1e9;R[i]=[tuple(q) for q in L]
        s.st=Steps(*R,lift=lift);s.span=(t0-1.5,s.t1+1.5)
    def far(s,T):
        a,b=s.t0,s.t1;r=1.2;u=np.clip(T-a,0,b-a);D=b-a;return s.v*(u-r/2 if r<u<D-r else (u*u/(2*r) if u<=r else D-r-(D-u)**2/(2*r)))
    def root(s,T):d=s.far(T);e=.02;p=s.f(np.clip(d,0,s.L));v=s.f(np.clip(d+e,0,s.L))-s.f(np.clip(d-e,0,s.L));return p[0],p[1],math.atan2(v[1],v[0])
    def pose(s,T,phase=None):
        x,z,y=s.root(T);go=float(ss(s.t0-.2,s.t0+1,T)*ss(s.t1+.3,s.t1-1.,T));a=TAU*((T-s.t0+.2)/s.C-s.ph0);p=dict(REST);n=lerp(np.array(NECK['stand'],float),np.array(NECK[s.n],float),go)+go*np.array([2,5,7,4,-3,-7,-5,-2])*math.cos(2*a+.6);p['neck']=n;p=living(p,T,s.k,s.look);sw=.017*math.sin(a-.55)*go;c,q=math.cos(y),math.sin(y);p['pos']=np.array([x-q*sw,.712+.026*(1-go)+.010*math.cos(2*a+.4)*go,z+c*sw]);p['yaw']=y;p['roll']=1.6*math.sin(a-.4)*go;p['pitch']=lerp(22,17,go)+1.4*math.cos(2*a)*go;p['tpitch']=-20+2*math.sin(2*a)*go;return _legs(p,s.st,T,None,y,s)
def _smooth(q,x,w):
    """rounds the corners of a curve given every 1/120 s, w seconds wide"""
    n=max(int(w*120),1);k=np.hanning(2*n+3)[1:-1];return np.convolve(np.pad(x,n,mode='edge'),k/k.sum(),'valid')
class Walk(Plan):
    """goes along `way` (points x,z); a foot comes down at every second in `on`, right foot first (first=1: the left one).   slow seconds make her walk, quick ones make her run, uneven ones are welcome.
       she leaves the start `ready` seconds before the first foot comes down; the last foot comes down at the end of the way, the other one is set beside it `close` seconds later (close=None: it stays behind)"""
    def __init__(s,way,on,first=0,ready=None,close=.95,neck='wade',k=0.,look=.6,lift=.13,**_):
        W=np.asarray(way,float).reshape(-1,2);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(W,axis=0),axis=1))];s.L=L=d[-1];s.f=CubicSpline(d,W) if len(W)>2 else (lambda q:np.stack([np.interp(q,d,W[:,0]),np.interp(q,d,W[:,1])],-1));on=np.sort(np.asarray(on,float));n=len(on);gap=np.diff(on) if n>1 else np.array([.9]);s.on,s.k,s.look,s.n=on,k,look,neck
        run=float(ss(1.3,2.8,L/n/gap.mean()));g=np.r_[gap.mean(),gap][:n];g=lerp(np.ones(n),g/g.mean(),run);q=np.cumsum(g);q=q/q[-1]*L;step=np.diff(np.r_[0,q]);ready=ready or float(np.clip(gap[0]*.9,.55,.95));a=on[0]-ready;s.t0,s.t1=a,on[-1]+lerp(.95,.60,run)
        K=[(a,0.)]+[(on[i],q[i]-min(step[i]*.5,.18)) for i in range(n)]+[(s.t1,L)];K=np.array(K);s.q=np.arange(a-1.,s.t1+1.,1/120.);s.b=_smooth(s.q,PchipInterpolator(K[:,0],K[:,1])(np.clip(s.q,a,s.t1)),min(.30,.55*gap.min()));s.v=_smooth(s.q,np.gradient(s.b)*120,.15);far=lambda t:float(np.interp(t,s.q,s.b))
        R=[[],[]];x,z,y=s.at(0.);c,w=[(first+i)%2 for i in range(n)],lerp(1.,.6,run);s.steps=[];st=[[-1e9,None,*_spot(x,z,y,i)] for i in(0,1)];hop=[]
        for i in range(n):
            k_=c[i];x,z,y=s.at(q[i]);l=STANCE[k_][1]*(w if i<n-1 else 1);fw=.022 if i<n-1 else STANCE[k_][0];P=(x+math.cos(y)*fw-math.sin(y)*l,z+math.sin(y)*fw+math.cos(y)*l);swing=min(.80*(on[i]-(on[i-1] if i else a)),1.0) if i else ready*.80;off=on[i]-swing
            if st[k_][0]>-1e8:                                                                    # she may not stand on it longer than she can reach back
                j=i-2;t_=np.interp(q[j]+.30,s.b,s.q) if s.b[-1]>q[j]+.30 else 1e9;off=max(min(off,t_),on[j]+.07)
            elif i==1:off=min(off,np.interp(.24,s.b,s.q))
            st[k_][1]=off;R[k_].append(tuple(st[k_]));s.steps.append((off,*st[k_][2:],.2));st[k_]=[on[i],None,*P];s.steps.append((on[i],*P,.55+.5*run))
        o=1-c[-1]
        if close is not None:
            x,z,y=s.at(L);P=_spot(x,z,y,o);t=on[-1]+close*lerp(1,.5,run);j=n-2;off=t-min(.72*close,.75)
            if n>1:t_=np.interp(q[j]+.30,s.b,s.q) if s.b[-1]>q[j]+.30 else 1e9;off=max(min(off,t_),on[j]+.07)
            st[o][1]=off;R[o].append(tuple(st[o]));st[o]=[t,None,*P];s.steps.append((t,*P,.25))
        for i in(0,1):st[i][1]=1e9;R[i].append(tuple(st[i]))
        for i in range(1,n):                                                                       # both feet off the water: a small leap
            e=[r[1] for r in R[c[i-1]] if abs(r[0]-on[i-1])<1e-6][0]
            if on[i]-e>.02:hop.append((e-.03,on[i]+.03))
        s.hops=hop;s.ph=PchipInterpolator(np.r_[a-.01,on,s.t1+.01],np.r_[-math.pi*.8,np.arange(n)*math.pi,(n-.2)*math.pi]);s.pa,s.pb=a-.01,s.t1+.01;s.f0=first*math.pi;s.st=Steps(*R,lift=lift);s.steps.sort();s.span=(a-1.5,s.t1+1.5)
    def at(s,d):e=.02;p=s.f(np.clip(d,0,s.L));v=s.f(np.clip(d+e,0,s.L))-s.f(np.clip(d-e,0,s.L));return float(p[0]),float(p[1]),math.atan2(v[1],v[0])
    def pose(s,T,phase=None):
        d=float(np.interp(T,s.q,s.b));v=float(np.interp(T,s.q,s.v));x,z,y=s.at(d);go=float(ss(s.t0-.15,s.on[0],T)*ss(s.t1+.35,s.on[-1]+.05,T));r=float(ss(1.2,2.8,v));a=float(s.ph(min(max(T,s.pa),s.pb)))+s.f0;p=dict(REST);n=lerp(np.array(NECK['stand'],float),np.array(NECK[s.n],float),go);n=lerp(n,np.array(NECK['run'],float),r)+go*(1-.6*r)*np.array([2,5,7,4,-3,-7,-5,-2])*math.cos(2*a+.6);p['neck']=n;p=living(p,T,s.k,s.look*(1-r));sw=.017*math.sin(a-.55)*go*(1-.6*r);c,q=math.cos(y),math.sin(y);h=sum(hop_(T,*e) for e in s.hops)
        p['pos']=np.array([x-q*sw,.712+.026*(1-go)+.010*math.cos(2*a+.4)*go*(1-r)-.022*r+h,z+c*sw]);p['yaw']=y;p['roll']=1.6*math.sin(a-.4)*go;p['pitch']=lerp(lerp(22,17,go),10,r)+1.4*math.cos(2*a)*go*(1-r);p['tpitch']=-20+2*math.sin(2*a)*go+14*r;t=lambda v:(v,v);p.update(open=t(.62*r),hand=t(.30*r),el=t(lerp(8,30,r)));return _legs(p,s.st,T,None,y,s)
def hop_(T,a,b):
    """how high a running bird floats between two steps, wings helping"""
    if not a<T<b:return 0.
    return min(.62*(b-a)**2*1.6,.13)*math.sin(math.pi*(T-a)/(b-a))**2
class Journey(Plan):
    """stands at `start` (x,z,yaw), starts to run at t_off, flies through `air` rows (t,x,y,z), touches the water at t_down at `end` (x,z,yaw), folds her wings and stands.   start or end may be missing.
       on=[seconds]: her feet come down exactly then, off= second her toes leave the water (t_off is then reckoned from them).   down=[seconds]: the same for the landing, the first one is t_down"""
    RUN=2.05                                                                                  # seconds from the first step to the moment she leaves the water
    def __init__(s,start=None,t_off=0.,air=(),t_down=None,end=None,rate=1.6,glide=None,k=0.,on=None,off=None,down=None,**_):
        s.R=R_=2.05;s.hops=[];push=9
        if on is not None:
            on=sorted(map(float,on));off=on[-1]+.18 if off is None else float(off)
            if off-on[-1]>.27:push=len(on);on.append(off-.17)                                # at this speed no foot can stay down that long: one light step more, so that her toes leave the water at `off` and not before
            s.R=R_=float(np.clip(off-on[0]+.41,1.85,4.));t_off=off-R_
        if down is not None:down=sorted(map(float,down));t_down=down[0]
        z_=2.05/R_
        s.a,s.b,s.t0,s.t1,s.k,s.rate,s.gl=start,end,t_off,t_down,k,rate,glide;R=[[],[]];W=[];H=.738;s.steps=[];air=[list(map(float,q)) for q in air]
        if start is not None:
            x,z,y=start;c,q=math.cos(y),math.sin(y);far=lambda u:(1.28*u*u if u<2.05 else 1.28*2.05**2+5.25*(u-2.05)+.32*(u-2.05)**2)
            for u in np.arange(0,2.06,.205):W.append([t_off+u/z_,x+c*far(u)/z_,H-.075*float(ss(-.1,.5,u))+.03*float(ss(.9,2.05,u)),z+q*far(u)/z_])                    # z_: a longer or shorter run, as quick at its end
            for u,h in((2.3,.725),(2.6,.86),(2.95,1.12),(3.35,1.52)):D_=far(u)+far(2.05)*(1/z_-1);W.append([t_off+u+R_-2.05,x+c*D_,h,z+q*D_])
            ends=[_spot(x,z,y,i) for i in(0,1)];t=[.16,.55,.88,1.16,1.40,1.62,1.83] if on is None else [on[0]-t_off-.35,*[u-t_off+.04 for u in on]];R[0].append((-1e9,t_off+t[0],*ends[0]));R[1].append((-1e9,t_off+t[1]-.12,*ends[1]));
            for i,u in enumerate(t[1:]):                                                        # the run: each foot down, under her, and gone
                k_=i%2;b_=u-.04;F_=lambda u:(far(u*z_)/z_ if u<R_ else far(u-R_+2.05)+far(2.05)*(1/z_-1));v_=(F_(b_+.05)-F_(b_-.05))/.1;hold=(.34,.27,.22,.175,.15,.13)[i] if on is None else float(np.interp(v_,(1.3,2.15,2.9,3.5,4.,4.6),(.34,.27,.22,.175,.15,.13)))
                if on is not None:hold=min(hold,(on[i+1]-on[i]+.02) if i<len(on)-1 else off-on[i],(on[i+2]-on[i]-.12) if i<len(on)-2 else 9.)
                of=b_+hold;m=.5*(b_+of);d=F_(m)+.02+.05;
                if on is not None and (t_off+t[i+2]-.04 if i<len(t)-2 else off)-(t_off+of)>.05 and i<len(t)-2:s.hops.append((t_off+of-.03,t_off+t[i+2]-.04+.03))
                l=STANCE[k_][1]*.7;P=(x+c*d-q*l,z+q*d+c*l);R[k_].append((t_off+b_,t_off+of,*P));s.steps.append((t_off+b_,*P,.8+.05*i if i<push else .3))
            s.lift=t_off+R_
        W+=air
        if end is not None:
            x,z,y=end;c,q=math.cos(y),math.sin(y);v0,ta=2.0,1.35;back=lambda u:(v0*u+.95*u*u+.10*u**3 if u>0 else 0);on=lambda u:v0*ta/3*(1-(1-min(u/ta,1))**3)
            s.touch=t_down;P0=np.array([x-c*.20,z-q*.20])
            for u,h in((2.3,3.55),(1.9,2.75),(1.5,2.03),(1.1,1.47),(.7,1.06),(.35,.83),(0.,.715)):d=-back(u);W.append([t_down-u,P0[0]+c*d,h,P0[1]+q*d])
            for u in(.2,.4,.6,.8,1.0,1.2,1.35):W.append([t_down+u,P0[0]+c*on(u),[.672,.668,.685,.700,.712,.722,.728][[.2,.4,.6,.8,1.0,1.2,1.35].index(u)],P0[1]+q*on(u)])
            W.append([t_down+1.8,P0[0]+c*on(9),H,P0[1]+q*on(9)]);s.fin=(P0[0]+c*on(9),P0[1]+q*on(9));F=[_spot(*s.fin,y,i) for i in(0,1)]
            place=lambda u,l:(P0[0]+c*(on(u)+.12)-q*l,P0[1]+q*(on(u)+.12)+c*l);T_=t_down;A=[(T_,T_+.23,x-q*.045,z+c*.045),(T_+.53,T_+.92,*place(.68,.05))];Bq=[(T_+.24,T_+.60,*place(.42,-.05)),(T_+.88,1e9,*F[1])];A.append((T_+1.18,1e9,*F[0]))
            if down is not None:
                D=[u-T_ for u in down]
                while len(D)<3 or D[-2]<.80 or D[-1]<1.:D.append(max(D[-1]+.30,.88 if len(D)>2 or D[-1]>.45 else .53))                 # she needs a few steps to come to rest: those not asked for are added
                A,Bq,n=[],[],len(D);h_=[1.6,1.2,.8,.6]+[.45]*n
                for i,u in enumerate(D):(Bq if i%2 else A).append((T_+u,1e9 if i>=n-2 else T_+D[i+1]+(-.01 if i==0 else .05),*(F[i%2] if i>=n-2 else (x-q*.045,z+c*.045) if i==0 else place(min(u+.165,.62),-.05 if i%2 else .05))))
            else:h_=None
            R[0]+=A;R[1]+=Bq;s.steps+=[(q_[0],q_[2],q_[3],w) for q_,w in((A[0],1.6),(Bq[0],1.2),(A[1],.8),(Bq[1],.6),(A[2],.45))] if h_ is None else [(q_[0],q_[2],q_[3],w) for q_,w in zip(sorted(A+Bq),h_)]
        W=np.array(sorted(W));W=W[np.r_[True,np.diff(W[:,0])>.02]];s.cs=CubicSpline(W[:,0],W[:,1:],bc_type='natural');s.ta,s.tb=W[0,0],W[-1,0];s.v0,s.v1=s.cs(s.ta,1),s.cs(s.tb,1);s.st=Steps(*R,lift=.11) if R[0] else None;s.steps.sort();s.span=(s.ta-1,s.tb+1)
        q=np.arange(s.ta-2,s.tb+2,1/60.);r=np.full(len(q),float(rate))
        if start is not None:r+=.45*ss(s.lift+1.8,s.lift-.2,q)
        if end is not None:r+=.45*ss(t_down-1.6,t_down-.9,q)
        f=np.r_[0,np.cumsum(r[1:]/60.)];ref=(t_off+.62) if start is not None else None;f-=np.interp(ref,q,f) if ref is not None else 0
        if end is not None:                                                                    # the last brake must end as the foot touches
            e=np.interp(t_down,q,f);w=(np.round(e-.42)+.42)-e;f+=w*ss(s.ta if start is None else s.lift+.5,t_down-.8,q)
        s.q,s.f=q,f
    def uu(s,T):
        """the clock of the run: 2.05 is the moment she leaves the water, however long the run is"""
        u=T-s.t0;return u*2.05/s.R if u<s.R else u-s.R+2.05
    def P(s,T):
        if T<s.ta:return s.cs(s.ta)+(s.v0*(T-s.ta) if s.a is None else 0)
        if T>s.tb:return s.cs(s.tb)+(s.v1*(T-s.tb) if s.b is None else 0)
        return s.cs(T)
    def pose(s,T,phase=None):
        b,v,sp,yw,tr=_head(s.P,T);k=s.k;ph=TAU*float(np.interp(T,s.q,s.f)) if phase is None else phase;air=1.;run=0.;g=0. if s.gl is None else float(s.gl(T) if callable(s.gl) else s.gl);wing=1.;amp=1.;brake=0.;up=0.
        yaw=yw;da=None
        if s.a is not None:u=s.uu(T);air*=float(ss(1.75,3.1,u));wing*=float(ss(.05,.85,u));run+=float(ss(-.35,.55,u)*ss(3.0,1.9,u));amp*=float(ss(.45,1.0,u));da=s.a[2] if u<2.6 else None
        if s.b is not None:u=T-s.t1;air*=float(ss(-.25,-1.7,u));brake=float(ss(-1.75,-.75,u)*ss(1.25,.05,u));wing*=float(ss(1.95,.42,u));amp*=float(ss(.12,-.10,u));up=float(ss(-.12,.18,u)*ss(1.5,.45,u));g=max(g,.0)*float(ss(-1.2,-2.2,u));da=s.b[2] if u>-1.6 else da
        if da is not None:d=(da-yw+math.pi)%TAU-math.pi;w=(float(ss(2.6,2.0,s.uu(T))) if s.a is not None and s.uu(T)<2.6 else 0.)+(float(ss(-1.6,-.9,T-s.t1)) if s.b is not None and T-s.t1>-1.6 else 0.);yaw=yw+d*w
        w_,h,_=beat(ph,amp*(1-g));p=dict(REST);p=blend(p,AIR,air);n=np.array(NECK['stand'],float);n=lerp(n,np.array(NECK['run'],float),run);n=lerp(n,np.array(NECK['fly'],float),air);cl=math.atan2(v[1],max(sp,.8))/D2R*air;pit=lerp(lerp(22,9,run),np.clip(cl*.75,-25,32)+2,air);pit=lerp(pit,36,brake*(1-.0*air));n=n+np.array([1,1,1,1,1,.95,.8,.6])*(np.clip(cl*.75,-25,32)*.9)*air*(1-brake);n=lerp(n,np.array(NECK['land'],float),brake*(1-.45*float(ss(.1,.9,T-s.t1)) if s.b is not None else 1));p['pitch']=pit
        glid={c:np.array(AIR.get(c,REST[c]),float) for c in w_}
        for c in w_:
            q=lerp(np.array(w_[c],float),glid[c],g)
            if brake>0:q=q+{'el':20,'tw':16,'b2':4,'t2':4,'load':.22,'alula':36,'spread':.10}.get(c,0.)*brake*(1-up)
            if up>0:q=lerp(q,np.array([{'el':44,'open':1.,'hand':1.,'tw':10,'b1':2,'b2':3,'load':.10,'alula':14,'spread':1.05,'t1':0,'t2':0}[c]]*2,float),up)
            if c in('open','hand'):q=q*(wing if c=='open' else wing**2.)
            p[c]=(float(q[0]),float(q[1]))
        fo=1-wing;p['el']=tuple(lerp(np.array(p['el']),18.,fo*.8)+9*run);bank=math.degrees(math.atan(sp*tr/9.8))*.9*air;p['roll']=45*math.tanh(bank/45)+1.2*slow(T*1.2,k+2)*air;hd=h*max(air,.4*run);n=n+np.array([0,-3,-6,-5,-1,3,4,3])*(hd/.04)*min(wing*2,1);p['neck']=n;p['nyaw']=np.array([0,.02,.08,.2,.4,.65,.9,1.])*np.clip(tr*14,-24,24)*air;p['tilt']=-float(p['roll'])*.5;p['tail']=max(lerp(.1,.40,air),1.*brake);p['tpitch']=lerp(-20,2-.1*pit,max(air,run,brake))-14*brake*(1-.5*up);p['blink']=blink(T,k);p['yaw']=yaw
        if air<1 and run<.2 and brake<.2:p=living(p,T,k,(1-air)*(1-run)*(1-brake)*(1-wing))
        p['pos']=b+np.array([0,hd+sum(hop_(T,*e) for e in s.hops),0])
        if s.st is None:p['feet']=[dict(at=hang(p,i,88.5,.657,-.028),g=0.,toe=(1.,84.)) for i in(0,1)];return p
        def leg(p,i,T):
            al,ln,fo_,dr=88.5+1.2*slow(T*1.1,k+i),.657,1.,84.
            if s.a is not None and s.uu(T)<4.5:u=T-s.lift-.12*i;q=float(ss(-.35,1.55,u));al=lerp(34+8*math.sin(u*9+3.1*i)*float(ss(.7,0,u)),al,q);ln=lerp(.50,ln,float(ss(-.2,1.3,u)));fo_=float(ss(-.3,.5,u));dr=lerp(45,84,q)
            if s.b is not None and T>s.t1-2.6:u=T-s.t1-.10*i;q=float(ss(-1.75,-.42,u));al=lerp(al,-31+9*i,q);ln=lerp(ln,.615,q)-.13*math.sin(math.pi*float(ss(-1.75,-.42,u)))**2;fo_=min(fo_,float(ss(-.35,-1.1,u)));dr=lerp(dr,16,float(ss(-1.3,-.35,u)))
            return hang(p,i,al,ln,-.028*air),(fo_,dr)
        return _legs(p,s.st,T,leg,yaw,s)
class Dance(Plan):
    """two cranes and a slow figure of four bars: bow, call to the sky, leap, turn about each other.   who 0 or 1;  bar: seconds of a bar;  t0: when the first bow begins.   the leap lands on the start of bar 3.
       bow= and leap= seconds: the bow is deepest and the leap lands exactly then; the call to the sky between them grows longer or shorter"""
    def __init__(s,way=(0,0,0),t0=0.,bar=2.,who=0,apart=1.02,high=.52,k=None,bars=None,bow=None,leap=None,**_):
        M=[(m,b) for m,b in((bow,.56),(leap,2.)) if m is not None]
        if M:t0=M[0][0]-M[0][1]*bar
        s.fb=s._clock(t0,bar,bow,leap)
        s.x,s.z,s.yaw=way;s.t0,s.bar,s.w,s.R,s.h=t0,bar,who,apart,high;s.k=who*3.3 if k is None else k;s.steps=[];n=12;R=[[],[]];tm=lambda c,b:s.when(c*4+b);prev=[None,None]
        for c in range(-1,n):
            for i in(0,1):
                L=[]                                                                           # when this foot stands: rows of bars
                sw=[(1.5+.015*i,2.0+.012*i)]+[(2.12+.26*j+.13*i,2.12+.26*j+.13*i+.15) for j in range(5)];e=[0.]+[q for a in sw for q in a]+[4.]
                for a,b in zip(e[::2],e[1::2]):L.append((tm(c,a),tm(c,b)))
                for a,b in L:
                    m=lerp(a,b,.5);x,z,y=s.root(m if b-a<.6*bar else (a+.02 if a>tm(c,2.9) else b-.02));P=_spot(x,z,y,i)
                    if R[i] and abs(R[i][-1][1]-a)<1e-6:R[i][-1]=(R[i][-1][0],b,*R[i][-1][2:]);continue
                    R[i].append((a,b,*P))
                    if c>=0:s.steps.append((a,*P,1.3 if abs(a-tm(c,2.))<.1 else .5))
        for i in(0,1):R[i][0]=(-1e9,*R[i][0][1:]);R[i][-1]=(R[i][-1][0],1e9,*R[i][-1][2:])
        s.st=Steps(*R,lift=.10);s.steps.sort();s.c1=s.when(4.);s.cyc=4*bar;s.span=(t0-.5,s.c1+s.cyc)
        N=NECK;s.neck=Key((0,N['stand']),(.18,N['tall']),(.52,N['bow']),(.60,N['bow']),(.98,N['arch']),(1.22,N['sky']),(1.42,N['sky']),(1.62,N['tall']),(1.85,N['arch']),(2.05,N['land']),(2.4,N['arch']),(2.95,N['tall']),(3.28,[8,4,-10,-24,-34,-40,-46,-52]),(3.62,N['tall']),(4,N['stand']))
        s.pitch=Key((0,22),(.2,26),(.52,2),(.62,2),(1.,30),(1.4,36),(1.52,22),(1.75,24),(2.02,30),(2.4,28),(3.,24),(3.28,8),(3.6,24),(4,22));s.open=Key((0,0),(.14,0),(.52,.42),(.72,.50),(1.12,1),(2.9,1),(3.35,.52),(3.80,0),(4,0))
        s.el=Key((0,14),(.52,30),(1.,46),(1.36,56),(1.50,30),(1.58,-14),(1.70,28),(1.80,-8),(1.95,38),(2.1,46),(2.5,24),(2.9,34),(3.4,30),(4,14));s.y=Key((0,0),(.2,.005),(.55,-.055),(1.,0),(1.36,.004),(1.47,-.125),(1.50,-.10));s.y2=Key((2.0,-.02),(2.09,-.115),(2.30,-.03),(2.6,-.02),(3.0,-.01),(3.3,-.05),(3.65,0),(4.,0));s.jaw=Key((0,0),(1.08,0),(1.16,13),(1.22,5),(1.28,14),(1.34,5),(1.40,13),(1.48,0),(4,0));s.look=Key((0,0),(2.2,0),(2.6,30),(3.0,14),(3.4,0),(4,0))
    @staticmethod
    def _clock(t0,bar,bow,leap):
        """bars as seconds and back, without a jolt: the leap itself keeps its own time"""
        if bow is None or leap is None:return np.array([t0,t0+99*bar]),np.array([0.,99.])
        from scipy.interpolate import CubicHermiteSpline as Hs
        a,b=bow+.10*bar,leap-.60*bar;b=max(b,a+.35);m=.74/(b-a);v=min(1/bar,2.2*m);q=np.linspace(a,b,81);return np.r_[bow-.56*bar,q,leap,leap+99*bar],np.r_[0,Hs([a,b],[.66,1.40],[v,v])(q),2.,101.]
    def when(s,b):t,q=s.fb;return float(np.interp(b,q,t)) if b>=0 else float(t[0]+b*s.bar)
    def bars(s,T):t,q=s.fb;return float(np.interp(T,t,q)) if T>=t[0] else (T-t[0])/s.bar
    def sink(s,T):return super().sink(s.c1+(T-s.c1)%s.cyc if T>s.c1+.5*s.cyc else T)
    def root(s,T):b=s.bars(T);c=math.floor(b/4);q=b-4*c;a=s.yaw+math.pi*(s.w+c+float(ss(2.08,3.42,q)));x,z=s.x-s.R*math.cos(a),s.z-s.R*math.sin(a);return x,z,a+.0*q
    def pose(s,T,phase=None):
        b=s.bars(T);q=b-4*math.floor(b/4) if b>=0 else 0.;x,z,y=s.root(T);p=dict(REST);p['neck']=s.neck(q);p=living(p,T,s.k,.25);p['pitch']=float(s.pitch(q));o=float(s.open(q));e=float(s.el(q));de=(float(s.el(q+.02))-float(s.el(q-.02)))/.04/s.bar;de2=(float(s.el(q-.02))-float(s.el(q-.06)))/.04/s.bar;t=lambda v:(v,v);p.update(open=t(o),hand=t(o**2.*(1-.22*float(np.clip(de/300,0,1)))),el=t(e),b1=t(float(np.clip(-de*.035,-9,14))),b2=t(float(np.clip(-de2*.065,-18,24))-2),tw=t(6-float(np.clip(-de*.03,-6,9))),load=t(.12+float(np.clip(-de2*.0022,-.35,.75))),spread=t(1.04));jump=0.
        if 1.5<q<2.0:u=(q-1.5)/.5;jump=4*s.h*u*(1-u)
        yy=float(s.y(q)) if q<1.5 else (lerp(-.10,-.02,(q-1.5)/.5) if q<2.0 else float(s.y2(q)));p['pos']=np.array([x,.728+yy+jump,z]);p['yaw']=y;p['jaw']=float(s.jaw(q));sd=1-2*s.w;p['nyaw']=np.array([0,.02,.08,.2,.4,.65,.9,1.])*(float(s.look(q))*-1+0*sd)+np.asarray(p['nyaw']);p['tail']=.1+.8*o;p['tpitch']=lerp(-20,5,o);p['roll']=6*math.sin(math.pi*np.clip((q-2.08)/1.34,0,1))**2*-1
        def leg(p,i,T):u=np.clip((q-1.5)/.5,0,1);return hang(p,i,lerp(20,-6,u)+10*math.sin(math.pi*u)*(1-2*i),.60-.16*math.sin(math.pi*u)),(.7*math.sin(math.pi*u),50.)
        return _legs(p,s.st,T,leg,y,s)
# ================================================= what a film calls
_PLANS={}
def plan(act,way=None,**k):
    """an act thought through once and remembered"""
    key=(act,repr(way) if not callable(way) else id(way),repr(sorted((a,b if not callable(b) else id(b)) for a,b in k.items())))
    if key not in _PLANS:
        if len(_PLANS)>64:_PLANS.clear()
        z=dict(k)
        if act in('fly','glide'):
            if act=='glide':z['glide']=1.
            _PLANS[key]=Fly(way if way is not None else (lambda T:(6.*T,3.,0.)),**z)
        elif act=='stand':_PLANS[key]=Stand(way or (0,0,0),**z)
        elif act=='wade':_PLANS[key]=Wade(way if way is not None else [(0,0),(4,0)],**z)
        elif act=='walk':_PLANS[key]=Walk(way if way is not None else [(0,0),(1.4,0)],**z)
        elif act=='takeoff':t=z.pop('t0',0.);_PLANS[key]=Journey(start=way or (0,0,0),t_off=t,**z)
        elif act=='land':t=z.pop('t0',0.);z['down']=z.pop('on',z.get('down'));_PLANS[key]=Journey(end=way or (0,0,0),t_down=t,**z)
        elif act=='journey':_PLANS[key]=Journey(**z)
        elif act=='dance':_PLANS[key]=Dance(way or (0,0,0),**z)
        else:raise ValueError(act)
    return _PLANS[key]
BODY=('key','bl','amb','glow','fade','ss','mirror','cam')
def _far(p,cam):
    """how much thicker legs and eye glint must be so that they stay whole at this distance.  cam: (eye, at, fov)"""
    dots=540/math.tan(math.radians(cam[2])/2)/max(float(np.linalg.norm(np.asarray(cam[0],float)-np.asarray(p['pos'],float))),.2)*p['size'];soft=lambda w,least,most:1+(most-1)*float(ss(1.,2.2,least/max(w,1e-6)))
    return soft(dots*.0145,3.6,1.75),float(np.clip(1.4/max(dots*.0027,1e-6),1.,3.2))
def standing(p):
    """the toes of the feet that stand in the water, for contact.py"""
    o=[];z=p['size']
    for k,sd in enumerate((1,-1)):
        f=p['feet'][k];g=float(f['g'])
        if g<.05 or f.get('body',0):continue
        x,_,y=np.asarray(f['at'],float);yw=f.get('yaw',p['yaw']);o.append(([(x+math.cos(yw+a)*l*.5*z,y+math.sin(yw+a)*l*.5*z,yw+a,l*.5*z,.006*z,.006*z) for a,l in((-30*D2R*sd,.092),(2*D2R*sd,.118),(33*D2R*sd,.100),(math.pi-12*D2R*sd,.030))],g))
    return o
def wet(b,sky=(.030,.020,.052),k=.42):
    """her feet stand IN the water: dark line, small bright ring.     dict(bodies=b, afterU=wet(b), ...)     b: what crane() gave, one or several birds"""
    return _contact.hook([g for q in b for g in q.get('stands',[])],sky,k)
def body_of(p,detail=0,ends=0.,cam=None,**k):
    """any pose (see REST) as a body"""
    a,e=_far(p,cam) if cam is not None else ((1.,1.),(1.15,1.5),(1.6,2.6))[detail];p=dict(p);p.setdefault('leg',a);p.setdefault('glint',e)
    b=the_bird(detail,ends);o=float(ss(0,1,.5*(p['open'][0]+p['open'][1])));k.setdefault('key',(-.5,.5,.7,.02,.02,.035));o=bodies.body(b.pose(p),b.I,B.mats(.06+.94*o),**k);o['stands']=standing(p);return o
def crane(T,way=None,act='stand',phase=None,size=1.,detail=0,ends=0.,cam=None,**k):
    """-> [body].   phase: TAU a wing beat, 0 = wings highest, strongest push at .22*TAU; leave it out and she beats by herself.   detail 0 close, 1 under 350 dots, 2 under 120.   ends 0..1: dark finger tips.
       size: the world is measured in metres whatever her size: way, spots and steps stay where you put them.   key bl amb glow fade ss mirror go to the painter.
       cam: give her the camera of the moment: legs and the glint in her eye then never get thinner than the picture can hold"""
    b={q:k.pop(q) for q in BODY if q in k}
    if size!=1.:k=_scaled(k,size);way=_sw(way,act,size)
    p=plan(act,way,**k).pose(T,phase)
    if size!=1.:p=dict(p,size=size,pos=np.asarray(p['pos'])*size,feet=[dict(f,at=np.asarray(f['at'])*size) for f in p['feet']])
    return [body_of(p,detail,ends,cam,**b)]
def sharp(b,cam):
    """the focus that makes her sharp: the painter blurs a body as a whole, by its middle"""
    e,a=np.asarray(cam[0],float),np.asarray(cam[1],float);f=(a-e)/np.linalg.norm(a-e);b=b[0] if isinstance(b,list) else b;return float(((b['V'][::7,:3]-e)@f).mean())
def _sw(way,act,z):
    if way is None or callable(way):return (lambda T,w=way:np.asarray(w(T))/z) if callable(way) else way
    W=np.asarray(way,float)
    if act in('fly','glide'):return tuple((r[0],*(r[1:]/z)) for r in W)
    if act in('wade','walk'):return tuple(map(tuple,W.reshape(-1,2)/z))
    return (W[0]/z,W[1]/z,W[2])
def _scaled(k,z):
    k=dict(k)
    if 'air' in k:k['air']=tuple((r[0],*(np.asarray(r[1:],float)/z)) for r in k['air'])
    for n in('start','end'):
        if k.get(n) is not None:w=k[n];k[n]=(w[0]/z,w[1]/z,w[2])
    return k
def rings(way=None,act='stand',size=1.,**k):
    """when and where her feet touch the water: rows (second, x, z, how hard 0..1.6)"""
    k={a:b for a,b in k.items() if a not in BODY}
    if size!=1.:k=_scaled(k,size);way=_sw(way,act,size)
    return [(t,x*size,z*size,h) for t,x,z,h in plan(act,way,**k).steps]
def ripples(L,size=1.):
    """for a square of moving water:  @act(a,b,((x0,z0,side,dots,speed),ripples(rings(...))))"""
    L=sorted(L)
    def poke(w,t,dt):
        for q,x,z,h in L:
            if t<=q<t+dt:w.drop(x,z,.050*size*(1+.25*h),-.0042*h*size)
    return poke
def drops(T,L,seed=1,size=1.,col=(.55,.50,.66)):
    """small water that jumps from her steps: rows for parts"""
    from kit import splash;o=[splash(T,t,(x,0,z),int(26+60*h),.10*h*h*size+.02,seed+i,col,wide=.42,r=.0050*size) for i,(t,x,z,h) in enumerate(L) if 0<T-t<1. and h>.3];return np.concatenate(o) if o else np.zeros((0,11))
