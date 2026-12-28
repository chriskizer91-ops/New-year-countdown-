"""THE PEOPLE OF PART 2.  everything about the family stands here, so that a gesture can be exchanged in one place.   both halves of the film use it:   import people as folks
     folks.five(T,acts,...)            -> dict(bodies=[...]) to lay into a moment: the five in their row, at WHERE, looking away from us
     folks.close(T,acts,...)           -> the same, round the little lantern (the places of shots 12 and 18), looking towards us
        acts    {'smallest':[('look',.9,(x,y,z)),('smile',.6)], ...} as in models/family/NOTES.md, or a function acts(who,T)
        hands   a function of {name: Body}, for a hand that must do what no gesture knows
        key     a far light (dx,dy,dz,r,g,b), pointing to the light.  WARM is the light of the year over them
     folks.lifts(...) stoops(...) shows(...)   gestures of this part, built from those of models/family: rows for acts
     folks.water(q,T)                  the last word of a moment with people: boots and rims stand IN the water (models/water).  steps=[(second,x,z,how hard)]
   a gesture that models/family does not know yet is replaced by the nearest one it knows, and WISH says which"""
import sys,os,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[p for p in(HERE,os.environ.get('ENGINE',os.path.join(HERE,'..','nightshow','engine'))) if p not in sys.path]
import numpy as np
from kit import ss,mix,V
WHERE=V(0,0,-24);NAMES=('smallest','child','father','mother','teen')
CLOSE=dict(smallest=(-1.1,0,-23.),child=(-1.75,0,-24.2),father=(-.5,0,-24.8),mother=(.45,0,-25.),teen=(1.,0,-25.2))
WARM=(.0,.86,-.50,.150,.088,.046)                                                                   # the wheel hangs over the water in front of them
WISH=[]
def other(name):
    """opens models/<name>/model.py under a name of its own (they are all called model, and bring files of the same names)"""
    import importlib.util as il
    k='model_'+name
    if k not in sys.modules:
        d=os.path.realpath(os.path.join(HERE,'..','models',name));own={x[:-3] for x in os.listdir(d) if x.endswith('.py')};had={n:sys.modules.pop(n) for n in own if n in sys.modules};sp=il.spec_from_file_location(k,d+'/model.py');m=il.module_from_spec(sp);sys.modules[k]=m;sys.path.insert(0,d)
        try:sp.loader.exec_module(m)
        finally:sys.path.remove(d);[sys.modules.pop(n,None) for n in own];sys.modules.update(had)
    return sys.modules[k]
fam=other('family')
def knows(*names):return all(n in fam.POSES for n in names)
def _known(acts,T):
    """leaves out what the family cannot do yet"""
    o={}
    for w in NAMES:
        a=acts(w,T) if callable(acts) else (acts or {}).get(w,());o[w]=[]
        for q in a or ():
            n=q if isinstance(q,str) else q[0]
            if n in fam.POSES or n in('look','hold','turn','free'):o[w].append(q)
            elif n not in WISH:WISH.append(n)
    return o
def crew(T,at,acts=None,hands=None,wind=.28,lod=0,habits=True,fine=None,key=WARM,bl=9.,amb=.75,**k):
    """at: {who:(place,yaw)}.   hands(bodies): may lay hands on things before the skins go on"""
    import bodies as b
    q=fam.bodies_at(T,(0,0,0),0.,_known(acts,T),list(at),at,habits=habits);Mt=fam.mats();o=[]
    if hands:hands(q);[x.limbs() for x in q.values()]
    for w,x in q.items():
        X,I=x.skin(wind,lod);low=float(X[:,1].min())
        if low>-.004 and at[w][0][1]<.01:X=X.copy();X[:,1]-=low+.006                                   # on the way down to the knees the feet of the model hang in the air: set down again
        o.append(b.body(X,I,Mt,ss=fine or (3 if lod else 2),key=key,bl=bl,amb=amb,**k))
    return dict(bodies=o,round=1.)                                                                   # round: hands before a lantern stay before it (once the painter knows the word)
def row(where=WHERE,yaw=0.,only=None):return fam.places(where,yaw,only)
def five(T,acts=None,where=WHERE,yaw=0.,only=None,at=None,**k):p=row(where,yaw,only);p.update(at or {});return crew(T,p,acts,**k)
def close(T,acts=None,see=(-1.,.3,-22.6),at=None,**k):p={w:(V(*p_),math.pi+math.atan2(-(see[0]-p_[0]),see[2]-p_[2])*.6) for w,p_ in CLOSE.items()};p.update(at or {});return crew(T,p,acts,**k)
# ------------------------------------------------ gestures that belong to this part.  each gives rows for acts
def lantern_way(night,T0=None):
    """the way of one night's lantern, as the hands want it: a function of T"""
    import year
    def L(T):s=year.state(T);return dict(pos=s['pos'][night],yaw=float(s['yaw'][night]),tilt=(float(s['lean'][0][night]),float(s['lean'][1][night])),size=float(s['size'][night]))
    return L
def lifts(T,L,down,hold,up,go,rest=(0,.36,.17),high=.06):
    """a small one squats, then kneels before a lantern on the water (from down to down+1.5), has both mittens at its rim at `hold`, rises on the knees with it from `up`, and lets go at `go`: the arms stay up after it.
       half a metre from its middle is right.   the hands hold a lantern of air that slides (from `rest`, beside the real one) into the real one and stays behind when that flies on: so nothing ever jerks"""
    c=float(ss(down,down+.95,T));n=float(ss(down+.75,down+1.45,T));k=float(ss(up-.05,go-.10,T));a=float(ss(down+1.2,down+1.75,T))
    def air(t):
        q=dict(L(min(t,go)));p=np.array(q['pos'],float);w=float(smooth_((t-(hold-1.0))/1.0));p=mix(p*[1,0,1]+np.array(rest),p,w);p[1]+=high*(1-math.exp(-max(t-go,0)/.25))-.05*float(ss(go+.3,go+1.,t));q['pos']=p;return q
    return [('crouch',c*(1-float(ss(.75,1.,n)))),('knees',n,dict(sit=.9*(1-k))),('rim',a,dict(lantern=air))]
def smooth_(x):x=min(max(x,0.),1.);return x*x*x*(x*(6*x-15)+10)
def stoops(T,t0,t1=1e9,a=.62):
    """a child with the hands on the knees, to see better"""
    k=float(ss(t0,t0+1.,T)*(1-ss(t1,t1+.8,T)));return [('bend',a*k),('knee',k)]
def shows(T,t0,t1,side='R',**k):return [('point',float(ss(t0,t0+.7,T)*(1-ss(t1,t1+.8,T))),dict(side=side,**k))]
# ------------------------------------------------ in the water
def water(q,T,**k):
    d=os.path.join(HERE,'..','models','water')
    if d not in sys.path:sys.path.append(d)
    from wet import contact
    return contact(q,T,**k)
