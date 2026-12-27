# the acts.  each one is a place, a camera and what the song does to it.   T: seconds of the song
def ev(L,a,b):return [float(t) for t in L[:,0] if a<=t<b]
Rn=np.random.default_rng(61)
# ================================================= 1  stillness.  every note of the little tune is a star that falls on the water
N1=[t for t in ev(NO,0,6.5)];P1_=np.array([[(-1)**i*(.5+.42*(i%5)),0,-1.5-9.5*((i*.381)%1)] for i in range(len(N1))])
def poke1(w,t,dt):
    for q,p_ in zip(N1,P1_):
        if hit(q,t,dt):w.drop(p_[0],p_[2],.075,-.010)
@act(0,6.65,(((-9,-15,20,1536,.75),poke1)))
def still(T):
    e=T/6.65;return dict(cam=cam_((0,1.25-.15*e,5.2-1.2*e),(0,.35+.35*e,-8),50,T,.7),parts=fallen(T,N1,P1_),fade=float(ss(0,1.2,T)),amp=.0008,expo=6.8,gstar=1.3,caus=.02,wheel=.0015*T)
# ================================================= 2  the truck: it only starts things
AZ=lambda t:-150+155*np.clip((np.asarray(t)-6.4)/5.55,0,1.2)**1.12
arr=lambda t:np.stack([5.4+0*np.asarray(t),AZ(t)],1);arry=lambda t:np.full(np.shape(t),math.pi/2);SA=tyres(arr,arry,7.,12.6,1500,21)
@act(6.65,11.95,(((-14,-30,36,1536,1.15),wake(arr,arry,SA),.2)))
def arrive(T):
    z=float(AZ(T));e=ss(6.65,11.95,T);k=hitk(T,d=.14);return dict(cam=cam_((.2,.82,4.4),(mix(1.9,4.4,ss(10,11.9,T)),mix(1.0,1.15,e),mix(-9,-2.4,ss(10.6,11.95,T))),mix(36,50,ss(9.6,11.9,T)),T,1.),truck=tr(arr,arry,T,spin=z/.47,lamps=1.+.9*k),parts=np.concatenate([spray(SA,T,.12),np.array([[5.4+s,.98+h_,z+2.62,5.4+s,.98+h_,z+2.62,.10,9*(.5+k),8*(.5+k),6.4*(.5+k),0] for s,h_ in((-.62,0),(.62,0),(-.45,1.62),(-.15,1.62),(.15,1.62),(.45,1.62))])*np.array([1]*6+[max(1.,abs(z-4)*.028)]+[1]*4)]),focus=max(4.,abs(z-4)),K=0,tss=3,amp=.0012)
RATE=lambda T:.040+(.62*math.exp(-(T-11.95)/.17) if T>11.95 else .62)
SLOW=lambda T:30+.040*(T-11.95)+(.62*.17*(1-math.exp(-(T-11.95)/.17)) if T>11.95 else .62*(T-11.95))
lin=lambda t:np.stack([12.*(np.asarray(t)-30),0*np.asarray(t)],1);liny=lambda t:np.zeros(np.shape(t));SS=tyres(lin,liny,28.,32.,5200,22,1.25)
@act(11.95,15.95,(((-20,-16,40,2048,.16),lambda w,t,dt:wake(lin,liny,am=min(1.,RATE(t)*2.2))(w,SLOW(t),dt*RATE(t)),1.5)))
def slow(T):
    s=SLOW(T);x=float(lin(np.array([s]))[0,0]);e=ss(11.95,15.95,T);n=hitk(T,NO,.16);return dict(cam=cam_((x-mix(4.6,5.4,e),mix(.42,.72,e),mix(3.1,4.6,e)),(x-mix(1.7,3.2,e),mix(.62,1.15,e),.5),mix(36,40,e),T,.35),truck=dict(x=x,z=0.,yaw=0.,spin=x/.47,steer=0.,lamps=1.,beam=.075,pitch=.01),parts=spray(SS,s,.05+.75*float(ss(12.3,15.9,T)),.0015+.009*max(0.,RATE(T)-.04),1.1,warm=.22),focus=mix(3.9,5.2,e),K=46.,tss=3,expo=6.6+.5*n)
# ================================================= 3  every blow of the drums: drops open into lanterns, and we go up with them
E3=sorted([(t,3) for t in ev(KI,15.9,31.5)]+[(t,2) for t in ev(CL,15.9,31.5)]+[(t,1) for t in ev(TI,15.9,31.5)]);T3=np.concatenate([np.full(c,t) for t,c in E3]);n3=len(T3);k3=np.arange(n3);VT=8.6
go=lambda t:np.stack([VT*(np.asarray(t)-19.),0*np.asarray(t)],1);SG=tyres(go,liny,14.6,24.4,2300,23,1.06);TOP=.40
b3=np.stack([VT*(T3-TOP-19.)-1.81,np.full(n3,.22),np.where(k3%2,.9,-.9)],1);v3=np.stack([VT*.26-Rn.uniform(0,1.6,n3),Rn.uniform(3.2,4.7,n3),np.where(k3%2,1,-1)*Rn.uniform(.5,2.5,n3)],1);ph3=Rn.uniform(0,TAU,(6,n3));ya3=Rn.uniform(-.42,.42,n3);sz3=Rn.uniform(.94,1.08,n3)
def born3(T,lift=.95):
    k=k3[T3-TOP<=T]
    if not len(k):k=k3[:1]
    t=T-(T3[k]-TOP);u=np.maximum(T-T3[k],0);w=np.minimum(np.maximum(t,0),TOP);p_=b3[k]+v3[k]*w[:,None];p_[:,1]-=4.9*w*w;e=(1-np.exp(-u*2.6))/2.6;p_[:,0]+=v3[k][:,0]*e+.10*u*np.sin(ph3[4][k]);p_[:,2]+=v3[k][:,2]*e+.22*u*np.sin(ph3[5][k]);p_[:,1]+=(v3[k][:,1]-9.8*TOP)*e*.6+lift*np.maximum(u-.10,0)**1.32;p_[:,1]=np.maximum(p_[:,1],.05);s=sz3[k]*(.045+.955*ss(0,.62,u)*(1+.10*np.sin(np.pi*np.clip(u/.9,0,1))))
    A=lantern_rows(p_,yaw=2.6+ya3[k]*1.6+.12*u+3.*np.exp(-u*3),size=s,fire=np.where(u>0,1+1.9*np.exp(-u/.24),.9)*(.9+.14*hitk(T)),flick=np.sin(T*9+k*1.7)*.6,seed=k*.618%1,tilt=(.05*np.sin(T*1.3+ph3[0][k])+.9*np.exp(-u*4.5)*np.sin(ph3[2][k]),.05*np.sin(T*1.1+ph3[1][k])+.9*np.exp(-u*4.5)*np.cos(ph3[2][k])),fade=np.where(t>0,1.,0.),moonk=ss(.25,.7,u),up=(.010,.009,.026));return dict(A=A,Ad=(k*5+2)%365,U=mirror(A),Ud=(k*5+2)%365)
@act(15.95,23.95,(((-44,-45,90,2048,1.25),wake(go,liny,SG),1.)))
def lift(T):
    x=float(go(np.array([T]))[0,0]);e=float(ss(18.2,23.95,T));f=float(ss(15.95,17.5,T));x0=x+mix(5.2,7.2,f);xe=mix(x0,VT*(20.4-19.)+4,e);eye=(xe,mix(mix(.70,1.2,f),9.2,e**1.25),mix(mix(5.0,8.6,f),17.5,e));at_=(mix(x-mix(2.2,4.,f),xe-15,e),mix(mix(1.0,1.9,f),12.2,e),mix(-.4,-7.,e));return dict(cam=cam_(eye,at_,mix(44,54,e),T,.9),focus=mix(9.,20.,e),K=26.,truck=tr(go,liny,T,spin=x/.47),parts=spray(SG,T,.20),tss=3,expo=6.2+.25*hitk(T),**born3(T))
# from high above: a small truck drawing with light
cur=lambda t:(lambda a:np.stack([26*np.sin(a)*(1+.18*np.sin(a*2)),-6+19*np.cos(a*1.31)],1))((np.asarray(t)-20.)*.62)
def cury(t):d=cur(np.asarray(t)+.01)-cur(t);return np.arctan2(d[:,1],d[:,0])
SC=tyres(cur,cury,22.,28.6,2600,24);E5=np.concatenate([np.full(2+(i%2),t) for i,t in enumerate(sorted(ev(KI,14,28)+ev(CL,14,28)+ev(TI,14,28)))]);q5=np.random.default_rng(5);P5=cur(E5)+q5.normal(0,.7,(len(E5),2));H5=q5.uniform(.85,1.35,len(E5));EMB=np.linspace(12.,28.,2600);PE=cur(EMB)+q5.normal(0,.35,(2600,2))
@act(23.95,27.95,(((-40,-40,80,2048,1.4),wake(cur,cury),2.)))
def above(T):
    k=np.nonzero(E5<=T)[0];u=T-E5[k];y=.4+3.1*np.maximum(u,0)**1.22*H5[k];p_=np.stack([P5[k,0]+.5*np.sin(u*.8+k),y,P5[k,1]+.5*np.cos(u*.7+k)],1);A,U_,d=lanterns(p_,k*1.3+.3*T,1.15*np.clip(u/.5,.1,1),1.05*(1+1.5*np.exp(-np.maximum(u,0)/.25))*(1+.12*hitk(T)),T,k);m=EMB<=T;g=np.exp(-(T-EMB[m])/3.4);em=np.concatenate([PE[m][:,:1],np.full((m.sum(),1),.03),PE[m][:,1:],PE[m][:,:1]+.10,np.full((m.sum(),1),.03),PE[m][:,1:],np.full((m.sum(),1),.055),np.array([[1.4,.66,.20]])*g[:,None],np.zeros((m.sum(),1))],1)
    e=(T-23.95)/4;ro=.10*e;return dict(cam=cam_((3*math.sin(ro*6),mix(50,58,e),10-2*e),(0,0,-5),50,T,.5,ro),truck=tr(cur,cury,T,spin=T*18),parts=np.concatenate([em,spray(SC,T,.4,.016,1.7)]),focus=52.,K=30.,A=A,Ad=d,U=U_,Ud=d,tss=3,r0=.42,gstar=.8,expo=6.6,lampk=.12)
# among them
q6=np.random.default_rng(66);n6=210;P6=np.stack([q6.uniform(-46,46,n6),q6.uniform(-6,46,n6),-q6.uniform(0,95,n6)],1);P6[:9]=[(-2.2,21.,-5.),(2.7,19.4,-7.),(-5.2,24.5,-9.),(4.8,26.,-11.),(.6,17.,-12.),(-8,19,-13),(7.8,21,-15),(-1.5,27,-17),(3.,29,-21)];V6=q6.uniform(.7,1.25,n6)
def field(T,t0,rise=.85,gain=1.,extra=0.):
    p_=P6.copy();p_[:,1]+=rise*V6*(T-t0);p_[:,0]+=.4*np.sin(T*.5+P6[:,2]);A,U_,d=lanterns(p_,P6[:,0]*.7+.12*T*np.sign(P6[:,0]+.1)+1.57,np.where(np.arange(n6)<9,1.,1.15),gain*(1.+.16*hitk(T)+extra),T,np.arange(n6));k=p_[:,1]>0;return dict(A=A[k],Ad=d[k],U=U_[k],Ud=d[k])
@act(27.95,31.95)
def among(T):e=(T-27.95)/4;return dict(cam=cam_((mix(-1.2,1.4,e),mix(20.6,24.2,e),0),(mix(.8,-.6,e),mix(22.6,26.4,e),-12),42,T,.8,mix(-.03,.03,e)),focus=mix(5.2,8.5,ss(.1,.9,e)),K=60.,gstar=1.2,**field(T,27.95))
# ================================================= 4  something calls, from under the mirror
under=[(-130,-10,-48),(-76,-9,-40),(-24,-8.4,-33),(24,-8.2,-32),(72,-9,-40),(130,-11,-56)]
def glint(T,calls,at_):
    o=[]
    for t in calls:
        for d_ in(0,.35,.7):o.append(ring_glow(at_(t)[0],at_(t)[2],t+d_,T,(.10,.24,.34),110,5.))
    return np.concatenate(o)
def ph(x,z):return lambda t:(x,0,z)
@act(31.95,39.95,(((-50,-86,100,2048,3.2),lambda w,t,dt:[w.drop(-8,-38,1.1,-.05) for q in(32.47,35.0) if hit(q,t,dt)],.3)))
def call(T):
    w=whale(T,under,mix(28,82,(T-31.95)/8),2.05,STROKE(T),amp=.9,glow=1.5+1.2*float(ss(34.6,35.2,T)*ss(36.6,35.8,T)),wave=mix(-6,16,((T-35)%2.2)/2.2),fade=float(ss(33.6,35.4,T)),lit=.6);e=(T-31.95)/8;return dict(cam=cam_((mix(-3,3,e),mix(4.6,7.2,e),18),(mix(-3,4,e),mix(1.2,-3.6,ss(.1,.7,e)),-34),54,T,.7),whales=[w],parts=glint(T,(32.47,35.0),ph(-8,-38)),deep=(.003,.007,.022,.055),r0=mix(.5,.40,ss(33,36,T)),amp=.0012,focus=40,K=8.,gstar=1.1,**field(T,20.,.85,1.-.25*float(ss(32,36,T))))
top=[(14,-6.5,70),(8,-6.,36),(0,-5.5,8),(-4,-5.5,-22),(-2,-7,-60),(4,-9,-100)]
@act(39.95,43.95,(((-40,-44,80,2048,3.),lambda w,t,dt:[w.drop(-1,z_,1.4,a_) for q,z_,a_ in((40.47,-2,-.05),(42.65,14,-.12)) if hit(q,t,dt)],.3)))
def beneath(T):
    e=(T-39.95)/4;w=whale(T,top,mix(34.,62.,e),1.9,STROKE(T)+.8,glow=1.9,wave=mix(-6,18,((T-40.4)%2.)/2.),lit=.5,hue=(.55,.50,1.,.35,.75,1.));F_=field(T,26.,.5,.8);k=F_['A'][:,1]<24;q=dict(F_,A=F_['A'][k],Ad=F_['Ad'][k]);return dict(cam=cam_((2,31,8),(0,0,-6),50,T,.5,.12*e),whales=[w],parts=np.concatenate([glint(T,(40.47,),ph(-1,-2)),glint(T,(42.65,),ph(-1,14))]),deep=(.002,.006,.020,.05),r0=.46,floor=.30,gstar=1.,gsky=.8,focus=33,K=22.,expo=6.8,**q)
# ================================================= 5  hush.  a note: a lantern folds itself into a bird
N5=[t for t in ev(NO,43.95,47.3)];n5=min(len(N5),14);P55=np.array([[(-1)**i*(.7+.62*(i%7)),1.6+.55*((i*.618)%1)*3,-3.2-1.05*i] for i in range(n5)]);D5=np.random.default_rng(2).normal(0,1,(n5,3))*[1.,.2,.6]+[0,2.2,-2.6]
@act(43.95,47.95,(((-9,-16,18,1024,.8),lambda w,t,dt:[w.drop(P55[i][0],P55[i][2],.12,-.006) for i in range(n5) if hit(N5[i],t,dt)],.3)))
def fold(T):
    k=np.arange(n5);t=np.array(N5[:n5]);u=T-t;s=np.where(u<0,1.,np.maximum(1-u/.34,0));p_=P55+np.stack([.05*np.sin(T+k),.06*np.sin(T*.8+k),0*k],1);m=s>.02;A,U_,d=lanterns(p_[m],1.57+.25*np.sin(k*2.)[m],s[m]*.95,(.62+2.2*np.exp(-np.maximum(u,0)/.12)*(u>-.03))[m],T,k[m]);b=u>.06;v=D5[b]*(1+.8*np.minimum(u[b],1)[:,None])+[0,0,0];q=p_[b]+V(0,.45,0)+D5[b]*u[b][:,None]*.75+V(0,.35,0)*(u[b]**2)[:,None];B_=birds(q,v,T*TAU*3.1+k[b]*1.7,.72*np.minimum(u[b]/.25,1),V(.62,.38,.16),T) if b.any() else np.zeros((0,11))
    return dict(cam=cam_((0,1.7,3.6),(0,2.05+.25*(T-43.95)/4,-6),46,T,.6),A=A,Ad=d,U=U_,Ud=d,parts=B_,lights=[[*x,.20,.11,.04] for x in q],focus=8.5,K=34.,expo=6.6,gstar=1.2)
# ================================================= 6  the birds
FL=Flock(2700,4);FL2=Flock(1500,8);bcol=lambda n,k:(lambda r:np.where(r.random(n)[:,None]<.62,np.array([[.200,.112,.040]]),np.array([[.105,.100,.120]]))*(.35+1.1*r.random(n)[:,None]**2+2.6*(r.random(n)[:,None]>.94)))(np.random.default_rng(k))
C1=bcol(2700,1);C2=bcol(1500,2)
def soft(T):return sum(hitk(T+.05-.035*j,d=.30) for j in range(5))/5                               # the same blow, but nothing with wings can jump
def flockq(F_,C_,T,way,size,bs,kick=.15,**k):
    q,v,f=F_.fly(T,way,size,**k);m=np.asarray(way(T));return m+(q-m)*(1+kick*soft(T)),v,f
def flock_lights(p_,w=.9,c=(1.,.66,.30),m=14):
    i=np.linspace(0,len(p_)-1,m).astype(int);return [[*p_[j],*(np.array(c)*w)] for j in i]
w10=lambda T:V(-34+9.*(T-47.95),mix(-5,30,ss(47.8,50.4,T))+5*math.sin(T*.9),-62-12*math.sin(T*.55))
s10=lambda T:np.array([mix(5,34,ss(47.9,50.6,T)),mix(3,14,ss(47.9,50.6,T)),mix(5,24,ss(47.9,50.6,T))])*(1+.16*math.sin(T*1.7))
@act(47.95,55.95,(((-60,-110,120,2048,2.2),lambda w,t,dt:[w.drop(w10(t)[0],w10(t)[2],1.3,-.05) for q in KI[:,0] if 47.9<q<56 and hit(q,t,dt)],.2)))
def murmur(T):
    p_,v,f=flockq(FL,C1,T,w10,s10,1.);k=p_[:,1]>.4;e=(T-47.95)/8;m=w10(T);return dict(cam=cam_((mix(-6,8,e),2.6,14),(m[0]*.55,mix(9,17,ss(0,.35,e)),-60),mix(50,56,e),T,.9),parts=birds(p_[k],v[k],f[k],1.25,C1[k]*(1+.8*hitk(T))*(.40+.60*float(ss(48.,50.3,T))),T),lights=flock_lights(p_,7.),gstar=1.1,expo=6.6,**{a:b[:60] for a,b in field(T,30.,.3,.8).items()})
w11=lambda T:V(-60+13*(T-55),26+3*math.sin(T*.7),-50-8*math.sin(T*.5))
@act(55.95,59.95)
def inside(T):
    p_,v,f=flockq(FL,C1,T,w11,lambda t:np.array([32.,14.,28.]),1.,.045,spin=.10,wind=.45);m=w11(T);eye=m+V(-9,-1.5,19);return dict(cam=cam_(eye,m+V(9,1.4,-3),52,T,1.2,.07*math.sin(T*.9)),parts=shy(birds(p_,v,f,.95,C1*(.85+.7*hitk(T)),T),eye),lights=flock_lights(p_,3.),focus=15,K=46.,gstar=1.,expo=6.6)
FALL=(63.15,63.45,63.64)
def w12(T):return V(0,mix(24,-18.0,ss(62.5,64.05,T)**1.6),-52)
@act(59.95,63.95,(((-50,-102,100,2048,2.6),lambda w,t,dt:[w.drop(x_,-52+z_,1.8,-.16) for q,x_,z_ in zip(FALL,(8,-5,3),(2,3,5)) if hit(q,t,dt)],.2)))
def storm(T):
    tt_=T-59.95;sp=(1.15*tt_+.20*tt_*tt_+4.)/T;p_,v,f=flockq(FL,C1,T,w12,lambda t:np.array([mix(22,11,ss(60,62.8,t)),mix(12,21,ss(60,62.8,t))*mix(1,.62,ss(62.9,63.8,t)),mix(18,11,ss(60,62.8,t))]),1.,.07,spin=sp,wind=.8);k=p_[:,1]>.2;e=(T-59.95)/4;o=[birds(p_[k],v[k],f[k],1.2,C1[k]*(.72+.75*hitk(T)),T)]
    for t,x_,z_ in zip(FALL,(8,-5,3),(2,3,5)):o.append(splash(T,t,V(x_,0,-52+z_),2600,11.,int(t*100),(.62,.50,.46),.12,1.5))
    return dict(cam=cam_((mix(-7,7,e),2.2,mix(0,-6,e)),(0,mix(19,8,ss(62.6,63.7,T)),-52),58,T,1.2+.5*hitk(T)),parts=np.concatenate(o),lights=flock_lights(p_,7.),expo=6.6)
# ================================================= 7  sudden clean: the sky is played like keys
N7=[t for t in ev(NO,63.9,67.95)];X7=np.array([(170-24*(i%9)-46*(i//9)) for i in range(len(N7))],float)
@act(63.95,67.95,(((-60,-120,120,1024,2.),lambda w,t,dt:None,.1)))
def keys_(T):
    def k(x):
        f=np.zeros_like(x)
        for t,x_ in zip(N7,X7):
            u=T-t
            if u>-.02:f+=np.exp(-((x-x_)/7.5)**2)*(1.5*math.exp(-max(u,0)/.16)+.55*math.exp(-max(u,0)/1.1))
        return f
    e=(T-63.95)/4;return dict(cam=cam_((0,2.2,4),(0,17,-60),58,T,.5),aurora=[curtain(T,-300,-260,260,34,150,.30,1,3000,.12,k)],lights=[[x_,80,-300,*(np.array([400.,1300.,900.])*math.exp(-max(T-t,0)/.3)*(T>t-.02))] for t,x_ in zip(N7,X7)],gsky=.5,gstar=1.3,wheel=.004*T,expo=6.4)
@act(67.95,75.95)
def dance(T):
    e=(T-67.95)/8;k=hitk(T,d=.30);p_=.050+.062*k+.05*lvl('all',T);h=1+.22*k;b=float(ss(72.95,73.3,T)*ss(74.6,74.4,T));return dict(cam=cam_((0,2.2,4),(mix(-18,16,e),21,-60),62,T,.8),aurora=[curtain(T,-340,-420,420,40,190*h,p_*1.3,1),curtain(T+4,-250,-340,340,62,150*h,p_*.95,2),curtain(T*1.1+9,-420,-520,520,86,240*h,p_*.6,3)],lights=[[x_,90,-300,*(np.array([500.,1700.,1150.])*(p_*9)*(1-.6*b))] for x_ in(-180,-60,60,180)],wheel=.02*(T-67.95)+.5*max(0,(T-67.95)/8)**2*.35,trail=(.02+.13*e,46),gstar=1.25,gsky=.55,expo=6.2)
# ================================================= 8  a clean pool; she comes to see
N8=[76.46,77.46]+[t for t in ev(NO,78.7,79.95)];P8=np.array([[.6,0,-5.],[-1.4,0,-8.]]+[[(-1)**i*.55+.2*i-.6,0,-11.+1.25*i] for i in range(20)])[:len(N8)]
@act(75.95,79.95,(((-10,-18,20,1536,.85),lambda w,t,dt:[w.drop(p_[0],p_[2],.09,-.012) for q,p_ in zip(N8,P8) if hit(q,t,dt)],.1)))
def pool(T):
    e=(T-75.95)/4;w=whale(T,[(-60,-8,-34),(-24,-7,-22),(6,-6.4,-15),(34,-6.6,-15),(80,-8,-26)],mix(33,61,e),1.3,STROKE(T),glow=1.3,fade=float(ss(76.4,78.8,T)),lit=.4,wave=mix(-5,14,((T-76)%2.)/2.));return dict(cam=cam_((0,1.75,4.4),(0,.1,-7),50,T,.6),parts=fallen(T,N8,P8,(.16,.40,.36)),whales=[w],deep=(.003,.010,.022,.06),r0=.42,aurora=[curtain(T,-340,-420,420,40,150,.030,1)],amp=.0007,expo=6.8,gstar=1.3,wheel=.35)
# ---- twice she breathes; then she does not come down again
SW=[(-130,-8,-60),(-92,-6.5,-54),(-60,-4.6,-48),(-30,-1.3,-43),(-15,-3.8,-42),(0,-1.2,-42),(18,-8,-46),(40,-18,-56),(70,-30,-70)]
def swq(T):return whale(T,SW,mix(53.5,88,(T-79.95)/7.2),1.75,STROKE(T),glow=1.15,wave=mix(-6,18,((T-80.47)%4.)/2.6),lit=1.,mirror=.8)
_sw={}
def bpos(t):
    if t not in _sw:_sw[t]=nose(swq(t))+V(0,.2,0)
    return _sw[t]
@act(79.95,87.1,(((-55,-105,110,2048,2.6),lambda w,t,dt:[w.drop(*(lambda p_:(p_[0],p_[2]))(nose(swq(t))),1.5,-.010) if q_ else None for q_ in [int(t*30)%6==0 and dt>0]],.1)))
def visit(T):
    w=swq(T);e=(T-79.95)/7.15;o=[];pf=[]
    for t in(80.47,84.47):b,p_=blow(T,t,bpos(t),seed=int(t));o.append(b);pf+=p_
    m=w['V'][:,:3].mean(0);return dict(cam=cam_((mix(-10,4,e),2.3,mix(4,8,e)),(mix(-24,2,e)*.8,4.6,-46),mix(46,50,e),T,.8),whales=[w],parts=np.concatenate(o),puffs=pf,aurora=[curtain(T,-340,-420,420,40,170,.045+.04*hitk(T),1)],deep=(.003,.008,.022,.09),lights=[[m[0],24,-40,30.,60.,64.],[m[0]-20,14,-20,26.,18.,10.]],r0=.42,rough=.004,expo=6.5,wheel=.35,**{a:b[:70] for a,b in field(T,66.,.35,.95).items()})
BR=[(-58,-40,-62),(-36,-27,-58),(-19,-12,-55),(-7,4,-53),(3,20,-52),(16,34,-52),(36,44,-54),(66,49,-60),(110,50,-72)]
BD=lambda T:np.interp(T,[86.6,87.15,87.30,87.45,87.60,87.64,88.2,89.2,90.6,92.5],[11.,15.5,19.,21.,24.5,26.,34.,42.,48.5,54.])
from scipy.interpolate import PchipInterpolator as _P
BDS=_P([86.4,87.0,87.4,87.9,88.6,89.6,90.8,92.2],[8.,12.,18.,28.,38.,46.,52.,57.5])
@act(87.1,91.95,(((-60,-115,120,2048,3.4),lambda w,t,dt:[w.drop(-10+q_*2,-53.5,2.6,-.22) for q_,q in enumerate((87.40,87.66,87.9)) if hit(q,t,dt)]+[w.drop(-10+Rn.uniform(-9,9),-53.5+Rn.uniform(-7,7),.5,-.03) for _ in range(3) if 88.3<t<90.8],.1)))
def breach(T):
    w=whale(T,BR,float(BDS(T)),2.05,STROKE(T)+1.4,amp=mix(1.25,.7,ss(88,90,T)),roll=mix(0,-38,ss(87.6,90.5,T)),glow=1.15,wave=mix(-6,20,ss(87.6,89.6,T)),lit=1.1,wings=1.2);m=w['V'][:,:3];h=nose(w,-3.);c=V(-9,0,-53.5);o=[splash(T,87.42,c,3600,13,1,(.46,.56,.80),.10,1.7,.085),splash(T,87.70,c,4200,19,2,(.46,.56,.80),.14,1.9,.09),splash(T,88.05,c+V(-4,0,0),3000,10,3,(.46,.56,.80),.0,2.2,.08)];g=np.random.default_rng(12)
    if T>87.7:                                                                                      # water that runs off her
        n=2600;t0=87.7+g.random(n)**1.4*2.6;u=T-t0;k=(u>0)&(u<2.2);ix=g.integers(0,len(m),n)
        if k.any():p_=m[ix[k]]-V(0,1,0)*(4.9*u[k]**2)[:,None]+V(-3.,0,0)*u[k][:,None];q_=p_+V(0,1,0)*(9.8*u[k]*.02)[:,None];s_=p_[:,1]>0;o.append(np.concatenate([p_,q_,np.full((k.sum(),1),.06),np.tile([[.40,.50,.72]],(k.sum(),1)),np.full((k.sum(),1),.3)],1)[s_])
    pf=[[c[0]+dx,3.+4*(T-t),c[2]+dz,5+7*(T-t),dx,i,.040,.052,.090,.60*math.exp(-(T-t)/1.3)*(T>t),0,0] for i,(t,dx,dz) in enumerate([(87.45,-3,2),(87.5,4,0),(87.7,0,3),(87.75,-6,-2),(88.05,6,2),(88.1,-2,0)]) if T>t]
    e=float(ss(87.1,90.2,T));return dict(cam=cam_((-4,1.5,mix(4,2,e)),(mix(-9,h[0]*.72,e),mix(4.5,max(h[1]*.80,4.5),ss(87.3,89.4,T)),-53),mix(54,62,e),T,.9+1.6*hitk(T,d=.3)),whales=[w],parts=np.concatenate(o),puffs=pf,aurora=[curtain(T,-340,-420,420,40,170,.05,1)],lights=[[m[:,0].mean()-14,30,-26,60.,72.,84.],[-9,5,-44,34.,30.,40.]],deep=(.004,.008,.022,.09),r0=.45,rough=.015,expo=6.6,wheel=.35,**{a:b[:80] for a,b in field(T,72.,.35,1.).items()})
# ================================================= 9  she swims in the sky
def lc_(q=(.02,.017,.03)):return np.array(q,np.float32)
HOME=V(-6.5,0,-15.);home=dict(x=-12.5,z=-19.5,yaw=.55,spin=0.,steer=.15,lamps=.55,beam=.03)
def withfam(T,q,up=lambda f:0.,lc=(.05,.04,.07)):
    q['after']=lambda B,c:people(B,c,T,HOME,lc_(lc),up);q['afterU']=lambda B,c:people(B,c,T,HOME,lc_(lc),up,True);q.setdefault('truck',home);return q
OV=[(92,40,-86),(58,34,-66),(26,29,-52),(-4,27,-46),(-36,30,-50),(-72,38,-66),(-110,48,-90)]
@act(91.95,95.95)
def overhead(T):
    e=(T-91.95)/4;w=whale(T,OV,mix(30,54,e),2.2,STROKE(T)+.6,amp=.85,roll=10,glow=1.2,wave=mix(-6,16,ss(92.2,95.4,T)),lit=1.3,breath=.5);m=w['V'][:,:3].mean(0);return withfam(T,dict(cam=cam_((1.5,1.55,2.),(mix(4,-6,e),mix(14.5,15.5,e),-40),62,T,.8),whales=[w],lights=[[m[0],8,-36,30.,20.,12.],[m[0]+16,20,-30,24.,17.,10.]],tss=3,gstar=1.3,wheel=.38,expo=6.6,rough=.008,**field(T,84.,.35,1.)))
ORB=lambda T,r,y,a0,z0=-74,w_=.42,k=1.:[(r*math.cos(a0+s*.35),y+5*math.sin(a0*1.3+s*.5),z0+r*.62*math.sin(a0+s*.35)) for s in range(0,24)]
def dancers(T,cam,seed=0):
    w=whale(T,ORB(T,44,34,-.6),mix(26,96,(T-95.95)/8),2.1,STROKE(T)*1.,amp=1.05,roll=22,glow=1.25+.4*hitk(T),wave=mix(-6,18,((T-95.95)%2)/1.6),lit=1.2);m=w['V'][:,:3].mean(0);way=lambda t:whale_mid(t);p_,v,f=flockq(FL2,C2,T,lambda t:m,lambda t:np.array([38.,17.,32.]),1.,.09,spin=.8,wind=.8);k=np.arange(150);a=k/150*TAU*3+T*.22;r=40+16*(k%3)+4*soft(T);q=np.stack([r*np.cos(a),18+9*(k%3)+3*np.sin(a*3+T),-74+r*.62*np.sin(a)],1);A,U_,d=lanterns(q,a+1.57,1.7,1.0+.55*hitk(T),T,k);P_,L_=bursts(T,[(t,V(s*(52+14*(i%3)),52+9*(i%4),-120)) for i,(t,s) in enumerate(zip(ev(KI,95.9,104),[1,-1]*40))],15.)
    return dict(whales=[w],parts=np.concatenate([birds(p_,v,f,1.2,C2*(1.2+.8*hitk(T)),T),P_]),lights=flock_lights(p_,4.,m=8)+L_,A=A,Ad=d,U=U_,Ud=d,aurora=[curtain(T,-360,-460,460,50,200*(1+.2*hitk(T)),.055+.055*hitk(T),1),curtain(T+7,-440,-560,560,90,220,.035+.03*hitk(T),4)],expo=6.2,wheel=.4+.012*(T-96),rough=.012,cam=cam)
def whale_mid(t):return V(0,0,0)
@act(95.95,99.95)
def all1(T):e=(T-95.95)/4;return dancers(T,cam_((mix(-9,3,e),2.4,2),(mix(6,-4,e),25,-74),64,T,.9))
@act(99.95,103.95)
def all2(T):e=(T-99.95)/4;return dancers(T,cam_((mix(34,20,e),mix(20,30,e),mix(-10,-4,e)),(0,31,-76),58,T,.9,mix(.05,-.04,e)))
# up, a breath, and down: the sea stands up
UP=[(-70,34,-70),(-46,46,-70),(-22,62,-70),(-4,80,-70),(10,92,-70),(20,88,-70),(22,66,-70),(20,36,-70),(18,4,-70),(16,-40,-70),(14,-90,-70)]
UDS=_P([103.5,105.,105.9,106.5,107.0,107.45,107.75,107.97,108.3,109.2],[22.,34.,41.5,46.5,53.,65.,79.,93.2,110.,126.])
def leaning(T):return whale(T,UP,float(UDS(T)),2.05,STROKE(T)+.4,amp=mix(.8,.35,ss(105,107,T)),glow=1.2+.6*float(ss(106.5,107.4,T)),wave=mix(-6,18,((T-104)%2.)/2.),lit=1.1,wings=.8)
@act(103.95,107.45)
def lean(T):
    e=(T-103.95)/3.5;w=leaning(T);F_=field(T,96.,.35,1-.55*float(ss(104,107.3,T)));h=nose(w,-3.);return withfam(T,dict(cam=cam_((1.5,1.5,3.),(mix(-6,5,e),mix(20,30,ss(0,.6,e))-2*float(ss(.85,1,e)),-50),mix(60,64,e),T,.7),whales=[w],aurora=[curtain(T,-360,-460,460,50,200,.055*(1-.75*e),1)],lights=[[0,30,-46,50.,44.,40.],[10,60,-50,40.,38.,44.]],tss=3,gstar=1.2,expo=6.5,wheel=.45,rough=.010,**F_),lambda f:0.)
CR=V(17.5,0,-70)
def ring(c,t,T,col,v,n=260):
    """light that runs out over the water from where she went in"""
    u=T-t
    if not 0<u<2.4:return np.zeros((0,11))
    a=np.arange(n)/n*TAU;r=2+v*(1-math.exp(-u*1.1))/1.1*(1+.012*np.sin(a*9+t*40));p=np.stack([c[0]+r*np.cos(a),np.full(n,.06),c[2]+r*np.sin(a)],1);b=math.exp(-u/.55)*np.minimum(1,2/(.02*r+.8));return np.concatenate([p,np.roll(p,-1,0),np.full((n,1),.09+.10*u),np.array([col])*b[:,None]*.5,np.zeros((n,1))],1)
@act(107.45,111.95,(((-60,-130,120,2048,4.),lambda w,t,dt:[w.drop(17.5,-70,s_,a_) for q,s_,a_ in((107.97,4.,-.5),(108.1,3.,.3)) if hit(q,t,dt)],.1)))
def wall(T):
    e=(T-107.45)/4.5;u=T-107.96;w=leaning(T);w['lit']=1.1*(1-.86*float(ss(107.94,107.98,T)));w['glow']=1.8-.5*float(ss(107.94,107.98,T));o=[splash(T,107.96,CR,9000,46,31,(.42,.62,1.),.55,3.2,.20,.30),splash(T,108.12,CR,6500,28,32,(.50,.60,.95),.30,4.6,.17,.2),splash(T,108.3,CR,4200,15,33,(.50,.60,.95),.0,6.,.14)];pf=[[CR[0]+math.cos(i*1.9)*(6+9*(i%4))*(.25+1.0*(1-math.exp(-u*1.8))),2+(6+3*(i%5))*(1-math.exp(-u*1.1))*1.4,CR[2]+math.sin(i*1.9)*(5+6*(i%3)),3.5+(9+i%4)*u**.7,i*1.1,i,.045,.062,.115,.55*math.exp(-u/2.2)*float(ss(0,.45,u)),0,0] for i in range(16)] if u>0 else []
    P_,L_=bursts(T,[(t,V(s*(70+18*(i%3)),64+10*(i%4),-130)) for i,(t,s) in enumerate(zip([107.96]+ev(KI,108.2,111.9)+ev(CL,108.2,111.9)[::2],[1,-1]*40))],20.);fl=math.exp(-max(u,0)/.5)*(u>0);k=hitk(T);return withfam(T,dict(cam=cam_((1.5,1.5,3.),(mix(5,3,e),mix(28,24,e),-50),mix(64,60,e),T,1.+2.6*fl),whales=[w] if T<109.1 else [],parts=np.concatenate(o+[P_]),puffs=pf,aurora=[curtain(T,-360,-460,460,50,230*(1+.25*k),.05*min(1,max(u,0)*3)+.075*k,1),curtain(T+5,-300,-380,380,70,170*(1+.2*k),.045*min(1,max(u,0)*3)+.05*k,2)],lights=[[CR[0],22,-62,*(np.array([240.,300.,420.])*(math.exp(-max(u,0)/1.6)*(u>0)*(1+.5*math.exp(-max(u,0)/.14))+.08))]]+L_,tss=3,expo=6.3/(1+.35*fl*float(ss(.05,.4,u))),wheel=.45,rough=.02,amp=.004,**field(T,96.,.35,.5+.5*float(ss(108,108.4,T)))),lambda f:float(ss(107.98+.4*f['late'],108.2+.4*f['late'],T)*ss(111.6,110.8,T)))
exec(open(os.path.dirname(os.path.abspath(__file__))+'/count.py').read())
