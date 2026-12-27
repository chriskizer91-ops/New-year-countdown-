# ================================================= 10  the stars rain, and what the wheels threw up becomes a ten, slowly
C0=CD.C0;M=CD.M;LIVE=CD.LIVE;SP=CD.SP;U1,U2,U3=CD.U1,CD.U2,CD.U3;Q0=123.95;BARS=2.
TZ=-52.;TXx=lambda t:-88+14.5*(np.asarray(t,float)-112.4)
road=lambda t:np.stack([TXx(t),TZ+3.*np.sin(np.asarray(t,float)*.7)],1);roady=lambda t:np.arctan2(2.1*np.cos(np.asarray(t,float)*.7),14.5+0*np.asarray(t,float));SR=tyres(road,roady,111.,125.,2300,25,1.35)
COL={10:(1.,.60,.20),9:(1.,.80,.50),8:(.72,.84,1.),7:(.16,.62,1.),6:(.12,1.,.46),5:(1.,.26,.06),4:(.46,.32,1.),3:(.50,.80,1.),2:(1.,.42,.66),1:(1.,.82,.46)}
WAYS={10:'birds',9:'turn',8:'bloom',7:'dive',6:'roll',5:'back',4:'birds',3:'birds',2:'turn'};DIM={10:.55,9:.10,8:.85,7:1.,6:.42,5:1.05,4:.9,3:1.15,2:1.1,1:1.05}
TB=113.0+7.4*U1**.9;X0=TB+1.0+(1-U1)*2.2+.8*U2;X1=122.45+1.45*U2**.8;pb=road(TB);SD=np.where(U2<.5,-1,1)
def rel(k,T):return CD.target(k,T*.62)
def world_(k,T):
    p=rel(k,T)+C0
    if k==3:p=p.copy();p[:,1]=-p[:,1]*.92-3.
    return p
def gather(T):
    """thrown up by the tyres, they do not fall: they rise, they find each other, they draw a ten.  ten seconds"""
    u=np.maximum(T-TB,0);p=np.stack([pb[:,0]-2.+(1.5-6*U3)*(1-np.exp(-u*1.6)),.3+(2.5+6*U3**2)*(1-np.exp(-u*3.))+(2.2+3.6*U2)*np.maximum(u-.35,0)**1.28,pb[:,1]+SD*(.9+3.4*U3*(1-np.exp(-u*2.2)))],1);p+=flow(p*2.2,T,.014)*np.minimum(u,3.)[:,None]*1.7
    x=np.clip((T-X0)/(X1-X0),0,1);x=np.clip(x*x*x*(x*(x*6-15)+10),0,1);a=TAU*.85*(1-x)**1.5;B=rel(10,T);r=1+1.25*(1-x);c,s=np.cos(a),np.sin(a);w=np.stack([(B[:,0]*c-B[:,2]*s)*r,B[:,1]*(1+.5*(1-x))+18*np.sin(np.pi*x)*(U3-.5)*2,(B[:,0]*s+B[:,2]*c)*r],1)+C0;b=np.sin(np.pi*x)[:,None];p=p*(1-x)[:,None]+w*x[:,None]+flow(p,T,.018)*b*13;l=(T>TB)*(.35+.65*ss(.2,.9,u));return p,l,x
def sparks(T):
    """place colour light, for the whole count.  number k stands from Q0+2(10-k)"""
    tw=.72+.28*np.sin(T*(6+7*U3)+CD.PH[2])*(U1<.7)
    if T<Q0:p,l,x=gather(T);c=np.array([1.,.60,.20])*np.ones((M,1));c=np.where((U3>.72)[:,None],np.array([[.95,.80,.62]]),c);return p,c,l*tw*(1-.45*x),x
    k=int(min(10,max(1,10-math.floor((T-Q0)/BARS+1e-6))));t=T-(Q0+BARS*(10-k))
    if k>1:
        A,B=world_(k,T)-C0,world_(k-1,T)-C0;x=np.clip((t-.76-.24*U2)/.99,0,1);x=np.clip(x*x*x*(x*(x*6-15)+10),0,1);p=A*(1-x)[:,None]+B*x[:,None];p=CD.carry(WAYS[k],p,x,A,B,T) if WAYS[k]!='dive' else p+np.stack([p[:,0]*.7*np.sin(np.pi*x)*U1,-np.sin(np.pi*x)*(A[:,1]+C0[1]-1.)*(.55+.4*U2)*(1-x),np.sin(np.pi*x)*(U3-.5)*90],1);c=np.array(COL[k])*(1-x)[:,None]+np.array(COL[k-1])*x[:,None];m=DIM[k]*(1-x)+DIM[k-1]*x
        if k==2 or (k==3 and x.max()>0):h=np.stack([.60+.40*np.cos(CD.PH[0]*0+p[:,0]*.030+T*2.),.52+.36*np.cos(p[:,0]*.030-2.1+T*2.),.66+.34*np.cos(p[:,0]*.030-4.2+T*2.)],1);w=((1-x) if k==2 else x)[:,None];c=c*(1-w)+h*w
        else:pass
    else:
        A=world_(1,T)-C0;x=np.clip((t-1.12-.16*U2)/.42,0,1)**2.0;p=A*(1-x)[:,None];c=np.array(COL[1])*np.ones((M,1));m=1.05*(1-ss(1.60,1.72,t))
    l=(1+1.7*math.exp(-t/.13))*tw*m;g=np.ones(M);g[LIVE:]=.42 if k!=1 else .42*(1-float(ss(.9,1.2,t)));c=c*(1+.5*(U3[:,None]>.93));return p+C0,c,l*g,None
# lanterns: they stand on the ten, then make room and watch
def pick(P_,n):
    o=[0];d=np.linalg.norm(P_-P_[0],axis=1)
    for _ in range(n-1):i=int(np.argmax(d));o.append(i);d=np.minimum(d,np.linalg.norm(P_-P_[i],axis=1))
    return np.array(o)
nl=150;I10=pick(CD.NUM[10][:9000]*[1,1,.2],nl);qL=np.random.default_rng(17);TL=np.sort(qL.uniform(112.9,120.6,nl));PL=road(TL);sL=qL.uniform(.9,1.15,nl);aw=np.stack([qL.uniform(-1,1,nl)*250,qL.uniform(18,205,nl),-qL.uniform(300,420,nl)],1);aw[:,0]=np.sign(aw[:,0])*(88+np.abs(aw[:,0])*.72)
def tenlan(T):
    k=np.nonzero(T>TL)[0]
    if not len(k):k=np.array([0])
    u=T-TL[k];p=np.stack([PL[k,0]-2+.5*np.sin(u+k),.6+1.75*np.maximum(u,0)**1.32,PL[k,1]+.6*np.cos(u*.8+k)],1);x=np.clip((T-116.9-1.6*sL[k]+.9)/5.6,0,1);x=x*x*x*(x*(x*6-15)+10);B=rel(10,T)[I10[k]]+C0-V(0,3.,-6);p=p*(1-x)[:,None]+B*x[:,None]+np.stack([20*np.sin(np.pi*x)*np.cos(k*2.4),0*x,20*np.sin(np.pi*x)*np.sin(k*2.4)],1);y=np.clip((T-Q0-.85-.5*(sL[k]-.9)*4)/2.2,0,1);y=y*y*(3-2*y);A_=aw[k]+np.stack([6*np.sin(T*.3+k),4*np.sin(T*.4+k*2),0*k],1);p=p*(1-y)[:,None]+A_*y[:,None];sh=float(ss(142.6,143.6,T));s=(1.0+5.0*x*(1-.42*y))*(1-sh)+1e-3;A,U_,d=lanterns(p,1.57+.35*np.sin(k*1.9),s,(1.+.25*hitk(T))*(1-.55*y)*(1-.9*sh)*np.clip(u/.4,0,1),T,k);return dict(A=A,Ad=d,U=U_,Ud=d)
# birds: they wait in a wide ring, make the nine, and fly on
FB=Flock(1500,12);G9=CD.glyph('9',1500,108,edge=.80,depth=4.,rng=np.random.default_rng(3));CB=bcol(1500,5)
def birdq(T):
    a=FB.k*TAU+T*.34*FB.w;r=(168+26*FB.o[:,0]*2);y=112+34*FB.o[:,1]*1.6+16*np.sin(a*2+T*.5);q=np.stack([r*np.cos(a),y,C0[2]+r*.62*np.sin(a)],1);up=ss(119.5,124,T);q[:,1]=q[:,1]*up+(1-up)*2
    x=np.clip((T-124.60-.35*FB.k)/.97,0,1);x=x*x*(3-2*x);z=np.clip((T-126.75-.45*FB.o[:,1]*.5-.2)/1.3,0,1);z=z*z*(3-2*z);w=x*(1-z);a=.18*math.sin(T*1.4);n=np.stack([G9[:,0]*math.cos(a)+1.6*np.sin(T*5+FB.ph),G9[:,1]+1.4*np.sin(T*6+FB.ph*2),-G9[:,0]*math.sin(a)+G9[:,2]],1)+C0;b=(np.sin(np.pi*x)*(z<=0)+np.sin(np.pi*z))[:,None];return q*(1-w)[:,None]+n*w[:,None]+flow(q,T,.02)*b*10,w
def birdrow(T,gain=1.):
    p,w=birdq(T);v=(p-birdq(T-.05)[0])/.05;v+=np.where(w[:,None]>.6,np.stack([24*np.cos(FB.ph),4*np.sin(FB.ph*3),0*FB.ph],1),0);k=p[:,1]>1;return birds(p[k],v[k],(FB.ph+FB.rt*T)[k],4.6*gain**.6+1e-4,(CB*(.55+1.1*w[:,None])*gain)[k],T)
# the whale takes the four round and carries it down into the water
W4=[(-420,70,-470),(-300,84,-450),(-170,104,-440),(-50,128,-440),(70,134,-440),(170,118,-400),(190,92,-320),(130,66,-250),(40,52,-222),(-50,40,-228),(-128,8,-250),(-170,-50,-275),(-200,-120,-300)]
D4=lambda T:_P([133.2,135.95,137.2,138.35,139.6,141.],W4at)(T)
def arcs(pts,scale):p_=levi.Path(world2whale(pts,scale));return lambda x0,part=1:float(p_.L[np.argmin(np.abs(p_.C[:,0]*scale-x0)+1e3*((np.arange(len(p_.C))<len(p_.C)*.52)!=(part==0)))])
_a4=arcs(W4,7.);W4at=[_a4(-250,0),_a4(60,0),_a4(60,1),_a4(-120,1),_a4(-190,1)+4,_a4(-200,1)+16]
def w4(T):return whale(T,W4,float(D4(T)),7.,STROKE(T),amp=1.,roll=mix(0,28,ss(135.4,136.8,T)),glow=2.6,wave=mix(-6,18,((T-134)%2.)/2.),lit=1.)
def aur6(T):
    on=float(ss(131.3,132.,T)*ss(133.7,133.0,T))
    if on<=0:return np.zeros((0,11))
    n=2600;p=rel(6,T)[:n]+C0;k=.017*on*(1+1.8*math.exp(-max(T-131.95,0)/.2))*(.35+.65*np.sin(p[:,0]*.35+T*3.)**2);h=5+6*np.sin(p[:,0]*.12+T*1.3)**2;o=[]
    for i,(c,w) in enumerate((((.10,1.,.45),1.),((.20,.75,.70),.75),((.48,.36,1.),.55),((.80,.22,.85),.32))):q=p+np.stack([0*h,h*i*.8,0*h],1);r=p+np.stack([0*h,h*(i+1)*.8,0*h],1);o.append(np.concatenate([q,r,np.full((n,1),1.5),np.array([c])*(w*k)[:,None]*np.ones((n,1)),np.zeros((n,1))],1))
    return np.concatenate(o)
def eight(T):
    """the eight is a constellation"""
    on=float(ss(127.6,128.,T)*ss(129.7,129.,T))
    if on<=0:return np.zeros((0,11))
    a=np.arange(12)/12*TAU;P_=np.concatenate([np.stack([25*np.cos(a+.26),26+23*np.sin(a+.26)],1),np.stack([31*np.cos(a),-26+27*np.sin(a)],1)]);z=6*np.sin(np.arange(24)*2.3);P_=np.stack([P_[:,0],P_[:,1],z],1)+C0;o=[]
    for i in range(24):j=(i//12)*12+(i%12+1)%12;o.append([*P_[i],*P_[j],.22,.50*on,.62*on,.95*on,0])
    for i in range(24):s=1.+.5*math.sin(T*6+i*1.7);o.append([*P_[i],*P_[i],1.25,3.*on*s,3.2*on*s,3.8*on*s,0])
    return np.array(o)
def seven(T):
    """threads of water that climb out of the pan"""
    on=ss(129.0,130.,T)*ss(131.9,131.0,T)
    if on<=0:return np.zeros((0,11))
    g=np.random.default_rng(77);n=1500;t=CD.NUM[7][:n];w=(T*.9+g.random(n))%1;y1=(t[:,1]+C0[1])*w**.8;y0=(t[:,1]+C0[1])*np.maximum(w-.05,0)**.8;x=t[:,0]*(1+.5*(1-w))+3*np.sin(w*9+g.random(n)*6);p1=np.stack([x,y1+.1,np.full(n,C0[2])+t[:,2]],1);p0=np.stack([x,y0+.1,p1[:,2]],1);return np.concatenate([p1,p0,np.full((n,1),.30),np.tile([[.14,.42,.85]],(n,1))*(on*(1-.5*w))[:,None],np.zeros((n,1))],1)
def beam(T):
    on=float(ss(141.6,141.95,T)*(1-ss(143.05,143.45,T)))
    if on<=0:return np.zeros((0,11))
    f=1+2*math.exp(-max(T-141.95,0)/.2);return np.array([[C0[0],.3,C0[2],C0[0],420,C0[2],r,*(np.array(c)*on*f),0] for r,c in((1.1,(1.6,1.25,.75)),(4.5,(.16,.11,.06)),(14.,(.030,.022,.014)))])
SHC=[t for t in ev(KI,133.2,136.1)]
def count_q(T,p,c,l,extra,lampc=None,fam=True,up=lambda f:0.,A=None,expo=None,**kw):
    """the far stage: everything over the water in front of the family"""
    sh=1/60;dz=np.sqrt(((p-V(0,2.6,0))**2).sum(1));pr=kw.pop('prev',None);p0=p if pr is None else pr;I=np.zeros((len(p),11));I[:,:3]=p;I[:,3:6]=np.where((np.abs(p-p0).max(1)<40)[:,None],p0,p);I[:,6]=.00118*dz*(1+.5*(U3>.95));ln=np.linalg.norm(I[:,:3]-I[:,3:6],axis=1);I[:,7:10]=c*(l*(.40+.9*U3**2+2.6*(U3>.95))/(1+.22*np.maximum(ln/(2*I[:,6]+1e-6)-1.,0)))[:,None]*.30;ab=(l>.004)&(p[:,1]>.05);be=(l>.004)&(p[:,1]<-.05);lv=(c*l[:,None]).mean(0);k=l>.1;cen=np.abs(p[k]).mean(0)*[0,1,0]+p[k].mean(0)*[1,0,1] if k.any() else C0;L=[[cen[0],max(cen[1],6),cen[2],*(lv*1.25*2.6e4*min(1.,max(cen[1],6)/70.)**1.7)]]+(lampc or []);lc=(lv*1.4+sum((np.array(q[3:]) for q in (lampc or [])),np.zeros(3))/2.6e4)*.075
    q=dict(parts=np.concatenate([I[ab]]+[np.asarray(e,float).reshape(-1,11) for e in extra]),partsU=I[be],lights=L,gsky=.50,gstar=1.,expo=expo or 6.0/(1+.55*float(lv@V(.3,.6,.1)))**.5,glow=.19,grain=3.2,satu=1.10,r0=.45,amp=.016,rough=.040,floor=.8,famb=(.0018,.0016,.0044),wl=.0030,tl=.0012,wheel=.45);q.update(kw)
    if A:q.update(A)
    if fam:q['after']=lambda B,cc:people(B,cc,T,V(-8.5,0,-23),np.maximum(lc,.012).astype(np.float32),up);q['afterU']=lambda B,cc:people(B,cc,T,V(-8.5,0,-23),np.maximum(lc,.012).astype(np.float32),up,True)
    return q
def rain(T):
    """what is left of the great splash comes down as slow light"""
    n=2600;g=np.random.default_rng(99);x=g.uniform(-150,150,n);z=-g.uniform(24,300,n);y=g.uniform(4,190,n)-3.2*(T-111.9)*(.6+.8*g.random(n))-1.0*np.maximum(T-111.9,0)**1.2;k=(y>.1)&(T<123);f=float(ss(111.6,112.4,T)*ss(122.5,117.5,T));tw=.5+.5*np.sin(T*5+g.random(n)*60);d=np.sqrt(x**2+z**2);p=np.stack([x+1.5*np.sin(T*.7+z),y,z],1)[k];return np.concatenate([p,p+V(0,.10,0),(.0011*d[k])[:,None],np.where(g.random(n)[k][:,None]<.4,np.array([[1.3,.78,.32]]),np.array([[.55,.68,1.]]))*(tw[k]*f)[:,None],np.zeros((k.sum(),1))],1)
@act(111.95,143.95)
def counting(T):
    p,c,l,x=sparks(T);p0=sparks(T-1/130)[0] if T>112 and (T-Q0)%2>1/50 else p;ex=[rain(T),eight(T),seven(T),beam(T)] if T<123 else [eight(T),seven(T),beam(T)];lm=[];wh=[];pf=[]
    if T>119.5:ex.append(birdrow(T,1-float(ss(142.7,143.5,T))))
    kw={}
    if T<126:ex.append(spray(SR,T,.45,.018,2.2)*np.array([1]*11))
    if 133.<T<136.4:
        for q_,s in zip(SHC,(-1,1,-1,1,1,-1)):P_,L_=bursts(T,[(q_,V(s*150,110+20*s,-340))],46.,300,((1.,.34,.10),));P_[:,6]*=2.6;ex.append(P_);lm+=[[*a[:3],*(np.array(a[3:])*14)] for a in L_]
    if 133.3<T<141.:wh=[w4(T)]
    if 138.<T<142.9:s_=splash(T,138.45,V(-134,0,-252),3200,40,8,(.40,.55,.95),.25,4.6,.36);ex.append(s_)
    au=[curtain(T,-560,-640,640,70,230,.028*float(ss(119,123,T))*(1-.75*float(ss(136.4,138,T)))*(1+1.2*hitk(T)*(T<136)),1)];ex.append(aur6(T))
    dn=float(ss(136.55,138.1,T)*ss(140.9,139.3,T));t_=mix(mix(-1.0,7.4,ss(113.5,120.5,T)),-8.6,dn);y_=-math.pi/2+math.radians(mix(-7,0,ss(112.5,119,T))+.35*wob(T,1.,.8));tl_=math.radians(t_+.28*wob(T,7.,.9));eye=V(0,2.6+.02*wob(T,5.),0);at_=eye+100*V(math.cos(y_)*math.cos(tl_),math.sin(tl_),math.sin(y_)*math.cos(tl_));fov=mix(48,45,ss(114,124,T))
    if 126.6<T<130.4:kw.update(trail=(.02+.22*float(ss(126.8,128,T)*ss(130.3,129.2,T)),40));kw['gstar']=1.+1.2*float(ss(127,128,T)*ss(130.3,129.3,T))
    sw=.45+.55*float(ss(126.7,130.2,T))+.006*(T-112);cheer=lambda f:.9*float(ss(0,.18,(T-Q0)%2-.05-.2*f['late'])*ss(.95,.6,(T-Q0)%2)) if T>Q0 else 0.
    q=count_q(T,p,c,l,ex,lm,up=cheer,A=tenlan(T),prev=p0,aurora=au,whales=wh,wheel=sw,cam=(eye,at_,fov,math.radians(.45*wob(T,11.,.7))),truck=tr(road,roady,T,spin=T*31,lamps=1.6,beam=.5) if T<122 else None,tss=3,fade=1.)
    q.update(kw);k3_=float(ss(137.2,138.2,T)*ss(140.6,139.8,T));q['amp']=mix(.016,.0065,k3_);q['rough']=mix(.040,.012,k3_);q['r0']=mix(.45,.72,k3_);q['gsky']=.50*(1-.45*float(ss(143.2,143.6,T)));return q
# ================================================= 11  midnight
WF=[(-330,-170,-300),(-272,-90,-280),(-222,-8,-262),(-154,84,-250),(-66,134,-244),(26,142,-244),(116,104,-250),(196,10,-262),(246,-80,-280),(300,-180,-300)]
_af=arcs(WF,6.);_pf=levi.Path(world2whale(WF,6.));dx=lambda x0:float(np.interp(x0,_pf.C[:,0]*6.,_pf.L));DF=_P([154.4,155.70,156.2,157.0,158.0,158.9,159.9,161.2],[dx(-300)-6,dx(-226),dx(-168),dx(-70),dx(70),dx(190),dx(240)+4,dx(290)+18]);PFX=lambda T:whale(T,WF,float(DF(T)),6.,STROKE(T)+1.,amp=1.,glow=2.6,wave=mix(-6,18,ss(155.9,157.6,T)),lit=1.2,roll=-24)
@act(143.95,164.75)
def midnight(T):
    r=T-Z;p,c,l=CD.sparks(r+1e-3);p0=CD.sparks(max(r-1/60,1e-3))[0];F,lamp=CD.fires(r);F=F[F[:,1]>.05].copy();F[:,6]*=.72;F[:,7:10]*=.50;e=np.mean([CDS.lum(max(r-.10*j,1e-3)) for j in range(6)]);kick=math.exp(-r/.5);am=1+1.6*kick+.8*math.exp(-abs(r-12.2)/.5)*(r>12.)
    ex=[F];g=1.+1.5*math.exp(-r/.4)+.8*hitk(T);a=FB.k*TAU+T*.55*FB.w;R_=(60+150*float(ss(0,1.6,r))+22*FB.o[:,0]*2);q_=lambda t:np.stack([R_*np.cos(FB.k*TAU+t*.55*FB.w),mix(100,118,ss(0,2,r))+34*FB.o[:,1]*1.6+18*np.sin((FB.k*TAU+t*.55*FB.w)*2+t*.5)+22*float(ss(8.3,11.5,r))-30*float(ss(16,20,r)),C0[2]+R_*.62*np.sin(FB.k*TAU+t*.55*FB.w)],1);bp=q_(T);ex.append(birds(bp,(bp-q_(T-.05))/.05,FB.ph+FB.rt*T,4.6,CB*1.5*g,T))
    wh=[]
    if 154.6<T<161.1:wh=[PFX(T)];ex+=[splash(T,155.82,V(-224,0,-262),4200,56,51,(.75,.75,.95),.0,6.,.36,.4),splash(T,158.95,V(203,0,-262),4600,50,52,(.80,.70,.62),.0,6.5,.36,.5)]
    lights=[[q[0],q[1],q[2],*(V(*q[3:])*1.1e4)] for q in lamp];pf=CD.puffs(r)
    if len(pf):
        pl=(c*l[:,None]).mean(0)*1.25;LL=np.array([[*C0,*(pl*2.6e4)]]+lights);d=pf[:,None,:3]-LL[None,:,:3];w=1/((d**2).sum(2)+1800.);pf[:,6:9]=(w[...,None]*LL[None,:,3:]).sum(1)*.0082+np.array([.0022,.0018,.0042]);k=w*LL[None,:,4];v=(-d*k[...,None]).sum(1);v/=np.linalg.norm(v,axis=1)[:,None]+1e-6;pf[:,10]=v[:,0];pf[:,11]=v[:,1]
    n=260;g_=np.random.default_rng(9);x=g_.uniform(-95,95,n);z=-g_.uniform(28,170,n);lt=np.concatenate([g_.uniform(.8,6.,130),g_.uniform(8.6,16.,130)]);ly=g_.uniform(0,TAU,n);k=np.nonzero(r>lt)[0]
    if not len(k):k=np.array([0])
    u=np.maximum(r-lt[k],0);tune=sum(math.exp(-(r-t)/.28) for t in CD.TUNE if r>=t);A,U_,d=lanterns(np.stack([x[k]+.4*u*np.sin(ly[k]),.05+.9*u**1.25,z[k]],1),ly[k]+.2*T,1.,1.15*ss(0,.25,u)*(1+.6*np.exp(-u/.3)+.6*tune),T,k)
    tl_=math.radians(mix(7.4,11.0,float(ss(.05,1.6,r)))-2.0*float(ss(9.5,12.,r))+.32*wob(T,7.,.9)*am);y_=-math.pi/2+math.radians(.40*wob(T,1.,.8)*am);eye=V(0,2.6+.02*wob(T,5.),0);at_=eye+100*V(math.cos(y_)*math.cos(tl_),math.sin(tl_),math.sin(y_)*math.cos(tl_));fov=mix(45.,51.,float(ss(-.05,.9,r)));au=[curtain(T,-560,-640,640,70,240*(1+.2*hitk(T)),(.030+.045*hitk(T))*float(ss(.3,1.5,r))*(1-.6*float(ss(15.8,17.5,r))),1)]
    up=lambda f:float(ss(f['late'],f['late']+.3,r)*(1-.7*ss(8.6,9.8,r)*(1-ss(11.5+.3*f['late'],11.9+.3*f['late'],r)))*(1-ss(15.8+1.2*f['jump'],17.+1.4*f['jump'],r)))
    w1=float(ss(17.4,18.6,r));q=count_q(T,p,c,l*(.9+1.2*math.exp(-r/.8)),ex,lights,up=up,A=dict(A=A,Ad=d,U=U_,Ud=d),prev=p0,aurora=au,whales=wh,puffs=pf,cam=(eye,at_,fov,math.radians(.5*wob(T,11.,.7)*am)),expo=6.4/(1+.80*e)**.55,wheel=1.2+.010*r,gstar=.8,fade=float(1-ss(19.6,20.75,r)),amp=.022,rough=.050,words=[]);return q
CDS=CD.Show.__new__(CD.Show);CDS.ex={}
