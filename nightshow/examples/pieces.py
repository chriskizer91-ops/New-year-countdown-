"""the pieces of engine/more.py, one after the other: a small film of 70 seconds that begins and ends with the same picture.   python3 examples/pieces.py still 7.3 8 16.2 23 30 36 43.5 49.6 55 60.3   (or go / join / check, see engine/runner.py)
   python3 examples/pieces.py pictures        draws the six pictures in look/ again.       copy the piece you need and change it"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from runner import *;from more import *
film=Film(end=70.,out=OUT+'pieces',base=dict(amp=.0008,gstar=.8,gsky=.55));act=film.act;ease=lambda a,b,T:float(soft_((T-a)/(b-a)))
def way(*k):
    """a calm way through (second, x, y, z)"""
    k=np.array(k,float);f=PchipInterpolator(k[:,0],k[:,1:]);return lambda T:f(np.clip(T,k[0,0],k[-1,0]))
def lamp(T,p,s=1.,fire=1.,day=0):A,U,d=lanterns(np.array([p],float),1.35,s,fire,T,np.array([day]));d=np.array([day]);return dict(A=A,Ad=d,U=U,Ud=d)

# 1  the fixed picture lets go, and a lantern comes up through the water.  crown 7.0, the skin tears 7.16, a large drop lands on 8.5, free 10.1
UP=surface(way((0,0,-9,-34),(2.2,0,-6.4,-28.5),(4.6,0,-3.4,-19),(7.,0,-1.1,-12.2),(7.7,0,-.55,-12.2),(8.9,0,-.24,-12.2),(10.1,0,0,-12.2),(12.,0,.55,-12.25)),1.1,day=0,span=(4,12),tear=7.16,land=(8.5,9.2))
@act(0,12,((-4,-15.2,8,1024,.62),UP.poke,1.))
def comes(T):
    e=ease(0,12,T);eye=mix(V(.9,.65,-8.6),V(.75,.80,-8.4),e);return rise_out(together(dict(cam=cam_(eye,(0,.72,-12.2),40,T,.3),focus=3.7,K=30),UP(T,eye)),T,1.,6.4,things=(0,.2))

# 2  a lantern without a flame, and the flame that lives in its reflection.  the rims touch on 16
H_=way((12,-1,.62,-22.6),(14.2,-1,.30,-22.6),(15.1,-1,.10,-22.6),(15.78,-1,.017,-22.6),(16,-1,.002,-22.6),(20.6,-1,.002,-22.6));X=crossing(H_,16.,size=.5,day=223)
@act(12,20,((-4,-25.6,6,1024,.5),X.poke))
def crosses(T):e=ease(12,20,T);eye=mix(V(.35,.55,-20.9),V(.1,.50,-21.1),e);return together(dict(cam=cam_(eye,(-.95,.40,-23.2),42,T,.2),focus=float(np.linalg.norm(eye-V(-1,.2,-22.6))),K=45),X(T,eye))

# 3  snow, near and far, in the light of two lanterns.  it melts out of the shot before.  one flake stands before the lens on 23
@act(20,27,melt=.6)
def winter(T):
    eye,at=V(.1*(T-20),1.2,0),V(0,1.5,-8);q=together(lamp(T,(-1.6,.9,-5),1.,day=20),lamp(T,(2.4,1.6,-9),1.,day=30),lamp(T,(.4,2.6,-14),1.,day=40));return together(dict(cam=cam_(eye,at,46,T,.3),focus=4.0,K=6),q,dict(parts=snow(T,eye,at,lamps=lamps_of(q['A']),flakes=((23.,.24,.10,.62),))))

# 4  fireflies; three of them light up on 29, 29.4 and 29.8
@act(27,33,melt=.6)
def summer(T):
    p,l=fireflies(T,(-2.6,.25,-7,2.6,2.0,-2.6),lit=(29.,29.4,29.8));return together(dict(cam=cam_((0,1.1,0),(0,1.1,-8),44,T,.3),focus=4.6,K=20),lamp(T,(-.9,.35+.05*math.sin(T*.6),-5),.8,day=150),dict(parts=p,lights=l))

# 5  long slow shooting stars, on 34, 35.2 and 36.4
STARS=[dict(t=34.,a=(-.75,.62,-1),b=(.10,.36,-1),long=1.7),dict(t=35.2,a=(.75,.70,-1),b=(.05,.22,-1),long=1.6,col=(1.,.82,.6),light=.8),dict(t=36.4,a=(-.2,.75,-1),b=(.72,.34,-1),long=1.9)]
@act(33,39)
def august(T):return dict(cam=((0,1.6,0),(0,3.4,-10),52),shoot=shooting(T,STARS))

# 6  threads one hardly sees: a light down all of them, drops that land on 44 and 44.5, one that runs back up
D=threads([(x,6.,z,L) for x,z,L in((-1.5,-5,4.4),(-.8,-6.2,4.7),(-.15,-4.2,4.6),(.55,-5.2,4.2),(1.2,-6.5,4.8),(1.8,-4.6,4.5),(-2.2,-7,4.6),(2.6,-7.5,4.7))])
RUNS=[dict(i='all',t=39.6,to=42.,stay=False),dict(i=2,t=41.6,to=43.2,drop=44.),dict(i=3,t=42.,to=43.6,drop=44.5,col=(1.,.4,.35)),dict(i=0,t=42.4,to=44.,col=(.4,.8,1.)),dict(i=5,t=44.6,to=46.2,up=True,stay=False)];LANDS=D(40.,RUNS)[2]
def drops(w,t,dt):
    for a,x,z in LANDS:
        if hit(a,t,dt):w.drop(x,z,.05,-.012)
@act(39,47,((-4,-9,8,1024,.6),drops))
def dew(T):eye=V(0,1.3,0);p,l,_=D(T,RUNS,eye);return dict(cam=cam_(eye,(0,1.45,-6),48,T,.3),focus=4.8,K=18,parts=np.concatenate([p]+[ring_glow(x,z,a,T,(.16,.11,.045),v=.7) for a,x,z in LANDS]),lights=l)

# 7  a breath in cold air on 48.6 (nobody stands here: give it your own mouth)
@act(47,52)
def cold(T):q=lamp(T,(-.35,.75,-2.7),.7,day=350);return together(dict(cam=cam_((0,1.3,0),(0,1.3,-3),40,T,.3),focus=2.8,K=20),q,dict(parts=steam(T,(.75,1.42,-2.7),(-1,-.12,.15),(48.6,),lamps=lamps_of(q['A']))))

# 8  a flame goes out on 53.5, and a thread of smoke climbs
@act(52,58)
def out(T):
    f=1-ss(53.5,53.62,T);p=V(-.25,.72,-2.7);q=together(lamp(T,p,.7,float(f),day=364),lamp(T,(1.5,1.3,-5.5),.9,day=9));return together(dict(cam=cam_((0,1.0,0),(0,1.22,-3),42,T,.3),focus=2.8,K=20),q,dict(parts=wick(T,53.5,p+V(.03,-.005,.27),lamps=lamps_of(q['A'][1:],.4))))

# 9  the little one goes down through the water, its light goes out below, and everything comes to rest in the fixed picture
DOWN=surface(way((57,0,.62,-12.2),(59,0,.42,-12.2),(60.,0,.10,-12.2),(60.3,0,0,-12.2),(60.95,0,-.5,-12.2),(62.2,0,-1.5,-12.2),(64,0,-2.4,-12.2)),.5,day=223,span=(57,64),strong=.6,fire=lambda T:float(ss(62.4,60.9,T)))
@act(58,70,((-4,-15.2,8,1024,.60),DOWN.poke))
def goes(T):eye=V(.35,.55,-10.2);return settle(together(dict(cam=cam_(eye,(0,.16,-12.2),42,T,.3),focus=2.05,K=30),DOWN(T,eye)),T,61.4,68.4,things=(63.,69.))

def pictures():
    d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','look');os.makedirs(d,exist_ok=True);film.ready()
    for name,ts in(('9 through the surface',(7.0,7.27,7.7,8.5)),('10 the flame crosses',(14.6,15.9,16.07,16.6)),('11 snow and fireflies',(23.,24.6,29.1,30.)),('12 shooting stars and threads',(34.9,36.1,42.,43.3)),('13 breath and smoke',(49.1,49.8,54.2,55.2)),('14 melt, and into the fixed picture',(19.7,60.6,61.3,69.9))):
        o=[cv2.resize(film.draw(int(round(t*FPS))),(960,540),interpolation=cv2.INTER_AREA) for t in ts];cv2.imwrite(f'{d}/{name}.jpg',np.vstack([np.hstack(o[:2]),np.hstack(o[2:])])[...,::-1],[1,88]);print(name,flush=True)
if __name__=='__main__':pictures() if sys.argv[1:2]==['pictures'] else film.main()
