"""Old Salt, the ground itself: a turtle as large as a village, very old and very kind.      from guests import salt, salt_at, seats, plate_order
   her own space: one unit is half her length, she looks towards -z, the foot of the shell lies at y=0.      in the space of her head one unit is half the head, it looks towards +z"""
from guests_tools import *
F_=os.environ.get('SALT',HERE+'/salt.npz');EYE=A3(.392,.165,.385);ER=.172;LOOK=A3(.74,.03,.72);HS=.345;HEAD=A3(0,.0,-1.15)          # HS: how big the head is against the body, HEAD: where it is
AMBER,SEAM,SEA=(1.,.44,.10),(1.,.78,.46),(.30,1.,.78)
SCU=np.array([(0,-.70),(0,-.36),(0,.0),(0,.35),(0,.66)]+[(s*x,z) for s in(-1,1) for x,z in((.42,-.56),(.52,-.16),(.48,.24),(.36,.58))])          # the middles of the thirteen great plates: x to the right, z backwards
PARTS=dict(rim=13,fl=14,fr=15,bl=16,br=17,head=18)                          # the names of the lights: 0..12 the plates, then these
def headclay():
    if 'saltH' in MEM:return MEM['saltH']
    Z=np.load(F_);lo,hi=Z['h_b'].astype(float);P=Z['h_p']/65535.*(hi-lo)+lo;N=unit(Z['h_n'].astype(np.float32));I=np.cumsum(Z['h_t'].astype(np.int64)).reshape(-1,3);u=lambda k:Z[k][:,None]/255.
    zone=Z['h_z'].astype(np.float32)[:,None];P,N,I,ao,col,gl,lw,zone=finer_(P,N,I,u('h_a'),(Z['h_c']/255.)**2,u('h_g'),u('h_s'),zone);MEM['saltH']=(P.astype(np.float32),N.astype(np.float32),I,ao[:,0],col,gl[:,0],lw[:,0],zone[:,0].round().astype(int));return MEM['saltH']
# ------------------------------------------------------------------ the shell
def outline(th):
    """how far the edge of the shell is, all round.  0 is towards the head: broad shoulders, a hollow for the neck, and a soft point over the tail"""
    c=np.cos(th);s=np.sin(th);r=1/np.sqrt((s/.815)**2+(c/np.where(c>0,.90,1.00))**2);r=r*(1-.045*np.exp(-(s/.20)**2)*(c>0)+.035*np.exp(-((np.abs(th-math.pi)-0.)/.22)**2));return r*(1-.075*np.exp(-((np.abs(np.abs(th-math.pi)-.62))/.34)**2)+.030*np.exp(-((np.abs(np.abs(th-math.pi)-2.15))/.35)**2))
def shell_(n=640,m=1800,under=26):
    if 'shell' in MEM:return MEM['shell']
    f4=np.float32;q=np.linspace(0,1,n,dtype=f4)[:,None];th=np.linspace(0,TAU,m+1,dtype=f4)[:-1][None];ro=outline(th.astype(float)).astype(f4);r=ro*q*(1+.016*np.abs(np.sin(th*13))*ss(.90,1.,q).astype(f4)*(.4+.6*ss(1.2,2.6,np.abs(((th+math.pi)%TAU)-math.pi)).astype(f4)));x,z=r*np.sin(th),-r*np.cos(th)
    wx=.020*(soft(x*9+40,z*9+40,1)-.5)+.012*(soft(x*26+40,z*26+40,2)-.5);wz=.020*(soft(x*9+40,z*9+40,3)-.5)+.012*(soft(x*26+40,z*26+40,4)-.5);px,pz=x+wx,z+wz;D=np.stack([np.sqrt(((px-a)*(1.12 if abs(a)<.1 else .92))**2+((pz-b)*(1.18 if abs(a)<.1 else 1.0))**2) for a,b in SCU]).astype(f4);k=D.argmin(0);d1=np.take_along_axis(D,k[None],0)[0];np.put_along_axis(D,k[None],9.,0);d2=D.min(0);bd=(d2-d1)*.5;u=d1/(d1+d2)*2;del D
    qq=q*np.ones((1,m),f4);mg=qq>.845;mth=th*26/TAU*np.ones((n,1),f4);bm=(.5-np.abs(frac(mth)-.5))*TAU/26*.75;bd=np.where(mg,np.minimum(bm,np.abs(qq-.845)*.8),np.minimum(bd,np.abs(qq-.845)*.8));um=np.hypot((qq-.92)/.075,(frac(mth)-.5)*2);u=np.where(mg,um*.9,np.maximum(u,ss(.10,0.,np.abs(qq-.845))*.98)).astype(f4);kk=np.where(mg,20+np.floor(mth),k).astype(int)
    kc=np.minimum(k,12);cx,cz=SCU[kc,0].astype(f4),SCU[kc,1].astype(f4);ag=np.where(mg,frac(mth)*3.,np.arctan2(x+wx-cx,z+wz-cz));hk=tab(9)[kk,3];gr=u**1.15*np.where(mg,4,4+np.floor(3*hk))+.22*(soft(x*14+40,z*14+40,6)-.5);gr=np.where(mg,(qq-.86)*22,gr);gf=np.abs(frac(gr)-.5)*2;gl=np.exp(-((1-gf)/.24)**2)*ss(.08,.25,u)*ss(1.,.9,u)*~mg              # the years: a ring for each
    ray=soft(ag*5.5+kk*7+40,u*1.6+kk*3,7)*.6+soft(ag*15.+kk*5+90,u*3.+kk,8)*.4;ray=mix(.42,ss(.40,.74,ray),ss(.10,.42,u))*(1.15-.55*u)*(.75+.5*soft(x*60+80,z*60+80,11));mr=ss(.50,.36,np.abs(frac(mth)-.5+.10*(soft(x*30+40,z*30+40,12)-.5)))*ss(.86,.885,qq+.012*soft(x*40+60,z*40+60,13))*ss(1.,.95,qq)*(.55+.6*soft(mth*9,qq*20,14));mr=mr*(.35+.9*ss(.42,.60,soft(mth*3.+7,qq*34,15)))*(1.25-1.6*np.abs(frac(mth)-.5));ray=np.where(mg,mr*.75,ray)      # tortoiseshell: amber that runs out from the middle of each plate
    b1,b2,k2=tiles(x*15+.4*np.sin(z*9)+40,z*15+.4*np.sin(x*8)+40,4,.85);salt=np.exp(-(b2/.10)**2);sv=.4+.6*tab(9)[(k2*255).astype(int),7]
    h=.200*(1-qq**2.5)**.88+.014*ss(0,.020,bd)+.010*(1-u)-.0030*gl+.0022*salt+.0025*(soft(x*50+60,z*50+60,16)-.5);h=h+.020*np.exp(-(x/.035)**2)*(np.abs(z)<.85)*ss(0,.03,bd);seam=np.exp(-(bd/(.0026+.0030*soft(x*20+40,z*20+40,9)))**2)*(.55+.9*soft(x*7+40,z*7+40,10));halo=np.exp(-bd/.020)*(.5+soft(x*7+40,z*7+40,10))
    tone=(.75+.5*tab(9)[kk,5])*(.85+.3*k2);rgb=mix(np.array([.024,.060,.070]),np.array([.30,.150,.040]),ray[...,None])*tone[...,None];rgb=mix(rgb,np.array([.42,.40,.42]),(salt*.36*sv)[...,None]);rgb=rgb*(1-.33*gl[...,None])
    # the rim has a thickness and turns under
    t=np.linspace(0,1,under+1,dtype=f4)[1:,None];a=t*math.pi;e0=h[-1:];ru=ro*(1+.016*np.abs(np.sin(th*13))*(.4+.6*ss(1.2,2.6,np.abs(((th+math.pi)%TAU)-math.pi))));rr=ru*(1+.012*np.sin(np.minimum(a,math.pi*.5)*1.)-.16*np.clip((t-.35)/.65,0,1));yy=e0-.030*(1-np.cos(np.minimum(a*1.4,math.pi)))-.030*np.clip((t-.5)/.5,0,1)
    XU=np.stack([rr*np.sin(th),yy*np.ones_like(rr),-rr*np.cos(th)],-1);X=np.concatenate([np.stack([x,h,z],-1),XU]).astype(f4);ext=lambda v,s=1.:np.concatenate([v,np.repeat(v[-1:],under,0)*(1-t.reshape((-1,)+(1,)*(v.ndim-1)))**s]).astype(f4);fd=ext;N=nor(X,False,True,A3(0,-1,0)).astype(f4);I=net(n+under,m,False,True)
    rgb=np.concatenate([rgb,np.repeat(rgb[-1:],under,0)*(1-.55*t[...,None])]).astype(f4);kk=np.concatenate([kk,np.repeat(kk[-1:],under,0)]);gl=fd(gl);rd=np.hypot(X[...,0],X[...,2])
    MEM['shell']=dict(X=X,N=N,rgb=rgb,seam=fd(seam),halo=fd(halo),gl=gl,k=kk,rd=rd,ray=fd(ray*(1-.5*salt)),sal=fd(salt*sv),I=I,Ig=I[gl.reshape(-1)[I].max(1)>.10],shade=fd(np.ones_like(h)));return MEM['shell']
def plate_order(at,yaw,size,feet=(0,0)):
    """the thirteen plates, the one under the feet first, then wider and wider"""
    c,s=math.cos(yaw),math.sin(yaw);x,z=(feet[0]-at[0])/size,(feet[1]-at[2])/size;p=A3(c*x-s*z,s*x+c*z);return np.argsort(np.hypot(*(SCU-p).T),kind='stable')
# ------------------------------------------------------------------ skin
def scales(name,u,v,seed,small=0.):
    """the mosaic on arms and neck: bright lines between, a small hill in each, amber in some"""
    if name not in MEM:b1,b2,k=tiles(u+40,v+40,seed,.70);MEM[name]=(np.exp(-(b2/.075)**2),ss(0,.32,b2),k,soft(u*2.3+40,v*2.3+40,seed+3),soft(u*.7+20,v*.7+20,seed+4))
    ln,dome,k,m1,m2=MEM[name];am=ss(.25,.95,k)*(.35+.65*m1);col=mix(np.array([.022,.060,.062]),np.array([.180,.104,.040]),am[...,None]);col=mix(col,np.array([.060,.110,.070]),(ss(.5,.85,m2)*.6)[...,None])*(.50+.55*dome[...,None]);return ln,mix(col,np.array([.36,.31,.22]),(ln*.62)[...,None]),dome*am,dome
CREAM=np.array([.34,.285,.185])
def flipper(s_,ph,front=True):
    """one arm.  it is thick at the shoulder and thin behind, the light side below; the beat runs from the shoulder to the tip, and the thin rear edge comes a little later.  gives points, colour, lines of light, amber, distance from the shoulder"""
    n,m=(210,132) if front else (110,96);v=np.linspace(0,1,n)[:,None];f=np.linspace(0,TAU,m+1)[None,:-1];x=np.cos(f);up_=np.sin(f)
    if front:
        L_=1.16;an=mix(1.02,1.98,v**1.25)+.30*math.sin(ph)*(.35+.65*v)+.10*np.sin(ph-2.2*v)*v;half=np.interp(v,[0,.10,.25,.42,.60,.78,.90,1.],[.150,.178,.200,.178,.138,.104,.080,.052]);tau=.092*(1-v)**.8+.010;flap=(.30+.55*v)*np.cos(ph-1.35*v)*.62;tw=.42*np.sin(ph-1.1*v)*(.25+.75*v);S=A3(.46,-.030,-.56);late=.055*np.cos(ph-1.35*v-1.1)*v
    else:
        L_=.50;an=mix(2.30,2.62,v)+.22*math.sin(ph+2.)*(.4+.6*v);half=np.interp(v,[0,.2,.45,.7,.88,1.],[.100,.125,.150,.150,.118,.062]);tau=.058*(1-v)**.7+.008;flap=(.2+.6*v)*np.cos(ph+1.2-1.2*v)*.30;tw=.25*np.sin(ph+1.4-v)*v;S=A3(.40,-.045,.58);late=.030*np.cos(ph+.2-1.2*v)*v
    from scipy.ndimage import gaussian_filter1d;half=gaussian_filter1d(half,n*.05,axis=0,mode='nearest');e=np.clip((v-.90)/.10,0,1);half=half*np.sqrt(np.clip(1-e**2.2,0,1))+1e-4;ds=L_/(n-1);cf=np.cos(flap);cx=np.cumsum(np.sin(an)*cf*ds,0);cz=-np.cumsum(np.cos(an)*cf*ds,0);cy=np.cumsum(np.sin(flap)*ds,0);fx,fz=np.cos(an),np.sin(an)                    # (fx, fz) points to the front edge: forward is -z
    c=half*(x*.5+.5-.5)*1.;prof=np.sqrt(np.clip(1-x**2,0,1))*(.60+.40*x)*(1-.35*np.clip(-x,0,1));y=np.sign(up_)*prof*tau*np.where(up_>0,1.,.62)*np.minimum(1,half/.05);saw=1+.02*np.sin(v*70)*np.clip(-x,0,1)**4*ss(.1,.4,v);cc=half*x*saw-.028*np.sin(v*math.pi)*(1 if front else .3);yy=y*np.cos(tw)+cc*np.sin(tw)+late*np.clip(-x*.5+.5,0,1)**2
    X=np.stack([s_*(S[0]+cx+fx*cc*np.cos(tw)),S[1]+cy+yy*np.cos(flap),S[2]+cz-fz*cc*np.cos(tw)],-1);nm='arm' if front else 'leg';w=np.sign(x)*np.abs(x)**1.2
    ln,col,am,dome=scales(nm,(v*L_*(9.5 if front else 9.)+.35*w),(w*(1.9 if front else 1.6)*(np.maximum(half,.03)/.2)**.45+np.where(up_>0,0,9.)),3 if front else 6);band=ss(.62,.80,x)*(up_>0) if front else 0*x
    low=ss(.15,-.35,up_)[...,None]*np.ones((n,1,1));col=mix(col,CREAM*(.8+.4*soft(v*22,w*4+30,7))[...,None],low*.8);tone=(1-.35*np.exp(-((x-1)/.10)**2)*0)[...,None];ed=np.exp(-((np.abs(x)-1)/.018)**2)*np.ones_like(v);e_=np.stack([ln*(1-low[...,0])*ss(1.,.90,np.abs(x)),am*(1-low[...,0]),ed*.5],0)
    return X,col*tone,e_,v*np.ones_like(x),x*np.ones_like(v)
def neck_(p0,d0,u0,p3,d3,r0,r1,wr=1.,n=260,m=220):
    """thick skin in soft folds from p0 to p3.  d0, d3: the way it sets out and arrives.  u0: up"""
    l=np.linalg.norm(p3-p0)*.42;t=np.linspace(0,1,n)[:,None];a,b,c_,d=p0,p0+unit(d0)*l,p3-unit(d3)*l,p3;C=(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c_+t**3*d;T_=unit(np.gradient(C,axis=0));U=[unit(u0-T_[0]*(u0@T_[0]))]
    for i in range(1,n):q=U[-1]-T_[i]*(U[-1]@T_[i]);U.append(q/np.linalg.norm(q))
    U=np.array(U);S_=np.cross(U,T_);ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))][:,None]/r0;f=np.linspace(0,TAU,m+1)[None,:-1];x,y=np.sin(f),np.cos(f);r=mix(r0,r1,sm(t))
    S5=np.stack([np.sin(f)*2.2+20,np.cos(f)*2.2+20]);w=ln*1.55+.38*np.sin(f*2+1.+ln*.7)+.16*np.sin(f*5+ln*1.8)+.75*soft(ln*.8+9,(1+np.cos(f))*1.5+30,33);cr=lambda w,k:1-np.exp(-((frac(w)-.5)/k)**2);op_=soft(ln*1.7+5,(1+np.cos(f-1.))*2.2+11,39);fo=1-(1-cr(w,.13))*ss(.20,.55,op_);w2=ln*5.3+.7*np.sin(f*3+ln)+1.3*soft(ln*1.3+3,np.abs(f-math.pi)*2+3,34);fi=1-(1-cr(w2,.16))*ss(.30,.62,soft(ln*3.1+2,np.abs(f-math.pi)*3+7,40));low=ss(.05,-.65,y);am=wr*r*(.060+.030*low);R_=r*(1+.04*low)+am*(fo-.6)+.010*wr*r*(fi-.5)+.004*r*(soft(ln*22,f*18,35)-.5)
    X=C[:,None]+S_[:,None]*(x*R_*1.04)[...,None]+U[:,None]*(y*R_*(1-.06*low))[...,None];g,col,amb,dome=scales('neck',ln*5.2,np.abs(((f+math.pi)%TAU)-math.pi)*5.+0*ln,8);col=mix(col,mix(np.array([.080,.112,.070]),np.array([.185,.180,.100]),soft(ln*2.1+3,f*1.5+3,37)[...,None])*(.7+.5*soft(ln*9+3,f*7+3,38))[...,None],.62);g=g*.35;col=mix(col,CREAM*(.75+.5*soft(ln*7+0*f,f*5+9,36))[...,None],(low*.85)[...,None]);ao=(.50+.50*ss(.05,.85,fo))*(.80+.20*fi);col=col*(.66+.34*ss(0,.7,fo))[...,None]*(.86+.14*fi)[...,None]
    return X,nor(X,False,True,C[:,None]*np.ones((1,m,1))),col,g*(1-low),ao,ln*np.ones_like(f)*r0,f*r0*np.ones_like(ln),net(n,m,False,True)
def level(T,lit,part,n,hold=None,speed=None):
    """how bright each light of a list is.   lit: rows (second, number, colour or None, strength[, stays]).  gives brightness (n), colour weight (n), colour (n,3), seconds since it was lit (n)"""
    a=np.zeros(n);w=np.zeros(n);c=np.zeros((n,3));since=np.full(n,-9.)
    for e in lit or []:
        t,k,col,st=e[:4];stay=e[4] if len(e)>4 else hold is None;u=T-t
        if not part<=k<part+n or u<-.02:continue
        k-=part;q=ss(-.02,.10,u)*(.82+.22*math.exp(-max(u,0)/.6) if stay else math.exp(-max(u,0)/(hold or .7)))*st
        if col is not None:c[k]=(c[k]*w[k]+np.asarray(col,float)*q)/(w[k]+q+1e-9);w[k]=max(w[k],min(q*1.5,1))
        a[k]=max(a[k],q) if stay else 1-(1-min(a[k],1.6)/1.7)*(1-min(q,1.6)/1.7);a[k]=a[k] if stay else a[k]*1.7;since[k]=max(since[k],u) if since[k]<0 else min(since[k],u) if not stay else max(since[k],u)
    return a,w,c,since
def salt(T,at=(0,-13,-10),yaw=0.,size=46.,stroke=None,notes=None,wake=1.,bright=1.,head_up=0.,open_=1.,parts=('shell','limbs','head'),key=DEEP,lit=None,hold=.8,feet=None,smile=0.,gaze=None,turn_=0.,nod=0.,neck=None,wet=0.,cam=None,lamp=None,breath=0.,pool=None,spread=1.4,touch=None,calm=0.,under=1.):
    """Old Salt.   size: half the length of the shell in metres.   at: the middle of the shell's foot; its top is .22 size higher.   stroke: phase of the slow swimming.   notes: seconds, on each a ring of light runs out through the plates ([] none)
       wake 0..1: the light that is always there.   lit: rows (second, which, colour or None, strength[, stays]): which 0..12 a plate, 13 the rim, 14 15 the front arms (her left, her right), 16 17 the hind ones, 18 the head; see word.py.   feet=(x,z): from there the light runs out along the plates
       open_ 0..1 the eyes, smile 0..1, gaze: a place she looks at, turn_ nod head_up: the head, radians.   neck=(x,y,z): only for the head alone: where the neck goes, seen from the head (metres).   wet 0..1.   breath 0..1: the nostrils and the throat are wide.   pool: rows (x,z,radius,strength): warm light that falls on her from somebody's lanterns.   touch: rows (x,y,z,radius,(r,g,b)): coloured light in the skin of her head, for a hand that lies on her.   calm 0..1: she holds her head still and does not blink by herself.   under 0..1: how much of her can be seen below the water (0 for the hill and the hand, 1 for the whole animal under the feet)
       cam, lamp: where the camera and a lantern are, for the lantern in her eye"""
    st=TAU*T/9. if stroke is None else stroke;notes=[0.+4*j for j in range(-3,60)] if notes is None else notes;c,s=math.cos(yaw),math.sin(yaw);p_=.03*math.sin(st)*(1-calm);R=np.array([[c,0,s],[0,1,0],[-s,0,c]])@np.array([[1,0,0],[0,math.cos(p_),-math.sin(p_)],[0,math.sin(p_),math.cos(p_)]]);at=np.asarray(at,float)+A3(0,.012*size*math.sin(st-.8)*(1-calm),0)
    ringl=lambda r:sum(np.exp(-((r-.42*(T-b))/.10)**2)*sm((T-b)/.3)*math.exp(-max(T-b,0)/2.6) for b in notes if b>T-9 and b<T+.1)+0*r;tw=lambda k:.85+.15*np.sin(T*1.3+k*2.4);lv,lw,lc,since=level(T,lit,0,19,None if hold is None else hold)
    tint=lambda base,i,k=1.:tuple(mix(np.asarray(base,float),lc[i]*k,lw[i]));wr=lambda a,b:mix(a,b,wet)
    mats=[B.mat(wr(.82,.60),.6,.16,.38,.10,wr(.02,.22),grain='pores',per=230/size,deep=.0006*size,rim=.02,light=tint((1.,.52,.17),18)),B.mat(wr(.84,.62),.6,.18,.45,.12,wr(.02,.20),grain='pores',per=200/size,deep=.0006*size,rim=.015,light=tint((1.,.52,.17),18)),B.mat(wr(.66,.48),.7,.10,.35,.06,wr(.05,.30),grain='pores',per=300/size,deep=.0003*size,light=(1.,.6,.3)),B.mat(.07,1.,0,.25,0,1.,light=(1.,.66,.27)),
          B.mat(.45,1.,.10,.2,0,.35,light=SEA)]+[B.mat(.62,.9,.18,.35,.12,.18,grain='pores',per=60/size,deep=.0005*size,rim=.03,light=tint((1.,.52,.17),14+i)) for i in range(4)];MS,MR=len(mats),len(mats)+14;ONE=[]
    mats+=[B.mat(.55,.9,.10,.2,0,.14,light=tint(SEAM,i)) for i in range(14)]+[B.mat(.55,.9,.10,.2,0,.14,grain='hide',per=2.2,deep=.010,rim=.06,light=tint(AMBER,i,.8)) for i in range(14)];D=[]
    if 'shell' in parts:
        S=shell_();X,N,k=S['X'],S['N'],S['k'];w=ringl(S['rd']).astype(np.float32);kk=np.minimum(k,13).astype(np.int32);kk[k>=20]=13;a=lv[kk]
        if lit and feet is not None:                                             # from the feet outwards the light runs along the edges
            q=(A3(feet[0],0,feet[1])-at)@R/size;d=np.hypot(X[...,0]-q[0],X[...,2]-q[2]);near=np.array([d[kk==j].min() for j in range(13)]+[d[kk==13].min()]);a=a*ss(0,.22,since[kk]-(d-near[kk])/spread)
        tw_=tw(k);base=wake*tw_;e1=S['ray']**1.3*(base*(.15+.40*w)+.27*a)+S['halo']*(base*(.10+.35*w)+.42*a);e2=S['seam']*(base*(.42+1.2*w)+1.15*a)+S['sal']*(base*(.020+.05*w)+.03*a);e=(e1+e2)*bright
        if pool is not None:
            W_=X[...,[0,2]]@np.array([[R[0,0],R[2,0]],[R[0,2],R[2,2]]])*size+at[[0,2]];lum=sum(st_*np.exp(-(((W_[...,0]-x)**2+(W_[...,1]-z)**2)/(r_*r_))) for x,z,r_,st_ in pool);e=e+lum*(.35*S['ray']+.10+.5*S['halo'])*bright
        V=vt(X*size,N,S['rgb'],np.where(e2>e1,MS,MR)+kk,1.,X[...,0]*size,X[...,2]*size,e);ONE.append((put(V,R,at),S['I']));glass=None
        if w.max()>.02:V=vt(X*size+N*.16,N,S['rgb']*.3,4,1.,X[...,0]*size,X[...,2]*size,S['gl']*(.02+.85*w)*wake*bright);glass=B.body(put(V,R,at),S['Ig'],mats,ss=1,bl=1.,fade=.45*sm(w.max()*2)+.02,glow=1.5)
    if 'limbs' in parts:
        for i,(s_,front) in enumerate(((-1,True),(1,True),(-1,False),(1,False))):
            Y,col,(ln,am,ed),v,x=flipper(s_,st,front);rg=ringl((.95 if front else 1.)+v*.8);a=lv[14+i]*ss(0,.45,since[14+i]-v*.35) if lit else 0.;e=(ln*(wake*(.26+1.1*rg)+.95*a)+am*(wake*(.08+.3*rg)+.42*a)+ed*(wake*.12+.5*a))*(1-.40*v)*bright;N=nor(Y,False,True,Y.mean(1,keepdims=True));ONE.append((put(vt(Y*size,N,col,5+i,1.,Y[...,0]*size,Y[...,2]*size,e),R,at),net(*Y.shape[:2],False,True)))
        v=np.linspace(0,1,60)[:,None];f=np.linspace(0,TAU,49)[None,:-1];Y=np.stack([.060*(1-v)**.8*np.cos(f)+.025*np.sin(st-1)*v**2,-.050+.034*np.sin(f)*(1-v)**.8-.02*v,.94+.20*v+0*f],-1);ONE.append((put(vt(Y*size,nor(Y,False,True,Y.mean(1,keepdims=True)),(.06,.075,.055),1,1.,0,0,.0),R,at),net(60,48,False,True)))
    out=dict(bodies=D,lights=[],parts=[]);hd=None
    if 'head' in parts:
        P,M,Ih,ao,col,gl,lo,zone=headclay();hs=HS*size;Hh=np.diag([-1.,1.,-1.]);pit=.05*math.sin(st*.5+1)*(1-calm)-head_up-nod;Pi=np.array([[1,0,0],[0,math.cos(pit),-math.sin(pit)],[0,math.sin(pit),math.cos(pit)]]);yw=.05*math.sin(T*.35)*(1-calm)+turn_;Yw=np.array([[math.cos(yw),0,math.sin(yw)],[0,1,0],[-math.sin(yw),0,math.cos(yw)]]);G=R@Yw@Hh@Pi;C=at+R@(HEAD+A3(0,.12*math.sin(head_up),0))*size;hd=(G,C,hs)
        X=P;br=.5+.5*math.sin(T*.7)
        if smile>0 or breath>0:                                                     # the corner of the mouth goes up and back, the cheek fills;   the throat and the nostrils when she breathes
            g=lambda c,r:np.exp(-((np.abs(X[:,0])-c[0])**2+(X[:,1]-c[1])**2+(X[:,2]-c[2])**2)/(r*r));q1,q2=g((.55,.0,.02),.20),g((.50,-.10,.16),.16);q3=g((0,-.35,-.05),.36);X=X+np.stack([np.sign(X[:,0])*(.016*q1*smile),.050*q1*smile+.012*q2*smile,-.018*q1*smile],1).astype(np.float32)+M*((q3*.05+g((.05,.08,.83),.05)*.012)*breath)[:,None].astype(np.float32)
        a=lv[18];hot=float(ringl(np.array(1.1)));e=gl*(wake*(.10+.7*hot)+.85*a)*bright;L=[(vt(X,M,col,zone,ao,np.arctan2(P[:,0],P[:,2]+.10)*.55*hs,np.arctan2(P[:,1],np.hypot(P[:,0],P[:,2]+.10))*.55*hs,e),Ih)];bl=math.exp(-(frac(T/7.3)*7.3-3.6)**2/(.05*(1+size/12.)))*(1-calm);sh=1-open_*(1-bl)
        loc=lambda p:((np.asarray(p,float)-C)@G)/hs
        for s_ in(-1,1):
            ec=EYE*[s_,1,1];d=unit(LOOK*[s_,1,1])
            if gaze is not None:t_=unit(loc(gaze)-ec);d=unit(d+(t_-d*(t_@d))*min(1,.36/max(np.linalg.norm(t_-d*(t_@d)),1e-6))) if (t_@d)>-.2 else d
            up=unit(A3(-s_*.17,1,0));L.append(eye_(ec,ER,d,3,white=(.115,.066,.030),up=up,cam=None if cam is None else loc(cam),lamp=None if lamp is None else loc(lamp),side=s_,spark=mix(1.,.0,ss(.55,.95,sh)),seed=s_+2));d2=unit(LOOK*[s_,1,1]);L.append(lids_(ec,ER,unit(d2+.25*(d-d2)),mix(.55,-.02,sh),mix(.62-.16*smile,.055,sh),(.145,.165,.105),1,up=up,rgb2=(.24,.225,.135)))
        V,I_=weld(L);V=put(V,G,C,hs)
        for x,y,z,r_,rgb in touch or():                                             # light in the skin: a soft patch, and a thin ring that runs out of it.  the colour lies in the skin, e is its strength
            c_=np.asarray(rgb,float);k_=float(c_.max())
            if k_<=.002:continue
            d_=np.linalg.norm(V[:,:3]-A3(x,y,z),axis=1);w_=np.exp(-(d_/r_)**2)*k_;V[:,6:9]=mix(V[:,6:9],(c_/k_*.30)[None],np.clip(w_*1.6,0,.96)[:,None]);V[:,13]+=w_*.17;z_=int(V[d_.argmin(),9]);V[(w_>.004)&(V[:,9]==z_),9]=len(mats);mats.append(mats[z_][:8]+[float(v) for v in c_/k_]+mats[z_][11:])
        ONE.append((V,I_))
        p0=C+G@A3(0,-.055,-.52)*hs;d0=G@A3(0,-.02,-1.);u0=G@A3(0,1.,0)
        if neck is None:p3=at+R@A3(0,-.21,-.62)*size;d3=R@A3(0,-.10,1.);r1=.43*hs
        else:p3=C+np.asarray(neck,float);d3=unit(A3(0,-1.,0)*.8+.2*unit(np.asarray(neck,float)));r1=.64*hs
        X,N,cn,g,ao_,s1,t1,I_=neck_(p0,d0,u0,p3,d3,.485*hs,r1);e=g*(wake*(.09+.5*hot)+.6*a)*bright;ONE.append((vt(X,N,cn,1,ao_,s1,t1,e),I_));out.update(head=C,turn=G,hs=hs,nose=C+G@A3(0,-.02,.862)*hs,eyes=[C+G@(EYE*[s_,1,1]+unit(LOOK*[s_,1,1])*ER)*hs for s_ in(-1,1)])
    if ONE:V,I_=weld(ONE);D+=water_line(B.body(V,I_,mats,ss=2,bl=9.,key=key),under)
    if 'shell' in parts and glass:D.append(glass)
    return out
def salt_at(T,H,yaw,size=30.,**k):
    """Old Salt, set down so that the middle of her head is at H"""
    c,s=math.cos(yaw),math.sin(yaw);h=(HEAD+A3(0,.12*math.sin(k.get('head_up',0)),0))*size;return salt(T,A3(*H)-A3(c*h[0]+s*h[2],h[1],-s*h[0]+c*h[2]),yaw,size,**k)
def seats(g,cam=None,n=7,spots=None,low=.42):
    """n places on the line of the hill, from the neck to the brow, like lamps along a road.   g: what salt() gave.  cam: the camera of the shot; look for the places ONCE, at one moment when she is up, keep the list and give it back as spots= in every picture: then they stay on her skin
       each: at, up for frog(...), and spot (where that is on her head)"""
    G,C,hs=g['turn'],g['head'],g['hs']
    if spots is None:
        V=g['bodies'][0]['V'];P,N=V[:,:3].astype(float),V[:,3:6];k=P[:,1]>.02*hs;P,N=P[k],N[k];e,a=np.asarray(cam[0],float),np.asarray(cam[1],float);f=unit(a-e);r=unit(np.cross(f,A3(0,1,0)));u=np.cross(r,f);d=P-e;z=d@f;x,y=(d@r)/z,(d@u)/z;m=160;b=np.clip(((x-x.min())/(np.ptp(x)+1e-9)*m).astype(int),0,m-1);top=np.full(m,-9.);np.maximum.at(top,b,y);j=np.zeros(m,int);o=np.argsort(y);j[b[o]]=o
        hi=top.argmax();lim=y.min()+low*(top.max()-y.min());B_=hi
        while B_<m-1 and top[B_+1]>lim:B_+=1
        A_=hi
        while A_>0 and top[A_-1]>top.max()-.10*np.ptp(y):A_-=1
        q=[j[int(round(i))] for i in np.linspace(B_,A_,n)];spots=[]                      # from the neck (right in the picture) to the brow (left)
        for i in q:w=np.linalg.norm(P-P[i],axis=1)<.06*hs;nn=unit(N[w].mean(0)*.45+A3(0,1,0));spots.append((G.T@(P[i]-C)/hs,G.T@nn))
    return [dict(at=C+G@p*hs,up=G@q,spot=(p,q)) for p,q in spots]
def spot(g,near,r=.05):
    """the place on her head next to a point of the world, kept in her own measure.  look for it once, then on_skin(g,spot) in every picture"""
    G,C,hs=g['turn'],g['head'],g['hs'];V=g['bodies'][0]['V'];d=np.linalg.norm(V[:,:3]-A3(*near),axis=1);w=np.exp(-(np.maximum(d-d.min(),0)/r)**2);return G.T@(V[d.argmin(),:3]-C)/hs,G.T@unit((V[:,3:6]*w[:,None]).sum(0))
def on_skin(g,s):
    """-> place, way the skin looks there: for the hand of somebody (family: 'touch') or a frog"""
    return g['head']+g['turn']@s[0]*g['hs'],g['turn']@s[1]
def runoff(g,T,a,b,n=90,seed=4,col=(.50,.46,.62)):
    """water that runs off her while she comes up (from second a) and drips on until b.   gives streaks for parts and rings for the water"""
    G,C,hs=g['turn'],g['head'],g['hs'];P,M=headclay()[:2];r=np.random.default_rng(seed);k=np.nonzero(((M@G.T)[:,1]<-.15)&((M@G.T)[:,1]>-.95)&(P[:,2]>-.5))[0][::7];k=k[r.integers(0,len(k),n)];X=C+(P[k]@G.T)*hs;per=r.uniform(.55,1.5,n);ph=r.random(n);pa,ri=[],[]
    for i in range(n):
        c=(T/per[i]+ph[i]);born=T-(c%1.)*per[i];u=T-born;s_=ss(a,a+.8,born)*(1-ss(b-2.5,b,born))
        if s_<=.02 or X[i,1]<.05:continue
        y0=X[i,1]-.004*hs;fall=math.sqrt(2*y0/9.8)
        if u<fall:y=y0-4.9*u*u;l=min(9.8*u*.030+.02,.5);pa.append([X[i,0],y,X[i,2],X[i,0],min(y+l,y0),X[i,2],.010+.0012*hs,*(np.array(col)*.55*s_*min(1,u/.12)),0.])
        elif u<fall+.9:v=u-fall;ri.append([X[i,0],X[i,2],.05+.7*v,.018+.03*v,*(np.array(col)*.30*s_*math.exp(-v/.35)*(1-v/.9)),0.])
    for j in range(5):                                                                   # slow wide rings from the place where she came up
        t0=a+.15+j*(.8+.13*j);v=T-t0
        if 0<v<5. and t0<b:ri.append([C[0],C[2],hs*(.55+.02*j)+1.7*v,.10+.10*v,*(np.array(col)*.20*min(1,v/.6)*math.exp(-v/1.7)*(1-v/5.)),0.])
    return pa,ri
