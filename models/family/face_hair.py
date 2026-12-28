"""hair: a soft cap that covers the whole head, and on it broad rounded locks that grow, are combed, fall, and lie on what is under them; the strands are drawn into it.   hats: knitted, with a folded rim"""
from face_paint import *
LINE_=dict(father=(.064,-.014,-.066),mother=(.074,.002,-.058),teen=(.064,-.004,-.058),child=(.068,.000,-.054),smallest=(.064,-.004,-.050))
def above(q,front,side,nape):
    """how far above the edge of the hair a spot is, metres"""
    k=q['skullr'][1]/.083;dy=q['skullc'][1]-.032
    row=np.array([front,front+.001,front-.004,front-.024,.030,side,side+.004,.030,.004,nape*.72,nape]) if side!=.002 else np.array([front,front-.003,front-.018,front-.036,.022,side,side+.004,.030,.004,nape*.72,nape])     # a parting: the edge falls away to both sides
    def f(X):a=np.degrees(np.arctan2(np.abs(X[:,0]),X[:,2]));y=np.interp(a,[0,22,42,58,68,76,83,98,112,128,180],row)*k+dy;return X[:,1]-y
    return f
def hairline(q,front=.066,side=.004,nape=-.062,soft=.006):
    """1 where hair grows"""
    f=above(q,front,side,nape);return lambda X:ss(-soft,soft,f(X))
def smooth(o,k=2):
    for _ in range(k):o=o.copy();o[:,1:-1]=.25*o[:,:-2]+.5*o[:,1:-1]+.25*o[:,2:]
    return o
def lockclay(o,U,W_,flat=.50,tip=.14,root=.65,k=.0030):
    """locks as clay.  W_ (m,) their half width"""
    c=Clay();n=o.shape[1];t=np.linspace(0,1,n);pr=np.interp(t,[0,.22,.60,.84,.95,1],[root,1,1,.70,.40,tip])
    for i in range(len(o)):c.tube(np.c_[o[i],W_[i]*pr,U[i],np.full(n,flat)],k=k)
    return c
def lockst(X,o,U,seed=0):
    """for the grain: s across the hair, t along it; and which lock"""
    from scipy.spatial import cKDTree
    m,n,_=o.shape;q=np.stack([o[:,:-1]*(1-a)+o[:,1:]*a for a in np.arange(12)/12],2).reshape(m,-1,3);l=np.r_[0,np.cumsum(np.full(q.shape[1]-1,1.))]/12*np.linalg.norm(np.diff(o,axis=1),axis=2).mean(1)[:,None];T=np.gradient(q,axis=1);Uu=np.stack([U[:,:-1]*(1-a)+U[:,1:]*a for a in np.arange(12)/12],2).reshape(m,-1,3);i=cKDTree(q.reshape(-1,3)).query(X)[1];S=nrm(np.cross(T.reshape(-1,3)[i],Uu.reshape(-1,3)[i]));li=i//q.shape[1];r=np.random.default_rng(seed).random(m);Tn=nrm(T.reshape(-1,3)[i]);return ((X-q.reshape(-1,3)[i])*S).sum(1)+r[li]*3,l.reshape(-1)[i]+((X-q.reshape(-1,3)[i])*Tn).sum(1),li,Tn
# ---------------------------------------------------------------- the five heads of hair
def skullat(q,u,r=1.):return np.array(q['skullc'])+u*np.array(q['skullr'])*r
def comb_(q,F,u0,u1,hang,h,n=26,keep=5):
    """one lock each: from direction u0 over the skull to direction u1, then along hang (m,k,3), all in the head's space.  h (m,n) how far above what lies under it.  -> (m,n,3) places, up"""
    m=len(u0);u0=nrm(u0);u1=nrm(u1);w=np.arccos(np.clip((u0*u1).sum(1),-1,1))[:,None,None];t=np.linspace(0,1,40)[None,:,None];U=(np.sin((1-t)*w)*u0[:,None]+np.sin(t*w)*u1[:,None])/np.maximum(np.sin(w),1e-6);P=np.array(q['skullc'])+U*np.array(q['skullr'])
    if hang is not None:P=np.concatenate([P,hang],1)
    l=np.linalg.norm(np.diff(P,axis=1),axis=2);l=np.concatenate([np.zeros((m,1)),np.cumsum(l,1)],1);l/=l[:,-1:];g=np.linspace(0,1,n);o=np.stack([np.stack([np.interp(g,l[i],P[i,:,k]) for k in range(3)],1) for i in range(m)]);o=smooth(o,4);f=lambda x:x.reshape(-1,3).astype(np.float32)
    for r in range(keep):
        e=F.at(f(o)).reshape(m,n);G=F.grad(f(o)).reshape(m,n,3).astype(float);o=o+G*np.maximum(h-e,0)[...,None]*(1. if r<2 else .8)
        o=smooth(o,8 if r<keep-1 else 3)
    e=F.at(f(o)).reshape(m,n,1);G=F.grad(f(o)).reshape(m,n,3).astype(float);R=o-[0,0,-.012];R[...,1]*=.25;U=mix(G,nrm(R),ss(.007,.015,e));T=nrm(np.gradient(o,axis=1))      # which way is out: off the skin, and where it hangs free, away from the neck
    for r in range(6):U=nrm(U-T*(U*T).sum(2,keepdims=True));U[:,1:-1]=.25*U[:,:-2]+.5*U[:,1:-1]+.25*U[:,2:]
    return o,nrm(U)
def dirs(A,y):
    """directions from the azimuth (degrees, 0 ahead, + to their left) and the height on the ball (-1..1)"""
    A=np.radians(A);y=np.broadcast_to(np.asarray(y,float),A.shape);r=np.sqrt(np.maximum(1-y*y,0));return np.stack([np.sin(A)*r,y,np.cos(A)*r],1)
def hang0(q,u1):
    """where the hair leaves the skull: how far from the middle, and in which direction (radians)"""
    P=np.array(q['skullc'])+nrm(u1)*np.array(q['skullr']);return np.hypot(P[:,0],P[:,2]+.008),np.arctan2(P[:,0],P[:,2]+.008)
def clump(A,step,r,k=.45):
    """neighbours lean together: soft pointed bundles instead of a row of fingers"""
    c=np.round(A/step+.35*np.sin(A*.11))*step;return A+(c-A)*k
def style(who,q,F):
    """-> (places of the locks, up, half widths, flat), how thick the cap is"""
    r=np.random.default_rng(WHO.index(who)+3);sc=np.array(q['skullc']);sr=np.array(q['skullr']);yb=lambda y:(y-sc[1])/sr[1]                          # yb: a height in metres as a height on the ball
    if who=='mother':                                                                         # long and full, parted, over the shoulders and down the back, in slow waves
        A=[];lay=[];sd=[]
        for L_,k in((0,19),(1,18),(2,15)):
            for s in(1,-1):a=np.linspace(66,178,k)+r.normal(0,1.6,k);A.append(a);lay.append(np.full(k,L_));sd.append(np.full(k,s))
        A,lay,sd=map(np.concatenate,(A,lay,sd));m=len(A);be=np.radians(np.interp(A,[66,80,100,125,178],[27,44,66,92,140]));px=.13;u0=np.stack([px+sd*.07,np.sin(be),np.cos(be)],1);yt=np.interp(A,[66,95,130,178],[-.012,-.004,.020,.030]);u1=dirs(A*sd,yb(yt));front=(A<102)*1.;Ac=clump(A,15,r,.5);Ae=mix(Ac,np.interp(Ac,[60,108],[43,62]),front);Ae=np.where(front<.5,np.interp(Ac,[96,180],[134,180]),Ae);ye=np.where(front>.5,-.235,-.285+.030*((180-A)/70)**2)+.030*r.random(m)*(1-.5*lay/2)-.006*lay;k=30;t=np.linspace(0,1,k+1)[1:];ph=.9*np.sin(A*.05)+r.normal(0,.22,m)+sd*.6
        y=yt[:,None]+(ye-yt)[:,None]*t;go=ss(-.095,-.185,y);az=mix(A[:,None],Ae[:,None],go)+(5.5*np.sin(-y*44+ph[:,None]))*ss(-.03,-.11,y);r0,a0=hang0(q,u1);w_=np.clip((yt[:,None]-y)/(yt[:,None]+.120),0,1);w_=w_*w_*(3-2*w_)*.5+.5*w_;rad=(r0+(.0080+.0042*lay)*1.12)[:,None]*(1-w_)+(.121+.03*np.maximum(-y-.13,0)+.0035*lay[:,None])*w_+.0042*np.sin(-y*44+ph[:,None]+1.1)*ss(-.03,-.10,y);az=np.radians(az*sd[:,None]);a0=a0+np.round((np.radians(A*sd)-a0)/(2*math.pi))*2*math.pi;az=az+(a0[:,None]-az)*(1-ss(-.012,-.085,y));fl=mix(1.,.86,ss(-.08,-.20,y));H_=np.stack([np.sin(az)*rad,y,np.cos(az)*rad*fl-.008],2)
        n=34;tt=np.linspace(0,1,n);h=(.0075+.0042*lay)[:,None]*np.interp(tt,[0,.05,.16,.7,1],[.45,.95,1.25,.9,.7]);o,U=comb_(q,F,u0,u1,H_,h,n,5);return o,U,.0125+.0035*r.random(m),.46,.0105
    if who in('teen','smallest'):
        te=who=='teen';A=[];lay=[]
        for L_,k in((0,30),(1,28),(2,24)):a=np.linspace(58 if te else 60,302 if te else 300,k)+r.normal(0,1.5,k);A.append(a);lay.append(np.full(k,L_))
        A,lay=map(np.concatenate,(A,lay));m=len(A);A=np.where(A>180,A-360,A);s=np.sign(A);aa=np.abs(A);u0=dirs(A,np.full(m,.80));u1=dirs(A,yb(-.004));k=20;t=np.linspace(0,1,k+1)[1:];Ac=clump(aa,13,r,.32)*s
        ye=(-.094+.012*ss(100,66,aa)+.012*r.random(m)-.004*lay) if te else (-.074+.018*ss(96,64,aa)+.014*ss(120,165,aa)+.006*r.random(m)+.003*lay);y=-.004+(ye[:,None]+.004)*t;az=np.radians(mix(A[:,None],Ac[:,None],ss(.35,1,t)));end=ss(.50,1.,t);r0,a0=hang0(q,u1);a0=a0+np.round((np.radians(A)-a0)/(2*math.pi))*2*math.pi;az=az+(a0[:,None]-az)*(1-ss(0,.6,t));rad=r0[:,None]+.002*ss(0,.4,t)+(.011*end if te else -.018*end**1.3);H_=np.stack([np.sin(az)*rad,y,np.cos(az)*rad-.008],2)
        n=24;tt=np.linspace(0,1,n);h=(.0065+.0048*lay)[:,None]*np.interp(tt,[0,.2,.75,1],[.6,1,1.05,.75]);o,U=comb_(q,F,u0,u1,H_,h,n,5)
        # the fringe: hers to one side, the little one's round
        A2=[];l2=[]
        for L_,k in((0,13),(1,12),(2,9)):A2.append(np.linspace(-60,60,k)+r.normal(0,1.5,k));l2.append(np.full(k,L_))
        A2,l2=map(np.concatenate,(A2,l2));m2=len(A2);x=A2/60;yb_=q['brow'][1][1] if np.ndim(q['brow'][1]) else q['brow'][1]
        if te:Ae=clump(np.clip(A2+26*(1-.6*np.maximum(x,0)),-44,68),17,r,.62);ye2=yb_+.0115-.033*ss(.35,1.,x)-.018*ss(-.65,-1.,x)+.010*np.exp(-((x+.35)/.3)**2)+.0055*r.random(m2);u0=dirs(A2*.9-14,np.full(m2,.90))
        else:Ae=clump(A2*.97+4,14,r,.58);ye2=yb_+.0066-.017*ss(.50,1.,np.abs(x))+.0060*r.random(m2);u0=dirs(A2*.9,np.full(m2,.88))
        u1=dirs(Ae,yb(ye2));h2=(.0050+.0030*l2)[:,None]*np.interp(tt,[0,.2,.7,1],[.6,1,1.10,.85]);o2,U2=comb_(q,F,u0,u1,None,h2,n,5);return np.concatenate([o,o2]),np.concatenate([U,U2]),np.r_[.0118+.0030*r.random(m),.0108+.0030*r.random(m2)],.44,.0075
    if who=='child':                                                                          # short, thick, out of a whorl at the back, the front swept over to one side, the tips a little up
        A=[];lay=[]
        for L_,k in((0,34),(1,30),(2,24),(3,14)):A.append(np.arange(k)*360/k-180+L_*5+r.normal(0,4,k));lay.append(np.full(k,L_))
        A,lay=map(np.concatenate,(A,lay));m=len(A);aa=np.abs(A);wh=nrm(np.array([.22,.86,-.46]));ylow=np.interp(aa,[0,30,52,66,80,100,125,180],[.046,.047,.036,.018,.010,.010,-.030,-.052]);yt=mix(ylow,.112,np.clip(np.array([0,.26,.52,.78])[lay.astype(int)]+(lay>0)*r.uniform(-.15,.15,m),0,.95)*np.interp(aa,[0,40,90,180],[.75,.85,1.,1.]))+.007*r.random(m);fr=ss(70,20,aa);As=A+fr*(-30)+(1-fr)*9*np.sign(A+.01)*0+r.normal(0,4,m);As=clump(As+lay*7,22,r,.70);u1=dirs(As,np.clip(yb(yt),-.97,.97));st=np.interp(lay,[0,1,2,3],[.40,.25,.10,.0]);u0=nrm(wh*(1-st)[:,None]+u1*st[:,None]);fq=(ss(62,34,aa)*(lay<2))[:,None];u0=nrm(u0*(1-fq)+fq*dirs(A+36,np.full(m,.80)+.05*lay))
        n=20;tt=np.linspace(0,1,n);up_=(.0030+.0050*r.random(m))*(1-.6*ss(70,30,aa))*(1-.75*np.exp(-((aa-82)/26)**2));h=((.0055+.0034*lay)*(1-.25*ss(60,30,aa)))[:,None]*np.interp(tt,[0,.25,.7,1],[.5,1,1.1,1.])+up_[:,None]*ss(.55,1.,tt)[None];o,U=comb_(q,F,u0,u1,None,h,n,4);return o,U,.0112+.0042*r.random(m),.42,.0080
    # father: short at the sides, under the cap
    A=[];lay=[]
    for L_,k in((0,40),(1,40),(2,38)):A.append(np.linspace(72,288,k)+r.normal(0,2,k));lay.append(np.full(k,L_))
    A,lay=map(np.concatenate,(A,lay));m=len(A);A=np.where(A>180,A-360,A);aa=np.abs(A);ylow=np.interp(aa,[70,78,86,100,122,150,180],[-.010,-.012,.016,.022,-.020,-.052,-.058]);yt=ylow+.024*lay+.004*r.random(m);u1=dirs(A,np.clip(yb(yt),-.97,.97));u0=dirs(A,np.clip(yb(yt+.046),-.9,.97));n=12;tt=np.linspace(0,1,n);h=(.0042+.0012*lay)[:,None]*np.interp(tt,[0,.25,.75,1],[.5,1,1.,.6]);o,U=comb_(q,F,u0,u1,None,h,n,3);return o,U,.0078+.0022*r.random(m),.42,.0050
def true(B):
    """the distances of a block, measured again as the crow flies (clay only guesses them far from its skin: under a chin, behind a neck)"""
    from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf
    i=B.F<0;return Block(gf(((edt(~i)-edt(i))*B.h+np.where(i,.5,-.5)*B.h).astype(np.float32),1.2),B.lo,B.h)
def hatspace(q,h,X):
    """how far outside of the room under the hat a spot is.  below the edge of the rim everything is free"""
    R,o=hatframe(q,h);p=(X-o)@R.T;r=np.array(q['skullr'])+h['puff']-.0045;y0=h['rim']-.030;t=h['top'];k=np.sqrt((p[:,0]/r[0])**2+(np.maximum(p[:,1],0)/(r[1]+t))**2+(p[:,2]/r[2])**2);return np.minimum((k-1)*r[0],p[:,1]-(y0+.014))
def hairnet(who,q,c,F,H=.0012,fine=1.):
    """cap and locks in one soft piece, with the strands drawn in.  c: the head, F: what the hair lies on.  -> places, directions, triangles, colour factor, s across, t along, 0..1 along, half widths"""
    F=true(F);o,U,W_,flat,cap=style(who,q,F);cl_=lockclay(o,U,W_,flat,k=.0020 if who=='child' else .0030);lo=np.minimum(o.min((0,1))-.016,[-.10,-.07,-.125]);hi=np.maximum(o.max((0,1))+.016,[.10,.135,.10]);B=cl_.field(lo,hi,H);n=B.n;gx=[lo[k]+np.arange(n[k])*H for k in range(3)];up=above(q,*LINE_[who]);G=B.F
    ho=c.field(lo,hi,H);ho=np.where(ho.F<.003,ho.F,np.maximum(ho.F,true(ho).F))
    for i in range(0,n[0],24):                                                                # slab by slab: the cap grows out of the skin and thins out at its edge
        X=np.stack(np.meshgrid(gx[0][i:i+24],gx[1],gx[2],indexing='ij'),-1).reshape(-1,3);d=ho[i:i+24].ravel();near=d<.05;v=np.full(len(X),1.,np.float32);x=X[near];e=up(x);v[near]=np.maximum(d[near]-cap*ss(-.001,.016,e)-.0004,-(e+.0015)*.8);g=G[i:i+24].ravel();k=.0045;h=np.maximum(k-np.abs(g-v),0)/k;g=np.minimum(g,v)-h*h*k*.25
        if who in HATS:z=hatspace(q,HATS[who],X[near]);w=g[near];k=.004;h=np.maximum(k-np.abs(w-z),0)/k;g[near]=np.maximum(w,z)+h*h*k*.25
        g=np.maximum(g,-(d+.0025));G[i:i+24]=g.reshape(G[i:i+24].shape)                       # nothing of it deep in the head
    X,N,I=Block(G,A(*lo),H).net();k=biggest_(X,I);X,N,I=k(X,N,I);s,t,li,T=lockst(X,o,U);L_=np.linalg.norm(np.diff(o,axis=1),axis=2).sum(1)[li];g=np.random.default_rng(1).random(len(o))[li]
    st=fbm(np.stack([s*430,t*9+g*7,0*s],1),2,3);cl2=fbm(np.stack([s*150,t*6+g*9,0*s],1),2,4);X=X+N*((st*.00022+cl2*.00050)*fine)[:,None].astype(np.float32);N2=normals(X,I);N2=N2*np.sign((N2*N).sum()) ;sh=(.88+.24*g)*(1+.22*st)*(1+.20*cl2)*(.86+.28*ss(.15,1.,t/L_));return X,N2,I,sh,s,t,np.clip(t/L_,0,1),(o,U,W_)
def biggest_(X,I):
    """crumbs away"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components as cc
    n=len(X);k=cc(coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),shape=(n,n)),directed=False)[1];c=np.bincount(k);ok=c[k]>400;ix=np.full(n,-1);ix[ok]=np.arange(ok.sum());return lambda X,N,I:(X[ok],N[ok],ix[I[ok[I].all(1)]].astype(np.int32))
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
