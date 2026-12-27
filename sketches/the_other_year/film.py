"""THE OTHER YEAR, a sketch.   python3 film.py still 2 9 17 …    python3 film.py go worker of    python3 film.py join"""
import sys,os,subprocess,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,os.path.join(HERE,'..','..','nightshow','engine')]
from stage import *;from score import *
W,H=[int(v) for v in os.environ.get('SIZE','1920x1080').split('x')];OUTD=os.environ.get('OUT',os.path.join(HERE,'..','..','out','other_year'))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t;V=lambda *a:np.array(a,float)
R=np.random.default_rng(11);n=365;K=np.arange(n);TAU=2*math.pi
YA=math.pi/2+R.uniform(-.42,.42,n);PH=R.uniform(0,TAU,(6,n));SEED=R.random(n);SZ=R.uniform(.94,1.06,n)
def flick(T,k=slice(None)):p=PH[:,k];return .5*np.sin(T*7.3+p[0])+.3*np.sin(T*12.7+p[1])+.2*np.sin(T*21+p[2])
SPIN=.020
def slot(T,wob=1.):
    """the year in the sky: one turn is one moon, so every full moon stands on the same line, towards the lens"""
    th=-(K-1.5)/29.53*TAU+math.pi/2+SPIN*(T-at(5));r=8+27*K/365;return np.stack([r*np.cos(th),17-.10*r+wob*.16*np.sin(T*.7+PH[3]),r*np.sin(th)],1)
pulse=lambda T,a=.10,d=.30:a*np.exp(-((T%BEAT))/d)
MOON=.12+1.22*ILL[:n]**1.5;MOON27=.62+.72*ILL[n:2*n]**1.4
def lit(T):
    """a lantern catches fire on its note: a flash, then steady"""
    u=T-NOTE;return np.where(u<0,0,(1-np.exp(-np.maximum(u,0)/.045))*(1+1.7*np.exp(-np.maximum(u,0)/.26)))
class Water:
    """a square of water that really moves.  events(T) pokes it"""
    def __init__(s,x0,z0,size,m,speed,t0,poke,damp=.9965,visc=.05):s.a=(x0,z0,size,m);s.h=np.zeros((m,m),np.float32);s.v=np.zeros((m,m),np.float32);s.T=t0;s.poke=poke;s.c=speed;s.d=damp;s.vi=visc;s.G=[np.zeros((m>>l,m>>l,3),np.float32) for l in range(7)];s.gp=(p*7)(*[g.ctypes.data for g in s.G])
    def drop(s,x,z,r,a):x0,z0,S,m=s.a;k=m/S;C.poke(P(s.h),m,(x-x0)*k,(z-z0)*k,max(r*k,1.2),a)
    def to(s,T):
        x0,z0,S,m=s.a;dt=1/FPS;st=max(1,int(math.ceil(s.c*dt*m/S/.62)))
        while s.T<T-1e-6:
            for q in range(st):s.poke(s,s.T+dt*q/st,dt/st);C.waves(P(s.h),P(s.v),m,s.c*dt*m/S/st,s.d**(1/st),1,s.vi)
            s.T+=dt
        C.slopes(P(s.h),m,S/m,s.gp,7);return dict(G=s.G,patch=s.a)
hit=lambda t,T,dt:(t>=T)&(t<T+dt)
BASE=dict(expo=6.6,gsky=.74,turn=.889,r0=.50,tl=4.2,lampk=.078,satu=1.10,amp=.0016,glow=.17,tss=2)
def both(A,d):return dict(A=A,Ad=d)
def mirror(rows):
    o=rows.copy();o[:,1]*=-1;o[:,[4,7,10]]*=-1;return o
# ---------------------------------------------------------------- the shots.  each gives what the stage needs at time T
FIRST=V(0,0,0)
def first_y(T):u=max(T-at(0,3.),0);return .004+.24*u**1.75
def first(T):
    y=first_y(T);near=np.array([[-3.1,0,-3.6],[3.7,0,-5.6],[-6.2,0,-9.],[7.4,0,-12.],[1.8,0,-15],[-1.9,0,-21.],[12,0,-19],[-13,0,-17]]);k=np.r_[0,1:9];pos=np.r_[[[.06*math.sin(T*.6),y,0]],near];pos[1:,1]=.004
    f=np.r_[lit(T)[0]*1.05,np.zeros(8)];A=lantern_rows(pos,yaw=np.r_[math.pi/2-.20-.05*T,YA[1:9]],size=1.,fire=f,flick=flick(T,k),seed=SEED[k],tilt=(.018*math.sin(T*1.1),.022*math.sin(T*.9+1)))
    u=T/at(1.5);e=ss(0,1,u);cam=(V(.95-.55*e,.40+.10*e,2.95-.35*e),V(.10,.56+.42*max(y,0)**.9,0),37.)
    def poke(w,t,dt):
        if hit(at(0,3.),t,dt):w.drop(0,0,.30,-.010)
        y=first_y(t);yb=first_y(t-dt)
        if .0<y<.09:
            for a in np.arange(10)/10*TAU:w.drop(.262*math.cos(a),.262*math.sin(a),.035,-.0006*(1-y/.09))
        for i,(td,a) in enumerate(DR):
            if hit(td,t,dt):w.drop(.25*math.cos(a),.25*math.sin(a),.018,-.0042)
    q=dict(BASE,cam=cam,focus=float(np.linalg.norm(cam[0]-V(0,y+.5,0)))-.25,K=62.,A=A,Ad=k,U=mirror(A),Ud=k,water=((-4,-4.4,8,1024,.62),poke),expo=mix(8.2,6.4,ss(at(0,2),at(0,3.2),T)),fade=float(ss(0,.9,T)),amp=.0010,caus=.05,lampk=.10)
    dr=[]                                                                                          # water runs off the rim
    for td,a in DR:
        t0=td-math.sqrt(2*max(first_y(td),0)/9.8)
        if t0<T<td:yy=first_y(t0)-4.9*(T-t0)**2;y2=first_y(t0)-4.9*max(T-.012-t0,0)**2;dr.append([.25*math.cos(a),yy,.25*math.sin(a),.25*math.cos(a),y2,.25*math.sin(a),.0045,1.3,.62,.20,.9])
    q['drops']=np.array(dr,np.float32).reshape(-1,11);m=q['drops'].copy();m[:,[1,4]]*=-1;q['dropsU']=m;return q
_r=np.random.default_rng(5);DR=[(at(0,3.)+.35+2.6*x**1.6,a) for x,a in zip(np.sort(_r.random(34)),_r.uniform(0,TAU,34))]
VT=8.6;truck_x=lambda T:VT*(T-at(2.9));G9=9.8
# the spray: every drop leaves a tyre at its own moment, flies, falls.  some of them are the lanterns to be
def sprays(rate=(2300,850),t0=at(1.5)-1.,t1=at(4)+.1,seed=9):
    r=np.random.default_rng(seed);o=[]
    for wx,ra,k in((-1.36,rate[0],1.),(1.53,rate[1],.72)):
        for sd in(-1,1):
            m=int((t1-t0)*ra);t=np.sort(r.uniform(t0,t1,m));big=r.random(m)**3;up=(1.6+3.6*r.random(m)**.8)*k;out=(.5+2.3*r.random(m)**1.3)*k;back=r.uniform(-.2,3.4,m)*k
            o.append(np.stack([t,truck_x(t)+wx-.42-.10*r.random(m),.10+.30*r.random(m),sd*(.87+r.uniform(-.17,.17,m)),VT*.30-back,up,sd*out,.0035+.010*big*r.random(m),r.random(m),r.random(m)],1))
    return np.concatenate(o)
SPR=sprays()
def spray(T):
    u=T-SPR[:,0];q=SPR[(u>0)&(u<1.25)];u=T-q[:,0];g=lambda v:np.stack([q[:,1]+q[:,4]*v*np.exp(-.5*v),q[:,2]+q[:,5]*v-.5*G9*v*v,q[:,3]+q[:,6]*v*np.exp(-.5*v)],1);p1=g(u);p0=g(np.maximum(u-.014,0));ok=p1[:,1]>0;q,u,p0,p1=q[ok],u[ok],p0[ok],p1[ok]
    gold=q[:,8]<.20;age=np.clip(u/.35,0,1);c=np.where(gold[:,None],np.array([1.7,.78,.22])*(.25+1.0*age)[:,None],np.array([.20,.155,.29])*(.35+1.1*q[:,9]**2)[:,None]);r=np.where(gold,q[:,7]*.95,q[:,7]*1.25);a=np.where(gold,.9,.55);o=np.concatenate([p1,p0,r[:,None],c,a[:,None]],1)
    # the fine haze between the drops
    h=q[:,9]<.16;w=o[h].copy();v=u[h];w[:,6]=.10+.42*v;w[:,3:6]=w[:,:3];w[:,7:10]=(np.array([.0008,.0006,.0012])+np.array([.0011,.0005,.00015]))*(1-v/1.25)[:,None];w[:,10]=.05;return np.concatenate([w,o]).astype(np.float32)
TOP=.40
def born():
    """where each lantern-drop leaves the tyre, and how it is thrown"""
    b=np.zeros((61,3));v=np.zeros((61,3))
    for i in range(1,61):
        s=1 if i%2 else -1;b[i]=[truck_x(NOTE[i]-TOP)-1.36-.45,.22,s*.90];v[i]=[VT*.26-_r.uniform(0,1.6),_r.uniform(3.2,4.6),s*_r.uniform(.5,2.3)]
    return b,v
B0,BV=born()
def drive(T):
    m=int((NOTE[:61]-TOP<=T).sum());k=np.arange(1,max(m,2));t=T-(NOTE[k]-TOP);u=np.maximum(T-NOTE[k],0);w=np.minimum(np.maximum(t,0),TOP);pos=B0[k]+BV[k]*w[:,None];pos[:,1]-=.5*G9*w*w
    e1=(1-np.exp(-u*2.6))/2.6;pos[:,0]+=BV[k][:,0]*e1+.10*u*np.sin(PH[4][k]);pos[:,2]+=BV[k][:,2]*e1+.16*u*np.sin(PH[5][k]);vy=BV[k][:,1]-G9*TOP;pos[:,1]+=vy*e1*.6+.60*np.maximum(u-.10,0)**1.30
    g=ss(0,.62,u);size=SZ[k]*(.045+.955*g*(1+.10*np.sin(np.pi*np.clip(u/.9,0,1))));pos[:,1]=np.maximum(pos[:,1],.05)
    fl=np.where(u>0,(1+1.9*np.exp(-u/.24)),.9);A=lantern_rows(pos,yaw=2.6+(YA[k]-1.57)*1.6+.12*u+3.*np.exp(-u*3),size=size,fire=fl*(.72+.42*ILL[k])*(1+pulse(T)),flick=flick(T,k),seed=SEED[k],tilt=(.05*np.sin(T*1.3+PH[0][k])+.9*np.exp(-u*4.5)*np.sin(PH[2][k]),.05*np.sin(T*1.1+PH[1][k])+.9*np.exp(-u*4.5)*np.cos(PH[2][k])),fade=np.where(t>0,1.,0.),moonk=ss(.25,.7,u))
    tx=truck_x(T);e=(T-at(1.5))/at(2.5);cam=(V(tx+mix(7.6,6.6,e),mix(.72,1.65,ss(.1,1,e)),mix(6.4,9.4,e)),V(tx-mix(1.5,6.2,ss(0,1,e)),mix(1.05,2.55,ss(0,1,e)),-.4),mix(41,49,ss(0,1,e)))
    def poke(w,t,dt):
        x=truck_x(t)
        for wx in(1.53,-1.36):
            for z in(-.87,.87):w.drop(x+wx+.30,z,.17,.0022);w.drop(x+wx-.35,z,.20,-.0018)
        i=(SPR[:,0]+2*SPR[:,5]/G9);j=np.nonzero(hit(i,t,dt)&(SPR[:,7]>.0085))[0]
        for c in j:v=2*SPR[c,5]/G9;w.drop(SPR[c,1]+SPR[c,4]*v*math.exp(-.5*v),SPR[c,3]+SPR[c,6]*v*math.exp(-.5*v),.07,-.0028)
    dr=spray(T);md=dr.copy();md[:,[1,4]]*=-1
    q=dict(BASE,cam=cam,focus=9.4,K=30.,A=A,Ad=k,U=mirror(A),Ud=k,truck=dict(x=tx,z=0,yaw=0.,spin=tx/.47,steer=.0,lamps=1.,pitch=.006*math.sin(T*2.1)+.010,roll=.006*math.sin(T*1.7),heave=.008*math.sin(T*3.1),beam=.075),water=((truck_x(at(2.7))-46,-45,90,2048,1.25),poke,at(1.5)-1.),tss=3,caus=.03,drops=dr,dropsU=md)
    w1=float(ss(at(2,0),at(2,1.5),T)*(1-ss(at(3,1.5),at(3,3),T)));q['words']=[('2026',w1,.30,-2.70,.10,0),('2027',w1*.9,.30,-2.70,.185,1)];return q
def wide(T,e):return (V(mix(-5,3,e),mix(3.4,2.6,e),mix(76,64,e)),V(0,mix(3.2,2.7,e),0),45.)
def parked(**k):return dict(dict(x=0.,z=26.,yaw=.35,spin=0.,steer=.18,lamps=1.,beam=.05),**k)
def year(T):
    pos=slot(T);A=lantern_rows(pos,yaw=YA+.12*np.sin(T*.5+PH[4]),size=1.25*SZ,fire=lit(T)*MOON*(1+pulse(T)),flick=flick(T),seed=SEED,up=(.010,.009,.026));e=ss(0,1,(T-at(4))/BAR/6);return dict(BASE,cam=wide(T,(T-at(4))/BAR/5),focus=60.,K=14.,A=A,Ad=K,U=mirror(A),Ud=K,truck=parked(),tss=3,still=((-32,-10,64,1024,.9),))
def dark(T):
    """the countdown: each beat a month goes out above.  the water keeps them all"""
    pos=slot(T);u=T-OUT[MONTH];b=MOON*(1+pulse(T));f=np.where(u<0,b,b*np.exp(-np.maximum(u,0)/.10)*1.+.05*np.exp(-np.maximum(u,0)/.7));f=f*(1+1.0*np.exp(-np.abs(u)/.05)*(u<0));drift=np.maximum(u,0);pa=pos+np.stack([0*u,.35*drift**1.4,0*u],1)
    A=lantern_rows(pa,yaw=YA+.12*np.sin(T*.5+PH[4]),size=1.25*SZ,fire=f,flick=flick(T),seed=SEED,up=(.010,.009,.026),fade=1-ss(.9,3.2,u))
    h=ss(at(9,0),MID-.15,T);g=mix(MOON,MOON27,ss(at(7),at(9.4),T))*(1+pulse(T)*(1-h))*(1+.55*h);U=mirror(lantern_rows(pos,yaw=YA+.12*np.sin(T*.5+PH[4]),size=1.25*SZ,fire=g,flick=flick(T),seed=SEED))
    e0=(at(6)-at(4))/BAR/5;c0=wide(T,e0+(T-at(6))/BAR/5*.6);s=ss(at(7.5),MID,T);eye=mix(c0[0],V(2,2.0,56),s);look=mix(c0[1],V(0,-3.4,0),s);last=OUT[-1];lm=float(1-ss(last-.02,last+.12,T))
    w1=0;return dict(BASE,cam=(eye,look,mix(45.,43.,s)),focus=60.,K=14.,A=A,Ad=K,U=U,Ud=K+(n if T>at(8) else 0),truck=parked(lamps=lm,lampsU=1.,beam=.05),tss=3,under_light=float(.35+.35*h),gstar=1+1.2*float(ss(at(6),at(9),T)),expo=mix(6.6,7.4,float(ss(at(7),at(9.2),T))),r0=mix(.50,.62,float(ss(at(7),at(9),T))))
# ---- the new year comes up
HERO=V(2.7,0,33.6);SL=lambda:slot(at(12))
def new_place():
    s=slot(at(12));q=s.copy();q[:,2]+=0;return q
NP=new_place();NEARP={0:HERO,1:V(.3,0,32.1),2:V(6.2,0,30.6),28:V(-2.6,0,30.4),29:V(4.4,0,28.6),30:V(1.1,0,28.9),31:V(8.6,0,27.),58:V(-5.4,0,27.4)}
BX=np.stack([NP[:,0]*1.0,0*NP[:,0],NP[:,2]+0.],1)
for k_,v_ in NEARP.items():BX[k_]=v_
def ry(T,t0=None,v=.50,size=1.,high=None):
    """height of the rim.  its top touches the surface at t0"""
    u=T-(RISE if t0 is None else t0);lo=-1.02*size+np.where(u<0,.30*u*(u>-3)-.9*(u<=-3),0);up=np.maximum(u,0);
    return lo+v*up+(.075*up**1.75 if high is None else (high+1.)*(1-np.exp(-(up/4.6)**2.2)))
def newyear(T,ks,size=1.,high=None):
    y=ry(T,RISE[ks],size=size,high=high);p0=BX[ks].copy();u=np.maximum(T-RISE[ks],0);p0[:,1]=y;p0[:,0]+=.10*u*np.sin(PH[4][ks]);p0[:,2]+=.10*u*np.sin(PH[5][ks]);wet=np.where(u>0,np.exp(-np.maximum(u-1.2,0)/2.2),0);out=ss(-.35,.25,T-RISE[ks]);f=(.62+.5*ILL[n+ks])*(1.05+(.55 if high is None else 1.6)*np.exp(-np.maximum(u,0)/.40)*(u>0))*(1+pulse(T,.08));kw=dict(yaw=YA[ks]+.10*np.sin(T*.6+PH[4][ks]),size=size*SZ[ks],flick=flick(T,ks),seed=SEED[ks],tilt=(.035*np.sin(T*1.2+PH[0][ks])*np.minimum(u,1),.035*np.sin(T*1.+PH[1][ks])*np.minimum(u,1)))
    A=lantern_rows(p0,fire=f,side=1.,wet=wet,**kw);S=lantern_rows(p0,fire=f*.92*mix(.42 if high is not None else .72,1.,out),side=-1.,**kw);M=mirror(A);M[:,LI['side']]=-1.;M[:,LI['fade']]=ss(.15,.95,(y+size)/size);a=A[y>-size];keep=y<0
    return a,ks[y>-size]+n,np.concatenate([S[keep],M[y>-size]]),np.concatenate([ks[keep],ks[y>-size]])+n
_r2=np.random.default_rng(8)
def shed(T,ks,per,size=1.):
    """water falling from the rims"""
    o=[];
    for k in ks:
        rr=np.random.default_rng(1000+k);t=RISE[k]+1.35+np.sort(rr.random(per)**2.2)*3.2;a=rr.uniform(0,TAU,per);rad=rr.uniform(.0025,.0065,per);r=.262*size
        for ti,ai,ra in zip(t,a,rad):
            if ti<T<ti+1.5:
                y0=float(ry(ti,RISE[k],size=size));y=y0-4.9*(T-ti)**2
                if y0>0 and y>-.01:x,z=BX[k][0]+r*math.cos(ai),BX[k][2]+r*math.sin(ai);o.append([x,y,z,x,y0-4.9*max(T-.011-ti,0)**2,z,ra,1.5,.80,.32,.95])
    return np.array(o,np.float32).reshape(-1,11)
def pokes(ks,per,amp,size=1.):
    dd=[]
    for k in ks:
        rr=np.random.default_rng(1000+k);t=RISE[k]+1.35+np.sort(rr.random(per)**2.2)*3.2;a=rr.uniform(0,TAU,per)
        for ti,ai in zip(t,a):
            y0=float(ry(ti,RISE[k],size=size))
            if y0>0:dd.append((ti+math.sqrt(y0/4.9),BX[k][0]+.262*math.cos(ai),BX[k][2]+.262*math.sin(ai)))
    dt_=np.array([d[0] for d in dd]) if dd else np.zeros(0)
    def poke(w,t,dt):
        y=ry(t,RISE[ks],size=size)
        for k,yy in zip(ks,y):
            c=BX[k];h=yy+size                                                                       # how much of it stands above
            if -.16<h<=0:w.drop(c[0],c[2],.20*size,amp*.055*(1+h/.16)*dt*30)
            elif 0<h<size:
                v=float(np.clip(1-yy/size-1e-3-1,0,1));r=.36*size*math.sqrt(max(0,1-((max(-yy/size,0)-.6)/.4)**4)) if -yy/size>.6 else (.265+.095*math.sin(1.5708*min(max(-yy/size,0)/.6,1)))*size
                if hit(RISE[k],t,dt):w.drop(c[0],c[2],.24*size,-amp*.9)
                if w.a[2]<30:
                    for a in np.arange(12)/12*TAU+t:w.drop(c[0]+r*math.cos(a),c[2]+r*math.sin(a),.05,-amp*.030*dt*60)
            elif hit(RISE[k]+1.38,t,dt):w.drop(c[0],c[2],.22*size,amp*.8)
        for i in np.nonzero(hit(dt_,t,dt))[0]:w.drop(dd[i][1],dd[i][2],.022 if w.a[2]<30 else .06,-.0035 if w.a[2]<30 else -.0015)
    return poke
def brk(T):
    e=ss(0,1,(T-MID)/at(1.5));cam=(V(3.35-.35*e,.50+.10*e,36.35+.05*e),V(2.5,.44+1.02*ss(.9,at(1.5),T-MID),33.4),40.);ks=np.array(sorted(NEARP));A,d,U,ud=newyear(T,ks);dr=shed(T,[0],240);dr=np.concatenate([dr,shed(T,[1,2,30],40)]);m=dr.copy();m[:,[1,4]]*=-1
    rest=np.array([i for i in range(n) if i not in NEARP]);S=mirror(lantern_rows(np.stack([BX[rest][:,0],np.full(len(rest),2.4),BX[rest][:,2]],1),yaw=YA[rest],size=1.,fire=.5,seed=SEED[rest]));near_=BX[rest][:,2]<34;S=S[near_];rd=rest[near_]+n
    return dict(BASE,cam=cam,focus=float(np.linalg.norm(cam[0]-HERO-V(0,.4,0)))-.25,K=58.,A=A,Ad=d,U=np.concatenate([S,U]),Ud=np.concatenate([rd,ud]),truck=parked(z=18.,x=-3.5,lamps=float(ss(MID+.9,MID+1.0,T)),lampsU=1.),drops=dr,dropsU=m,water=((-2.3,28.6,10.,1280,.70),pokes(ks,60,.017),MID-.8),under_light=.5,lampk=.10,caus=.05,amp=.0010,tss=2)
def rise(T):
    ks=K;A,d,U,ud=newyear(T,ks,1.15,17-.10*(8+27*K/365));e=(T-at(11.5))/at(3.1);s=ss(0,1,e);cam=(V(mix(-9,-2,s),mix(1.5,3.0,s),mix(50,70,s)),V(0,mix(1.9,3.2,s),0),mix(47,46,s));w1=float(ss(at(13,1),at(13,3),T));w2=float(1-ss(END-1.5,END-.1,T))
    return dict(BASE,cam=cam,focus=45.,K=14.,A=A,Ad=d,U=U,Ud=ud,truck=parked(x=-13.,z=30.),tss=3,water=((-45,-45,90,2048,1.5),pokes(ks,0,.060,1.15),at(11.5)-.6),under_light=.5,words=[('2027',w1,.30,-math.pi/2+.0,.050,0),('2028',w1*.9,.30,-math.pi/2,.050,1)],fade=w2,caus=.02)
SHOT=dict(first=first,drive=drive,year=year,dark=dark,rise=rise);SHOT['break']=brk
class Film:
    def __init__(s,best=3):s.S=Stage(W,H,best=best);s.w={}
    def name(s,i):return SCENE[int(np.searchsorted(CUT,i,'right'))-1][0]
    def draw(s,i):
        nm=s.name(i);T=i/FPS+1e-4;q=SHOT[nm](T);q['t']=T
        if 'water' in q:
            a,pk=q['water'][:2];j=[k for k,c in enumerate(SCENE) if c[0]==nm][0];t0=q['water'][2] if len(q['water'])>2 else CUT[j]/FPS
            if nm not in s.w or s.w[nm].T>T+.02:s.w={nm:Water(*a[:4],a[4],t0,pk)}
            q.update(s.w[nm].to(T))
        return s.S.picture(q)
if __name__=='__main__':
    c=sys.argv[1]
    if c=='still':
        F=Film()
        for t in sys.argv[2:]:
            t0=time.time();b=F.draw(int(round(float(t)*FPS)));os.makedirs(LOOK,exist_ok=True);cv2.imwrite(LOOK+'f%05.1f.jpg'%float(t),b[...,::-1],[1,92]);print(t,F.name(int(round(float(t)*FPS))),round(time.time()-t0,1),flush=True)
    if c=='go':
        a,b=int(sys.argv[2]),int(sys.argv[3]);os.makedirs(OUTD,exist_ok=True);F=Film();P0=60;pieces=[(j,x,min(x+P0,CUT[j+1])) for j in range(len(SCENE)) for x in range(CUT[j],CUT[j+1],P0)]
        only=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else None
        # whole scenes stay with one worker as far as possible: the water must be driven from its beginning
        half=[];tot=0
        for q in pieces:half.append(q)
        mine=half if b==1 else half[a::b] if b>2 else (half[:len(half)//2] if a==0 else half[len(half)//2:])
        for j,x,y in mine:
            if only and SCENE[j][0] not in only:continue
            f_=f'{OUTD}/{x:05d}.mp4'
            if os.path.exists(f_):continue
            e=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','15','-preset','veryfast','-threads','1','-x264-params','aq-mode=3:keyint=60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f_+'.part.mp4'],stdin=subprocess.PIPE);t0=time.time()
            for i in range(x,y):e.stdin.write(F.draw(i).tobytes())
            e.stdin.close()
            if e.wait()==0:os.replace(f_+'.part.mp4',f_)
            print(SCENE[j][0],x,y,round((time.time()-t0)/(y-x),2),'s a picture',flush=True)
    if c=='join':
        L=sorted(x for x in os.listdir(OUTD) if x.endswith('.mp4') and 'part' not in x and x[0].isdigit());open(OUTD+'/list.txt','w').write(''.join(f"file '{x}'\n" for x in L));subprocess.check_call(['ffmpeg','-loglevel','error','-y','-f','concat','-i',OUTD+'/list.txt','-i',sys.argv[2],'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',sys.argv[3]])
