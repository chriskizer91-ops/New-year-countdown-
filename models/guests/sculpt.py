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
def frog():
    F=Field((-.62,-.03,-.62),(.62,.78,.62),.0045);k=.07
    F.add(ell((0,.265,-.13),(.255,.195,.385),rx(26)),k);F.add(ell((0,.43,.17),(.245,.150,.245),rx(8)),.10);F.add(ell((0,.405,.29),(.175,.095,.150)),.08);F.add(ell((0,.32,.20),(.17,.11,.16)),.09)
    F.add(both(lambda s:ell((s*.150,.555,.185),(.088,.085,.090))),.05)                                     # eye hills
    F.add(both(lambda s:cap((s*.13,.20,-.38),(s*.405,.235,-.01),.105,.082)),.06);F.add(both(lambda s:cap((s*.405,.225,.0),(s*.325,.060,-.36),.068,.042)),.022)
    F.add(both(lambda s:cap((s*.325,.055,-.36),(s*.390,.030,-.10),.040,.030)),.03)
    for a,l in((-34,.20),(-10,.27),(12,.25),(36,.18)):                                                      # long toes with round pads
        def toe(s):
            d=np.array([s*math.sin(math.radians(a+14)),0,math.cos(math.radians(a+14))]);p=np.array([s*.390,.024,-.10]);q=p+d*l*.55+[0,.012,0];e=p+d*l;return [cap(p,q,.024,.015),cap(q,e-[0,.006,0],.015,.013),ell(e-[0,.004,0],(.034,.016,.034))]
        F.add(both(toe),.016)
    for a in(-24,1,26):F.add(both(lambda s:ell((s*(.39+.085*math.sin(math.radians(a+15))),.016,-.10+.085*math.cos(math.radians(a+15))),(.05,.007,.06))),.02)   # the web
    F.add(both(lambda s:cap((s*.195,.330,.06),(s*.320,.190,.085),.070,.048)),.06);F.add(both(lambda s:cap((s*.320,.190,.085),(s*.255,.050,.235),.047,.034)),.03)
    for a,l in((-48,.12),(-14,.155),(18,.155),(52,.12)):
        def fin(s):
            d=np.array([s*math.sin(math.radians(a+8)),0,math.cos(math.radians(a+8))]);p=np.array([s*.255,.030,.235]);e=p+d*l;return [cap(p,e-[0,.010,0],.023,.013),ell(e-[0,.010,0],(.031,.015,.031))]
        F.add(both(fin),.016)
    F.add(both(lambda s:chain([(s*.18,.51,.05),(s*.215,.44,-.06),(s*.19,.40,-.25),(s*.12,.335,-.44)],[.016,.019,.017,.008])),.03)       # the fold down the back
    F.add(both(lambda s:ell((s*.238,.462,.060),(.018,.045,.045),rx(20))),.012)                                                                  # ear drum
    L=[]                                                                                                       # the smile: a fine line laid on the skin
    for a in np.linspace(-108,108,56):
        r=math.radians(a);u=abs(a)/108;d=np.array([math.sin(r)*.98,0,math.cos(r)]);c=np.array([0,.392+.030*u**2.2+.018*max(u-.8,0)/.2,.16]);p=np.array([c+d*t for t in np.linspace(.10,.5,140)]);v=F.at(p);j=int(np.argmax(v>0));L.append(p[j] if v.max()>0 else p[-1])
    F.add(chain(L,[.0085]*len(L)),.012,carve=True);F.add(both(lambda s:ell((s*.052,.452,.425),(.011,.008,.012))),.012,carve=True)
    F.add(both(lambda s:ell((s*.158,.560,.205),(.074,.074,.074))),.010,carve=True)                              # the socket: the eye is a ball of its own
    def bump(P,N):
        b,e,i=cells(P,30.,3);back=np.clip(N[:,1]*1.2+.25,0,1);w=np.clip((i-.45)*2,0,1)*back;return .0045*w*np.clip(1-b/.42,0,1)**1.2+.0009*fbm(P*60,3,5)
    return bake('frog',F,2,bump)
# ------------------------------------------------ Octave's head.  one unit is half his width; the water stands at y=0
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
def rims(s,c_,r,k,R0,d):
    """a soft ring of skin round an eye"""
    d=np.asarray([s*d[0],d[1],d[2]],float);d/=np.linalg.norm(d);u=np.cross([0,1,0],d);u/=np.linalg.norm(u);v=np.cross(d,u);a=np.linspace(0,2*math.pi,40);q=np.array(c_)*[s,1,1];return [q+d*k+(u*math.cos(t)+v*math.sin(t))*r for t in a],[R0*(1+.45*max(math.sin(t),0)) for t in a]
def salt():
    F=Field((-.85,-.75,-1.45),(.85,.80,1.15),.0075)
    F.add(cap((0,-.10,-1.6),(0,-.03,-.45),.36,.35),.1);F.add(ell((0,.07,-.10),(.50,.41,.60)),.26);F.add(ell((0,.05,.40),(.36,.31,.46)),.22);F.add(ell((0,.02,.74),(.19,.21,.24)),.14);F.add(chain([(0,.10,.82),(0,-.02,.95),(0,-.145,.965)],[.10,.075,.035]),.08)      # skull, snout, the hook of the beak
    F.add(ell((0,-.25,.26),(.33,.14,.50)),.10);F.add(ell((0,-.20,.72),(.13,.08,.17)),.08);F.add(both(lambda s:ell((s*.37,-.10,.02),(.15,.17,.24))),.14)             # the lower jaw, cheeks
    F.add(both(lambda s:ell((s*.375,.15,.335),(.165,.175,.19))),.10);F.add(both(lambda s:chain(*rims(s,(.425,.150,.375),.135,.045,.036,(1.,.02,.55)))),.04);F.add(both(lambda s:chain([(s*.24,.30,.52),(s*.41,.345,.36),(s*.47,.27,.14)],[.035,.055,.03])),.09)
    for z in(-.72,-.86,-1.0,-1.14,-1.28):F.add(chain([(.40*math.sin(t),-.085+.385*math.cos(t)*.98,z+.03*math.cos(t*2)) for t in np.linspace(-2.2,2.2,30)],[.018]*30),.05)           # folds of the neck
    L=[]
    for a in np.linspace(-1,1,61):
        u=abs(a);z=1.02-1.0*u**1.4;y=-.150-.035*math.exp(-(u/.10)**2)*0+.016*math.cos(u*7)+.075*max(u-.55,0)/.45;p=np.array([[math.copysign(t,a if a else 1),y,z] for t in np.linspace(0,.8,240)]);v=F.at(p);j=int(np.argmax(v>0))
        if v[0]<0:L.append(p[j])
    F.add(chain(L,[.015]*len(L)),.03,carve=True);F.add(both(lambda s:ell((s*.060,.120,.920),(.026,.020,.05))),.02,carve=True)
    F.add(both(lambda s:ell((s*.425,.150,.375),(.138,.138,.138))),.010,carve=True)
    def bump(P,N):
        b,e,i=cells(P,4.6,6);b2,e2,i2=cells(P,14.,8);w=np.clip((.50-P[:,2])/.35,0,1);return w*(.013*np.clip(e/.20,0,1)**.7-.005)+.003*np.clip(1-b2/.5,0,1)+.0035*fbm(P*9,4,3)
    return bake('salt',F,2,bump)
if __name__=='__main__':
    f=HERE+'/baked.npz';o=dict(np.load(f)) if os.path.exists(f) else {}
    for n in sys.argv[1:] or['frog','octo','ring','salt']:pack(o,n,*globals()[n]())
    np.savez_compressed(f,**o);print(f,round(os.path.getsize(f)/1e6,2),'MB')
