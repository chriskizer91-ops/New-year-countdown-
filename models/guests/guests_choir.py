"""The Choir: seven small frogs, seven characters, each with its own note.      from guests import frog, choir, SEATS"""
from guests_tools import *
import word as W_
F_=os.environ.get('FROGS',HERE+'/frogs.npz');WHO=['red','orange','green','teal','blue','violet','violet','rose'];NOTE=[W_.RGB[n] for n in WHO]                       # k: 0 red 1 orange 2 green 3 teal 4 blue 6 violet 7 rose, low to high
#          where, how large, which, turned how far: red green orange blue violet rose teal
SEATS=[(-.72,-.12,.70,0,.30),(-.26,.30,.36,2,.12),(.10,-.62,.52,1,.02),(.20,.42,.24,4,-.05),(.60,-.10,.46,6,-.22),(.95,.16,.31,7,-.42),(-1.26,-.55,.36,3,.42)]
#          how they carry the head (up, to the side, tilted; radians), how open the eyes are (upper, lower lid), iris, pupil, how often they blink
CHAR=dict(red=dict(head=(-.02,0,.00),lid=(.40,.86),iris=((.50,.17,.012),(.13,.022,.004)),pupil=.40,every=5.3),orange=dict(head=(.05,.05,-.10),lid=(.80,.62),iris=((.55,.22,.014),(.15,.032,.004)),pupil=.47,every=3.6),green=dict(head=(.02,-.10,.15),lid=(1.0,.95),iris=((.58,.25,.018),(.17,.044,.005)),pupil=.46,every=3.1),
 teal=dict(head=(-.06,.16,-.05),lid=(.98,.98),iris=((.36,.30,.06),(.03,.085,.050)),pupil=.38,every=2.7),blue=dict(head=(.10,-.10,.10),lid=(1.1,1.0),iris=((.46,.18,.018),(.10,.026,.006)),pupil=.56,every=3.4),violet=dict(head=(.09,.04,.09),lid=(.44,.70),iris=((.52,.19,.045),(.14,.028,.022)),pupil=.44,every=4.4),rose=dict(head=(.0,.0,-.06),lid=(.86,.70),iris=((.52,.19,.022),(.13,.028,.007)),pupil=.52,every=3.9))
def clay(name,fine):
    k=('frog',name,fine)
    if k not in MEM:
        if 'frogZ' not in MEM:MEM['frogZ']=np.load(F_)
        Z=MEM['frogZ'];z=lambda q:Z[name+'_'+q];lo,hi=z('b').astype(float);P=(z('p')/65535.*(hi-lo)+lo).astype(np.float32);N=unit(z('n').astype(np.float32));I=np.cumsum(z('t').astype(np.int64)).reshape(-1,3).astype(np.uint32);D=(P,N,I,(z('a')/255.)[:,None],((z('c')/255.)**2),(z('g')/255.)[:,None])
        if fine:D=finer_(*D)
        P,N,I,ao,col,gl=D;import cv2;S=z('s');S=np.concatenate([S[-3:],S,S[:4]]);nf,nu=192,112;f=np.arange(nf)/2.+3;u=np.linspace(0,S.shape[1]-1,nu);mx,my=np.meshgrid(u.astype(np.float32),f.astype(np.float32));S=np.concatenate([cv2.remap(S[...,j:j+3],mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) for j in(0,3)],-1);w=z('w').astype(float);from scipy.spatial import cKDTree;q=cKDTree(P[::2]).query(S[...,:3].reshape(-1,3),workers=2)[1]*2;sc=cv2.GaussianBlur(np.concatenate([col,ao,gl*0],1)[q].reshape(nf,nu,-1).astype(np.float32)[...,:4],(0,0),1.2);er,ex,ey,ez=w[4:8];top=np.median(col[np.linalg.norm(P-A3(ex*.80,ey+er*1.25,ez-er*.5),axis=1)<er*.6],0);MEM[k]=(P,N,I,ao[:,0],col,gl[:,0],S,w,(sc,top))
    return MEM[k]
def swell_(T,notes,a=.46,d=.50):
    """0..1 for the throat: it fills before the note, is full on it, and lets go softly.  no corner in it"""
    o=0.
    for t in np.atleast_1d(notes):
        u=T-t
        if -a<u<6*d:o+=float(sm(1+u/a)) if u<0 else math.exp(-(u/d)**2*.5) if u<d else math.exp(-.5)*math.exp(-(u-d)/d)
    return (1-math.exp(-1.7*o))/(1-math.exp(-1.7)) if o<1 else 1+.10*(1-math.exp(-(o-1)))
def frog(T,at,yaw=0.,size=.36,k=0,notes=(),look=(0,0),seed=0.,bright=1.,fine=None,gaze=None,up=None,seat=0.,tuck=0.,head=None,lids=None,blink=None,glow=0.,cam=None,lamp=None,rings=None,sing=None,wide=1.,halo=0.,under=1.):
    """one frog.   k: which of the seven (0 red 1 orange 2 green 3 teal 4 blue 6 violet 7 rose).   notes: seconds at which it sings;  or sing=(how full 0..1, how bright 0..1) by hand
       gaze: a place in the world the eyes and a little the head turn to;  look: (right, up) if there is none.   head=(up, to the side, tilted) more than its own way of carrying it, radians
       at with y below 0: still under water, y may slide to 0; under 0..1: how much of what is below can be seen through the water.   up: the ground's own up, seat: the radius of what it sits on in metres (a head, a stone; negative: a hollow hand), tuck 0..1 feet closer together
       lids 0 closed .. 1 as always (None: it blinks by itself, slowly), blink: seconds at which it blinks instead.   glow 0..1: a steady light in throat and pattern.   fine: four times as many triangles (None: when it is large).   halo 0..1: far away it is a lamp: a soft point of light in the throat.   cam, lamp: for the lantern in its eyes"""
    name=WHO[k];fine=size>.55 if fine is None else fine;P,N,I,ao,col,gl,S,par,(sc,top)=clay(name,fine);bw,bh,hw,hy,er,ex,ey,ez,my,rs,ma,mc=par;C_=CHAR[name];g=np.array(NOTE[k]);a,al=sing if sing is not None else (swell_(T,notes) if len(notes) else 0.,swell_(T,notes,.10,.42) if len(notes) else 0.);al=max(al,glow);br=.5+.5*math.sin(T*1.9+seed*5);X=P;M=N;at=np.asarray(at,float)
    c_,s_=math.cos(yaw),math.sin(yaw);R=np.array([[c_,0,s_],[0,1,0],[-s_,0,c_]])
    if up is not None:u_=unit(np.asarray(up,float));q=np.cross([0,1,0],u_);sn=np.linalg.norm(q);R=(np.eye(3) if sn<1e-6 else turn(np.eye(3),q/sn,math.atan2(sn,u_[1])).T)@R
    loc=lambda p:((np.asarray(p,float)-at)@R)/size
    # it breathes
    fl=np.exp(-((X[:,2]+.12)/.24)**2)*ss(.05,.2,X[:,1])*(1-ss(bw,bw+.07,np.abs(X[:,0])));X=X*(1+(.022*br*fl)[:,None]*np.array([1,.4,0],np.float32)).astype(np.float32)
    # the head: carried its own way, up when it sings, and after what it looks at
    pv=A3(0,.25,-.06);h0=np.array(C_['head'])+(0 if head is None else np.asarray(head,float));gz=A3(look[0],look[1],0)
    if gaze is not None:q=unit(loc(gaze)-A3(0,ey,ez));gz=A3(math.atan2(q[0],max(q[2],-.2)),math.asin(np.clip(q[1],-1,1)),0)
    p_=h0[0]+.17*a+.018*math.sin(T*.8+seed*3)+.45*np.clip(gz[1],-.7,.9);y_=h0[1]+.030*math.sin(T*.43+seed*2)+.45*np.clip(gz[0],-1.1,1.1);r_=h0[2]+.022*math.sin(T*.57+seed*4);rot=A3(-p_,y_,r_);an=np.linalg.norm(rot)+1e-9;ax=rot/an
    def bend(X,w):q=X-pv;t=an*w;c,s=np.cos(t)[...,None],np.sin(t)[...,None];return q*c+np.cross(ax,q)*s+(q@ax)[...,None]*ax*(1-c)+pv,lambda M:M*c+np.cross(ax,M)*s+(M@ax)[...,None]*ax*(1-c)
    wh=lambda X:ss(-.20,.20,X[...,2])*ss(.20,.42,X[...,1]+.4*X[...,2]-.02)*(1-ss(.0,.10,np.abs(X[...,0])-hw)*ss(.40,.30,X[...,1]))
    X,f=bend(X,wh(P));M=f(M);hd=lambda p:bend(np.asarray(p,float)[None],np.ones(1))[0][0];vd=lambda v:turn(np.asarray(v,float),ax,an)
    lt=tuple(g);skin=B.mat(.60,.75,.06,.50,.10,.05,grain='pores',per=70/size,deep=.0004*size,rim=.004+.012*al,light=lt);mats=[skin,B.mat(.07,1.,0,.2,0,1.,light=(1.,.72,.34)),B.mat(mix(.60,.42,min(a,1.)),.8,.06,.50,mix(.10,.5,min(a,1.)),mix(.05,.25,min(a,1.)),grain='pores',per=70/size,deep=.0004*size,light=lt,rim=.004+.008*al),B.mat(.58,.75,.05,.45,.10,.08,grain='pores',per=70/size,deep=.0004*size,light=lt)]
    L=[(vt(X,M,col,0,ao,P[:,0]*size+P[:,1]*size*.3,P[:,2]*size-P[:,1]*size,gl*(.012+.30*al)*bright),I)];ev=C_['every']
    bl=max((math.exp(-((T-b)/.12)**2) for b in blink),default=0.) if blink is not None else math.exp(-((frac((T+seed*3.1+.7)/ev)-.5)*ev/.13)**2);op=(1-max(bl,.30*min(a,1.)*(1 if name!='blue' else .3))) if lids is None else min(lids,1-bl);lc=top
    for s in(-1,1):
        ec=hd((s*ex,ey,ez));d0=vd(unit(A3(s*.62,.10,1.)));d=d0
        if gaze is not None:q=unit(loc(gaze)-ec);t=q-d0*(q@d0);d=unit(d0+t*min(1.,.62/max(np.linalg.norm(t),1e-6)))
        elif look[0] or look[1]:d=unit(d0+vd(A3(look[0],look[1],0))*.6)
        L.append(eye_(ec,er,d,1,inner=tuple(.62*v for v in C_['iris'][0]),outer=tuple(.8*v for v in C_['iris'][1]),white=(.05,.032,.018),pupil=C_['pupil'],flat=1.22,wide=1.12,up=vd((0,1,0)),cam=None if cam is None else loc(cam),lamp=None if lamp is None else loc(lamp),n=80,m=200,side=s,seed=k,spark=1.05*op,glow=.05));tp,bt=C_['lid'];L.append(lids_(ec,er,d0,mix(-.03,tp,op),mix(.05,bt,op),lc*1.05,3,up=vd(unit(A3(-s*.10,1,0))),n=34,m=70,thick=.036,wr=.25,rgb2=lc*1.9+.015))
    # the throat: the skin under the lip itself, stretched into a balloon
    a_=a+.030*(.5+.5*math.sin(T*9.+seed*7))*(1-min(a*3,1));S0,n0=S[...,:3],S[...,3:];nf,nu=S0.shape[:2];u=np.linspace(0,1,nu)[None];ph=(np.arange(nf)/nf*TAU)[:,None];be=math.pi*.80*(1-u);wd_=rs*wide;c0=A3(0,my-.018-rs*.80,.205+rs*.86);pa=unit(A3(0,-.22,.975));pu=unit(A3(0,1,0)-pa*pa[1]);D_=pa*np.cos(be)[...,None]+(pu*np.cos(ph)[...,None]+A3(1,0,0)*np.sin(ph)[...,None])*np.sin(be)[...,None];rr=A3(1.0*wd_,.80*wd_,.86*wd_);wv=.012*np.sin(ph*3+T*5.)*np.sin(be);Bq=c0+D_*rr*(1+wv*a)[...,None]
    Y=S0+n0*(-.0035+.0050*ss(0,.10,u))[...,None]+(Bq-S0)*(ss(0,.50,u)*min(a_,1.12))[...,None];Y,_=bend(Y,np.ones(Y.shape[:-1])*wh(S0));Yn=nor(Y,True,False,Y.mean((0,1)));mr=lambda M:vd(M);Yn=unit(mix(mr(n0),Yn,(min(a_*4,1.)*ss(.0,.25,u))[...,None]));Yn=unit(mix(Yn,Yn[:,-8:].mean((0,1)),(ss(.90,.97,u)*min(a_*4,1.))[...,None]))
    q=np.clip(a_*1.15,0,1);v0=np.exp(-((frac(ph*7/TAU+.30*np.sin(u*4+ph*2)+.10*np.sin(u*13+ph*5))-.5)/.05)**2)*np.sin(np.clip(u*1.2,0,1)*math.pi);sp=0.
    for uu,cn,off in((.80,6,0.),(.62,9,.5),(.45,12,0.),(.29,12,.5)):dp=(frac(ph/TAU*cn+off)-.5)*TAU/cn*np.sin(math.pi*.8*(1-uu));sp=sp+np.exp(-((((u-uu)*math.pi*.8)**2+dp**2)/.0105)**1.5)
    pole=np.exp(-((1-u)*math.pi*.8/.13)**4);sp=np.clip(sp+pole,0,1);bands=.5+.5*np.cos((1-u)*31.);tow=unit(loc(cam)-c0) if cam is not None else unit(A3(0,.35,1.));nv=np.clip((unit(Yn)*tow).sum(-1),0,1);limb=.10+.90*nv**1.6
    sb=sc[...,:3].mean((0,1));base=mix(sc[...,:3],np.clip(sb*.40+g*.26+.02,0,.7)[None,None],(q*ss(.08,.45,u))[...,None]);c2=base*(1-.35*(sp*q)[...,None]);e=(al**1.3)*bright*ss(.02,.42,u)*(limb*(.060+.075*np.exp(-((1-u)*2.6-.35)**2)+.150*sp*nv+.018*bands+.030*v0)+.012)
    L.append((vt(Y,Yn,c2,2,mix(sc[...,3],.55+.45*ss(0,.35,u)*np.ones_like(ph),q),ph*rs*size,u*rs*size*2,e),net(nf,nu,True,False)));V,I2=weld(L)
    if tuck>0:w=(1-ss(.28,.42,V[:,1]))*tuck;V[:,0]*=1-.26*w;V[:,2]=V[:,2]*(1-.10*w)
    if seat:q=(V[:,0]**2+V[:,2]**2)*size/(2*seat);V[:,1]-=q*(1-.85*ss(.06,.40,V[:,1]))
    sink=.010 if up is None else .004;o=dict(bodies=water_line(B.body(put(V,R,at-R@A3(0,sink*size,0),size),I2,mats,ss=3 if size<1.2 else 2,bl=9.,key=SOFT),1. if up is not None else under),lights=[],parts=[],rings=[]);ce=R@hd(c0)*size+at
    if al>.02 and ce[1]>0:o['lights']=[[*ce,*(g*np.array([.0085,.0075,.0085])*al**1.4*bright*(size/.36)**2)]]
    if halo>0:f_=max(al,.0);o['parts']=[[*ce,*(ce+1e-3),.26*size,*(g*halo*f_*.6),0.],[*ce,*(ce+1e-3),.8*size,*(g*halo*f_*.05),0.]]
    if up is None and at[1]>-.62*size:                                                 # it stands in the water: wet edges at the feet, thin rings
        dry=float(ss(-.30*size,0,at[1]));o['rings']=[r for x,z in((-.27,.30),(.27,.30),(-.40,-.02),(.40,-.02)) for r in [[*(at+R@A3(x*size,0,z*size))[[0,2]],0.,.070*size,0,0,0,.50*dry]]]+feet_rings(T,at[0],at[2],.46*size,.5+.5*(1-dry),seed) if rings is None else rings
    o.update(throat=ce,nose=at+R@hd((0,hy+.02,.40))*size,top=at+R@hd((0,ey+er*.2,.06))*size,eyes=at+R@hd((0,ey,ez+er))*size);return o
def choir(T,at=(0,0,0),yaw=0.,sing=None,size=1.,rise=None,cam=None,lamp=None,gaze=None,**kw):
    """all seven.   sing: seven lists of seconds in the order of SEATS (red green orange blue violet rose teal), as word.sing() gives them.   rise: seven numbers, how far each is out of the water: 0 not to be seen, .45 the eyes, 1 it sits.  who sings before that is a light under the water.   gaze: a place all look at, or seven (None: the smallest looks up at the biggest)"""
    sing=sing or [[.4+.5*i+4*j for j in range(-1,8)] for i in range(7)];c,s=math.cos(yaw),math.sin(yaw);P=[A3(at[0]+(x*c+z*s)*size,at[1],at[2]+(-x*s+z*c)*size) for x,z,*_ in SEATS];gz=[None]*7 if gaze is None else list(gaze) if np.ndim(gaze[0]) or gaze[0] is None else [gaze]*7;o=[]
    if gz[3] is None:gz[3]=P[0]+A3(0,.50*.70*size,.12*size)                              # the small blue one admires the big red one
    if gz[5] is None and cam is not None:gz[5]=np.asarray(cam,float)*1.
    for i,(x,z,h,k,y) in enumerate(SEATS):
        r=1. if rise is None else rise[i]
        al=swell_(T,sing[i],.10,.42)*(1-float(ss(.40,.85,r)))
        if al>.01:c_=np.array(NOTE[k])*al;o.append(dict(rings=[[P[i][0],P[i][2],0.,.46*h*size,*(c_*.085),0.],[P[i][0],P[i][2],0.,.95*h*size,*(c_*.014),0.]]))
        if r<=.10:continue
        t=.5*math.sin(T*.31+i*2.1);l=(.30*t,.05+.12*math.sin(T*.23+i*1.7));o.append(frog(T,P[i]-A3(0,(1-r)*.80*h*size,0),yaw+y,h*size,k,sing[i],l,i*.37,gaze=gz[i],cam=cam,lamp=lamp,**dict(dict(under=float(ss(.35,1.,r))),**kw)))
    return join(*o)
