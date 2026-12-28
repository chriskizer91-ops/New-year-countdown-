"""PART 1, the five people: small, dark, and always seen from behind.  nobody turns round, nobody looks sideways: the sky is the one who acts here
   show.py asks for a shot and a second and gets the bodies for the painter"""
from star import *
import star
fam=star._other('family');car=star._other('truck');TRUCK=((-12.5,-19.5),.55);WHO=('father','mother','teen','child','smallest')
hat=lambda v:np.asarray(v,float)/np.linalg.norm(v)
to=lambda T,a,b:float(smooth((T-a)/(b-a)))
def add(b,hip=None,**k):
    """bends, turns and tips hip rh, waist rw, chest rc, neck rn, head rd by so many degrees"""
    for n,v in k.items():b.o[n]=np.asarray(b.o[n],float)+np.radians(np.asarray(v,float))
    if hip is not None:b.o['hip']=np.asarray(b.o['hip'],float)+np.asarray(hip,float)
    if hasattr(b,'o0'):
        for n,v in k.items():b.o0[n]=np.asarray(b.o0[n],float)+np.radians(np.asarray(v,float))
    b.trunk(b.root)
def alive(b,T,k=1.):
    """nobody is ever quite still: a slow shift of the weight, a breath, a head that corrects itself"""
    p=fam.BY[b.w]['ph'];s=1.25 if b.w in('child','smallest') else 1.;q=math.sin(T*.62*s+p*3);r=math.sin(T*.41*s+p*1.7);add(b,hip=(.016*k*r,0,.010*k*q),rw=(1.6*k*q,2.4*k*r,-1.5*k*r),rc=(1.0*k*math.sin(T*1.55+p),1.5*k*q,.8*k*r),rn=(1.1*k*math.sin(T*.77*s+p),1.6*k*math.sin(T*.35*s+p*2),1.2*k*q),rd=(.8*k*r,1.4*k*math.sin(T*.53*s+p),1.8*k*math.sin(T*.44*s+p*4)))
def crew(T,at,acts,wind=.22,lod=1,life=1.,dark=.45,key=.45,fade=None,**kw):
    """at {who:(place,yaw)}, acts {who:[(pose,amount,more)...]} as in models/family.   dark: how much of the violet night they get, key: how much of the sky's shine lies along them"""
    import bodies as b
    q=fam.bodies_at(T,(0,0,0),0.,acts,list(at),at,habits=False);Mt=fam.mats();o=[];L=star.sees(T,True);k_=(*L['key'][:3],*(x*key for x in L['key'][3:]))
    for w,x in q.items():
        if x.root is None:alive(x,T,life)
        x.limbs();X,I=x.skin(wind,lod);o.append(b.body(X,I,Mt,sink=0.,ss=3,amb=L['amb']*dark,key=k_,fade=1. if fade is None else fade.get(w,1.),**kw))
    return o,q
# ================================================================ SHOT 6: they step onto the mirror, on the far side of the truck, and walk away from us
def standing(T):
    """the truck, at rest and dark: the cabin light on its drum, the front door on the clap, then the back door.  both on the far side"""
    d=lambda t0,w=1.5:car.ease(T,t0,w);return car.parked(*TRUCK,T,lamps=0.,cabin=.85*float(ss(66.62,67.2,T)),doors=(.95*d(66.65,1.2),0.,.95*d(71.55,2.3),0.,0.),wet=.45,spill=5.)
def inside(p,T=70.):return car.world(car.parked(*TRUCK,T),p)                                         # a place in the truck's own space (x ahead, z to its right side)
ROW=dict(father=(-9.3,-32.2),mother=(-10.2,-32.0),teen=(-11.15,-32.3),child=(-8.45,-31.9),smallest=(-10.9,-32.0))         # straight away from the lens: nobody is ever seen from the side
def _go(who,door,t0,n,t1):
    """from the door to the place in the row: the first boot lands on t0, the last on t1"""
    a=inside((door[0],0,door[1]))[[0,2]];b=np.array(ROW[who]);t=np.linspace(t0,t1,n);s=np.arange(n)/(n-1);m=a+(b-a)*.5+np.array([-.15,-.1]);P_=[(1-u)**2*a+2*u*(1-u)*m+u*u*b for u in s];v=np.gradient(np.array(P_),axis=0);v/=np.linalg.norm(v,axis=1,keepdims=True);g=fam.data()[who]['J']['ankL'][0];sd=np.stack([v[:,1],-v[:,0]],1)*np.array([1 if i%2==0 else -1 for i in range(n)])[:,None]*g
    return fam.Stroll(who,[(q,*(p+k)) for q,p,k in zip(t,P_,sd)],yaw_end=0.)
DOOR=dict(front=(.10,-1.42),back=(-.92,-1.46))
OUT=dict(father=_go('father',DOOR['front'],69.56,14,76.2),mother=_go('mother',DOOR['front'],70.81,14,77.4),teen=_go('teen',DOOR['back'],74.84,13,80.4),child=_go('child',DOOR['back'],76.36,18,82.4),smallest=_go('smallest',DOOR['front'],78.90,20,85.6))
def walkers(T):
    """who is out already"""
    at={};a={};e=np.asarray(star.lens(T)[0],float)
    for w,s in OUT.items():
        if T>s.t[0]-.55:at[w]=s.at;p_=np.asarray(s.at(T)[0],float);d_=(p_-e)*[1,0,1];d_/=np.linalg.norm(d_);a[w]=[('step',1.,s),('look',.95,tuple(p_+d_*30+V(0,7.+9.*to(T,s.last-.3,s.last+1.4),0)))]          # the head points exactly away from the lens
    f={w:float(ss(OUT[w].t[0]-.5,OUT[w].t[0]-.05,T)) for w in at};return crew(T,at,a,life=.5,fade=f,dark=.13,key=.06) if at else ([],{})
def falls(T):return [(t,p[0],p[1],.7) for s in OUT.values() for j in 'LR' for _,t,p,_ in s.ft[j][1:] if T-1.8<t<T]
# ================================================================ SHOT 11: far behind the first lantern, looking at the sky
FAR=dict(father=(4.15,-31.4),mother=(3.30,-31.2),teen=(2.35,-31.5),child=(4.95,-31.1),smallest=(5.55,-31.3));SEEN=dict(smallest=132.18,child=132.49,father=132.69,mother=132.85,teen=132.98)
def far(T):
    """on the five notes the light of the first lantern reaches one after another"""
    at={w:(V(x,0,z),.10*math.sin(i*2.1)) for i,(w,(x,z)) in enumerate(FAR.items())};a={w:[('up',.8)] for w in at};a['father'].append(('pocket',1.));f={w:float(ss(SEEN[w]-.35,SEEN[w]+.25,T)) for w in at};at={w:p for w,p in at.items() if f[w]>0}
    return crew(T,at,{w:a[w] for w in at},life=.6,fade=f,dark=.30,key=.25,bl=26.) if at else ([],{})
# ================================================================ SHOT 14: every fallen star comes back.  the smallest on the shoulders
def away(T,p_,up=20.,far=60.):
    """a place in the sky exactly behind a person, seen from the lens: whoever looks there shows us the back of the head and nothing else"""
    e=np.asarray(star.lens(T)[0],float);d=(np.asarray(p_,float)-e)*[1,0,1];return tuple(np.asarray(p_,float)+d/np.linalg.norm(d)*far+V(0,up,0))
def around(T):
    hop=float(ss(149.4,150.2,T)*ss(153.6,152.2,T))
    at=dict(father=(V(4,0,-17),.02*math.sin(T*.6)),mother=(V(4.86,0,-17.12),-.05),child=(V(3.2,0,-16.9),0.),teen=(V(5.66,0,-16.8),.1));at['smallest']=at['father']
    lk={w:away(T,q[0],20.+3*math.sin(T*.35+i),62.) for i,(w,q) in enumerate(at.items())}
    a=dict(father=[('carry',1.),('look',.75,lk['father'])],smallest=[('ride',1.),('look',.8,lk['smallest']),('cheer',to(T,152.75,153.67),dict(side='LR'))],mother=[('look',.8,lk['mother']),('point',to(T,150.6,151.59)*to(T,154.6,153.4),dict(side='R',up=.95,out=.35))],child=[('cheer',to(T,148.55,149.53),dict(hop=.45*hop)),('look',.8,lk['child'])],teen=[('pocket',1.),('look',.8,lk['teen'])])
    return crew(T,at,a,dark=.34,key=.34)
# ================================================================ SHOT 16: everything goes home.  far to the left; the lens floats past them and they stay behind
LAST_=dict(father=(-8.6,-4.6),mother=(-10.0,-4.5),child=(-9.3,-4.8),teen=(-10.65,-4.7))
def home(T):
    if T>174.6:return [],{}
    at={w:(V(x,0,z),.05*math.sin(i*2.)) for i,(w,(x,z)) in enumerate(LAST_.items())};at['smallest']=at['father'];lk={w:away(T,q[0],24.) for w,q in at.items()};wv=to(T,167.45,168.21)*to(T,171.6,170.4)
    a=dict(father=[('carry',1.),('look',.8,lk['father'])],smallest=[('ride',1.),('look',.8,lk['smallest']),('wave',wv,dict(side='R'))],mother=[('look',.8,lk['mother'])],child=[('look',.8,lk['child'])],teen=[('pocket',1.),('look',.8,lk['teen'])]);return crew(T,at,a,dark=.30,key=.30)
