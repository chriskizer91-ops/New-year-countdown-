"""PART 2, SHOTS 11 TO 19: one goes out, it is lit again from the water, one moon, twelve hoops, a flower, the carpet, good night.      T is always the second of "Every Night of the Year"
     import acts_b;acts_b.add(film)                                     lays the nine moments on a Film (year.dress(film) once, as always)
     python3 part2/acts_b.py still 107.3 138.3 …                         full-size pictures into NIGHTSHOW_OUT/look      (SIZE=960x540 for a quick look)
     python3 part2/acts_b.py strip 107.0 107.5                           a strip of small pictures, one after the other    python3 part2/acts_b.py flash 131 147    how bright from picture to picture
   where every night is, how it shines and turns: year.py.   THE PEOPLE stand in one block below; whoever changes a gesture changes only that block"""
import sys,os,math,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[q for q in(HERE,os.environ.get('ENGINE',os.path.join(HERE,'..','nightshow','engine'))) if q not in sys.path]
import year as Y
from runner import *
from more import settle,together,crossing,surface,wick,snow,lamps_of,_lit
import paper
from stage import LI
from bodies import body
sys.path.append(os.path.realpath(os.path.join(HERE,'..','models','water')))
from wet import contact,pushes,foot
ring=Y.ring;LITTLE=Y.LITTLE;OTHERS=np.arange(365)!=LITTLE;UP_,DN_=slice(LI['ar'],LI['ab']+1),slice(LI['br'],LI['bb']+1);near=Y.near;smooth=Y.smooth;keys=Y.keys;unit=Y.unit
TOUCH,MOON,DOWN=near(107.19),near(138.22),near(166.65)                                               # the flame crosses; one moon; all 365 touch the water
def _other(name,file='model'):
    """opens models/<name>/<file>.py under a name of its own: several models have files of the same name"""
    import importlib.util as il
    k=f'{file}_{name}'
    if k not in sys.modules:
        d=os.path.realpath(os.path.join(HERE,'..','models',name));own={x[:-3] for x in os.listdir(d) if x.endswith('.py')};had={n:sys.modules.pop(n) for n in own if n in sys.modules};sp=il.spec_from_file_location(k,f'{d}/{file}.py');m=il.module_from_spec(sp);sys.modules[k]=m;sys.path.insert(0,d)
        try:sp.loader.exec_module(m)
        finally:sys.path.remove(d);[sys.modules.pop(n,None) for n in own];sys.modules.update(had)
    return sys.modules[k]
_path=lambda *k:(keys(*[(q[0],*q[1]) for q in k]),keys(*[(q[0],*q[2]) for q in k]),keys(*[(q[0],q[3]) for q in k]))
OURS={12:_path((101.17,(1.5,.66,-18.5),(-.95,.36,-23.0),47),(102.1,(1.4,.66,-18.7),(-.95,.34,-23.0),47),(103.6,(.92,.74,-19.7),(-.97,.36,-23.0),45),(106.6,(.35,.80,-20.9),(-.93,.36,-22.9),42),(107.8,(.35,.80,-20.9),(-.93,.36,-22.9),42),(109.2,(.37,.82,-20.70),(-1.0,.52,-22.9),44),(111.2,(.40,.84,-20.50),(-.90,.52,-22.9),44),(114.6,(.50,.88,-20.25),(-.86,.56,-22.9),44),(117.21,(.60,.90,-20.0),(-.80,.98,-23.0),46))}      # what differs from shots.json, and why, stands in CHANGES.md
def view(T,j,hand=None):
    """the camera of shot j (from 1) out of shots.json, in somebody's hands"""
    e,a,f=OURS.get(j) or Y.LENS[j-1];return cam_(e(T),a(T),float(f(T)),T,Y.SHOTS[j-1]['camera']['hand'] if hand is None else hand)
def nights(T,only=None):s=Y.state(T);return Y.rows(T,only,s=s),s
def nearest(A,eye,n=12):
    """the lanterns that light snow and smoke near the lens"""
    d=np.linalg.norm(A[:,:3]-eye,axis=1);return lamps_of(A[np.argsort(d)[:n]])
# ================================================================ THE PEOPLE
fam=_other('family');
rad=lambda *a:np.radians(np.array(a,float));face=lambda p,q:math.atan2(q[0]-p[0],-(q[2]-p[2]))        # the yaw with which somebody at p looks at q
def crew(T,at,acts,hands=None,light=None,wind=.22,lod=0,glint=None,**kw):
    """bodies of some of the five.  at {who:(place,yaw)}, acts {who:[...]} as in models/family; hands(bodies by name) lays hands before the skins go on; light(who) says how each one is lit (bl amb key)"""
    q=fam.bodies_at(T,(0,0,0),0.,acts,list(at),at,habits=False);Mt=fam.mats();o=[]
    if hands:hands(q);[x.limbs() for x in q.values()]                                                 # for a hand that must do what no gesture knows
    if lod is None:return [],q                                                                          # only where they stand
    for w,x in q.items():
        if glint is not None:x.light=(np.asarray(glint,float)-x.world(x.p['eyes']),1. if w in('smallest','child') else .4)
        X,I=x.skin(wind,lod);o.append(body(X,I,Mt,ss=3 if lod else 2,**dict(kw,**(light(w) if light else {}))))
    return o,q
def soles(q):
    """where their boots are, for the water"""
    o=[]
    for b in q.values():
        for k in'LR':a,c=b.world(b.p['ank'+k]),b.world(b.p['toe'+k]);d=c-a;h=b.d['h'];y=float(min(c[1]-b.d['J']['toe'+k][1],a[1]-b.d['J']['ank'+k][1]));o.append(foot((a[0]+c[0])/2,(a[2]+c[2])/2,math.atan2(-d[0],d[2]),.11*h,.30*h,'sole',.013-y))
    return o
_steps={}
def in_water(q,T,name=None,f=None,t0=0,t1=0,**kw):
    """the last word of a moment with people: boots and rims stand IN the water, and make rings where they come down or leave.  f(T): their Bodies"""
    if name and name not in _steps:_steps[name]=pushes(lambda t:soles(f(t)),t0,t1)
    return contact(q,T,steps=_steps.get(name,()),**dict(dict(wet=.4,sink=0.),**kw))
ROW5=(0,0,-24)
def from_behind(T,look,**kw):
    """the five in their row, backs to us, small in a wide picture"""
    return fam.family(T,ROW5,0.,{w:[('look',.85,tuple(look))] for w in fam.NAMES},wind=.3,lod=1,**kw)
# ---------------------------------------------------------------- shot 12: who stands where, and when they come
L0=V(-1.0,0,-22.6)                                                                                     # the place on the water
_side=lambda r,b:L0+V(.783,0,-.622)*r+V(-.622,0,-.783)*b                                                # r to the right, b behind it, as this camera sees it
STAND=dict(smallest=_side(.35,.27),child=_side(-.64,.04),mother=_side(.22,.78),teen=_side(.94,.04),father=_side(-.33,.68))      # where each one kneels in the end
FROM12=dict(child=(V(-3.0,0,-23.5),107.75,109.10,4),mother=(V(.6,0,-26.5),107.75,110.55,7),teen=(V(1.5,0,-26.1),107.90,110.75,7),father=(V(-.6,0,-27.3),109.05,112.65,9))      # where they stand at first (their heads in the picture), first and last footfall, how many
def _walk(w):
    a,t0,t1,n=FROM12[w];b=STAND[w];u=np.linspace(0,1,n+1)[1:];q=a+(b-a)*u[:,None];d=unit(b-a);sd=V(d[2],0,-d[0])*.075*(-1)**np.arange(n)[:,None]*fam.TALL[w][0]/1.7;q=q+sd;return fam.Stroll(w,[(t,p[0],p[2]) for t,p in zip(np.linspace(t0,t1,n),q)],yaw=face(a,L0),yaw_end=face(b,L0),start=(a[0],a[2]))
WALK={w:_walk(w) for w in FROM12}
def there(w,T):
    if w=='smallest':return STAND[w],face(STAND[w],L0+V(.10,0,.16))
    return WALK[w].at(T)
CAM12=unit(V(1.35,0,1.7))                                                                               # from the lantern to the lens
def belly(c,size,high,ang):
    """a place on the paper of a lantern and its way out.  c: middle of the rim, high: how far up, in sizes, ang: where round it, in degrees, 0 along x, 90 towards z"""
    r=float(np.interp(high,(0,.3,.6,.8,.95),(.265,.335,.36,.31,.20)))*size;t=math.radians(ang);return c+V(r*math.cos(t),high*size,r*math.sin(t)),V(math.cos(t),float(np.interp(high,(0,.45,.8,.95),(-.25,0.,.7,1.3))),math.sin(t))
def hold(c,size,a,high,ang,side):P,n=belly(c,size,high,ang);return ('touch',a,dict(at=tuple(P),normal=tuple(n),side=side))                      # the gesture 'rim' would bow them all down to the water, and nobody's face were to be seen
_palm=fam.GEST['touch'].__globals__['lay_palm']
def reach(b,side,P,n,a,least,up=0.):
    """an open hand towards the paper, not lower than `least` (metres): so nobody has to bow and hide the face.  when the lantern rises it meets the hand"""
    if a>0:g=1 if side=='L' else -1;P=np.array(P,float);y=P[1];P[1]=float(least+.03*math.log1p(math.exp((y-least)/.03)));u=min(1,(P[1]-y)/.12);f=b.Y@mix(V(-g*.25,.10,.9),V(-g*.10,1.0,.42),up);_palm(b,side,P+unit(n)*.03*u,f,unit(mix(n,V(n[0],.9,n[2]),.6*u)),a,V(.12,.12,.14,.18,.08,.4),depth=.026,help=False)
def both(who,c,size,a,high,spread=68.):
    """two hands left and right of the lantern, as seen by who stands before it"""
    d=who-c;m=math.degrees(math.atan2(d[2],d[0]));return [hold(c,size,a,high,m-spread,'R'),hold(c,size,a,high,m+spread,'L')]
def round_the_light(T,lamp,rim,lod=0):
    """shot 12.  lamp: where the light is that they look at; rim: the middle of the lantern's rim"""
    at={w:there(w,T) for w in fam.NAMES};ac={w:[('step',1.,WALK[w])] if w in WALK else [] for w in fam.NAMES}
    dn=float(ss(103.40,104.30,T));up=float(ss(115.4,116.6,T));sees=float(ss(101.42,101.95,T)*ss(102.85,102.25,T));near_=float(ss(104.5,106.2,T));share=float(ss(113.2,114.6,T))
    top=rim+V(0,mix(.24,.44,near_),0)+CAM12*.16*near_;eyes=mix(top,V(rim[0]*.6+STAND['smallest'][0]*.4,-.75,rim[2]),sees)                      # they look at the paper's upper half: so the faces stay up, and to be seen
    held=rim if T<116.60 else way(116.60)+V(0,.16*float(ss(0,.9,T-116.60)),0);off=float(ss(118.4,116.75,T));
    ac['smallest']+=[('kneel',dn),('lean',near_*(1-up),dict(deg=7.)),('look',.92,tuple(eyes)),('smile',float(ss(107.75,108.29,T)))]+both(STAND['smallest'],held,.5,float(ss(102.35,103.32,T))*off,mix(.12,.52,near_)-.34*up,62.)
    grab={}
    for w,t0,t1,sm,more,deg,th,hand in(('child',108.95,109.75,109.27,dict(knee='L'),12.,114.45,(.50,135,'R',.40)),('mother',110.55,111.40,111.4,dict(knee='R'),20.,114.55,(.86,-75,'R',.43)),('teen',110.75,111.55,111.7,dict(knee='R'),22.,114.62,(.60,-24,'R',.52)),('father',112.65,113.50,113.5,dict(knee='L'),20.,114.70,(.86,170,'L',.43))):
        c=float(ss(t0,t1,T));ac[w]+=[('kneel',c,more),('lean',c*(1-.8*up),dict(deg=deg)),('look',.9,tuple(top)),('smile',float(ss(sm-.35,sm+.3,T)))];grab[w]=(float(ss(th-.95,th,T))*off,*hand)
    def hands(q):
        for w,(a,hi,an,sd,least) in grab.items():
            P,n=belly(held,.5,hi-.25*up*(hi>.7),an)
            if w=='teen':x=q['smallest'];S=x.world(x.p['arm'+max('LR',key=lambda j:x.world(x.p['arm'+j])[0])]);k=float(ss(115.62,116.45,T));P=mix(S+V(.085,-.015,-.045),P,k);n=unit(mix(V(.75,.8,-.1),n,k));least=mix(.0,least,k)      # first a hand on the shoulder of the smallest: past that cap to the paper would be a hand in the face
            reach(q[w],sd,P,n,a,least,float(ss(116.5,117.0,T)))
    warm=lambda t,d=.35:float(ss(t-d,t+.05,T));on=float(ss(TOUCH-.02,TOUCH+.13,T));K_=dict(smallest=1.,child=warm(109.27),mother=warm(111.22),teen=warm(111.22),father=warm(113.24));glim=float(ss(101.2,102.2,T))*(1-on)
    def light(w):
        p=at[w][0]+V(0,.62*fam.TALL[w][0],0);d=unit(lamp-p);k=K_[w]
        if on<=0:return dict(bl=3.4,amb=1.75,key=(*unit(V(-.35,.12,.93)),*(V(.20,.105,.050)*glim))) if w=='smallest' else dict(bl=3.4,amb=1.75,key=(.45,.35,-.82,.12,.07,.12))           # the flame in the water shines up at the smallest
        d=unit(mix(unit(V(.45,.35,-.82)),d,k));return dict(bl=mix(3.0,4.2,k),amb=mix(1.75,1.2,on*k),key=(*d,*mix(V(.12,.07,.12),V(.30,.155,.062)*(1 if w!='smallest' else on),k)))
    return crew(T,at,ac,hands,light,glint=lamp,lod=lod)
# ---------------------------------------------------------------- shot 18: the five closer together, faces to us
CIRCLE=dict(smallest=V(-1.345,0,-22.865),child=V(-.50,0,-23.70),father=V(-.99,0,-24.02),mother=V(.24,0,-24.32),teen=V(.69,0,-24.12));TURN=dict(smallest=.30,child=-.22,father=.10,mother=-.10,teen=-.34)
LIT=dict(child=159.19,mother=159.86,father=160.35,smallest=161.34,teen=160.9);FROM=dict(smallest=V(.62,.50,.60),child=V(-.62,.55,.56),father=V(.66,.48,.58),mother=V(-.60,.58,.55),teen=V(-.70,.45,.55))
SINKS=keys((158.87,4.3),(161.8,3.9),(163.81,2.35),(165.81,.95),(166.65,.25),(170.81,.25))               # how high the nights are that they look at
def faces(T,eye,rim,lod=0):
    """shot 18.  eye: the camera; rim: where the little one is"""
    e=np.asarray(eye,float);h=float(SINKS(T));at={};ac={};kn=float(ss(165.35,166.75,T));to=float(ss(164.4,166.0,T));ha=float(ss(164.75,165.75,T)*ss(168.7,167.45,T));lift=float(ss(160.9,161.9,T)*ss(164.9,163.6,T))
    for i,w in enumerate(fam.NAMES):
        p=CIRCLE[w];d=unit((e-p)*[1,0,1]);far=p+d*2.2+V(.55*math.sin(i*2.1+T*.22),0,0);tg=mix(V(far[0],h+.25*math.sin(i*1.7),far[2]),rim+V(0,.42 if w!='smallest' else mix(.42,.60,kn),0)+unit((e-rim)*[1,0,1])*(mix(.45,1.0,kn) if w=='smallest' else .9),to);at[w]=(p,face(p,mix(e,rim,.35))+TURN[w]);ac[w]=[('look',.9,tuple(tg)),('smile',float(ss(LIT[w]-.2,LIT[w]+.9,T)))]
    g=float(ss(169.55,near(170.62),T));hug=float(ss(168.9,167.9,T));to_=unit((rim-CIRCLE['smallest'])*[1,0,1])
    ac['smallest']=[('cheer',.80*lift,dict(side='R',narrow=.5)),('kneel',kn)]+ac['smallest']+[('lean',kn*float(ss(169.0,167.6,T)),dict(deg=9.)),('touch',g,dict(at=tuple(rim-to_*.095+V(0,.487,0)),normal=tuple(V(0,1,0)-to_*.35)))]
    at['smallest']=(at['smallest'][0],at['smallest'][1]+((face(CIRCLE['smallest'],rim+V(-.02,0,.16))-at['smallest'][1]+math.pi)%TAU-math.pi)*float(ss(164.7,166.4,T))*mix(1.,.72,float(ss(167.4,168.8,T))))
    def hands(q):
        for j,a in(('R',-1),('L',1)):
            if ha>0:P,n=belly(rim,.5,.50,math.degrees(math.atan2(-to_[2],-to_[0]))+a*66.);reach(q['smallest'],j,P,n,ha,0.)
    ac['child']=[('crouch',float(ss(168.9,170.0,T)))]+ac['child'];ac['father']=[('pocket',1.,dict(side='R'))]+ac['father']+[('round',hug,dict(whom='child'))]
    pt=float(ss(161.5,162.5,T)*ss(164.6,163.4,T));ac['teen']=[('pocket',1.,dict(side='R')),('pocket',1-pt,dict(side='L')),('point',.85*pt,dict(side='L',up=.75,out=.3))]+ac['teen']
    ac['mother']=[('pocket',1.,dict(side='R'))]+ac['mother']+[('round',float(ss(164.4,165.7,T)),dict(whom='teen'))]
    def light(w):
        l=float(ss(near(LIT[w])-.30,near(LIT[w])+.04,T));lo=float(ss(164.5,166.6,T));d=unit(mix(FROM[w],rim+V(0,.25,0)-(at[w][0]+V(0,.75,0)),.55*lo));return dict(bl=2.6,amb=.95,key=(*d,*(V(.36,.195,.090)*(.10+.90*l)*(1-.25*lo))))
    return crew(T,at,ac,hands,light,glint=e+V(-.6,1.2,0),lod=lod)
# ---------------------------------------------------------------- lines of light: one for each month, and rings on the water
_M=[int(np.nonzero(Y.MONTH==m)[0][0]) for m in range(1,13)];_A=np.arange(160)/160*TAU
def _seg(P,Q,w,col,eye):
    """pieces of a line of light from P to Q, w wide.  each is a little shorter than it should be, so that the soft ends add up to one even line and not to a row of beads"""
    d=np.linalg.norm(.5*(P+Q)-eye,axis=1);l=np.linalg.norm(Q-P,axis=1);g=np.sqrt(w*w+.35*(d/(1.2*H))**2);c=np.minimum(.79*g/np.maximum(l,1e-6),.45)[:,None];b=(Q-P)*c;return np.concatenate([P+b,Q-b,w[:,None],col,np.zeros((len(P),1))],1)
def _line(P,eye,col,k,thin=.0009,least=.012):
    """a closed line of light through the points P, the same strength near and far.  k: how bright at each point"""
    d=np.linalg.norm(P-eye,axis=1);return _seg(P,np.roll(P,-1,0),np.maximum(least,thin*d),np.asarray(col)[None]*(np.asarray(k)*np.ones(len(P))*ss(1.5,4.,d))[:,None],np.asarray(eye,float))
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
            if r>.2:n=int(np.clip(n*r/8,48,n*2.5));a=np.arange(n)/n*TAU;P=np.stack([x+r*np.cos(a),0*a+.02,z+r*np.sin(a)],1);D=P-np.asarray(eye,float);D/=np.linalg.norm(D,axis=1)[:,None];end=np.sqrt(np.maximum(1-(D[:,2]*np.cos(a)-D[:,0]*np.sin(a))**2,.004));o.append(_line(P,np.asarray(eye,float),col,k*end*math.exp(-u/life)*float(ss(0,.06,u))*(.65+.35*np.sin(a*3+x)*np.sin(a*5+z))*(only(P) if only else 1.),thin))
    return np.concatenate(o)
# ================================================================ 11  one goes out
def goes_out(T):
    q,s=nights(T);cam=view(T,11);eye=np.asarray(cam[0]);p=s['pos'][LITTLE]+V(0,.25,0);row=near(98.70);f=mix(9.2,float(np.linalg.norm(eye-p)),float(ss(95.5,99.0,T)))
    def at_(t):r=Y.state(min(t,101.16))['pos'][LITTLE];d=eye-r;d[1]=0;return r+unit(d)*.128+V(0,.004,0)
    lm=nearest(q['A'],eye);i=int(np.argmin(np.linalg.norm(q['A'][:,:3]-s['pos'][LITTLE],axis=1)));q['A']=q['A'].copy();q['A'][i,UP_]+=V(.010,.008,.024)*float(ss(near(99.05),near(99.05)+.5,T));return together(dict(cam=cam,focus=f,K=30,expo=6.2,gsky=.55),q,dict(parts=np.concatenate([snow(T,eye,np.asarray(cam[1]),n=260,near=6,lamps=lm,much=.7*float(ss(101.6,99.,T))+.0),wick(T,near(99.05),at_,lamps=lm*[1,1,1,2.2,2.2,2.2],size=.9,thick=1.5)])))
# ================================================================ 12  the light is still in the water
RIM=keys((100.4,2.75),(101.17,2.10),(102.02,1.48),(102.75,1.04),(103.32,.80),(104.3,.66),(105.30,.44),(106.29,.10),(106.97,.017),(TOUCH,.002),(114.9,.002),(115.72,.05),(116.2,.34),(116.70,.86),(117.21,1.70))
def way(T):
    h=float(RIM(T));o=float(ss(.10,.80,h));b=float(ss(115,116.4,T));return L0+V(-.783,0,.622)*(.05*o*(1-b)+.012*math.sin(T*.9)*o)+V(0,h,0)
CROSS=crossing(way,TOUCH,size=.5,day=0,fire=1.05,tint=(1.,.86,1.9),yaw=lambda T:float(Y.state(max(T,101.171))['yaw'][LITTLE]),moonk=lambda T:3+float(ss(near(110.27)-.02,near(110.27)+.45,T)),tilt=lambda T:(.025*math.sin(T*1.13),.022*math.sin(T*.97)))
def dim(A,T):
    """the dark lantern is not a grey hole: the night lies on its shoulders, and the flame in the water shines up into it"""
    k=float(ss(TOUCH+.1,TOUCH,T))
    if k<=0:return A
    A=A.copy();A[:,UP_]+=V(.012,.009,.028)*k;A[:,DN_]+=V(.050,.018,.007)*k;return A
def from_the_water(T):
    t=max(T,101.171);q,s=nights(t,OTHERS);cam=view(T,12);eye=np.asarray(cam[0]);c=CROSS(T,eye);c['Ad']=c['Ud']=np.array([paper.RING]);c['A']=dim(c['A'],T);rim=way(T);g=V(rim[0],.12,rim[2]) if T<TOUCH else rim+V(0,.14,0);d=rim+V(0,.2,0)
    m=dict(cam=cam,focus=float(np.linalg.norm(eye-d)),K=45,expo=6.2,gsky=.55);return in_water(together(m,q,c,dict(bodies=round_the_light(T,g,rim)[0])),T,'the light',lambda t:round_the_light(t,way(t),way(t),None)[1],101,117.3)
# ================================================================ 13  weightless
def weightless(T):
    """we fly ahead of the little one along the row of August and look back: dark nights come past the lens, and wake where it has been"""
    q,s=nights(T);e,a,f=Y.lens13(T);u=(T-117.21)/5.94;cam=cam_(e,a,f,T,.45);eye=np.asarray(cam[0]);p=s['pos'][LITTLE]+V(0,.25,0);return together(dict(cam=cam,focus=float(np.linalg.norm(eye-p)),K=22,expo=6.2,gsky=.55),q,dict(parts=motes(8*u-3.2*u*u,cam,14,V(.036,.024,.020),(.006,.016),21,fast=3.)))
# ================================================================ 14  the whole year
def mist(T,rows,col):
    """thin banks of haze: rows of x y z radius, how thick, drift"""
    return np.array([[x+g*T,y,z,r,.4*i+.03*T*(-1)**i,i%8,*(np.asarray(col)*k),k,.3,.6] for i,(x,y,z,r,k,g) in enumerate(rows)],float)
def whole_year(T):
    q,s=nights(T);cam=view(T,14);eye=np.asarray(cam[0]);R_=[wide(T,near(t),0,-24,V(.105,.066,.030)*k,v=17.,life=1.5,eye=eye,n=300,crests=((0.,1.),(.9,.35)),only=lambda P:ss(3,14,np.hypot(P[:,0],P[:,2]+24))) for t,k in((123.15,1.2),(125.23,.7),(127.15,.8),(129.10,.6),(129.51,.9),(129.94,.8),(130.43,.9))]
    return in_water(together(dict(cam=cam,focus=85.,K=4.,expo=6.2,gsky=.55,rough=.012,amp=.004,bodies=from_behind(T,(0,40,-60),key=(.0,.55,-.83,.26,.15,.075),bl=6.,amb=.9)),q,dict(parts=np.concatenate(R_+[motes(T,cam,16,V(.030,.021,.026))]),puffs=mist(T-123,[(-15,.7,30,5.5,.10,.12),(9,.5,33,4.5,.09,.10),(17,.9,22,7,.10,.08),(-24,1.,14,8,.10,.14),(2,.4,38,3.0,.06,.09)],(.55,.30,.62)))),T)
# ================================================================ 15  all the moons are one moon
ROAD=lambda e:(lambda P:np.exp(-((np.arctan2(P[:,0]-e[0],-(P[:,2]-e[2]))-math.atan2(-e[0],125+e[2]))/.27)**4)*ss(1.5,6,e[2]-P[:,2]))        # only where the moon lies on the water
NEAR15=(-11.,-34.,28.,1024,3.2)                                                                       # near us the rings are real waves: the road of light bends over them
def rings15(w,t,dt):
    for t0,k in((MOON,1.),(near(140.51),.9),(near(141.69),.7),(near(143.0),.7)):
        if hit(t0,t,dt):w.drop(2.2,-28.5,.60,-.16*k)
def one_moon(T):
    q,s=nights(T);cam=view(T,15);eye=np.asarray(cam[0]);on=float(np.clip(Y.light(T).sum()/Y.MOONFIRE.sum(),0,1.3));full=1+.5*float(ring(T,MOON,.6))
    R_=[]
    for t,k in((MOON,1.1),(near(140.51),1.),(near(141.69),.8),(near(143.0),.8)):                        # a ring runs along the road, from far away towards us
        u=T-t
        if not 0<u<2.6:continue
        for b,kb in((0.,1.),(.16,.5),(.30,.25)):
            r=62*(1-math.exp(-max(u-b,0)/.62));n=240;a=np.linspace(-1.25,1.25,n);P=np.stack([1.2+r*np.sin(a),0*a+.02,-68+r*np.cos(a)],1)
            if r>16:g=k*kb*float(ss(16,40,r))*math.exp(-u/1.3);R_.append(_line(P,eye,V(.42,.32,.20),g*ROAD(eye)(P)**2*.45*(.6+.4*np.sin(a*23+u*3)),.0011,.014)[:-1])
    R_=np.concatenate(R_) if R_ else np.zeros((0,11))
    return in_water(together(dict(cam=cam,focus=120.,K=3.,expo=6.2,bodies=from_behind(T,(0,42,-125),key=(-.05,.38,-.92,*(V(.62,.46,.29)*on*full)),bl=2.,amb=.8)),q,Y.moonlight(T),dict(parts=R_)),T)
# ================================================================ 16  twelve hoops
def twelve(T):
    q,s=nights(T);cam=view(T,16);eye=np.asarray(cam[0]);dn=2.6*math.exp(-max(T-146.86,0)/1.0);R_=[hoop_lines(T,eye,15,19,30,12.8+dn,.55+.45*float(ss(146.8,147.05,T)))]
    for i in _M:a=Y.OUT[i];R_.append(wide(T,near(146.86),a[0]*2.6,-a[1]*2.6-24,V(.085,.054,.025),v=2.6,life=1.6,eye=eye,n=170,crests=((0.,1.),)))
    R_+=[wide(T,near(t),0,-24,V(.075,.047,.021),v=6.,eye=eye,crests=((0.,1.),(1.1,.4))) for t in(148.44,149.29,150.93)]
    return in_water(together(dict(cam=cam,focus=22.,K=8.,expo=6.2,gsky=.55,rough=.012,amp=.004,bodies=from_behind(T,(0,15,-36),key=(.05,.72,-.69,.40,.24,.11),bl=6.,amb=.9)),q,dict(parts=np.concatenate(R_))),T)
# ================================================================ 17  a flower from above
def flower(T):
    q,s=nights(T);cam=view(T,17);eye=np.asarray(cam[0]);R_=[petal_lines(T,eye)]+[wide(T,near(t),0,-24,V(.075,.047,.022)*k,v=7.5,life=1.5,eye=eye,n=300,thin=.0010,crests=((0.,1.),)) for t,k in((152.94,1.2),(153.58,1.),(154.59,.8),(156.38,1.1),(157.86,.8))]
    return in_water(together(dict(cam=cam,focus=80.,K=4.,expo=6.2,gsky=.55,rough=.006,amp=.003,bodies=from_behind(T,(0,40,-23),key=(.0,1.,.05,.95,.58,.27),bl=5.)),q,dict(parts=np.concatenate(R_+[motes(T,cam,20,V(.030,.022,.030),(.012,.034),9)]))),T)
# ================================================================ 18  the year lies down on the water
NEAR18=(-13.,-35.,24.,1024,1.15)                                                                      # the square of water that really moves
def splash_down(w,t,dt):
    if hit(DOWN,t,dt):
        for x,z in Y.CARPET:
            if NEAR18[0]+1<x<NEAR18[0]+23 and NEAR18[1]+1<z<NEAR18[1]+23:
                for a in np.arange(9)/9*TAU:w.drop(x+.16*math.cos(a),z+.16*math.sin(a),.10,-.007)
def net(T):
    """365 rings of light at once.  they run out fast, meet on the next drum and lie there as a net"""
    u=T-DOWN
    if not 0<u<4.2:return np.zeros((0,11))
    e=np.asarray(view(T,18)[0]);c=Y.CARPET;r=.20+2.55*(1-math.exp(-u/.45));I=(1.0*math.exp(-u/.30)+.55*math.exp(-max(T-near(167.16),0)/1.1)*float(ss(.05,.45,u)))*float(ss(4.2,2.6,u));d=np.hypot(c[:,0]-e[0],c[:,1]-e[2]);col=Y.TINT*[1.,.5,.17];col=col/col.max(1,keepdims=True);o=[]
    for who,n in((d<9,260),((d>=9)&(d<22),110),(d>=22,48)):
        q=c[who];m=len(q);a=np.arange(n)/n*TAU;P=np.stack([q[:,0,None]+r*np.cos(a),np.full((m,n),.008),q[:,1,None]+r*np.sin(a)],2);k=.17*I*np.clip(.55+.45*np.sin(3*a+q[:,:1]*3)+.25*np.sin(8*a+q[:,1:]*5),.05,1.4);Q=np.roll(P,-1,1).reshape(-1,3);P=P.reshape(-1,3);dist=np.hypot(P[:,0]-e[0],P[:,2]-e[2]);w=np.maximum(.008+.004*u,.0012*dist)
        o.append(_seg(P,Q,w,np.repeat(col[who],n,0)*(k.reshape(-1)*np.minimum(1,.010/w)**.35*ss(.8,2.2,dist))[:,None],e))
    return np.concatenate(o)
def lies_down(T):
    q,s=nights(T);cam=view(T,18);eye=np.asarray(cam[0]);rim=s['pos'][LITTLE];f=mix(5.1,float(np.linalg.norm(eye-V(-1.05,.5,-22.9))),float(ss(163.5,166.,T)))
    who=lambda t:faces(t,np.asarray(view(t,18)[0]),Y.places(t)[0][LITTLE],None)[1]
    return in_water(together(dict(cam=cam,focus=f,K=25.,expo=6.2,gsky=.55,rough=.008,amp=.0025),q,dict(bodies=faces(T,eye,rim)[0],parts=net(T),lights=Y.lamp(T))),T,'the carpet',who,158.8,170.9)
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
ACTS=[(92.42,101.17,goes_out,None,0.),(101.17,117.21,from_the_water,((-4,-25.6,6,1024,.5),CROSS.poke),.6),(117.21,123.15,weightless,None,0.),(123.15,131.11,whole_year,None,0.),(131.11,146.86,one_moon,(NEAR15,rings15),0.),(146.86,152.94,twelve,None,0.),(152.94,158.87,flower,None,0.),(158.87,170.81,lies_down,(NEAR18,splash_down),0.),(170.81,182.64,good_night,((-4,-15.2,8,1024,.6),swallow),0.)]
def add(film):
    for a,b,f,w,m in ACTS:film.act(a,b,w,melt=m)(f)
    return film
BEST=(100.30,107.32,114.80,120.30,129.60,138.30,148.90,156.90,162.90,166.75,170.70,175.60)      # one picture for each shot, two for 12 and three for 18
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
