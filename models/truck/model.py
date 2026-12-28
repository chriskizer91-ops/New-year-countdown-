"""THE TRUCK for the night on the mirror: doors that open, a warm cabin, water and mud on its skin.   needs the painter with painter.patch in it (see NOTES.md)
     from model import tr, parked, ease, warm, SEATS, ROOF, DOORS
     truck=tr(road,yaw,T,spin=x/.47,lamps=1.,beam=.075,  doors=(fl,fr,rl,rr,back),cabin=.8,wet=.7)       a drop-in for the kit's tr
     truck=parked((x,z),heading,T,doors=(ease(T,3.,1.5),0,0,0,0),cabin=1.)
   own space (metres): x forward, y up from the water, z to its right.  -Z is the driver's side"""
import numpy as np,math,os,sys,lzma,ctypes as ct
HERE=os.path.dirname(os.path.abspath(__file__));ENGINE=os.environ.get('NIGHTSHOW_ENGINE',os.path.join(os.path.dirname(os.path.dirname(HERE)),'nightshow','engine'))
if ENGINE not in sys.path:sys.path.insert(0,ENGINE)
from stage import C,props,P,Cam,Lens,lantern_rows,BUILD
from contact import contact
UC=2.46;R_=.47;AX=(1.53,-1.36);TW=.87;PARTS=['body','low','hood','fl','fr','rl','rr','back','cases','rolls','boards','wheel','brake'];HINGED=['fl','fr','rl','rr','back']
HINGE=dict(fl=(.83,0.,-.903),fr=(.83,0.,.903),rl=(-.203,0.,-.903),rr=(-.203,0.,.903),back=(-2.14,1.978,0.));SWING=dict(fl=62,fr=62,rl=65,rr=65,back=86)
DEEP=.024                                                                                                        # how far the tyres stand in the water
CABIN=np.array([1.,.475,.18])                                                                                     # colour of the light in the cabin
GLASS={2:.42,3:.24,126:.24,70:.20,108:.22,97:.25,91:.60}                                                                 # how much each glass holds back
class RigPart(ct.Structure):_fields_=[('v',ct.c_void_p),('i',ct.c_void_p),('nv',ct.c_int),('nt',ct.c_int),('M',ct.c_float*12),('kind',ct.c_float)]
smooth=lambda x:(lambda t:t*t*t*(t*(6*t-15)+10))(min(max(x,0.),1.))
def ease(T,t0,long_=1.5,a=0.,b=1.):
    """a door's way from a to b, starting at t0: sets off softly, stops softly"""
    return a+(b-a)*smooth((T-t0)/long_)
# ------------------------------------------------ the packed model
def _un(b):return np.frombuffer(lzma.decompress(b.tobytes(),format=lzma.FORMAT_ALONE),np.uint8)
def _steps(b,dt,cols):
    w=np.dtype(dt).itemsize;a=_un(b).reshape(w,-1).T.copy().view(dt).reshape(cols,-1).astype(np.int64);d=np.where(a&1,-((a+1)>>1),a>>1);return np.cumsum(d,axis=1).T
class Model:
    def __init__(s,lod):
        Z=np.load(HERE+'/truck.npz');s.V,s.I={},{};l=lod[0]+'_'
        for k in PARTS:
            f=l+k+'_';nv,nt=Z[f+'n'];lo,hi=Z[f+'box'];V=np.empty((nv,15),np.float32);V[:,:3]=lo+(_steps(Z[f+'p'],np.uint16,3)&65535)/65535.*(hi-lo);o=(_steps(Z[f+'o'],np.uint16,2)&65535)/4095.*2-1;z=1-np.abs(o).sum(1);t=np.clip(-z,0,1);n=np.concatenate([o-np.where(o>=0,1,-1)*t[:,None],z[:,None]],1);V[:,3:6]=n/np.linalg.norm(n,axis=1,keepdims=True)
            q=Z[f+'pal'][_steps(Z[f+'c'],np.uint16,1)[:,0]&65535];V[:,6:9]=(q[:,:3]/255.)**2.2;V[:,9]=q[:,3];a=(_steps(Z[f+'l'],np.uint8,4)&255)/255.;V[:,10:12]=a[:,:2]**2;V[:,12:14]=(a[:,2:]*2)**2;V[:,14]=_steps(Z[f+'d'],np.uint8,1)[:,0]&255
            r=_un(Z[f+'i']).reshape(4,-1).T.copy().view(np.uint32).ravel().astype(np.int64);s.V[k],s.I[k]=np.ascontiguousarray(V),_index(r)
        g=(_steps(Z['g'],np.uint8,1)[:,0]&255)/255.*float(Z['gmax'][0]);s.ground=(g**2).reshape(Z['gshape']).astype(np.float32);s.lamps=Z['lamps'];s.tris=int(Z['tris'][int(lod=='light')]);_extras(s,lod)
def _tris(P,N,col,mat,like,out=()):
    """a grid of points (a,b,3) with normals as corners and triangles of the packed kind.  like: ao and light of the cabin for them"""
    a,b=P.shape[:2];V=np.zeros((a*b,15),np.float32);V[:,:3]=P.reshape(-1,3);V[:,3:6]=N.reshape(-1,3);V[:,6:9]=col;V[:,9]=mat;V[:,10:15]=like;i,j=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij');q=(i*b+j).ravel();return V,np.stack([q,q+1,q+b,q+1,q+b+1,q+b],1).reshape(-1,3)
def _face(t):
    """turn the triangles so that they look where their normals look"""
    V,I=t;p=V[I][:,:,:3];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);w=(n*V[I[:,0],3:6]).sum(1)<0;I=I.copy();I[w]=I[w][:,::-1];return V,I                       
def _bar(P,r,flat,out_,col,mat,like,n=12,closed=False):
    """a rounded bar along points P: r half as wide, flat*r high, standing on a face that looks along out_"""
    P=np.asarray(P,float);T=(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];S=np.cross(T,out_);S/=np.linalg.norm(S,axis=1)[:,None]
    if closed:P,S=np.concatenate([P,P[:1]]),np.concatenate([S,S[:1]])
    w=np.linspace(0,math.pi,n);X=P[:,None]+r*(np.cos(w)[None,:,None]*S[:,None]+flat*np.sin(w)[None,:,None]*np.asarray(out_));N=np.cos(w)[None,:,None]*S[:,None]*flat+np.sin(w)[None,:,None]*np.asarray(out_)+0*X;N/=np.linalg.norm(N,axis=2,keepdims=True);return _face(_tris(X,N,col,mat,like))
MIRROR=dict(at=np.array([.116,1.888,0.]),n=np.array([-.970,-.190,-.045])/np.linalg.norm([-.970,-.190,-.045]),w=.122,h=.034)                       # the one in the middle of the cabin: turned a little to the driver
def _extras(s,lod):
    """what the sculpture lacked: a real mirror over the dash, the sign on the steering wheel.  and the plain little lantern goes: the film's own hangs there (see charm)"""
    V,I=s.V['body'],s.I['body'].reshape(-1,3).astype(np.int64);t=V[I];c=t[:,:,:3].mean(1);m=V[I[:,0],9];gone=(np.abs(c-[.124,1.887,0])<[.030,.045,.135]).all(1)&np.isin(m,(75,90))|(m==112)|((np.abs(c-[.112,1.855,0])<[.02,.026,.004]).all(1)&(m==101));I=I[~gone];new=[];q=MIRROR;n=q['n'];X=np.cross([0,1.,0],n);X/=np.linalg.norm(X);Y=np.cross(n,X);like=(.55,.55,.85,.85,0)
    def slab(k,r=.012,z=0.,m_=48):                                                             # outline of the mirror, k times as large
        a=np.arange(m_+1)/m_*2*np.pi;e=np.stack([np.sign(np.cos(a))*np.abs(np.cos(a))**.35,np.sign(np.sin(a))*np.abs(np.sin(a))**.45],1);return q['at']+(e[:,:1]*(q['w']+k))*X+(e[:,1:]*(q['h']+k))*Y+n*z
    r0=slab(-.0015,z=.0010);mid=np.broadcast_to(q['at']+n*.0010,r0.shape);new.append(_face(_tris(np.stack([mid,r0]),np.broadcast_to(n,(2,)+r0.shape),(1,1,1),90,(.6,.6,0,0,0))))
    R=np.stack([slab(-.0015,z=.0008),slab(.0005,z=.0030),slab(.0035,z=.0025),slab(.0055,z=-.002),slab(.0050,z=-.010),slab(-.004,z=-.020),slab(-.020,z=-.026),np.broadcast_to(q['at']-n*.028,r0.shape)]);du=np.gradient(R,axis=0);dv=np.roll(R[:,:-1],-1,1)-np.roll(R[:,:-1],1,1);dv=np.concatenate([dv,dv[:,:1]],1);N=np.cross(dv,du);N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12;N*=np.sign((N[3]*(R[3]-q['at'])).sum());new.append(_face(_tris(R,N,(.020,.020,.022),75,like)))
    new.append(_bar(np.stack([q['at']-n*.026+np.array([.004*k,.012*k,0]) for k in np.linspace(0,8,7)]),.0055,1.,np.array([-1.,0,0]),(.02,.02,.022),75,like,8))
    # the sign: an oval ring and a peak in it, the same as on the grille
    f=(m==75)&(np.abs(c-[.236,1.258,-.38])<[.03,.075,.075]).all(1);nh=np.array([-.898,.440,0.]);p=t[f][:,:,:3];g=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);a=np.linalg.norm(g,axis=1)+1e-12;ok=np.abs((g/a[:,None])@nh)>.985;fp=p[ok].reshape(-1,3);h=(fp@nh).max();flat=fp[(fp@nh)>h-.004];up=np.array([.440,.898,0.]);cu=.5*((flat@up).min()+(flat@up).max());cz=.5*(flat[:,2].min()+flat[:,2].max());o=nh*(h+.0002)+up*cu;o=o+np.array([0,0,cz]);sd=np.array([0,0,1.]);s.hub=o;lk=(.75,.75,.62,.62,0)
    w=np.arange(56)/56*2*np.pi;at=lambda x,y:o+sd*x+up*y;new.append(_bar(np.stack([at(.0300*math.cos(k),.0205*math.sin(k)) for k in w]),.0021,.85,nh,(1,1,1),5,lk,9,True))
    new.append(_bar(np.stack([at(*k) for k in ((-.0165,-.0100),(-.0110,-.0035),(-.0055,.0030),(-.0018,.0072),(0,.0086),(.0018,.0072),(.0055,.0030),(.0110,-.0035),(.0165,-.0100))]),.0026,.8,nh,(1,1,1),5,lk,9))
    v=[V];j=[I];z=len(V)
    for a,b in new:v.append(a);j.append(b+z);z+=len(a)
    s.V['body'],s.I['body']=np.ascontiguousarray(np.concatenate(v).astype(np.float32)),np.ascontiguousarray(np.concatenate(j).astype(np.uint32).ravel())
    if hasattr(C,'rig_more'):V=s.V['body'];V[(V[:,9]==3)&(V[:,0]>.12),9]=126                         # the windscreen has a number of its own: it mirrors the true night
    # light on the ground: soft, and it begins at the door
    import cv2
    g=s.ground;bl=lambda a,k:cv2.GaussianBlur(a.astype(np.float32),(0,0),k);U_=(-5.4+.1*np.arange(g.shape[1]))[:,None];Z_=(-5.+.1*np.arange(g.shape[2]))[None];ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));o_=[bl(g[0],2.4)]
    def pool(t,l,w,reach,k):return k*ss(-.10,.42,t)*np.exp(-(np.maximum(t,0)/reach)**1.35)*np.exp(-(np.abs(l)/(w+.42*np.maximum(t,0)))**3)
    for i,(x,sg) in enumerate(((.30,-1),(.30,1),(-.72,-1),(-.72,1))):o_.append(o_[0]+.92*bl(np.maximum(g[i+1]-g[0],0),1.1)+pool(sg*Z_-.95,U_-x,.46,1.0,.030))
    rear=ss(-2.4,-3.0,U_);o_.append(o_[0]*(1-.75*rear)+.55*bl(np.maximum(g[5]-g[0],0),2.6)+pool(-2.72-U_,Z_,.78,1.55,.085));s.ground=np.stack(o_)
def _index(r):
    # each number says how far below the highest corner used so far
    new=(r==0);top=np.cumsum(new)-1;return np.ascontiguousarray((top-np.where(new,0,r-1)).astype(np.uint32))
_M={}
def model(lod='full'):
    if lod not in _M:_M[lod]=Model(lod)
    return _M[lod]
# ------------------------------------------------ one truck, now
def ry(a):c,s=math.cos(a),math.sin(a);return np.array([[c,0,-s],[0,1,0],[s,0,c]])
def rz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def frame(q):
    """turning and place of the body: world = B @ own + t"""
    Y=ry(q['yaw']);B=Y@rz(q.get('pitch',0.))@rx(q.get('roll',0.));pv=np.array([0,.8,0]);return B,np.array([q['x'],q.get('heave',0.)-q.get('deep',DEEP),q['z']])+Y@pv-B@pv
def door(k,a):
    t=math.radians(SWING[k]*a);R=rz(-t) if k=='back' else ry(-t if k[1]=='r' else t);o=np.array(HINGE[k]);return R,o-R@o
def matrices(q):
    """[(part, 3x3, shift, 1 for a wheel)] in the world"""
    B,t=frame(q);d=q.get('doors',(0,)*5);o=[('body',B,t,0),('low',B,t,0),('hood',B,t,0)]
    for k,a in zip(HINGED,d):R,s=door(k,a);o.append((k,B@R,B@s+t,0))
    ld=q.get('load',(1,1,1));o+=[(k,B,t,0) for k,y in zip(('cases','rolls','boards'),ld) if y];Y=ry(q['yaw'])
    for x,fr in zip(AX,(1,0)):
        for sd in(1,-1):
            S=ry(q.get('steer',0.) if fr else 0.);side=np.diag([sd,1.,sd]);c=np.array([q['x'],0,q['z']])+Y@np.array([x,R_-q.get('deep',DEEP),sd*TW]);o+=[('wheel',Y@S@rz(-q.get('spin',0.))@side,c,1),('brake',Y@S@side,c,1)]
    return o
def table(lamps=1.,brake=0.,cabin=0.,puddle=0.,cab=(0,0,0)):
    """the engine's materials, and what the cabin adds"""
    a=props(lamps,brake).reshape(-1);A=np.concatenate([a[:1024].reshape(128,8),a[1024:].reshape(128,3)],1);c=np.asarray(cab,np.float32)
    def s(k,metal,rough,clr,cr,em=(0,0,0),spec=1.,alb=(-1,-1,-1)):A[k]=[metal,rough,clr,cr,*em,spec,*alb]
    s(110,0,.5,0,.1,em=c*6.);s(111,0,.4,0,.1,em=c*5.*puddle);s(112,0,.7,0,.1,em=np.array([1.,.36,.075])*(.05+.05*cabin),alb=(.12,.05,.02));s(127,0,.62,0,.1,spec=.7,alb=(.035,.033,.032));s(107,0,.6,0,.1,spec=.8);s(86,0,.3,.6,.06,em=np.array([.9,.42,.12])*.30*max(cabin,.35*min(lamps,1.)))
    s(82,0,.05,1,.03,em=np.array([1.,.25,.015])*.25*lamps,alb=(.6,.18,.02));s(10,0,.1,0,.1,em=np.array([1.,.25,.015])*.22*lamps);A[12,8:]=(.36,.37,.39);A[12,1]=.26;A[12,0]=.62;A[95,8:]=(.088,.086,.092);A[[76,77,27],8:]=-1.75;A[93,8:]=-1.6;A[101,8:]=-3.2;A[94,8:]=-2.2
    A[2,8:]=(.006,.007,.009);A[3,8:]=(.004,.005,.006);A[73,1]=.52;A[75,1]=.58;A[75,8:]=-1.5;A[84,1:4]=(.50,.06,.30);A[84,7]=.9;return np.concatenate([A[:,:8].ravel(),A[:,8:].ravel()]).astype(np.float32)
KEEP=np.zeros(128,np.float32)
for k_,v_ in GLASS.items():KEEP[k_]=v_
def _few(L,amb,at,most=48):
    """the strongest lamps one by one, the rest as light from everywhere; nothing changes suddenly when two of them change places"""
    if len(L)<=most:return np.ascontiguousarray(L,np.float32),np.ascontiguousarray(amb,np.float32)
    e=L[:,:3]-at;d2=(e**2).sum(1)+2.;v=L[:,3:].sum(1)/d2;th=np.partition(v,-most-1)[-most-1];w=np.clip(1-th/np.maximum(v,1e-12),0,1);k=w>0;o=L[k].copy();o[:,3:]*=w[k,None];r=L[:,3:]*((1-w)/d2)[:,None]*.32;u=e/np.sqrt(d2)[:,None];s=np.array(amb,np.float64).copy();s[:3]+=.25*r.sum(0)
    for j,ax in((3,1),(6,0),(9,2)):s[j:j+3]+=.5*(r*u[:,ax:ax+1]).sum(0)
    return np.ascontiguousarray(o,np.float32),np.ascontiguousarray(s,np.float32)
_PAPER=[None,None]
def _paper():
    """the paper and the painted moons of the film's lanterns"""
    if _PAPER[0] is None:_PAPER[0]=np.load(BUILD+'paper.npy');_PAPER[1]=np.load(BUILD+'decals.npy',mmap_mode='r')
    return _PAPER
def _hang(q,T):
    """the film's own paper lantern under the mirror: its row for the painter and the number of its moon.   it swings a little: pitch and roll of the truck, and a breath of its own"""
    B,t=frame(q);k=q.get('charm_size',.074);sw=q.get('swing');a,b=sw if sw is not None else (.030*math.sin(T*1.9)+.012*math.sin(T*3.1+1),.022*math.sin(T*1.45+2));top=B@np.array([.112,1.850,0.])+t;fire=q.get('charm',.35+.65*min(q.get('cabin',0.)*1.4,1.));yaw=q['yaw']+math.pi/2*0+math.radians(158);d=np.array([math.sin(a),math.cos(a)*math.cos(b),math.sin(b)]);d/=np.linalg.norm(d)
    return top-d*(k*1.03+.022),(a,b),k,fire,yaw,top
def _charm(q,X,Z,w,h,cc,un,ln,T):
    p,(a,b),k,fire,yaw,top=_hang(q,T)
    if fire<=0 and k<=0:return
    c=cc._obj;paper,dec=_paper();ay=p[1]+.5*k;v=np.array([p[0]-c.px,(-ay if un else ay)-c.py,p[2]-c.pz]);z=v@[c.fx,c.fy,c.fz]
    if z<.08:return
    sx=c.cx+c.f*(v@[c.rx,c.ry,c.rz])/z;sy=c.cy-c.f*(v@[c.ux,c.uy,c.uz])/z;L=ln._obj;co=min(L.K*abs(1/z-1/L.focus),L.maxc);r=c.f*(.75*k+.03)/z+co+4
    if r<2.2 or sx+r<0 or sy+r<0 or sx-r>w or sy-r>h:return
    x0,y0=max(int(sx-r),0),max(int(sy-r),0);x1,y1=min(int(sx+r)+2,w),min(int(sy+r)+2,h)
    if x1<=x0 or y1<=y0:return
    A=lantern_rows(np.array([p]),yaw=yaw,tilt=(np.array([a]),np.array([b])),size=k,fire=fire*q.get('charmk',.80),flick=.5*math.sin(T*9)+.4*math.sin(T*14.3),seed=.37,up=(.035,.022,.018),dn=(.020,.012,.010));A=np.ascontiguousarray(_mirror(A) if un else A);d2=np.array([q.get('charm_moon',213)],np.int32);C_=Cam.from_buffer_copy(c);C_.cx-=x0;C_.cy-=y0;o=[]
    C.ztest(None)
    for bg in(0.,1.):Y=np.full((y1-y0,x1-x0,3),bg,np.float32);C.lanterns(P(Y),None,x1-x0,y1-y0,ct.byref(C_),P(A),P(d2),1,ln,P(paper),paper.shape[0],P(dec),512,3);o.append(Y)
    al=np.clip(1-(o[1]-o[0]).mean(2,keepdims=True),0,1);dist=float(np.linalg.norm(v));see=(Z[y0:y1,x0:x1]>dist-.02)[...,None];R=X[y0:y1,x0:x1];D_=Z[y0:y1,x0:x1]
    # the thread it hangs on
    pt=lambda g:(lambda v,z:(c.cx-x0+c.f*(v@[c.rx,c.ry,c.rz])/z,c.cy-y0-c.f*(v@[c.ux,c.uy,c.uz])/z))(*(lambda v:(v,v@[c.fx,c.fy,c.fz]))(g*[1,-1 if un else 1,1]-[c.px,c.py,c.pz]));g0,g1=np.array(pt(top)),np.array(pt(p+(top-p)*(1-.024/(k*1.03+.022))));yy,xx=np.mgrid[0:y1-y0,0:x1-x0]+.5;t=np.clip(((xx-g0[0])*(g1-g0)[0]+(yy-g0[1])*(g1-g0)[1])/max(((g1-g0)**2).sum(),1e-6),0,1);ds=np.hypot(xx-g0[0]-t*(g1-g0)[0],yy-g0[1]-t*(g1-g0)[1]);wd=c.f*.0009/z;ta=(np.clip(max(wd,.5)+.5-ds,0,1)*min(1,wd/.5))[...,None];R[:]=np.where(see,R*(1-ta)+ta*np.array([.050,.020,.008])*(.3+fire),R)
    R[:]=np.where(see,R*(1-al)+o[0],R);D_[:]=np.where(see[...,0]&(al[...,0]>.5),dist,D_)
def _mirror(A):
    A=A.copy()
    for k in(1,4,7,10):A[:,k]*=-1
    return A
class _See:pass
def _mirror_pictures(q,ms,rigargs,c,w,h,scene,S,S2,S3,ln,T,wind=None):
    """what the three mirrors show: the whole world once more, seen from behind each mirror.   gives [(picture, x, y, part)]"""
    o=[];parts=[a[0] for a in ms];E=np.array([c.px,c.py,c.pz])
    for part,at,n,hw,hh,aim,round_,mat in((k,*v) for k,v in _PLATES.items()):
        if (mat==126)!=(wind is not None):continue
        k=parts.index('body' if part=='wind' else part);R,s=ms[k][1],ms[k][2];p0=R@at+s;N=R@n;side=float((E-p0)@N)
        if side<=.01:continue
        X_=np.cross([0,1.,0],n);X_/=np.linalg.norm(X_);Y_=np.cross(n,X_);pts=np.array([R@(at+a*hw*X_+b*hh*Y_)+s for a in(-1,1) for b in(-1,1)])-E;z=pts@[c.fx,c.fy,c.fz]
        if z.min()<.06:continue
        sx=c.cx+c.f*(pts@[c.rx,c.ry,c.rz])/z;sy=c.cy-c.f*(pts@[c.ux,c.uy,c.uz])/z;x0,y0=max(int(sx.min())-2,0),max(int(sy.min())-2,0);x1,y1=min(int(sx.max())+3,w),min(int(sy.max())+3,h)
        wide=float(sx.max()-sx.min());lo,hi=(14,26) if mat==90 else (60,110);a_=min(max((wide-lo)/(hi-lo),0),1);a_=a_*a_*(3-2*a_)
        if a_<=0 or x1-x0<4 or y1-y0<4:continue
        # the glass is a little round, as mirrors on cars are: it shows more of the night than a flat one.  a second eye stands behind the glass and looks out through it
        W,H=x1-x0,y1-y0;G=R@aim;rf=lambda v:v-2*float(v@G)*G;f=lambda a:np.array([getattr(c,a+k) for k in 'xyz']);d=p0-E;D=np.linalg.norm(d);F2=rf(d/D);U2=rf(f('u'));U2-=F2*(U2@F2);U2/=np.linalg.norm(U2);R2=rf(f('r'));R2-=F2*(R2@F2);R2-=U2*(R2@U2);R2/=np.linalg.norm(R2)
        half=(sx.max()-sx.min())/2;zp=d@f('f');half_=math.atan(half/c.f*zp/D)+2*hw/round_;E2=p0-F2*(half/c.f*zp/math.tan(half_));c2=Cam(*E2,*R2,*U2,*F2,half/math.tan(half_),c.cx+c.f*(d@f('r'))/zp-x0,c.cy-c.f*(d@f('u'))/zp-y0);b2=ct.byref(c2);B=np.zeros((H,W,3),np.float32);U=np.zeros((H,W,3),np.float32);Z=np.full((H,W),3000.,np.float32);C.sky_fill(P(B),W,H,b2,S,0,H,0);C.sky_fill(P(U),W,H,b2,S,0,H,1)
        L2=Lens(max(ln._obj.focus,.3),0.,1.);C.ztest(None)
        def lan(X,A,d,D):
            if A is None or not len(A):return
            g=(A[:,:3]-p0)@N>.05;A=A[g]
            if not len(A):return
            z=(A[:,:3]-E2)@[c2.fx,c2.fy,c2.fz];u=np.argsort(-z,kind='stable');A,d=np.ascontiguousarray(A[u]),np.ascontiguousarray(np.asarray(d)[g][u]);pa,de=_paper();C.lanterns(P(X),D,W,H,b2,P(A),P(d),len(A),ct.byref(L2),P(pa),pa.shape[0],P(de),512,2)
        A=d=None
        if scene is not None:A,d=scene[0],scene[1]
        if A is not None and len(A):lan(U,_mirror(A),d,None)
        Y=(np.arange(H)+.5)[:,None];Xx=(np.arange(W)+.5)[None];dy=c2.fy+(Xx-c2.cx)/c2.f*c2.ry+(c2.cy-Y)/c2.f*c2.uy;ld=np.sqrt(1+((Xx-c2.cx)/c2.f)**2+((c2.cy-Y)/c2.f)**2);lk=np.clip(-dy/ld*400,0,1)[...,None];fr=(.42+.55*np.clip(1+dy/ld,0,1)**5)[...,None];B[:]=B*(1-lk)+(U*fr+np.array([.0022,.0018,.0052]))*lk;lan(B,A,d,P(Z))
        if mat==126:                                                                               # the windscreen: only the night, as strong as glass throws it back
            v=np.stack([(Xx+x0-c.cx)/c.f*a+(c.cy-Y-y0)/c.f*b+e for a,b,e in((c.rx,c.ux,c.fx),(c.ry,c.uy,c.fy),(c.rz,c.uz,c.fz))],2);cs=np.clip(-(v@N)/np.linalg.norm(v,axis=2),0,1);fr=(.080+.92*(1-cs)**5)*wind;B*=np.minimum(fr,1)[...,None].astype(np.float32);o.append((np.ascontiguousarray(B),x0,y0,k,mat,a_));continue
        # the truck itself: its own side and seats, cut off at the mirror
        more=list(rigargs['more']);more[0]=-1.;more[1:5]=[*N,-float(p0@N)-.004];more=np.array(more,np.float32);C.rig_plate(None,0,0,0,0,0,0,0.);C.rig_more(P(more),len(more));e=np.array([q['x'],1.1,q['z']])-E2;zc=max(float(e@[c2.fx,c2.fy,c2.fz]),.4);rigargs['go'](B,Z,W,H,b2,2,ct.byref(L2),zc);o.append((np.ascontiguousarray(B),x0,y0,k,mat,a_))
    return o
_n=lambda *v:np.array(v)/np.linalg.norm(v)
# where the plate stands, where it looks, half width and height, where its glass is turned, how round it is (radius, m)
_PLATES=dict(fl=(np.array([.654,1.516,-1.058]),np.array([-.995,0.,-.100]),.108,.072,_n(-.985,.085,.10),1.15,90),fr=(np.array([.654,1.516,1.058]),np.array([-.995,0.,.100]),.108,.072,_n(-.985,.085,-.10),1.15,90),body=(MIRROR['at'],MIRROR['n'],MIRROR['w'],MIRROR['h'],MIRROR['n'],1.7,90),wind=(np.array([.560,1.700,0.]),_n(.572,.817,0.),.840,.510,_n(.572,.817,0.),3.6,126))
def finish(q):
    """gives a truck (a dict with x z yaw ...) its own painter.  what it may hold: see tr"""
    if not hasattr(C,'rig'):return q                                                                             # an engine without painter.patch draws its own light truck
    cab=(CABIN*(q.get('cabin',0.)*q.get('cabk',.44))).astype(np.float32);dr=np.array(q.get('doors',(0,)*5),np.float32);wide=float(dr[:4].max());new=hasattr(C,'rig_more')
    B,t=frame(q);F=np.concatenate([B.T,-(B.T@t)[:,None]],1).astype(np.float32).ravel();F=np.ascontiguousarray(F)
    if new:C.rig_more.argtypes=[ct.c_void_p,ct.c_int];C.rig_plate.argtypes=[ct.c_void_p]+[ct.c_int]*6+[ct.c_float]
    def own(layer,X,Z,w,h,cc,un,S,S2,S3,tl,amb,ln,T):
        c=cc._obj;at=np.array([q['x'],1.1,q['z']]);e=at*[1,-1 if un else 1,1]-[c.px,c.py,c.pz];zc=float(e@[c.fx,c.fy,c.fz]);dist=float(np.linalg.norm(e));size=c.f*4.9/max(dist,.5);lod=q.get('detail','auto')
        if lod=='auto':lod='light' if size<270 else 'full'
        ms=matrices(q)
        def arr(lod):
            M=model(lod);A=(RigPart*len(ms))()
            for a,(k,R,s,kind) in zip(A,ms):V,I=M.V[k],M.I[k];a.v=V.ctypes.data;a.i=I.ctypes.data;a.nv=len(V);a.nt=len(I)//3;a.M=(ct.c_float*12)(*np.hstack([R,s[:,None]]).astype(np.float32).ravel());a.kind=kind
            return M,A
        M,A=arr(lod);gain=q.get('light',2.3 if new else 1.);L,sh=_few(tl,amb,at);L=L*np.array([1,1,1,gain,gain,gain],np.float32);pr=table(q.get('lampsU',q.get('lamps',1.)) if un else q.get('lamps',1.),q.get('brake',0.),q.get('cabin',0.),wide,cab);lp=M.lamps;mud=q.get('mud',(.75,.95));rs=np.array([*cab,q.get('lamps',1.),q.get('wet',.6),mud[0],mud[1],1. if q.get('deep',DEEP)>0 else 0.,T,*AX,TW,R_,.33,0,*lp[:,:3].ravel(),min(.03,.0036*(700/size)**2)],np.float32)
        ss=q.get('ss') or (4 if size<700 else 3);ss=min(ss,3) if un else ss;scene=getattr(own,'scene',None);sq=scene[3] if scene is not None and len(scene)>3 else {}
        more=[1.,0,0,0,0,q.get('skylight',1.),q.get('edge',1.),q.get('drops',1.),1/max(sq.get('lampk',.085)*sq.get('tl',4.)*gain,1e-6),q.get('panes',2.4),q.get('white',.32)]
        if layer==0 and not un:
            H_,W_=h,w;Xa=np.ctypeslib.as_array(ct.cast(X,ct.POINTER(ct.c_float)),(h,w,3));Za=np.ctypeslib.as_array(ct.cast(Z,ct.POINTER(ct.c_float)),(h,w))
            if q.get('contact',1.)>0 and q.get('deep',DEEP)>0:_feet(q,Xa,Za,c,L,sq)
        def go(X,Z,w,h,cc,ss_,ln,zc,un=0,layer=0,A=A):C.rig(X if isinstance(X,ct.c_void_p) else P(X),Z if isinstance(Z,ct.c_void_p) else P(Z),w,h,cc,A,len(ms),un,ss_,layer,P(pr),P(KEEP),P(dr),P(rs),P(F),S,S2,S3,P(L),len(L),P(sh),q.get('mirrork',.55),ln,zc)
        if new:
            pics=[]
            if layer==1 and not un and q.get('panes',2.4)>0:
                pics=_mirror_pictures(q,ms,None,c,w,h,scene,S,S2,S3,ln,T,q.get('panes',2.4));more.append(pics[0][5] if pics else 0.)
            if layer==0 and not un and q.get('mirrors',1):
                Al=arr('light')[1];pics=_mirror_pictures(q,ms,dict(more=more,go=lambda *a:go(*a,A=Al)),c,w,h,scene,S,S2,S3,ln,T)
            C.rig_plate(None,0,0,0,0,0,0,0.)
            for b,x0,y0,k,mt,a in pics:C.rig_plate(P(b),x0,y0,b.shape[1],b.shape[0],k,mt,a)
            m_=np.array(more,np.float32);C.rig_more(P(m_),len(m_))
        go(X,Z,w,h,cc,ss,ln,zc,un,layer)
        if new:C.rig_plate(None,0,0,0,0,0,0,0.)
        if layer==0 and q.get('charm',1.)>0:
            Xa=np.ctypeslib.as_array(ct.cast(X,ct.POINTER(ct.c_float)),(h,w,3));Za=np.ctypeslib.as_array(ct.cast(Z,ct.POINTER(ct.c_float)),(h,w));_charm(q,Xa,Za,w,h,cc,un,ln,T);C.ztest(None)
    def ground(E,px,pz):
        """light that falls out on the water; and the red of the tail lamps behind it"""
        u=(px-q['x'])*math.cos(q['yaw'])+(pz-q['z'])*math.sin(q['yaw']);v=-(px-q['x'])*math.sin(q['yaw'])+(pz-q['z'])*math.cos(q['yaw']);k=np.nonzero((np.abs(u)<5.3)&(np.abs(v)<4.9))[0]
        if len(k) and cab.max()>0:
            G=model('full').ground;g=np.maximum(G[0]+sum(float(a)*(G[i+1]-G[0]) for i,a in enumerate(dr)),0);import cv2
            x,y=((u[k]+5.4)/.1).astype(np.float32),((v[k]+5.)/.1).astype(np.float32);z=cv2.remap(g.astype(np.float32),y.reshape(1,-1) if len(k)<32000 else y[None],x.reshape(1,-1) if len(k)<32000 else x[None],cv2.INTER_LINEAR)[0] if len(k)<32000 else _bil(g,x,y)
            r=np.hypot(np.maximum(np.abs(u[k])-3.9,0)/1.4,np.maximum(np.abs(v[k])-3.6,0)/1.3);z=z*np.clip(1-r,0,1)**2
            for j in range(3):E[j,k]+=z*cab[j]*q.get('spill',6.)
        lm=q.get('lamps',1.)+4*q.get('brake',0.)
        if lm>0:
            for sd in(-.74,.74):d2=(u+2.62)**2+(v-sd)**2+.75;g=.0032*lm*1.05/(d2*np.sqrt(d2))*np.where(u<-2.2,1,np.exp(-(u+2.2)**2/.05));E[0]+=(g*1.0).astype(np.float32);E[1]+=(g*.05).astype(np.float32);E[2]+=(g*.03).astype(np.float32)
    q['own'],q['ground']=own,ground;return q
def _bil(g,x,y):i,j=np.clip(x.astype(int),0,g.shape[0]-2),np.clip(y.astype(int),0,g.shape[1]-2);a,b=x-i,y-j;return (g[i,j]*(1-b)+g[i,j+1]*b)*(1-a)+(g[i+1,j]*(1-b)+g[i+1,j+1]*b)*a
def _feet(q,X,Z,c,L,sq):
    """the four places where the tyres stand in the water"""
    d=q.get('deep',DEEP);Y=ry(q['yaw']);a=math.sqrt(max(R_**2-(R_-d)**2,1e-6))*.93;r=[];col=np.zeros(3);n=0
    for x,fr in zip(AX,(1,0)):
        for sd in(1,-1):
            p=np.array([q['x'],0,q['z']])+Y@np.array([x,0,sd*(TW+.0)]);r.append(([(p[0],p[2],q['yaw']+(q.get('steer',0.) if fr else 0.),a,.150,.11)],q.get('contact',1.)));e=L[:,:3]-p;w=.035/(((e**2).sum(1)+.4)*1.);col+=(L[:,3:]*w[:,None]).sum(0);n+=1
    contact(X,Z,c,r,sky=np.array([.016,.011,.030])*sq.get('gsky',.62)/.62+np.minimum(col/n,.12))
def tr(path,yaw,T,**k):
    """the kit's tr with a better truck.   path(t)->(n,2), yaw(t); spin lamps beam steer pitch roll heave brake lampsU: as before
       doors (front left, front right, rear left, rear right, tailgate) 0..1   cabin 0..1 the light inside   wet 0..1   mud (how much, how high)   load (cases, rolls, orange boards) on the roof: 0 takes them down
       deep how far the tyres stand in the water (.024)   detail 'full' 'light' 'auto' (light when it is small in the picture)   ss dots counted per dot   spill how strongly the cabin lights the water"""
    from kit import tr as old;return finish(old(path,yaw,T,**k))
def parked(at,yaw,T=0.,**k):
    """standing still at (x,z)"""
    return finish({**dict(x=float(at[0]),z=float(at[1]),yaw=float(yaw),steer=0.,spin=0.,lamps=1.,pitch=.004,roll=0.,heave=0.,beam=.075),**k})
def world(q,p):
    """a spot of the truck's own space, now, in the world"""
    B,t=frame(q);return np.asarray(p,float)@B.T+t
# ------------------------------------------------ people round it, in it, on it (own space; use world(q,p) and heading(q,h))
STAND=dict(front_left=(.10,-.02,-1.38,90),front_right=(.10,-.02,1.38,-90),rear_left=(-.92,-.02,-1.42,90),rear_right=(-.92,-.02,1.42,-90),tailgate=(-3.05,-.02,0.,180))      # feet, and which way to look in degrees (0 = the way the truck looks, 90 = to its left)
SIT=dict(driver=(-.28,1.19,-.38,0),front=(-.28,1.19,.38,0),bench_left=(-1.03,1.16,-.45,0),bench_middle=(-1.03,1.16,0.,0),bench_right=(-1.03,1.16,.45,0),sill_left=(-2.27,1.07,-.30,180),sill_right=(-2.27,1.07,.30,180))      # the seat under them
ROOF=[(-.55,2.225,.68,-90),(-1.12,2.225,.68,-90),(-.55,2.225,-.68,90),(-1.12,2.225,-.68,90),(-2.06,2.215,0.,180)]                                      # the rail of the rack: legs hang outside.  take the boards and the rolls down first: load=(1,0,0)
def heading(q,h):
    """the yaw of somebody who looks h degrees to the left of where the truck looks (the same sense of turning as the truck's yaw)"""
    return q['yaw']-math.radians(h)
_WIN=[(0,(.32,1.32,-.90),(0,0,-1),.95),(1,(.32,1.32,.90),(0,0,1),.95),(2,(-.62,1.36,-.90),(0,0,-1),.75),(3,(-.62,1.36,.90),(0,0,1),.75),(4,(-2.2,1.5,0.),(-1,0,0),1.0)]
def warm(q,at):
    """the cabin's light on somebody standing at `at` (world): key=warm(q,at) for bodies.body.  (direction to the light, r g b)"""
    B,t=frame(q);p=(np.asarray(at,float)-t)@B;d=np.zeros(3);s=0.
    for i,c,n,a in _WIN:
        e=np.array(c)-p;r2=float(e@e)+.15;u=e/math.sqrt(r2);w=(.12+.88*q.get('doors',(0,)*5)[i])*a*max(-float(u@np.array(n)),0.)/r2;d+=u*w;s+=w
    g=CABIN*(q.get('cabin',0.)*q.get('cabk',.44)*min(s,1.6)*.62);d=B@d if s>1e-6 else np.array([0,1.,0]);return (*d,*g)
