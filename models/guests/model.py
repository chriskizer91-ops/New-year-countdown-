"""FIVE GUESTS for part 3.   each is a function of the second T and gives a dict: bodies=[...], and what else it brings: parts (streaks of light), lights (rows x y z r g b), lamps (places, sizes, fires for lanterns)
     choir(T,...)    seven small frogs, each one note                  on the water, small and close
     octave(T,...)   eight arms, eight notes, one shy head             on the water, as high as a house
     ringlet(T,...)  arches that make whole rings with the mirror      in and out of the water, longer than the picture
     umbrella(T,...) a jellyfish as wide as the sky                    in the air
     salt(T,...)     the ground itself: Old Salt, the oldest turtle    under the water, 90 metres
   join(a,b,...) puts several of these dicts together.   metres, x right, y up, z towards the viewer.  see NOTES.md and look.py"""
import sys,os,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));ENG=os.environ.get('NIGHTSHOW_ENGINE',os.path.join(HERE,'..','..','nightshow','engine'));sys.path[:0]=[p for p in(ENG,) if p not in sys.path]
import bodies as B
TAU=2*math.pi;MOON=(-.55,.45,.70,.075,.064,.075);SOFT=(-.7,.5,.45,.026,.021,.026);DEEP=(-.75,.45,.25,.050,.050,.075);A3=lambda *v:np.array(v,float);sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));ss=lambda a,b,x:sm((np.asarray(x,float)-a)/(b-a));mix=lambda a,b,t:a+(b-a)*t
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12);frac=lambda x:x-np.floor(x)
h1=lambda *k:frac(np.sin(sum(np.asarray(a,float)*c for a,c in zip(k,(127.1,311.7,74.7,19.19))))*43758.5453)
Z_=np.load(HERE+'/baked.npz');_C={}
def baked(n):
    if n not in _C:lo,hi=Z_[n+'_b'];N=Z_[n+'_n']/127.;_C[n]=(Z_[n+'_p']/65535.*(hi-lo)+lo,unit(N),Z_[n+'_a']/255.,np.cumsum(Z_[n+'_t'].astype(np.int64)).reshape(-1,3).astype(np.uint32))
    return _C[n]
def finer(n):
    """the same clay with four times as many triangles: the new corners lie on the curve, not on the flat"""
    if n+'+' not in _C:
        P,N,ao,I=baked(n);I=I.astype(np.int64);E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E.sort(1);key=E[:,0]*len(P)+E[:,1];u,inv=np.unique(key,return_inverse=True);a,b=u//len(P),u%len(P);pa,pb,na,nb=P[a],P[b],N[a],N[b];q=(pa+pb)/2;d=((pb-pa)*(na-nb)).sum(1,keepdims=True);q=q+(na+nb)*(d*.125)
        M=unit(na+nb);k=len(I);m=(inv+len(P)).reshape(3,k).T;J=np.concatenate([np.stack([I[:,0],m[:,0],m[:,2]],1),np.stack([m[:,0],I[:,1],m[:,1]],1),np.stack([m[:,2],m[:,1],I[:,2]],1),m]);_C[n+'+']=(np.concatenate([P,q]),np.concatenate([N,M]),np.concatenate([ao,(ao[a]+ao[b])/2]),J.astype(np.uint32))
    return _C[n+'+']
def swell(T,notes,a=.20,d=.55):
    """0..1: grows before a note, is there on the note, and lets go slowly.  for anything with a body"""
    o=0.
    for t in np.atleast_1d(notes):u=T-t;o=o+(sm(1+u/a) if u<0 else 1/(1+(u/d)**2)**1.5)
    return float(1-math.exp(-1.2*o))/(1-math.exp(-1.2))
def net(n,m,wu=False,wv=False,flip=False):
    i,j=np.meshgrid(np.arange(n if wu else n-1),np.arange(m if wv else m-1),indexing='ij');a=i*m+j;b=((i+1)%n)*m+j;c=i*m+(j+1)%m;d=((i+1)%n)*m+(j+1)%m;I=np.stack([a,b,c,b,d,c],-1).reshape(-1,3);return (I[:,::-1] if flip else I).astype(np.uint32)
def nor(X,wu=False,wv=False,out=None):
    """directions of a net of points (n,m,3).  out: something they should point away from"""
    g=lambda X,ax,w:(np.roll(X,-1,ax)-np.roll(X,1,ax)) if w else np.gradient(X,axis=ax);N=unit(np.cross(g(X,0,wu),g(X,1,wv)))
    if out is not None:N=N*np.sign(((X-out)*N).sum(-1).mean()+1e-9)
    return N
def vt(X,N,rgb,mat=0,ao=1.,s=0.,t=0.,e=0.):
    X=np.asarray(X);sh=X.shape[:-1];W=np.empty(sh+(14,),np.float32);W[...,:3]=X;W[...,3:6]=N;W[...,6:9]=rgb;W[...,9]=mat;W[...,10]=ao;W[...,11]=s;W[...,12]=t;W[...,13]=e;return W.reshape(-1,14)
def weld(L):
    o=0;V=[];I=[]
    for v,i in L:V.append(v);I.append(np.asarray(i).reshape(-1,3).astype(np.int64)+o);o+=len(v)
    return np.concatenate(V),np.concatenate(I).astype(np.uint32)
def turn(X,ax,a):
    ax=unit(np.asarray(ax,float));c,s=math.cos(a),math.sin(a);return X*c+np.cross(ax,X)*s+(X@ax)[...,None]*ax*(1-c)
def frame(f,up=(0,1,0)):
    """a turn that looks along f: columns right, up, forward"""
    f=unit(np.asarray(f,float));r=unit(np.cross(np.asarray(up,float),f));return np.stack([r,np.cross(f,r),f],1)
def put(V,R,at,k=1.):o=V.copy();o[:,:3]=V[:,:3]@R.T*k+np.asarray(at);o[:,3:6]=V[:,3:6]@R.T;return o
def cells2(x,y,seed=0,jit=.6):
    """a flat mosaic: distance to the nearest middle, to the border, number of the cell"""
    i,j=np.floor(x),np.floor(y);b1=np.full(x.shape,9.);b2=b1.copy();k=np.zeros(x.shape)
    for dx in(-1,0,1):
        for dy in(-1,0,1):a,b=i+dx,j+dy;d=np.hypot(x-(a+.5+jit*(h1(a,b,seed)-.5)),y-(b+.5+jit*(h1(a,b,seed+7)-.5)));m=d<b1;b2=np.where(m,b1,np.minimum(b2,d));k=np.where(m,h1(a,b,seed+3),k);b1=np.where(m,d,b1)
    return b1,b2-b1,k
def cells3(p,f,seed=0):
    q=p*f;i=np.floor(q);b1=np.full(len(p),9.);b2=b1.copy();k=np.zeros(len(p))
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for dz in(-1,0,1):
                j=i+[dx,dy,dz];n=j@np.array([1.,57.,113.])+seed;c=j+.5+.62*(np.stack([h1(n,1),h1(n,2),h1(n,3)],1)-.5);d=np.linalg.norm(q-c,axis=1);m=d<b1;b2=np.where(m,b1,np.minimum(b2,d));k=np.where(m,h1(n,4),k);b1=np.where(m,d,b1)
    return b1,b2-b1,k
def ripples(T,x,z,r0,col=(.055,.050,.095),every=1.7,n=64,v=.9,life=3.2):
    """quiet rings of light on the water round something that stands in it"""
    o=[]
    for j in range(3):
        u=T%every+j*every
        if u<life:a=np.arange(n)/n*TAU;r=r0+v*u;p=np.stack([x+r*np.cos(a),np.full(n,.012),z+r*np.sin(a)],1);k=math.sin(math.pi*u/life)**2*(1-u/life);o.append(np.concatenate([p,np.roll(p,-1,0),np.full((n,1),.012+.006*u),np.tile(np.array(col)*k,(n,1)),np.zeros((n,1))],1))
    return np.concatenate(o) if o else np.zeros((0,11))
def join(*D):
    o=dict(bodies=[],parts=[],lights=[],lamps=[])
    for d in D:
        for k in o:o[k]+=list(d.get(k,[]))
    return o
def eyeball(c,r,look,iris,iris2,mat,open_=1.,wide=1.,pupil=.42,glow=.0,n=60,m=120,up=(0,1,0)):
    """a ball that looks somewhere.  wide>1: a lying pupil.  iris: colour at the pupil, iris2: at the rim"""
    a=np.linspace(0,2.5,n)[:,None];p=np.linspace(0,TAU,m+1)[None,:-1];R=frame(look,up);d=np.stack([np.sin(a)*np.cos(p),np.sin(a)*np.sin(p),np.cos(a)*np.ones_like(p)],-1)@R.T;q=1/np.sqrt((np.cos(p)/(pupil*wide))**2+(np.sin(p)/pupil)**2);w=.92;i=ss(q-.03,q+.03,a);k=np.clip((a-q)/(w-q),0,1);f=(.62+.30*np.sin(p*37+3*np.sin(p*5))*np.sin(p*23+1.3)+.35*np.sin(p*61+2*np.sin(p*11))*k**.5)*(1.1-.5*k);col=mix(np.asarray(iris),np.asarray(iris2),k[...,None])*(f*np.ones_like(a))[...,None];col=col*i[...,None]*(1-.75*ss(.80,1.,a/w))[...,None]
    col=mix(col,np.array([.010,.008,.010]),ss(w,w+.12,a)[...,None]*np.ones_like(p)[...,None]);return vt(c+d*r,d,col,mat,1.,0,0,glow*i*(1-ss(w*.8,w,a))*np.ones_like(p)),net(n,m,False,True)
def rim(c,r,look,al,tube,rgb,mat,n=120,m=14,up=(0,1,0)):
    """a clean soft edge of skin where ball and clay meet"""
    R=frame(look,up);p=np.linspace(0,TAU,n+1)[:-1,None];w=np.linspace(0,TAU,m+1)[None,:-1];o=np.stack([np.sin(p),np.cos(p),0*p],-1);z=A3(0,0,1);ctr=(o*math.sin(al)+z*math.cos(al))*r;d=o*np.cos(w)[...,None]+z*np.sin(w)[...,None];return vt(c+(ctr+d*tube)@R.T,d@R.T,rgb,mat,.8),net(n,m,True,True)
def lid(c,r,look,shut,rgb,mat,up=(0,1,0),n=26,m=64):
    """an eyelid: half a shell that comes down over the ball.  shut 0..1"""
    R=frame(look,up);b=np.linspace(-1,1,n)[:,None];p=np.linspace(-1.75,1.75,m)[None];e=mix(1.75,-.25,shut);a=e+(b+1)/2*1.5;d=np.stack([np.sin(p)*np.ones_like(b),np.cos(p)*np.sin(a),np.cos(p)*np.cos(a)],-1);k=1.0+.055*(1-(1-(b+1)/2)**6);return vt(c+(d*k[...,None]*r)@R.T,d@R.T,rgb,mat,1.),net(n,m)
# ═══════════════════════════════════════════════════════════ 1  THE CHOIR
NOTE=[(1.,.20,.06),(1.,.46,.06),(.50,.92,.10),(.06,.92,.52),(.08,.58,1.),(.30,.32,1.),(.70,.22,1.),(1.,.20,.48)]
FROG=[(.150,.030,.016),(.140,.066,.010),(.036,.092,.016),(.006,.070,.050),(.008,.050,.110),(.026,.022,.130),(.075,.018,.110),(.140,.022,.058)]
def frog(T,at,yaw=0.,size=.36,k=0,notes=(),look=(0,.2),seed=0.,bright=1.,fine=False):
    """one frog.  k 0..7: its colour and its note, low to high.  notes: seconds at which it sings.  look: (right, up) where the eyes go"""
    P,N,ao,I=(finer if fine else baked)('frog');if_=_C.setdefault('frogm'+str(fine),{})
    if 'm' not in if_:
        b_,e_,i_=cells3(P,6.5,5);back=ss(-.25,.45,N[:,1]+.9*(P[:,1]-.30));stripe=np.exp(-((np.abs(P[:,0])-(.19-.16*np.clip(-P[:,2]-.05,0,1)))/.020)**2)*ss(.28,.36,P[:,1])*(P[:,2]<.13);leg=(np.abs(P[:,0])>.24)*(P[:,1]<.33);band=ss(.25,.6,np.sin(P[:,2]*30+np.abs(P[:,0])*14))*leg;sp=np.where(leg>0,0,(1-ss(.20,.24,b_))*(i_>.35));rg=np.exp(-((b_-.29)/.045)**2)*(i_>.35)*(leg==0);if_['m']=(back,stripe,band,sp,rg)
    back,stripe,band,sp,rg=if_['m'];c=np.array(FROG[k]);g=np.array(NOTE[k]);a=swell(T,notes,.46,.60) if len(notes) else 0.;al=swell(T,notes,.13,.50) if len(notes) else 0.;br=.5+.5*math.sin(T*1.9+seed*5);X=P.copy()
    X[:,:2]*=1+(.020*br*np.exp(-((P[:,2]+.12)/.24)**2)*ss(.05,.2,P[:,1])*(1-ss(.26,.32,np.abs(P[:,0]))))[:,None];w=ss(-.18,.22,P[:,2])*ss(.20,.40,P[:,1]+.4*P[:,2]-.02);pv=A3(0,.24,-.10);an=-(.05+.16*a+.02*math.sin(T*.8+seed*3));q=X-pv;cw,sw=np.cos(an*w),np.sin(an*w);X=np.stack([X[:,0],q[:,1]*cw-q[:,2]*sw+pv[1],q[:,1]*sw+q[:,2]*cw+pv[2]],1);M=np.stack([N[:,0],N[:,1]*cw-N[:,2]*sw,N[:,1]*sw+N[:,2]*cw],1);hd=lambda p:(lambda q_:A3(q_[0],q_[1]*math.cos(an)-q_[2]*math.sin(an),q_[1]*math.sin(an)+q_[2]*math.cos(an))+pv)(np.asarray(p,float)-pv)
    belly=np.array([.40,.33,.24])*.7+c*.6;rgb=mix(belly[None],c[None]*1.3,back[:,None]);mo=vn2(X[:,0]*17+9,X[:,2]*17+X[:,1]*9,3)*.6+vn2(X[:,0]*48,X[:,2]*48+X[:,1]*31,4)*.4;rgb=rgb*(.70+.60*mo)[:,None];rgb=rgb*(1-.62*(sp*back)[:,None])*(1-.55*band[:,None]*back[:,None]);rgb=mix(rgb,np.clip(c*2.2+.14,0,.8)[None],(stripe*.8*back)[:,None])
    mats=[B.mat(.34,1.2,.12,.45,.25,.75,grain='pores',per=140,deep=.00025,light=g,rim=.05),B.mat(.08,1.,0,.2,0,1.,light=(1,.8,.4)),B.mat(.30,1.,.1,.5,.9,1.,light=g,rim=.35*a),B.mat(.3,1.,.1,.4,.2,.8)]
    L=[(vt(X,M,rgb,0,ao,P[:,0]*size,P[:,2]*size,(rg*.20*back+stripe*.08*back)*(.12+.9*al)*bright),I)]
    bl=max((math.exp(-(frac((T+seed*3.1)/3.7)*3.7-.3)**2/.010)),.22*a)
    for s in(-1,1):
        ec=hd((s*.158,.560,.205));d=unit(turn(A3(s*.62+look[0]*.35,.10+look[1]*.35,1.),(1,0,0),an));L.append((lambda E:(E[0],E[1]))(eyeball(ec,.0755,d,(.62,.27,.03),(.30,.08,.01),1,pupil=.52,wide=1.2,glow=.02)));L.append(lid(ec,.0755,d,mix(.34,.96,bl),c*1.1,3));L.append(rim(ec,.0755,d,1.12,.007,c*.35,3))
    rs=mix(.003,.240,a);sc=hd((0,.315,.165))+A3(0,-.130*a-.01,.62*rs+.125*a-.02);u=np.linspace(0,math.pi,90)[:,None];p=np.linspace(0,TAU,161)[None,:-1];fold=1+.05*(1-a)*np.sin(p*18)*np.sin(u)**2;d=np.stack([np.sin(u)*np.cos(p),np.cos(u)*np.ones_like(p),np.sin(u)*np.sin(p)],-1);Y=sc+d*(rs*fold)[...,None]*A3(1.06,.96,.94);nd=unit(d/A3(1.06,.96,.94));r1=np.exp(-((u-.95-.05*np.sin(p*8))/.035)**2)+np.exp(-((u-1.55)/.030)**2)+np.exp(-((u-2.1)/.035)**2);dots=np.zeros_like(r1)
    for uu,cn in((.72,10),(1.25,16),(1.83,16),(2.4,10)):dp=(frac(p/TAU*cn)-.5)*TAU/cn*np.sin(uu);dots=dots+np.exp(-(((u-uu)**2+dp**2)/.0032)**2)
    body=dict();vein=np.exp(-((frac(p*9/TAU+.35*np.sin(u*3+p*2)+.12*np.sin(u*9+p*5))-.5)/.035)**2)*np.sin(u);e=(.055+.20*np.clip(.5+.5*d[...,1]-.25*d[...,2],0,1)**2+.10*(1-np.clip(d[...,2],0,1))+.055*vein+.42*np.clip(r1,0,1)+.62*np.clip(dots,0,1))*(.03+.97*al**1.5)*bright;sac=(vt(Y,nd,mix(belly,np.clip(c*1.6+.05,0,.6),min(1.,a*2)),2,1.,p*rs*size,u*rs*size,e),net(90,160,False,True))
    c_,s_=math.cos(yaw),math.sin(yaw);R=np.array([[c_,0,s_],[0,1,0],[-s_,0,c_]]);V,I2=weld(L);o=dict(bodies=[B.body(put(V,R,at,size),I2,mats,ss=3,bl=9.,key=SOFT)]+([B.body(put(sac[0],R,at,size),sac[1],mats,ss=3,bl=5.,fade=mix(.97,.74,a))] if a>.0005 else []),lights=[],parts=[]);q=R@(sc)*size+np.asarray(at)
    if a>.02:o['lights']=[[*q,*(g*np.array([.016,.014,.016])*al**1.5*bright*(size/.36)**2)]]
    return o
def choir(T,at=(0,0,0),yaw=0.,sing=None,size=1.):
    """seven of them, low to high.  sing: one list of seconds for each"""
    S=[(-.72,-.12,.70,0,.30),(-.26,.30,.36,2,.12),(.10,-.62,.52,1,.02),(.20,.42,.24,4,-.05),(.60,-.10,.46,6,-.22),(.95,.16,.31,7,-.42),(-1.26,-.55,.36,3,.42)];sing=sing or [[.4+.5*i+4*j for j in range(-1,8)] for i in range(7)];c,s=math.cos(yaw),math.sin(yaw);return join(*[frog(T,(at[0]+(x*c+z*s)*size,at[1],at[2]+(-x*s+z*c)*size),yaw+y,h*size,k,sing[i],(.25*math.sin(T*.5+i*2),.3+.2*math.sin(T*.37+i)),i*.37) for i,(x,z,h,k,y) in enumerate(S)])
# ═══════════════════════════════════════════════════════════ 2  OCTAVE
def curl(L,n,lean,c,d,s1,wob):
    """a line that stands up, leans and rolls itself in like a young fern.  gives points in its own plane, angle, length along it"""
    s=np.linspace(0,L,n);h=s[1]-s[0];k=c/(L-s+d)*ss(s1-1.2,s1+1.6,s);a=lean*(1-ss(0,s1*1.1,s))*1.+np.cumsum(k)*h+wob(s);x=np.cumsum(np.sin(a))*h;y=np.cumsum(np.cos(a))*h;return x-x[0],y-y[0],a,s
# the eight: where it comes out of the water (x, z), how long, which way it bends (degrees, 0 = to the right), how far it leans back first, how much it rolls in, how thick
ARMS=[(-11.5,-8.0,1.00,8,-.36,2.9,1.),(-7.9,-2.9,.50,-4,.15,2.3,.62),(-5.2,-15.0,1.10,186,-.30,3.0,1.),(-.6,-20.0,.86,2,-.40,2.9,.9),(8.6,-20.5,.98,172,-.42,3.1,1.),(12.6,-13.5,1.16,184,-.26,2.8,1.05),(9.7,-4.6,.98,192,-.46,3.0,.95),(2.2,-23.,1.12,10,-.34,3.0,1.)]
def dry(I,V,y=-.03):
    """only what is over the water"""
    return I[(V[:,1][I]>y).any(1)]
def octave(T,at=(0,0,0),arms=ARMS,up=None,notes=None,size=1.,hold=1.,head=True,look=(-.36,.0,1.),peek=1.,bright=1.,lampsize=1.05,headat=(4.1,0,-15.2),headsize=4.5):
    """eight arms come up round the family, one for every note of the scale, and each takes a lantern to hold.   up: eight numbers 0..1, how far each arm is out.   notes: eight lists of seconds, an arm lights up along its cups on its note.   peek 0..1: how far the head is out"""
    up=np.ones(8) if up is None else np.asarray(up,float);notes=notes or [[.3+.25*i+2*j for j in range(-1,8)] for i in range(8)];at=np.asarray(at,float);n,m=460,64;L=12.6;pr_=[];bod=[];lamps=[];lights=[]
    mats=[B.mat(.42,1.,.15,.45,.15,.75,grain='pores',per=22,deep=.0011,light=(1.,.50,.34),rim=.02),B.mat(.38,1.,.1,.6,.3,.7,light=(1.,.72,.46)),B.mat(.08,1.,0,.2,0,1.,light=(1.,.7,.3))]
    for i in range(8):
        u=up[i]
        if u<=.002:continue
        ax_,az_,hi,sd,ln,cu,tk=arms[i];ph=i*2.4;LL=L*hi;c=mix(cu+1.1,cu,u)+.10*math.sin(T*.6+ph);wob=lambda s:.05*np.sin(s*.55-T*1.1+ph)*np.minimum(s/3,1)+.035*np.sin(s*1.1-T*1.7+ph*2)*np.minimum(s/3,1)
        x,y,a,s=curl(LL,n,ln+.05*math.sin(T*.5+ph),c,1.12*hi,LL*.46,wob);side=math.radians(sd);pl=A3(math.cos(side),0,-math.sin(side));bn=np.cross(pl,A3(0,1,0));base=at+A3(ax_,-1.2-(1-u)*9.8*hi,az_)*size;out=.10*np.sin(s*.5-T*.8+ph)*np.minimum(s/4,1)
        C=base+(pl*x[:,None]+A3(0,1,0)*y[:,None]+bn*out[:,None])*size;t=unit(np.gradient(C,axis=0));nn=unit(np.cos(a)[:,None]*pl-np.sin(a)[:,None]*A3(0,1,0));bb=np.cross(t,nn);bb=unit(bb);nn=np.cross(bb,t)
        w0=int(np.argmin(np.abs(C[:n//3,1])));pr_+=[*ripples(T+i*.6,C[w0,0],C[w0,2],.5*size*tk)] if u>.02 else []
        r=(.56*(1-s/LL)**.80+.052)*size*tk*(1+.03*np.sin(s*2.-T*1.6+ph));con=np.cumsum((s[1]-s[0])*size/r);p=np.linspace(0,TAU,m+1)[:-1];cp,sp=np.cos(p),np.sin(p);fl=np.where(sp>0,.80,1.0)                      # flat where the cups are
        X=C[:,None]+r[:,None,None]*(bb[:,None]*cp[None,:,None]+nn[:,None]*(sp*fl)[None,:,None]);N=nor(X,False,True,C[:,None])
        back=ss(.55,-.35,sp)[None]*np.ones((n,1));v=p[None]/TAU*8;b1,b2,k=cells2(con[:,None]*1.05*np.ones((1,m)),v*np.ones((n,1)),i,.45);on=(k>.30);rs=.13+.16*k;spot=(1-ss(rs-.03,rs+.02,b1))*on*back;rg=np.exp(-((b1-rs-.045)/.030)**2)*on*back;mot=vn2(con[:,None]*2.2+0*v,v*2.+0*con[:,None],i+5)*.6+vn2(con[:,None]*6+0*v,v*6+0*con[:,None],i+9)*.4;hot=swell(T,notes[i],.18,.6);run=np.exp(-((con/con[-1]-1.25*np.clip((T-min([q for q in notes[i] if q>T-3.2],default=1e9))/1.1,0,2))/.10)**2);gl=(.045+.30*hot+.62*run)*bright
        rgb=mix(np.array([.66,.40,.31]),mix(np.array([.36,.085,.105]),np.array([.60,.27,.17]),(s/LL)[:,None])[:,None],back[...,None]);rgb=rgb*(.62+.76*mot)[...,None];rgb=mix(rgb,rgb*np.array([.45,.22,.50]),spot[...,None]);rgb=mix(rgb,np.array([.72,.46,.36]),(rg*.8)[...,None]);rgb=rgb*(.88+.24*h1(np.floor(con*3))[:,None,None])
        V=vt(X,N,rgb,0,1.,(p*.5)[None]*r[:,None],s[:,None],rg*gl[:,None]*.22);parts_=[(V,net(n,m,False,True))]
        # the cups, two rows, smaller and smaller
        u0=np.arange(con[0]+.3,con[-1]-.2,.50);q=np.interp(u0,con,np.arange(n));j=q.astype(int);f=(q-j)[:,None];J=np.minimum(j+1,n-1);g=lambda Z:Z[j]*(1-f)+Z[J]*f;cc,t_,n_,b_,rr=g(C),unit(g(t)),unit(g(nn)),unit(g(bb)),np.interp(u0,con,r);keep=cc[:,1]>-.6;alt=np.where(np.arange(len(u0))%2,1.,-1.);cc,t_,n_,b_,rr,alt,u1=[z[keep] for z in(cc,t_,n_,b_,rr,alt,u0)]
        w=np.linspace(0,TAU,15)[:-1];pr=np.array([[1.0,-.10],[1.12,.16],[1.06,.34],[.84,.40],[.66,.30],[.50,.08],[0.02,.02]]);an=.46;nd=unit(n_*.88+b_*(alt*an)[:,None]);bd=unit(np.cross(t_,nd));ctr=cc+nd*(rr*.80)[:,None];rc=rr*.37
        Y=ctr[:,None,None]+rc[:,None,None,None]*(pr[None,:,None,0,None]*(bd[:,None,None]*np.cos(w)[None,None,:,None]+t_[:,None,None]*np.sin(w)[None,None,:,None])+pr[None,:,None,1,None]*nd[:,None,None])
        if len(Y):
            e1,e2=np.roll(Y,-1,2)-np.roll(Y,1,2),np.gradient(Y,axis=1);M=unit(np.cross(e2,e1));M=M*np.sign(((M[:,1]*(Y[:,1]-ctr[:,None])).sum(-1)).mean()+1e-9);gc=np.interp(u1,con,gl);ee=np.array([0,.05,.55,1.,.7,.25,.12])[None,:,None]*gc[:,None,None]*np.ones((1,1,14));rg_=np.array([.70,.50,.40])*np.array([1,1,1.05,1.1,.9,.6,.5])[None,:,None,None];I0=net(7,14,False,True);K=len(Y);parts_.append((vt(Y,M,rg_*np.ones(Y.shape[:-1]+(1,)),1,np.array([.6,.8,1,1,.8,.6,.5])[None,:,None],0,0,ee),(I0[None]+np.arange(K)[:,None,None]*98).reshape(-1,3)))
        V,I=weld(parts_);bod.append(B.body(V,dry(I,V),mats,ss=2,bl=9.,key=SOFT));z=int(n*.90);eye=C[z:].mean(0);hc=C[int(n*.74):].mean(0)
        low=C[int(n*.70):];lamps.append([*(low[np.argmin(low[:,1])]+A3(0,-.55*lampsize*size*min(1,tk+.1),0)),lampsize*size*min(1,tk+.12)*sm(u*hold*1.0),1.+.5*hot]);lights.append([*lamps[-1][:3],*(np.array([1.,.55,.30])*.5*hot*bright)])
    if head and peek>.001:
        P,N,ao,I=finer('octo')
        if 'octom' not in _C:b1,b2,k=cells3(P,4.3,11);on=(k>.35)*ss(.45,.85,np.linalg.norm((P-A3(0,.35,.75))*A3(.8,1,1),axis=1));m1,m2,m3=cells3(P,9.,3);_C['octom']=((1-ss(.20,.24,b1))*on,np.exp(-((b1-.28)/.030)**2)*on,(.70+.6*m3*(1-ss(.1,.5,m1)))*(.8+.4*vn2(P[:,0]*3+7,P[:,2]*3+P[:,1]*2,3)))
        sp,rg,mot=_C['octom'];hs=headsize*size;br=.5+.5*math.sin(T*.9);X=P.copy();w=ss(-.2,-1.,X[:,2])*ss(.1,.7,X[:,1]);X=X*(1+.030*br*w)[:,None];f=unit(np.asarray(look,float));f2=unit(A3(f[0],0,f[2]));Rm=frame(f2);pos=at+np.asarray(headat,float)*size+A3(0,(-1.30+1.09*peek)*hs+.10*math.sin(T*.7)*size,0);belly=ss(.25,-.15,N[:,1])[:,None];hot=max(swell(T,q,.18,.6) for q in notes)
        rgb=mix(np.array([.36,.085,.105]),np.array([.62,.36,.28]),belly);rgb=mix(rgb,np.array([.58,.24,.17])*np.ones_like(rgb),np.exp(-(np.linalg.norm(P-A3(0,.35,.5),axis=1)/.55)**2)[:,None]*.6);rgb=mix(rgb,rgb*np.array([.45,.22,.50]),sp[:,None]);rgb=rgb*(1.25*mot)[:,None];rgb=mix(rgb,np.array([.72,.46,.36]),(rg*.8)[:,None]);Lh=[(vt(X,N,rgb,0,ao,P[:,0]*hs,(P[:,1]-P[:,2])*hs,rg*(.06+.25*hot)*bright*(1-belly[:,0])),I)];bl=math.exp(-(frac(T/5.3)*5.3-2.6)**2/.045)
        for s_ in(-1,1):
            ec=A3(s_*.560,.485,.455);d=unit(A3(s_*.32,.04,1)+A3(*(Rm.T@f))*A3(.5,1,0));Lh.append(eyeball(ec,.212,d,(.36,.105,.012),(.15,.030,.006),2,pupil=.48,wide=1.5,glow=.0,n=90,m=240));Lh.append(lid(ec,.214,d,mix(.50,.97,bl),np.array([.36,.09,.10]),0));Lh.append(rim(ec,.219,d,.90,.028,np.array([.15,.028,.045]),0))
        V,I=weld(Lh);V=put(V,Rm,pos,hs);bod.append(B.body(V,dry(I,V),mats,ss=2,bl=9.,key=SOFT))
    return dict(bodies=bod,lamps=lamps,lights=lights,parts=pr_)
# ═══════════════════════════════════════════════════════════ 3  RINGLET
class Way:
    """a road for a long body: half circles over the water, shallow dips between them, and at the end a neck that comes up and bends down to look.   arches: (x, z, radius, heading in degrees) one after the other, head last; each arch stands across its own heading"""
    def __init__(s,arches,neck,dip=2.2):
        P=[]
        for x,z,R,hd in arches:a=np.linspace(math.pi,0,60);d=A3(math.cos(math.radians(hd)),0,-math.sin(math.radians(hd)));P.append(A3(x,0,z)+d*(np.cos(a)*R)[:,None]+A3(0,1,0)*(np.sin(a)*R)[:,None])
        Q=[]
        def dips(p,q):
            u=np.linspace(0,1,40)[1:-1,None];return p+(q-p)*sm(u)*.6+(q-p)*u*.4-A3(0,1,0)*dip*np.sin(u*math.pi)**.8
        first=P[0][0]-(P[0][1]-P[0][0])*0+A3(0,-6,0);Q.append(np.linspace(first,P[0][0],20)[:-1])
        for i,p in enumerate(P):
            Q.append(p)
            if i+1<len(P):Q.append(dips(p[-1],P[i+1][0]))
        nk=np.asarray(neck,float);Q.append(dips(P[-1][-1],nk[0]))
        from scipy.interpolate import CubicSpline;k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(nk,axis=0),axis=1)**.5)];Q.append(CubicSpline(k,nk)(np.linspace(0,k[-1],120)));Q=np.concatenate(Q);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];keep=np.r_[True,np.diff(l)>1e-6];Q,l=Q[keep],l[keep]
        s.L=l[-1];g=np.arange(0,s.L,.05);X=np.stack([np.interp(g,l,Q[:,j]) for j in range(3)],1)
        from scipy.ndimage import gaussian_filter1d;s.X=gaussian_filter1d(X,14,axis=0,mode='nearest');s.g=g
    def __call__(s,q):return np.stack([np.interp(q,s.g,s.X[:,j]) for j in range(3)],1)
ARCH=[(-34,-52,8.,-18),(-15,-44,7.4,-14),(3,-35.5,6.6,-16),(17,-25,5.2,-34)];NECK=[(24.6,-1.2,-20),(24.8,2.0,-18.8),(23.9,6.0,-17.4),(21.0,9.0,-16.0),(17.4,9.2,-14.8),(14.9,7.6,-13.9)]
def weave(a,b,q):
    """the cloth on his back: a (n,m) along in patches, b across -1..1, q number of the patch.   gives how much ivory, how much saffron, how much light"""
    x=frac(a)*8;y=(b*.5+.5)*8;tri=np.abs(frac(x/2)-.5)*2;k=(h1(q,3.)*6).astype(int);iv=np.zeros(a.shape);sf=iv.copy();li=iv.copy();e=lambda v,w=.12:ss(.5-w,.5+w,v)
    zig=e(.5+.5*np.sin((y+tri*2.2)*math.pi*.75),.18);dia=np.abs(frac(x/4)-.5)*4+np.abs(frac(y/4)-.5)*4;chk=((np.floor(x)+np.floor(y))%2);st=e(.5+.5*np.sin(x*math.pi),.2);step=e(.5+.5*np.sin((np.floor(y)+np.floor(tri*4)*.5)*math.pi*.5),.1)
    P=[(zig,0*zig,0*zig),(e(1.25-dia*.75),e(dia-1.05,.1)*e(1.85-dia,.1),1*(dia<.33)),(chk,0*chk,0*chk),(st*(np.abs(y-4)>1.1),1.*(np.abs(y-4)<=.8),0*st),(step,0*step,0*step),(e(np.abs(dia-1.)*2.),e(.75-dia,.1),1*(dia<.25))]
    for i,(u,v,w) in enumerate(P):m=k==i;iv=np.where(m,u,iv);sf=np.where(m,v,sf);li=np.where(m,w,li)
    ed=np.minimum(frac(a),1-frac(a));brd=ed<.06;iv=np.where(brd,0,iv);sf=np.where((ed>.018)&(ed<.05),1.,np.where(brd,0,sf));return iv,sf,li
def ringlet(T,way=None,head=None,ticks=None,body=130.,look=None,bright=1.,size=1.,fin=1.):
    """a body so long that nobody sees both ends.   way: Way(...), head: metres along it, give it a slow function of T (left out: he arrives in the first seconds and stops at the end of the way), ticks: a light runs along his side on each.  look: a point his face turns to"""
    if way is None:way=_C.setdefault('way',Way(ARCH,NECK))
    hd=(way.L-1.6-6.*math.exp(-max(T,0)/2.2)) if head is None else head;dq=.075;q=np.arange(0,min(body,hd-1.),dq);n,m=len(q),72;C=way(hd-q);t=-unit(np.gradient(C,axis=0));R0=1.0*size
    r=R0*(.62+.38*ss(0,9,q))*(1-.85*ss(body*.72,body,q))*(1+.018*np.sin(q*.9+T*2.2));up=A3(0,1,0)
    # the back keeps to the outside of every bend
    bend=np.gradient(t,axis=0);side=np.cross(t,up);from scipy.ndimage import gaussian_filter1d as gf
    hz=unit(np.stack([t[:,0],0*q,t[:,2]],1)+1e-6);bn=unit(np.cross(hz,up));bn=unit(gf(bn,40,axis=0,mode='nearest'));bn=unit(bn-(bn*t).sum(1,keepdims=True)*t);nn=np.cross(bn,t);nn=unit(nn)
    p=np.linspace(0,TAU,m+1)[:-1];cp,sp=np.cos(p),np.sin(p);rad=1+.05*np.maximum(sp,0)**6-.05*np.maximum(-sp,0)**2;X=C[:,None]+(r[:,None]*rad)[...,None]*(bn[:,None]*cp[None,:,None]*.94+nn[:,None]*sp[None,:,None]);seen=C[:,1]>-1.6*R0
    a=(q/ (4.2*size))[:,None]*np.ones((1,m));no=np.floor(a);b=(np.arctan2(sp,np.abs(cp)+1e-9)/(math.pi/2))[None]*np.ones((n,1));w2=np.arctan2(cp,sp+0)[None]/ (math.pi*.62)*np.ones((n,1));top=ss(-.42,-.30,b);iv,sf,li=weave(a,np.clip(w2,-1,1),no)
    N=nor(X,False,True,C[:,None]);sc=.5;sx=(q/(sc*size))[:,None]+.5*(np.arange(m)//3%2)[None];ring_=(frac(q/(.62*size))[:,None]*np.ones((1,m)));bel=ss(-.40,-.55,b);seam=np.minimum(ring_,1-ring_);N=unit(N-t[:,None]*(bel*.55*np.where(ring_<.5,-1,1)*np.exp(-(seam/.13)**2))[...,None])
    ground=np.array([.010,.050,.075]);ivory=np.array([.68,.60,.46]);saf=np.array([.68,.30,.03]);coral=np.array([.62,.085,.05]);sfc=np.where((h1(no,9.)>.5)[...,None],saf,coral);rgb=ground+0*iv[...,None];rgb=mix(rgb,ivory,(iv*top)[...,None]);rgb=mix(rgb,sfc,(sf*top)[...,None]);under=np.array([.50,.45,.34]);rgb=mix(rgb,under,bel[...,None]);line=np.exp(-((b+.36)/.035)**2)
    tw=np.zeros(n) if ticks is None else sum(np.exp(-((q-22.*(T-t0))/2.6)**2)*(T>t0-.2)*math.exp(-max(T-t0,0)/1.8) for t0 in ticks);dot=np.exp(-((frac(q/(.70*size))-.5)/.17)**2)[:,None]*np.exp(-((b+.36)/.055)**2);e=(dot*(.30+1.9*tw[:,None])+.25*line*(.10+tw[:,None])+li*top*(.25+1.4*tw[:,None]))*bright
    rgb=rgb*(1-.8*np.clip(line+dot,0,1))[...,None]
    mats=[B.mat(.40,1.,.30,.25,.1,.75,grain='hide',per=16,deep=.0022,light=(.42,1.,.82),rim=.05),B.mat(.5,.8,.3,.5,1.,.6,light=(.42,1.,.82),rim=.8),B.mat(.06,1.,0,.2,0,1.,light=(.9,.8,.5)),B.mat(.42,1.,.25,.4,.2,.75,light=(.42,1.,.82),rim=.05)]
    ok=seen[:-1]&seen[1:];I=net(n,m,False,True).reshape(n-1,m,2,3)[ok].reshape(-1,3);Vb=vt(X,N,rgb,0,1.,(p[None]*r[:,None]),q[:,None],e);bod=[B.body(Vb,dry(I,Vb),mats,ss=2,bl=9.,key=MOON)]
    # the long fin on his back: a ribbon that ripples from the head to the tail
    fh=fin*size*(.95*ss(1.5,8,q)*(1-ss(body*.6,body*.95,q))+.12)*(1+.16*np.sin(q*2.1)+.12*np.sin(q*5.3))*mix(.10,1.,ss(.1,2.6,C[:,1]));v=np.linspace(0,1,14);wv=(.30*np.sin(q*.75-T*2.4)+.12*np.sin(q*1.9-T*3.9))[:,None]*v[None]**1.5;F=C[:,None]+nn[:,None]*(r[:,None]*.98+fh[:,None]*v[None]*np.cos(wv*.8))[...,None]+bn[:,None]*(fh[:,None]*np.sin(wv))[...,None]*1.2-t[:,None]*(fh[:,None]*.55*v[None]**1.6)[...,None];NF=nor(F);ray=np.exp(-((frac(q/(.34*size))-.5)/.13)**2)[:,None];col=mix(np.array([.030,.30,.30]),np.array([.55,.20,.10]),(v[None]**1.6)[...,None])*(1.-.45*ray[...,None]);If=net(n,14).reshape(n-1,13,2,3)[ok].reshape(-1,3)
    Vf=vt(F,NF,col*np.ones((n,14,1)),1,1.,0,0,(np.exp(-((v-.97)/.05)**2)[None]*(.35+1.2*tw[:,None])+.10*ray*v[None])*bright);bod.append(B.body(Vf,dry(If,Vf),mats,ss=2,bl=9.,fade=.62,key=MOON))
    # his face
    P,N,ao,I=finer('ring');c0=way(np.array([hd]))[0];f0=-t[0]*-1.;f0=unit(way(np.array([hd]))[0]-way(np.array([hd-1.5]))[0]);f=f0
    if look is not None:f=unit(mix(f0,unit(np.asarray(look,float)-c0),.55))
    f=unit(turn(f,(0,1,0),.05*math.sin(T*.7)));Rm=frame(f);hs=1.42*size
    if 'ringm' not in _C:b1,b2,k=cells3(P,6.,4);_C['ringm']=(np.exp(-((b1-.26)/.05)**2)*(k>.4),(1-ss(.05,.17,b1))*(k>.4))
    rg,dt=_C['ringm'];up_=ss(-.25,.2,N[:,1]);crown=ss(.10,-.5,P[:,2]);rgb=mix(np.array([.50,.45,.34]),np.array([.012,.075,.095]),up_[:,None]);nose=ss(.62,1.0,P[:,2])*up_;rgb=mix(rgb,np.array([.30,.11,.06]),(nose*.6)[:,None]);rgb=mix(rgb,np.array([.62,.30,.05]),(rg*up_*(P[:,2]<.35))[:,None]);w=ss(-.55,-1.05,P[:,2])[:,None]
    Xh=P*hs;Lh=[(vt(Xh,N,rgb,3,ao,P[:,0]*hs,P[:,2]*hs,dt*up_*.55*bright),I)];bl=math.exp(-(frac(T/4.9)*4.9-.6)**2/.035)
    for s_ in(-1,1):
        ec=A3(s_*.365,.205,.315);d=unit(A3(s_*.62,.06,1.));Lh.append(eyeball(ec*hs,.169*hs,d,(.66,.30,.05),(.14,.05,.015),2,pupil=.62,glow=.05,n=90,m=240));Lh.append(lid(ec*hs,.171*hs,d,mix(.46,.97,bl),np.array([.014,.085,.105]),3));Lh.append(rim(ec*hs,.169*hs,d,1.03,.024*hs,np.array([.006,.03,.04]),3))
        # little fins for ears, and two feelers
        u=np.linspace(0,1,60)[:,None];v2=np.linspace(-1,1,56)[None];fl=.12*math.sin(T*2.1+s_);ang=v2*.75+.25;l=(.62+.10*np.cos(v2*9*math.pi*.5))*u;dirv=np.stack([s_*np.cos(ang)*.80*np.ones_like(u),np.sin(ang)*np.ones_like(u),-(.55+.25*v2)*np.ones_like(u)],-1);E=A3(s_*.47,.10,-.12)+dirv*l[...,None]+np.stack([0*l,.10*u*np.sin(v2*14)*u,s_*0*l+ (fl*u*u)],-1);Lh.append((vt(E*hs,nor(E),mix(np.array([.02,.20,.22]),np.array([.60,.22,.08]),np.ones_like(v2)[...,None]*u[...,None]**1.5)*(1-.4*np.exp(-((frac(v2*5)-.5)/.14)**2))[...,None],1,1.,0,0,np.exp(-((u-.97)/.04)**2)*.5*bright*np.ones_like(v2)),net(60,56)))
        w_=np.linspace(0,1,60);wb=np.stack([s_*(.22+.42*w_+.10*np.sin(w_*4-T*1.6)),-.14-.55*w_**1.3+.05*np.sin(w_*5-T*2),.80+.30*w_-.55*w_**2],1);tb=unit(np.gradient(wb,axis=0));bb=unit(np.cross(tb,A3(0,0,1)));nb=np.cross(tb,bb);pp=np.linspace(0,TAU,11)[:-1];rr=.020*(1-w_*.8)+.030*np.exp(-((w_-1)/.05)**2);Y=wb[:,None]+rr[:,None,None]*(bb[:,None]*np.cos(pp)[None,:,None]+nb[:,None]*np.sin(pp)[None,:,None]);Lh.append((vt(Y*hs,nor(Y,False,True,wb[:,None]),np.array([.40,.20,.06]),3,1.,0,0,(np.exp(-((w_-1)/.05)**2)*1.2*bright)[:,None]),net(60,10,False,True)))
    V,I=weld(Lh);back=-A3(0,0,-.95)*hs;bod.append(B.body(put(V,Rm,c0+f0*.80*hs),I,mats,ss=2,bl=9.,key=MOON))
    cr=np.nonzero((C[:-1,1]>0)!=(C[1:,1]>0))[0];pr_=[x for j,i in enumerate(cr) for x in ripples(T+j*.7,C[i,0],C[i,2],r[i]*.9,(.035,.080,.080))]
    return dict(bodies=bod,head=c0+f0*.8*hs,way=way,lights=[],parts=pr_)
# ═══════════════════════════════════════════════════════════ 4  UMBRELLA
def ramp(cs,n):
    """n colours that run through the given ones"""
    cs=np.asarray(cs,float);x=np.linspace(0,len(cs)-1,n);return np.stack([np.interp(x,np.arange(len(cs)),cs[:,k]) for k in range(3)],1)
def bell(a,th,T,beat,K):
    """the shape of the bell: a 0 at the crown, 1 at the hem.  beat(T) 0..1: how far it has pulled itself together, and the pull runs from the crown to the hem"""
    pu=beat(T-.35*a);ph=a*math.pi*.5*1.10;rr=np.sin(ph)*(1-.17*pu*a**1.5);yy=.62*np.cos(ph)*(1+.10*pu)+.0;sc=(.5+.5*np.cos(th*K));edge=ss(.90,1.0,a);yy=yy-.055*edge*sc-.03*edge*np.sin(T*1.3+th*3);rr=rr*(1+.012*np.cos(th*K)*ss(.3,1,a));rr=rr*(1+.03*np.sin(th*2+T*.6)*a);return np.stack([rr*np.sin(th),yy,rr*np.cos(th)],-1)
UMB=[(1.,.30,.44),(1.,.55,.24),(1.,.34,.62),(.58,.36,1.),(.22,.46,1.),(.14,.86,1.)]
def umbrella(T,at=(0,46,-30),R=34.,beats=None,open_=1.,lit=None,bright=1.,threads=56,tilt=(.0,.0),K=16,water=0.,seed=2,rain=1.,eye=(0,2.,16)):
    """a jellyfish as wide as the sky.   beats: seconds at which it closes a little (swells, lands on the beat).   lit: seconds at which a ring of light runs from the crown to the hem and down the threads.   open_: 0 a closed bud, 1 open.   water: where the threads end"""
    at=np.asarray(at,float);beats=[1.+4*j for j in range(-1,30)] if beats is None else beats;lit=[.0+2*j for j in range(-3,60)] if lit is None else lit;hb=lambda x:sum(np.exp(-np.maximum(x-b,0)/.95)*sm(1+(x-b)/.8) for b in beats);D=[];oc=open_
    def shape(a,th):X=bell(a,th,T,hb,K);X=X*np.stack([mix(.28,1,oc)*np.ones_like(X[...,0]),mix(1.5,1,oc)*np.ones_like(X[...,0]),mix(.28,1,oc)*np.ones_like(X[...,0])],-1);return X
    c1,s1=math.cos(tilt[0]),math.sin(tilt[0]);c2,s2=math.cos(tilt[1]),math.sin(tilt[1]);Q=np.array([[c2,-s2,0],[s2*c1,c2*c1,-s1],[s2*s1,c2*s1,c1]])@np.array([[math.cos(T*.03),0,math.sin(T*.03)],[0,1,0],[-math.sin(T*.03),0,math.cos(T*.03)]]);W=lambda X:X@Q.T*R+at
    run=lambda s_:sum(np.exp(-((s_-1.0*(T-b))/.10)**2)*(T>b-.4)*math.exp(-max(T-b,0)/2.2) for b in lit)                                      # s_ 0 crown .. 1 hem .. on down the threads
    nA=46;cols=ramp(UMB,nA);mats=[B.mat(.12,1.,0,.2,.6,.5,light=(.34,.46,1.),rim=.55)]+[B.mat(.4,.6,0,.5,1.,0,light=tuple(c)) for c in cols]
    # the glass
    n,m=220,512;a=np.linspace(0.002,1,n)[:,None]*np.ones((1,m));th=(np.linspace(0,TAU,m+1)[:-1])[None]*np.ones((n,1));X=W(shape(a,th));N=nor(X,False,True,at-A3(0,.3*R,0));rib=np.exp(-((frac(th*K/TAU)-.5)*TAU/K*np.sin(a*1.6)/.012)**2)
    g_=vt(X,N,(.030,.030,.075),0,1.,0,0,.05*a**2+.12*np.exp(-((a-1)/.012)**2)+.03*rib);D.append(B.body(g_,net(n,m,False,True),mats,ss=2,bl=2.,fade=.20,glow=bright*1.5))
    # the pattern in it: a rose window.  only where there is pattern there is cloth
    n,m=560,1800;a=np.linspace(0.004,.996,n)[:,None]*np.ones((1,m));th=(np.linspace(0,TAU,m+1)[:-1])[None]*np.ones((n,1));f=frac(th*K/TAU)-.5;f2=frac(th*K/TAU+.5)-.5;w=lambda d,k:np.exp(-(d/k)**2);S_=np.sin(a*1.6)+.02;arc=TAU/K*S_
    p1=w(np.abs(f)*arc-.40*arc*np.sqrt(np.clip(np.sin((a-.08)/.36*math.pi),0,1))*(a>.08)*(a<.44)-9.*((a<=.08)|(a>=.44)),.0050)               # petals round the crown
    p2=w(np.abs(f2)*arc-.36*arc*np.sqrt(np.clip(np.sin((a-.30)/.40*math.pi),0,1))-9.*((a<=.30)|(a>=.70)),.0055);p3=w(np.abs(f)*arc-.42*arc*np.clip(np.sin((a-.56)/.38*math.pi),0,1)**.6-9.*((a<=.56)|(a>=.94)),.0058)
    p2b=.6*w(np.abs(f2)*arc-.22*arc*np.sqrt(np.clip(np.sin((a-.36)/.27*math.pi),0,1))-9.*((a<=.36)|(a>=.63)),.0040);p3b=.6*w(np.abs(f)*arc-.26*arc*np.clip(np.sin((a-.63)/.25*math.pi),0,1)**.6-9.*((a<=.63)|(a>=.88)),.0040)
    ring_=sum(k*w(a-x,.0035) for x,k in((.075,1.),(.455,.7),(.71,.9),(.905,.7),(.965,1.)));dots=0.
    for x,cn,rr in((.115,K,.008),(.265,K,.013),(.5,K*2,.010),(.505,K*4,.005),(.75,K*2,.011),(.80,K*4,.006),(.935,K*6,.0065),(.985,K*10,.005)):dp=(frac(th*cn/TAU+(.5 if cn>K else 0.))-.5)*TAU/cn*math.sin(x*1.6);dots=dots+np.exp(-(((a-x)**2+dp**2)/rr**2)**2)*1.5
    vein=.35*w(f*arc,.0022)*(a>.12)+.35*w(f2*arc,.0022)*(a>.46)+.22*w((frac(th*K*4/TAU)-.5)*TAU/K/4*S_,.0018)*(a>.72)
    e=np.clip(p1+p2+p3+p2b+p3b+ring_+dots+vein,0,1.8);rn=run(a[:,0])[:,None];X=W(shape(a,th)*np.array([1,1,1])-A3(0,.004,0));N=nor(X,False,True,at-A3(0,.3*R,0));I=net(n,m,False,True);k=e.reshape(-1)[I].max(1)>.05;mi=1+np.clip((a*.92+.04*np.sin(th*K))*nA,0,nA-1).astype(int)
    out_=((np.asarray(eye,float)-X)*N).sum(-1);e=e*mix(1.,.30,ss(-.02,.10,out_/np.linalg.norm(np.asarray(eye,float)-X,axis=-1)))                      # seen through from outside it is fainter, so that the window stays readable
    V=vt(X,N,(.004,.004,.010),mi,1.,0,0,e*(.34+1.5*rn+.10*hb(T)));V2=V;D.append(B.body(V2,I[k],mats,ss=2,bl=1.,fade=.55,glow=bright*1.5))
    # four veils from the middle
    n,m=260,90
    for j in range(5):
        an=TAU*j/5+.3;u=np.linspace(0,1,n)[:,None];v=np.linspace(-1,1,m)[None];Lh=.95;dn=-.0+.50-u*Lh;wd=(.17*np.sin(np.minimum(u*3.2,1.571))*(1-u*.55)*(1-ss(.55,1.,u)*.97))*v;ruf=.045*np.abs(v)**1.5*np.sin(u*46+j*2+3*np.sin(u*7)+T*.8)*(1-.3*u);sw=.05*np.sin(u*5-T*.9+j)*u;tw_=an+1.5*u+.25*math.sin(T*.4+j);c_,s_=np.cos(tw_),np.sin(tw_);rad=.05+.10*u+sw
        X=np.stack([rad*math.sin(an)+wd*c_+ruf*s_,dn+.02*np.cos(u*40+v*2)*np.abs(v)-hb(T-.5)*.05*u,rad*math.cos(an)+wd*s_-ruf*c_],-1);X=W(X*A3(mix(.35,1,oc),1,mix(.35,1,oc)));e=(.9*np.exp(-((np.abs(v)-.965)/.028)**2)+.22*w((frac(np.abs(v)*5-u*9)-.5),.10)+.10)*(.35+1.6*run(u*1.1+.05));mi=1+np.clip((.08+.55*u)*nA*np.ones_like(v),0,nA-1).astype(int);D.append(B.body(vt(X,nor(X),(.05,.035,.09),mi,1.,0,0,e),net(n,m),mats,ss=2,bl=2.,fade=.42,glow=bright*1.3))
    # the threads: they reach the water, and light runs down them like rain
    r=np.random.default_rng(seed);k=np.arange(threads);tt=TAU*(k+.35*r.uniform(-1,1,threads))/threads;top=W(shape(np.full(threads,.992),tt));q=np.linspace(0,1,46)[None];len_=(top[:,1]-water);dr=r.uniform(.6,1.3,threads)
    Y=np.empty((threads,46,3));Y[...,1]=top[:,1,None]-len_[:,None]*q;inw=1-.16*q*dr[:,None];sway=.030*R*np.sin(q*4.2-T*.8+tt[:,None]*3)*q+.012*R*np.sin(q*11-T*1.6+tt[:,None]*7)*q;Y[...,0]=at[0]+(top[:,0,None]-at[0])*inw+sway*np.cos(tt)[:,None];Y[...,2]=at[2]+(top[:,2,None]-at[2])*inw-sway*np.sin(tt)[:,None]
    lag=.10*np.sin(k*2.4);lig=run(1+q*1.4+0*Y[...,0]+lag[:,None])*rain;cc=ramp([UMB[5],(.30,.50,1.),(.85,.50,1.)],46)[None]*(.12*(1-.45*q)+1.7*lig)[...,None]*bright*.55;a0,a1=Y[:,:-1].reshape(-1,3),Y[:,1:].reshape(-1,3);co=np.broadcast_to((cc[:,:-1]+cc[:,1:])/2,(threads,45,3)).reshape(-1,3);rad=(.030*(.6+.8*dr[:,None])*np.ones((1,45))+.05*lig[:,1:]).reshape(-1,1)*R/34.;parts=np.concatenate([a0,a1,rad,co,np.zeros((len(a0),1))],1)
    foot=Y[:,-1]
    for b in lit:                                                                                                # and where a light arrives, a ring runs over the water
        for i in range(threads):
            u=T-b-2.4-lag[i]
            if 0<u<2.6:
                w=np.arange(44)/44*TAU;rr=1.5*u*R/30;p_=np.stack([foot[i,0]+rr*np.cos(w),np.full(44,.02),foot[i,2]+rr*np.sin(w)],1);parts=np.concatenate([parts,np.concatenate([p_,np.roll(p_,-1,0),np.full((44,1),.016+.012*u),np.tile(np.array([.30,.34,.60])*math.exp(-u/.7)*.62*min(1.,u/.9)*bright*rain,(44,1)),np.zeros((44,1))],1)])
    cen=W(A3(0,.10,0)[None])[0];return dict(bodies=D,parts=[*parts],lights=[[*cen,*(np.array([.62,.55,1.])*(R/34.)**2*26.*bright*(.6+.8*float(run(np.array(.3)))))]],feet=Y[:,-1],lit=lit)
# ═══════════════════════════════════════════════════════════ 5  OLD SALT
SCU=np.array([(0,-.70),(0,-.36),(0,.0),(0,.35),(0,.66)]+[(s*x,z) for s in(-1,1) for x,z in((.42,-.56),(.52,-.16),(.48,.24),(.36,.58))])          # the middles of the great plates
def outline(th):
    """how far the edge of the shell is, all round.  0 is towards the head"""
    c=np.cos(th);return 1/np.sqrt((np.sin(th)/.80)**2+(c/np.where(c>0,.90,1.04))**2)*(1-.035*np.exp(-(np.sin(th)/.16)**2)*(c>0)+.05*np.exp(-(np.sin(th)/.10)**2)*(c<0))
def vn2(x,y,seed=0):
    i,j=np.floor(x),np.floor(y);f,g=sm(x-i),sm(y-j);return mix(mix(h1(i,j,seed),h1(i+1,j,seed),f),mix(h1(i,j+1,seed),h1(i+1,j+1,seed),f),g)
def shell_(n=800,m=2000):
    if 'shell' in _C:return _C['shell']
    q=np.linspace(0,1,n)[:,None];th=np.linspace(0,TAU,m+1)[:-1][None];ro=outline(th);saw=1+.018*np.abs(np.sin(th*13))*ss(.93,1.,q);r=ro*q*saw;x,z=r*np.sin(th),-r*np.cos(th);x0,z0=x,z;wx=.020*(vn2(x*9,z*9,1)-.5)+.012*(vn2(x*26,z*26,2)-.5);wz=.020*(vn2(x*9,z*9,3)-.5)+.012*(vn2(x*26,z*26,4)-.5);p=np.stack([x+wx,z+wz],-1).reshape(-1,2)
    d=np.stack([np.sqrt(((p[:,0]-a)*(1.12 if abs(a)<.1 else .92))**2+((p[:,1]-b)*(1.18 if abs(a)<.1 else 1.0))**2) for a,b in SCU],1);o=np.argsort(d,1)[:,:2];d1=np.take_along_axis(d,o[:,:1],1)[:,0];d2=np.take_along_axis(d,o[:,1:2],1)[:,0];k=o[:,0].reshape(n,m);bd=((d2-d1)*.5).reshape(n,m);u=(d1/(d1+d2)*2).reshape(n,m)
    qq=q*np.ones((1,m));mg=qq>.845;mth=th*26/TAU*np.ones((n,1));bm=np.minimum(np.abs(frac(mth)-.5)*-1+.5,1)*TAU/26*.75;k=np.where(mg,20+np.floor(mth),k);bd=np.where(mg,np.minimum(bm,np.abs(qq-.845)*.8),np.minimum(bd,np.abs(qq-.845)*.8));um=np.hypot((qq-.92)/.075,(frac(mth)-.5)*2);u=np.where(mg,um*.9,np.maximum(u,ss(.10,0.,np.abs(qq-.845))*.98))
    ctr=np.where(k<20,0,1);cx=np.where(k<20,SCU[np.minimum(k,12).astype(int),0],0);cz=np.where(k<20,SCU[np.minimum(k,12).astype(int),1],0);ag=np.where(k<20,np.arctan2(x+wx-cx,z+wz-cz),frac(mth)*3.);gr=u**1.15*np.where(k<20,4+np.floor(3*h1(k,2.)),4)+.22*(vn2(x*14,z*14,6)-.5);gr=np.where(mg,(qq-.86)*22,gr);gf=np.abs(frac(gr)-.5)*2;gl=np.exp(-((1-gf)/.24)**2)*ss(.08,.25,u)*ss(1.,.9,u)*~mg                      # the years: a ring for each
    ray=vn2(ag*5.5+k*7,u*1.6+k*3,7)*.6+vn2(ag*15.+k*5,u*3.+k,8)*.4;ray=mix(.42,ss(.40,.74,ray),ss(.10,.42,u))*(1.15-.55*u)*(.75+.5*vn2(x*60,z*60,11));mr=ss(.50,.36,np.abs(frac(mth)-.5+.10*(vn2(x*30,z*30,12)-.5)))*ss(.86,.885,qq+.012*vn2(x*40,z*40,13))*ss(1.,.95,qq)*(.55+.6*vn2(mth*9,qq*20,14));mr=mr*(.35+.9*ss(.42,.60,vn2(mth*3.+7,qq*34,15)))*(1.25-1.6*np.abs(frac(mth)-.5));ray=np.where(mg,mr*.75,ray)                                 # real tortoiseshell: amber that runs out from the middle of each plate
    b1,b2,k2=cells2(x*15+.4*np.sin(z*9),z*15+.4*np.sin(x*8),4,.85);salt=np.exp(-(b2/.10)**2);b3,b4,k3=cells2(x*52,z*52,8,.85)
    h=.195*(1-(q*np.ones((1,m)))**2.4)**.9+.014*ss(0,.020,bd)+.010*(1-u)-.0030*gl+.0022*salt+.0012*(1-np.clip(b3/.5,0,1));keel=.020*np.exp(-(x/.035)**2)*(np.abs(z)<.85);h=h+keel*ss(0,.03,bd);X=np.stack([x,h,z],-1);N=nor(X,False,True,A3(0,-1,0));seam=np.exp(-(bd/(.0026+.0030*vn2(x*20,z*20,9)))**2)*(.55+.9*vn2(x*7,z*7,10));halo=np.exp(-bd/.020)*(.5+vn2(x*7,z*7,10))
    tone=(.75+.5*h1(k,5.))*(.85+.3*k2);rgb=mix(np.array([.030,.060,.075]),np.array([.30,.150,.040]),ray[...,None])*tone[...,None];rgb=mix(rgb,np.array([.42,.40,.42]),(salt*.42*(.4+.6*h1(k2*77.)))[...,None]);rgb=rgb*(1-.55*gl[...,None]*.6)
    I=net(n,m,False,True);_C['shell']=(X,N,rgb,seam,halo,gl,u,k,np.hypot(x,z)*np.ones_like(h),(ray*(1-.5*salt),salt*(.4+.6*h1(k2*77.))),I,I[gl.reshape(-1)[I].max(1)>.10]);return _C['shell']
def salt(T,at=(0,-13,-10),yaw=0.,size=46.,stroke=None,notes=None,wake=1.,bright=1.,head_up=0.,open_=1.,parts=('shell','limbs','head'),key=DEEP):
    """Old Salt.  size: half the length of the shell in metres.   at: the middle of the shell's foot; its top is .25 size higher.  stroke: phase of the slow swimming.  notes: seconds; on each a ring of light runs out through the plates.  wake 0..1: how awake the light is"""
    X,N,rgb,seam,halo,gl,u,k,rd,(ray,sal),I,Ig=shell_();st=TAU*T/9. if stroke is None else stroke;notes=[0.+4*j for j in range(-3,60)] if notes is None else notes;c,s=math.cos(yaw),math.sin(yaw);R=np.array([[c,0,s],[0,1,0],[-s,0,c]])@np.array([[1,0,0],[0,math.cos(.03*math.sin(st)),-math.sin(.03*math.sin(st))],[0,math.sin(.03*math.sin(st)),math.cos(.03*math.sin(st))]]);at=np.asarray(at,float)+A3(0,.012*size*math.sin(st-.8),0)
    ringl=lambda r:sum(np.exp(-((r-.42*(T-b))/.10)**2)*sm((T-b)/.3)*math.exp(-max(T-b,0)/2.6) for b in notes if b>T-9 and b<T+.1);w=ringl(rd);tw=.85+.15*np.sin(T*1.3+k*2.4)
    mats=[B.mat(.45,1.,.10,.2,0,.35,grain='hide',per=2.2,deep=.010,rim=.06,light=(1.,.44,.10)),B.mat(.45,1.,.10,.2,0,.35,light=(.30,1.,.78)),B.mat(.08,1.,0,.2,0,1.,light=(1.,.8,.4)),B.mat(.62,.9,.22,.3,.1,.25,grain='hide',per=1.6,deep=.012,rim=.05,light=(1.,.52,.17)),B.mat(.45,1.,.10,.2,0,.35,light=(1.,.80,.50))]
    D=[]
    if 'shell' in parts:
        e1=ray**1.3*(.15+.40*w)+halo*(.10+.35*w);e2=seam*(.42+1.2*w)+sal*(.020+.05*w);e=(e1+e2)*tw*wake*bright;V=vt(X*size,N,rgb,np.where(e2>e1,4,0),1.,X[...,0]*size,X[...,2]*size,e);D.append(B.body(put(V,R,at),I,mats,ss=1,bl=9.,key=key))
        V=vt(X*size+N*.16,N,rgb*.3,1,1.,X[...,0]*size,X[...,2]*size,gl*(.02+.85*w)*wake*bright);D.append(B.body(put(V,R,at),Ig,mats,ss=1,bl=1.,fade=.45*sm(w.max()*2)+.02,glow=1.5))
    def skin(Y,uv,name,seed):
        """the mosaic on arms and legs"""
        if name not in _C:b1,b2,kk=cells2(uv[0],uv[1],seed,.7);_C[name]=(np.exp(-(b2/.055)**2)*(.4+.6*kk),ss(0,.35,b2)*(1-.25*np.exp(-((b1-.25)/.05)**2)),kk)
        sm_,dome,kk=_C[name];am=(ss(.15,.95,kk)*(.35+.65*vn2(uv[0]*2.3+0*kk,uv[1]*2.3+0*kk,5)))[...,None];return sm_,mix(np.array([.040,.085,.095]),np.array([.22,.125,.045]),am)*(.45+.55*dome[...,None]),dome*am[...,0]
    if 'limbs' in parts:
        n,m=300,150
        for s_ in(-1,1):                                                                                     # the long arms: they row
            v=np.linspace(0,1,n)[:,None];w_=np.linspace(-1,1,m)[None];ph=st+0.;sweep=.50*math.sin(ph);lift=.55*math.cos(ph);L_=1.12;an=mix(1.12,1.72,v**1.2)+sweep*(.35+.65*v)*.55;ds=1/(n-1)*L_;cx=np.cumsum(np.sin(an)*ds,0);cz=-np.cumsum(np.cos(an)*ds,0);fy=lift*.42*v**1.7+.16*math.cos(ph-.9)*v**3;half=.200*np.sin((v*.845+.15)*math.pi)**.62*(1-.38*v)+.001;tx,tz=np.sin(an),-np.cos(an);px,pz=-tz,tx;off=-.030*np.sin(v*math.pi);th_=.055*(1-v)**.7*np.sqrt(np.clip(1-w_**2,0,1))+.004
            Y=np.stack([s_*(.52+cx+px*half*w_+px*off),fy-.005+th_+0*w_-.04*w_*lift*v,-.60+cz+pz*half*w_+pz*off],-1);sm_,col,dm=skin(Y,(v*L_*11.+.5*w_,np.sign(w_)*np.abs(w_)**1.25*2.6*(half/.2)**.5+5+0*v),'armm',3);sm_=sm_*(np.abs(w_)<.93);edge=np.exp(-((np.abs(w_)-.95)/.02)**2)*np.ones_like(v)
            e=(sm_*(.30+1.2*ringl(.95+v*.8))+edge*.22+dm*(.10+.3*ringl(.95+v*.8)))*(1-.55*v)*wake*bright;D.append(B.body(put(vt(Y*size,nor(Y,out=A3(0,-3,0)),col,3,1.,Y[...,0]*size,Y[...,2]*size,e),R,at),net(n,m),mats,ss=2,bl=9.,key=key))
            v=np.linspace(0,1,120)[:,None];w_=np.linspace(-1,1,80)[None];an=2.45+.30*math.sin(st+2.)+.35*v;ds=.46/119;cx=np.cumsum(np.sin(an)*ds,0);cz=-np.cumsum(np.cos(an)*ds,0);half=.140*np.sin((v*.84+.155)*math.pi)**.55*(1-.15*v)+.001;tx,tz=np.sin(an),-np.cos(an);px,pz=-tz,tx;Y=np.stack([s_*(.42+cx+px*half*w_),-.060+.05*math.cos(st+1.4)*v**1.5+.035*np.sqrt(np.clip(1-w_**2,0,1))*(1-.6*v),.62+cz+pz*half*w_],-1);sm_,col,dm=skin(Y,(v*4.2+0*w_,half/.13*w_*1.7+5+0*v),'legm',6);e=(sm_*(.30+1.2*ringl(1.0+v*.4))+.10*dm+.22*np.exp(-((np.abs(w_)-.94)/.03)**2)*np.ones_like(v))*wake*bright;D.append(B.body(put(vt(Y*size,nor(Y,out=A3(0,-3,0)),col,3,1.,Y[...,0]*size,Y[...,2]*size,e),R,at),net(120,80),mats,ss=2,bl=9.,key=key))
        v=np.linspace(0,1,60)[:,None];w_=np.linspace(-1,1,40)[None];Y=np.stack([.075*(1-v)*w_+.02*np.sin(st-1)*v,-.045+.03*np.sqrt(np.clip(1-w_**2,0,1))*(1-v),.98+.20*v+0*w_],-1);D.append(B.body(put(vt(Y*size,nor(Y,out=A3(0,-3,0)),(.05,.08,.085),3,1.,0,0,.0),R,at),net(60,40),mats,ss=2,bl=9.,key=key))
    if 'head' in parts:
        P,M,ao,Ih=finer('salt')
        if 'saltm' not in _C:b1,b2,kk=cells3(P,4.6,6);_C['saltm']=(np.exp(-(b2/.038)**2)*ss(.52,.22,P[:,2])*(.4+.6*kk),kk)
        sm_,kk=_C['saltm'];hs=.285;up=ss(-.5,.3,M[:,1]);rg=mix(np.array([.040,.085,.095]),np.array([.22,.125,.045]),(mix(ss(.0,1.,kk),.55,ss(.12,.42,P[:,2]))*.6*(.62+.38*ss(-.9,.2,P[:,2])))[:,None])*(1-.45*sm_[:,None]);rg=mix(np.array([.30,.27,.20])*np.ones_like(rg),rg,up[:,None]);Hh=np.array([[-1,0,0],[0,1,0],[0,0,-1.]]);pit=.12*math.sin(st*.5+1)-head_up;Pi=np.array([[1,0,0],[0,math.cos(pit),-math.sin(pit)],[0,math.sin(pit),math.cos(pit)]]);yw=.10*math.sin(T*.35);Yw=np.array([[math.cos(yw),0,math.sin(yw)],[0,1,0],[-math.sin(yw),0,math.cos(yw)]]);G=Yw@Hh@Pi
        L=[(vt(P*hs,M,rg,3,ao,P[:,0]*hs*size,P[:,2]*hs*size,(sm_*(.13+.9*float(ringl(np.array(1.1))))+.10*np.exp(-((P[:,0]**2+(P[:,2]-.05)**2)/.16))*up)*wake*bright),Ih)];bl=math.exp(-(frac(T/6.1)*6.1-3.)**2/.20)
        for s_ in(-1,1):ec=A3(s_*.425,.150,.375);d=unit(A3(s_*1.,.02,.62));L.append(eyeball(ec*hs,.140*hs,d,(.150,.070,.014),(.050,.020,.006),2,pupil=.56,glow=0.,n=80,m=200));L.append(lid(ec*hs,.150*hs,d,mix(.56,.97,max(bl,1-open_)),np.array([.11,.075,.045]),3));L.append(rim(ec*hs,.146*hs,d,.92,.024*hs,np.array([.035,.030,.026]),3))
        nk=np.linspace(0,1,260)[:,None];pp=np.linspace(0,TAU,241)[None,:-1]-TAU/4;rr=.37*hs*(1.0+.10*nk);cz=-1.38-2.1*nk;cy=-.09-.55*nk**1.3-math.sin(head_up)*2.2*nk**1.5;Y=np.stack([rr*np.cos(pp),cy*hs+rr*np.sin(pp)*.98,cz*hs+0*pp],-1);b1,b2,kk_=cells2(nk*12.+0*pp,pp/TAU*12.+0*nk,3,.7);sn=np.exp(-(b2/.05)**2);L.append((vt(Y,nor(Y,False,True,np.stack([0*nk+0*pp,cy*hs+0*pp,cz*hs+0*pp],-1)),mix(np.array([.040,.085,.095]),np.array([.14,.10,.05]),.5*kk_[...,None])*(1-.45*sn[...,None]),3,1.,0,0,sn*.12*wake*bright*(1-.8*nk)),net(260,240,False,True)))      # the neck goes on under the shell
        V,I_=weld(L);D.append(B.body(put(V,R@G,at+R@A3(0,-.015+.12*math.sin(head_up),-1.12)*size,size),I_,mats,ss=2,bl=9.,key=key))
    return dict(bodies=D,lights=[],parts=[])
