"""simple rubber boots, only to have something to stand in the water (the family's own boots come from the family).
   stand(side,at,yaw,size,lift,pitch) gives a body.  heel at 0,0, toe towards +z; the soles stand on the salt, two centimetres under the water"""
from model import *
from scipy.interpolate import PchipInterpolator as Pc
RUBBER=bodies.mat(.24,1.3,0,.10,.05,.35);SOLE=bodies.mat(.5,.8,0,0,0,.35,grain='hide',per=420,deep=.0002);MATS=[RUBBER,SOLE,bodies.KNIT]
def _loft(X,rgb,m,s,t,ao):
    """a net of points (rows,round,3) closed all round"""
    a,b=X.shape[:2];i,j=np.meshgrid(np.arange(a-1),np.arange(b),indexing='ij');k=(j+1)%b;q=i*b+j;r=i*b+k;I=np.stack([q,q+b,r,r,q+b,r+b],-1).reshape(-1,3);P_=X.reshape(-1,3).astype(np.float32);N=bodies.normals(P_,I);V=np.zeros((a*b,14),np.float32);V[:,:3]=P_;c=P_.mean(0);g=N*np.sign(((P_-c)*N).sum(1).mean());V[:,3:6]=g
    if ((P_-c)*N).sum(1).mean()<0:I=I[:,[0,2,1]]
    V[:,6:9]=rgb;V[:,9]=m;V[:,10]=np.asarray(ao).ravel() if np.ndim(ao) else ao;V[:,11]=np.asarray(s).ravel();V[:,12]=np.asarray(t).ravel();return V,I
FR=np.array([[.150,-.018],[.172,-.004],[.181,.014],[.179,.030],[.167,.045],[.143,.057],[.113,.067],[.089,.080],[.072,.098],[.061,.124],[.055,.160],[.054,.200],[.055,.238]]);BK=np.array([[-.022,-.018],[-.031,-.004],[-.035,.014],[-.0365,.032],[-.035,.050],[-.032,.068],[-.031,.084],[-.032,.100],[-.034,.122],[-.038,.146],[-.043,.175],[-.046,.206],[-.047,.238]]);WD=np.array([.94,.98,1.,1.,.96,.90,.86,.85,.87,.93,1.02,1.10,1.13]);FT=np.array([1,1,1,1,1,.95,.8,.55,.28,.08,0,0,0.])
def _out(u,ft,w,side):
    """half widths round the outline.  u 0 heel .. 1 toe"""
    f=np.interp(u,[0,.10,.28,.45,.62,.78,.90,1.],[.034,.0335,.0315,.0325,.0385,.0405,.0385,.030]);return (f*ft+.0415*(1-ft))*w
_B={}
def boot(side=1,rgb=(.42,.020,.014),fine=1.):
    k=(side,rgb,fine)
    if k in _B:return _B[k]
    n,m=int(620*fine),int(480*fine);t=np.linspace(0,12,n);ix=np.arange(13.);fr=np.stack([Pc(ix,FR[:,q])(t) for q in(0,1)],1);bk=np.stack([Pc(ix,BK[:,q])(t) for q in(0,1)],1);wd,ft=Pc(ix,WD)(t),Pc(ix,FT)(t);a=np.arange(m)/m*TAU;L=[]
    def ring(fr,bk,wd,ft,grow=0.,e=.78):
        c,s=np.cos(a),np.sin(a);u=.5+.5*c;z=bk[:,:1]+(fr[:,:1]-bk[:,:1])*u;y=bk[:,1:]+(fr[:,1:]-bk[:,1:])*u;ee=e*ft[:,None]+1.*(1-ft[:,None]);x=np.sign(s)*np.abs(s)**ee*_out(u[None],ft[:,None],wd[:,None],side);x=x+side*.006*ft[:,None]*np.sin(np.pi*np.clip(u,0,1)*1.1);return np.stack([x+grow*np.sign(s)*np.abs(s)**ee,y,z+grow*c],-1)
    X=ring(fr,bk,wd,ft);y=X[...,1];z=X[...,2];x=X[...,0];cr=np.exp(-((y-.092-.10*(z-.02))/.026)**2)*(z>-.05);w=.0011*cr*np.sin((y+.35*z+.004*np.sin(x*90+side))*420)*(.5+.5*np.sin(a*2+1.))+.0007*np.exp(-((y-.19)/.03)**2)*np.sin(y*230+a*2+side);cap=.0011*(1/(1+np.exp((z-.125-.25*(y-.03))/-.0009)))*(y<.075);seam=.0008*np.exp(-(np.abs(x)/.0022)**4)*(z<0);N0=np.stack([np.sin(a)[None]*np.ones_like(y),0*y,np.cos(a)[None]*np.ones_like(y)],-1);N0[...,1]=.8*np.clip((fr[:,1]*0+ft)[:,None]*(y>.04),0,1)*np.clip(np.cos(a),0,1);X=X+N0*(w+cap+seam)[...,None]
    ao=.40+.60*ss(-.005,.05,X[...,1]);L.append(_loft(X,rgb,0,a[None]*.045*np.ones((n,1)),X[...,1],ao))
    # the sole: a band with tread, standing out a little
    sy=np.array([-.020,-.0195,-.017,-.010,-.002,.006,.0115,.0140,.0150,.0148]);sg=np.array([-.012,.002,.0045,.0052,.0052,.0052,.0050,.0040,.0018,-.004]);q=np.linspace(0,9,int(120*fine));yy,gg=Pc(np.arange(10.),sy)(q),Pc(np.arange(10.),sg)(q);one=np.ones(len(q));X=ring(np.stack([.180*one,yy],1),np.stack([-.0355*one,yy],1),one,one);tread=.5+.5*np.tanh(6*np.sin(a*46));g=gg[:,None]-.0022*tread*ss(.006,.001,yy)[:,None]*(gg[:,None]>0);X[...,0]+=np.sin(a)*g;X[...,2]+=np.cos(a)*g;L.append(_loft(X,(.42,.36,.29),1,a[None]*.09*np.ones((len(q),1)),X[...,1],.45+.55*ss(-.012,.012,X[...,1])))
    c0=np.array([0,0,.004]);R_=lambda y0,rx,rz,rr,k:np.stack([(rx+rr*np.cos(k)[:,None])*np.cos(a),y0+rr*1.25*np.sin(k)[:,None]*np.ones_like(a),.004+(rz+rr*np.cos(k)[:,None])*np.sin(a)],-1)
    for y0,rr,g in((.238,.0040,.0),(.219,.0020,-.0005)):
        kk=np.linspace(0,TAU,40);V,I=_loft(R_(y0,.0469+g,.0506+g,rr,kk),rgb,0,a[None]*.045*np.ones((40,1)),kk[:,None]*rr*np.ones((1,m)),1.);d=V[:,:3]-np.stack([.0469*np.cos(np.tile(a,40)),np.full(40*m,y0),.004+.0506*np.sin(np.tile(a,40))],1);s_=np.sign((d*V[:,3:6]).sum(1).mean());V[:,3:6]*=s_;L.append((V,I))
    yy=np.linspace(.222,.60,int(260*fine));rr=.0435+.010*ss(.24,.50,yy)+.0032*np.exp(-((yy-.262)/.012)**2)+.0022*np.sin(yy*105)*ss(.60,.30,yy);X=np.stack([rr[:,None]*np.cos(a)*(1+.02*np.sin(a*3+yy[:,None]*30)),yy[:,None]*np.ones_like(a)+.0022*np.sin(a*2+1),.004+rr[:,None]*1.06*np.sin(a)],-1);L.append(_loft(X,(.50,.33,.13),2,a[None]*.05*np.ones((len(yy),1)),X[...,1],.22+.78*ss(.234,.262,X[...,1])))
    o=0;J=[]
    for V,I in L:J.append(I+o);o+=len(V)
    _B[k]=(np.concatenate([V for V,_ in L]),np.concatenate(J));return _B[k]
def stand(side,at,yaw=0.,size=1.,lift=0.,pitch=0.,rgb=(.58,.028,.018),wetline=.022,fine=1.):
    """lift: metres off the ground; pitch: heel up, turning on the ball of the foot"""
    V,I=boot(side,rgb,fine);V=V.copy();V[:,:3]*=size;c,s=math.cos(pitch),math.sin(pitch);z0,y0=.125*size,-.02*size
    y,z=V[:,1]-y0,V[:,2]-z0;V[:,1]=y*c-z*s+y0;V[:,2]=y*s+z*c+z0;y,z=V[:,4].copy(),V[:,5].copy();V[:,4]=y*c-z*s;V[:,5]=y*s+z*c
    h=V[:,1].copy();V=bodies.place(V,(at[0],at[1]+lift+.02*(size-1),at[2]),yaw);w=ss(wetline+.010,wetline-.004,V[:,1]+.005*np.sin(V[:,0]*90)+.003*np.sin(V[:,2]*170));V[:,6:9]*=(1-.40*w)[:,None];return bodies.body(V,I,MATS,ss=3,bl=12.,amb=1.1)
