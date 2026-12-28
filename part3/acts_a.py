"""THE GUESTS, shots 1 to 10: three knocks, the crane, the frogs, nose to nose, rings, the messenger, and the umbrella.   T is the second of the song.   seconds come from shots.json by name (t.at, t.cues), never typed twice.   see show.py, tones.py, people.py"""
from show import film,act
from runner import *
import more,heavens as H
from more import surface,rise_out,together,threads,STILL,shooting
import tones as t,people as p,frogs as F
G=t.model('guests');CR=t.model('crane');contact=t.model('water','wet').contact
RGB=t.RGB;at=t.at;lens=t.lens;path=t.path;soft5=t.soft5
def base(**k):return dict(dict(expo=6.5,amp=.0010,gstar=.85,gsky=.56,rough=0.,wheel=0.),**k)
# the lanterns come back one after the other: at first only the little one, then more in every shot, until the umbrella is there
def far(T,n,seed=3,box=((-34,34),(.5,15),(-70,-15)),**k):return t.field(n,box,T,seed,**k)
FROGS=dict(red=(-.72,-.32),orange=(.10,-.82),violet=(.60,-.30),green=(-.26,.10),teal=(-1.26,-.75),rose=(.95,-.04),blue=(.20,.22))                          # where they sit: choir(at=(0,0,-.2))
NAMES=('red','orange','green','violet','teal','rose','blue')
def deep_light(T,rows,eye):
    """light of somebody under the water: soft, coloured, no body.   rows: colour, x, z, deep, light"""
    e=np.asarray(eye,float);o=[];L=[]
    for c,x,z,y,l in rows:
        if l<=.003:continue
        c=np.array(RGB[c]);q=V(x,-y,z);w=.05+.22*y
        for r,k in((.40*w,.55),(1.0*w,.16),(2.3*w,.030)):o.append([*q,q[0],q[1]-1e-3,q[2],r,*((c**1.25*.86+.14*c.max()*(r<.5*w))*k*l),0.])
        L.append([x,.10,z,*(c*l*.0016/(1+y))])
    return np.array(o,float).reshape(-1,11),L
# ================================================================ 1  three knocks
KN=[c['t'] for c in t.cues(1,'knock')];GIFT=[c['t'] for c in t.cues(1,'gift')];SPOT1=[(1.5,-14.),(-.55,-10.2),(.45,-7.)];VOICE1=(at(1,'voice'),t.cues(1,'voice')[0]['to']+.25)
way1=path((3.,.45,-1.75,-7),(3.55,.45,-1.02,-7),(GIFT[0],.45,-.50,-7),(4.55,.45,-.10,-7),(4.95,.45,.012,-7),(GIFT[2],.45,.004,-7),(6.0,.40,.004,-6.55),(7.0,.24,.004,-5.35),(7.4,.16,.02,-4.80),(7.98,-.01,.15,-3.99),(8.5,-.01,.16,-3.98))
UP1=surface(way1,.5,day=223,span=(3,8.4),tear=GIFT[0]+.12,land=(4.62,GIFT[1]),tint=t.ROSE,fire=lambda T:.05+.10*float(ss(4.1,4.6,T))+.95*float(ss(GIFT[1]-.10,GIFT[1]+.16,T))+.25*t.kick(T,[GIFT[1]],.35),strong=.8)
def poke1(w,T,dt):
    UP1.poke(w,T,dt)
    for t0,(x,z),k in zip(KN,SPOT1,(.6,1.,1.5)):
        if hit(t0,T,dt):w.drop(x,z,.20,.011*k)
        if hit(t0+.12,T,dt):w.drop(x,z,.13,-.006*k)
BLUE1=[(.0,7.2,-17.),(1.25,7.2,-17.),(KN[0],*SPOT1[0]),(KN[1],*SPOT1[1]),(KN[2],*SPOT1[2]),(3.6,.45,-7.),(GIFT[2],.45,-7.),(6.,.40,-6.55),(7.,.24,-5.35),(8.5,-.01,-3.98)]
SWIM1=path(*BLUE1);PEEP1=at(1,'five');_l=way1(PEEP1);B1=F.Frog('blue',(_l[0]+.235,_l[2]+.03,.12,-.215),.27,fine=True)                       # who has brought it back: only two eyes and a forehead, beside the lantern
def deep1(T):return float(np.interp(T,[0,1.2,1.75,KN[0],2.36,KN[1],2.70,KN[2],3.3,GIFT[0]-.2,GIFT[0]+.3,GIFT[2],6.4,7.2],[.04,.04,.60,.06,.55,.05,.60,.04,1.5,.95,.42,.30,.26,.22]))
B1.ride(0.,lambda T:np.array([way1(T)[0]-way1(PEEP1)[0],.118*float(soft5(PEEP1-.42,PEEP1+.04,T))-.24*float(soft5(VOICE1[0]+.10,VOICE1[0]+.42,T)),way1(T)[2]-way1(PEEP1)[2]]))
t.LENS[1]=[[0.,(0,2.6,0),(0,4.,-60.),48.],[3.0,(0,2.6,0),(0,4.,-60.),48.],[4.6,(.12,1.95,-1.25),(.06,1.35,-22.),48.],[6.6,(.52,.50,-3.95),(.16,.36,-7.6),46.],[8.15,(.36,.44,-2.30),(.10,.40,-6.),46.]]
@act(0,8.15,((-9,-17.,15,1536,.95),poke1,1.))
def knocks(T):
    c=lens(1,T,hand=.4*float(ss(3.,4.4,T)));eye=np.asarray(c[0]);P_=[];L=way1(T);q=UP1(T,eye)
    for n in NAMES:
        ts=[x['t'] for x in t.cues(1,'point') if x['colour']==n];l=0. if T<ts[0]-.03 else .30+.10*math.sin(T*1.9+NAMES.index(n)*2.)+.95*t.kick(T,ts,.42);l*=float(ss(ts[0]-.03,ts[0],T))
        if n!='blue':P_.append((n,*t.POINTS[n],l))
    bx,bz=SWIM1(T);l=(.34+.95*t.kick(T,[1.17],.42)+1.9*t.kick(T,KN,.22)+.30*float(ss(1.3,1.7,T)))*float(ss(1.14,1.17,T))*float(ss(4.6,3.4,T));P_.append(('blue',bx,bz,l,deep1(T)))                                                 # one of the seven points is not a point: it swims, and it knocks
    R=[]
    for t0,(x,z),k in zip(KN,SPOT1,(.6,.95,1.45)):R+=t.ring(T,t0,x,z,(1.,.66,.42),.42*k,speed=1.5,width=.080,life=4.2,crests=4,fade=1.1)
    R+=t.ring(T,GIFT[1],*way1(GIFT[1])[[0,2]],(1.,.55,.34),.42,speed=1.1,width=.022,life=2.6);R+=t.ring(T,PEEP1,way1(PEEP1)[0]+.235,way1(PEEP1)[2]+.06,(.35,.60,1.),.34,speed=.5,width=.012,life=1.6,crests=2,r0=.10)
    up=float(ss(3.4,4.2,T));du,dl=deep_light(T,[('blue',bx,bz,deep1(T),up*(.62+.35*t.kick(T,GIFT,.5)+.10*math.sin(T*2.3))*float(ss(7.75,7.35,T)))],eye)
    pu=np.concatenate([t.points(T,P_),t.thread(T,.55*(t.kick(T,KN[2:],1.1,.06)+.35*t.kick(T,KN[1:2],.4)),(.6,-17.5),30.,2.6,.12),du])
    d=dict(q);d['partsU']=np.concatenate([q['partsU'],pu]) if len(q.get('partsU',[])) else pu
    if T>5.8:d['lights']=np.concatenate([np.asarray(d.get('lights',np.zeros((0,6))),float).reshape(-1,6),np.array(dl).reshape(-1,6)])
    m=together(base(cam=c,focus=float(mix(40.,np.linalg.norm(eye-L)-.05,ss(3.,4.6,T))),K=float(np.interp(T,[3,6,8.15],[10,13,13])),expo=6.2,amp=.0008,gstar=.8,gsky=.5),d)
    if PEEP1-.6<T<VOICE1[0]+.6:f_=B1(T,[],gaze=mix(eye+[-.2,.0,0],L+[0,.3,0],float(ss(7.0,7.12,T))) if T<7.0 else eye,cam=c[0],lamp=tuple(L+[0,.25,0]),key=(-.45,.35,.80,.050,.036,.044),inner=(RGB['blue'],.05));m=G.into(m,f_,rings=.0)
    m=t.waves(m,R);m=rise_out(m,T,0.,3.,things=(0,.02))
    return t.voice(contact(m,T) if T>2.7 else m,T,*VOICE1)
# ================================================================ 2  she steps in
STEP=[c['t'] for c in t.cues(2,'step')];WALK=dict(way=((-1.2,-.86),(.15,-.75)),on=STEP);LW=CR.rings(act='walk',**WALK);SING2={c['colour']:c['t'] for c in t.cues(2,'sing')};RED2=[c['t'] for c in t.cues(2,'red')]
LP2=V(.98,.004,-1.95)                                    # the lantern has come with her
FOOT2=max(LW,key=lambda r:r[0])
@act(8.15,16.15,((-3.4,-4.2,7,1536,.55),CR.ripples(LW)))
def steps_in(T):
    c=lens(2,T);eye=np.asarray(c[0]);b=CR.crane(T,act='walk',detail=0,cam=c,key=(-.75,.35,.45,.115,.070,.052),bl=11.,**WALK);S_=[]
    for n,t0 in SING2.items():
        x,z=FROGS[n];l=t.kick(T,[t0],.8)*.62+.34*float(ss(t0-.03,t0+.5,T));y=.34
        if n=='red':
            for i,r in enumerate(RED2):y-=.065*float(ss(r-.30,r+.02,T));l+=.34*float(ss(r-.03,r+.03,T))+.35*t.kick(T,[r],.3)
            x,z=x+.0,z+.26*float(ss(RED2[0]-.3,RED2[-1],T))
        if n=='blue':w=float(soft5(t0+.35,t0+1.5,T));a_=2.5-2.7*(T-t0-.4);x=mix(x,FOOT2[1]+.20*math.cos(a_),w);z=mix(z,FOOT2[2]+.05+.17*math.sin(a_),w);y=mix(y,.15,w);l*=1.+.5*w                       # the smallest one wants to know what this leg is
        S_.append((n,x+.015*math.sin(T*1.1+x*9),z,y+.02*math.sin(T*.9+x*5),l))
    pu,L=deep_light(T,S_,eye);R=[]
    for t0,x,z,h in LW:R+=t.ring(T,t0,x,z,(.72,.60,.80),.30*min(h,1.),speed=.62,width=.010,life=2.6,r0=.05,crests=2)
    q=together(base(cam=c,focus=2.72,K=24.),far(T,16,6,near=[(-1.9,.98,-3.2,.44),(2.7,1.75,-4.6,.6),(-4.6,2.6,-9.,.9),(-.80,.02,1.05,.26)]),t.rosy(T,LP2,.42,1.,yaw=2.9),dict(bodies=b,partsU=pu,lights=L,parts=CR.drops(T,LW)))
    return contact(t.waves(q,R),T,steps=[(a,x,z,h*.6) for a,x,z,h in LW])
# ================================================================ 3  fourteen eyes
EYES={c['colour']:c['t'] for c in t.cues(3,'eyes')};BLINK=[c['t'] for c in t.cues(3,'blink')];KN3=[c['t'] for c in t.cues(3,'knock')];SEAT=dict(red=(-.72,-.32,.70,.30),green=(-.26,.10,.36,.12),orange=(.10,-.82,.52,.02),blue=(.20,.22,.24,-.05),violet=(.60,-.30,.46,-.22),rose=(.95,-.04,.31,-.42),teal=(-1.26,-.75,.36,.42))
LOOKS3=dict(red='blue',blue='red',green='orange',orange='violet',violet='rose',rose='violet',teal='red')                                     # who looks at whom after the knock
LIT3=dict(key=(-.55,.42,.72,.098,.074,.070),amb=1.05)                                      # the lanterns on their left light them: their colours are to be seen in a bright room too
def rise3(n,T):
    a=EYES[n];return .47*float(ss(a-1.0 if n!='red' else a-1.6,a+.30 if n!='red' else a-.4,T))+.53*float(soft5(a+.7,min(a+4.4,28.1),T))
def place(n):x,z,h,_=SEAT[n];return V(x,0,z),h
def eye3(n):q,h=place(n);return q+[0,.62*h,.18*h]
def frogs3(T,c):
    o=[];under=[];down=float(ss(KN3[0]-.34,KN3[0]+.16,T)*ss(KN3[2]+.80,KN3[2]+.10,T));meet=float(ss(KN3[2]+.10,KN3[2]+.90,T));sung=t.sing(16.1,30.)
    for i,n in enumerate(NAMES):
        q,h=place(n);r=rise3(n,T);k=t.CHOIR.index(n);L=sung[k];on=t.light(T,n)
        if r<.62:under.append((n,q[0],q[2],.10+.26*(1-r),(1.05*on+.20*float(ss(16.2,17.,T)))*float(ss(.62,.30,r))))
        if r<=.02:continue
        look=np.asarray(c[0])*[1,1,1] if T<EYES[n]+3. else V(*c[0])*[1,.7,1]
        g=mix(look+[.12*math.sin(T*.43+i*2.),0,0],q+[0,-.6,.55*h],down);g=mix(g,eye3(LOOKS3[n]),meet);bk=[b+.11*((i*3)%7)-.33 for b in BLINK if b+.11*((i*3)%7)-.33>EYES[n]+.3]
        lid=float(ss(EYES[n]-.10,EYES[n]+.10,T));wide=1.+.25*t.kick(T,KN3[:1],.5)
        f_=G.frog(T,q-[0,(1-r)*.80*h,0],SEAT[n][3],h,t.KIND[n],[s for s in L if s>EYES[n]+1.2],seed=i*.37,gaze=g,blink=bk,lids=min(lid,1.) if lid<1 else None,cam=c[0],lamp=(-1.75,.9,-.4),fine=n=='red' and T<21,glow=.10,under=.30);f_['bodies']=[dict(b,**LIT3) for b in f_['bodies']];o.append(f_)
    return o,under
def lamps3(T):return far(T,26+int(8),7,((-11,11),(.5,6.2),(-30,-5.)),near=[(-1.85,.70,-2.4,.55),(1.95,.46,-1.7,.42),(.75,1.45,-3.6,.6),(-.3,1.05,-6.2,.7)])
@act(16.15,32.15)
def eyes(T):
    c=lens(3,T);g,un=frogs3(T,c);pu,L=deep_light(T,un,c[0]);k=max(t.kick(T,KN3,.55,.05),.0);kn=[KN3[0],KN3[1],KN3[2]]
    pu=np.concatenate([pu,t.thread(T,.9*k,(-.1,-1.5),5.6,.42,.1,run=float(ss(KN3[0]-.1,KN3[2]+.2,T)))])
    f_=float(np.interp(T,[16.15,18.8,24.8],[1.18,1.38,2.28]));q=together(base(cam=c,focus=f_,K=24.,amp=.0009,deep=(.006,.006,.026,7.)),lamps3(T),dict(partsU=pu,lights=L+[[0,.25,-.3,*(np.array([1.,.5,.15])*.012*k)]]))
    R=[]
    for t0,k_ in zip(kn,(1.,.6,.9)):R+=t.ring(T,t0,-.1,-.25,(1.,.60,.32),.16*k_,speed=1.25,width=.040,life=2.4,r0=.2,crests=2,fade=.8)
    q=G.into(q,*g);return contact(t.waves(q,R),T)
# ================================================================ 4  nose to nose: the smallest and the biggest
CROAK=at(4,'croak');SET4=at(4,'set');DARK4=at(4,'dark');FAR4=[c['t'] for c in t.cues(4,'far')];TUNE4={c['colour']:c['t'] for c in t.cues(4,'sing') if c.get('colour')};BLUE4=[c['t'] for c in t.cues(4,'sing') if not c.get('colour')]
BACK4=(('green',-.47,-1.95,.40,.12),('orange',.62,-1.05,.52,-.45),('violet',1.22,-1.35,.46,-.55),('rose',1.02,-.42,.31,-.95),('teal',-1.30,-1.25,.40,.55))
HIGH4=threads([(x,9.2,z,5.6) for x,z in((-3.6,-13),(-.9,-14.5),(1.9,-13.5),(4.6,-15))])
RED4=dict(at=(-.62,0,-.10),yaw=1.12,size=.90);ROSE4=V(.36,.0,-2.3);S4=.30
def red4(T,cam=None,gaze=(.05,.2,.1),**k):
    """the big one.  he hardly moves: only his eyes, his lids and his throat"""
    shy_=-.05*float(t.swell(T,[BLUE4[0]+.25],.35,.8))
    return G.frog(T,RED4['at'],RED4['yaw'],RED4['size'],0,[DARK4,CROAK],seed=0.,gaze=gaze,cam=cam,lamp=(.9,.8,1.6),wide=.66,fine=True,bright=.80,head=(-.13*float(ss(33.6,35.2,T))-.10*float(ss(46.3,47.0,T))+shy_,0,0),blink=[FAR4[1],FAR4[1]+.42,CROAK-.02],lids=1.+.25*t.kick(T,[BLUE4[0]],1.2,.12))
_H4={}
def hat4(T):
    """the place on his head where a hat sits"""
    if 'i' not in _H4:X=F.rig('red',True)['X'];_H4['i']=np.argsort(np.linalg.norm(X-[0,.60,.20],axis=1))[:40]
    return red4(T)['bodies'][0]['V'][_H4['i'],:3].astype(float).mean(0)
def skin4(x,z):
    """how high his head is there"""
    if 'V' not in _H4:_H4['V']=red4(CROAK)['bodies'][0]['V'][:,:3].astype(float)
    X=_H4['V'];k=np.hypot(X[:,0]-x,X[:,2]-z)<.014;return float(X[k,1].max()) if k.any() else HAT4[1]-.06
HAT4=hat4(CROAK);HOME4=(.13,.12,-.92)
B4=F.Frog('blue',(.66,.30,-1.04),S4,fine=True).creep(31.2,33.0,(.385,.23,-.99),n=4).creep(33.40,34.80,HOME4,n=3).hop(CROAK,(HAT4[0],HAT4[2],.55),y=HAT4[1]+.004,air=.43,pre=.42,ground=skin4)
B4.body(lambda T:dict(dy=-.050*F.pulse(T,SET4+.02,.16,.10)-.018*F.ss(SET4,SET4+.3,T)*F.ss(46.4,46.,T),                                                         # it sits down before his nose
                      dz=.05*F.ss(36.9,38.0,T)*F.ss(40.4,39.6,T)-.30*F.soft5(DARK4-.42,DARK4+.02,T)*F.soft5(DARK4+1.35,DARK4+.55,T),                              # it leans nearer;  his throat pushes it back
                      pitch=.10*F.ss(35.3,35.9,T)*F.ss(46.4,45.9,T)+.30*F.soft5(DARK4-.42,DARK4+.02,T)*F.soft5(DARK4+1.35,DARK4+.55,T),roll=.10*F.ss(37.2,37.8,T)*F.ss(39.4,38.9,T)))
B4.ride(CROAK,lambda T:hat4(T)-HAT4)
t.LENS[4]=[[32.15,(.86,.17,1.42),(.40,.19,0),36.],[34.85,(.34,.21,1.42),(.0,.21,0),36.],[43.5,(.18,.23,1.10),(-.04,.22,0),36.],[46.4,(.16,.24,1.14),(-.07,.23,0),36.],[47.35,(.06,.38,1.46),(-.24,.385,0),38.],[48.17,(.05,.385,1.42),(-.24,.39,0),38.]]
@act(32.15,48.17)
def nose(T):
    c=lens(4,T);sink=float(ss(DARK4-.25,DARK4+.9,T));dim=1-.62*sink;sg=lambda n,a=32.,b=42.6:t.notes(n,a,b);big=t.swell(T,[DARK4],.42,.75)+t.swell(T,[CROAK],.42,.55)
    who=[(TUNE4[n],n) for n in TUNE4];g=[];P4={n:V(x,.55*h,z) for n,x,z,h,y in BACK4};P4['blue']=V(.0,.2,.8);P4['rose']=V(.79,.36,-.94)                 # rose sits exactly behind it: it looks over the shoulder on which the others are, else its head would whip round
    look=V(-.30,.45,.08)                                                                                 # it looks up at him, then from one singer to the next, then at us
    for n in('rose','orange','green','teal','violet'):look=mix(look,P4[n],float(ss(TUNE4[n]-.16,TUNE4[n]+.24,T)))
    look=mix(look,V(-.30,.55,.08),float(ss(46.3,46.6,T)));look=mix(look,V(.05,.36,1.5),float(ss(CROAK+.12,CROAK+.5,T)))
    bl=[FAR4[0],FAR4[0]+.36,40.2,CROAK+.02];blue=B4(T,BLUE4+[TUNE4['blue']],gaze=look,cam=c[0],lamp=(.9,.8,1.6),blink=bl,bright=1.15,inner=(RGB['blue'],.07+.07*sink))
    red=red4(T,c[0],gaze=mix(np.asarray(blue['nose'])+[0,.05,0],V(.25,.75,1.4),float(ss(46.95,47.5,T))));red['lights']=[[*l[:3],*(np.array(l[3:6])*.50)] for l in red['lights']];nz=np.asarray(blue['nose'])
    for n,x,z,h,y in BACK4:g.append(G.frog(T,(x,0,z),y,h,t.KIND[n],sg(n)+[TUNE4[n]],seed=t.KIND[n]*.37,gaze=nz,cam=c[0],bright=1.25,halo=.4))
    fr=dim*(1+.06*math.sin(T*1.3));HT=[(FAR4[0],FAR4[0]+1.7),(FAR4[1],FAR4[1]+1.8)];hp,hl,_=HIGH4(T,[dict(i=1,t=HT[0][0]-.35,to=HT[0][1],stay=False,col=(.55,.65,1.),size=1.8),dict(i=2,t=HT[1][0]-.35,to=HT[1][1],stay=False,col=(.8,.6,1.),size=1.8)],c[0]);hp[:,7:10]*=1.3*float(ss(FAR4[0]-.4,FAR4[0]+.5,T)*ss(DARK4+3.,DARK4,T))
    for f_ in(red,*g):f_['bodies']=[dict(b_,ss=2) for b_ in f_['bodies']]                                    # the back row is out of focus, and he is large: two samples a dot are enough, and a picture is there in four seconds
    f_=float(np.linalg.norm(np.asarray(c[0])-mix(nz,V(-.25,.35,.12),.35)));q=together(base(cam=c,focus=f_,K=26.,amp=.0008),far(T,22,3,((-9,9),(.7,5.6),(-24,-5.0)),fire=fr,near=[(-1.75,.62,-2.7,.55,fr),(.55,.95,-3.4,.55,fr),(1.75,.42,-2.6,.45,fr)]),t.rosy(T,ROSE4,.42,mix(1.,.45,sink)),dict(parts=hp))
    q=together(q,dict(lights=np.array([[.55,.75,1.05,*(np.array([1.,.50,.26])*.115*dim)],[-1.2,.8,-.9,*(np.array([.55,.32,1.])*.10)],[.62,.34,.62,*(np.array([.30,.52,1.])*.026)],[-.05,.16,.55,*(np.array([1.,.40,.14])*.035*big)]])));R=F.rings(T,B4,k=.26)+t.ring(T,SET4,HOME4[0],HOME4[1],'blue',.42,speed=.8,width=.014,life=2.6,r0=.10,crests=3)+t.ring(T,DARK4,-.62,-.10,'red',.55,speed=1.5,width=.030,life=3.0,r0=.45,crests=3)+t.ring(T,CROAK,-.62,-.10,'red',.5,speed=1.7,width=.030,life=2.6,r0=.42,crests=3)+t.ring(T,BLUE4[0],HOME4[0],HOME4[1],'blue',.6,speed=.9,width=.014,life=2.6,r0=.10,crests=3)
    for n,x,z,h,y in BACK4:R+=t.ring(T,TUNE4[n],x,z,n,.42,speed=1.,width=.018,life=2.4,r0=.4*h)
    return contact(t.waves(G.into(q,red,blue,*g),R),T)
# ================================================================ 5  word gets round
SCALE5=1.55;SEAT5=dict(red=(-1.15,-.55,.15),orange=(.25,-1.35,.0),violet=(1.15,-.45,-.20),green=(-.35,.45,.10),teal=(-1.95,-1.35,.35),rose=(1.55,.55,-.45),blue=(.45,.75,-.05));SIZE5B=t.SIZE['blue']*SCALE5*1.12;ANSWER=at(5,'answer');ARRIVE=at(6,'answer');DRUM5=[c['t'] for c in t.cues(5,'drum')]
HOP5=55.67;B5=F.Frog('blue',(*SEAT5['blue'][:2],SEAT5['blue'][2]),SIZE5B,fine=True).hop(HOP5,(.86,1.42,math.pi-.42),air=.40,pre=.42)                                             # the only one that goes to meet it
BR5=lambda T:.8*float(ss(54.85,55.8,T))
B5.body(lambda T:dict(pitch=.12*F.soft5(55.8,56.1,T)))
def coming(T,a=ANSWER,b=ARRIVE):
    """the pale blue ring that comes in from outside: how far away its front is.  slow out there, quick near us"""
    return math.exp(float(np.interp(T,[a,b],[math.log(130.),math.log(.6)])))
def far_ring(T,to=(0.,0.),k=1.,a=ANSWER,b=ARRIVE,C=(46,0,-190)):
    """a ring from so far away that here it is almost a straight line: rows for on_water()"""
    if not a-.05<T<b+1.2:return []
    d=coming(T,a,b) if T<b else -7.*(T-b);C=V(*C);D_=float(np.hypot(C[0]-to[0],C[2]-to[1]));l=float(ss(a-.05,a+.22,T)*ss(b+1.2,b+.1,T));o=[]
    for j,(w,g) in enumerate(((.052,1.),(.030,.40),(.022,.20))):e=max(d,.7);o.append([C[0],C[2],D_-d-j*.17*e,w*e,*(np.array([.22,.55,1.])*k*l*g*.27),0.])
    return o
def falling(T,rows,eye,fall=1.75,high=30.):
    """drops of light: bright below, a long tail above.   rows: second it lands, x, z, colour"""
    o=[np.zeros((0,11))];L=[];e=np.asarray(eye,float)
    for t0,x,z,n in rows:
        u=T-t0+fall
        if not 0<u<fall+.6:continue
        c=np.array(RGB[n])*.80+.20*np.array([.75,.8,1.]);y=high*(1-min(u/fall,1.)**1.35);d=float(np.linalg.norm(V(x,y,z)-e));l=float(ss(0,.35,u))*(1 if u<fall else float(ss(.6,0,u-fall)));m=16;s=np.linspace(0,1,m+1);yy=y+(7.*min(u/fall*1.6,1.))*s*(1 if u<fall else float(ss(.35,0,u-fall)));yy=np.minimum(yy,high);k=(1-s[:-1])**2.2*l
        for r,b in((.0011*d,1.5),(.0040*d,.16)):o.append(np.stack([np.full(m,x),yy[:-1],np.full(m,z),np.full(m,x),yy[1:],np.full(m,z),r*(1-.6*s[:-1]),*(c[:,None]*k*b),np.zeros(m)],1))
        for r,b in((.0030*d,3.2),(.0085*d,.42),(.026*d,.050)):o.append(np.array([[x,y+.02,z,x,y+.021,z,r,*(c*b*l),0.]]))
        L.append([x,max(y,.15),z,*(c*l*.40)])
    return np.concatenate(o),np.array(L).reshape(-1,6)
t.LENS[5]=[[48.17,(-.35,1.25,5.3),(.05,.10,-1.6),50.],[51.5,(-.30,1.95,6.1),(.05,.05,-2.8),50.],[56.16,(-.1,3.9,8.6),(.15,-.35,-7.0),50.]]
@act(48.17,56.16)
def word_round(T):
    c=lens(5,T);S=t.sing(48.,56.2);g=[];lift=t.glow(T,.45)
    for n in NAMES:
        x,z,y=SEAT5[n];h=t.SIZE[n]*SCALE5
        if n=='blue':g.append(B5(T,S[t.CHOIR.index(n)],gaze=mix(V(x*.4,1.2,5.),V(x+7.,1.4,z-2.),float(soft5(54.85,55.15,T))),cam=c[0],lamp=(-1.4,1.8,2.2),bright=1.1+BR5(T)));continue
        g.append(G.frog(T,(x,0,z),y,h,t.KIND[n],S[t.CHOIR.index(n)],seed=t.KIND[n]*.37,cam=c[0],lamp=(-1.4,1.8,2.2),gaze=mix(V(x*.4,1.2,5.),V(x+6.,1.9,z+1.4),float(soft5(54.4,55.7,T))),bright=1.1+BR5(T)))
    where={n:(x,z) for n,(x,z,y) in SEAT5.items()};R=t.word_rings(T,where,.68,48.,56.1,speed=2.05,width=.060,life=4.4,fade=1.9,grow=.70,r0=.30,crests=1)
    for d in DRUM5:R+=t.ring(T,d,0,-.4,(.62,.54,.86),.26,speed=7.5,width=.34,life=4.5,fade=1.5,grow=.7,r0=1.6)
    R+=far_ring(T,k=1.25)
    q=together(base(cam=c,focus=float(np.interp(T,[48.17,51.5,56.16],[5.6,6.9,10.2])),K=8.,expo=6.5,gstar=.75),far(T,64,9,((-46,46),(.9,15),(-95,-9)),near=[(-5.4,1.25,1.8,.8),(5.8,2.1,-.8,.85),(-3.4,2.3,-5.2,.8),(2.2,1.2,-6.4,.7),(4.4,3.4,5.6,.55),(-4.0,4.6,9.0,.5)]),t.rosy(T,(-.62,.0,2.05),.5,1.),dict(lights=np.array([[0,.9,-.3,*(lift*.38)]])))
    return contact(t.waves(G.into(q,*g,rings=.6),R),T)
# ================================================================ 6  the messenger
RUN=[c['t'] for c in t.cues(6,'run')];OFF=at(6,'off');UPW=at(6,'look');FAR6=at(6,'far');AIR6=((66.2,14.,4.2,-1.),(67.5,22.,6.,-3.));FLY6=dict(on=tuple(RUN),off=OFF,air=AIR6);LR=CR.rings((0,0,0),'takeoff',**FLY6)
HIGH6=threads([(.95,9.,-9.,5.2),(-2.6,9.5,-12.,5.4)])
FIG6=(UPW,59.17,59.5,59.85,FAR6);AT6=dict(at=(16.5,10.6),size=15.5,roll=-5.,off=(60.7,62.3),light=2.0,col=(1.,.82,.62),start=UPW-.55)                               # what she sees up there: the stars tell her who is coming
t.LENS[6]=[[56.16,(.4,.9,3.6),(0,.95,0),38.],[62.1,(.4,.9,3.6),(0,.95,0),38.],[63.15,(1.5,.95,4.1),(1.6,1.05,0),40.],[64.16,(5.0,.80,4.5),(5.25,1.16,0),42.]]
@act(56.16,64.16,((-2.2,-3.6,7.2,1536,.55),CR.ripples(LR)))
def messenger(T):
    c=lens(6,T);P_=CR.plan('takeoff',(0,0,0),**FLY6).pose(T);u=float(soft5(UPW-.85,UPW,T)*(1-soft5(61.0,62.0,T)))*.62
    P_['neck']=mix(np.asarray(P_['neck'],float),np.asarray(CR.NECK['sky'],float),u);P_['nyaw']=np.asarray(P_['nyaw'],float)*(1-u)+0.
    f_=.10*float(ss(57.2,57.7,T)*ss(58.6,58.1,T));P_['neck']=P_['neck']-f_*np.array([0,10,24,40,50,55,60,70.])                                     # she looks down when the ring arrives under her feet
    run=float(ss(62.0,62.7,T));wd=float(ss(56.35,56.7,T)*ss(60.2,59.,T));kc=(-.62,.42,.66,*(np.array([.155,.095,.070])*(1+.55*wd)));b=[CR.body_of(P_,0,0.,c,key=kc,bl=10.)];b=t.feathers(b,T,56.4,59.,1.2)
    R=[]
    for t0,x,z,h in LR:R+=t.ring(T,t0,x,z,(.78,.62,.80),.42*min(h,1.1),speed=1.1,width=.016,life=1.9,r0=.06,crests=2)
    R+=far_ring(T,(0,0),1.15,C=(4.6,0,-12.5));R+=t.ring(T,ARRIVE,0,0,(.28,.60,1.),.42,speed=1.05,width=.040,life=3.2,r0=.05,crests=3)
    hp,hl,_=HIGH6(T,[dict(i=0,t=FAR6-.3,to=FAR6+1.5,stay=False,col=(.60,.70,1.),size=1.6),dict(i=1,t=FAR6+.9,to=FAR6+2.6,stay=False,col=(.85,.62,1.),size=1.3)],c[0]);hp[:,7:10]*=float(ss(FAR6-.4,FAR6+.4,T)*ss(63.2,62.2,T))
    ca,at_=np.asarray(c[0]),np.asarray(c[1]);L=np.concatenate([[[*ARR,.02+.00*T,.05,.10] for ARR in [(0,.12,.1)]]])*[1,1,1,*[t.kick(T,[ARRIVE],.7)*.6]*3]
    q=together(base(cam=c,focus=CR.sharp(b,c),K=22.-15.*float(ss(58.1,58.9,T)*ss(62.,61.2,T)),expo=6.5),far(T,30,4,((-17,26),(2.2,10.5),(-40,-7.5)),free=((.4,.9,3.6),5.,27.,1.,24.),near=[(-1.35,.92,-2.3,.45),(-2.1,1.75,-3.3,.5),(3.4,.55,-2.6,.40),(5.6,1.7,-3.2,.5),(7.8,.9,-2.8,.5),(-.95,.16,1.75,.26),(2.9,.30,2.1,.28),(5.2,.22,2.3,.28)]),dict(bodies=b,parts=np.concatenate([CR.drops(T,LR),hp]),lights=L))
    q=contact(t.waves(q,R),T,steps=[(a,x,z,h*.6) for a,x,z,h in LR]);return H.into(q,H.figures(T,'umbrella',FIG6,**AT6)) if FIG6[0]-1<T<62.6 else q
# ================================================================ 7  it rains light
TONE7=t.tones(None,64.2,66.95);RAIN=[(c['t'],min(TONE7,key=lambda r:abs(r[0]-c['t']))[2]) for c in t.cues(7,'rain')];DOWN7=[c['t'] for c in t.cues(7,'light')];HEM7=at(7,'hem');AT7=(-3.6,0,-3.5)
_g=np.random.default_rng(77);_n=len(RAIN);_far=np.linspace(0,1,_n)**.8;SP7=[(float(mix(_g.uniform(-24,24),AT7[0]+_g.choice([-1,1])*_g.uniform(1.3,4.8),f)),float(mix(-44.,AT7[2]+_g.uniform(-2.6,3.4),f))) for f in _far]
SP7[-1]=(-1.55,.5);SP7[-2]=(-6.2,-1.6);SP7[-3]=(.6,-3.8);TH7=threads([(x,30.,z,29.6) for x,z in SP7],wind=.10,dew=.8,seen=3.)
U7=tuple(float(x) for x in os.environ.get('U7','9,31,-47,57,.92').split(','))
def poke7(w,T,dt):
    for (t0,_),(x,z) in zip(RAIN,SP7):
        if hit(t0,T,dt):w.drop(x,z,.10,.006)
        if hit(t0+.09,T,dt):w.drop(x,z,.07,-.004)
S7=1.12;ROW7=dict(red=(-3.55,3.30,math.pi-.10),violet=(-2.80,3.45,math.pi-.05),green=(-2.22,3.62,math.pi+.10),blue=(-1.83,3.86,math.pi+.16),orange=(-1.28,3.35,math.pi+.12),rose=(-.72,3.60,math.pi+.22),teal=(-.22,3.30,math.pi+.28))                 # the front row, seen from behind
DARK7=lambda T:dict(key=(.22,.86,-.46,*(np.array([.135,.135,.215])*(1+1.5*float(ss(66.8,68.2,T))+1.2*t.kick(T,[at(7,'hem')],.8)))),amb=.85,bl=6.)
SIT7=at(7,'light');LOOK7=at(7,'look');B7={}
for _i,(_n,(_x,_z,_y)) in enumerate(ROW7.items()):
    B7[_n]=F.Frog(_n,(_x,_z,_y),t.SIZE[_n]*S7*(1.15 if _n=='blue' else 1.),fine=_n=='blue');_w=.05*((_i*3)%5)
    if _n!='blue':B7[_n].body(lambda T,w=_w:dict(pitch=.17*F.soft5(LOOK7-.42+w,LOOK7+.05+w*.5,T)))
B7['blue'].body(lambda T:dict(pitch=.18*F.soft5(67.7,68.3,T)+.26*F.soft5(68.7,SIT7,T)-.07*F.pulse(T,SIT7+.12,.12,.35),dz=-.03*F.soft5(68.9,SIT7,T),dy=-.045*F.soft5(SIT7-.16,SIT7+.03,T)))       # the smallest looks up so far that it sits down
t.LENS[7]=[[64.16,(-2.0,.74,6.5),(-.4,5.4,-20.),62.],[66.5,(-2.0,.72,6.4),(-.4,5.4,-20.),62.],[72.17,(-1.95,.60,5.95),(-.2,8.9,-24.),62.]]
@act(64.16,72.17,((-9.5,-9.5,13,1536,.8),poke7,.1))
def rains(T):
    c=lens(7,T);rp,rl,_=TH7(T,(),c[0]);fp,rl=falling(T,[(t0,x,z,n) for (t0,n),(x,z) in zip(RAIN,SP7)],c[0]);rp=np.concatenate([rp,fp]);R=[]
    for i,((t0,n),(x,z)) in enumerate(zip(RAIN,SP7)):dd=float(np.hypot(x-c[0][0],z-c[0][2]));R+=t.ring(T,t0,x,z,tuple(np.array(RGB[n])*.72+.28*np.array([.8,.8,1.])),(.62 if dd>14 else .34),speed=1.1+.030*dd,width=.034+.0030*dd,life=3.6,r0=.06,crests=2,fade=1.3)
    sink=1-float(soft5(66.40,69.2,T));g=G.umbrella(T,(U7[0],U7[1]+16.*sink,U7[2]),U7[3],beats=[70.8],open_=U7[4]+.10*float(ss(68,72,T)),lit=(),light=[a-1. for a in DOWN7],bright=.60*float(ss(66.3,67.6,T)),hem=.50+.85*float(ss(HEM7-.03,HEM7+.10,T))*(.62+.38*math.exp(-max(T-HEM7,0)/.6)),eye=c[0],rain=float(ss(66.6,67.6,T))) if T>66.35 else None
    fr=[];up7=float(soft5(LOOK7-.40,LOOK7+.02,T))
    for n,f_ in B7.items():x=f_.at0[0];fr.append(f_(T,[],gaze=mix(V(x*1.6-.4,.9,-9.),V(3.,22.,-30.),up7),cam=c[0],lamp=(2.,9.,-9.),**DARK7(T)))
    q=together(base(cam=c,focus=float(np.interp(T,[64.16,67.,72.],[13.,13.,16.])),K=8.,expo=6.6,amp=.0011),far(T,54,14,((-50,50),(.8,24),(-90,-16)),rise=.14,near=[(1.6,2.1,-1.2,.8),(-7.4,3.0,-6.,.9),(5.75,4.7,-8.,1.)]),dict(parts=rp,lights=rl))
    for f_ in(*fr,*([g] if g else [])):f_['bodies']=[dict(b_,ss=2) for b_ in f_['bodies']]
    q=G.into(q,*fr,rings=.25)
    if g is not None:q=G.into(q,g,rings=.12)
    return contact(t.waves(q,R),T)
# ================================================================ 8  the biggest umbrella in the world
FOLD=[c['t'] for c in t.cues(8,'fold')];OPEN8=at(8,'open');LIGHT8=[c['t'] for c in t.cues(8,'light')];PET8=t.petals(8,.72)
STAR8=[dict(t=FOLD[-1],long=OPEN8-FOLD[-1],a=(-.80,1.,.34),b=(-.055,1.,-.105),col=(1.,.86,.66),light=2.6)]                                       # one star falls out of all of them, into the bud: then it opens
@act(72.17,88.19)
def under(T):
    sh=float(np.mean([soft5(a-.62,a+.42,T) for a in FOLD]));op=float(soft5(OPEN8,OPEN8+3.,T));dark=sh*(1-op);c=lens(8,T,roll=float(np.interp(T,[72.17,88.19],[0,6.])));o_=mix(mix(1.,.075,sh),1.,op);br=mix(mix(1.0,.15,sh),.62,float(ss(OPEN8+.1,OPEN8+3.,T)));last=t.kick(T,[86.15],1.1,.04)
    g=G.umbrella(T,(0,24,-17),20.,beats=[74.5,86.15] if T<76.6 or T>84 else [],open_=o_,lit=PET8,light=[*[a for a in LIGHT8 if a<76.5],*([86.15] if T>85 else [])],bright=br,hem=mix(1.,.45,dark)+.5*last,rain=mix(1.,.25,dark),eye=c[0]);lamp=mix(1.,.42,dark)
    q=dict(cam=c,focus=24.,K=4.,**dict(base(expo=6.6,amp=.0012),gsky=.50+.16*dark,gstar=.85+5.*dark));q=together(q,far(T,84,12,((-46,46),(9,46),(-66,26)),fire=lamp,near=[(-9.0,17.5,-13.,1.,lamp),(9.4,16.,-12.4,1.,lamp),(4.4,9.,-18.6,1.,lamp),(-3.2,7.4,-7.8,.8,lamp),(-11.5,21.,-22.,1.,lamp)]))
    if FOLD[-1]<T<OPEN8+3:q['shoot']=shooting(T,STAR8)
    h_=t.kick(T,[OPEN8],.9,.05)                                                                          # where the star has gone in, a warm light, and it pulls the whole umbrella open
    if h_>.004:q['parts']=np.concatenate([np.asarray(q.get('parts',np.zeros((0,11))),float).reshape(-1,11),np.array([[0,30.,-17,0,30.001,-17,r_,*(np.array([1.,.74,.46])*k_*h_),0.] for r_,k_ in((.30,5.),(1.1,.55),(3.4,.09))])])
    return G.into(q,g)
# ================================================================ 9  and her other half
V9=t.cues(9,'voice');VO9=(V9[0]['t'],V9[0]['to']);TURN9=[c['t'] for c in t.cues(9,'turn')];BLUE9,ALL9=at(9,'blue'),at(9,'all');AT9=(-.2,0,2.0);ECHO9=.25
F9=dict(red=(-3.2,5.4),orange=(-2.1,3.4),teal=(-4.6,4.2),green=(2.3,4.6),blue=(1.45,6.6),violet=(3.5,3.6),rose=(4.4,5.8))
def turned(T,a,at_,R,eye,**k):
    """the umbrella, turned by a round her own middle"""
    c_,s_=math.cos(a),math.sin(a);Q=np.array([[c_,0,s_],[0,1,0],[-s_,0,c_]]);A_=np.asarray(at_,float);g=G.umbrella(T,at_,R,eye=(np.asarray(eye,float)-A_)@Q+A_,**k);w=lambda X:(np.asarray(X,float)-A_)@Q.T+A_
    for b in g['bodies']:V_=b['V'];V_[:,:3]=w(V_[:,:3]);V_[:,3:6]=V_[:,3:6]@Q.T.astype(np.float32)
    P_=np.asarray(g['parts'],float);P_[:,:3]=w(P_[:,:3]);P_[:,3:6]=w(P_[:,3:6]);g['parts']=list(P_);r=np.asarray(g['rings'],float).reshape(-1,8)
    if len(r):q_=w(np.stack([r[:,0],0*r[:,0],r[:,1]],1));r[:,0],r[:,1]=q_[:,0],q_[:,2];g['rings']=list(r)
    return g
def echo(g,T,lit,late,K=16):
    """her petals in the mirror answer later than those above the water: the bodies that carry petals stand twice, one only above, one only in the mirror"""
    v2,c2=G.umbrella.__globals__['petal_light'](T-late,lit,K);v1=g['level'];D=[]
    for b in g['bodies']:
        M=np.asarray(b['M'],np.float32).reshape(-1,16)
        if len(M)!=K or len(np.unique(b['V'][:,9]))<2:D.append(b);continue
        V_=b['V'].copy();j=np.clip(V_[:,9].astype(int),0,K-1);V_[:,13]*=(v2/np.maximum(v1,1e-3))[j];M=M.copy();M[:,8:11]=c2;f=b.get('fade',1.);D+=[dict(b,mirror=0.),dict(b,V=V_,M=np.ascontiguousarray(M),fade=-f,mirror=-1.)]
    g['bodies']=D;return g
LIT9=[(80.,j,RGB[t.COLOURS[j%7]],.09,True) for j in range(16)]+[(88.19,j,RGB[t.COLOURS[j%7]],.42,False) for j in range(16)]+[(s_,j,RGB[n],.70+.30*k,False) for s_,k,n in t.tones(None,88.3,95.8) for j in range(16) if j%7==t.COLOURS.index(n)]+[(ALL9,j,RGB[t.COLOURS[j%7]],.62,True) for j in range(16)]
@act(88.19,96.18)
def halves(T):
    c=lens(9,T);v=float(ss(VO9[0]-.1,VO9[0]+.3,T)*ss(VO9[1]+1.4,VO9[1],T));g=echo(turned(T,.115*(T-92.),(0,23.3,-46),25.,c[0],beats=[89.5,93.6],lit=LIT9,light=[87.6,at(9,'voice',1)-.55,TURN9[-1]-.6],bright=.60*(1-.16*v)),T,LIT9,ECHO9);fr=[]
    for n,(x,z) in F9.items():
        s=[BLUE9] if n=='blue' else [ALL9+.03*(t.KIND[n]%4)];fr.append(G.frog(T,(x,0,z),float(np.clip(-x*.16,-.6,.6)),t.SIZE[n]*1.0,t.KIND[n],s,seed=t.KIND[n]*.37,gaze=mix(V(x*.3,1.,12.),V(x+7.,1.7,z+1.6),float(soft5(TURN9[0]-.35,TURN9[1]-.1,T))),cam=c[0],bright=1.5,lamp=(x*.2,2.2,9.),glow=.34,halo=.35))
    tn=[float(soft5(TURN9[0]-.25+.28*i,TURN9[0]+.95+.28*i,T)) for i in range(5)];hor=V(9.,1.3,-70.);umb=V(0,24.,-34.);lk=lambda i:mix(umb,hor,tn[i])
    ac={'smallest':[p.do('point',.85*(1-tn[2]),side='R'),p.look(lk(2)),p.do('up',.4*(1-tn[2]))],'child':[p.do('up',.6*(1-tn[0])),p.look(lk(0))],'father':[p.do('up',.6*(1-tn[3])),p.look(lk(3))],'mother':[p.do('up',.7*(1-tn[1])),p.look(lk(1))],'teen':[p.do('up',.8*(1-tn[4])),p.look(lk(4))]}
    fo=p.five(T,p.group(AT9),ac,key=(.15,.55,-.80,.070,.062,.105),habits=True);wh={n:xz for n,xz in F9.items()}
    R=t.ring(T,BLUE9,*wh['blue'],'blue',.9,speed=1.9,width=.045,life=2.6,crests=2)
    for n in NAMES:
        if n!='blue':R+=t.ring(T,ALL9,*wh[n],n,.8,speed=1.9,width=.045,life=2.4,crests=2)
    R+=t.ring(T,V9[1]['t'],0,-70,(.50,.56,1.),.22,speed=34.,width=1.7,life=2.6,r0=4.,fade=1.2,grow=.5)
    q=together(base(cam=c,focus=34.,K=4.,expo=6.6,amp=.0011,r0=.62),far(T,120,12,((-64,64),(1.5,38),(-112,-13)),rise=.12,near=[(-7.6,2.6,1.2,.9),(8.4,3.8,-2.6,1.),(5.0,.62,6.2,.5),(-5.6,.9,7.4,.42)]),dict(bodies=fo));q=G.into(q,*fr);q=G.into(q,g,rings=.10)
    return t.voice(contact(t.waves(q,R),T),T,VO9[0],VO9[1]+.35,1.15)
# ================================================================ 10  all the way up
SWIM=[c['t'] for c in t.cues(10,'swim')];LIGHT10=[c['t'] for c in t.cues(10,'light')];CROSS=at(10,'crane');_C=np.asarray(lens(10,CROSS,hand=0.)[0]);FLY10=tuple((b,*(_C+np.array([-.52,0,-.85])*f+np.array([-.85,0,.52])*s_+[0,y,0])) for b,f,s_,y in((94.9,14.,-19.,-5.),(97.2,9.6,-8.6,-1.9),(CROSS,7.4,-.4,-.7),(100.4,9.4,6.6,1.0),(102.,16.,11.5,3.0),(105.2,33.,14.,6.)))      # she comes from the right, is side-on to us at CROSS and turns away round the umbrella
@act(96.18,104.18)
def beside(T):
    c=lens(10,T);g=G.umbrella(T,(0,26,-46),27.,beats=SWIM,lit=t.petals(10),light=[a-1. for a in LIGHT10],bright=.8,eye=c[0]);g['bodies']=[dict(b_,ss=2) for b_ in g['bodies']];rate=1.25;ph=math.pi+2*math.pi*rate*(T-CROSS)
    b=CR.crane(T,FLY10,'fly',phase=ph,size=1.8,detail=0,cam=c,key=(-.35,.25,-.90,.20,.17,.30),bl=14.);e=np.asarray(c[0],float)
    d=float(np.linalg.norm(np.asarray(CR.plan('fly',CR._sw(FLY10,'fly',1.8)).pose(T,ph)['pos'])*1.8-e));f=mix(46.,d,float(ss(97.6,98.5,T)*ss(101.2,100.,T))*.85)
    q=together(base(cam=c,focus=f,K=5.,expo=6.6,amp=.0012),far(T,150,12,((-64,64),(1.5,52),(-118,-8)),rise=.12,near=[(27.,19.,-8.,1.),(18.,26.5,-13.,1.),(30.,30.,-14.,1.),(12.,33.,-15.,1.),(24.,38.5,-16.,1.)]),dict(bodies=b,turn=.94));return G.into(q,g,rings=.3)                       # turn: the Milky Way stands behind her, and the island stays out of the picture
