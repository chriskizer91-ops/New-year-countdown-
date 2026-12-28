"""MORE FOR THE KIT: the fixed picture all parts share, the way of a lantern through the surface of the water, the flame that crosses, and small weather.
     from runner import *;from more import *            examples/pieces.py shows every one of them, look/9 to look/14 are its pictures
   STILL                                                the one fixed picture, the first and the last of every part: nothing but water and stars
   settle(q,T,t0,t1[,things=(a,b)])                     any moment q comes softly to rest in STILL between t0 and t1: camera, lens, light and water.  what still stands in it sinks to nothing between a and b (as a rule t0, t1)
   rise_out(q,T,t0,t1[,things=(a,b)])                   the other way: STILL until t0, wholly q from t1.  things=(0,.2): what glows or rings while the camera still rests is there from the start
     use them for the whole act, never only for the seconds between: the clock of stars and grain counts down to the film's last picture in settle, and up from its first in rise_out, so that both are the same dot for dot.  the wheel of the stars is off
     a film with a base of its own:  settle(dict(film.base,**q),...).   people in after=, a truck and a near pool cannot fade: let them leave the picture before
   together(a,b,...)                                    lays moments into one: rows, bodies and lamps are added up, for everything else the last one counts
   UP=surface(way,size,day=...,...)                     once; then UP(T,eye) is a moment and UP.poke moves the water.  up and down.  1 to 2 s a picture in 1080p, 3 to 7 in 4K; its water wants dots of 8 mm:  @act(a,b,((x-4,z-3,8,1024,.62),UP.poke))
   X=crossing(way,touch,size,day=...)                   the same for the lantern that burns only in its reflection
   snow fireflies steam wick                            rows for parts=      shooting: rows for shoot=      threads(...): see there      lamps_of(A): the light of lanterns, for snow and breath
   T is always the film's own second; every piece is a plain function of T, so any picture can be drawn alone"""
from kit import *
from scipy.interpolate import PchipInterpolator
H=int(os.environ.get('SIZE','1920x1080').split('x')[1])
soft_=lambda x:(lambda t:t*t*t*(t*(t*6-15)+10))(np.clip(x,0,1))                                       # sets off softly and arrives softly
num=lambda v:isinstance(v,(int,float,np.integer,np.floating)) and not isinstance(v,bool)
# ------------------------------------------------ the fixed picture
STILL=dict(BASE,cam=((0,2.6,0),(0,4,-60),48),wheel=0.,gstar=.8,gsky=.5,expo=6.2,amp=.0008,focus=60.,K=0.,rough=0.,caus=.03,fade=1.,famb=(.0035,.0030,.0085))
ROWS=('A','Ad','U','Ud','parts','partsU','lights','whales','bodies','beads','aurora','puffs','shoot')
THINGS=ROWS+('truck','near','G','patch','after','afterU','behind','envat')
unit=lambda v:v/np.linalg.norm(v)
def _less(q,k):
    """k of everything that stands in the moment is left: lights sink, papers shrink, smoke thins, waves lie down"""
    if k>=1:return q
    if k<=0:return dict({n:v for n,v in q.items() if n not in THINGS},calm=1.)
    q=dict(q,calm=1-(1-q.get('calm',0.))*k);r=lambda n,c,w=11:np.asarray(q[n],float).reshape(-1,w).copy()*np.where(np.isin(np.arange(w),c),k,1.)
    for n in('A','U'):
        if q.get(n) is not None and len(q[n]):a=np.array(q[n],np.float32);a[:,12]*=.35+.65*k;a[:,13]*=k;a[:,29]*=float(ss(0,.35,k));q[n]=a
    for n in('parts','partsU'):
        if q.get(n) is not None and len(q[n]):a=r(n,(7,8,9));b=a[:,10]<-5;a[b,6]*=k;a[~b,10]*=k;q[n]=a
    for n,c,w in(('lights',(3,4,5),6),('beads',(10,),11),('puffs',(9,),12),('shoot',(3,4,5),7)):
        if q.get(n) is not None and len(q[n]):q[n]=r(n,c,w)
    if q.get('aurora') is not None:q['aurora']=[np.asarray(a)*[1,1,1,1,k,1] for a in q['aurora']]
    for n in('whales','bodies'):
        if q.get(n) is not None:q[n]=[dict(b,fade=b.get('fade',1.)*k) for b in q[n]]
    if q.get('truck'):q['truck']=dict(q['truck'],lamps=q['truck'].get('lamps',1.)*k)
    return q
def _still(q,e,k):
    """the moment q, e of the way to STILL"""
    q=_less({n:v for n,v in q.items() if n not in('wheel','trail')},k)
    if e>=1:return dict(STILL,**{n:q[n] for n in THINGS+('calm',) if n in q})
    o=dict(q);far=lambda f:1/max(f,1e-3)
    for n in set(STILL)|{n for n,v in q.items() if num(v)}:
        a,b=q.get(n,STILL.get(n)),STILL.get(n,q.get(n))
        if n=='cam':
            E0,A0,E1,A1=[np.asarray(v,float) for v in(a[0],a[1],b[0],b[1])];d=unit(unit(A0-E0)*(1-e)+unit(A1-E1)*e);w=E0*(1-e)+E1*e;o[n]=(w,w+d*math.exp(mix(math.log(np.linalg.norm(A0-E0)),math.log(np.linalg.norm(A1-E1)),e)),mix(a[2],b[2],e),mix(a[3] if len(a)>3 else 0.,0.,e))
        elif n=='focus':o[n]=1/mix(far(a),far(b),e)
        elif num(a) and num(b):o[n]=mix(a,b,e) if n not in('calm','tss','wss','bss') else a
        elif n=='famb':o[n]=tuple(mix(np.asarray(a,float),np.asarray(b,float),e))
    return o
def settle(q,T,t0,t1,things=None):
    """the moment q comes to rest in STILL"""
    a,b=things or (t0,t1);return dict(_still(q,float(soft_((T-t0)/(t1-t0))),1-float(soft_((T-a)/(b-a)))),clock='end')
def rise_out(q,T,t0,t1,things=None):
    """STILL lets go, and the moment q begins"""
    a,b=things or (t0,t1);return _still(q,1-float(soft_((T-1e-4-t0)/(t1-t0))),float(soft_((T-1e-4-a)/(b-a))))
def together(*L):
    o={}
    for q in L:
        for n,v in q.items():
            if v is None or n in ROWS and not len(v):continue
            o[n]=v if n not in ROWS or n not in o else list(o[n])+list(v) if isinstance(v,list) and isinstance(o[n],list) and n in('whales','bodies','aurora') else np.concatenate([np.asarray(o[n]),np.asarray(v)])
    return o
# ------------------------------------------------ through the surface of the water
def _prof(y):
    """half the width of the paper lantern at height y (0 rim, 1 crown), as the painter draws it"""
    y=np.clip(np.asarray(y,float),0,1);t=np.clip((y-.6)/.4,0,1);return (.265+.095*np.sin(np.pi/2*np.minimum(y/.6,1)))*np.sqrt(np.maximum(1-t**3*np.sqrt(t+1e-6),0))
_y=1-np.linspace(0,1,1400)**2;_r=_prof(_y);_r[0]=0;_a=np.concatenate([[0],np.cumsum(np.hypot(np.diff(_r),np.diff(_y)))])                        # the line from the crown down to the rim, and how long it is
_CA=np.linspace(0,_a[-1],240);_CR,_CY=np.interp(_CA,_a,_r),np.interp(_CA,_a,_y);_n=np.stack([-np.gradient(_CY,_CA),np.gradient(_CR,_CA)],1);_CN=_n/np.linalg.norm(_n,axis=1)[:,None]
_SG=None
def _dist(r,y):
    """how far a place (r from the middle, y over the rim) is from the paper; negative inside.  read from a table"""
    global _SG
    if _SG is None:
        from scipy.spatial import cKDTree
        R_,Y_=np.meshgrid(np.linspace(0,1.2,241),np.linspace(-.7,1.5,441));d=cKDTree(np.stack([_CR,_CY],1)).query(np.stack([R_.ravel(),Y_.ravel()],1))[0].reshape(R_.shape);d=np.where((Y_>0)&(Y_<1)&(R_<_prof(Y_)),-d,d);u=(Y_<=0)&(R_<_CR[-1]);d[u]=np.abs(Y_[u]);_SG=d.astype(np.float32)
    from scipy.ndimage import map_coordinates
    return map_coordinates(_SG,[(np.asarray(y)+.7)*200,np.asarray(r)*200],order=1,mode='nearest')
class surface:
    """a lantern that comes up through the water, or goes down through it.
       UP=surface(way,size=1.1,day=0,span=(5,14),tear=8.52,land=(9.19,9.36,9.85))      once.  way(T) gives the middle of its rim, x y z, smooth; span: the seconds in which it meets the water
       q=together(dict(cam=...),UP(T,eye))      @act(a,b,((x-4,z-5,8,1024,.62),UP.poke))
       fire, tint, yaw, moonk, tilt: numbers or functions of T.   tear: the skin of water opens (else .16 s after the crown).   land: seconds on which one large drop falls into the water
       skin=False: no skin of water on the paper; for lanterns further away than about 8 m.   the times it found by itself: UP.crown, UP.half, UP.free (upwards), UP.dip, UP.gone (downwards)"""
    def __init__(s,way,size=1.,day=0,span=(0,60),tear=None,land=(),fire=1.,tint=(1,1,1),yaw=1.35,moonk=1.,tilt=None,seed=3,skin=True,strong=1.):
        s.way,s.size,s.day,s.skin,s.strong,s.seed=way,size,day,skin,strong,seed;s.k=dict(fire=fire,tint=tint,yaw=yaw,moonk=moonk,tilt=tilt);t=np.arange(span[0],span[1],1/240.);y=np.array([way(x)[1] for x in t]);s.t,s.y=t,y
        def cross(h,up):i=np.nonzero((y[:-1]<h)&(y[1:]>=h) if up else (y[:-1]>h)&(y[1:]<=h))[0];return float(t[i[0]]+(h-y[i[0]])/(y[i[0]+1]-y[i[0]])/240) if len(i) else None
        s.crown,s.half,s.free=[cross(h*size,1) for h in(-1,-.5,0)];s.dip,s.gone=[cross(h*size,0) for h in(0,-1)];s.tear=(tear or s.crown+.16) if s.crown else None
        g=np.random.default_rng(seed)
        if s.crown:h=np.linspace(-1,0,60);s.out=(h*size,np.array([cross(v*size,1) or 1e9 for v in h-1e-6]))       # when did the paper at each height come out
        n=30;s.riv=dict(a=np.arange(n)*TAU/n+g.uniform(-.09,.09,n),w=g.uniform(.0045,.0085,n),d=g.uniform(.0030,.0050,n),v=g.uniform(.10,.34,n)*size,wait=g.random(n)**2*1.4,long=g.uniform(.18,.55,n),p=g.uniform(0,TAU,(3,n)))
        m=170;s.dot=dict(a=g.uniform(0,TAU,m),s=_CA[-1]*np.sqrt(g.random(m)),r=.0040+.0065*g.random(m)**2,life=1.5+5*g.random(m)**1.5)
        s.fall=s._drops(g,land)
    def val(s,n,T):v=s.k[n];return v(T) if callable(v) else v
    def rim(s,T):return np.asarray(s.way(T),float)
    # ---- drops that let go of the paper
    def _drops(s,g,land):
        o=[];S=s.size
        if not s.crown:return np.zeros((0,9))
        def let(t0,a,m,r,up=0.,out=0.):p=s.rim(t0);h=p[1]+m*S;q=(_prof(m)+.004)*S;o.append([t0,p[0]+math.cos(a)*q,h,p[2]+math.sin(a)*q,r,t0+(up+math.sqrt(max(up*up+2*9.8*h,0)))/9.8,a,up,out]) if h>.02 else None
        for t in land:                                                                              # one large drop that lands exactly on t: from the belly while the rim is still in the water, else from the rim
            t0=t
            for _ in range(12):m=.50 if s.free is None or t0<s.free else .02;t0=t-math.sqrt(max(2*(s.rim(t0)[1]+m*S)/9.8,1e-4))
            let(t0,s.front+g.uniform(-.75,.75),m,.0115)
        a1=s.free or s.t[-1]
        for i in range(22):let(s.tear+.05*g.random(),i*2.4,.985+.01*g.random(),g.uniform(.0018,.0052),g.uniform(.5,1.7)*math.sqrt(S),g.uniform(.15,.75)*math.sqrt(S))
        for t0 in s.tear+.25+(a1-s.tear)*np.sort(g.random(26)**1.4):let(t0,g.uniform(0,TAU),g.uniform(.40,.55),g.uniform(.0022,.0055))
        if s.free:
            for t0 in s.free+.10+3.4*np.sort(g.random(44)**2.0):let(t0,g.uniform(0,TAU),.004,g.uniform(.0025,.0065))
        return np.array(o).reshape(-1,9)
    front=math.pi/2                                                                                # where on the paper the viewer stands: angle from x towards z
    def _where(s,T):
        u=T-s.fall[:,0];k=(u>0)&(T<s.fall[:,5]);f=s.fall[k];u=u[k];return np.stack([f[:,1]+np.cos(f[:,6])*f[:,8]*u,f[:,2]+f[:,7]*u-4.9*u*u,f[:,3]+np.sin(f[:,6])*f[:,8]*u],1),f[:,4]*np.minimum(1,.35+u*9),f[:,7]-9.8*u
    # ---- water and paper melt into each other: k is how round
    def _round(s,T):
        k=.009*s.size
        if s.crown:k=mix(.040*s.size,k,float(soft_((T-s.tear+.05)/.55)))
        return k
    def _line(s,T,na=300,nw=70,nf=16):
        """the outline of water on paper, from the crown down and out over the lake: base r y, outer r y, how thick, how far down the paper (or nan)"""
        S,Y,k=s.size,s.rim(T)[1],s._round(T);end=np.interp(np.clip(-Y/S,0,1),_CY[::-1],_CA[::-1]) if -Y/S<1 else 0.;a=np.linspace(0,1,na)**.85*end;b=np.stack([np.interp(a,_CA,_CR),np.interp(a,_CA,_CY)],1)*S+[0,Y];n=np.stack([np.interp(a,_CA,_CN[:,0]),np.interp(a,_CA,_CN[:,1])],1)
        if end<=0:b[:]=0,0;n[:]=0,1
        else:n[:,1]+=(np.maximum(-n[:,1],0)+.06)*np.exp(-np.maximum(b[:,1],0)/(2.5*k));n/=np.linalg.norm(n,axis=1)[:,None]      # where the paper leans over the water, look a little upwards
        c=b[-1].copy();gap=max(c[1],0) if Y>0 else 0.;t0=math.atan2(n[-1,1],n[-1,0]);f1=np.linspace(t0,0. if gap>0 else t0,nf)[1:];neck=np.linspace(0,1,nf)[1:];f2=np.linspace(0. if gap>0 else t0,math.pi/2,nf)[1:]
        B=np.concatenate([b,np.tile(c,(nf-1,1)),np.stack([np.full(nf-1,c[0]),c[1]*(1-neck) if gap>0 else np.full(nf-1,c[1])],1),np.tile([c[0],min(c[1],0.) if gap<=0 else 0.],(nf-1,1)),np.stack([c[0]+np.linspace(0,1,nw)[1:]**1.5*(.10*S+6*k),np.zeros(nw-1)],1)])
        D=np.concatenate([n,np.stack([np.cos(f1),np.sin(f1)],1),np.tile([1. if gap>0 else math.cos(t0),0. if gap>0 else math.sin(t0)],(nf-1,1)),np.stack([np.cos(f2),np.sin(f2)],1),np.tile([0,1.],(nw-1,1))]);t=np.zeros(len(B))
        for _ in range(26):q=B+D*t[:,None];d=_dist(q[:,0]/S,(q[:,1]-Y)/S)*S;h=-k*np.logaddexp(-d/k,-q[:,1]/k);t=np.clip(t-h*.92,0,1.6*k)
        a=np.concatenate([a,np.full(len(B)-na,np.nan)]);q=B+D*t[:,None];j=np.r_[True,np.linalg.norm(np.diff(q,axis=0),axis=1)>2e-6] if end>0 else ~(np.arange(len(B))<na);j[0]=True;return B[j],D[j],t[j],a[j],k      # no two rows in the same place
    def _film(s,T,a,th):
        """how thick water lies on the paper: a how far down from the crown (lantern sizes), th angle.  first a whole skin, then it opens at the crown and runs off in fingers, then threads and single drops"""
        S=s.size;h=np.interp(a,_CA,_CY)*S;age=T-np.interp(-h,s.out[0],s.out[1]);u=T-s.tear;A,TH=a[:,None]*S,th[None];age=age[:,None]
        mid=ss(.004,.075,A);fing=mid*(.55*np.sin(TH*7+s.seed)+.35*np.sin(TH*13+2*s.seed)+.25*np.sin(TH*29+s.seed*3));edge=1.55*S*max(u,0)**1.25*(1+.30*fing);x=A-edge if u>0 else A+1.
        skin=.0065*np.exp(-np.maximum(age,0)/.55)*ss(-.055*S,.012*S,x)*(1+.55*np.exp(-(x/(.035*S))**2)*min(max(u,0)/.1,1))*(1+mid*(.22*np.sin(TH*5+A*9+T*2.2)+.16*np.sin(TH*11-A*17+T*3.1)));o=skin;R=s.riv;thr=np.zeros_like(skin)
        if u>0:
            for i in range(len(R['a'])):
                e=(TH-R['a'][i]-.055*np.sin(A*8/S+R['p'][0,i])-.028*np.sin(A*21/S+R['p'][1,i])+np.pi)%TAU-np.pi;r=np.interp(a,_CA,_CR)[:,None]*S+.01;w=u-R['wait'][i];tail=.10*S+(R['v'][i]*(w+.6*(np.exp(-max(w,0)/.6)-1)) if w>0 else 0.);far=np.abs(e*r)<.05
                if not far.any():continue
                fade=ss(-.03,.09,A-tail)*ss(.02,.35,age)*math.exp(-u/(2.2+3*R['long'][i]))*ss(edge+.01,edge-.09*S,A);bead=1+.30*np.sin(TAU*(A-.20*T)/(.16+.12*R['long'][i])+R['p'][2,i])+1.0*np.exp(-((A-tail-.03)/.012)**2);thr=np.maximum(thr,np.where(far,R['d'][i]*bead*np.exp(-(e*r/(R['w'][i]*(1+.25*bead)))**2),0)*fade)
            D=s.dot;k=T>s.tear
            for i in range(len(D['a'])):
                da=(A[:,0]-D['s'][i]*S);j=np.nonzero(np.abs(da)<.03)[0]
                if not len(j):continue
                j0,j1=j[0],j[-1]+1;r=np.interp(D['s'][i],_CA,_CR)*S;e=((th-D['a'][i]+np.pi)%TAU-np.pi)*r;m=np.nonzero(np.abs(e)<.03)[0]
                if not len(m):continue
                g=float(ss(.25,.6,age[(j0+j1)//2,0])*ss(D['life'][i],D['life'][i]*.5,age[(j0+j1)//2,0]))
                if g<=0:continue
                c=.0042*np.sqrt(np.maximum(1-(da[j0:j1,None]**2*.8+e[None,m]**2)/D['r'][i]**2,0))*g;thr[np.ix_(range(j0,j1),m)]=np.maximum(thr[np.ix_(range(j0,j1),m)],c)
        return np.maximum(skin,thr),np.maximum(thr,.50*skin*ss(0,.10*S,h[:,None]+s.rim(T)[1]))
    def _mesh(s,T,eye,nt=300):
        """the skin of water as one clear body, the half that the viewer sees"""
        p=s.rim(T);S=s.size;B,D,t,a,k=s._line(T);mid=math.atan2(eye[2]-p[2],eye[0]-p[0]);th=mid+np.linspace(-1.72,1.72,nt);n=len(B);on=~np.isnan(a);F=np.zeros((n,nt));G_=F.copy()
        if s.crown and on.any() and p[1]>-S:F[on],G_[on]=s._film(T,a[on],th)
        up=B[:,1]+D[:,1]*t;q=t[:,None]+F;ao=ss(.0006,.0022,q);ao[~on]*=ss(.0007,.005,up[~on])[:,None];ao*=ss(1.47,1.20,np.abs(th-mid))[None]
        r=B[:,:1]+D[:,:1]*q;y=B[:,1:]+D[:,1:]*q;c,s_=np.cos(th)[None],np.sin(th)[None];X=np.stack([p[0]+r*c,np.broadcast_to(y,r.shape),p[2]+r*s_],2);da,dt=np.gradient(X,axis=0),np.gradient(X,axis=1);N=np.cross(dt,da);N*=np.sign((N*np.stack([D[:,:1]*c,np.broadcast_to(D[:,1:],r.shape),D[:,:1]*s_],2)).sum(2,keepdims=True)+1e-12);l=np.linalg.norm(N,axis=2,keepdims=True);N=np.where(l>1e-9,N/np.maximum(l,1e-9),np.stack([D[:,:1]*c,np.broadcast_to(D[:,1:],r.shape),D[:,:1]*s_],2))
        m_=ss(.0010,.0045,G_);sl=np.clip(np.gradient(F,axis=0)/np.maximum(np.linalg.norm(da,axis=2),1e-4)*-1.6,-.75,1.);glow_=1+np.maximum(m_[...,None]*(1+sl[...,None])*[.42,.80,.72],-.5)      # wet paper lets more light through, and every thread is dark above and bright below: the flame stands under it
        def sheet(X,N,ao,hue=(1,1,1)):
            h,w=X.shape[:2];V_=np.zeros((h*w,14),np.float32);V_[:,:3]=X.reshape(-1,3);V_[:,3:6]=N.reshape(-1,3);V_[:,6:9]=np.reshape(hue,(-1,3));V_[:,10]=ao.ravel();i=np.arange((h-1)*(w-1)).reshape(h-1,w-1);i=(np.arange(h-1)[:,None]*w+np.arange(w-1)[None]).ravel();q1=np.stack([i,i+w,i+1],1);q2=np.stack([i+1,i+w,i+w+1],1);I=np.concatenate([q1,q2]);a_,b_,c_=[V_[I[:,m],:3] for m in range(3)];sg=(np.cross(b_-a_,c_-a_)*V_[I[:,0],3:6]).sum(1);I[sg<0]=I[sg<0][:,[0,2,1]];return V_,I
        e=int(np.nonzero(up>.0004)[0].max(initial=8))+2;n=min(n,e);V1,I1=sheet(X[:n],N[:n],ao[:n],glow_[:n]);j=np.unique(np.r_[np.arange(0,n,5),n-1]);m=np.unique(np.r_[np.arange(0,nt,6),nt-1]);rb,yb=B[j,:1]-D[j,:1]*.004,B[j,1:]-D[j,1:]*.004;Xi=np.stack([p[0]+rb*c[:,m],np.broadcast_to(yb,(len(j),len(m))),p[2]+rb*s_[:,m]],2);Ni=-np.stack([D[j,:1]*c[:,m],np.broadcast_to(D[j,1:],(len(j),len(m))),D[j,:1]*s_[:,m]],2);V2,I2=sheet(Xi,Ni,np.zeros(Xi.shape[:2]))
        return bodies.clear(np.concatenate([V1,V2]),np.concatenate([I1,I2+len(V1)]),most=6,see=30)
    # ---- what stands in the moment
    def __call__(s,T,eye=(0,1,0)):
        p=s.rim(T);S=s.size;y=p[1];h=(y+S)/S;deep=max(-(y+S*.5),0);f=s.val('fire',T);tilt=s.val('tilt',T);kw=dict(size=S,flick=.6*math.sin(T*9+s.day*1.7)+.4*math.sin(T*14.3+s.day),seed=s.day*.618%1,yaw=s.val('yaw',T),tint=s.val('tint',T),tilt=tilt);mk=s.val('moonk',T);d=np.array([s.day%365]);o=dict(bokeh=9.)
        wet=math.exp(-max(T-(s.free or T)-.5,0)/2.6) if s.crown and T>s.crown else 0.;col=np.asarray(s.val('tint',T),float)*[1.,.5,.17]
        A=lantern_rows([p],fire=f,side=1.,wet=wet,moonk=mk,up=(.010,.009,.026),**kw);far=1/(1+.10*deep);U=[];Ud=[]
        if y<0:U.append(lantern_rows([p],fire=f*mix(far,.80,float(ss(0,.6,h))),side=-1.,moonk=mk*float(ss(.62,.38,h)),fade=float(1-.85*ss(.35,.95,h)),**kw));Ud.append(d)
        if h>0:M=mirror(A);M[:,LI['side']]=-1.;M[:,LI['fade']]=ss(.26,.80,h);U.append(M);Ud.append(d);o.update(A=A,Ad=d)
        o.update(U=np.concatenate(U),Ud=np.concatenate(Ud));L=.085*f*S*S;full=float(ss(-2.2,.55,h));o['lights']=[[p[0],abs(y)+.05,p[2],*(col*L*(full-(1. if h>0 else 0.)))]]
        dist=float(np.linalg.norm(np.asarray(eye)-p));w=float(ss(.85,.10,h))*f*far;r=min(.36*S*(1+.10*deep),.044*dist);n=16;k=np.arange(n)+.5;c=1-2*k/n;a=k*2.399963;b=np.stack([np.sqrt(1-c*c)*np.cos(a),.8*c,np.sqrt(1-c*c)*np.sin(a)],1)*.30*S*(1+.12*deep)+p+[0,.45*S,0];b[:,1]=np.minimum(b[:,1],-.012)
        if w>0:o['partsU']=np.concatenate([b,b,np.full((n,1),r),np.tile(col*[1.,.9,.9]*.040*w,(n,1)),np.zeros((n,1))],1)
        P_=[];Bd=[]
        if len(s.fall):
            q,rr,v=s._where(T)
            if len(q):q[:,1]=np.maximum(q[:,1],.004);Bd.append(np.concatenate([q,np.tile([0,1.,0],(len(q),1)),rr[:,None],1+np.clip(-v,0,2.5)[:,None]*.05,np.zeros((len(q),2)),np.ones((len(q),1))],1));P_.append(np.concatenate([q,q+[0,.004,0]-np.stack([0*v,v/90,0*v],1),rr[:,None]*.30,np.tile(col*[1.2,1.3,1.6]*.55*f,(len(q),1)),np.zeros((len(q),1))],1))
        near=s.skin and -1.25*S<y<(.10 if not s.crown else 1e9)*S and (not s.crown or T<(s.free or 1e9)+7)
        if near:o['bodies']=[dict(s._mesh(T,eye),mirror=float(ss(.26,.80,h)))];e=np.asarray(eye,float)-p;e[1]=0;o['envat']=p*[1,0,1]+e/np.linalg.norm(e)*1.05*S+[0,max(y+.5*S,.10),0]
        if Bd:o['beads']=np.concatenate(Bd)
        if P_:o['parts']=np.concatenate(P_)
        return o
    # ---- what the lake feels
    def poke(s,w,t,dt):
        p=s.rim(t);S=s.size;y=p[1];x0,z0,L,m=w.a;c=L/m;K=s.strong
        if -1.35*S<y<.02*S:
            vy=(y-s.rim(t-dt)[1])/dt;h=-y/S;r=float(_prof(h))*S if h<1 else 0.;R_=r+.34*S;i0,i1=max(int((p[0]-R_-x0)/c),1),min(int((p[0]+R_-x0)/c)+2,m-1);j0,j1=max(int((p[2]-R_-z0)/c),1),min(int((p[2]+R_-z0)/c)+2,m-1)
            if i1>i0 and j1>j0:
                X,Z=np.meshgrid(x0+(np.arange(i0,i1)+.5)*c-p[0],z0+(np.arange(j0,j1)+.5)*c-p[2]);d=np.hypot(X,Z);u=(d-r)/(.075*S);dome=float(ss(1.35,1.,h)*ss(.93,1.,h));H=w.h[j0:j1,i0:i1]
                if dome>0:u0=d/(.17*S);H+=(vy*dt*K*dome*.085*(1-u0*u0)*np.exp(-u0*u0)).astype(np.float32)     # it lifts the lake before it touches it
                if h<1:H+=(vy*dt*K*.016*float(ss(1.,.93,h))*(1-2*u*u)*np.exp(-u*u)).astype(np.float32)      # and pushes little waves away as it slides through
        if s.crown:
            if hit(s.tear,t,dt):w.drop(p[0],p[2],.16*S,-.010*K)
            if s.free and hit(s.free+.06,t,dt):
                for a in np.arange(28)/28*TAU:w.drop(p[0]+.27*S*math.cos(a),p[2]+.27*S*math.sin(a),.06*S,.0042*K)
        if s.gone and hit(s.gone+.05,t,dt):w.drop(p[0],p[2],.15*S,-.016*K)
        if s.dip and hit(s.dip,t,dt):
            for a in np.arange(28)/28*TAU:w.drop(p[0]+.27*S*math.cos(a),p[2]+.27*S*math.sin(a),.05*S,-.0022*K)
        for f in s.fall[hit(s.fall[:,5],t,dt)]:u=f[5]-f[0];w.drop(f[1]+math.cos(f[6])*f[8]*u,f[3]+math.sin(f[6])*f[8]*u,max(f[4]*2.6,.016),-min(f[4]*.55,.006))
# ------------------------------------------------ the flame that crosses
class crossing:
    """a dark lantern whose flame burns only in its reflection; when the two rims touch, the flame climbs out of the water into it
       X=crossing(way,touch=107.19,size=.5,day=223)          once.  way(T) the middle of its rim; it comes down and lies on the water at touch (.002 m), then may drift.  full is .13 s after the touch
       q=together(dict(cam=...),X(T,eye))      act(...,((x-3,z-3,6,1024,.5),X.poke))
       fire: how strongly it burns afterwards; tint its paper; below(T) 0..1: how strongly the reflection burns, if it should not always be 1"""
    def __init__(s,way,touch,size=1.,day=0,fire=1.,tint=(1,1,1),yaw=1.35,tilt=None,moonk=1.,below=None):s.way,s.touch,s.size,s.day,s.f,s.tint,s.yaw,s.tilt,s.mk=way,touch,size,day,fire,tint,yaw,tilt,moonk;s.below=below or (lambda T:1.);s.up=PchipInterpolator([-.02,0,.04,.09,.13,.30,.60,1.3],[0,.02,.30,1.05,1.42,1.20,1.04,1.]);s.dn=PchipInterpolator([-1.6,-.25,0,.05,.13,.30,.60,1.3],[1,1.10,1.22,.78,1.42,1.20,1.04,1.])
    def __call__(s,T,eye=(0,1,0)):
        u=T-s.touch;p=np.asarray(s.way(T),float);S=s.size;h=max(p[1],0.);v=lambda a:a(T) if callable(a) else a;fa=s.f*float(s.up(np.clip(u,-.02,1.3)));fb=s.f*float(s.dn(np.clip(u,-1.6,1.3)))*(s.below(T) if u<0 else 1.);tint=np.asarray(v(s.tint),float);col=tint*[1.,.5,.17]
        g=fb*(1-ss(.0,.13,u))/(1+(h/(.55*S))**2);warm=np.asarray(tint)*[.115,.040,.011]*g*1.25;kw=dict(yaw=v(s.yaw),tilt=v(s.tilt),size=S,flick=.6*math.sin(T*9+s.day*1.7)+.4*math.sin(T*14.3+s.day),seed=s.day*.618%1,tint=tint,moonk=v(s.mk));d=np.array([s.day%365])
        A=lantern_rows([p],fire=max(fa,.0),up=(.010,.009,.026),dn=np.array([.006,.005,.014])+warm,**kw);M=mirror(lantern_rows([p],fire=fb,up=(.010,.009,.026),**kw));L=.085*S*S;P_=[];U_=[]
        lights=[[p[0],h+.05+.10*S,p[2],*(col*L*max(fb-fa,0)*.8)]]
        # the light in the water reaches up to the paper: a soft shine between the two mouths, brighter the nearer they are
        n=15;a=np.arange(n)*2.399963;r=.20*S*np.sqrt((np.arange(n)+.5)/n);k=g*(.35+.65*math.exp(-h/(.22*S)));y0=np.zeros(n)-.004;b=np.stack([p[0]+r*np.cos(a),y0,p[2]+r*np.sin(a)],1);U_.append(np.concatenate([b,b,np.full((n,1),.085*S),np.tile(col*[1.,.92,.8]*.030*k,(n,1)),np.zeros((n,1))],1))
        # the flame on its way: a tongue that runs up between the wicks
        x=float(np.clip((u+.05)/.18,0,1.4))
        if 0<x<1.4:
            m=26;w=np.linspace(0,1,m);head=-(h+.09*S)+(2*h+.18*S)*soft_(min(x,1.));y=head-w*(.10*S+2*h)*math.sin(math.pi*min(x,1.))-1e-4;c=np.exp(-w*2.2)*float(ss(0,.18,x)*ss(1.4,.85,x))*s.f;sway=.010*S*np.sin(y/S*30+T*14)*w;b=np.stack([p[0]+sway,y,np.full(m,p[2])],1);R_=np.concatenate([b,b,(.017*S*(1.15-.75*w))[:,None],np.array([[1.5,.80,.30]])*c[:,None]*.55,np.zeros((m,1))],1);up_=y>0;P_.append(R_[up_]);U_.append(R_[~up_])
        # light runs out over the water from the rim
        E_=np.asarray(eye,float);ax=unit((p-E_)*[1,0,1]);sd=V(-ax[2],0,ax[0])
        for t0,q in((0.,1.),(.13,.40)):
            e=u-t0
            if not 0<e<2.6:continue
            for back,g_ in((0.,1.),(.11,.42),(.20,.18)):                                            # one crest behind the other, thin, broken where the small waves lean the other way
                r=.265*S+.62*e**.92-back*S*(1+.5*e)
                if r<.265*S:continue
                wd=.0024+.0026*e;n=int(TAU*r/(wd*.9));a=np.arange(n)/n*TAU;I=.050*q*g_*math.exp(-e/.42)*float(ss(0,.05,e)*ss(2.6,1.8,e))*s.f*np.clip(.50+.34*np.sin(3*a+e*1.3+t0*9)+.30*np.sin(11*a-e*2+back*40)+.26*np.sin(29*a+e*3+back*70),.03,1.4);hid=1-ss(0,.10*S,r*(ax[0]*np.cos(a)+ax[2]*np.sin(a)))*ss(.40*S,.34*S,np.abs(r*(sd[0]*np.cos(a)+sd[2]*np.sin(a))));b=np.stack([p[0]+r*np.cos(a),np.full(n,.006),p[2]+r*np.sin(a)],1);P_.append(np.concatenate([b,b,np.full((n,1),wd),col*[1.,1.05,1.25]*(I*hid)[:,None],np.zeros((n,1))],1))
        return dict(A=A,Ad=d,U=M,Ud=d,lights=lights,partsU=np.concatenate(U_),**({'parts':np.concatenate(P_)} if P_ else {}))
    def poke(s,w,t,dt):
        p=np.asarray(s.way(t),float);S=s.size
        if hit(s.touch,t,dt):
            for a in np.arange(26)/26*TAU:w.drop(p[0]+.265*S*math.cos(a),p[2]+.265*S*math.sin(a),.055*S,-.0030*S)
        if hit(s.touch+.13,t,dt):w.drop(p[0],p[2],.20*S,.0045*S)
# ------------------------------------------------ small weather.  rows for parts= (or shoot=): smooth in T, nothing ever jumps
def _rows(p,r,c,a=0.,p0=None):p=np.asarray(p,float).reshape(-1,3);n=len(p);return np.concatenate([p,p if p0 is None else np.asarray(p0,float).reshape(-1,3),np.broadcast_to(np.asarray(r,float),n)[:,None],np.broadcast_to(np.asarray(c,float),(n,3)),np.broadcast_to(np.asarray(a,float),n)[:,None]],1)
def _lit(p,lamps,amb,bl=1.):
    """light on something small in the air: from the lanterns (rows x y z r g b) and from the night"""
    c=np.tile(np.asarray(amb,float),(len(p),1))
    for l in np.asarray(lamps,float).reshape(-1,6) if lamps is not None and len(lamps) else []:c+=l[3:]*bl/(((p-l[:3])**2).sum(1)+.06)[:,None]
    return c
def lamps_of(A,k=.085):
    """the light of lantern rows, for snow and steam:  lamps=lamps_of(q['A'])"""
    A=np.asarray(A).reshape(-1,30);S=A[:,LI['size']];o=np.zeros((len(A),6));o[:,:3]=A[:,:3]+A[:,6:9]*(S*.35)[:,None];o[:,3:]=np.stack([A[:,LI['tr']],A[:,LI['tg']]*.5,A[:,LI['tb']]*.17],1)*(A[:,LI['fire']]*A[:,LI['fade']]*S*S*k)[:,None];return o[o[:,3]>1e-5]
def snow(T,eye,at,n=500,near=9,box=(26,9,30),fall=.42,wind=(.10,0,.03),lamps=None,amb=(.055,.060,.105),seed=3,much=1.,flakes=()):
    """snow that falls slowly past the lens.  eye and at of the camera.  n flakes far away in the box round the look; near: large ones with six arms, .6 to 1.5 m from the lens, leaning every way: soft specks of light, seldom a whole star
       flakes: rows (second, across -1..1, height -1..1, distance): one large flake that stands there at exactly that second.  much 0..1: how much of it falls, for beginning and end (each flake fades by itself)"""
    e,a=np.asarray(eye,float),np.asarray(at,float);f=unit(a-e);r=unit(np.cross(f,V(0,1,0)));up=np.cross(r,f);g=np.random.default_rng(seed);W_=np.asarray(wind,float);o=[]
    q=g.random((n,3));ph=g.uniform(0,TAU,(4,n));sp_=fall*g.uniform(.75,1.25,n);B=np.asarray(box,float);C0=V(e[0]+f[0]*B[2]*.42,0,e[2]+f[2]*B[2]*.42);# the box goes with the lens, the flakes stand in the world: whoever leaves it on one side comes in on the other, unseen
    x=(q[:,0]*B[0]+W_[0]*T-C0[0])%B[0];z=(q[:,2]*B[2]+W_[2]*T-C0[2])%B[2];y=(q[:,1]*B[1]-sp_*T)%B[1];ed=np.minimum.reduce([ss(0,.10,x/B[0]),ss(1,.90,x/B[0]),ss(0,.10,z/B[2]),ss(1,.90,z/B[2]),ss(0,.03,y/B[1]),ss(1,.90,y/B[1])]);p=np.stack([x-B[0]/2+C0[0]+.10*np.sin(T*.9+ph[0])+.05*np.sin(T*1.9+ph[1]),y+.01,z-B[2]/2+C0[2]+.10*np.sin(T*.8+ph[2])],1);d=np.linalg.norm(p-e,axis=1);k=ed*ss(1.1,2.4,d)*ss(0,.2,much*1.2-g.random(n));tw=.75+.25*np.sin(T*2.1+ph[3]);c=_lit(p,lamps,amb,5.)*(k*tw)[:,None];s=np.maximum(.0085*g.uniform(.6,1.3,n),.00075*d);c*=np.minimum(1,(.0085/s)**.8)[:,None];m=k>.004;o.append(_rows(p[m],s[m],c[m]*1.9,.35*k[m]))
    F=[]
    for i in range(near):                                                                                   # each comes past again and again, always another way
        per=g.uniform(5.5,8.5);t=T/per+g.random();j=math.floor(t);h=np.random.default_rng((seed,i,int(j)));w=t-j;D=h.uniform(.62,1.5);F.append((D,h.uniform(-1,1)*.95+.22*(w-.5),1.35-2.7*w,h,float(ss(0,.12,much-i/max(near,1)*.85))))
    for i,(t0,x_,y_,D) in enumerate(flakes):
        if abs(T-t0)<3.2:F.append((D,x_+.05*(T-t0),y_-.42*(T-t0)/D,np.random.default_rng((seed,99,i)),float(ss(3.2,2.4,abs(T-t0)))))
    for D,x_,y_,h,k in F:
        if abs(y_)>1.5 or k<=0:continue
        c0=e+f*D+r*(x_*D*.75+.02*math.sin(T*1.1+D*9))+up*(y_*D*.42);R_=h.uniform(.0065,.0105);b=h.uniform(-1.3,1.3,2)+.5*np.array([math.sin(T*.55+D*5),math.cos(T*.47+D*7)]);arm=h.uniform(.80,1.06,6);n_=unit(-f+r*b[0]+up*b[1]);u=unit(np.cross(n_,up));v=np.cross(n_,u);w=T*h.uniform(-.5,.5)+h.uniform(0,TAU);A_,Z=[],[];br=[(h.uniform(.32,.45),h.uniform(.24,.34)),(h.uniform(.55,.70),h.uniform(.20,.30)),(.86,.13)]
        for j in range(6):
            q=w+j*TAU/6;ax=(u*math.cos(q)+v*math.sin(q))*arm[j]
            A_.append([*(c0+ax*R_),*(c0+ax*R_*.10),.044*R_])
            for at_,ln in br:
                for sg in(-1,1):z_=q+sg*TAU/6;s_=c0+ax*R_*at_;A_.append([*(s_+(u*math.cos(z_)+v*math.sin(z_))*R_*ln),*s_,.036*R_])
            z_=q+TAU/12;s_=c0+(u*math.cos(z_)+v*math.sin(z_))*R_*.17;s2=c0+(u*math.cos(z_+TAU/6)+v*math.sin(z_+TAU/6))*R_*.17;A_.append([*s2,*s_,.036*R_])
        A_=np.array(A_);gl=.8+1.1*abs(float(n_@unit(V(.3,.8,.4))))**6;c=_lit(c0[None],lamps,np.asarray(amb)*1.5,3.)[0]*gl*k*1.5;o.append(np.concatenate([A_,np.tile(c,(len(A_),1)),np.full((len(A_),1),.26*k)],1));o.append(_rows([c0],R_*.8,c*.04,.06*k))
    return np.concatenate(o)
def fireflies(T,box,n=24,lit=(),seed=5,col=(.75,1.,.22),size=1.,much=1.):
    """fireflies: box=(x0,y0,z0,x1,y1,z1).  each wanders and glows up slowly now and then; lit: seconds on which the next one lights up exactly.  gives (rows for parts, rows for lights)"""
    g=np.random.default_rng(seed);b=np.asarray(box,float);a,w=b[:3],b[3:]-b[:3];q=g.random((n,3))*.7+.15;w1,w2=g.uniform(.18,.42,(n,3)),g.uniform(.6,1.2,(n,3));p1,p2=g.uniform(0,TAU,(n,3)),g.uniform(0,TAU,(n,3));at_=lambda t:a+w*q+np.minimum(w*.15,.9)*(np.sin(t*w1+p1)*.8+np.sin(t*w2+p2)*.2);p=at_(T);per=g.uniform(3.4,5.6,n);u=(T/per+g.random(n))%1;L=.03+.97*ss(0,.15,u)*ss(.50,.18,u)
    puls=lambda e:np.where(e<0,ss(-.10,0,e),.12+.88*np.exp(-np.maximum(e,0)/.75))
    for i,t in enumerate(lit):
        if i<n:L[i]=(float(puls(T-t)) if T<t+2.6 else mix(float(puls(T-t)),L[i],float(ss(2.6,4.,T-t))))
    L=L*ss(0,.15,much*1.15-np.arange(n)/n);c=np.asarray(col,float)
    return np.concatenate([_rows(p,.0065*size,c*[1.5,1.5,1.3]*L[:,None]),_rows(p,.026*size,c*.16*L[:,None]),_rows(p,.085*size,c*.020*L[:,None])]),np.concatenate([p,c*L[:,None]*.0045],1)
def shooting(T,stars,seed=1):
    """long slow shooting stars, for shoot=.  stars: rows of dict(t=second it begins, a=(x,y,z), b=(x,y,z) directions, long=1.6 seconds, col, light=1.).  the head draws a line that stays and cools; behind everything, and in the mirror"""
    o=[np.zeros((0,7))];K=H/1080.
    for i,s in enumerate(stars):
        u=T-s['t'];D=s.get('long',1.6)
        if not 0<u<D+3.:continue
        a,b=unit(np.asarray(s['a'],float)),unit(np.asarray(s['b'],float));an=math.acos(float(np.clip(a@b,-1,1)));m=int(an*2100);w=(np.arange(m)+.5)/m;d=(np.sin((1-w)*an)[:,None]*a+np.sin(w*an)[:,None]*b)/math.sin(an);wt=D*(1-np.sqrt(np.maximum(1-w*.985,0)))/(1-math.sqrt(.015))*.62+D*w*.38;e=u-wt;c=np.asarray(s.get('col',(.75,.88,1.)),float);I=s.get('light',1.);env=ss(0,.30,w)*ss(1.,.72,w);g=np.random.default_rng((seed,i));lump=1+.35*np.interp(w*24,np.arange(26),g.uniform(-1,1,26))
        hot=np.where(e>0,np.exp(-np.maximum(e,0)/.10),ss(-.012,0,e));glow=np.where(e>0,.72*np.exp(-np.maximum(e,0)/.30)+.28*np.exp(-np.maximum(e,0)/1.1),0)*lump;k=(hot+glow)>.004;q=lambda c_,l,sp:np.concatenate([d[k],c_*(l*env)[k,None],np.full((k.sum(),1),sp*K)],1)
        o+=[q(c*I*.80,hot+.16*glow,.62),q(c*[.80,.95,1.05]*I*.42,glow,.80),q(c*I*.12,hot*.8+.25*glow,3.)]
        hd=int(np.argmin(np.abs(e)))
        if u<D:o.append(np.array([[*d[hd],*(c*I*17*env[hd]),1.3*K],[*d[hd],*(c*I*9*env[hd]),4.5*K]]))
    return np.concatenate(o)
class threads:
    """threads that hang down so fine that one hardly sees them, dew on them, and light that runs along
       D=threads([(x,y_top,z,length),...])     once.   rows,lights,lands=D(T,runs,eye)
       runs: rows of dict(i=which thread (or 'all'), t=second it sets out, to=second it arrives, up=False, col=(1,.62,.2), size=1, drop=None or the second on which it falls into the water, stay=True: it rests at the end of the thread, till=second it goes out)
       wind(T): how far they sway, metres (.03)      lands: (second, x, z) of every drop, for poke"""
    def __init__(s,at,wind=.03,seed=2,dew=1.,seen=1.):g=np.random.default_rng(seed);s.a=np.asarray(at,float).reshape(-1,4);n=len(s.a);s.ph=g.uniform(0,TAU,(4,n));s.w,s.dew,s.seen=wind,dew,seen;s.g=g;s.d=[np.sort(g.random(int(max(L,.2)*8))) for L in s.a[:,3]];s.b=[g.random((3,len(d))) for d in s.d]
    def on(s,i,x,T):
        """the place at x (0 top, 1 end) of thread i"""
        a=s.a[i];x=np.asarray(x,float);w=(s.w(T) if callable(s.w) else s.w)*min(a[3]/3.,1.6);q=x**1.4;return np.stack([a[0]+w*q*(np.sin(T*.62+s.ph[0,i]-x*.9)+.35*np.sin(T*1.31+s.ph[1,i]-x*2.1)),a[1]-a[3]*x,a[2]+w*.8*q*(np.sin(T*.53+s.ph[2,i]-x*.8)+.3*np.sin(T*1.17+s.ph[3,i]-x*1.9))],-1)
    def way(s,r,T):
        """how far a light has come: 0 not yet .. 1 arrived"""
        x=float(soft_((T-r['t'])/(r['to']-r['t'])))*.72+.28*float(ss(r['t'],r['to'],T));return 1-x if r.get('up') else x
    def __call__(s,T,runs=(),eye=(0,1,0)):
        R_=[];L=[];lands=[];E_=np.asarray(eye,float);U=[]
        for r in runs:
            for i in range(len(s.a)) if r.get('i','all')=='all' else np.atleast_1d(r['i']):
                r_=dict(r)
                if r_.get('i','all')=='all':o=s.ph[0,i]/TAU*.10;r_['t']+=o;r_['to']+=o
                U.append((int(i),r_))
                if r_.get('drop'):lands.append((r_['drop'],*s.on(i,1.,r_['drop'])[[0,2]]))
        for i,a in enumerate(s.a):
            m=int(max(6,a[3]*9));x=np.linspace(0,1,m+1);p=s.on(i,x,T);d=np.linalg.norm(p-E_,axis=1);r=np.maximum(.00045,.00022*d);glow=np.zeros((m+1,3))
            for j,q in U:
                if j!=i or T<q['t']:continue
                z=s.way(q,T);c=np.asarray(q.get('col',(1.,.62,.20)),float);k=(x-z)*a[3]*(-1 if q.get('up') else 1);glow+=c*(np.where(k<0,np.exp(np.minimum(k,0)/.55),np.exp(-np.maximum(k,0)/.05))*.30*math.exp(-max(T-q['to'],0)/.5)*float(ss(q['t'],q['t']+.15,T)))[:,None]
            base=np.array([.030,.034,.060])*s.seen;c=(base+(glow[1:]+glow[:-1])/2)*(.00045/((r[1:]+r[:-1])/2))[:,None]**.5;e=ss(0,.06,(x[1:]+x[:-1])/2)[:,None];R_.append(np.concatenate([p[1:],p[:-1],((r[1:]+r[:-1])/2)[:,None],c*e,np.zeros((m,1))],1))
            if s.dew and len(s.d[i]):b=s.b[i];q=s.on(i,s.d[i],T);dd=np.linalg.norm(q-E_,axis=1);tw=.30+.70*np.maximum(np.sin(T*(.5+.9*b[0])+b[1]*TAU),0)**4;gl=np.stack([np.interp(s.d[i],x,glow[:,k]) for k in range(3)],1);R_.append(_rows(q,np.maximum(.0011+.0014*b[2],.00045*dd),(np.array([.13,.15,.23])*s.dew*tw[:,None]+gl*1.6)*(.4+.6*b[2])[:,None]))
        for i,q in U:
            c=np.asarray(q.get('col',(1.,.62,.20)),float);S=q.get('size',1.);k=float(ss(q['t'],q['t']+.12,T));td=q.get('drop')
            if T<q['t'] or T>q.get('till',1e9)+.4 or td and T>=td or not q.get('stay',True) and T>q['to']+.5:continue
            k*=float(ss(q.get('till',1e9)+.4,q.get('till',1e9),T))*(1 if q.get('stay',True) else float(ss(q['to']+.5,q['to'],T)))
            if td:                                                                                      # it lets go of the end of the thread and lands on its second
                H_=max(float(s.on(i,1.,td)[1]),.05);t0=td-math.sqrt(2*H_/9.8);u=T-t0
            p=s.on(i,1.,td)-V(0,4.9*u*u,0)+V(0,.0,0) if td and u>0 else s.on(i,s.way(q,T),T)
            if td and -.6<u<=0:p=mix(p,s.on(i,1.,td),float(ss(-.6,0,u)))
            v=9.8*max(u,0) if td else 0.;p0=p+V(0,min(v/60,.12),0);D=float(np.linalg.norm(p-E_));r=.0052*S;R_+=[_rows([p],max(r,.0012*D),c*[1.7,1.75,1.6]*k*min(1,(r/(.0012*D)))**.6,0.,[p0]),_rows([p],r*3.4,c*.20*k),_rows([p],r*11,c*.022*k)];L.append([*p,*(c*k*.012*S*S)])
        return np.concatenate(R_),np.array(L).reshape(-1,6),lands
def steam(T,mouth,to,at_=(),lamps=None,amb=(.030,.034,.060),long=1.0,seed=7,size=1.,wind=(.05,0,0),thick=1.):
    """breath in cold air.  mouth(T) or x y z; to: the direction it looks; at_: seconds on which a breath begins.  lamps light it (lamps_of)"""
    m_=mouth if callable(mouth) else (lambda t:np.asarray(mouth,float));d=unit(np.asarray(to,float));o=[np.zeros((0,11))]
    for j,t in enumerate(at_):
        u=T-t
        if not 0<u<long+3.6:continue
        g=np.random.default_rng((seed,j));m=54;n=m*15;st=np.repeat(np.arange(m),15);t0=np.clip((np.tile(np.arange(15)+.5,m)+g.uniform(-.4,.4,n))/15,0,1)**.95*long;w=u-t0;k=w>0;w=np.maximum(w,0);of=g.normal(size=(m,3))[st]*1.25+.35*g.normal(size=(n,3));fast=(1-.45*np.minimum((of**2).sum(1)/5,1))*g.uniform(.9,1.1,m)[st];q0=np.array([m_(t+x) for x in np.linspace(0,long,12)]);p0=np.stack([np.interp(t0,np.linspace(0,long,12),q0[:,i]) for i in range(3)],1)
        blow=.55+.45*np.sin(np.pi*np.clip(t0/long*.9+.10,0,1));L=.62*size*blow*fast*(1-np.exp(-1.9*w));wide=(.005+.026*(1-np.exp(-2.2*w))+.034*w)*size;p=p0+d*L[:,None]+of*wide[:,None]+np.stack([0*w,.050*w**1.4,0*w],1)*size+np.asarray(wind,float)*(w**1.5*.6)[:,None]
        c1=(.050*size*(1-np.exp(-1.1*w)))[:,None];f1=1/(.115*size);p=p+c1*np.stack([np.sin(p[:,1]*f1+st*.7-u*.9)+.5*np.sin(p[:,2]*f1*2.1+u*.7),np.sin(p[:,0]*f1*1.1-u*.8)+.5*np.sin(p[:,1]*f1*2.3+st+u*.6),np.sin(p[:,0]*f1*.9+st*.5+u*.7)],1);r=(.0060+.030*w**.75)*size*g.uniform(.6,1.5,n);lump=(.5+.5*np.sin(st*2.4+t0*9))**1.6*1.3
        a=.0125*thick*lump*(1+1.6*np.exp(-w*5))*ss(0,.10,w)*np.exp(-w/.95)*ss(0,.12,t0/long)*ss(1,.80,t0/long)*ss(long+3.6,long+2.,u);k&=a>.0003;c=_lit(p,lamps,amb,2.2);c=c/(1+c.max(1,keepdims=True)*.6);o.append(_rows(p[k],r[k],c[k]*a[k,None]*2.0,a[k]))
    return np.concatenate(o)
def wick(T,t0,at_,high=1.3,long=2.2,col=(.10,.11,.17),lamps=None,seed=4,size=1.,thick=1.,wind=(.02,0,.01)):
    """a flame goes out at t0: a red point that cools, and a thread of smoke that climbs, curls and is gone.  at_: the wick, x y z or f(T)"""
    u=T-t0
    if not 0<u<long+6:return np.zeros((0,11))
    f=at_ if callable(at_) else (lambda t:np.asarray(at_,float));n=420;s=np.linspace(0,1,n)*min(u,long+.0);w=u-s;p0=np.array([f(t0+x) for x in s[::20]]);P0=np.stack([np.interp(s,s[::20],p0[:,i]) for i in range(3)],1);y=high*size*(1-np.exp(-w*.62))*.92;h=y/size;am=1.5*ss(.05,.80,h)*size;g=seed*1.7
    em=np.exp(-u/.55);q=f(T);o=[_rows([q],.0042*size,np.array([1.6,.34,.05])*em*.9),_rows([q],.016*size,np.array([.5,.09,.01])*em*.12)]
    for sh in np.linspace(0,1,11):                                                                  # one veil: strands that climb together and part higher up, its two edges are the bright lines
        th=.085+.20*abs(2*sh-1)**4;hh=ss(.03,.62,h)
        x=am*(.050*np.sin(h*7.5-u*1.25+g+sh*.75*hh)+.030*np.sin(h*13.1-u*2.1+2*g+sh*1.5*hh)+.012*np.sin(h*23-u*2.9+sh*2.2*hh))+(sh-.5)*.060*size*hh*(.35+.65*np.sin(h*4.1-u*.6+g))+.003*size*np.sin(h*22-u*3);z=am*(.045*np.sin(h*8.3-u*1.1+1.3+g+sh*.8*hh)+.025*np.sin(h*14.3-u*1.9+g+sh*1.4*hh));p=P0+np.stack([x,y,z],1)+np.asarray(wind,float)*(w**1.3)[:,None];r=(.0016+.0042*ss(0.,1.,h)+.014*ss(.5,1.6,h))*size;ds=np.linalg.norm(np.gradient(p,axis=0),axis=1);lump=.62+.38*np.sin(s*7.3+g+sh)*np.sin(s*2.9+g)
        a=.17*thick*th*lump*np.minimum(ds/(r*.8),1.)*(1-.62*ss(.05,.8,h))*ss(0,.03,w)*ss(0,.5,s)*np.exp(-w/2.6)*ss(long,long*.35,s)*ss(long+6,long+3,u);c=_lit(p,lamps,col,2.6);c=c/(1+c.max(1,keepdims=True)*.6);k=a>.0008;o.append(_rows(p[k],r[k],c[k]*a[k,None]*1.7,a[k]))
    return np.concatenate(o)
