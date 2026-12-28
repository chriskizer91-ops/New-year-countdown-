"""PART 1, everything about the five people: where they stand, how they step, what their hands and faces do.   show.py asks for a shot and a second and gets the bodies for the painter and the poses by name.
   One gesture, one place.  Whatever models/family can do by itself is asked for by its name there (NOTES.md): knees stoop kneel crouch lean inhale blow laugh cup rim round wave cheer ride carry, and step for footfalls (fam.Stroll).
   What it cannot do is written here, once:   Tread  boots that come down from the sill of the truck, one after the other, or one that is pulled back      tray  a flat stack on two hands      crown  a hand that pulls a folded lantern open
                                              open_hands  hands that stay up after the lantern has left them      face_up  a head that looks down but lets us see its face      add alive  small corrections, weight and breath
   everything is a function of the second T; nothing remembers the picture before"""
from star import *
import star
fam=star._other('family');car=star._other('truck');TRUCK=((-12.5,-19.5),.55)
hat=lambda v:np.asarray(v,float)/np.linalg.norm(v)
yaw_=lambda p,q=(4.,0,-17.):math.atan2(q[0]-p[0],-(q[2]-p[2]))
to=lambda T,a,b:float(smooth((T-a)/(b-a)))
def bell(T,t,up=.3,down=.5):return float(swell(T,t,up,down))
# ================================================================ small corrections of a body: degrees, added to what the pose says
def add(b,hip=None,**k):
    """add(b,rw=(4,0,0),rn=...)  bends, turns and tips hip rh, waist rw, chest rc, neck rn, head rd; hip: metres of a tall man"""
    for n,v in k.items():b.o[n]=np.asarray(b.o[n],float)+np.radians(np.asarray(v,float))
    if hip is not None:b.o['hip']=np.asarray(b.o['hip'],float)+np.asarray(hip,float)
    if hasattr(b,'o0'):
        for n,v in k.items():b.o0[n]=np.asarray(b.o0[n],float)+np.radians(np.asarray(v,float))
    b.trunk(b.root)
def alive(b,T,k=1.):
    """nobody is ever quite still: a slow shift of the weight, a breath that lifts the shoulders, a head that corrects itself"""
    p=fam.BY[b.w]['ph'];s=1.25 if b.w in('child','smallest') else 1.;q=math.sin(T*.62*s+p*3);r=math.sin(T*.41*s+p*1.7);add(b,hip=(.016*k*r,0,.010*k*q),rw=(1.6*k*q,2.4*k*r,-1.5*k*r),rc=(1.0*k*math.sin(T*1.55+p),1.5*k*q,.8*k*r),rn=(1.1*k*math.sin(T*.77*s+p),2.2*k*math.sin(T*.35*s+p*2),1.2*k*q),rd=(.8*k*r,2.0*k*math.sin(T*.53*s+p),1.8*k*math.sin(T*.44*s+p*4)))
def face_up(b,most=24.,keep=.22,far=58.,eye=-.36):
    """a face that only looks down shows us a hat.  the head does not bend further than about `most` degrees, the eyes do the rest"""
    if b.root is not None:return
    b.trunk();f=b.G['head']@V(0,0,1.);d=math.degrees(math.asin(np.clip(-f[1],-1,1)))-most
    if d<=0:return
    d=min(d*(1-keep),far);b.o['rn']=np.asarray(b.o['rn'],float)-V(math.radians(d*.42),0,0);b.o['rd']=np.asarray(b.o['rd'],float)-V(math.radians(d*.58),0,0);g=np.array(b.o['gz'],float);g[0]=max(g[0]-math.radians(d*.55),eye);b.o['gz']=g;b.trunk()
# ================================================================ hands
def flat_hand(b,j,p,a,front=(0,.1,1.),back=(0,.9,-.3),curl=.12,elbow=None):
    """the palm of hand j on the place p of the world; front (where the fingers point) and back of the hand in the body's own space, both given for the left hand"""
    if a<=0:return
    s=np.array([1. if j=='L' else -1.,1,1]);c=curl;hs=b.d['hs'];f=hat(np.asarray(front,float)*s);k=np.asarray(back,float)*s;k=hat(k-f*(k@f));b.give(j,np.asarray(p,float)-b.Y@f*.074*hs+b.Y@k*.022*hs,a,b.Y@f,b.Y@k);b.o['k'+j]=mix(np.asarray(b.o['k'+j],float),V(c,c+.02,c+.04,c+.06,c*.8,.1),a);b.o['p'+j]=mix(np.asarray(b.o['p'+j],float),np.asarray((.6,-1.,-.5) if elbow is None else elbow,float)*s,a)
def tray(b,at,r,a):
    """both hands flat under something flat: at the middle of its underside, r how far from the middle"""
    for j,s in(('L',1),('R',-1)):flat_hand(b,j,np.asarray(at,float)+b.Y@V(s*r,-.006,-.01),a,front=(-.62,.02,.78),back=(.18,-1.,-.1),curl=.10,elbow=(.7,-1.,-.5))
def crown(b,at,a):flat_hand(b,'R',at,a,front=(-.45,-.25,1.),back=(.0,1.,.25),curl=.42,elbow=(.65,-.85,-.35))
def open_hands(b,at,a,up=0.):
    """the hands stay where the light was, open, and sink"""
    for j,s in(('L',1),('R',-1)):flat_hand(b,j,np.asarray(at,float)+b.Y@V(s*(.13+.05*up),.02,-.03),a,front=(.15,.80,.62),back=(.55,-.45,-.55),curl=.10,elbow=(.8,-1.,-.4))
# ================================================================ feet that stand where they are told
class Tread:
    """steps: rows (second the foot stands, 'L' or 'R', x, z, which way it looks[, height]).  the first row of each foot is where it stands at the beginning.  lift metres, sw seconds in the air"""
    def __init__(s,steps,lift=.075,sw=.42,calm=.20,first=None):
        s.f={j:sorted([(q[0],V(q[2],q[5] if len(q)>5 else 0.,q[3]),q[4]) for q in steps if q[1]==j],key=lambda r:r[0]) for j in 'LR'};s.lift,s.sw,s.calm=lift,sw,calm;s.first=first or min([r[1][0] for r in s.f.values() if len(r)>1],default=0.)
    def foot(s,j,T):
        F=s.f[j];i=max(sum(t<=T for t,_,_ in F)-1,0);t,p,y=F[i]
        if i+1>=len(F):u=T-t;return p,y,(.0 if len(F)<2 else -.10*math.exp(-max(u,0)/.05)*0.)
        t1,p1,y1=F[i+1];d=min(s.sw,.80*max(t1-t,.05)) if p[1]-p1[1]<.1 else min(max(s.sw+t1-s.first,s.sw),.98*(t1-t));u=(T-(t1-d))/d      # both feet leave the sill together, the second only arrives later: no leg is left behind up there
        heel=.55*float(ss(-.55,0,u))                                                                # the heel comes up before the foot leaves
        if u<=0:return p,y,heel
        a=float(smooth(u));down=p[1]-p1[1];h=mix(p[1],p1[1],float(ss(.30-.16*min(max((t1-s.first)/.3,0),1),1.,u)) if down>0 else float(ss(0,.7,u)))+s.lift*math.sin(math.pi*u)**1.5*(1 if down<=0 else .5);q=mix(p,p1,a if down<=0 else float(ss(0,.80,u)));q=V(q[0],h,q[2]);return q,mix(y,y1,a),mix(.55,-.16,float(ss(0,.75,u)))*float(ss(1.,.86,u))
    def body(s,T):
        """place and direction of the body: between the feet, and calmer than they are"""
        o=np.zeros(4);n=0.
        for k in range(-4,5):
            w=math.exp(-(k/2.2)**2);a,b=s.foot('L',T+k*s.calm/3),s.foot('R',T+k*s.calm/3);o+=w*np.array([*((a[0]+b[0])/2),(a[1]+b[1])/2]);lo=min(a[0][1],b[0][1]);o[1]+=w*(lo-(a[0][1]+b[0][1])/2);n+=w
        o/=n;o[1]=np.mean([min(s.foot('L',T+k)[0][1],s.foot('R',T+k)[0][1]) for k in(0,.03,.06)]);return V(*o[:3]),float(o[3])                  # no higher than the lower foot: a leg does not get longer
    def lay(s,b,T,swing=1.):
        sc=b.sc;z={}
        for j in 'LR':
            p,y,pt=s.foot(j,T);q=b.own(p);b0=b.d['J']['toe'+j];b.o['f'+j]=V((q[0]-b0[0])/sc,q[1]/sc+.10*max(-pt,0),(q[2]-b0[2])/sc,-(y-b.yaw),pt);b.o['q'+j]=V((1 if j=='L' else -1)*.06,.15,1.);z[j]=q
        d=(z['L'][2]-z['R'][2])/sc;w=abs(d);hi=min(z['L'][1],z['R'][1]);b.o['hip']=V(-.35*0+np.clip((z['L'][0]+z['R'][0])/2/sc,-.06,.06),-.022-.30*min(w,.5)**2-.0,0)
        add(b,rh=(2,0,0),rw=(1.5,-10*d*swing,0),rc=(0,16*d*swing,0))
        for j,g in(('L',-1),('R',1)):b.o['d'+j]=np.asarray(b.o['d'+j],float)+V(0,0,.42*g*d*swing)
        b.trunk(b.root)
# ================================================================ some of the five as skins for the painter
def crew(T,at,acts,wind=.22,lod=0,hands=None,life=1.,bow=24.,up=None,**kw):
    """at {who:(place,yaw)}, acts {who:[(pose,amount,more)...]} as in models/family;  hands(bodies by name) sets feet and hands, before the skins go on"""
    import bodies as b
    q=fam.bodies_at(T,(0,0,0),0.,acts,list(at),at,habits=False);Mt=fam.mats();o=[]
    if life:[alive(x,T,life) for w,x in q.items() if x.root is None]
    if hands:hands(q)
    for w,x in q.items():face_up(x,bow[w] if isinstance(bow,dict) else bow,**(up or {}));x.limbs();X,I=x.skin(wind,lod);o.append(b.body(X,I,Mt,sink=0.,ss=3 if lod else 2,**{k:(v[w] if isinstance(v,dict) else v) for k,v in kw.items()}))
    return o,q
light=lambda T:star.sees(T,True)
def dusk(T,k=1.):
    """for the row: the last red of the horizon comes from the left and gives the faces a side that is lit and one that is not"""
    q=light(T);return dict(q,key=(-.80,.40,.52,.100*k,.062*k,.074*k))
# ================================================================ SHOT 6: boots
def standing(T):
    """the truck, at rest: the front door from 66.90, the back door from 72.95; the cabin light on its drum"""
    d=lambda t0,w=1.5:car.ease(T,t0,w);return car.parked(*TRUCK,T,lamps=0.,cabin=float(ss(66.62,67.2,T)),doors=(0.,.95*d(66.9),0.,.95*d(72.95,1.9),0.),wet=.55,spill=3.6)
def inside(p,T=70.):return car.world(car.parked(*TRUCK,T),p)                                         # a place in the truck's own space (x ahead, z to its right side)
OUT_=math.atan2(-math.sin(.55),-math.cos(.55));AHEAD_=math.atan2(math.cos(.55),-math.sin(.55))       # out of the right-hand door; the way the truck looks
def _own(rows):return [(t,j,*inside((x,0,z))[[0,2]],a,*([h] if h else [])) for t,j,x,z,a,h in rows]
_o=OUT_;_f=AHEAD_;SILL=.60
BOOTS=dict(mother=Tread(_own([(0,'L',.42,.90,_o,SILL),(0,'R',.26,.90,_o,SILL),(69.56,'L',.42,1.40,_o-.1,0),(70.02,'R',.20,1.44,_o+.1,0),(72.3,'L',.62,1.50,_o-.75,0),(72.9,'R',.50,1.72,_o-.75,0)]),lift=.07,sw=.62),
           teen=Tread(_own([(0,'L',-.60,.92,_o,SILL),(0,'R',-.80,.92,_o,SILL),(74.84,'L',-.66,1.62,_o-.06,0),(74.84,'R',-.90,1.62,_o+.06,0),(75.42,'L',-.42,2.02,_o-.5,0),(75.86,'R',-.34,2.26,_o-1.0,0),(76.30,'L',.02,2.10,_o-1.2,0)]),lift=.10,sw=.46),
           child=Tread(_own([(0,'L',-.66,.90,_o,SILL),(0,'R',-.80,.90,_o,SILL),(76.36,'R',-.86,1.36,_o,0),(76.72,'L',-.66,1.42,_o-.1,0),(77.16,'R',-.58,1.64,_o-.6,0),(77.52,'L',-.36,1.60,_o-.8,0),(77.95,'R',-.30,1.76,_o-.9,0)]),lift=.06,sw=.44),
           smallest=Tread(_own([(0,'L',-.70,.94,_o,SILL),(0,'R',-.86,.94,_o,SILL),(77.64,'R',-.88,1.33,_o,-.012),(78.04,'R',-.88,1.16,_o,.15),(78.62,'L',-.76,1.34,_o,0),(78.90,'R',-.92,1.35,_o+.05,0),(81.55,'L',-.80,1.37,_o-.62,0),(81.91,'R',-.88,1.44,_o-.62,0)]),lift=.05,sw=.52,first=78.62),
           father=Tread([(t,j,*inside((x,0,-z))[[0,2]],a,*([h] if h else [])) for t,j,x,z,a,h in((0,'L',.26,.90,_o+math.pi,SILL),(0,'R',.42,.90,_o+math.pi,SILL),(70.81,'L',.24,1.42,_o+math.pi,0),(71.25,'R',.46,1.46,_o+math.pi,0),(73.2,'L',.80,1.56,_o+math.pi+.6,0),(73.8,'R',.96,1.39,_o+math.pi+1.,0))],lift=.07,sw=.62))
FROM={'mother':68.6,'teen':73.9,'child':75.4,'smallest':76.9,'father':69.8}
def _toe(T):return float(ss(77.10,77.64,T)*ss(78.02,77.70,T))                                       # one small red toe tries whether the water holds, and is pulled back
def boots(T):
    who=[w for w in BOOTS if T>FROM[w]];at={w:BOOTS[w].body(T) for w in who};a={w:[] for w in who}
    if 'teen' in at:a['teen']=[('pocket',float(ss(75.2,76.4,T)))]
    if 'smallest' in at:a['smallest']=[('look',.9*float(ss(80.0,81.4,T)),tuple(star.star(T)['at']))]
    def hands(q):
        for w,b in q.items():
            BOOTS[w].lay(b,T)
            if w=='teen':add(b,hip=(0,-.045*bell(T,74.86,.40,.45)-.065*bell(T,74.94,.14,.24),0))
            else:add(b,hip=(0,-.035*bell(T,dict(mother=69.66,father=70.9,child=76.46,smallest=79.0)[w],.12,.18),0))
            if w=='smallest':b.o['fR']=np.asarray(b.o['fR'],float)+V(0,0,0,0,.50*_toe(T))
    return crew(T,at,a,hands=hands,life=.5,**dict(light(T),key=_door(T,at)))
def _door(T,at):
    """the light out of the door falls on whoever stands there"""
    t=standing(T);o={}
    for w,(p,_) in at.items():k=np.array(car.warm(t,p+V(0,.35,0)));o[w]=(*k[:3],*(k[3:]*1.0))
    return o
# ================================================================ SHOT 7: four look up, one looks down
ROW=dict(mother=(-5.16,0,-15.08,.06),father=(-4.62,0,-15.14,.0),teen=(-4.16,0,-14.96,-.05),child=(-3.52,0,-15.08,.06),smallest=(-2.92,0,-14.98,0.))      # father and mother have changed places: his arm reaches the teenager only from there
WAY0=V(-2.92,0,-14.98);WAY1=V(3.52,0,-16.85)
def _path_falls(who,pts,t):
    """footfalls whose middle line goes through pts (t: seconds), left and right in turn"""
    P_=np.asarray(pts,float);v=np.gradient(P_,axis=0);v/=np.linalg.norm(v,axis=1,keepdims=True)
    for _ in range(2):v=np.array([v[max(i-1,0):i+2].sum(0) for i in range(len(v))]);v/=np.linalg.norm(v,axis=1,keepdims=True)
    g=fam.data()[who]['J']['ankL'][0];s=np.stack([v[:,1],-v[:,0]],1)*np.array([1 if i%2==0 else -1 for i in range(len(t))])[:,None]*g;return [(q,*(p+k)) for q,p,k in zip(t,P_,s)]
def _walk():
    """the smallest from the row to the star: a foot falls on every third of a second; the last five fall where the five lights are"""
    t=[91.08,91.50,91.89,92.27,92.64,93.01,93.38,93.75,94.11,94.49,94.87,95.25,95.62,95.98,96.33,96.67,97.00,97.34,97.66];d=np.diff(np.r_[90.7,t]);v=np.interp(t,[91,92,97,97.9],[.8,1.,1.,.7])*d;s=np.cumsum(v)/v.sum();a,b=WAY0[[0,2]],WAY1[[0,2]];return _path_falls('smallest',[mix(a,b,q) for q in s],t)
STEPS=_walk();SMALL=fam.Stroll('smallest',STEPS,yaw=math.pi,start=(WAY0[0],WAY0[2]))
def row(T):
    """standing in a row, the heads up; the mother points, the child points, the father's arm goes round the teenager; the smallest looks elsewhere, and goes"""
    S_=star.star(T)['at'];k=to(T,89.7,90.75);go=T>90.6;at={w:(V(*p[:3]),math.pi+p[3]) for w,p in ROW.items()}
    lk=dict(father=mix(V(-3.,15,5),V(-1.5,13,5),to(T,86,88)),mother=mix(V(-4.,14,6),V(1.5,15,2),to(T,84.8,85.8)),teen=mix(V(-6.,15,4),V(-1.,14,6),to(T,85.6,87.)),child=mix(V(-1.5,13,6),V(2.5,14,3),to(T,86.,87.1)),smallest=mix(mix(V(-1.,12,6),V(-3.4,.9,-9.5),to(T,85.2,86.4)),S_+[0,.25,0],k))
    a=dict(father=[('pocket',to(T,87.35,86.6)),('look',.95,tuple(lk['father'])),('smile',.4*to(T,88.5,89.8)),('round',to(T,87.45,88.54),dict(whom='teen'))],mother=[('point',to(T,84.95,85.77)*to(T,90.9,89.6),dict(side='R',up=.80,out=.22)),('look',.95,tuple(lk['mother'])),('smile',.8*to(T,86,87.5))],
           teen=[('pocket',1.),('look',.9,tuple(lk['teen']))],child=[('point',to(T,86.2,87.01)*to(T,92.,90.5),dict(side='L',up=.9,out=.25)),('look',.95,tuple(lk['child'])),('smile',to(T,86.4,87.4))],smallest=[('step',1.,SMALL),('look',.95,tuple(lk['smallest'])),('smile',.55*to(T,90.4,91.2))])
    def hands(q):
        q['teen'].o['br']=.7;k_=to(T,87.50,88.54);add(q['mother'],hip=(.030,0,0),rh=(0,0,2.),rw=(0,0,-3.5),rd=(0,0,3));add(q['teen'],hip=(-.032,0,0),rh=(0,0,-2.),rw=(2,0,3.5),rd=(0,0,-3));add(q['child'],rw=(-3,0,0),rc=(-3-3*to(T,86.2,87.)*to(T,92,90.5),0,0));add(q['father'],hip=(.018,0,0),rw=(-2,0,-2))
        add(q['father'],rw=(0,-4*k_,-2.0*k_));add(q['teen'],rw=(0,0,2.5*k_),rd=(0,0,5*k_))
        if not go:add(q['smallest'],hip=(.02*to(T,89.9,90.6),0,0),rw=(0,6*k,0))
    return crew(T,at,a,hands=hands,**dusk(T))
# ================================================================ SHOT 8: stepping stones
def stones(T):
    S_=star.star(T)['at'];still=float(ss(98.3,98.15,T)+ss(98.85,99.0,T));dn=float(ss(98.92,99.24,T))
    def hands(q):add(q['smallest'],rw=(4*to(T,97.7,98.3)+16*dn,0,0),hip=(0,-.10*dn,0))
    return crew(T,dict(smallest=SMALL.at(T)),dict(smallest=[('step',1.,SMALL),('look',.92,tuple(S_+[0,.06,0]))]),hands=hands,life=.6*min(still,1.),bow=60.,**dusk(T,.7))
# ================================================================ SHOTS 9 to 13: round the star
ROUND=dict(smallest=(3.57,0,-16.865),father=(3.64,0,-16.31),child=(3.35,0,-17.34),mother=(3.68,0,-17.86),teen=(4.29,0,-16.06))
def hello(T):
    """the face comes down over the star; it blinks, the face answers; two hands go into the water and lift the light out"""
    S_=star.star(T)['at'];w_=to(T,103.60,104.85);r1=to(T,102.45,103.33);dn=to(T,106.8,109.4);look=S_+V(.06,.03,-.02);come=float(ss(100.6,99.05,T));low=.42-.37*to(T,103.3,104.7)
    a=dict(smallest=[('knees',1.,dict(sit=.40)),('stoop',1-dn,dict(deep=low)),('look',.9,tuple(look)),('smile',float(ss(101.2,102.,T)*ss(116,113.5,T))*.9),('touch',r1*(1-to(T,104.2,104.8)),dict(at=tuple(S_+V(-.02,.022+.10*(1-r1),0)),side='R')),('cup',w_,dict(at=tuple(S_+V(0,.030*to(T,107.4,106.6)-.020*to(T,106.6,107.8),0)),tip=-.85*float(ss(108.0,106.3,T))))])
    def hands(q):
        b=q['smallest'];tilt=9*to(T,100.95,101.9)*to(T,104.2,102.9)-5*bell(T,104.95,.3,.5);add(b,rh=(-10*come,0,0),rw=(-7*come,0,0),rn=(-3*come+2.5*bell(T,100.66,.10,.22),0,tilt*.35),rd=(0,3*to(T,101,102),tilt*.65));
        for j,k in(('L',1-to(T,103.5,104.3)),('R',1-to(T,102.35,102.95))):n=b.p['kne'+j]-b.p['thi'+j];flat_hand(b,j,b.world(b.p['thi'+j]+n*.66+V(0,.085,.0)*b.sc),k,front=(-.30,-.35,1.),back=(.15,1.,.35),curl=.20,elbow=(1.1,-.55,-.45))
        b.o['br']=np.clip(.55+.45*bell(T,100.80,.25,.8)+.4*bell(T,104.90,.25,.8),0,1.)
    return crew(T,{'smallest':(V(*ROUND['smallest']),yaw_(ROUND['smallest'],(4.4,0,-17.28)))},a,hands=hands,life=.8,bow=24.-3*to(T,103.2,104.4)*to(T,108.2,107.0),up=dict(keep=.16,far=72.,eye=-.54),**light(T))
def come(w,a,t):
    """footfalls that end at the place of w round the star.  a: from there;  t: seconds of the steps"""
    p1=V(*ROUND[w])[[0,2]];p0=np.array(a,float);n=len(t);return fam.Stroll(w,_path_falls(w,[mix(p0,p1,(i+1)/n) for i in range(n)],t),yaw_end=yaw_(ROUND[w]))
ARRIVE=dict(father=come('father',(1.9,-15.75),(110.55,111.02,111.49,111.96)),mother=come('mother',(2.1,-18.75),(111.25,111.72,112.20,112.67)),child=come('child',(1.75,-17.95),(111.05,111.46,111.86,112.27,112.67)),teen=come('teen',(2.35,-15.05),(112.55,113.05,113.55,114.05,114.54)))
DOWN=dict(father=('kneel',114.45,115.59),mother=('kneel',114.9,116.2),child=('crouch',113.4,114.45),teen=('crouch',115.75,117.0))      # who goes down how, and when
LEAN=dict(father=6.,mother=7.,child=4.,teen=7.,smallest=.5)                                            # degrees nearer at 124.79
ORDER=dict(smallest=132.18,child=132.49,father=132.69,mother=132.85,teen=132.98)                       # one face after another begins to smile
def face_(w):return yaw_(ROUND[w])
def paper_at(T):return star.HANDS['smallest'](T) if callable(star.HANDS['smallest']) else V(*star.HANDS['smallest'])
def rim_of(w,T):
    h=star.HANDS[w];p=np.asarray(h(T) if callable(h) else h,float);return p
OPEN=dict(smallest=(118.05,118.80),child=(134.05,134.85),teen=(135.55,136.35),mother=(137.95,138.80),father=(141.6,142.45))      # when each paper unfolds
def lantern_(w,T):
    """the lantern of w as models/family wants it"""
    p=star.five(min(T,LET_+.02))['pos'][WHO5.index(w)] if T>min(OPEN[w][0]-.1,121) else rim_of(w,T);return dict(pos=p,yaw=0.,tilt=(0.,0.),size=star.SIZE5[WHO5.index(w)])
def together(T):
    """10 to 13: they come, they go down on their knees, the light is handed over, they let go"""
    F5=star.five(T);S_=star.star(T)['at'];lit=T>star.BURN-.1;who=['smallest']+[w for w in('father','child','mother','teen') if T>{'father':110,'child':110.6,'mother':110.9,'teen':112.}[w]];at={'smallest':(V(*ROUND['smallest']),face_('smallest'))};a={}
    for w in who[1:]:at[w]=(V(*ROUND[w]),face_(w))
    f=F5['pos'][0]+V(0,.12,0) if lit else S_;sky_=[f+V(.30,1.9,-.1),f+V(-.1,2.3,.5),f+V(.3,2.1,.2),f+V(.1,2.2,-.3),f+V(.2,2.,0.)];up={w:float(ss(LET_+.15+.09*i,LET_+1.9+.12*i,T)) for i,w in enumerate(ROUND)}
    eyes={w:f+V(0,.03,0)*(w!='smallest') for w in ROUND};see=lambda w,h=.15:rim_of(w,T)+[0,h,0]
    eyes['smallest']=mix(f,V(3.62,1.02,-16.38),to(T,134.35,135.03)*to(T,136.7,135.9));eyes['child']=mix(f,see('child'),to(T,135.1,135.8)*to(T,140.9,140.3));eyes['teen']=mix(f,see('teen'),to(T,136.7,137.3)*to(T,140.,139.2));eyes['mother']=mix(f,see('mother'),to(T,139.4,140.0)*to(T,141.0,140.6));eyes['father']=mix(f,see('father'),to(T,143.2,143.9))
    m=to(T,140.55,141.23)*to(T,142.9,142.2);eyes['mother']=mix(eyes['mother'],V(3.40,.62,-17.30),m);eyes['child']=mix(eyes['child'],V(3.72,.98,-17.80),m);g=to(T,142.4,143.31);eyes['smallest']=mix(eyes['smallest'],see('father'),g);eyes['teen']=mix(eyes['teen'],see('father'),to(T,142.8,143.7))
    for i,w in enumerate(ROUND):eyes[w]=mix(eyes[w],sky_[i],up[w])
    hold=float(ss(126.3,127.2,T)*ss(131.97,131.4,T));lean=float(ss(123.4,124.79,T)*ss(133.2,132.0,T));go=float(ss(LET_+.9,LET_-.12,T))
    ho=to(T,122.2,124.4);pa=to(T,117.2,118.0)*to(T,124.2,122.9)
    for w in who:
        sm=max(.95*to(T,ORDER[w]-.08,ORDER[w]+.62),.7*bell(T,113.6 if w!='teen' else 116.,.6,1.2));ex=[('lean',lean,dict(deg=LEAN[w]*1.6)),('look',.92,tuple(eyes[w]))]
        if w=='smallest':a[w]=[('knees',1.,dict(sit=.40+.25*to(T,111.6,114.)*to(T,122.6,120.6)-.36*to(T,120.6,122.6)-.14*g)),*ex,('smile',max(sm,.9*float(ss(101.2,102.,T)*ss(116,113.5,T)))),('inhale',1.*float(ss(127.6,128.5,T)*ss(129.3,128.8,T))),('blow',1.6*bell(T,128.95,.40,.45)),('cup',1-ho,dict(at=tuple(S_-V(0,.020,0)),open_=.8*to(T,122.4,124.2),tip=0.)),('rim',ho*go,dict(lantern=lantern_('smallest',T)))]
        else:
            n,t0,t1=DOWN[w];i=WHO5.index(w);t2=OPEN[w][0];a[w]=[('step',1.,ARRIVE[w]),(n,to(T,t0,t1))]+ex+[('smile',sm),('rim',to(T,t2-1.2,t2-.25)*go,dict(lantern=lantern_(w,T)))]
            if w=='mother':a[w].insert(-1,('knee',to(T,115.6,116.6)*to(T,OPEN['mother'][0]-.4,OPEN['mother'][0]-1.2),dict(side='L')))
            if w=='father':a[w].insert(-1,('knee',to(T,126.,127.4)*to(T,OPEN[w][0]-.4,OPEN[w][0]-1.2),dict(side='L')))
            if w=='father' and pa>0:a[w]+=[('rim',pa,dict(lantern=lantern_('smallest',T),side='L')),('rim',pa*to(T,122.2,121.5),dict(lantern=lantern_('smallest',T),side='R'))]
    def hands(q):
        for i,w in enumerate(who):
            b=q[w];add(b,rw=((5 if w in('mother','teen') and T>111 else 2)*to(T,116.,117.5)-4.0*bell(T,132.35,.40,.55),0,0),rd=(0,0,{'father':-3,'mother':4,'child':-5,'teen':5,'smallest':3}[w]*to(T,116.5,118)*(1-.6*lean)))
        if g>0:add(q['smallest'],rw=(-6*g,0,0),rc=(-4*g,0,0))
        for w,t in(('mother',115.6),('father',126.)):                                                # the other hand lies on the first
            if w in q and T>t:k=to(T,t,t+1.2)*to(T,OPEN[w][0]-.4,OPEN[w][0]-1.2);b=q[w];n=hat(b.p['kneL']-b.p['thiL']);flat_hand(b,'R',b.world(b.p['kneL']+(V(0,.112,0)-n*.045+V(-.03,0,0))*b.sc),k,front=(-.75,-.15,.55),back=(.05,1.,.15),curl=.22,elbow=(.9,-.7,-.3))
        if 'father' in q:
            b=q['father'];st=stack(b,T)
            if st is not None and T<116.8:tray(b,st[0],.075,to(T,116.7,115.9))
            k2=to(T,117.45,118.05)*to(T,119.7,119.0)
            if k2>0:b.to['R']=[];crown(b,rim_of('smallest',T)+V(0,SIZE5[0]*max(opened('smallest',T),.05)+.012,0),k2);p=lantern_('smallest',T);fam.GEST['rim'](q,'father',pa*(1-k2)*to(T,122.2,121.5),dict(lantern=p,side='R'),T)
        if T>LET_-.1:
            v=to(T,LET_-.1,LET_+.5)*(1-.80*to(T,LET_+1.3,LET_+3.0))
            for i,w in enumerate(WHO5):open_hands(q[w],star.five(LET_)['pos'][i]+V(0,min(.30*(T-LET_),.16) if T>LET_ else 0,0),v,to(T,LET_,LET_+1))
    L_=light(T);d=1-.55*dim(T);L_['amb']*=d;L_['key']=(*L_['key'][:3],*(x*(1-.62*dim(T)) for x in L_['key'][3:]));return crew(T,at,a,hands=hands,life=(.75-.55*hold),bow=dict(smallest=15.,child=20.,teen=22.,mother=26.,father=26.),**L_)
def dim(T):
    """almost dark, almost silent: from the last glow of the star to the flame"""
    return float(ss(123.9,127.1,T)*ss(LIT_[0]+.10,LIT_[0]-.02,T))
LIT_=star.LIT
LET_=star.LET;star.SIZE5[:2]=.30,.35;_first=keys((118.0,3.93,.56,-16.52),(121.4,3.93,.53,-16.52),(122.7,3.845,.365,-16.88),(123.78,3.83,.315,-16.945),(LET,3.83,.315,-16.945));_goes=lambda T,t,a=1.1,b=.9:to(T,t-a,t-.12)*to(T,t+.25+b,t+.25)
star.HANDS['smallest']=lambda T:np.asarray(_first(T),float)+V(.0,.13,.13)*_goes(T,144.362,1.75,.75)                       # up to the father's, as far as the arms go
star.HANDS['child']=lambda T:V(3.765,.175,-17.228)+V(.035,.03,.055)*_goes(T,136.091);star.HANDS['teen']=lambda T:V(4.24,.38,-16.37)+V(-.12,-.05,-.16)*_goes(T,137.652);star.HANDS['mother']=lambda T:V(3.838,.435,-17.485)+V(-.02,-.10,.10)*_goes(T,140.226);star.HANDS['father']=lambda T:V(3.830,.565,-16.70)+V(.0,-.08,-.05)*_goes(T,144.362)      # a little lower than star.py has them: the crown stays under the chin
def opened(w,T):
    """0 a flat sheet .. 1 a lantern: it is pulled up, and settles"""
    a,b=OPEN[w];u=(T-a)/(b-a);return float(np.clip(.035+.965*smooth(u)+.05*math.sin(max(u-1,0)*9)*math.exp(-max(u-1,0)*3.5)*(u>1),.0,1.06))
def _frame(x,y):x=hat(x);y=np.asarray(y,float);y=hat(y-x*(x@y));return np.stack([x,y,np.cross(x,y)],1)
def stack(b,T):
    """the flat papers: on the father's hands while he comes, then under his arm.  middle of the underside, how it lies (columns x y z), how many"""
    if T>142.:return None
    u=to(T,115.9,117.2);G=b.Y@b.G['chest'];c=b.world(b.p['chest']+V(0,-.10,.325)*b.sc);R=b.world(b.p['chest']+b.G['chest']@(V(.236,-.165,.015)*b.sc));A=np.stack([b.Y@V(1,0,0),V(0,1.,0),b.Y@V(0,0,1)],1);n0=G@V(-1,-.18,0);p=mix(c,R,u)+V(0,.03*math.sin(math.pi*u),0)+b.Y@V(0,0,.09*math.sin(math.pi*u))
    y=hat(mix(V(0,1.,0),hat(n0),u));x=G@V(0,0,1.);F=_frame(x-y*(x@y),y);return p,F,5-sum(T>OPEN[w][0]-(.75 if w=='smallest' else .3) for w in OPEN)
# ================================================================ SHOT 14: more than they brought
def around(T):
    up=lambda x,y=16.,z=-50.:(x,y,z);tn=to(T,154.55,155.74);la=float(ss(151.0,151.59,T)*ss(154.0,152.9,T));sm=to(T,152.75,153.67)
    at=dict(father=(V(4,0,-17),.02*math.sin(T*.6)),mother=(V(4.86,0,-17.12),-2.35*tn),child=(V(3.2,0,-16.9),0.),teen=(V(5.66,0,-16.8),.1+2.5*tn));at['smallest']=at['father'];lk=mix(V(2.,15,-50),V(9.,11,-45),.5+.5*math.sin(T*.55))
    a=dict(father=[('carry',1.-.0*sm),('look',.75,tuple(lk))],smallest=[('ride',1.),('look',.9,tuple(mix(lk,V(6,20,-45),sm))),('cheer',sm,dict(side='LR')),('smile',1.)],mother=[('look',.9,tuple(mix(mix(V(9,15,-50),V(5.6,1.5,-16.9),la),V(-2.,6.,8.),tn))),('smile',1.),('laugh',la)],child=[('cheer',to(T,148.55,149.53),dict(hop=.45*float(ss(149.4,150.2,T)*ss(154,152,T)))),('look',.8,up(1.)),('smile',1.)],teen=[('pocket',1-.0*tn),('look',.9,tuple(mix(V(8,17,-50),V(9.,6.,6.),tn))),('smile',.6)])
    def hands(q):
        flat_hand(q['mother'],'L',q['mother'].world(q['mother'].p['chest']+V(.03,.03,.17)*q['mother'].sc),la*to(T,154.,153.2),front=(-.8,.35,.3),back=(.2,.2,1.),curl=.2);add(q['mother'],rw=(0,5*la,0))
        for w in('mother','teen'):
            b=q[w];s_=math.sin(math.pi*np.clip(tn*2%1,0,1))**2*(0<tn<1);b.o['f'+('L' if tn<.5 else 'R')]=np.asarray(b.o['f'+('L' if tn<.5 else 'R')],float)+V(0,.05*s_,0,0,.2*s_)
    return crew(T,at,a,hands=hands,**light(T))
# ================================================================ SHOT 15: from above
def above(T):
    at={w:(V(x,0,z),y) for w,x,z,y in(('father',4,-17,.12*math.sin(T*.4)),('mother',4.9,-17.3,.5),('child',3.2,-16.9,-.6),('teen',5.7,-16.6,1.4))};at['smallest']=at['father'];return crew(T,at,dict(father=[('carry',1.),('up',1.)],smallest=[('ride',1.),('cheer',1.)],mother=[('up',1.)],child=[('cheer',1.)],teen=[('up',1.)]),lod=1,**light(T))
# ================================================================ SHOT 16: everything goes home
LAST_=dict(father=(-1.5,2.4,.1),mother=(-2.9,2.5,.15),child=(-2.2,2.2,.1),teen=(-3.6,2.3,.2))
def home(T):
    if T>176:return [],{}
    at={w:(V(x,0,z),y) for w,(x,z,y) in LAST_.items()};at['smallest']=at['father'];lk=V(-2.+2.2*math.sin(T*.35),18.,-40.);wv=to(T,167.45,168.21)*to(T,171.6,170.4)
    a=dict(father=[('carry',1.),('look',.8,tuple(lk))],smallest=[('ride',1.),('look',.9,tuple(lk+[2,1,0])),('wave',wv,dict(side='R')),('smile',1.)],mother=[('look',.9,tuple(lk+[3,-2,0])),('smile',.6)],child=[('look',.9,tuple(lk+[-3,1,0])),('smile',.7)],teen=[('pocket',1.),('look',.9,tuple(lk+[1,2,0]))])
    def hands(q):
        j=q['mother'];add(j,rw=(0,0,-2.*to(T,168.8,170.2)),rd=(0,0,-6*to(T,168.8,170.2)))
    return crew(T,at,a,hands=hands,**light(T))
