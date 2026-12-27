"""the five guests in the film's own light.   python3 look.py still 1 11 21 31 41     (every guest has ten seconds of its own)
   python3 look.py motion     the strip     python3 look.py steps [name ..]     how far any corner moves between two pictures
   python3 look.py cost       seconds a picture     python3 look.py hand     draws everything in pictures/"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));os.environ.setdefault('NIGHTSHOW_OUT',os.path.join(HERE,'..','..','nightshow','out','guests'));sys.path[:0]=[HERE,os.path.join(HERE,'..','..','nightshow','engine')]
from runner import *
import model as M
film=Film(end=160.,out=OUT+'film');act=film.act;R=np.random.default_rng(5)
def field(n,box,seed,T,rise=.12,size=1.,near=None):
    """lanterns in a box ((x0,x1),(y0,y1),(z0,z1)), drifting up slowly"""
    r=np.random.default_rng(seed);p=np.stack([r.uniform(*b,n) for b in box],1);ya=r.uniform(-.5,.5,n);k=np.arange(n)
    if near is not None:p[:len(near)]=near
    p=p+np.stack([.25*np.sin(T*.4+k),rise*T+.1*np.sin(T*.6+k*2),0*k],1);A,U,d=lanterns(p,math.pi/2+ya+.05*T,size,1.,T,k);return dict(A=A,Ad=d,U=U,Ud=d)
def more(F,pos,size,T,fire=1.):
    """a few lanterns more, held by somebody"""
    if not len(pos):return F
    k=np.arange(len(pos))+400;A,U,d=lanterns(np.asarray(pos,float),math.pi/2+.3*np.sin(k),size,fire,T,k);return dict(A=np.concatenate([F['A'],A]),Ad=np.concatenate([F['Ad'],d]),U=np.concatenate([F['U'],U]),Ud=np.concatenate([F['Ud'],d]))
def guest(q,g):
    """hangs a guest into a moment"""
    q=dict(q);q['bodies']=q.get('bodies',[])+g['bodies']
    if len(g.get('parts',[])):p=np.asarray(g['parts'],float).reshape(-1,11);q['parts']=np.concatenate([q['parts'],p]) if 'parts' in q else p
    if len(g.get('lights',[])):q['lights']=list(q.get('lights',[]))+list(g['lights'])
    return q
def on_water(T,where,lc,q=lambda q:0.,yaw=0.):return dict(after=lambda B,c:people(B,c,T,where,lc,q,yaw=yaw),afterU=lambda B,c:people(B,c,T,where,lc,q,True,yaw=yaw))
# 1  the choir
SING=[[1.,5.],[1.5,5.5],[1.9],[2.6],[.7,3.],[1.25,4.],[2.2]]                # when each of the seven sings
@act(0,10)
def choir(T):
    t=T;g=M.choir(t,(0,0,-.2),sing=SING);F=field(70,((-9,9),(.5,5.5),(-24,-3.5)),3,t,.05,.55,near=[(-1.75,.60,-2.2),(1.75,.42,-1.5),(.62,1.3,-3.2)])
    return guest(dict(cam=cam_((.0,.33,2.05),(-.02,.31,-.3),36,T,.3),focus=2.15,K=24.,expo=6.8,amp=.0009,**F),g)
@act(10,20)
def frog_close(T):
    t=T-10;g=M.frog(t,(0,0,0),.25,.5,1,[1.],fine=True);F=field(40,((-9,9),(.25,5.5),(-22,-2.2)),3,t,.05,.55,near=[(-1.0,.72,.9),(1.9,.9,-1.9),(.55,1.05,-2.6)])
    return guest(dict(cam=((.0,.34,1.75),(.0,.19,0),30),focus=1.7,K=8.,expo=6.8,**F),g)
# 2  octave
@act(20,30)
def octave(T):
    t=T-20;g=M.octave(t);F=field(100,((-40,40),(4,26),(-80,-24)),8,t,.12);L_=np.array(g['lamps']);F=more(F,L_[:,:3],L_[:,3],t,L_[:,4]);lc=np.array([.16,.10,.08])
    return guest(dict(cam=cam_((-.6,1.55,9),(1.4,4.0,-12),54,T,.5),expo=6.6,amp=.0012,deep=(.004,.007,.022,.9),**on_water(T,(-2.9,0,-3.4),lc),**F),g)
# 3  ringlet
@act(30,40)
def ringlet(T):
    t=T-30+4;g=M.ringlet(t,ticks=[.2+.5*i for i in range(20)],look=(4,1.2,-9));F=field(120,((-60,50),(4,34),(-90,-20)),9,t,.12);lc=np.array([.12,.085,.07])
    return guest(dict(cam=cam_((2,2.0,9),(3,4.9,-14),60,T,.5),expo=6.6,amp=.0010,lights=[[12,6,-6,1.2,.8,.5]],after=lambda B,c:people(B,c,T,(4,0,-9),lc,lambda q:.0),afterU=lambda B,c:people(B,c,T,(4,0,-9),lc,lambda q:.0,True),**F),g)
# 4  umbrella
def umb(T,cam,where,at=(0,26,-46),R_=27.,**k):
    g=M.umbrella(T,at,R_,eye=cam[0]);F=field(80,((-70,70),(2,20),(-100,-8)),10,T,.12);lc=np.array([.13,.10,.16]);return guest(dict(cam=cam,expo=6.6,amp=.0010,wl=.6,tl=.1,**on_water(T,where,lc),**F,**k),g)
@act(40,50)
def umbrella(T):return umb(T-40+1,cam_((0,1.7,20),(2.5,16.,-46),62,T,.4),(-5.5,0,-7),(0,27,-46),29.)
@act(95,100)
def umbrella_under(T):return umb(T-95+1,((-5,1.4,-28),(1,24,-47),84),(0,0,-46))
# 5  old salt
@act(50,60)
def salt_high(T):
    t=T-50;g=M.salt(t,(3,-11,-15),-.50,30.);F=field(85,((-60,60),(3,26),(-120,14)),11,t,.12,near=[(-3.5,2.4,-3),(3.6,3.4,-5.5),(.4,5.,-7),(-1.8,3.9,-1)])
    return guest(dict(cam=cam_((0,40,50),(1.5,-2.4,-11.5),57,T,.3),expo=6.8,amp=.0012,deep=(.003,.006,.020,.022),r0=.50,floor=.7,**on_water(T,(0,0,-4),np.array([.22,.15,.12])),**F),g)
# close ones, to judge the clay
@act(70,80)
def octave_close(T):
    t=T-70;g=M.octave(t);F=field(100,((-40,40),(4,26),(-80,-24)),8,t,.12,near=[(-1.6,2.2,-4.6),(4.2,3.6,-7.2)]);L_=np.array(g['lamps']);F=more(F,L_[:,:3],L_[:,3],t,L_[:,4])
    return guest(dict(cam=((.3,1.5,-3.),(3.7,1.7,-15.2),40),focus=11.,K=10.,expo=6.6,deep=(.004,.007,.022,.9),**F),g)
@act(80,90)
def ringlet_close(T):
    t=T-80+5;g=M.ringlet(t,ticks=[.2+.5*i for i in range(20)],look=(4,1.2,-9));F=field(120,((-60,50),(4,34),(-90,-20)),9,t,.12,near=[(8.2,2.6,-6.6),(12.6,1.6,-7.6)]);h=g['head']
    return guest(dict(cam=(h+V(-4.6,-1.2,6.),h+V(.4,.0,0),38),focus=7.5,K=10.,expo=6.6,**F),g)
def salt_at(T,H,yaw,size=30.,**k):
    """Old Salt, set down so that her head is at H"""
    c,s=math.cos(yaw),math.sin(yaw);h=V(0,-.015+.12*math.sin(k.get('head_up',0)),-1.12)*size;return M.salt(T,V(*H)-V(c*h[0]+s*h[2],h[1],-s*h[0]+c*h[2]),yaw,size,**k)
@act(100,110)
def salt_close(T):
    t=T-100;g=salt_at(t,(5.4,2.9,-12.5),math.pi-.90,19.,head_up=.04,parts=('head',),wake=.7,key=(-.65,.35,.60,.085,.060,.060));F=field(70,((-40,40),(4,24),(-90,-26)),12,t,.12,near=[(-1.2,3.4,-5.5),(-6.2,4.6,-9.),(1.6,6.2,-10.)])
    return guest(dict(cam=cam_((-.8,1.6,8.5),(2.2,3.6,-12),50,T,.4),expo=6.7,amp=.0012,deep=(.004,.007,.022,.9),**on_water(T,(-3.6,0,-3.5),np.array([.15,.10,.09])),**F),g)
@act(110,120)
def umbrella_mirror(T):return umb(T-110+1,cam_((0,1.8,17),(0,3.2,-46),74,T,.4),(-.2,0,2.),r0=.62)
# how each of them is seen first: only a little
@act(120,125)
def glimpse_choir(T):
    t=T-120;g=M.choir(t,(0,0,-.2),sing=[[],[],[],[1.],[],[],[]]);g=dict(g,bodies=[dict(b,amb=.35,key=(0,1,0,0,0,0)) for b in g['bodies']]);F=field(26,((-9,9),(1.2,6),(-40,-14)),3,t,.05,.55)
    return guest(dict(cam=cam_((.0,.33,2.05),(-.02,.31,-.3),36,T,.3),focus=2.15,K=24.,expo=6.2,amp=.0009,gsky=.45,**F),g)
@act(125,130)
def glimpse_octave(T):
    t=T-125;g=M.octave(t,up=[0,.0,.62,.0,0,.55,.58,0],head=False);F=field(70,((-40,40),(4,26),(-80,-24)),8,t,.12)
    return guest(dict(cam=cam_((-.6,1.55,9),(1.4,3.0,-12),54,T,.5),expo=6.4,amp=.0012,**on_water(T,(-2.9,0,-3.4),np.array([.10,.07,.07])),**F),dict(g,lamps=[]))
@act(130,135)
def glimpse_ringlet(T):
    t=T-130+4;w=M._C.setdefault('way',M.Way(M.ARCH,M.NECK));low=np.nonzero(w.X[:,1]<-1.9)[0];low=low[(w.X[low,0]>-7)&(w.X[low,0]<12)];g=M.ringlet(t,head=float(w.g[low[-1]]),ticks=[.2+.5*i for i in range(20)]);g=dict(g,bodies=g['bodies'][:2]);F=field(80,((-60,50),(4,34),(-90,-30)),9,t,.12)
    return guest(dict(cam=cam_((0,1.8,6),(-7,4.2,-40),44,T,.5),expo=6.4,amp=.0010,**on_water(T,(2.5,0,-5),np.array([.08,.07,.08])),**F),g)
@act(135,140)
def glimpse_umbrella(T):
    t=T-135+1.75;g=M.umbrella(t,(0,27,-30),29.,eye=(0,1.7,10));F=field(40,((-70,70),(2,20),(-100,-50)),10,t,.12)
    return guest(dict(cam=cam_((0,1.7,10),(1,2.4,-30),31,T,.5),expo=6.4,amp=.0010,wl=.3,tl=.05,**on_water(T,(-2,0,-4),np.array([.09,.08,.12])),**F),g)
@act(140,145)
def glimpse_salt(T):
    t=T-140+1.1;g=M.salt(t,(1.2,-17,-6),-.50,42.,bright=5.);F=field(60,((-60,60),(4,26),(-120,-20)),11,t,.12)
    return guest(dict(cam=cam_((0,4.2,10),(0,.4,-8),50,T,.5),expo=6.4,amp=.0010,deep=(.003,.006,.020,.26),r0=.5,**on_water(T,(0,0,-2),np.array([.12,.08,.07])),**F),g)
HERO=dict(choir=1.1,octave=21.2,ringlet=31.,umbrella=41.3,salt=51.)
def crop_sheet(items,f,w=960,cols=2,cap=54,gap=14):
    """pictures with a line of words under each"""
    h=w*9//16;rows=(len(items)+cols-1)//cols;im=Image.new('RGB',(cols*w+(cols+1)*gap,rows*(h+cap)+gap),(14,11,24));d=ImageDraw.Draw(im);F_=ImageFont.truetype(FONTS+'Poppins-Regular.ttf',26)
    for i,(a,tx) in enumerate(items):
        r=i//cols;n=min(len(items)-r*cols,cols);x=gap+(i%cols)*(w+gap)+(cols-n)*(w+gap)//2;y=gap+r*(h+cap);im.paste(Image.fromarray(cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)),(x,y));d.text((x+6,y+h+8),tx,font=F_,fill=(226,214,236))
    im.save(f,quality=90);print(f,im.size)
MOVE=dict(choir=.6,octave=20.3,ringlet=26.,umbrella=40.2,salt=50.)
def motion():
    """eight pictures over two seconds for each guest"""
    rows=[np.hstack([cv2.resize(film.draw(int(round((max(t0,30.) if n=='ringlet' else t0)*FPS+2*k/7*FPS))),(480,270),interpolation=cv2.INTER_AREA) for k in range(8)]) for n,t0 in MOVE.items()];cv2.imwrite(HERE+'/pictures/motion.jpg',np.vstack(rows)[...,::-1],[1,90])
def steps(names,seconds=8.):
    """how far any corner goes between two pictures 1/30 s apart, over eight seconds, in metres and in points of a 1080p picture.  A body is compared with itself: with the nearest one that has as many corners; one without a partner is counted as 'appears'"""
    for n in names:
        f=[x for x in film.acts if x[0]<=max(MOVE[n],{'ringlet':30.}.get(n,0))<x[1]][0][2];old=None;best=(0,);px=(0,);p99=0;new=[];N_=int(seconds*30)
        for i in range(N_+1):
            T=MOVE[n]+i/30;q=f(T);eye,_,fov=q['cam'][:3];b=[(x['V'][:29440,:3] if n=='octave' and k<8 else x['V'][::1+len(x['V'])//400000,:3]).copy() for k,x in enumerate(q['bodies'])]
            if old is not None:
                for k,p in enumerate(b):
                    c=[o for o in old if o.shape==p.shape]
                    if not c:new.append((i,k,None));continue
                    o=min(c,key=lambda o:float(np.linalg.norm(o[::97].mean(0)-p[::97].mean(0))))
                    if np.linalg.norm(o[::97].mean(0)-p[::97].mean(0))>.2*(1 if n=='choir' else 10):new.append((i,k,round(float(np.ptp(p,0).max()),3)));continue
                    d=np.linalg.norm(o-p,axis=1);m=int(d.argmax());p99=max(p99,float(np.percentile(d,99)));s=d/np.maximum(np.linalg.norm(p-np.asarray(eye),axis=1),.1)*540/math.tan(math.radians(fov)/2);h=int(s.argmax())
                    if d[m]>best[0]:best=(float(d[m]),round(T,2),k,p[m].round(2).tolist())
                    if s[h]>px[0]:px=(float(s[h]),round(T,2),k)
            old=b
        print(f'{n}: largest step {best[0]*100:.1f} cm (second {best[1]}, body {best[2]}, at {best[3]}), 99% of corners under {p99*100:.1f} cm; on the screen at most {px[0]:.1f} points of 1080; appears: {new}',flush=True)
def cost():
    """seconds a picture, with and without the guest: the best of three each, because the machine may be shared"""
    film.ready();b3=lambda f:min((lambda a:(f(),time.time()-a)[1])(time.time()) for _ in range(3))
    for n,t in dict(HERO,frog_close=11.04,octave_close=71.,ringlet_close=81.,umbrella_under=96.,salt_close=101.).items():
        i=int(round(t*FPS));film.draw(i);a=b3(lambda:film.draw(i));f=[x for x in film.acts if x[0]<=t<x[1]][0][2];q=dict(film.base);q.update(f(i/FPS+1e-4));q['t']=t;q.pop('puffs',None);k=sum(len(b['I'])//3 for b in q['bodies']);q['bodies']=[];b=b3(lambda:film.S.picture(dict(q)));print(n,'with',round(a,2),'without',round(b,2),'extra',round(a-b,2),'triangles',f'{k:,}',flush=True)
def hand():
    """all pictures of the folder"""
    P_=HERE+'/pictures/';os.makedirs(P_,exist_ok=True);d=lambda t:film.draw(int(round(t*FPS)));w=lambda n,a:cv2.imwrite(P_+n+'.jpg',a[...,::-1],[1,90]);L=[]
    for i,(n,t) in enumerate(HERO.items()):a=d(t);w(f'{i+1}_{n}',a);L.append((a,f'{i+1}  '+NAMES[n]));print(n,flush=True)
    crop_sheet(L,P_+'all.jpg');crop_sheet([(d(t),x) for t,x in((11.04,'The Choir, the gold one, on his note'),(71.,'Octave: lanterns in her eyes'),(81.,'Ringlet: every piece of his back is another cloth'),(96.,'Umbrella from below: a rose window'),(101.,'Old Salt: her head, asleep a moment ago'),(111.,'Umbrella and her other half'))],P_+'close.jpg');crop_sheet([(d(t),x) for t,x in((121.,'1  one small light in the dark'),(126.,'2  something reaches up'),(131.,'3  rings that stand on the water'),(136.,'4  light that falls like rain'),(141.1,'5  the ground lights up under their feet'))],P_+'glimpses.jpg');w('4b_umbrella_from_below',d(96.));w('3b_ringlet_close',d(81.))
NAMES=dict(choir='The Choir',octave='Octave',ringlet='Ringlet',umbrella='Umbrella',salt='Old Salt')
if __name__=='__main__':
    a=sys.argv[1] if len(sys.argv)>1 else ''
    motion() if a=='motion' else steps(sys.argv[2:] or list(MOVE)) if a=='steps' else cost() if a=='cost' else hand() if a=='hand' else film.main()
