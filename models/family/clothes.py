"""what they wear.   every piece is a dict: X N I (fine net), col, m (which material), s t (for the grain), X0 (where it lay before it was let fall), kind (how the bones carry it)"""
from body import *
from scipy.spatial import cKDTree
SKIN,EYE,HAIR,KNIT,WOOL,QUILT,DENIM,LEATHER,CORD,RUBBER=range(10)
COL=dict(father=dict(coat=(.055,.075,.145),trs=(.045,.060,.115),boot=(.075,.045,.027),neck=(.115,.115,.125)),mother=dict(coat=(.36,.040,.036),trs=(.035,.035,.045),boot=(.050,.030,.022),scarf=(.60,.52,.42)),
 teen=dict(coat=(.125,.145,.062),trs=(.040,.042,.055),boot=(.060,.050,.045),neck=(.34,.30,.25)),child=dict(coat=(.03,.20,.22),trs=(.17,.115,.065),boot=(.055,.035,.028),scarf=(.55,.105,.045)),smallest=dict(coat=(.62,.34,.035),trs=(.050,.068,.125),boot=(.20,.030,.026)))
HEM=dict(father=.775,mother=.67,teen=.735,child=.665,smallest=.530)
def part(X,N,I,col,m,kind,s=None,t=None,X0=None,**k):
    X=np.asarray(X,np.float32);n=len(X);col=np.broadcast_to(np.asarray(col,np.float32),(n,3)).copy();return dict(X=X,N=np.asarray(N,np.float32),I=np.asarray(I,np.int32),col=col,m=m,kind=kind,s=X[:,0]+X[:,2] if s is None else np.asarray(s,np.float32),t=X[:,1] if t is None else np.asarray(t,np.float32),X0=X if X0 is None else np.asarray(X0,np.float32),**k)
def armness(X,J,k,h):
    """1 on the sleeves, 0 on the body, and how far down the sleeve"""
    s,t,d,ax=armpos(X,J);S=np.where((s>0)[:,None],J['armL'],J['armR']);n=np.where((s>0)[:,None],nrm([.93,-.37,0]),nrm([-.93,-.37,0]));q=((X-S)*n).sum(1)-.020*k;ay=S[:,1]-.112*k;q=np.minimum(q,(np.abs(X[:,0])-np.abs(S[:,0])+.004*k)*.951+(X[:,1]-ay)*.309+.30*k*ss(-.012*k,.035*k,X[:,1]-ay));on=ss(.150*k,.120*k,d)*ss(-.4,-.2,t);return ss(-.012,.012,q)*on,t,np.where(on>.5,q,.2)
def folds(X0,J,k,h,a,t,seed,sleeve=.0055,arm=.0035,skirt=(9,.006),hi=0,hem=0,buckle=.0030):
    """what weight and movement leave in cloth: crumples in the bend of the arm, pulls from the armpit, waves at the hem"""
    x,y,z=X0.T;b=1-a;ph=armround(X0,J);L_=.26*h/1.8;n1=fbm(X0*9,2,seed);n2=fbm(X0*5,2,seed+4);p=(t-1)*L_/(.036*h/1.8+.004)+.55*np.cos(ph-.3)+1.3*n1;w=np.exp(-((t-1.02)/.26)**2)*(.30+.70*(.5+.5*np.cos(ph-.2))**1.5)+.55*ss(1.28,1.55,t)*ss(1.74,1.64,t);D=a*sleeve*hills(p)*w*(.6+.8*np.clip(n2+.4,0,1))
    D+=a*sleeve*.7*hills((t*L_*1.0+.045*ph)/(.060*h/1.8)+1.5*n2)*np.exp(-((t-.32)/.24)**2)*np.clip(.6+n1,0,1)
    pit=np.stack([np.abs(x)-J['armL'][0]*.88,y-(J['armL'][1]-.075*h/1.8*1.3),z],1);r=np.linalg.norm(pit*[1,1,.8],axis=1);an=np.arctan2(pit[:,1],-pit[:,0]);D+=b*arm*.6*hills(an*1.7+1.8*n1+seed)*np.exp(-((r-.115*k)/(.055*k))**2)*np.clip(.35+1.3*n2,0,1)
    D+=b*buckle*hills((y+.35*np.abs(x))/(.105*h/1.8)+1.6*n2+seed*.3)*np.exp(-((y-J['waist'][1]+.02)/(.13*h/1.8))**2)*np.clip(.4+1.2*n1,0,1)
    f,A_=skirt;az=np.arctan2(x,z);D+=b*A_*hills(az*f/2/np.pi+.9*fbm(np.stack([np.cos(az)*1.6,np.sin(az)*1.6,y*2.2],1),2,seed+2),.9)*ss(hi,hem,y)**1.3
    return D
# ---------------------------------------------------------------- wool coats, let fall on the body
def coat(who,ease=1.,flare=1.,thick=.012,H=.0095,sleeves=(.080,.068,.058),neckr=1.,waist=1.,gx=(1.0,1.05),gs=(1.005,1.022),bend=.26,blow=0.,trous=None,slen=.88):
    c,J,k=nude(who);h=TALL[who][0];f=TALL[who][2];y=TALL[who][1];hem=HEM[who];sh=J['armL'][1];hi,wa,ch,ne=J['hip'][1],J['waist'][1],J['chest'][1],J['neck'][1];g=Clay();e=.022*ease
    st=[(0,hem-.06,.004,(.168*k+e)*flare,0,0,1,.80),(0,hi-.03*h,.002,(.166*k+e)*(1+.45*(flare-1)),0,0,1,.79),(0,wa+.012*h,0,(.150*k*(1-.06*f)+e)*waist,0,0,1,.79+.08*y),(0,ch+.02*h,-.002,.164*k*(1-.05*f)+e,0,0,1,.77),(0,sh-.022*h,-.006,.150*k*(1-.05*f)+e*.8,0,0,1,.74)];g.tube(st,k=.02,n=21)
    g.tube([(-J['armL'][0]*.93,sh+.004*h,-.010*h,.057*k+e*.45),(0,sh+.016*h,-.012*h,.064*k+e*.45),(J['armL'][0]*.93,sh+.004*h,-.010*h,.057*k+e*.45)],k=.06,n=9)
    for s in 'LR':S,E,W=J['arm'+s],J['elb'+s],J['wri'+s];a,b,d=[v*k for v in sleeves];g.tube([(*S,a),(*(S+(E-S)*.5),(a+b)/2),(*E,b),(*(E+(W-E)*.6),(b+d)/2),(*(E+(W-E)*(1.30)),d)],k=.028,n=17)
    lo=(-abs(J['wriL'][0])-.12,min(hem-.03,J['wriL'][1]-.12),-.36);hi_=(abs(J['wriL'][0])+.12,ne+.10,.36);X,Q=quadnet(g,lo,hi_,H);s,t,d,ax=armpos(X,J);arm=(t>.35)&(d<.13*k+.02);cut=(X[:,1]>hem)|arm;cut&=~((t>1.0+slen)&arm);nr=.076*k*neckr;cut&=~((np.hypot(X[:,0],(X[:,2]+.012*h)*.95)<nr)&(X[:,1]>sh));X,Q=keep(X,Q,cut);X,Q=biggest(X,Q);X,on=tidyhem(X,Q);X0=X.copy()
    if trous is not None:n0=len(c.s);c.p+=[(t_,op,i0+n0,n,kk,p) for t_,op,i0,n,kk,p in trous.p];c.s+=trous.s
    B=c.field((lo[0],min(hem-.05,lo[1]),lo[2]),hi_,.0065);tp=armpos(X,J)[1];pin=on&(X[:,1]>sh)|((tp>1.70)&(armpos(X,J)[2]<.090*k))   # held at the neck and at the wrists
    def grow(m,v):
        s,t,d,ax=armpos(m.astype(np.float32),J);arm=ss(.1,.45,t)*(d<.13*k+.02);al=np.abs((v*ax).sum(1));a=gs[0]+(gs[1]-gs[0])*al+.06*al*np.exp(-((t-1.)/.25)**2);a=a*(1-.05*(1-al)*ss(1.75,1.9,t));lw=ss(wa+.05,hem,m[:,1]);b=gx[0]+(gx[1]-gx[0])*lw*(1-np.abs(v[:,1]))+.012*np.abs(v[:,1]);return b*(1-arm)+a*arm
    X=drape(X,Q,B,pin,grow,thick=thick,fric=.5,bend=bend,steps=260,blow=lambda p:np.stack([0*p[:,0],0*p[:,0],-blow*ss(hi,hem,p[:,1])],1));X,_=tidyhem(X,Q,4);X=calm(X,Q,X0,J,k);return X,Q,X0,J,k
def calm(X,Q,X0,J,k,n=40):
    """under the arms there is always too much cloth: evened out"""
    W=near(Q,len(X));g=np.asarray(W.sum(1));d=np.min([np.linalg.norm((X0-J['arm'+s]-np.array([q*.01,-.125,0])*k)*[1,.75,.75],axis=1) for s,q in(('L',1),('R',-1))],0);w=(.92*ss(.150*k,.075*k,d))[:,None];X=X.astype(float)
    for _ in range(n):X=X+w*.6*((W@X)/g-X)
    return X.astype(np.float32)
def wool(who,X,Q,X0,J,k,col,open_x=-.030,buttons=(),bx=-.012,pockets=None,belt=None,vent=True,yoke=False,step=.0040,cuff=1.72,m=WOOL,big=0.,fold={}):
    """seams, front edge, pockets, cuffs, hem: worked into the fallen cloth"""
    h=TALL[who][0];hem=HEM[who];X,Q,X0=finer(X,Q,2,(X0,));I=tris(Q,X);N=normals(X,I);a,t,q=armness(X0,J,k,h);X=X+N*folds(X0,J,k,h,a,t,WHO.index(who)+1,hi=J['hip'][1]+.05,hem=hem,**fold)[:,None];N=normals(X,I);b=1-a;x,y,z=X0.T;front=ss(-.01,.03,z);D=np.zeros(len(X));shade=np.ones(len(X));sh=J['armL'][1];ne=J['neck'][1]
    f_=b*front;D+=step*f_*ss(-.0012,.0012,x-open_x)*ss(.16*k,.09*k,x);D+=f_*seam(x-open_x-.010,.0013,.0010);shade*=1-.30*f_*np.exp(-((x-open_x+.001)/.0022)**2)
    D+=seam(q,.0022,.0026)*(np.abs(t)<.5)*(np.linalg.norm(X0-np.where((x>0)[:,None],J['armL'],J['armR']),axis=1)<.16*k)
    top=ss(ne-.10*h,ne-.05*h,y)*b;D+=top*seam(z+.012*h+.010,.0018,.0018);back=b*ss(.0,-.03,z)
    D+=back*seam(x,.0016,.0014)*(y<sh+.02);
    if vent:D+=.003*back*ss(-.001,.001,x)*ss(.10,.05,x)*ss(hem+.24*h/1.8,hem+.22*h/1.8,y);shade*=1-.35*back*np.exp(-((x)/.002)**2)*ss(hem+.24*h/1.8,hem+.22*h/1.8,y)
    if yoke:D+=back*seam(y-(sh-.085*h/1.7),.0018,.0020)
    side=b*np.exp(-(z/.004)**2)*(y<sh-.12*h);D-=.0012*side
    D+=a*seam((t-cuff)*.26*h/1.8,.0018,.0022);D+=b*seam(y-hem-.030,.0016,.0012);D+=.0016*b*ss(hem+.030,hem+.028,y);D+=.0016*a*ss(cuff,cuff+.01,t)
    if pockets:
        px,py,pw,ph,an=pockets;c_,s_=math.cos(an),math.sin(an);u=(np.abs(x)-px)*c_+(y-py)*s_;v=-(np.abs(x)-px)*s_+(y-py)*c_;sd=np.maximum(np.abs(u)-pw,np.abs(v)-ph);D+=f_*(.0042*ss(.0012,-.0012,sd)+seam(sd+.006,.0012,.0012));shade*=1-.32*f_*np.exp(-((v+ph+.001)/.0026)**2)*(np.abs(u)<pw)
        if big:u2=u;v2=v+big*.55;sd=np.maximum(np.abs(u2)-pw*1.02,np.abs(v2)-big*.55);D+=f_*(.0045*ss(.0012,-.0012,sd))
    if belt:
        by,bw=belt;v=y-by;D+=b*(.0050*ss(.0014,-.0014,np.abs(v)-bw)+seam(np.abs(v)-bw+.005,.0011,.0010));shade*=1-.30*b*np.exp(-((np.abs(v)-bw-.001)/.0026)**2)
    D+=.0011*fbm(X0*34,3,WHO.index(who)*3)+.0005*fbm(X0*130,2,40)
    X=evenhem(X+N*D[:,None],I,40,7);N=normals(X,I);cc=np.asarray(col)[None]*shade[:,None]*(1+.10*fbm(X0*22,3,9)+.10*fbm(X0*300,2,19))[:,None]
    X,I,src=lip(X.astype(np.float32),N,I,.0095,.016);N=normals(X,I);cc=inside(cc[src],len(D),.6);o=[part(X,N,I,cc,m,'coat',s=X0[src,0]+X0[src,2]*.9,t=X0[src,1],X0=X0[src],arm=a[src],lip=(np.arange(len(X))>=len(D))*1.)]
    # buttons
    if len(buttons):
        kd=cKDTree(X0[:,:3]);c=Clay();at=[]
        for by in buttons:
            i=kd.query((bx,by,.16*k))[1];
            for _ in range(4):
                d=X0-np.array([bx,by,0]);w=np.where((X0[:,2]>.02),np.hypot(d[:,0],d[:,1]),9);i=int(w.argmin())
            p,n=X[i],N[i];at.append(X0[i]);F=frame(n,(0,1,0));R=np.stack([F[2],F[1],F[0]]);r=.0112;c.egg(p+n*.003,(r,r,.0042),.001,R=R);c.egg(p+n*.0088,(r*.66,r*.66,.0036),.0015,op=1,R=R)
            for sx in(-1,1):c.egg(p+n*.004+R[0]*sx*.0024,(.0012,.0012,.006),.0004,op=1,R=R)
        P0=np.array([X[cKDTree(X0).query(a_)[1]] for a_ in at]);Y,M,I2=c.mesh(P0.min(0)-.02,P0.max(0)+.02,.0014);j=cKDTree(P0).query(Y)[1];o.append(part(Y,M,I2,(.030,.024,.022),LEATHER,'coat',X0=np.array(at)[j],arm=np.zeros(len(Y))))
    return o
def collar(who,Xc,Nc,J,k,col,stand=.040,leaf=.062,point=.030,phi=162,rx=.079,rz=.074,drop=.040,m=WOOL,y0=None,lean=.010,seed=1,cut=.0):
    """a collar: up from the neck, over, and down on the shoulders"""
    h=TALL[who][0];n,v=241,70;a=np.radians(np.linspace(-phi,phi,n));t=np.linspace(0,1,v);cz=-.012*h;y0=J['neck'][1]-.004*h if y0 is None else y0;fr=(1-np.cos(a))/2;by=y0-drop*fr**1.6;S=np.stack([np.sin(a),0*a,-np.cos(a)],1);lf=leaf+point*ss(.70,.98,fr);sd=stand*(1-.25*fr);G=np.zeros((n,v,3))
    for j,q in enumerate(t):
        up=np.clip(q/.36,0,1);dn=np.clip((q-.44)/.56,0,1);r_=-lean*up+0*fr;y_=by+sd*up;th=np.clip((q-.36)/.08,0,1)*math.pi;r_=r_+.0065*(1-math.cos(th));y_=y_+.0065*math.sin(th);r_=r_+dn*lf*(.42+.30*fr);y_=y_-dn*lf*(.88-.10*fr);G[:,j]=S*(np.array([rx,1,rz])*k)+S*r_[:,None];G[:,j,1]=y_;G[:,j,2]+=cz+.012*fr*0
        G[:,j]+=np.array([0,0,1.])*(dn*.016*ss(.6,1.,fr))[:,None]
    G+=S[:,None]*(.0030*fbm(np.stack(np.broadcast_arrays(a[:,None]*3.,t[None]*2,seed*3.),-1),3,seed)*ss(.4,1,t)[None])[...,None];X=G.reshape(-1,3).astype(np.float32);kd=cKDTree(Xc)
    for _ in range(5):
        d,i=kd.query(X,k=6);q=((X[:,None]-Xc[i])*Nc[i]).sum(2).mean(1);need=np.tile(.0035+.0060*ss(.44,.54,t),n);X=X+Nc[i[:,0]]*(np.maximum(need-q,0)*(np.tile(t,n)>.42))[:,None]
        G=X.reshape(n,v,3).astype(float)
        for _ in range(12 if _<4 else 6):H_=G.copy();H_[1:-1]+=.5*(G[:-2]+G[2:]-2*G[1:-1])*.5;G=H_.copy();G[:,1:-1]+=.25*(H_[:,:-2]+H_[:,2:]-2*H_[:,1:-1])
        X=G.reshape(-1,3)
    i,j=np.meshgrid(np.arange(n-1),np.arange(v-1),indexing='ij');p=i*v+j;I=np.stack([p,p+1,p+v,p+v,p+1,p+v+1],-1).reshape(-1,3);N=normals(X,I);T_=np.tile(t,n);out=((N*np.repeat(S,v,0)).sum(1)*(T_>.5)).sum()
    if out<0:I=I[:,::-1].copy();N=-N
    X=evenhem(X+N*(seam((1-T_)*leaf-.007,.0012,.0012)*(T_>.5))[:,None],I,14,8);X,I,src=lip(X.astype(np.float32),normals(X,I),I,.0050,.010);N=normals(X,I);return part(X,N,I,np.asarray(col)*(1+.08*fbm(X*90,2,4))[:,None],m,'neckcloth')
def roll(who,J,k,col,r=.059,y=.010,high=.060,fat=.0125,m=KNIT,lines=1):
    """a knitted roll neck"""
    h=TALL[who][0];n=61;a=np.linspace(0,2*math.pi,n);c=Clay();z0=-.012*h;y0=J['neck'][1]+y
    for j,q in enumerate(np.linspace(0,1,5)):rr=r*k*(1.10-.10*math.sin(q*3.1));c.tube(np.c_[np.sin(a)*rr,y0+q*high+.010*np.cos(a)*-1*0-.012*(np.cos(a)+1)/2,z0+.006*h*q+np.cos(a)*rr*.96,np.full(n,fat*(1-.15*abs(q-.5)))],k=.012)
    X,N,I=c.mesh((-.14,y0-.05,-.18),(.14,y0+high+.05,.16),.0016);ph=np.arctan2(X[:,0],X[:,2]-z0);rb=np.cos(ph*62);X=X+N*(.0011*rb)[:,None];N=normals(X,I)*np.sign((normals(X,I)*N).sum());return part(X,N,I,np.asarray(col)*(1-.35*ss(0,-.8,rb))[:,None],m,'neckcloth',s=ph*r)
def scarf(who,J,k,col,Xc,Nc,seed=2,end=.26,side=1,m=KNIT,r=.090,fat=1.,lift=.016):
    """twice round the neck, one end down the front, the other behind the shoulder"""
    h=TALL[who][0];g=np.random.default_rng(seed);c=Clay();z0=-.006*h;y0=J['neck'][1]+.004*h+lift;n=73
    for L_,(dy,rr,tl,ph0) in enumerate(((.026,1.00,.10,.3),(-.006,1.20,.22,2.0))):
        a=np.linspace(0,2*math.pi,n);R=r*rr*k;ctr=np.stack([np.sin(a)*R,y0+dy*k-np.cos(a)*.0+(-.030*(1+np.cos(a))/2-tl*.020*np.sin(a+ph0))*k,z0+np.cos(a)*R*1.0+.012*k*(1+np.cos(a))/2],1);S=np.stack([np.sin(a),0*a,np.cos(a)],1)
        for j in range(6):b=j/6*2*math.pi+ph0+a*1.0+.35*np.sin(a*2+j);w=np.array([.020,.024])*k*fat*(1+.16*np.sin(a*3+j*2.1+L_))[:,None];c.tube(np.c_[ctr+S*(np.cos(b)*w[:,0])[:,None]+np.array([0,1,0])*(np.sin(b)*w[:,1])[:,None],np.full(n,.0125*k*fat)*(1+.18*np.sin(a*5+j*1.7))],k=.0065)
    # the hanging end
    x0=side*.034*k;top=np.array([x0,y0-.015*k,z0+r*1.30*k+.030*k]);P_=np.array([top,top+[side*.004,-.05*k,.018*k],top+[side*.010*k,-.5*end,.020*k],top+[side*.016*k,-end,.012*k]]);C_=curve(P_,25);kd=cKDTree(Xc)
    for _ in range(3):i=kd.query(C_,k=9)[1];q=((C_[:,None]-Xc[i])*Nc[i]).sum(2).mean(1);C_=C_+Nc[i].mean(1)*np.clip(.019*k-q,-.004,1)[:,None]*np.linspace(.0,1,25)[:,None]**.3
    for _ in range(3):C_[1:-1]=.25*C_[:-2]+.5*C_[1:-1]+.25*C_[2:]
    c.egg(top+np.array([-side*.004,.004,.000]),(.030*k*fat,.028*k*fat,.024*k*fat),.012)
    for j in range(7):u=(j-3)/3;c.tube(np.c_[C_+np.array([1,0,0])*(u*.034*k*fat*(.55+.45*ss(0,.35,np.linspace(0,1,25))))[:,None]+np.array([0,0,1.])*(.0050*(1 if j%2 else -1)*k),np.full(25,.0082*k)],k=.0050)
    e=C_[-1]
    for j in range(17):u=(j-8)/8;p=e+np.array([u*.040*k*fat,.004,.002]);c.tube([(*p,.0030),(*(p+[u*.004+.002*g.normal(),-.020,.002*g.normal()]),.0034),(*(p+[u*.006+.004*g.normal(),-.048,.004*g.normal()]),.0020)],k=.001)
    X,N,I=c.mesh((-.17,y0-end-.09,-.22),(.17,y0+.10,.22),.0018);hang=ss(y0-.050*k,y0-.10*k,X[:,1])*(X[:,2]>.0);return part(X,N,I,np.asarray(col)*(1+.12*fbm(X*50,2,3)+.10*fbm(X*260,1,4))[:,None],m,'scarf',s=X[:,0]*1.2+X[:,2],t=X[:,1],hang=hang)
# ---------------------------------------------------------------- down jackets
def puffer(who,col,rows=.060,amp=.013,ease=1.35,H=.0022,sleeves=(.080,.071,.055)):
    c,J,k=nude(who);h=TALL[who][0];f=TALL[who][2];y=TALL[who][1];hem=HEM[who];sh=J['armL'][1];hi,wa,ch,ne=J['hip'][1],J['waist'][1],J['chest'][1],J['neck'][1];g=Clay();e=.022*ease;z0=-.012*h
    st=[(0,hem-.02,.0,.152*k+e*.7,0,0,1,.84),(0,hem+.035,.0,.166*k+e,0,0,1,.84),(0,wa+.012*h,0,.160*k+e*1.1,0,0,1,.84),(0,ch+.02*h,-.002,.156*k+e*.9,0,0,1,.82),(0,sh-.022*h,-.006,.146*k+e*.8,0,0,1,.76)];g.tube(st,k=.02,n=21)
    g.tube([(-J['armL'][0]*.90,sh-.022*h,-.010*h,.052*k+e*.25),(0,sh-.006*h,-.012*h,.062*k+e*.25),(J['armL'][0]*.90,sh-.022*h,-.010*h,.052*k+e*.25)],k=.06,n=9)
    for s in 'LR':S,E,W=J['arm'+s],J['elb'+s],J['wri'+s];a,b,d=[v*k for v in sleeves];g.tube([(*(S-[0,.016*k,0]),a*.90),(*(S+(E-S)*.5),(a+b)/2),(*E,b),(*(E+(W-E)*.6),b*.96),(*(E+(W-E)*.92),d),(*(E+(W-E)*(1.20)),d*.9)],k=.026,n=19)
    # a standing collar, filled too
    n=61;an=np.linspace(0,2*math.pi,n);cr=.071*k;cy=ne-.006*h
    lo=(-abs(J['wriL'][0])-.10,min(hem-.03,J['wriL'][1]-.10),-.30);hi_=(abs(J['wriL'][0])+.10,ne+.02,.30);X,N,I=g.mesh(lo,hi_,H);s,t,d,ax=armpos(X,J);arm=(t>.35)&(d<.13*k+.02);cut=(X[:,1]>hem)|arm;cut&=~((t>1.89)&arm);cut&=~((np.hypot(X[:,0],X[:,2]-z0)<cr*.93)&(X[:,1]>sh));X,I=keep(X,I,cut);X,I=biggest(X,I);X,_=tidyhem(X,I,60);X0=X.copy();N=normals(X,I);a,t,q=armness(X0,J,k,h);x,yy,z=X.T
    row=lambda p:(np.abs(np.sin(np.pi*p))+1e-9)**.62
    ys_=yy+.32*np.maximum(np.abs(x)-.045*k,0)*ss(ch,sh,yy);pb=(ys_-hem-.020*h/1.2)/(rows*h/1.2);Lr=np.linalg.norm(J['elbL']-J['armL'])*2;pa=(t*Lr/2+.02)/(rows*h/1.2*.92);rb,ra=row(np.maximum(pb,0)),row(np.maximum(pa,0));band=ss(hem+.026*h/1.2,hem+.018*h/1.2,yy);cuf=ss(1.76,1.80,t)
    D=amp*((rb*(1-band)-.35*band)*(1-a)+(ra*(1-cuf)-.45*cuf)*a)*(1-.75*np.exp(-(q/.010)**2))*(1-.55*ss(.60,.92,N[:,1]))
    sb=np.abs(np.sin(np.pi*pb));sa=np.abs(np.sin(np.pi*pa));sm=np.where(a>.5,sa,sb);ph=np.arctan2(x,z-z0);tw=np.where((x>0)[:,None],J['armL'],J['armR']);u=X-tw;pr=np.where(a>.5,np.arctan2(u[:,2],u[:,1]+u[:,0]*np.sign(x))*3.2,ph*6.);seed=WHO.index(who)*7;pk=fbm(np.stack([pr*7.5,np.where(a>.5,pa,pb)*1.4,0*x+seed],1),3,seed);D+=.0060*h/1.2*pk*np.exp(-(sm/.42)**2)*(1-.3*a);D+=.0022*fbm(X*55,3,seed+1)*sm;D+=.0011*np.sin(pr*26+2*pk)*(band*(1-a)+cuf*a)*.6
    # the zip
    zf=(1-a)*ss(.0,.03,z);D-=zf*(amp*.95*np.exp(-(np.abs(x)/.0085)**2.));
    D*=1-.85*np.exp(-(np.where(a>.5,(1.89-t)*Lr/2,yy-hem)/.007)**2)*(yy<sh);X=evenhem(X+N*D[:,None],I,40,6);N=normals(X,I);cc=np.asarray(col)[None]*(1+.07*fbm(X*30,2,5))[:,None]*(1-.30*np.exp(-(sm/.16)**2))[:,None];cc=cc*(1-.25*(band*(1-a)+cuf*a))[:,None];X,I,src=lip(X.astype(np.float32),N,I,.0100,.016);N=normals(X,I);cc=inside(cc[src],len(X0),.5);o=[part(X,N,I,cc,QUILT,'coat',X0=X0[src],arm=a[src],s=X0[src,0]+X0[src,2],t=X0[src,1],lip=(np.arange(len(X))>=len(X0))*1.)]
    # collar
    c2=Clay();hc=.056*h/1.2
    for j,q_ in enumerate((.0,.5,1.)):rr=cr*(1.10+.03*j);dy=q_*hc;c2.tube(np.c_[np.sin(an)*rr,cy+dy-.014*k*(1+np.cos(an))/2*(1+.4*q_),z0+.010*h*q_+np.cos(an)*rr*1.0,np.full(n,.0170*k-.001*j)],k=.006)
    c2.tube([(0,cy-.06,z0+cr+.030,.0042),(0,cy+hc+.05,z0+cr+.034+.012*h,.0042)],k=.006,op=1)
    X2,N2,I2=c2.mesh((-.14,cy-.06,-.17),(.14,cy+hc+.05,.17),.0018);p2=np.arctan2(X2[:,0],X2[:,2]-z0);X2=X2+N2*(.0020*fbm(np.stack([p2*9,X2[:,1]*30,0*p2],1),3,8))[:,None];o.append(part(X2,normals(X2,I2)*np.sign((normals(X2,I2)*N2).sum()),I2,np.asarray(col)*(1+.06*fbm(X2*40,2,6))[:,None],QUILT,'neckcloth'))
    # the zip itself, and its little tongue
    kd=X0[:,2]>.03;ys=np.linspace(hem+.012,cy-.012,160);xs=[];F=cKDTree(X0[kd][:,:2]);i=F.query(np.stack([0*ys,ys],1),k=6)[1];zz=X[:len(X0)][kd][i][:,:,2].mean(1);C_=np.stack([0*ys,ys,zz],1);C_=np.stack([np.convolve(np.pad(C_[:,j],8,'edge'),np.ones(17)/17,'valid') for j in range(3)],1);c3=Clay();c3.tube(np.c_[C_,np.full(160,.0036),np.tile([0,0,1.,.45],(160,1))],k=.001);c3.tube([(0,ys[-1]-.004,zz[-1]+.004,.0034,0,0,1,.5),(.001,ys[-1]-.024,zz[-1]+.008,.0042,0,0,1,.4)],k=.001);X3,N3,I3=c3.mesh(C_.min(0)-.02,C_.max(0)+.02,.0014);te=.5+.5*np.sin(X3[:,1]*2*math.pi/.0034);o.append(part(X3,N3,I3,np.array([.20,.19,.19])*(.45+.55*te)[:,None],LEATHER,'coat',X0=np.stack([0*X3[:,0],X3[:,1],0*X3[:,0]+.1*k],1),arm=np.zeros(len(X3))))
    return o,J,k
def hood(who,J,k,col):
    """a hood that lies on the back"""
    h=TALL[who][0];y0=J['neck'][1]-.002*h;z0=-.010*h;c=Clay();n=49;a=np.radians(np.linspace(-150,150,n));fr=(1-np.cos(a))/2;R=.098*k;en=1-.72*ss(1.7,2.6,np.abs(a));en2=1-.9*ss(1.2,1.95,np.abs(a))
    c.tube(np.c_[np.sin(a)*R*(1.12-.14*fr),y0+.052*k*(1-fr)-.036*k*fr,z0-np.cos(a)*R*(1.22-.22*fr),np.full(n,.0250*k)*(1-.40*fr)*en],k=.02);c.tube(np.c_[np.sin(a)*R*(1.52-.40*fr),y0+.012*k-.046*k*fr,z0-np.cos(a)*R*(1.62-.45*fr),np.full(n,.032*k)*(1-.46*fr)*en2-.02*k*ss(1.8,2.1,np.abs(a))][np.abs(a)<2.05],k=.03)
    c.egg((0,y0-.060*k,z0-.128*k),(.142*k,.092*k,.058*k),.05,R=rot(-14));c.egg((0,y0-.135*k,z0-.140*k),(.072*k,.070*k,.036*k),.05,R=rot(-10));c.egg((0,y0+.075*k,z0-.080*k),(.082*k,.070*k,.062*k),.024,op=1);c.egg((0,y0+.010*k,z0-.140*k),(.066*k,.060*k,.030*k),.022,op=1,R=rot(-20))
    X,N,I=c.mesh((-.22,y0-.28,-.32),(.22,y0+.14,.16),.0022);ph=np.arctan2(X[:,0],-(X[:,2]-z0));n1=fbm(X*9,2,14);X=X+N*(.0052*hills((X[:,1]+.5*np.abs(X[:,0]))/.052+1.3*n1)*ss(z0+.02,z0-.10,X[:,2])*np.clip(.5+n1,0,1)+.0030*fbm(np.stack([ph*2.4,X[:,1]*16,0*ph],1),3,12)+.0012*fbm(X*40,2,13)+seam(X[:,0],.0018,.0024)*(X[:,2]<z0-.05))[:,None];N2=normals(X,I);N=N2*np.sign((N2*N).sum());return part(X,N,I,np.asarray(col)*(1+.09*fbm(X*40,2,3))[:,None],WOOL,'neckcloth')
V_=lambda x=0,y=0,z=0:np.array([x,y,z],float)
def trousers(who,ease=1.,long_=1.012,H=.0095,knee=.079,ankle=.070,top=None):
    c,J,k=nude(who);h=TALL[who][0];g=Clay();e=.010*ease;hi=J['hip'][1];g.tube([(0,hi-.03*h,0,.156*k+e,0,0,1,.80),(0,hi+.05*h,0,.154*k+e,0,0,1,.79)],k=.03)
    c0=.0065*h/1.8
    for s,q in(('L',1),('R',-1)):                                                              # the legs stand a finger apart, whatever their width
        Hh,K,N=J['thi'+s],J['kne'+s],J['ank'+s];M_=Hh+(K-Hh)*.5+V_(q*.012*h/1.8);K_=K+V_(q*.006*h/1.8);w=lambda p,r:min(r,abs(p[0])-c0);a=Hh+V_(q*.004*h/1.8)-V_(0,.045*h);g.tube([(*a,w(a,.102*k+e)),(*M_,w(M_,.094*k+e)),(*K_,w(K_,knee*k+e*.5)),(*(K_+(N-K_)*.5),w(K_,(knee+ankle)/2*k+e*.5)),(*(N+(N-K)*.2),w(N,ankle*k+e*.5))],k=.012,n=17)
    g.egg((0,hi-.046*h,-.002),(.055*k,.040*h,.092*k),.045);lo=(-.30*h,.0,-.25);hi_=(.30*h,hi+.08*h,.25);X,Q=quadnet(g,lo,hi_,H);X,Q=keep(X,Q,(X[:,1]<hi+.035*h)&(X[:,1]>J['ankL'][1]+.012*h));X,Q=biggest(X,Q);X,on=tidyhem(X,Q);X0=X.copy();b=bootclay(who);nb=len(c.s);c.p+=[(t_,op,i0+nb,n,kk,p) for t_,op,i0,n,kk,p in b.p];c.s+=b.s;B=c.field(lo,hi_,.0065);hy=J['ankL'][1]+.012*h;on|=X[:,1]<hy+.030*h/1.8
    def grow(m,v):al=np.abs(v[:,1]);kn=np.exp(-((m[:,1]-J['kneL'][1])/(.05*h))**2);lw=ss(J['kneL'][1],J['ankL'][1],m[:,1]);return 1.015+al*((long_-(1. if who in('child','smallest') else 1.026)))*(.35+1.8*kn+2.6*lw)+(1-al)*.02
    X=drape(X,Q,B,on,grow,thick=.006,fric=.60,bend=.17,steps=240);X,_=tidyhem(X,Q,4);return X,Q,X0,J,k,g
def jeans(who,X,Q,X0,J,k,col):
    h=TALL[who][0];X,Q,X0=finer(X,Q,2,(X0,));I=tris(Q,X);N=normals(X,I);x,y,z=X0.T;ax=np.where(x>0,1,-1)*J['thiL'][0];K=J['kneL'];cx=np.interp(y,[J['ankL'][1],K[1],J['thiL'][1]],[J['ankL'][0],K[0],J['thiL'][0]]);r=np.abs(x)-cx;leg=ss(J['hip'][1]-.09*h,J['hip'][1]-.12*h,y);out_=leg*np.exp(-(z/.0035)**2);D=-.0014*out_+leg*seam(z-.006,.0012,.0008)*(r>0);hemy=J['ankL'][1]+.012*h;D+=seam(y-hemy-.022,.0013,.0012);D+=.0010*fbm(X0*40,3,3);n1=fbm(X0*11,2,7+WHO.index(who));n2=fbm(X0*6,2,17+WHO.index(who));ph=np.arctan2(np.abs(x)-cx,z);u_=h/1.8
    D+=.0034*u_*hills((y-K[1])/(.030*u_)+1.1*n1+.5*np.cos(ph))*np.exp(-((y-K[1]-.01*h)/(.052*h))**2)*(.30+.70*ss(.02,-.03,z))*np.clip(.5+1.2*n2,0,1)+.0050*u_*hills((y-hemy)/(.046*u_)+1.2*n1+.55*np.sin(ph+1.))*np.exp(-((y-hemy-.062*h)/(.045*h))**2)*ss(hemy+.014*h,hemy+.034*h,y)*np.clip(.55+1.2*n2,0,1)+.0032*u_*hills((y-.6*np.abs(x))/(.036*u_)+1.2*n1)*np.exp(-((y-J['hip'][1]+.085*h)/(.05*h))**2)*np.clip(.5+1.2*n2,0,1)
    ov=HEM[who]-(.13 if who in('father','mother','teen') else 0.);X=X+N*(D-(.021 if who in('father','mother','teen') else .008)*h/1.8*ss(ov-.02,ov+.07,X[:,1]))[:,None];X=evenhem(X,I,30,6);N=normals(X,I)
    wear=np.exp(-((y-K[1]-.01)/(.055*h))**2)*ss(.0,.04,z)+.6*np.exp(-((y-K[1]-.11*h)/(.07*h))**2)*ss(.02,.05,z);cc=np.asarray(col)[None]*(1+.75*wear*(.7+.6*fbm(X0*50,2,3))+.12*fbm(X0*20,2,1))[:,None]*(1-.25*out_)[:,None];X,I,src=lip(X.astype(np.float32),N,I,.0065,.014);N=normals(X,I);cc=cc[src];return part(X,N,I,cc,DENIM,'trousers',X0=X0[src],lip=(np.arange(len(X))>=len(X0))*1.)
# ---------------------------------------------------------------- boots.  a left one in its own place: the ankle at nought, ahead z, 1 = the length of a grown man's
def bootclay(who):
    """a rough boot, for the trousers to fall on"""
    J=joints(who);h=TALL[who][0];c=Clay();u=h*.0555
    for s in 'LR':N,T=J['ank'+s],J['toe'+s];c.tube([(N[0],N[1]+.06*h,N[2]-.004*h,u*.60),(*N,u*.60),(N[0],u*.52,N[2]-.006*h,u*.56),((N[0]+T[0])/2,u*.55,(N[2]+T[2])/2,u*.54),(T[0],u*.42,T[2]*1.10,u*.46)],k=.01)
    return c
def boot(H=.0014):
    """the ankle joint stands .090 above the ground; 1.8 m tall"""
    c=Clay();up=Clay();y0=-.090
    up.tube([(.000,.115,-.006,.056),(0,.06,-.010,.0525),(0,.0,-.012,.050),(0,-.030,-.012,.048)],k=.01,n=15);up.egg((0,-.040,-.034),(.041,.042,.040),.02);up.tube([(.000,.0,.010,.044),(.002,-.026,.050,.041),(.004,-.044,.095,.040),(.004,-.054,.130,.037)],k=.02,n=15);up.egg((.004,-.052,.140),(.046,.034,.046),.02)
    c.put(up,np.eye(3),np.zeros(3));c.half((0,y0+.026,0),(0,-1,0),.004)
    sole=Clay();out_=np.array([(0,-.080),(.036,-.066),(.040,-.030),(.036,.020),(.046,.080),(.050,.130),(.036,.172),(.006,.188),(-.024,.178),(-.042,.140),(-.044,.090),(-.034,.025),(-.038,-.030),(-.034,-.066),(0,-.080)],float)*np.array([1,1.]);C2=curve(np.c_[out_,np.zeros(15)],61)[:,:2]
    for f_ in(1.,.72,.42,.12):
        for yy in(y0+.010,y0+.021):sole.tube(np.c_[C2[:,0]*f_,np.full(61,yy)+.010*ss(.12,.19,C2[:,1]*f_),.05+(C2[:,1]-.05)*f_,np.full(61,.0095)],k=.006)
    X,N,I=c.mesh((-.08,y0-.01,-.11),(.08,.150,.22),H);cut=X[:,1]<.108;X,I=keep(X,I,cut);X,_=tidyhem(X,I,20);N=normals(X,I);x,y,z=X.T;D=np.zeros(len(X));top=ss(-.030,.0,y);D+=.0040*ss(.092,.096,y)-.0030*np.exp(-((y-.091)/.002)**2)                                                       # padded cuff
    tongue=ss(.022,.020,np.abs(x-.001))*ss(-.045,.0,z)*ss(-.055,-.045,y)*(z<.085);ed=np.exp(-((np.abs(x)-.0215)/.0022)**2)*(z>-.01)*(z<.082)*ss(-.055,-.045,y);D+=-.0030*tongue;cap_=z-.108-.02*(np.abs(x)/.05)**2;D+=seam(cap_,.0016,.0018)+.0014*ss(-.001,.001,cap_);heel=z+.030+.25*(y+.02);D+=.0014*ss(.001,-.001,heel)*(y<.02)+seam(heel,.0014,.0014)*(y<.02)
    D+=.0016*fbm(X*np.array([30,70,30]),3,3)*ss(-.05,-.01,y)+.0012*fbm(X*60,2,4);X=X+N*D[:,None];N=normals(X,I);cc=(1+.18*fbm(X*28,3,5)+.35*ss(.12,.17,z)*0)[:,None]*(1-.45*ed)[:,None]*np.ones(3);cc*=(1-.35*tongue)[:,None];X,I,src=lip(X.astype(np.float32),N,I,.004,.014);o=[dict(X=X,N=normals(X,I),I=I,col=cc[src],m=LEATHER)]
    X,N,I=sole.mesh((-.08,y0-.002,-.12),(.08,y0+.045,.23),H);tr=np.where(X[:,1]<y0+.012,1,0);X=X-N*(.0022*(np.sin(X[:,2]*2*math.pi/.013)>.2)*tr)[:,None];X[:,1]=np.maximum(X[:,1],y0);o.append(dict(X=X,N=normals(X,I)*np.sign((normals(X,I)*N).sum()),I=I,col=np.tile([.10,.085,.07],(len(X),1))*(1-.35*np.exp(-((X[:,1]-y0-.022)/.003)**2))[:,None],m=RUBBER,plain=1))
    l=Clay();rows_=[(.060,-.010+.012),(.040,.004),(.020,.012),(.002,.026),(-.014,.044),(-.026,.062)];up_b=up.field((-.08,y0,-.11),(.08,.15,.22),.003)
    def on(x_,y_,z_):
        p=np.array([[x_,y_,z_]],np.float32)
        for _ in range(12):p=p-up_b.grad(p)*(up_b.at(p)-.0022)[:,None]
        return p[0]
    pts=[(on(-.019,yy,zz+.03),on(.019,yy,zz+.03)) for yy,zz in rows_]
    for i,(p,q) in enumerate(pts):
        m_=(p+q)/2+np.array([0,.002,.005]);l.tube([(*p,.0021),(*m_,.0021),(*q,.0021)],k=.0005,n=7)
        if i:a_,b_=pts[i-1];l.tube([(*a_,.0021),(*((a_+q)/2+np.array([0,.002,.006])),.0021),(*q,.0021)],k=.0005,n=7);l.tube([(*b_,.0021),(*((b_+p)/2+np.array([0,.002,.0075])),.0021),(*p,.0021)],k=.0005,n=7)
    t0=(pts[0][0]+pts[0][1])/2+np.array([0,.004,.008])
    for s in(-1,1):l.tube([(*t0,.0021),(*(t0+[s*.014,.010,.006]),.0021),(*(t0+[s*.026,-.002,.004]),.0021),(*(t0+[s*.012,-.004,.006]),.0021),(*t0,.0021)],k=.0005,n=15);l.tube([(*t0,.0021),(*(t0+[s*.010,-.014,.008]),.0021),(*(t0+[s*.014,-.034,.008]),.0019)],k=.0005,n=7)
    X,N,I=l.mesh((-.06,-.06,-.01),(.06,.10,.14),.0010);o.append(dict(X=X,N=N,I=I,col=np.tile([.36,.30,.22],(len(X),1)),m=CORD,plain=1));return o
# ---------------------------------------------------------------- the bones of a hand.  a left one: nought is the wrist, x to the fingers' ends, y the back of the hand, z the thumb's side
FING=dict(I=((.0880,.0010,.0235),(.0405,.0245,.0190),.0092,(.060,.10)),M=((.0915,.0030,.0035),(.0445,.0275,.0200),.0094,(.012,.13)),R=((.0870,.0015,-.0155),(.0410,.0255,.0195),.0088,(-.045,.15)),P=((.0780,-.0030,-.0325),(.0320,.0185,.0175),.0076,(-.115,.18)))
THUMB=((.0235,-.0085,.0265),(.0465,.0315,.0260),.0112)
def handjoints():
    """-> {bone: (joint, direction, the way it bends round)}"""
    o={}
    for f,(p,ls,r,(sp,cu)) in FING.items():
        p=np.array(p);a=cu
        for i,l in enumerate(ls):d=np.array([math.cos(a)*math.cos(sp),-math.sin(a),math.sin(sp)]);d/=np.linalg.norm(d);o[f+str(i)]=(p.copy(),d,l);p=p+d*l;a+=.13+.03*i
    p=np.array(THUMB[0]);D=[(.72,-.28,.64),(.86,-.20,.46),(.93,-.14,.34)]
    for i,l in enumerate(THUMB[1]):d=nrm(D[i]);o['T'+str(i)]=(p.copy(),d,l);p=p+d*l
    return o
# ---------------------------------------------------------------- a mitten, knitted: one bag for four fingers, a thumb, a ribbed cuff that goes into the sleeve
def mitten(H=.0011):
    B=handjoints();c=Clay();up=(0,1,0);mid=lambda i,t=0.:sum(B[f+str(i)][0]+B[f+str(i)][1]*B[f+str(i)][2]*t for f in 'MR')/2
    tip=mid(2,.62);pts=[(-.006,.0,.0,.0335,*up,.86),(.022,.0,-.001,.0395,*up,.70),(.055,.0006,-.003,.0455,*up,.60),(*(mid(0)+[0,.0,-.002]),.0480,*up,.555),(*(mid(1)+[0,.0,-.002]),.0465,*up,.53),(*(mid(2)+[0,.0,-.002]),.0405,*up,.54),(*(tip+[0,0,-.002]),.0295,*up,.60)];bag=Clay();bag.tube(pts,k=.012,n=27);bag.egg((.042,-.012,-.022),(.034,.0165,.020),.016)
    P_=[B['T'+str(i)][0] for i in range(3)];d=B['T2'][1];e=P_[2]+d*(B['T2'][2]-.010);th=Clay();th.tube([(*(P_[0]+[-.006,-.001,-.006]),.0215),(*((P_[0]+P_[1])/2),.0205),(*P_[1],.0195),(*((P_[1]+P_[2])/2),.0185),(*P_[2],.0182),(*((e+P_[2])/2),.0172),(*e,.0135)],k=.012,n=21)
    c.put(bag,np.eye(3),np.zeros(3));c.p[-1]=c.p[-1][:4]+(.016,)+c.p[-1][5:];n0=len(c.p);c.put(th,np.eye(3),np.zeros(3));c.p[n0]=c.p[n0][:4]+(.018,)+c.p[n0][5:]
    c.tube([(-.095,0,0,.0315,*up,.93),(-.060,0,0,.0335,*up,.92),(-.020,0,0,.0355,*up,.90),(-.004,0,0,.0365,*up,.88)],k=.004,n=17)
    X,N,I=c.mesh((-.140,-.06,-.075),(.215,.050,.110),H);x,y,z=X.T;dt,db=th.dist(X),bag.dist(X);T_=ss(-.005,.007,db-dt)*(x>.0);cuf=ss(.004,-.004,x)
    ph=np.arctan2(y/.56,z+.003);ax=(P_[2]-P_[0])/np.linalg.norm(P_[2]-P_[0]);u=nrm(np.cross(ax,[0,1,0]));v=np.cross(ax,u);q=X-P_[0];pt=np.arctan2(q@u,q@v);tt=q@ax
    rib=np.cos(np.arctan2(y,z)*26);D=cuf*(.0015*rib+.0012)-.0022*np.exp(-((x-.001)/.0026)**2)-.0014*np.exp(-((db-dt)/.0024)**2)*(x>.012)                       # ribs, the drawn-in wrist, where the thumb is knitted on
    D+=.0014*fbm(X*np.array([26,60,30]),3,31)*(1-cuf)+.0011*np.sin(x*2*math.pi/.021+1.2*fbm(X*20,2,5))*np.exp(-((x-.030)/.020)**2)*(1-cuf);X=X+N*D[:,None];N=normals(X,I);N=N*np.sign((N*np.stack([0*x,y,z],1)).sum())
    cut=X[:,0]>-.088;X2,I2=keep(X,I,cut);ix=cKDTree(X).query(X2)[1];X,I,N=X2,I2,N[ix];T_,cuf,ph,pt,tt,x,rib=[a[ix] for a in(T_,cuf,ph,pt,tt,x,rib)]
    m=T_>.5;s=np.where(m,pt*.0185,np.where(cuf>.5,ph*.034,ph*.043));t=np.where(m,tt,x);col=(1-.38*cuf*ss(0,-.8,rib))[:,None]*(1+.10*fbm(X*70,2,8)+.10*fbm(X*300,2,9))[:,None]*np.ones(3)
    # which finger carries what: side by side they share the bag, one behind the other the bends
    names=['wrist','hand']+[f+str(i) for f in 'IMRPT' for i in range(3)];W=np.zeros((len(X),17));x,y,z=X.T;zs=np.array([.0225,.0045,-.0145,-.0315]);f_=np.clip(np.interp(-z,-zs,[0,1,2,3]),0,3);J0,J1,J2=[mid(i)[0] for i in range(3)];k0=ss(J0-.026,J0+.016,x);k1=ss(J1-.020,J1+.018,x);k2=ss(J2-.017,J2+.015,x)
    for i in range(4):
        w=np.clip(1-np.abs(f_-i),0,1)
        for j,g in enumerate((k0*(1-k1),k0*k1*(1-k2),k0*k1*k2)):W[:,2+i*3+j]=w*g
    W[:,1]=1-k0;l=[B['T'+str(i)][2] for i in range(3)];t0=ss(-.012,.016,tt);t1=ss(l[0]-.013,l[0]+.013,tt);t2=ss(l[0]+l[1]-.012,l[0]+l[1]+.012,tt);W*=(1-T_*t0)[:,None]
    for j,g in enumerate((t0*(1-t1),t0*t1*(1-t2),t0*t1*t2)):W[:,14+j]+=T_*g
    wr=ss(.010,-.026,x)[:,None];W=W*(1-wr);W[:,:1]+=wr;M_=near(I,len(X));g=np.asarray(M_.sum(1))
    for _ in range(14):W=.4*W+.6*(M_@W)/g
    return dict(X=X,N=N,I=I,col=col,s=s,t=t,W=W,tint=cuf,X0=X,m=KNIT)
