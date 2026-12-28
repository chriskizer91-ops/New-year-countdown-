"""Umbrella: a jellyfish as wide as a village square, a rose window of light.      from guests import umbrella"""
from guests_tools import *
import cv2
def ramp(cs,n):
    """n colours that run through the given ones"""
    cs=np.asarray(cs,float);x=np.linspace(0,len(cs)-1,n);return np.stack([np.interp(x,np.arange(len(cs)),cs[:,k]) for k in range(3)],1)
UMB=[(1.,.30,.44),(1.,.55,.24),(1.,.34,.62),(.58,.36,1.),(.22,.46,1.),(.14,.86,1.)];NA=46
def bell(a,th,T,beat,K,oc):
    """the shape: a 0 at the crown, 1 at the hem.  beat(T) 0..1: how far it has pulled itself together, and the pull runs from the crown to the hem.  oc 0: a bud with pleats, 1 open"""
    pu=beat(T-.35*a);ph=a*math.pi*.5*1.10;rr=np.sin(ph)*(1-.17*pu*a**1.5);yy=.62*np.cos(ph)*(1+.10*pu);sc=.5+.5*np.cos(th*K);edge=ss(.90,1.0,a);yy=yy-.055*edge*sc-.03*edge*np.sin(T*1.3+th*3);rr=rr*(1+.012*np.cos(th*K)*ss(.3,1,a))*(1+.03*np.sin(th*2+T*.6)*a)
    c=1-oc
    if c>0:rr=rr*(1-c*(.50+.34*ss(.25,1.,a)))*(1+c*.30*np.cos(th*K)*ss(.08,.6,a));yy=yy*(1+.30*c)-c*.34*a**1.6;th=th+c*.55*a
    return np.stack([rr*np.sin(th),yy,rr*np.cos(th)],-1)
def window(K):
    """the pattern, made once: lines, the inside of the petals, which petal, and the cloth where there is something to see"""
    if ('umb',K) in MEM:return MEM['umb',K]
    n,m=480,1536;a=(np.linspace(.004,.996,n)[:,None]*np.ones((1,m)));th=np.linspace(0,TAU,m+1)[:-1][None]*np.ones((n,1));f=frac(th*K/TAU)-.5;f2=frac(th*K/TAU+.5)-.5;w=lambda d,k:np.exp(-(d/k)**2);S_=np.sin(a*1.6)+.02;arc=TAU/K*S_
    def leaf(f,b,l,k,p=.5):q=np.clip(np.sin((a-b)/l*math.pi),0,1)**p*((a>b)&(a<b+l));return np.abs(f)*arc-k*arc*q-9.*(q<=0)
    L=[(leaf(f,.08,.36,.40),.0050,1.),(leaf(f2,.30,.40,.36),.0055,1.),(leaf(f,.56,.38,.42,.6),.0058,1.),(leaf(f2,.36,.27,.22),.0040,.6),(leaf(f,.63,.25,.26,.6),.0040,.6)];li=sum(k*w(d*(d>-5)+9*(d<=-5),r) for d,r,k in L)
    ring_=sum(k*w(a-x,.0035) for x,k in((.075,1.),(.455,.7),(.71,.9),(.905,.7)));dots=0.
    for x,cn,rr in((.115,K,.008),(.265,K,.013),(.5,K*2,.010),(.505,K*4,.005),(.75,K*2,.011),(.80,K*4,.006),(.935,K*6,.0065)):dp=(frac(th*cn/TAU+(.5 if cn>K else 0.))-.5)*TAU/cn*math.sin(x*1.6);dots=dots+np.exp(-(((a-x)**2+dp**2)/rr**2)**2)*1.5
    vein=.35*w(f*arc,.0022)*ss(.10,.14,a)+.35*w(f2*arc,.0022)*ss(.44,.50,a)+.22*w((frac(th*K*4/TAU)-.5)*TAU/K/4*S_,.0018)*ss(.70,.76,a)
    f8=frac(th*(K/2)/TAU)-.5;q8=np.sin(np.clip((a-.012)/.056,0,1)*math.pi);rose=.9*w(np.abs(f8)*TAU/(K/2)*S_-.36*TAU/(K/2)*S_*q8,.0030)*(q8>0)+1.4*np.exp(-(a/.013)**4)+.30*(1-ss(.06,.075,a))           # the crown is closed: eight small petals and a drop of light
    ins=lambda d,s:ss(0,s,-d)*(d>-5);d1,d2,d3=L[0][0],L[1][0],L[2][0];fill=np.maximum(np.maximum(ins(d1,.02)*(.35+.65*ss(.42,.1,a)),ins(d3,.03)*(.45+.55*ss(.60,.90,a))),ins(d2,.02)*.55)
    pet=np.floor(th*K/TAU).astype(int)%K;pet2=np.floor(th*K/TAU+.5).astype(int)%K;own=np.where((d2<.004)&(d2>-5)&~((d1<0)&(d1>-5))&~((d3<0)&(d3>-5)),pet2,pet);e=np.clip(li+ring_+dots+vein+rose,0,1.8);I=net(n,m,False,True);show=(e+fill*.0).reshape(-1)[I].max(1)>.02
    mi=np.clip((a*.92+.04*np.sin(th*K))*NA,0,NA-1).astype(int);J=[I[(own.reshape(-1)[I[:,0]]==p)&((e+fill).reshape(-1)[I].max(1)>.02)] for p in range(K)];MEM['umb',K]=o=dict(n=n,m=m,a=a[:,0],e=e.astype(np.float32),fill=fill.astype(np.float32),I=I[show],J=J,mi=mi);return o
def petal_light(T,lit,K,hold=.9):
    """how bright each petal is and in which colour.  rows (second, petal, colour, strength, stays)"""
    v=np.zeros(K);c=np.ones((K,3))*.5
    for r in sorted(lit,key=lambda r:r[0]):
        t,p,rgb,s=r[:4];u=T-t
        if u<-.07:break
        up=float(sm((u+.07)/.12));k=up*s*((1+.22*math.exp(-max(u,0)/.40)) if len(r)>4 and r[4] else math.exp(-max(u,0)/hold)*(1+.25*math.exp(-max(u,0)/.2)));p=int(p)%K
        if rgb is not None:b=k/(k+v[p]+1e-6);c[p]=mix(c[p],np.asarray(rgb,float),b)
        v[p]=max(v[p],k)+.35*min(v[p],k)
    return np.clip(v,0,1.7),c
def umbrella(T,at=(0,46,-30),R=34.,beats=None,open_=1.,lit=(),light=None,bright=1.,threads=56,tilt=(.0,.0),K=16,water=0.,seed=2,rain=1.,eye=(0,2.,16),hem=1.,veils=1.,cloth=1.):
    """a jellyfish as wide as the sky.   beats: seconds at which it closes a little (swells for .8 s, lands on the beat).   light: seconds at which a ring of light runs from the crown to the hem and down the threads (one second to the hem)
       lit: one light for each tone, rows (second, petal 0..15, colour, strength 0..1, True if it stays), as word.petals() gives them.   open_: 0 a closed bud with pleats, 1 open.   bright, hem, veils, cloth, rain: how bright all of it, the edge, the veils, the glass between the lines, the threads.
       eye: where the camera is (so that the far wall shows softly through the near one).   water: where the threads end"""
    at=np.asarray(at,float);beats=[1.+4*j for j in range(-1,30)] if beats is None else beats;light=[2.*j for j in range(-3,60)] if light is None else light;D=[];oc=float(np.clip(open_,0,1));eye=np.asarray(eye,float)
    def hb(x):
        o=0.
        for b in beats:u=x-b;p=np.maximum(u,0)/.72;o=o+(1+p)*np.exp(-p)*sm(1+u/.85)
        return o
    c1,s1=math.cos(tilt[0]),math.sin(tilt[0]);c2,s2=math.cos(tilt[1]),math.sin(tilt[1]);t0=T*.03;Q=np.array([[c2,-s2,0],[s2*c1,c2*c1,-s1],[s2*s1,c2*s1,c1]])@np.array([[math.cos(t0),0,math.sin(t0)],[0,1,0],[-math.sin(t0),0,math.cos(t0)]]);W=lambda X:X@Q.T*R+at
    near_=[b for b in light if -.6<T-b<9.];run=lambda s_:sum((np.exp(-((s_-(T-b))/.10)**2)*math.exp(-max(T-b,0)/2.2) for b in near_),0.*s_);shape=lambda a,th:bell(a,th,T,hb,K,oc);w=lambda d,k:np.exp(-(d/k)**2)
    P=window(K);n,m,a1=P['n'],P['m'],P['a'];cols=ramp(UMB,NA);v,c=petal_light(T,lit,K)
    # one shape for everything, reckoned coarsely and drawn out smoothly
    q,h=121,385;ac=np.linspace(a1[0],a1[-1],q)[:,None]*np.ones((1,h+8));tc=(np.arange(-4,h+4)*TAU/(h-1))[None]*np.ones((q,1));X=W(shape(ac,tc));N=nor(X,out=at-A3(0,.3*R,0));mx,my=np.meshgrid((np.arange(m)*(h-1)/m+4).astype(np.float32),np.linspace(0,q-1,n,dtype=np.float32));up=lambda Z,mx=mx,my=my:cv2.remap(Z.astype(np.float32),mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    G=up(X);H=unit(up(N));far=((eye-G)*H).sum(-1);far=far.reshape(-1)<0
    # the glass between the lines: only a breath, brighter towards the edge
    n2,m2=110,512;gx,gy=np.meshgrid((np.arange(m2)*(h-1)/m2+4).astype(np.float32),np.linspace(0,q-1,n2,dtype=np.float32));X2=up(X,gx,gy);N2=unit(up(N,gx,gy));a2=np.linspace(a1[0],a1[-1],n2)[:,None]*np.ones((1,m2));th2=np.linspace(0,TAU,m2+1)[:-1][None];d=eye-X2;d/=np.linalg.norm(d,axis=-1,keepdims=True);fr=np.clip(1-np.abs((d*N2).sum(-1)),0,1)**2.2;rn2=run(a2);gl=(.10*a2**2+.05+.85*fr+.35*rn2)*cloth
    f2=((d*N2).sum(-1)<0).reshape(-1);I2=net(n2,m2,False,True);k2=f2[I2].sum(1)>1;gm=[B.mat(.5,.0,0,0,0,0,light=(.20,.28,.72))]
    vg=vt(X2,N2,(.01,.01,.03),0,1.,0,0,gl)
    lm=[B.mat(.5,0.,0,0,0,0,light=tuple(c_)) for c_ in cols];rn=run(a1[:,None]);e=P['e']*(.42+1.7*rn+.10*hb(T))*(1+.25*ss(.55,1,a1)[:,None]);vp=vt(G,H,(.004,.004,.010),P['mi'],1.,0,0,e);far3=far[P['I']].sum(1)>1
    lp=[B.mat(.5,0.,0,0,0,0,light=tuple(c_)) for c_ in c];on=[p for p in range(K) if v[p]>.004];ep=P['e']*.62+P['fill']*(.40+.35*np.exp(-((a1-.86)/.10)**2)[:,None]);Jp=np.concatenate([P['J'][p] for p in on]) if on else None
    if on:
        pl=np.zeros((n,m),np.float32);idx=np.zeros((n,m),int);jj=[np.unique(P['J'][p]) for p in on]
        for p,j in zip(on,jj):pl.reshape(-1)[j]=v[p];idx.reshape(-1)[j]=p
        first=np.concatenate([np.full(len(P['J'][p]),p) for p in on]);vl=vt(G,H,(.004,.004,.008),idx,1.,0,0,ep*pl);farp=far[Jp].sum(1)>1
        def tri(mask):
            """petals share their edge points, so every petal brings its own"""
            o=[];b=0;Is=[]
            for p in on:
                j=P['J'][p][mask[first==p]]
                if len(j):u_,iv=np.unique(j,return_inverse=True);V=vl[u_].copy();V[:,9]=p;V[:,13]=(ep.reshape(-1)[u_]*v[p]);o.append(V);Is.append(iv.reshape(-1,3)+b);b+=len(u_)
            return (np.concatenate(o),np.concatenate(Is)) if o else None
    F=.10
    def wall(isfar,k):
        s=k2 if isfar else ~k2;s3=far3 if isfar else ~far3
        if s.any():D.append(B.body(vg,I2[s],gm,ss=2,bl=0.,amb=0.,fade=F,glow=bright*k*1.05))
        if s3.any():D.append(B.body(vp,P['I'][s3],lm,ss=3,bl=0.,amb=0.,fade=F,glow=bright*k*4.2))
        if on:
            t=tri(farp if isfar else ~farp)
            if t:D.append(B.body(*t,lp,ss=3,bl=0.,amb=0.,fade=F,glow=k*4.6))
    wall(True,1.)
    # five veils from the middle: they begin behind the crown, as light
    if veils>0:
        nv,mv=220,80;Vl=[]
        for j in range(5):
            an=TAU*j/5+.3;u=np.linspace(0,1,nv)[:,None];z=np.linspace(-1,1,mv)[None];dn=.52-u*.97;wd=(.17*np.sin(np.minimum(u*3.2,1.571))*(1-u*.55)*(1-ss(.55,1.,u)*.97))*z;ruf=.045*np.abs(z)**1.5*np.sin(u*27+j*2+2*np.sin(u*5)+T*.8)*(1-.3*u)*ss(.02,.30,u);sw=.05*np.sin(u*5-T*.9+j)*u;tw=an+1.5*u+.25*math.sin(T*.4+j);cv,sv=np.cos(tw),np.sin(tw);rad=.085+.07*u+sw
            Xv=np.stack([rad*math.sin(an)+wd*cv+ruf*sv,dn+.02*np.cos(u*40+z*2)*np.abs(z)-hb(T-.5)*.05*u,rad*math.cos(an)+wd*sv-ruf*cv],-1);Xv=W(Xv*A3(mix(.35,1,oc),1,mix(.35,1,oc)));Nv=nor(Xv);dv=eye-Xv;fv=1-np.abs((unit(dv)*Nv).sum(-1));ev=(1.1*np.exp(-((np.abs(z)-.965)/.035)**2)+.20*w((frac(np.abs(z)*5-u*9)-.5),.12)+.055+.26*fv**2)*(.35+1.6*run(u*1.1+.05))*ss(.03,.26,u)*(1-ss(.97,1.,u)*.5);mv_=np.clip((.08+.55*u)*NA*np.ones_like(z),0,NA-1).astype(int);Vl.append((vt(Xv,Nv,(.01,.008,.02),mv_,1.,0,0,ev),net(nv,mv)))
        for V,I in Vl:D.append(B.body(V,I,lm,ss=3,bl=0.,amb=0.,fade=F,glow=bright*veils*2.6))
    wall(False,.42)
    # the edge: one closed line, and small lamps on it
    mh=768;thh=np.linspace(0,TAU,mh+1)[:-1];C=W(shape(np.full(mh,.998),thh));tg=unit(np.roll(C,-1,0)-np.roll(C,1,0));n1=unit(np.cross(tg,A3(0,1,0)));n2_=np.cross(tg,n1);pp=np.linspace(0,TAU,9)[:-1];rr=R*.0042*(1+.9*np.exp(-((frac(thh*K*4/TAU)-.5)/.16)**2)*(.6+.4*np.cos(thh*K)));Y=C[:,None]+rr[:,None,None]*(n1[:,None]*np.cos(pp)[None,:,None]+n2_[:,None]*np.sin(pp)[None,:,None]);rh=float(run(np.array(1.)));he=(.55+.9*rh)*(.75+.45*np.exp(-((frac(thh*K*4/TAU)-.5)/.16)**2))
    pc=np.floor(thh*K/TAU).astype(int)%K;hv=v[pc];hw=np.exp(-((frac(thh*K/TAU)-.5)/.36)**4);vh=vt(Y,nor(Y,True,True,C[:,None]),(.01,.02,.03),0,1.,0,0,(he)[:,None]*hem);D.append(B.body(vh,net(mh,8,True,True),[B.mat(.5,0,0,0,0,0,light=UMB[5])],ss=3,bl=0.,amb=0.,fade=.35,glow=bright*1.0))
    if on:
        Y2=C[:,None]+1.25*(Y-C[:,None]);J=net(mh,8,True,True);V=vt(Y2,nor(Y2,True,True,C[:,None]),(.01,.01,.01),np.repeat(pc[:,None],8,1),1.,0,0,(hv*hw)[:,None]);D.append(B.body(V,J,lp,ss=3,bl=0.,amb=0.,fade=.35,glow=1.0))
    # the threads reach the water, and light runs down them like rain
    r=np.random.default_rng(seed);k=np.arange(threads);tt=TAU*(k+.35*r.uniform(-1,1,threads))/threads;top=W(shape(np.full(threads,.992),tt));qq=np.linspace(0,1,46)[None];len_=(top[:,1]-water);dr=r.uniform(.6,1.3,threads);r.shuffle(dr)
    Y=np.empty((threads,46,3));Y[...,1]=top[:,1,None]-len_[:,None]*qq;inw=1-.16*qq*dr[:,None];sway=.030*R*np.sin(qq*4.2-T*.8+tt[:,None]*3)*qq+.012*R*np.sin(qq*11-T*1.6+tt[:,None]*7)*qq;Y[...,0]=at[0]+(top[:,0,None]-at[0])*inw+sway*np.cos(tt)[:,None];Y[...,2]=at[2]+(top[:,2,None]-at[2])*inw-sway*np.sin(tt)[:,None]
    lag=.10*np.sin(k*2.4)+1.1*(dr-.6);lig=run(1+qq*1.4+0*Y[...,0]+lag[:,None])*rain;tp=np.floor(tt*K/TAU).astype(int)%K;tint=(c[tp]*v[tp][:,None])[:,None]*(np.exp(-qq*1.7)*ss(0,.07,qq))[...,None]*.30;cc=(ramp([UMB[5],(.30,.50,1.),(.85,.50,1.)],46)[None]*(.12*(1-.45*qq)+1.7*lig)[...,None]*ss(-.01,.05,qq)[...,None]*bright+tint*rain)*.55;p0,p1=Y[:,:-1].reshape(-1,3),Y[:,1:].reshape(-1,3);co=((cc[:,:-1]+cc[:,1:])/2).reshape(-1,3);rad=(.030*(.6+.8*dr[:,None])*np.ones((1,45))+.05*lig[:,1:]).reshape(-1,1)*R/34.;parts=np.concatenate([p0,p1,rad,co,np.zeros((len(p0),1))],1)
    foot=Y[:,-1];dg=np.linalg.norm(foot-eye,axis=1);rows=[]                                                       # one soft ring where a light arrives, and a small dimple where a thread touches
    if water<=.05:
        for b in near_:
            for i in range(threads):
                u=T-b-2.4-lag[i]
                if 0<u<3.2:rows.append([foot[i,0],foot[i,2],.10+(.8+.5*dr[i])*u*(R/27)**.5,.035+.12*u+.0010*dg[i],*(np.array([.30,.34,.62])*bright*rain*.34*min(1.,u/.35)*math.exp(-u/.75)*(1-u/3.2)),0.])
        for i in range(threads):rows.append([foot[i,0],foot[i,2],0.,.10+.0016*dg[i],*(np.array([.30,.36,.62])*bright*rain*(.10+.9*float(lig[i,-1]))),0.])
    cen=W(A3(0,.10,0)[None])[0];sumc=(v[:,None]*c).sum(0)/K;return dict(bodies=D,parts=[*parts],rings=rows,lights=[[*cen,*((np.array([.62,.55,1.])*(.6+.8*float(run(np.array(.3))))*bright*26.+sumc*60.)*(R/34.)**2)]],feet=foot,lit=lit,level=v,colour=c)
