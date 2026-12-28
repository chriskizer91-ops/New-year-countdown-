"""THE GUESTS, shots 1 to 10: three knocks, the crane, the frogs, nose to nose, rings, the messenger, and the umbrella.   T is the second of the song.   seconds come from shots.json by name (t.at, t.cues), never typed twice.   see show.py, tones.py, people.py"""
from show import film,act
from runner import *
import more
from more import surface,rise_out,together,threads,STILL,shooting
import tones as t,people as p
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
AT1={'smallest':((-.35,0,-3.7),-.32),'child':((-1.05,0,-2.6),.16),'father':((.65,0,-1.7),-.06),'mother':((1.4,0,-1.85),-.20),'teen':((-1.75,0,-1.8),.28)}
def near1(q,o=(-.35,-3.7),most=.46):
    """where her hands wait: towards the lantern, never further than she reaches kneeling upright.  the lantern comes into them"""
    d=np.array([q[0]-o[0],q[2]-o[1]]);l=float(np.linalg.norm(d))+1e-9;m=most+.03-.03*math.log1p(math.exp((most+.03-l)/.03)) if l<most+.6 else most+.03;return V(o[0]+d[0]/l*min(m,l),max(q[1],.15),o[1]+d[1]/l*min(m,l))
@act(0,8.15,((-9,-17.,15,1536,.95),poke1,1.))
def knocks(T):
    c=lens(1,T,hand=.4*float(ss(3.,4.4,T)));eye=np.asarray(c[0]);P_=[];a=float(ss(6.0,at(1,'five'),T));L=way1(T);q=UP1(T,eye)
    for n in NAMES:
        ts=[x['t'] for x in t.cues(1,'point') if x['colour']==n];l=0. if T<ts[0]-.03 else .30+.10*math.sin(T*1.9+NAMES.index(n)*2.)+.95*t.kick(T,ts,.42);P_.append((n,*t.POINTS[n],l*float(ss(ts[0]-.03,ts[0],T))))
    R=[]
    for t0,(x,z),k in zip(KN,SPOT1,(.55,.85,1.25)):R+=t.ring(T,t0,x,z,(1.,.66,.42),.34*k,speed=1.5,width=.075,life=3.8,crests=3,fade=.95)
    R+=t.ring(T,GIFT[1],*way1(GIFT[1])[[0,2]],(1.,.55,.34),.42,speed=1.1,width=.022,life=2.6)
    pu=np.concatenate([t.points(T,P_),t.thread(T,.55*(t.kick(T,KN[2:],1.1,.06)+.35*t.kick(T,KN[1:2],.4)),(.6,-17.5),30.,2.6,.12)])
    up=float(ss(3.,6.,T))
    LN=lambda t_:dict(pos=near1(way1(t_)),yaw=1.35,tilt=(0.,0.),size=.5);ac={'smallest':[p.do('knees',1.,sit=.85),p.do('rim',float(soft5(5.6,7.75,T)),lantern=LN),p.look(L+[0,.2,0]),p.do('smile',ss(6.4,7.2,T)),p.do('wonder',ss(5.2,5.8,T)*ss(7.2,6.6,T))],'child':[p.do('bend',.45),p.do('knee',.9),p.look(L+[0,.2,0])],'father':[p.do('bend',.16*up),p.look(L+[0,.2,0],.9)],'mother':[p.do('bend',.22*up),p.look(L+[0,.2,0],.9)],'teen':[p.do('pocket'),p.look(L+[0,.2,0],.9)]}
    d=dict(q);d['partsU']=np.concatenate([q['partsU'],pu]) if len(q.get('partsU',[])) else pu
    if T>2.7:d['bodies']=list(q.get('bodies',[]))+p.five(T,dict(AT1,smallest=(AT1['smallest'][0],p.to(AT1['smallest'][0],L))),ac,key=(.0,.32,-.95,.105*up,.066*up,.087*up))
    m=together(base(cam=c,focus=float(np.interp(T,[3,6,8.15],[40,9.5,8.])),K=10.,expo=6.2,amp=.0008,gstar=.8,gsky=.5),d);m=t.waves(m,R);m=rise_out(m,T,0.,3.,things=(0,.02))
    return t.voice(contact(m,T) if T>2.7 else m,T,*VOICE1)
# ================================================================ 2  she steps in
STEP=[c['t'] for c in t.cues(2,'step')];WALK=dict(way=((-1.2,-.86),(.15,-.75)),on=STEP);LW=CR.rings(act='walk',**WALK);SING2={c['colour']:c['t'] for c in t.cues(2,'sing')};RED2=[c['t'] for c in t.cues(2,'red')]
AT2={'father':((-3.0,0,-8.2),math.pi-.34),'mother':((-2.35,0,-7.9),math.pi-.28),'child':((1.80,0,-6.6),math.pi+.24),'smallest':((1.20,0,-6.1),math.pi+.20),'teen':((2.75,0,-7.4),math.pi+.34)}
LP2=V(.74,.004,-5.95)
@act(8.15,16.15,((-3.4,-4.2,7,1536,.55),CR.ripples(LW)))
def steps_in(T):
    c=lens(2,T);eye=np.asarray(c[0]);b=CR.crane(T,act='walk',detail=0,cam=c,key=(-.75,.35,.45,.115,.070,.052),bl=11.,**WALK);S_=[]
    for n,t0 in SING2.items():
        x,z=FROGS[n];l=t.kick(T,[t0],.8,.10)*.62+.34*float(ss(t0-.1,t0+.4,T));y=.34
        if n=='red':
            for i,r in enumerate(RED2):y-=.065*float(ss(r-.30,r+.02,T));l+=.34*float(ss(r-.25,r,T))+.35*t.kick(T,[r],.3)
            x,z=x+.0,z+.26*float(ss(RED2[0]-.3,RED2[-1],T))
        S_.append((n,x+.015*math.sin(T*1.1+x*9),z,y+.02*math.sin(T*.9+x*5),l))
    pu,L=deep_light(T,S_,eye);R=[]
    for t0,x,z,h in LW:R+=t.ring(T,t0,x,z,(.72,.60,.80),.30*min(h,1.),speed=.62,width=.010,life=2.6,r0=.05,crests=2)
    lit=p.LAMP;she=V(float(b[0]['V'][:,0].mean()),1.,-.8);ac2={'smallest':[p.do('knees',1.,sit=.7),p.do('knee'),p.look(she,.9),p.do('smile',.8)],'child':[p.do('point',.85*float(ss(9.0,9.8,T)*ss(12.6,11.8,T)),side='L'),p.look(she,.8)],'father':[p.do('pocket'),p.look(she,.8)],'mother':[p.do('hold',1.) if False else p.do('bend',.16),p.look(she,.8),p.do('point',.55*float(ss(12.2,12.9,T)),side='L')],'teen':[p.do('crouch'),p.look(she,.8)]};fo=p.five(T,AT2,ac2,key=(-.4,.3,.85,.14,.085,.06),lod=1)
    q=together(base(cam=c,focus=2.72,K=24.),far(T,16,6,near=[(-1.9,.98,-3.2,.44),(2.7,1.75,-4.6,.6),(-4.6,2.6,-9.,.9),(-.80,.02,1.05,.26)]),t.rosy(T,LP2,.42,1.,yaw=2.9),dict(bodies=b+fo,partsU=pu,lights=L,parts=CR.drops(T,LW)))
    return contact(t.waves(q,R),T,steps=[(a,x,z,h*.6) for a,x,z,h in LW])
# ================================================================ 3  fourteen eyes
EYES={c['colour']:c['t'] for c in t.cues(3,'eyes')};BLINK=[c['t'] for c in t.cues(3,'blink')];KN3=[c['t'] for c in t.cues(3,'knock')];SEAT=dict(red=(-.72,-.32,.70,.30),green=(-.26,.10,.36,.12),orange=(.10,-.82,.52,.02),blue=(.20,.22,.24,-.05),violet=(.60,-.30,.46,-.22),rose=(.95,-.04,.31,-.42),teal=(-1.26,-.75,.36,.42))
LOOKS3=dict(red='blue',blue='red',green='orange',orange='violet',violet='rose',rose='violet',teal='red')                                     # who looks at whom after the knock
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
        f_=G.frog(T,q-[0,(1-r)*.80*h,0],SEAT[n][3],h,t.KIND[n],[s for s in L if s>EYES[n]+1.2],seed=i*.37,gaze=g,blink=bk,lids=min(lid,1.) if lid<1 else None,cam=c[0],lamp=(-1.75,.9,-.4),fine=n=='red' and T<21);o.append(f_)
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
# ================================================================ 4  nose to nose
CROAK=at(4,'croak');SET4=at(4,'set');DARK4=at(4,'dark');FAR4=[c['t'] for c in t.cues(4,'far')];TUNE4={c['colour']:c['t'] for c in t.cues(4,'sing') if c.get('colour')};BLUE4=[c['t'] for c in t.cues(4,'sing') if not c.get('colour')]
BACK4=(('green',-.42,-1.2,.36,.25),('orange',.92,-.95,.52,-.55),('violet',1.12,-1.75,.46,-.45),('rose',.66,-.18,.31,-.75),('teal',-1.62,-1.1,.36,.5))
AT4={'child':((-.14,0,-.28),-math.pi/2),'smallest':((.50,0,-1.12),math.pi+.72),'teen':((-1.12,0,-1.9),math.pi-.45),'mother':((1.02,0,-2.35),math.pi+.55),'father':((-.25,0,-2.6),math.pi)}
HIGH4=threads([(x,9.2,z,5.6) for x,z in((-3.6,-13),(-.9,-14.5),(1.9,-13.5),(4.6,-15))])
ROSE4=V(.27,.0,-.80)
@act(32.15,48.17)
def nose(T):
    c=lens(4,T);sink=float(ss(DARK4-.25,DARK4+.9,T));dim=1-.62*sink;sg=lambda n,a=32.,b=42.8:t.notes(n,a,b) if n!='blue' else [];big=t.swell(T,[CROAK],.42,.55)
    red=G.frog(T,(-.92,0,-.32),.95,.90,0,[CROAK],seed=0.,gaze=(-.14,.62,-.28),cam=c[0],lamp=(-.1,.35,.5),wide=.62,fine=True,bright=.80,head=(-.10*float(t.swell(T,[CROAK-.55],.4,.3)),0,0));top=red['top'];red['lights']=[[*l[:3],*(np.array(l[3:6])*.42)] for l in red['lights']]
    blue=G.frog(T,V(-.72,top[1]+.004,-.30),1.35,.24,4,BLUE4+[TUNE4['blue']],seed=.4,gaze=(-.14,.70,-.28),up=(.05,1,.02),seat=.35,tuck=1.,cam=c[0],lamp=(-.1,.35,.5),fine=True);nz=np.asarray(blue['nose']);g=[red,blue]
    for n,x,z,h,y in BACK4:g.append(G.frog(T,(x,0,z),y,h,t.KIND[n],sg(n)+[TUNE4[n]],seed=t.KIND[n]*.37,gaze=nz,cam=c[0],bright=1.))
    ha=float(ss(CROAK+.02,CROAK+.42,T));he=(V(-.46,.72,-.28)+nz)/2;sm=float(ss(33.5,36.5,T))
    lay=float(ss(SET4+.6,SET4+1.5,T));rl=ROSE4+[0,.14*float(1-soft5(SET4-1.5,SET4,T)),0]
    LN4=lambda t_:dict(pos=ROSE4+[0,.14*float(1-soft5(SET4-1.5,SET4,t_)),0],yaw=1.35,tilt=(0.,0.),size=.5);ac={'child':[p.do('crouch'),p.do('knee'),p.do('lean',.35),p.look(nz+[.0,.0,0]),p.do('smile',.35+.65*max(sm*.6,ha)),p.do('laugh',ha),p.do('wonder',1-sm)],'smallest':[p.do('knees',1.,sit=.8),p.do('rim',float(1-soft5(SET4+.1,SET4+2.3,T)),lantern=LN4),p.do('knee',float(soft5(SET4+1.1,SET4+2.6,T))),p.do('laugh',ha),p.look(mix(rl+[0,.2,0],he,lay)),p.do('smile',lay*.5+.5*ha)],'teen':[p.do('crouch'),p.do('knee'),p.do('laugh',ha),p.look(he),p.do('smile',.3+.7*ha)],'mother':[p.do('kneel'),p.do('laugh',ha),p.look(he),p.do('smile',.5+.5*ha)],'father':[p.do('kneel'),p.do('laugh',ha),p.look(he),p.do('smile',.4+.6*ha)]}
    fo=p.five(T,AT4,ac,key=(.35,.25,.75,.155*dim,.092*dim,.058*dim));fr=dim*(1+.06*math.sin(T*1.3))
    HT=[(FAR4[0],FAR4[0]+1.7),(FAR4[1],FAR4[1]+1.8)];hp,hl,_=HIGH4(T,[dict(i=1,t=HT[0][0]-.35,to=HT[0][1],stay=False,col=(.55,.65,1.),size=1.8),dict(i=2,t=HT[1][0]-.35,to=HT[1][1],stay=False,col=(.8,.6,1.),size=1.8)],c[0]);hp[:,7:10]*=.9*float(ss(FAR4[0]-.4,FAR4[0]+.5,T)*ss(DARK4+3.,DARK4,T))
    q=together(base(cam=c,focus=float(np.interp(T,[32.15,43.5],[2.24,1.74])),K=28.,amp=.0008),far(T,20,3,((-9,9),(.9,5.6),(-24,-5.5)),fire=fr,near=[(-2.0,.95,-2.9,.55,fr),(1.35,1.25,-3.3,.5,fr)]),t.rosy(T,rl,.5,mix(1.,.8,sink)),dict(bodies=fo,parts=hp))
    q=together(q,dict(lights=np.array([[-.30,.95,-.95,*(np.array([1.,.46,.20])*.17*big)]])));R=t.ring(T,SET4,ROSE4[0],ROSE4[2],(1.,.55,.34),.5,speed=.9,width=.018,life=2.6,r0=.13)+t.ring(T,CROAK,-.92,-.32,'red',.5,speed=1.7,width=.030,life=2.6,r0=.42,crests=3)
    for n,x,z,h,y in BACK4:R+=t.ring(T,TUNE4[n],x,z,n,.42,speed=1.,width=.018,life=2.4,r0=.4*h)
    return contact(t.waves(G.into(q,*g),R),T)
# ================================================================ 5  word gets round
SCALE5=1.55;SEAT5=dict(red=(-1.15,-.55,.15),orange=(.25,-1.35,.0),violet=(1.15,-.45,-.20),green=(-.35,.45,.10),teal=(-1.95,-1.35,.35),rose=(1.55,.55,-.45),blue=(.45,.75,-.05));ANSWER=at(5,'answer');ARRIVE=at(6,'answer');DRUM5=[c['t'] for c in t.cues(5,'drum')]
AT5={'smallest':((-1.15,0,1.75),None),'child':((-2.55,0,.55),None),'mother':((2.75,0,.75),None),'teen':((-3.3,0,-1.2),None),'father':((3.2,0,-1.1),None)}
AT5={w:(q,p.to(q,(0,0,-.3))) for w,(q,_) in AT5.items()}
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
t.LENS[5]=[[48.17,(0,2.7,7.6),(0,.1,-2.6),50.],[56.16,(0,7.2,13.4),(0,-1.2,-11.5),50.]]
@act(48.17,56.16)
def word_round(T):
    c=lens(5,T);S=t.sing(48.,56.2);g=[];lift=t.glow(T,.45)
    for n in NAMES:
        x,z,y=SEAT5[n];h=t.SIZE[n]*SCALE5;g.append(G.frog(T,(x,0,z),y,h,t.KIND[n],S[t.CHOIR.index(n)],seed=t.KIND[n]*.37,cam=c[0],lamp=(-1.4,1.8,2.2),gaze=mix(V(x*.4,1.2,5.),V(x+6.,1.9,z+1.4),float(soft5(54.4,55.7,T))),bright=1.1))
    where={n:(x,z) for n,(x,z,y) in SEAT5.items()};R=t.word_rings(T,where,.68,48.,56.1,speed=2.05,width=.060,life=4.4,fade=1.9,grow=.70,r0=.30,crests=1)
    for d in DRUM5:R+=t.ring(T,d,0,-.4,(.62,.54,.86),.26,speed=7.5,width=.34,life=4.5,fade=1.5,grow=.7,r0=1.6)
    R+=far_ring(T,k=1.25);back=float(ss(55.0,55.9,T));hor=V(4,1.2,-40)
    ac={'smallest':[p.do('knees',1.,sit=1.),p.do('knee'),p.look(mix(V(-.4,.4,.4),hor,back)),p.do('smile')],'child':[p.do('crouch'),p.do('knee'),p.look(mix(V(-1.1,.6,-.5),hor,back)),p.do('smile')],'mother':[p.do('kneel'),p.look(mix(V(1.1,.5,-.4),hor,back)),p.do('smile')],'teen':[p.do('crouch'),p.do('knee'),p.look(mix(V(-1.2,.5,-.5),hor,back))],'father':[p.do('crouch'),p.look(mix(V(1.,.5,-.5),hor,back)),p.do('smile',.7)]}
    fo=p.five(T,AT5,ac,key=(-.3,.8,.55,.17,.105,.07),lod=1)
    q=together(base(cam=c,focus=float(np.interp(T,[48.17,56.16],[10.2,19.])),K=8.,expo=6.5,gstar=.75),far(T,64,9,((-46,46),(.9,15),(-95,-9)),near=[(-5.4,1.25,1.8,.8),(5.8,2.1,-.8,.85),(-3.4,2.3,-5.2,.8),(2.2,1.2,-6.4,.7),(4.4,3.4,5.6,.55),(-4.0,4.6,9.0,.5)]),t.rosy(T,(-.62,.0,2.05),.5,1.),dict(bodies=fo,lights=np.array([[0,.9,-.3,*(lift*.38)]])))
    return contact(t.waves(G.into(q,*g,rings=.6),R),T)
# ================================================================ 6  the messenger
RUN=[c['t'] for c in t.cues(6,'run')];OFF=at(6,'off');UPW=at(6,'look');FAR6=at(6,'far');AIR6=((66.2,14.,4.2,-1.),(67.5,22.,6.,-3.));FLY6=dict(on=tuple(RUN),off=OFF,air=AIR6);LR=CR.rings((0,0,0),'takeoff',**FLY6)
HIGH6=threads([(.95,9.,-9.,5.2),(-2.6,9.5,-12.,5.4)])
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
    q=together(base(cam=c,focus=CR.sharp(b,c),K=22.,expo=6.5),far(T,30,4,((-17,26),(2.2,10.5),(-40,-7.5)),near=[(-1.35,.92,-2.3,.45),(1.55,1.65,-3.1,.5),(3.4,.75,-2.6,.45),(5.6,1.7,-3.2,.5),(7.8,.9,-2.8,.5),(-.95,.16,1.75,.26),(2.9,.30,2.1,.28),(5.2,.22,2.3,.28)]),dict(bodies=b,parts=np.concatenate([CR.drops(T,LR),hp]),lights=L))
    return contact(t.waves(q,R),T,steps=[(a,x,z,h*.6) for a,x,z,h in LR])
# ================================================================ 7  it rains light
TONE7=t.tones(None,64.2,66.95);RAIN=[(c['t'],min(TONE7,key=lambda r:abs(r[0]-c['t']))[2]) for c in t.cues(7,'rain')];DOWN7=[c['t'] for c in t.cues(7,'light')];HEM7=at(7,'hem');AT7=(-3.6,0,-3.5)
_g=np.random.default_rng(77);_n=len(RAIN);_far=np.linspace(0,1,_n)**.8;SP7=[(float(mix(_g.uniform(-24,24),AT7[0]+_g.choice([-1,1])*_g.uniform(1.3,4.8),f)),float(mix(-44.,AT7[2]+_g.uniform(-2.6,3.4),f))) for f in _far]
SP7[-1]=(-1.55,.5);SP7[-2]=(-6.2,-1.6);SP7[-3]=(.6,-3.8);TH7=threads([(x,30.,z,29.6) for x,z in SP7],wind=.10,dew=.8,seen=3.)
U7=tuple(float(x) for x in os.environ.get('U7','9,31,-47,57,.92').split(','))
def poke7(w,T,dt):
    for (t0,_),(x,z) in zip(RAIN,SP7):
        if hit(t0,T,dt):w.drop(x,z,.10,.006)
        if hit(t0+.09,T,dt):w.drop(x,z,.07,-.004)
t.LENS[7]=[[64.16,(-2.6,1.25,7.6),(-.4,6.0,-20.),62.],[66.5,(-2.5,1.2,7.2),(-.4,6.0,-20.),62.],[72.17,(-2.1,.95,5.4),(-.2,15.5,-24.),62.]]
@act(64.16,72.17,((-9.5,-9.5,13,1536,.8),poke7,.1))
def rains(T):
    c=lens(7,T);rp,rl,_=TH7(T,(),c[0]);fp,rl=falling(T,[(t0,x,z,n) for (t0,n),(x,z) in zip(RAIN,SP7)],c[0]);rp=np.concatenate([rp,fp]);R=[]
    for i,((t0,n),(x,z)) in enumerate(zip(RAIN,SP7)):dd=float(np.hypot(x-c[0][0],z-c[0][2]));R+=t.ring(T,t0,x,z,tuple(np.array(RGB[n])*.72+.28*np.array([.8,.8,1.])),(.62 if dd>14 else .34),speed=1.1+.030*dd,width=.034+.0030*dd,life=3.6,r0=.06,crests=2,fade=1.3)
    sink=1-float(soft5(66.40,69.2,T));g=G.umbrella(T,(U7[0],U7[1]+16.*sink,U7[2]),U7[3],beats=[70.8],open_=U7[4]+.10*float(ss(68,72,T)),lit=(),light=[a-1. for a in DOWN7],bright=.60*float(ss(66.3,67.6,T)),hem=.50+.85*float(ss(HEM7-.03,HEM7+.10,T))*(.62+.38*math.exp(-max(T-HEM7,0)/.6)),eye=c[0],rain=float(ss(66.6,67.6,T))) if T>66.35 else None
    up=float(ss(67.35,at(7,'look')+.05,T));up2=float(ss(67.0,69.,T));sky=lambda w:mix(V(AT7[0]+2.,1.,-14.),V(0,30.,-30.),float(ss(67.2+.12*w,68.17+.05*w,T)))
    ac={'smallest':[p.do('up',.5*up2),p.look(sky(0)),p.do('point',.9*float(ss(66.9,67.6,T)),side='R')],'child':[p.do('up',.6*up2),p.look(sky(1))],'mother':[p.do('up',.6*up2),p.look(sky(2))],'father':[p.do('up',.6*up2),p.look(sky(3))],'teen':[p.do('pocket',1-up),p.do('up',.7*up2),p.look(sky(2.5))]}
    fo=p.five(T,p.group(AT7,.22),ac,key=(.25,.65,-.70,.10+.05*up2,.085+.05*up2,.13+.07*up2),habits=True)
    q=together(base(cam=c,focus=float(np.interp(T,[64.16,67.,72.],[13.,13.,16.])),K=8.,expo=6.6,amp=.0011),far(T,54,14,((-50,50),(.8,24),(-90,-16)),rise=.14,near=[(1.6,2.1,-1.2,.8),(-7.4,3.0,-6.,.9),(4.9,4.6,-8.,1.),(-1.25,.42,7.6,.34)]),dict(bodies=fo,parts=rp,lights=rl))
    if g is not None:q=G.into(q,g,rings=.12)
    return contact(t.waves(q,R),T)
# ================================================================ 8  the biggest umbrella in the world
FOLD=[c['t'] for c in t.cues(8,'fold')];OPEN8=at(8,'open');LIGHT8=[c['t'] for c in t.cues(8,'light')];PET8=t.petals(8,.72)
@act(72.17,88.19)
def under(T):
    sh=float(np.mean([soft5(a-.62,a+.42,T) for a in FOLD]));op=float(soft5(OPEN8,OPEN8+3.,T));c=lens(8,T,roll=float(np.interp(T,[72.17,88.19],[0,6.])));o_=mix(mix(1.,.075,sh),1.,op);br=mix(mix(1.0,.055,sh),.62,float(ss(OPEN8+.1,OPEN8+3.,T)));last=t.kick(T,[86.15],1.1,.12)
    g=G.umbrella(T,(0,24,-17),20.,beats=[74.5,86.15] if T<76.6 or T>84 else [],open_=o_,lit=PET8,light=[*[a for a in LIGHT8 if a<76.5],*([86.15] if T>85 else [])],bright=br,hem=1.+.5*last,rain=mix(1.,.25,sh*(1-op)),eye=c[0]);lamp=mix(1.,.55,sh*(1-op))
    q=dict(cam=c,focus=24.,K=4.,**base(expo=6.6,amp=.0012,gsky=.50+.10*sh*(1-op)));q=together(q,far(T,84,12,((-46,46),(9,46),(-66,26)),fire=lamp,near=[(-9.0,17.5,-13.,1.,lamp),(9.4,16.,-12.4,1.,lamp),(4.4,9.,-18.6,1.,lamp),(-3.2,7.4,-7.8,.8,lamp),(-11.5,21.,-22.,1.,lamp)]));return G.into(q,g)
# ================================================================ 9  and her other half
V9=t.cues(9,'voice');VO9=(V9[0]['t'],V9[0]['to']);TURN9=[c['t'] for c in t.cues(9,'turn')];BLUE9,ALL9=at(9,'blue'),at(9,'all');AT9=(-.2,0,2.0)
F9=dict(red=(-3.2,5.4),orange=(-2.1,3.4),teal=(-4.6,4.2),green=(2.3,4.6),blue=(1.45,6.6),violet=(3.5,3.6),rose=(4.4,5.8))
@act(88.19,96.18)
def halves(T):
    c=lens(9,T);v=float(ss(VO9[0]-.1,VO9[0]+.3,T)*ss(VO9[1]+1.4,VO9[1],T));g=G.umbrella(T,(0,23.3,-46),25.,beats=[89.5,93.6],lit=[(80.,j,RGB[t.COLOURS[j%7]],.46,True) for j in range(16)],light=[87.6,at(9,'voice',1)-.55,TURN9[-1]-.6],bright=.70*(1-.16*v),eye=c[0]);fr=[]
    for n,(x,z) in F9.items():
        s=[BLUE9] if n=='blue' else [ALL9+.03*(t.KIND[n]%4)];fr.append(G.frog(T,(x,0,z),p.to((0,0,0),(-x*.35,0,1.)) if False else math.pi*0+float(np.clip(-x*.16,-.6,.6)),t.SIZE[n]*1.0,t.KIND[n],s,seed=t.KIND[n]*.37,gaze=mix(V(x*.3,1.,12.),V(x+7.,1.7,z+1.6),float(soft5(TURN9[0]-.35,TURN9[1]-.1,T))),cam=c[0],bright=1.5,lamp=(x*.2,2.2,9.)))
    tn=[float(soft5(TURN9[0]-.25+.28*i,TURN9[0]+.95+.28*i,T)) for i in range(5)];hor=V(9.,1.3,-70.);umb=V(0,24.,-34.);lk=lambda i:mix(umb,hor,tn[i])
    ac={'smallest':[p.do('point',.85*(1-tn[2]),side='R'),p.look(lk(2)),p.do('up',.4*(1-tn[2]))],'child':[p.do('up',.6*(1-tn[0])),p.look(lk(0))],'father':[p.do('up',.6*(1-tn[3])),p.look(lk(3))],'mother':[p.do('up',.7*(1-tn[1])),p.look(lk(1))],'teen':[p.do('up',.8*(1-tn[4])),p.look(lk(4))]}
    fo=p.five(T,p.group(AT9),ac,key=(.15,.55,-.80,.17,.15,.24),habits=True);wh={n:xz for n,xz in F9.items()}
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
    c=lens(10,T);g=G.umbrella(T,(0,26,-46),27.,beats=SWIM,lit=t.petals(10),light=[a-1. for a in LIGHT10],bright=.8,eye=c[0]);rate=1.25;ph=math.pi+2*math.pi*rate*(T-CROSS)
    b=CR.crane(T,FLY10,'fly',phase=ph,size=1.8,detail=0,cam=c,key=(-.35,.25,-.90,.20,.17,.30),bl=14.);e=np.asarray(c[0],float)
    d=float(np.linalg.norm(np.asarray(CR.plan('fly',CR._sw(FLY10,'fly',1.8)).pose(T,ph)['pos'])*1.8-e));f=mix(46.,d,float(ss(97.6,98.5,T)*ss(101.2,100.,T))*.85)
    q=together(base(cam=c,focus=f,K=5.,expo=6.6,amp=.0012),far(T,150,12,((-64,64),(1.5,52),(-118,-8)),rise=.12,near=[(27.,19.,-8.,1.),(18.,26.5,-13.,1.),(30.,30.,-14.,1.),(12.,33.,-15.,1.),(24.,38.5,-16.,1.)]),dict(bodies=b));return G.into(q,g)
