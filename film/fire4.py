"""MIDNIGHT FOR PART 4: the programme of the fireworks and how they stand in an open violet night.   seconds after midnight (r = T-143.95), on the drums of "8-Bit Evasion"
     import fire4;fire4.use(fire)                                  once: fire is models/fire/model.py
     q=fire4.into(q,r)                                            the last thing done to a moment: sparks, lamps, thin violet smoke, and the camera's eye
   gold is kept for the great moments: the stroke of midnight, the two crowns beside 2027, and the number itself.   three shells are pure colour, tails and all: ROSE, VIOLET, ICE
   nothing gold bursts behind the digits (x -150..150, y 60..145 at z -330); what hangs over them is violet and rose and dim"""
import math,numpy as np,ctypes as ct,cv2
ICE=(.30,.60,1.);ROSE=(1.,.19,.40);VIOLET=(.47,.19,1.);LILAC=(.72,.42,1.)
G=None
MIDNIGHT=[                                                                                             # the first seven have no comet: it would have to climb through the last number
 (0.,'crown-',(-176,158,-372),88,None),(0.,'crown-',(176,158,-372),88,None),(.03,'willow-',(0,206,-410),108,None),                              # the year turns: three giants in gold
 (1.37,'peony-',(-232,176,-370),58,(ICE,'rose')),(1.52,'chrys-',(226,190,-390),66,(ROSE,ROSE)),                                                   # rose, all of it
 (2.51,'ring-',(-168,214,-390),60,(ICE,'rose')),(2.71,'saturn-',(212,150,-380),58,('violet',LILAC)),
 (4.01,'palm',(-236,150,-370),76,None),(4.04,'palm',(236,150,-370),76,None),
 (5.37,'chrys',(-196,212,-400),70,(VIOLET,VIOLET)),(5.52,'peony',(250,186,-390),60,(ICE,LILAC)),                                                # violet, all of it
 (6.51,'glitter',(238,196,-385),66,('silver',)),(6.71,'chrys',(-244,180,-385),64,(ICE,ICE)),                                                    # ice, all of it
 (8.0,'willow',(0,178,-430),124,None),(8.03,'willow',(-296,150,-420),62,None),(8.05,'willow',(300,132,-420),58,None),(8.6,'strobe',(0,200,-450),110,None),                            # the drums stop: gold hangs in the air and sinks.  one great one in the middle of the wheel (two of the same size beside each other over a curved band were a pair of eyes)
 (11.50,'chrys',(-246,186,-385),66,(ROSE,ROSE)),(11.70,'chrys',(246,186,-385),66,(ICE,ICE)),(11.86,'peony',(0,250,-450),70,('violet','rose')),   # three shoves
 (12.0,'crown',(-282,188,-410),80,None),(12.0,'crown',(282,188,-410),80,None),(12.02,'willow',(-112,262,-455),84,(VIOLET,)),(12.02,'willow',(112,262,-455),84,(ROSE,)),
 *[(12.0+.03*abs(i-4),'comet',((i-4)*54.,30+6*abs(i-4),-300),.50,None) for i in range(9)],
 (12.25,'shower',(0,40,-330),161,None),                                                                                                       # golden rain out of the ring under the new year
 (13.21,'peony',(-268,186,-400),56,('violet',ICE)),(13.37,'peony',(268,186,-400),56,('violet','rose')),
 (14.38,'glitter',(-262,196,-410),60,('silver',)),(14.42,'glitter',(262,196,-410),60,('silver',)),(15.2,'strobe',(0,214,-470),130,None),
 (14.6,'embers',(-6,0,-25),17,None),(20.0,'embers',(1,0,-22),15,None)]                                                                        # what is left sinks round the family, and on through the names
def use(model):
    """hands over models/fire, and teaches it one more kind"""
    global G;G=model;model.KINDS.setdefault('shower',shower);model.SMOKE.setdefault('shower',0);return model
def shower(t,c,R,col,r,secs=3.9,rate=5200,flat=.627):
    """golden rain that falls from a ring of light: c the middle of the ring, R half its width.   every drop has a bright head and a long thin tail"""
    N=int(rate*secs);S=np.sort(r.random(N)*secs);a=r.random(N)*math.tau;fr=np.round(a/math.tau*170)/170*math.tau;a=np.where(r.random(N)<.75,fr+r.normal(0,.0016,N),a);keep=r.random(N)<np.clip(S/.8,0,1);S,a=S[keep],a[keep];N=len(S);rnd=[r.random(N) for _ in range(6)];nn=r.normal(size=(N,3));o=[]
    for tail,am,sz in((.15,.95,.60),(.46,.34,.44),(.95,.13,.34)):
        F=np.float32;q=G.Trail.__new__(G.Trail);X=np.zeros((2,1,3),F);G.Trail.__init__(q,t,X,X.copy(),secs,np.random.default_rng(3),0,1.,G.RAIN if not col else G.trail_of(col[0]),wander=.10,tail=tail,wind=G.WIND*.25)
        q.s=S.astype(F);q.j=np.zeros(N,int);q.p=np.stack([c[0]+R*np.cos(a),c[1]+.4*nn[:,0]-.3,c[2]+R*flat*np.sin(a)],1).astype(F);q.v=(nn*np.array([.5,.5,.5])).astype(F);q.k=np.full(N,1.1,F);q.f=(9.5*(.7+.6*rnd[0])).astype(F);q.life=(3.9*np.exp(.30*nn[:,1])).astype(F);q.pop=None;q.sz=(sz*(.75+.8*rnd[1]**3)).astype(F);q.ph=(rnd[2]*math.tau).astype(F);q.tf=(9*(.6+.9*rnd[3])).astype(F);q.fl=q.life;q.g=((np.cos(a)>0)+2*(np.sin(a)>0)).astype(int);q.b=((.35+rnd[4]**2)*am).astype(F);q.lm=float(q.life.max());y=q.p[:,1]+q.v[:,1]/q.k+q.f/q.k;q.hit=(np.maximum(y,0)/q.f).astype(F);q.wet=(q.hit<q.life*.97)&(tail<.2);q.tw=.45;q.N=N;q.amp=.9;q.end=t+secs+q.lm+1.6;o.append(q)
    return o
# ------------------------------------------------ smoke: thin, warm for a second beside its fire, then violet like the night round it
NIGHT=np.array([.42,.30,1.],np.float32)
def smoke_rows(T,LIST,L,much=.34,cool=1.3):
    """the smoke of every shell, a third of it, and how cold it is"""
    P,A=[],[]
    for s in G.burning(T,LIST):
        p=s.puffs(T)
        if len(p):P.append(p);A.append(np.full(len(p),max(T-s.t,0.)))
    if not P:return np.zeros((0,12))
    P,A=np.concatenate(P),np.concatenate(A);P=P.copy();P[:,6]*=much*(.45+.55*np.exp(-A/3.));o=G.lit(P,L,amb=(.0011,.0008,.0030));w=(1-np.exp(-A/cool))[:,None]*.9+.05;l=o[:,6:9]@np.array([.45,.45,.10]);o[:,6:9]=o[:,6:9]*(1-w)+l[:,None]*np.array([.62,.42,1.35])*w;return o
def smoke_hook(rows,sparks,T,near=.30,wide=960,violet=.72):
    """models/fire paints the smoke into a small picture; here its light turns from orange towards violet before it is laid over the sky"""
    inner=G.smoke(rows,sparks,T,near=1.)
    def hook(X,cc,un):
        if not len(rows):return
        H,W=X.shape[:2];s=max(W/wide,1.);w,h=int(W/s)+1,int(H/s)+1;c=type(cc).from_buffer_copy(cc);c.f/=s;c.cx/=s;c.cy/=s;B=np.zeros((h,w,3),np.float32);inner(B,c,un);A=np.ones((h,w,3),np.float32);inner(A,c,un);t=np.clip(A-B,0,1);l=B@np.array([.45,.45,.10],np.float32);v=violet;B=(B*(1-v)+l[...,None]*NIGHT*v*1.15)*near/(1+2.2*l[...,None]*near);up=lambda x:cv2.resize(x,(int(w*s+.5),int(h*s+.5)),interpolation=cv2.INTER_LINEAR)[:H,:W];X*=1-(1-up(t))*.8;X+=up(B)
    return hook
# ------------------------------------------------ all of it
def lum(T,LIST=MIDNIGHT):return G.lum(T,LIST)
def eye(T,LIST=MIDNIGHT,base=6.4,k=.55,p=.45):
    """the camera closes a little when the sky is full of fire, much less than before: the night stays violet"""
    return base/(1+k*G.lum(T,LIST))**p
def into(q,T,LIST=MIDNIGHT,gain=1.,near=.30,much=.34,lights=1.,haze=None):
    """sparks, lamps and smoke into a moment.  the eye (expo) is set by whoever makes the moment: see eye()"""
    q=dict(q);f=G.show(T,LIST,q['cam'][0],gain,lights);old=q.get('parts');q['parts']=np.concatenate([np.asarray(old,np.float32).reshape(-1,11),f['parts']]) if old is not None and len(old) else f['parts'];ol=q.get('lights');L=np.concatenate([np.asarray(ol,float).reshape(-1,6),f['lights']]) if ol is not None and len(ol) else f['lights'];q['lights']=L if len(L) else None
    if len(L):
        for a,un in(('A',0),('U',1)):
            if q.get(a) is not None:q[a]=G.on_lanterns(q[a],L,under=bool(un))
    rows=smoke_rows(T,LIST,f['lights'],much)
    if len(rows):
        hk=smoke_hook(rows,q['parts'],T,near);ob=q.get('behind');q['behind']=(lambda X,c,un:(ob(X,c,un),hk(X,c,un))) if ob else hk
    return q
