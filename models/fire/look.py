"""the pictures of the fire, in the film's own light.   python3 look.py willow crown glitter palms close film        SIZE=3840x2160 python3 look.py film     (into nightshow/out/fire/look)"""
import sys,os,time,subprocess;H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_,os.path.join(H_,'..','..','nightshow','engine'),os.path.join(H_,'..','..','film')]
from runner import *
import model as fire
LANT=np.random.default_rng(9);N_=150;LP=np.stack([LANT.uniform(-95,95,N_),LANT.uniform(1,46,N_)**1.,-LANT.uniform(28,190,N_)],1);LY=LANT.uniform(0,TAU,N_)
def lamps_(T,p=LP,s=1.):k=np.arange(len(p));q=p+np.stack([.6*np.sin(T*.4+k),.5*T+0*k,0*k],1);A,U,d=lanterns(q,LY[:len(p)]+.1*T,s,1.,T,k);return dict(A=A,Ad=d,U=U,Ud=d)
def stage(T,eye=(0,2.6,0),up=11.,fov=51,yaw=0.,**k):
    a=math.radians(up);b=math.radians(yaw);e=V(*eye);q=dict(BASE,cam=(e,e+100*V(math.sin(b)*math.cos(a),math.sin(a),-math.cos(b)*math.cos(a)),fov),gsky=.55,amp=.014,rough=.036,r0=.46,floor=.8,famb=(.0018,.0016,.0044),wl=.003,tl=.0012,wheel=.45,expo=6.2,grain=2.6,**lamps_(T));q.update(k);return q
def folks(q,T,at=(-8.5,0,-23),up=1.,yaw=0.):
    lc=np.maximum(np.array(fire.key(q['lights'] if q.get('lights') is not None else np.zeros((0,6)),at)[3:])*.3,.012).astype(np.float32);u=lambda f:up;q['after']=lambda B,c:people(B,c,T,V(*at),lc,u,yaw=yaw);q['afterU']=lambda B,c:people(B,c,T,V(*at),lc,u,True,yaw=yaw);return q
S=dict(
 willow=(4.3,[(0.,'willow',(0,150,-340),104)]),
 crown=(2.7,[(0.,'crown',(30,138,-320),94),(1.5,'crown',(-165,112,-370),68),(.4,'strobe',(210,170,-430),80)]),
 glitter=(2.3,[(0.,'glitter',(-60,128,-310),88),(.8,'glitter',(130,116,-340),74,('silver',))]),
 palms=(1.75,[(0.,'palm',(-105,100,-300),82),(.12,'palm',(16,118,-310),94),(.30,'palm',(132,98,-300),80),(.6,'strobe',(0,200,-440),90)]),
 rings=(1.4,[(0.,'ring',(-85,130,-290),66,('aqua','rose')),(.1,'saturn',(80,126,-290),66,('violet','gold'))]),
 colours=(1.3,[(0.,'peony',(-120,135,-300),72,('blue','rose')),(.1,'chrys',(20,120,-300),72,('red',)),(.2,'crackle',(150,140,-300),70)]),
 rain=(9.0,[(0.,'rain',(0,74,-250),150),(7.4,'palm',(-60,170,-330),70)]),
)
CLOSE=[(0.,'embers',(0,0,-9),9.),(1.5,'willow',(-20,150,-300),92),(4.2,'palm',(95,95,-280),66)]
def close(T):
    """behind the family, near the water: embers sink round them, and each one leaves a ring, in light and in the water itself"""
    w=Water(-9.,-19.,22.,2048,1.3,max(T-2.4,0),fire.ripples(CLOSE));q=stage(T,eye=(1.1,.95,.9),up=-.6,fov=46,yaw=-2.,focus=8.,K=7.,amp=.0018,rough=.002,r0=.55);q=fire.into(q,T,CLOSE,haze=.4);q.update(w.to(T));return folks(q,T,(-1.3,0,-10.2),.0),T
def moment(k,T=None):
    if k=='close':return close(5.2 if T is None else T)
    t,L=S[k];T=t if T is None else T;q=stage(T);q=fire.into(q,T,L);return folks(q,T),T
_F={}
def film_(r):
    """the real moment of the film, r seconds after midnight: numbers, whale, birds, lanterns and family, with this fire instead of the old one"""
    import cues
    if not _F:
        os.environ.setdefault('SONG','');import show;_F['m']=show;show.CD.fires=lambda T:(np.zeros((0,11)),[]);show.CD.puffs=lambda T:np.zeros((0,12))
    m=_F['m'];q=dict(m.film.base);q.update(m.midnight(m.Z+r));q=fire.into(q,r,cues.MIDNIGHT,haze=.8*float(ss(0,3,r)));T=m.Z+r;old=q['after'];return folks(q,T,(-8.5,0,-23),.9),T
def draw(k,T=None,name=None):
    if draw.st is None:draw.st=Stage2(W,H,best=2)
    t0=time.time();q,T=film_(T if T is not None else 13.0) if k=='film' else moment(k,T);t1=time.time();q['t']=T+(0 if k=='film' else 50);o=draw.st.picture(q);t2=time.time();os.makedirs(LOOK,exist_ok=True);f=LOOK+(name or k)+'.jpg';cv2.imwrite(f,o[...,::-1],[1,90]);print(f,'rows',len(q['parts']),'lights',len(q['lights']),'ready',round(t1-t0,2),'painted',round(t2-t1,2),flush=True);return o
draw.st=None
def small(k,T,w=480):
    q,t=film_(T) if k=='film' else moment(k,T);q['t']=t+(0 if k=='film' else 50);return small.st.picture(q)
def motion():
    """motion.jpg: a crown and the finale, 8 pictures over 2 seconds each.   and how far anything moves between two pictures 1/30 s apart"""
    import cues
    small.st=Stage2(480,270,best=2);a=[small('crown',-.25+2*i/7) for i in range(8)]+[small('film',11.95+2*i/7) for i in range(8)];os.makedirs(LOOK,exist_ok=True);cv2.imwrite(LOOK+'motion.jpg',np.concatenate([np.concatenate(a[i:i+4],1) for i in range(0,16,4)])[...,::-1],[1,90])
    best={};up=lambda n,p,t:best.__setitem__(n,max(best.get(n,(0,0)),(p,round(t,2))));f=1080/2/math.tan(math.radians(51/2))
    for L,ts in((cues.MIDNIGHT,np.arange(-1.,24.,1/30)),(CLOSE,np.arange(0,12,1/30))):
        for T in ts:
            for s in fire.burning(T,L):
                k=s.kind.rstrip('-')
                for tr in s.tr:
                    climb=tr.m==1 and k not in('rain','embers')
                    for n,(p,q) in zip(('star','spark'),tr.step(T)):
                        if not len(p):continue
                        d=np.linalg.norm(q-p,axis=1);up((k,'climbing' if climb else n,'m'),float(d.max()),T-tr.t0);g=lambda x:x[:,:2]/np.maximum(-x[:,2:]-0.,1)*f
                        if L is cues.MIDNIGHT:up((k,'climbing' if climb else n,'px'),float(np.linalg.norm(g(q)-g(p),axis=1).max()),T-tr.t0)
    for n in sorted(best):print(*n,round(best[n][0],2),'at',best[n][1],'s after its start')
    p=lambda T:np.concatenate([s.puffs(T) for s in fire.burning(T,cues.MIDNIGHT)]);m=0
    for T in(2.,6.,9.,13.,15.):a,b=p(T),p(T+1/30);m=max(m,np.linalg.norm((a-b)[:,:3],axis=1).max() if len(a)==len(b) else 0)
    print('smoke',round(float(m),3),'m')
def clip(a=11.,b=16.,k='film',f=None):
    """a small film of the busiest seconds, only for tests/flash.py"""
    small.st=Stage2(480,270,best=1);f=f or OUT+'flash_test.mp4';p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','480x270','-r','30','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',f],stdin=subprocess.PIPE)
    for i in range(int((b-a)*30)):p.stdin.write(np.ascontiguousarray(small(k,a+i/30)).tobytes())
    p.stdin.close();p.wait();print(f)
if __name__=='__main__':
    for a in sys.argv[1:]:
        k,_,t=a.partition('@')
        if k=='motion':motion()
        elif k=='clip':clip(*(float(x) for x in t.split('-')) if t else ())
        else:draw(k,float(t) if t else None,a.replace('@','_') if t else None)
