"""the pictures of the whale and her calf, in the film's own light.
     python3 look.py                    all of them into pictures/      (about two minutes)
     python3 look.py eye close          only these.   SIZE=960x540 OUT=/tmp/try/ python3 look.py side      small ones, somewhere else
     python3 look.py measure            how far any corner moves in a thirtieth of a second
   needs the painter with painter.patch in it: see NOTES.md.   a painter somewhere else: NIGHTSHOW_ENGINE and NIGHTSHOW_BUILD"""
import sys,os,time,math
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,os.environ.get('NIGHTSHOW_ENGINE') or os.path.normpath(HERE+'/../../nightshow/engine')]
from runner import *;import model as M
from model import whale,calf,pair,runoff,wet_since
from scipy.interpolate import PchipInterpolator
OUT_=os.environ.get('OUT',HERE+'/pictures')+'/';W,H=[int(v) for v in os.environ.get('SIZE','1920x1080').split('x')];u_=lambda v:V(*v)/np.linalg.norm(v)
# ---- a night over the mirror: lanterns, and she swims through them
WAY=[(-120,8,-58),(-80,9,-54),(-40,11,-50),(0,12.5,-46),(40,13,-46),(80,14,-50),(120,16,-56)];SC_=2.1;BEAT=lambda T:TAU*T/4.
R=np.random.default_rng(8);N=150;L0=np.stack([R.uniform(-60,60,N),R.uniform(1.5,42,N),R.uniform(-105,-8,N)],1)
def lamps(T,cam,keep=(),near=7.,few=999):
    """lanterns, but none right in front of the lens"""
    eye,to=V(*cam[0]),V(*cam[1]);f=u_(to-eye);p=np.concatenate([L0+V(0,.5,0)*T,np.asarray(keep,float).reshape(-1,3)]);d=p-eye;z=d@f;off=np.linalg.norm(d-z[:,None]*f,axis=1);r=np.linalg.norm(to-eye);k=np.nonzero(~((z>-2)&(z<r*.95)&(off<z*.42+2.5))|(np.arange(len(p))>=N))[0];k=k[(np.linalg.norm(d[k],axis=1)>near)|(k>=N)][-few:];A,U,dd=lanterns(p[k],math.pi/2+.4*np.sin(k*2.1)+0*p[k,0],1.,1.,T,k);return dict(A=A,Ad=dd,U=U,Ud=dd)
her=lambda t,d=59.,**k:whale(t,WAY,d+1.6*t,SC_,BEAT(t),**dict(dict(amp=.9,roll=4,glow=1.2,lit=1.2),**k))
def light(w,a=1.,b=1.):h=nose(w,-1.);m=nose(w,5.);return [[h[0]-4,h[1]+15,h[2]+18,26.*a,19.*a,13.*a],[m[0]-6,m[1]+18,m[2]-30,24.*b,29.*b,52.*b],[h[0]+16,h[1]-7,h[2]+8,9.*a,5.*a,2.6*a]]
def scene(T,cam,ws,**k):q=dict(cam=(tuple(cam[0]),tuple(cam[1]),cam[2]),whales=ws,expo=6.2,wheel=.33,rough=.006,r0=.45,aurora=[curtain(T,-340,-420,420,40,170,.045,1)],**lamps(T,cam,k.pop('keep',()),k.pop('near',7.),k.pop('few',999)));q.setdefault('lights',light(ws[0]));q.update(k);return q
def front(T=3.2):
    w=her(T,fine=2);h=nose(w,-3.);return scene(T,(h+V(11.5,-3.0,10.8),h+V(-4.4,-2.5,1.2),53),[w],focus=16.,K=8.,lights=light(w,.6,.6))
def back(T=2.2):
    w=her(T,fine=2);h=nose(w,9.5);return scene(T,(h+V(-21,7.5,10.),h+V(3.5,-3.8,-.4),54),[w],focus=20.,K=9.,lights=light(w,.8,.8))
def side(T=2.6):
    w=whale(T,[(x,y-5.,z) for x,y,z in WAY],59.+1.6*T,SC_,BEAT(T),amp=1.,roll=-7,glow=1.2,lit=1.2,wings=1.1,fine=2);h=nose(w,3.5);return scene(T,(V(h[0]+4,3.4,h[2]+36),V(h[0]-.8,2.6,h[2]),52),[w],focus=36.,K=12.,lights=light(w,.8,.8))
def close(T=2.6):
    w=her(T,fine=2,eye=.95,look=(.12,.02),);p,n,a,b=w['eyes'][1];return scene(T,(p+n*7.6-a*2.6-b*.6,p-a*2.2+b*.15,44),[w],focus=8.,K=9.,lights=light(w,.75))
def eye(T=2.6):
    w=her(T,fine=2,eye=.95,look=(.05,.02));p,n,a,b=w['eyes'][1];c=p+n*2.5-a*.50+b*.05;q=scene(T,(c,p+a*.03+b*.045,26),[w],focus=2.4,K=5.,keep=[p+n*2.3+a*1.55-b*.10,p+n*4.4-a*3.6+b*1.1,p+n*7.+a*4.6+b*2.6],near=5.,few=80,lights=light(w,.55));return q
def mother_and_calf(T=3.4):
    m,c=pair(T,WAY,59.+1.6*T,SC_,BEAT(T),amp=.9,roll=4,glow=1.2,lit=1.2,fine=2,look=(.05,-.16),calf_=dict(look=(.08,.20),eye=.98));h=nose(m,.6);return scene(T,(h+V(14,-6.6,22),h+V(-2.2,-4.6,2.),54),[m,c],focus=23.,K=10.)
# ---- the leap: the film's own way, seen from nearer
BR=[(-58,-40,-62),(-36,-27,-58),(-19,-12,-55),(-7,4,-53),(3,20,-52),(16,34,-52),(36,44,-54),(66,49,-60),(110,50,-72)];BDS=PchipInterpolator([86.4,87.0,87.4,87.9,88.6,89.6,90.8,92.2],[8.,12.,18.,28.,38.,46.,52.,57.5])
leap=lambda t,**k:whale(t,BR,float(BDS(t)),2.05,TAU*(t-.95)/4+1.4,**dict(dict(amp=mix(1.25,.7,ss(88,90,t)),roll=mix(0,-38,ss(87.6,90.5,t)),glow=1.15,wave=mix(-6,20,ss(87.6,89.6,t)),lit=1.1,wings=1.2),**k))
def breach(T=89.35):
    w=leap(T,wet=wet_since(T,87.5),wet_run=T-87.4,fine=2);h=nose(w,-1.5);c=V(-9,0,-53.5);C=(.46,.56,.80);cam=(h+V(9,-7.5,18),h+V(-1.7,-3.4,0),56)
    return scene(T,cam,[w],parts=np.concatenate([runoff(T,leap,start=86.5),splash(T,87.42,c,3600,13,1,C,.10,1.7,.085),splash(T,87.70,c,4200,19,2,C,.14,1.9,.09),splash(T,88.05,c+V(-4,0,0),3000,10,3,C,.0,2.2,.08)]),lights=[[-22,34,-34,11,13,16],[-2,4,-47,4,6,12],[14,24,-32,17,10,4.]],focus=20.,K=9.,wheel=.35,deep=(.004,.008,.022,.09))
def moment():
    """a real second of the finished film, with her in the old one's place"""
    sys.path.insert(0,os.path.normpath(HERE+'/../../film'));import show;show.whale=lambda T,*a,**k:whale(T,*a,**k);return show.film
def save(name,b,t0):os.makedirs(OUT_,exist_ok=True);cv2.imwrite(OUT_+name+'.jpg',b[...,::-1],[1,90]);print(OUT_+name+'.jpg',round(time.time()-t0,1),'s',flush=True)
def motion():
    """eight small pictures over two seconds"""
    S=Stage2(960,540);o=[]
    for i in range(8):
        T=2.+i*2/7;m,c=pair(T,WAY,59.+1.6*T,SC_,BEAT(T),amp=1.,roll=4,glow=1.2,lit=1.2);h=nose(whale(2.,WAY,59.+3.2,SC_,BEAT(2.),amp=1.,roll=4),2.);o.append(S.picture(dict(BASE,**scene(T,(h+V(5,-3.,34),h+V(-1,-4.6,0),48),[m,c]),t=T)).copy())
    return np.vstack([np.hstack(o[i:i+4]) for i in(0,4)])[::2,::2] if 0 else np.vstack([np.hstack([cv2.resize(q,(480,270),interpolation=cv2.INTER_AREA) for q in o[i:i+4]]) for i in(0,4)])
def measure():
    P=lambda f,T:f(T)['near']['V'][:,:3].copy();mc=lambda j:(lambda T:pair(T,WAY,59.+1.6*T,SC_,BEAT(T),amp=1.,roll=4,glow=1.2,lit=1.2)[j])
    for nm,f,a,n in(('mother',mc(0),1.,240),('calf',mc(1),1.,240),('the leap',leap,87.,140)):
        q=q2=None;o=[];c=[]
        for i in range(n):
            p=P(f,a+i/30)
            if q is not None:d=np.linalg.norm(p-q,axis=1);k=int(d.argmax());o.append((float(d[k]),a+i/30))
            if q2 is not None:d=np.linalg.norm(p-2*q+q2,axis=1);k=int(d.argmax());c.append((float(d[k]),a+i/30))
            q2,q=q,p
        o,c=max(o),max(c);print(f'{nm}: largest step of any corner in 1/30 s {o[0]*100:.1f} cm (at {o[1]:.2f} s); a step differs from the one before by at most {c[0]*100:.1f} cm (at {c[1]:.2f} s)',flush=True)
if __name__=='__main__':
    if not M.NEW:sys.exit('this painter does not know her yet: see NOTES.md (painter.patch)')
    a=sys.argv[1:] or ['front','back','side','close','film','motion','eye','mother_and_calf','breach'];S=None
    for n in a:
        t0=time.time()
        if n=='measure':measure();continue
        if n=='motion':save(n,motion(),t0);continue
        if n.startswith('film'):T=float(n[4:] or 93.9);os.environ['SIZE']=f'{W}x{H}';save('film',moment().draw(int(round(T*30))),t0);continue
        S=S or Stage2(W,H);f,_,T=n.partition('@');q=globals()[f](*([float(T)] if T else []));q=dict(BASE,t=float(T) if T else globals()[f].__defaults__[0],**q);save(f,S.picture(q),t0)
