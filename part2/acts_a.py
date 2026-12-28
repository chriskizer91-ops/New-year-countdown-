"""PART 2, SHOTS 1 TO 10: from the still water to the closed wheel (0 to 92.42).   T is the song's own second; the story is STORY.md, the seconds are shots.json, the nights are year.py, the family is people.py
   python3 part2/show.py still 9.1 18.5 ...      see show.py.     where a camera or a second differs from the story, CHANGES.md says why"""
from show import *
from more import *
import people as folks
from year import near,LITTLE,S0,SURF,ROW,ON,HOP,_come
from stage import LI
SURF[6:10]=[(-1.62,-19.1),(-1.78,-20.6),(-1.86,-21.9),(-1.80,-23.0)]                      # 7 to 10 January stand beside the children, not before them
smooth=year.smooth;ring=year.ring;bump=year.bump;keys=year.keys;WATER2=dict(rough=0.)
def row(i,T,*k):return year.TABLE[i]
def look(T,hand=.4,way=None,roll=0.):
    """the camera of the story, or our own way through it, in somebody's hands"""
    e,a,f=year.lens(T) if way is None else way(T);return cam_(e,a,f,T,hand,roll)
def path(*k):
    """a camera of our own: rows of (second, eye, looks at, angle)"""
    e=keys(*[(q[0],*q[1]) for q in k]);a=keys(*[(q[0],*q[2]) for q in k]);f=keys(*[(q[0],q[3]) for q in k]);return lambda T:(e(T),a(T),float(f(T)))
def seen(cam,x,y,z):
    """the place that stands at x, y of the picture (-1 to 1) and z metres away"""
    e,at,f=cam;w=unit(np.asarray(at,float)-e);r=unit(np.cross(w,[0,1,0]));u=np.cross(r,w);k=math.tan(math.radians(f)/2);return np.asarray(e,float)+w*z+r*x*k*z*16/9+u*y*k*z
dist=lambda a,b:float(np.linalg.norm(np.asarray(a,float)-np.asarray(b,float)))
def big_ring(T,t,x,z,col=(.30,.19,.08),v=5.,thick=.05,life=1.1,n=720,crests=((0.,1.),(1.3,.4))):
    """a wide ring on the lake, seen from far: light that runs out over the water.  v metres a second"""
    u=T-t
    if not 0<u<life*3.2:return np.zeros((0,11))
    o=[]
    for back,k in crests:
        r=v*u**.9-back*thick*14
        if r<=.05:continue
        a=np.arange(n)/n*TAU;w=thick*.42*(1+.35*u);b=np.asarray(col)*.42*k*math.exp(-u/life)*float(ss(0,.05,u))*np.clip(.45+.45*np.sin(a*3+x)*np.sin(a*5+z)+.28*np.sin(a*17+u*2+back*9)+.2*np.sin(a*41-u*3),0,1.2)[:,None];p=np.stack([x+r*np.cos(a),np.full(n,.02),z+r*np.sin(a)],1);o.append(np.concatenate([p,np.roll(p,-1,0),np.full((n,1),w),b,np.zeros((n,1))],1))
    return np.concatenate(o) if o else np.zeros((0,11))
def fine_ring(T,t,x,z,size,eye,col=(.20,.13,.05),v=.85):
    """the thin light that leaves the paper with a drum and runs out over the lake"""
    u=T-t
    if not 0<u<2.4:return np.zeros((0,11))
    r=.27*size+v*u**.95;d=max(dist((x,0,z),eye)-r,.6);w=np.clip(.0011*d,.0012,.02);n=int(np.clip(TAU*r/(w*1.2),60,2600));a=np.arange(n)/n*TAU;p=np.stack([x+r*np.cos(a),np.full(n,.006),z+r*np.sin(a)],1);near_=ss(1.2,2.6,np.linalg.norm(p-np.asarray(eye),axis=1));k=np.clip(.55+.4*np.sin(a*3+t*7)*np.sin(a*5+t*3)+.2*np.sin(a*23+t),.05,1.3)*near_*math.exp(-u/.55)*float(ss(0,.06,u));q=np.roll(p,-1,0);return np.concatenate([p,q,np.full((n,1),w),np.asarray(col)*k[:,None],np.zeros((n,1))],1)
def drops_at(L):
    """a poke for kit.Water out of rows (second, x, z, radius, depth)"""
    L=np.asarray(L,float).reshape(-1,5)
    def f(w,t,dt):
        for q in L[hit(L[:,0],t,dt)]:w.drop(q[1],q[2],q[3],q[4])
    return f
# ================================================================ 1   0.00  a moon under the water
_w1=[(0,-9.95,-36),(1.54,-9.55,-34),(3.54,-6.95,-28.5),(4.03,-6.15,-26.6),(6.,-3.45,-19.),(7.4,-1.86,-13.9),(8.36,-1.1,-12.2),(9.03,-.55,-12.2),(9.85,-.30,-12.2),(11.49,0,-12.2),(13.2,.13,-12.2),(16.08,.40,-12.2),(19,.55,-12.2)]
_w1=keys(*[(near(q[0]) if q[0] in(8.36,9.03,11.49) else q[0],0.,q[1],q[2]) for q in _w1])
_f1=keys((0,0),(1.50,0),(1.72,.34),(3.4,.50),(3.62,.74),(4.0,.70),(4.2,.92),(8.3,.92),(8.6,1.05),(9.0,1.0),(11.4,1.0),(20,1.0))
def fire1(T):f=float(_f1(T));return f*(1+.55*float(ring(T,near(8.36),.35))+.5*float(ring(T,near(9.03),.45))) if T<near(11.49) else 1.24*(1-.4*math.exp(-(T-near(11.49))/.03))*(1+1.15*math.exp(-(T-near(11.49))/.40))
FIRST=surface(lambda T:_w1(T),1.1,day=0,span=(5.5,13.5),tear=near(8.52),land=(near(9.19),near(9.36),near(9.85)),fire=fire1,tint=tuple(year.TINT[0]),yaw=math.pi/2-.10)
CAM1=path((0,(0,2.6,0),(0,4,-60),48),(3.,(0,2.6,0),(0,4,-60),48),(6.2,(.45,1.55,-4.6),(0,-.2,-20.),46),(8.36,(.9,.78,-8.35),(0,.16,-12.2),41),(9.03,(.9,.70,-8.5),(0,.24,-12.2),40),(11.49,(.9,.66,-8.55),(0,.52,-12.2),40),(16.08,(.6,2.2,-7.9),(1.2,.95,-17.),46))
def _face(day=0,n=1500):
    """the moon of the first night, read from its paper: places in a disc of radius 1, and how bright each is"""
    m=np.asarray(paper.sheets()[day],np.float32)/127.5-1;k=np.arange(n)+.5;r=np.sqrt(k/n)*.97;a=k*2.399963;x,y=r*np.cos(a),r*np.sin(a);g=cv2.GaussianBlur(m,(0,0),4.);l=g[np.clip((paper.CY-y*paper.D/2).astype(int),0,511),np.clip((256+x*paper.D/2).astype(int),0,511)];return x,y,np.clip(l,0,1.2)*(1-.25*r**4)
FACE1=_face()
_big=keys((0,1.25),(4.0,1.20),(8.2,.24));_lum=keys((0,0),(1.50,0),(1.66,.22),(3.45,.30),(3.62,.62),(3.98,.60),(4.14,1.),(6.4,1.),(8.0,0),(9,0))
def disc(p,eye,R,L,col=(1.,.90,.74),halo=1.7,face=None,ahead=0.):
    """a round moon of dots that looks at the eye"""
    d=np.asarray(eye,float)-p;d/=np.linalg.norm(d);r_=np.cross(V(0,1,0),d);r_/=np.linalg.norm(r_);u=np.cross(d,r_);x,y,l=face or FACE1;q=p+d*ahead+(x[:,None]*r_+y[:,None]*u)*R;n=len(x);w=np.concatenate([q,q,np.full((n,1),R*.040*math.sqrt(1500/n)),np.array([col])*(l*L*MOONLUM)[:,None],np.zeros((n,1))],1)
    return np.concatenate([w,np.concatenate([p,p,[R*halo],V(1.,.80,.60)*.05*L,[0]])[None]])
def moon_disc(T,eye):
    """from afar it is a moon in the mirror; near by, it is the moon on a paper lantern"""
    L=float(_lum(T));return disc(FIRST.rim(T)+V(0,.66,0),eye,float(_big(T)),L,ahead=.42) if L>0 else np.zeros((0,11))
MOONLUM=.30
def rising(i):
    """2 to 10 January: up through the water where the story wants them, dark until their sound"""
    c=S0[i];way=lambda T:V(SURF[i,0],c*float(_come(T-ON[i]))+.03*math.sin(T*1.2+i),SURF[i,1]);return surface(way,c,day=i,span=(ON[i]-2.9,ON[i]+3.),fire=lambda T:float(year.light(T)[i]),tint=tuple(year.TINT[i]),yaw=lambda T:float(year.turning(T,year.places(T)[0])[i]),seed=3+i)
UPS={i:rising(i) for i in range(1,10)}
def ups(T,eye,who):
    """them as moments; the water on their paper has run off when they set out"""
    o=[]
    for i in who:
        if T<ON[i]-2.6:continue
        q=UPS[i](T,eye);k=float(ss(HOP[i]-.05,HOP[i]-1.2,T)) if T>=16.08 else 1.
        if 'bodies' in q:q['bodies']=[dict(b,fade=k) for b in q['bodies']] if k>.01 else []
        if 'envat' in q and i not in(0,1,5):q.pop('envat')
        o.append(q)
    return o
def poke1(w,t,dt):
    FIRST.poke(w,t,dt)
    for i in(1,2,3,4):UPS[i].poke(w,t,dt)
@act(0,16.08,((-5.2,-19.4,12,1536,.62),poke1,1.))
def under(T):
    eye,at,fov=CAM1(T);h=.3*float(ss(3.,6.5,T));c=cam_(eye,at,fov,T,h);one=FIRST(T,c[0]);k=float(ss(5.0,7.4,T))
    if 'partsU' in one:one['partsU'][:,7:10]*=mix(.10,1.,k)                                        # far away the moon itself is seen, not a glow
    one['U'][:,LI['fade']]*=k
    q=together(dict(cam=c,focus=mix(3.7,7.2,float(ss(11.8,15.6,T))),K=30.,lampk=.075,caus=.03),*ups(T,c[0],(1,2,3,4)),one,dict(partsU=moon_disc(T,c[0])))
    q=rise_out(q,T,2.6,8.0,things=(0,.2));q['cam']=c;return q
# ================================================================ 2   16.08  a path to five people
def poke2(w,t,dt):
    for i in range(5,10):UPS[i].poke(w,t,dt)
    for i in range(10,18):
        if hit(ON[i]+.12,t,dt):w.drop(ROW[i,0],ROW[i,2],.20,-.012)
LINE=(.10,.30,-.95,.060,.036,.022)
def night_falls(s,T):
    """the older a night, the quieter it burns: it gets darker with every one"""
    u=np.maximum(T-ON,0);k=1-.62*(1-np.exp(-np.maximum(u-1.2,0)/2.6))*float(ss(17.,18.,T));s=dict(s);s['fire']=s['fire']*np.where(np.arange(365)<31,k,1.);s['below']=s['below']*np.where(np.arange(365)<31,k,1.);return s
@act(16.08,24.,((-8,-34,20,1536,.8),poke2,.4))
def path_(T):
    c=look(T,.4);s=night_falls(year.state(T),T);who=[i for i in range(5,10) if T<HOP[i]];oth=np.array([i for i in range(365) if i not in who]);L9=year.places(T)[0][9]+V(0,.4,0)
    g=float(ss(17.0,17.7,T)*ss(20.2,19.,T));up=float(ss(18.6,20.6,T));far=V(1.,5.2,-31);s9=tuple(mix(far,L9,g))
    acts=dict(smallest=[('turn',-.55*g),('look',.95,s9),('smile',.5)],child=[('look',.9,tuple(mix(far+V(-2,0,0),L9,.55*g)))],father=[('look',.7*max(up,g),tuple(mix(far,L9,.35*g)))],mother=[('look',.8*max(up,g),tuple(mix(far+V(1.5,0,0),L9,.5*g)))],teen=[('look',.85*up,tuple(far+V(2.5,.6,0)))])
    q=together(dict(cam=c,focus=mix(9.5,13.,float(ss(17.2,24,T))),K=14.),rows(T,only=oth,s=s) if len(oth) else {},*ups(T,c[0],who),folks.five(T,acts,key=LINE,bl=10.))
    q['parts']=np.concatenate([np.asarray(q.get('parts',np.zeros((0,11)))).reshape(-1,11)]+[fine_ring(T,ON[i],SURF[i,0],SURF[i,1],S0[i],c[0]) for i in range(5,10)]);q.pop('envat',None)
    return folks.water(q,T,lanterns=False)
rows=year.rows
# ================================================================ 3   24.00  the moon comes back
C3=V(5.2,4.72,-27.3);_F3=math.radians(50.)
def _bow():
    """18 to 31 January hang in a bow that comes towards the lens: the fuller the moon, the nearer.  rows: x y z of the rims for the nights 10 to 30 (count from 0)"""
    th=math.radians(23.);r=2.05;P_=[]
    for k in range(30,23,-1):P_.append(C3+V(r*math.sin(th),0,-r*math.cos(th)));d=.55*math.sin(_F3)/r;r*=math.exp(d/math.tan(_F3));th-=d
    st=unit(P_[-1]-P_[-2]);P_+=[P_[-1]+st*.56*(m+1) for m in range(14)];P_=np.array(P_)[::-1];n=np.arange(21)[::-1];P_[:,1]=4.50+.075*np.minimum(n,12)**1.05+.05*np.sin(n*2.1);return P_
BOW=_bow();_s3=unit(V(BOW[14][0],0,BOW[14][2])-V(C3[0],0,C3[2]))
CAM3=path((24.,V(BOW[8][0],5.22,BOW[8][2])-_s3*2.7-V(.1,0,0),V(BOW[8][0],5.50,BOW[8][2])+V(.55,.0,.1),41),(26.3,V(BOW[11][0],5.02,BOW[11][2])-_s3*2.75,V(BOW[11][0],5.12,BOW[11][2])+V(.55,0,.1),41),(29.94,C3,C3+V(-.12,.10,-4),41),(31.92,C3+V(.05,.02,.10),C3+V(-.12,.13,-4),41))
@act(24.,31.92)
def comes_back(T):
    c=look(T,.35,CAM3);s=dict(year.state(T));p=s['pos'].copy();p[10:31]+=(BOW-ROW[10:31])*[1,1,1];s['pos']=p;e=c[0];yaw=s['yaw'].copy();i=np.arange(10,31);yaw[i]=np.arctan2(e[2]-p[i,2],e[0]-p[i,0])+.16*np.sin(i*2.3);s['yaw']=yaw
    f=s['fire'].copy();f[i]*=.78+.22*np.clip(T-ON[i],0,1);s['fire']=f;m=float(np.interp(T,ON[18:31],np.arange(18,31)));k=int(m);g=min(k+1,30);foc=mix(dist(p[k],e),dist(p[g],e),float(ss(.4,1,m-k)));q=dict(cam=c,focus=float(np.clip(foc,1.8,4.)),K=34.,**rows(T,s=s));much=float(ss(24.3,28.5,T))
    q['parts']=snow(T,c[0],c[1],n=900,near=9,much=max(much,.05),lamps=lamps_of(q['A']),flakes=((near(27.31),-.55,.30,.8),(near(29.94),.30,.42,.7),(near(30.56),-.35,-.25,.75),(near(31.42),-.12,.02,.60)));return q
# ================================================================ 4   31.92  a page, and two more months
PAGE_AT=V(2.5,0,-28.5)
RINGS4=[(35.57,1.2,-27.6,.55,-.030),(35.77,4.4,-29.6,.55,-.030),(36.24,2.6,-28.2,.95,-.075)]
def poke4(w,t,dt):
    for q in RINGS4:
        if hit(near(q[0]),t,dt):w.drop(*q[1:])
    for i in range(59,120):
        if hit(year.T0[i]+.21*year.RISE[i],t,dt):p=year.W0[i][[0,2]]+year.SWIRL[i];w.drop(p[0],p[1],.35,-.014)
CAM4=path((31.92,(-5,1.25,-13.),(5.4,9.6,-40),47),(35.6,(-5.6,1.5,-12.),(5.7,9.9,-40),48),(39.6,(-6.9,2.5,-8.6),(8.2,13.2,-43.),55),(43.83,(-8.4,3.9,-4.2),(10.2,15.4,-45),56))
def last_flake(T,c):
    """the last flake of the winter hangs before the lens; at 42.82 it is a drop, and falls"""
    t=near(42.82);u=T-t;D=.30;x,y=.26,.12-.09*(T-t)*(u<0);k=float(ss(-.10,.05,u));fall=max(u-.10,0);p=seen(c,x,y,D)-V(0,2.2*fall*fall+.06*fall,0);q=dict(parts=np.zeros((0,11)),beads=np.zeros((0,11)))
    if k<1 and T>39.8:q['parts']=snow(T,c[0],c[1],n=0,near=0,much=1.,flakes=((t,x*16/9*math.tan(math.radians(c[2])/2)/.75,.16*math.tan(math.radians(c[2])/2)/.42,D),))*np.array([1]*7+[1.7*(1-k)]*4)
    if k>0 and fall<.6:q['beads']=folks.other('water').beads([p],.0074,1+.35*min(fall*4,.35)+.06*math.sin(u*40)*math.exp(-u*5),[[.05,1,0]],0,0,k)
    return q
@act(31.92,43.83,((-26,-66,64,1536,3.2),poke4,.5))
def page(T):
    c=look(T,.5,CAM4);q=dict(cam=c,focus=1/mix(1/30.,1/.30,float(ss(41.6,42.6,T))),K=mix(8.,3.4,float(ss(41.6,42.6,T))),rough=.004,**rows(T));mid=V(2.5,8,-28.5);u=float(ss(36.,38.5,T));see=lambda dx,k:tuple(mix(mid+V(dx,0,0),V(9,14+3*float(ss(38,43,T)),-36)+V(dx,0,0),u))
    cp=year.places(T)[0][61]+V(0,.6,0);g=float(ss(36.9,37.6,T)*ss(41.,39.8,T));acts=dict(smallest=[('look',1.,tuple(mix(np.array(see(-1,1)),cp,g))),('point',float(ss(37.3,38.0,T)*ss(40.6,39.8,T)),dict(side='R',out=.55,up=.1+.8*float(ss(37,40,T))))],child=[('look',.95,tuple(mix(np.array(see(-1,1)),cp,g)))],father=[('look',.85,tuple(mix(np.array(see(0,1)),cp,.8*g)))],mother=[('look',.9,see(1,1))],teen=[('look',.9,see(2,1))])
    q=together(q,folks.five(T,acts,key=(.35,.5,-.75,.10,.066,.035),bl=9.,lod=1))
    q['parts']=np.concatenate([big_ring(T,near(t),x,z,(.26,.18,.09) if d>-.05 else (.42,.29,.14),v=3.4 if d>-.05 else 5.2,thick=.035 if d>-.05 else .055) for t,x,z,r,d in RINGS4]+[snow(T,c[0],c[1],n=420,near=5,much=float(ss(43.,37.5,T)),lamps=lamps_of(q['A'][:40]))]);q=together(q,last_flake(T,(c[0],c[1],c[2])));return folks.water(q,T,lanterns=False)
# ================================================================ 5   43.83  April rain
sys.path.append(os.path.join(HERE,'..','models','water'))
from stage import lantern_rows
from kit import mirror
HERO=(9.,-23.4);CAM5=path((43.33,(9.36,.44,-22.22),(8.99,.055,-23.46),36),(47.79,(9.22,.33,-22.36),(9.,.03,-23.5),36))
TICKS5=[(43.83,8.66,-23.30,.012),(44.18,9.36,-23.95,.013),(44.52,8.70,-24.05,.014),(45.01,9.27,-23.12,.010),(45.32,8.78,-23.72,.010),(45.81,9.42,-23.70,.011),(46.16,8.42,-24.45,.012)]
def _drizzle():
    r=np.random.default_rng(12);n=150;t=43.0+3.6*r.random(n)**1.5;return np.stack([t,7.7+r.random(n)*3.4,-22.3-r.random(n)*5.2,.012+.012*r.random(n),-.0022-.0030*r.random(n)],1)
DRIZZLE=_drizzle();_W5={}
def pool5(T):
    m=folks.other('water')
    if 'pool' not in _W5:_W5['pool']=m.Pool(7.75,-24.95,2.7,n=1536,depth=.03,clear=.50,salt=.6,light=1.3,breath=.007,caus=.7)
    w=_W5.get('w')
    if w is None or w.T>T+.02:w=_W5['w']=Water(7.1,-27.0,5.,1024,.55,43.0,drops_at(DRIZZLE))
    w.to(T);D=[m.drop_impact(T,near(44.80),HERO[0],HERO[1],size=.027,slow=.30,seed=3)]
    for k,(t,x,z,sz) in enumerate(TICKS5):
        if -.3<T-near(t)<2.6:D.append(m.drop_impact(T,near(t),x,z,size=sz,slow=.55,seed=5+k))
    return _W5['pool'].at(T,*D,wake=w)
FACE5=_face(90,3600);DEEP=keys((46.2,-3.4),(47.29,-1.85),(47.63,-1.12),(47.79,-1.03))
@act(43.83,47.79,melt=.5)
def rain(T):
    c=look(T,.15,CAM5);e=np.asarray(CAM5(45.2)[0]);d=V(HERO[0],-.03,HERO[1])-e;p=V(HERO[0],-.03,HERO[1])+d*6.6;q=dict(cam=c,focus=dist(c[0],(HERO[0],.02,HERO[1])),K=9.,maxc=.05,pop=2.6,gather=.9,lights=[[8.72,.30,-24.15,.0125,.0108,.0084],[9.55,.25,-23.9,.0095,.0058,.0046]],calm=.88*float(ss(46.25,46.85,T)));m=pool5(T);g=float(ss(46.45,47.2,T));o=[]
    for x,z,r_,cl in((9.9,-24.9,.55,(.30,.075,.10)),(8.3,-24.7,.50,(.06,.20,.10)),(9.0,-25.6,.55,(.24,.09,.10)),(7.3,-25.9,.55,(.10,.13,.12)),(11.0,-26.3,.6,(.09,.16,.10))):y=-1.05+.45*g+.05*math.sin(T*2+x);o.append([x,y,z,x,y,z,r_,*(np.array(cl)*.085*g),0])
    B=rows(T);u=float(ss(46.3,46.9,T));f=1.15*u*(1+.5*float(ring(T,near(47.29),.4)));may=lantern_rows([[10.05,float(DEEP(T)),-26.3]],yaw=math.pi/2+.25,size=1.,fire=f,seed=7.,tint=year.TINT[120],side=-1.,fade=u*.55)
    return together(q,{k:m[k] for k in m},dict(U=B['U'],Ud=B['Ud']),dict(U=may,Ud=np.array([120],np.int32),partsU=np.concatenate([disc(p,e,1.18,.38*(1+.35*float(ring(T,near(46.8),.5))),halo=2.2,face=FACE5),np.array(o,float)])))
# ================================================================ 6   47.79  May, June, July
RINGS6=[(50.45,7,-50,8.),(52.44,-6,-58,7.),(53.24,4,-66,7.),(55.57,-14,-62,8.)]
def poke6(w,t,dt):
    for t0,x,z,v in RINGS6:
        if hit(near(t0),t,dt):w.drop(x,z,1.1,-.10)
    for i in range(120,212):
        if hit(year.T0[i]+.21*year.RISE[i],t,dt):p=year.W0[i][[0,2]]+year.SWIRL[i];w.drop(p[0],p[1],.35,-.014)
CAM6=path((47.79,(5.9,.95,-46.9),(6.2,2.6,-60),54),(48.7,(5.9,1.5,-46.4),(6.0,3.2,-60),54),(53.6,(6.0,13.,-41.5),(1.5,15.5,-66.),56),(59.7,(7.5,30.,-43.),(-9.,21.,-68.),56))
@act(47.79,59.7,((-54,-104,96,1536,4.2),poke6,.6))
def flight(T):
    c=look(T,.6,CAM6,roll=.05*math.sin((T-47.79)*.42));q=dict(cam=c,focus=mix(7.,18.,float(ss(48.5,53,T))),K=9.,rough=.004*float(ss(48,51,T)),**rows(T));q['parts']=np.concatenate([big_ring(T,near(t),x,z,(.30,.19,.09),v=v,thick=.10,life=1.5) for t,x,z,v in RINGS6]+[fine_ring(T,float(year.T0[i]+.21*year.RISE[i]),year.W0[i,0]+year.SWIRL[i][0],year.W0[i,2]+year.SWIRL[i][1],1.,c[0],col=(.26,.11,.09)) for i in range(120,140)]+[big_ring(T,near(47.79),6.2,-54.,(.24,.11,.10),v=4.5,thick=.03)]);return q
# ================================================================ 7   59.70  the night without a moon
FLY=[near(t) for t in(59.70,60.04,60.38,60.68,61.67,62.66,63.16)]
_rise7=keys((66.05,0),(66.25,.03),(66.6,.28),(67.0,.62),(67.14,.72),(67.4,1.03),(67.63,1.40),(68,2.0));_l7=folks.lantern_way(LITTLE)
CAM7=path((59.7,(3.6,1.35,-26.5),(-.3,1.45,-24.),40),(61.6,(2.9,1.15,-26.4),(-.75,1.10,-24.1),39),(64.4,(1.02,.66,-25.72),(-1.42,.56,-24.32),37),(66.1,(1.00,.64,-25.72),(-1.42,.54,-24.32),37),(67.4,(1.0,.66,-25.76),(-1.42,1.00,-24.35),40),(67.63,(1.0,.66,-25.76),(-1.42,1.08,-24.35),40))
HERE7=(V(-1.36,0,-23.98),0.)
def LIFT7(T):
    """the little lantern: up through the water as year.py says, and then as high as two small arms can carry it"""
    q=dict(_l7(T));p=q['pos'].copy()
    if T>66.05:p[1]=float(_rise7(T))
    p[2]+=.15*float(ss(66.2,66.9,T));p[0]=-1.35
    q['pos']=p;return q
def LAMP7(T):
    q=np.array(year.lamp(T),float);q[0,1]=abs(LIFT7(T)['pos'][1])+.14;return q
@act(59.7,67.63)
def moonless(T):
    c=look(T,.4,CAM7);st=dict(year.state(T));p=LIFT7(T)['pos'];st['pos']=st['pos'].copy();st['pos'][LITTLE]=p;f,l=fireflies(T,(-2.6,.30,-25.6,2.0,2.1,-23.2),n=22,lit=FLY);f[[13,35,57],1]+=.55;l[13,1]+=.55;f2,_l=fireflies(T,(-26,.2,-20,18,3.2,2.),n=130,seed=9,size=.05);m2=f2.copy();m2[:,[1,4]]*=-1;m1=f.copy();m1[:,[1,4]]*=-1;lt=tuple(p+V(0,.25,0));bug=V(1.15-.5*float(ss(61.,63.5,T))+.2*math.sin(T*.7),1.42+.1*math.sin(T*1.1),-26.0)
    k=float(ss(63.6,64.8,T));see=lambda dx:tuple(mix(bug+V(dx,0,0),np.array(lt),k))
    acts=dict(smallest=[('look',.95,see(0.)),('smile',.8)]+folks.lifts(T,LIFT7,63.55,near(66.14),66.,near(67.14),high=.03),child=[('look',.95,see(.1)),('smile',.7)]+folks.stoops(T,64.2,66.6),father=[('look',.9,see(.1)),('smile',.5)],mother=[('look',.9,see(.3)),('smile',.8)],teen=[('look',.9,see(.7)),('smile',.6)])
    q=together(dict(cam=c,focus=mix(4.3,2.6,float(ss(59.7,64.5,T))),K=26.,gstar=1.9,gsky=.60),rows(T,s=st),folks.five(T,acts,at=dict(smallest=HERE7),key=(.35,.62,-.70,.185,.108,.056),bl=11.),dict(parts=np.concatenate([f,f2]),partsU=np.concatenate([m1,m2]),lights=np.concatenate([l,np.array(LAMP7(T),float)])));return folks.water(q,T)
# ================================================================ 8   67.63  inside the wheel
def WAY8(t):L=year.lens(t);return L[0]+V(-2.4,-1.1,.2),L[1]+V(-2.4,-1.4,0),L[2]
def star8(t,x0,y0,x1,y1,**k):
    """a shooting star that crosses the picture of its second from x0,y0 to x1,y1"""
    c=WAY8(near(t)+.5);e=c[0];return dict(t=near(t),a=tuple(seen(c,x0,y0,1.)-e),b=tuple(seen(c,x1,y1,1.)-e),**k)
STARS8=[star8(69.11,1.02,.98,-.62,.52,long=2.0,light=1.25),star8(70.29,-.30,1.02,.92,.60,long=1.9),star8(72.43,1.04,.93,-.80,.58,long=2.1,light=1.3)]
@act(67.63,79.43)
def hub(T):
    q=dict(cam=look(T,.5,WAY8,roll=.045*math.sin((T-67.63)*.4)),focus=14.,K=14.,**rows(T));q['shoot']=shooting(T,STARS8);return q
# ================================================================ 9   79.43  the cranes go south
crane_=folks.other('crane')
AIM9=path((79.43,(2,1.6,4),(14.,45.6,-62),34),(83.5,(2,1.6,4),(24.5,48.4,-60.5),34))
WEDGE=[(0,0)]+[(-k,s) for k in range(1,5) for s in(-1,1)]
_c9=AIM9(81.4);_w9=unit(_c9[1]-_c9[0]);_r9=unit(np.cross(_w9,V(0,1,0)));_u9=np.cross(_r9,_w9);SIZE9=1.75;_dir=unit(_r9*.93+_u9*.10+_w9*.34);_side=unit(-_u9*.86-_w9*.42)
def bird(j,T):
    """the j-th of the wedge: in front of the Milky Way, to the right and away from us.  the ninth, lowest and nearest, leaves at 81.60: she sinks towards us and out of the picture"""
    b,s=WEDGE[j];k=-b;u=max(T-81.60,0) if j==8 else 0.;p=V(2,1.6,4)+_w9*36+_u9*1.6+_dir*(4.6*(T-81.4)+5.2)-_dir*k*2.75+_side*s*k*1.95;return p+V(.22*math.sin(T*.9+j),.30*math.sin(T*.7+j*1.7),.2*math.sin(T*.8+j*2.1))+(-_u9*2.3-_w9*2.2-_r9*1.5)*u*u/(1+.25*u)
@act(79.43,83.5)
def cranes(T):
    c=look(T,.4,AIM9);B=[]
    for j in range(9):
        last=j==8;k=max(-WEDGE[j][0],0);lag=.05*k;rate=.98
        way=lambda t,j=j:bird(j,t)
        B+=crane_.crane(T,way,'fly',rate=rate,phase=1.38+TAU*rate*(T-near(80.5)-lag),size=SIZE9,detail=1,cam=c,k=j*1.3,glide=float(ss(81.45,82.0,T)) if last else 0.,key=(-.25,-.90,-.25,.34,.20,.095),bl=5.,amb=1.1)
    s=dict(year.state(T));s['fire']=s['fire']*.62;w=((s['pos']-s['pos'][LITTLE])*[1,0,1]);q=together(dict(cam=c,focus=37.,K=float(os.environ.get('K9','60')),**rows(T,s=s)),dict(bodies=B));return q
# ================================================================ 10   83.50  the last night takes its place
def poke10(w,t,dt):
    if hit(near(86.17),t,dt):w.drop(14,-40,1.4,-.12)
_g=near(91.43);END10=year.places(92.)[0][364].copy();_in=unit(V(-12.5,0,-36.));BOWL=keys((83.5,7.),(86.5,15.),(91.2,31.),(93,32.))
def tipped(p,T):
    """the wheel sinks in the middle and becomes a bowl, its rim stays where it is: only so all twelve arms can be seen open from its edge"""
    p=p.copy();p[:,1]-=float(BOWL(T))*(1-(year.RAD/42.)**1.7);return p
_o10=lambda out,up,side=0.:tuple(END10-_in*out+V(0,up,0)+V(_in[2],0,-_in[0])*side);_i10=lambda far,down,side=0.:tuple(END10+_in*far-V(0,down,0)+V(_in[2],0,-_in[0])*side)
CAM10=path((83.5,_o10(27,25),_i10(34,18),50),(88.,_o10(15,12),_i10(34,22),51),(91.43,_o10(6.4,2.7,-.8),_i10(30,15.5,-.8),54),(92.42,_o10(6.6,2.8,-.8),_i10(30,15.5,-.8),54))
def _seen(cam,p):
    e,at,f=cam;w=unit(np.asarray(at,float)-e);r=unit(np.cross(w,[0,1,0]));u=np.cross(r,w);k=math.tan(math.radians(f)/2);d=p-np.asarray(e,float);z=d@w;return d@r/(k*z*16/9),d@u/(k*z),1/z
_e10=_seen(CAM10(_g),END10);_scr=keys((87.8,.42,-1.06,1/64),(88.44,.42,-.80,1/54),(89.4,.45,-.63,1/35),(90.4,.40,-.64,1/18.5),(91.0,.18,-.70,1/10.6),(91.27,-.02,-.63,1/8.2),(_g,*_e10),(93.,*_e10))
def last_night(T):
    """31 December comes up from far below, right of its row, and fits into the gap"""
    if T>=_g:return END10
    x,y,z=_scr(T);return seen(CAM10(T),x,y,1/z)
@act(83.5,92.42,((-54,-104,96,1024,4.2),poke10,.3))
def closes(T):
    c=look(T,.5,CAM10);e=c[0];s=dict(year.state(T));p=tipped(s['pos'],T)
    if T>88.:p[364]=last_night(T)+V(0,.10*float(bump(T,_g+.12,.12,.5)),0)
    s['fade']=s['fade'].copy();s['fade'][364]=float(ss(88.0,88.5,T));s['pos']=p;y=np.arctan2(e[2]-p[:,2],e[0]-p[:,0]);s['yaw']=y+.20*np.sin(np.arange(365)*2.3)*(np.arange(365)!=364)
    q=dict(cam=c,focus=float(mix(34.,dist(p[364],e),float(ss(87.5,90.8,T)))) if T>87.5 else 34.,K=16.,**rows(T,s=s));q['parts']=np.concatenate([big_ring(T,near(86.17),14,-40,(.30,.20,.10),v=8.,thick=.12),snow(T,c[0],c[1],n=900,near=9,much=float(ss(86.8,88.4,T)),lamps=lamps_of(q['A'][np.argsort(np.linalg.norm(q['A'][:,:3]-c[0],axis=1))[:60]]),flakes=((near(87.89),-.25,.15,.60),(near(89.4),.42,-.1,.7)))]);return q
BEST=(9.12,18.60,29.60,34.95,45.25,49.30,67.14,71.90,82.20,91.55)
