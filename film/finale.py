"""THE LAST TEN SECONDS, to "8-Bit Evasion" (120 beats a minute).  midnight = 2:23.95 of the song.  the spray, the ten, the numbers' flights, midnight and the wheel of stars: count.py draws with these
time 0 is midnight.  one number a second: at 120 beats a minute every number falls on a beat"""
from kit import *
FPS=30;T0,T1=-15.,20.85;N=int((T1-T0)*FPS)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t;V=lambda *a:np.array(a,float);TAU=2*math.pi
R=np.random.default_rng(2027);M=22000;C0=V(0,98,-330)
ZERO=143.95;KICK=[(0.,1.),(1.37,.7),(1.52,.9),(2.51,1.),(2.71,.9),(4.01,1.),(5.37,.6),(5.52,.8),(6.51,1.),(6.71,.6),(8.0,1.)];SHOVE=[11.50,11.70,11.86];LAND=12.0;LATE=[(13.21,.6),(13.37,.8),(14.38,.7)];CLAP=[1.,3.,5.,7.,13.,15.];HUSH=16.0;TUNE=[16.51,16.56,16.70,16.86,17.0,17.35,17.6,17.85]
def knock(T,L=[k for k in KICK]+[(12.0,1.6)]+LATE,d=.22):return sum(s*math.exp(-(T-t)/d) for t,s in L if T>=t)
# ------------------------------------------------ figures made of points
_glyph=glyph
def glyph(tx,m,h,w=None,bold=0,edge=.74,depth=6.,rng=R):return _glyph(tx,m,h,w,bold,edge,depth,rng)
LIVE=17000                                                                                         # these make the number; the rest fly round it
NUM={k:glyph(str(k),LIVE,104) for k in range(10,0,-1)};Y27=glyph('2027',LIVE,84,edge=.72)
def halo(k):
    """the ones that fly round: a tilted ring, thin and quick"""
    r=np.random.default_rng(k);a=r.uniform(0,TAU,M-LIVE);q=92+r.normal(0,1,M-LIVE)**3*2.2+8*(k%3);return a,q,r.normal(0,1.6,M-LIVE)
HAL=[halo(k) for k in range(12)];TILT=[(.30*math.sin(k*2.1),.24*math.cos(k*1.7)) for k in range(12)]
def ringpos(k,T):
    a,q,y=HAL[k];a=a+T*1.5*(1 if k%2 else -1);x,z=q*np.cos(a),q*np.sin(a);t1,t2=TILT[k];return np.stack([x,y+x*math.sin(t1)+z*math.sin(t2),z],1)
def target(k,T):
    """where every spark belongs while number k stands (k 10..1)"""
    p=NUM[k];a=.16*math.sin(T*1.1+k);c,s=math.cos(a),math.sin(a);q=np.stack([p[:,0]*c+p[:,2]*s,p[:,1],-p[:,0]*s+p[:,2]*c],1);return np.concatenate([q,ringpos(k,T)])
HUE={10:(.42,.74,1.),9:(.18,.46,1.),8:(.08,.80,.92),7:(.14,.95,.44),6:(.40,.28,1.),5:(.78,.18,1.),4:(1.,.16,.50),3:(1.,.24,.10),2:(1.,.50,.08),1:(1.,.80,.42)}
SP=R.normal(0,1,(M,3));SP/=np.linalg.norm(SP,axis=1)[:,None];U1,U2,U3=R.random(M),R.random(M),R.random(M);PH=R.uniform(0,TAU,(3,M))
WAY={10:'bloom',9:'turn',8:'dive',7:'birds',6:'roll',5:'back',4:'stars',3:'dive',2:'bloom'}
def carry(kind,p,x,A,B,T):
    """how they get from one number to the next.  x 0..1 for each spark"""
    b=np.sin(np.pi*x)[:,None]
    if kind=='bloom':return p+SP*b*(52+70*U1[:,None])+flow(p,T)*b*9
    if kind in('turn','back'):
        a=(TAU if kind=='turn' else -TAU)*x*x*(3-2*x);r=1+.75*b[:,0];c,s=np.cos(a),np.sin(a);X,Z=p[:,0]*r,p[:,2]*r+b[:,0]*(U1-.5)*90;return np.stack([X*c-Z*s,p[:,1]+b[:,0]*(U2-.5)*70,X*s+Z*c],1)
    if kind=='roll':a=TAU*x*x*(3-2*x)*(1 if 1 else -1);c,s=np.cos(a),np.sin(a);r=1+.55*b[:,0];return np.stack([(p[:,0]*c-p[:,1]*s)*r,(p[:,0]*s+p[:,1]*c)*r,p[:,2]+b[:,0]*(U1-.5)*80],1)
    if kind=='dive':return np.stack([p[:,0]*(1+.9*b[:,0]*U1),p[:,1]-b[:,0]*(p[:,1]+C0[1]-1.5)*(.80+.2*U2),p[:,2]+b[:,0]*(U3-.5)*120],1)
    if kind=='stars':return p+SP*b*(120+190*U1[:,None])*np.array([1.35,.62,.8])+b*np.array([0,40,0])
    return p+flow(p,T,.022)*b*34+b*np.array([0,10,0])
# ------------------------------------------------ before the count: the truck, and five ordinary fireworks whose sparks do not fall
TX=lambda T:-74+17.5*(T+15.2);TZ=-52.
G1=np.arange(M)<9500                                                                                # thrown up by the tyres
TB=np.where(G1,-15.4+4.0*U1,0);SH0=[(-14.48,V(-92,112,-340),(1.,.55,.22)),(-13.30,V(88,126,-330),(.55,.72,1.)),(-11.98,V(-6,138,-350),(1.,.40,.62))];GR=np.searchsorted([.33,.66,1.01],U1)
def early(T):
    """places and light before the first number"""
    p=np.zeros((M,3));l=np.zeros(M);u=T-TB;a=np.maximum(u,0);k=G1
    sd=np.where(U2<.5,-1,1);bx=TX(TB)-2.;p[k]=np.stack([bx+(1.5-7*U3)*(1-np.exp(-a*1.6)),.3+(2.5+7*U3**2)*(1-np.exp(-a*3.))+(3.2+5.*U2)*np.maximum(a-.35,0)**1.45,TZ+sd*(.9+3.4*U3*(1-np.exp(-a*2.2)))],1)[k];p[k]+=(flow(p*4,T,.012)*np.minimum(a,2.5)[:,None]*1.6)[k];l[k]=((u>0)*(.35+.65*ss(.2,.9,u)))[k]
    for j,(t0,c,_) in enumerate(SH0):
        q=(~G1)&(GR==j);v=T-t0
        if v<=0:continue
        r=56*(.62+.38*U2[q]**.6)*(1-math.exp(-2.6*v));p[q]=c+SP[q]*r[:,None]+flow(SP[q]*60+c,T,.02)*(3.*ss(.8,2.2,v));p[q,1]-=1.6*min(v,1.4)**2;l[q]=1.5*math.exp(-v/.5)+.62
    return p,l
EC=np.where(G1[:,None],np.array([1.,.60,.20]),0)+np.where(~G1[:,None],np.array([c for _,_,c in SH0])[GR],0)
# ------------------------------------------------ after midnight
BIG=np.where(U1<.45,.62+.38*U2**.5,.12+.50*U2**.7)*225;SWP=R.permutation(M)
def after(T):
    """the great burst; a wheel of stars that jumps on every kick; it holds its breath with the song; three shoves; the new number; quiet"""
    d=SP*np.array([1.2,.86,.8]);r=BIG*(1-np.exp(-2.3*T));a0=C0+V(0,34,0);p=a0+d*r[:,None];p[:,1]-=3.2*min(T,2.2)**2*.8
    g=float(ss(8.5,11.3,T));kn=sum(s*math.exp(-(T-t)/.35)*(1-math.exp(-(T-t)/.05)) for t,s in KICK if T>t>1);x=ss(0,1,(T-1.45-.55*U3)/1.9);turn=.80*min(T,8.6)+.80*max(T-8.6,0)*(1-.45*g)
    an=TAU*2*np.floor(U1*3)/6+np.sqrt(U2)*(5.2+1.6*g)+turn;ra=(26+212*np.sqrt(U2)*(1+.05*np.sin(PH[0]+T)))*(1+.10*kn)*(1-.50*g);w=a0+V(0,-22*g,0)+np.stack([ra*np.cos(an),8*np.sin(an*2+T)+(U3-.5)*14*(1.3-np.sqrt(U2))+ra*np.sin(an)*(.34+.20*g),ra*np.sin(an)*.72],1)
    w+=flow(w,T,.02)*(1.5+5*g);p=p*(1-x)[:,None]+w*x[:,None]
    y=np.clip((T-11.36-.20*U2)/(LAND-11.56),0,1);y=y**2.4*(3.4-2.4*y);y=np.clip(y,0,1);n=np.concatenate([Y27+C0+V(0,4,0),ringpos(1,T*.5)*np.array([1.75,.10,1.1])+C0+V(0,-58,0)]);kick=sum(s*math.exp(-(T-t)/.25) for t,s in LATE if T>=t);n[:LIVE]=(n[:LIVE]-C0)*(1+.035*kick)+C0;b=np.sin(np.pi*y)[:,None];p=p*(1-y)[:,None]+n*y[:,None]+flow(p,T,.02)*b*14
    f=np.maximum(T-HUSH-.1-1.5*U3,0);up=U1<.5;p[:,1]+=np.where(up,3.4*f**1.35,-1.7*f**1.7);p[:,0]+=4*np.sin(PH[1]+T*.7)*np.minimum(f,1.5)+1.6*f;return p,f
def col(k):return np.array(HUE[k])
def sparks(T):
    """place, colour and light of all of them"""
    tw=.72+.28*np.sin(T*(9+9*U3)+PH[2])*(U1<.7)
    if T<-10:
        p,l=early(T);x=ss(0,1,(T+11.55-.35*U2)/1.2)
        if T>-11.6:B=target(10,-10.)+C0;q=carry('turn',B-C0,x,None,None,T)+C0;b=np.sin(np.pi*x)[:,None];p=p*(1-x)[:,None]+q*x[:,None]+flow(p,T)*b*14
        c=EC*(1-x)[:,None]+col(10)*x[:,None];return p,c,l*tw*(1-x*.15)
    if T<0:
        k=int(math.ceil(-T-1e-9));k=min(max(k,1),10);t=T+k;c1=col(k)
        if k>1:
            A,B=target(k,T),target(k-1,T);x=np.clip((t-.36-.16*U2)/.46,0,1);x=x*x*(3-2*x);p=A*(1-x)[:,None]+B*x[:,None];p=carry(WAY[k],p,x,A,B,T);c=c1*(1-x)[:,None]+col(k-1)*x[:,None];m=1-.30*np.sin(np.pi*x)
        else:
            A=target(1,T);x=np.clip((t-.38-.10*U2)/.36,0,1);x=x**2.2;p=A*(1-x)[:,None]*np.array([1,1,1]);c=c1*np.ones((M,1));m=1.-.0*x
        l=(1+2.1*math.exp(-t/.11))*tw*m
        if k==1:l=l*(1-ss(.80,.88,t))                                                              # one breath of darkness
        g=np.ones(M);g[LIVE:]=.55*(1-float(ss(.16,.40,t)) if k==1 else 1);return p+C0,c*(1+.5*(U3[:,None]>.93)),l*g
    p,f=after(T);y=float(ss(11.5,12.,T));gg=float(ss(8.6,11.2,T));c0=np.where((U1<.45)[:,None],np.array([1.,.66,.26]),np.array([.62,.74,1.]));hue=np.stack([.60+.40*np.cos(TAU*(np.sqrt(U2)*.9+0.)-T*.8),.50+.30*np.cos(TAU*(np.sqrt(U2)*.9-.33)-T*.8),.72+.28*np.cos(TAU*(np.sqrt(U2)*.9-.62)-T*.8)],1);h=float(ss(1.4,3.2,T));c=c0*(1-h)+hue*h;c=c*(1-.6*gg)+np.array([.55,.60,1.])*.6*gg;c=c*(1-y)+np.array([1.,.58,.15])*y
    sh=sum(math.exp(-(T-t)/.10) for t in SHOVE if T>=t);l=(1+3.2*math.exp(-T/.16)+(1.1*knock(T) if T>.5 else 0)+1.3*sh)*tw*(1-.45*gg*(1-y))*np.exp(-np.maximum(f-.6,0)/1.5);g=np.ones(M);g[LIVE:]=.55;return p,c,l*g
# ------------------------------------------------ real fireworks: shells, comets and mines, on the half seconds
def shells():
    r=np.random.default_rng(6);o=[];kinds=['peony','chrys','gold','crackle'];CO=[(1.,.32,.22),(1.,.74,.30),(.36,1.,.55),(.34,.62,1.),(.80,.42,1.),(1.,.42,.72),(.75,.92,1.)]
    for t0,c,co in SH0:o.append((t0,c,60,'chrys',co))
    o+=[(0.,V(-165,150,-360),92,'gold',(1.,.70,.28)),(0.,V(165,150,-360),92,'gold',(1.,.70,.28)),(0.04,V(0,196,-380),118,'chrys',(1.,.80,.46))]
    for i,(t,s) in enumerate(KICK[1:]):                                                             # every kick is a shell; the hard ones are two
        for q in range(2 if s>.75 else 1):sd=(-1 if i%2 else 1)*(1 if q==0 else -1);o.append((t,V(sd*r.uniform(105,255),r.uniform(96,214),-r.uniform(300,420)),(48+24*s)*r.uniform(.9,1.1),kinds[int(r.integers(0,4))],CO[int(r.integers(0,7))]))
    o.append((8.0,V(0,176,-390),104,'chrys',(.62,.74,1.)))
    for t,x,z in zip(SHOVE,(-190,190,0),(-360,-360,-420)):o.append((t,V(x,150+(x==0)*62,z),82,'gold',(1.,.62,.22)))
    for x,y in((-255,196),(-120,226),(120,226),(255,196),(-320,120),(320,120)):o.append((LAND+.01,V(x,y,-400),r.uniform(74,96),'gold',(1.,.72,.34)))
    for i,(t,s) in enumerate(LATE):
        for sd in(-1,1):o.append((t,V(sd*(205+50*i),130+30*i,-380),70,'gold',(1.,.74,.40)))
    return o
SHELL=shells()
def fires(T):
    """all ordinary fire burning now: list of streaks, and the lamps they are"""
    o=[];lamp=[]
    for j,(t0,c,Rr,kd,co) in enumerate(SHELL):
        u=T-t0;live=dict(peony=2.1,chrys=2.7,gold=4.6,crackle=2.6)[kd]
        if t0>-1 and -1.1<u<0 and t0>.3:                                                            # the climb
            y=c[1]*(1-(u/1.1)**2);y2=c[1]*(1-((u-.06)/1.1)**2);o.append(np.array([[c[0]+(u*c[0]*.12),max(y,.3),c[2],c[0]+((u-.06)*c[0]*.12),max(y2,.3),c[2],.5,1.1,.66,.30,0]]))
        if u<0 or u>live:continue
        if j<3 and T<-10:keep=.25                                                                   # the living sparks do most of these
        else:keep=1.
        r=np.random.default_rng(500+j);m=int((520 if kd!='gold' else 460)*keep);d=r.normal(0,1,(m,3));d/=np.linalg.norm(d,axis=1)[:,None];sp=Rr*(.90+.10*r.random(m));k=dict(peony=2.6,chrys=2.2,gold=1.5,crackle=2.6)[kd];gv=dict(peony=5.,chrys=5.,gold=9.,crackle=4.)[kd]
        P_=lambda v:c+d*(sp*(1-np.exp(-k*np.maximum(v,0))))[:,None]-np.array([0,1.,0])*(gv*np.maximum(v,0)**1.55)[...,None] if np.ndim(v) else c+d*(sp*(1-math.exp(-k*max(v,0))))[:,None]-np.array([0,gv*max(v,0)**1.55,0])
        q=u/live;co=np.array(co);b=(1-q)**1.4*(1+3.5*math.exp(-u/.09));f=.75+.5*r.random(m)
        tr={'peony':1,'chrys':5,'gold':9,'crackle':2}[kd];dt={'peony':.05,'chrys':.07,'gold':.10,'crackle':.05}[kd]
        for i in range(tr):
            a,e=P_(u-i*dt),P_(u-(i+1)*dt);w=b*(1-i/tr)**1.5;c2=co if kd!='gold' else np.array([1.,.52+.2*(1-q),.14+.2*(1-q)]);tw=np.ones(m) if kd!='gold' else (.5+1.0*(r.random(m)<.6)*np.abs(np.sin(T*17+r.random(m)*60)));
            if kd=='crackle':tw=.4+2.6*(np.sin(T*31+r.random(m)*90)>.55)*(q>.35)
            o.append(np.concatenate([a,e,np.full((m,1),.62),c2[None]*(w*f*tw*(1.15 if i==0 else .8))[:,None],np.zeros((m,1))],1))
        lamp.append([*c,*(co*b*Rr*.011)])
    for t0 in[0.]+CLAP+[LAND]:                                                           # comets out of the water, nine places
        u=T-t0
        if 0<=u<2.0:
            for i in range(9):
                r=np.random.default_rng(int(t0*10)*9+i);x=(i-4)*52.;m=16;a=(r.random(m)-.5)*.9+(i-4)*.05*(1 if int(t0)%2 else -1);v=62+26*r.random(m);y=lambda w:np.stack([x+np.sin(a)*v*(1-np.exp(-1.1*w))/1.1,.4+np.cos(a)*v*(1-np.exp(-1.1*w))/1.1-4.9*w*w*.8,np.full(m,-300.)+0*a],1)
                for s in range(6):A_,E_=y(max(u-s*.05,0)),y(max(u-(s+1)*.05,0));o.append(np.concatenate([A_,E_,np.full((m,1),.5),np.tile(np.array([1.,.78,.46])*(1-u/2.)**1.3*(1-s/6.)*1.5,(m,1)),np.zeros((m,1))],1))
            lamp.append([0,14,-300,*(np.array([1.,.78,.46])*(1-u/2.)**1.5*1.2)])
    return (np.concatenate(o) if o else np.zeros((0,11))),lamp
# ------------------------------------------------ smoke, lit by whatever burns
STX=None
def puffs(T):
    r=np.random.default_rng(12);o=[]
    for j,(t0,c,Rr,kd,co) in enumerate(SHELL):
        a=r.random((7,6));u=T-t0
        if u<.05:continue
        for q in a:dr=V((q[0]-.5)*Rr*1.3,(q[1]-.62)*Rr*1.1,(q[2]-.5)*30);p=c+dr*(1-math.exp(-u*1.6))+V(5.5*u,-.6*u+1.2*math.sin(j+u*.3),0);o.append([*p,Rr*(.34+.30*q[3])*(1+.16*u),q[4]*6+u*.04*(q[5]-.5),j+int(q[5]*8),0,0,0,min(u*2,1)*.50*math.exp(-u/9.),0,0])
    for i in range(26):                                                                             # what drifts low over the water
        q=r.random(6);u=max(T,0);o.append([(q[0]-.5)*620+4*T,5+13*q[1],-300-70*q[2],26+34*q[3],q[4]*6+T*.02,i,0,0,0,.10+.26*min(u/3.,1)*q[5],0,0])
    return np.array(o,np.float32).reshape(-1,12)
# ------------------------------------------------ one moment
LN=np.random.default_rng(9);LP=np.stack([LN.uniform(-95,95,240),np.zeros(240),-LN.uniform(26,170,240)],1);LT=np.concatenate([LN.uniform(1.0,6.,120),LN.uniform(9.,16.,120)]);LY=LN.uniform(0,TAU,240)
class Show:
    """how bright the finale is at second T after midnight: for the camera's eye"""
    def light(s,T):_,lamp=fires(T);_,c,l=sparks(T);p=(c*l[:,None]).mean(0);return p,lamp
    def lum(s,T):
        k=round(T*FPS)
        if k not in s.ex:p,lamp=s.light(T);s.ex[k]=float(p@V(.3,.6,.1))*1.0+sum(float(V(*q[3:])@V(.3,.6,.1)) for q in lamp)*.32
        return s.ex[k]
