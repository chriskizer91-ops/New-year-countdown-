"""clay for sculpt.py: volumes pressed together (sculpt.cpp does the heavy work), nets, colours, how open a spot is"""
import os,ctypes as ct,numpy as np,subprocess,math
HERE=os.path.dirname(os.path.abspath(__file__));WORK=os.environ.get('FAMILY_WORK',HERE+'/../../nightshow/out/family/work')+'/';os.makedirs(WORK,exist_ok=True)
def _lib():
    so,src=WORK+'sculpt.so',HERE+'/sculpt.cpp'
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(src):subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','-w','-o',so+'.new',src]);os.replace(so+'.new',so)
    return ct.CDLL(so)
L=_lib();P=lambda a:a.ctypes.data_as(ct.c_void_p);F_=ct.c_float
A=lambda *v:np.array(v,np.float32)
nrm=lambda v:np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
mix=lambda a,b,t:np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
PR=np.dtype([('type','i4'),('op','i4'),('i0','i4'),('n','i4'),('k','f4'),('p','f4',3)])
def rot(ax,ay=0,az=0):
    """rows are the turned axes; degrees about x, y, z"""
    a,b,c=np.radians([ax,ay,az]);X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]);Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]);return (Z@Y@X).T
def curve(P_,n):
    """a smooth curve through rows (any number of columns), evenly spaced"""
    from scipy.interpolate import PchipInterpolator,CubicSpline
    P_=np.asarray(P_,float);k=np.r_[0,np.cumsum(np.maximum(np.linalg.norm(np.diff(P_[:,:3],axis=0),axis=1),1e-7)**.6)];k/=k[-1];q=np.linspace(0,1,n)
    if len(P_)==2:return P_[0]+(P_[1]-P_[0])*q[:,None]
    return np.c_[CubicSpline(k,P_[:,:3])(q),PchipInterpolator(k,P_[:,3:])(q)] if P_.shape[1]>3 else CubicSpline(k,P_)(q)
class Clay:
    def __init__(s):s.p=[];s.s=[];s.name={}
    def _a(s,t,op,k,st,both,mir):
        st=np.asarray(st,np.float32).reshape(-1,16);s.p.append((t,op,len(s.s),len(st),k,(0,0,0)));s.s+=list(st)
        if both:st=st.copy();mir(st);s.p.append((t,op,len(s.s),len(st),k,(0,0,0)));s.s+=list(st)
    def egg(s,c,r,k=.01,op=0,R=None,both=False):
        R=np.eye(3) if R is None else np.asarray(R);v=np.r_[c,r,R.ravel(),0]
        def m(q):q[:,0]*=-1;q[:,[6,9,12]]*=-1
        s._a(0,op,k,[v],both,m);return s
    def tube(s,pts,k=.01,op=0,n=None,both=False,flat=1.,up=None):
        """pts rows: x y z r [nx ny nz flat].  n: how many stations on a smooth curve through them"""
        q=np.asarray(pts,float)
        if n:q=curve(q,n)
        o=np.zeros((len(q),16));o[:,:4]=q[:,:4]
        if q.shape[1]>=8:o[:,4:8]=q[:,4:8]
        else:o[:,4:7]=up if up is not None else (0,0,1);o[:,7]=flat
        def m(z):z[:,0]*=-1;z[:,4]*=-1
        s._a(1,op,k,o,both,m);return s
    def box(s,c,h,k=.01,op=0,R=None,rd=.005,both=False):
        R=np.eye(3) if R is None else np.asarray(R)
        def m(q):q[:,0]*=-1;q[:,[6,9,12]]*=-1
        s._a(2,op,k,[np.r_[c,h,R.ravel(),rd]],both,m);return s
    def half(s,c,n,k=.002,op=2):v=np.zeros(16);v[:3]=c;v[3:6]=nrm(n);s._a(3,op,k,[v],False,None);return s
    def eye(s,c,a,hu,hl,R,lean=0.,k=.001,op=1,both=True):
        def m(q):q[:,0]*=-1;q[:,[6,9,12]]*=-1
        s._a(4,op,k,[np.r_[c,a,hu,hl,np.asarray(R).ravel(),lean]],both,m);return s
    def cuts(s,Y,k=.01,op=0):
        """a head made of level cuts.  rows of Y, evenly spaced from below: y, half width, front, back, where it is widest, how square in front, behind"""
        Y=np.asarray(Y,float);o=np.zeros((len(Y),16));o[:,:7]=Y;o[:,7]=Y[0,0];o[:,8]=Y[1,0]-Y[0,0];s._a(5,op,k,o,False,None);return s
    def put(s,other,R,o,m=1.):
        """clay made in its own place, set down in this one: rows of R are its axes here, o its nought, m its size.  a mirror: det R < 0"""
        R=np.asarray(R,float)
        for t,op,i0,n,k,_ in other.p:
            st=np.array(other.s[i0:i0+n]).copy();c=st[:,:3]@R*m+o;st[:,:3]=c
            if t==0 or t==2 or t==4:
                st[:,3:6]*=m;B=st[:,6:15].reshape(-1,3,3)@R
                if t==4:pass
                st[:,6:15]=B.reshape(-1,9)
                if t==2:st[:,15]*=m
            elif t==1:st[:,3]*=m;st[:,4:7]=st[:,4:7]@R
            else:st[:,3:6]=st[:,3:6]@R
            s.p.append((t,op,len(s.s),n,k*m,(0,0,0)));s.s+=list(st.astype(np.float32))
        return s
    def arr(s):return np.array(s.p,PR),np.ascontiguousarray(np.array(s.s,np.float32))
    def dist(s,X):p,st=s.arr();X=np.ascontiguousarray(np.asarray(X,np.float32));o=np.empty(len(X),np.float32);L.eval(len(p),P(p),P(st),len(X),P(X),P(o));return o
    def field(s,lo,hi,h):p,st=s.arr();n=(np.ceil((A(*hi)-A(*lo))/h).astype(np.int32)+1);F=np.empty(n,np.float32);l=A(*lo);L.field(len(p),P(p),P(st),P(n),P(l),F_(h),P(F));return Block(F,l,h)
    def mesh(s,lo,hi,h,pull=2):return s.field(lo,hi,h).net(pull)
class Block:
    """a block of distances"""
    def __init__(s,F,lo,h):s.F=np.ascontiguousarray(F);s.lo=lo;s.h=h;s.n=np.array(F.shape,np.int32)
    def net(s,pull=2):
        c=np.zeros(2,np.int32);L.net(P(s.F),P(s.n),P(s.lo),F_(s.h),pull,P(c));X=np.empty((c[0],3),np.float32);Q=np.empty((c[1],4),np.int32);L.net_get(P(X),P(Q));N=s.grad(X);I=tris(Q,X);f=np.cross(X[I[:,1]]-X[I[:,0]],X[I[:,2]]-X[I[:,0]])
        if (f*N[I[:,0]]).sum()<0:I=I[:,::-1].copy()
        return X,N,I
    def at(s,X):X=np.ascontiguousarray(np.asarray(X,np.float32));o=np.empty(len(X),np.float32);L.sample(P(s.F),P(s.n),P(s.lo),F_(s.h),len(X),P(X),P(o),None);return o
    def grad(s,X):X=np.ascontiguousarray(np.asarray(X,np.float32));g=np.empty((len(X),3),np.float32);L.sample(P(s.F),P(s.n),P(s.lo),F_(s.h),len(X),P(X),None,P(g));return g
def tris(Q,X):
    a,b,c,d=Q.T;s=np.linalg.norm(X[a]-X[c],axis=1)<np.linalg.norm(X[b]-X[d],axis=1);return np.where(s[:,None,None],np.stack([np.stack([a,b,c],1),np.stack([a,c,d],1)],1),np.stack([np.stack([a,b,d],1),np.stack([b,c,d],1)],1)).reshape(-1,3).astype(np.int32)
def normals(X,I):
    f=np.cross(X[I[:,1]]-X[I[:,0]],X[I[:,2]]-X[I[:,0]]);N=np.zeros((len(X),3))
    for k in range(3):
        for j in range(3):N[:,j]+=np.bincount(I[:,k],f[:,j],len(X))
    return (N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-20)).astype(np.float32)
def coarser(X,I,target,im=None,tag=None,len_w=1e-3):
    """fewer triangles, same shape.  im: how much each corner matters.  -> which corners stay, triangles"""
    X2=np.ascontiguousarray(X.astype(np.float32));T=np.ascontiguousarray(I.astype(np.int32)).copy();im=np.ones(len(X),np.float32) if im is None else np.ascontiguousarray(np.asarray(im,np.float32));tag=np.zeros(len(X),np.int32) if tag is None else np.ascontiguousarray(np.asarray(tag,np.int32));m=L.coarser(len(X),P(X2),len(T),P(T),P(im),P(tag),int(target),F_(len_w));T=T[:m];u=np.unique(T);ix=np.full(len(X),-1);ix[u]=np.arange(len(u));return u,ix[T].astype(np.int32)
def open_(X,N,I,nd=160,res=900,lo=None,hi=None,bias=.004):
    lo=X.min(0)-.01 if lo is None else A(*lo);hi=X.max(0)+.01 if hi is None else A(*hi);X=np.ascontiguousarray(X.astype(np.float32));N=np.ascontiguousarray(N.astype(np.float32));I=np.ascontiguousarray(I.astype(np.int32));o=np.empty(len(X),np.float32);b=np.empty((len(X),3),np.float32);L.open_(len(X),P(X),P(N),len(I),P(I),nd,res,P(lo.astype(np.float32)),P(hi.astype(np.float32)),F_(bias),P(o),P(b));return o,b
# noise in space, -1..1
_G={}
def noise(p,seed=0):
    if seed not in _G:_G[seed]=np.random.default_rng(seed+77).uniform(-1,1,(32,32,32)).astype(np.float32)
    G=_G[seed];p=np.asarray(p,np.float32);i=np.floor(p).astype(np.int32);f=p-i;f=f*f*f*(f*(f*6-15)+10);x,y,z=[i[...,k]&31 for k in range(3)];X,Y,Z=(x+1)&31,(y+1)&31,(z+1)&31;u,v,w=[f[...,k] for k in range(3)]
    return ((G[x,y,z]*(1-u)+G[X,y,z]*u)*(1-v)+(G[x,Y,z]*(1-u)+G[X,Y,z]*u)*v)*(1-w)+((G[x,y,Z]*(1-u)+G[X,y,Z]*u)*(1-v)+(G[x,Y,Z]*(1-u)+G[X,Y,Z]*u)*v)*w
def fbm(p,o=4,seed=0,g=.5):
    a,s,t=1.,0,0
    for i in range(o):s=s+a*noise(np.asarray(p)*2.03**i+i*5.3,seed+i);t+=a;a*=g
    return s/t
