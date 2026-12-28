"""five heads, made anew: few, large, clear shapes, like the people of a storybook.
   x to the person's left, y up, z ahead; nought is between the ears at the height of the eyes; metres (before the size of the head, TALL[who][4], is put on)
   a head is a pile of level cuts (half width, front, back: the outline from the front and from the side, drawn by hand), and on it cheeks, a small nose, lids, one mouth"""
from clay import *
WHO=['father','mother','teen','child','smallest']
_=None
def LINE(*rows):return rows
# ---------------------------------------------------------------- who is who.      rows of cut: y, half width, front, back, widest at
G=dict(
 father=dict(                                                                              # broad, a clear jaw, a calm straight brow
  cut=LINE((-.1050,.0005,.0665,.0655,.0660),(-.1035,.0170,.0785,.0480,.0620),(-.0980,.0330,.0858,.0320,.0540),(-.0850,.0478,.0888,.0080,.0380),(-.0660,.0608,.0893,-.0200,.0120),(-.0420,.0688,.0895,-.0600,-.0040),(-.0100,.0745,.0875,-.0930,-.0120),(.0250,.0770,.0870,-.1080,-.0120),(.0600,.0740,.0800,-.1050,-.0120),(.0900,.0580,.0560,-.0850,-.0120),(.1080,.0350,.0230,-.0560,-.0120),(.1150,.0010,-.0110,-.0130,-.0120)),
  square=2.35,skullc=(0,.032,-.012),skullr=(.0765,.083,.098),
  cheek=(.0430,-.0270,.0580),cheekr=(.0215,.0180,.0215),jaw=((.0610,-.030,-.006,.0100),(.0535,-.0660,.0130,.0125),(.0360,-.0890,.0480,.0115),(.0130,-.0955,.0690,.0105)),chin=(0,-.0865,.0750),chinr=(.0185,.0120,.0145),
  brow=((.0130,.0200,.0885),(.0315,.0245,.0830),(.0510,.0180,.0610)),browr=.0026,ridge=.0048,sock=(.0320,.0020,.1020),sockr=(.0240,.0160,.0230),
  eye=(.0324,0.,.0605),eyr=.0206,open=(.0170,.0092,.0082),tilt=1.,lean=-.06,crease=.0044,irisr=.520,
  nose=((0,.0060,.0845,.0068),(0,-.0160,.0955,.0074),(0,-.0320,.1040,.0082)),tip=(0,-.0355,.1062),tipr=(.0110,.0092,.0094),ala=(.0100,-.0390,.0972),alar=(.0066,.0058,.0080),
  mouth=(0,-.0640),mw=.0245,smile=.0044,ul=.0026,ll=.0040,neck=(.0480,.0510),neckc=(-.020,-.030),ear=(.0755,-.010,-.008),ears=.88,earr=20.),
 mother=dict(                                                                              # a soft oval
  cut=LINE((-.0940,.0005,.0630,.0620,.0625),(-.0922,.0165,.0735,.0450,.0590),(-.0868,.0325,.0806,.0290,.0510),(-.0750,.0470,.0835,.0070,.0370),(-.0580,.0580,.0843,-.0190,.0130),(-.0370,.0662,.0850,-.0560,-.0020),(-.0100,.0708,.0838,-.0900,-.0110),(.0250,.0742,.0845,-.1040,-.0115),(.0600,.0720,.0780,-.1020,-.0115),(.0900,.0570,.0545,-.0830,-.0115),(.1070,.0350,.0230,-.0560,-.0115),(.1145,.0010,-.0105,-.0125,-.0115)),
  square=2.18,skullc=(0,.0325,-.0115),skullr=(.0762,.0823,.097),
  cheek=(.0405,-.0280,.0550),cheekr=(.0220,.0190,.0210),jaw=_,chin=(0,-.0775,.0705),chinr=(.0130,.0100,.0120),
  brow=((.0140,.0238,.0850),(.0320,.0295,.0790),(.0505,.0225,.0590)),browr=.0015,ridge=.0016,sock=(.0318,.0020,.0985),sockr=(.0235,.0165,.0220),
  eye=(.0328,0.,.0535),eyr=.0226,open=(.0190,.0112,.0098),tilt=4.,lean=.02,crease=.0046,irisr=.560,
  nose=((0,-.0010,.0790,.0044),(0,-.0135,.0862,.0047),(0,-.0250,.0930,.0052)),tip=(0,-.0275,.0950),tipr=(.0074,.0066,.0068),ala=(.0060,-.0302,.0886),alar=(.0042,.0038,.0056),
  mouth=(0,-.0550),mw=.0222,smile=.0048,ul=.0030,ll=.0043,neck=(.0365,.0390),neckc=(-.018,-.030),ear=(.0715,-.009,-.007),ears=.80,earr=18.),
 teen=dict(                                                                                # slim, young, large eyes
  cut=LINE((-.0910,.0005,.0615,.0605,.0610),(-.0896,.0125,.0715,.0460,.0575),(-.0848,.0245,.0790,.0295,.0515),(-.0735,.0385,.0820,.0085,.0375),(-.0570,.0515,.0828,-.0180,.0145),(-.0370,.0615,.0835,-.0540,-.0010),(-.0100,.0688,.0825,-.0860,-.0105),(.0250,.0735,.0832,-.1010,-.0110),(.0600,.0715,.0770,-.0990,-.0110),(.0900,.0565,.0530,-.0800,-.0110),(.1070,.0340,.0220,-.0540,-.0110),(.1140,.0010,-.0100,-.0120,-.0110)),
  square=2.20,skullc=(0,.0335,-.0114),skullr=(.0756,.0810,.0952),
  cheek=(.0390,-.0270,.0540),cheekr=(.0205,.0180,.0200),jaw=_,chin=(0,-.0750,.0690),chinr=(.0120,.0095,.0115),
  brow=((.0135,.0245,.0835),(.0320,.0285,.0780),(.0500,.0225,.0585)),browr=.0019,ridge=.0016,sock=(.0318,.0020,.0975),sockr=(.0235,.0165,.0215),
  eye=(.0327,0.,.0512),eyr=0.0236,open=(0.0199,0.0126,0.0108),tilt=2.,lean=-.02,crease=.0042,irisr=.582,
  nose=((0,.0000,.0778,.0045),(0,-.0125,.0850,.0050),(0,-.0245,.0920,.0056)),tip=(0,-.0268,.0940),tipr=(0.0072,0.0062,0.0064),ala=(.0062,-.0294,.0876),alar=(0.0041,0.0037,0.0052),
  mouth=(0,-.0520),mw=.0205,smile=.0040,ul=.0024,ll=.0037,neck=(.0355,.0380),neckc=(-.018,-.028),ear=(.0705,-.009,-.006),ears=.82,earr=20.),
 child=dict(                                                                               # round, open
  cut=LINE((-.0840,.0005,.0590,.0580,.0585),(-.0826,.0145,.0690,.0415,.0540),(-.0780,.0285,.0758,.0250,.0470),(-.0680,.0440,.0785,.0050,.0330),(-.0520,.0570,.0795,-.0200,.0120),(-.0330,.0660,.0805,-.0540,-.0020),(-.0080,.0710,.0795,-.0810,-.0105),(.0270,.0740,.0798,-.0965,-.0105),(.0600,.0720,.0745,-.0950,-.0105),(.0900,.0565,.0515,-.0770,-.0105),(.1070,.0335,.0215,-.0520,-.0105),(.1140,.0010,-.0095,-.0115,-.0105)),
  square=2.18,skullc=(0,.0354,-.0106),skullr=(.0745,.0785,.0915),
  cheek=(.0405,-.0285,.0510),cheekr=(.0240,.0205,.0215),jaw=_,chin=(0,-.0690,.0655),chinr=(.0130,.0092,.0110),
  brow=((.0135,.0265,.0800),(.0320,.0308,.0745),(.0500,.0240,.0560)),browr=.0017,ridge=.0012,sock=(.0316,.0020,.0945),sockr=(.0235,.0170,.0210),
  eye=(.0326,0.,.0472),eyr=0.0242,open=(0.0206,0.0140,0.0117),tilt=2.,lean=-.02,crease=.0040,irisr=.622,
  nose=((0,-.0060,.0765,.0044),(0,-.0140,.0820,.0050),(0,-.0215,.0870,.0056)),tip=(0,-.0236,.0888),tipr=(0.0073,0.0063,0.0064),ala=(.0062,-.0258,.0832),alar=(0.0041,0.0036,0.0049),
  mouth=(0,-.0470),mw=.0195,smile=.0044,ul=.0024,ll=.0036,neck=(.0325,.0350),neckc=(-.016,-.026),ear=(.0730,-.008,-.005),ears=.84,earr=26.),
 smallest=dict(                                                                            # rounder still: cheeks
  cut=LINE((-.0785,.0005,.0555,.0545,.0550),(-.0772,.0155,.0655,.0385,.0510),(-.0730,.0305,.0718,.0220,.0440),(-.0630,.0465,.0748,.0020,.0300),(-.0480,.0600,.0762,-.0220,.0100),(-.0300,.0685,.0775,-.0540,-.0030),(-.0060,.0720,.0770,-.0790,-.0100),(.0270,.0735,.0778,-.0945,-.0100),(.0600,.0715,.0730,-.0930,-.0100),(.0900,.0560,.0505,-.0750,-.0100),(.1060,.0335,.0210,-.0510,-.0100),(.1135,.0010,-.0090,-.0110,-.0100)),
  square=2.16,skullc=(0,.037,-.010),skullr=(.0735,.0765,.0885),
  cheek=(.0405,-.0290,.0490),cheekr=(.0260,.0220,.0225),jaw=_,chin=(0,-.0645,.0620),chinr=(.0125,.0088,.0105),
  brow=((.0140,.0280,.0785),(.0320,.0322,.0725),(.0495,.0255,.0545)),browr=.0014,ridge=.0010,sock=(.0314,.0020,.0920),sockr=(.0235,.0170,.0205),
  eye=(.0325,0.,.0440),eyr=0.0256,open=(0.0222,0.0156,0.0130),tilt=2.,lean=-.02,crease=.0038,irisr=.640,
  nose=((0,-.0090,.0750,.0042),(0,-.0145,.0795,.0048),(0,-.0195,.0835,.0054)),tip=(0,-.0212,.0855),tipr=(0.0072,0.0062,0.0060),ala=(.0060,-.0232,.0805),alar=(0.0039,0.0033,0.0044),
  mouth=(0,-.0435),mw=.0180,smile=.0042,ul=.0024,ll=.0036,neck=(.0315,.0340),neckc=(-.015,-.025),ear=(.0725,-.008,-.004),ears=.82,earr=26.))
def FACES():return {w:dict(q,who=w,slit=.0013) for w,q in G.items()}
def cuts(q,n=260):
    """the hand-drawn rows as a smooth outline, evenly spaced in height"""
    from scipy.interpolate import CubicSpline
    R=np.array(q['cut'],float);k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R[:,:4],axis=0)*[1,.7,.35,.35],axis=1))];C=CubicSpline(k/k[-1],R,bc_type='natural')(np.linspace(0,1,4000));y=np.maximum.accumulate(C[:,0]);Y=np.linspace(y[0],y[-1],n);o=np.stack([np.interp(Y,y,C[:,j]) for j in range(5)],1);o[:,0]=Y
    from scipy.ndimage import gaussian_filter1d as gf;w=ss(y[0]+.006,y[0]+.024,Y)*ss(y[-1]-.004,y[-1]-.020,Y);sm=gf(o,.0060/(Y[1]-Y[0]),axis=0,mode='nearest');o=np.c_[Y,(o*(1-w[:,None])+sm*w[:,None])[:,1:]]
    nf=2+(q['square']-2)*ss(.075,.02,Y)*ss(q['cut'][1][0],q['cut'][4][0],Y);return np.c_[o,nf,np.full(n,2.05)]
def eyeR(q):return rot(0,7.,0)@rot(0,0,q['tilt'])                                         # a little outwards, outer corner a little higher
def lidcurve(q,n=25,up=True,w=1.,dy=0.,r=None):
    """points on the ball of the left eye along the edge of a lid"""
    a,hu,hl=q['open'];u=np.linspace(-w,w,n);uc=np.clip(u,-.999,.999);y=(hu*(1-uc*uc)**.60*(1+q['lean']*uc) if up else -hl*(1-uc*uc)**.72)+dy;x=u*a;R=eyeR(q);r=q['eyr']+.0012 if r is None else r;z=np.sqrt(np.maximum(r*r-x*x-y*y,1e-7));return np.array(q['eye'])+np.stack([x,y,z],1)@R
def onskin(c,x,y,z0=.02,z1=.14,n=60):
    """where the clay's skin is, looking at it from the front"""
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));z=np.linspace(z1,z0,n);X=np.stack([np.repeat(x.ravel()[:,None],n,1),np.repeat(y.ravel()[:,None],n,1),np.broadcast_to(z,(x.size,n))],-1);d=c.dist(X.reshape(-1,3)).reshape(-1,n);i=np.argmax(d<0,1);i=np.clip(i,1,n-1);k=np.arange(x.size);t=d[k,i-1]/(d[k,i-1]-d[k,i]+1e-12);return (z[i-1]+(z[i]-z[i-1])*np.clip(t,0,1)).reshape(x.shape)
def mouthy(q,x):
    """height of the line between the lips: a quiet smile, the corners a little up"""
    u=np.abs(np.asarray(x,float))/q['mw'];return q['mouth'][1]+q['smile']*np.minimum(u,1.35)**2*(1-.18*np.minimum(u,1.35)**2)
SLIT=.86                                                                                       # where the cut between the lips ends, of half the mouth: bluntly, while it is still wider than a grain of clay.  from there on the line is drawn
def gap(q,x):
    """half of how far the lips stand apart in the clay (the finished face closes them: face_moods.py)"""
    u=np.clip(np.abs(np.asarray(x,float))/(q['mw']*SLIT),0,1);return q['slit']*(1-u**5)**.55
def inside(q,X):
    """1 within the mouth: between the lips (as measured in the clay), or deep behind them"""
    ax=np.abs(X[:,0]);dy=X[:,1]-mouthy(q,X[:,0]);d=np.interp(ax,q['_mx'],q['_mz'])-X[:,2];t,b=[np.interp(ax,q['_gx'],q[k]) for k in('_gt','_gb')];return np.maximum(ss(.0006,-.0001,np.where(dy>0,dy-t,-dy-b))*ss(.0004,.0016,d),ss(.0050,.0075,d)*(np.abs(dy)<.0065))*(X[:,2]>.04)*ss(q['mw']*1.06,q['mw']*.98,ax)
def lips(q):
    """two soft cushions, hardly raised"""
    c=Clay();n=25;u=np.linspace(-1,1,n);t=np.abs(u);x=u*q['mw'];y=mouthy(q,x);z=np.interp(np.abs(x),q['_mx'],q['_mz']);g=gap(q,x)
    r=q['ul']*np.maximum(1-t**2.4,0)**.75+.0004;c.tube(np.stack([x,y+g+r*.85,z-.0010-r*.35-.0080*t**5,r],1),k=.002);r2=q['ll']*np.maximum(1-t**2.2,0)**.75+.0004;c.tube(np.stack([x*.93,y-g-r2*.85,z-.0012-r2*.35-.0080*t**5,r2],1),k=.002);return c
def head(q,ear=True,neck=.17):
    c=Clay();c.cuts(cuts(q),.01)
    if q['jaw']:c.tube(q['jaw'],k=.030,n=13,both=True);c.egg((.0425,-.0480,.0250),(.0185,.0240,.0320),.034,both=True)                  # a jaw, and flesh between it and the cheek
    c.egg(q['cheek'],q['cheekr'],.040,both=True);c.egg(q['chin'],q['chinr'],.022)
    # neck: from under the skull down into the collar; the chin stands out over it
    a,b=q['neck'];z0,z1=q['neckc'];y0=q['cut'][0][0];c.tube([(0,y0*.35,z0,a*.95),(0,y0-.020,(z0+z1)/2,a),(0,y0-.075,z1,b),(0,y0-neck,z1-.004,b*1.22)],k=.016,n=9)
    B=np.array(q['brow']);B=np.concatenate([B[::-1]*[-1,1,1],[[0,B[0,1]-.001,B[0,2]+.0007]],B]);c.tube(np.c_[B[:,:2],B[:,2]-q['ridge']*1.1-.0010,np.full(7,q['ridge'])],k=.018,n=25);c.egg(np.array(q['sock'])-[.002,0,0],np.array(q['sockr'])*[.88,1,1],.028,op=1,both=True)
    x=np.linspace(0,q['mw']*1.5,24);q['_mx']=x;q['_mz']=onskin(c,x,mouthy(q,x))
    # nose: a soft bridge and one small round tip.  no holes
    c.tube(q['nose'],k=.018,n=9);c.egg(q['tip'],q['tipr'],.010);c.egg(q['ala'],q['alar'],.0085,both=True)
    # the mouth: two soft cushions, and between them a slit with room behind it
    lp=lips(q)
    for t_,op,i0,n,k,_k in lp.p:c.p.append((t_,op,len(c.s),n,.0060,(0,0,0)));c.s+=lp.s[i0:i0+n]
    q['_quiet']=Clay();q['_quiet'].p=list(c.p);q['_quiet'].s=list(c.s)
    xs=np.linspace(-1,1,31)*q['mw']*SLIT;g=gap(q,xs);deep=.0105*(1-np.abs(np.linspace(-1,1,31))**3)+.0012;zz=np.interp(np.abs(xs),x,q['_mz']);c.tube(np.c_[xs,mouthy(q,xs),zz+.004-deep,deep,0*xs,1+0*xs,0*xs,np.maximum(g,.00012)/deep],k=.0022,op=1)
    yh=q['mouth'][1]-q['slit']-q['ll']*2.5;c.egg((0,yh,float(onskin(c,0.,yh))+.0040),(q['mw']*.62,.0026,.0040),.0110,op=1)
    # lids round the ball, the opening, a soft fold above
    E=np.array(q['eye']);R=eyeR(q);rl=q['eyr']+.0017;c.egg(E,(rl,)*3,.0085,both=True);a_,hu,hl=q['open'];c.eye(E,a_,hu,hl,R,q['lean'],.0011)
    cr=lidcurve(q,15,True,.86,q['crease'],rl+.0008);w=np.sin(np.linspace(0,math.pi,15));c.tube(np.c_[cr+nrm(cr-E)*(.0042*(1-w**.8))[:,None],.0001+.0009*w],k=.0046*1.,op=1,both=True)
    if ear:earclay(c,q)
    # how far the slit really stands open, side by side: what has to be moved to close it
    xg=np.linspace(0,q['mw']*1.45,30);dy=np.linspace(-.0075,.0075,121);t=np.zeros(30);b=np.zeros(30)
    for dz in(.0016,.0028,.0042,.0060):
        X=np.stack([np.repeat(xg[:,None],121,1),mouthy(q,xg)[:,None]+dy[None],np.repeat((np.interp(xg,x,q['_mz'])-dz)[:,None],121,1)],-1);d=c.dist(X.reshape(-1,3)).reshape(30,121)>0;m=d[:,60];up=np.where(m,np.argmin(np.c_[d[:,60:],np.zeros(30,bool)],1),0);dn=np.where(m,np.argmin(np.c_[d[:,60::-1],np.zeros(30,bool)],1),0);h=dy[1]-dy[0];t=np.maximum(t,up*h);b=np.maximum(b,dn*h)
    k=np.array([1,2,3,2,1.])/9;pad=lambda v:np.convolve(np.r_[v[2],v[1],v,v[-1],v[-1]],k,'valid');wide=lambda v:np.maximum.reduce([v,np.r_[v[1:],0],np.r_[0,v[:-1]],np.r_[v[2:],0,0],np.r_[0,0,v[:-2]]]);q['_gx'],q['_gt'],q['_gb']=xg,pad(wide(t)),pad(wide(b))       # rather a little too wide: then the lips close to the very end
    return c
def lidrim(q,k=1.):
    """the dark soft edge of the upper lid, a little longer at the outer corner"""
    c=Clay();n=25;rl=q['eyr']+.0021;L_=lidcurve(q,n,True,1.,.0001,rl);u=np.linspace(-1,1,n);E=np.array(q['eye']);out=nrm(L_-E);L2=L_+out*(.0004+.0008*k*(.4+.6*ss(-.6,.9,u)))[:,None]+np.array([0,.0010*k,0])*ss(-.2,1.,u)[:,None]+np.array([.0020,.0008,-.0006])*(k*ss(.72,1.,u))[:,None]
    r=.00065+.00085*k**.5*ss(-1.02,.1,u)*(1-.62*ss(.72,1.,u));up=np.cross(np.gradient(L2,axis=0),out);c.tube(np.c_[L2,r*1.25,nrm(up),np.full(n,.60)],k=.0005,both=True);return c
def brows(q,c,strands=5):
    """soft brush strokes lying on the brow: long flat strands that start at the nose and run together at the temple.  c: the head they lie on.  -> clay, places, up"""
    B=np.array(q['brow']);n=19;m=curve(B,n);t=np.linspace(0,1,n);w=q['browr']*(.30+.70*ss(-.06,.16,t)**.7)*(1-.86*ss(.38,1.,t)**1.2);o=[];U=[];W=[]
    F=c.field((-.07,-.01,.02),(.07,.055,.115),.0012)
    for j,s in enumerate(np.linspace(-1,1,strands)):
        p=m.copy();p[:,1]+=w*s*.72*(1-.25*t)+.0012*(1-t)*s;p[:,0]-=.0018*(1-abs(s))*(1-t)**3*0+.0010*abs(s)*(1-t)**2*-1;P0=p.copy()
        for _i in range(6):d=F.at(P0);g=F.grad(P0);P0=P0-g*(d-.0001-.0006*(1-abs(s)))[:,None]
        o.append(P0);U.append(F.grad(P0));W.append(w*(.60-.06*abs(s)))
    o,U,W=np.array(o),np.array(U),np.array(W);k=Clay()
    for i in range(strands):k.tube(np.c_[o[i],W[i]+.0002,U[i],np.full(n,.34)],k=.0010,both=True)
    return k,o,U
def earclay(c,q):
    """a small ear: rim, bowl, lobe.  own place: x ahead, y up, z away from the head"""
    e=Clay();e.egg((-.004,.005,.0005),(.0160,.0200,.0040),.004,R=rot(0,0,10));e.egg((-.001,-.017,.0012),(.0090,.0110,.0042),.008)
    e.tube([(.0055,-.001,.0015,.0024),(.0095,.0085,.0030,.0029),(.0072,.0165,.0042,.0032),(.0010,.0222,.0050,.0034),(-.0070,.0232,.0058,.0034),(-.0145,.0186,.0063,.0034),(-.0185,.0095,.0066,.0033),(-.0175,-.0040,.0058,.0031),(-.0115,-.0155,.0040,.0029),(-.0050,-.0235,.0028,.0028)],k=.0036,n=33)
    e.tube([(-.0030,.0175,.0030,.0018),(-.0088,.0100,.0048,.0024),(-.0080,-.0040,.0050,.0024),(-.0020,-.0105,.0042,.0022)],k=.0045,n=21)
    e.egg((.0010,.0010,.0068),(.0080,.0105,.0060),.0045,op=1,R=rot(0,0,8));e.egg((.0082,-.0035,.0040),(.0030,.0046,.0026),.0040);e.egg((.0050,.0065,.0020),(.0045,.0050,.0030),.005)
    a=math.radians(q['earr']);s=q['ears'];Z=nrm([math.cos(a),.05,math.sin(a)]);X=nrm(np.array([-math.sin(a),0,math.cos(a)]));Y=np.cross(Z,X);tl=math.radians(-8);X,Y=X*math.cos(tl)+Y*math.sin(tl),Y*math.cos(tl)-X*math.sin(tl);R=np.stack([X,Y,Z]);o=np.array(q['ear'])
    for m in(1,-1):
        R2=R*np.array([m,1,1]);o2=o*np.array([m,1,1])
        for i,(t,op,i0,n,k,_k) in enumerate(e.p):f=Clay();f.p=[(t,op,0,n,k if i or op else .0080,(0,0,0))];f.s=e.s[i0:i0+n];c.put(f,R2,o2,s)
    return c
