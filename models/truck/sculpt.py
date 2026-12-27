"""THE TRUCK, from the driving game's own builder to a model whose doors open.
     python3 sculpt.py cut      the game's builder makes the truck fine; the doors are cut loose along their seams and get edges, thickness, hinges, an inner face; the body gets the frames they close into
     python3 sculpt.py bake     how open every spot is and how much of the cabin's light it gets, doors shut and doors open, by rays (Embree); and the light that falls out on the water
     python3 sculpt.py pack     fewer triangles where nobody can tell, never seen ones out, small numbers: truck.npz
   needs once: the Hollow-Creek- repo beside this one (or HOLLOW_CREEK=), node; and in the work folder (nightshow/out/truck, or TRUCK_WORK=) npm/node_modules/meshoptimizer (npm i --prefix npm meshoptimizer) and embree/include, embree/lib (Embree 4)
   own space of the truck (metres): x forward, y up from the ground, z to its right.  u = UC-x runs from the nose to the tail"""
import sys,os,json,re,subprocess,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));WORK=os.environ.get('TRUCK_WORK',ROOT+'/nightshow/out/truck')+'/';RAW=WORK+'raw/';os.makedirs(RAW,exist_ok=True)
SM=dict(DASH=75,VINYL=73,CARPET=74,SEAL=89,PAINTED=103,BOLT=88,BRUSH=78,PLASTIC=101,DOME=110,PUDDLE=111,CHARM=112);UC=2.46;PARTS=['body','low','hood','fl','fr','rl','rr','back','cases','rolls','boards','wheel','brake'];HINGED=['fl','fr','rl','rr','back']
# ------------------------------------------------ the game's builder
def kit(step=.25):
    g=os.environ.get('HOLLOW_CREEK',os.path.dirname(ROOT)+'/Hollow-Creek-')+'/game/';s=open(g+sorted(f for f in os.listdir(g) if f.endswith('.html'))[-1],encoding='utf8',newline='').read();i=s.index('const S2KIT_SRC="')+len('const S2KIT_SRC=');open(WORK+'kit_src.js','w').write(json.JSONDecoder().raw_decode(s[i:])[0]);subprocess.run(['node','--max-old-space-size=8000',HERE+'/kit.js',WORK+'kit_src.js',RAW,str(step)],check=True)
class Soup:
    """loose triangles: p n (k,3,3), c (k,3) colour, m (k,) material"""
    def __init__(s,p,n,c,m):s.p,s.n,s.c,s.m=[np.asarray(a) for a in(p,n,c,m)]
    def __getitem__(s,k):return Soup(s.p[k],s.n[k],s.c[k],s.m[k])
    def __len__(s):return len(s.m)
    def mid(s):return s.p.mean(1)
def join(L):L=[x for x in L if len(x)];return Soup(*[np.concatenate([getattr(x,k) for x in L]) for k in 'pncm'])
def raw(k):
    m=np.fromfile(RAW+k+'.m',np.float32).reshape(-1,3)[:,0].astype(int);n=len(m);return Soup(np.fromfile(RAW+k+'.p',np.float32).reshape(n,3,3).astype(float),np.fromfile(RAW+k+'.n',np.float32).reshape(n,3,3).astype(float),np.fromfile(RAW+k+'.c',np.float32).reshape(n,3,4).mean(1)[:,:3].astype(float),m)
# ------------------------------------------------ a door's own flat picture: a,b across it, d how deep inside the skin
class Map:
    """height of the outer skin over a flat grid"""
    def __init__(s,a0,b0,h,Z):s.a0,s.b0,s.h,s.Z=a0,b0,h,Z
    def __call__(s,a,b):
        x=np.clip((np.asarray(a)-s.a0)/s.h,0,s.Z.shape[0]-1.001);y=np.clip((np.asarray(b)-s.b0)/s.h,0,s.Z.shape[1]-1.001);i,j=x.astype(int),y.astype(int);f,g=x-i,y-j;Z=s.Z;return (Z[i,j]*(1-g)+Z[i,j+1]*g)*(1-f)+(Z[i+1,j]*(1-g)+Z[i+1,j+1]*g)*f
def maps(J):
    H=.004;R=[np.array(r) for r in J['rings']];U=np.array(J['u']);ys=np.arange(.45,2.05,H);Z=np.zeros((len(U),len(ys)))
    for i,p in enumerate(R):
        z=np.full(len(ys),-1.);
        for a,b in zip(p[:-1],p[1:]):
            if a[1]==b[1]:continue
            lo,hi=min(a[1],b[1]),max(a[1],b[1]);k=(ys>=lo)&(ys<=hi);z[k]=np.maximum(z[k],a[0]+(b[0]-a[0])*(ys[k]-a[1])/(b[1]-a[1]))
        ok=z>0;Z[i]=np.interp(ys,ys[ok],z[ok])
    us=np.arange(1.2,4.9,H);Z=np.stack([np.interp(us,U,Z[:,j]) for j in range(len(ys))],1);side=Map(us[0],ys[0],H,Z)
    R=[np.array(r) for r in J['ringsR']];UR=np.array(J['ur']);zs=np.arange(0,.95,H);yr=np.arange(.95,2.05,H);W=np.full((len(zs),len(yr)),UR[0])
    for u,p in zip(UR,R):
        z=np.full(len(yr),-1.)
        for a,b in zip(p[:-1],p[1:]):
            if a[1]==b[1]:continue
            lo,hi=min(a[1],b[1]),max(a[1],b[1]);k=(yr>=lo)&(yr<=hi);z[k]=np.maximum(z[k],a[0]+(b[0]-a[0])*(yr[k]-a[1])/(b[1]-a[1]))
        for i,q in enumerate(zs):W[i,z>=q]=u
    import cv2;W=cv2.GaussianBlur(W,(0,0),.7);return side,Map(0,yr[0],H,W)
class Side:
    def __init__(s,sg,mp):s.sg,s.mp=sg,mp
    def flat(s,p):a,b=UC-p[...,0],p[...,1];return a,b,s.mp(a,b)-s.sg*p[...,2]
    def back(s,a,b,d):return np.stack([UC-a,b+0*a,s.sg*(s.mp(a,b)-d)],-1)
    def mine(s,p):return s.sg*p[...,2]>.3
class Rear:
    sg=1
    def __init__(s,mp):s.mp=mp
    def flat(s,p):a,b=p[...,2],p[...,1];return a,b,s.mp(np.abs(a),b)-(UC-p[...,0])
    def back(s,a,b,d):return np.stack([UC-(s.mp(np.abs(a),b)-d),b+0*a,a],-1)
    def mine(s,p):return p[...,0]<-1.9
class Line:
    """a closed outline: corners rounded, points every step metres, counted so that the door lies to the left"""
    def __init__(s,pts,rad,step=.004):
        P=np.array(pts,float);n=len(P);o=[]
        for i in range(n):
            a,b,c=P[i-1],P[i],P[(i+1)%n];r=rad[i] if hasattr(rad,'__len__') else rad;x,y=a-b,c-b;lx,ly=np.linalg.norm(x),np.linalg.norm(y);x/=lx;y/=ly;h=math.acos(np.clip(x@y,-1,1))
            t=min(r/max(math.tan(h/2),1e-6),.48*lx,.48*ly);k=max(3,int(t/.001)) if t>.002 else 1
            if k==1:o.append(b[None]);continue
            q=np.linspace(0,1,k)[:,None];o.append((1-q)**2*(b+x*t)+2*q*(1-q)*b+q*q*(b+y*t))
        D=np.concatenate(o);D=np.vstack([D,D[:1]]);l=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(D,axis=0),axis=1))]);k,u=np.unique(l,return_index=True);D=D[u]
        m=int(l[-1]/step);t=np.arange(m)/m*l[-1];s.q=np.stack([np.interp(t,k,D[:,0]),np.interp(t,k,D[:,1])],1);A=.5*np.sum(s.q[:,0]*np.roll(s.q[:,1],-1)-np.roll(s.q[:,0],-1)*s.q[:,1])
        if A<0:s.q=s.q[::-1].copy()
        T=np.roll(s.q,-1,0)-np.roll(s.q,1,0);T/=np.linalg.norm(T,axis=1)[:,None];s.N=np.stack([-T[:,1],T[:,0]],1)                                              # N points into the door
        f=int(step/.0005);Q=np.stack([np.interp(np.arange(m*f)/f,np.arange(m+1),np.append(s.q[:,j],s.q[0,j])) for j in(0,1)],1);T=np.roll(Q,-1,0)-np.roll(Q,1,0);T/=np.linalg.norm(T,axis=1)[:,None]
        from scipy.spatial import cKDTree;s.Q,s.QN,s.tree=Q,np.stack([-T[:,1],T[:,0]],1),cKDTree(Q)
    def e(s,a,b):
        """how far inside the outline (metres; outside: minus)"""
        P=np.stack([a,b],-1);d,i=s.tree.query(P.reshape(-1,2));v=((P.reshape(-1,2)-s.Q[i])*s.QN[i]).sum(1);return np.where(np.abs(v)>.5*d,v,np.sign(v+1e-12)*d).reshape(np.shape(a))
def cutline(S,F,L,lv,keep,fine=.007):
    """what of the triangles S lies on one side of the line e=lv.  keep 1: inside, -1: outside"""
    a,b,_=F.flat(S.p);e=(L.e(a,b)-lv)*keep;out=[S[(e>=0).all(1)&(np.abs(e).min(1)>=0)]];c=~(e>=0).all(1);S,e=S[c],e[c];r=lambda q:np.linalg.norm(q.p-np.roll(q.p,1,1),axis=2).max(1)
    # large triangles near the line are quartered until the line is straight within them
    for _ in range(12):
        w=r(S);far=(e.max(1)<-w);S,e,w=S[~far],e[~far],w[~far];big=w>fine
        if not big.any():break
        q=S[big];s_=S[~big];f=lambda x:(lambda A,B,C,ab,bc,ca:np.concatenate([np.stack(t,1) for t in((A,ab,ca),(ab,B,bc),(ca,bc,C),(ab,bc,ca))]))(x[:,0],x[:,1],x[:,2],(x[:,0]+x[:,1])/2,(x[:,1]+x[:,2])/2,(x[:,2]+x[:,0])/2)
        # only edges longer than half the longest are worth it, but quarters keep the code short
        S=join([s_,Soup(f(q.p),f(q.n),np.tile(q.c,(4,1)),np.tile(q.m,4))]) if len(s_) else Soup(f(q.p),f(q.n),np.tile(q.c,(4,1)),np.tile(q.m,4));a,b,_=F.flat(S.p);e=(L.e(a,b)-lv)*keep;ok=(e>=0).all(1);out.append(S[ok]);S,e=S[~ok],e[~ok]
    k=(e>=0).sum(1)
    for n in(1,2):
        T,t=S[k==n],e[k==n]
        if not len(T):continue
        o=np.argmax(t>=0,1) if n==1 else np.argmin(t>=0,1);ix=(o[:,None]+np.arange(3))%3;R=np.arange(len(T))[:,None];p,nn,t=T.p[R,ix],T.n[R,ix],t[R,ix];g=lambda x,i,j:x[:,i]+(x[:,j]-x[:,i])*(t[:,i]/(t[:,i]-t[:,j]))[:,None]
        ab,ac,Nab,Nac=g(p,0,1),g(p,0,2),g(nn,0,1),g(nn,0,2)
        if n==1:out.append(Soup(np.stack([p[:,0],ab,ac],1),np.stack([nn[:,0],Nab,Nac],1),T.c,T.m))
        else:out+=[Soup(np.stack([ab,p[:,1],p[:,2]],1),np.stack([Nab,nn[:,1],nn[:,2]],1),T.c,T.m),Soup(np.stack([ab,p[:,2],ac],1),np.stack([Nab,nn[:,2],Nac],1),T.c,T.m)]
    out=join(out);l=np.linalg.norm(out.n,axis=2,keepdims=True);out.n=out.n/np.maximum(l,1e-9);A=np.linalg.norm(np.cross(out.p[:,1]-out.p[:,0],out.p[:,2]-out.p[:,0]),axis=1);return out[A>1e-10]
def loft(R,col,mat,crease=(),closed=True,mask=None,flip=1.):
    """rows of points (rows, columns, 3) into triangles.  crease: rows where the surface breaks.  col, mat: one, or a function of the middle points"""
    R=np.asarray(R,float);n,m=R.shape[:2];o=[];cr=sorted(set([0,n-1,*[c%n for c in crease]]))
    for a,b in zip(cr[:-1],cr[1:]):
        X=R[a:b+1];dv=np.zeros_like(X);dv[:-1]+=X[1:]-X[:-1];dv[1:]+=X[1:]-X[:-1];du=(np.roll(X,-1,1)-np.roll(X,1,1)) if closed else np.gradient(X,axis=1);N=np.cross(du,dv)*flip;N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12;w=m if closed else m-1;j=np.arange(w);j2=(j+1)%m
        for i in range(b-a):
            for t in((i,j),(i+1,j),(i+1,j2)),((i,j),(i+1,j2),(i,j2)):o.append((np.stack([X[t[k][0],t[k][1]] for k in range(3)],1),np.stack([N[t[k][0],t[k][1]] for k in range(3)],1),j))
    p,nn,jj=[np.concatenate([q[k] for q in o]) for k in range(3)]
    if mask is not None:k=mask[jj];p,nn=p[k],nn[k]
    c=p.mean(1);C=col(c) if callable(col) else np.tile(np.asarray(col,float),(len(p),1));M=mat(c) if callable(mat) else np.full(len(p),mat);S=Soup(p,nn,C,M);A=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);return S[A>1e-10]
def rbox(c,h,r,col,mat,R=np.eye(3),n=5):
    """a box with round edges"""
    h=np.asarray(h,float);r=min(r,h.min()*.98);o=[];t=np.concatenate([np.sin(np.linspace(-np.pi/2,0,n)),np.sin(np.linspace(0,np.pi/2,n))])
    for ax in range(3):
        for sg in(-1,1):
            i,j=(ax+1)%3,(ax+2)%3;g=lambda k:np.concatenate([-h[k]+r+r*np.sin(np.linspace(-np.pi/2,0,n))*1.,h[k]-r+r*np.sin(np.linspace(0,np.pi/2,n))]);A,B=np.meshgrid(g(i),g(j),indexing='ij');P=np.zeros(A.shape+(3,));P[...,ax]=sg*h[ax];P[...,i]=A;P[...,j]=B
            core=np.clip(P,-(h-r),h-r);v=P-core;l=np.linalg.norm(v,axis=-1,keepdims=True);N=v/np.maximum(l,1e-9);X=core+N*r;X=(X@R.T)+c;N=N@R.T;a,b=len(A),len(A[0]);I,K=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij');I,K=I.ravel(),K.ravel()
            for q in(((0,0),(1,0),(1,1)),((0,0),(1,1),(0,1))):o.append((np.stack([X[I+x,K+y] for x,y in q],1),np.stack([N[I+x,K+y] for x,y in q],1)))
    p,nn=np.concatenate([q[0] for q in o]),np.concatenate([q[1] for q in o]);return Soup(p,nn,np.tile(np.asarray(col,float),(len(p),1)),np.full(len(p),mat))
def tube(P,r,col,mat,n=10,closed=False):
    P=np.asarray(P,float);T=(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-12;u=np.array([.31,.87,.38]);A=np.cross(T,u);A/=np.linalg.norm(A,axis=1)[:,None];B=np.cross(T,A);w=np.arange(n)/n*2*np.pi;R=np.stack([P+r*(np.cos(q)*A+np.sin(q)*B) for q in w]);R=np.concatenate([R,R[:1]]);S=loft(R,col,mat,closed=closed);c=np.repeat(P[None],n+1,0);return S
def weld(p,q=2e4):
    k=np.round(p.reshape(-1,3)*q).astype(np.int64);k=(k[:,0]+(1<<20))*(1<<42)+(k[:,1]+(1<<20))*(1<<21)+(k[:,2]+(1<<20));_,i=np.unique(k,return_inverse=True);return i.reshape(-1,3)
def rim_of(S,vec,ok,col,mat):
    """walls from every open edge of S (where ok(mid point)) along vec (k,3) per corner"""
    I=weld(S.p);E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);X=np.concatenate([S.p[:,[0,1]],S.p[:,[1,2]],S.p[:,[2,0]]]);Vv=np.concatenate([vec[:,[0,1]],vec[:,[1,2]],vec[:,[2,0]]]);s=np.sort(E,1);k=s[:,0]*(I.max()+1)+s[:,1];_,inv,cn=np.unique(k,return_inverse=True,return_counts=True);w=(cn[inv]==1)&ok(X.mean(1));A,B=X[w][:,0],X[w][:,1];Va,Vb=Vv[w][:,0],Vv[w][:,1];p=np.concatenate([np.stack([A,B,B+Vb],1),np.stack([A,B+Vb,A+Va],1)]);n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;return Soup(p,np.repeat(n[:,None],3,1),np.tile(np.asarray(col,float),(len(p),1)),np.full(len(p),mat))
lin=lambda h,k=1.:np.array([(int(h[i:i+2],16)/255)**2.2*k for i in(1,3,5)])
PAINT,TRIM=1,13;WHITE=np.ones(3);BLACK=np.array([.02,.02,.021]);CHARV=lin('#3d3a37');G_,R_=.0022,.0035
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def pad(c,X,Y,h,rad,disp,col,mat=84,step=.007):
    """a cushion: a box with soft edges whose front (+t) is quilted.  X: across, Y: along (unit), t = Y x X or so that t looks where X x Y looks; h: half sizes; disp(a,b) metres; col(a,b,t) colours"""
    X,Y=np.asarray(X,float),np.asarray(Y,float);T=np.cross(X,Y);h=np.asarray(h,float);B=np.stack([X,Y,T]);o,mm=[],[]
    def ax(k,fine):
        a=rad*np.sin(np.linspace(-np.pi/2,0,7));f=np.linspace(-(h[k]-rad),h[k]-rad,max(2,int(2*(h[k]-rad)/fine)+1));return np.concatenate([a[:-1]-(h[k]-rad),f,-a[::-1][1:]+(h[k]-rad)])
    for k in range(3):
        for sg in(-1,1):
            i,j=(k+1)%3,(k+2)%3;fi=step if (k==2 and sg>0) else .03;A,B_=np.meshgrid(ax(i,step if i!=2 else .02),ax(j,step if j!=2 else .02),indexing='ij');P=np.zeros(A.shape+(3,));P[...,k]=sg*h[k];P[...,i]=A;P[...,j]=B_;q=np.clip(P,-(h-rad),h-rad);v=P-q;P=q+v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)*rad;P0=P.copy();P[...,2]+=disp(P[...,0],P[...,1])*ss(-.2*h[2],h[2],P[...,2]);n,m=A.shape;I,K=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij');I,K=I.ravel(),K.ravel();w=((0,0),(1,0),(1,1)),((0,0),(1,1),(0,1))
            for q in w:x=np.stack([P[I+a,K+b] for a,b in(q if sg>0 else q[::-1])],1);o.append(x);mm.append((P0[I,K]+P0[I+1,K+1])/2)
    p=np.concatenate(o);I=weld(p,2e5);N=np.zeros((I.max()+1,3));f=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);[np.add.at(N,I[:,z],f) for z in range(3)];N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-20;m=np.concatenate(mm);S=Soup(p@B+c,N[I]@B,col(m[:,0],m[:,1],m[:,2]),np.full(len(p),mat));return S[np.linalg.norm(f,axis=1)>1e-9]
CREAM,COGNAC=np.array([.200,.146,.108]),np.array([.150,.066,.031])
def seats():
    """two armchairs and a bench: quilted, with bolsters"""
    o=[];roll=lambda b,w:.0075*np.sqrt(np.maximum(1-(2*((b/w)%1)-1)**2*.985,0));seam=lambda x,at,d=.007:-d*np.exp(-((np.abs(x)-at)/.0045)**2);u=lambda v:np.asarray(v,float)/np.linalg.norm(v);Z=np.array([0,0,1.])
    def chair(ha,hb,ce,w=.052):return lambda a,b:.034*ss(ce,ce+.055,np.abs(a))*(1-.25*ss(ha-.03,ha,np.abs(a)))+seam(a,ce)+np.where(np.abs(a)<ce,roll(b,w),0)+.012*(1-(b/hb)**2)
    two=lambda ce:lambda a,b,t:np.where(((np.abs(a)<ce)&(t>.02))[:,None],CREAM,COGNAC)
    for z in(-.38,.38):
        Y=u((.996,.085,0));o.append(pad(np.array([-.125,1.135,z]),Z,Y,(.245,.255,.068),.036,chair(.245,.255,.140),two(.140)))
        Y=u((-.285,.958,0));o.append(pad(np.array([-.492,1.430,z]),-Z,Y,(.242,.315,.058),.034,chair(.242,.315,.138),two(.138)))
        o.append(pad(np.array([-.630,1.806,z]),-Z,Y,(.128,.088,.045),.032,lambda a,b:seam(a,.088,.005)+.006*(1-(a/.13)**2),two(.088)))
        for d in(-.055,.055):o.append(tube([[-.575,1.66,z+d],[-.618,1.78,z+d]],.0065,np.array([.55,.55,.57]),5,10))
    ce=lambda a:np.abs(np.abs(a)-.460)-0;mid=lambda a:np.where(np.abs(a)<.235,np.abs(a),np.abs(np.abs(a)-.465))
    def bench(hb):
        def f(a,b):x=mid(a);w=np.where(np.abs(a)<.235,.165,.150);return .020*ss(0,.05,x-w)*(np.abs(a)<.63)+seam(x-w,0.,.006)+seam(np.abs(a)-.235,0.,.012)+np.where(x<w,roll(b,.052),0)+.010*(1-(b/hb)**2)
        return f
    bc=lambda a,b,t:np.where(((mid(a)<np.where(np.abs(a)<.235,.165,.150))&(t>.02))[:,None],CREAM,COGNAC)
    Y=u((.996,.085,0));o.append(pad(np.array([-.985,1.110,0]),Z,Y,(.698,.255,.070),.038,bench(.255),bc));Y=u((-.30,.954,0));o.append(pad(np.array([-1.350,1.400,0]),-Z,Y,(.698,.315,.058),.034,bench(.315),bc))
    for z in(-.465,0,.465):
        o.append(pad(np.array([-1.478,1.785,z]),-Z,Y,(.120,.085,.042),.030,lambda a,b:seam(a,.082,.005)+.006*(1-(a/.13)**2),two(.082)))
        for d in(-.05,.05):o.append(tube([[-1.425,1.64,z+d],[-1.466,1.76,z+d]],.0065,np.array([.55,.55,.57]),5,10))
    return o
def dash():
    """instruments that glow, vents, a radio, a strip of leather; and a paper lantern no bigger than a thumb under the mirror"""
    o=[];D=np.array([.012,.012,.013]);M=np.array([.55,.55,.57]);G=np.array([1.,1.,1.]);T=math.radians(12);R=np.array([[math.cos(T),-math.sin(T),0],[math.sin(T),math.cos(T),0],[0,0,1.]])
    c=np.array([.474,1.272,-.38]);o.append(rbox(c,(.012,.064,.185),.010,D,75,R));e=lambda a,z:c+R@np.array([-.0125,a,z])
    hood=[c+R@np.array([x,y,z]) for x,y,z in((-.050,.072,-.20),(-.058,.082,-.12),(-.060,.086,0),(-.058,.082,.12),(-.050,.072,.20))];q=np.linspace(0,1,33);H=np.array(hood);H=np.stack([np.interp(q,np.linspace(0,1,5),H[:,k]) for k in range(3)],1);o.append(tube(H,.013,D*1.5,75,12));o.append(loft([H,H+[.12,.030,0]],D*1.5,75,closed=False));o.append(loft([H-[0,.012,0],H+[.075,-.002,0]],D,75,closed=False,flip=-1))
    for z,n,at in((-.092,11,-.9),(.092,9,.35)):                                                                                       # two dials: speed and revs
        w=np.linspace(0,2*np.pi,65)[:-1];ring=np.stack([e(.052*math.cos(x),z+.052*math.sin(x)) for x in w]);o.append(tube(ring,.0028,M,5,8,closed=True))
        for k in range(n*2-1):
            x=-2.25+4.5*k/(2*n-2);l=.0075 if k%2==0 else .004;R2=R@np.array([[1,0,0],[0,math.cos(x),-math.sin(x)],[0,math.sin(x),math.cos(x)]]);o.append(rbox(e(.0415*math.cos(x),z+.0415*math.sin(x))+R@np.array([-.0006,0,0]),(.0008,l*.5,.0011 if k%2==0 else .0007),.0006,G,86,R2,n=2))
        R2=R@np.array([[1,0,0],[0,math.cos(at),-math.sin(at)],[0,math.sin(at),math.cos(at)]]);o.append(rbox(e(.017*math.cos(at),z+.017*math.sin(at))+R@np.array([-.003,0,0]),(.0008,.019,.0011),.0006,np.array([1.,.25,.12]),86,R2,n=2));o.append(rbox(e(0,z)+R@np.array([-.003,0,0]),(.003,.006,.006),.0028,D,75,R))
    for k in range(7):o.append(rbox(e(-.030+.0095*k,0),(.0008,.0032,.006+.002*(k%3)),.0006,G*.8,86,R,n=2))
    for z in(-.68,.125,.70):                                                                                                    # vents
        o.append(rbox(np.array([.492,1.222,z]),(.010,.030,.062),.008,D*1.6,75))
        for k in range(5):o.append(rbox(np.array([.480,1.202+.010*k,z]),(.006,.0016,.054),.0012,D*3,101,n=2))
    o.append(rbox(np.array([.496,1.247,-.058]),(.012,.038,.104),.007,D*1.4,75));bars=(3,5,4,7,6,8,5,6,3,4,2)                          # the radio plays
    for k,b in enumerate(bars):
        for m in range(b):o.append(rbox(np.array([.4835,1.227+.0055*m,-.0955+.0078*k]),(.0007,.0020,.0030),.0005,G*(.55+.05*m),86,n=2))
    for z in(-.142,.024):o.append(tube([[.484,1.247,z],[.468,1.247,z]],.012,M*.7,16,24));o.append(rbox(np.array([.468,1.247,z]),(.0015,.0115,.0115),.0014,M*.5,16))
    o.append(rbox(np.array([.493,1.215,.42]),(.005,.022,.175),.0045,COGNAC,84));o.append(rbox(np.array([.503,1.10,.42]),(.004,.052,.19),.0035,D*1.5,75));o.append(rbox(np.array([.496,1.140,.42]),(.004,.006,.03),.003,M,5))
    # the dash is closed at its ends
    q=np.array([(.548,.895),(.529,1.0),(.519,1.05),(.504,1.1),(.489,1.15),(.488,1.2),(.490,1.262),(.518,1.303),(.70,1.323),(.824,1.339),(.905,1.375),(.935,1.372),(.935,.88)]);n=40;t=np.linspace(0,len(q),n*len(q)//4+1)[:-1];i=t.astype(int);f=(t-i)[:,None];q=q[i]*(1-f)+q[(i+1)%len(q)]*f;mid=np.array([.71,1.12]);ring=[mid+(q-mid)*k for k in(1.,.75,.5,.25,.001)]
    for sg in(-1,1):o.append(loft([np.concatenate([x,np.full((len(x),1),sg*(.866 if j else .861))],1) for j,x in enumerate(ring)],np.array([.130,.105,.085]),75,flip=-sg))
    # the little lantern
    y=np.linspace(0,1,22);pr=lambda y:np.where(y<.6,.265+.095*np.sin(1.5708*np.minimum(y/.6,1)),.36*np.sqrt(np.maximum(1-np.clip((y-.6)/.4,0,1)**2.5,0)));w=np.linspace(0,2*np.pi,33)[:-1];k=.062;b=np.array([.10,1.772,.0]);o.append(loft([np.stack([b[0]+k*pr(v)*np.cos(w),b[1]+k*v+0*w,b[2]+k*pr(v)*np.sin(w)],1) for v in y],G,112,flip=-1));o.append(tube([b+[0,k,0],[.125,1.875,0]],.0008,D,101,6))
    return o
def outlines(J):
    U=np.array(J['u']);P=np.array(J['P']);yE=lambda u:np.interp(u,U,P[:,10,1]);B=lambda y:np.interp(y,[.786,1.40,1.955],[2.620,2.6155,2.563]);T=lambda a,b:[(u,float(yE(u))) for u in np.arange(a,b,.02)]
    top=T(1.602,2.55);f=[(1.585,.786),(1.585,1.40)]+top+[(2.563,float(yE(2.563))),(2.6155,1.40),(2.620,.786)];rf=[.04,.012]+[.012]*len(top)+[.022,.05,.03]
    top=T(2.583,3.52);r=[(2.620,.786),(2.6155,1.40),(2.563,float(yE(2.563)))]+top+[(3.537,float(yE(3.537))),(3.565,1.41),(3.565,1.315),(3.50,1.277),(3.39,1.232),(3.31,1.173),(3.255,1.108),(3.213,1.03),(3.18,.92),(3.168,.786)];rr=[.03,.05,.022]+[.012]*len(top)+[.022,.05,.03]+[.05]*6+[.035]
    h=[(0.,1.985),(.38,1.976),(.68,1.950),(.706,1.932),(.752,1.70),(.790,1.52),(.665,1.425),(.655,1.075)];g=h+[(-z,y) for z,y in h[:0:-1]];rg=[.05,.05,.03,.03,.1,.05,.03,.035];return Line(f,rf),Line(r,rr),Line(g,rg+rg[:0:-1]),B
def cut():
    J=json.load(open(RAW+'truck.json'));belt=lambda u:np.interp(u,J['u'],J['belt']);ms,mr=maps(J);LF,LR,LG,Bl=outlines(J);N={};body=[raw('body')];S=body[0];parts={k:[] for k in PARTS}
    c=S.mid();u=UC-c[:,0];old=(S.m==14)&(((np.abs(c[:,2])>.8)&(u>1.48)&(u<3.66)&(c[:,1]<1.43))|((u>4.55)&(np.abs(c[:,2])<.78)));S=S[~old]                                          # the painted seams go, real ones come
    doors=[(('fl','fr')[sg>0],Side(sg,ms),LF) for sg in(-1,1)]+[(('rl','rr')[sg>0],Side(sg,ms),LR) for sg in(-1,1)]+[('back',Rear(mr),LG)]
    def lift(S,F,L,ei,eo,dm=.03,inner=False):
        """takes what lies inside the outline out of S.  returns (door's, rest)"""
        p=S.p;a,b,d=F.flat(p);w=F.mine(S.mid())&(np.abs(d)<dm).all(1);x=S[w];rest=S[~w]
        if not len(x):return x,rest
        return cutline(x,F,L,ei,1),join([rest,cutline(x,F,L,-eo,-1)])
    skin={}
    for k,F,L in doors:skin[k],S=lift(S,F,L,G_+R_,G_+R_)
    parts['body'].append(S)
    # ---- inside: the panel is cut with the doors, its fittings go along whole
    cab=raw('hd_cabin');P_=J['parts']['hd_cabin'];keep=np.ones(len(cab),bool);card={k:[] for k in('fl','fr','rl','rr','back')};FR={k:(F,L) for k,F,L in doors}
    for a,b,w in P_:
        q=cab[slice(a,b)];p=q.p.reshape(-1,3);lo,hi=p.min(0),p.max(0);u0,u1=UC-hi[0],UC-lo[0];one=lo[2]*hi[2]>0;sg=1 if lo[2]>0 else -1
        if w=='seat' and q.m[0]!=75 or q.m[0]==86 or (b-a in(24,1612) and lo[0]>.4):keep[a:b]=False;continue                   # chairs and instruments of our own
        if not one:continue
        if b-a==3120 and u0<1.6 and u1>4.5:                                                                                         # the long side panel
            keep[a:b]=False
            for k in(('fl','rl') if sg<0 else ('fr','rr')):
                F,L=FR[k];x=cutline(q,F,L,.028,1);card[k].append(x);q=cutline(q,F,L,.0,-1)
            c=q.mid();u=UC-c[:,0];parts['body'].append(q[~((c[:,1]<.80)&(u>1.56)&(u<3.20))])
        elif lo[1]>1.05 and hi[1]<1.30 and min(abs(lo[2]),abs(hi[2]))>.80 and u0>1.6 and u1<3.6:                                      # stone insert, arm rest, pull
            keep[a:b]=False;k=('f' if u0<2.6 else 'r')+('r' if sg>0 else 'l');card[k].append(q if b-a==888 else cutline(q,*FR[k],.03,1))
        elif b-a==60:cab.p[a:b,:,2]-=sg*.035                                                                                          # pillar covers: a little further in, behind the door's frame
    parts['body'].append(cab[keep])
    tr=raw('hd_trim');keep=np.ones(len(tr),bool);home={}
    for a,b,w in J['parts']['hd_trim']:
        p=tr.p[a:b].reshape(-1,3);lo,hi=p.min(0),p.max(0);u0,u1=UC-hi[0],UC-lo[0];sd='r' if lo[2]+hi[2]>0 else 'l';k=None
        if w=='hdMirrors':k='f'+sd
        elif w=='hdHandles':k=('f' if u0<2.6 else 'r')+sd
        elif w=='hdWipers' and u0>4:k='back'
        elif w in('cwRack','cap') and lo[1]>2.12 and u0>2.88 and hi[1]<2.46:
            if u0>3.75 and u1<4.45:k='cases'
            elif u1<3.97:k='boards' if min(abs(lo[2]),abs(hi[2]))>.69 else 'rolls'
        if k:keep[a:b]=False;parts[k].append(tr[slice(a,b)])
    parts['body'].append(tr[keep])
    ex=raw('hd_extras');keep=np.ones(len(ex),bool)
    for a,b,w in J['parts']['hd_extras']:
        p=ex.p[a:b].reshape(-1,3);lo,hi=p.min(0),p.max(0);u0,u1=UC-hi[0],UC-lo[0];k=None
        if lo[1]>1.40 and hi[1]>1.9 and u0>1.7 and u1<3.55 and lo[2]*hi[2]>0:k=('f' if u0<2.5 else 'r')+('r' if lo[2]>0 else 'l')
        elif u0>4.6 and abs(lo[2])<.6 and lo[1]>1.08 and hi[1]<1.9:k='back'
        if k:keep[a:b]=False;parts[k].append(ex[slice(a,b)])
    parts['body'].append(ex[keep]);tl=raw('hd_tail');keep=np.ones(len(tl),bool)
    for a,b,w in J['parts']['hd_tail']:
        p=tl.p[a:b].reshape(-1,3);lo,hi=p.min(0),p.max(0)
        if lo[1]>1.07 and max(abs(lo[2]),abs(hi[2]))<.6:keep[a:b]=False;parts['back'].append(tl[slice(a,b)])
    parts['body'].append(tl[keep]);parts['body']+=[raw(k) for k in('hd_arches','hd_flares','hd_face')];parts['low']+=[raw(k) for k in('under','bay_bay','bay_liner')];parts['hood']+=[raw('hood'),raw('hd_hood')];parts['wheel'].append(raw('wheel'));parts['brake'].append(raw('brake'))
    # ---- edges, thickness, frames
    for k,F,L in doors:
        q,N=L.q,L.N;a,b=q[:,0],q[:,1];gate=k=='back';be=belt(a) if not gate else np.full(len(a),9.);hi=ss(-.004,.03,b-be) if not gate else np.full(len(a),1.);at=lambda e,d:F.back(q[:,0]+N[:,0]*e,q[:,1]+N[:,1]*e,d*np.ones(len(a)));fl=F.sg*(1. if not gate else -1.)
        shared=(np.abs(a-Bl(b))<.004)&(b>.80)&(b<1.945) if not gate else np.zeros(len(a),bool);low=lambda x,y:x*(1-hi)+y*hi
        t=np.clip((b-.722)/(be-.035-.722),0,1);pd=np.where(b<be-.035,.035+.035*np.exp(-((b-1.062)/.04)**2)+.02*(1-t),.036)+.0012 if not gate else np.full(len(a),.046);ei=low(.028,.0085) if not gate else .014
        ph=np.linspace(0,np.pi/2,6)[1:];black=lambda c:((c[:,1]>belt(UC-c[:,0])+.004)|(c[:,1]<.842))&(not gate);col=lambda c:np.where(black(c)[:,None],BLACK,WHITE);mat=lambda c:np.where(black(c),TRIM,PAINT)
        rows=[at(G_+R_+.0008,.0002)]+[at(G_+R_*(1-math.sin(x)),R_*(1-math.cos(x))) for x in ph]+[at(G_,.018),at(G_,.0315),at(G_+.0008,.0332),at(G_+.0025,.034)];parts[k].append(loft(rows,col,mat,flip=fl))
        face=[at(G_+.0025,.034),at(ei,.034)];parts[k].append(loft(face,col,mat,flip=fl));wall=[at(ei,.034),at(ei,pd)];up=lambda c:c[:,1]>belt(UC-c[:,0])+.004;parts[k].append(loft(wall,lambda c:np.where(up(c)[:,None],BLACK,CHARV),lambda c:np.where(up(c),TRIM,73),flip=fl))
        parts[k].append(skin[k])
        # the body's frame
        e2=low(.024,.007) if not gate else .012;d3=low(.10,.062) if not gate else .085;rows=[at(-G_-R_-.0008,.0002)]+[at(-G_-R_*(1-math.sin(x)),R_*(1-math.cos(x))) for x in ph]+[at(-G_,.022),at(-G_,.043),at(-G_+.001,.0445),at(-G_+.003,.045)]
        lowc=lambda c:(c[:,1]<.842)&(not gate);parts['body'].append(loft(rows,lambda c:np.where(lowc(c)[:,None],BLACK,WHITE),lambda c:np.where(lowc(c),TRIM,PAINT),mask=~shared,flip=-fl))
        sh=shared
        def two(rows,cr=()):                                                                                                       # the pillar between two doors is black, the rest is painted
            for m_,c_,t_ in((sh,BLACK,TRIM),(~sh,WHITE,PAINT)):parts['body'].append(loft(rows,c_,t_,crease=cr,mask=m_,flip=-fl))
        two([at(-G_+.003,.045),at(e2,.046)]);two([at(e2,.046),at(np.asarray(e2)+.002,.049),at(np.asarray(e2)+.002,d3)])
        end=at(np.where(sh,-.001,low(-.03,-.003) if not gate else -.010),d3)
        if not gate:bot=(b<.83)&(np.abs(N[:,1])>.5);x=at(np.asarray(e2)+.002,d3);x[:,1]=np.where(bot,.742,x[:,1]);end=np.where(bot[:,None],x,end)
        two([at(np.asarray(e2)+.002,d3),end])
        # rubber all round, on the body's face
        r=low(.0062,.0036) if not gate else .006;ec=low(.012,.0028) if not gate else .004;w=np.linspace(-np.pi*.5,np.pi*.5,7);parts['body'].append(loft([at(ec+r*np.sin(x),.0455-r*1.7*np.cos(x)) for x in w],BLACK*.8,SM['SEAL'],flip=-fl))
        # ---- the inner face of frame and tailgate: the skin again, a hand deep
        s_=skin[k];c=s_.mid();fa,fb,fd=F.flat(s_.p);w=np.isin(s_.m,[PAINT,TRIM])&(np.abs(fd)<.0035).all(1)
        if not gate:w&=(c[:,1]>belt(UC-c[:,0])+.004)
        x=cutline(s_[w],F,L,.0085 if not gate else .014,1);dp=.036 if not gate else .046;fa,fb,fd=F.flat(x.p);y=F.back(fa,fb,np.full(fa.shape,dp));inn=Soup(y,-x.n,np.tile(BLACK if not gate else CHARV*1.3,(len(x),1)),np.full(len(x),TRIM if not gate else 73));parts[k].append(inn)
        vec=y-x.p;e_=lambda m:(lambda f:L.e(f[0],f[1]))(F.flat(m));parts[k].append(rim_of(x,vec,lambda m:(e_(m)>.0125)&((m[:,1]>belt(UC-m[:,0])+.010)|gate),BLACK,TRIM))
        parts[k]+=card.get(k,[])
    # ---- small things on the doors and frames
    met=np.array([.55,.55,.56])
    for k,F,L in doors[:4]:
        f=k[0]=='f';sg=F.sg;ur=2.617 if f else 3.40
        if f:
            parts[k].append(rbox(F.back(np.array(2.10),np.array(.905),np.array(.066)),(.27,.052,.013),.012,CHARV,73));parts[k].append(rbox(F.back(np.array(2.10),np.array(.945),np.array(.0745)),(.255,.012,.004),.0035,CHARV*.5,73))
            c=F.back(np.array(1.755),np.array(.945),np.array(.068));w=np.linspace(0,2*np.pi,49)[:-1];parts[k].append(tube(np.stack([c[0]+.072*np.cos(w),c[1]+.072*np.sin(w),c[2]+0*w],1),.006,CHARV*.8,101,closed=True))
            for j in range(-6,7):h=math.sqrt(max(.068**2-(j*.0105)**2,0));parts[k].append(rbox(c+[j*.0105,0,sg*.004],(.0022,h,.0035),.002,CHARV*.6,101,n=2))
        y=1.14;p=F.back(np.array(ur+(.012 if f else 0)),np.array(y),np.array(.055))
        if f:                                                                                                                       # latch and striker on the pillar edge
            parts[k].append(rbox(F.back(np.array(2.6125),np.array(y),np.array(.019)),(.0022,.034,.011),.002,met*.5,16));parts['body'].append(tube([F.back(np.array(2.605),np.array(y+dy),np.array(d)) for dy,d in((.02,.047),(.02,.03),(.012,.026),(-.012,.026),(-.02,.03),(-.02,.047))],.0035,met,16,8))
        for y in(.97,1.27):                                                                                                         # hinges
            a0=1.585 if f else 2.6165;parts['body'].append(rbox(F.back(np.array(a0+.010),np.array(y),np.array(.0415)),(.016,.026,.0045),.003,WHITE,PAINT))
        parts[k].append(rbox(F.back(np.array(2.10 if f else 2.90),np.array(.822),np.array(.0585)),(.030,.008,.004),.003,np.array([.9,.9,.85]),SM['PUDDLE']))
    # ---- the plate: raised letters, five dots by seven
    GL={'N':['10001','11001','10101','10011','10001','10001','10001'],'O':['01110','10001','10001','10001','10001','10001','01110'],'I':['111','010','010','010','010','010','111'],'Z':['11111','00001','00010','00100','01000','10000','11111'],'2':['01110','10001','00001','00110','01000','10000','11111'],'0':['01110','10001','10011','10101','11001','10001','01110'],'7':['11111','00001','00010','00100','01000','01000','01000'],' ':['00']*7}
    TX='NOIZ 2027';u_=.0058;w_=sum(len(GL[c][0])+1 for c in TX)-1;z=.5*w_*u_*(-1)
    for c in TX:                                                                                                                    # read from behind: from -z to +z
        g=GL[c]
        for r,row in enumerate(g):
            y=1.157+(3-r)*u_;x=-2.3555+(y-1.117)*.095
            for m_ in re.finditer('1+',row):l=m_.end()-m_.start();parts['back'].append(rbox(np.array([x-.0008,y,z+(m_.start()+l/2)*u_]),(.0016,u_*.5,l*u_*.5),.0007,np.array([.02,.018,.03]),101,n=2))
        z+=(len(g[0])+1)*u_
    parts['body']+=seats()+dash()
    # ---- lamps under the roof
    for u,h in((2.44,(.030,.0055,.085)),(3.30,(.036,.0055,.060)),(4.25,(.028,.0055,.050))):
        yt=float(np.interp(u,J['u'],np.array(J['P'])[:,13,1]))-.047;parts['body'].append(rbox(np.array([UC-u,yt-.003,0.]),np.array(h)+[.012,.004,.012],.007,lin('#7a746b'),101));parts['body'].append(rbox(np.array([UC-u,yt-.0105,0.]),h,.005,np.array([.9,.88,.8]),SM['DOME']))
    o={}
    for k,v in parts.items():
        S=join(v);bad=~np.isfinite(S.p).all((1,2));S=S[~bad];print(k,len(S),'triangles',flush=True)
        for q in 'pncm':o[k+'_'+q]=getattr(S,q).astype(np.float32 if q!='m' else np.uint8)
    np.savez(WORK+'cut.npz',**o);print('together',sum(len(o[k+'_m']) for k in parts),'and three more wheels')
# ------------------------------------------------ rays
def hinge(k):
    """where a door turns and which way (+1: about y)"""
    return ([UC-4.600,1.978,0.],[0,0,1.]) if k=='back' else ([UC-(1.63 if k[0]=='f' else 2.663),0,(1 if k[1]=='r' else -1)*.903],[0,1. if k[1]=='r' else -1.,0])
OPEN=dict(fl=62,fr=62,rl=65,rr=65,back=86)
def swing(k,p,n,a):
    o,x=hinge(k);t=math.radians(OPEN[k]*a);c,s=math.cos(t),math.sin(t);R=np.array([[c,s,0],[-s,c,0],[0,0,1]]) if k=='back' else np.array([[c,0,x[1]*s],[0,1,0],[-x[1]*s,0,c]]);return ((p-o)@R.T+o).astype(np.float32),(n@R.T).astype(np.float32)
WH=[(UC-.93,1),(UC-.93,-1),(UC-3.82,1),(UC-3.82,-1)]
def lib():
    import ctypes as ct;E=WORK+'embree/';so=WORK+'bake.so'
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(HERE+'/bake.cpp'):subprocess.run(['g++','-O3','-march=native','-shared','-fPIC','-w','-I'+E+'include',HERE+'/bake.cpp','-L'+E+'lib','-lembree4','-Wl,-rpath,'+E+'lib','-o',so],check=True)
    C=ct.CDLL(so);C.threads(int(os.environ.get('THREADS',2)));p=ct.c_void_p;l=ct.c_long;C.scene.argtypes=[p,l,p,l];C.open_.argtypes=[p,p,l,p];C.lamp.argtypes=[p,p,l,p,ct.c_int,p];C.gather.argtypes=[p,p,l,p,p];C.seen.argtypes=[p,p,l,p,ct.c_int,p];return C
Pt=lambda a:a.ctypes.data
def index(S):
    """loose triangles -> corners shared by all that agree there"""
    n=S.n/np.maximum(np.linalg.norm(S.n,axis=2,keepdims=True),1e-9);k=np.concatenate([np.round(S.p.reshape(-1,3)*2e4),np.round(n.reshape(-1,3)*60),np.repeat(np.round(S.c*400),3,0),np.repeat(S.m[:,None],3,0)],1).astype(np.int32);k=np.ascontiguousarray(k);v=k.view([('',k.dtype)]*k.shape[1]).ravel();_,first,inv=np.unique(v,return_index=True,return_inverse=True);I=inv.reshape(-1,3);ok=(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,2]!=I[:,0]);return dict(p=S.p.reshape(-1,3)[first].astype(np.float32),n=n.reshape(-1,3)[first].astype(np.float32),c=np.repeat(S.c,3,0)[first].astype(np.float32),m=np.repeat(S.m,3)[first].astype(np.uint8),i=I[ok].astype(np.uint32))
def finer(M,l=.035,rounds=7,by=None):
    """cuts long edges in the middle, so that light has corners to lie on"""
    for _ in range(rounds):
        I=M['i'].astype(np.int64);n=len(M['p']);E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);L=np.linalg.norm(M['p'][E[:,0]]-M['p'][E[:,1]],axis=1);h=L>l
        if by:h&=(np.abs(by[0][E[:,0]]-by[0][E[:,1]])>by[1])|((np.abs(by[2][E[:,0]]-by[2][E[:,1]])>by[3])&(L>2*l))
        if not h.any():break
        s=np.sort(E,1);k=s[:,0]*n+s[:,1];u,first,inv=np.unique(k[h],return_index=True,return_inverse=True);new=np.full(len(k),-1);new[h]=n+inv;e=s[h][first]
        q=(M['n'][e[:,0]]+M['n'][e[:,1]]);q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9);M['p']=np.concatenate([M['p'],(M['p'][e[:,0]]+M['p'][e[:,1]])/2]);M['n']=np.concatenate([M['n'],q]);M['c']=np.concatenate([M['c'],M['c'][e[:,0]]]);M['m']=np.concatenate([M['m'],M['m'][e[:,0]]]);M['one']=np.concatenate([M['one'],M['one'][e[:,0]]]);x=new.reshape(3,-1).T;o=[];c=(x>=0).sum(1);o.append(I[c==0])
        for r in range(3):                                                                                                          # one edge, or all but one
            a,b,d=I[:,r],I[:,(r+1)%3],I[:,(r+2)%3];ab,bd,da=x[:,r],x[:,(r+1)%3],x[:,(r+2)%3];w=(c==1)&(ab>=0);o+=[np.stack([a,ab,d],1)[w],np.stack([ab,b,d],1)[w]];w=(c==2)&(da<0);o+=[np.stack([ab,b,bd],1)[w],np.stack([a,ab,bd],1)[w],np.stack([a,bd,d],1)[w]]
        w=c==3;a,b,d=I[w].T;ab,bd,da=x[w].T;o+=[np.stack(t,1) for t in((a,ab,da),(ab,b,bd),(da,bd,d),(ab,bd,da))];M['i']=np.concatenate(o).astype(np.uint32)
    return M
def around(M,opens,glass=False):
    """everything that stands in the way, with the doors so far open; and where each part's corners begin"""
    p,i,n,at=[],[],0,{}
    for k in PARTS:
        q=M[k];see=np.isin(q['m'],SEE)[q['i'][:,0]] if not glass else np.zeros(len(q['i']),bool);reps=WH if k in('wheel','brake') else [None]
        for r in reps:
            x=q['p']
            if r is not None:x=(x*[r[1],1,r[1]]+[r[0],.47,.87*r[1]]).astype(np.float32)
            elif k in HINGED:x,_=swing(k,x,q['n'],opens[HINGED.index(k)])
            at.setdefault(k,n);p.append(x);i.append(q['i'][~see]+n);n+=len(x)
    return np.ascontiguousarray(np.concatenate(p),np.float32),np.ascontiguousarray(np.concatenate(i),np.uint32),at
SEE=[2,3,70,108,97,91]                                                                                                               # what one can see through
ALB={1:.63,2:.0,5:.55,13:.05,14:.07,12:.10,95:.03,89:.03}
def bake():
    import time;t0=time.time();Z=np.load(WORK+'cut.npz');C=lib();M={k:index(Soup(*[Z[k+'_'+q].astype(np.float64) if q!='m' else Z[k+'_m'] for q in 'pncm'])) for k in PARTS};print('fine',sum(len(M[k]['i'])*(4 if k in('wheel','brake') else 1) for k in PARTS),'triangles, drawn')
    shut_,wide=[0]*5,[1]*5
    J=json.load(open(RAW+'truck.json'));LP=[]
    for u,hx,hz,w in((2.44,.030,.085,1.),(3.30,.036,.060,.95),(4.25,.028,.050,.8)):LP.append([UC-u,float(np.interp(u,J['u'],np.array(J['P'])[:,13,1]))-.047-.0175,0,hx,hz,w,0,0])
    LP=np.ascontiguousarray(LP,np.float32)
    # who can never be seen goes; who is seen from behind is turned round; who is seen from both sides is made twice
    C.fan(56);eyes=np.array([(UC-u,y,z) for u in(2.0,2.45,2.9,3.4,3.9,4.3) for y in(1.25,1.5,1.72) for z in(-.45,0,.45)],np.float32)
    def tri(x,q):T=x[q['i']];N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);return T,(N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-20)).astype(np.float32)
    cnt={k:np.zeros((len(M[k]['i']),2),np.int64) for k in PARTS}
    for k in PARTS:                                                                                                                 # corners run round the way the surface looks
        q=M[k];_,N=tri(q['p'],q);w=(N*q['n'][q['i']].sum(1)).sum(1)<0;q['i'][w]=q['i'][w][:,::-1]
    for st in(shut_,wide):
        p,i,at=around(M,st);C.scene(Pt(p),len(p),Pt(i),len(i))
        for k in PARTS:
            q=M[k];x=(q['p']+[WH[0][0],.47,.87]).astype(np.float32) if k in('wheel','brake') else p[at[k]:at[k]+len(q['p'])];T,N=tri(x,q)
            for w in((1/3,1/3,1/3),(.8,.1,.1),(.1,.8,.1),(.1,.1,.8)):c=np.ascontiguousarray(np.einsum('kij,i->kj',T,np.array(w)),np.float32);o=np.zeros((len(c),2),np.int32);C.seen(Pt(c),Pt(np.ascontiguousarray(N)),len(c),Pt(eyes),len(eyes),Pt(o));cnt[k]+=o
    for k in PARTS:
        q=M[k];see=np.isin(q['m'],SEE)[q['i'][:,0]];f,b=cnt[k].T;top=np.maximum(f,b);F_=((f>0)&(f>.03*top))|see;B_=(b>0)&(b>.03*top)&~see;n=len(q['p'])
        # a sliver may be missed by the counting although its neighbours are seen: one ring round what is seen stays too
        for w in(F_,B_):v=np.zeros(n,bool);v[q['i'][w].ravel()]=True;w|=v[q['i']].any(1)&~see
        twice=F_&B_
        a=q['i'][F_];z=q['i'][B_][:,::-1]+n;q.update(p=np.concatenate([q['p']]*2),n=np.concatenate([q['n'],-q['n']]),c=np.concatenate([q['c']]*2),m=np.concatenate([q['m'],np.where(q['m']==PAINT,127,q['m']) if k not in('wheel','brake') else q['m']]))
        # a mirror's shell drawn inside out is still a painted shell: only where the front is seen too is the back an inside
        only=B_&~F_;zz=q['i'][only][:,::-1]+2*n;q.update(p=np.concatenate([q['p'],q['p'][:n]]),n=np.concatenate([q['n'],-q['n'][:n]]),c=np.concatenate([q['c'],q['c'][:n]]),m=np.concatenate([q['m'],q['m'][:n]]));one=np.zeros(3*n,np.uint8)
        q['i']=np.concatenate([a,z[twice[B_]],zz]);one[q['i'][:len(a)][twice[F_]].ravel()]=1;one[z[twice[B_]].ravel()]=2;q['one']=one;u,inv=np.unique(q['i'],return_inverse=True);q['i']=inv.reshape(-1,3).astype(np.uint32);print(k,'front',int(F_.sum()),'both',int(twice.sum()),'back only',int(only.sum()))
        for a in('p','n','c','m','one'):q[a]=q[a][u]
        if k not in('wheel','brake'):finer(q,.10 if k=='low' else .045)
    # finer where light changes quickly
    C.fan(96)
    for r in range(5):
        p,i,at=around(M,shut_);C.scene(Pt(p),len(p),Pt(i),len(i));more=0
        for k in PARTS:
            if k in('wheel','brake','low'):continue
            q=M[k];x=np.ascontiguousarray(q['p'],np.float32);a=np.zeros(len(x),np.float32);e=np.zeros(len(x),np.float32);C.open_(Pt(x),Pt(np.ascontiguousarray(q['n'],np.float32)),len(x),Pt(a));C.lamp(Pt(x),Pt(np.ascontiguousarray(q['n'],np.float32)),len(x),Pt(LP),len(LP),Pt(e));n0=len(x);finer(q,.009,1,(np.sqrt(a+.04),.16,np.sqrt(e+.03),.26));more+=len(q['p'])-n0
        print('finer by',more,'corners',int(time.time()-t0),'s',flush=True)
        if more<15000:break
    print('seen',sum(len(M[k]['i']) for k in PARTS),'triangles',sum(len(M[k]['p']) for k in PARTS),'corners',int(time.time()-t0),'s',flush=True)
    G=np.stack(np.meshgrid(np.arange(-5.4,5.41,.1),np.arange(-5.,5.01,.1),indexing='ij'),-1);gp=np.zeros((G.shape[0]*G.shape[1],3),np.float32);gp[:,0],gp[:,2]=G[...,0].ravel(),G[...,1].ravel();gp[:,1]=.001;gn=np.tile(np.array([0,1,0],np.float32),(len(gp),1))
    def state(op,rays,bounce=2,ao=True):
        p,i,at=around(M,op);n=[];al=[]
        for k in PARTS:
            q=M[k];nn=q['n'];_=swing(k,q['p'],nn,op[HINGED.index(k)])[1] if k in HINGED else nn;a=q['c'].mean(1)*np.array([ALB.get(m,1.) if m in ALB and m!=0 else 1. for m in range(256)],np.float32)[q['m']];a=np.where(np.isin(q['m'],[1,2,13,14,12,95,89]),np.array([ALB.get(m,1.) for m in range(256)],np.float32)[q['m']],a)
            for r in(WH if k in('wheel','brake') else [None]):n.append((_*[r[1],1,r[1]]).astype(np.float32) if r is not None else _);al.append(a)
        n=np.ascontiguousarray(np.concatenate(n),np.float32);al=np.concatenate(al).astype(np.float32);C.scene(Pt(p),len(p),Pt(i),len(i));C.fan(rays);A=np.zeros(len(p),np.float32);E=np.zeros(len(p),np.float32);g=np.zeros(len(gp),np.float32)
        if ao:C.open_(Pt(p),Pt(n),len(p),Pt(A))
        C.lamp(Pt(p),Pt(n),len(p),Pt(LP),len(LP),Pt(E));C.lamp(Pt(gp),Pt(gn),len(gp),Pt(LP),len(LP),Pt(g));D=E.copy();T=E.copy()
        for b in range(bounce):e=np.ascontiguousarray(T*al*1.05,np.float32);x=np.zeros(len(p),np.float32);C.gather(Pt(p),Pt(n),len(p),Pt(e),Pt(x));T=D+x
        if bounce:e=np.ascontiguousarray(T*al*1.05,np.float32);x=np.zeros(len(gp),np.float32);C.fan(1600);C.gather(Pt(gp),Pt(gn),len(gp),Pt(e),Pt(x));g=g+x
        cut_=lambda v:{k:v[at[k]:at[k]+len(M[k]['p'])].copy() for k in PARTS};return cut_(A),cut_(T),g.reshape(G.shape[:2])
    A0,E0,g0=state(shut_,192);print('doors shut',int(time.time()-t0),'s',flush=True);A1,E1,g1=state(wide,192);print('doors open',int(time.time()-t0),'s',flush=True)
    dA,dE,gs=[],[],[g0]
    for d in range(5):
        op=[0]*5;op[d]=1;a,e,g=state(op,32,1);dA.append(a);dE.append(e);gs.append(g);print(HINGED[d],int(time.time()-t0),'s',flush=True)
    ref=float(np.percentile(np.concatenate([E0['body'][M['body']['m']==84]]),80));print('light on the seats',ref);o=dict(ground=np.stack(gs)/ref,lamps=LP)
    a,e,_=state(shut_,32,1)
    q=M['wheel'],M['brake'];p=np.concatenate([x['p'] for x in q])+np.array([0,.47,.95]);n=np.ascontiguousarray(np.concatenate([x['n'] for x in q]),np.float32);p=np.ascontiguousarray(p,np.float32);i=np.ascontiguousarray(np.concatenate([q[0]['i'],q[1]['i']+len(q[0]['p'])]),np.uint32);C.scene(Pt(p),len(p),Pt(i),len(i));C.fan(192);w=np.zeros(len(p),np.float32);C.open_(Pt(p),Pt(n),len(p),Pt(w));k=len(q[0]['p']);A0['wheel'],A0['brake']=w[:k],w[k:];A1['wheel'],A1['brake']=w[:k],w[k:]
    for k in PARTS:
        q=M[k];w=np.stack([np.abs(dA[d][k]-a[k])+.5*np.abs(dE[d][k]-e[k])/ref for d in range(5)],1);w[:,HINGED.index(k) if k in HINGED else 0]+=(9 if k in HINGED else 0);d=w.argmax(1).astype(np.uint8)
        for x,y in dict(p=q['p'],n=q['n'],c=q['c'],m=q['m'],i=q['i'],a0=A0[k],a1=A1[k],e0=E0[k]/ref,e1=E1[k]/ref,d=(d+16*(q['one']>0)+32*(q['one']>1)).astype(np.uint8)).items():o[k+'_'+x]=y
    np.savez(WORK+'baked.npz',**o);print('baked',int(time.time()-t0),'s')
# ------------------------------------------------ smaller
def simplify(q,err,w,name):
    """a skin with two faces is made smaller face by face"""
    tw=(q['d'][q['i'][:,0]]&32)>0
    if not tw.any():return simple(q,err,w,name)
    o=[]
    for t,e_ in((~tw,1.),(tw,1.7 if err<.002 else 1.)):u,inv=np.unique(q['i'][t],return_inverse=True);o.append(simple({**{k:q[k][u] for k in q if k!='i'},'i':inv.reshape(-1,3).astype(np.uint32)},err*e_,w,name))
    return {**{k:np.concatenate([o[0][k],o[1][k]]) for k in q if k!='i'},'i':np.concatenate([o[0]['i'],o[1]['i']+len(o[0]['p'])]).astype(np.uint32)}
def simple(q,err,w,name):
    # lacquer shows every bend; roof rack, underside and rubber do not
    f=np.where(np.isin(q['m'],[1,2,3,84,85]),1.,np.where((q['p'][:,1]>2.05)|np.isin(q['m'],[103,94,101,127,89]),.42,.62))[:,None];A=np.concatenate([q['n']*f,*[np.sqrt(np.minimum(q[z],4)+.03)[:,None]*(.35+.65*f) for z in('a0','a1','e0','e1')]],1).astype(np.float32);fn=WORK+f'simp_{name}.bin'
    with open(fn,'wb') as h:np.array([len(q['p']),len(q['i']),A.shape[1]],np.uint32).tofile(h);q['p'].astype(np.float32).tofile(h);A.tofile(h);q['i'].astype(np.uint32).tofile(h)
    print(name,subprocess.run(['node',HERE+'/simp.mjs',WORK+'npm/node_modules/meshoptimizer',fn,fn+'.o',str(err),*map(str,w)],check=True,capture_output=True,text=True).stdout.strip(),flush=True);I=np.fromfile(fn+'.o',np.uint32).reshape(-1,3);os.remove(fn);os.remove(fn+'.o')
    # corners in the order they are used: small steps pack small
    u,first,inv=np.unique(I.ravel(),return_index=True,return_inverse=True);o=np.argsort(first);r=np.empty(len(o),int);r[o]=np.arange(len(o));return {**{k:q[k][u[o]] for k in q if k!='i'},'i':r[inv].reshape(-1,3).astype(np.uint32)}
def octa(n):
    n=n/np.abs(n).sum(1,keepdims=True);x=n[:,:2].copy();w=n[:,2]<0;x[w]=(1-np.abs(n[w][:,1::-1]))*np.where(n[w][:,:2]>=0,1,-1);return np.round((x*.5+.5)*4095).astype(np.uint16)
def squeeze(a):
    """steps from corner to corner, byte by byte"""
    import lzma;a=np.asarray(a);d=np.diff(a.astype(np.int64),axis=0,prepend=0);b=2 if a.dtype==np.uint16 else 4 if a.dtype==np.uint32 else 1;m=1<<(8*b);z=np.mod(d,m).astype(np.uint64);z=np.where(z>=m//2,(m-z)*2-1,z*2).astype({1:np.uint8,2:np.uint16,4:np.uint32}[b]);z=z.reshape(len(z),-1).T.copy();return np.frombuffer(lzma.compress(z.view(np.uint8).reshape(-1,b).T.tobytes(),format=lzma.FORMAT_ALONE,preset=9|lzma.PRESET_EXTREME),np.uint8)
def pack():
    Z=dict(np.load(WORK+'baked.npz'));o={};tot={}
    # where a skin dives under its neighbour the dark would run out from below in spikes: corners that lie hidden take most of the light of those in the open
    for k in PARTS:
        i=Z[k+'_i'].astype(np.int64);e=np.concatenate([i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]]);n=len(Z[k+'_p'])
        for x,dark,part in(('a0',.10,.94),('a1',.10,.94),('e0',.02,.70),('e1',.02,.70)):
            for r in range(4):v=Z[k+'_'+x].astype(np.float64);hid=v<dark;s=np.zeros(n);c=np.zeros(n);[(np.add.at(s,e[:,a],v[e[:,b]]*~hid[e[:,b]]),np.add.at(c,e[:,a],~hid[e[:,b]])) for a,b in((0,1),(1,0))];Z[k+'_'+x]=np.where(hid,np.maximum(v,part*s/np.maximum(c,1)),v).astype(np.float32)
            for r in range(3 if x[0]=='a' else 2):v=Z[k+'_'+x].astype(np.float64);s=v*2;c=np.full(n,2.);[(np.add.at(s,e[:,a],v[e[:,b]]),np.add.at(c,e[:,a],1)) for a,b in((0,1),(1,0))];Z[k+'_'+x]=(s/c).astype(np.float32)          # rays are few: the grain goes
    for lod,err,w in(('full',.0006,(.0022,)*3+(.0044,)*4),('light',.006,(.006,)*3+(.008,)*4)):
        n=0
        for k in PARTS:
            q={x:Z[k+'_'+x] for x in('p','n','c','m','i','a0','a1','e0','e1','d')};e=err*({'low':2.4,'cases':1.5,'rolls':1.5,'boards':1.5}.get(k,1.) if lod=='full' else 1.);q=simplify(q,e,w,lod+'_'+k);lo,hi=q['p'].min(0),q['p'].max(0);col=np.concatenate([np.round(np.clip(q['c'],0,1)**(1/2.2)*255),q['m'][:,None]],1).astype(np.uint8);pal,ix=np.unique(col,axis=0,return_inverse=True);t=q['i'].ravel().astype(np.int64);top=np.maximum.accumulate(np.concatenate([[-1],t]))[:-1];n+=len(q['i'])*(4 if k in('wheel','brake') else 1)
            f=lod[0]+'_'+k+'_';o[f+'box']=np.stack([lo,hi]);o[f+'pal']=pal;o[f+'n']=np.array([len(q['p']),len(q['i'])]);o[f+'p']=squeeze(np.round((q['p']-lo)/np.maximum(hi-lo,1e-9)*65535).astype(np.uint16));o[f+'o']=squeeze(octa(q['n']));o[f+'c']=squeeze(ix.astype(np.uint16));o[f+'i']=squeeze_raw((top+1-t).astype(np.uint32));o[f+'l']=squeeze(np.round(np.stack([np.sqrt(np.clip(q['a0'],0,1)),np.sqrt(np.clip(q['a1'],0,1)),np.sqrt(np.clip(q['e0'],0,4))/2,np.sqrt(np.clip(q['e1'],0,4))/2],1)*255).astype(np.uint8));o[f+'d']=squeeze(q['d']&31)
        tot[lod]=n
    g=np.sqrt(np.clip(Z['ground'],0,None));o['gmax']=np.array([g.max()]);o['g']=squeeze(np.round(g/g.max()*255).astype(np.uint8).reshape(-1,1));o['gshape']=np.array(g.shape);o['lamps']=Z['lamps'];o['tris']=np.array([tot['full'],tot['light']]);np.savez(HERE+'/truck.npz',**o);print(tot,'drawn;',round(os.path.getsize(HERE+'/truck.npz')/1e6,2),'MB')
def squeeze_raw(a):
    import lzma;return np.frombuffer(lzma.compress(a.view(np.uint8).reshape(-1,4).T.tobytes(),format=lzma.FORMAT_ALONE,preset=9|lzma.PRESET_EXTREME),np.uint8)
if __name__=='__main__':
    a=sys.argv[1:] or ['cut','bake','pack']
    if not os.path.exists(RAW+'truck.json'):kit()
    for k in a:globals()[k]()
