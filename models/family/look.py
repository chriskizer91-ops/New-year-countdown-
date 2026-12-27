"""pictures of the family in the film's own light.    python3 look.py front back side close film motion smallest shoulders roof lineup ...   SIZE=960x540 for quick ones"""
import sys,os,time,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.environ.get('NIGHTSHOW_ENGINE',HERE+'/../../nightshow/engine'),HERE]
from runner import *
import model as fam
film=Film(end=60.,out=OUT+'family',best=2);PIC=os.environ.get('PICTURES',LOOK);os.makedirs(PIC,exist_ok=True)
N_=90;R_=np.random.default_rng(3);L0=np.stack([R_.uniform(-34,34,N_),R_.uniform(3.,22,N_),-R_.uniform(16,80,N_)],1)
def sky(T,extra=(),n=N_,near=()):
    """lanterns far and wide, and those named by hand: (x,y,z,size)"""
    k=np.arange(n);p=L0[:n]+np.stack([np.sin(T*.2+k),.25*np.sin(T*.31+k*2.),np.cos(T*.17+k)],1)*.6;sz=np.full(n,1.2);ex=np.array(list(near)+list(extra),float).reshape(-1,4)
    P_=np.concatenate([ex[:,:3],p]);S_=np.r_[ex[:,3],sz];return lanterns_(P_,S_,T)
def lanterns_(P_,S_,T,yaw=None):k=np.arange(len(P_))*7%365;A,U,d=lanterns(P_,math.pi/2+.4*np.sin(k) if yaw is None else yaw,S_,1.,T,k);return dict(A=A,Ad=d,U=U,Ud=d)
S={}
def pic(f):S[f.__name__]=f;return f
UPL=lambda w,T:[('look',.85,(1.5,9.,-14.))]
def looking(p,cheer=()):return lambda w,T:[('look',.9,p)]
@pic
def front(T):
    """the family turned to us: yaw pi"""
    near=[(-2.0,.55,1.2,.42),(1.95,1.55,1.0,.42),(-1.95,1.95,-.6,.5),(3.6,.5,.6,.5)]
    return dict(cam=((0.02,1.32,6.4),(.02,.93,0),25),focus=6.4,K=20.,bodies=fam.family(T,(-.05,0,0),math.pi,acts=looking((.8,4.2,6.)),wind=.35,key=(.86,.20,.46,.25,.135,.060)),**sky(T,near=near))
@pic
def back(T):
    near=[(-3.0,1.1,-2.4,.5),(2.4,2.3,-2.,.5),(-.4,3.0,-2.2,.5),(3.4,.7,-1.2,.5),(-1.9,2.5,1.9,.5)]
    return dict(cam=((0,1.35,6.6),(0,1.12,0),32),focus=6.6,K=16.,bodies=fam.family(T,(.0,0,0),0.,acts=looking((1.,7.,-12.)),wind=.45),**sky(T,near=near))
@pic
def side(T):
    near=[(-1.9,1.0,.9,.5),(-1.6,2.3,-.6,.5),(1.9,2.6,-2.6,.5),(-3.2,.6,-1.5,.5)]
    return dict(cam=((3.4,1.35,4.6),(.15,1.02,0),30),focus=5.6,K=20.,bodies=fam.family(T,(0,0,0),1.95,acts=looking((-6.,4.6,2.)),wind=.4,key=(-.74,.16,.65,.27,.15,.068)),**sky(T,near=near))
@pic
def close(T):
    """the child and the smallest"""
    near=[(-.95,.62,1.15,.42),(.95,1.75,.75,.42),(2.2,1.2,-1.8,.5)]
    return dict(cam=((-.12,1.10,1.95),(.02,1.06,0),29),focus=1.95,K=26.,bodies=fam.family(T,(1.02,0,0),math.pi,acts=lambda w,T:[('look',.9,(-1.3,2.1,2.2)),('smile',.6)],wind=.3,only=['child','smallest'],at=dict(child=((.27,0,-.12),math.pi+.12),smallest=((-.26,0,.05),math.pi-.10)),ss_=3,key=(-.80,.10,.62,.27,.150,.068)),**sky(T,near=near))
def film_(ts=None):
    """the finished film's own moment, with this family in it.   FILM=93.4,97.5 other seconds"""
    import runpy;g=runpy.run_path(HERE+'/../../film/show.py');F=g['film'];fam.changeover(F,F.acts[-1][2].__globals__);L=(ts or os.environ.get('FILM','93.4')).split(',')
    for t in L:t0=time.time();b=F.draw(int(round(float(t)*FPS)));f=PIC+('/film.jpg' if len(L)==1 else f'/film_{t}.jpg');cv2.imwrite(f,b[...,::-1],[1,90]);print(f,round(time.time()-t0,2),'s',flush=True)
@pic
def far(T):
    """100 dots high: what the family costs in most shots"""
    HOME=V(-6.5,0,-15.);up=lambda q:float(ss(-1+q['late'],.4+q['late'],T));return dict(cam=((1.5,1.75,2.),(-3.6,5.4,-40),46),bodies=fam.people(T,HOME,(.05,.04,.07),up),truck=dict(x=-12.5,z=-19.5,yaw=.55,spin=0.,steer=.15,lamps=.55,beam=.03),rough=.008,**sky(T,near=[(-9.6,2.2,-14.,1.),(-3.0,3.2,-16.5,1.),(-6.,5.6,-17,1.)]))
@pic
def smallest(T):
    """the first lantern"""
    where=V(.45,0,0);yw=math.pi-1.18;at=dict(smallest=((0,0,0),yw),child=((1.02,0,-.50),math.pi-.85),father=((-.55,0,-1.02),math.pi+.25),mother=((.32,0,-1.35),math.pi+.05),teen=((1.28,0,-1.05),math.pi-.45));lan,ly=fam.lantern(T,at=at);fl=tuple(lan+V(0,.06,0));top=tuple(lan+V(0,.30,0))
    acts=dict(smallest=[('lantern',1.)],child=[('bend',1.),('look',.8,top),('smile',.8)],father=[('crouch',1.),('look',.8,top)],mother=[('bend',.75),('look',.85,top),('smile',.6)],teen=[('pocket',1.),('look',.9,top)])
    return dict(cam=((.12,.80,2.95),(.10,.62,-.2),33),focus=2.85,K=18.,bodies=fam.family(T,where,0,acts=acts,at=at,wind=.25,bl=11.),gsky=.5,**lanterns_(np.concatenate([lan[None],L0[:0]]),np.r_[.5],T,yaw=np.array([ly+.4])))
@pic
def shoulders(T):
    near=[(-.92,1.30,.6,.42),(1.55,1.95,-.3,.5),(-1.7,2.9,-1.0,.5)]
    return dict(cam=((-1.0,1.62,4.6),(.22,1.42,0),24.5),focus=4.7,K=20.,bodies=fam.family(T,(0,0,0),math.pi+.25,acts=dict(father=[('carry',1.),('look',.6,(-1.,4.,5.))],smallest=[('ride',1.),('look',.9,(-1.2,4.6,4.)),('smile',.7)],mother=[('look',.9,(-1.2,4.4,4.))]),only=['father','smallest','mother'],at=dict(mother=((.78,0,-.05),math.pi-.05)),wind=.35,key=(-.88,.10,.46,.27,.150,.068)),**sky(T,near=near))
def boxes(L):
    """plain boxes: (middle, half sizes, colour)"""
    o=[];I=[]
    for c,h,col in L:
        for a in range(3):
            for s in(-1,1):
                n=np.zeros(3);n[a]=s;u=np.roll(np.array([1.,0,0]),(a+1)%3);v=np.roll(np.array([1.,0,0]),(a+2)%3);b=len(o)*1
                for p,q in((-1,-1),(1,-1),(1,1),(-1,1)):x=np.array(c)+(n+u*p+v*q)*np.array(h);o.append([*x,*n,*col,0,.8,x@u,x@v,0])
                I+=[[b,b+1,b+2],[b,b+2,b+3]]
    return bodies.body(np.array(o),np.array(I),[bodies.mat(.45,.9,0,grain='hide',per=120,deep=.0002)])
@pic
def roof(T):
    """on the edge of a roof rack 1.9 m high; a plain box in the place of the truck"""
    H_=1.9;near=[(-1.9,2.4,1.1,.5),(2.2,3.4,.4,.5),(-.2,4.0,-1.,.5),(3.,1.5,1.,.5)]
    at={w:((x,H_,0),math.pi+t) for w,x,t in(('father',.12,.0),('mother',.86,-.06),('teen',-1.62,.10),('child',-.55,.02),('smallest',-1.06,.05))}
    return dict(cam=((-.75,1.95,6.2),(-.36,2.24,0),26.5),focus=6.2,K=16.,bodies=fam.family(T,(0,H_,0),math.pi,acts=lambda w,T:[('sit',1.),('look',.9,(1.,7.5,9.))],at=at,wind=.4,key=(-.86,.16,.48,.25,.138,.062))+[boxes([((-.35,H_-.08,-.75),(1.75,.05,.75),(.03,.03,.035)),((-.35,.88,-.85),(1.65,.88,.70),(.30,.31,.33))])],**sky(T,near=near))
@pic
def lineup(T):
    """for the eye of the maker: plain bright light from the front"""
    yw=float(os.environ.get('YAW','180'))*math.pi/180;w=os.environ.get('WHO');only=w.split(',') if w else None;acts=eval(os.environ['ACTS']) if os.environ.get('ACTS') else None;C_=[float(x) for x in os.environ.get('CAM','0,1.2,6.4,0,.95,0,31').split(',')]
    return dict(cam=(C_[:3],C_[3:6],C_[6]),bodies=fam.family(T,(0,0,0),yw,acts=acts,only=only,wind=float(os.environ.get('WIND','.3')),key=(-.45,.55,.8,.30,.27,.24),amb=6.,lod=int(os.environ.get('LOD','0')),habits=os.environ.get('HAB','1')=='1'),at=None,A=np.zeros((0,30)),Ad=[],U=np.zeros((0,30)),Ud=[])
@pic
def portrait(T):
    """one face, lantern light from the front, low on one side.  WHO, YAW (how far turned from us), AIM (how high they look)"""
    w=os.environ.get('WHO','mother');yw=math.radians(float(os.environ.get('YAW','20')));J=fam.data()[w]['J'];e=J['eyes'];hs=fam.data()[w]['hs'];k=float(os.environ.get('FAR','1.'));a=float(os.environ.get('AIM','2.2'));sd=float(os.environ.get('SIDE','-1'))
    return dict(cam=((0,e[1]+.02,1.25*k),(0,e[1]-.03*k,0),21),focus=1.25*k,K=22.,bodies=fam.family(T,(0,0,0),0,acts={w:[('look',.9,(2.2*math.sin(yw),e[1]+a,2.2))]},only=[w],at={w:((0,0,0),math.pi-yw)},wind=.3,ss_=3,habits=False,key=(.75*sd,-.25,.85,.34,.19,.085)),**sky(T))
def deed(w,T):
    """two seconds: they see it, and the arms go up"""
    a=float(ss(.15+.10*len(w)%.35,1.35+.10*len(w)%.35,T));side={'father':'R','mother':'R','teen':'R'}.get(w,'LR');return [('up',a),('look',.8,(1.2,3.5+2.*a,7.)),('cheer',a,dict(side=side,narrow=.6*(w in('father','mother','teen')),hop=a if w in('child','smallest') else 0.))]
def motion(T0=0.):
    """8 small pictures over two seconds, side by side in two rows"""
    film.ready();o=[]
    for i in range(8):
        T=T0+i*2/7;near=[(-3.1,.9,2.0,.5),(2.9,1.9,1.3,.5),(-1.1,3.2,1.4,.5),(3.6,.5,.6,.5)];d=dict(film.base);d.update(dict(cam=((0.,1.30,7.2),(0.,1.12,0),30),focus=7.2,K=16.,bodies=fam.family(T,(0,0,0),math.pi,acts=deed,wind=.4,key=(.86,.20,.46,.25,.135,.060)),**sky(T,near=near)));d['t']=2.+T;p=film.S.picture(d).copy();h,w=p.shape[:2];p=p[:,int(w*.20):int(w*.80)];o.append(cv2.resize(p,(480,int(p.shape[0]*480/p.shape[1])),interpolation=cv2.INTER_AREA))
    b=np.vstack([np.hstack(o[:4]),np.hstack(o[4:])]);f=PIC+'/motion.jpg';cv2.imwrite(f,b[...,::-1],[1,90]);print(f,b.shape)
def steps(name,acts,T0,T1,only=None,**k):
    """the largest way any corner goes between two pictures 1/30 s apart"""
    was=None;big=(0,);jerk=(0,);v0=None
    for i in range(int((T1-T0)*30)+1):
        T=T0+i/30;now={w:q.skin(.4,0)[0][:,:3] for w,q in fam.bodies_at(T,k.get('where',(0,0,0)),0.,acts,only,k.get('at')).items()}
        if was:
            v={w:now[w]-was[w] for w in now}
            for w in now:
                m=float(np.linalg.norm(v[w],axis=1).max());big=max(big,(m,w,round(T,2)))
                if v0:jerk=max(jerk,(float(np.linalg.norm(v[w]-v0[w],axis=1).max()),w,round(T,2)))
            v0=v
        was=now
    print(f'{name:34s} largest step {big[0]*100:5.2f} cm ({big[1]}, T {big[2]})   largest change of step {jerk[0]*100:5.2f} cm ({jerk[1]}, T {jerk[2]})',flush=True)
def measure():
    """how far things move from picture to picture, and what the family costs"""
    steps('standing, wind .4',None,0,8);steps('arms up in 1.2 s, with a hop',deed,0,2.4);steps('walking .62 m/s',lambda w,T:[('walk',1.,dict(speed=.62))],0,4,where=lambda T:(0,0,-.62*T))
    steps('kneeling down in 2 s',lambda w,T:[('kneel',float(ss(.5,2.5,T)))],0,3,only=['smallest']);steps('sitting, legs swinging',lambda w,T:[('sit',1.)],0,4)
def cost():
    film.ready()
    for k in('far','front','close','smallest'):
        T=2.;t=time.time();d=dict(film.base);d.update(S[k](T));b0=time.time()-t;d['t']=T;d.pop('at',None);t=time.time();n=5
        for _ in range(n):film.S.picture(d)
        a=(time.time()-t)/n;B_=d['bodies'];d['bodies']=[];t=time.time()
        for _ in range(n):film.S.picture(d)
        c=(time.time()-t)/n;print(f'{k:10s} posing {b0:.2f} s   with {a:.2f} s   without {c:.2f} s   extra {b0+a-c:.2f} s   triangles {sum(len(b["I"])//3 for b in B_):,}',flush=True)
NAME=dict(smallest='smallest_lights_lantern')
def save(k,T=2.,q=90):
    film.ready();d=dict(film.base);d.update(S[k](T));d['t']=T;d.pop('at',None);t0=time.time();b=film.S.picture(d);f=PIC+'/'+NAME.get(k,k)+'.jpg';cv2.imwrite(f,b[...,::-1],[1,q]);print(f,round(time.time()-t0,2),'s',flush=True);return b
if __name__=='__main__':
    for k in sys.argv[1:]:
        if k in('motion','measure','cost','film'):globals()[{'film':'film_'}.get(k,k)]();continue
        save({'smallest_lights_lantern':'smallest'}.get(k,k),float(os.environ.get('T','2.')))
