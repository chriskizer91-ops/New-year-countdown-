"""PART 1, shots 6 to 13: the sky turns, the sky draws, the star shows what it is, the first lantern burns, then five.  nobody's face, and hardly anybody"""
from base import *
from base import _keep
import galaxy as GX,heavens as H
import people as PP,lightplay as LP
from figures import guest
GAL=GX.Galaxy()
# ---------------------------------------------------------------- 6  the stars draw circles
STEPS6=((69.56,'father',1.),(70.81,'mother',1.),(74.84,'teen',1.),(76.36,'child',.9),(77.64,'smallest',.35),(78.90,'smallest',1.7))
def _ring6():
    o=[]
    for t,w,k in STEPS6:
        p=PP.OUT[w].ft['L'][1][2] if w!='smallest' or t>78 else PP.OUT[w].ft['L'][1][2]+[-.1,.2];o.append((t,float(p[0]),float(p[1]),.24 if k<1.5 else .34,.010*k,3.6 if k<1.5 else 5.2))
    return o
RING6=_ring6();star.MORE+=RING6
_a,_b=np.array([-7.6,-26.2]),np.array([3.6,-17.3]);star.GUIDE[:]=[(t,V(*(lambda p:(p[0],-.012,p[1]))(_a+(_b-_a)*u))) for t,u in zip((79.16,79.53,79.66,80.06,80.23),(.10,.30,.50,.70,.90))]
SEVEN=((64.46,-14,20),(64.79,9,26),(65.09,-2,33),(65.41,21,17),(65.72,-27,27),(66.06,14,12),(66.41,2,18))
POLE6=H.look(-3.2,.0)
LONG=((64.46,0),(66.77,.012),(67.75,.028),(69.56,.05),(70.81,.075),(71.80,.10),(73.82,.14),(74.84,.19),(76.36,.27),(77.64,.38),(78.90,.70),(82.7,1.))
@act(6,melt=.5)
def circles(T):
    cam,e,a,f=eye_(5,T,.12);t=PP.standing(T);B,Q=PP.walkers(T);k=float(ss(66,79,T));b=deepen(T);q=dict(**(dict(behind=b) if b else {}),cam=cam,focus=18.,K=5.,truck=t,bodies=B,amp=calm_(T),gsky=.62*(1-.42*k));q=lay(q,T,film,steps=PP.falls(T));L_=np.asarray(q['shoot'],float);L_[:,3:6]*=float(ss(66.3,64.4,T));q['shoot']=np.concatenate([L_]+[k_.reshape(1,7) for k_ in [np.r_[H.look(x,y),np.array([.9,1.05,1.4])*.030*float(swell(T,t_,.22,.9)),1.25*H_1080] for t_,x,y in SEVEN]])
    return H.into(q,H.trails(T,64.46,78.9,steps=LONG,pole=POLE6,speed=.6,light=1.25*(1-.72*float(ss(70,79.2,T))),many=.42,colour=1.7))
H_1080=runner.H/1080
# ---------------------------------------------------------------- 7  the sky draws
def slide(*k):f=keys(*k);return lambda T:f(T)
_cr,_tu,_um=slide((82.5,-15,20,56,1.,24),(86.,-15,21.5,56,1.,27),(88.4,-30,25,26,.8,24),(94.2,-32,26.5,24,.75,28)),slide((86.5,13,20.4,41,1.,0),(89.6,13,20.8,41,1.,-2),(91.6,29.5,24,26,.90,-5),(94.2,31,25.5,25,.80,-6)),slide((90.5,-1,19,32,1.,0),(94.2,-1,20,32,1.,3))
_bc,_bt,_bu=slide((82.,-.25),(84.22,.46),(85.77,1.0),(87.01,1.5),(88.54,2.5),(91.08,3.5),(94.3,4.5)),slide((86.,-.1),(88.54,.74),(91.08,1.74),(94.3,2.15)),slide((90.,-.5),(92.33,.12),(94.3,.7))            # wings, flippers and umbrella keep the drum
one=lambda f,T:(lambda r:dict(at=(r[0],r[1]),size=r[2],dim=r[3],roll=r[4]))(f(T))
@act(7)
def draws(T):
    cam,e,a,f=eye_(6,T);q=lay(dict(cam=cam,focus=60.,K=0.,gsky=.30,amp=calm_(T)),T,film)
    return H.into(q,guest(T,'crane',(83.18,83.52,83.64,83.94,84.22),beat=_bc,**one(_cr,T)),guest(T,'turtle',(87.19,87.58,87.73,87.89,88.38),beat=_bt,**one(_tu,T)),guest(T,'umbrella',(91.28,91.57,91.84,92.07,92.33),beat=_bu,**one(_um,T)))
# ---------------------------------------------------------------- 8  something is left behind on the water
STONES=((94.11,2.30,-11.7),(95.63,2.62,-13.9),(95.89,3.32,-14.55),(96.17,3.18,-15.25),(96.51,3.78,-15.85),(96.65,3.66,-16.45),(97.34,3.95,-16.85),(97.92,4.,-17.))
star.MORE+=[(t,x,z,.075,.0085,.85) for t,x,z in STONES];star.GUIDE+=[(t,V(x,-.012,z)) for t,x,z in STONES[1:6]]
@act(8)
def glide(T):
    cam,e,a,f=eye_(7,T,.3);q=lay(dict(cam=cam,focus=3.,K=2.,gsky=.30,amp=calm_(T)),T,film);return H.into(q,guest(T,'whale',(95.63,95.89,96.17,96.51,96.65),at=(8.5,28.9+2.4*float(ss(97.2,98.8,T))),size=69,roll=1.5,beat=(95.6,9.),off=(97.8,99.0),light=1.35))
ICE_=V(.42,.72,1.30)
def ice(T,p_,k,reach=1.7,mesh=.085,strong=1.,sharp=.9):
    """the net of light our star throws on the salt"""
    return LP.caustic(T,lamps=[(p_[0],max(p_[1],0)+.16,p_[2],*(ICE_*.050*k))],mesh=mesh,reach=reach,sharp=sharp,strong=strong,crisp=1.)
# ---------------------------------------------------------------- 9  hello
DROP_R=.072;BLINKS=((100.50,.55),(100.62,.55),(100.77,1.),(102.0,.7),(103.33,1.),(104.58,.55),(104.70,.55),(104.85,1.),(106.06,1.))
def galaxy_(T):
    """how the star looks from very close at this second: its sheets, how far it has unfolded"""
    op=float(ss(99.0,101.4,T));w=lambda r:.92+sum(a*1.5*np.exp(-((r-(T-t)/.62*1.05+.04)/.13)**2)*float(ss(1.15,.75,(T-t)/.62)) for t,a in BLINKS if -.1<T-t<.75);return GAL.sheets(T,w,.12+.88*op)
def below(T,at,size,sh,light):
    """the galaxy in the mirror image of the drop"""
    if light<=.002:return None
    return lambda U,c:GX.in_drop(U,c,at*[1,-1,1],DROP_R,T,size,sh,light=light,tilt=(math.pi-.62,.20*math.sin(T*.5)),un=True)
@act(9)
def hello(T):
    cam,e,a,f=eye_(8,T,.25);s=star.star(T);S_=s['at'];q=dict(cam=cam,focus=float(np.linalg.norm(e-S_)),K=7.);C_=S_-V(0,(DROP_R+.016)*(1-float(ss(105.40,107.15,T))),0);D=GX.drop(T,C_,DROP_R) if T>105.4 else [];q['bodies']=D          # the ball of water comes up from under the lake: first a flat swelling, then a dome;q['envat']=(S_[0],max(S_[1],.06),S_[2]);q['envn']=1000
    sh=galaxy_(T);out=float(ss(106.0,107.9,T));p_=s['power'];size=.150*mix(1.,.44,out)
    def paint(layer,X,Z,w,h,cc,un,S,S2,S3,tl,amb,ln,t):
        if un or layer:return
        B,_,c=star._view(X,Z,w,h,cc)
        if out<1:GX.in_water(B,q,c,S_,T,size,sh,light=.72*(1-out)*(.75+.25*p_))
    def after(B,c):
        if T>105.4:GX.in_drop(B,c,C_,DROP_R,T,size,sh,light=.55*(.75+.25*p_),tilt=(.62*float(ss(105.6,107.4,T)),.20*math.sin(T*.5)))
    fall=[wet.drop_impact(T,t,S_[0]+x,S_[2]+z,size=.011,seed=sd) for t,x,z,sd in((109.19,.0,.012,3),(109.95,.010,-.006,4),(110.45,-.008,.004,6)) if -.6<T-t<2.5]
    q['truck']=and_(None,paint);q['after']=after;q['afterU']=below(T,C_,size,sh,.55*(.75+.25*p_)*float(ss(107.2,108.6,T)));return LP.lay(lay(q,T,film,ours=False,contact=False,things=fall),ice(T,S_,p_*mix(.050,.15,float(ss(105.8,108.4,T)))*(1+.8*sum(a*float(swell(T,t,.06,.4)) for t,a in BLINKS)),mesh=.055,sharp=.95,reach=1.1,strong=.8))
# ---------------------------------------------------------------- 10 and 11  the first lantern
class leaf(LP.paper):
    """the paper of lightplay.py, smoother: in the dark its wrinkles made black spots, and spots on a round thing look like a face"""
    def _lay(s,eye,p0):LP.paper._lay(s,eye,p0);s.wr=np.ascontiguousarray(s.wr*np.float32(.22))
PP5=star.PAPERS+[0,star.FLOAT,0];S5=star.SIZE5;TIN=((1.,1.,1.),(1.05,.86,.92),(1.,1.05,1.2),(1.08,.84,1.),(1.,.95,.86))
FIRE0=((115.,.30),(115.59,.62),(116.9,.50),(117.87,.36),(118.64,.40),(119.69,.17),(121.5,.15),(123.2,.13),(123.78,.34),(124.79,.10),(126.0,.055),(126.51,.032),(128.7,.020),(130.60,.013),(130.93,.045),(131.25,.006),(131.93,.004),(132.07,1.45),(132.6,1.0),(134.,1.05),(160,1.))
def _at0(T):s=star.star(T)['at'];return (s-PP5[0])/S5[0]+[0,.02,0]
_p0=dict(light=115.55,come=_at0,fire=FIRE0,seed=2,yaw=1.1);_FIRST=leaf(PP5[0],S5[0],unfold=(117.95,122.73),**_p0);_BURNS=leaf(PP5[0],S5[0],unfold=None,run=(131.80,132.62),**_p0)
def dark_(o,k=.80):
    """paper without a light in it is nearly black against this sky.  a soft foot: it gets darker without ever losing its shape"""
    f=np.array([.0036,.0032,.0092],np.float32)*(1.7*k)
    for b in o['bodies']:c=b['V'][:,6:9];b['V'][:,6:9]=c*c/(c+f)
    return o
def flat_(o,p0,open_,born=1.,petals=0.):
    """folded it is as thin as a leaf on the water, and a little wider.   born: before that it opens out of one point, turning, as a fan does.   petals: its rim runs out in eight points, like a folded paper flower"""
    w=1-float(open_);g=float(born)
    if w>0 or g<1:
        for b in o['bodies']:
            V_=b['V'];V_[:,1]=p0[1]-.006*w+(V_[:,1]-p0[1])*(1-(.93 if petals else .80)*w)*(.25+.75*g);x=(V_[:,[0,2]]-p0[[0,2]])*(1+.22*w)*max(g,.002);x=x if not petals else x*(1+petals*w*(np.abs(np.cos(4*np.arctan2(x[:,1],x[:,0])))**.7-.45))[:,None];t=2.2*(1-g);c,q=math.cos(t),math.sin(t);V_[:,0]=p0[0]+x[:,0]*c-x[:,1]*q;V_[:,2]=p0[2]+x[:,0]*q+x[:,1]*c
    return o
_IX=np.array([0.,.012,.035,.09,.25]);_ICE=np.array([[.0012,.0022,.012],[.004,.012,.050],[.016,.042,.105],[.075,.115,.180],[.27,.30,.34]]);_ROSE=np.array([[.004,.0012,.011],[.026,.006,.030],[.075,.024,.040],[.170,.080,.060],[.34,.26,.17]])
def cold_(c,T):
    """what the paper looks like while a star is in it: deep blue far from the star, ice blue near it, white at its heart.   later everything goes over rose to the colour of fire"""
    k=float(ss(120.4,122.7,T));P_=mix(_ICE,_ROSE,k);return np.stack([np.interp(c[:,0],_IX,P_[:,j]) for j in range(3)],1)
def FIRST(T,eye):
    """the first lantern: the star shines through its paper, first ice blue, then rose, amber, red.   on the deepest drum the light climbs up in it"""
    if T<111.9:return {}
    L=_FIRST if T<star.BURN-.03 else _BURNS;o=flat_(dark_(L(T,eye)),PP5[0],ss(117.9,120.4,T) if T<star.BURN-.03 else 1.,ss(112.0,113.7,T));w=float(ss(123.8,122.0,T))       # w: how much it is still a star and not yet a fire
    if w>0:
        near=float(ss(1.1,.12,np.linalg.norm(star.star(T)['at']-PP5[0])));fl=float(ss(119.6,117.9,T))                                # the leaf wakes the nearer the star comes: dark blue at its edge, ice in the middle
        for b in o['bodies']:
            c=b['V'][:,6:9];r=np.clip(np.hypot(b['V'][:,0]-PP5[0][0],b['V'][:,2]-PP5[0][2])/(.44*S5[0]),0,1)[:,None];k=mix(1.,(.30+.70*near)*(.40+.85*(1-r)**1.4),fl);b['V'][:,6:9]=(c*(1-w)+cold_(c,T)*k*w).astype(np.float32)
        c=mix(V(.55,.80,1.30),V(1.2,.72,.62),float(ss(120.4,122.7,T)));l=np.asarray(o['lights'],float).copy();l[:,3:]=l[:,3:]*(1-w)+l[:,3:4]*c*w;o['lights']=l
    return o
def others(T,eye,first=1,run=True,**k):
    """the four other papers: one after the other a leaf of light opens on the water, stands up and is a lantern"""
    o=[]
    for i in range(first,5):
        t=star.LIT[i];B=T>=t-.03
        if T<t-3.55:continue
                                                                       # it rises with an ember in it already; on its note the light climbs up in it, and the ember stays until the light is there
        def P_(B):
            if (i,B) not in REST:REST[i,B]=leaf(PP5[i],S5[i],unfold=(t-3.1,t-.35),light=t-3.3,come='below',travel=.1,fire=((t-3.4,.002),(t-2.6,.09),(t-1.9,.21),(t-1.3,.21),(t-.35,.22),(t-.06,.16))+(((t+.09,1.4),(t+.6,1.),(t+30,1.)) if B else ((t+30,.16),)),run=(t-.03,t+.75) if B else None,seed=2+i,tint=TIN[i],yaw=.7*i,rows=260,cols=340)
            return REST[i,B](T,eye)
        L=P_(B)
        if B and T<t+.95:
            for x,y in zip(L['bodies'],P_(False)['bodies']):
                if len(x['V'])==len(y['V']):x['V'][:,6:9]=np.maximum(x['V'][:,6:9],y['V'][:,6:9])
        dark_(L,mix(1.,.45,float(ss(t-3.1,t-1.8,T))));g=float(ss(t-3.55,t-3.0,T)*ss(t-1.7,t-2.7,T))
        if g>0:                                                                                 # while it is a leaf it shines by itself: rose in the middle, violet further out, every fold a line of light, and a bright rim
            for b in L['bodies']:
                dx,dz=b['V'][:,0]-PP5[i][0],b['V'][:,2]-PP5[i][2];r=np.clip(np.hypot(dx,dz)/(.42*S5[i]),0,1);an=np.arctan2(dz,dx);fold=np.abs(np.cos(an*8))**9*ss(.10,.35,r);half=np.abs(np.cos(an*8+np.pi/2))**14*ss(.35,.6,r);rim=np.exp(-((r-.90)/.07)**2)
                c=np.outer((1-r)**2.2,[.26,.085,.085])+np.outer(.30*(1-r)+.10,[.05,.018,.085])+np.outer(fold*(.45+.55*r),[.16,.085,.26])+np.outer(half*.5,[.07,.05,.15])+np.outer(rim,[.10,.075,.22]);b['V'][:,6:9]=b['V'][:,6:9]*(1-.75*g)+(g*c).astype(np.float32)
        o.append(flat_(L,PP5[i],ss(t-3.1,t-1.5,T),ss(t-3.55,t-2.35,T),petals=.26))
    return o
REST={}
@act(10)
def floats(T):
    cam,e,a,f=eye_(9,T,.2);S_=star.star(T)['at'];p_=star.star(T)['power'];q=dict(cam=cam,focus=float(np.linalg.norm(e-S_)),K=9.,bodies=GX.drop(T,S_,DROP_R),envat=tuple(S_),envn=1000,gsky=.40)
    d=np.linalg.norm(S_-PP5[0]);k=float(ss(1.2,.10,d));FIRE_=float(p_)*k
    def after(B,c):GX.in_drop(B,c,S_,DROP_R,T,.066,galaxy_(T),light=.60*(.75+.25*p_),tilt=(.62,.20*math.sin(T*.5)))
    q['after']=after;q['afterU']=below(T,S_,.066,galaxy_(T),.60*(.75+.25*p_));q=lay(q,T,film,ours=False,contact=False)
    q=LP.lay(q,FIRST(T,e),*others(T,e),ice(T,S_,p_));q['lights']=np.concatenate([np.asarray(q.get('lights',[]),float).reshape(-1,6),[[*S_,*(V(.55,.78,1.25)*.010*p_)]]]);return q
BREATH=dict(times=[130.93],dur=2.35,far=170.,to=1.75,strong=2.1,after=.8)
AIR[10]=lambda T:(lambda b:b['waves'][0][0] if b else None)(LP.breath(T,eye=(3.98,.27,-16.62),at=(4.3,.28,-18.1),**BREATH)) if 128<T<135 else None
def _wait():
    """on every soft note between 124.5 and 131.5 one fallen star wakes under the water, the far ones first, nearer and nearer: they have all come to see whether it burns"""
    g=np.random.default_rng(31);t=[x for x,s in star.SONG.note if 124.4<x<130.7];n=len(t);o=[]
    for i,t_ in enumerate(t):
        q=i/(n-1);D=22.*(1.05/22.)**q*g.uniform(.9,1.12);side=(-1,1,-1,-1,1)[i%5];a=side*(g.uniform(.16,.56) if side<0 else g.uniform(.29,.55));o.append((float(t_),V(3.98+D*math.sin(a+.10),-.012,-16.62-D*math.cos(a+.10)),float(.55+.20*q)))
    return o
star.WAIT[:]=_wait()
@act(11)
def lantern(T):
    cam,e,a,f=eye_(10,T,.22);s=star.star(T);B,_=PP.far(T) if T>131.8 else ([],{});g=float(ss(star.BURN-.05,star.BURN+.10,T));D=float(np.linalg.norm(e-PP5[0]))
    q=dict(cam=cam,focus=D-.10,K=9.,bodies=list(B)+GX.puddle(T,V(PP5[0][0],PP5[0][1]+DROP_R*.8,PP5[0][2]),DROP_R,115.59),gsky=.40*(1-.38*float(ss(119,127,T))*(1-g)))
    q=lay(q,T,film,ours=T<119.6,contact=False)
    L=[FIRST(T,e),*others(T,e)]
    if g>0:run=float(ss(star.BURN-.05,star.BURN+1.7,T));L.append(LP.caustic(T,lamps=[(PP5[0][0],.30,PP5[0][2],.105*g,.058*g,.018*g)],mesh=.11,strong=1.*g,reach=.25+2.9*run))
    w=LP.breath(T,eye=tuple(e),at=(4.3,.28,-18.1),**BREATH) if 128<T<135 else {}
    if T>126.6:q.pop('near',None)                                                               # from here on the salt under the lantern lies in the dark; left in, little islands of it stood out of the water when the breath came
    if w:G=q.pop('G');P0=q.pop('patch');q=LP.lay(q,*L,w)
    else:q=LP.lay(q,*L)
    return q
# ---------------------------------------------------------------- 12  the light runs on
MID=star.PAPERS.mean(0)
def running(T,k,t0,t1,col=LP.GOLD,n=170):
    """a line of light runs over the mirror from one paper to the next, in the bow of a petal; it arrives on t1"""
    a,b=star.PAPERS[k%5],star.PAPERS[(k+1)%5]
    if T<t0:return None
    u=np.linspace(.13,.87,n);m=(a+b)/2;o=m-MID;c=m+o*.62;p_=((1-u)**2)[:,None]*a+(2*u*(1-u))[:,None]*c+(u**2)[:,None]*b;p_[:,1]=.012;x=float(LP.quint((T-t0)/(t1-t0)))*1.1;vis=ss(x+.004,x-.02,u);head=np.exp(-np.maximum(x-u,0)/.05)*vis*(x<1.05)
    k_=vis*(.16+.05*np.sin(u*40-T*3))+1.7*head;e=star.lens(T)[0];d=np.linalg.norm(p_-e,axis=1);return LP.glint(p_,np.tile(col,(n,1)),np.full(n,.0050),k_*.30*float(ss(148.0,146.8,T)),d,.8)
RUN=((0,135.2,136.09),(1,136.75,137.65),(2,139.2,140.23),(3,142.3,143.31),(4,143.35,144.36));TUNE12=(136.44,136.6,136.81,136.96,137.1)
def patterns(T,e):
    o=[];z=float(LP.quint((T-146.05)/1.95));k_=1-.93*z;turn=.85*z                                        # it closes all round at once: everything draws together into the middle, turning a little
    for k,a,b in RUN:
        r=running(T,k,a,b)
        if r is not None:
            if z>0:r=r.copy();q=np.array([MID[0],0,MID[2]]*2);r[:,:6]=q+(r[:,:6]-q)*np.array([k_,1,k_]*2)
            o.append(dict(parts=r))
    c=(MID[0],0,MID[2]);E_=tuple(e);away=float(ss(148.05,147.3,T))
    if T>135.3:o.append(LP.bloom(T,TUNE12,at=c,size=1.02*k_,kind='lotus',petals=5,eye=E_,up=.65,yaw=.55+turn,spin=.05,light=.85*away,dot=.7,cup=.42,col=(LP.GOLD,LP.ROSE,LP.VIOLET)))
    if T>139.8:o.append(LP.bloom(T,(141.23,),at=c,size=.50*k_,kind='lotus',petals=10,eye=E_,up=1.4,light=.7*away,dot=.6,cup=1.1,spin=-.04,yaw=turn,col=(LP.GOLD,LP.EMBER,LP.ROSE)))
    if T>142.8:o.append(LP.bloom(T,(144.36,),at=c,size=2.9*k_,kind='rose',petals=10,n=9000,eye=E_,up=1.6,light=.40*float(ss(142.75,143.2,T))*away,dot=.8,spin=-.03,yaw=turn,col=(LP.GOLD,LP.ROSE,LP.VIOLET)))
    o=[x for x in o if x]
    return o
@act(12)
def theirs(T):
    cam,e,a,f=eye_(11,T,.25);q=lay(dict(cam=cam,focus=float(np.linalg.norm(e-MID)),K=8.,gsky=.40,famb=(.0050,.0036,.0200),amp=calm_(T,.0006)),T,film,contact=False);k=np.array([float(ss(t-.05,t+.12,T)) for t in star.LIT])
    L=[(p[0],.30,p[2],.085*g,.047*g,.015*g) for p,g in zip(PP5,k) if g>0];return LP.lay(q,FIRST(T,e),*others(T,e),*patterns(T,e),LP.caustic(T,lamps=L,mesh=.12,reach=1.9))
# ---------------------------------------------------------------- 13  five go up, five go down
@act(13)
def five_(T):
    cam,e,a,f=eye_(12,T,.25);F=star.five(T);q=lay(dict(cam=cam,focus=5.,K=6.,gsky=.40,famb=(.0050,.0036,.0200),amp=calm_(T)),T,film,contact=False);L=[(p[0],p[1]+.3,p[2],.085,.047,.015) for p in F['pos']];return LP.lay(q,*patterns(T,e),LP.caustic(T,lamps=L,mesh=.13,reach=2.1,strong=float(ss(148.4,145.7,T))))
