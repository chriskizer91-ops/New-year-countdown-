"""THE STAR, the heart of part 1: the rain of stars, the one that does not go out, the eye that gets used to the dark, and the way home.   T is always the second of "Still Water"
     import star
     fam=star.poses(star._other('family'))             the family (models/family), with three things more it can do: knees stoop blow
     q=dict(cam=...,focus=...,K=...,bodies=[...],truck=...)            your moment, as in GUIDE.md
     return star.into(q,T,film)                        lays everything of this file into it.  what you do not want:  rain_= sea_= ours= home= eye= close= False     (close: true water and crystals in shots 2, 4 and 9)
   what the moment already says itself (expo, G, gstar ...) is left alone.   and one by one, when you need to know more:
     star.star(T)     dict: at (where it is), power (1 a good star, .05 a red point), col, glow (light for skin), phase 'sky fall water hands paper flame lantern home', lift (how high the water carries it)
     star.sees(T)     dict: expo gstar gsky amp.   star.sees(T,True): amb and key, the light of the Milky Way on faces: fam.family(...,**star.sees(T,True))
     star.lens(T)     eye, at, angle of the camera.  four shots differ a little from shots.json, OURS says which and why.   star.lens(T,True): the story's own numbers
     star.ends(q,T)   the last thing round a moment, after into(): the first 6.5 seconds come out of STILL, the last 4 go back into it, dot for dot
     star.lamps(T,film)       A Ad U Ud: the lanterns of the five and the 187 others, and shoot: those that are stars already.   star.HANDS says where the five are held, SIZE5 how big they are
     star.cup(b,at,a)         two hands of a Body (fam.bodies_at) as a bowl under a light;   star.hold(b,rim,size,a)  two hands at the rim of a lantern;   then b.limbs(), and look.py's crew() for the rest
     star.warm(bodies,T)      hands round the star: its light comes red through the fingers.  into() does it by itself
   the small lights are painted by a brush of their own, handed over as the truck's (own=): a moment with a truck keeps both.  the engine is not changed
   nothing here is reckoned from the picture before: every second can be drawn at once, in any order.   look.py draws the great moments and measures"""
import sys,os,json,math,ctypes as ct;HERE=os.path.dirname(os.path.abspath(__file__));ENG=os.environ.get('ENGINE',os.path.join(HERE,'..','nightshow','engine'))
if ENG not in sys.path:sys.path.insert(0,ENG)
import numpy as np,cv2
from scipy.interpolate import PchipInterpolator
from scipy.special import j0
from kit import *
from more import rise_out,settle
SHOTS=json.load(open(HERE+'/shots.json'));SONG=Song(HERE+'/song.json');RAIN=np.array(SHOTS[0]['stars']['rows'],float)     # second strength tone x z wave, and where it comes up again: x z
smooth=lambda x:(lambda t:t*t*t*(t*(t*6-15)+10))(np.clip(x,0,1));F32=np.float32
def keys(*k):k=np.array(k,float);p_=PchipInterpolator(k[:,0],k[:,1:]);return lambda t:p_(np.clip(t,k[0,0],k[-1,0]))
def swell(T,t,up=.12,down=.5):
    """a breath of light: 0, 1 at second t, 0 again.  it sets off up seconds earlier, so that it is there on the sound"""
    u=np.asarray(T,float)-t;return np.where(u<0,smooth(1+u/up),np.exp(-np.maximum(u,0)/down)*(1+np.maximum(u,0)/down))
CUTS=[float(s['from']) for s in SHOTS]+[float(SHOTS[-1]['to'])];_path=lambda K:tuple(keys(*[(q[0],*np.atleast_1d(q[k])) for q in K]) for k in(1,2,3));_L=[_path(s['camera']['keys']) for s in SHOTS]
def _stroll(K,t0=94.11,t1=97.,t2=97.92):
    """the same way at an even pace, 1 m/s, and slower over the last second: smoothed between the story's lines the smallest would run before it stops"""
    u=np.linspace(t0,t2,40);x=np.maximum(u-t1,0);w=np.minimum(u,t1)-t0+x-x*x/(2*(t2-t1));w=w/w[-1];return [(t,mix(np.array(K[0][1],float),np.array(K[3][1],float),a),mix(np.array(K[0][2],float),np.array(K[3][2],float),a),K[0][3]) for t,a in zip(u,w)]+[K[-1]]
def _moved(i,de,da):
    """the camera of shot i (from 0), eye and look moved by so much"""
    return _path([(q[0],np.add(q[1],de),np.add(q[2],da),q[3]) for q in SHOTS[i]['camera']['keys']])
OURS={5:_moved(5,(0,-.02,0),(0,-.34,0)),7:_path([(q[0],np.add(q[1],(1.0,0,1.44)),np.add(q[2],(-.1,-.12,-.28)),q[3]) for q in _stroll(SHOTS[7]['camera']['keys'])]),10:_path([(115.59,(6.90,.92,-16.65),(3.537,.80,-16.805),38),(131,(6.36,.85,-17.32),(3.528,.80,-16.834),42),(134,(6.36,.85,-17.32),(3.528,.80,-16.834),42),(136.09,(6.46,.86,-17.32),(3.528,.82,-16.834),42)]),14:_path([(156.81,(8,118,30),(4,0,-14),56),(165.12,(9,165,36),(4,0,-14),56)])}      # four pictures the story's own numbers do not give: only boots and the mirror under them; past the child, not into its back, so that one sees where it goes; nobody without the top of the head; the Milky Way beside the rings
def shot(T):
    """0 for the first shot"""
    return int(np.clip(np.searchsorted(CUTS,T+1e-9,'right')-1,0,len(SHOTS)-1))
_L[7]=_path(_stroll(SHOTS[7]['camera']['keys']))
def lens(T,story=False):
    j=shot(T);e,a,f_=_L[j] if story else OURS.get(j,_L[j]);e=e(T)
    if j==11:                                                                                       # round them in an arc, not along its chord
        k=[math.atan2(q[1][2]+16.941,q[1][0]-3.809) for q in SHOTS[j]['camera']['keys'][:3]];g=k[0]+(k[2]-k[0])*float(ss(136.09,143.3,T));e=V(3.809+3.074*math.cos(g),1.05,-16.941+3.074*math.sin(g))
    return e,a(T),float(f_(T)[0])
def cue(i,w):
    """the second of a cue of shot i (from 1) by name"""
    return [q['t'] for q in SHOTS[i-1]['cues'] if q.get('id')==w]
# ================================================================ our star: where it is, how bright, what colour
LAND=24.30;SPOT=V(4,-.012,-17);BURN=131.97;LET=145.73                                                # it lands; its bed in the salt; it burns; all hands open
SWELLS=[(46.52,.030,.62),(47.75,.013,.55),(49.01,.007,.5)]                                             # waves of the wheels at the place of the star: second, metres, how long
FROM_WHEELS=V(-.92,0,-.39)                                                                             # they come from the truck
_way=keys((LAND,*SPOT),(105.7,*SPOT),(106.6,3.995,-.006,-17),(107.41,3.975,.020,-16.992),(108.7,3.88,.27,-16.962),(110.2,3.816,.455,-16.942),(121.8,3.816,.455,-16.942),(122.73,3.822,.350,-16.944),(123.78,3.816,.269,-16.942),(BURN,3.816,.269,-16.942))
_pow=keys((23.0,.55),(24.2,1.),(26.6,.80),(90.0,.80),(90.75,1.25),(94.,1.),(99.,1.),(107.4,1.10),(111.5,1.05),(115.6,.95),(117.2,.86),(117.95,.68),(119.2,.62),(119.85,.46),(122.7,.36),(123.5,.34),(124.6,.24),(126.4,.105),(127.2,.075),(130.6,.060),(131.35,.030),(BURN-.03,.024))
_beats=[(24.65,.30,.05,.30),(25.01,.24,.05,.3),(25.29,.2,.05,.3),(25.67,.16,.05,.35),(26.04,.12,.05,.4),(29.31,.75,.40,1.1),(33.87,.30,.35,.9),(36.94,.2,.4,1.),(43.76,.2,.4,.9),(45.26,.2,.4,.9),(47.51,.35,.4,.7),(49.70,.45,.12,.16),(49.96,.45,.10,.55),(51.83,.6,.35,.8),(57.88,.2,.2,.5),(59.40,.6,.3,1.1),(63.20,.3,.35,1.),(80.40,.5,.4,1.),(81.91,.4,.4,1.),(90.69,.75,.35,.8),(96.65,.3,.3,.7),
    (97.92,.3,.35,.9),(100.50,.75,.05,.045),(100.62,.75,.05,.045),(100.77,.95,.06,.55),(104.58,.6,.05,.045),(104.70,.6,.05,.045),(104.85,.9,.06,.55),(107.41,.3,.3,.8),(109.19,.15,.3,.8),(112.67,.15,.4,.9),(116.34,.22,.10,.25),(120.36,.16,.07,.16),(120.69,.08,.07,.2),(123.78,.42,.42,.62),(128.892,.30,.42,.34),(129.915,.05,.07,.07),(130.089,.065,.07,.07),(130.254,.055,.07,.07),(130.429,.05,.07,.07),(130.593,.045,.07,.10),(130.927,.13,.12,.16)]           # second, how much brighter, up, down
_hue=[(0.,(1.,.10,.012)),(.05,(1.,.13,.020)),(.12,(1.,.25,.055)),(.26,(1.,.46,.17)),(.45,(1.,.70,.42)),(.68,(.98,.88,.82)),(.95,(.70,.87,1.18)),(2.,(.62,.84,1.28))];_hx=np.array([a for a,_ in _hue]);_hc=np.array([b for _,b in _hue])
hue=lambda p_:np.stack([np.interp(p_,_hx,_hc[:,j]) for j in range(3)],-1)                              # a cooling star goes from ice blue over white and amber to red
def lift(T,x=None,z=None):
    """how high the long waves of the wheels stand at a place"""
    d=0. if x is None else (x-SPOT[0])*FROM_WHEELS[0]+(z-SPOT[2])*FROM_WHEELS[2];return sum(h*np.exp(-((T-t+d/1.7)/(w*.42))**2) for t,h,w in SWELLS)
def star(T):
    """the star that does not go out"""
    p_=float(_pow(T)[0]);b=1.+.030*math.sin(T*1.31)+.020*math.sin(T*2.9+1.)                             # it breathes, always
    w=1. if T<115 else mix(1.,.35,float(ss(115,126,T)))
    p_=p_*b+sum(a*float(swell(T,t,u,d)) for t,a,u,d in _beats if t-u<T<t+9*d);ph='sky'
    if T<LAND:
        u=T-23.10;ph='fall' if u>0 else 'sky';at_=SPOT+fall_(np.array([T-LAND]),1.2,9.5,.55)[0]*[1,1,1];p_*=float(ss(-.02,.35,u))
    elif T<BURN:
        at_=np.array(_way(T));ph='water' if T<106.06 else 'hands' if T<123.3 else 'paper'
        if ph=='water':at_=at_+V(.0025*math.sin(T*1.7)*ring_at(T,4.,-17.)*40,lift(T)+ring_at(T,4.,-17.),0)      # it rides on every wave
        else:h_=float(ss(107.4,110,T));at_=at_+V(.0035*math.sin(T*.9),.0045*math.sin(T*1.25+.6),.003*math.sin(T*.7+2))*h_*float(ss(123.3,122.6,T))
    else:at_=None;ph='flame'
    if ph=='flame':
        L=five(T);at_=L['pos'][0]+V(0,.095*SIZE5[0],0);ph='flame' if T<LET else 'lantern' if T<180.9 else 'home'
        fire=burn(T);return dict(at=at_,power=fire,col=V(1.,.50,.17),glow=np.zeros(3),phase=ph,lift=0.)
    c=hue(p_);inh=float(ss(105.6,106.3,T));return dict(at=at_,power=p_,col=c,glow=c*mix(V(1,1,1),V(1.22,.92,.66),float(ss(98.5,106.5,T)))*p_*mix(.0019,.0026,inh),phase=ph,lift=float(lift(T)))     # on skin it is warmer than it looks, more so once it lies in hands: a face lit white from below is a mask
def burn(T):
    """the fire of the first lantern: a red point in the dark paper, then the deepest drum"""
    if T<118.5:return 0.
    if T<BURN-.035:p_=star_power(T);return float(ss(122.9,123.7,T))*(.02+1.05*p_**1.15)
    u=T-(BURN-.035);return mix(.045,1.,float(smooth(u/.11)))*(1.05+.85*math.exp(-max(u-.1,0)/.42)-.0*u)
def star_power(T):return float(_pow(T)[0])+sum(a*float(swell(T,t,u,d)) for t,a,u,d in _beats if t-u<T<t+9*d)
# ================================================================ the water remembers every star, and any second can be asked for at once
_rho=np.arange(0,96,.08);_kap=np.linspace(.02,5.,190);_J=j0(np.outer(_rho,_kap)).astype(F32);_om=_kap*np.sqrt(np.tanh(.55*_kap)/(.55*_kap));_dk=_kap[1]-_kap[0]
def ripple(s):
    """height of the rings of a dent, by the law of water: distance in widths of the dent, s how far a long wave has run"""
    return -_J@(_kap**3/4*np.exp(-_kap**2/4)*np.cos(_om*s)*np.exp(-.0035*_kap**2*s)*_dk).astype(F32)
_far=np.array([np.linalg.norm(V(r[3],0,r[4])-lens(r[0])[0]) for r in RAIN]);WIDE=.045+.0042*_far;DEEP=.0052*(.55+.45*RAIN[:,1])*(WIDE/.075)**.9;RUN=.95+.030*_far     # far stars make wider rings, else nobody would see them
MORE=[(48.68,2.7,-17.9,.06,.006,1.0),(49.01,5.2,-17.7,.06,.005,1.0),(148.34,4.34,-17.37,.10,.007,.9),(182.515,0.,-13.,.13,.016,1.35)]+[(t,x,z,.07,.007,.9) for q,xs in(((83.18,83.52,83.64,83.94,84.22),-2.5),((87.19,87.58,87.73,87.89,88.38),-2.5),((91.28,91.57,91.84,92.07,92.33),-.62)) for t,(x,z) in zip(q,((-5.5,-15),(-4.7,-15.1),(-3.95,-14.95),(-3.2,-15.05),(xs,-15.55 if xs>-2 else -15.)))]    # rings that no star of the list has made: second x z width depth speed
def rings(T,back=4.5):
    """rows: second x z width depth speed"""
    k=(RAIN[:,0]<=T)&(RAIN[:,0]>T-back)&(RAIN[:,0]<64.4);o=np.stack([RAIN[k,0],RAIN[k,3],RAIN[k,4],WIDE[k],DEEP[k],RUN[k]],1);m=[r for r in MORE if T-back<r[0]<=T];u=np.nonzero((UP_T<=T)&(UP_T>T-back))[0];x_,z_=spots(T)
    return np.concatenate([o]+([np.array(m,float)] if m else [])+([np.stack([UP_T[u],x_[u],z_[u],.10+.0030*UPD[u],.010+.0002*UPD[u],1.1+.02*UPD[u]],1)] if len(u) else []))
def ring_at(T,x,z):
    """height of all rings at one place"""
    h=0.
    for t,X,Z,a,d,c in rings(T):
        r=math.hypot(x-X,z-Z)/a;s=c*(T-t)/a
        if r<s+4 and T>t:h+=d*math.exp(-(T-t)/1.5)*float(np.interp(r,_rho,ripple(s)))
    return h
class Sea:
    """a square of water: corner x z, side, dots.   q.update(sea.at(T)) gives a moment its waves"""
    def __init__(s,x0,z0,size,m=1024):s.a=(x0,z0,size,m);s.G=[np.zeros((m>>l,m>>l,3),F32) for l in range(7)];s.gp=(ct.c_void_p*7)(*[g.ctypes.data for g in s.G]);s.h=np.zeros((m,m),F32);c=size/m;s.x=(x0+(np.arange(m)+.5)*c).astype(F32);s.z=(z0+(np.arange(m)+.5)*c).astype(F32)
    def heights(s,T,more=()):
        x0,z0,S,m=s.a;c=S/m;h=s.h;h[:]=0;R_=rings(T);R_=np.concatenate([R_,np.array(more,float).reshape(-1,6)])
        for t,X,Z,a,d,v in R_:
            u=T-t;w=max(a,1.6*c);R=v*u+4*w;i0,i1=[int(np.clip((q-x0)/c,0,m)) for q in(X-R,X+R)];j0_,j1=[int(np.clip((q-z0)/c,0,m)) for q in(Z-R,Z+R)]
            if u<=0 or i1<=i0 or j1<=j0_:continue
            f_=ripple(v*u/w);f_=f_*(d*math.exp(-u/1.5));r=np.sqrt((s.x[None,i0:i1]-X)**2+(s.z[j0_:j1,None]-Z)**2)*F32(1/(w*.08));k=np.minimum(r.astype(np.int32),len(f_)-2);h[j0_:j1,i0:i1]+=f_[k]+(np.minimum(r-k,1))*(f_[k+1]-f_[k])
        if 44<T<51:h+=lift(T,s.x[None],s.z[:,None]).astype(F32)
        return h
    def at(s,T,more=()):s.heights(T,more);C.slopes(P(s.h),s.a[3],s.a[2]/s.a[3],s.gp,7);return dict(G=s.G,patch=s.a)
_S={}
SQUARE={0:(-34,-64,68,1536),1:(-3,-24,15,1536),2:(-60,-78,75,1536),3:(1,-20,6,1536),4:(-16,-23,26,1536),6:(-14,-36,30,1536),7:(-1,-21,9,1536),8:(1.5,-19.5,5,1024),12:(-9,-29,24,1536),13:(-26,-62,60,1536),14:(-85,-108,178,1536),15:(-16,-34,34,1536)}
def sea(T):
    j=shot(T);b=SQUARE.get(j,(-6,-27,20,1024))
    if j not in _S:_S.clear();_S[j]=Sea(*b)
    return _S[j].at(T)
def _other(name):
    """opens models/<name>/model.py under a name of its own (they are all called model)"""
    import importlib.util as il
    k='model_'+name
    if k not in sys.modules:                                                                        # its own helpers (contact.py, pack.py …) carry names that others have too: each model gets its own, afterwards they are put away again
        d=os.path.realpath(os.path.join(HERE,'..','models',name));own={x[:-3] for x in os.listdir(d) if x.endswith('.py')};had={n:sys.modules.pop(n) for n in own if n in sys.modules};sp=il.spec_from_file_location(k,d+'/model.py');m=il.module_from_spec(sp);sys.modules[k]=m;sys.path.insert(0,d)
        try:sp.loader.exec_module(m)
        finally:sys.path.remove(d);[sys.modules.pop(n,None) for n in own];sys.modules.update(had)
    return sys.modules[k]
_P={}
CLOSE={1:(2.55,-18.55,2.9,1536,3072),3:(2.6,-18.6,2.4,1024,3072),8:(3.05,-18.0,1.9,1024,3072)}
def pool(T):
    """in the shots close to the star: true water over true crystals (models/water), moved by the same waves"""
    j=shot(T)
    if j not in CLOSE:return sea(T)
    sea(T)
    if j not in _P:x,z,S,n,m=CLOSE[j];_P.clear();_P[j]=_other('water').Pool(x,z,S,n,m,breath=.010,clear=.46,salt=1.15,light=1.4)
    return {k:v for k,v in _P[j].at(T,wake=_S[j]).items() if k in('G','patch','near','r0','floor','famb')}
# ================================================================ the rain: every note drops one
def fall_(u,dur,h,slant=.16):
    """where a star is, seen from where it lands, u seconds before (minus) it does"""
    y=h*(1-np.clip(1+np.asarray(u,float)/dur,0,1)**1.45);return np.stack([slant*y,y,-.10*y],-1)
DUR=np.clip(.80+.012*_far,.85,1.35);HIGH=2.0+.30*_far;SHARE=np.clip(.26+.62*RAIN[:,1],0,1.35);TONE=np.clip((RAIN[:,2]-50)/36,0,1)
FALLS=(RAIN[:,5]>0)&(RAIN[:,0]>.5)&(RAIN[:,0]<64.4)                                                   # our own star has its own way; at .14 only the ring; the last nine are drops from the truck
GUIDE=[(t,V(x,-.012,z)) for t,x,z in zip((79.16,79.53,79.66,80.06,80.23),(-14.05,-13.95,-13.80,-13.58,-13.28),(-18.63,-18.53,-18.42,-18.30,-18.18))]                                # five notes, five small lights under the water, from the red boots out of the picture: this way
def rain(T):
    """all stars that fall now or are going out under the water: rows of  place, a moment ago (4 places back along its way), power, colour, seconds since it landed"""
    o=[]
    for i in np.nonzero(FALLS&(RAIN[:,0]-DUR<T)&(RAIN[:,0]+4.6>T))[0]:
        u=T-RAIN[i,0];p_=V(RAIN[i,3],0,RAIN[i,4]);c=mix(V(.80,.90,1.12),V(.60,.82,1.30),TONE[i])
        if u<0:o.append(dict(p=p_+fall_(u,DUR[i],HIGH[i]),tail=p_+fall_(u-np.linspace(0,.20,7),DUR[i],HIGH[i]),power=SHARE[i]*float(ss(-DUR[i],-DUR[i]*.45,u))*.9,col=c,u=u))
        else:
            die=float(ss(4.5,2.2,u));q=SHARE[i]*(.95*math.exp(-u/.13)+.62*math.exp(-u/1.25)*(1+.10*math.sin(T*3.1+i)))*die;o.append(dict(p=p_+V(0,-.012+ring_at(T,*p_[[0,2]]),0),tail=None,power=q,col=c*mix(1,V(.72,.86,1.10),float(ss(0,2.5,u))),u=u))
    for t,p_ in GUIDE:
        if t-.12<T<t+3.4:o.append(dict(p=p_,tail=None,power=.72*float(swell(T,t,.12,.9)),col=V(.66,.86,1.24),u=max(T-t,1e-3)+.4))
    if LAND-1.2<T<LAND:s=star(T);o.append(dict(p=s['at'],tail=SPOT+fall_(T-LAND-np.linspace(0,.22,7),1.2,9.5,.55),power=s['power'],col=s['col'],u=T-LAND,ours=True))
    return o
# ================================================================ the painter of small lights.  B a picture (h w 3) of light, Z how far everything is, c the camera
def _view(X,Z,w,h,cc):n=np.ctypeslib.as_array;f_=ct.POINTER(ct.c_float);return n(ct.cast(X,f_),(h,w,3)),n(ct.cast(Z,f_),(h,w)),cc._obj
def on(c,q):
    """place in the world -> place in the picture, depth, distance"""
    e=np.asarray(q,float)-[c.px,c.py,c.pz];z=e@[c.fx,c.fy,c.fz];zz=np.maximum(z,1e-3);return c.cx+c.f*(e@[c.rx,c.ry,c.rz])/zz,c.cy-c.f*(e@[c.ux,c.uy,c.uz])/zz,z,np.linalg.norm(e,axis=-1)
_N=None
def corona():
    """fine threads round the star: a picture in angle and distance, closed all round"""
    global _N
    if _N is None:
        g=np.random.default_rng(12);a=np.fft.rfft2(g.normal(size=(256,512)));ky=np.fft.fftfreq(256)[:,None]*256;kx=np.arange(257)[None,:];a*=np.exp(-(ky/13.)**2)*(kx/5.)*np.exp(-(kx/9.)**1.2);n=np.fft.irfft2(a,s=(256,512));_N=np.pad((n/n.std()).astype(F32),((1,2),(1,2)),mode='wrap')
    return _N
def _size(c,D,p_):
    """the core in metres: four millimetres near by, and never too small for the eye far away"""
    return (.0036**4+(.0042*(max(D,.05)/3.)**.78)**4)**.25*max(p_,.02)**.16
def spark(B,Z,c,ln,at,p_,col,T,un=False,veil=1.,through=0.,seed=0.,halo=1.):
    """one small light: a fine core, a soft halo that breathes, almost nothing else.  through: 0 free, 1 behind paper"""
    if p_<.002:return
    at=np.asarray(at,float)*([1,-1,1] if un else [1,1,1]);sx,sy,z,D=on(c,at);h,w=B.shape[:2];k=c.f/max(z,.05)
    if z<.06 or not(-400<sx<w+400 and -400<sy<h+400):return
    rc=_size(c,D,p_)*k;co=min(ln.K*abs(1/z-1/ln.focus),ln.maxc);px=h/1080 if h<w else .5;soft=max(rc,.62*px);wide=math.hypot(soft,co*.8);a1,a2,a3=(math.hypot(q*soft+e*px,co*.8) for q,e in((2.0,.4),(6.5,1.),(19.,3.)))
    R=int(min(a3*5.5+co+4,.42*h));x0,x1=max(0,int(sx)-R),min(w,int(sx)+R+1);y0,y1=max(0,int(sy)-R),min(h,int(sy)+R+1)
    if x1<=x0 or y1<=y0:return
    X=(np.arange(x0,x1)+.5-sx).astype(F32)[None];Y=(np.arange(y0,y1)+.5-sy).astype(F32)[:,None];r2=X*X+Y*Y;r=np.sqrt(r2);edge=np.clip((R-r)/(.35*R),0,1);edge=edge*edge*(3-2*edge);z_=Z[y0:y1,x0:x1]
    # how much of it can be seen past fingers and paper
    q=int(max(2,math.ceil(rc+1)));a,b=int(sx),int(sy);W_=Z[max(b-q,0):b+q+1,max(a-q,0):a+q+1];see=float((W_>D-.018).mean()) if W_.size else 1.
    if through>0:see=mix(see,1.,through)
    if co>1.2:core=1/(1+np.exp(np.clip((r-co)/(.16*co+.4),-30,30)));core*=(1+.30*np.clip(r/co,0,1)**4);en=soft*soft/(co*co+soft*soft)
    else:s_=math.hypot(soft,co);core=np.exp(-(r2/(s_*s_*1.15))**(1.0 if soft<2.2 else 1.35));en=(soft/s_)**2*(rc/soft)**.7
    v=min(p_,2.2)**.62;hc=np.asarray(col,float);wh=hc*.42+.58*np.array([1.,.97,1.02])*hc.max() if p_>.3 else hc*mix(1,1.15,p_/.3);dr=c.f/1080/px if h<w else 1.
    n=0.
    if rc>1.1 and co<6:                                                                             # near enough: the halo has threads, and they drift outwards
        th=((np.arctan2(Y,X)/TAU+seed)%1*512).astype(F32);lr=((np.log(r/rc+1)*46-T*9.)%256).astype(F32);n=cv2.remap(corona(),th+1,lr+1,cv2.INTER_LINEAR)*np.clip((r-rc)/(2*rc),0,1)*.075*min(1,(rc-1.1)/1.5)
    br=1+.07*math.sin(T*1.31+seed*9)+.04*math.sin(T*2.3+seed*5);H1=(1+r2/(a1*a1))**-2.0;H2=(1+r2/(a2*a2*br))**-1.75;H3=(1+r2/(a3*a3*br*br))**-2.2;e2=min(1.,(rc/max(co,rc))**2*2) if co>1.2 else 1.
    free=np.clip((z_-(D-.02))*60+.5,0,1) if through<1 else np.ones_like(z_);free=free+(1-free)*.30*see                                  # what stands in front takes the halo away, only the veil in the eye stays
    L=(core*free*(9.*v*en*(1-.80*through)))[...,None]*wh
    g=halo*v*min(1.,.35+.65*(rc/soft))*e2*mix(1,.55,through);L=L+((H1*.62*see+H2*.052*(.25+.75*see))*(1+n)*free*g)[...,None]*(hc*.75+.25*hc.max())+(H3*(.0070*veil*g*(.3+.7*see))*(1+.6*n))[...,None]*hc*[.86,.90,1.10]
    B[y0:y1,x0:x1]+=(L*edge[...,None]).astype(F32)
def tail(B,Z,c,ln,q,p_,col,un=False):
    """the short soft tail behind a falling star"""
    q=np.asarray(q,float)*([1,-1,1] if un else [1,1,1]);sx,sy,z,D=on(c,q);h,w=B.shape[:2]
    if z.min()<.1 or sx.max()<-50 or sx.min()>w+50 or sy.max()<-50 or sy.min()>h+50:return
    s=np.concatenate([[0],np.cumsum(np.hypot(np.diff(sx),np.diff(sy)))])
    if s[-1]<1:return
    rc=_size(c,D[0],p_)*c.f/z[0];px=h/1080 if h<w else .5;co=min(ln.K*abs(1/z[0]-1/ln.focus),ln.maxc);g=math.hypot(max(rc*.62,.5*px),co*.7);x0,x1=max(0,int(sx.min()-3*g-2)),min(w,int(sx.max()+3*g+3));y0,y1=max(0,int(sy.min()-3*g-2)),min(h,int(sy.max()+3*g+3))
    if x1<=x0 or y1<=y0:return
    X=(np.arange(x0,x1)+.5).astype(F32)[None];Y=(np.arange(y0,y1)+.5).astype(F32)[:,None];dx,dy=sx[-1]-sx[0],sy[-1]-sy[0];l2=dx*dx+dy*dy;t=((X-sx[0])*dx+(Y-sy[0])*dy)/l2;d=np.abs((X-sx[0])*dy-(Y-sy[0])*dx)/math.sqrt(l2);tc=np.clip(t,0,1);wd=g*(1-.55*tc);over_=np.where(t<0,t,0)*math.sqrt(l2)
    I=np.exp(-(d/wd)**2-(over_/g)**2)*(1-tc)**1.7*(Z[y0:y1,x0:x1]>D[0]-.1);B[y0:y1,x0:x1]+=(I*(.28*p_**.7*min(1,(rc/g))**.7))[...,None].astype(F32)*(np.asarray(col)*.9+.1)
def _plane(c,h,w,x0,x1,y0,y1,q=None,deep=0.):
    """for every dot of a window: where the look meets the water (and, deep>0, where it then meets the salt).  gives x z distance slant"""
    a=((np.arange(x0,x1)+.5-c.cx)/c.f).astype(F32)[None];b=((c.cy-np.arange(y0,y1)-.5)/c.f).astype(F32)[:,None];d=[c.__getattribute__('f'+k)+a*c.__getattribute__('r'+k)+b*c.__getattribute__('u'+k) for k in 'xyz'];l=1/np.sqrt(d[0]**2+d[1]**2+d[2]**2);dx,dy,dz=(v*l for v in d);t=np.where(dy<-1e-4,c.py/np.maximum(-dy,1e-4),1e6);x=c.px+dx*t;z=c.pz+dz*t
    if deep>0:
        gx=gz=0.;G=q.get('G') if q else None
        if G is not None and len(G)>1:
            X0,Z0,S,m=q['patch'];u=((x-X0)/S*m-.5).astype(F32);v=((z-Z0)/S*m-.5).astype(F32);g=cv2.remap(G[0],u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);gx,gz=g[...,0],g[...,1]
        k=1/1.333;nl=1/np.sqrt(1+gx*gx+gz*gz);nx,ny,nz=-gx*nl,nl,-gz*nl;co=np.clip(-(dx*nx+dy*ny+dz*nz),.02,1);kk=k*co-np.sqrt(1-k*k*(1-co*co));ex,ey,ez=dx*k+nx*kk,dy*k+ny*kk,dz*k+nz*kk;s=deep/np.maximum(-ey,.15);x=x+ex*s;z=z+ez*s
    return x,z,t,-dy
def ring_light(B,c,x,z,u,p_,col,run,a,life=3.6):
    """the light that runs out with a ring, one crest behind the other, thin and even"""
    if not 0<u<life or p_<.02:return
    h,w=B.shape[:2];R=run*u;q=np.linspace(0,TAU,40);sx,sy,d,_=on(c,np.stack([x+(R+3*a)*np.cos(q),0*q,z+(R+3*a)*np.sin(q)],1))
    k=d>.12
    if k.sum()<3:return
    x0,x1=(0,w) if k.sum()<40 else (max(0,int(sx.min())-3),min(w,int(sx.max())+4));y0,y1=(int(max(0,c.cy-c.f*.9)),h) if k.sum()<40 else (max(0,int(sy.min())-3),min(h,int(sy.max())+4))
    if x1<=x0 or y1<=y0:return
    X,Z_,t,cs=_plane(c,h,w,x0,x1,y0,y1);X=X-x;Z_=Z_-z;r=np.sqrt(X*X+Z_*Z_)+1e-6;fp=t/c.f;ex,ez=X-(c.px-x),Z_-(c.pz-z);l=1/np.sqrt(ex*ex+ez*ez+1e-9);al=np.abs(X*ex+Z_*ez)*l/r;foot=fp*np.sqrt((al/np.maximum(cs,.004))**2+1-al*al)*.55
    I=0.
    for j,(b,g) in enumerate(((0.,1.),(1.75,.42),(3.2,.17))):
        q=R-b*a*(1+.25*u)
        if q<=0:continue
        wd=a*(.34+.10*u);s=np.sqrt(wd*wd+foot*foot);I=I+g*(wd/s)*np.exp(-((r-q)/s)**2)
    an=np.arctan2(Z_,X);I=I*(p_**.75*.060*math.exp(-u/(.22*life))*float(ss(life,life*.67,u))*min(1.,u/.05)/(1+R*.12*min(1,.06/a))*(.62+.22*np.sin(3*an+x*7+u)+.16*np.sin(7*an-x*5-u*2)+.12*np.sin(17*an+x*11+u*3)));B[y0:y1,x0:x1]+=np.where(cs>1e-4,I,0)[...,None].astype(F32)*np.asarray(col,F32)
def bed(B,q,c,at,p_,col,T,size=.55,un=False):
    """what the star does to the salt it lies on: a small pool of light, brightest in the middle, then the second ring that water makes of a light inside it, and every crystal with a bright and a dark side"""
    h,w=B.shape[:2];sx,sy,z,D=on(c,V(at[0],0,at[2]))
    if z<.1 or p_<.004:return
    k=c.f/z;R=min(size*k,1.2*w);v=max(abs(c.py)/D,.02);x0,x1=max(0,int(sx-R)),min(w,int(sx+R)+1);y0,y1=max(0,int(sy-R*v*1.5-4)),min(h,int(sy+R*min(v*2.6,1.3)+5))
    if x1<=x0 or y1<=y0:return
    d=.020;X,Z_,t,cs=_plane(c,h,w,x0,x1,y0,y1,q,d if D<9 else 0.);dx,dz=at[0]-X,at[2]-Z_;r=np.sqrt(dx*dx+dz*dz)+1e-6;up=.017;fp=t/c.f
    I=.30*(up*up/(r*r+up*up+(fp*.6)**2))**1.25+.020/(1+(r/.085)**2)**1.35;t0=.040;ri=ss(t0*.72,t0*1.22,r)*np.exp(-np.maximum(r-t0,0)/.045);I=I+.034*ri
    N=q.get('near');rel=1.;al=.52
    if D<9:
        if N is not None:x_,z_,S,_=q['patch'];n=N['fn'];F_=N['floor'][:n*n*4].reshape(n,n,4);g=cv2.remap(F_,((X-x_)/S*n-.5).astype(F32),((Z_-z_)/S*n-.5).astype(F32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);al,gx,gz=g[...,3],g[...,1],g[...,2]
        else:M=_salt();n=M.shape[0];g=cv2.remap(M,((X/20*n-.5)%(n-1.01)).astype(F32),((Z_/20*n-.5)%(n-1.01)).astype(F32),cv2.INTER_LINEAR);al,gx,gz=g[...,0],g[...,1]*.8,g[...,2]*.8
        cot=np.minimum(r/up,5.);rel=np.clip(1-(gx*dx+gz*dz)/r*cot,.10,2.6)/(1+.10*cot)
    F_=q.get('r0',.5);F_=F_+(1-F_)*np.clip(1-cs,0,1)**3.2;e=np.clip((size-r)/(.4*size),0,1);I=I*al*rel*e*e*(1-F_)*q.get('floor',1.)**.5*(1.9*p_**.80);B[y0:y1,x0:x1]+=np.where(cs>1e-4,I,0)[...,None].astype(F32)*np.asarray(col*np.array([.92,1.,1.04]),F32)
_SA=None
def _salt():
    global _SA
    if _SA is None:_SA=np.ascontiguousarray(np.load(BUILD+'salt.npy',mmap_mode='r'),F32)
    return _SA
# ================================================================ the lanterns: five from the family, and every star that fell
G_=np.random.default_rng(188);M_=len(RAIN);K_=np.arange(M_);WAVE=RAIN[:,5].astype(int);WAVES={1:148.522,2:150.06,3:152.65,4:154.21,5:156.81};HX,HZ=RAIN[:,6].copy(),RAIN[:,7].copy()
_rk=np.zeros(M_)                                                                                       # in every wave the first ones come on the drum, the others hurry after them
for w_ in WAVES:k_=np.nonzero(WAVE==w_)[0];_rk[k_[np.argsort(G_.random(len(k_)))]]=np.arange(len(k_))/len(k_)
UP_T=np.array([WAVES.get(w,999.) for w in WAVE])+.42*_rk**1.6;UPD=np.hypot(HX-4.4,HZ+11.);OUT_=np.hypot(HX-4,HZ+17)
SZ=np.interp(OUT_,[4,12,24,42,70],[.50,.62,.82,1.0,1.25])*G_.uniform(.94,1.06,M_);RISE=(1.6+.045*OUT_)+(2.6+.085*OUT_)*((K_*.6180340)%1);VUP=G_.uniform(.95,1.3,M_);PHI=G_.uniform(0,TAU,(4,M_));TINT=mix(np.array([[1.,1.02,1.10]]),np.array([[1.,.93,.80]]),G_.random((M_,1)))
RX,RZ=HX.copy(),HZ.copy()                                                                               # seen from above every wave is a ring round the five: the same lanterns, but as evenly as people would stand
for w_,r_ in((1,5.),(2,12.),(3,24.),(4,42.),(5,70.)):k_=np.nonzero(WAVE==w_)[0];a_=np.arctan2(HZ+17,HX-4)[k_];o_=np.argsort(a_);n_=len(k_);t_=np.empty(n_);t_[o_]=np.arange(n_)*TAU/n_;t_+=float(np.angle(np.exp(1j*(a_-t_)).mean()))+G_.uniform(-.24,.24,n_)*TAU/n_;q_=r_*G_.uniform(.955,1.045,n_);RX[k_]=4+q_*np.cos(t_);RZ[k_]=-17+q_*np.sin(t_)
def spots(T):return (RX,RZ) if 156.809<T<165.119 else (HX,HZ)
MOVED=V(-5.5,0,19.4)                                                                                   # in the last shot the whole set stands elsewhere
WHO5=['smallest','child','teen','mother','father'];LIT=np.array([BURN,136.091,137.652,140.226,144.362]);HOME5=np.array([180.90,178.868,177.711,176.02,175.626]);TINT5=np.array([[1.,1.,1.],[1.,.97,.90],[1.,1.05,1.2],[1.,1.02,1.1],[1.,.95,.86]])
HANDS=dict(smallest=keys((118.2,3.93,.50,-16.52),(121.4,3.93,.47,-16.52),(122.7,3.83,.29,-16.88),(123.78,3.816,.235,-16.942),(LET,3.816,.235,-16.942)),child=(3.725,.20,-17.237),teen=(4.171,.532,-16.404),mother=(3.806,.458,-17.559),father=(3.785,.36,-16.581))      # the middle of the rim of each lantern while it is held: a place, or a function of T
SIZE5=np.array([.36,.40,.46,.46,.46])                                                             # reckoned so that between 136 and 145.7 no lantern stands before a face; the smallest one has the smallest
OVER=np.array([(4.25,3.0,-18.2),(2.9,2.2,-17.6),(6.0,2.4,-17.9),(5.2,3.3,-19.0),(3.4,3.7,-19.4)]);AHEAD=np.array([(-.7,3.3,-6.2),(-2.7,3.0,-8.0),(2.4,4.5,-10.5),(.9,5.6,-9.0),(3.6,3.4,-8.5)])
def five(T):
    """the lanterns of the family: smallest, child, teen, mother, father.  dict pos (rim) size fire there"""
    k=np.arange(5);u=max(T-LET,0.)
    if T<148.52:
        p_=np.array([np.asarray(q(T) if callable(q) else q,float) for q in(HANDS[w] for w in WHO5)]);p_=p_+np.outer((u-.8*(1-math.exp(-u/.8)))*np.array([.90,.84,.82,.80,.86]),[0,1,0])+(p_-V(4,0,-17))*[1,0,1]*.10*u
    elif T<165.12:p_=OVER+np.outer((T-148.52)*np.array([.26,.22,.25,.28,.24]),[0,1,0])
    else:p_=AHEAD+np.outer((T-165.12)*.10*(1+0*k),[0,1,0])
    sw=.018+.05*float(ss(LET,LET+3,T));p_=p_+sw*np.stack([np.sin(T*.7+k*1.9),.6*np.sin(T*.9+k*2.3),np.cos(T*.6+k*1.3)],1)*float(ss(LET-.3,LET+2,T)) if T>LET-.3 else p_
    f_=np.array([burn(T)]+[float(ss(t-.06,t+.10,T))*(1.+.55*math.exp(-max(T-t-.1,0)/.40)) for t in LIT[1:]]);th=np.array([ss(118.45,118.95,T)]+[ss(t-2.0,t-1.4,T) for t in LIT[1:]],float);return dict(pos=p_,size=SIZE5,fire=f_,there=th)
def crowd(T):
    """the 187 others: pos (rim), size, fire, how much is there; before they come out they are lights that rise under the water"""
    u=T-UP_T;x_,z_=spots(T);y=np.where(u<0,VUP*u*(1.35-.35*np.exp(u)),RISE*(1-np.exp(-np.maximum(u,0)*VUP/RISE)));a=.10+.012*np.minimum(OUT_,30);p_=np.stack([x_+a*np.sin(T*.43+PHI[0]),y+.35*a*np.sin(T*.6+PHI[1])*ss(0,3,u),z_+a*np.cos(T*.37+PHI[2])],1)
    if T>=165.12:p_=p_+MOVED
    fl=1+.75*np.exp(-np.maximum(u,0)/.5)*(u>0);th=(WAVE>0)&(u>-2.9);return dict(pos=p_,size=SZ,fire=.98*fl,there=th.astype(float),u=u)
# ---------------------------------------------------------------- which star each of them is
_C={};LAST=165.12;END=184.6
def catalog(stage,turn=.889):
    """188 stars of the painter's own sky, one for each that falls: they leave the sky when they fall, and get their old place back.  and four more, on which the lanterns of the other four settle"""
    if 'i' in _C:return _C
    st=stage.star_list(turn,0.,1080);d=st[:,:3].astype(float).copy();b=stage.st0.mean(1)*np.clip(st[:,3:6].sum(1)/np.maximum(stage.st0.sum(1),1e-9),0,2);e,a,f_=np.array([0,2.6,0.]),np.array([0,4.,-60]),540/math.tan(math.radians(24));F=(a-e)/np.linalg.norm(a-e);U_=np.array([0,F[2]*-1,F[1]*1.]);U_/=np.linalg.norm(U_);z=d@F;x=np.where(z>.1,960+f_*d[:,0]/np.maximum(z,.1),-1);y=np.where(z>.1,540-f_*(d@U_)/np.maximum(z,.1),-1)
    ok=(x>70)&(x<1850)&(y>40)&(d[:,1]>math.sin(math.radians(3.2)));lo=stage.sk2;u=((np.arctan2(d[:,2],d[:,0])/TAU+turn)%1*512).astype(int)%512;v=np.clip(np.sqrt(stage.el)*64,0,63).astype(int);way=lo[v,u].sum(1);way=ss(np.percentile(way[ok],25),np.percentile(way[ok],92),way);sc=b*(.25+1.6*way)*ok;pick=[]
    for i_ in np.argsort(-sc)[:4000]:
        if all((x[i_]-x[j])**2+(y[i_]-y[j])**2>26**2 for j in pick):pick.append(i_)
        if len(pick)==M_+4:break
    pick=np.array(pick);n0=int(np.argmax(b[pick]*(np.abs(x[pick]-1000)<230)*(np.abs(y[pick]-215)<120)));ours=pick[n0];rest=np.delete(pick,n0);mine=np.nonzero(WAVE==0)[0][0]
    # their own five go to five good places, near one another
    q=np.argsort(np.hypot(x[rest]-x[ours],y[rest]-y[ours])-420*np.sqrt(b[rest]/b[rest].max()));four=rest[q[:4]];rest=rest[q[4:]];xs,ys=x,y
    _C.update(d=d,x=x,y=y,ours=ours,four=four,rest=rest,b=b);_plan(stage,mine);return _C
def _plan(stage,mine):
    """who goes home when, and to which star: the far ones first, half of them by 171.40, the last of the crowd on 174.54"""
    from scipy.optimize import linear_sum_assignment
    ev=sorted([(t,s*w) for L,w in((SONG.kick,2.6),(SONG.clap,1.2),(SONG.note,1.)) for t,s in L if 166.1<=t<=174.56 and s>.55]);t=np.array([a for a,_ in ev]);s=np.array([b**1.5 for _,b in ev]);i=np.nonzero(WAVE>0)[0];n=len(i);half=t<171.45;c=np.zeros(len(t))
    c[half]=s[half]/s[half].sum()*n*.5;c[~half]=s[~half]/s[~half].sum()*n*.5;cn=np.floor(np.cumsum(c)+1e-6).astype(int);cn[-1]=n;tm=np.empty(n);a=0
    for t_,b in zip(t,cn):m=b-a;tm[a:b]=t_+.38*(np.arange(m)/max(m,1))**1.3 if t_<174.4 else 174.538-.12*np.arange(m)[::-1]/max(m,1);a=b
    P0=np.stack([HX,RISE+1.,HZ],1)+MOVED;e=lens(LAST)[0];v=P0-e;D=np.linalg.norm(v,axis=1);front=-v[:,2]/D;L=i[np.argsort(-(np.log(D[i])+1.5*np.clip(front[i],-1,.75)+.55*np.random.default_rng(5).random(n)))]
    ARR=np.full(M_,np.nan);ARR[L]=np.sort(tm);goal=np.full(M_,-1);w=1/np.clip(ARR[L]-LAST,.8,7);dr=v[L]/D[L][:,None];dr[:,1]=np.maximum(dr[:,1],.05);dr/=np.linalg.norm(dr,axis=1)[:,None]
    r,k=linear_sum_assignment(np.arccos(np.clip(dr@_C['d'][_C['rest']].T,-1,1))**2*w[:,None]);goal[L[r]]=_C['rest'][k];goal[mine]=_C['ours'];ARR[mine]=HOME5[0];_C.update(goal=goal,ARR=ARR,mine=mine,goal5=np.concatenate([[_C['ours']],_C['four']]))
GONE=np.where(FALLS,RAIN[:,0]-DUR,np.maximum(RAIN[:,0]-1.,.2));GONE[WAVE==0]=23.10-.25                                 # when each star leaves the sky
def way(T,S_,sz,goal,t0,t1,lift_=.16,late=1.):
    """from a lantern over the water to a star: S_ where it hangs (n,3), sz how big, goal its star, t0 t1 the second it sets off and the second it is there.  gives places"""
    far=1300*sz;e=lens(T)[0];x=np.clip((T-t0)/(t1-t0),0,1);x=.35*x+.65*x*x*(3-2*x);x=(1-(1-x)**1.25)**late;w=np.expm1(6.4*x)/np.expm1(6.4);P_=S_+(e+_C['d'][goal]*far[:,None]-S_)*w[:,None];P_[:,1]+=lift_*far*w*(1-w)**5;return P_
def points(T,P_,sz,fire,tint,goal,arr,sky,more=1.,merge=False):
    """a lantern that is only three dots high turns into a point of light, and the point into its star.  sky: rows of the painter's stars, as bright as they are now.  gives how much lantern is left, and rows for shoot=
       merge: the star was there all the time, the lantern only settles on it"""
    e,_,fv=lens(T);v=P_-e;D=np.linalg.norm(v,axis=1);hp=540/math.tan(math.radians(fv/2))*sz*.86/D;x=np.asarray(ss(2.4,1.25,hp));y=np.asarray(ss(1.45,.86,hp));u=np.maximum(T-arr,0);calm=float(ss(END-.1,END-2.4,T));st=sky[goal];lum=np.maximum(st[:,3:6].sum(1),.004)*more
    near_=np.sqrt((.21*hp**2*fire)**2+(0. if merge else 1.)*lum**2);there=lum*((0. if merge else 1.)+3.4*np.exp(-u/1.5)*calm);f_=np.exp(mix(np.log(np.maximum(near_,1e-6)),np.log(np.maximum(there,1e-6)),y));cool=mix(1.,y*(.1+.9*np.clip(u/3.2,0,1)),calm)[:,None];c=np.array([[1.,.47,.13]])*tint
    col=c/c.sum(1,keepdims=True)*(1-cool)+st[:,3:6]/np.maximum(st[:,3:6].sum(1,keepdims=True),1e-9)*cool;return 1-x,np.concatenate([v/D[:,None],col*(f_*x)[:,None],mix(np.maximum(.28*np.minimum(hp,3.),st[:,6]),st[:,6],y)[:,None]],1)
NOBODY=[(146.95,3.86,-15.61),(147.14,2.91,-16.28),(147.46,3.70,-17.64),(147.66,4.61,-15.19),(147.82,2.52,-18.59),(147.99,4.45,-16.47),(148.18,4.34,-17.37)]                  # strange lights, deep under the reflection of the five: second x z
BELLS=[(t,s) for t,s in SONG.note if 156.9<t<165.1 and s>.6];BELL_AT=np.random.default_rng(77).choice(np.nonzero(WAVE>1)[0],len(BELLS),replace=False)
def blur(T):
    """how soft the sky is in the story's own lens (dots in 1080p)"""
    c=SHOTS[shot(T)]['camera'];f_=c['focus'] if isinstance(c['focus'],(int,float)) else 1.;return min(c['K']*abs(1/3000-1/f_),70.)
def stand_out(stage,T):
    """the stars that will fall are the brightest of this sky: they open with the first notes, and are again like all others in the fixed picture at the end"""
    if 'more' not in _C:b=_C['b'][_C['goal']];f_=.26+.30*np.random.default_rng(4).random(M_)**2;f_[_C['mine']]=1.7;_C['more']=1+np.maximum(b.max()*f_/np.maximum(b,1e-9)-1,.8)
    return 1+(_C['more']-1)*float(ss(.1,6.,T)*ss(END-.15,END-3.2,T))
def lamps(T,film):
    """all lanterns of this second as rows for the painter (A Ad U Ud), and what has turned into light: shoot (stars), partsU (lights under the water), parts (drops from their rims)"""
    s=film.S;cat=catalog(s);sky=s.star_list(.889,T,s.H).copy();sky[:,3:6]*=.055*sees(T)['gstar'];more=stand_out(s,T);g=1-np.asarray(ss(GONE,GONE+.35,T));shoot=[];F=five(T);W_=crowd(T);k=np.nonzero(W_['there']>0)[0] if T>144 else np.zeros(0,int);e=lens(T)[0];k5=np.arange(5)
    P5,s5,f5,t5=F['pos'],F['size'],F['fire'],F['there'];Pc,sc,fc,u=(W_[n][k] for n in('pos','size','fire','u'));o={}
    for j,(t,_) in enumerate(BELLS):                                                                # high bells: each makes one lantern brighter, now here, now there
        if t-.2<T<t+3:fc=fc*(1+1.1*float(swell(T,t,.14,.45))*(k==BELL_AT[j]))
    if T>=LAST:
        v_=T-LAST;big=.55*v_-.5*(1-math.exp(-v_/.9));arr=cat['ARR'][k];t0=np.maximum(arr-np.clip(1.2+(arr-LAST)*.62,1.2,5.6),LAST+.02);Pc=Pc+np.array([[0,1.,0]])*big;Pc[:,1]+=np.where((Pc[:,2]>4)&(np.abs(Pc[:,0])<5),1.2+2.2*float(ss(LAST,LAST+2,T)),0);Pc=way(T,Pc,sc,cat['goal'][k],t0,arr);P5=way(T,P5,s5,cat['goal5'],HOME5-np.array([3.6,4.6,4.4,4.2,4.2]),HOME5,.10,1.3)
        lc,r=points(T,Pc,sc,fc,TINT[k],cat['goal'][k],arr,sky,more[k]);shoot.append(r);l5,r=points(T,P5[1:],s5[1:],f5[1:],TINT5[1:],cat['goal5'][1:],HOME5[1:],sky,1.,True);shoot.append(r);l0,r=points(T,P5[:1],s5[:1],f5[:1],TINT5[:1],cat['goal5'][:1],HOME5[:1],sky,more[cat['mine']]);r[:,3:6]*=1+1.6*float(swell(T,183.029,.22,.40))*float(ss(END-.05,END-.5,T));shoot+=[r]+[np.concatenate([r[:,:3],r[:,3:6]*a,np.full((1,1),b)],1) for a,b in((.55,1.9),(.40,4.6),(.22,11.))];l5=np.r_[l0,l5]      # our star twinkles once more, above and in the water
    else:lc=np.ones(len(k));l5=np.ones(5)
    c=sky[cat['goal']].copy();c[:,3:6]*=(g*more-1)[:,None];shoot.append(c);L_=np.concatenate(shoot);L_[:,6]=np.sqrt(L_[:,6]**2+(blur(T)*s.H/1080*.5)**2);o['shoot']=L_                                            # the stars that have fallen are missing in the sky
    if T<118.4:return o
    P_=np.concatenate([P5,Pc]);sz=np.r_[s5*(.35+.65*t5),sc]*(1.7 if 156.809<T<165.119 else 1.);fi=np.r_[f5+.05*float(ss(BURN,122.8,T))*(t5>0)*(k5==0)+.07*t5*(k5>0)*np.clip(1-f5*2,0,1),fc];sh=np.r_[l5*(t5>.01),lc];kk=np.r_[k5,5+k];ti=np.r_[TINT5*np.where(k5[:,None]==0,mix(np.array([[1.,1.,1.]]),np.array([[.75,2.1,8.]]),float(ss(124.2,122.6,T))),1.),TINT[k]];q=np.r_[np.full(5,9.),u];D=np.linalg.norm(P_-e,axis=1);v=(sh>.003)&(P_[:,1]>-1.05*sz)&(D>.75*sz)
    if v.any():
        a=.05*float(ss(LET,LET+3,T));A=lantern_rows(P_[v],yaw=kk[v]*2.4+.05*T,tilt=(a*np.sin(T*.8+kk[v]*1.7),a*np.sin(T*.67+kk[v]*2.9)),size=sz[v],fire=fi[v],flick=(np.sin(T*9+kk[v]*1.7)*.6+np.sin(T*14.3+kk[v])*.4)*np.minimum(fi[v],1),seed=kk[v]*.618%1,tint=ti[v],up=(.010,.009,.026),fade=sh[v],side=1.,wet=np.clip(1-q[v]/3,0,1)*(kk[v]>4));U_=mirror(A);U_[:,LI['side']]=-1.;U_[:,1]+=2*e[1]*np.asarray(ss(140,420,D[v]))      # far away its picture in the water is already that of a star
        y=P_[v][:,1];S_=A[y<.02].copy();S_[:,LI['side']]=-1.;S_[:,LI['fade']]*=np.asarray(ss(-1.,-.15,S_[:,1]));out=y>-.98*sz[v];o.update(A=A[out],U=np.concatenate([U_[out],S_]));o['Ad']=np.full(len(o['A']),-1);o['Ud']=np.full(len(o['U']),-1)
    if 156.809<T<165.119:                                                                           # so high up a lantern is a point of gold with a shine round it
        p_=P_[v]+np.outer(sz[v],[0,.45,0]);c=np.array([[1.,.52,.16]])*ti[v]*fi[v][:,None];o['parts']=np.concatenate([np.concatenate([p_,p_+[0,1e-3,0],np.full((len(p_),1),r_),c*l_,np.zeros((len(p_),1))],1) for r_,l_ in((.34,.60),(.95,.075),(2.4,.012))])
        m_=P_[v]*[1,-1,1]+np.outer(sz[v],[0,.25,0]);o['partsU']=np.concatenate([m_,m_+[0,1e-3,0],np.full((len(m_),1),.30),c*.42,np.zeros((len(m_),1))],1)
    b=np.nonzero((u<.5)&(Pc[:,1]<.1))[0]
    if len(b):                                                                                      # lights that nobody lit, deep under the mirror
        p_=Pc[b].copy();p_[:,1]=np.minimum(p_[:,1]+.25*sc[b],-.02);dp=-p_[:,1];g_=np.asarray(ss(-2.9,-1.7,u[b])*ss(.5,.05,u[b]))*np.exp(-dp*.45);d_=np.linalg.norm(p_-e,axis=1);g_=g_*(1-(1-np.clip(np.abs(p_[:,1]-e[1])/d_,0,1))**5)/(1+d_/60)
        o['partsU']=np.concatenate([np.concatenate([p_,p_+[0,1e-3,0],(np.maximum(r_,.0011*d_*r_/.035)*(1+.5*dp))[:,None],np.array([[1.,.52,.17]])*TINT[k][b]*(l_*g_)[:,None],np.zeros((len(b),1))],1) for r_,l_ in((.035,2.6),(.11,.34),(.32,.045))])
    if 146.8<T<148.522:
        p_=np.array([(x,-2.6+(2.1+.35*(j==6))*float(ss(t-.6,149.2-.5*(j==6),T)),z) for j,(t,x,z) in enumerate(NOBODY)]);g_=np.array([float(ss(t-.12,t+.10,T))*(1+.8*float(swell(T,t,.1,.3))) for t,_,_ in NOBODY])*np.exp(p_[:,1]*.40);L=[np.concatenate([p_,p_+[0,1e-3,0],(r_*(1-.22*p_[:,1]))[:,None],np.array([[1.,.60,.24]])*(l_*g_)[:,None],np.zeros((7,1))],1) for r_,l_ in((.022,2.6),(.075,.30),(.24,.040))];o['partsU']=np.concatenate(L+([o['partsU']] if 'partsU' in o else []))
    if 148.4<T<156.809:o['parts']=drips(T,k,Pc,sc,u)
    return o
def drips(T,k,Pc,sc,u):
    """a few drops run off the rim of each new lantern, gold from inside"""
    o=[np.zeros((0,11))];n=9
    for j in np.nonzero((u>.25)&(u<2.6)&(OUT_[k]<30))[0]:
        i=k[j];g=np.random.default_rng(int(i)+900);t=.25+1.7*g.random(n)**1.5;w=u[j]-t;a=g.uniform(0,TAU,n);y=RISE[i]*(1-np.exp(-t*VUP[i]/RISE[i]))-4.9*w*w;q=(w>0)&(y>.01);r=.27*sc[j];p_=np.stack([Pc[j,0]+r*np.cos(a),y,Pc[j,2]+r*np.sin(a)],1)[q];z=p_+np.stack([0*a,9.8*w*.009,0*a],1)[q]
        o.append(np.concatenate([p_,z,np.full((len(p_),1),.0045),np.tile([[.42,.20,.065]],(len(p_),1)),np.full((len(p_),1),.08)],1))
    return np.concatenate(o)
# ================================================================ the eye that gets used to the dark
_eye=keys((0,6.2,.80,.50,0.),(17,6.2,.80,.50,0.),(27,6.35,.86,.50,.15),(50.5,6.3,.80,.48,.20),(58.65,6.2,.80,.48,.20),(60.5,6.75,1.12,.55,.6),(63.0,7.2,1.50,.62,1.),(82.95,7.3,1.5,.62,1.),(94,7.5,1.5,.62,1.),(111.5,7.5,1.45,.60,1.),(122,7.6,1.4,.58,1.),(131.96,7.6,1.4,.58,1.),(133.,6.4,1.15,.54,.8),(148.5,6.3,1.05,.52,.5),(164.9,6.3,1.0,.51,.4),(165.2,6.3,1.0,.51,1.2),(170.2,6.3,1.0,.52,1.5),(171.2,6.3,1.0,.56,1.5),(181.5,6.25,.92,.55,.1),(END,6.2,.80,.50,0.),(185,6.2,.80,.50,0.))      # second: expo gstar gsky, and how much the eye sees on dark things
DRUM=SONG.kick[SONG.kick[:,1]>=1.2]
def breath(T):
    """the mirror breathes on the deep drums, always as a swell"""
    return min(1.,sum(min(s,2.)/2*float(swell(T,t+.10,.30,.45)) for t,s in DRUM if t-.4<T<t+4))
def sees(T,people=False):
    """what the eye makes of the night at this second.  people=True: only what a body wants (amb, key)"""
    x,s_,k,w=[float(a) for a in _eye(T)];still=float(ss(2.,4.,T)*ss(END,END-1.5,T))
    if people:c=float(ss(99.,99.3,T)*ss(BURN+.3,BURN-.1,T));return dict(amb=.75+1.1*w,key=(mix(-.25,.62,c),mix(.80,.74,c),mix(.55,-.25,c),mix(.030,.052,c)*w,mix(.036,.046,c)*w,mix(.062,.066,c)*w))      # close to the star the sky lights the faces from above and in front, else only their chins are there
    if shot(T)==14:s_,k=s_*1.9,k*2.3                                                             # from above the water is nothing but sky
    return dict(expo=x,gstar=s_,gsky=k*(1+still*.10*(SONG.lvl('mid',T)-.35)),amp=.0008+.0032*breath(T)*still*(.35 if 97.5<T<136 or T<18 else 1.))
def ends(q,T):
    """the first and the last seconds of the part: out of STILL and back into it (more.py), dot for dot the picture that the other parts begin and end with"""
    return rise_out(q,T,3.,6.5,things=(0,.2)) if T<18.29 else settle(q,T,180.9,184.4,things=(182.6,184.4)) if T>=165.12 else q
# ================================================================ hands
def poses(fam):
    """teaches the family what this part needs.   fam: models/family/model.py
       knees: over kneel, both knees down.   stoop: over those two, the trunk goes down over a light in the water, the face stays to be seen.   blow: a small nod, lips and brows"""
    v=lambda *a:np.radians(np.array(a,float))
    def P_knees(w,T,k):return dict(fL=V(-.005,0.,-.445,0,v(66)[0]),qL=V(.14,-.55,1.))
    def P_stoop(w,T,k):a=.010*math.sin(T*.9);return dict(hip=V(a,-.555,.135),rh=v(45,0,1),rw=v(24,0,0),rc=v(14,0,0),rn=v(-20,0,0),rd=v(-32,2*math.sin(T*.6),3),gz=v(-20,0),br=1.)
    def P_blow(w,T,k):return dict(rn=v(9,0,0),rd=v(2,0,0),sm=.0,br=.9)
    fam.POSES.update(knees=P_knees,stoop=P_stoop,blow=P_blow);return fam
def hold(b,rim,size=.5,a=1.):
    """both hands of a Body at the rim of a lantern: rim the middle of it, in the world"""
    hs=b.d['hs'];r=b.own(rim);q=.235*size
    for j,sg in(('L',1),('R',-1)):
        hd=V(-sg*.30,.05,1.);hd/=np.linalg.norm(hd);bk=V(sg*.80,-.58,-.05);bk-=hd*(bk@hd);bk/=np.linalg.norm(bk);md=V(sg*.985,.17,0);md-=hd*(md@hd);md/=np.linalg.norm(md);p_=b.world(r+V(sg*q,.012,-.045)-hd*.085*hs+bk*.014*hs)
        b.give(j,p_,float(ss(0,.62,a)),b.Y@hd,b.Y@md);b.give(j,p_,float(ss(.52,1.,a)),b.Y@hd,b.Y@bk)      # by way of the thumb upwards: in one go the wrist would roll the long way round, three quarters of a turn, and tear the sleeve
        b.o['k'+j]=mix(np.asarray(b.o['k'+j],float),V(.40,.44,.48,.52,.30,.05),a);b.o['p'+j]=mix(np.asarray(b.o['p'+j],float),V(sg*.75,-.8,-.6),a)
    return b
def cup(b,at_,a=1.,open_=0.,dip=0.):
    """both hands of a Body as a bowl under a light: the little fingers touch, the palms look up.  a: how far they have come, open_ 0..1 flat and apart again, dip 1: the fingers point down into the water.   then b.limbs() once, and b.skin()"""
    hs=b.d['hs'];Y=b.Y;at_=np.asarray(at_,float)
    for j,sg in(('L',1),('R',-1)):
        hd=V(-sg*mix(.40,.05,open_),mix(mix(.26,-.95,dip),.0,open_),1.);hd/=np.linalg.norm(hd);bk=V(sg*mix(.52,.12,open_),-1.,-.12);bk-=hd*(bk@hd);bk/=np.linalg.norm(bk);p_=at_+Y@(V(sg*mix(.030,.052,open_)*hs,-.030*hs,0)-hd*.088*hs+bk*.012*hs);b.give(j,p_,a,Y@hd,Y@bk);b.o['k'+j]=mix(np.asarray(b.o['k'+j],float),V(.46,.50,.54,.58,.42,-.25)*(1-open_)+V(.12,.14,.16,.2,.1,.2)*open_,a);b.o['p'+j]=mix(np.asarray(b.o['p'+j],float),V(sg*.8,-.55,-.7),a)
    return b
def warm(bodies,T):
    """hands round the star: every spot of skin glows as red as the light that comes through it.  thin fingers let most of it pass"""
    s=star(T);k=float(ss(104.4,106.1,T)*ss(125,123.4,T))*min(s['power'],1.3)
    if k<=0 or not bodies:return bodies
    from scipy.spatial import cKDTree
    o=[]
    for b in bodies:
        V_=b['V'];d=V_[:,:3]-s['at'];r=np.sqrt((d*d).sum(1));i=np.nonzero((V_[:,9]==0)&(r<.20))[0]
        if not len(i):o.append(b);continue
        r=r[i];u=d[i]/r[:,None];face=-(V_[i,3:6]*u).sum(1);inn=face>.05;V2=V_.copy();M2=np.concatenate([b['M'],b['M'][:1]]).copy();M2[-1,8:11]=(1.,.115,.022);th=np.full(len(i),.03)
        if inn.sum()>8:q,j=cKDTree(u[inn]).query(u,k=6);ri=r[inn][j];ri=np.where((q<.16)&(ri<r[:,None]+.004),ri,9.).min(1);th=np.where(ri<9,r-ri,.004)      # how much hand lies between the light and this spot
        e=k*np.where(inn,.45*np.clip(face,0,1)*.0016/(r*r+.03**2),np.exp(-(np.clip(th,.002,.06)-.002)/.0115)*.00092/(r*r+.028**2))*np.clip((.20-r)/.09,0,1);V2[i,9]=len(M2)-1;V2[i,13]=e;o.append(dict(b,V=np.ascontiguousarray(V2),M=np.ascontiguousarray(M2)))
    return o
# ================================================================ all of it into one moment
def into(q,T,film,rain_=True,sea_=True,ours=True,home=True,eye=True,close=True):
    """lays the star, the rain, the waves, the lanterns and the eye into a moment.  what the moment already says itself is left alone"""
    q=dict(sees(T),**q) if eye else dict(q);old=q.get('truck');s=star(T);R_=rain(T) if rain_ else [];ls=[list(r) for r in q.get('lights') or []];show=ours and s['phase'] in('water','hands','paper');e=lens(T)[0]
    if sea_ and 'G' not in q:q.update(pool(T) if close else sea(T))
    if home:
        for k,v in lamps(T,film).items():q[k]=v if q.get(k) is None or not len(q[k]) else np.concatenate([np.asarray(q[k]),np.asarray(v)])
    if show:ls.append([s['at'][0],s['at'][1]-.20,s['at'][2],*s['glow']])
    ls+=[[r['p'][0],-.2,r['p'][2],*(r['col']*r['power']*.0016)] for r in R_ if r['u']>0 and np.linalg.norm(r['p']-e)<7]
    if ls:q['lights']=ls
    k_=1+1.3*float(ss(BURN-.04,BURN+.1,T)*ss(148.5,146.,T))                                        # five faces and a pool of gold on the water
    if k_>1:q['lampk']=.085*k_
    if 156.809<T<165.119:q['lampk'],q['floor']=.16,.6
    if q.get('bodies'):                                                                             # the salt takes light four times as gladly as a face, and a face is dark two metres away where the eye still sees it well: so the bodies are asked to look closer, the far ones more
        w=float(ss(BURN-.04,BURN+.1,T)*ss(138.5,135.6,T));f_=five(T)['pos'][0] if T>BURN-.1 else s['at'];o=[]
        for b in warm(q['bodies'],T):d=float(np.sqrt(((b['V'][:,:3].mean(0)-f_)**2).sum()));o.append(dict(b,bl=b.get('bl',9.)*(1+(3.2*np.clip((d/.5)**1.1,.8,3.)-1)*float(ss(7.,3.5,d)) if show else (1+w*(np.clip(1.5*(d/.45)**1.6,1.,8.)-1))/k_)))
        q['bodies']=o
    st_=dict(zip(RAIN[:,0],RAIN[:,1]));rg=[(x,z,T-t,.55+.45*st_.get(t,1.),V(1.,.56,.20) if T>148 and t<180 else V(.62,.80,1.12),v,a*.62) for t,x,z,a,_,v in rings(T,3.6)]
    if BURN<T<BURN+3.4:p_=five(T)['pos'][0];rg.append((p_[0],p_[2],T-BURN,1.5,V(1.,.56,.20),1.9,.075))
    if 156.5<T<165.2:rg.append((4.,-17.,T-156.5,1.5,V(1.,.74,.48),9.0,1.15,11.))                       # seen from above: the ring of a fallen star, as big as a town
    wet=s['lift']+(ring_at(T,s['at'][0],s['at'][2]) if s['phase']=='water' else 0.)                 # how high the water itself stands there
    def paint(layer,X,Z,w,h,cc,un,S,S2,S3,tl,amb,ln,t):
        B,Zm,c=_view(X,Z,w,h,cc);L=ln._obj
        if layer==0 and not un:
            for r in rg:ring_light(B,c,*r)
            for r in R_:
                if r['u']>0:bed(B,q,c,r['p'],r['power'],r['col'],T)
            if show and s['phase']!='paper' and s['at'][1]-wet<.02:bed(B,q,c,s['at'],s['power'],s['col'],T,.8)
        if layer==1:
            for r in R_:
                if r['u']<0:tail(B,Zm,c,L,r['tail'],r['power'],r['col'],un)
                if r['u']<0 or not un:spark(B,Zm,c,L,r['p'],r['power'],r['col'],T,un,seed=float(r['p'][0]*.37%1),halo=.8)
            if show and (not un or s['at'][1]-wet>.004):spark(B,Zm,c,L,s['at'],s['power']*(float(ss(.004,.07,s['at'][1]-wet)) if un else 1.),s['col'],T,un,through=float(ss(122.9,123.4,T)),seed=.3)
    if rg or R_ or show:
        inner=(old or {}).get('own')
        def own(layer,*a):
            if layer==0:paint(0,*a)
            if inner:inner(layer,*a)
            if layer==1:paint(1,*a)
        q['truck']=dict(old,own=own) if old else dict(x=1e6,z=1e6,yaw=0.,lamps=0.,own=own)                # the painter lets a truck bring its own brush: we use it to paint small lights in front of and behind everything else
    return q
