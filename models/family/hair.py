"""hair: every lock is a flat soft tube that grows out of the head, is combed, falls, and lies on what is under it.   hats: knitted, with a folded rim"""
from skin import *
def hairline(q,front=.066,side=.004,nape=-.062,soft=.006):
    """1 where hair grows"""
    k=q['skullr'][1]/.083;dy=q['skullc'][1]-.032
    def f(X):
        a=np.degrees(np.arctan2(np.abs(X[:,0]),X[:,2]-.0));y=np.interp(a,[0,22,42,58,68,76,83,98,112,128,180],np.array([front,front+.001,front-.004,front-.024,.030,side,side+.004,.030,.004,nape*.72,nape]))*k+dy;return ss(-soft,soft,X[:,1]-y+.004*noise(X*160,8))
    return f
def scalp(q,n,seed=0):
    """places all over the skull"""
    i=np.arange(n)+.5;y=1-1.72*i/n;r=np.sqrt(1-y*y);a=i*2.399963+seed;u=np.stack([r*np.cos(a),y,r*np.sin(a)],1);return u
def grow(F,P_,D,L_,n=14,off=.004,comb=None,fall=.0,stiff=.86,lift=None,wob=.0,seed=0):
    """F: the block of distances they lie on.  P_ roots, D first direction, L_ lengths, off (m,) how far above the skin.  -> (m,n,3) places, (m,n,3) up"""
    m=len(P_);p=P_.copy().astype(float);d=nrm(D);o=np.zeros((m,n,3));U=np.zeros((m,n,3));ds=(L_/(n-1))[:,None];off=np.broadcast_to(np.asarray(off,float),m);r=np.random.default_rng(seed);ph=r.uniform(0,9,(m,3))
    for j in range(n):
        g=F.grad(p.astype(np.float32)).astype(float);e=F.at(p.astype(np.float32));t=j/(n-1);want=off*(1 if lift is None else lift(t))*ss(0,.16,t)-.0032*(1-ss(0,.13,t));push=np.maximum(want-e,0);p=p+g*push[:,None]
        near=ss(.03,.0,e)[:,None];pull=np.where(e<.03,(e-want)*.35,0) if j else e-want;p=p-g*np.maximum(pull,0)[:,None]*(0 if fall>.99 else 1)*(t<.75 if np.ndim(t)==0 else 1);o[:,j]=p;U[:,j]=g
        w=comb(p,t) if comb is not None else 0*p;w=w+np.array([0,-1.,0])*fall*ss(.0,.35,t);w=w+wob*np.stack([np.sin(ph[:,0]+t*7+p[:,1]*30),0*ph[:,0],np.cos(ph[:,1]+t*6+p[:,1]*26)],1);d=nrm(d*stiff+w*(1-stiff)*2);d=nrm(d-g*((d*g).sum(1,keepdims=True))*near);p=p+d*ds
    return o,U
def smooth(o,k=2):
    for _ in range(k):o=o.copy();o[:,1:-1]=.25*o[:,:-2]+.5*o[:,1:-1]+.25*o[:,2:]
    return o
def lockclay(o,U,W_,flat=.42,tip=.18,root=.7,k=.0012):
    """locks as clay.  W_ (m,) their half width"""
    c=Clay();n=o.shape[1];t=np.linspace(0,1,n);pr=np.interp(t,[0,.18,.55,.82,1],[root,1,1,.68,tip])
    for i in range(len(o)):c.tube(np.c_[o[i],W_[i]*pr,U[i],np.full(n,flat)],k=k)
    return c
def lockst(X,o,U,seed=0):
    """for the grain: s across the hair, t along it; and which lock"""
    from scipy.spatial import cKDTree
    m,n,_=o.shape;q=np.stack([o[:,:-1]*(1-a)+o[:,1:]*a for a in(0,.25,.5,.75)],2).reshape(m,-1,3);l=np.r_[0,np.cumsum(np.full(q.shape[1]-1,1.))]/4*np.linalg.norm(np.diff(o,axis=1),axis=2).mean(1)[:,None];T=np.gradient(q,axis=1);Uu=np.repeat(U[:,:-1],4,axis=1);i=cKDTree(q.reshape(-1,3)).query(X)[1];S=nrm(np.cross(T.reshape(-1,3)[i],Uu.reshape(-1,3)[i]));li=i//q.shape[1];r=np.random.default_rng(seed).random(m);Tn=nrm(T.reshape(-1,3)[i]);return ((X-q.reshape(-1,3)[i])*S).sum(1)+r[li]*3,l.reshape(-1)[i]+((X-q.reshape(-1,3)[i])*Tn).sum(1),li,Tn
def ribbons(o,U,w):
    """single hairs as thin bands"""
    m,n,_=o.shape;T=nrm(np.gradient(o,axis=1));S=nrm(np.cross(T,U));t=np.linspace(0,1,n);pr=np.interp(t,[0,.5,1],[1,.9,.25])[None,:,None]*np.broadcast_to(np.asarray(w,float),m)[:,None,None];X=np.stack([o-S*pr,o+S*pr],2).reshape(-1,3);N=np.repeat(U[:,:,None],2,2).reshape(-1,3);b=np.arange(m)[:,None]*(2*n)+2*np.arange(n-1)[None];I=np.stack([b,b+1,b+2,b+1,b+3,b+2],-1).reshape(-1,3);tt=np.repeat(np.broadcast_to(t,(m,n))[:,:,None],2,2).ravel();return X.astype(np.float32),nrm(N).astype(np.float32),I.astype(np.int32),tt
# ---------------------------------------------------------------- the five heads of hair
def skullat(q,u,r=1.):return np.array(q['skullc'])+u*np.array(q['skullr'])*r
def style(who,q,F):
    """-> list of (places, up, half widths, flat, tip) and thin hairs"""
    r=np.random.default_rng(WHO.index(who)+3);C_=np.array(q['skullc']);R_=np.array(q['skullr']);out=[];thin=[]
    if who=='child':                                                                          # short, thick, never combed for long
        u=scalp(q,760);P0=skullat(q,u);m=hairline(q,.070,.002,-.050)(P0)>.5;u,P0=u[m],P0[m];wh=nrm([.25,.86,-.45]);D=nrm(u-wh*(u@wh)[:,None]);fr=ss(.1,.8,u[:,2]);D=nrm(D+fr[:,None]*np.array([-.45,-.05,.35])+r.normal(0,.13,D.shape));L_=(.050+.026*r.random(len(u)))*(1+.25*fr)*(1-.30*ss(-.1,-.75,u[:,1]));off=.004+.009*r.random(len(u))*ss(-.6,.2,u[:,1])
        o,U=grow(F,P0,D,L_,13,off,comb=lambda p,t:np.stack([-.5*ss(.02,.07,p[:,2]),-.75*np.ones(len(p)),.05*np.ones(len(p))],1),fall=.35,stiff=.74,lift=lambda t:1+.5*math.sin(t*2.6),wob=.18,seed=2);out.append((smooth(o),U,.0044+.0030*r.random(len(u)),.46,.12))
        k=r.choice(len(u),160);o,U=grow(F,P0[k]+r.normal(0,.004,(160,3)),D[k]+r.normal(0,.18,(160,3)),L_[k]*1.08,13,off[k]+.004+.005*r.random(160),fall=.25,comb=lambda p,t:np.stack([-.4*ss(.02,.07,p[:,2]),-.6*np.ones(len(p)),0*p[:,0]],1),stiff=.84,wob=.5,seed=3);thin.append((smooth(o),U,.00035))
    if who=='mother':                                                                         # long, parted, over the shoulders and down the back
        u=scalp(q,900);P0=skullat(q,u);m=hairline(q,.062,.004,-.055)(P0)>.5;u,P0=u[m],P0[m];px=.016;sd=np.where(P0[:,0]>px,1.,-1.);top=ss(.2,.85,u[:,1]);fr=ss(-.2,.7,u[:,2])
        D=nrm(np.stack([sd*(.9*top+.25),-.55+0*top,-.35*(1-top)+.10*fr*top-.45*fr*(1-top)],1)+r.normal(0,.07,(len(u),3)));L_=np.interp(u[:,1],[-.7,.2,1],[.30,.38,.44])*(.90+.16*r.random(len(u)));off=.004+.010*r.random(len(u))
        def comb(p,t):
            s=np.where(p[:,0]>px*(p[:,1]>.03),1.,-1.);low=ss(.03,-.09,p[:,1]);ahead=ss(-.005,.030,p[:,2]);on=ss(-.115,-.155,p[:,1])*ss(-.36,-.24,p[:,1]);wide=ss(.060,.110,np.abs(p[:,0]));return np.stack([s*(.55*(1-low)-.10*low-1.5*on*wide),-.9-.4*low,-.9*ahead*(1-low)-.25*low*ss(.01,.05,p[:,2])*(1-on)+1.3*on*np.where(p[:,2]>-.012,1.,-1.)*(.35+.65*wide)],1)
        o,U=grow(F,P0,D,L_,22,off,comb=comb,fall=.55,stiff=.72,lift=lambda t:1+.6*math.sin(t*3.1),wob=.16,seed=2);out.append((smooth(o,3),U,.0042+.0030*r.random(len(u)),.46,.12))
        k=r.choice(len(u),150);o,U=grow(F,P0[k]+r.normal(0,.004,(150,3)),D[k]+r.normal(0,.08,(150,3)),L_[k]*1.02,22,off[k]+.003+.006*r.random(150),comb=comb,fall=.55,stiff=.72,wob=.3,seed=3);thin.append((smooth(o,2),U,.00035))
    if who=='father':                                                                         # short at the sides, under the cap
        u=scalp(q,700);P0=skullat(q,u);m=(hairline(q,.066,-.012,-.064)(P0)>.5)&(P0[:,1]<.055);u,P0=u[m],P0[m];D=nrm(np.stack([.0*u[:,0],-1+0*u[:,0],-.55*ss(-.4,.4,u[:,2])],1)+r.normal(0,.16,(len(u),3)));L_=.022+.010*r.random(len(u));off=.0022+.0030*r.random(len(u));o,U=grow(F,P0,D,L_,8,off,fall=.2,stiff=.9,seed=2);out.append((smooth(o),U,.0036+.0016*r.random(len(u)),.45,.2))
    if who=='teen':                                                                           # half long, out from under the cap
        u=scalp(q,1050);P0=skullat(q,u);m=(hairline(q,.066,-.002,-.055)(P0)>.5)&(P0[:,1]<.085);u,P0=u[m],P0[m];fr=ss(.25,.8,u[:,2]);D=nrm(np.stack([.25*np.sign(u[:,0])*(1-fr)+.75*fr,-1+.1*fr,.25*fr-.12],1)+r.normal(0,.09,(len(u),3)));L_=(.110+.030*r.random(len(u)))*(1-.36*fr);off=.004+.009*r.random(len(u))
        def comb(p,t):f=ss(.02,.06,p[:,2]);return np.stack([.85*f-.25*np.sign(p[:,0])*(1-f)*ss(-.02,-.07,p[:,1]),-.8+0*f,-.15+0*f],1)
        o,U=grow(F,P0,D,L_,16,off,comb=comb,fall=.45,stiff=.82,lift=lambda t:1+.7*math.sin(t*3.),wob=.22,seed=2);out.append((smooth(o),U,.0036+.0020*r.random(len(u)),.50,.16))
        k=r.choice(len(u),170);o,U=grow(F,P0[k]+r.normal(0,.004,(170,3)),D[k]+r.normal(0,.2,(170,3)),L_[k]*1.1,12,off[k]+.006+.007*r.random(170),comb=comb,fall=.45,stiff=.82,wob=.6,seed=3);thin.append((smooth(o),U,.00035))
    if who=='smallest':                                                                       # a fringe and soft ends to the jaw
        u=scalp(q,1050);P0=skullat(q,u);m=(hairline(q,.066,-.002,-.045)(P0)>.5)&(P0[:,1]<.085);u,P0=u[m],P0[m];fr=ss(.35,.8,u[:,2]);D=nrm(np.stack([.30*u[:,0]-.34*fr,-1+0*fr,.20*fr-.10],1)+r.normal(0,.08,(len(u),3)));L_=(.094+.022*r.random(len(u)))*(1-.42*fr);off=.004+.008*r.random(len(u))
        comb=lambda p,t:np.stack([-.45*ss(.03,.07,p[:,2])-.45*np.sign(p[:,0])*ss(-.02,-.06,p[:,1]),-.8+0*p[:,0],-.05+0*p[:,0]],1)
        o,U=grow(F,P0,D,L_,15,off,comb=comb,fall=.45,stiff=.82,lift=lambda t:1+.8*math.sin(t*3.),wob=.18,seed=2);out.append((smooth(o),U,.0033+.0019*r.random(len(u)),.50,.16))
        k=r.choice(len(u),170);o,U=grow(F,P0[k]+r.normal(0,.004,(170,3)),D[k]+r.normal(0,.2,(170,3)),L_[k]*1.1,12,off[k]+.005+.006*r.random(170),comb=comb,fall=.45,stiff=.82,wob=.6,seed=3);thin.append((smooth(o),U,.00033))
    return out,thin
# ---------------------------------------------------------------- hats
HATS=dict(father=dict(tilt=-12,rim=.036,band=.050,puff=.010,top=.014,slouch=(0,0,-.012),ribs=58,col=(.17,.17,.195),pom=0),
 teen=dict(tilt=-19,rim=.048,band=.042,puff=.012,top=.030,slouch=(.006,0,-.036),ribs=50,col=(.55,.30,.04),pom=0),
 smallest=dict(tilt=-9,rim=.034,band=.044,puff=.012,top=.018,slouch=(.003,0,-.010),ribs=46,col=(.62,.05,.045),pom=.040))
def hatframe(q,h):
    """rows: across, up the crown, ahead"""
    return rot(h['tilt'],0,0),np.array(q['skullc'])
def hat(q,h,H=.0012):
    """-> places, directions, triangles, colour, s, t.  the rim is turned up, the crown sinks a little"""
    R,o=hatframe(q,h);sr=np.array(q['skullr']);c=Clay();y0=h['rim']-.030;r=sr+h['puff'];sl=np.array(h['slouch']);ytop=sr[1]+h['puff']+h['top'];u=np.linspace(0,1,27)**.8;c.tube(np.c_[sl[0]*u**2,y0+h['band']*.4+(ytop-y0-h['band']*.4)*u*.985,sl[2]*u**2,np.maximum(r[0]*(1-u**2.7)**.46*(1-.03*np.exp(-(u/.10)**2)),.004),0*u,0*u,1+0*u,np.full(27,r[2]/r[0])],k=.01);c.half((0,y0+h['band']*.45,0),(0,-1,0),.004)
    # the turned-up rim: a soft thick band round the head
    n=49;a=np.linspace(0,2*math.pi,n);rr=lambda y:1-.10*np.clip((y-y0)/h['band'],0,1)**2;
    ym=y0+h['band']*.5;c2=Clay()
    for j,yy in enumerate(np.linspace(y0+.008,y0+h['band']-.008,7)):
        k=rr(yy)*1.0;c2.tube(np.c_[np.cos(a)*(r[0]*k-.0005),np.full(n,yy),np.sin(a)*(r[2]*k-.0005),np.full(n,.0082-.0008*abs(j-3))],k=.010)
    c.put(c2,np.eye(3),np.zeros(3));lo=(-r.max()-.03,y0-.02,-r.max()-.06);hi=(r.max()+.03,ytop+.055,r.max()+.03);X,N,I=c.mesh(lo,hi,H)
    # knitted ribs, folds, a crown where the ribs run together
    ph=np.arctan2(X[:,0],X[:,2]);up=X[:,1];band=ss(y0+h['band']+.003,y0+h['band']-.004,up)*ss(.0,.004,c2.dist(X)*-1+.004);ang=np.arccos(np.clip(up/(r[1]+h['top']),-1,1));fade=ss(.10,.55,ang);rb=np.cos(ph*h['ribs']);X0=X.copy();fold=fbm(np.stack([ph*2.2,up*20,0*up],1),3,5)*.0050*ss(y0+h['band']*.9,y0+h['band']*1.5,up)+.0022*fbm(X*35,2,6);d=(np.maximum(rb,-.35)*.0013*np.where(band>.5,1.25,.9))*fade+fold;X=X+N*d[:,None]
    crease=np.exp(-((up-(y0+h['band']+.001))/.0030)**2);X=X-N*(.0022*crease)[:,None];N=normals(X,I)*np.sign((N*normals(X0,I)).sum())
    sh=(1-.42*ss(.0,-.35,rb)*fade)*(1-.35*crease);col=np.array(h['col'])[None]*sh[:,None]*(1+.10*fbm(X*60,2,8))[:,None];col=np.where((band>.5)[:,None],col*.88,col)
    s=ph*r[0];t=ang*r[1];X=X@R+o;N=N@R;return X.astype(np.float32),N.astype(np.float32),I,col,s,t
def pom(q,h,seed=5):
    """a ball of wool threads"""
    R,o=hatframe(q,h);r=h['pom'];top=(np.array(q['skullr'])[1]+h['puff']+h['top']);C_=np.array([h['slouch'][0],top+r*.55,h['slouch'][2]]);c=Clay();g=np.random.default_rng(seed);n=620;i=np.arange(n)+.5;y=1-2*i/n;a=i*2.399963;u=np.stack([np.sqrt(1-y*y)*np.cos(a),y,np.sqrt(1-y*y)*np.sin(a)],1);u=nrm(u+g.normal(0,.10,u.shape));c.egg(C_,(r*.80,)*3,.004)
    for v in u:e=C_+v*r*(.98+.14*g.random());m=C_+v*r*.55;b=nrm(np.cross(v,[.3,.5,.8]))*r*.10*g.normal();c.tube([(*m,.0026),(*((m+e)/2+b),.0027),(*(e+b*.5),.0019)],k=.0014)
    X,N,I=c.mesh(C_-r*1.35,C_+r*1.35,.0010);d=np.linalg.norm(X-C_,axis=1)/r;col=np.array([.66,.56,.45])[None]*(ss(.62,1.05,d)*.55+.45)[:,None];return ((X@R)+o).astype(np.float32),(N@R).astype(np.float32),I,col,X[:,0]+X[:,2],X[:,1]
