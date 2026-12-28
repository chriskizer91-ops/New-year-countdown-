"""what all guests share: soft steps, nets of points, mosaics, balls that look, rings on the water"""
import sys,os,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));ENG=os.environ.get('NIGHTSHOW_ENGINE',os.path.join(HERE,'..','..','nightshow','engine'));sys.path[:0]=[p for p in(ENG,) if p not in sys.path]
import bodies as B
TAU=2*math.pi;MOON=(-.55,.45,.70,.075,.064,.075);SOFT=(-.7,.5,.45,.026,.021,.026);DEEP=(-.75,.45,.25,.050,.050,.075);A3=lambda *v:np.array(v,float);sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));ss=lambda a,b,x:sm((np.asarray(x,float)-a)/(b-a));mix=lambda a,b,t:a+(b-a)*t
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12);frac=lambda x:x-np.floor(x)
h1=lambda *k:frac(np.sin(sum(np.asarray(a,float)*c for a,c in zip(k,(127.1,311.7,74.7,19.19))))*43758.5453)
Z_=np.load(HERE+'/baked.npz');_C={};MEM=_C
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
def water_line(b,under=1.):
    """a body that stands in the water, in two: above it is as it was, below it is only seen by the share under (0 not at all .. 1).  the painter draws what is below as a solid thing over the mirror: without this a hidden animal leaves a pale outline"""
    V=b['V'];y=V[:,1]
    if under>=.999 or y.min()>=0:return [b]
    t=np.asarray(b['I']).reshape(-1,3);u=y[t];o=[];hi=u.max(1)>0;lo=u.min(1)<0
    if hi.any():A=V.copy();A[:,1]=np.maximum(y,1e-4);o.append(dict(b,V=A,I=np.ascontiguousarray(t[hi].ravel())))
    if under>.01 and lo.any():A=V.copy();A[:,1]=np.minimum(y,-1e-4);o.append(dict(b,V=A,I=np.ascontiguousarray(t[lo].ravel()),fade=b.get('fade',1.)*under))
    return o
def join(*D):
    o=dict(bodies=[],parts=[],lights=[],lamps=[],rings=[])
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
def vn2(x,y,seed=0):
    i,j=np.floor(x),np.floor(y);f,g=sm(x-i),sm(y-j);return mix(mix(h1(i,j,seed),h1(i+1,j,seed),f),mix(h1(i,j+1,seed),h1(i+1,j+1,seed),f),g)
def finer_(P,N,I,*more):
    """four times as many triangles: the new corners lie on the curve, not on the flat.  more: numbers per corner, halved the same way"""
    I=I.astype(np.int64);E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);E.sort(1);key=E[:,0]*len(P)+E[:,1];u,inv=np.unique(key,return_inverse=True);a,b=u//len(P),u%len(P);pa,pb,na,nb=P[a],P[b],N[a],N[b];q=(pa+pb)/2;d=((pb-pa)*(na-nb)).sum(1,keepdims=True);d=np.clip(d,-.5*np.linalg.norm(pb-pa,axis=1,keepdims=True)**1,None);q=q+(na+nb)*(d*.125)
    k=len(I);m=(inv+len(P)).reshape(3,k).T;J=np.concatenate([np.stack([I[:,0],m[:,0],m[:,2]],1),np.stack([m[:,0],I[:,1],m[:,1]],1),np.stack([m[:,2],m[:,1],I[:,2]],1),m]).astype(np.uint32);return (np.concatenate([P,q]),np.concatenate([N,unit(na+nb)]),J,*[np.concatenate([x,(x[a]+x[b])*.5]) for x in more])
def eye_(c,r,look,mat,inner=(.50,.23,.034),outer=(.115,.034,.007),white=(.10,.075,.05),pupil=.42,flat=1.,wide=.98,up=(0,1,0),cam=None,lamp=None,n=110,m=280,seed=0.,spark=1.,glow=.045,side=1.):
    """a living eye: a ball that looks along look, its iris lit from below as in a real one, and a small lantern in it.   pupil: its half opening (radians), flat>1: lying.   cam, lamp: places in the same space; the lantern then stands where a mirror would show it.  e: light of the iris and of the lantern"""
    a=np.linspace(0,2.4,n)[:,None]**1.;p=np.linspace(0,TAU,m+1)[None,:-1];R=frame(look,up);c=np.asarray(c,float);l=np.stack([np.sin(a)*np.cos(p),np.sin(a)*np.sin(p),np.cos(a)*np.ones_like(p)],-1);d=l@R.T
    q=1/np.sqrt((np.cos(p)/(pupil*flat))**2+(np.sin(p)/pupil)**2);i=ss(q-.025,q+.03,a);k=np.clip((a-q)/(wide-q),0,1);s_=seed*7.1
    f=.80+.13*np.sin(p*41+3*np.sin(p*5+s_)+2.*k)*np.sin(p*23+1.3+s_)+.12*np.sin(p*67+2*np.sin(p*11))*(1-k)+.15*np.sin(k*9+2*np.sin(p*7+s_));low=.5-.5*np.sin(p);f=f*(.55+.95*low*ss(.05,.8,k)+.25*np.exp(-((k-.12)/.10)**2))
    col=mix(np.asarray(inner,float),np.asarray(outer,float),(k**1.25)[...,None])*f[...,None];edge=ss(wide-.10,wide+.02,a);col=col*(i*(1-.85*edge))[...,None]+np.array([.006,.005,.007])*(1-i)[...,None];col=mix(col,np.asarray(white,float)*np.ones_like(col),(ss(wide,wide+.14,a)*np.ones_like(p))[...,None])
    e=glow*i*(1-edge)*f*np.ones_like(p)
    V=unit(np.asarray(cam,float)-c) if cam is not None else unit(np.asarray(look,float));h=unit(V+unit(np.asarray(lamp,float)-c)) if lamp is not None else unit(np.asarray(look,float)+R[:,1]*.40-R[:,0]*.30*side)
    y=A3(0,1,0)-h*h[1];y=unit(y+R[:,1]*1e-6);x=np.cross(y,h);u,v=(d@x),(d@y);front=(d@h)>0
    def lan(u0,v0,s):
        X,Y=(u-u0)/s,(v-v0)/s;w=.62+.16*np.clip(Y,-1,1)-.30*np.clip(Y-.35,0,1)**2*1.6;return ss(1.12,.86,np.abs(X)/w)*ss(1.10,.90,np.abs(Y))*(.62+.75*np.exp(-((Y+.55)**2+X**2)/.35))
    e=e+front*spark*(1.15*lan(0,0,.150)+.55*lan(-.34,.10,.055)+.45*lan(.25,.22,.040))
    return vt(c+d*r,d,col,mat,1.,0,0,e),net(n,m,False,True)
def lids_(c,r,look,top,bot,rgb,mat,up=(0,1,0),n=60,m=120,thick=.07,wr=1.,rgb2=None):
    """an upper and a lower lid with a round edge and soft creases.   top, bot: how high their edges stand over and under the line of sight, in radians (closed: they meet)"""
    R=frame(look,up);o=[];rgb=np.asarray(rgb,float);p=np.linspace(-1.62,1.62,m)[None];shut=float(np.clip(1-(top+bot)/.55,0,1))              # shut: how nearly closed; then the line hangs down a little, as in sleep
    for sg,e in((1,top),(-1,-bot)):
        b=np.linspace(0,1,n)[:,None];roll=np.minimum(b/.10,1);an=e*sg-.050*np.sin(roll*math.pi)+np.clip((b-.10)/.90,0,1)*1.80-sg*.20*shut*np.cos(p);rad=1.003+thick*np.sin(roll*math.pi*.5)**.8+.030*np.sin(np.clip((b-.10)/.9,0,1)*math.pi)-.05*np.clip((b-.6)/.4,0,1)**2
        cr=wr*(.013*(1-np.exp(-((frac(b*4.2+.35*np.cos(p*1.3)+.5*soft(p*1.7+80,b*3+80,35))-.5)/.13)**2))*ss(.10,.2,b)+.010*(soft(p*7+b*5+70,b*9-p*3+70,34)-.5)*ss(.05,.3,b));rad=(rad+cr)*np.ones_like(p);an=an*np.ones_like(p)
        d=np.stack([np.sin(p)*np.ones_like(b),sg*np.cos(p)*np.sin(an),np.cos(p)*np.cos(an)],-1);X=c+(d*(rad*r)[...,None])@R.T;N=nor(X,out=c);t=(np.exp(-((b-.05)/.05)**2)*np.ones_like(p))[...,None]
        col=rgb*(.72+.42*soft(p*3.1+b*4.3+20+sg,b*6.1-p*2.3+30,31)+.26*soft(p*9.7-b*7.+40,b*17.+p*6.+30,32)+.16*soft(p*29+60,b*37+p*11+60,33))[...,None]*(1-np.exp(-(b/(.040+.070*shut))**4)*(.25+.70*shut))[...,None];col=mix(col,(rgb*1.5 if rgb2 is None else np.asarray(rgb2,float)),t*.6);o.append((vt(X,N,col,mat,mix(.45,1.,ss(0,.12,b))*np.ones_like(p),p*r,b*r*1.5),net(n,m)))
    return weld(o)
_T={}
def tab(seed,n=256):
    if seed not in _T:_T[seed]=np.random.default_rng(1000+seed).random((n,n),np.float32)
    return _T[seed]
def soft(x,y,seed=0):
    """smooth noise 0..1 out of a table: twenty times as fast as vn2, for the big nets.  float32"""
    x,y=np.broadcast_arrays(np.asarray(x,np.float32),np.asarray(y,np.float32));L=tab(seed);i=np.floor(x);j=np.floor(y);f=x-i;g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);i=i.astype(np.int32)&255;j=j.astype(np.int32)&255;k=(i+1)&255;l=(j+1)&255;a=L[i,j];b=L[i,l];return (a+(L[k,j]-a)*f)*(1-g)+(b+(L[k,l]-b)*f)*g
def tiles(x,y,seed=0,jit=.6):
    """cells2 out of a table: distance to the nearest middle, to the border, number of the cell"""
    x,y=np.broadcast_arrays(np.asarray(x,np.float32),np.asarray(y,np.float32));L,M,K=tab(seed+50),tab(seed+51),tab(seed+52);i=np.floor(x);j=np.floor(y);u=x-i;v=y-j;i=i.astype(np.int32);j=j.astype(np.int32);b1=np.full(x.shape,9.,np.float32);b2=b1.copy();k=np.zeros(x.shape,np.float32)
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            a=(i+dx)&255;b=(j+dy)&255;d=np.hypot(u-(dx+.5+jit*(L[a,b]-.5)),v-(dy+.5+jit*(M[a,b]-.5)));m=d<b1;b2=np.where(m,b1,np.minimum(b2,d));k=np.where(m,K[a,b],k);b1=np.where(m,d,b1)
    return b1,b2-b1,k
def on_water(q,rows,strength=1.):
    """rings that lie ON the water, soft and without a gap, however far or flat: they are painted into the mirror, so people and boats stand before them.   q: the moment.   rows: x, z, radius, half width (metres), r g b light, dark 0..1 (a wet dark line instead of light).  radius 0: a disc"""
    rows=np.asarray(rows,float).reshape(-1,8)
    if not len(rows):return q
    q=dict(q);old=q.get('afterU')
    def f(U,c):
        if old:old(U,c)
        H,W=U.shape[:2];ey=np.array([c.px,c.py,c.pz])
        for x,z,r,w,cr,cg,cb,dk in rows:
            R=r+3*w;a=np.linspace(0,TAU,33);g=np.stack([x+R*1.02*np.cos(a),0*a,z+R*1.02*np.sin(a)],1)-ey;d=g@np.array([c.fx,c.fy,c.fz])
            if (d<.05).all():continue
            if (d<.05).any():x0,x1,y0,y1=0,W,0,H
            else:
                X=c.cx+c.f*(g@np.array([c.rx,c.ry,c.rz]))/d;Y=c.cy-c.f*(g@np.array([c.ux,c.uy,c.uz]))/d;x0,x1,y0,y1=int(max(X.min()-3,0)),int(min(X.max()+4,W)),int(max(Y.min()-3,0)),int(min(Y.max()+4,H))
            if x1-x0<1 or y1-y0<1:continue
            px=(np.arange(x0,x1,dtype=np.float32)+.5-c.cx)/c.f;py=(c.cy-np.arange(y0,y1,dtype=np.float32)-.5)/c.f;px,py=px[None],py[:,None];dy=c.fy+px*c.ry+py*c.uy;t=np.where(dy<-1e-5,c.py/np.maximum(-dy,1e-5),1e6);wx=c.px+(c.fx+px*c.rx+py*c.ux)*t-x;wz=c.pz+(c.fz+px*c.rz+py*c.uz)*t-z;p=np.hypot(wx,wz);l=t*np.sqrt(1+px*px+py*py)/c.f;along=np.abs(wx*(ey[0]-x)+wz*(ey[2]-z))/np.maximum(p*math.hypot(ey[0]-x,ey[2]-z),1e-6)
            foot=l*np.sqrt(1+(along/np.maximum(-dy/np.sqrt(1+px*px+py*py),1e-3))**2)*.55;we=np.sqrt(w*w+foot*foot);k=np.exp(-((p-r)/we)**2)*(w/we if r>0 else 1.)*(t<4000)
            B_=U[y0:y1,x0:x1]
            if dk:B_*=(1-dk*k)[...,None]
            B_+=k[...,None]*(np.array([cr,cg,cb],np.float32)*strength)
    q['afterU']=f;return q
def feet_rings(T,x,z,r,k=1.,seed=0.,col=(.10,.085,.15)):
    """what still water does round something that stands in it: a dark wet line, and now and then a thin ring that leaves.  rows for on_water()"""
    o=[[x,z,r*.98,r*.10,0,0,0,.45*k]]
    for j in range(2):u=(T*.55+seed*.37+j*.5)%1.;o.append([x,z,r*(1.02+1.5*u),r*(.014+.030*u),*(np.array(col)*k*math.sin(math.pi*u)*(1-u)*.62),0.])
    return o
def into(q,*G,rings=1.):
    """hangs guests into a moment"""
    q=dict(q);q['bodies']=list(q.get('bodies',[]));R=[]
    for g in G:
        q['bodies']+=g['bodies']
        if len(g.get('parts',[])):p=np.asarray(g['parts'],float).reshape(-1,11);q['parts']=np.concatenate([np.asarray(q['parts'],float).reshape(-1,11),p]) if 'parts' in q else p
        if len(g.get('lights',[])):q['lights']=list(q.get('lights',[]))+list(g['lights'])
        R+=[np.asarray(g['rings'],float).reshape(-1,8)] if len(g.get('rings',[])) else []
    return on_water(q,np.concatenate(R),rings) if R else q
