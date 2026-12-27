"""THE TRUCK for the night on the mirror: doors that open, a warm cabin, water and mud on its skin.   needs the painter with painter.patch in it (see NOTES.md)
     from model import tr, parked, ease, warm, SEATS, ROOF, DOORS
     truck=tr(road,yaw,T,spin=x/.47,lamps=1.,beam=.075,  doors=(fl,fr,rl,rr,back),cabin=.8,wet=.7)       a drop-in for the kit's tr
     truck=parked((x,z),heading,T,doors=(ease(T,3.,1.5),0,0,0,0),cabin=1.)
   own space (metres): x forward, y up from the water, z to its right.  -Z is the driver's side"""
import numpy as np,math,os,sys,lzma,ctypes as ct
HERE=os.path.dirname(os.path.abspath(__file__));ENGINE=os.environ.get('NIGHTSHOW_ENGINE',os.path.join(os.path.dirname(os.path.dirname(HERE)),'nightshow','engine'))
if ENGINE not in sys.path:sys.path.insert(0,ENGINE)
from stage import C,props,P
UC=2.46;R_=.47;AX=(1.53,-1.36);TW=.87;PARTS=['body','low','hood','fl','fr','rl','rr','back','cases','rolls','boards','wheel','brake'];HINGED=['fl','fr','rl','rr','back']
HINGE=dict(fl=(.83,0.,-.903),fr=(.83,0.,.903),rl=(-.203,0.,-.903),rr=(-.203,0.,.903),back=(-2.14,1.978,0.));SWING=dict(fl=62,fr=62,rl=65,rr=65,back=86)
CABIN=np.array([1.,.475,.18])                                                                                     # colour of the light in the cabin
GLASS={2:.42,3:.24,70:.20,108:.22,97:.25,91:.60}                                                                 # how much each glass holds back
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
        g=(_steps(Z['g'],np.uint8,1)[:,0]&255)/255.*float(Z['gmax'][0]);s.ground=(g**2).reshape(Z['gshape']).astype(np.float32);s.lamps=Z['lamps'];s.tris=int(Z['tris'][int(lod=='light')])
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
    Y=ry(q['yaw']);B=Y@rz(q.get('pitch',0.))@rx(q.get('roll',0.));pv=np.array([0,.8,0]);return B,np.array([q['x'],q.get('heave',0.)-q.get('deep',.02),q['z']])+Y@pv-B@pv
def door(k,a):
    t=math.radians(SWING[k]*a);R=rz(-t) if k=='back' else ry(-t if k[1]=='r' else t);o=np.array(HINGE[k]);return R,o-R@o
def matrices(q):
    """[(part, 3x3, shift, 1 for a wheel)] in the world"""
    B,t=frame(q);d=q.get('doors',(0,)*5);o=[('body',B,t,0),('low',B,t,0),('hood',B,t,0)]
    for k,a in zip(HINGED,d):R,s=door(k,a);o.append((k,B@R,B@s+t,0))
    ld=q.get('load',(1,1,1));o+=[(k,B,t,0) for k,y in zip(('cases','rolls','boards'),ld) if y];Y=ry(q['yaw'])
    for x,fr in zip(AX,(1,0)):
        for sd in(1,-1):
            S=ry(q.get('steer',0.) if fr else 0.);side=np.diag([sd,1.,sd]);c=np.array([q['x'],0,q['z']])+Y@np.array([x,R_-q.get('deep',.02),sd*TW]);o+=[('wheel',Y@S@rz(-q.get('spin',0.))@side,c,1),('brake',Y@S@side,c,1)]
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
def finish(q):
    """gives a truck (a dict with x z yaw ...) its own painter.  what it may hold: see tr"""
    if not hasattr(C,'rig'):return q                                                                             # an engine without painter.patch draws its own light truck
    cab=(CABIN*(q.get('cabin',0.)*q.get('cabk',.44))).astype(np.float32);dr=np.array(q.get('doors',(0,)*5),np.float32);wide=float(dr[:4].max());keepalive=[]
    B,t=frame(q);F=np.concatenate([B.T,-(B.T@t)[:,None]],1).astype(np.float32).ravel();F=np.ascontiguousarray(F)
    def own(layer,X,Z,w,h,cc,un,S,S2,S3,tl,amb,ln,T):
        c=cc._obj;at=np.array([q['x'],1.1,q['z']]);e=at*[1,-1 if un else 1,1]-[c.px,c.py,c.pz];zc=float(e@[c.fx,c.fy,c.fz]);dist=float(np.linalg.norm(e));size=c.f*4.9/max(dist,.5);lod=q.get('detail','auto')
        if lod=='auto':lod='light' if size<270 else 'full'
        M=model(lod);ms=matrices(q);A=(RigPart*len(ms))()
        for a,(k,R,s,kind) in zip(A,ms):V,I=M.V[k],M.I[k];a.v=V.ctypes.data;a.i=I.ctypes.data;a.nv=len(V);a.nt=len(I)//3;a.M=(ct.c_float*12)(*np.hstack([R,s[:,None]]).astype(np.float32).ravel());a.kind=kind
        L,sh=_few(tl,amb,at);pr=table(q.get('lampsU',q.get('lamps',1.)) if un else q.get('lamps',1.),q.get('brake',0.),q.get('cabin',0.),wide,cab);lp=M.lamps;mud=q.get('mud',(.75,.95));rs=np.array([*cab,q.get('lamps',1.),q.get('wet',.6),mud[0],mud[1],1. if q.get('deep',.02)>0 else 0.,T,*AX,TW,R_,.33,0,*lp[:,:3].ravel(),min(.03,.0036*(700/size)**2)],np.float32)
        ss=q.get('ss') or (4 if size<700 else 3);ss=min(ss,3) if un else ss;C.rig(X,Z,w,h,cc,A,len(ms),un,ss,layer,P(pr),P(KEEP),P(dr),P(rs),P(F),S,S2,S3,P(L),len(L),P(sh),q.get('mirrork',.55),ln,zc)
    def ground(E,px,pz):
        """light that falls out on the water; and the red of the tail lamps behind it"""
        u=(px-q['x'])*math.cos(q['yaw'])+(pz-q['z'])*math.sin(q['yaw']);v=-(px-q['x'])*math.sin(q['yaw'])+(pz-q['z'])*math.cos(q['yaw']);k=np.nonzero((np.abs(u)<5.3)&(np.abs(v)<4.9))[0]
        if len(k) and cab.max()>0:
            G=model('full').ground;g=G[0]+sum(float(a)*np.maximum(G[i+1]-G[0],0) for i,a in enumerate(dr));import cv2
            x,y=((u[k]+5.4)/.1).astype(np.float32),((v[k]+5.)/.1).astype(np.float32);z=cv2.remap(g.astype(np.float32),y.reshape(1,-1) if len(k)<32000 else y[None],x.reshape(1,-1) if len(k)<32000 else x[None],cv2.INTER_LINEAR)[0] if len(k)<32000 else _bil(g,x,y)
            r=np.hypot(np.maximum(np.abs(u[k])-3.9,0)/1.4,np.maximum(np.abs(v[k])-3.6,0)/1.3);z=z*np.clip(1-r,0,1)**2
            for j in range(3):E[j,k]+=z*cab[j]*q.get('spill',6.)
        lm=q.get('lamps',1.)+4*q.get('brake',0.)
        if lm>0:
            for sd in(-.74,.74):d2=(u+2.62)**2+(v-sd)**2+.75;g=.0032*lm*1.05/(d2*np.sqrt(d2))*np.where(u<-2.2,1,np.exp(-(u+2.2)**2/.05));E[0]+=(g*1.0).astype(np.float32);E[1]+=(g*.05).astype(np.float32);E[2]+=(g*.03).astype(np.float32)
    q['own'],q['ground']=own,ground;return q
def _bil(g,x,y):i,j=np.clip(x.astype(int),0,g.shape[0]-2),np.clip(y.astype(int),0,g.shape[1]-2);a,b=x-i,y-j;return (g[i,j]*(1-b)+g[i,j+1]*b)*(1-a)+(g[i+1,j]*(1-b)+g[i+1,j+1]*b)*a
def tr(path,yaw,T,**k):
    """the kit's tr with a better truck.   path(t)->(n,2), yaw(t); spin lamps beam steer pitch roll heave brake lampsU: as before
       doors (front left, front right, rear left, rear right, tailgate) 0..1   cabin 0..1 the light inside   wet 0..1   mud (how much, how high)   load (cases, rolls, orange boards) on the roof: 0 takes them down
       deep how far the tyres stand in the water (.02)   detail 'full' 'light' 'auto' (light when it is small in the picture)   ss dots counted per dot   spill how strongly the cabin lights the water"""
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
