"""the sculptor's table: four things made of clay (frog, the head of Octave, the head of Ringlet, the head of Old Salt), sculpted fine, then baked onto a lighter net.
   python3 sculpt.py [name ...]    writes baked.npz.    everything else of the guests is pure arithmetic in model.py
   all heads look towards +z, x to the right, y up"""
import sys,os,math,time,numpy as np;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from clay import *
def rx(a):a=math.radians(a);c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]],np.float32).T          # rows are its own axes
def rz(a):a=math.radians(a);c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]],np.float32).T
def ry(a):a=math.radians(a);c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]],np.float32).T
both=lambda f:[v for s in(-1,1) for v in (lambda q:q if isinstance(q,list) else [q])(f(s))]
def cells(p,f,seed=0):
    """a mosaic in space: distance to the nearest middle, to the border, and the number of the cell"""
    q=p*f;i=np.floor(q).astype(int);b1=np.full(len(p),9.);b2=b1.copy();id_=np.zeros(len(p))
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for dz in(-1,0,1):
                j=i+[dx,dy,dz];h=lambda k:np.modf(np.abs(np.sin(j@np.array([127.1,311.7,74.7])+k*19.19+seed)*43758.5453))[0];c=j+.5+.62*(np.stack([h(1),h(2),h(3)],1)-.5);d=np.linalg.norm(q-c,axis=1);m=d<b1;b2=np.where(m,b1,np.minimum(b2,d));id_=np.where(m,h(4),id_);b1=np.where(m,d,b1)
    return b1,b2-b1,id_
def bake(name,F,step,bump=None,deep=.02):
    """the fine net is counted, the light one is kept; its directions come from the fine clay with every bump on it"""
    t=time.time();P,N,Q=F.skin(pull=2);fine=len(Q)*2;ao0=None
    G=Field(F.lo,F.lo+F.h*(F.n-1),F.h*step);G.n=(F.n-1)//step+1;G.F=F.F[::step,::step,::step].copy();P,N,Q=G.skin(pull=2)
    for _ in range(3):P=P-F.grad(P)*np.clip(F.at(P),-G.h*.4,G.h*.4)[:,None]
    N=F.grad(P);T=tris(Q,P);ao=F.shade(P,N,reach=(.03,.08,.16,.3))
    if bump:
        d=bump(P,N);e=F.h*1.0;g=np.stack([bump(P+e*np.eye(3)[k],N)-bump(P-e*np.eye(3)[k],N) for k in range(3)],1)/(2*e);g-=N*(g*N).sum(1,keepdims=True);n=N-g;P=P+N*d[:,None];N=n/np.linalg.norm(n,axis=1,keepdims=True)
    f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);out=(f*N[T[:,0]]).sum(1);
    if (out>0).mean()<.5:T=T[:,::-1]
    print(f'{name}: fine {fine:,} triangles, baked {len(T):,}, {time.time()-t:.0f} s',flush=True);return P,N,T,ao
def pack(o,name,P,N,T,ao):
    lo,hi=P.min(0),P.max(0);k=np.lexsort((P[:,2],P[:,1],(P[:,0]-lo[0])//.05));r=np.empty(len(P),int);r[k]=np.arange(len(P));P,N,ao=P[k],N[k],ao[k];T=r[T];T=T[np.argsort(T.min(1))]
    d=np.diff(T.ravel(),prepend=0).astype(np.int32);o.update({name+'_p':((P-lo)/(hi-lo)*65535).round().astype(np.uint16),name+'_b':np.stack([lo,hi]).astype(np.float32),name+'_n':(N*127).round().astype(np.int8),name+'_a':(np.clip(ao,0,1)*255).astype(np.uint8),name+'_t':d})
# ------------------------------------------------ the frog.  one unit long, sits on y=0
def octo():
    F=Field((-1.12,-.12,-1.95),(1.12,1.72,1.0),.0085);k=.2
    F.add(ell((0,.86,-.80),(.80,.76,.98),rx(-26)),.2);F.add(ell((0,.30,.02),(.70,.52,.62)),.42);F.add(ell((0,.02,.18),(.62,.40,.55)),.3)
    F.add(both(lambda s:ell((s*.50,.46,.30),(.285,.27,.285))),.16);F.add(both(lambda s:ell((s*.46,.66,.20),(.23,.13,.25),rz(-14*s))),.10)       # eye hills and brows
    F.add(both(lambda s:cap((s*.42,-.05,.45),(s*.62,-.5,.95),.26,.24)),.25);F.add(both(lambda s:cap((s*.65,-.02,.1),(s*1.0,-.5,.35),.26,.24)),.25)
    F.add(both(lambda s:ell((s*.53,.47,.385),(.225,.225,.215))),.08)
    def rims(s,c_,r,k,R0,d):                                                                                    # a soft ring of skin round an eye
        d=np.asarray([s*d[0],d[1],d[2]],float);d/=np.linalg.norm(d);u=np.cross([0,1,0],d);u/=np.linalg.norm(u);v=np.cross(d,u);a=np.linspace(0,2*math.pi,40);q=np.array(c_)*[s,1,1];return [q+d*k+(u*math.cos(t)+v*math.sin(t))*r for t in a],[R0*(1+.25*max(math.sin(t),0)) for t in a]
    F.add(both(lambda s:chain(*rims(s,(.560,.485,.455),.196,.095,.034,(.32,0.05,1.)))),.035)
    F.add(both(lambda s:cap((s*.50,.70,.24),(s*.60,1.00,.10),.085,.028)),.09);F.add(both(lambda s:cap((s*.34,.68,.30),(s*.36,.85,.22),.06,.022)),.07);F.add(both(lambda s:cap((s*.70,.62,.12),(s*.82,.78,.02),.06,.022)),.07)      # soft horns over the eyes
    F.add(both(lambda s:chain([(s*.30,.24,.66),(s*.48,.19,.66),(s*.66,.24,.52)],[.02,.035,.02])),.05)               # a fold under each eye
    F.add(both(lambda s:ell((s*.560,.485,.455),(.207,.207,.207))),.010,carve=True)
    F.add(both(lambda s:ell((s*.80,.18,-.14),(.10,.13,.13))),.10)                                              # the little tubes he breathes with
    F.add(both(lambda s:ell((s*.88,.18,-.09),(.055,.075,.075))),.03,carve=True)
    def bump(P,N):
        b,e,i=cells(P,7.,2);up=np.clip(N[:,1]+.35,0,1);b2,e2,i2=cells(P,17.,9);return .030*np.clip(1-b/.42,0,1)**1.3*np.clip((i-.55)*2.6,0,1)*up+.0075*np.clip(1-b2/.5,0,1)*np.clip((i2-.3)*2,0,1)+.006*fbm(P*9,4,7)+.010*np.abs(fbm(P*[3.,9.,5.],3,11))*np.clip(1-np.abs(P[:,2]-.1)/.8,0,1)
    return bake('octo',F,2,bump)
# ------------------------------------------------ Ringlet's head.  one unit is half its length; the neck ends at z=-1 with radius .50
def ring():
    F=Field((-.80,-.82,-1.15),(.80,.86,1.25),.0075)
    F.add(cap((0,-.02,-1.3),(0,.0,-.45),.50,.50),.1);F.add(ell((0,.05,-.12),(.55,.50,.62)),.25);F.add(ell((0,-.13,.50),(.36,.27,.46)),.22);F.add(ell((0,-.08,.86),(.265,.185,.20)),.12);F.add(ell((0,-.30,.32),(.36,.17,.48)),.14)
    F.add(both(lambda s:ell((s*.40,-.14,.20),(.17,.17,.24))),.14)                                               # cheeks
    F.add(both(lambda s:ell((s*.335,.20,.26),(.205,.205,.215))),.09);F.add(both(lambda s:chain([(s*.17,.36,.48),(s*.33,.43,.34),(s*.47,.36,.12)],[.045,.055,.03])),.09)         # eye hills, soft brows
    F.add(both(lambda s:ell((s*.115,.055,.955),(.055,.045,.06))),.05);F.add(both(lambda s:ell((s*.125,.062,1.005),(.026,.018,.035))),.02,carve=True)
    L=[]
    for a in np.linspace(-1,1,61):
        u=abs(a);z=1.08-1.05*u**1.6;y=-.185+.10*u**2.0-.035*math.exp(-((u-.45)/.22)**2)+.05*max(u-.86,0)/.14;p=np.array([[math.copysign(t,a if a else 1),y,z] for t in np.linspace(0,.8,240)]);v=F.at(p);j=int(np.argmax(v>0));L.append((p[j] if v[0]<0 else np.array([0,y,z-.02]))*np.array([1,1,1]))
    c=len(L)//2
    for z in np.linspace(.8,1.25,200):
        if F.at(np.array([[0,-.185,z]]))[0]>0:L[c]=np.array([0,-.185,z]);break
    L=[q for q in L if q[2]<L[c][2]+.01];F.add(chain(L,[.017]*len(L)),.03,carve=True)
    F.add(both(lambda s:ell((s*.365,.205,.315),(.165,.165,.165))),.02,carve=True)
    def bump(P,N):
        b,e,i=cells(P*[1,1,.8],8.5,4);w=np.clip((-P[:,2]+.10)/.5,0,1)*np.clip(N[:,1]+.75,0,1);return w*(.018*np.clip(e/.22,0,1)-.004)+.0022*fbm(P*16,3,2)
    return bake('ring',F,2,bump)
# ------------------------------------------------ Old Salt's head.  one unit is half its length; neck to z=-1.3
if __name__=='__main__':
    f=HERE+'/baked.npz';o=dict(np.load(f)) if os.path.exists(f) else {}
    for n in sys.argv[1:] or['octo','ring']:pack(o,n,*globals()[n]())
    np.savez_compressed(f,**o);print(f,round(os.path.getsize(f)/1e6,2),'MB')
