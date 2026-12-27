"""FIRE that behaves like fire.   every shell is thrown into real air: its stars are braked by the air (drag grows with speed squared), pulled down, blown by the wind,
and start with the speed the shell itself still had.  every star sheds hundreds of sparks that stop almost at once, hang, cool from white-hot over gold to ember red, sink, and go out on the water with a ring.

    import sys;sys.path.insert(0,'models/fire');import model as fire          (nightshow/engine must be on the path too, as in every film)
    LIST=[(t,kind,(x,y,z),size,colours), ...]                                  t is the second it BURSTS, place is where, size its radius in metres
    q=fire.into(q,T,LIST)                                                      puts sparks, light, smoke and the camera's eye into a moment.  haze=1: mist low over the water that catches the light
    fire.show(T,LIST)                                                          the same as plain rows: dict(parts, lights, puffs)

kinds: willow crown glitter palm peony chrys ring saturn strobe crackle comet rain embers       one function for each below, with everything that can be set
a minus behind the kind ('crown-'): no comet climbs before it"""
import sys,os,math,numpy as np,ctypes as ct
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','nightshow','engine'))
from kit import C,P,cv2,TAU,smoke_tex
from stage import LI,camera
F=np.float32;DT=1/60;WIND=np.array([2.4,.0,.5],F)                                                       # metres a second
PK=30.                                                                                                   # how strongly sparks light the world (lights rows)
# ------------------------------------------------ colours.  a ramp is what a spark goes through while it cools: place 0..1, colour, how bright
NAMES=dict(gold=(1.,.47,.105),lemon=(1.,.74,.20),amber=(1.,.36,.06),red=(1.,.075,.045),orange=(1.,.27,.04),green=(.13,1.,.24),aqua=(.07,.80,.72),blue=(.11,.32,1.),violet=(.50,.17,1.),rose=(1.,.17,.38),white=(1.,.93,.82),silver=(.74,.87,1.))
rgb=lambda c:np.array(NAMES[c] if isinstance(c,str) else c,float)
def ramp(*st,n=128):
    x=np.linspace(0,1,n);a=np.array([s[0] for s in st]);c=np.array([rgb(s[1]) for s in st]);l=np.log(np.array([max(s[2],1e-4) for s in st]));o=np.stack([np.interp(x,a,c[:,k]) for k in range(3)],1)*np.exp(np.interp(x,a,l))[:,None];o*=np.clip((1-x)/.06,0,1)[:,None];return o.astype(F)
HOT=(1.,.86,.62)
WILLOW=ramp((0,HOT,4.),(.035,(1.,.62,.24),1.9),(.16,(1.,.45,.095),1.05),(.45,(1.,.37,.065),.62),(.72,(1.,.21,.028),.34),(.90,(.95,.11,.014),.12),(1,(.8,.05,.006),.04))
BROCADE=ramp((0,HOT,5.),(.05,(1.,.60,.24),2.0),(.30,(1.,.43,.110),1.15),(.65,(1.,.30,.050),.65),(.88,(1.,.17,.02),.24),(1,(.9,.08,.01),.05))
FROND=ramp((0,HOT,5.),(.06,(1.,.66,.28),2.3),(.25,(1.,.48,.115),1.2),(.55,(1.,.30,.045),.55),(.80,(1.,.16,.02),.17),(1,(.85,.06,.01),.04))
RAIN=ramp((0,(1.,.72,.36),.02),(.03,(1.,.68,.30),.30),(.10,(1.,.58,.20),1.),(.45,(1.,.44,.095),.80),(.80,(1.,.26,.038),.42),(1,(.9,.10,.012),.10))
EMBER=ramp((0,(1.,.46,.11),1.),(.50,(1.,.30,.05),.75),(.85,(1.,.16,.02),.40),(1,(.8,.06,.008),.12))
SILV=ramp((0,(1.,.95,.88),3.),(.10,(.80,.88,1.),1.2),(.45,(.55,.70,1.),.42),(1,(.45,.55,.9),.05))
def inked(c,h=3.):c=rgb(c);w=np.array(HOT);return ramp((0,w*.55+c*.45,h*1.5),(.10,c*.92+w*.08,h),(.45,c,h*.55),(.8,c*np.array([1.,.7,.6]),h*.16),(1,c,.02))
# ------------------------------------------------ flight
def fly(x0,v0,c,g,secs,wind=WIND):
    """stars in air: braked by c*speed^2, pulled by g.  tables of places and speeds, one row every 1/60 s"""
    n=int(secs/DT)+2;m=len(x0);X=np.empty((n,m,3),F);U=np.empty((n,m,3),F);x=np.array(x0,F);v=np.array(v0,F);c=np.broadcast_to(np.asarray(c,F),(m,))[:,None];G=np.array([0,-g,0],F);h=DT/2
    for i in range(n):
        X[i]=x;U[i]=v
        for _ in range(2):r=v-wind;k=c*np.sqrt((r*r).sum(1,keepdims=True));v=wind+(r+G*h)/(1+k*h);x=x+v*h
    return X,U
def look_up(X,s,j):
    i=np.clip(s/DT,0,len(X)-1.001);a=i.astype(np.int32);f=(i-a).astype(F)[:,None];return X[a,j]*(1-f)+X[a+1,j]*f
def ball(m,r,jit=.06):
    """stars as a shell packs them: evenly, never quite"""
    i=np.arange(m)+.5;y=1-2*i/m;a=i*2.399963;s=np.sqrt(np.maximum(1-y*y,0));d=np.stack([np.cos(a)*s,y,np.sin(a)*s],1);A=np.linalg.qr(r.normal(size=(3,3)))[0];d=d@A+r.normal(0,jit,(m,3));return d/np.linalg.norm(d,axis=1)[:,None]
def tilted(m,r,tilt,spin=0.):a=np.arange(m)/m*TAU+r.normal(0,.012,m);d=np.stack([np.cos(a),0*a,np.sin(a)],1);c,s=math.cos(tilt),math.sin(tilt);d=d@np.array([[1,0,0],[0,c,s],[0,-s,c]]);c,s=math.cos(spin),math.sin(spin);return d@np.array([[c,s,0],[-s,c,0],[0,0,1]])
class Trail:
    """a table of flying stars and all the sparks they will ever shed.  t0: the second they start"""
    def __init__(s,t0,X,U,burn,r,rate,life,ink,carry=.12,sig=1.,k=3.2,fall=2.2,amp=1.,size=1.,twinkle=.4,tw=9.,glit=0.,head=None,hamp=3.,hsize=1.9,near=.35,wander=.5,pops=0,popk=1.,spread=.35,late=0.,strobe=0.,grow=.0,wind=WIND,tail=DT*.6,from_=0.):
        s.t0=t0;s.X,s.U=X,U;m=X.shape[1];s.burn=np.broadcast_to(np.asarray(burn,F),(m,));s.m=m;s.ink=ink;s.head=head;s.hamp,s.hsize=hamp,hsize;s.amp,s.size=amp,size;s.glit=glit;s.strobe=strobe;s.wind=wind;s.tail=tail;s.wander=wander;s.r=r;s.tw=twinkle;s.late=late;s.grow=grow
        T_=len(X)*DT;n=int(rate*float(s.burn.max()));q=np.zeros(0)
        d0=(X[0]-X[0].mean(0)) if np.ptp(X[0])>1. else U[0]-U[0].mean(0);s.q=((d0[:,0]>0)+2*(d0[:,1]>0)).astype(np.int64)                    # which quarter of the flower: each is a lamp of its own
        if n:
            sp=np.linalg.norm(U,axis=2).mean(1);w=(1-near)+near*sp/sp.mean();cu=np.r_[0,np.cumsum(w)];cu/=cu[-1];u=(np.arange(n)[:,None]+r.random((n,m)))/n;S=np.interp(u,cu,np.arange(len(cu))*DT).astype(F);J=np.broadcast_to(np.arange(m),(n,m));ok=(S<s.burn)&(S>=from_);S,J=S[ok],J[ok]
        else:S=np.zeros(0,F);J=np.zeros(0,int)
        pop=np.zeros(len(S),bool)
        if pops:                                                                                         # every star ends in a tiny crack of its own
            j=np.repeat(np.arange(m),pops);b=s.burn[j]*(1-.22*r.random(m)[j]);S=np.r_[S,b.astype(F)];J=np.r_[J,j];pop=np.r_[pop,np.ones(len(j),bool)]
        N=len(S)
        if N:
            o=np.argsort(S,kind='stable');S,J,pop=S[o],J[o],pop[o];s.s=S;s.j=J;V=look_up(U,S,J)
            s.p=look_up(X,S,J)+V*(r.random(N)[:,None]*.004).astype(F);nn=r.normal(size=(N,3)).astype(F)*(.35+.65*r.random(N)[:,None]).astype(F);s.v=V*np.asarray(carry,F)*(.6+.8*r.random(N)[:,None]).astype(F)+nn*sig-wind*0
            s.k=np.full(N,k,F)*(.75+.5*r.random(N)).astype(F);s.f=(fall*(.55+.9*r.random(N))).astype(F);s.life=(life*np.exp(r.normal(0,spread,N))).astype(F);s.life=np.minimum(s.life,life*2.4)
            if pops:s.v[pop]=nn[pop]*15.*popk;s.k[pop]=6.;s.life[pop]=(.16+.30*r.random(pop.sum())).astype(F);s.f[pop]=3.
            s.pop=pop if pops else None;s.sz=(size*(.62+.95*r.random(N)**3)).astype(F);s.ph=(r.random(N)*TAU).astype(F);s.tf=(tw*(.6+.9*r.random(N))).astype(F);s.fl=((.18+.62*r.random(N)**.8)*s.life).astype(F);s.g=s.q[J];s.b=((.55+.9*r.random(N))*(.42+.58*np.clip(S/1.1,0,1))).astype(F);s.lm=float(s.life.max())
            y=s.p[:,1]+s.v[:,1]/s.k+s.f/s.k;s.hit=np.where(y>0,y/s.f,0).astype(F)                          # the second in which it meets the water
            s.wet=np.maximum(s.hit-s.life*.97,0)==0
        s.N=N;s.end=t0+max(float(s.burn.max()),0)+(s.lm if N else 0)+1.6
        hy=X[:,:,1]<=.02;s.sink=np.where(hy.any(0),hy.argmax(0)*DT,1e9).astype(F);s.hz=r.random(m)
    def place(s,i,w,T):
        """where sparks i are, w seconds after they were shed, and how fast"""
        K=s.k[i];E=np.exp(-K*w);q=(1-E)/K;fl=s.f[i];p0=s.p[i];v0=s.v[i];wd=w-q;p=p0+v0*q[:,None]+s.wind*wd[:,None];p[:,1]-=fl*wd
        if s.wander:                                                                                       # the air itself is never still
            A=s.wander*np.minimum(w,3.)**1.25;y=p0[:,1]*.115;z=p0[:,0]*.10;p[:,0]+=A*(np.sin(y+T*.9+s.hz[0]*6)+.45*np.sin(y*3.1+z*2.-T*1.7));p[:,1]+=.5*A*np.sin(z*1.7+T*1.1);p[:,2]+=A*np.sin(y*1.4+z+T*.8)
        v=v0*E[:,None]+s.wind*(1-E)[:,None];v[:,1]-=fl*(1-E);return p,v
    def step(s,T,h=1/30):
        """the same stars and sparks at T and h later: [stars p0,p1], [sparks p0,p1].  for measuring how far anything moves between two pictures"""
        u=T-s.t0;o=[(np.zeros((0,3)),)*2]*2
        if u<0:return o
        if s.head is not None:
            j=np.nonzero((u+h<s.burn)&(u+h<s.sink))[0];o[0]=(look_up(s.X,np.full(len(j),u),j),look_up(s.X,np.full(len(j),u+h),j))
        if s.N:w=u-s.s;i=np.nonzero((w>=0)&(w+h<s.life)&(w+h<s.hit))[0];w=w[i];o[1]=(s.place(i,w,T)[0],s.place(i,w+h,T+h)[0])
        return o
    def rows(s,T,eye,out,lamp,gain=1.,step=1):
        u=T-s.t0
        if u<0 or T>s.end:return
        e_=np.asarray(eye,F)
        if s.N:
            a,b=np.searchsorted(s.s,u-s.lm-1.4),np.searchsorted(s.s,u);I=np.arange(a,b,step);w=u-s.s[a:b:step];k=(w<s.life[a:b:step]);k&=w<s.hit[a:b:step];i=I[k];w=w[k]
            if len(i):
                x=w/s.life[i];p,v=s.place(i,w,T);c=s.ink[np.minimum((x*127).astype(np.int32),127)]
                l=s.b[i]*s.amp*gain*np.minimum(w/.02+.3,1.)
                bigger=1.
                if s.glit:                                                                                 # a glitter spark is almost dark, then once in its life it flares
                    d=(w-s.fl[i]);fb=np.exp(-np.abs(d/np.where(d<0,.030,.075))**1.5);l=l*(.16*(d<.1)+s.glit*fb*(.4+s.b[i]));c=c*(1-fb)[:,None]+np.array([1.,.74,.42],F)*fb[:,None];bigger=1+.75*fb*(s.b[i]>.75)
                elif s.tw:l=l*(1-s.tw+s.tw*1.9*np.maximum(np.sin(s.tf[i]*w*(1-.35*x)+s.ph[i]),0)**1.5)
                if s.pop is not None:pp=s.pop[i];l=np.where(pp,3.2*(1-x)*s.b[i]*gain*s.amp,l);c=np.where(pp[:,None],np.array([1.,.78,.46],F),c)
                dz=np.sqrt(((p-e_)**2).sum(1));rr=.00046*dz*s.sz[i]*(1-.35*x)*bigger;put(out,p,p-v*s.tail,rr,c*l[:,None]);lamps(lamp,s,p,rr,c*l[:,None],s.g[i],step)
            # what has fallen into the water leaves a ring
            k=s.wet[a:b:step]&(u-s.s[a:b:step]>=s.hit[a:b:step])&(u-s.s[a:b:step]<s.hit[a:b:step]+1.3);i=I[k]
            if len(i):
                w=s.hit[i];K=s.k[i];q=(1-np.exp(-K*w))/K;p=s.p[i]+s.v[i]*q[:,None]+s.wind*(w-q)[:,None];rings(out,p,u-s.s[i]-w,s.ink[np.minimum((np.minimum(w/s.life[i],1)*127).astype(np.int32),127)]*(s.b[i]*s.amp*gain)[:,None],e_)
        if s.head is not None:
            x=u/s.burn;k=(x<1)&(u<s.sink)
            if k.any():
                j=np.nonzero(k)[0][::step];uu=np.full(len(j),u,F);p=look_up(s.X,uu,j);p0=look_up(s.X,np.maximum(uu-DT*.55,0),j);x=x[j];c=s.head[np.minimum((x*127).astype(np.int32),127)] if s.head.ndim==2 else s.head[j%len(s.head),np.minimum((x*127).astype(np.int32),127)];l=np.full(len(j),s.hamp*gain,F)*(.75+.5*s.hz[j])*np.clip((1-x)/.08,0,1)
                if s.strobe:f=s.strobe*(.7+.6*s.hz[j]);a=f*u+3*s.hz[j]*7+.35*np.sin(u*2.3+s.hz[j]*50);g=np.exp(-((a%1.)-.5)**2/.0052);l=l*(g*np.clip((u-.35-s.hz[j]*.5)/.3,0,1)*(1+1.2*s.hz[j])+.03*np.clip(1-u/.6,0,1)*8)
                dz=np.sqrt(((p-e_)**2).sum(1));rr=.00046*s.hsize*dz*(.8+.4*s.hz[j]);put(out,p,p0,rr,c*l[:,None]);lamps(lamp,s,p,rr,c*l[:,None],s.q[j],step)
            k=(u>=s.sink)&(u<s.sink+1.4)&(s.sink<s.burn)
            if k.any():j=np.nonzero(k)[0];rings(out,look_up(s.X,s.sink[j],j),u-s.sink[j],np.tile(np.array([[1.8,.72,.18]],F),(len(j),1))*gain,e_,2.4)
def put(out,p1,p0,r,c,a=0.,low=.02):
    o=np.empty((len(p1),11),F);o[:,:3]=p1;o[:,3:6]=p0;o[:,6]=r;o[:,7:10]=c;o[:,10]=a;k=(p1[:,1]>low)&(c.max(1)>.004);out.append(o if k.all() else o[k])
def lamps(lamp,s,p,r,c,g,step):
    w=c*(r*r*step)[:,None];l=w@np.array([.3,.6,.1],F)+1e-12;n=np.bincount(g,l,4)
    for q in range(4):
        if n[q]>1e-6:k=g==q;lamp.append(np.r_[(p[k]*l[k][:,None]).sum(0)/n[q],w[k].sum(0)])
def rings(out,p,u,c,eye,big=1.):
    """fire that touches the mirror: a small flash, then a ring that runs out"""
    d=np.sqrt(((p-eye)**2).sum(1));k=(d<=70)|(np.abs(np.sin(p[:,0]*91.7+p[:,2]*37.3))<(.07 if big==1. else .6));p,u,c,d=p[k],u[k],c[k],d[k];r=(.03+.21*u**.75)*big;f=np.exp(-u/.27)*np.clip(u/.09,.15,1)*(1-np.clip((u-1.0)/.3,0,1));h=np.full(len(p),.025,F);fa=d>70
    if fa.any():x=np.stack([r[fa],0*r[fa],0*r[fa]],1);q=np.stack([p[fa,0],h[fa],p[fa,2]],1);put(out,q+x,q-x,.00046*d[fa],c[fa]*(.16*f[fa])[:,None])
    k=np.nonzero(~fa)[0]
    if len(k):
        n=36;a=np.arange(n)/n*TAU;q=np.stack([p[k,0][:,None]+r[k][:,None]*np.cos(a),np.full((len(k),n),.004),p[k,2][:,None]+r[k][:,None]*np.sin(a)],2).astype(F);z=np.roll(q,-1,1);w=np.maximum(.0018+.0045*u[k],.00034*d[k]);g=np.minimum(.95*w/(TAU*r[k]/n),.46)[:,None,None];q,z=q+(z-q)*g,z+(q-z)*g
        put(out,q.reshape(-1,3),z.reshape(-1,3),np.repeat(w,n),np.repeat(c[k]*(.95*f[k]*np.minimum(1,.05/r[k]+.12))[:,None],n,0)*np.tile(.10+.90*np.abs(np.sin(a+.5*TAU/n))**2.2,len(k))[:,None],low=0.)                 # a ripple shows the light only where it leans towards it or away: two arcs
        s=np.exp(-u[k]/.05)*.7;q=np.stack([p[k,0],.03+0*s,p[k,2]],1).astype(F);put(out,q,q,.0011*d[k]+.004,c[k]*(3.*s)[:,None])
# ------------------------------------------------ the shells: one function each.   t burst, c place, R radius, col colours, seed.   they give a list of Trails
def _burst(d,R,k0,t1,vt,secs,vel,c,spd=1.):
    dr=math.log(1+k0*t1)/R;v0=k0/dr;return fly(np.tile(np.asarray(c,F),(len(d),1)),d*np.broadcast_to(np.asarray(spd,float)*v0,(len(d),))[:,None]+vel,dr,dr*vt*vt,secs)
def lift(t,c,r,F_=None,amp=1.,x0=None,vel=(0,7.,0),col=None,rate=900):
    """the comet that carries a shell up.  it is there on the second t, no matter how high; it starts from the water"""
    c=np.asarray(c,float);F_=F_ or 1.5+c[1]/105.;x0=c[0]*.93+r.normal(0,3.) if x0 is None else x0;n=int(F_/DT)+2;a=np.arange(n)*DT;b=np.minimum(a/F_,1.);v=vel[1];A=(c[1]-v*F_)/F_**2;y=c[1]-v*(F_-a)-A*(F_-a)**2;w=.35*(1-b)*b*4;q=np.stack([x0+(c[0]-x0)*b+w*np.sin(a*15+r.random()*6),np.maximum(y,.05),c[2]+w*np.cos(a*15)],1).astype(F);X=q[:,None];U=np.gradient(q,DT,axis=0).astype(F)[:,None]
    return Trail(t-F_,X,U,F_,r,rate,1.05,FROND if col is None else inked(col,1.),carry=.10,sig=2.1,k=4.,fall=2.4,amp=.62*amp,size=.74,twinkle=.55,head=FROND[:1].repeat(128,0),hamp=1.1*amp,hsize=1.9,near=.1,wander=.35)
VEL=lambda r:np.array([r.normal(0,5.),7.+r.normal(0,2),r.normal(0,3.)])
def willow(t,c,R,col,r):
    """long golden hair: burns six seconds, hangs, droops, touches the water"""
    m=165;v=VEL(r);b=5.5*np.exp(r.normal(0,.10,m));d=ball(m,r);X,U=_burst(d,R,3.4,2.2,27.,7.,v,c,.90+.14*r.random(m));return [lift(t,c,r,vel=v),Trail(t,X,U,b,r,190,3.2,WILLOW if not col else trail_of(col[0]),carry=.10,sig=.85,k=3.,fall=2.1,amp=.50,size=.70,twinkle=.50,tw=7.,head=WILLOW[:40].repeat(4,0)[:128],hamp=1.0,hsize=1.35,near=.42,wander=.75)]
def crown(t,c,R,col,r):
    """brocade crown: dense, bright, every thread glitters, silver at the tips"""
    m=320;v=VEL(r);b=4.2*np.exp(r.normal(0,.06,m));d=ball(m,r,.045);X,U=_burst(d,R,4.6,1.7,18.5,5.8,v,c,.94+.08*r.random(m));return [lift(t,c,r,vel=v),Trail(t,X,U,b,r,170,2.3,BROCADE if not col else trail_of(col[0]),carry=.12,sig=1.5,k=3.4,fall=2.6,amp=.55,size=.72,twinkle=.80,tw=17.,head=SILV[:70].repeat(2,0)[:128],hamp=.75,hsize=1.4,near=.40,wander=.55)]
def glitter(t,c,R,col,r):
    """dark sparks that wait, and then each one flares by itself, once"""
    m=150;v=VEL(r);b=3.3*np.exp(r.normal(0,.10,m));d=ball(m,r);X,U=_burst(d,R,4.2,1.7,15.,5.,v,c,.86+.18*r.random(m));return [lift(t,c,r,vel=v),Trail(t,X,U,b,r,230,2.1,WILLOW,carry=.14,sig=1.9,k=3.2,fall=2.6,amp=.80,size=.78,glit=4.2,head=trail_of(col[0] if col else 'gold'),hamp=.9,hsize=1.5,near=.35,wander=.6)]
def palm(t,c,R,col,r):
    """a trunk and a dozen thick fronds that bend under their own weight"""
    m=15;a=np.arange(m)/m*TAU*1.0+r.normal(0,.10,m);el=np.where(np.arange(m)%3==0,.95,.42)+r.normal(0,.08,m);d=np.stack([np.cos(a)*np.cos(el),np.sin(el),np.sin(a)*np.cos(el)],1);v=np.array([0,7.,0]);b=2.9*np.exp(r.normal(0,.07,m));X,U=_burst(d,R*.92,2.7,1.6,25.,4.,v,c,.92+.14*r.random(m));ink=FROND if not col else trail_of(col[0])
    return [lift(t,c,r,vel=v,amp=1.4,rate=2400),Trail(t,X,U,b,r,2300,1.55,ink,carry=.20,sig=4.2,k=3.2,fall=3.2,amp=.62,size=.76,twinkle=.55,tw=12.,head=BROCADE[:50].repeat(3,0)[:128],hamp=1.6,hsize=3.4,near=.25,wander=.6)]
def peony(t,c,R,col,r,pistil=True,m=280):
    """points without a tail; the colour changes on the way"""
    col=col or ('blue','rose');v=VEL(r);d=ball(m,r,.04);X,U=_burst(d,R,7.5,1.25,13.,3.4,v,c,.95+.07*r.random(m));b=2.2*np.exp(r.normal(0,.07,m));o=[lift(t,c,r,vel=v),Trail(t,X,U,b,r,70,.26,inked(col[0],1.1),carry=.45,sig=.5,k=5.,amp=.9,size=.95,twinkle=0,head=change(col[0],col[1] if len(col)>1 else col[0]),hamp=1.25,hsize=2.0,near=.5,wander=.1)]
    if pistil:k=m//3;q=ball(k,r,.05);X,U=_burst(q,R*.42,7.,1.25,12.,3.,v,c);o.append(Trail(t,X,U,1.9*np.exp(r.normal(0,.07,k)),r,30,.25,inked(col[-1],1.),carry=.4,sig=.4,k=5.,amp=.8,twinkle=0,head=change(col[-1],col[-1]),hamp=1.1,hsize=1.7,wander=.1))
    return o
def chrys(t,c,R,col,r):
    """coloured heads that draw golden or silver lines behind them"""
    col=col or ('red',);m=210;v=VEL(r);d=ball(m,r,.045);X,U=_burst(d,R,5.6,1.4,15.,4.,v,c,.94+.08*r.random(m));b=2.7*np.exp(r.normal(0,.07,m));return [lift(t,c,r,vel=v),Trail(t,X,U,b,r,200,1.0,trail_of(col[1] if len(col)>1 else 'gold'),carry=.14,sig=.8,k=3.6,fall=2.2,amp=.48,size=.70,twinkle=.4,head=change(col[0],col[0]),hamp=1.35,hsize=2.0,near=.45,wander=.35)]
def crackle(t,c,R,col,r):
    """a golden flower whose stars end in tiny soft cracks, each in its own moment"""
    m=190;v=VEL(r);d=ball(m,r,.05);X,U=_burst(d,R,5.,1.5,14.,4.,v,c,.90+.14*r.random(m));b=2.6*np.exp(r.normal(0,.16,m));return [lift(t,c,r,vel=v),Trail(t,X,U,b,r,190,1.05,WILLOW,carry=.12,sig=.8,k=3.4,fall=2.2,amp=.5,size=.70,twinkle=.5,head=trail_of(col[0] if col else 'gold'),hamp=.8,hsize=1.5,near=.45,pops=16)]
def ring(t,c,R,col,r):
    """two rings, one in the other, tilted against each other"""
    col=col or ('aqua','rose');v=VEL(r);o=[lift(t,c,r,vel=v)];ti=-r.uniform(.22,.45);sp=r.uniform(.30,.55)*(1 if r.random()<.5 else -1)
    for q,(k,n) in enumerate(((1.,90),(.72,72))):d=tilted(n,r,ti,sp if q else -sp);X,U=_burst(d,R*k,6.,1.3,12.,3.8,v,c);o.append(Trail(t,X,U,2.6*np.exp(r.normal(0,.05,n)),r,260,.60,trail_of('silver' if q else 'gold'),carry=.2,sig=.7,k=4.,amp=.5,size=.72,twinkle=.5,head=change(col[q%len(col)],col[q%len(col)]),hamp=1.6,hsize=2.5,near=.5,wander=.2))
    return o
def saturn(t,c,R,col,r):
    """a round planet of small stars and its ring"""
    col=col or ('blue','gold');v=VEL(r);o=peony(t,c,R*.52,(col[0],col[0]),r,False,170);d=tilted(110,r,-r.uniform(.05,.25),r.choice([-1,1])*r.uniform(.2,.5));X,U=_burst(d,R*1.12,6.,1.3,12.,3.8,v,c);o.append(Trail(t,X,U,2.5*np.exp(r.normal(0,.05,110)),r,260,.55,trail_of(col[1]),carry=.2,sig=.7,k=4.,amp=.5,size=.72,twinkle=.4,head=change(col[1],col[1]),hamp=1.4,hsize=2.2,near=.5,wander=.2));return o
def strobe(t,c,R,col,r):
    """tiny silver points far away that blink, each for itself, while they sink"""
    m=230;v=VEL(r);d=ball(m,r,.10);X,U=_burst(d,R,5.,1.6,5.5,5.8,v,c,.55+.5*r.random(m)**.6);return [lift(t,c,r,vel=v,amp=.6),Trail(t,X,U,4.6*np.exp(r.normal(0,.10,m)),r,0,.1,SILV,head=np.tile(np.array([[.86,.94,1.]],F),(128,1)),hamp=6.,hsize=1.25,strobe=4.3)]
def comet(t,c,R,col,r):
    """rises to c and dies there at the second t.  R how thick (1 is one)"""
    return [lift(t,c,r,vel=(0,3.,0),amp=.9*min(max(R,.3),3.)**.5,x0=c[0],col=col[0] if col else None,rate=1100*min(max(R,.3),3.))]
def rain(t,c,R,col,r,secs=7.,rate=16000):
    """a curtain of slow golden rain.  c the middle of its upper edge, R half its width, it opens from the middle at t and pours for seven seconds"""
    N=int(rate*secs);S=np.sort(r.random(N)*secs).astype(F);n=int(R*1.1);st=np.sort(r.uniform(-1,1,n));w=(r.random(n)**2+.10)*(1-.75*np.abs(st)**4);hi=r.normal(0,.10,n);w/=w.sum();j=r.choice(n,N,p=w);x=np.where(r.random(N)<.80,st[j]+r.normal(0,.0022,N),r.uniform(-1,1,N));ok=np.abs(x)*1.4<S;S,x,j=S[ok],x[ok],j[ok];N=len(S);q=Trail.__new__(Trail);X=np.zeros((2,1,3),F);z=np.zeros((2,1,3),F)
    Trail.__init__(q,t,X,z,secs,r,0,1.,RAIN if not col else trail_of(col[0]),wander=.20,tail=.23,wind=WIND*.35);q.s=S;q.j=np.zeros(N,int);sag=c[1]*(1-.14*(1-x*x)+.5*hi[j]+.09*np.abs(r.normal(size=N))-.03);q.p=np.stack([c[0]+x*R,sag+r.normal(0,.35,N),c[2]+7*np.sin(x*3.1)+r.normal(0,.5,N)],1).astype(F);q.v=(r.normal(size=(N,3))*np.array([.8,.9,.8])).astype(F);q.k=np.full(N,1.1,F);q.f=(11.*(.75+.5*r.random(N))).astype(F);q.life=(6.4*np.exp(r.normal(0,.33,N))).astype(F);q.pop=None;q.sz=(.42+.55*r.random(N)**3).astype(F);q.ph=(r.random(N)*TAU).astype(F);q.tf=(11*(.6+.9*r.random(N))).astype(F);q.fl=q.life;q.g=np.minimum(((x+1)*2).astype(int),3);q.b=(.35+1.0*r.random(N)**2).astype(F);q.lm=float(q.life.max());y=q.p[:,1]+q.v[:,1]/q.k+q.f/q.k;q.hit=(y/q.f).astype(F);q.wet=q.hit<q.life*.97;q.tw=.6;q.N=N;q.amp=.85;q.end=t+secs+q.lm+1.6;return [q]
def embers(t,c,R,col,r,n=900,secs=9.,high=9.):
    """close to the camera: what is left of the fire sinks round the family and goes out on the mirror, each with a tiny ring.  c the middle on the water, R half the width of the place"""
    S=np.sort(r.random(n)*secs).astype(F);q=Trail.__new__(Trail);Trail.__init__(q,t,np.zeros((2,1,3),F),np.zeros((2,1,3),F),secs,r,0,1.,EMBER if not col else trail_of(col[0]),wander=.22,tail=DT*.6);a=r.uniform(-1,1,(n,2));q.s=S;q.j=np.zeros(n,int);y=high*(.35+.65*r.random(n));q.p=np.stack([c[0]+a[:,0]*R,c[1]+y,c[2]+a[:,1]*R],1).astype(F);q.v=(r.normal(size=(n,3))*np.array([.5,.2,.5])).astype(F);q.k=np.full(n,2.,F);q.f=(1.5*(.6+.8*r.random(n))).astype(F);q.wind=WIND*.22
    yy=q.p[:,1]+q.v[:,1]/q.k+q.f/q.k;q.hit=(yy/q.f).astype(F);q.life=(q.hit*r.uniform(.8,1.9,n)).astype(F);q.pop=None;q.sz=(1.5+1.6*r.random(n)**2).astype(F);q.ph=(r.random(n)*TAU).astype(F);q.tf=(4*(.6+.9*r.random(n))).astype(F);q.fl=q.life;q.g=((a[:,0]>0)+2*(a[:,1]>0)).astype(int);q.b=(.6+.9*r.random(n)).astype(F);q.lm=float(q.life.max());q.wet=q.hit<q.life*.97;q.tw=.45;q.N=n;q.amp=1.5;q.end=t+secs+q.lm+1.6;return [q]
def trail_of(c):
    """what a spark of that colour goes through"""
    if isinstance(c,str) and c in('gold','silver','amber'):return dict(gold=WILLOW,silver=SILV,amber=FROND)[c]
    return inked(c,1.6)
def change(a,b):
    """a star that begins white-hot, burns a, and turns to b half way"""
    a,b=rgb(a),rgb(b);w=np.array(HOT);return ramp((0,w,5.),(.05,a*.8+w*.2,3.),(.12,a,2.4),(.46,a,1.7),(.54,b,1.9),(.80,b,1.2),(1,b,.25))
KINDS=dict(willow=willow,crown=crown,glitter=glitter,palm=palm,peony=peony,chrys=chrys,ring=ring,saturn=saturn,strobe=strobe,crackle=crackle,comet=comet,rain=rain,embers=embers)
SMOKE=dict(willow=.9,crown=1.,glitter=.8,palm=.8,peony=.75,chrys=.8,ring=.5,saturn=.7,strobe=.45,crackle=.8,comet=0,rain=0,embers=0)
# ------------------------------------------------ one shell with its smoke
class Shell:
    def __init__(s,t,kind,c,R,col,seed):
        s.t,s.kind,s.c,s.R=t,kind,np.asarray(c,float),R;r=np.random.default_rng(seed);s.tr=KINDS[kind.rstrip('-')](t,s.c,R,tuple(col) if col is not None and not isinstance(col,str) else ((col,) if col else ()),r);s.tr=s.tr[1:] if kind[-1]=='-' else s.tr;kind=kind.rstrip('-');s.a=min(q.t0 for q in s.tr);s.b=max(q.end for q in s.tr);s.sm=SMOKE[kind];s.end=s.b+(9. if s.sm else 0)
        n=24;s.sd=ball(n,r,.3)*(.10+.75*r.random((n,1)));s.sq=r.random((n,5));b=s.tr[-1] if kind in('willow','crown','palm','glitter') else None;s.tp=None
        if b is not None:m=12;s.tj=r.integers(0,b.m,m);s.ts=r.uniform(.25,.75,m)*b.burn[s.tj];s.tp=look_up(b.X,s.ts.astype(F),s.tj);s.tq=r.random((m,5))
        l=s.tr[0];s.lp=None
        if kind not in('rain','embers') and l.t0<t-.3:x=np.linspace(.12,.95,7);s.ls=x*float(l.burn[0]);s.lp=look_up(l.X,s.ls.astype(F),np.zeros(7,int));s.lt=l.t0;s.lq=r.random((7,5))
        # how bright it is as a whole, second by second: for the camera's eye
        s.gt=np.linspace(s.a,s.b,64);g=[]
        for T in s.gt+1e-3:
            L=[];[q.rows(T,(0,2.6,0),[],L,1.,16) for q in s.tr];g.append(sum(float(x[3:]@np.array([.3,.6,.1])) for x in L)*PK)
        s.g=np.array(g)
    def lum(s,T):return float(np.interp(T,s.gt,s.g,0,0))
    def puffs(s,T):
        """x y z radius turn picture | density: smoke of the burst, along the longest trails, and of the climb"""
        o=[];u=T-s.t;W=WIND.astype(float)
        if s.sm and u>0:
            R=s.R;f=(1-math.exp(-u/1.1))*math.exp(-u/4.6)*s.sm;q=s.sq;p=s.c+s.sd*R*(1-math.exp(-1.9*u))+W*u+np.array([0,.6*u,0]);r=R*(.10+.20*q[:,0]**1.5)*(1+.55*u**.7);o.append(np.c_[p,r,q[:,1]*6.3+.05*u*(q[:,2]-.5),q[:,3]*8,np.full(len(p),.46*f)])
            if s.tp is not None:w=u-s.ts;k=w>0;w=w[k];q=s.tq[k];p=s.tp[k]+W*w[:,None];p[:,1]-=1.0*w;p[:,1]=np.maximum(p[:,1],3.);o.append(np.c_[p,(5+7*q[:,0])*(1+.5*w**.8),q[:,1]*6.3,q[:,3]*8,.24*s.sm*np.minimum(w/1.6,1)*np.exp(-w/4.5)])
        if s.lp is not None and T>s.lt:
            w=T-s.lt-s.ls;k=(w>0)&(w<9)
            if k.any():w=w[k];q=s.lq[k];o.append(np.c_[s.lp[k]+W*w[:,None],(2.2+2.6*q[:,0])*(1+.7*w**.8),q[:,1]*6.3,q[:,3]*8,.26*np.minimum(w/.4,1)*np.exp(-w/3.)])
        return np.concatenate(o) if o else np.zeros((0,7))
_S={}
def shell(i,e):
    """the shell that belongs to entry i of a list: (t,kind,place,size,colours[,seed])"""
    t,kind,c,R=e[:4];col=e[4] if len(e)>4 else None;seed=e[5] if len(e)>5 and e[5] is not None else 2027+i*31;k=(t,kind,tuple(np.round(c,3)),R,str(col),seed)
    if k not in _S:
        if len(_S)>90:[_S.pop(x) for x in list(_S)[:30]]
        _S[k]=Shell(t,kind,c,R,col,seed)
    return _S[k]
def _early(e):return e[2][1]/105.+1.6 if e[1] not in('rain','embers') else 0.
def burning(T,LIST):return [shell(i,e) for i,e in enumerate(LIST) if e[0]-_early(e)<=T<e[0]+20 and T<shell(i,e).end and T>=shell(i,e).a]
# ------------------------------------------------ all of it
def show(T,LIST,eye=(0,2.6,0),gain=1.,lights=1.):
    """parts: rows of light.  lights: lamps for water, lanterns, whale and people.  puffs: smoke, already lit by those lamps"""
    out=[np.zeros((0,11),F)];L=[];pf=[np.zeros((0,7))]
    for s in burning(T,LIST):
        l=[];[q.rows(T,eye,out,l,gain) for q in s.tr]
        u=T-s.t
        if s.sm and 0<u<.42:g=math.exp(-u/.085)*gain;n=3;put(out,np.tile(s.c.astype(F),(n,1)),np.tile(s.c.astype(F),(n,1)),s.R*np.array([.035,.09,.22],F),np.array([[1.,.74,.42]],F)*np.array([[5.],[.9],[.16]],F)*g)
        if l:                                                                                              # four lamps a shell, plus the climb
            l=np.array(l);L.append(l)
        pf.append(s.puffs(T))
    L=np.concatenate(L).astype(float) if L else np.zeros((0,6));L[:,3:]*=PK*lights;pf=np.concatenate(pf);return dict(parts=np.concatenate(out),lights=L,puffs=lit(pf,L))
def lit(pf,L,amb=(.0026,.0020,.0052),k=.017):
    """smoke rows for the painter: (x y z radius turn picture density) and the lamps that light them"""
    o=np.zeros((len(pf),12));o[:,:6]=pf[:,:6];o[:,9]=pf[:,6]
    if len(pf) and len(L):
        L=L.copy();m_=L[:,3:].max(1,keepdims=True)+1e-9;L[:,3:]=(L[:,3:]/m_)**1.38*m_*np.array([1.,.86,.86])
        d=pf[:,None,:3]-L[None,:,:3];d2=(d**2).sum(2);w=1/(d2+(.8*pf[:,3:4])**2+500.);o[:,6:9]=w@L[:,3:]*k;g=w*L[None,:,4];v=(-d*g[...,None]).sum(1);v/=np.linalg.norm(v,axis=1)[:,None]+1e-6;o[:,10:12]=v[:,:2]*.8
    o[:,6:9]+=amb;return o
def lum(T,LIST):
    """how bright the fire is as a whole, smoothed over a fifth of a second"""
    return float(np.mean([sum(s.lum(T-.04*j) for s in burning(T-.04*j,LIST)) for j in range(6)]))/1e4
def eye(T,LIST,base=6.4,k=1.,p=.5):
    """the camera closes a little when the sky is full of fire: use it as expo"""
    return base/(1+k*lum(T,LIST))**p
_BI=None
def billow(n=1024):
    """a tile of rolling smoke: rounded heads, dark creases.  it repeats without a seam"""
    global _BI
    if _BI is None:
        r=np.random.default_rng(5);k=np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n,np.fft.rfftfreq(n)*n,indexing='ij'))+1e-6;o=[]
        for lo,be in((2.5,2.25),(4.,1.95)):f=np.fft.irfft2(np.fft.rfft2(r.normal(size=(n,n)))*k**-be*(1-np.exp(-(k/lo)**2))*np.exp(-(k/170)**2),(n,n));o.append(f/f.std())
        g=np.abs(o[0])**.8;h=np.abs(o[1])**.8;_BI=[np.pad(x.astype(F),1,mode='wrap') for x in(g,h)]
    return _BI
def smoke(puffs,rows,T=0.,tex=None,near=1.,sharp=960):
    """a hook for behind: smoke that glows from within, in the colour of the sparks that burn inside it, with billows that turn slowly.   rows: every spark of the moment (birds are left out)"""
    tex=smoke_tex() if tex is None else tex;pf=np.ascontiguousarray(np.asarray(puffs,F)[np.argsort(np.asarray(puffs)[:,2])]) if len(puffs) else np.zeros((0,12),F);R=np.asarray(rows,F);R=R[R[:,10]>-5] if len(R) else R;bi=billow()
    def hook(X,cc,un):
        if not len(pf):return
        H,W=X.shape[:2];s=max(W/sharp,1.);w,h=int(W/s)+1,int(H/s)+1;c=type(cc).from_buffer_copy(cc);c.f/=s;c.cx/=s;c.cy/=s;U=-1. if un else 1.;q_=sharp/660.;L=np.zeros((h,w,3),F);f_=np.array([c.fx,c.fy,c.fz],F);r_=np.array([c.rx,c.ry,c.rz],F);u_=np.array([c.ux,c.uy,c.uz],F)
        if len(R):
            d=R[:,:3]*np.array([1,U,1],F)-np.array([c.px,c.py,c.pz],F);z=d@f_;k=z>1.;d,z,q=d[k],z[k],R[k];x=c.cx+c.f*(d@r_)/z;y=c.cy-c.f*(d@u_)/z;k=(x>=0)&(y>=0)&(x<w)&(y<h);i=y[k].astype(int)*w+x[k].astype(int);e=(3.14*(c.f*q[k,6]/z[k])**2)
            for j in range(3):L[...,j]=np.bincount(i,q[k,7+j]*e,w*h).reshape(h,w)
        a=cv2.resize(L,(w//4+1,h//4+1),interpolation=cv2.INTER_AREA);b=lambda x,g:cv2.GaussianBlur(x,(0,0),g*q_);G=cv2.resize(.70*b(a,.9)+.60*b(a,3.)+.55*b(a,8.),(w,h),interpolation=cv2.INTER_LINEAR);m_=G.max(2,keepdims=True)+1e-9;G=(G/m_)**1.38*m_;G=.48*G/(1+1.5*m_)*np.array([1.,.86,.86],F)
        B=np.zeros((h,w,3),F);Tm=np.ones((h,w,3),F);pq=pf.copy();C.smoke(P(B),w,h,ct.byref(c),P(tex),256,P(pq),len(pq),int(un));pq[:,6:9]=0;C.smoke(P(Tm),w,h,ct.byref(c),P(tex),256,P(pq),len(pq),int(un));al=1-Tm[...,:1]
        # the billows stand in the world, drift with the wind, and turn their bright side to the nearest fire
        D=float(np.median(np.linalg.norm(pf[:,:3]-np.array([c.px,0,c.pz]),axis=1)));x=(np.arange(w,dtype=F)-c.cx)/c.f;y=(c.cy-np.arange(h,dtype=F))/c.f;v=f_+x[None,:,None]*r_+y[:,None,None]*u_;az=np.arctan2(v[...,0],-v[...,2])*D;el=np.arctan2(v[...,1]*U,np.hypot(v[...,0],v[...,2]))*D
        def tile(i,size,dx,dy):k=1024./size;return cv2.remap(bi[i],(np.mod((az-dx)*k,1024)+1).astype(F),(np.mod((-el-dy)*k,1024)+1).astype(F),cv2.INTER_LINEAR)
        m=.38+tile(0,420.,2.4*T,-.5*T)*.40+tile(1,330.,3.3*T,-1.1*T+40)*.34;m=np.clip(m,.25,2.);lg=np.log(cv2.GaussianBlur(G[...,1]+.4*G[...,0]+.004,(0,0),7*q_));gx,gy=cv2.Sobel(lg,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(lg,cv2.CV_32F,0,1,ksize=3);n=np.sqrt(gx*gx+gy*gy)+.02;ms=cv2.GaussianBlur(m,(0,0),1.6*q_);sh=np.clip(1-1.5*q_*(cv2.Sobel(ms,cv2.CV_32F,1,0,ksize=3)*gx+cv2.Sobel(ms,cv2.CV_32F,0,1,ksize=3)*gy)/n,.45,1.7)
        al=np.minimum(al*m[...,None],.93);B=(B*(m*.85*sh)[...,None]+G*al*(sh[...,None]*near)).astype(F);up=lambda x:cv2.resize(x,(int(w*s+.5),int(h*s+.5)),interpolation=cv2.INTER_LINEAR)[:H,:W];t=up((1-al[...,0]).astype(F));X*=t[...,None];X+=up(B)
    return hook
def mist(T,n=30,strength=1.,x=330.,z=(-300.,-390.)):
    """what drifts low over the water: rows for lit()"""
    r=np.random.default_rng(12);q=r.random((n,6));return np.c_[(q[:,0]-.5)*2*x+2.4*T,4+17*q[:,1]**1.5,z[0]+(z[1]-z[0])*q[:,2],26+34*q[:,3],q[:,4]*6.3+T*.02*(q[:,5]-.5),np.arange(n)%8,strength*(.14+.26*q[:,5])]
def ripples(LIST):
    """the same embers, for water that really moves: poke for an act's water, on the clock of LIST"""
    H=[]
    for i,e in enumerate(LIST):
        if e[1]=='embers':
            q=shell(i,e).tr[0];k=np.nonzero(q.wet)[0];w=q.hit[k];K=q.k[k];a=(1-np.exp(-K*w))/K;p=q.p[k]+q.v[k]*a[:,None]+q.wind*(w-a)[:,None];H.append(np.c_[q.t0+q.s[k]+w,p[:,0],p[:,2],q.sz[k]])
    H=np.concatenate(H) if H else np.zeros((0,4));H=H[np.argsort(H[:,0])]
    def poke(w,t,dt):
        for x in H[np.searchsorted(H[:,0],t):np.searchsorted(H[:,0],t+dt)]:w.drop(x[1],x[2],.030,-.0016*x[3])
    return poke
def on_lanterns(A,L,k=.30,under=False):
    """the light of the fire on the paper of lanterns: changes and gives back the rows of lanterns()"""
    if A is None or not len(A) or not len(L):return A
    A=np.array(A,F);p=A[:,:3].astype(float).copy();p[:,1]=np.abs(p[:,1]);d=L[None,:,:3]-p[:,None];d2=(d**2).sum(2)+4.;w=1/d2;y=.5+.5*d[...,1]/np.sqrt(d2);u=(w*y)@L[:,3:]*k;v=(w*(1-y))@L[:,3:]*k+.25*u;a,b=LI['ar'],LI['br']
    if under:u,v=v,u
    A[:,a:a+3]+=u;A[:,b:b+3]+=v;return A
def key(L,at=(0,1.5,-20),k=9.):
    """the fire as one far light for a body at a place: (dx,dy,dz,r,g,b) for body(key=), its last three times .3 for people(lc=)"""
    L=np.asarray(L,float).reshape(-1,6)
    if not len(L):return (0,1,0,0,0,0)
    d=L[:,:3]-np.asarray(at,float);w=1/((d**2).sum(1)+25.);c=(w[:,None]*L[:,3:]).sum(0)*k*.32;v=(d*(w*L[:,4])[:,None]).sum(0);v/=np.linalg.norm(v)+1e-9;return (*v,*c)
def into(q,T,LIST,gain=1.,near=1.,lights=1.,expo=True,haze=0.):
    """puts the fire into a moment q (a dict as in GUIDE.md) and gives it back.   lanterns, truck, whale and bodies that are in q are lit by it.   what is in q['parts'] (numbers!) lights the smoke too"""
    q=dict(q);f=show(T,LIST,q['cam'][0],gain,lights);old=q.get('parts');q['parts']=np.concatenate([np.asarray(old,F).reshape(-1,11),f['parts']]) if old is not None and len(old) else f['parts'];ol=q.get('lights');q['lights']=np.concatenate([np.asarray(ol,float).reshape(-1,6),f['lights']]) if ol is not None and len(ol) else f['lights']
    if not len(q['lights']):q['lights']=None
    else:
        for a,un in(('A',0),('U',1)):
            if q.get(a) is not None:q[a]=on_lanterns(q[a],q['lights'],under=bool(un))
    pf=f['puffs'];op=q.pop('puffs',None)
    if haze:pf=np.concatenate([pf,lit(mist(T,strength=haze),np.asarray(q['lights']) if q['lights'] is not None else np.zeros((0,6)))])
    if op is not None and len(op):pf=np.concatenate([np.asarray(op,float).reshape(-1,12),pf])
    hk=smoke(pf,q['parts'],T,near=near);ob=q.get('behind');q['behind']=(lambda X,c,un:(ob(X,c,un),hk(X,c,un))) if ob else hk
    if expo:q['expo']=eye(T,LIST,q.get('expo',6.2) if expo is True else expo)
    return q
