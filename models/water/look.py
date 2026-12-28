"""the pictures of the water.   python3 look.py still 1 6 11 16 21 26 31      (SIZE=960x540 while trying)     python3 look.py pictures   python3 look.py strip"""
import sys
from model import *
from runner import *;from wet import contact
import importlib.util as iu
film=Film(end=60.,out=OUT+'water');act=film.act;R=np.random.default_rng(5);N=110;FAR=np.stack([R.uniform(-24,24,N),R.uniform(.5,17,N),-R.uniform(6,44,N)],1);YA=R.uniform(-.4,.4,N);_KP={}
def pool(name,*a,**k):
    if name not in _KP:_KP.clear();_KP[name]=Pool(*a,**k)
    return _KP[name]
def family():
    """the family of models/family, loaded beside us (both folders have a model.py)"""
    if 'water_family' not in sys.modules:
        p=os.path.join(HERE,'..','family');was={k:sys.modules.pop(k,None) for k in('model','look','body','clothes','sculpt','skin')};sys.path.insert(0,p);sp=iu.spec_from_file_location('water_family',os.path.join(p,'model.py'));m=iu.module_from_spec(sp);sys.modules['water_family']=m;sp.loader.exec_module(m);m.bodies_at(0.)
        sys.path.remove(p)
        for k,v in was.items():
            sys.modules.pop(k,None)
            if v is not None:sys.modules[k]=v
    return sys.modules['water_family']
def lamps(T,near=(),sz=.32,far=1.,only=None):
    """far lanterns, and a few small ones set by hand: x y z (size)"""
    p=FAR.copy();s=np.full(N,far)
    for i,q in enumerate(near):p[i]=q[:3];s[i]=q[3] if len(q)>3 else sz
    s[len(near):]*=1. if only is None else np.where(only(p[len(near):]),1.,1e-3);p[len(near):,1]+=.05*np.sin(T*.5+np.arange(N-len(near)));A,U,d=lanterns(p,math.pi/2+YA+.03*T,s,1.,T,np.arange(N)*5);return dict(A=A,Ad=d,U=U,Ud=d)
# 1  the crown, .075 s after the drop has met the water
@act(0,5)
def crown(T):
    W_=pool('c',-.60,-.80,1.2,n=1536,fn=3072,clear=.34);return dict(cam=((.02,.098,.345),(.004,.047,0),32),focus=.345,K=4.6,**lamps(T,[(-.34,.115,-1.15,.26),(.62,.42,-1.9,.32),(-1.5,.7,-3.2,.5),(.9,.10,-3.6,.5)]),**W_.at(T,drop_impact(T,T-.082,cell=.00042)))
# 2  the jet, and the last drop coming loose
@act(5,10)
def jet(T):
    W_=pool('c',-.60,-.80,1.2,n=1536,fn=3072,clear=.34);return dict(cam=((.03,.105,.37),(.0,.078,0),33),focus=.37,K=4.6,**lamps(T,[(-.30,.20,-1.25,.26),(.62,.42,-1.9,.32),(-1.5,.7,-3.2,.5),(.9,.10,-3.6,.5)]),**W_.at(T,drop_impact(T,T-.352,cell=.00042)))
# 3  time stands still: drops the size of a fist, each with the whole night upside down in it
HERO=[(-.052,.405,.62,.0165),(.066,.432,.585,.0125),(.010,.352,.60,.0085),(-.125,.452,.52,.0100),(.128,.366,.545,.0092),(.018,.462,.56,.0060),(-.105,.352,.56,.0056),(.088,.392,.64,.0042),(-.012,.442,.65,.0034),(.052,.366,.66,.0026),(-.075,.352,.67,.0030),(.108,.460,.60,.0040)]
@act(10,15)
def hang(T):
    W_=pool('h',-1.2,-1.6,2.4);d=hanging(T-10,at=(0,.42,.0),box=(1.5,.75,1.2),n=150,least=.0010,most=.010,hero=HERO);return dict(cam=((0,.405,.80),(.0,.408,0),39),focus=.185,K=3.2,**lamps(T,[(-1.0,.95,-1.9,.5),(1.3,1.6,-3.4,.6),(-.2,2.6,-6.,.8)]),**W_.at(T,d))
# 4  boots
@act(15,20)
def boots_(T):
    F=family();W_=pool('b',-.78,-.92,1.5,fn=3072);q=dict(cam=((.13,.150,.62),(.005,.078,-.02),34),focus=.60,K=5.,bodies=F.family(T,(0,0,-.05),math.pi,wind=.3,at=dict(smallest=((-.075,0,-.045),math.pi-.30),father=((.235,0,-.36),math.pi+.22)),only=['smallest','father'],acts=lambda w,T:[('free',1.)],key=(.86,.20,.46,.10,.055,.026)),**lamps(T,[(-.62,.30,-.75,.38),(.70,.62,-1.6,.38),(-.2,1.3,-3.,.5),(.60,.45,.65,.38),(-1.5,1.5,2.3,1.),(1.7,1.3,2.6,1.),(-.3,2.6,3.4,1.)]))
    return contact(q,T,pool=W_,things=[step(T,T-.30,-.085,.06,.085,1.2),step(T,T-1.0,.075,-.06,.085)])
# 5  salt under the water, and the net of light
@act(20,25)
def salt(T):W_=pool('s',-.60,-.82,1.18,n=1152,fn=3072);return dict(cam=((.03,.27,.40),(.0,-.02,-.02),40),focus=.46,K=3.4,**lamps(T,[(-.62,.42,-.80,.30),(.75,.34,-.45,.30),(.10,.9,-2.2,.4)]),**W_.at(T,step(T,T-.9,.16,-.02,.03,.8)))
# 6  the same place an hour later: a film of water over salt that is drying
@act(25,30)
def dry(T):W_=pool('d',-.60,-.82,1.18,n=1152,fn=3072,depth=.0055,breath=.012);return dict(cam=((.03,.20,.40),(-.05,-.0,-.06),40),focus=.42,K=3.4,**lamps(T,[(-.62,.36,-.80,.30),(.75,.34,-.45,.30),(.10,.9,-2.2,.4)]),**W_.at(T))
# 7  in the film: the truck stands still in the air of its own spray (film/acts.py, second 12.6)
lin=lambda t:np.stack([12.*(np.asarray(t)-30),0*np.asarray(t)],1);liny=lambda t:np.zeros(np.shape(t));SS=tyres(lin,liny,28.,32.,5200,22,1.25);_WK=[]
@act(30,35)
def film_(T):
    s=30+.040*(T-30);x=float(lin(np.array([s]))[0,0]);eye=np.array([x-4.6,.42,3.1]);at=np.array([x-1.7,.62,.5]);f=(at-eye)/np.linalg.norm(at-eye);r_=np.cross(f,[0,1,0]);r_/=np.linalg.norm(r_);u_=np.cross(r_,f)
    if not _WK:_WK.append(Water(-14,-10,28,2048,1.1,28.6,wake(lin,liny,SS)))
    w=_WK[0];w.to(s) if w.T<s else None;b,q=lenses(spray(SS,s,.16,.0015,1.1,warm=.22),eye,.0024)
    hero=[(*(eye+f*d+r_*a*d+u_*e*d),R) for d,a,e,R in((.62,-.345,-.085,.0128),(.60,.395,.125,.0104),(.66,.17,-.195,.0082),(.58,-.10,.235,.0066),(.74,-.50,.20,.0090),(.66,.50,-.135,.0058),(.78,-.13,-.235,.0072),(.58,.265,.045,.0034),(.52,-.215,.075,.0030),(.80,.05,.10,.0052),(.75,.38,-.245,.0060),(.60,-.43,.055,.0036),(.85,-.27,-.225,.0062),(.90,.22,.255,.0078),(.70,.12,.19,.0027),(.55,.07,-.115,.0024),(.50,-.40,-.20,.0040),(.50,-.372,-.175,.0019),(.57,-.30,-.02,.0021),(.64,.345,.09,.0026),(.52,.44,-.03,.0022),(.70,-.05,.015,.0017),(.60,.30,-.10,.0016),(.56,-.18,-.13,.0018))]
    h=hanging(T-30,at=eye+f*1.9,box=(1.9,1.1,1.7),n=190,least=.0009,most=.0095,seed=11,hero=hero);h['beads']=h['beads'][h['beads'][:,1]>.03]
    W_=pool('f',x-5.0,-2.6,5.6,n=1536,fn=2048,crystals=26000,big=.012,clear=.46,salt=1.0,breath=.010);m=[meniscus((x+wx,z,0.,.30,.32),.005) for wx in(1.53,-1.36) for z in(-.87,.87)];o=W_.at(T,dict(beads=b),h,contacts=m,wake=w);o['parts']=q
    return dict(cam=(eye,at,37),truck=dict(x=x,z=0.,yaw=0.,spin=x/.47,steer=0.,lamps=1.,beam=.075,pitch=.01),focus=.60,K=7.5,tss=3,expo=6.8,**lamps(T,[(x-6.8,2.1,-6.,1.),(x+9.5,3.6,-13.,1.),(x-3.2,3.4,-9.,1.),(x-9.,3.6,-12.,1.),(x-5.6,1.2,-16.,1.)],only=lambda p:(p-eye)@r_<-.12*((p-eye)@f)),**o)
PICS=dict(crown=(1.,),jet=(6.,),hanging=(11.,),boots=(16.,),close=(21.,),drying=(26.,),film=(31.,))
MOVE=lambda T:drop_impact(T,-.02,slow=.17)                                                          # two seconds = a third of a second of real time: hollow, crown, jet, last drop
def strip():
    """eight pictures over two seconds"""
    W_=Pool(-.60,-.80,1.2);S_=Stage2(640,360);o=[]
    for k in range(8):T=2*k/7;q=dict(BASE);q.update(dict(cam=((.02,.110,.43),(.004,.062,0),34),focus=.43,K=4.6,**lamps(T,[(-.34,.115,-1.15,.26),(.62,.42,-1.9,.32),(-1.5,.7,-3.2,.5),(.9,.10,-3.6,.5)]),**W_.at(T,MOVE(T))));q['t']=T;o.append(S_.picture(q).copy())
    return np.vstack([np.hstack(o[:4]),np.hstack(o[4:])])
def largest():
    """how far anything moves between two pictures 1/30 s apart.  for every piece of the crown and the jet: the way to the nearest piece one picture later (what has dived into the water is left out, threads under .8 mm too: they tear, as real ones do)"""
    from scipy.spatial import cKDTree
    import model as M
    def balls(t,seed):
        _,(c,g),_=M._crown(max(t,.002),seed);q,_=M._jet(t,seed);c=np.concatenate([c,q]);u=np.linspace(0,1,6)[:,None,None];return (c[None,:,:3]*(1-u)+c[None,:,3:6]*u).reshape(-1,3),(c[None,:,6]*(1-u[...,0])+c[None,:,7]*u[...,0]).ravel()
    big=(0,0,0)
    for seed in range(1,13):
        p=None
        for k in range(80):
            t=(k/30+.02)*.17;X,r=balls(t,seed)
            if p is not None:
                a=(p[1]>.0004)&(p[0][:,1]>.004)
                if a.any():big=max(big,(cKDTree(X[r>.0002]).query(p[0][a])[0].max()*1000,seed,round(t,3)))
            p=X,r
    print('crown and jet, slow=.17 as in motion.jpg, twelve different drops: %.1f mm (drop number %d, age %.3f s)'%big);h=[hanging(k/30)['beads'][:,:3] for k in range(61)];print('hanging drops: %.2f mm'%(max(np.linalg.norm(a-b,axis=1).max() for a,b in zip(h,h[1:]))*1000))
    W_=Pool(-.60,-.80,1.2);g=lambda T:W_.at(T,step(T,.2,0,0),drop_impact(T,-.02,.2,-.2,slow=.17))['near']['h'].copy();h=[g(k/30) for k in range(61)];print('water under a step and a drop, up or down: %.2f mm'%(max(np.abs(a-b).max() for a,b in zip(h,h[1:]))*1000))
if __name__=='__main__':
    P_=os.path.join(HERE,'pictures')+'/'
    if sys.argv[1:2]==['pictures']:
        for n,(t,) in PICS.items():
            if len(sys.argv)<3 or n in sys.argv[2:]:t0=time.time();cv2.imwrite(P_+n+'.jpg',film.draw(int(round(t*FPS)))[...,::-1],[1,90]);print(n,round(time.time()-t0,1),flush=True)
    elif sys.argv[1:2]==['largest']:largest()
    elif sys.argv[1:2]==['strip']:cv2.imwrite(P_+'motion.jpg',strip()[...,::-1],[1,90])
    else:film.main()
