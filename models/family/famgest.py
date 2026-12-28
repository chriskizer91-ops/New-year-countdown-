"""WHAT KNEES, BACKS AND HANDS DO IN THE STORIES.   every gesture is a pose with an amount 0..1, laid over what is there; places are metres in the world, or a function of the second T
     low      kneel (one knee)   knees (both; sit 0..1 back on the heels)   stoop (both knees, bent over the water)   crouch
     back     lean   inhale   blow   laugh                     (these only add: they go with any of the others)
     hands    cup    at=(x,y,z) a small light over both palms;  tip -1 fingers down into water .. 0 level .. 1 fingers up (from below into a lantern);  open_ 0..1
              rim    pos yaw tilt size of a lantern (or lantern=function of T that gives this dict);  angles=(left,right) round the rim, else the two nearest to the body
              pat    at, times=[seconds]: a flat hand that comes down on those seconds;  side
              palm   at, shut 0..1, side: an open hand on which something sits
              touch  at, normal, side: a hand resting on something large
              wave   side            round  whom: an arm round somebody         knee  both hands on the knees
     others   step   (from Stroll: feet that land on given places at given seconds)        pickup  whom, amount 0 stands .. .4 hands under the arms .. 1 held"""
import math,numpy as np
def join(m):
    """model.py lends its tools"""
    globals().update({k:v for k,v in m.items() if not k.startswith('__')});m['POSES'].update({k[2:]:v for k,v in globals().items() if k.startswith('P_')});m['GEST'].update({k[2:]:v for k,v in globals().items() if k.startswith('G_')});m['Stroll']=Stroll;m['share_rim']=share_rim;m['check']=check;[m['POSES'].setdefault(k,lambda w,T,k_:{}) for k in(*m['GEST'],'pickup')]
val=lambda v,T:v(T) if callable(v) else v
# ---------------------------------------------------------------- low
KR=.078                                                                                        # from the middle of a bent knee to the cloth, metres of a man of 1.80
def _down(w,sides,b,wide=.02,zk=-.02,tuck=62.):
    """hips and feet of somebody who kneels: the knee lies on the ground, everything else follows from the length of the bones.  b: how far the hips are behind the knee"""
    d=data()[w];J,sc=d['J'],d['sc'];l1=np.linalg.norm(J['kneL']-J['thiL'])*.997;l2=np.linalg.norm(J['ankL']-J['kneL']);kr=KR*d['k'];hx=J['thiL'][0];off=J['thiL'][1]-J['hip'][1];x_=wide*sc;b=b*sc;yh=kr+math.sqrt(l1*l1-b*b-x_*x_);zh=zk*sc-b;o=dict(hip=(V(0,yh-off,zh)-J['hip'])/sc,low=1.)
    for j,s in(('L',1),('R',-1)):
        b0,A=J['toe'+j],J['ank'+j]
        if j in sides:
            r=R_(V(math.radians(tuck),0,0))@(A-b0);ya=b0[1]+r[1] if tuck<90 else .076*sc;an=V(s*(hx+x_*1.2),ya,zk*sc-math.sqrt(l2*l2-(ya-kr)**2));f=(an-r-b0)/sc;o['f'+j]=V(f[0],f[1],f[2],-s*.04*(tuck>90),math.radians(tuck));o['q'+j]=V(s*(x_+.02*sc)/l1*2.,-.35,1.)
        else:yk=A[1]+l2*.992;z=zh+math.sqrt(max(l1*l1-(yh-yk)**2-.0009,.01))*.985;o['f'+j]=V(s*.030,0,(z-A[2])/sc+.012,s*.10,0.);o['q'+j]=V(s*.16,.6,1.)
    return o
def P_kneel(w,T,k):
    """on one knee (the right one; knee='L' the other)"""
    sd=k.get('knee','R');s=1 if sd=='L' else -1;sw=.004*math.sin(T*.9+BY[w]['ph']);o=_down(w,sd,k.get('back',.05));o['hip']=o['hip']+V(sw,0,0);o.update(rh=rad(8,-s*3,0),rw=rad(8,0,0),rc=rad(6,s*2,0),rn=rad(4,0,0),rd=rad(-6,0,0));_easy(o,w,T);return o
def _easy(o,w,T):
    """hands that have nothing to do lie on the thighs, one a little further than the other"""
    a=math.sin(BY[w]['ph']*3)*.04;both(o,p=V(1.,-.2,-.7),h=V(-.25,-.55,.80),b=V(.30,.80,.45),w=.85,k=V(.16,.18,.22,.26,.15,0.));o['dL']=V(.02,-.70+a,.44);o['dR']=V(-.02,-.70-a,.40);return o
def P_knees(w,T,k):
    """on both knees.  sit: 0 upright .. 1 back on the heels"""
    s=k.get('sit',.35);o=_down(w,'LR',mix(.03,.365,s),wide=.035,tuck=158.);sw=.004*math.sin(T*.8+BY[w]['ph']);o['hip']=o['hip']+V(sw,0,0);o.update(rh=rad(4+8*s,0,0),rw=rad(5,0,0),rc=rad(4,0,0),rn=rad(4,0,0),rd=rad(-6,0,0));_easy(o,w,T);return o
def P_stoop(w,T,k):
    """on both knees, bent low over something on the water.  deep 0..1"""
    q=k.get('deep',1.);o=P_knees(w,T,dict(sit=mix(.35,.12,q)));o.update(rh=rad(12+36*q,0,0),rw=rad(6+18*q,0,0),rc=rad(4+9*q,0,0),rn=rad(-14*q,0,0),rd=rad(-6-20*q,0,0));both(o,d=V(-.10,-.62,.46),p=V(1.,-.1,-.6));return o
def P_lantern(w,T,k):
    """kneeling, both hands at the rim of a paper lantern half a metre high.  lantern() says where it hangs"""
    o=P_kneel(w,T,k);o.update(rh=rad(4,0,1),rw=rad(5,0,0),rc=rad(3,0,0),rn=rad(4,0,0),rd=rad(1+1.0*math.sin(T*.5),2*math.sin(T*.37),0),gz=rad(-6,0),sm=.55,br=.5);return o
def P_crouch(w,T,k):
    """low, both feet on the ground, the hands on the knees"""
    sw=.004*math.sin(T*.8+BY[w]['ph']);o=dict(hip=V(sw,-.515,-.150),rh=rad(24,0,0),rw=rad(15,0,0),rc=rad(8,0,0),rn=rad(-6,0,0),rd=rad(-16,0,0),low=1.);both(o,f=V(.045,0,.045,rad(15)[0],rad(15)[0]),q=V(.38,.5,1.),d=V(-.02,-.50,.62),p=V(1.,-.35,-.1),h=V(-.45,-.45,.75),b=V(.35,.9,.3),w=.8,k=V(.3,.35,.4,.45,.3,0.));o['fR'][4]=rad(26)[0];o['fR'][2]-=.05;return o
def P_bend(w,T,k):
    """bent forward, hands on the knees"""
    sw=.004*math.sin(T*.8+BY[w]['ph']);o=dict(hip=V(sw,-.070,-.150),rh=rad(30,0,0),rw=rad(13,0,0),rc=rad(6,0,0),rn=rad(-10,0,0),rd=rad(-16,0,0),stand=1.);both(o,f=V(.03,0,.0,rad(8)[0],0),q=V(.16,.2,1.),d=V(-.03,-.93,.28),p=V(1.,.1,-.5),h=V(-.25,-.85,.40),b=V(.35,.45,1.),w=.9,k=V(.35,.35,.4,.45,.3,.5));return o
# ---------------------------------------------------------------- backs.  a key with + only adds
def P_lean(w,T,k):
    """forward, to see better.  deg, side (degrees to the left)"""
    q=k.get('deg',18.);s=k.get('side',0.);return {'+rh':rad(q*.5,0,s*.4),'+rw':rad(q*.3,0,s*.3),'+rc':rad(q*.2,0,s*.3),'+rn':rad(-q*.15,0,0),'+rd':rad(-q*.25,0,-s*.5),'+hip':V(-s*.0008,0,-q*.0022)}
def P_inhale(w,T,k):
    """breath drawn in: the shoulders rise, the chest opens, the head goes back a little"""
    return {'+rh':rad(-2,0,0),'+rw':rad(-3,0,0),'+rc':rad(-7,0,0),'+rn':rad(-3,0,0),'+rd':rad(-3,0,0),'+cL':rad(0,6,11),'+cR':rad(0,-6,-11)}
def P_blow(w,T,k):
    """and out: leaning in, the shoulders come forward"""
    return {'+rh':rad(3,0,0),'+rw':rad(3,0,0),'+rc':rad(5,0,0),'+rn':rad(8,0,0),'+rd':rad(-8,0,0),'+cL':rad(0,-9,-3),'+cR':rad(0,9,3)}
def P_laugh(w,T,k):
    """shoulders that shake, softly"""
    ph=BY[w]['ph'];q=.5+.5*math.sin(T*TAU*2.7+ph);r=.5+.5*math.sin(T*TAU*2.7+ph-.9);return {'+cL':rad(0,0,2+3.5*q),'+cR':rad(0,0,-2-3.5*q),'+rc':rad(-2+1.6*r,0,1.2*math.sin(T*1.7+ph)),'+rn':rad(1.5*r,0,0),'+rd':rad(-4+1.2*q,0,3*math.sin(T*1.3+ph))}
def P_cheer(w,T,k):
    """arms up, elbows bent, everybody in their own way.  side: 'L', 'R' or both.  narrow 0..1: close to the body, for those who stand shoulder to shoulder"""
    q=BY[w];ph,sp=q['ph'],q['sp'];na=k.get('narrow',0.);o={'out':mix(.62,.12,na),'sm':1.,'br':.9,'+rc':rad(-6,3*math.sin(T*1.9*sp+ph),2*math.sin(T*1.4*sp+ph*2)),'+rw':rad(-3,0,2.5*math.sin(T*2.1*sp+ph)),'+rd':rad(-3,0,5*math.sin(ph*4)+2*math.sin(T*1.7*sp+ph)),'+rn':rad(-3,0,3*math.sin(ph*4))};sd=k.get('side','LR');o['pow']={}
    for j,s in(('L',1),('R',-1)):
        if j in sd:
            u=.5+.5*math.sin(ph*7+s*1.9);wv=math.sin(T*3.1*sp+ph+s*(1+u));lift=mix(.66,.86,u)+.05*math.sin(T*2.3*sp+ph*2+s);d=V(s*(mix(.42,.30,u)*(1-.45*na)+.07*wv*(1-.5*na)),lift,.16+.07*math.sin(T*2.6*sp+ph+s))
            o.update({'d'+j:d,'p'+j:V(s*mix(1.,.55,na),-.55,mix(.10,.55,na)),'h'+j:V(s*(.14+.16*wv),1.,.10+.08*math.sin(T*2.6*sp+s)),'b'+j:V(s*.55,.10,-1.),'w'+j:.9,'k'+j:V(.10,.08,.10,.14,.05,.6)+V(1,1,1,1,0,0)*(.06+.06*wv),'c'+j:rad(-4,s*4,s*mix(17,26,u))});o['pow'][j]=1.+.8*u
    a=k.get('hop',0.)*q['jump'];u=T*2.7*sp+ph;y=.5-.5*math.cos(u*2);o['hop']=a*.085*y**1.6;o['hip']=V(.012*math.sin(T*1.6*sp+ph),-.012-.034*a*(1-y)**2,0);o['stand']=1.;return o
# ---------------------------------------------------------------- hands.  each says where a palm lies; the arm finds its own way there
def lay_palm(b,j,P_,hd,bk,a,curl,depth=.024,along=.074,elbow=None,help=True):
    """the middle of the palm on a place in the world.  hd where the fingers point, bk where the back of the hand looks"""
    s=1 if j=='L' else -1;hs=b.d['hs'];hd=nrm(hd);bk=np.asarray(bk,float);bk=nrm(bk-hd*(bk@hd));P_=np.asarray(P_,float)-hd*along*hs+bk*depth*hs;b.give(j,P_,a,hd,bk);b.need=getattr(b,'need',[])+[(j,P_,a)]*help;b.o['k'+j]=mix(b.o['k'+j],np.asarray(curl,float),a);b.o['p'+j]=mix(np.asarray(b.o['p'+j],float),V(s*.6,-1.,-.5) if elbow is None else np.asarray(elbow,float)*V(s,1,1),a)
def _side(b,k,P_):
    if 'side' in k:return k['side']
    return 'L' if b.own(P_)[0]>0 else 'R'
def G_cup(Bd,w,a,k,T):
    """both hands a bowl under a small light"""
    b=Bd[w];P_=val(k['at'],T) if 'at' in k else b.world(b.p['eyes']+V(.01,-.150,.29)*V(1,b.sc,b.sc));P_=np.asarray(P_,float);hs=b.d['hs'];tip=float(val(k.get('tip',0.),T));op=float(val(k.get('open_',0.),T));r=k.get('r',.030)
    P_=P_+V(0,.0025*math.sin(T*1.25+.6),0)*a;b.cupped=P_
    for j,s in(('L',1),('R',-1)):
        e=.004*s;hd=b.Y@V(-s*mix(.34,.12,abs(tip))+s*.25*op,.16+1.1*tip+(.05 if s>0 else 0),1.-.45*abs(tip));side=b.Y@V(s,0,0);n=nrm(b.Y@V(-s*mix(.62,.25,op),1.,-.10-.55*tip));q=P_+side*mix(.034,.070,op)*hs-n*(r+.004)*1.-V(0,e,0)+b.Y@V(0,0,-.004*s);c=mix(.36,.10,op);lay_palm(b,j,q,hd,-n,a,V(c,c+.02,c+.04,c+.05,.12+.15*(1-op),0.),depth=.020,along=.088)
def rim_at(L,an):
    """a place on the rim of a lantern, its way out and its way up.  L: pos yaw tilt size as for kit.lantern_rows; an: angle in the world, 0 along x, a quarter turn towards the viewer"""
    sz=float(L['size']);ax,az=L.get('tilt',(0.,0.));up=nrm(V(math.sin(ax),math.cos(ax)*math.cos(az),math.sin(az)));o=V(math.cos(an),0,math.sin(an));o=nrm(o-up*(o@up));p=np.asarray(L['pos'],float)+o*.262*sz;return p,nrm(o-up*.25),nrm(up+o*.25)
def G_rim(Bd,w,a,k,T):
    """both hands at the rim of a lantern that moves by itself"""
    b=Bd[w];L=val(k.get('lantern',k),T);P_=np.asarray(L['pos'],float);c=b.world(V(0,0,0))-P_;m=math.atan2(c[2],c[0]);an=k.get('angles');hs=b.d['hs'];g=k.get('grip',.012)
    if an is None:
        q=min(1.15,.62+.30/max(float(L['size']),.2)*.5);l=b.Y@V(1,0,0);s=1 if (math.cos(m+.5)-math.cos(m-.5))*l[0]+(math.sin(m+.5)-math.sin(m-.5))*l[2]>0 else -1;an=(m+s*(q+.07),m-s*(q-.05))
    b.paper=(L,a)
    for j,x in zip('LR',an):
        if x is None or j not in k.get('side','LR'):continue
        p,n,u=rim_at(L,x);t=np.cross(u,n);t=t*math.tanh(6*(t@nrm(-c)));hd=nrm(u*.80+t*.62);lay_palm(b,j,p+u*g*hs,hd,n,a,V(.20,.22,.24,.26,.45,0.),depth=.020,along=.070,elbow=V(.55,-1.,-.35))
def check(bodies):
    """does it work out?  bodies: what fam.bodies_at gave.  -> lines of text: hands that do not get to their place, heads that are in the paper of the lantern they hold.  nothing: all is well"""
    o=[]
    for w,b in bodies.items():
        for j,P_,a in getattr(b,'need',None) or []:
            d=np.linalg.norm(b.p['wri'+j]-b.own(P_))
            if a>.99 and d>.01:o.append(f'{w}: hand {j} is {d*100:.1f} cm from its place: go nearer')
        if b.paper is not None and b.paper[1]>.99:
            d=b.inpaper()
            if d>.03:o.append(f'{w}: the head is {d*100:.0f} cm in the paper: stand further away, sit back (knees, sit=.9) or hold it higher')
    return o
def share_rim(where,L,gap=.108):
    """so that many find room on one rim.  where: {who: place}; -> {who: (left, right)}"""
    P_=np.asarray(L['pos'],float);r=.262*float(L['size']);w_=[];x=[]
    for w,p in where.items():
        p=np.asarray(p[0] if isinstance(p,tuple) and np.ndim(p[0]) else p,float);m=math.atan2(p[2]-P_[2],p[0]-P_[0]);q=.42
        for j,s in(('L',-1),('R',1)):w_.append((w,j));x.append(m-s*q)                              # seen from above, facing the lantern: the left hand lies further round
    x=np.array(x);n=len(x);sc=np.array([data()[w]['hs'] for w,_ in w_]);
    for _ in range(400):
        o=np.argsort(np.mod(x,TAU));y=np.mod(x[o],TAU);d=np.diff(np.r_[y,y[0]+TAU]);need=gap*(sc[o]+np.roll(sc[o],-1))/2/r;need=need*min(1,TAU*.98/need.sum());m=np.maximum(need-d,0)*.5;x[o]-=m*.5;x[np.roll(o,-1)]+=m*.5
    out={}
    for (w,j),v in zip(w_,x):out.setdefault(w,{})[j]=v
    return {w:(v['L'],v['R']) for w,v in out.items()}
def _knock(u,down=.20,up=.22):
    """0 high .. 1 on the water, there at u=0: lifts a little first, falls, and is soft on the last centimetre"""
    if u<=0:v=min(max(1+u/down,0),1);return v*v*(2.4-1.4*v)-.16*math.sin(math.pi*min(max((u+.62)/.46,0),1))**2
    v=min(u/up,1);return 1-v*v*(3-2*v)
def G_pat(Bd,w,a,k,T):
    """a flat hand that pats the water (or anything flat) on given seconds"""
    b=Bd[w];P_=np.asarray(val(k['at'],T),float);j=_side(b,k,P_);h=k.get('high',.095)*b.d['hs'];q=1-math.prod(1-_knock(T-t) for t in k['times']);s=1 if j=='L' else -1;y=h*(1-q)*(1+.05*math.sin(T*1.7));hd=b.Y@V(-s*.12,-.10-.35*(1-q),1.);lay_palm(b,j,P_+V(0,y,0),hd,V(0,1,0)+b.Y@V(s*.05,0,.35*(1-q)),a,V(.04,.03,.04,.06,.02,.3)+V(.10,.10,.10,.10,.1,0)*(1-q),depth=.016)
    b.still={j:.8*y}                                              # the arm pats, not the back: that leans almost as if the hand stayed down
def G_palm(Bd,w,a,k,T):
    """an open hand on which something small sits.  shut: 0 open .. 1 closed gently round it"""
    b=Bd[w];P_=np.asarray(val(k['at'],T),float);j=_side(b,k,P_);s=1 if j=='L' else -1;q=float(val(k.get('shut',0.),T));lay_palm(b,j,P_+V(0,.002*math.sin(T*1.3)-.006*q,0),b.Y@V(-s*.50,.10,1.),b.Y@V(s*.10,-1.,.10),a,mix(V(.10,.09,.10,.13,.02,.4),V(.80,.84,.86,.88,.95,-.2),q),depth=.018,along=.080,elbow=V(.5,-1.,-.55))
def G_touch(Bd,w,a,k,T):
    """a hand that rests on something large.  normal: which way that looks"""
    b=Bd[w];P_=np.asarray(val(k['at'],T),float);j=_side(b,k,P_);s=1 if j=='L' else -1;n=nrm(val(k.get('normal',(0,1,0)),T));f=b.Y@V(-s*.15,.55,.8);lay_palm(b,j,P_,f,n,a,V(.10,.10,.12,.15,.05,.4),depth=.026)
def G_wave(Bd,w,a,k,T):
    """goodbye.  the forearm goes to and fro, the hand a little after it"""
    b=Bd[w];q=BY[w];j=k.get('side','R');s=1 if j=='L' else -1;v=T*k.get('speed',5.6)*q['sp']**.5+q['ph'];x=math.sin(v);y=math.sin(v-.6);hi=k.get('high',1.);S=b.p['arm'+j];l=.302*b.d['h'];P_=b.world(S+V(s*(.52+.17*x),.52*hi+.04*x*x,.34)*l);b.give(j,P_,a,b.Y@V(s*(.10+.34*y),1.,.18),b.Y@V(s*.12,.18,-1.));b.o['k'+j]=mix(b.o['k'+j],V(.06,.05,.08,.12,.05,.7)+.05*y,a);b.o['p'+j]=mix(np.asarray(b.o['p'+j],float),V(s*.8,-1.,-.2),a)
def G_knee(Bd,w,a,k,T):
    """the hands lie on the knees, wherever those are"""
    b=Bd[w]
    for j,s in(('L',1),('R',-1)):
        if j not in k.get('side','LR'):continue
        def f(j=j,s=s):
            n=nrm(b.p['kne'+j]-b.p['thi'+j]);sh=nrm(b.p['ank'+j]-b.p['kne'+j]);o=nrm(n*.5-sh*1.);bk=nrm(o+V(s*.25,0,0));hd=nrm(n*1.+V(-s*.22,-.25,0));p=b.p['kne'+j]+o*.075*b.sc-n*.055*b.sc;hs=b.d['hs'];return b.world(p-hd*.074*hs+bk*.026*hs),b.Y@hd,b.Y@bk
        b.give(j,f,a,None,None);b.o['k'+j]=mix(b.o['k'+j],V(.42,.42,.44,.48,.35,.2),a);b.o['p'+j]=mix(np.asarray(b.o['p'+j],float),V(s*1.,-.1,-.5),a)
def G_round(Bd,w,a,k,T):
    """an arm round somebody's shoulders, the hand on the far one"""
    b=Bd[w];c=Bd.get(k['whom'])
    if c is None:return
    d=b.own(c.at);j='L' if d[0]>0 else 'R';s=1 if j=='L' else -1;P_=[c.world(c.p['arm'+q]) for q in 'LR'];far=max(P_,key=lambda p:np.linalg.norm((p-b.at)*[1,0,1]));near_=min(P_,key=lambda p:np.linalg.norm((p-b.at)*[1,0,1]));x=nrm((far-near_)*[1,0,1]);back=-b.Y@V(0,0,1.);back=nrm(back-x*(back@x));p=far+V(0,-.015,0)*b.sc+x*.055*c.sc+back*.030*b.sc;lay_palm(b,j,p,x*.55-back*.75+V(0,-.45,0),x*.85+V(0,.45,0)+back*.35,a,V(.35,.36,.38,.42,.25,.1),elbow=V(.4,-.6,-1.),help=False);b.o['c'+j]=np.asarray(b.o['c'+j],float)+rad(0,-s*8,s*8)*a
# ---------------------------------------------------------------- walking where one is told to
class Stroll:
    """feet that land on given places at given seconds.   falls: [(second, x, z), ...], left and right in turn (first='L').   the two feet stand together before the first and after the last
         s=fam.Stroll('smallest',falls);  at={'smallest':s.at}, acts={'smallest':[('step',1.,s)]}"""
    def __init__(s,who,falls,first='L',yaw=None,yaw_end=None,start=None,lag=.30):
        from scipy.interpolate import CubicSpline,PchipInterpolator
        s.who=who;F=[tuple(map(float,q[:3])) for q in falls];n=len(F);t=np.array([q[0] for q in F]);P_=np.array([[q[1],q[2]] for q in F]);sc=data()[who]['sc'];st=float(np.median(np.diff(t))) if n>1 else .6;s.st=st;gap=2*data()[who]['J']['ankL'][0];v=np.gradient(P_,axis=0) if n>1 else np.array([[0,-1.]]);v=v/(np.linalg.norm(v,axis=1,keepdims=True)+1e-9)
        for _ in range(2):v=np.array([v[max(i-1,0):i+2].sum(0) for i in range(n)]);v/=np.linalg.norm(v,axis=1,keepdims=True)
        s.sd=[first if i%2==0 else 'LR'[first=='L'] for i in range(n)];left=np.array([1 if q=='L' else -1 for q in s.sd]);side=np.stack([v[:,1],-v[:,0]],1)                               # to the walker's left:  ahead (x,z) -> (z,-x)
        mid=P_-side*(left*gap/2)[:,None];p0=mid[0]-v[0]*np.linalg.norm(mid[1]-mid[0] if n>1 else [.3,0]) if start is None else np.array(start,float);yw=np.unwrap(np.arctan2(v[:,0],-v[:,1]))                                          # yaw 0 looks along -z
        y0=yw[0] if yaw is None else yaw;y1=yw[-1] if yaw_end is None else yaw_end;y0+=TAU*round((yw[0]-y0)/TAU);y1+=TAU*round((yw[-1]-y1)/TAU);s.t=t;s.last=t[-1]+st*.9;s.t0=t[0]-st*.95
        tb=np.r_[s.t0,t[:-1]+.10*st,t[-1]-.02*st,s.last+.1*st];B=np.vstack([p0,mid[0]*.5+p0*.5,(mid[1:]+mid[:-1])/2 if n>1 else np.zeros((0,2)),mid[-1]]) if n>1 else np.vstack([p0,(p0+mid[0])/2,mid[0]]);tb=tb if n>1 else np.r_[s.t0,t[0],s.last];s._p=CubicSpline(tb,B,bc_type='clamped');s.tb=tb;s._y=PchipInterpolator(np.r_[s.t0,t,s.last],np.r_[y0,yw,y1])
        # each foot: rows  lifted, landed, place, turn
        s.ft={}
        for j,sg in(('L',1),('R',-1)):
            f0=p0+V(math.cos(y0),math.sin(y0))[:2]*(-sg*gap/2);R=[(-1e9,-1e9,f0,y0)];i=[q for q in range(n) if s.sd[q]==j]
            for q in i:R.append((max(t[q]-.62*2*st*.62,(t[q-1] if q else s.t0)+.10*st),t[q],P_[q],yw[q]))
            if n and s.sd[-1]!=j:R.append((t[-1]+.12*st,s.last,mid[-1]+V(math.cos(y1),math.sin(y1))[:2]*(-sg*gap/2),y1))
            s.ft[j]=R
    def at(s,T):T=float(np.clip(T,s.tb[0],s.tb[-1]));p=s._p(T);return V(p[0],0,p[1]),float(s._y(T))
    def foot(s,j,T):
        """place of the middle of the boot, height, turn, heel up (radians)"""
        R=s.ft[j];i=max(q for q in range(len(R)) if R[q][0]<=T);l,d,P_,yw=R[i];nx=R[i+1] if i+1<len(R) else None
        if T<d:
            v=(T-l)/(d-l);q=v*v*(3-2*v);q=.35*v+.65*q if False else q;A=R[i-1];p=A[2]+(P_-A[2])*q;D=np.linalg.norm(P_-A[2]);far=min(D/.45,1.);return p,.055*far*math.sin(math.pi*v)**1.3+.012*math.sin(math.pi*v),mix(A[3],yw,q),mix(.80*far,-.24*far,float(ss(.0,.75,v)))
        pt=-.24*min(1,np.linalg.norm(P_-R[i-1][2])/.45)*(1-float(ss(0,.16,T-d))) if i else 0.
        if nx is not None:D=min(np.linalg.norm(nx[2]-P_)/.45,1.);pt+=.80*D*float(ss(-.55*s.st,0,T-nx[0]))**1.5
        return P_,0.,yw,pt
def P_step(w,T,k):
    s=k if isinstance(k,Stroll) else k['on'];d=data()[w];J,sc=d['J'],d['sc'];at,yaw=s.at(T);B=Body.__new__(Body);c,q=math.cos(yaw),math.sin(yaw);Y=np.array([[c,0,-q],[0,1,0],[q,0,c]])@np.diag([-1.,1,-1]);o={};ys=[];e=1e-3;v=np.linalg.norm(s.at(T+e)[0]-s.at(T-e)[0])/(2*e);go=float(np.clip(v/(.55*sc),0,1.2));zs={}
    for j,sg in(('L',1),('R',-1)):
        p,h,yf,pt=s.foot(j,T);r=Y.T@(V(p[0],0,p[1])-at);b0=J['toe'+j];ah=V(math.sin(yaw-yf),0,math.cos(yaw-yf));ball=r+ah*.055*sc;h=h+max(-pt,0)*.145;f=(ball-V(b0[0],0,b0[2]))/sc;o['f'+j]=V(f[0],h,f[2],(yaw-yf)+sg*.07,pt);o['q'+j]=V(sg*.06,0,1.);zs[j]=r[2]/sc
    df=zs['L']-zs['R'];near=float(np.clip(abs(df)/.5,0,1));sw=float(np.clip(df/.45,-1.2,1.2));lift=(o['fL'][1]-o['fR'][1]);sup=math.tanh(lift*28)*-1        # the weight goes over the foot that stands
    for j,sg in(('L',1),('R',-1)):a=-sw*sg;o['d'+j]=V(sg*(.19+.09*(w in('child','smallest'))),-.945,.06+.24*a);o['w'+j]=.1;o['p'+j]=V(sg*.35,0,-1.);o['k'+j]=V(.22,.26,.30,.36,.22,.1)
    o.update(hip=V(.020*sup*go,-.016-.034*near*near,0),rh=rad(2.5*go,-7*sw,-2.4*sup*go),rw=rad(2,4*sw,2.4*sup*go),rc=rad(1,7*sw,0),rn=rad(3,-2*sw,0),rd=rad(-4,-1*sw,0),stand=1.);return o
# ---------------------------------------------------------------- one lifts the other
def P_held(w,T,k):
    """on somebody's arm: knees up on both sides, arms round the neck"""
    o=dict(rh=rad(3,0,0),rw=rad(6,0,2),rc=rad(5,0,0),rn=rad(-3,0,0),rd=rad(-4,0,0));both(o,q=V(.75,.6,1.),k=V(.35,.36,.4,.42,.25,0.));return o
def lifted(c,b,p,T):
    """c takes b up.  p: 0 b stands before c .. .35 hands under the arms .. 1 held at the chest.  sets b on c's arm and gives both their hands"""
    a=float(ss(.0,.35,p));u=float(ss(.35,1.,p));sc,bs=c.sc,b.sc;G=mix(np.eye(3),c.G['chest'],.6);U,_,Vt=np.linalg.svd(G);G=U@Vt
    hip0=c.own(b.world(b.p['hip']));tw=-1.60;R0=c.Y.T@b.Y;R1=G@R_(V(0,math.pi-tw,0))@R_(V(.05,0,0));end=c.p['chest']+c.G['chest']@(V(.160,-.105,.205)*sc);q=u;m=mix(hip0,end,q)+V(0,.0,.10*sc)*math.sin(math.pi*q);R=half(R0,R1,u)
    sway=V(.004*math.sin(T*.9),.003*math.sin(T*1.5),0)*u;A={};O=c.Y.T@b.Y
    for j,s in(('L',1),('R',-1)):
        hang=m+R@(V(s*mix(.150,.075,u),-.330,mix(.150,.185,u))*bs+V(0,.012*math.sin(T*1.9+s),0));fs,fr_=b.foot(j);fs=c.own(b.world(fs));v=float(ss(.0,.45,u));A[j]=(mix(fs,mix(fs+(m-hip0),hang,float(ss(.05,.8,u))),v),half(O@fr_,R@R_(V(.40,0,0)),float(ss(0,.8,u))))
    W=R@R0.T@O                                                                                 # what the arms do by themselves turns with the body
    for j in 'LR':
        for q in 'dphb':b.o[q+j]=W@np.asarray(b.o[q+j],float)
    b.at=c.at;b.yaw=c.yaw;b.Y=c.Y;b.root=(m+sway,R);b.ridefeet=A;b.trunk(b.root)
    if b.sees is not None:b.o0=dict(b.o);b.look(*b.sees)
    for j,s in(('L',1),('R',-1)):                                                              # small arms: up to the shoulders, then round the neck
        near_='R' if j=='L' else 'L';s2=-s;t=c.p['neck']+c.G['chest']@(V(s2*.115,-.005,-.050 if u>.5 else -.050)*sc);t=mix(c.p['arm'+near_]+V(0,.045*sc,.05*sc),t if j=='R' else c.p['neck']+c.G['chest']@(V(.015,-.120,.150)*sc),u);b.give(j,c.world(t-c.G['chest']@V(0,0,.0)),a,c.Y@(c.G['chest']@V(-s2*.45,-.10,-1.)),c.Y@(c.G['chest']@V(s2*.5,.9,.1)));b.o['p'+j]=mix(np.asarray(b.o['p'+j],float),R@V(s*1.,-.6,-.1),a)
    b.limbs();top=b.p['chest'];side=lambda s:top+b.G['chest']@(V(s*.120,-.020,.0)*bs)
    for j,s in(('L',1),('R',-1)):                                                              # large hands: under the arms, then one under the seat and one on the back
        under=side(-s)+b.G['chest']@V(-s*.022,0,0)*bs;hd1=G@V(-s*.10,.25,1.);bk1=G@V(s*1.,-.25,-.1)
        if j=='L':e=b.p['hip']+b.G['hip']@(V(.02,-.150,-.075)*bs);hd2=G@V(-1.,.12,.25);bk2=G@V(.10,-1.,.25)
        else:e=mix(b.p['thiL'],b.p['kneL'],.62)+b.G['hip']@(V(.090,.030,.0)*bs);hd2=G@V(1.,-.18,.10);bk2=G@V(.05,.40,1.)
        if j=='L':                                                                             # round her, not through her
            o_=b.p['waist'];v0,v1=under-o_,e-o_;P_=o_+arc(nrm(v0),nrm(v1),nrm(b.G['chest']@V(-.8,-.2,-.8)),u)*(mix(np.linalg.norm(v0),np.linalg.norm(v1),u)+.014*bs+.040*bs*math.sin(math.pi*u))
        else:P_=mix(under,e,u)+b.G['chest']@V(1.,0,.35)*(.014+.055*math.sin(math.pi*u))*bs         # down her side, to her knees
        hd=nrm(mix(nrm(hd1),nrm(hd2),u));bk=nrm(mix(nrm(bk1),nrm(bk2),u));lay_palm(c,j,c.world(P_),c.Y@hd,c.Y@bk,a,V(.30,.32,.34,.38,.30,.1),elbow=V(.8,-1.,-.2 if j=='R' else -.5),help=False)
def lifting(w,T,p):
    """the pose of the one who lifts: down with bent knees, and up with the legs"""
    d=float(ss(0,.38,p))*(1-float(ss(.36,.92,p)));return dict(hip=V(-.035*d,-.430*d,-.225*d),rh=rad(20*d-4*(1-d)*float(ss(.4,1,p)),0,2*d),rw=rad(9*d,0,0),rc=rad(6*d-3*float(ss(.4,1,p)),0,0),rn=rad(-2*d,-7*d-6*float(ss(.6,1,p)),3*d+4*float(ss(.6,1,p))),rd=rad(-8*d,-9*d,5*d+3*float(ss(.6,1,p))),fL=V(.10,0,.09,rad(20)[0],0),fR=V(-.08,0,-.13,rad(-20)[0],rad(26)[0]*d),qL=V(.62,.3,1.),qR=V(-.62,.2,1.),stand=1.)
