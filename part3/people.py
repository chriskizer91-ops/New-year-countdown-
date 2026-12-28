"""THE FIVE in part 3.   everything about people stands in this one file, so that a gesture can be exchanged in one place.   T is the second of the song, metres, x right, y up, z towards the viewer
     import people as p
     q['bodies']+=p.five(T,{'smallest':((x,0,z),yaw),...},{'smallest':[p.do('kneel'),p.look(place),p.do('smile',.6)],...},key=p.LAMP,hands=f)
   at     who stands where and which way: yaw 0 looks away from us, pi towards us;  p.to(from,at) is the yaw that looks from one place to another
   acts   what each does, one thing laid over the other; the names are those of models/family/NOTES.md
   p.do(name,a,**more)   a gesture.  if models/family does not have it yet, the nearest old one stands in, and the terminal says so once.  p.has(name) asks
   hands=f   f(B) may lay hands on things before the skins go on, B={who:Body}:   p.hold(B['smallest'],rim,size,a)  both hands at the rim of a lantern;   p.hand(b,'R',place,along,back,a,curl)  one hand at a place in the world: along where the fingers point, back where the back of the hand looks
   p.group(where,yaw)    the five side by side, hand in hand, as families stand;  then p.five(T,p.group(...),acts)
   key    a far light on faces: (direction to the light x y z, r g b).   LAMP lantern light from the left, BACK from the horizon behind them, SKY from something large above"""
import math,numpy as np,sys
import tones as t
from kit import ss,mix,V
fam=t.model('family');sys.path.append(fam.__file__.rsplit('/',1)[0])                                                                                      # models/family opens its other files only when it is asked to draw
WHO=('smallest','child','teen','mother','father')
LAMP=(-.80,.30,.52,.17,.10,.055);BACK=(.10,.35,-.93,.12,.085,.10);SKY=(.15,.93,.30,.13,.125,.19);GOLD=(.2,.9,.35,.20,.14,.09)
SAME=dict(open_palm='palm',rest_hand='touch',hold_rim='rim',kneel_lean='knees',shoulders='laugh')                                                        # what the story calls it, what models/family calls it
NEAREST=dict(cup=[('lantern',1.)],lean=[('bend',.3)],knees=[('kneel',1.),('bend',.35)],stoop=[('kneel',1.),('bend',.5)],blow=[('bend',.25)],rim=[('lantern',1.)],pat=[('crouch',1.)],palm=[('point',.55)],touch=[('point',.7)],wave=[('cheer',.8)],wonder=[('smile',.55)],tender=[('smile',.5)],laugh=[('smile',1.)],round=[],knee=[],shut=[],eyes=[])      # if a gesture is not there (any more)
_told=set()
def has(n):n=SAME.get(n,n);return n in fam.POSES or n in getattr(fam,'GEST',()) or n in('look','turn','hold','free')
def do(n,a=1.,**k):
    """a gesture as a list of rows (one or more): they are laid flat by five()"""
    a=float(a);n=SAME.get(n,n)
    if has(n):return [(n,a,k)]
    if n not in _told:_told.add(n);print(f'  people: models/family cannot {n} yet, the nearest old pose stands in',file=sys.stderr)
    return [(m,b*a,{x:y for x,y in k.items() if x=='side'}) for m,b in NEAREST.get(n,[]) if has(m)]
def look(place,a=1.):return [('look',float(a),tuple(float(v) for v in place))]
def to(p,q):return math.atan2(q[0]-p[0],-(q[2]-p[2]))
def group(where,yaw=0.,only=None):return fam.places(where,yaw,only)
def flat(L):
    o=[]
    for r in L:o+=flat(r) if isinstance(r,list) else [r]
    return o
def laugh(T,t0,t1,w=0.,strong=1.):
    """they shake a little, each in his own time: how much (metres) somebody is lifted"""
    k=float(ss(t0,t0+.35,T)*ss(t1+.9,t1,T));u=T*(5.1+.5*math.sin(w*7))*2*math.pi*.5+w*2.1;return k*strong*.010*(.5+.5*math.sin(u))
def five(T,at,acts=None,key=LAMP,wind=.25,lod=0,hands=None,habits=False,lift=None,**kw):
    """some of the five as bodies for a moment"""
    import bodies as b
    acts={w:flat(acts(w,T) if callable(acts) else (acts or {}).get(w,())) for w in at}
    if lift:at={w:(np.asarray(p,float)+[0,lift.get(w,0.),0],y) for w,(p,y) in at.items()}
    if hands is None and lift is None:return fam.family(T,(0,0,0),0.,acts,wind,only=list(at),at=dict(at),key=key,lod=lod,habits=habits,**kw)
    q=fam.bodies_at(T,(0,0,0),0.,acts,list(at),dict(at),habits=habits)
    if hands:
        hands(q)
        for x in q.values():x.limbs()
    M_=fam.mats();o=[]
    for w,x in q.items():X,I=x.skin(wind,lod);o.append(b.body(X,I,M_,key=key,ss=kw.get('ss',3 if lod else 2),**{k:v for k,v in kw.items() if k!='ss'}))
    return o
unit=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def hand(b,j,place,along,back,a=1.,curl=(.18,.20,.22,.25,.2,.2),pole=None):
    """hand j ('L','R') of a Body goes to a place in the world: the middle of the palm.   along: where the fingers point, back: where the back of the hand looks"""
    if a<=0:return b
    hs=b.d['hs'];hd=unit(along);bk=np.asarray(back,float);bk=unit(bk-hd*(bk@hd));sg=1 if j=='L' else -1;b.give(j,np.asarray(place,float)-hd*.085*hs+bk*.014*hs,float(a),hd,bk);b.o['k'+j]=mix(np.asarray(b.o['k'+j],float),np.asarray(curl,float),a);b.o['p'+j]=mix(np.asarray(b.o['p'+j],float),V(sg*.7,-.8,-.5) if pole is None else np.asarray(pole,float),a);return b
def hold(b,rim,size=.5,a=1.):
    """both hands at the rim of a lantern"""
    r=b.own(rim)
    for j,sg in(('L',1),('R',-1)):
        p_=b.world(r+V(sg*.235*size,.012,-.045));hand(b,j,p_,b.Y@V(-sg*.30,.05,1.),b.Y@V(sg*.80,-.58,-.05),a,(.40,.44,.48,.52,.30,.05),V(sg*.75,-.8,-.6))
    return b
