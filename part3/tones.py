"""ONE LIGHT FOR EACH TONE, and the few tools both halves of part 3 share.   T is always the second of "The Guests"
     import tones as t                                   (the list itself is models/guests/word.py, which reads the tones out of shots.json: throats, petals and plates come from there and are handed on here)

   WHO SINGS          t.COLOURS (low to high)   t.RGB[colour] light, 0..1   t.KIND[colour] which frog   t.SIZE[colour] how large it is   t.tones(colour,a,b,word=False) rows (second, strength, colour)
   THROATS            t.sing(a,b,word,extra)  seven lists of seconds, in the order of choir().       t.notes(colour,a,b) the seconds of one frog, for frog(...,notes=)
   PETALS             t.petals(8) t.petals(10) for umbrella(...,lit=)      t.everybody() (petals,plates) of shot 17
   PLATES             t.answer(order) for salt(...,lit=)      t.plates(17)
   FEATHERS           bodies=t.feathers(crane_bodies,T,a,b)   the tones of a..b run through her feathers as colour, from the breast to the tips of the wings
   ANYTHING ELSE      t.light(T,colour) 0..1, quick up and slow down: only for light      t.glow(T) (3,) all seven together, for a face or a sheet of water
                      t.kick(T,shot,'drum') 0..1 after a cue;  t.swell(T,seconds,up,down) for anything with a body: it is there ON the second and has no corner
   THE STORY          t.cues(3,'eyes')   t.at(3,'knock',1) a second   t.CUT[n] (from,to) of shot n      t.lens(n,T) the camera of a shot, t.LENS[n]=[...] another way than the story's (then it stands in CHANGES.md)
   RINGS              t.ring(T,t0,x,z,colour,...)  rows for rings on the water;   t.word_rings(T,where,...) one for every tone;   q=t.waves(q,rows)  rings that are water: they bend the mirror and only their crest shines   (t.on_water(q,rows): flat light, as the guests use it)
   IN THE MIRROR ONLY t.points(T,rows) seven coloured points that are nowhere in the sky;  t.POINTS where they are (shots 1 and 18: the same places);   t.thread(T,...) a thread of amber light deep under the water
   HER VOICE          q=t.voice(q,T,7.2,8.1)      the whole mirror bends once, from the horizon to us, like cloth.  the LAST thing round a moment (after contact())
   MODELS             t.model('guests')  t.model('crane')  t.model('water','wet')      each opened under a name of its own;    t.lake(T,name,(x,z,side,dots,speed),poke,from_second)   moving water by hand
   LANTERNS           t.lamps(T,rows,...) rows x y z size;  t.ROSE the paper of the little one, t.rosy(T,p,size,fire)"""
import sys,os,json,math,importlib.util,ctypes as ct
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.join(HERE,'..');ENG=os.environ.get('NIGHTSHOW_ENGINE',os.path.join(ROOT,'nightshow','engine'))
if ENG not in sys.path:sys.path.insert(0,ENG)
import numpy as np,cv2
from kit import *
from scipy.interpolate import PchipInterpolator
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.join(HERE,'..');F32=np.float32                       # again: kit has names like these too
def model(name,file='model'):
    """opens models/<name>/<file>.py under a name of its own: the folders have files of the same names (model.py, contact.py, look.py)"""
    k=f'p3_{name}_{file}'
    if k not in sys.modules:
        d=os.path.realpath(os.path.join(ROOT,'models',name));own={x[:-3] for x in os.listdir(d) if x.endswith('.py')};had={n:sys.modules.pop(n) for n in own if n in sys.modules};sp=importlib.util.spec_from_file_location(k,os.path.join(d,file+'.py'));m=importlib.util.module_from_spec(sp);sys.modules[k]=m;sys.path.insert(0,d)
        try:sp.loader.exec_module(m)
        except BaseException:sys.modules.pop(k,None);raise
        finally:sys.path.remove(d);[sys.modules.pop(n,None) for n in own];sys.modules.update(had)
        if (name,file)==('guests','model'):on_the_note(m)
    return sys.modules[k]
def on_the_note(m):
    """the frogs of models/guests begin to shine a tenth of a second before they sing.  here the breath comes before the note, as it should, but the light comes with it: one picture up"""
    d=m.frog.__globals__;old=d['swell_'];d['swell_']=lambda T,notes,a=.46,d=.50:old(T,notes,.036 if a==.10 else a,d)
W_=model('guests','word');SHOTS=W_.SHOTS;COLOURS,RGB,KIND,CHOIR,TONES,WORD=W_.COLOURS,W_.RGB,W_.KIND,W_.CHOIR,W_.TONES,W_.WORD
tones,cues,at,sing,petals,plates,answer,everybody,light=W_.tones,W_.cues,W_.at,W_.sing,W_.petals,W_.plates,W_.answer,W_.everybody,W_.light
SIZE=dict(red=.70,orange=.52,violet=.46,green=.36,teal=.36,rose=.31,blue=.24);SONG=Song(HERE+'/song.json');END=float(SHOTS[-1]['to']);CUT={i+1:(float(s['from']),float(s['to'])) for i,s in enumerate(SHOTS)}
soft5=lambda a,b,x:(lambda t:t*t*t*(t*(t*6-15)+10))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))      # sets off softly and arrives softly
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def path(*k):
    """a calm way through (second, ...)"""
    k=np.array(k,float);f=PchipInterpolator(k[:,0],k[:,1:]);return lambda T:f(np.clip(T,k[0,0],k[-1,0]))
def notes(colour,a=0.,b=1e9,word=False):return [r[0] for r in tones(colour,a,b,word)]
def swell(T,ts,up=.20,down=.5):
    """0..1 for anything with a body: it grows before each second, is there on it and lets go softly"""
    o=0.
    for t in np.atleast_1d(ts):u=T-t;o+=float(soft5(-up,0,u)) if u<0 else math.exp(-u/down)*(1+u/down)
    return min(o,1.) if o<=1 else 1.
def kick(T,ts,d=.25,up=.033):
    """0..1 for light: there within one picture, gone in d seconds.   ts: seconds, or (shot, id)"""
    if isinstance(ts,tuple) and isinstance(ts[1],str):ts=[c['t'] for c in cues(*ts)]
    v=0.
    for t in np.atleast_1d(ts):u=T-t;v=max(v,(math.exp(-u/d) if u>=0 else max(0.,1+u/up)))
    return v
def glow(T,hold=.55):return sum((np.array(RGB[c])*light(T,c,hold) for c in COLOURS),np.zeros(3))
# ------------------------------------------------ the camera of the story
LENS={};_LC={}
def lens(n,T,hand=None,roll=0.):
    """the camera of shot n.  roll in degrees"""
    if n not in _LC:c=SHOTS[n-1]['camera'];K=LENS.get(n) or c['keys'];_LC[n]=(path(*[(k[0],*k[1],*k[2],k[3]) for k in K]),c.get('hand',.3))
    f,h=_LC[n];v=f(T);h=(h if not isinstance(h,str) else .4) if hand is None else hand;return cam_(v[:3],v[3:6],float(v[6]),T,h,math.radians(roll))
# ------------------------------------------------ rings that lie on the water
def on_water(q,rows,strength=1.):return model('guests').on_water(q,rows,strength) if len(rows) else q
def waves(q,rows,bend=1.,light=1.):
    """rings as water: each bends what is mirrored, and only its crest carries the light of its tone, uneven like silk.   rows as ring() gives them (x z radius width r g b _).   far away a ring never gets thinner than the picture can hold"""
    R=np.array([r for r in rows if r[2]>.02],F32).reshape(-1,8)
    if not len(R):return q
    q=dict(q);old=q.get('afterU')
    def f(U,c):
        if old:old(U,c)
        H_,W_i=U.shape[:2];st=max(1,round(H_/540));h=np.arange(st/2,H_,st,dtype=F32);w=np.arange(st/2,W_i,st,dtype=F32);px=((w-c.cx)/c.f)[None];py=((c.cy-h)/c.f)[:,None];dy=c.fy+px*c.ry+py*c.uy;m=dy.min(1)<-2e-4
        if not m.any():return
        i0=int(np.argmax(m));h=h[i0:];py=py[i0:];dy=dy[i0:];hh=float(c.py);t=np.where(dy<-2e-4,hh/np.maximum(-dy,2e-4),0.);wx=c.px+(c.fx+px*c.rx+py*c.ux)*t;wz=c.pz+(c.fz+px*c.rz+py*c.uz)*t;vx,vz=wx-c.px,wz-c.pz;gd=np.sqrt(vx*vx+vz*vz)+1e-3;vx,vz=vx/gd,vz/gd;D_=np.sqrt(gd*gd+hh*hh);pa=st*D_*D_/(hh*c.f);pb=st*D_/c.f;ok=t>0
        sx=np.zeros(t.shape,F32);sy=np.zeros(t.shape,F32);L=np.zeros((*t.shape,3),F32);gr=np.clip(hh/D_,.02,1)
        for x,z,r,wd,a_,b_,c_,_ in R:
            rx,rz=wx-x,wz-z;d=np.sqrt(rx*rx+rz*rz)+1e-4;rx,rz=rx/d,rz/d;al=rx*vx+rz*vz;pr=rx*vz-rz*vx;fw=np.sqrt(wd*wd+.36*(al*al*pa*pa+pb*pb));k=(d-r)/fw
            near=np.abs(k)<4.5
            if not (near&ok).any():continue
            e=np.exp(-k*k)*near;less=wd/fw;lum=max(a_,b_,c_);s_=k*e*less*min(.055+.10*lum,.15);sy+=s_*al;sx+=s_*pr
            an=np.arctan2(rz,rx);si=.62+.24*np.sin(an*5+r*.9)+.14*np.sin(an*13-r*1.7);g_=(e*(.50+.50*al*al)+.30*np.exp(-((k+1.9)/1.7)**2)*near)*less**.75*si*light;L+=g_[...,None]*np.array([a_,b_,c_],F32)
        big=lambda A:cv2.resize(A.astype(F32),(W_i,H_-i0*st),interpolation=cv2.INTER_LINEAR);X=np.arange(W_i,dtype=F32)[None]+big(sx*ok*(.25+gr))*2*c.f*bend;Y=np.arange(H_-i0*st,dtype=F32)[:,None]+big(sy*ok)*2*c.f*bend;lo=U[i0*st:].copy();U[i0*st:]=cv2.remap(lo,X.astype(F32),np.abs(Y).astype(F32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)+big(L*ok[...,None])
    q['afterU']=f;return q
def ring(T,t0,x,z,c=(.62,.60,.86),k=1.,speed=1.5,width=.035,life=3.4,r0=.12,fade=1.05,grow=1.2,crests=1):
    """a ring that sets out at t0: rows for on_water().  c a colour's name or r g b.  crests: thinner rings behind the first"""
    u=T-t0
    if not 0<u<life:return []
    c=np.array(RGB[c] if isinstance(c,str) else c,float);o=[]
    for j in range(crests):
        r=r0+speed*u-j*width*5.2*(1+.35*u)
        if r<=.02:continue
        o.append([x,z,r,width*(1+grow*u)*(1-.22*j),*(c*k*(1.,.42,.2,.11,.06)[j]*min(1.,u/.06)*math.exp(-u/fade)*(1-u/life)),0.])
    return o
def word_rings(T,where,k=.55,a=0.,b=1e9,word=False,extra=(),**kw):
    """one ring for every tone, from the one who sang it.  where={colour:(x,z)}"""
    o=[];life=kw.get('life',3.4)
    for t0,s,c in list(tones(None,max(a,T-life),min(b,T),word))+list(extra):
        if c in where:o+=ring(T,t0,*where[c],c,k*min(s,1.4),**kw)
    return o
# ------------------------------------------------ only in the mirror
POINTS=dict(orange=(-3.6,-15.),red=(3.1,-10.5),green=(-6.4,-19.),blue=(7.2,-17.),violet=(1.4,-21.),teal=(-1.7,-9.),rose=(11.,-24.))      # x z of the seven, 9 to 24 m out: the same in the first shot and in the last
def points(T,rows,eye=(0,2.6,0)):
    """small coloured lights that are there only in the water: rows for partsU.   rows: colour (name or r g b), x, z, light, and if wanted how deep it lies (.04)"""
    e=np.asarray(eye,float);o=[]
    for r in rows:
        c,x,z,l=r[:4];y=-(r[4] if len(r)>4 else .04)
        if l<=.002:continue
        c=np.array(RGB[c] if isinstance(c,str) else c,float);p=V(x,y,z);d=float(np.linalg.norm(p-e));hot=c*.62+.38*c.max()
        for rad,li,col in((.0016,2.6,hot),(.0052,.26,c),(.0170,.030,c)):o.append([*p,p[0],p[1]-1e-3,p[2],max(rad*d,.004 if rad<.002 else .0),*(col*li*l),0.])
    return np.array(o,float).reshape(-1,11)
_TH=None
def thread(T,k,at_=(0,-14),wide=26.,deep=3.4,yaw=0.,col=(1.,.52,.15),seed=3,run=None):
    """a thin branching line of amber light far below: the edge between two plates, but nobody knows that yet.   k 0..1 its light; run 0..1 how far it has run (None: all of it).   rows for partsU"""
    global _TH
    if k<=.002:return np.zeros((0,11))
    if _TH is None or _TH[0]!=seed:
        g=np.random.default_rng(seed);L=[]
        def line(p,a,n,h,lv):
            q=[p];w=0.
            for i in range(n):w=.86*w+g.normal(0,.085)-(.05*a if lv==0 else 0);a+=w;p=p+np.array([math.cos(a),math.sin(a)])*h;q.append(p)
            q=np.array(q);L.append((q,lv,g.uniform(0,9)))
            if lv<2:
                for i,sg in zip(np.sort(g.choice(np.arange(int(n*.15),int(n*.8)),3 if lv==0 else 1,replace=False)),(1,-1,1)):line(q[i],a*.2+sg*(.55+.2*g.random()),int(n*.40),h,lv+1)
        line(np.array([-.5,.06]),-.10,74,.0140,0);_TH=(seed,L)
    c,s=math.cos(yaw),math.sin(yaw);o=[]
    for q,lv,ph in _TH[1]:                                                                          # soft dots, closer together than they are wide: no beads, no corners
        for w,b,st in((.0046,.030,.55),(.0125,.0095,.7),(.034,.0028,.8),(.085,.0008,.8)):
            L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]*wide;far0=float(np.linalg.norm([at_[0],2+deep,at_[1]-2]));h=max(w*far0*st,.012);x=np.arange(0,L[-1],h);fr=x/L[-1];z=np.interp(x,L,q[:,1])*wide*.8;x=np.interp(x,L,q[:,0])*wide;p=np.stack([at_[0]+x*c-z*s,np.full(len(x),-deep-.5*lv),at_[1]+x*s+z*c],1);u=x/wide+.5;r=1. if run is None else ss(u+.0,u+.14,run*1.16);l=k*(1.,.60,.34)[lv]*(.62+.38*np.sin(u*17+T*1.1+ph))*ss(0,.22,fr)*ss(1.,.62,fr)*r
            o.append(np.concatenate([p,p-[0,1e-3,0],np.full((len(p),1),w*far0),np.array(col)[None]*(l*b)[:,None],np.zeros((len(p),1))],1))
    return np.concatenate(o)
# ------------------------------------------------ her voice
def voice(q,T,t0,t1,k=1.,near=1.6,far=120.):
    """a long low tone: one fold runs through the whole mirror, from the horizon to us.   it is made of what the water shows, so everything that is mirrored bends with it.   k: how deep"""
    if not t0-.05<T<t1+.9:return q
    p_=float(np.clip((T-t0)/(t1-t0),0,1.6));env=float(ss(t0-.05,t0+.22,T)*ss(t1+.85,t1+.1,T));ln0=math.log(far)+(math.log(near)-math.log(far))*(p_**.85);q=dict(q);old=q.get('afterU')
    def f(U,c):
        if old:old(U,c)
        H_,W_i=U.shape[:2];py=(c.cy-np.arange(H_,dtype=F32)-.5)/c.f;px=(np.arange(W_i,dtype=F32)+.5-c.cx)/c.f;px,py=px[None],py[:,None];dy=c.fy+px*c.ry+py*c.uy;l=np.sqrt(1+px*px+py*py);t=np.where(dy<-1e-4,c.py/np.maximum(-dy,1e-4),1e5);wx=c.px+(c.fx+px*c.rx+py*c.ux)*t;wz=c.pz+(c.fz+px*c.rz+py*c.uz)*t;d=np.sqrt((wx-c.px)**2+(wz-c.pz)**2)+1e-3
        x=wx/np.maximum(d,1e-3);u=(np.log(d)-ln0+.10*np.sin(x*2.1+.6)+.05*np.sin(x*5.3+T*.5))/.62      # the same width everywhere for the eye, a little uneven like a hem
        s=(u*np.exp(-u*u)*2.33)+.35*np.exp(-((u-1.9)/.7)**2)*np.sin(u*3.)                              # how the water leans: down one side of the fold, up the other
        a=k*env*.034*s*np.clip(-dy/l/.03,0,1);sh=2*a*c.f*(1+py*py);yy=np.arange(H_,dtype=F32)[:,None]+sh.astype(F32);xx=np.arange(W_i,dtype=F32)[None]+(a*.55*c.f*np.sin(x*3.1+u)).astype(F32);hor=c.cy+c.f*np.tan(math.asin(max(-1.,min(1.,c.fy))))+1.5
        yy=np.where(dy<0,np.maximum(yy,np.minimum(hor,np.arange(H_,dtype=F32)[:,None])),np.arange(H_,dtype=F32)[:,None]);n=cv2.remap(U,np.broadcast_to(xx,U.shape[:2]).astype(F32),np.broadcast_to(yy,U.shape[:2]).astype(F32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        cr=np.exp(-((u+.25)/.55)**2)*env*k*(dy<0);U[:]=n*(1+.34*cr-.16*np.exp(-((u-.75)/.5)**2)*env*k*(dy<0))[...,None].astype(F32)+(cr*.0016)[...,None].astype(F32)*np.array([.62,.60,1.],F32)
    q['afterU']=f;return q
# ------------------------------------------------ colour in feathers
def feathers(B,T,a,b,k=1.,word=True,run=.62):
    """the tones between a and b run through her feathers: each sets out at the breast in its own colour and is at the tail .6 s later, like light behind a white curtain.   B: what crane() gave"""
    R=[r for r in tones(None,a,b,word) if r[0]-.05<T<r[0]+2.4]
    if not R or k<=0:return B
    X=np.concatenate([q['V'][::37,:3] for q in B]);lo,hi=X.min(0),X.max(0);o=[]
    for q in B:
        Vv=q['V'].copy();M=np.asarray(q['M'],F32).reshape(-1,16);n=len(M);x=(hi[0]-Vv[:,0])/(hi[0]-lo[0]+1e-6);y=(Vv[:,1]-lo[1])/(hi[1]-lo[1]+1e-6);W=np.zeros((len(Vv),7),F32);alb=Vv[:,6:9].copy();white=ss(.10,.34,alb.max(1))*ss(.30,.40,y)*ss(.86,.78,y)
        for t0,s,c in R:
            u=T-t0;w=np.exp(-((x-.04-max(u,0)/run*.56+.035*np.sin(y*21+x*9))/.075)**2)*min(1.,max(u+.05,0)/.09)*math.exp(-max(u-.3,0)/.9);W[:,COLOURS.index(c)]+=(w*white*min(s,1.3)).astype(F32)
        l=W.sum(1);C=W@np.array([np.array(RGB[c])**.9 for c in COLOURS],F32)/np.maximum(l,1e-6)[:,None];a_=(1-np.exp(-1.7*k*l))[:,None];m=l>.02                    # the feather keeps its shadows: only its white becomes coloured, and a little light comes from inside
        Vv[:,6:9]=alb*(1-a_)+alb.max(1,keepdims=True)*(C*1.15+.05)*a_;j=W.argmax(1);Vv[m,9]+=n*(1+j[m]);Vv[m,13]=np.maximum(Vv[m,13],0)+(a_[m,0]*.040*k*(.35+.65*alb.max(1)[m]));M2=np.tile(M,(8,1))
        for i,c in enumerate(COLOURS):M2[n*(1+i):n*(2+i),8:11]=RGB[c]
        o.append(dict(q,V=np.ascontiguousarray(Vv),M=np.ascontiguousarray(M2)))
    return o
# ------------------------------------------------ lanterns
ROSE=(1.,.80,1.55)
def lamps(T,rows,size=1.,fire=1.,seed=0,tint=(1,1,1),yaw=None,**k):
    """lanterns: rows x y z [size [fire]]"""
    p_=np.array([list(r)[:3] for r in rows],float).reshape(-1,3);n=len(p_)
    if not n:return {}
    sz=np.array([r[3] if len(r)>3 else size for r in rows],float);fi=np.array([r[4] if len(r)>4 else fire for r in rows],float);K=np.arange(n)+seed;A,U,d=lanterns(p_,math.pi/2+.5*np.sin(K*2.3)+.05*T if yaw is None else yaw,sz,fi,T,K,tint=tint,**k);return dict(A=A,Ad=d,U=U,Ud=d)
def rosy(T,p,size=.5,fire=1.,yaw=1.35,tilt=None):
    """the little one of 12 August, with its black moon"""
    A=lantern_rows([p],yaw=yaw,size=size,fire=fire,flick=.6*math.sin(T*9+1)+.4*math.sin(T*14.3+2),seed=.81,tint=ROSE,tilt=tilt,up=(.010,.009,.026));return dict(A=A,Ad=np.array([223]),U=mirror(A),Ud=np.array([223]))
def field(n,box,T,seed=1,rise=.10,size=1.,fire=1.,near=(),clear=None,free=None):
    """many lanterns in a box ((x0,x1),(y0,y1),(z0,z1)), climbing slowly.   near: rows x y z [size [fire]] that are set by hand.   clear=(x0,x1,z): no lantern stands before z in this strip.   free=(eye,az0,az1,el0,el1): none in this piece of the sky, seen from eye, degrees"""
    r=np.random.default_rng(seed);p=np.stack([r.uniform(*b,n) for b in box],1);k=np.arange(n)
    if clear is not None:m=~((p[:,0]>clear[0])&(p[:,0]<clear[1])&(p[:,2]>clear[2]));p=p[m];k=k[m]
    if free is not None:d=p-np.asarray(free[0],float);a=np.degrees(np.arctan2(d[:,0],-d[:,2]));e=np.degrees(np.arctan2(d[:,1],np.hypot(d[:,0],d[:,2])));m=~((a>free[1])&(a<free[2])&(e>free[3])&(e<free[4]));p=p[m];k=k[m]
    p=p+np.stack([.25*np.sin(T*.4+k),rise*(T-max(a_ for a_,_ in CUT.values() if a_<=T+.018))+.1*np.sin(T*.6+k*2),0*k],1);rows=[(*a,size,fire) for a in p]+[(a[0]+.04*math.sin(T*.5+i),a[1]+.05*math.sin(T*.6+i*2),a[2],*(list(a[3:]) or [size])) for i,a in enumerate(near)];return lamps(T,rows,seed=seed*7)
# ------------------------------------------------ water that moves, driven by hand
_WA={}
def lake(T,name,a,poke,t0):
    """as the water of an act, but called from inside a moment (so that two squares can be used one after the other)"""
    w=_WA.get(name)
    if w is None or w.T>T+.02:_WA.clear();w=_WA[name]=Water(*a[:4],a[4],t0,poke)
    return w.to(T)
