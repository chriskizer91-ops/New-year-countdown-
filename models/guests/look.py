"""the three guests in part 3's own light, cameras and seconds.      python3 look.py still 128.6 141.5 123.4      (T is the second of the song; 200 and later: portraits; 300 Octave, 310 Ringlet)
   python3 look.py hand       every picture in pictures/         python3 look.py strip     the movement      python3 look.py steps     how far a corner moves between two pictures      python3 look.py cost      seconds a picture, seconds to open"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));os.environ.setdefault('NIGHTSHOW_OUT',os.path.join(HERE,'..','..','nightshow','out','guests'));sys.path[:0]=[HERE,os.environ.get('NIGHTSHOW_ENGINE',os.path.join(HERE,'..','..','nightshow','engine'))]
from runner import *
import importlib.util;ENG=sys.modules['kit'].__file__.rsplit('/',1)[0]
from scipy.interpolate import PchipInterpolator
import guests as G,word as W_
def neighbour(name,mod='model'):
    """the family, the crane: they have a model.py too, so they are opened under a name of their own"""
    d=os.path.join(HERE,'..',name);k=name+'_'+mod
    if k in sys.modules:return sys.modules[k]
    sys.path.insert(1,d);s=importlib.util.spec_from_file_location(k,os.path.join(d,mod+'.py'));m=importlib.util.module_from_spec(s);sys.modules[k]=m;s.loader.exec_module(m);return m
fam=lambda:neighbour('family');crane=lambda:neighbour('crane')
A3=G.A3;film=Film(end=400.,out=OUT+'film');act=film.act;ss=G.ss;mix=G.mix;R=np.random.default_rng(5)
def cam(n,T,hand=None,roll=0.):
    """the camera of a shot, as it stands in shots.json"""
    c=W_.SHOTS[n-1]['camera'];K=c['keys'];t=[k[0] for k in K];f=lambda j:np.array(PchipInterpolator(t,np.array([np.atleast_1d(k[j]) for k in K],float))(np.clip(T,t[0],t[-1])));return cam_(tuple(f(1)),tuple(f(2)),float(f(3)[0]),T,c.get('hand',.3) if hand is None else hand,roll)
def field(n,box,seed,T,rise=.12,size=1.,near=None,fire=1.):
    """lanterns in a box ((x0,x1),(y0,y1),(z0,z1)), drifting up slowly.   near: rows x y z [size] that stand first"""
    r=np.random.default_rng(seed);p=np.stack([r.uniform(*b,n) for b in box],1);ya=r.uniform(-.5,.5,n);k=np.arange(n);sz=np.full(n,float(size))
    if near is not None:
        for i,a in enumerate(near):
            p[i]=a[:3]
            if len(a)>3:sz[i]=a[3]
    p=p+np.stack([.25*np.sin(T*.4+k),rise*(T%40)+.1*np.sin(T*.6+k*2),0*k],1)*np.where(np.arange(n)<len(near or []),.12,1.)[:,None];A,U,d=lanterns(p,math.pi/2+ya+.05*T,sz,fire,T,k);return dict(A=A,Ad=d,U=U,Ud=d)
def more(F,pos,size,T,fire=1.,yaw=None):
    if not len(pos):return F
    k=np.arange(len(pos))+400;A,U,d=lanterns(np.asarray(pos,float),math.pi/2+.3*np.sin(k) if yaw is None else yaw,size,fire,T,k);return dict(A=np.concatenate([F['A'],A]),Ad=np.concatenate([F['Ad'],d]),U=np.concatenate([F['U'],U]),Ud=np.concatenate([F['Ud'],d]))
KEY=(.70,.35,.55,.16,.095,.055)                                   # a warm light from the side for faces
CLEAR=(.003,.006,.020,.022);MURK=(.004,.007,.022,.9)              # how the water looks into the deep: the whole turtle, or only what stands out of it
for f_ in ('shots_salt.py','shots_choir.py','shots_umbrella.py','shots_others.py'):
    if os.path.exists(HERE+'/'+f_):exec(open(HERE+'/'+f_).read())

def close(T0,f,ls,n=60,fps=30.,c=None,only=()):
    """moves f(T) for n pictures: largest step of any corner between two pictures, and the largest change of that step (a snap would show there)"""
    if only and not any(x in ls for x in only):return
    a=[];p=[];old=None;v=None;pr=[]
    for i in range(n):
        X=[b['V'][:,:3] for b in f(T0+i/fps)];X=np.concatenate(X) if X else np.zeros((0,3))
        if old is not None and len(old)==len(X)>0:
            d=X-old;a.append(np.linalg.norm(d,axis=1).max())
            if c is not None:
                e=np.asarray(c[0],float);w=G.unit(np.asarray(c[1],float)-e);r=G.unit(np.cross(w,A3(0,1,0)));u=np.cross(r,w);k=540/math.tan(math.radians(c[2])/2);S=lambda X:np.stack([(X-e)@r,(X-e)@u],1)/((X-e)@w)[:,None]*k;pr.append(np.linalg.norm(S(X)-S(old),axis=1)[(X-e)@w>.2].max())
            if v is not None and len(v)==len(d):p.append(np.linalg.norm(d-v,axis=1).max())
            v=d
        else:v=None
        old=X
    print(f'{ls}: largest step {max(a)*100:.2f} cm a picture, largest change of step {max(p)*100:.2f} cm'+(f', on the screen {max(pr):.0f} of 1080 points' if pr else ''),flush=True)
def steps(only=()):
    import functools;close=functools.partial(globals()['close'],only=only)
    c=cam(3,25.);close(17.9,lambda T:G.frog(T,(-.72,0,-.32),.3,.70,0,[19.13,20.15],cam=c[0])['bodies'],'the big red frog sings (.70 m, camera of shot 3)',c=cam(3,18.8));close(24.8,lambda T:G.frog(T,(0,0,0),0.,.24,4,[25.6,26.1,26.4],cam=c[0])['bodies'],'the small blue frog, three notes in .8 s (.24 m)',c=cam(3,25.));close(60.,lambda T:G.frog(T,(0,0,0),0.,.36,2,[],cam=c[0])['bodies'],'a frog at rest, with one blink',95,c=cam(3,25.))
    close(125.,lambda T:salt14(T,eye=cam(14,T)[0],under=1.)['bodies'],'Old Salt comes up out of the water (head 6.6 m)',c=cam(14,126.));close(127.4,lambda T:salt14(T,eye=cam(14,T)[0],under=1.)['bodies'],'her eye opens',c=cam(14,128.));close(141.9,lambda T:G.salt_at(T,(2.9,.84,-.35),math.pi/2,8.,parts=('head',),notes=[],neck=(4.6,-3.2,-1.),calm=.93,open_=1-ss(142.6,143.86,T),smile=ss(142.4,143.86,T),cam=(0,1,3))['bodies'],'nose to nose: she smiles and closes her eye (head 2.8 m)',c=cam(16,142.));close(118.,lambda T:G.salt(T,(0,-12,-3),-.35,30.,notes=[])['bodies'],'the whole turtle swims (60 m)',c=cam(13,122.))
    f=lambda T:[b for b in G.umbrella(T,(0,24,-17),20.,beats=[74.86],light=[],open_=1-.97*ss(80.17,83.2,2*80.17+3.03-T) if T>79 else 1.,rain=0.)['bodies'] if len(b['V'])==768*8];close(73.9,f,'the edge of the umbrella closes for a beat (40 m)',c=cam(8,74.));close(80.1,f,'the umbrella opens in 3 s',95,c=cam(8,81.))
def cost():
    import subprocess
    for n,s in(('the seven frogs',"import guests as G;G.choir(1.)"),('one frog',"import guests as G;G.frog(1.,(0,0,0),0.,.36,2)"),('Umbrella',"import guests as G;G.umbrella(1.)"),('Old Salt, all of her',"import guests as G;G.salt(1.)"),('Old Salt, her head',"import guests as G;G.salt(1.,parts=('head',))")):
        t=[float(subprocess.run([sys.executable,'-c',"import sys,time;sys.path[:0]=[%r,%r];import kit,guests_tools;t=time.time();%s;print(time.time()-t)"%(HERE,ENG,s)],capture_output=True,text=True).stdout.split()[-1]) for _ in range(2)];print(f'{n}: ready in {min(t):.1f} s',flush=True)
    for n,f in(('the seven frogs',lambda T:G.choir(T,sing=W_.sing())),('Umbrella',lambda T:G.umbrella(T,(0,26,-46),27.,lit=W_.petals(10))),('Old Salt, all of her',lambda T:G.salt(T,lit=W_.answer())),('Old Salt, her head',lambda T:G.salt(T,parts=('head',)))):
        g=f(98.);t=time.time()
        for i in range(5):g=f(98.+i/30)
        print(f"{n}: {(time.time()-t)/5:.2f} s a picture to move, {sum(len(b['I'])//3 for b in g['bodies']):,} triangles",flush=True)
def flash(a,b,fps=15):
    """how often a quarter of the picture flashes: pairs of a rise and a fall of a tenth of full light within one second (small pictures, never written)"""
    n=int((b-a)*fps);L=[]
    for i in range(n):x=(cv2.resize(film.draw(int(round((a+i/fps)*30))),(48,27),interpolation=cv2.INTER_AREA)/255.)**2.2;L.append(x@[.2126,.7152,.0722])
    L=np.array(L);lo=L[0].copy();hi=L[0].copy();d=np.zeros(L[0].shape,int);U=[];D=[]
    for x in L[1:]:
        up=(x-lo>.1)&(d!=1);dn=(hi-x>.1)&(d!=-1);U.append(up);D.append(dn);d=np.where(up,1,np.where(dn,-1,d));lo=np.where(up|dn,x,np.minimum(lo,x));hi=np.where(up|dn,x,np.maximum(hi,x))
    U,D=np.array(U,int),np.array(D,int);q=[max((np.minimum(U[i:i+fps].sum(0),D[i:i+fps].sum(0))>=k).mean() for i in range(max(1,len(U)-fps+1))) for k in(1,2,3,4)]
    print(f'{a} to {b}: mean light {L.mean(axis=(1,2)).min():.3f} to {L.mean(axis=(1,2)).max():.3f}; in the worst second this much of the picture flashes once {q[0]*100:.0f} %, twice {q[1]*100:.0f} %, three times {q[2]*100:.0f} %, four times {q[3]*100:.0f} % (more than three over 25 % would be too much)',flush=True)
def strip(name,ts,cols=6,w=480):
    I=[cv2.resize(film.draw(int(round(t*30)))[...,::-1],(w,w*9//16),interpolation=cv2.INTER_AREA) for t in ts];cv2.imwrite(HERE+'/pictures/'+name,np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]),[1,90])
HAND={'1_choir.jpg':30.0,'1b_choir_nose_to_nose.jpg':47.45,'1c_choir_close.jpg':215.0,'4_umbrella.jpg':86.65,'4b_umbrella_beside.jpg':97.75,'4c_umbrella_close.jpg':261.2,'5_salt.jpg':128.75,'5b_salt_nose_to_nose.jpg':142.25,'5d_salt_close.jpg':241.6,'5c_salt_from_above.jpg':122.95,'together.jpg':150.60}
def hand(names=None):
    os.makedirs(HERE+'/pictures',exist_ok=True)
    for n,t in HAND.items():
        if names and not any(x in n for x in names):continue
        cv2.imwrite(HERE+'/pictures/'+n,film.draw(int(round(t*30)))[...,::-1],[1,90]);print(n,flush=True)
if __name__=='__main__':
    import time;a=sys.argv[1:]
    if a and a[0]=='hand':hand(a[1:])
    elif a and a[0]=='steps':steps(a[1:])
    elif a and a[0]=='cost':cost()
    elif a and a[0]=='flash':flash(float(a[1]),float(a[2]))
    elif a and a[0]=='strip':
        L=[16.4,18.2,19.6,21.2,23.6,28.4, 124.6,125.8,127.0,127.8,128.6,130.7, 77.0,79.6,81.4,83.4,84.6,86.6, 116.4,117.6,118.6,120.4,122.4,124.0];strip('motion.jpg',L)
    else:film.main()
