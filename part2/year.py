"""THE YEAR: 365 lanterns, one for every night of 2026.  Every shot of part 2 asks this file where they are.
     import year
     year.dress(film)                                  once: paper without letters, the copper moon, the ring of fire
     q=dict(cam=..., **year.rows(T))                   A Ad U Ud for the painter: above the water, and what the water shows
     s=year.state(T)                                   the same as plain numbers: pos size yaw lean fire below tint fade ... (365 of each)
     eye,at,fov=year.lens(T)                           the camera of shots.json at second T, without the hand
   T is always the song's own second.  A lantern lights exactly on its sound; a body never snaps.  At the cuts listed in JUMPS the nights may stand somewhere else afterwards
   (nobody can see it: the way between is hidden in the cut); everywhere else each place is a smooth function of T.  LITTLE is the 12th of August.
   touches()   every moment a lantern meets the water (second, x, z, size, 'up' or 'down'), for rings.      moonlight(T)   light, water and glow for the great moon"""
import sys,os,json,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[q for q in(HERE,os.environ.get('ENGINE',os.path.join(HERE,'..','nightshow','engine'))) if q not in sys.path]
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import linear_sum_assignment
from kit import ss,mix,V,TAU,flow,mirror,lantern_rows
from stage import LI
import paper
SHOTS=json.load(open(HERE+'/shots.json'));SONG=json.load(open(HERE+'/song.json'));TABLE=SHOTS[0]['nights']['rows']
N=365;K=np.arange(N);LITTLE,MARCH3=223,61
MOON=np.array([r[2] for r in TABLE],float);DAY=np.array([int(r[1][:2]) for r in TABLE]);MONTH=np.array(['JanFebMarAprMayJunJulAugSepOctNovDec'.index(r[1][3:])//3+1 for r in TABLE]);LAST=np.array([31,28,31,30,31,30,31,31,30,31,30,31])[MONTH-1]
_ev=np.sort(np.concatenate([np.array(SONG[k],float).reshape(-1,2)[:,0] for k in('kick','clap','tick','note')]));near=lambda t:float(_ev[np.argmin(np.abs(_ev-t))])
ON=np.array([near(r[3]) for r in TABLE])                                                            # the sound itself; the table is rounded to a hundredth
FULL=np.array([1,31,61,90,120,149,179,208,238,268,297,326,356])                                      # the thirteen full moons
R=np.random.default_rng(2026);PH=R.uniform(0,TAU,(6,N));SEED=R.random(N);WIGGLE=R.uniform(-1,1,N)
smooth=lambda x:(lambda t:t*t*t*(t*(t*6-15)+10))(np.clip(x,0,1))                                     # sets off softly, arrives softly
glide=lambda x:.5*smooth(x)+.5*ss(0,1,x)                                                              # the same, a little less hurried in the middle: for long ways
bump=lambda T,t,up,down:(lambda u:np.where(u<0,smooth(1+u/up),1/(1+(np.maximum(u,0)/down)**2)**1.5))(np.asarray(T,float)-t) # swells before t, sinks after it: for bodies
ring=lambda T,t,d:np.where(np.asarray(T)>=t,np.exp(-np.maximum(np.asarray(T,float)-t,0)/d),0.)       # sharp on t, dies away: for light only
unit=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def keys(*k):
    """a calm way through points: (second, value or x,y,z)"""
    t=np.array([q[0] for q in k],float);v=np.array([q[1:] for q in k],float);f=PchipInterpolator(t,v if v.shape[1]>1 else v[:,0]);return lambda T:f(np.clip(T,t[0],t[-1]))
# ------------------------------------------------ the camera of every shot
CUTS=[float(s['from']) for s in SHOTS]+[float(SHOTS[-1]['to'])];LENS=[]
for s_ in SHOTS:k_=s_['camera']['keys'];LENS.append((keys(*[(q[0],*q[1]) for q in k_]),keys(*[(q[0],*q[2]) for q in k_]),keys(*[(q[0],q[3]) for q in k_])))
def shot(T):
    """0 for the first shot"""
    return int(np.clip(np.searchsorted(CUTS,T+1e-9,'right')-1,0,len(SHOTS)-1))
def lens(T):e,a,f=LENS[shot(T)];return e(T),a(T),float(f(T))
JUMPS=[16.08,31.92,47.79,67.63,79.43,83.50,92.42,101.17,117.21,123.15,131.11,146.86,152.94,158.87,170.81]                                  # here the nights may stand elsewhere after the cut
# ------------------------------------------------ the wheel
RAD=7+35*(DAY-1)/(LAST-1);ANG=np.radians(90-30*MONTH-18*RAD/42);ACROSS=np.where(DAY%2==1,.45,-.45);ACROSS[LITTLE]=0
def disc(r,a,across,C,lean):s,c=math.sin(lean),math.cos(lean);u,w=np.cos(a),np.sin(a);return np.stack([r*u-across*w,(r*w+across*u)*s,(r*w+across*u)*c],1)+C
_t=np.arange(123.15-.5,140,1/240.);_w=ss(123.15,125.6,_t)*3.9+1.5*bump(_t,125.35,1.1,1.6)+1.7*bump(_t,127.25,1.1,1.8);_w=np.minimum(_w,7.5)*(1-ss(130.6,135.6,_t));_a=np.concatenate([[0],np.cumsum((_w[1:]+_w[:-1])/2)/240]) # degrees, added up
turned=lambda T:math.radians(float(np.interp(T,_t,_a)))                                              # how far the wheel has gone round
TICKS=[near(t) for t in(92.42,93.41,94.40,95.39,96.38,97.37,98.36)]
def rock(T):
    """the wheel only rocks, less than 3 degrees, and stands from 90 on; then the last trembling, each tick a little less"""
    o=2.3*math.sin(TAU*(T-46)/11.5)*float(ss(44,50,T)*ss(90,82,T))
    for i,t in enumerate(TICKS):u=max(T-t,0)/.20;o+=.20*.72**i*u**3*math.exp(3-3*u)               # it sets off softly, is widest .2 s after the tick
    return math.radians(o)
def wheel(T):
    if 67.63<=T<79.43:                                                                                  # shot 8: seen from the hub a flat wheel is only a few heaps.  here it is a bowl: close by and below us it begins, and swings out over our heads
        r=5+37*(RAD-7)/35;a=ANG+rock(T);p=disc(r,a,ACROSS*1.15,V(0,32,-46),TILT);return p+NORMAL*(-4.6+11.*(r/42)**1.5)[:,None]
    if 83.50<=T<92.42:                                                                                  # shot 10: the lens stands exactly in the plane of the leaning wheel and would see a line.  here it lies almost flat, 11 m lower, and comes up to us
        w=math.radians(3.-8.*float(smooth((T-84.)/9.)));g=GAP-V(0,11.,0)*(1-float(glide((T-82.6)/8.5)));x=ACROSS*np.where(MONTH==12,-1.9,1.);u=disc(RAD[364:],ANG[364:],x[364:],V(0,0,0),w)[0];return disc(RAD,ANG+rock(T),x,g-u,w)
    if T<123.15:C,ln=V(0,32,-46),TILT
    elif T<131.11:e=float(ss(123.4,130.9,T));C,ln=mix(V(0,41,-58),V(0,44,-58),e),math.radians(mix(56,72,e))                     # it stands up out of the lake like a great wheel at a fair, its lowest nights just over the water
    else:C,ln=MID,math.pi/2                                                                         # after the cut it stands upright, far away, just as large in the picture as before
    return disc(RAD,ANG-turned(T)+rock(T),ACROSS,C,ln)
TILT=math.radians(25);NORMAL=V(0,math.cos(TILT),-math.sin(TILT));W0=disc(RAD,ANG,ACROSS,V(0,32,-46),TILT);GAP=W0[364];HOME=W0[LITTLE]                                  # the wheel at rest, and the place of the little one in it
# ------------------------------------------------ the great moon
MID=V(0,42,-125);BIG=38.;SEA=np.zeros(N,bool);SEA[np.argsort(MOON+(K!=LITTLE)*1e-6,kind='stable')[:128]]=True   # the 128 darkest nights are its seas
def moonmap():
    """the painted moon of the lantern paper, read at the 365 places: 0 the darkest sea, 1 the brightest highland"""
    import cv2
    m=np.asarray(paper.sheets()[60],np.float32)/127.5;y,x=np.mgrid[0:paper.N,0:paper.N].astype(np.float32);r=np.hypot(x-paper.N/2+.5,y-paper.CY+.5)/(paper.D/2);w=(r<.93).astype(np.float32);g=lambda a:cv2.GaussianBlur(a,(0,0),paper.D*.024);q=g(np.minimum(m,1.75)*w)/np.maximum(g(w),1e-6);SP=SPOT*np.minimum(1,.93/np.maximum(np.linalg.norm(SPOT,axis=1)/BIG,1e-3))[:,None]                                          # the drawn edge of the disc is no sea
    u=np.clip((paper.N/2+SP[:,0]/BIG*paper.D/2).astype(int),0,paper.N-1);v=np.clip((paper.CY-SP[:,1]/BIG*paper.D/2).astype(int),0,paper.N-1);a=q[v,u];return np.clip((a-np.percentile(a,3))/(np.percentile(a,88)-np.percentile(a,3)),0,1.15)
def _spread(rim=63):
    """365 places in a disc: a clean round edge, and inside it an even crowd without lines"""
    from scipy.spatial import cKDTree
    n=N-rim;k=np.arange(n)+.5;a=np.arange(rim)*TAU/rim+.03;E=BIG*np.stack([np.cos(a),np.sin(a)],1);p=(BIG-3.2)*np.sqrt(k/n)[:,None]*np.stack([np.cos(k*GOLD),np.sin(k*GOLD)],1);x=np.random.default_rng(8).uniform(-BIG-1.75,BIG+1.75,(60000,2));x=x[np.hypot(*x.T)<BIG+1.75]
    for _ in range(40):
        i=cKDTree(np.concatenate([p,E])).query(x)[1];c=np.maximum(np.bincount(i,minlength=N),1);p=np.stack([np.bincount(i,x[:,0],N)/c,np.bincount(i,x[:,1],N)/c],1)[:n]
    return np.concatenate([p,E])
GOLD=np.radians(137.508);SPOT=_spread()
def _seat():
    """which night stands where: dark nights in the seas, the little one in the middle of the Sea of Rains, everybody else on the shortest way from the wheel"""
    a=moonmap();dark=np.zeros(N,bool);dark[np.argsort(a,kind='stable')[:128]]=True;w=disc(RAD,ANG-turned(133.),ACROSS,V(0,0,0),math.pi/2)[:,:2];c=((w[:,None]-SPOT[None])**2).sum(2);c+=1e6*(SEA[:,None]!=dark[None]);s=int(np.argmin(np.where(dark,((SPOT-V(-.235,.545)*BIG)**2).sum(1),1e9)));c[LITTLE]=1e9;c[:,s]=1e9;c[LITTLE,s]=0
    j=linear_sum_assignment(c)[1];return SPOT[j],a[j]
SEAT,FACE=_seat();LAND=ss(-.10,.09,FACE-np.sort(FACE)[127])                                      # 0 in a sea, 1 on the bright land between them
_g=SEAT[:,0]/BIG/np.sqrt(np.maximum(1-(SEAT[:,1]/BIG)**2,.02));_o=np.argsort(-_g);PHASE=np.empty(N);GROUP=np.empty(N,int)          # the light comes over it from the right, as on the real moon
for g_,(a_,b_,t_,l_) in enumerate(((0,40,132.08,.16),(40,183,134.04,.20),(183,274,136.05,.20),(274,345,138.01,.12),(345,365,138.22,0.))):PHASE[_o[a_:b_]]=near(t_)+l_*np.arange(b_-a_)/(b_-a_);GROUP[_o[a_:b_]]=g_
_s=np.array([128.2,129.6,130.5,130.9,130.9])[GROUP]+.45*R.random(N);_e=np.array([132.6,134.5,136.0,136.0,136.0])[GROUP]-.25*R.random(N)
# the moon opens again: twelve circles, seen from the front
OUT=np.stack([np.cos(np.radians(90-30*MONTH)),np.sin(np.radians(90-30*MONTH))],1)
def _phase():
    """how far each hoop is turned, so that no two lanterns meet where the hoops cross.  the little one hangs lowest in its hoop, close over the family"""
    t=np.array([5.074,2.995,3.626,6.141,1.907,2.986,3.725,.912,5.251,.21,4.484,5.278])[MONTH-1]+TAU*(DAY-1)/LAST;o=t.copy()
    for n in range(90):
        g=np.zeros(N)
        for a in((15,19,30),(16.8,19,25)):
            x=hoop(t,*a);d=x[:,None]-x[None];l=np.linalg.norm(d,axis=2)+99*(MONTH[:,None]==MONTH[None]);u=(hoop(t+.01,*a)-x)/.01;u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.clip(1.32-l,0,1);g+=(w[...,None]*d/np.maximum(l,.05)[...,None]).sum(1).__mul__(u).sum(1)
        g[LITTLE]=0;t+=np.clip(g*.6/19,-.02,.02)-(t-o)*.004
    return t
def hoop(f,out=15.,rad=19.,tip=30.,high=12.8,where=(0,0,-24)):
    t=np.radians(np.broadcast_to(tip,N));o=np.stack([OUT[:,0],0*f,-OUT[:,1]],1);s=np.stack([OUT[:,1],0*f,OUT[:,0]],1);r=np.asarray(rad*np.cos(f))[:,None];return V(*where)+o*(out+r*np.cos(t)[:,None])+V(0,1,0)*(high+r*np.sin(t)[:,None])+s*(rad*np.sin(f))[:,None]
ROUND=_phase();ROUND[337]-=.035;ROUND[315]+=.05
def _rose():
    h=hoop(ROUND);p=np.stack([h[:,0],-(h[:,2]+24)],1);p*=BIG*.98/np.abs(np.linalg.norm(p,axis=1)).max();return p[linear_sum_assignment(((SEAT[:,None]-p[None])**2).sum(2))[1]]
ROSE=_rose()
def _lanes():
    """five planes one behind the other, 2.4 m apart, so that no two lanterns of the great moon touch, not on their way either.  at 125 m nobody sees the depth"""
    way=lambda q:np.maximum(1-np.linalg.norm(q[:,None]-q[None],axis=2)/5.,0);w=disc(RAD,ANG-turned(133.),ACROSS,V(0,0,0),math.pi/2)[:,:2];c=way(SEAT)*1.5+sum(way(mix(ROSE,SEAT,a)) for a in(0,.25,.5,.75))+sum(.5*way(mix(w,SEAT,a)) for a in(.2,.4,.6,.8));np.fill_diagonal(c,0);l=K%5
    for _ in range(12):
        for k in K:l[k]=int(np.argmin([c[k][l==j].sum()+.15*c[k][np.abs(l-j)==1].sum() for j in range(5)]))
    return (l-2)*2.4
LANE=_lanes();LANE[[263,266,238,292,207,244]]=np.array([-2,-1,-2,-2,-2,-2])*2.4                      # six found by trying: with these nobody touches
def moon(T):
    e=glide((T-_s)/(_e-_s))[:,None];br=1+.004*math.sin(T*1.3)+.016*float(bump(T,144.75,.9,.9));w=wheel(T);m=np.stack([SEAT[:,0]*br,SEAT[:,1]*br,0*SEAT[:,0]],1)
    l=smooth((T-145.35-.5*R1)/3.0)[:,None];m[:,:2]=m[:,:2]*(1-l)+ROSE*l;p=w*(1-e)+(m+MID)*e+flow(w,T*.6,.035)*np.sin(np.pi*e)*2.2;p+=np.stack([.10*np.sin(T*.7+PH[0]),.12*np.sin(T*.8+PH[1]),.3*np.sin(T*.5+PH[2])],1)*e;q=lens(T)[0];p+=(p-q)*(LANE*e[:,0]/(q[2]-p[:,2]))[:,None]*-1.;return p
R1=R.random(N)
def hoops(T):
    dn=2.6*math.exp(-max(T-146.86,0)/1.0);return hoop(ROUND,15,19,30,12.8+dn)+np.stack([.10*np.sin(T*.7+PH[0]),.14*np.sin(T*.8+PH[1]),.10*np.sin(T*.6+PH[2])],1)
def _petals():
    """one petal for each month, filled with its nights: the first ones at the heart, the last ones at the tip.  -> along it 0..1, across it -1..1"""
    from scipy.spatial import cKDTree
    w=lambda t:np.sin(np.pi*np.clip(t,0,1)**1.22)**.9+.17*(1-t);q=np.zeros((N,2));rs=np.random.default_rng(31)
    for n in(28,30,31):
        x=np.stack([rs.uniform(0,1,60000),rs.uniform(-1,1,60000)],1);x=x[np.abs(x[:,1])<w(x[:,0])]*[1,LONG]                                              # LONG: how slim it is
        k=(n-1)//2;t=(np.arange(k)+.5)/k;p=np.stack([t,.45*w(t)*LONG],1);mid=np.array([[.97,0.]] if n%2 else [[.97,0.],[.03,0.]])
        for _ in range(60):
            a=np.concatenate([p,p*[1,-1],mid]);i=cKDTree(a).query(x)[1];c=np.maximum(np.bincount(i,minlength=n),1);m=np.stack([np.bincount(i,x[:,0],n)/c,np.bincount(i,x[:,1],n)/c],1);p=(m[:k]+m[k:2*k]*[1,-1])/2;p[:,1]=np.maximum(np.abs(p[:,1]),.012);mid=m[2*k:]*[1,0]     # the same on both sides
        a=np.concatenate([p,p*[1,-1],mid]);a=a[np.lexsort((a[:,1],np.round(a[:,0],3)))]
        for m in range(1,13):
            g=np.nonzero(MONTH==m)[0]
            if len(g)==n:q[g]=a
    return q[:,0],q[:,1]/LONG
LONG=.155;ALONG,SIDE=_petals();PETAL=np.arctan2(SIDE*LONG,ALONG-.55)%TAU                                                                   # PETAL: where in its petal, as an angle, for the light that runs round
def flower(T):
    """seen from straight above the twelve circles would only be a crowd of dots.  so after the cut each month is one petal, low over the water, and between the petals the water stays black"""
    up=1.5*float(ss(152.98,153.9,T)*(1-ss(154.2,155.7,T)));wide=float(ss(154.3,156.6,T));l=27.5+2.6*wide;x=6.2+l*ALONG;w=l*(LONG+.012*wide)*SIDE;o=np.stack([OUT[:,0],-OUT[:,1]],1);q=o*x[:,None]+np.stack([OUT[:,1],OUT[:,0]],1)*w[:,None]
    k=ALONG;return np.stack([q[:,0],1.1+2.2*k*k+up*(.35+.65*k)+.10*np.sin(T*.8+PH[1]),q[:,1]-24],1)+np.stack([.08*np.sin(T*.7+PH[0]),0*w,.08*np.sin(T*.6+PH[2])],1)
# ------------------------------------------------ the carpet on the water
def _clear(p,path,far):
    """steps aside from a way over the water, softly"""
    p=p.copy()
    for _ in range(6):
        d=np.hypot(p[:,None,0]-path[None,:,0],p[:,None,1]-path[None,:,1]);j=d.argmin(1);m=d[np.arange(len(p)),j];v=p-path[j];k=m<far;v[m<.05]=[1,0];p[k]=path[j][k]+unit(v[k])*far
    return p
_eye=np.array([LENS[17][0](t)[[0,2]] for t in np.linspace(158.87,170.81,60)]);_c=np.arange(N)
_r=2.6+40*np.sqrt(_c/N);LIES=np.array([-.55,-11.7]);CARPET=_clear(_clear(np.stack([_r*np.cos(_c*GOLD),-24+_r*np.sin(_c*GOLD)],1),_eye,1.55),LIES[None],1.5)
_h=hoop(ROUND,16.8,19,25,12.8);_q=((_h[:,None,[0,2]]-CARPET[None])**2).sum(2);_q[LITTLE]=1e9;_q[LITTLE,0]=0;CARPET=CARPET[linear_sum_assignment(_q)[1]];CARPET[LITTLE]=LIES      # on the shortest way down.  in the next shot they lie in the order of the year
_i=364-K;_r=42*np.sqrt((_i+.5)/N);_eye=np.concatenate([np.array([LENS[18][0](t)[[0,2]] for t in np.linspace(170.81,179.64,40)]),np.stack([0*np.linspace(-13.5,-3,30),np.linspace(-13.5,-3,30)],1)]);SLEEP=_clear(np.stack([_r*np.cos(_i*GOLD),-20+_r*np.sin(_i*GOLD)],1),_eye,1.35);SLEEP[LITTLE]=[0,-12.2]
def _iris():
    """who lies where: seen from the lens the months go out from the edges of the picture towards the little one in the middle.  every month has its share of the places that we see"""
    o=np.nonzero(K!=LITTLE)[0];p=SLEEP[o];far=np.full(len(o),-1.)
    for t in(171.5,174.5,178.5):
        e,a=LENS[18][0](t),LENS[18][1](t);w=unit(a-e);r=unit(np.cross(w,V(0,1,0)));u=np.cross(r,w);d=np.stack([p[:,0],0*p[:,0]+.3,p[:,1]],1)-e;z=d@w;x,y=(d@r)/np.maximum(z,.1)/.79,(d@u)/np.maximum(z,.1)/.44;c=V(0,.3,-12.2)-e;y0=(c@u)/(c@w)/.44;far=np.where((z>.5)&(np.abs(x)<1.08)&(y>-1.1),np.maximum(far,np.hypot(x,(y-y0)*.8)),far)
    see=far>0;far=np.where(see,far,np.hypot(p[:,0],p[:,1]));q=np.empty(len(o))
    for g in(see,~see):n=int(g.sum());q[np.nonzero(g)[0][np.argsort(-far[g],kind='stable')]]=(np.arange(n)+.5)/n
    r_=np.empty_like(SLEEP);r_[LITTLE]=SLEEP[LITTLE];r_[o]=p[np.argsort(q,kind='stable')];return r_
SLEEP=_iris()
_i0=hoop(ROUND,16.8,19,25)[LITTLE];_L7=keys((158.87,*_i0),(160.3,-.3,2.8,-22.8),(162.6,-.9,1.7,-17.2),(164.6,-.80,1.15,-13.4),(165.81,-.60,.62,-12.0),(166.35,-.55,.13,-11.7),(166.65,-.55,0.,-11.7))
DRUM=np.array([0,1,1,2,2,3,3,4,4,5,6,6])[MONTH-1];OPEN=np.array([near(t) for t in(161.85,162.03,162.19,162.33,162.50,162.69,162.84)])[DRUM];TOUCH=near(166.65)
LATE=np.random.default_rng(64).uniform(0,.45,N)-.2;LATE[[60,109,152]]=.454,.604,.586;LATE[[100,31,20,87]]=.3,0.,.45,.15                                                     # chosen so that nobody brushes past anybody near the lens
_yc=keys((161.9,3.1),(163.81,2.0),(165.0,1.32),(165.81,.78),(166.35,.13),(TOUCH,0.));_vy=-float(_yc(TOUCH)-_yc(TOUCH-.02))/.02
def land(T):
    """how high the carpet floats: all of it is down on the drum"""
    u=T-TOUCH
    if u<0:return float(_yc(T))+.36*WIGGLE*float(ss(166.35,164.6,T))
    return -.030*math.exp(-u/.55)*math.sin(4.6*u)+.006*np.sin(T*1.7+PH[3])*min(u,1)
def down(T):
    s=float(ss(158.87,163.2,T));h=hoop(ROUND,16.8,19,25-13*s,12.8-3.4*s)+np.stack([.10*np.sin(T*.7+PH[0]),.14*np.sin(T*.8+PH[1]),.10*np.sin(T*.6+PH[2])],1)*(1-float(ss(162,165,T)));t0=OPEN+LATE-1.1;e=smooth((T-t0)/(166.0-t0));v=smooth((T-t0)/(164.5-t0));p=np.empty((N,3));p[:,[0,2]]=h[:,[0,2]]*(1-e)[:,None]+CARPET*e[:,None];p[:,1]=h[:,1]*(1-v)+land(T)*v;return p
SINK=np.array([near(t) for t in(171.47,171.81,172.31,172.97,173.54,175.03,175.23,175.42,175.61,175.81,175.99,176.38)])[MONTH-1]+.30*(1-(SLEEP[:,1]<-3)*np.clip(np.hypot(SLEEP[:,0],SLEEP[:,1])/62,0,1))
def sleep(T):
    p=np.stack([SLEEP[:,0],.006*np.sin(T*1.7+PH[3]),SLEEP[:,1]],1);u=np.maximum(T-SINK+.25,0);p[:,1]-=.85*u*u/(u+.7);return p
# ------------------------------------------------ how each night comes: up through the water, to its first place
def born(T,x,z,to,t0,D,size,drift=0.,lead=.8):
    """from under the surface at (x,z) to `to`, in D seconds.  y runs ahead, the rest follows on a bow"""
    e=glide((T-t0)/D);f=smooth((T-t0)/D-(1-lead)*np.sin(np.pi*np.clip((T-t0)/D,0,1)));p=np.empty((len(x),3));p[:,1]=-1.12*size+(to[:,1]+1.12*size)*e;p[:,0]=mix(x,to[:,0],f);p[:,2]=mix(z,to[:,2],f);return p+(flow(to,T*.5,.05)*np.sin(np.pi*e)[:,None]*drift if drift else 0)
JAN,FEB=MONTH==1,MONTH==2;REST=MONTH>2
ROW=np.stack([-4.6+.62*(DAY-11),4.7+.02*(DAY-11),np.full(N,-31.)],1)                                    # January 11 to 31, and the first ten in the same line to the left of them
SURF=np.zeros((N,2));SURF[:10]=[(0,-12.2),(.75,-13.6),(1.45,-15.0),(2.15,-16.6),(2.85,-18.4),(-1.25,-17.7),(-1.50,-18.9),(-1.35,-20.2),(-.85,-21.5),(-.10,-22.7)];SURF[10:31]=ROW[10:31][:,[0,2]];SURF[12:18]=SURF[12:18]+np.array([(-1.0,1.),(-2.2,2.5),(-1.5,1.5),(-3.2,3.5),(-2.2,2.4),(-4.,4.)])      # 13 to 18 January come up left of the five, where one can see them, and go to their row on a bow
S0=np.ones(N);S0[0]=1.1;S0[1:5]=.9;S0[5:10]=.8;S0[10:31]=.5                                             # sizes as they come up
_w1=SHOTS[0]['way_of_the_light'];FIRST=keys((0,0,-9.4,-36),*[tuple(q) for q in _w1],(9.03,0,0,-12.2),(11.49,0,.55,-12.2),(14.5,0,.78,-12.2),(19.,0,1.1,-12.2))  # the middle of 1 January
_n=unit(V(-5,1.3,-13)-V(2.5,8,-28.5));_ex=unit(np.cross(V(0,1,0),_n));_eu=np.cross(_n,_ex);_f=K[FEB]-31;PAGE=np.zeros((N,3));PAGE[FEB]=V(2.5,8-.7,-28.5)+_ex*((_f%7-3)*2.0)[:,None]+_eu*((1.5-_f//7)*2.2)[:,None]
WEEK=np.zeros(N,int);WEEK[FEB]=_f//7
IN_SKY=np.isin(MONTH,(8,9,10,11,12))|((K>=18)&(K<31))                                                  # these hang dark in their place and light up there; the others light up as they come through the water
RISE=np.where(JAN&(K>=10),3.6,np.where(IN_SKY,9.5,7.0));RISE[MONTH==3]=6.2;T0=np.where(IN_SKY,ON-RISE-.55-.5*R1,ON-1.02);T0[JAN&(K>=10)&(K<18)]=ON[JAN&(K>=10)&(K<18)]-.75;T0[1:10]=ON[1:10]-1.9;T0[0]=0
RISERS=K[(MONTH>=5)&(MONTH<=7)];DEEP_=1.5                                                              # May, June and July glow in the depth for DEEP_ seconds before they come through the water: the lake is full of light before anything stands above it
_w2=W0[:,[0,2]]-V(0,-46);_w2t=unit(np.stack([-_w2[:,1],_w2[:,0]],1));SWIRL=np.stack([-_w2[:,1],_w2[:,0]],1)*.10+_w2t*np.where(DAY%2==1,.55,-.55)[:,None]+R.uniform(-.25,.25,(N,2))                                      # they come up a little beside their place, all turned the same way
HOP=np.where(K<5,14.0+.16*(4-K),18.0+.36*(K-5)*(K<10))+.10*R1                                          # the first ten leave for the row: the five beside the lens are already over it after the cut, then the stepping stones, the nearest first
STEP2=np.array([0.,.24,.19,.35,.43,.56,.58,.25,.41,.38,.68,.74,.64,.63,.44,.34,.49,.60,.88,.72,.87,.47,.58,.51,.73,.8,.93,.83])   # when each night of the page lets go: from left to right, and so that nobody brushes past anybody
def early(T):
    """until the wheel is closed"""
    p=wheel(T);size=np.ones(N);k=K[REST];sf=W0[k][:,[0,2]]+SWIRL[k];u=T-T0[k];go=u<RISE[k];j=k[go];p[j]=born(T,sf[go][:,0],sf[go][:,1],p[j],T0[j],RISE[j],size[j],.55);p[RISERS,1]-=.85*np.maximum(T0[RISERS]-T,0)**2
    if T<31.92:                                                                                         # January in its row
        q=ROW[:31].copy();q[:,1]+=.022*np.sin(T*1.1+PH[1][:31]);s=S0[:31].copy();k=K[10:31];q[10:]=born(T,SURF[k,0],SURF[k,1],q[10:],T0[k],RISE[k],s[10:],0.)
        for i in range(10):
            c=S0[i];u=T-ON[i]
            if i==0:b=FIRST(T)-V(0,.5*c,0)
            else:b=V(SURF[i,0],c*float(_come(u))+.03*math.sin(T*1.2+i),SURF[i,1])
            x=0. if T<16.08 else (T-HOP[i])/(8. if i<5 else 5.6);e=float(glide(x*1.25-.25));h=float(glide(x*(2.0 if i<5 else 1.45)));q[i]=V(mix(b[0],q[i,0],e),mix(b[1],q[i,1],h)+(1.8 if i<5 else 1.2)*h*(1-e),mix(b[2],q[i,2],e));s[i]=mix(c,.5,e)
        p[:31]=q;size[:31]=s
    else:
        t=25.4+.045*(31-DAY[:31])+.3*R1[:31];e=glide((T-t)/8.8)[:,None];p[:31]=ROW[:31]*(1-e)+p[:31]*e+flow(ROW[:31],T*.6,.05)*np.sin(np.pi*e)*.8;p[:31,1]+=13.*(1-glide((T-35.89-.05*DAY[:31])/5.2));size[:31]=mix(.5,1.,e[:,0])   # above the page until it lets go
    k=K[FEB];t=np.array([near(x) for x in(31.92,32.90,33.90,34.89)])[WEEK[k]];q=PAGE[k].copy();a=np.minimum(smooth((T-(t-3.5))/3.35),1);q[:,1]=mix(-1.7,q[:,1],a);q+=np.stack([.03*np.sin(T*.9+PH[0][k]),.05*np.sin(T*1.1+PH[1][k]),.03*np.sin(T+PH[2][k])],1)*a[:,None];col=(k-31)%7
    t=near(35.89)+STEP2;e=glide((T-t)/6.8)[:,None];b=np.sin(np.pi*np.clip((T-t)/6.8,0,1))[:,None];p[k]=q*(1-e)+p[k]*e+flow(q,T*.6,.06)*b*b*1.5+V(-3.,1.5,2.)*b*b;size[k]=mix(1.4,1.,e[:,0]);return p,size
_come=lambda u:np.interp(u,_cu,_cy);_cu=np.linspace(-3,8,400);_cy=PchipInterpolator([-3,-1.9,-.9,0,.9,2.4,8],[-1.9,-1.35,-.92,-.52,0,.42,.62])(_cu)     # height of the rim, in its own sizes, u seconds after it has lit
# ------------------------------------------------ the little one: its own way
def _beside():e,a,f=lens(67.63+1e-6);d=unit(a-e);r=unit(np.cross(d,V(0,1,0)));u=np.cross(r,d);return e+d*1.25+r*.95-u*1.15
_L1=keys((64.1,-1.33,-.75,-24.50),(64.65,-1.33,-.42,-24.50),(65.16,-1.33,0,-24.50),(65.95,-1.33,0,-24.50),(66.14,-1.33,.02,-24.50),(66.55,-1.42,.42,-24.55),(67.14,-1.48,1.28,-24.58),(67.63,-1.48,1.68,-24.58))
_b=_beside();_dn=-NORMAL;_sd=2.2*unit(np.cross(HOME-_b,V(0,1,0)));_L2=keys((67.63,*_b),(68.4,*(_b+(HOME-_b)*.055+_dn*.26)),(70.0,*(_b+(HOME-_b)*.43+_dn*1.6+_sd)),(71.8,*(_b+(HOME-_b)*.84+_dn*1.75+_sd)),(73.0,*(HOME+_dn*1.0+_sd*.5)),(74.4,*HOME),(75,*HOME))
_L3=keys((99.,0,0,0),(99.45,0,0,0),(99.9,.02,-.10,0),(100.4,.07,-.62,.05),(100.8,.13,-1.45,.09),(101.17,.18,-2.5,.12))
_L4=keys((101.17,2.45),(102.02,1.78),(103.32,.98),(104.3,.86),(105.30,.50),(106.29,.10),(106.97,.016),(107.19,0),(114.9,0),(115.72,.06),(116.2,.50),(116.70,1.25),(117.21,1.95))
# shot 13: the little one flies home round the wheel, a little under the hanging nights: through May, June and July into its own row.  we follow close behind it
R13=float(RAD[LITTLE])+.35;_A13=keys((115.9,-44.),(117.21,-66.),(117.9,-76.5),(119.20,-101.),(120.68,-128.2),(121.6,-143.8),(122.3,-153.6),(122.98,math.degrees(ANG[LITTLE])+.45),(123.3,math.degrees(ANG[LITTLE])),(124,math.degrees(ANG[LITTLE])))
def under13(a,r,h):return disc(np.array([r]),np.radians([a]),np.zeros(1),V(0,32,-46),TILT)[0]-NORMAL*h
def _L5(T):e=float(smooth((T-121.35)/1.63));return under13(float(_A13(T)),mix(R13,float(RAD[LITTLE]),e),(2.5+.26*math.sin((T-117.21)*1.9))*(1-e))-V(0,.10,0)*float(e*(1-smooth((T-122.7)/.8)))
def lens13(T):
    """behind the little one and a little lower, outside its bow, and as it slows down we come nearer.  the look follows softly: the mean of a second and a half, or the last climb would turn the sky too fast for 30 pictures"""
    e=_eye13(T)[0];h=(np.arange(9)-4)*.21;k=1+np.cos(np.pi*h/1.);w=unit(sum(k_*_eye13(min(T+h_,123.3))[1] for k_,h_ in zip(k,h)));return e,e+6*w,58.
def _eye13(T):
    u=float(smooth((T-117.21)/5.94));a=float(_A13(T-.05));e=under13(a+mix(7.6,6.4,u),R13+mix(.75,.55,u),mix(4.4,3.0,u));l=_L5(T);g=under13(a-mix(24.,16.,u),R13+.2,mix(.2,.9,u));w=unit(l-e)*.62+unit(g-e)*.38;return e,unit(w)
def trail13(T,eye):
    """a breath of gold dust that the little one leaves in the air behind it"""
    n=340;h_=.0068;b=T-np.arange(n)*h_-(T%h_);u=T-b;i=np.round(b/h_).astype(int);f=np.array([np.random.default_rng(int(k)).normal(size=3) for k in i]);t=np.linspace(b[-1],b[0],60);q=np.array([_L5(x) for x in t]);p=np.stack([np.interp(b,t,q[:,k]) for k in range(3)],1)+V(0,.05,0)+f*(.075+.21*u**.7)[:,None]-V(0,.22,0)*(u**1.4)[:,None]
    d=np.linalg.norm(p-eye,axis=1);k=(b>116.4)*np.exp(-u/.75)*ss(0,.05,u)*ss(1.2,2.4,d)*(.35+.65*np.sin(i*2.399+T*(5+i%7))**2)*np.array([.25,.5,1.,.4,.7])[i%5];h=_L5(T)+V(0,.25,0)-eye;k=k*ss(.17,.32,np.linalg.norm(np.cross(p-eye,h),axis=1)/np.maximum(d,.1))      # never across its own moon
    w=np.maximum(.0026,.00085*d);return np.concatenate([p,p+1e-4,w[:,None],V(1.,.55,.22)*(1.15*k)[:,None],np.zeros((n,1))],1)
_L6=keys((177.22,0),(177.67,-.06),(178.19,-.50),(178.75,-.98),(179.28,-1.5),(180,-2.0))
def little(T,p):
    if T<67.63:return _L1(T)
    if T<74.4:return _L2(T)+(p-HOME)*float(ss(70,74.4,T))
    if 99.45<=T<101.17:return p+_L3(T)
    if 101.17<=T<117.21:h=float(_L4(T));o=.34*float(ss(.0,.50,h));return V(-1.0-.87*o+.012*math.sin(T*.9)*float(ss(.02,.3,h)),h,-22.6+.49*o)      # where the night of 12 August is while shot 12 draws the little one itself
    if 117.21<=T<123.15:return _L5(T)
    if 152.94<=T<158.87:return V(0,1.0+.08*math.sin(T*.9),-24.)
    if 158.87<=T<166.65:return _L7(T)
    if T>=170.81:return V(0,float(_L6(T))+.005*math.sin(T*1.7)*float(ss(177.4,176.5,T)),-12.2)
    return p
_M1=keys((46.6,9.3,-3.6,-24.6),(47.29,9.3,-1.9,-24.6),(47.63,9.3,-1.12,-24.6),(47.79,9.3,-1.0,-24.6))           # 1 May, first seen in the April rain
_M3=keys((35.6,6.9,-2.2,-24.6),(36.87,6.95,-.60,-24.6),(37.9,7.5,.55,-24.6),(39.6,10.4,4.4,-25.2),(41.4,11.5,11.5,-29.5),(43.1,10.4,22.5,-38.5),(44.7,*W0[MARCH3]));SWIRL[MARCH3]=V(6.95,-24.6)-W0[MARCH3][[0,2]]      # 3 March comes up beside the family, near enough to see its red moon, and is the last to take its place
_D31=lambda T:(lambda s:4.*s*s/(1+.60*s))(max(near(91.43)-T,0))                                          # 31 December comes up under the gap, slower and slower
def places(T):
    """where everybody is, and how large: the middle of the rim, and the height of the lantern"""
    if T<131.11:p,size=early(T);size=size*(1.22 if T>=123.15 else 1.)                                  # a little larger when all of it is far away
    elif T<146.86:e=glide((T-_s)/(_e-_s));p=moon(T);size=mix(1.5,2.45+.65*LAND,e)*(1-.24*float(smooth((T-145.3)/1.6)));p[:,1]-=size*.5*e
    elif T<152.94:p,size=hoops(T),np.ones(N)
    elif T<158.87:p,size=flower(T),np.full(N,1.5)
    elif T<170.81:p=down(T);size=np.full(N,mix(1.,.6,float(smooth((T-161)/4.))))
    else:p,size=sleep(T),np.full(N,.6)
    if 46<T<47.79:p[120]=_M1(T)
    if 35<T<44.7:p[MARCH3]=_M3(T)+(p[MARCH3]-W0[MARCH3])*float(ss(41.5,44.7,T));size[MARCH3]=mix(1.45,1.,float(ss(39.5,44.7,T)))
    if T<92:p[364]=wheel(T)[364]-V(0,1,0)*min(_D31(T),50.2)
    size[LITTLE]=1.5 if 131.11<=T<146.86 else 1.1 if 152.94<=T<158.87 else .5;                       # seen from 90 m above it stands alone in the heart of the flower: there it may be larger
    p[LITTLE]=little(T,p[LITTLE]);return p,size
# ------------------------------------------------ light
BASE=.35+.95*MOON;PAPERS=dict(cream=(.95,1.36,2.9),rose=(1.06,.84,3.1),gold=(1.05,1.20,.62),copper=(1.16,.66,.42));TINT=np.array([PAPERS[r[5]] for r in TABLE],float);TINT[LITTLE]=(1.,.86,1.9)
WALK=[near(t) for t in(95.38,95.72,96.37,96.86,97.05,97.36,97.70,98.04,98.35,98.70)]                         # 2 to 11 August
_wk=np.full(N,near(123.15));_out=RAD-RAD[LITTLE]                                                            # the nights wake while we see them: each row just before we fly under it, on every sound a wider piece of it
for m_,q_ in((4,((117.21,99),)),(5,((117.21,99),)),(6,((118.53,99),(118.17,11),(117.71,5.5))),(7,((119.69,99),(119.20,5.5)))):
    for t_,w_ in q_:_wk[(MONTH==m_)&(np.abs(_out)<=w_)]=near(t_)
for t_,u_,v_ in((122.98,-99,99),(120.68,9,99),(121.50,5.5,9),(122.65,-5.5,5.5),(122.00,-2.4,2.4)):_wk[(MONTH==8)&(_out>u_)&(_out<=v_)]=near(t_)          # its own row: the light comes from the far end, where the full moon hangs, to the empty place
_wk[(MONTH==9)&(np.abs(_out)<9)]=near(122.98)
_wk[238]=near(118.87)                                                                                  # the full moon of 27 August wakes far ahead of it on the great clap, and shows it the way home
WAKE=_wk
def _near5():
    a=np.array([LENS[17][0](t) for t in(167.47,167.77,168.28,168.78,169.28)]);z=LENS[17][1](168.3)-LENS[17][0](168.3);z=unit(z*V(1,0,1));e=LENS[17][0](168.3);d=np.stack([CARPET[:,0]-e[0],CARPET[:,1]-e[2]],1);f=d@z[[0,2]];s=np.abs(d@V(-z[2],z[0]));o=[]
    for far in(26,17,11,7.5,5.):k=np.argsort(np.abs(f-far)+3*np.maximum(s/np.maximum(f,.1)-.45,0)*far+1e3*np.isin(K,o+[LITTLE]));o.append(int(k[0]))
    return o
STEPS=_near5()
def _hub(T,t):x=(T-t)/.75;return np.exp(-((RAD/42-x*1.25+.05)/.16)**2)*(0<=x<1.2)                              # light that runs from the hub to the rim
def _go(T,t,ang,d=.9):x=(T-t)/d;q=(ang/TAU)%1;return sum(np.exp(-((q-x*1.15+.05+o)/.085)**2) for o in(-1,0,1))*float(ss(-.02,.04,x)*ss(1.15,.95,x)) # once round a ring
RIM=ss(.80,.97,np.linalg.norm(SEAT,axis=1)/BIG);RAYS=sum(k*np.exp(-(((SEAT/BIG-V(x,y))**2).sum(1)/w**2)) for x,y,w,k in((-.14,-.68,.13,.55),(-.34,.17,.10,.28),(-.67,.40,.06,.20)))      # Tycho, Copernicus and Aristarchus: the bright splashes
MOONFIRE=.19+.32*np.clip(FACE,0,.6)+.12*RIM*(1-LAND)+LAND*(.36+.56*np.clip(FACE,0,1.15)**1.5)+RAYS*(.3+.7*LAND);EMBER=.050
WAIT=.055                                                                                              # the ember of a night that still waits for its sound (it glows up once as it comes through the water)
BEAT=[(near(t),a) for t,a in((39.86,.45),(40.84,.38),(50.45,.42),(51.76,.32),(52.44,.42),(53.24,.42),(54.72,.36),(55.57,.42),(55.72,.30),(58.69,.32),(68.60,.30),(69.11,.42),(70.29,.42),(71.49,.26),(72.28,.30),(72.43,.42),(74.55,.30),(75.56,.22),(76.54,.32),(77.05,.40),(78.23,.40),(78.52,.32),
      (80.50,.45),(81.50,.38),(82.20,.45),(82.49,.30),(82.68,.42),(82.99,.46),(84.47,.32),(86.17,.42),(87.44,.36),(87.89,.36),(88.44,.36),(90.42,.36),(93.41,.24),(94.40,.26),(95.39,.20),(96.38,.16),(97.37,.12),(98.36,.10),(117.71,.34),(118.17,.30),(118.53,.24),(118.87,.42),(119.20,.30),(119.69,.28),(120.68,.42),
      (125.23,.30),(127.15,.30),(129.10,.28),(129.51,.34),(129.94,.34),(130.43,.40),(147.94,.30),(148.44,.34),(149.29,.34),(149.93,.30),(150.93,.34),(151.91,.30),(163.81,.32),(165.81,.28),(167.16,.30),(153.58,.30),(153.90,.28),(154.59,.24),(155.88,.30))]
def beat(T):
    """all flames that burn breathe together on every drum and clap"""
    return sum(a*float(ring(T,t,.24)) for t,a in BEAT if 0<=T-t<1.6)
def light(T):
    """how bright each flame is.  sharp on its sound"""
    u=T-ON;f=np.where(u>=-1e-6,BASE*(1-.45*np.exp(-np.maximum(u,0)/.03))*(1+1.35*np.exp(-np.maximum(u,0)/.30)),WAIT*ss(0,.7,T-T0));i=RISERS[u[RISERS]<-1e-6];f[i]=(.03+.42*BASE[i])*ss(-DEEP_,-.3,T-T0[i])*(1+.45*float(ring(T,near(47.79),.5)));h=np.nonzero(IN_SKY&(u<-1e-6))[0];f[h]+=.20*np.exp(-((T-T0[h]-.19*RISE[h])/1.15)**2);f[31:59]=np.where(u[31:59]>=-1e-6,f[31:59],WAIT*(T>=31.92));fm=np.zeros(N);fm[FULL]=1
    if T<131.11:
        if 16<T<24:j=np.arange(10,18)[u[10:18]<-1e-6];f[j]=.40*BASE[j]*ss(0,.55,T-T0[j])                                     # seen as a red glow in the water just before their sound, not as a dark stone
        if 17.4<T<24:f[:18]*=1+.42*(ON[:18]<T-.3)*sum(float(ring(T,near(t),.32)) for t in(17.51,18.5,19.49,20.02,21.16,22.26,22.76,23.54))      # each new night makes the older ones breathe
        if T<=ON[0]:f[0]=.62*BASE[0]*float(ss(near(1.54)-.02,near(1.54)+1.4,T))
        f[120]=max(f[120],.8*float(ss(46.6,47.6,T)));f[364]=max(f[364],.30*float(ss(85.5,88.4,T)))         # seen before they light up: the glow of May, an ember for the last night
        for t in(38.85,58.69,68.60,74.55,76.54,84.47,90.42):f*=1+1.25*fm*(ON<t-1)*ring(T,near(t),.50)
        for t in(72.28,77.05,78.23,129.10,129.51,129.94,130.43):f*=1+1.45*_hub(T,near(t))*(ON<t)                                    # those that wait keep their ember
        if T>91.4:f*=1+1.3*_go(T,near(91.43),-(ANG-ANG[364]),1.2)*(RAD>34)
        for k,t in enumerate(WALK):f[213+k]*=1+1.9*float(ring(T,t,.42))*(1-.4*float(T<t))
        dim=mix(1.,.30,float(ss(99.0,101.0,T)));dim*=.45 if T>=117.21 else 1.;f=np.where(T<WAKE,f*dim,f*(1+1.2*np.exp(-np.maximum(T-WAKE,0)/.5)))*(1.35 if T>=123.15 else 1.)
    elif T<146.86:
        v=T-PHASE;w=BASE*np.where(GROUP==0,1-ss(131.11,131.32,T),1-ss(131.11,131.85,T));x=np.where(v>=0,(1-.6*np.exp(-np.maximum(v,0)/.05))*(1+.55*np.exp(-np.maximum(v,0)/.35)),0.);f=np.maximum(w,EMBER+(MOONFIRE-EMBER)*x);f*=1+.32*float(ring(T,near(138.22),.8))+.14*float(bump(T,144.75,.8,.9))+.16*sum(float(ring(T,near(t),.5)) for t in(140.51,141.69,143.0));l=float(ss(near(146.45)-.05,near(146.45)+.35,T));f=mix(f,.30+.55*BASE,l)
    elif T<158.87:
        f=(.42+.70*BASE)*(1+.55*float(ss(146.8,147.0,T)*ring(T,147.0,.5) if T>=147.0 else .55*ss(146.8,147.0,T)))
        for t in(147.94,149.93,151.91,153.90,155.88):f*=1+1.35*fm*ring(T,near(t),.50)
        for t in(148.44,149.29,150.93):f*=1+1.7*_go(T,near(t),ROUND,1.0)
        f*=1+1.5*_go(T,near(156.38),PETAL,1.0)
        f*=1+.45*float(ring(T,near(157.86),.6))
    elif T<170.81:
        f=.42+.70*BASE;f*=1+.6*float(ring(T,TOUCH,.7))
        for m,t in((4,159.19),(5,159.86),(2,160.35),(8,161.34)):f*=1+1.1*ring(T,near(t),.42)*(MONTH==m)     # one hoop after another round us answers the tune
        
        for k,t in enumerate((161.85,162.03,162.19,162.33,162.50,162.69,162.84)):f*=1+(.75 if k<6 else 1.05)*ring(T,near(t),.35)*(DRUM==k)
        for n,t in zip(STEPS,(167.47,167.77,168.28,168.78,169.28)):f[n]*=1+1.8*float(ring(T,near(t),.9))
    else:f=(.42+.70*BASE)*(1+1.5*ring(T,SINK,.35))*np.clip(1-np.maximum(T-SINK-.1,0)/2.1,0,1)
    return f*(1+beat(T)*(ON<T-.5)) if 39<T<169 else f
_l1=keys((64.3,0),(65.10,.10),(65.16,.34),(65.6,.30),(65.72,1.15),(65.95,.85),(66.6,.40),(67.63,.42),(69,.55),(98.6,.50),(98.98,1.25),(99.05,1.35),(99.13,.12),(99.22,0),(107.18,0),(107.32,1.55),(108.24,1.15),(108.30,1.75),(108.9,1.2),(110,1.1),(117.2,1.25),(123.1,1.35),(125.,.95),(131.1,.9),(131.8,.10),(146.8,.10),(146.9,.95),(177.2,.95),(178.2,.7),(179.28,.42),(179.62,0))
def lit_little(T):
    f=float(_l1(T))
    for t,a in((126.62,2.4),(134.40,2.6),(143.82,4.2),(143.97,4.6),(177.22,.55)):f+=a*float(ring(T,near(t),.30 if a<2 else .22))
    return f
def below(T):
    """the flame of the little one in the water: it never went out"""
    f=lit_little(T);return mix(f,1.0,float(ss(100.9,101.1,T)*(1-ss(107.19,107.32,T))))
# ------------------------------------------------ everything together
FACING=[LENS[j][0](np.mean([s['from'],s['to']])) for j,s in enumerate(SHOTS)]
CALM=dict(((2,.30),(3,.45),(10,.40),(11,.2),(12,.3)))
def turning(T,p):
    """each night shows its moon to the lens of the shot, give or take"""
    j=shot(T);e=FACING[j]
    if j==7:e=V(0,31,-46)
    y=np.arctan2(e[2]-p[:,2],e[0]-p[:,0])
    if j==1:y=np.full(N,math.pi/2)
    if j==2:y=np.arctan2(4.,np.clip(p[:,0]+1.4,-.9,5.2)-p[:,0])
    if j==0:y=np.full(N,math.pi/2-.06)
    if j in(14,16):y=np.full(N,math.pi/2)
    if j==12:y=np.arctan2(np.cos(ANG)*math.cos(TILT),-np.sin(ANG))+.25*np.sin(PH[2]);e=lens13(T)[0];y[LITTLE]=math.atan2(e[2]-p[LITTLE,2],e[0]-p[LITTLE,0])      # they look the way the camera flies
    if j==17:y=np.arctan2(26.-p[:,2],2.-p[:,0])                                                         # so near they would spin while they pass: here they all look the same way
    if j==17:y[LITTLE]+=1.45*float(ss(170.3,167.3,T))                                                    # seen from steeply above, a moon on the paper is bent into a mouth: it turns to us when we have come down to it
    if j==7:e=lens(T)[0]+.35*(FACING[j]-lens(T)[0]);y[LITTLE]=math.atan2(e[2]-p[LITTLE,2],e[0]-p[LITTLE,0])
    c=CALM.get(j,1.);return y+c*(.30*WIGGLE+.09*np.sin(T*.43+PH[4]))
WIND=((78.52,-.11),(82.20,-.09))
def state(T):
    """all 365 at second T"""
    T=float(T);p,size=places(T);j=shot(T);a,b=max(T-.05,CUTS[j]),min(T+.05,CUTS[j+1]-1e-4);v=(places(b)[0]-places(a)[0])/max(b-a,1e-3);w=np.clip(v*.013,-.13,.13);c=float(ss(166.4,166.65,T));k=.55 if j in(2,10,11,12) else 1.
    ax=k*.030*np.sin(T*1.13+PH[0])+w[:,0];az=k*.030*np.sin(T*.97+PH[1])+w[:,2]
    for t,h in WIND:ax=ax+h*float(bump(T,near(t)+.25,1.2,1.))
    if j==3:h=np.where(FEB,float(ss(36.4,34.9,T)),0.)*.16;d=unit(lens(T)[0]-p);ax=ax+h*d[:,0];az=az+h*d[:,2]            # the page of February leans towards the reader
    f=light(T);f[LITTLE]=lit_little(T);bl=f.copy();bl[LITTLE]=below(T);tint=TINT.copy();mk=np.ones(N);fade=np.ones(N);dec=K.copy();dec[MARCH3]=paper.COPPER;dec[LITTLE]=paper.RING
    ax[LITTLE]+=.22*float(ss(99.5,100.6,T)*(T<101.17));mk[MARCH3]=2.;mk[LITTLE]=3+float(ss(near(108.29)-.02,near(108.29)+.45,T))*(1. if T<158.87 or T>=170.81 else float(ss(169.7,170.4,T)))
    tint[MARCH3]=(.95,1.36,2.9)                                                                          # pale paper, so that the red moon stands out
    if not PATCHED:tint[MARCH3]=(1.,.34,.30);mk[MARCH3]=.8;mk[LITTLE]=1.;dec[LITTLE]=paper.RING if T>108.29 else LITTLE
    if 131.11<=T<146.86:                                                                                  # paper that looks like the moon: ivory highlands, dusky seas
        e=float(ss(131.6,133.5,T)*(1-ss(146.3,146.86,T)));h=LAND[:,None];tint=mix(tint,V(.64,1.75,9.5)*(1-h)+V(.90,1.62,5.2)*h,e*np.where(T>=PHASE,1.,.3)[:,None]);tint[LITTLE]=(1.,1.05,1.6);mk=np.where(mk<=1.5,mix(1.,.25,e),mk);mk[MARCH3]=mix(2.,.25,e)
    fade[FEB]*=float(T>=31.92);wet=np.zeros(N)                                                            # February is there from the cut on
    wet[0]=float(ss(8.2,8.5,T)*ss(16,12.5,T));wet[1:10]=np.exp(-np.maximum(T-ON[1:10]-.5,0)/1.5);wet[LITTLE]=float(ss(64.4,64.6,T)*ss(67.6,66,T)+ss(107.1,107.2,T)*ss(112,108,T));wet=np.maximum(wet,(c*(T<171.5) if T>160 else 0)*.4)
    up=smooth((T-T0)/.4);fade=np.where(REST|JAN,fade*(T>T0),fade);fade[RISERS]=T>T0[RISERS]-DEEP_;fade[LITTLE]=float(ss(64.1,64.3,T))
    if T>=170.81:fade=fade*(T<SINK+2.3);fade[LITTLE]=float(ss(179.72,179.55,T))
    under=np.tile(np.array([.006,.005,.014]),(N,1));g=max(float(below(T))-float(lit_little(T)),0.)*float(ss(100.9,101.3,T))/(1+(max(p[LITTLE,1],0)/.30)**2);under[LITTLE]+=np.array([.115,.038,.010])*g   # the flame in the water shines on the dark paper from below
    return dict(under=under,pos=p,size=size,yaw=turning(T,p),lean=(ax,az),fire=f,below=bl,tint=tint,moonk=mk,fade=fade,wet=wet,dec=dec,speed=v)
def rows(T,only=None,mirrored=True,s=None):
    """for the painter: A Ad (above) U Ud (in the water, and what is still under it).  only: a mask or a list of nights"""
    s=s or state(T);k=K if only is None else K[only];k=k[s['fade'][k]>.002];y,z=s['pos'][k,1],s['size'][k];fl=np.sin(T*9+k*1.7)*.6+np.sin(T*14.3+k)*.4
    def make(q,fire,side,fade,wet=0.):return lantern_rows(s['pos'][q],yaw=s['yaw'][q],tilt=(s['lean'][0][q],s['lean'][1][q]),size=s['size'][q],fire=fire,flick=fl[np.searchsorted(k,q)],seed=SEED[q],tint=s['tint'][q],side=side,wet=wet,moonk=s['moonk'][q],fade=fade,up=(.010,.009,.026),dn=s['under'][q])
    a=k[y>-z];cut=np.where(s['pos'][a,1]<0,1.,0.);A=make(a,s['fire'][a],cut,s['fade'][a],s['wet'][a]);out=(y[y>-z]+z[y>-z])/z[y>-z];U=mirror(make(a,s['below'][a],0.,s['fade'][a]*ss(-.02,.40,out)));U[:,LI['side']]=np.where(cut>0,-1.,0.);Ud=s['dec'][a]
    b=k[y<0]
    if len(b):                                                                                          # under the water: the deeper, the fainter
        d=np.maximum(-(s['pos'][b,1]+.5*s['size'][b]),0);S=make(b,s['fire'][b]*np.exp(-d/5.)*.9,-1.,s['fade'][b]*np.exp(-d/9.)*ss(0,.12,s['fire'][b])*(1-.92*ss(.08,.62,(y[y<0]+z[y<0])/z[y<0])));U,Ud=np.concatenate([S,U]),np.concatenate([s['dec'][b],Ud])
    m=U[:,LI['fade']]>.002;U,Ud=U[m],np.asarray(Ud)[m]
    if not mirrored:U,Ud=U[:0],Ud[:0]
    return dict(A=A,Ad=s['dec'][a].astype(np.int32),U=U,Ud=np.asarray(Ud).astype(np.int32))
PATCHED=paper.patched()
def lamp(T):
    """the little one as a lamp of its own, for shots 7, 12 and 18.  bodies are lit by the 90 strongest lanterns only, and it is not one of them: without this the faces round it fall dark.  give it to the moment as lights=year.lamp(T)"""
    y=float(places(T)[0][LITTLE,1]);a,b=lit_little(T),below(T);return [[*(places(T)[0][LITTLE]*V(1,0,1)+V(0,abs(y)+.12,0)),*(.055*max(a,.6*b)*np.array([1.,.56,.26]))]]
def dress(film):
    """gives a Film (or a Stage) the paper without letters"""
    if hasattr(film,'ready'):film.ready()
    (film.S if hasattr(film,'S') else film).dec=paper.sheets()
def touches():
    """when a lantern meets the water: second, x, z, size, up or down.  give them to rings and to Water.drop"""
    o=[(near(11.49),0.,-12.2,1.1,'up')]+[(float(ON[i]+.9),*SURF[i],S0[i],'up') for i in range(1,10)]+[(float(T0[i]+.21*RISE[i]),*(SURF[i] if i<31 else W0[i][[0,2]]+SWIRL[i]),S0[i],'up') for i in K if 10<=i<31 or i>58 and i!=LITTLE]
    o+=[(65.16,-1.33,-24.5,.5,'up'),(107.19,-1.,-22.6,.5,'down'),(115.5,-1.,-22.6,.5,'up')]+[(TOUCH,*CARPET[i],.6,'down') for i in K]+[(float(SINK[i]+.55),*SLEEP[i],.6,'down') for i in K if i!=LITTLE]+[(178.19,0.,-12.2,.5,'down')];return sorted(o)
VEIL=np.random.default_rng(5).permutation(K);_vr=np.linalg.norm(SEAT[VEIL],axis=1);_vm=(np.minimum(1,34.4/_vr)-1)[:,None]*SEAT[VEIL]                   # the mist stays inside the disc
def moonlight(T):
    """what the great moon does to the night: a breath of lit mist in it, a road of light on the water.  give the result to the moment of shot 15 (after rows)"""
    f=light(T);on=float(np.clip(f.sum()/MOONFIRE.sum(),0,1.4));p=places(T)[0][VEIL];g=np.clip(f[VEIL]-.10,0,1.5)*(.44+.56*LAND[VEIL])*(T>=PHASE[VEIL]);n=len(VEIL);d=float(ss(.15,1.,on))
    pf=np.stack([p[:,0]+_vm[:,0],p[:,1]+1.4+_vm[:,1],p[:,2]-3,5.2-1.8*ss(27,34,_vr),PH[0][VEIL]+T*.02,VEIL%8,.115*g,.098*g,.080*g,.16*np.clip(g*2,0,1),0*g,0*g],1)
    return dict(puffs=pf,lights=[[0,46,-110,1500*on,1200*on,900*on]],rough=.05,amp=.026,r0=.58,gsky=.55-.20*d,gstar=1.-.35*d)
