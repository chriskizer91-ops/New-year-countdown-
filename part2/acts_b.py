"""PART 2, SHOTS 11 TO 19: one goes out, it is lit again from the water, one moon, twelve hoops, a flower, the carpet, good night.      T is always the second of "Every Night of the Year"
     import acts_b;acts_b.add(film)                                     lays the nine moments on a Film (year.dress(film) once, as always)
     python3 part2/acts_b.py still 107.3 138.3 …                         full-size pictures into NIGHTSHOW_OUT/look      (SIZE=960x540 for a quick look)
     python3 part2/acts_b.py strip 107.0 107.5                           a strip of small pictures, one after the other    python3 part2/acts_b.py flash 131 147    how bright from picture to picture
   where every night is, how it shines and turns: year.py.   the five small shapes: people.py.   the sky itself (black sun, circles of stars): nightshow/engine/heavens.py"""
import sys,os,math,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[q for q in(HERE,os.environ.get('ENGINE',os.path.join(HERE,'..','nightshow','engine'))) if q not in sys.path]
import year as Y
from runner import *
from more import settle,together,crossing,surface,wick,snow,lamps_of,_lit
import paper
from stage import LI
import people as folks,heavens as H_,lightplay as LP
from wonders import weave,_seg,_line,under,window,opening
ring=Y.ring;LITTLE=Y.LITTLE;OTHERS=np.arange(365)!=LITTLE;UP_,DN_=slice(LI['ar'],LI['ab']+1),slice(LI['br'],LI['bb']+1);near=Y.near;smooth=Y.smooth;keys=Y.keys;unit=Y.unit
TOUCH,MOON,DOWN=near(107.19),near(138.22),near(166.65)                                               # the flame crosses; one moon; all 365 touch the water
_path=lambda *k:(keys(*[(q[0],*q[1]) for q in k]),keys(*[(q[0],*q[2]) for q in k]),keys(*[(q[0],q[3]) for q in k]))
OURS={}                                                                                                # cameras that are not in shots.json: none any more
def view(T,j,hand=None):
    """the camera of shot j (from 1) out of shots.json, in somebody's hands"""
    e,a,f=OURS.get(j) or Y.LENS[j-1];return cam_(e(T),a(T),float(f(T)),T,Y.SHOTS[j-1]['camera']['hand'] if hand is None else hand)
def nights(T,only=None):s=Y.state(T);return Y.rows(T,only,s=s),s
def nearest(A,eye,n=12):
    """the lanterns that light snow and smoke near the lens"""
    d=np.linalg.norm(A[:,:3]-eye,axis=1);return lamps_of(A[np.argsort(d)[:n]])
def in_water(q,T):
    """the last word of a moment with people or lanterns on the water: boots and rims stand IN it"""
    return folks.water(q,T,steps=(),wet=.4,sink=0.)
L0=V(-1.0,0,-22.6)                                                                                     # the place on the water where the two lanterns meet
# ---------------------------------------------------------------- lines of light: one for each month, and rings on the water
_M=[int(np.nonzero(Y.MONTH==m)[0][0]) for m in range(1,13)];_A=np.arange(160)/160*TAU
def motes(T,cam,n,col,big=(.010,.026),seed=5,much=1.,fast=1.):
    """soft discs of light close to the lens: snow or dust in the lantern light, far out of focus.  something near in a picture where all else is far.  big: least and most, in picture heights"""
    e,a=np.asarray(cam[0],float),np.asarray(cam[1],float);f=unit(a-e);r=unit(np.cross(f,V(0,1,0) if abs(f[1])<.95 else V(0,0,-1)));up=np.cross(r,f);g=np.random.default_rng(seed);h=math.tan(math.radians(cam[2])/2);x=g.uniform(-1.8,1.8,n);y0=g.random(n);sp=g.uniform(.030,.055,n);ph=g.uniform(0,TAU,(2,n));y=(y0-sp*fast*T)%1;D=g.uniform(.7,1.8,n)
    k=ss(0,.12,y)*ss(1,.88,y)*(.55+.45*np.sin(T*.7+ph[0]))*g.uniform(.4,1,n)*much;x=x+.05*np.sin(T*.35+ph[1]);p=e+f*D[:,None]+r*(x*h*D)[:,None]+up*((y*2.3-1.15)*h*D)[:,None];w=g.uniform(*big,n)*2*h*D;return np.concatenate([p,p+r*1e-4,w[:,None],np.asarray(col)[None]*k[:,None],np.zeros((n,1))],1)
def hoop_lines(T,eye,out,rad,tip,high,much):
    """the hoops themselves, as fine threads of light, and the light that runs once round each"""
    o=[];run=sum(Y._go(T,near(t),_A,1.0) for t in(148.44,149.29,150.93));r=math.radians(tip)
    for m,i in enumerate(_M):
        a=Y.OUT[i];O=V(a[0],0,-a[1]);S_=V(a[1],0,a[0]);P=V(0,0,-24)+O*(out+rad*np.cos(_A)[:,None]*math.cos(r))+V(0,1,0)*(high+rad*np.cos(_A)[:,None]*math.sin(r))+S_*(rad*np.sin(_A))[:,None];c=Y.TINT[i]*[1.,.52,.20];o.append(_line(P,eye,c/c.max(),much*(.060+.055*np.sin(_A*2+T*.5+m)**2+.55*run)))
    return np.concatenate(o)
def petal_lines(T,eye):
    """the edge of every petal"""
    a=np.linspace(0,TAU,96,endpoint=False);t=.5-.52*np.cos(a);tc=np.clip(t,0,1);w=(np.sin(np.pi*tc**1.22)**.9+.17*(1-tc))*1.05+.02;sd=np.sign(np.sin(a))*np.minimum(1,np.abs(np.sin(a))*3)*w;up=1.5*float(ss(152.98,153.9,T)*(1-ss(154.2,155.7,T)));wide=float(ss(154.3,156.6,T));l=27.5+2.6*wide;run=Y._go(T,near(156.38),np.arctan2(sd*Y.LONG,t-.55)%TAU,1.0);g=.5+.5*float(ring(T,near(157.86),.6));o=[]
    for i in _M:
        q=Y.OUT[i];x=6.2+l*t;P=np.stack([q[0]*x+q[1]*l*(Y.LONG+.012*wide)*sd,.9+2.2*tc*tc+up*(.35+.65*tc),-q[1]*x+q[0]*l*(Y.LONG+.012*wide)*sd-24],1);c=Y.TINT[i]*[1.,.52,.20];o.append(_line(P,eye,c/c.max(),.050*g+.85*run,.0010))
    return np.concatenate(o)
def wide(T,t,x,z,col,v=6.,life=1.4,thin=.0011,eye=(0,2,0),n=360,crests=((0.,1.),(1.1,.5),(2.1,.25)),only=None):
    """a wide ring that runs out over the lake, seen from far.  only(P): how bright at each place.  end: where the line runs away from the eye it is seen end-on, all its light on one spot; that would stand there as a white post"""
    u=T-t;o=[np.zeros((0,11))]
    if 0<u<life*3.4:
        for back,k in crests:
            r=v*u**.92-back*v*.11
            if r>.2:n=int(np.clip(n*r/8,96,n*2.5));a=np.arange(n)/n*TAU;P=np.stack([x+r*np.cos(a),0*a+.02,z+r*np.sin(a)],1);D=P-np.asarray(eye,float);D/=np.linalg.norm(D,axis=1)[:,None];end=np.sqrt(np.maximum(1-(D[:,2]*np.cos(a)-D[:,0]*np.sin(a))**2,.004));o.append(_line(P,np.asarray(eye,float),col,k*end*math.exp(-u/life)*float(ss(0,.06,u))*(.65+.35*np.sin(a*3+x)*np.sin(a*5+z))*(only(P) if only else 1.),thin))
    return np.concatenate(o)
# ================================================================ 11  one goes out
POLE11=H_.look(-14.,58.)
CLOCK=((91.6,.12),)+tuple((near(t),k) for t,k in((92.42,.22),(93.41,.36),(94.40,.49),(95.39,.61),(96.38,.71),(97.37,.79),(98.36,.85)))      # seven ticks: the stars run on with each, a little less every time, and then they stand
def goes_out(T):
    q,s=nights(T);cam=view(T,11);eye=np.asarray(cam[0]);p=s['pos'][LITTLE]+V(0,.25,0);row=near(98.70);f=mix(9.2,float(np.linalg.norm(eye-p)),float(ss(95.5,99.0,T)))
    def at_(t):r=Y.state(min(t,101.16))['pos'][LITTLE];d=eye-r;d[1]=0;return r+unit(d)*.128+V(0,.004,0)
    lm=nearest(q['A'],eye);i=int(np.argmin(np.linalg.norm(q['A'][:,:3]-s['pos'][LITTLE],axis=1)));q['A']=q['A'].copy();q['A'][i,UP_]+=V(.010,.008,.024)*float(ss(near(99.05),near(99.05)+.5,T));return H_.into(together(dict(cam=cam,focus=f,K=30,expo=6.2,gsky=.55),q,dict(parts=np.concatenate([snow(T,eye,np.asarray(cam[1]),n=260,near=6,lamps=lm,much=.7*float(ss(101.6,99.,T))+.0),wick(T,near(99.05),at_,lamps=lm*[1,1,1,2.2,2.2,2.2],size=.9,thick=1.5)]))),H_.trails(T,91.6,98.36,steps=CLOCK,full=46.,pole=POLE11,speed=0.,light=1.2*(1-.62*float(ss(near(99.05),near(99.05)+1.3,T))),colour=1.8))
# ================================================================ 12  the light is still in the water
RIM=keys((100.4,1.36),(101.17,1.20),(102.02,1.02),(103.32,.76),(104.3,.545),(105.30,.32),(106.29,.115),(106.97,.018),(TOUCH,.002),(115.2,.002),(near(115.72),.012),(116.2,.14),(near(116.70),.46),(117.21,1.10))
def way(T):h=float(RIM(T));o=float(ss(.05,.60,h));return L0+V(.012*math.sin(T*.9)*o,h,.010*math.sin(T*.7)*o)
AZ12=-15.;SUN=(AZ12,17.5);SUNSIZE=9.2                                                                  # the black sun stands straight above the little one, and once more straight below it
_d12=keys((100.4,2.22),(101.17,2.20),(103.32,2.18),(104.3,2.12),(105.3,1.98),(106.29,1.62),(107.05,1.42),(108.4,1.40),(109.27,1.66),(110.27,2.70),(111.22,4.0),(113.24,4.9),(117.21,5.5));_h12=keys((100.4,.60),(103.32,.50),(105.3,.38),(106.3,.33),(108.5,.33),(110.27,.52),(111.22,.70),(113.24,.80),(117.21,.86))
_e12=keys((100.4,-40.),(101.17,-38.),(103.32,-27.5),(104.3,-19.),(105.3,-11.5),(106.29,-11.6),(107.05,-12.9),(108.4,-12.6),(109.27,-8.5),(110.0,-.8),(110.27,.8),(111.22,3.3),(113.24,3.9),(117.21,4.2));_f12=keys((100.4,44),(107.,44),(108.4,44),(111.3,57),(117.21,58))
def lens12(T):
    """at first we see only water, and deep in it a burning lantern: nothing stands above it.  it comes up, we lift our eyes with it, and there the dark one comes down to meet it.  then the view opens and looks up"""
    a=math.radians(AZ12);d,h,el=float(_d12(T)),float(_h12(T)),math.radians(float(_e12(T)));e=L0+V(-math.sin(a)*d,h,math.cos(a)*d);return e,e+8*V(math.sin(a)*math.cos(el),math.sin(el),-math.cos(a)*math.cos(el)),float(_f12(T))
def small_ring(T,t0,eye,col,v=.46,life=.75,n=200):
    """the fine ring of one drop.  what comes too near the lens fades: it would be a hoop out of focus"""
    u=T-t0;o=[np.zeros((0,11))]
    for back,k in((0.,1.),(.22,.6),(.42,.35)):
        x=u-back
        if 0<x<life*4:a=np.arange(n)/n*TAU;r=.02+v*x**.9;P=np.stack([L0[0]+r*np.cos(a),0*a+.004,L0[2]+r*np.sin(a)],1);D=np.linalg.norm(P-eye,axis=1);o.append(_line(P,eye,col,k*math.exp(-x/life)*ss(.75,1.5,D)*min(1,r/.30),.0010))
    return np.concatenate(o)
CALLS=[near(t) for t in(102.02,103.32,105.30,106.29,106.97)]                                            # the flame in the water gets up, each time nearer
DROPS=[near(104.30),near(105.30)]                                                                      # from the rim of the dark one a drop falls into the flame
CROSS=crossing(way,TOUCH,size=.5,day=0,fire=1.05,tint=(1.,.86,1.9),yaw=lambda T:math.radians(90-AZ12*-1)+.10*float(ss(107,101,T))*math.sin(T*.8),moonk=lambda T:3+float(ss(near(108.29)-.02,near(108.29)+.45,T)),tilt=lambda T:(.025*math.sin(T*1.13),.022*math.sin(T*.97)),below=lambda T:.74+.42*sum(float(ring(T,t,.35)) for t in CALLS))
def dim(A,T):
    """the dark lantern is not a grey hole: the night lies on its shoulders, and the flame in the water shines up into it"""
    k=float(ss(TOUCH+.1,TOUCH,T))
    if k<=0:return A
    A=A.copy();A[:,UP_]=A[:,UP_]*(1-.62*k)+V(.004,.003,.012)*k;A[:,DN_]=A[:,DN_]*(1-.62*k)+V(.037,.0125,.008)*k;return A
class black_sun(H_.eclipse):
    """the black sun in the middle of the night: a round hole takes the stars away (hole), a bead of light lights at its edge (t0), the crown bursts out (t2), the second bead (t3), and it is gone (t4)"""
    def __init__(s,T,hole,t0,t2,t3,t4,**k):
        super().__init__(T,t2,t3,day=0.,**k);s.dark=float(ss(hole,hole+.9,T)*ss(t4,t4-.7,T));s.light*=float(ss(t0-.03,t0+.10,T)*(1-smooth((T-t3-.15)/(t4-.3-t3-.15))))
        s.open=.05                                                                                           # an even round edge
    def first(s,q):return q
    def paint(s,k):
        """as in heavens.py, but the edge of the disc is drawn anew: finer, without the hills of the moon.  over a night sky they look like the teeth of a wheel"""
        me=s;z=s.size/2
        class soft:
            def __getattr__(_,n):return getattr(k,n)
            def lay(_,X,c,r,u,hw,*a,**q):
                if q.get('over')!=1.:return k.lay(X,c,r,u,hw,*a,**q)
                n=900;y,x=np.mgrid[0:n,0:n].astype(np.float32);x=((x+.5)/n*2-1)*1.3;y=(1-(y+.5)/n*2)*1.3;px=.009;ro=np.hypot(x,y);sun=1-ss(1-px,1+px,np.hypot(x+me.x,y));mo=1-ss(-px,px,np.hypot(x-me.x,y)-me.R+.006)
                lum=sun*(1-mo)*np.sqrt(np.maximum(1-.6*np.clip(ro,0,1)**2,.1))*mix(3.2,.62,min(me.open*7,1.))*me.light;es=.0001*me.dark*H_.moonface_small(n)*mo
                k.lay(np.stack([lum+es*.8,lum*.84+es*.85,lum*.58+es*1.1,mo*float(ss(.35,.75,me.dark))],-1)-np.array([1,1,1,0])*(.0016*me.total*me.light*(mo>.98)[...,None]),c,r,u,hw,*a,**q)
        super().paint(soft())
def sunlight(T):
    """how strongly the black sun shines, 0 to 1"""
    return float((.30*ss(near(110.27)-.03,near(110.27)+.10,T)+.70*ss(near(111.22)-.05,near(111.22)+.55,T))*ss(115.9,114.9,T))
_g12=np.random.default_rng(29);_n12=26;_ra=np.sqrt(_g12.uniform(.10,1.,_n12))*2.9;_ph=_g12.uniform(0,TAU,_n12)
SLEEPERS=np.stack([L0[0]+_ra*np.cos(np.arange(_n12)*2.39996+.7),0*_ra+.006,L0[2]-.35+_ra*np.sin(np.arange(_n12)*2.39996+.7)],1)
def sleepers(T,eye):
    """a few stars asleep on the water round the flame.  they breathe, and every time the flame gets up a breath of light goes out from it over them"""
    if not 100.5<T<107.2:return np.zeros((0,11))
    d=np.hypot(SLEEPERS[:,0]-L0[0],SLEEPERS[:,2]-L0[2]);k=.34+.16*np.sin(T*1.1+_ph)+sum(1.25*np.where(T-t-d*.16>0,np.exp(-np.maximum(T-t-d*.16,0)/.42),np.exp(np.minimum(T-t-d*.16,0)/.05)) for t in CALLS);D=np.linalg.norm(SLEEPERS-eye,axis=1);k=k*float(ss(107.1,105.6,T))*ss(1.9,2.7,D)*(.55+.45*np.cos(_ph*3));c=np.where((np.arange(_n12)%3==0)[:,None],V(.62,.70,1.),V(1.,.72,.42))
    return np.concatenate([np.concatenate([SLEEPERS,SLEEPERS+1e-4,r*(.6+.4*np.sin(_ph)**2)[:,None],c*(b*k)[:,None],np.zeros((_n12,1))],1) for r,b in((.0055,1.3),(.024,.050),(.09,.0045))])
def net12(T):
    """the flame in the water throws a slow golden net on the salt; it grows with every call.  the water before the lens stays dark and quiet"""
    g=float(ss(106.6,104.9,T))*(.42+.85*sum(float(ring(T,t,.60)) for t in CALLS));w=way(T);return LP.caustic(T,lamps=[(w[0],.34,w[2]-.15,.042*g,.021*g,.0075*g)],mesh=.150,reach=2.0,pace=.7,sharp=.9,strong=1.,crisp=1.)
def pokes12(w,t,dt):
    CROSS.poke(w,t,dt)
    for t0 in DROPS:
        if hit(t0,t,dt):w.drop(L0[0],L0[2],.030,-.0060)
def from_the_water(T):
    e,a,f=lens12(T);cam=cam_(e,a,f,T,.22);eye=np.asarray(cam[0]);c=CROSS(T,eye);c['Ad']=c['Ud']=np.array([paper.RING]);c['A']=dim(c['A'],T);rim=way(T);s=Y.state(max(T,101.171));p=s['pos']-eye;p/=np.linalg.norm(p,axis=1)[:,None];far=p@H_.look(*SUN)<math.cos(math.radians(50));P_=[]      # nobody hangs before the black sun
    for t0 in DROPS:
        u=t0-T;h=float(RIM(t0))
        if 0<u<math.sqrt(2*h/9.8):y=h-4.9*(math.sqrt(2*h/9.8)-u)**2;P_.append(np.array([[L0[0],y,L0[2],L0[0],y+.012,L0[2],.0042,1.3,.62,.24,0.]]))
        P_.append(small_ring(T,t0,eye,V(1.,.56,.24)*.30))
    for t0,k in((near(109.27),.55),(near(111.22),1.),(near(113.24),.9),(near(114.70),.6)):P_.append(wide(T,t0,L0[0],L0[2],V(.16,.125,.110)*k,v=5.5,life=1.3,eye=eye,n=1400,thin=.0011))
    if T<107.4:P_+=[snow(T,eye,np.asarray(a),n=170,near=5,lamps=lamps_of(c['U']),much=.8*float(ss(107.4,105.8,T))),motes(T,cam,9,V(.020,.015,.026),(.008,.022),31,much=float(ss(107.4,106.,T)),fast=.8)]      # the last snow of the shot before: flakes come down, and in the mirror they come up
    P_=[x for x in P_ if len(x)];on=sunlight(T);op=float(ss(109.,111.5,T));q=dict(cam=cam,focus=float(np.linalg.norm(eye-(L0+V(0,.02,.13)))),K=mix(45,14,op),expo=6.2,gsky=.55,gstar=1.05,rough=.006*op+.012*on,amp=mix(.0008,.0026,op)+.0024*on,lights=[[eye[0]+300*math.sin(math.radians(AZ12)),84,eye[2]-300*math.cos(math.radians(AZ12)),*(V(1.,.90,.92)*1500*on)]])
    q=together(q,Y.rows(T if T>101.171 else 101.171,OTHERS&far,s=s),c,dict(parts=np.concatenate(P_+[sleepers(T,eye)])));q=in_water(q,T)
    if T<107.:q=LP.lay(q,net12(T))
    return H_.into(q,black_sun(T,109.35,near(110.27),near(111.22),near(114.70),115.9,at=SUN,size=SUNSIZE)) if T>109.3 else q
# ================================================================ 13  weightless
def weightless(T):
    """close behind the little one, round the whole wheel from May to August, under the hanging nights: dark ones come towards us, wake as it passes, and rush softly past the lens"""
    q,s=nights(T);e,a,f=Y.lens13(T);cam=cam_(e,a,f,T,.35);eye=np.asarray(cam[0]);p=s['pos'][LITTLE]+V(0,.25,0);c_=q['A'][:,:3]+V(0,.45,0)-eye;d=np.linalg.norm(c_,axis=1);q['A']=q['A'].copy();q['A'][:,LI['fade']]*=np.where(q['Ad']==paper.RING,1.,ss(3.8,6.0,d));return together(dict(cam=cam,focus=float(np.linalg.norm(eye-p))+.5,K=22,expo=6.2,gsky=.55),q,dict(parts=np.concatenate([Y.trail13(T,eye),motes(T*2.,cam,12,V(.030,.021,.022),(.005,.014),21,fast=1.)])))
# ================================================================ 14  the whole year
def mist(T,rows,col):
    """thin banks of haze: rows of x y z radius, how thick, drift"""
    return np.array([[x+g*T,y,z,r,.4*i+.03*T*(-1)**i,i%8,*(np.asarray(col)*k),k,.3,.6] for i,(x,y,z,r,k,g) in enumerate(rows)],float)
TURN14=((123.15,.05),(near(125.23),.16),(near(127.15),.30),(near(129.10),.42),(near(129.51),.55),(near(129.94),.70),(near(130.43),.88),(131.2,.93))      # the sky, which stood still since the little flame went out, turns again: round the hub of the year
def whole_year(T):
    q,s=nights(T);cam=view(T,14);eye=np.asarray(cam[0]);R_=[wide(T,near(t),0,-24,V(.105,.066,.030)*k,v=17.,life=1.5,eye=eye,n=300,crests=((0.,1.),(.9,.35)),only=lambda P:ss(3,14,np.hypot(P[:,0],P[:,2]+24))) for t,k in((123.15,1.2),(125.23,.7),(127.15,.8),(129.10,.6),(129.51,.9),(129.94,.8),(130.43,.9))]
    e_=float(ss(123.4,130.9,T));C,ln=mix(V(0,41,-58),V(0,44,-58),e_),math.radians(mix(56,72,e_));go=Y.turned(T)
    R_.append(window(T,eye,lambda r,a:Y.disc(r,a-go,0*r,C,ln)));b=float(ring(T,near(126.62),.55))*float(ss(0,.05,T-near(126.62)+.03));p=s['pos'][LITTLE]+V(0,.45,0);R_.append(np.array([[*p,*p,r,*(V(1.,.46,.18)*k*b),0] for r,k in((.35,3.),(1.3,.25),(3.2,.05))]))      # a glint of the little one
    return H_.into(in_water(together(dict(cam=cam,focus=95.,K=4.,expo=6.2,gsky=.55,rough=.003,amp=.0026),q,dict(parts=np.concatenate(R_+[motes(T,cam,8,V(.030,.017,.012),(.005,.013))]),puffs=mist(T-123,[(-15,.7,30,5.5,.10,.12),(9,.5,33,4.5,.09,.10),(17,.9,22,7,.10,.08),(-24,1.,14,8,.10,.14),(2,.4,38,3.0,.06,.09)],(.55,.30,.62)))),T),H_.trails(T,123.15,130.43,steps=TURN14,full=60.,pole=C-eye,speed=1.2,light=1.25,colour=1.8))
# ================================================================ 15  all the moons are one moon
ROAD=lambda e:(lambda P:np.exp(-((np.arctan2(P[:,0]-e[0],-(P[:,2]-e[2]))-math.atan2(-e[0],125+e[2]))/.27)**4)*ss(1.5,6,e[2]-P[:,2]))        # only where the moon lies on the water
NEAR15=(-11.,-34.,28.,1024,3.2)                                                                       # near us the rings are real waves: the road of light bends over them
def rings15(w,t,dt):
    for t0,k in((MOON,1.),(near(140.51),.9),(near(141.69),.7),(near(143.0),.7)):
        if hit(t0,t,dt):w.drop(2.2,-28.5,.60,-.16*k)
ENTER15=[near(t) for t in(140.51,141.01,141.69,142.33,143.00)]                                          # five cranes: each comes before the moon on a sound of its own ...
LEAVE15=[near(t) for t in(143.97,144.47,144.97,145.64,146.45)]                                          # ... and goes out of it again on another, the last one just before the moon lets go
SIZE15,RATE15=1.85,1/.987                                                                               # their size, wing beats a second: one on every second beat of the song
crane_=folks.other('crane')
def bird15(j,T):
    """a slanting line from the left to the right, over the bright land of the moon and a little towards us"""
    e=np.asarray(Y.LENS[14][0](T),float);v0=-.10-.082*j;r0=math.sqrt(1-v0*v0);v1=v0+.30;r1=math.sqrt(1-v1*v1);x=(T-ENTER15[j])/(LEAVE15[j]-ENTER15[j]);u=mix(-r0,r1,x);far=44.*math.exp(-.33*x)+1.5*(j%2);k=far/(e[2]-Y.MID[2]);c=e+(Y.MID-e)*k;r=Y.BIG*k
    return V(c[0]+r*u,c[1]+r*(v0+.30*x)+.16*math.sin(T*.9+j*1.7),c[2])
def cranes15(T,c):
    o=[]
    for j in range(5):
        if ENTER15[j]-1.9<T<LEAVE15[j]+3.4:o+=crane_.crane(T,lambda t,j=j:bird15(j,t),'fly',rate=RATE15,phase=1.38+TAU*RATE15*(T-near(141.99)-.05*j),size=SIZE15,detail=1,cam=c,k=j*1.3,key=(-.05,.35,-.93,.035,.026,.016),bl=.01,amb=.06)
    for b in o:b['V']=b['V'].copy();b['V'][:,6:9]*=.10                                                    # dark shapes, nothing else
    return o
def one_moon(T):
    q,s=nights(T);cam=view(T,15);eye=np.asarray(cam[0]);on=float(np.clip(Y.light(T).sum()/Y.MOONFIRE.sum(),0,1.3));full=1+.5*float(ring(T,MOON,.6))
    R_=[]
    for t,k in((MOON,1.1),(near(140.51),1.9),(near(141.69),1.6),(near(143.0),1.6)):                        # a ring runs along the road, from far away towards us
        u=T-t
        if not 0<u<2.6:continue
        for b,kb in((0.,1.),(.16,.5),(.30,.25)):
            r=62*(1-math.exp(-max(u-b,0)/.62));n=240;a=np.linspace(-1.25,1.25,n);P=np.stack([1.2+r*np.sin(a),0*a+.02,-68+r*np.cos(a)],1)
            if r>16:g=k*kb*float(ss(16,40,r))*math.exp(-u/1.3);R_.append(_line(P,eye,V(.42,.32,.20),g*ROAD(eye)(P)**2*.45*(.6+.4*np.sin(a*23+u*3)),.0011,.014)[:-1])
    R_=np.concatenate(R_) if R_ else np.zeros((0,11))
    return in_water(together(dict(cam=cam,focus=120.,K=3.,expo=6.2,**folks.shapes(T,(0,30,-125),dark=.05,bl=.55,amb=.20,edge=(-.05,.38,-.92,*(V(.62,.46,.29)*(.08+.16*on*full))),lod=1)),q,Y.moonlight(T),dict(parts=R_,bodies=cranes15(T,cam))),T)
# ================================================================ 16  twelve hoops
def twelve(T):
    q,s=nights(T);cam=view(T,16);eye=np.asarray(cam[0]);dn=2.6*math.exp(-max(T-146.86,0)/1.0);R_=[hoop_lines(T,eye,15,19,30,12.8+dn,.55+.45*float(ss(146.8,147.05,T)))]
    for i in _M:a=Y.OUT[i];R_.append(wide(T,near(146.86),a[0]*2.6,-a[1]*2.6-24,V(.085,.054,.025),v=2.6,life=1.6,eye=eye,n=170,crests=((0.,1.),)))
    R_+=[wide(T,near(t),0,-24,V(.075,.047,.021),v=6.,eye=eye,crests=((0.,1.),(1.1,.4))) for t in(148.44,149.29,150.93)]
    return in_water(together(dict(cam=cam,focus=22.,K=8.,expo=6.2,gsky=.55,rough=.012,amp=.004,**folks.shapes(T,(0,14,-60),dark=.06,bl=1.0,amb=.22,edge=(.05,.60,-.80,.20,.12,.056),lod=1)),q,dict(parts=np.concatenate(R_))),T)
# ================================================================ 17  a flower from above
OPEN17=((153.58,12,1,9.,43.,.17,V(1.,.50,.30),.110),(153.90,24,1,20.,50.,.115,V(1.,.34,.44),.100),(154.59,12,0,34.,60.,.21,V(1.,.30,.62),.120),(155.88,24,1,40.,72.,.13,V(.74,.30,1.),.120),(157.86,24,0,56.,96.,.15,V(.40,.36,1.),.120))      # on the drums the lake opens a larger flower round the flower of the nights
class still(H_.Piece):
    """the Milky Way steps back: seen from straight above, a piece of it would lie beside the flower like a stain"""
    def paint(s,k):k.river(.92)
def flower(T):
    q,s=nights(T);cam=view(T,17);eye=np.asarray(cam[0]);R_=[petal_lines(T,eye),opening(T,eye,OPEN17)]+[wide(T,near(t),0,-24,V(.075,.047,.022)*k,v=7.5,life=1.5,eye=eye,n=300,thin=.0010,crests=((0.,1.),)) for t,k in((152.94,1.2),(153.58,1.),(154.59,.8),(156.38,1.1),(157.86,.8))]
    return H_.into(in_water(together(dict(cam=cam,focus=80.,K=4.,expo=6.2,gsky=.55,rough=.006,amp=.003),q,dict(parts=np.concatenate(R_+[motes(T,cam,8,V(.026,.016,.013),(.005,.014),9)]))),T),still())
# ================================================================ 18  the year lies down on the water
NEAR18=(-14.,-26.,28.,1024,1.35)                                                                      # the square of water that really moves
def splash_down(w,t,dt):
    if hit(DOWN,t,dt):
        for x,z in Y.CARPET:
            if NEAR18[0]+1<x<NEAR18[0]+27 and NEAR18[1]+1<z<NEAR18[1]+27:
                for a in np.arange(9)/9*TAU:w.drop(x+.16*math.cos(a),z+.16*math.sin(a),.10,-.007)
    for t0 in(near(169.78),near(170.62)):
        if hit(t0,t,dt):w.drop(Y.CARPET[LITTLE][0],Y.CARPET[LITTLE][1],.16,-.006)
def lies_down(T):
    q,s=nights(T);cam=view(T,18);eye=np.asarray(cam[0]);f=mix(7.,float(np.linalg.norm(eye-s['pos'][LITTLE])),float(ss(163.5,166.,T)));P_=weave(T,DOWN,near(167.16),eye)
    M=P_[np.hypot(P_[:,0]-eye[0],P_[:,2]-eye[2])<24].copy();M[:,[1,4]]*=-1;M[:,7:10]*=-ss(24,13,np.hypot(M[:,0]-eye[0],M[:,2]-eye[2]))[:,None]          # the rings lie on the water: near us their own mirror image, torn into loops by the waves, is taken away again
    q=together(dict(cam=cam,focus=f,K=16.,expo=6.2,gsky=.55,rough=.006,amp=.0022),q,dict(parts=P_,partsU=M,lights=Y.lamp(T)))
    return in_water(together(q,folks.shapes(T,(0,2.,-60),dark=.14,bl=1.3,amb=.3,edge=(0,.25,-.97,.22,.13,.06))),T)
# ================================================================ 19  good night
_L=Y._L6;BYE=surface(lambda T:V(0,float(_L(T))+.004*math.sin(T*1.7)*float(ss(177.4,176.5,T)),-12.2),.5,day=0,tint=(1.,.86,1.9),span=(176,182),strong=.7,fire=lambda T:float(Y.lit_little(T)),moonk=4.,yaw=math.pi/2)
def swallow(w,t,dt):
    BYE.poke(w,t,dt)
    for i in _close:
        if hit(Y.SINK[i]+.85,t,dt):w.drop(*Y.SLEEP[i],.12,-.010)
_close=[i for i in range(365) if i!=LITTLE and abs(Y.SLEEP[i,0])<3.8 and -15.0<Y.SLEEP[i,1]<-7.4]
def farewell(T):
    """a ring of light where each night went under"""
    o=[np.zeros((0,11))];e=np.asarray(view(T,19,.4)[0])
    for i in np.nonzero(OTHERS&(Y.SINK+.85<T)&(Y.SINK+4.0>T))[0]:
        x,z=Y.SLEEP[i];d=math.hypot(x,z);c=Y.TINT[i]*[1.,.5,.17]
        u=T-Y.SINK[i]-.85                                                                             # when its top is under, not before: else the ring sits on it like a hat
        if d<60 and u>0:n=int(np.interp(d,(4,30),(150,40)));a=np.arange(n)/n*TAU;r=.12+.62*u;o.append(_line(np.stack([x+r*np.cos(a),0*a+.010,z+r*np.sin(a)],1),e,c/c.max()*[1.,.8,.6]*.075*(.4+.6*Y.MOON[i])*float(ss(55,18,d)*ss(0,.12,u))*math.exp(-u/.8),1.,.0008,.006))
    return np.concatenate(o)
def good_night(T):
    q,s=nights(T,OTHERS);cam=view(T,19,.4);eye=np.asarray(cam[0]);c=BYE(T,eye);c['Ud']=np.array([paper.RING]*len(c['Ud']))
    if 'Ad' in c:c['Ad']=np.array([paper.RING])
    u=T-near(179.28);b=float(ss(-.35,0,u))*math.exp(-max(u,0)/.20);g=V(0,-1.55,-12.2);sp=np.array([[*g,*g,r,*(V(1.,.42,.12)*k*b),0] for r,k in((.020,2.2),(.09,.10),(.28,.014))])
    return settle(together(dict(cam=cam,focus=12.,K=10.,expo=6.2,gsky=.55,gstar=1.,amp=.0010),q,c,dict(parts=farewell(T),partsU=sp)),T,173.,179.64,things=(179.55,179.97))
# ================================================================ all of it on one film
ACTS=[(92.42,101.17,goes_out,None,0.),(101.17,117.21,from_the_water,((-4,-25.6,6,1024,.5),pokes12),.6),(117.21,123.15,weightless,None,0.),(123.15,131.11,whole_year,None,0.),(131.11,146.86,one_moon,(NEAR15,rings15),0.),(146.86,152.94,twelve,None,0.),(152.94,158.87,flower,None,0.),(158.87,170.81,lies_down,(NEAR18,splash_down),0.),(170.81,182.64,good_night,((-4,-15.2,8,1024,.6),swallow),0.)]
def add(film):
    for a,b,f,w,m in ACTS:film.act(a,b,w,melt=m)(f)
    return film
if 'show' in sys.modules:add(sys.modules['show'].film)                                            # opened by show.py
if __name__=='__main__':
    film=add(Film(end=182.64,out=OUT+'film'));Y.dress(film);a=sys.argv[1:] or ['help']
    if a[0]=='strip':
        t0,t1=float(a[1]),float(a[2]);n=int(a[3]) if len(a)>3 else 1;I=range(int(round(t0*FPS)),int(round(t1*FPS))+1,n);o=[cv2.putText(film.draw(i).copy(),'%.2f'%(i/FPS),(6,18),0,.5,(255,255,255),1) for i in I];c=5;o+=[o[0]*0]*(-len(o)%c);os.makedirs(LOOK,exist_ok=True);f=LOOK+'strip%06.2f.jpg'%t0;cv2.imwrite(f,np.vstack([np.hstack(o[k:k+c]) for k in range(0,len(o),c)])[...,::-1]);print(f)
    elif a[0]=='flash':                                                                              # SIZE=480x270.  how much of the picture jumps, up and down
        t0,t1=float(a[1]),float(a[2]);L=[]
        for i in range(int(round(t0*FPS)),int(round(t1*FPS))+1):x=cv2.resize(film.draw(i),(96,54),interpolation=cv2.INTER_AREA).astype(float)/255;x=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4);L.append(x@[.2126,.7152,.0722])
        L=np.array(L);D=np.diff(L,axis=0);ref=L[0].copy();way_=np.zeros(ref.shape);sw=[]                 # a swing: a tenth of full light or more, one way, since the last turn
        hi,lo=L[0].copy(),L[0].copy();st=np.zeros(ref.shape,int)
        for n,x in enumerate(L):
            hi=np.maximum(hi,x);lo=np.minimum(lo,x);u=(x-lo>=.10)&(st<=0);d=(hi-x>=.10)&(st>=0)
            if u.mean()>.02:sw.append((round(t0+n/FPS,2),'up %d%%'%(100*u.mean())))
            if d.mean()>.02:sw.append((round(t0+n/FPS,2),'down %d%%'%(100*d.mean())))
            st[u]=1;hi[u]=x[u];lo[u]=x[u];st[d]=-1;lo[d]=x[d];hi[d]=x[d];hi=np.where(st>0,np.maximum(hi,x),hi);lo=np.where(st<0,np.minimum(lo,x),lo)
        print('%.2f to %.2f: mean light %.3f to %.3f, biggest step of the mean %.4f; places that swing by a tenth of full light:'%(t0,t1,L.mean((1,2)).min(),L.mean((1,2)).max(),np.abs(np.diff(L.mean((1,2)))).max()),*(sw or ['none']))
    else:film.main()
