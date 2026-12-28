"""pictures of the family in the film's own light.    python3 look.py front back side close film motion smallest shoulders roof lineup ...   SIZE=960x540 for quick ones"""
import sys,os,time,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.environ.get('NIGHTSHOW_ENGINE',HERE+'/../../nightshow/engine'),HERE]
from runner import *
import model as fam
ROOTM=os.environ.get('MODELS',HERE+'/..')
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
# ================================================================ the gestures, one small picture each
nrm_=lambda v:v/np.linalg.norm(v)
def star_(p,k=1.):
    """a small warm light"""
    p=np.asarray(p,float);return np.array([[*p,*(p+V(0,.0004,0)),r,*(np.array([1.,.52,.20])*c*k),0.] for r,c in((.0045,2.6),(.011,.55),(.024,.16),(.055,.040))])
def lan_(L,T):return lanterns_(np.r_[np.asarray(L['pos'],float),L['size']][None][:,:3],np.r_[float(L['size'])],T,yaw=np.array([L.get('yaw',.5)])) if L.get('tilt') is None else _tilted(L,T)
def _tilted(L,T):
    A,U,d=lanterns(np.asarray(L['pos'],float)[None],np.array([L.get('yaw',.5)]),np.r_[float(L['size'])],np.r_[1.],T,np.array([5]),tilt=(np.r_[float(L['tilt'][0])],np.r_[float(L['tilt'][1])]));return dict(A=A,Ad=d,U=U,Ud=d)
def floating(T,at=(0,.62,.55),size=.5):
    """a lantern that moves by itself: up and down, to and fro, and it tilts"""
    return dict(pos=V(*at)+V(.030*math.sin(T*1.1),.026*math.sin(T*1.7+.4),.024*math.sin(T*.9+1.)),yaw=.5+.10*math.sin(T*.6),tilt=(.085*math.sin(T*1.3),.075*math.sin(T*1.05+.8)),size=size)
def blob(p,r,col=(.10,.12,.20),n=36):
    """a plain large round thing: here the place of a nose"""
    u,v=np.meshgrid(np.linspace(0,TAU,n+1),np.linspace(.001,math.pi-.001,n//2+1));N=np.stack([np.sin(v)*np.cos(u),np.cos(v),np.sin(v)*np.sin(u)],-1).reshape(-1,3);X=np.asarray(p,float)+N*np.asarray(r,float);N=N/np.asarray(r,float);N/=np.linalg.norm(N,axis=1,keepdims=True);w=n+1;i=np.arange(n//2)[:,None]*w+np.arange(n)[None];i=i.ravel();I=np.concatenate([np.stack([i,i+1,i+w],1),np.stack([i+1,i+w+1,i+w],1)]);o=np.zeros((len(X),14));o[:,:3]=X;o[:,3:6]=N;o[:,6:9]=col;o[:,10]=1;o[:,11]=X[:,0];o[:,12]=X[:,1];return bodies.body(o,I,[bodies.mat(.35,1.,.1,.3,.2,grain='hide',per=60,deep=.0004)],amb=4.)
KEY=(-.70,.18,.62,.25,.140,.066)
def one(w,T,acts,yaw,at=(0,0,0),amb=4.,**k):return fam.family(T,(0,0,0),0,acts={w:acts},only=[w],at={w:(at,yaw)},wind=.25,ss_=3,habits=False,key=k.pop('key',KEY),amb=amb,**k)
FALLS=[(.60+.55*i,(-.075 if i%2==0 else .075)*-1,-.40*i-.2) for i in range(5)]
FIVE=dict(smallest=((-.10,0,.62),0.),child=((-.66,0,.10),math.pi/2-.15),father=((-.42,0,-.74),math.pi-.52),mother=((.38,0,-.72),math.pi+.50),teen=((.70,0,.06),-math.pi/2+.1))
def small(T,k):
    """-> what is in the picture, and the camera: place it looks at, how high the picture is, from where"""
    e=dict(A=np.zeros((0,30)),Ad=[],U=np.zeros((0,30)),Ud=[]);sit='smallest'
    if k=='cup':
        a=[('knees',1.),('look',.8,(.20,.47,.28)),('cup',1.,dict(at=(.18,.475,.26)))];return dict(e,bodies=one(sit,T,a,math.pi-.6),parts=star_((.18,.475,.26))),((.06,.45,.05),.92,(.5,.7,2.4))
    if k=='dip':
        a=[('stoop',1.),('look',.7,(.32,.0,.34)),('cup',1.,dict(at=(.30,.012,.33),tip=-.8))];return dict(e,bodies=one(sit,T,a,math.pi-.75),parts=star_((.30,.015,.33))),((.12,.32,.1),.92,(.1,.75,2.4))
    if k=='from below':
        L=dict(pos=(.27,.76,.24),size=.5,yaw=.9);a=[('look',.8,(.27,.86,.24)),('cup',1.,dict(at=(.27,.80,.24),tip=.95,open_=.15))];return dict(lan_(L,T),bodies=one(sit,T,a,math.pi-.85)),((.17,.62,.1),1.15,(-.3,.65,2.4))
    if k=='inhale':
        a=[('cup',1.),('look',.6,(.3,.8,.6)),('inhale',1.)];b=fam.bodies_at(T,(0,0,0),0,{'mother':a},['mother'],{'mother':((0,0,0),math.pi-1.0)},False)['mother'];return dict(e,bodies=one('mother',T,a,math.pi-1.0),parts=star_(b.cupped)),((.12,1.28,0),.86,(-.2,1.4,2.6))
    if k=='blow':
        at_=fam.bodies_at(T,(0,0,0),0,{'mother':[('cup',1.),('inhale',1.)]},['mother'],{'mother':((0,0,0),math.pi-1.0)},False)['mother'].cupped;a=[('cup',1.,dict(at=at_)),('blow',1.),('look',.6,(.4,1.2,.6))];return dict(e,bodies=one('mother',T,a,math.pi-1.0),parts=star_(at_,.7)),((.12,1.28,0),.86,(-.2,1.4,2.6))
    if k=='rim':
        L=floating(T,(.28,.64,.36));a=[('kneel',1.),('look',.8,tuple(np.asarray(L['pos'])+V(0,.12,0))),('rim',1.,L)];return dict(lan_(L,T),bodies=one(sit,T,a,math.pi-.7)),((.12,.52,.1),1.12,(.9,.9,2.5))
    if k=='five':
        L=floating(T,(0,.62,0),.62);an=fam.share_rim(FIVE,L);acts={w:[({'father':'kneel','mother':'kneel','teen':'crouch','child':'kneel','smallest':'bend'}[w],.6 if w=='smallest' else 1.),('look',.8,tuple(L['pos'])),('smile',.7),('rim',1.,dict(L,angles=an[w]))] for w in FIVE};return dict(lan_(L,T),bodies=fam.family(T,(0,0,0),0,acts=acts,at=FIVE,wind=.2,ss_=3,habits=False,key=KEY,amb=4.)),((0,.62,0),1.62,(1.2,1.9,3.2))
    if k=='pat':
        a=[('crouch',1.),('look',.8,(.20,0,.29)),('pat',1.,dict(at=(.20,.004,.29),times=[2.0,2.3]))];return dict(e,bodies=one(sit,T,a,math.pi-.75)),((.10,.38,.1),1.0,(-.2,.75,2.5))
    if k in('palm','palm shut'):
        P_=V(.22,1.16,.42);q=1. if k!='palm' else 0.;a=[('look',.8,tuple(P_+V(0,.05,0))),('smile',.6),('palm',1.,dict(at=P_,shut=q))];o=dict(e,bodies=one('teen',T,a,math.pi-.35))
        if q==0:
            import importlib.util as iu;sys.path.insert(0,ROOTM+'/guests');import guests_choir as gc;g=gc.frog(T,P_+V(0,.0,0),.5,.105,3,[],(0.,.1),.3);o['bodies']=o['bodies']+g['bodies'];o['parts']=g.get('parts')
        else:o['parts']=star_(P_+V(-.0,.035,.02),.8)
        return o,((.13,1.26,.2),.72,(.9,1.55,2.5))
    if k=='touch':
        c_,r_=V(.79,.44,-.09),V(.72,.52,.62);u_=nrm_(V(-.62,.62,.42)/r_);P_=c_+u_*r_;n_=nrm_(u_/r_);a=[('look',.9,(1.1,1.05,.4)),('smile',.6),('touch',1.,dict(at=P_,normal=n_))];return dict(e,bodies=one(sit,T,a,math.pi-1.15)+[blob(c_,r_)]),((.30,.60,.1),1.18,(-.2,.9,2.5))
    if k in('wave','goodbye'):
        q=1. if k=='wave' else float(ss(.2,1.2,T));w='mother' if k=='wave' else 'father';a=[('look',.7*q,(1.,1.8,5.)),('smile',.8),('pocket',1-q),('wave',q)];return dict(e,bodies=one(w,T,a,math.pi-.2)),((-.05,1.26 if w=='mother' else 1.36,0),1.06 if w=='mother' else 1.35,(.2,1.3,2.8))
    if k=='walk':
        s=fam.Stroll('smallest',[(t,.35-.0,0) and (t,.55-z*.93+x*.36,-.25-z*.36*-1*0+x*.93) for t,x,z in FALLS]);return dict(e,bodies=fam.family(T,(0,0,0),0,acts={'smallest':[('step',1.,s)]},only=['smallest'],at={'smallest':s.at},wind=.3,ss_=3,habits=False,key=KEY,amb=4.)),((s.at(T)[0][0]+.05,.58,-.2),1.3,(s.at(T)[0][0]+.3,.75,2.6))
    if k=='boots':
        b=one('father',T,[],math.pi-.3)+one('smallest',T,[],math.pi+.2,at=(.42,0,.10));return dict(e,bodies=b,parts=fam.contact(b,(0.,.94,4.6))),((.2,.12,0),.42,(.1,.55,2.4))
    if k in('pickup','lifting','lifted','lift'):
        p=float(ss(.2,3.2,T)) if k=='lift' else dict(pickup=.36,lifting=.65).get(k,1.);at=dict(father=((-.16,0,0),math.pi-.9),smallest=((.20,0,.29),-.9));acts=dict(father=[('pickup',p,'smallest'),('look',.6,(.3,.9+.5*p,.4))],smallest=[('look',.6,tuple(mix(V(-.2,1.5,0),V(2.2,1.7,3.),float(ss(.5,1.,p))))),('smile',.7)]);return dict(e,bodies=fam.family(T,(0,0,0),0,acts=acts,at=at,only=['father','smallest'],wind=.25,ss_=3,habits=False,key=KEY,amb=4.)),((.05,.98 if p>.5 else .88,0),1.95 if k=='lift' else 1.75,(.9,1.2,2.8))
    if k=='round':
        at=dict(mother=((-.22,0,0),math.pi+.10),child=((.24,0,.04),math.pi-.05));acts=dict(mother=[('round',1.,dict(whom='child')),('look',.6,(1.2,2.2,3.)),('smile',.6)],child=[('look',.8,(1.2,2.6,3.)),('pocket',1.),('smile',.6)]);return dict(e,bodies=fam.family(T,(0,0,0),0,acts=acts,at=at,only=['mother','child'],wind=.25,ss_=3,habits=False,key=KEY,amb=4.)),((0,1.12,0),1.25,(.4,1.4,3.))
SHEET=['cup','dip','from below','inhale','blow','rim','five','pat','palm','palm shut','touch','wave','walk','pickup','round']
def shot_(S_,k,T,extra=0):
    q,(c,h,f)=small(T,k);c=V(*c);f=V(*f);D=np.linalg.norm(f-c)*1.9;f=c+(f-c)*1.9;fv=2*math.degrees(math.atan(h/2/D));d=dict(film.base);d.update(cam=(tuple(f),tuple(c),fv),focus=D,K=8.,gsky=.55,round=1.);p=q.pop('parts',None);d.update(q)
    if p is not None and len(p):d['parts']=np.asarray(p,float)
    d['t']=T;return S_.picture(d).copy()
def sheet(name,ks,Ts,W,H,n):
    from runner import Stage2
    film.ready();S_=Stage2(W,H,best=2);o=[shot_(S_,k,T) for k,T in zip(ks,Ts)];b=np.vstack([np.hstack(o[i:i+n]) for i in range(0,len(o),n)]);f=PIC+'/'+name+'.jpg';cv2.imwrite(f,b[...,::-1],[1,90]);print(f,b.shape,flush=True)
def gestures():
    ks=os.environ.get('ONLY');ks=ks.split(',') if ks else SHEET;W,H,n=[int(x) for x in os.environ.get('PANEL','384x360x5').split('x')];sheet('gestures',ks,[float(os.environ.get('T','2.0'))]*len(ks),W,H,n)
def strip():
    """STRIP=walk FROM=0 TO=3 COUNT=8: one gesture, second by second"""
    k=os.environ.get('STRIP','walk');n=int(os.environ.get('COUNT','8'));a,b=float(os.environ.get('FROM','0')),float(os.environ.get('TO','3'));W,H,m=[int(x) for x in os.environ.get('PANEL','480x540x4').split('x')];sheet('strip_'+k.replace(' ','_'),[k]*n,list(np.linspace(a,b,n)),W,H,m)
def steps(name,acts,T0,T1,only=None,**k):
    """the largest way any corner of the clothes, boots and mittens goes between two pictures 1/30 s apart, and the largest change of that way (a jerk).   with hands that have a place: how far from it they are"""
    was=None;big=(0,'',0);jerk=(0,'',0);v0=None;miss=(0,'',0)
    for i in range(int(round((T1-T0)*30))+1):
        T=T0+i/30;B=fam.bodies_at(T,k.get('where',(0,0,0)),k.get('yaw',0.),acts,only,k.get('at') or ({w:((0,0,0),0.) for w in only} if only and 'where' not in k else None));now={w:q.skin(.4,0)[0][:,:3] for w,q in B.items()}
        for w,q in B.items():
            for j,P_,a in getattr(q,'need',[]):
                if a>.999:miss=max(miss,(float(np.linalg.norm(q.p['wri'+j]-q.own(P_))),w,round(T,2)))
        if was:
            v={w:now[w]-was[w] for w in now}
            for w in now:
                big=max(big,(float(np.linalg.norm(v[w],axis=1).max()),w,round(T,2)))
                if v0:jerk=max(jerk,(float(np.linalg.norm(v[w]-v0[w],axis=1).max()),w,round(T,2)))
            v0=v
        was=now
    print(f'{name:44s} step {big[0]*100:5.2f} cm ({big[1]}, {big[2]})   change of step {jerk[0]*100:5.2f} cm ({jerk[1]}, {jerk[2]})'+(f'   hand off its place {miss[0]*100:.2f} cm ({miss[1]}, {miss[2]})' if k.get('miss') else ''),flush=True)
def measure():
    """how far things move from picture to picture"""
    s_=lambda T,a,b:float(ss(a,b,T));only=os.environ.get('ONLY','')
    def do(n,*a,**k):
        if any(q in n for q in only.split(',')):steps(n,*a,**k)
    do('standing, wind .4',None,0,4);do('arms up in 1.2 s, with a hop',deed,0,2.4);do('walking .62 m/s',lambda w,T:[('walk',1.,dict(speed=.62))],0,3,where=lambda T:(0,0,-.62*T))
    do('kneeling down in 2 s',lambda w,T:[('kneel',s_(T,.3,2.3))],0,2.6);do('both knees, then stoop',lambda w,T:[('knees',s_(T,.2,2.2)),('stoop',s_(T,2.,3.4))],0,3.6,only=['mother','smallest']);do('crouching down in 1.6 s',lambda w,T:[('crouch',s_(T,.3,1.9))],0,2.2,only=['father','teen']);do('sitting, legs swinging',lambda w,T:[('sit',1.)],0,3)
    c=(.0,.02,-.42);do('cup: into the water, up, open',lambda w,T:[('stoop',1.-s_(T,1.4,2.6)),('knees',s_(T,1.4,2.6)),('cup',s_(T,0,1.),dict(at=lambda T:(0,.012+.50*s_(T,1.4,2.6),-.42+.12*s_(T,1.4,2.6)),tip=lambda T:-.8*(1-s_(T,1.3,2.4)),open_=lambda T:s_(T,2.8,3.6)))],0,3.8,only=['smallest'],miss=1)
    do('breath in 1 s, blow in .5 s',lambda w,T:[('cup',1.,dict(at=(0,1.20,-.33))),('inhale',s_(T,.2,1.2)*(1-s_(T,1.3,1.8))),('blow',s_(T,1.3,1.8)*(1-s_(T,2.2,3.2)))],0,3.3,only=['mother'])
    L=lambda T:floating(T,(0,.62,-.36));do('two hands on a rim that moves',lambda w,T:[('kneel',1.),('rim',1.,dict(lantern=L))],0,6,only=['smallest'],miss=1)
    L5=lambda T:floating(T,(0,.62,0),.62);an=fam.share_rim(FIVE,L5(0));do('five pairs of hands on a rim that moves',{w:[({'father':'kneel','mother':'kneel','teen':'crouch','child':'kneel','smallest':'bend'}[w],.6 if w=='smallest' else 1.),('rim',1.,dict(lantern=L5,angles=an[w]))] for w in FIVE},0,4,at=FIVE,miss=1)
    do('two pats on the water',lambda w,T:[('crouch',1.),('pat',1.,dict(at=(-.05,.004,-.35),times=[1.,1.3]))],.5,2.,only=['smallest'],miss=1);do('palm that closes in .6 s',lambda w,T:[('palm',1.,dict(at=(-.2,1.16,-.42),shut=lambda T:s_(T,.5,1.1)))],0,1.4,only=['teen'],miss=1);do('hand on a nose, laid there in 1.2 s',lambda w,T:[('touch',s_(T,.2,1.4),dict(at=(.1,.80,-.40),normal=(0,.4,1.)))],0,2.,only=['smallest'],miss=1);do('wave, begun in .8 s',lambda w,T:[('wave',s_(T,.2,1.))],0,3.)
    S1=fam.Stroll('smallest',[(.6+.5*i,(-.06 if i%2==0 else .06),-.36*i-.2) for i in range(6)]);do('walk with given footfalls',{'smallest':[('step',1.,S1)]},0,4,only=['smallest'],at={'smallest':S1.at})
    at=dict(father=((0,0,0),0.),smallest=((0,0,-.36),math.pi));do('father lifts the smallest in 3 s',lambda w,T:[('pickup',s_(T,.2,3.2),'smallest')] if w=='father' else [],0,3.5,only=['father','smallest'],at=at)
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
        if k in('motion','measure','cost','film','gestures','strip','measure'):globals()[{'film':'film_'}.get(k,k)]();continue
        save({'smallest_lights_lantern':'smallest'}.get(k,k),float(os.environ.get('T','2.')))
