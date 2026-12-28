"""the truck in the film's own light.   python3 look.py still front side ...   python3 look.py motion   python3 look.py time      (SIZE=960x540 while trying)"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));ENG=os.environ.get('NIGHTSHOW_ENGINE',os.path.join(HERE,'..','..','nightshow','engine'));os.environ.setdefault('NIGHTSHOW_OUT',os.path.join(HERE,'..','..','nightshow','out','truck'));sys.path[:0]=[HERE,ENG]
from runner import *
import model as M,time
ACTS={}
def look(name,at=2.,water=None):
    def w(f):ACTS[name]=(f,at,water);return f
    return w
def field(n,box,seed,T,rise=.10,size=1.,near=None):
    """lanterns in a box, drifting up slowly;  near: some more (x,y,z,size)"""
    r=np.random.default_rng(seed);p=np.stack([r.uniform(*b,n) for b in box],1);sz=np.full(n,float(size));ya=r.uniform(-.5,.5,n)
    if near is not None:near=np.asarray(near,float);p=np.concatenate([p,near[:,:3]]);sz=np.concatenate([sz,near[:,3]]);ya=np.concatenate([ya,.5*np.sin(np.arange(len(near))*2.1)])
    k=np.arange(len(p));p=p+np.stack([.15*np.sin(T*.4+k),rise*T*(k<n)+.05*np.sin(T*.6+k*2),0*k],1);A,U,d=lanterns(p,math.pi/2+ya+.05*T,sz,1.,T,k);return dict(A=A,Ad=d,U=U,Ud=d)
SKY=dict(expo=6.4,gstar=1.15,amp=.0010)
def F0(T,seed=3,near=None,n=70):return field(n,((-17,17),(.6,9.),(-36,-6)),seed,T,.10,.9,near)
yw=lambda deg:math.radians(deg)
# the nose looks along +x when the heading is 0; the heading turns it towards the viewer
@look('front')
def front(T):return dict(SKY,cam=((4.9,1.05,4.3),(.25,.98,-.05),42),focus=5.6,K=9.,truck=M.parked((0,0),0.,T,lamps=.55,cabin=.35,wet=.8,beam=.06),**F0(T,3,[(3.37,.35,1.55,.34),(-1.0,4.7,-3.1,.62),(-2.6,5.6,-4.6,.8),(.6,5.0,-3.6,.6),(-2.6,2.7,2.6,.5),(4.6,2.3,-1.6,.55),(1.0,3.0,1.9,.42),(2.2,1.9,-3.2,.7),(.8,.7,3.9,.55)]))
@look('back')
def back(T):return dict(SKY,cam=((-5.4,1.35,4.2),(-.3,1.0,-.1),42),focus=6.,K=9.,truck=M.parked((0,0),0.,T,lamps=.7,cabin=.35,wet=.8),**F0(T,5,[(-3.4,.40,1.9,.34),(2.4,2.6,2.5,.5),(-3.6,2.5,-2.6,.6),(-.2,3.0,1.8,.42)]))
@look('side')
def side(T):return dict(SKY,cam=((-.1,1.15,8.3),(.05,1.0,0),38),focus=7.4,K=9.,truck=M.parked((0,0),0.,T,lamps=.6,cabin=.35,wet=.8),**F0(T,8,[(-2.9,.40,1.7,.34),(2.7,2.9,1.6,.5),(-3.4,2.9,-1.2,.6),(.3,3.1,1.8,.42),(3.4,.55,1.9,.30)]))
@look('close')
def close(T):return dict(SKY,cam=((2.75,.92,2.05),(1.05,.84,.82),40),focus=1.75,K=7.,truck=M.parked((0,0),0.,T,lamps=.55,cabin=.35,wet=1.),**F0(T,3,[(2.55,1.55,2.35,.32),(.55,1.9,2.0,.34),(3.2,.35,1.6,.28),(4.6,2.3,-1.6,.55)]))
@look('drops')
def drops(T):return dict(SKY,cam=((.42,1.38,1.62),(.12,1.17,.9),36),focus=.82,K=5.,truck=M.parked((0,0),0.,T,lamps=.55,cabin=.4,wet=1.),**F0(T,3,[(1.15,1.55,2.1,.34),(-.5,2.3,2.6,.40),(-1.9,1.2,2.4,.34),(2.6,2.2,3.4,.5)]))
@look('arrived')
def arrived(T):return dict(SKY,cam=((-1.6,2.0,8.1),(-.25,.88,-.2),40),focus=7.6,K=8.,truck=M.parked((0,0),yw(8),T,lamps=.35,cabin=1.,doors=(0,1,0,1,0),wet=.8),**F0(T,8,[(-3.4,.9,-3.2,.5),(3.9,2.2,-2.6,.55)]))
@look('inside')
def inside(T):return dict(SKY,cam=((-.55,1.71,.02),(1.0,1.27,-.07),72),focus=1.3,K=3.,truck=M.parked((0,0),0.,T,lamps=.6,cabin=.55,wet=.8),**field(60,((7,40),(.4,8.5),(-15,15)),4,T,.10,.9,[(4.6,1.75,-1.1,.5),(5.6,1.5,1.5,.5),(-6.2,1.3,.9,.5),(-8.5,2.0,-.8,.6),(-5.4,1.1,-2.6,.5),(-9.5,1.9,-3.6,.7),(-14,3.3,.2,.8),(-13,2.6,-6,.8),(-7,1.2,3.0,.5),(-12,2.4,5.2,.8),(-20,3.8,-2.6,.9),(-22,2.4,3.2,.9)]))
@look('doors')
def doors_(T):return dict(SKY,cam=((-1.9,1.5,4.1),(.0,1.1,.5),44),focus=3.7,K=6.,truck=M.parked((0,0),0.,T,lamps=.5,cabin=.9,doors=(0,1,0,1,0),wet=.8),**F0(T,8,[(-2.6,2.4,1.5,.4)]))
@look('gate')
def gate(T):return dict(SKY,cam=((-6.0,1.5,2.7),(-1.2,1.15,0),42),focus=4.6,K=8.,truck=M.parked((0,0),0.,T,lamps=.6,cabin=.9,doors=(0,0,0,0,1),wet=.8),**F0(T,5,[(-3.4,.40,1.9,.34),(-3.6,2.5,-2.6,.6)]))
VT=9.;road=lambda t:np.stack([VT*(np.asarray(t)-2.),0*np.asarray(t)-3.],1);yaw=lambda t:np.zeros(np.shape(t));SP=tyres(road,yaw,-1.5,5.2,2400,22,1.1)
@look('film',2.,((-40,-40,80,2048,1.2),wake(road,yaw,SP),1.))
def film_(T):
    x=float(road(np.array([T]))[0,0]);return dict(cam=cam_((x+6.2,1.1,5.6),(x-1.2,1.7,-3.),46,T,.8),focus=10.,K=26.,expo=6.3,truck=M.tr(road,yaw,T,spin=x/.47,cabin=.4,wet=1.),parts=spray(SP,T,.35,warm=.25),tss=3,**field(90,((-30,26),(.5,15),(-46,-6)),6,T,.6,1.,[(3.3,1.0,-.6,.6),(-4.4,2.6,-1.,.7)]))
@look('old',2.,((-40,-40,80,2048,1.2),wake(road,yaw,SP),1.))
def old(T):q=film_(T);t=q['truck']=dict(q['truck']);t.pop('own',None);t.pop('ground',None);return q
# two seconds in which two doors open and the light comes on
def opening(T):return dict(doors=(0,M.ease(T,.10,1.5),0,M.ease(T,.35,1.5),0),cabin=.15+.85*M.ease(T,.10,1.1))
@look('motion',0.)
def motion_(T):return dict(SKY,cam=((-1.5,1.4,6.4),(-.1,1.1,0),42),focus=6.,K=8.,truck=M.parked((0,0),yw(8),T,lamps=.35,wet=.8,**opening(T)),**F0(T,8,[(-3.4,.9,-3.2,.5),(3.9,2.2,-2.6,.55)]))
STAGE=None
def draw(name,T=None,change=None):
    global STAGE
    if STAGE is None:STAGE=Stage2(W,H,best=2)
    f,t0,wt=ACTS[name];T=t0 if T is None else T;q=dict(BASE);q.update(f(T));q['t']=T
    if change:change(q)
    if wt:q.update(Water(*wt[0][:4],wt[0][4],max(T-1.6,-1.),wt[1]).to(T))
    return STAGE.picture(q)
def save(p,im,q=90):os.makedirs(os.path.dirname(p),exist_ok=True);cv2.imwrite(p,im[...,::-1],[1,q])
if __name__=='__main__':
    a=sys.argv[1:];out=os.environ.get('INTO',OUT+'look')
    if a[0]=='still':
        for n in a[1:] or ACTS:t=time.time();save(f'{out}/{n}.jpg',draw(n));print(n,round(time.time()-t,2),'s',flush=True)
    if a[0]=='motion':
        t=np.linspace(0,2,8);F=[draw('motion',float(x)) for x in t];save(f'{out}/motion.jpg',np.vstack([np.hstack([cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA) for f in F[k:k+4]]) for k in(0,4)]),92)
        # how far does any corner move between two pictures 1/30 s apart?
        V=M.model('full').V;q=lambda T:M.parked((0,0),yw(8),T,**opening(T));at=lambda T:[V[k][:,:3]@R.T+s for k,R,s,_ in M.matrices(q(T)) if k in M.HINGED];b=(0,0);p0=at(0.)
        for n in range(1,61):p1=at(n/30);d=max(float(np.linalg.norm(x-y,axis=1).max()) for x,y in zip(p0,p1));b=max(b,(d,n/30));p0=p1
        print('largest step of any corner %.1f mm, at %.2f s'%(b[0]*1000,b[1]))
    if a[0]=='time':
        for n in a[1:] or('film','front','close','drops'):
            draw(n);f=lambda c:min((lambda t:(draw(n,None,c),time.time()-t)[1])(time.time()) for _ in range(3));no=lambda q:q.pop('truck');x,y=f(None),f(no);print(n,'with the truck %.2f s, without %.2f s: %.2f s for the truck'%(x,y,x-y),flush=True)
