"""living light (engine/lightplay.py), one piece after the other: a small film of 106 seconds.   python3 examples/lightplay_look.py still 7 11 24.6 38 52.6 66 78 88 98   (or go / join / check, see engine/runner.py)
   python3 examples/lightplay_look.py pictures [21 26 ...]      draws look/21 to look/27 again
   copy the piece you need and change it"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from runner import *;from more import *;from lightplay import *
film=Film(end=106.,out=OUT+'lightplay',base=dict(amp=.0010,gstar=.9,gsky=.55));act=film.act;ease=lambda a,b,T:float(soft_((T-a)/(b-a)))
def field(T,n,x,y,z,size=(.6,1.),seed=1,rise=.03,fire=1.):
    """lanterns far and near: x y z are (from, to)"""
    g=np.random.default_rng(seed);p_=np.stack([g.uniform(*x,n),g.uniform(*y,n),g.uniform(*z,n)],1);p_[:,1]+=rise*T+.05*np.sin(T*.5+np.arange(n));A,U,d=lanterns(p_,1.35,g.uniform(*size,n),fire,T,np.arange(n)*11);return dict(A=A,Ad=d,U=U,Ud=d)
def afloat(T,p_,size,fire=1.,seed=0):
    """small lanterns that lie on the water"""
    p_=np.array(p_,float);n=len(p_);p_[:,1]=.004+.003*np.sin(T*1.1+np.arange(n)*2);A,U,d=lanterns(p_,1.35,np.broadcast_to(np.asarray(size,float),n),fire,T,np.arange(n)*29+seed);return dict(A=A,Ad=d,U=U,Ud=d)
def view(eye,at,fov,T,focus,K=12,sway=.3):return dict(cam=cam_(V(*eye),at,fov,T,sway),focus=focus,K=K)

# 1  a tune is written into the night: once as one line, once as silk
N1=[(1.6,60),(2.3,64),(3.0,67),(3.7,72),(4.7,69),(5.4,65),(6.3,76)];N2=[(8.6,64),(9.4,67),(10.2,72),(11.2,76),(12.0,71),(12.8,79)]
@act(0,16)
def writes(T):
    e=ease(0,16,T);eye=mix(V(-.5,1.25,0),V(.5,1.35,-.6),e);return lay(view(eye,(.1,1.25,-9),46,T,9.),field(T,46,(-60,60),(1.,12.),(-120,-34),(.8,1.5),4),afloat(T,[(-1.5,0,-2.9),(1.9,0,-4.3),(-3.4,0,-7.6)],(.30,.26,.34)),
        ribbon(T,N1,a=(-3.7,.55,-6.2),b=(3.9,.75,-10.5),high=2.5,eye=eye,till=9.6),ribbon(T,N2,a=(3.9,.55,-10.),b=(-3.2,.9,-7.6),high=2.3,strands=26,part=.62,life=5.5,eye=eye,seed=3))

# 2  a flock of lights: it pours past, gathers into a lantern on 24, and pours on over our heads
F1=figure('lantern',2600,at=(0,1.36,-8.6),size=1.24)
def flock(t):k=np.array([(14,9,3.2,-17),(18,3.5,2.9,-12.5),(21.5,-2.,2.5,-10),(25.5,-.6,1.9,-8.6),(28,.7,2.,-5.6),(31,1.3,3.3,-.6),(34,2,5,4)],float);return PchipInterpolator(k[:,0],k[:,1:])(np.clip(t,14,34))
@act(16,32)
def flies(T):
    e=ease(16,32,T);eye=mix(V(.3,1.15,0),V(-.35,1.05,-.4),e);return lay(view(eye,(0,1.35,-8.6),46,T,mix(8.6,5.,ease(26.5,29.5,T))),field(T,40,(-60,60),(1.,14.),(-120,-34),(.8,1.5),9),afloat(T,[(-1.35,0,-3.2),(2.3,0,-6.4)],(.30,.34)),
        swarm(T,2600,flock,lambda t:(2.9,1.,1.7),stops=[dict(at=F1,t=24.,till=25.6,gather=3.4,pour=3.)],stretch=1.6,shade=(GOLD,ROSE,VIOLET),pulse=(24.,),eye=eye))

# 3  the net of light: low over the water, and from straight above
@act(32,40)
def net_(T):
    e=ease(32,40,T);eye=mix(V(-.9,.62,-2.2),V(-.3,.50,-2.7),e);return lay(view(eye,(.15,.10,-5.2),44,T,2.5,16),field(T,26,(-26,26),(.6,7.),(-60,-13),(.6,1.),3),afloat(T,[(-.55,0,-4.4)],(.42,)),field(T,3,(.2,2.2),(.25,.7),(-7.5,-5.4),(.45,.6),12,.012),caustic(T,mesh=.11))
@act(40,48)
def under(T):
    e=ease(40,48,T);eye=mix(V(.2,3.3,-5.7),V(-.1,2.7,-5.9),e);p_=V(1.7-3.2*ease(41,48,T),.55,-6.5+.5*math.sin(T*.4));return lay(view(eye,(0,0,-6.4),52,T,3.0,10),afloat(T,[(-1.15,0,-6.0),(1.35,0,-7.0),(.75,0,-5.75)],(.40,.36,.28)),
        dict(parts=glint(p_[None],ICE[None],np.array([.016]),np.array([1.2]),np.array([3.]),2.),lights=np.array([[*p_,*(ICE*.036)]])),caustic(T,mesh=.13,strong=1.1))

# 4  one breath over the whole lake; it is with us on 54
@act(48,58)
def breathes(T):
    e=ease(48,58,T);eye=mix(V(0,1.9,0),V(0,1.75,-.5),e);return lay(view(eye,(0,1.55,-9),48,T,30.,8),dict(gstar=1.7),field(T,70,(-48,48),(.9,13.),(-110,-11),(.7,1.25),21),breath(T,[54.],eye=eye))

# 5  a flower of light, half of it in the mirror.  6  a great one, seen from above
@act(58,70)
def opens(T):
    e=ease(58,70,T);eye=mix(V(.7,.80,0),V(-.5,1.05,-.5),e);return lay(view(eye,(0,.42,-5.6),42,T,5.4,14),field(T,34,(-50,50),(1.,11.),(-110,-30),(.8,1.4),5),bloom(T,59.6+np.arange(28)*.25,at=(.1,0,-5.6),size=1.55,eye=eye,cup=1.15),
        bloom(T,62+np.arange(28)*.25,at=(-4.9,0,-10.5),size=1.2,eye=eye,seed=8,cup=1.2),bloom(T,63+np.arange(28)*.25,at=(5.6,0,-13.),size=1.3,eye=eye,seed=9,cup=1.2))
@act(70,82)
def above_(T):
    e=ease(70,82,T);eye=mix(V(.4,6.2,-5.7),V(0,8.4,-5.9),e);return lay(view(eye,(0,0,-6),46,T,7.5,8),bloom(T,71+np.arange(8)*.5,at=(0,0,-6),size=1.18,kind='rose',eye=eye,dot=.9),bloom(T,74.5+np.arange(8)*.375,at=(0,0,-6),size=2.9,kind='star',petals=8,eye=eye,n=7000,spin=-.02,light=.62),afloat(T,[(3.32*math.cos(a+.03*T),0,-6+3.32*math.sin(a+.03*T)) for a in np.arange(6)*TAU/6+.2],.26,.55+.45*ss(76,79,T)))

# 7  a lantern that lay folded on the water takes in a small light and stands up
PA=paper((0,.004,-2.),.80,unfold=(84.4,90.6),light=85.,come='below',travel=2.4,fire=((84.,.012),(85.2,.03),(87.,.16),(89.,.5),(91.,1.)),run=(85.6,90.4),eye=(0,.5,0))
@act(82,96)
def unfolds(T):
    e=ease(82,90,T);z=ease(90.2,94.6,T);eye=mix(mix(V(-.35,.40,-.35),V(.10,.46,.05),e),V(.18,.40,-1.18),z);return lay(view(eye,mix(V(0,.24,-2),V(.02,.34,-2),z),mix(36,38,z),T,float(np.linalg.norm(eye-V(0,.35,-1.72))),mix(9,3.5,z),.2),field(T,30,(-24,24),(.7,8.),(-60,-12),(.6,1.),14),PA(T,eye),caustic(T,mesh=.09,strong=.8*ease(87,91,T)))

# 8  a star in a drop, and the whole night upside down in it
def drop_(t):return V(.012*math.sin(t*.5),.26+.022*(t-96),-.40+.01*math.sin(t*.37))
@act(96,106)
def in_a_drop(T):
    e=ease(96,106,T);p_=drop_(T);eye=mix(V(-.05,.27,-.13),V(.045,.44,-.17),e);g=np.random.default_rng(3);m=np.concatenate([g.uniform((-.30,.10,-.75),(.30,.62,-.30),(15,3)),g.uniform(.0030,.0085,(15,1))],1);m[:,1]+=.012*(T-96);m=m[np.linalg.norm(m[:,:3]-p_,axis=1)>.07]
    return lay(view(eye,p_+V(.014,.004,0),27,T,float(np.linalg.norm(eye-p_)),5,.1),field(T,22,(-7,7),(.2,3.4),(-16,-4.5),(.45,.9),17,.02),dropstar(T,drop_,.021,eye=eye,grow=(96.4,99.),more=m))
PICTURES=(('21 a tune written into the night',(4.75,6.5,11.4,13.6)),('22 a flock of lights gathers and pours on',(18.6,22.2,24.2,28.8)),('23 the net of light',(34.,39.2,42.4,46.6)),('24 one breath over the lake',(50.,51.8,53.,53.8)),('25 flowers of light',(61.6,68.6,76.2,81.)),('26 a lantern unfolds',(84.3,87.6,89.4,95.)),('27 a star in a drop',(97.5,99.6,102.4,105.4)))
def pictures(only=()):
    d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','look');os.makedirs(d,exist_ok=True);d=os.environ.get('INTO',d)
    for name,ts in PICTURES:
        if only and name[:2] not in only:continue
        o=[cv2.resize(film.draw(int(round(t*FPS))),(960,540),interpolation=cv2.INTER_AREA) for t in ts];cv2.imwrite(f'{d}/{name}.jpg',np.vstack([np.hstack(o[:2]),np.hstack(o[2:])])[...,::-1],[1,90]);print(name,flush=True)
if __name__=='__main__':pictures(sys.argv[2:]) if sys.argv[1:2]==['pictures'] else film.main()
