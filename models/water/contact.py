"""CONTACT: everything that stands on the lake stands IN it.   see NOTES.md
     from wet import contact,foot,tyre,rim               the truck and the crane have a contact.py too, of another kind: 'wet' is the name that is never mixed up
     q=contact(q,T)                                      last thing before a moment is given to the painter: all its bodies, the truck and lanterns that touch the water get a wet edge
     q=contact(q,T,steps=[(t,x,z,how hard),...])          and rings from every footfall
     q=contact(q,T,feet=f)                               f(T) says where feet are (rows of foot()): it finds out by itself when they move, and lets rings go
     q=contact(q,T,pool=W)                               close shots: the same on true water (model.Pool)
   nothing in the painter is changed.  moments without contact() stay the same dot for dot"""
import os,sys,math,ctypes as ct,subprocess,hashlib,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.environ.get('NIGHTSHOW_ENGINE',os.path.join(HERE,'..','..','nightshow','engine'))) if 'stage2' not in sys.modules else None
import stage2
from stage2 import C,BUILD,P
_p,_i,_f=ct.c_void_p,ct.c_int,ct.c_float;TAU=2*math.pi;A32=lambda a:np.ascontiguousarray(np.asarray(a,np.float32))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def _lib():
    s=os.path.join(HERE,'contact.cpp');o=BUILD+'contact_'+hashlib.md5(open(s,'rb').read()).hexdigest()[:8]+'.so'
    if not os.path.exists(o):t=o+f'.{os.getpid()}';subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-shared','-fPIC','-w','-o',t,s]);os.replace(t,o)
    return ct.CDLL(o)
L_=_lib();L_.cut.argtypes=[_p,_i,_p,_i,_f,_f,_p,_i,_p];L_.widen.argtypes=[_p,_i,_p,_i,_f];L_.nearest.argtypes=[_p,_i,_f,_f,_f,_f,_i,_p];L_.climb.argtypes=[_p,_i,_f,_p];L_.wetline.argtypes=[_p,_i,_i,_p,_p,_i,_f,_f,_f,_p,_i,_i,_i,_i,_i,_p,_i,_p,_p,_f,_p]
CLIMB=.0026;REACH=.105;NEAR=.016
# ------------------------------------------------ what stands there
def foot(x,z,yaw=0.,wide=.10,long=.27,shape='sole',deep=.014,climb=CLIMB):
    """one thing that stands in the water.  yaw turns it like bodies.place (long side along z when 0).  shape: ellipse, sole, box.  deep: metres it is in the water, 0 or less: it is in the air"""
    return dict(x=float(x),z=float(z),yaw=float(yaw),wide=float(wide),long=float(long),shape=shape,deep=float(deep),climb=climb)
def rim(x,z,size,deep=.01,**k):
    """the rim of a paper lantern of this size, floating"""
    return foot(x,z,0.,.53*size,.53*size,'ellipse',deep,**k)
def tyre(x,z,yaw=0.,radius=.47,wide=.31,deep=.02,**k):
    """yaw: the truck's"""
    l=2*math.sqrt(max(radius**2-(radius-max(deep,0))**2,0));return foot(x,z,yaw+math.pi/2,wide,l,'box',deep,**k)
def edge(f,step=.004):
    """points on its outline"""
    e=dict(ellipse=1.,sole=.62,box=.22)[f['shape']];a=np.linspace(0,TAU,max(24,int(1.6*(f['wide']+f['long'])/step)),endpoint=False);c,s=np.cos(a),np.sin(a);u=np.sign(s)*np.abs(s)**e*f['wide']/2;v=np.sign(c)*np.abs(c)**e*f['long']/2
    if f['shape']=='sole':u=u*(1-.16*np.exp(-((v/f['long']+.10)/.16)**2))
    c,s=math.cos(f['yaw']),math.sin(f['yaw']);q=np.stack([f['x']+c*u-s*v,f['z']+s*u+c*v],1);n=np.linalg.norm(np.roll(q,-1,0)-q,axis=1);k=np.maximum((n/step).astype(int),1);return np.concatenate([q[k==1]]+[q[i]+(q[(i+1)%len(q)]-q[i])*np.linspace(0,1,k[i],endpoint=False)[:,None] for i in np.nonzero(k>1)[0]])
def cut(b,y=0.,step=.003,most=60000):
    """where a body cuts the surface: points (n,2)"""
    return cut_(b,y,step,most)[0]
def cut_(b,y=0.,step=.003,most=60000):
    """the same, and how thick it is there (half its middle width)"""
    V,I=b['V'],b['I'];o=np.empty((most,2),np.float32);ap=np.zeros(2,np.float32);n=L_.cut(P(V),V.shape[1],P(I),len(I)//3,y,step,P(o),most,P(ap));return o[:n].copy(),float(2*ap[0]/max(ap[1],1e-6))
def _treads(Q,step):
    """the truck of models/truck: its own wheels cut by the water, block by block of the tread, turned as they are turned"""
    g=getattr(Q.get('own'),'__globals__',{});o=[]
    if 'matrices' not in g or 'model' not in g:return o
    M=g['model']('light' if step>.0022 else 'full');V,I=M.V['wheel'],M.I['wheel'].reshape(-1,3)
    for k,R,t,_ in g['matrices'](Q):
        if k!='wheel':continue
        y=V[:,:3]@R[1].astype(np.float32)+t[1];i=I[(y[I]>0).any(1)&(y[I]<=0).any(1)]
        if not len(i):continue
        u,j=np.unique(i,return_inverse=True);X=A32(V[u,:3]@R.T+t);o.append(cut(dict(V=X,I=j.reshape(-1).astype(np.uint32)),0.,step))
    return [k for k in o if len(k)]
def apart(k,gap=.012):
    """the outlines of one body, one by one: two feet are two things"""
    if len(k)<3:return [k]
    lo=k.min(0);i=((k-lo)/gap).astype(int)+2;m=np.zeros(i.max(0)[::-1]+3,np.uint8);m[i[:,1],i[:,0]]=1;n,L=cv2.connectedComponents(cv2.dilate(m,np.ones((3,3),np.uint8)),connectivity=8);l=L[i[:,1],i[:,0]];return [k[l==c] for c in range(1,n) if (l==c).sum()>2]
# ------------------------------------------------ rings.  every one is one push at one second: nothing depends on what was drawn before
def _m():
    import importlib.util as iu
    if '_water_model' not in sys.modules:s=iu.spec_from_file_location('_water_model',os.path.join(HERE,'model.py'));m=iu.module_from_spec(s);sys.modules['_water_model']=m;s.loader.exec_module(m)
    return sys.modules['_water_model']
class _Bank:
    """tables of rings, all of one picture reckoned together"""
    def __init__(s,depth=.02,n=520,dr=.0025):from scipy.special import j0;s.dr=dr;s.r=np.arange(n)*dr;s.k=np.linspace(4,700,360);k=s.k;s.J=j0(np.outer(s.r,k)).astype(np.float32);s.w=np.sqrt((9.81*k+7.3e-5*k**3)*np.tanh(k*depth));s.dk=k[1]-k[0];s.dead=2*1.5e-6*k*k+.55
    def __call__(s,u,a):u,a=np.asarray(u,float)[:,None],np.asarray(a,float)[:,None];k=s.k[None];q=a**4*k*k/8*np.exp(-(a*k)**2/4)*np.cos(s.w*u)*np.exp(-s.dead*u)*k*s.dk;return -(s.J@q.T.astype(np.float32)).T
_B=[]
def bank():
    if not _B:_B.append(_Bank())
    return _B[0]
def rows(f,T):return [d for d in (f(T) if callable(f) else f)]
def pushes(f,t0,t1,dt=.10,strong=1.):
    """a function f(T) of feet, looked at from t0 to t1: who came down, who was lifted out, who slid.  gives rows (second,x,z,how hard,radius,soft) for steps=.
       reckon it ONCE for a whole shot:  L=pushes(f,0,12)   then   contact(q,T,steps=L)"""
    j0,j1=math.floor(t0/dt),math.floor(t1/dt);S=[f(j*dt) for j in range(j0-1,j1+1)];o=[]
    for a,b,t in zip(S,S[1:],np.arange(j0,j1+1)*dt):
        for p,q in zip(a,b):
            w=.25*(q['wide']+q['long']);i,j=p['deep']>0,q['deep']>0
            if j and not i:u=p['deep']/(p['deep']-q['deep']+1e-9);o.append((t-dt+dt*u,q['x'],q['z'],strong*min(1.,.30+((q['deep']-p['deep'])/dt)/.6),w*.75,0.))
            elif i and not j:u=p['deep']/(p['deep']-q['deep']+1e-9);o.append((t-dt+dt*u,p['x'],p['z'],-.45*strong,w*.70,.05))
            elif i and j:
                v=math.hypot(q['x']-p['x'],q['z']-p['z'])/dt+.6*abs(q['deep']-p['deep'])/dt
                if v>.02:o.append((t-dt*.5,(p['x']+q['x'])/2,(p['z']+q['z'])/2,.55*strong*v/(v+.30)*(1 if int(round(t/dt))%2 else -.55),w*.62,.10))
    return o
def boots(fam,T,where=(0,0,0),yaw=0.,acts=None,only=None,at=None,sink=.013):
    """where the soles of the family of models/family are, as rows of foot(): the same words as family(...).   L=pushes(lambda t:boots(fam,t,...),0,12)"""
    o=[]
    for w,b in fam.bodies_at(T,where,yaw,acts,only,at).items():
        for k in'LR':a,c=b.world(b.p['ank'+k]),b.world(b.p['toe'+k]);d=c-a;h=b.d['h'];y=float(min(c[1]-b.d['J']['toe'+k][1],a[1]-b.d['J']['ank'+k][1]));o.append(foot((a[0]+c[0])/2,(a[2]+c[2])/2,math.atan2(-d[0],d[2]),.11*h,.30*h,'sole',sink-y))
    return o
# ------------------------------------------------ neighbours
def _shared(f):
    """models/truck and models/crane each have a contact.py that paints straight into a picture:  contact(X,D,c,groups,sky,k).  Python keeps only one file called 'contact':
       when theirs has met ours, a picture instead of a moment is handed on, word for word, to their own file"""
    import functools
    @functools.wraps(f)
    def g(q,*a,**k):return _theirs().contact(q,*a,**k) if isinstance(q,np.ndarray) else f(q,*a,**k)
    return g
def _theirs():
    import importlib.util as iu
    if '_paint_contact' not in sys.modules:
        p=[os.path.join(HERE,'..',n,'contact.py') for n in('truck','crane')];s=iu.spec_from_file_location('_paint_contact',next(f for f in p if os.path.exists(f)));m=iu.module_from_spec(s);sys.modules['_paint_contact']=m;s.loader.exec_module(m)
    return sys.modules['_paint_contact']
def hook(*a,**k):return _theirs().hook(*a,**k)
# ------------------------------------------------ the moment
@_shared
def contact(q,T,feet=None,steps=(),pool=None,things=(),bodies=True,truck=True,lanterns=True,sink=.013,line=1.,shade=1.,rings=1.,wet=1.,climb=CLIMB,breath=None,wake=None,size=.09):
    """gives the moment back with a wet edge round all that stands in the water.
       feet    rows of foot() tyre() rim(), or a function of T that gives them (always in the same order).  a function also makes rings where they move
       steps   (second, x, z, how hard 0..1.5): a ring each.  the crane's own rings(...) fit
       bodies  True: cut the true outline out of every body of the moment;  a list of numbers: only those;  False: only what stands in feet
       sink    metres by which bodies that stand on the surface are set down into it (0: they stand deep enough already).  a body whose 'sink' says otherwise keeps its own
       climb   how high the water climbs, metres.  a body may carry its own 'climb': .0009 for a crane's toes, there the line then comes and goes
       line shade rings wet   how strong: the bright line, the dark round it, the rings, the wet band on the body
       pool    a model.Pool: close shots.  things, breath, wake go to Pool.at"""
    q=dict(q);O=[];B=list(q.get('bodies') or []);cm=q.get('cam');eye=None if cm is None else np.asarray(cm[0],float);dot=.0008 if cm is None else 2*math.tan(math.radians(cm[2])/2)/1080 if len(cm)>2 and not hasattr(cm[2],'__len__') else .0005
    if bodies is not False:
        for n,b in enumerate(B):
            if b.get('clear') or b.get('dry') or (bodies is not True and n not in bodies):continue
            y=b['V'][:,1];lo=float(y.min())
            if lo>.6 or float(y.max())<0:continue
            s=b.get('sink',sink)*float(ss(.6,.2,lo))*float(ss(-.10,-.03,lo))
            if s>1e-5 or wet>0:
                V=b['V'].copy();V[:,1]-=s;i=np.nonzero((V[:,1]<.034)&(V[:,1]>-.05))[0]
                if wet>0 and len(i):X=V[i];w=ss(.026,.003,X[:,1]+.005*np.sin(X[:,0]*71+1)+.004*np.sin(X[:,2]*113+X[:,0]*37));V[i,6:9]*=(1-.42*wet*w)[:,None].astype(np.float32)
                b=dict(b,V=V);B[n]=b
            if float(b['V'][:,1].min())<0:
                V=b['V'];d_=1. if eye is None else max(.3,float(np.sqrt(((V[::97,:3]-eye)**2).sum(1).min())));k,th=cut_(b,step=float(np.clip(.55*dot*d_,.0006,.006)))
                if len(k) and np.ptp(k,axis=0).max()<b.get('widest',3.):O.append((k,b.get('climb',climb)*(.10+.90*float(ss(.003,.032,th)))))
    Q=q.get('truck')
    if truck and Q and abs(Q['x'])<1e5:
        c,s=math.cos(Q['yaw']),math.sin(Q['yaw']);dp=Q.get('deep',.02 if Q.get('own') else .012)
        w=_treads(Q,.0006 if eye is None else float(np.clip(.55*dot*max(.3,math.hypot(eye[0]-Q['x'],eye[2]-Q['z'])-2.6),.0008,.006)))
        O+=[(k,climb*1.25) for k in w]                                                                       # models/truck draws the dark and the rings round its tyres by itself; from here comes the glint along the tread
        for x,fr in((1.53,1),(-1.36,0)) if not w else ():
            for z in(-.87,.87):O.append((edge(tyre(Q['x']+c*x-s*z,Q['z']+s*x+c*z,Q['yaw']+(Q.get('steer',0.) if fr else 0.),deep=max(dp,.004))),climb))
    if lanterns and q.get('A') is not None and len(q['A']):
        for r in np.asarray(q['A'],float).reshape(-1,30):
            if -.10*r[12]<r[1]<.012 and r[12]>.02:O.append((edge(rim(r[0],r[2],r[12])),climb*float(ss(.012,.002,r[1]))))
    if feet is not None:
        for f in rows(feet,T):
            if f['deep']>0:O.append((edge(f),f['climb']*float(ss(0,.004,f['deep']))))
    ev=[(t,x,z,r[0] if r else size*.62*(.8+.2*h),.0110*h,r[1] if r else 0.) for t,x,z,h,*r in list(steps)+(pushes(feet,T-1.7,T) if callable(feet) else [])]
    ev=[(T-t,x,z,a,am*rings*float(ss(0,sf,T-t) if sf else 1.)*math.exp(-.7*(T-t))) for t,x,z,a,am,sf in ev if 1e-4<T-t<1.7]
    if B:q['bodies']=B
    if pool is not None:
        x0,z0,S,_=pool.a;ins=lambda k:((k>np.array([x0,z0])+.08*S)&(k<np.array([x0,z0])+.92*S)).all(1)
        E=dict(events=[(T-u,x,z,max(a*.8,.006),am*1.0) for u,x,z,a,am in ev]);o=pool.at(T,E,*things,contacts=[np.concatenate([f,np.full((len(f),1),c)],1) for k,c in O for f in apart(k)],breath=breath,wake=wake)
        for k,v in o.items():q[k]=(list(q.get(k) or [])+v) if k=='bodies' else np.concatenate([np.asarray(q[k]),np.asarray(v)]) if k in('beads','parts') and q.get(k) is not None and len(q[k]) else v
        near=[(k,c) for k,c in O if ins(k).all()];O=[(k,c) for k,c in O if not ins(k).all()];ev=[]
    else:near=[]
    if not O and not ev and not near:return q
    plan=dict(O=O,ev=ev,near=near,line=line,shade=shade,q=q);old=q.get('afterU')
    def arm(U,cu):
        if old:old(U,cu)
        _NOW[:]=[plan]
    q['afterU']=arm;return q
# ------------------------------------------------ between the water and what stands in it: the painter's own water is asked once more for the small piece round the feet, with their waves in it
_NOW=C.__dict__.setdefault('_wet_now',[])                                                                    # one list, even when this file is loaded under two names
def _box(L,pad):return np.concatenate([L.min(0)-pad,L.max(0)+pad])
def _groups(O,ev):
    """what lies close together is reckoned together: (box, outlines, rings)"""
    G=[[_box(f,.13),[(f,c)],[]] for k,c in O for f in apart(k,.05)]
    for e in ev:u,x,z,a,am=e;r=min(.06+2*a+.50*u,.95);G.append([np.array([x-r,z-r,x+r,z+r]),[],[e]])
    k=True
    while k:
        k=False
        for i in range(len(G)):
            for j in range(i+1,len(G)):
                a,b=G[i][0],G[j][0]
                if a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]:G[i]=[np.r_[np.minimum(a[:2],b[:2]),np.maximum(a[2:],b[2:])],G[i][1]+G[j][1],G[i][2]+G[j][2]];G.pop(j);k=True;break
            if k:break
    return G
def _seen(c,b,W,H):
    """the piece of the picture in which a box on the water lies: x0 y0 x1 y1, and how near its nearest spot is"""
    X,Z=np.meshgrid(np.linspace(b[0],b[2],15),np.linspace(b[1],b[3],15));e=np.stack([X.ravel()-c.px,0*X.ravel()-c.py,Z.ravel()-c.pz],1);z=e@[c.fx,c.fy,c.fz];k=z>.05
    if not k.any():return None
    sx=c.cx+c.f*(e@[c.rx,c.ry,c.rz])[k]/z[k];sy=c.cy-c.f*(e@[c.ux,c.uy,c.uz])[k]/z[k];x0,x1,y0,y1=sx.min(),sx.max(),sy.min(),sy.max()
    if not k.all():x0,x1,y1=0,W,H
    x0,y0,x1,y1=max(0,int(x0)-10),max(0,int(y0)-10),min(W,int(x1)+11),min(H,int(y1)+11)
    if x1-x0<3 or y1-y0<3:return None
    i=(sx>-60)&(sx<W+60)&(sy>-60)&(sy<H+60);return x0,y0,x1,y1,float(z[k][i].min() if i.any() else z[k].min())
def _lamps(q,at,most=20):
    """where light comes from: x y z and colour times size.  only the strongest"""
    L=[]
    A=np.asarray(q.get('A') if q.get('A') is not None else [],float).reshape(-1,30)
    if len(A):w=A[:,13]*A[:,29]*A[:,12];L.append(np.concatenate([A[:,:3]+[0,.05,0]*A[:,12:13],np.stack([A[:,16],A[:,17]*.52,A[:,18]*.19],1)*w[:,None]],1)[w>1e-3])
    R=q.get('lights')
    if R is not None and len(R):R=np.asarray(R,float).copy();R[:,3:]*=(2.2/np.sqrt(np.maximum(R[:,3:].sum(1),1e-9)*1.))[:,None];L.append(R)
    if not L:return np.zeros((0,6),np.float32)
    L=np.concatenate(L);L[:,1]=np.maximum(L[:,1],.02);w=L[:,3:].sum(1)/np.sqrt(((L[:,:3]-at)**2).sum(1)+.05);return A32(L[np.argsort(-w)[:most]])
def _go(pl,a,close):
    out,W,H=(a[0],a[2],a[3]) if close else a[:3];c=(a[4] if close else a[5])._obj;w=(a[5] if close else a[6])._obj;q=pl['q'];K=q.get('K',0.)*H/1080;foc=q.get('focus',60.);mc=q.get('maxc',70.)*H/1080
    U=np.ctypeslib.as_array(ct.cast(a[8] if close else a[7],ct.POINTER(ct.c_float)),(int(a[11] if close else a[10]),int(a[10] if close else a[9]),3));sky=np.minimum(U[::24,::24],1.5).reshape(-1,3).mean(0);hor=sky*np.array([1.5,1.05,1.15])+.02
    def paint(D,n,x0,z0,S,crop,r,skip,at,ln=1.,sh=1.,ring=None):
        L=_lamps(q,at);L[:,3:]*=.36;prm=A32([.62*pl['line']*ln,.58*pl['shade']*sh,.66*pl['shade']*sh,.0010,.030,foc,0. if close else K,mc,.10,11.*pl['line']]);sk=A32(np.concatenate([sky*1.15,hor]));L_.wetline(out,W,H,ct.byref(c),P(D),n,x0,z0,S,None if crop is None else P(crop),r[0],r[1],r[2]-r[0],r[3]-r[1],skip,P(L),len(L),P(sk),P(prm),REACH,None if ring is None else P(ring))
    for b,O,ev in _groups(pl['O'],pl['ev']):
        r=_seen(c,b,W,H)
        if r is None:continue
        sz=max(b[2]-b[0],b[3]-b[1])/.90;x0,z0=(b[0]+b[2]-sz)/2,(b[1]+b[3]-sz)/2;fp=r[4]/c.f;n=int(np.clip(sz/max(.8*fp,.0009),96,1280));n=(n//32+1)*32;cell=sz/n;D=np.empty((n,n,4),np.float32);h=np.zeros((n,n),np.float32)
        P_=[np.concatenate([_thin(k,cell*.8),np.full((0,2),0)],0) for k,_ in O];pt=A32(np.concatenate([np.concatenate([k,np.full((len(k),1),cl)],1) for k,(_,cl) in zip(P_,O)])) if O else np.zeros((0,3),np.float32);_near(D,pt,x0,z0,sz,n);lam=max(.0030,1.1*cell);_smooth(D);L_.climb(P(D),n,lam,P(h))
        ring=None
        if ev:
            e=np.array(ev);tb=A32(bank()(e[:,0],e[:,3]));R=np.minimum(.05+2.2*e[:,3]+.55*e[:,0],1.25);m=_m().K_;ring=np.zeros((n,n),np.float32);m.rings(P(ring),n,x0,z0,sz,P(A32(np.stack([e[:,1],e[:,2],R,e[:,4]],1))),len(e),P(tb),tb.shape[1],bank().dr);h+=ring
        G=[np.empty((n>>l,n>>l,3),np.float32) for l in range(5)];gp=(ct.c_void_p*5)(*[g.ctypes.data for g in G]);C.slopes(P(h),n,cell,gp,5);g0=q.get('G');pq=q.get('patch')
        if g0 is not None and pq[3]>4 and pq[0]<b[2] and pq[0]+pq[2]>b[0] and pq[1]<b[3] and pq[1]+pq[2]>b[1]:                                   # the moment's own moving water goes on underneath
            l=int(np.clip(round(math.log2(max(cell/(pq[2]/pq[3]),1))),0,len(g0)-1));s_=g0[l];m=s_.shape[0];k=cell*m/pq[2];z=cv2.warpAffine(s_,np.float32([[k,0,(x0-pq[0]+.5*cell)*m/pq[2]-.5],[0,k,(z0-pq[1]+.5*cell)*m/pq[2]-.5]]),(n,n),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP);u=(x0+(np.arange(n)+.5)*cell-pq[0])/pq[2];v=(z0+(np.arange(n)+.5)*cell-pq[1])/pq[2];f=lambda t:ss(0,.06,t)*ss(1,.94,t);G[0]+=z*(f(v)[:,None]*f(u)[None])[...,None].astype(np.float32)
            for i in range(1,5):G[i][:]=cv2.resize(G[i-1],(n>>i,n>>i),interpolation=cv2.INTER_AREA)
        X0,Y0=max(0,(r[0]-8)//8*8),max(0,(r[1]-8)//8*8);X1,Y1=min(W,r[2]+8),min(H,r[3]+8);cw,ch=X1-X0,Y1-Y0;crop=np.zeros((ch,cw,3),np.float32);C2=type(c).from_buffer_copy(c);C2.cx-=X0;C2.cy-=Y0;w2=type(w).from_buffer_copy(w);w2.x0,w2.z0,w2.size,w2.n=x0,z0,sz,n
        if close:mx,my=a[12],a[13];sp,sn,sl=a[16],a[17],a[18];Ep,EW,EH,es=a[19],a[20],a[21],a[22];Up,Dp,UW,UH=a[8],a[9],a[10],a[11]
        else:mx,my=a[11],a[12];sp,sn,sl=a[15],a[16],a[17];Ep,EW,EH,es=a[18],a[19],a[20],a[21];Up,Dp,UW,UH=a[7],a[8],a[9],a[10]
        E=np.ctypeslib.as_array(ct.cast(Ep,ct.POINTER(ct.c_float)),(5,EH,EW))[:,Y0//8:,X0//8:];E=np.ascontiguousarray(E);_WATER(P(crop),cw,ch,0,ch,ct.byref(C2),ct.byref(w2),Up,Dp,UW,UH,mx+X0,my+Y0,gp,5,sp,sn,sl,P(E),E.shape[2],E.shape[1],es)
        paint(D,n,x0,z0,sz,crop,(X0,Y0,X1,Y1),8,np.array([(b[0]+b[2])/2,0,(b[1]+b[3])/2]),ring=ring)
    if pl['near']:
        for b,O,_ in _groups(pl['near'],[]):
            r=_seen(c,b,W,H)
            if r is None:continue
            sz=max(b[2]-b[0],b[3]-b[1])/.90;x0,z0=(b[0]+b[2]-sz)/2,(b[1]+b[3]-sz)/2;n=int(np.clip(sz/max(1.*r[4]/c.f,.0007),96,1280));cell=sz/n;D=np.empty((n,n,4),np.float32);pt=A32(np.concatenate([np.concatenate([_thin(k,cell*.8),np.full((len(_thin(k,cell*.8)),1),cl)],1) for k,cl in O]));_near(D,pt,x0,z0,sz,n);_smooth(D);paint(D,n,x0,z0,sz,None,r[:4],0,np.array([(b[0]+b[2])/2,0,(b[1]+b[3])/2]),.42,.45)
def _near(D,pt,x0,z0,sz,n):
    pt=A32(np.concatenate([pt,np.zeros((len(pt),1))],1))
    if n<360:return L_.nearest(P(pt),len(pt),REACH,x0,z0,sz,n,P(D))
    m=n//4;E=np.empty((m,m,4),np.float32);k=np.floor(pt[:,:2]/(sz/m*.7)).astype(np.int64);_,i=np.unique(k[:,0]*1000003+k[:,1],return_index=True);e=A32(pt[i]);L_.nearest(P(e),len(e),REACH,x0,z0,sz,m,P(E));L_.nearest(P(pt),len(pt),NEAR,x0,z0,sz,n,P(D));L_.widen(P(D),n,P(E),m,NEAR)
def _smooth(D):
    """the small teeth of an outline cut out of triangles go away, the shape stays"""
    cv2.GaussianBlur(D,(0,0),1.0,D)
def _thin(k,s):
    """not more points than the net can show"""
    if len(k)<40:return k
    q=np.floor(k/s).astype(np.int64);_,i=np.unique(q[:,0]*1000003+q[:,1],return_index=True);return k[i]
if hasattr(C,'_still_water'):_WATER,_WATER2=C._still_water
else:
    _WATER,_WATER2=C.water,getattr(C,'water2',None);C._still_water=(_WATER,_WATER2)
def _water(*a):
    _WATER(*a)
    if _NOW:pl=_NOW.pop();_go(pl,a,False)
def _water2(*a):
    _WATER2(*a)
    if _NOW:pl=_NOW.pop();_go(pl,a,True)
C.water=_water;C.water2=_water2
