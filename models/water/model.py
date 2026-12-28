"""WATER CLOSE UP.  drops that are true lenses, a crown and a jet, rings by the real law of water, two centimetres of water over salt crystals, boots and wheels standing in it.
   needs the painter with painter.patch in it (near.ispc, near.inc).      metres, seconds, y up.   see NOTES.md
     W=Pool(-.7,-.9,1.4)                                   a square of near water: corner x z, side.  made once, about 2 s
     q=W.at(T,drop_impact(T,3.,.1,-.2),step(T,2.,0,0),contacts=[outline(boot)])      everything for one moment:  dict(cam=...,**q)"""
import os,sys,math,ctypes as ct,subprocess,hashlib,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.environ.get('NIGHTSHOW_ENGINE',os.path.join(HERE,'..','..','nightshow','engine')))
from kit import *
import bodies,scipy.fft as sf
from scipy.special import j0
def _lib():
    s=os.path.join(HERE,'water.cpp');o=BUILD+'water_'+hashlib.md5(open(s,'rb').read()).hexdigest()[:8]+'.so'
    if not os.path.exists(o):t=o+f'.{os.getpid()}';subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-shared','-fPIC','-w','-o',t,s]);os.replace(t,o)
    return ct.CDLL(o)
K_=_lib();_p,_i,_f=ct.c_void_p,ct.c_int,ct.c_float;_P=lambda a:a.ctypes.data_as(_p);A32=lambda a:np.ascontiguousarray(np.asarray(a,np.float32))
K_.sculpt.argtypes=[_p,_i,_i,_p,_p,_p,_i,_p,_i,_f,_f,_f,_f,_p,_p,_f,_f,_f,_p,_i,_p,_i,_p];K_.rings.argtypes=[_p,_i,_f,_f,_f,_p,_i,_p,_i,_f];K_.net.argtypes=[_p,_i,_f,_f,_f,_f,_p,_i,_p];K_.ground.argtypes=[_p,_i,_f,_f,_f,_p,_i,_p,_f,_f,_f,_f,_i]
G_=9.81;DR=.0005
# ------------------------------------------------ rings: what a dent of radius a does to still water, by the true law (long waves by weight, short ones by the skin of the water)
class _Rings:
    def __init__(s,depth,n=3200):
        s.r=np.arange(n)*DR;s.k=np.linspace(4,1500,720);s.J=None;s.H=depth;k=s.k;s.w=np.sqrt((G_*k+7.3e-5*k**3)*np.tanh(k*depth));s.dk=k[1]-k[0];s.dead=2*1.5e-6*k*k+.55
    def __call__(s,t,a):
        if s.J is None:s.J=j0(np.outer(s.r,s.k)).astype(np.float32)
        if t<=0:return np.zeros(len(s.r),np.float32)
        k=s.k;q=a**4*k*k/8*np.exp(-(a*k)**2/4)*np.cos(s.w*t)*np.exp(-s.dead*t)*k*s.dk;return -(s.J@q.astype(np.float32))
_RG={}
def ringtab(t,a,depth=.02):
    k=round(depth,4);_RG.setdefault(k,None)
    if _RG[k] is None:_RG[k]=_Rings(depth)
    return _RG[k](t,a)
def front(t,a=.01):
    """how far the rings have come after t seconds"""
    return min(.03+a*2+.62*t,1.5)
# ------------------------------------------------ the pool
def _ground(depth,ridge,crystals,big,x0,z0,size,fn,seed):
    key=hashlib.md5(repr(('h1',depth,ridge,crystals,big,x0,z0,size,fn,seed)).encode()).hexdigest()[:10];d=BUILD+'near/';os.makedirs(d,exist_ok=True);fl=d+key+'.npy'
    if os.path.exists(fl):return np.load(fl)
    salt=np.load(BUILD+'salt.npy',mmap_mode='r');n=salt.shape[0];mf=d+'macro.npy'
    if not os.path.exists(mf):                                                                      # the height of the old ground, found again from its slopes
        dx,dz=np.asarray(salt[...,1],np.float32)/.035,np.asarray(salt[...,2],np.float32)/.035;k=sf.fftfreq(n,20./n)*TAU;kx,kz=np.meshgrid(k,k);kk=kx*kx+kz*kz;kk[0,0]=1;h=sf.ifft2((-1j*kx*sf.fft2(dx)-1j*kz*sf.fft2(dz))/kk).real.astype(np.float32);h-=np.percentile(h[::7,::7],30);t=mf+f'.{os.getpid()}.npy';np.save(t,h);os.replace(t,mf)
    mh=np.load(mf);al=np.ascontiguousarray(np.asarray(salt,np.float32));of,tot=chain(fn,4);o=np.empty(tot,np.float32);K_.ground(_P(o),fn,x0,z0,size,_P(mh),n,_P(al),depth,.035*ridge,crystals,big,seed);C.mips4(_P(o),fn,(ct.c_int*14)(*of),len(of));t=fl+f'.{os.getpid()}.npy';np.save(t,o);os.replace(t,fl);return o
class Pool:
    """a square of water near the eye.  depth: metres over the plates (.02; .004 and the ridges stand out of it, drying).  ridge: height of the ridges (1 = 3.5 cm).  crystals: how many a square metre, big: the largest, metres
       breath: how much the water breathes by itself (slope, .02 calm .06 lively).  caus: strength of the light net.  net: how deep the light runs before it meets the salt (metres; more = sharper lines)
       pace: how fast it breathes (1 = as real ripples of this size do, four times a second: restless on a large screen)
       clear: how much mirror (r0): .5 is the film's far water, .2 lets you see the salt.  glint: sparkle of the crystals"""
    def __init__(s,x0,z0,size,n=1024,fn=2048,depth=.02,ridge=.34,crystals=230000,big=.0062,breath=.022,caus=1.,net=.85,clear=.30,glint=.012,seed=1,salt=1.8,light=2.1,pace=.42):
        s.pace=pace;s.a=(x0,z0,size,n);s.fn=fn;s.depth=depth;s.breath=breath;s.caus=caus;s.netk=net;s.clear=clear;s.glint=glint;s.salt=salt;s.light=light;s.floor=_ground(depth,ridge,crystals,big,x0,z0,size,fn,seed);s.peak=float(np.percentile(s.floor[:fn*fn*4:4],99.97));s.G=[np.zeros((n>>l,n>>l,3),np.float32) for l in range(8)];s.gp=(ct.c_void_p*8)(*[g.ctypes.data for g in s.G])
        r=np.random.default_rng(seed+50);k=sf.fftfreq(n,size/n)*TAU;kx,kz=np.meshgrid(k[:n//2+1].copy(),k);kx=np.abs(kx);kk=np.hypot(kx,kz)+1e-6;lam=TAU/kk;s.om=np.sqrt((G_*kk+7.3e-5*kk**3)*np.tanh(kk*max(depth,.012))).astype(np.float32);w=np.exp(-(np.log(lam/.085)/.62)**2)*(.30+.70*np.cos(np.arctan2(kz,kx)-.5)**2)/kk;w[(lam<.012)]=0;w[0,0]=0;ph=r.uniform(0,TAU,kk.shape);am=w*np.sqrt(-np.log(r.random(kk.shape)+1e-9));s.sp=(am*np.exp(1j*ph)).astype(np.complex64);h=sf.irfft2(s.sp,s=(n,n));sl=np.sqrt(((np.roll(h,-1,1)-np.roll(h,1,1))**2).mean()*2)/(2*size/n);s.sp/=sl
    def at(s,T,*things,contacts=(),breath=None,wake=None):
        """one moment.  things: what step() and drop_impact() gave.  contacts: outlines (n,2) of all that stands in the water.  breath may slide with T.  wake: a kit.Water that has been driven to T, its waves are laid into the pool"""
        x0,z0,S,n=s.a;br=s.breath if breath is None else breath;h=sf.irfft2(s.sp*np.exp(-1j*s.om*(T+20)*s.pace),s=(n,n)).astype(np.float32)*br if br>0 else np.zeros((n,n),np.float32);h=np.ascontiguousarray(h);out=dict(bodies=[],beads=[],parts=[])
        if wake is not None:X0,Z0,S2,m=wake.a;k=S/n*m/S2;h+=cv2.warpAffine(wake.h,np.float32([[k,0,(x0-X0+.5*S/n)*m/S2-.5],[0,k,(z0-Z0+.5*S/n)*m/S2-.5]]),(n,n),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP)
        for d in things:
            if not d:continue
            for k in out:
                if d.get(k) is not None and len(d[k]):out[k].append(d[k])
            ev=[];tb=[]
            for t0,x,z,a,am,*rate in d.get('events',()):
                u=(T-t0)*(rate[0] if rate else 1.)
                if not 0<u<3.5:continue
                R=front(u,a)
                if x+R<x0 or x-R>x0+S or z+R<z0 or z-R>z0+S:continue
                ev.append((x,z,R,am*math.exp(-u*.5)));tb.append(ringtab(u,a,max(s.depth,.008)))
            for x,z,R,tab in d.get('bumps',()):t=np.zeros(len(ringtab(1e-3,.01)),np.float32);t[:len(tab)]=tab;ev.append((x,z,R/.88,1.));tb.append(t)
            if ev:K_.rings(_P(h),n,x0,z0,S,_P(A32(ev)),len(ev),_P(A32(np.stack(tb))),len(tb[0]),DR)
        sh=np.ones((n,n),np.float32)
        if len(contacts):
            from scipy.spatial import cKDTree
            c=S/n
            for q in contacts:
                q=np.asarray(q,float);cl=q[:,2:].mean() if q.shape[1]>2 else .0026;q=q[:,:2];lo,hi=q.min(0)-.10,q.max(0)+.10;a,b=[max(0,int((lo[k]-(x0,z0)[k])/c)) for k in(0,1)];e,f_=[min(n,int((hi[k]-(x0,z0)[k])/c)+1) for k in(0,1)]
                if e<=a or f_<=b:continue
                X,Z=np.meshgrid(x0+(np.arange(a,e)+.5)*c,z0+(np.arange(b,f_)+.5)*c);d,_=cKDTree(q).query(np.stack([X,Z],-1).reshape(-1,2),workers=1);d=d.reshape(X.shape).astype(np.float32);im=np.zeros(X.shape,np.uint8);hull=np.round((_order(q)-[X[0,0],Z[0,0]])/c*16).astype(np.int32);cv2.fillPoly(im,[hull],1,shift=4);d[im>0]*=-1;h[b:f_,a:e]+=cl*np.exp(-np.maximum(d,0)/.0029);sh[b:f_,a:e]*=1-.86*(.62*np.exp(-np.maximum(d,0)/.030)+.38*np.exp(-np.maximum(d,0)/.008))
        for d in things:
            for x,z,r_,w_,k in (d or {}).get('glow',()):
                c=S/n;R=r_+2.6*w_;a,e=max(0,int((x-R-x0)/c)),min(n,int((x+R-x0)/c)+1);b,f_=max(0,int((z-R-z0)/c)),min(n,int((z+R-z0)/c)+1)
                if e>a and f_>b:rr=np.hypot(*np.meshgrid(x0+(np.arange(a,e)+.5)*c-x,z0+(np.arange(b,f_)+.5)*c-z));sh[b:f_,a:e]*=(1+k*np.exp(-(np.where(rr<r_,(rr-r_)*.7,rr-r_)/w_)**2)).astype(np.float32)
        cau=np.empty((n,n,2),np.float32);K_.net(_P(h),n,S/n,.25*s.netk,0,0,None,0,_P(cau));cau[...,1]=sh
        C.slopes(_P(h),n,S/n,s.gp,8)
        q=dict(G=s.G,patch=(x0,z0,S,n),near=dict(h=h,cau=cau,floor=s.floor,fn=s.fn,peak=s.peak,deep=s.depth,caus=s.caus,glint=s.glint,light=s.light),r0=s.clear,floor=s.salt,amp=.0008,famb=(.0062,.0052,.0150));q['bodies']=[b for l in out['bodies'] for b in l]
        if out['beads']:q['beads']=A32(np.concatenate(out['beads']))
        if out['parts']:q['parts']=np.concatenate(out['parts'])
        return q
def _order(q):
    """points of an outline, one after the other round its middle"""
    m=q.mean(0);return q[np.argsort(np.arctan2(q[:,1]-m[1],q[:,0]-m[0]))]
def outline(V,I=None,y=0.,step=.0006):
    """where a body cuts the surface: for contacts.  V body rows (n,14) or places, I triangles"""
    if isinstance(V,dict):V,I=V['V'],V['I']
    I=np.asarray(I).reshape(-1,3);X=np.asarray(V)[:,:3].astype(float);d=X[:,1]-y;t=d[I]>0;k=np.nonzero(t.any(1)&~t.all(1))[0];o=[]
    for a,b in((0,1),(1,2),(2,0)):
        i,j=I[k,a],I[k,b];m=(d[i]>0)!=(d[j]>0);u=(d[i]/(d[i]-d[j]+1e-12));p_=X[i]+(X[j]-X[i])*u[:,None];o.append(np.where(m[:,None],p_,np.nan))
    P_=np.stack(o,1)[:,:,[0,2]];e=np.sort(np.isnan(P_[...,0]),1);L=[]
    for q in P_:
        z=q[~np.isnan(q[:,0])]
        if len(z)==2:m=max(2,int(np.linalg.norm(z[1]-z[0])/step)+1);L.append(z[0]+(z[1]-z[0])*np.linspace(0,1,m)[:,None])
    return np.concatenate(L) if L else np.zeros((0,2))
def meniscus(what,climb=.0026,**k):
    """what stands in the water: a body (or V,I), or a wheel (x,z,yaw,width,length).  climb: how high the water goes up its side"""
    if isinstance(what,tuple) and len(what)==5:
        x,z,yaw,w,l=what;a=np.linspace(0,TAU,900,endpoint=False);e=.30;q=np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**e*l/2,np.sign(np.sin(a))*np.abs(np.sin(a))**e*w/2],1);c,s=math.cos(yaw),math.sin(yaw);q=q@np.array([[c,s],[-s,c]])+[x,z]
    else:q=outline(what,**k)
    return np.concatenate([q,np.full((len(q),1),climb)],1)
# ------------------------------------------------ drops in the air
def beads(P_,r,stretch=1.,axis=None,wob=0.,ph=0.,there=1.):
    n=len(P_);o=np.zeros((n,11),np.float32);o[:,:3]=P_;ax=np.tile([0,1.,0],(n,1)) if axis is None else np.asarray(axis,float);o[:,3:6]=ax/(np.linalg.norm(ax,axis=1,keepdims=True)+1e-12);o[:,6]=r;o[:,7]=stretch;o[:,8]=wob;o[:,9]=ph;o[:,10]=there;return o
def hanging(T,at=(0,.4,0),box=(1.2,.8,1.2),n=70,least=.0025,most=.024,seed=4,slow=.04,wind=(0,0,0),hero=(),round_=1.):
    """drops that hang in the air while time stands nearly still.  hero: rows (x,y,z,radius) set by hand.  slow: how fast time runs (they tremble with it).  gives a dict for Pool.at, or take ['beads']"""
    g=np.random.default_rng(seed);P_=np.asarray(at)+(g.random((n,3))-.5)*box;r=least+(most-least)*g.random(n)**5
    if len(hero):h=np.asarray(hero,float);P_=np.concatenate([h[:,:3],P_]);r=np.concatenate([h[:,3],r]);n=len(r)
    v=g.normal(size=(n,3))*[.5,.35,.5]+np.asarray(wind);u=T*slow;w=TAU*np.minimum(.35/np.sqrt(np.maximum(r,.002)**3*7e3),24.);ph=g.uniform(0,TAU,n);am=np.clip(.05+.9*r,0,.075)*g.uniform(.5,1.,n);P_=P_+v*u+np.array([0,-.5,0])*G_*0*u*u;ax=g.normal(size=(n,3))+[0,1.5,0]
    q=g.uniform(-1,1,n);q=np.sign(q)*np.abs(q)**.7*np.clip(.035+9*r,0,.15);d=g.random(n)                                              # no drop is a ball: the larger, the further from round, long or flat, and a little dented
    return dict(beads=beads(P_,r,(1+q)*(1+am*np.sin(w*u*2.2+ph)),ax,np.clip(4.5*(r-.0015),0,.055)*(.3+.7*d)*round_,ph+w*u*1.4))
def lenses(parts,eye,least=.0022,keep=.45):
    """rows of kit.spray(): those that look big enough become true drops, the rest stay dots of light.  gives (beads,parts)"""
    p_=np.asarray(parts,float);d=np.linalg.norm(p_[:,:3]-np.asarray(eye),axis=1);k=(p_[:,6]/np.maximum(d,.05)>least)&(p_[:,9]>p_[:,7]*.9)
    g=p_[k].copy();f=np.random.default_rng(5).random(len(p_))[k]<keep;g=g[f];g[:,6]*=.30                # a glint stays on many of them
    return beads(p_[k,:3],p_[k,6]*.9,1.03,p_[k,:3]-p_[k,3:6]+[0,1e-6,0],there=np.clip(p_[k,10]*1.25,0,1)),np.concatenate([p_[~k],g])
def step(T,t0,x,z,size=.09,strong=1.,seed=0):
    """somebody puts a foot down (or a hoof, or a wheel meets the water): rings, and a few drops.  size: half the length of the foot"""
    g=np.random.default_rng(seed+int(t0*97)%1000);ev=[(t0,x,z,size*.55,.0060*strong),(t0+.06,x,z+size*.35,size*.32,.0040*strong),(t0+.10,x,z-size*.4,size*.30,-.0022*strong)];n=int(26*strong);a=g.uniform(0,TAU,n);sp_=(.25+.75*g.random(n))*strong;vh=.35+.75*g.random(n);vy=(.45+.95*g.random(n)**1.5)*sp_**.5;r=.0006+.0022*g.random(n)**3;u=T-t0;P0=np.stack([x+np.cos(a)*size*.55,0*a,z+np.sin(a)*size],1);V0=np.stack([np.cos(a)*vh*sp_,vy,np.sin(a)*vh*sp_],1);tl=2*vy/G_
    for i in range(n):
        if r[i]>.0012:ev.append((t0+tl[i],P0[i,0]+V0[i,0]*tl[i],P0[i,2]+V0[i,2]*tl[i],max(r[i]*2.4,.005),r[i]*.55))
    k=(u>0)&(u<tl);p_=P0+V0*u-np.array([0,.5*G_,0])*u*u;return dict(events=ev,beads=beads(p_[k],r[k],1.06,(V0-np.array([0,G_,0])*u)[k]) if k.any() else None)
# ------------------------------------------------ a drop falls into it: hollow, crown, jet, last drop.  written for a drop of 14 mm, then scaled as weight wants it
REF=.014
def _crown(t,seed):
    """sheet table and threads of the crown at time t (of a 14 mm drop).  what is thrown first flies fastest outward: the wall opens like a flower.  the edge is torn unevenly; few threads, no two alike, bent outward, each loses its drops at its own time"""
    g=np.random.default_rng(seed);nf=int(g.integers(9,12));th=(np.arange(nf)+g.uniform(-.42,.42,nf))/nf*TAU;NT=768;M=56;a=np.arange(NT)/NT*TAU;ph=g.uniform(0,TAU,16);D=g.random((nf,12));amp=.34+.66*D[:,0]
    dist=lambda c:np.abs((a-c+math.pi)%TAU-math.pi);slow_=1+.075*np.sin(a+ph[0])+.045*np.sin(2*a+ph[1])+.030*np.sin(3*a+ph[2])+.014*np.sin(5*a+ph[3])
    cusp=np.max([am*np.exp(-(dist(c)/(.10+.10*w))**1.35) for c,am,w in zip(th,amp,D[:,1])],0);rag=.34*np.sin(2*a+ph[4])+.30*np.sin(3*a+ph[5])+.26*np.sin(5*a+ph[6])+.22*np.sin(8*a+ph[7])+.13*np.sin(13*a+ph[8])
    nt_=int(g.integers(3,5));tc=[th[k]+(th[(k+1)%nf]-th[k]+(TAU if k==nf-1 else 0))*(.35+.3*f) for k,f in zip(g.permutation(nf)[:nt_],g.random(nt_))];tear=np.max([dp*np.exp(-(dist(c)/w)**2) for c,dp,w in zip(tc,.55+.45*g.random(nt_),.10+.10*g.random(nt_))],0)
    rb=lambda q:.0085+.0345*(1-np.exp(-q/.032));uy=lambda q:1.42*np.exp(-q/.052);ur=lambda q:.50*np.exp(-q/.020)+.33*np.exp(-q/.070)+.045
    te=min(t,.088);t0=.0012+.0225*(1-np.exp(-(max(t,0)/.15)**1.35))*(1-.62*cusp)*(1+.42*rag*float(ss(.012,.07,t)))+tear*(.040*float(ss(.030,.100,t)));t0=np.minimum(t0,te*.90);t0=t0+(te*.93-t0)*float(ss(.080,.225,t))                                    # when it falls, the whole edge draws back into the foot: no piece of wall is left standing
    j=np.linspace(0,1,M)**1.35;q=t0[:,None]+(te-t0[:,None])*j;tau=t-q;m=slow_[:,None]*(1+.012*(cusp-.4)[:,None]*np.exp(-j*5));R_=rb(q)+ur(q)*(1+.8*(m-1))*tau;Y=uy(q)*m*tau-.5*G_*tau**2;s=np.concatenate([np.zeros((NT,1)),np.cumsum(np.hypot(np.diff(R_,axis=1),np.diff(Y,axis=1)),1)],1)
    fold=.0011*np.sin(7*a+ph[9])[:,None]*np.sin(s*95+ph[10]-t*9)*np.clip(Y/.03,0,1);R_=R_+fold                                                    # the wall is not a turned glass: soft folds run through it
    rim=(.00072+.00060*float(ss(0,.10,t)))*(1+.22*np.sin(4*a+ph[11])+.16*np.sin(9*a+ph[12]));th_=.00044+.00044*np.exp(-np.maximum(Y,0)/.007)+.00007*np.sin(a*9+ph[13])[:,None]*np.sin(s*300-t*40);th_=th_*np.clip(t/.012,.3,1);Y=np.maximum(Y,-.0095);sh=np.stack([R_,Y,th_],1)
    rm=np.stack([R_[:,0]*np.cos(a),Y[:,0],R_[:,0]*np.sin(a)],1);rr_=(rim*(1+.30*cusp)*(.72+.28/(1+(np.gradient(Y[:,0])/(.0055*TAU/NT*8))**2)))[:,None];co=[np.concatenate([rm,np.roll(rm,-1,0),rr_,np.roll(rr_,-1,0)],1)];gi=[np.full(NT,700)];N_=60
    for i in range(nf):                                                                             # the dice of every thread are thrown once, whatever the time: else drops would come and go
        k=int(round(th[i]/TAU*NT))%NT;base=np.array([R_[k,0],Y[k,0]]);d_=D[i];e=.035+.21*amp[i]*d_[2];tb=.0012;ta=t-tb
        if ta<=0:continue
        out=.85+.5*d_[3];tip=np.array([rb(tb)+ur(tb)*.80*(1+e*1.5)*out**.5*ta,uy(tb)*slow_[k]*(1+e)*ta-.5*G_*ta*ta]);tip[0]=max(tip[0],base[0]+.10*(tip[1]-base[1]));yaw=(-.16+.32*d_[4])*ta/.1;gr=float(ss(.006,.035,t));L=np.linalg.norm(tip-base)*gr;qv=np.linspace(0,1,N_);rl=(.00066+.00062*d_[5]*amp[i]+.00020)*(1.12-.22*float(ss(.04,.16,t)));rt=rl*(1.35+.55*d_[6])+.0003;qe=L*qv
        thin=1.15-.50*qv;lig=rl*thin*(1+.55*np.exp(-qe/.0060));wv=.17*float(ss(.035,.09,t));lig=lig*(1+wv*np.sin(TAU*qe/(rl*(8+4*d_[7]))+6*d_[8])*ss(0,.3,qv));ball=lambda qc,rr:np.sqrt(np.maximum(rr**2-((qv-qc)*L)**2,0));smx=lambda x,y,w=.0004:.5*(x+y+np.sqrt((x-y)**2+w*w))-.5*w
        # first the drop at the tip comes loose, later what is left of the thread breaks up
        t1=.040+.075*d_[9];t2=max(t1+.035,.095+.060*d_[10]);qk=.62+.16*d_[11];a1=float(ss(t1-.022,t1+.014,t));b=float(ss(t2-.045,min(t2+.012,.168),t));l1=smx(np.where(qv*L<L-rt*.6,lig,0),ball(1-min(rt*.6/max(L,1e-6),.5),rt));l2=np.maximum(smx(np.where(qv<qk,lig,0)*np.sqrt(np.clip((qk-qv)/.05,0,1)),ball(qk,rl*1.18)),ball(1.,rt*1.05));bs=[(1.,rt*1.05),(qk*.96,rl*1.45),(qk*.52,rl*(1.2+.3*d_[7]))];bl=np.sqrt(np.maximum((rl*1.2)**2-qe**2,0))
        for qc,rr in bs:bl=np.maximum(bl,ball(qc,rr))
        rad=(l1*(1-a1)+l2*a1)*(1-b)+bl*b;c,s_=math.cos(th[i]),math.sin(th[i]);bend=.30+.35*d_[2]
        def place(w):p2=base[0]+(tip[0]-base[0])*w*(1-bend+bend*w)*gr;y2=base[1]+(tip[1]-base[1])*w*(1+.5*bend*(1-w))*gr;d=yaw*w*w*.06;return np.stack([c*p2-s_*d,y2+0*w,s_*p2+c*d],-1)
        if b<1:
            X=place(qv);o=rad>.00017;u=o[1:]&o[:-1];co.append(np.concatenate([X[:-1],X[1:],rad[:-1,None],rad[1:,None]],1)[u]);gi.append(np.full(u.sum(),i))
        if b>.02 or a1>.02:
            for n_,(qc,rr) in enumerate(bs+[(0.,rl*1.2)]):
                k_=max(b,a1) if n_==0 else b
                x=place(np.array([qc]))[0];rr=max(rr*min(k_,1),1e-5);co.append([[*x,*(x+[0,1e-5,0]),rr,rr]]);gi.append([i])
    return sh,(np.concatenate(co),np.concatenate(gi)),nf
_LD={}
def _lands(seed):
    """where and when the drops of the crown come down: (t,x,z,radius)"""
    if seed not in _LD:
        o={};was={}
        for t in np.arange(.17,.46,.003):
            _,(q,i),nf=_crown(t,seed)
            for k in range(nf):
                for m,c in enumerate(q[i==k]):
                    w=was.get((k,m))
                    if w is not None and w[1]>0>=c[1]:o[(k,m)]=(t,c[0],c[2],c[6])
                    was[(k,m)]=c
        _LD[seed]=list(o.values())
    return _LD[seed]
TJ=.165;VJ=1.72
def _jet(t,seed):
    """the column that comes back up: one curve from the water to its round end.  its first drop leaves early, a small one is left between them"""
    u=t-TJ
    if u<=0:return np.zeros((0,8)),None
    g=np.random.default_rng(seed+9);la=g.normal(size=2)*.022;q=np.linspace(0,1,260);y=q*VJ*u-.5*G_*u*u;S=VJ*u;top=S-.5*G_*u*u;f0=float(ss(0,.05,u));smx=lambda x,z,w:.5*(x+z+np.sqrt((x-z)**2+w*w))-.5*w;ball=lambda qc,rr:np.sqrt(np.maximum(rr**2-((q-qc)*S)**2,0))
    col=.0021+.0014*math.exp(-u/.08)+.0021*np.exp(-np.maximum(y,0)/.020)+.0011*(1-q);col=col*(1+.055*np.sin(y*150-u*9+1)*float(ss(.06,.18,u))*ss(.15,.45,q))*f0**.5;rt=.0050*(.55+.45*f0)
    qe=1-rt*.8/max(S,.004);one=smx(np.where(q<max(qe,0),col,0.),ball(max(qe,0),rt),.0022);qk=.80;two=smx(np.where(q<qk,col*(.72+.28*ss(qk,qk-.35,q)),0.),ball(qk,.0036),.0024);two=np.maximum(two,ball(1.,.0052));two=np.maximum(two,ball(.905,.0014))
    bt=float(ss(.070,.150,u));rad=one*(1-bt)+two*bt;X=np.stack([la[0]*q*u,y,la[1]*q*u],1);o=(rad>.0002);k=o[1:]&o[:-1];return np.concatenate([X[:-1],X[1:],rad[:-1,None],rad[1:,None]],1)[k],top
def _foot(t,r):
    """the low hill the column stands on"""
    u=t-TJ
    if u<=0:return 0*r
    return .0052*float(ss(0,.06,u))*float(ss(.44,.22,u))*np.exp(-(r/.017)**2)
def _hollow(t,r):
    """height of the water round the middle"""
    rb=.0085+.0345*(1-math.exp(-max(t,0)/.032));up=float(ss(.085,.20,t));R_=rb*(1-.62*up);dc=.0150*(1-math.exp(-max(t,0)/.010))*(1-float(ss(.10,.225,t)));e=R_*.42+.004;h=-dc*(1-ss(R_-e,R_+.002,r))*(1-.10*np.cos(np.minimum(r/R_,1)*math.pi));h=h+.0042*float(ss(0,.03,t))*(1-float(ss(.08,.22,t)))*np.exp(-((r-rb-.0035)/.0058)**2);return h+.0035*float(ss(.12,.2,t)*ss(.52,.30,t))*np.exp(-(r/.024)**2)
_KEEP={}
def drop_impact(T,t0,x=0.,z=0.,size=.014,seed=3,cell=.00048,slow=1.,depth=.02,speed=2.3):
    """a drop of `size` metres falls on (x,z) at second t0.  slow: how fast time runs for it (1 real, .1 ten times slower).   real time for 14 mm: crown tallest .12 s, jet from .17 s, its drop comes loose .33 s, all over .6 s, rings go on
       gives bodies (clear water), beads, events (rings) and bumps for Pool.at"""
    s=size/REF;t=(T-t0)*slow/math.sqrt(s);o=dict(bodies=[],beads=None,events=[],bumps=[],glow=[]);tt=lambda q:t0+q*math.sqrt(s)/slow;g=np.random.default_rng(seed+77);B=[]
    if t<=-.0035:
        y=.007-speed*t-.5*G_*t*t
        if t>-.24:w=t*95;B.append(beads([[x,y*s,z]],.007*s,1+.045*math.sin(w),[[.12,1,.05]],0,0))
    if t>=-.02 and t<1.6:                                                                          # small quick drops thrown out at the first touch
        n=34;a=g.uniform(0,TAU,n);el=np.radians(g.uniform(22,62,n));v=g.uniform(.7,1.9,n);tp=g.random(n)*.012;r=(.00035+.0010*g.random(n)**2.2);u=t-tp;V0=np.stack([np.cos(a)*np.cos(el)*v,np.sin(el)*v,np.sin(a)*np.cos(el)*v],1);P0=np.stack([np.cos(a)*.010,0*a,np.sin(a)*.010],1);tl=2*V0[:,1]/G_;k=(u>0)&(u<tl);p_=P0+V0*u[:,None]-np.outer(.5*G_*u*u,[0,1,0])
        if k.any():B.append(beads(p_[k]*s+[x,0,z],r[k]*s,1.05,(V0-np.outer(G_*u,[0,1,0]))[k]))
        for i in np.nonzero(r>.0007)[0]:q=P0[i]+V0[i]*tl[i];o['events'].append((tt(tp[i]+tl[i]),x+q[0]*s,z+q[2]*s,.0055*s,r[i]*.38*s,slow))
    ev=[(0.,.017,.0050),(.150,.022,.0052),(.52,.012,-.0048),(.60,.009,.0030)]
    o['events']+=[(tt(a),x,z,b*s,c*s,slow) for a,b,c in ev]
    if t>.15:o['events']+=[(tt(a),x+b*s,z+c*s,.0065*s,min(r_*.55,.0012)*s,slow) for a,b,c,r_ in _lands(seed)]
    if -.0035<t<.62:
        key=(round(t,6),seed,cell,round(size,5));c=_KEEP.get(key)
        if c is None:
            r=np.arange(260)*DR;hr=_hollow(t,r)
            co=[];gi=[];sh=np.zeros((0,3,1),np.float32);n0=0
            if t<.012:y=.007-speed*t;co.append([[0,y,0,0,y-1e-5,0,.007,.007]]);gi.append([900])
            if .0016<t<.46:
                sh,(q,i),nf=_crown(t,seed)
                if sh[:,1].max()<-.0080:sh=np.zeros((0,3,1))
                co.append(q);gi.append(i)
            q,top=_jet(t,seed);hr=hr+_foot(t,r)
            if len(q):co.append(q);gi.append(np.full(len(q),800))
            if not co:co=[np.zeros((0,8))];gi=[np.zeros(0)]
            co=np.concatenate(co);gi=np.concatenate(gi).astype(np.int32);k=np.maximum(co[:,1],co[:,4])+np.maximum(co[:,6],co[:,7])>-.0075;co,gi=A32(co[k]),np.ascontiguousarray(gi[k])
            ev_=[(t-a,b,c_) for a,b,c_ in ev if t>a]
            for u,b,c_ in ev_:hr=hr+ringtab(u,b,depth)[:260]*c_*math.exp(-u*.5)
            hr=A32(hr);V=None
            if len(co) or len(sh):
                kw=.0085+.0095*float(ss(.10,.21,t));sh=A32(sh);X=[co[:,[0,2]],co[:,[3,5]]];rm=max(np.abs(np.concatenate(X)).max() if len(co) else 0,sh[:,0].max() if len(sh) else 0)+.012;ym=max(co[:,[1,4]].max() if len(co) else 0,sh[:,1].max() if len(sh) else 0)+.012;lo=A32([-rm,-.021,-rm]);hi=A32([rm,ym,rm]);bx=A32([sh[:,0].min(),sh[:,0].max(),sh[:,1].min(),sh[:,1].max()]) if len(sh) else A32([0,0,0,0]);mv=900000
                while True:
                    V=np.empty((mv,14),np.float32);I=np.empty(mv*7,np.uint32);ni=ct.c_int(0);n=K_.sculpt(_P(sh),len(sh),sh.shape[2],_P(bx),_P(co),_P(gi),len(co),_P(hr),len(hr),DR,.0011,kw,1.,_P(lo),_P(hi),cell,.22*kw,.98*kw,_P(V),mv,_P(I),len(I),ct.byref(ni))
                    if n>=0:break
                    mv*=2
                V=V[:n].copy();I=I[:ni.value].copy()
            c=(V,I if V is not None else None,hr);_KEEP.clear();_KEEP[key]=c
        V,I,hr=c
        if V is not None and len(I):W_=V.copy();W_[:,:3]=V[:,:3]*s+np.array([x,0,z],np.float32);o['bodies'].append(bodies.clear(W_,I,most=14))
        full=ss(.13,.105,np.arange(260)*DR);full_=(_hollow(t,np.arange(260)*DR)*full).astype(np.float32)
        o['bumps'].append((x,z,.125*s,np.interp(np.arange(int(260*s)+2)*DR/s,np.arange(260)*DR,full_).astype(np.float32)*s))
    # the round foot of crown and column gathers the light of the lanterns on the salt under it
    kc=float(ss(.02,.06,t)*ss(.22,.13,t));kj=float(ss(TJ,TJ+.07,t)*ss(TJ+.36,TJ+.20,t))
    if kc>0:o['glow'].append((x,z,.041*s,.016*s,2.3*kc))
    if kj>0:o['glow'].append((x,z,0.,.021*s,2.5*kj))
    o['beads']=np.concatenate(B) if B else None;return o
