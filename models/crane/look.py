"""draws the pictures of the crane, in the light of the film.      python3 look.py front back side close film landing dance wing_with_lantern ...      (no name: all of them)
   SIZE=960x540 draws them small.   they go to NIGHTSHOW_OUT; KEEP=1 puts them into pictures/ as well.   python3 look.py measure [takeoff walk ...]: how far she moves between two pictures;  cost film: how long she takes"""
import sys,os,time;HERE=os.path.dirname(os.path.abspath(__file__))+'/';ENG=os.environ.get('NIGHTSHOW_ENGINE',HERE+'../../nightshow/engine');sys.path[:0]=[HERE,ENG]
from runner import *
from model import *
import model as M;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
R_=np.random.default_rng(12)
def night(T,near=(),n=70,seed=12,box=((-24,24),(1.2,17),(-46,-7)),size=1.,skip=None):
    """lanterns far and wide, and a few near ones: rows x y z size"""
    r=np.random.default_rng(seed);p=np.stack([r.uniform(*box[0],n),r.uniform(*box[1],n),r.uniform(*box[2],n)],1);p[:,1]+=.12*np.sin(T*.5+np.arange(n));s=np.full(n,size);y=r.uniform(-.5,.5,n)
    if skip is not None:k=~skip(p);p,s,y=p[k],s[k],y[k]
    if len(near):q=np.array(near,float);p=np.concatenate([q[:,:3],p]);s=np.concatenate([q[:,3],s]);y=np.concatenate([q[:,4] if q.shape[1]>4 else 0*q[:,0],y])
    A,U,d=lanterns(p,math.pi/2+y,s,1.,T,np.arange(len(p)));return dict(A=A,Ad=d,U=U,Ud=d)
def crane(*a,**k):return [lambda cam:M.crane(*a,cam=cam,**k)[0]]                              # posed when the camera is known: legs and eye are made for its distance
S={}
def scene(f):S[f.__name__]=f;return f
def cam3(at,h,d,up,fov,hand=0.,T=0.):h=math.radians(h);return ((at[0]+d*math.cos(h),up,at[2]+d*math.sin(h)),at,fov)
@scene
def side(T=1.1):return dict(cam=cam3((.02,.76,0),90,4.6,.86,21.5),bodies=crane(T,(0,0,0),'stand'),focus=4.6,K=26.,**night(T,[(-1.15,.95,.75,.42,.3),(1.35,1.55,-.8,.5,-.4),(-2.3,1.9,-2.2,.7,.2)],seed=5))
@scene
def front(T=9.4):return dict(cam=cam3((.02,.76,0),90,4.6,.95,21.5),bodies=crane(T,(0,0,1.28),'stand'),focus=4.6,K=26.,**night(T,[(-1.2,.62,.35,.42,.3),(1.25,1.35,.35,.5,-.4),(2.3,1.9,-2.6,.7,.2)],seed=8))
@scene
def back(T=4.1):return dict(cam=cam3((-.05,.74,0),90,4.6,1.05,21.5),bodies=crane(T,(0,0,-1.2),'stand'),focus=4.6,K=26.,**night(T,[(-1.05,.72,.55,.42,.3),(1.3,1.45,-.5,.5,-.4),(-2.3,2.1,-2.6,.7,.2)],seed=11))
@scene
def close(T=1.1):
    p=plan('stand',(0,0,.25)).pose(T);a,b=the_bird(0).head_at(p);at=a*.80+b*.20+np.array([-.02,-.065,0]);return dict(cam=((at[0]+.33,at[1]+.05,at[2]+1.0),at,22),bodies=crane(T,(0,0,.25),'stand',ss=3),focus=1.05,K=20.,**night(T,[(at[0]-.42,at[1]+.10,at[2]+.42,.22,.3),(at[0]+.62,at[1]-.05,at[2]-.75,.4,-.5),(at[0]-.7,at[1]+.2,at[2]-1.6,.5,.2)],seed=21))
@scene
def wing_with_lantern(T=2.3):
    y=1.0;q=dict(cam=((-.2,1.0,3.3),(-.30,1.22,0),24),bodies=crane(T,(1.02*math.cos(y),1.02*math.sin(y),y),'dance',who=0),K=24.);return dict(q,**night(T,[(-.92,1.27,-.62,.40,.5),(.95,1.15,-.75,.34,.2)],seed=31,box=((-24,24),(1.2,17),(-46,-9))))
@scene
def landing(T=-.1):return dict(cam=((1.5,.55,3.9),(-.22,.86,0),25),bodies=crane(T,(0,0,.62),'land'),focus=4.3,K=22.,**night(T+9,[(-1.7,1.5,-.9,.6,.3),(1.6,.8,-1.6,.6,-.4)],seed=41))
@scene
def dance(T=2.62):return dict(cam=((.25,.95,6.0),(0,.52,0),31),bodies=crane(T,(0,0,.06),'dance',who=0)+crane(T,(0,0,.06),'dance',who=1),focus=6.,K=26.,**night(T,[(0,1.9,-1.3,.6,.3),(-2.,.75,.9,.5,-.2),(2.1,.9,.7,.5,.4)],seed=51))
@scene
def film(T=1.35):
    a=((0.,-5.4,1.5,-9.6),(1.35,-1.05,.98,-5.9),(2.7,3.2,1.25,-3.3));c=((0.,-1.0,2.3,-13.5),(1.35,2.9,1.75,-9.4),(2.7,7.1,1.8,-6.));b=crane(T,a,'fly',rate=1.5,k=.3)+crane(T,c,'fly',rate=1.45,k=3.2,detail=1)
    return dict(cam=((0,1.45,0),(.25,.35,-9),39),bodies=b,K=16.,**night(T,[(-3.6,2.7,-8.6,.8,.3),(2.35,3.1,-8.4,.8,-.3)],n=95,seed=63,box=((-26,26),(.8,20),(-58,-9))))
@scene
def flight(T=.30):return dict(cam=((1.9,3.1,3.0),(.05,2.2,0),30),bodies=crane(T,lambda t:(6*(t-.30),2.2,0.),'fly'),K=20.,**night(T,[(-1.6,2.5,-1.9,.6,.3),(1.7,1.6,-1.7,.6,-.4)],seed=71))
@scene
def wading(T=3.3):
    L=rings([(-1.2,0),(1.2,.2)],'wade');return dict(cam=((.9,.55,4.6),(.05,.74,0),23),bodies=crane(T,[(-1.2,0),(1.2,.2)],'wade'),focus=4.6,K=24.,water=((-4,-4,8,1536,.55),ripples(L)),**night(T,[(-1.3,.7,.6,.42,.3),(1.4,1.5,-1.2,.5,-.4)],seed=81))
@scene
def one_leg(T=6.):return dict(cam=cam3((.02,.76,0),80,4.6,.86,21.5),bodies=crane(T,(0,0,-.35),'stand',one=True),focus=4.6,K=26.,**night(T,[(-1.15,.95,.75,.42,.3),(1.35,1.55,-.8,.5,-.4)],seed=91))
WALK=dict(way=((-1.2,-.86),(.15,-.75)),on=(8.15,9.15,10.15,10.84))
@scene
def steps(T=9.02):
    """part 3, 8.15: four slow steps, each on a note"""
    L=rings(act='walk',**WALK);return dict(cam=((.2,.35,2.6),(0,.55,-.4),40),bodies=crane(T,act='walk',**WALK),K=16.,water=((-3.4,-4.2,7,1536,.55),ripples(L)),**night(T,[(-1.7,.75,-1.7,.42,.3),(1.5,1.35,-1.9,.5,-.4),(.75,.32,-.2,.22,.2)],seed=83))
RUN=dict(way=(0,0,0),on=(62.52,62.85,63.15,63.66,63.84),off=64.16,air=((66.2,14.,4.2,-1.),(67.5,22,6.,-3)))
@scene
def running(T=63.28):
    """part 3, 62.52: she runs, every foot on a drum, and leaves the water at 64.16"""
    L=rings(act='takeoff',**RUN);x=float(plan('takeoff',**RUN).pose(T)['pos'][0]);return dict(cam=((x+.4,.62,4.2),(x+.12,.78,0),34),bodies=crane(T,act='takeoff',**RUN),K=16.,water=((-1.5,-3.6,7.2,1536,.55),ripples(L)),parts=drops(T,L),**night(T,[(x-1.6,1.4,-1.6,.5,.3),(x+1.7,.75,-1.3,.42,-.4)],seed=85))
FL=None
def draw(n,W_=None,q=None,T=None,**k):
    global FL
    if FL is None:FL=Film(end=99.,out=OUT+'t');FL.ready()
    z=dict(FL.base);f=S[n] if q is None else None;q=q or (f(T) if T is not None else f());z.update(q);z['bodies']=[b(z['cam']) if callable(b) else b for b in z['bodies']];z.setdefault('afterU',wet(z['bodies']));z['focus']=sharp(z['bodies'],z['cam']) if z['bodies'] else z['focus'];t=T if T is not None else (f.__defaults__[0] if f else 1.);z['t']=abs(t)+1.;w=z.pop('water',None);z.pop('parts0',None)
    if w:wt=Water(*w[0][:4],w[0][4],t-2.5,w[1]);z.update(wt.to(t))
    t0=time.time();o=FL.S.picture(z);return o,time.time()-t0
def _strip(ts,q,rows=4,w=480):
    o=[]
    for T in ts:
        im,_=draw('strip',q=q(T),T=T);im=cv2.resize(im,(w,w*9//16),interpolation=cv2.INTER_AREA)[...,::-1].copy();cv2.putText(im,'%.2f'%T,(8,20),0,.45,(235,225,240),1,cv2.LINE_AA);o.append(im)
    return np.vstack([np.hstack(o[i:i+rows]) for i in range(0,len(o),rows)])[...,::-1]
def motion():
    """a strip: she lands"""
    return _strip(np.linspace(-1.35,.65,8),lambda T:dict(cam=((1.5,.85,6.6),(-.9,.92,0),24),bodies=crane(T,(0,0,.35),'land',detail=1),K=16.,**night(9.,[(-3.1,2.3,-1.6,.6,.3),(1.3,1.0,-1.6,.6,-.4)],seed=41)))
def on_the_drums():
    """two strips: the four slow steps at their seconds, the run and the take-off at theirs.   every picture stands on a footfall or half way to the next"""
    A=(8.15,8.7,9.15,9.65,10.15,10.5,10.84,11.6);B_=(62.52,62.70,62.85,63.15,63.42,63.66,63.84,64.16)
    a=_strip(A,lambda T:dict(steps(T),water=None));
    def C_(T):q=dict(running(T),water=None);x=q['cam'][0][0];q['cam']=((x+.05,.85,4.6),(x-.05,.80,0),30);return q                  # beside her, close enough to judge the legs
    return np.vstack([a,_strip(B_,C_)])
def measure(fps=30,only=()):
    """how far any corner of her moves between two pictures, act by act"""
    b=the_bird(0);way=lambda T:(6.*T,3+.4*np.sin(T),5*np.sin(T*.5))
    for n,k,t0,t1 in(('stand',dict(way=(0,0,0),one=(1.,6.)),0,9),('wade',dict(way=[(0,0),(1.2,.3),(2.4,0)]),-1,9),('fly',dict(way=way),0,3),('glide',dict(way=way),0,3),('takeoff',dict(way=(0,0,0)),-.5,4),('land',dict(way=(0,0,0)),-2.4,2.5),('dance',dict(way=(0,0,0)),0,8.2),('walk',WALK,7,12.5),('takeoff',RUN,61.5,66),('takeoff',dict(way=(-3,-9.5,0),on=(152.37,152.53,152.87,153.18,153.70),off=153.88),151.5,155.5),('land',dict(way=(1.9,-6,0),on=(112.17,112.5,112.8)),110,114.5),('dance',dict(way=(0,-2.4,0),bow=132.19,leap=136.17),131,141)):
        if only and n not in only:continue
        l=plan(n,**k);A=None;m=r=0;tm=0;lo=9;slip=0.
        for T in np.arange(t0,t1,1/fps):
            p=l.pose(T);V=b.pose(p)[:,:3];c=np.asarray(p['pos'],np.float32);lo=min(lo,V[:,1].min());st=getattr(l,'st',None)
            if st is not None:                                                                     # a foot that stands may not slide:  where the painted foot is, against where it should stand
                for i,sd in enumerate((1,-1)):
                    for a_,b_,x_,z_ in st.r[i]:
                        if a_+.02<T<b_-.12:q=V[b.sl['leg%d'%sd]][-24:].mean(0);slip=max(slip,float(np.hypot(q[0]-x_,q[2]-z_)))
            if A is not None:
                d=np.linalg.norm(V-A[0],axis=1).max();e=np.linalg.norm((V-c)-(A[0]-A[1]),axis=1).max()
                if d>m:m,tm=d,T
                r=max(r,e)
            A=(V,c)
        print('%-8s %.3f m between two pictures (at %.2f s), %.3f m seen from her own body.   lowest point %.3f m.   standing foot off its spot %.3f m'%(n,m,tm,r,lo,slip),flush=True)
def cost(n='film',T=None):
    """seconds she adds to a picture: with her and without, best of five"""
    q=S[n]();draw(n);w=[];o=[]
    for _ in range(5):t=time.time();S[n]();pose=time.time()-t;w.append(draw(n,q=dict(q))[1]);z=dict(q);z['bodies']=[];z['focus']=5.;o.append(draw(n,q=z,T=1.)[1])
    print(n,'posing %.2f s, drawing %.2f s with, %.2f s without: she adds %.2f s'%(pose,min(w),min(o),min(w)-min(o)),flush=True)
if __name__=='__main__':
    for n in sys.argv[1:] or [*S,'motion','on_the_drums']:
        if n=='measure':measure(only=sys.argv[sys.argv.index('measure')+1:]);break
        if n.startswith('cost'):cost(n[5:] or 'film');continue
        o,s=(globals()[n](),0.) if n in('motion','on_the_drums') else draw(n);f=OUT+n+'.jpg';os.makedirs(OUT,exist_ok=True);cv2.imwrite(f,o[...,::-1],[1,90]);print(n,round(s,2),'s',flush=True)
        if os.environ.get('KEEP'):cv2.imwrite(HERE+'pictures/'+n+'.jpg',o[...,::-1],[1,90])
