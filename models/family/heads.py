"""five heads.  x to the person's left, y up, z ahead; nought is between the ears at the height of the eyes; metres"""
from clay import *
# ---------------------------------------------------------------- what makes a face: a grown man's, a small child's, and all between
MAN=dict(browy=0.,browr=.0044,irisr=.52,skullc=(0,.032,-.012),skullr=(.0765,.083,.098),fore=(0,.048,.032),forer=(.060,.056,.055),
 core=(0,-.034,.034),corer=(.0575,.074,.0555),cheek=(.047,-.020,.052),cheekr=(.021,.017,.024),fat=(.034,-.046,.056),fatr=(.017,.020,.018),
 gon=(.0510,-.070,.010),gonr=.0135,ram=(.0595,-.012,-.004),jawm=(.031,-.0985,.056),chin=(0,-.106,.0815),chinr=(.0185,.0135,.0135),muz=(0,-.066,.078),muzr=(.029,.027,.0225),
 brow=((0,.0225,.0855,.010),(.028,.0265,.0815,.0095),(.052,.0165,.0610,.0085)),browk=.016,
 eye=(.0318,0.,.0690),eyr=.0136,open=(.0166,.0076,.0050),tilt=2.,lean=-.10,sock=(.0335,.0015,.1005),sockr=(.0215,.0140,.0215),crease=.0050,
 nas=(0,.008,.0890,.0078),mid=(0,-.018,.1020,.0078),tip=(0,-.0385,.1130),tipr=(.0102,.0092,.0092),ala=(.0112,-.0445,.1005),alar=(.0074,.0076,.0105),nos=(.0062,-.0515,.1045),nosr=(.0036,.0042,.0056),nbase=(0,-.045,.097),nbaser=(.0125,.010,.0125),
 mouth=(0,-.0700,.1010),mw=.0238,mz=.0165,smile=.0024,ul=.0036,ll=.0050,lipz=.0,neck=(.0555,.0560),neckc=(-.020,-.034),ear=(.0765,-.010,-.006),ears=.94,earr=22.)
KID=dict(browy=.0015,browr=.0034,irisr=.60,skullc=(0,.037,-.010),skullr=(.0735,.0765,.0885),fore=(0,.042,.028),forer=(.059,.054,.051),
 core=(0,-.018,.030),corer=(.0575,.0545,.0495),cheek=(.041,-.021,.045),cheekr=(.021,.018,.021),fat=(.0355,-.0345,.0430),fatr=(.0245,.0225,.0235),
 gon=(.0445,-.046,.012),gonr=.0135,ram=(.0565,-.010,-.002),jawm=(.027,-.0640,.045),chin=(0,-.0700,.0620),chinr=(.0150,.0110,.0115),muz=(0,-.044,.0645),muzr=(.0240,.0195,.0185),
 brow=((0,.0215,.0745,.009),(.027,.0240,.0710,.0085),(.049,.0165,.0530,.0080)),browk=.024,
 eye=(.0300,0.,.0585),eyr=.0150,open=(.0176,.0104,.0062),tilt=3.,lean=-.04,sock=(.0305,.0010,.0885),sockr=(.0210,.0145,.0185),crease=.0040,
 nas=(0,.003,.0745,.0070),mid=(0,-.011,.0805,.0068),tip=(0,-.0225,.0880),tipr=(.0083,.0076,.0076),ala=(.0086,-.0260,.0795),alar=(.0055,.0054,.0074),nos=(.0046,-.0297,.0840),nosr=(.0026,.0029,.0042),nbase=(0,-.027,.0765),nbaser=(.0100,.0075,.0100),
 mouth=(0,-.0445,.0845),mw=.0192,mz=.0140,smile=.0032,ul=.0031,ll=.0039,lipz=0.,neck=(.0385,.0405),neckc=(-.016,-.026),ear=(.0735,-.008,-.004),ears=.86,earr=24.)
def blend(a,b,t):
    o={}
    for k in a:
        x,y=a[k],b[k]
        o[k]=tuple(tuple(mix(i,j,t)) for i,j in zip(x,y)) if k=='brow' else (mix(x,y,t) if np.ndim(x) else float(x+(y-x)*t))
    return o
def face(youth,fem=0.,**kw):
    """youth 0 grown .. 1 six years old;  fem softens brow, jaw and nose"""
    q=blend(MAN,KID,youth);f=fem*(1-.6*youth);q['gonr']*=1-.10*f;g=np.array(q['gon']);q['gon']=g+f*np.array([-.0045,.003,0]);q['chinr']=np.array(q['chinr'])*(1-.18*f);q['chin']=np.array(q['chin'])+f*np.array([0,.003,-.001]);q['jawm']=np.array(q['jawm'])+f*np.array([-.004,.002,0])
    q['corer']=np.array(q['corer'])*(1-np.array([.045,.03,.0])*f);b=np.array(q['brow']);b[:,2]-=.0035*f;b[:,3]*=1-.10*f;q['brow']=b;q['tipr']=np.array(q['tipr'])*(1-.14*f);q['alar']=np.array(q['alar'])*(1-.12*f);a=np.array(q['ala']);a[0]*=1-.10*f;q['ala']=a
    for k in('nas','mid'):v=np.array(q[k]);v[3]*=1-.13*f;v[2]-=.0015*f;q[k]=v
    q['tip']=np.array(q['tip'])+f*np.array([0,.0015,-.0025]);q['ul']*=1+.12*f;q['ll']*=1+.08*f;q['mw']*=1-.05*f;o=np.array(q['open']);q['open']=o*(1+np.array([.03,.17,.05])*f);q['tilt']+=2*f;q['neck']=np.array(q['neck'])*(1-.16*f)
    for k,v in kw.items():
        if k.endswith('_'):q[k[:-1]]=np.asarray(q[k[:-1]],float)+np.asarray(v,float)       # name_=... adds
        elif k.endswith('x'):q[k[:-1]]=np.asarray(q[k[:-1]],float)*np.asarray(v,float)     # namex=... times
        else:q[k]=v
    return q
def lidcurve(q,n=25,up=True,w=1.,dy=0.,r=None):
    """points on the ball of the left eye along the edge of a lid"""
    a,hu,hl=q['open'];u=np.linspace(-w,w,n);uc=np.clip(u,-.999,.999);y=(hu*(1-uc*uc)**.60*(1+q['lean']*uc) if up else -hl*(1-uc*uc)**.72)+dy;x=u*a;R=eyeR(q);r=q['eyr']+.0012 if r is None else r;z=np.sqrt(np.maximum(r*r-x*x-y*y,1e-7));return np.array(q['eye'])+np.stack([x,y,z],1)@R
def eyeR(q):return rot(0,9.,0)@rot(0,0,q['tilt'])                                         # a little outwards, outer corner a little higher
def onskin(c,x,y,z0=.02,z1=.14,n=60):
    """where the clay's skin is, looking at it from the front"""
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));z=np.linspace(z1,z0,n);X=np.stack([np.repeat(x.ravel()[:,None],n,1),np.repeat(y.ravel()[:,None],n,1),np.broadcast_to(z,(x.size,n))],-1);d=c.dist(X.reshape(-1,3)).reshape(-1,n);i=np.argmax(d<0,1);i=np.clip(i,1,n-1);k=np.arange(x.size);t=d[k,i-1]/(d[k,i-1]-d[k,i]+1e-12);return (z[i-1]+(z[i]-z[i-1])*np.clip(t,0,1)).reshape(x.shape)
def mouthcurve(q,n=21,w=1.,dy=0.,dz=0.):
    """the line between the lips, on the skin"""
    m=q['mouth'];u=np.linspace(-w,w,n);x=u*q['mw'];y=m[1]+dy+q['smile']*(np.abs(u)**2.2)*1.2-.0008*np.exp(-(u/.22)**2)+.0004*np.exp(-((np.abs(u)-.45)/.2)**2);z=np.interp(np.abs(x),q['_mx'],q['_mz'])+dz;return np.stack([x,y,z],1)
def lips(q):
    c=Clay();n=25;u=np.linspace(-1,1,n);t=np.abs(u);ul,ll=q['ul'],q['ll'];P1=mouthcurve(q,n,1.0,dz=-.0012+q['lipz']);r=ul*np.maximum(1-t**2.4,0)**.8*(.88+.26*np.exp(-((t-.25)/.17)**2)-.12*np.exp(-(t/.10)**2))+.0004;P1[:,1]+=r*.80;P1[:,2]-=.0012*t**2;c.tube(np.c_[P1,r],k=.002)
    P2=mouthcurve(q,n,.93,dz=-.0022+q['lipz']);r2=ll*np.maximum(1-t**2.3,0)**.75*(1.-.05*np.exp(-(t/.16)**2))+.0004;P2[:,1]-=r2*.84;c.tube(np.c_[P2,r2],k=.0015);return c
def head(q,ear=True,neck=.16):
    c=Clay();c.egg(q['skullc'],q['skullr'],.01);c.egg(q['fore'],q['forer'],.03);c.egg(q['core'],q['corer'],.035)
    g,r=np.array(q['gon']),q['gonr'];c.tube([(*q['ram'],r*.95),(*g,r),(*q['jawm'],r*.93),(q['chin'][0]+.008,q['chin'][1]+.001,q['chin'][2]-.004,r*.90)],k=.030,n=13,both=True)
    c.egg(q['cheek'],q['cheekr'],.022,both=True);c.egg(q['fat'],q['fatr'],.022,both=True);c.egg(q['chin'],q['chinr'],.016);c.egg(q['muz'],q['muzr'],.027)
    # neck: from under the skull down into the collar
    a,b=q['neck'];z0,z1=q['neckc'];y0=q['chin'][1];c.tube([(0,y0*.35,z0,a*.93),(0,y0-.030,(z0+z1)/2,a),(0,y0-.085,z1,b),(0,y0-neck,z1-.004,b*1.20)],k=.022,n=9)
    c.tube([(q['ram'][0]*.92,-.030,-.020,a*.17),(a*.55,y0-.050,z0+a*.55,a*.19),(a*.20,y0-.105,z1+a*.88,a*.17)],k=.018,n=9,both=True)
    c.egg((0,y0-.040,z1+a*.80),(a*.16,a*.26,a*.16),.012)
    c.tube(q['brow'],k=q['browk'],n=9,both=True)
    c.egg(q['sock'],q['sockr'],.020,op=1,both=True)
    x=np.linspace(0,q['mw']*1.4,24);q['_mx']=x;q['_mz']=onskin(c,x,q['mouth'][1])
    # nose
    t=np.array(q['tip']);tr=np.array(q['tipr']);c.egg(q['nbase'],q['nbaser'],.012);c.tube([(*q['nas'][:3],q['nas'][3]),(*q['mid'][:3],q['mid'][3]),(t[0],t[1]+tr[1]*.25,t[2]-tr[2]*.35,tr[0]*.80)],k=.010,n=9);c.egg(t,tr,.006);c.egg(q['ala'],q['alar'],.0048,both=True)
    c.tube([(t[0],t[1]-tr[1]*.45,t[2]-tr[2]*.55,tr[0]*.36),(0,q['nos'][1]-.0004,q['nos'][2]-.0045,tr[0]*.38),(0,q['nos'][1]-.0012,q['nos'][2]-.0100,tr[0]*.42)],k=.004,n=7)
    # groove behind the wings of the nose
    al=np.array(q['ala']);ar=np.array(q['alar']);c.tube([(al[0]+ar[0]*.55,al[1]+ar[1]*1.0,al[2]-ar[2]*.62,.0012),(al[0]+ar[0]*1.12,al[1]+.0005,al[2]-ar[2]*.62,.0014),(al[0]+ar[0]*.85,al[1]-ar[1]*.95,al[2]-ar[2]*.45,.0011)],k=.0065,op=1,n=9,both=True)
    c.egg(q['nos'],q['nosr'],.0022,op=1,R=rot(-22,0,0),both=True)
    # mouth: lips, the line between them, corners, the hollow under the lower lip, the groove under the nose
    lp=lips(q)
    for j,(t_,op,i0,n,k,_) in enumerate(lp.p):c.p.append((t_,op,len(c.s),n,.0038 if j==0 else .0042,(0,0,0)));c.s+=lp.s[i0:i0+n]
    m=q['mouth'];ytop=m[1]+q['ul']*1.72;yb=q['nos'][1]-.0035;yy=np.linspace(yb,ytop,5);zz=onskin(c,0*yy,yy);c.tube(np.c_[0*yy,yy,zz+.0022,np.linspace(.0016,.0026,5)],k=.0055,op=1)
    M=mouthcurve(q,25,1.03);M[:,2]=onskin(c,M[:,0],M[:,1])+.0002;u=np.abs(np.linspace(-1.03,1.03,25));c.tube(np.c_[M,.0010-.0002*u],k=.0030,op=1)
    e=M[-1];c.egg(e+np.array([.0006,.0004,.0026]),(.0020,.0020,.0026),.0060,op=1,both=True)
    yh=m[1]-q['ll']*2.5;c.egg((0,yh,float(onskin(c,0.,yh))+.0030),(q['mw']*.60,.0022,.0036),.0085,op=1)
    # lids round the ball, the opening, the fold above
    E=np.array(q['eye']);R=eyeR(q);rl=q['eyr']+.00165;c.egg(E,(rl,)*3,.0065,both=True);a_,hu,hl=q['open'];c.eye(E,a_,hu,hl,R,q['lean'],.0010)
    cr=lidcurve(q,15,True,1.02,q['crease'],rl+.0004);w=np.sin(np.linspace(0,math.pi,15))**.7;c.tube(np.c_[cr,.0002+.0010*w],k=.0036,op=1,both=True)
    lo=lidcurve(q,13,False,.95,-.0050,rl+.0012);c.tube(np.c_[lo,.0002+.0005*np.sin(np.linspace(0,math.pi,13))],k=.0060,op=1,both=True)
    c.egg(E+np.array([-a_*1.02,-.0006,q['eyr']*.62])@R,(.0024,.0017,.0030),.002,op=1,both=True)       # inner corner
    if ear:earclay(c,q)
    return c
def lashes(q,k=1.):
    """a dark soft edge on the upper lid, a little longer at the outer corner"""
    c=Clay();n=21;rl=q['eyr']+.0021;L_=lidcurve(q,n,True,1.,.0002,rl);u=np.linspace(-1,1,n);E=np.array(q['eye']);out=nrm(L_-E);L2=L_+out*(.0006+.0010*k*(.4+.6*ss(-.6,.9,u)))[:,None]+np.array([0,.0009*k,0])*ss(-.2,1.,u)[:,None]*1.3+np.array([.0016,.0004,-.0006])*(k*ss(.75,1.,u))[:,None]
    r=(.00055+.00065*k*ss(-1.,.3,u)*(1-.55*ss(.8,1.,u)));up=np.cross(np.gradient(L2,axis=0),out);c.tube(np.c_[L2,r*1.25,nrm(up),np.full(n,.55)],k=.0005,both=True);return c
def earclay(c,q):
    """a real ear: rim, inner rim, bowl, the little lid in front of it, lobe.  own place: x ahead, y up, z away from the head"""
    e=Clay();e.egg((-.004,.006,.0005),(.0165,.0225,.0036),.004,R=rot(0,0,14));e.egg((-.001,-.018,.0012),(.0088,.0112,.0038),.006)
    e.tube([(.0055,-.001,.0015,.0022),(.0100,.0085,.0030,.0027),(.0085,.0205,.0042,.0030),(-.0025,.0280,.0052,.0031),(-.0145,.0235,.0062,.0031),(-.0195,.0100,.0066,.0030),(-.0175,-.0040,.0058,.0028),(-.0115,-.0155,.0040,.0026),(-.0050,-.0235,.0028,.0026)],k=.0028,n=33)
    e.tube([(-.0030,.0195,.0032,.0017),(-.0095,.0120,.0052,.0023),(-.0108,.0010,.0060,.0025),(-.0070,-.0090,.0054,.0024),(-.0010,-.0125,.0046,.0024)],k=.0030,n=21);e.tube([(.0030,.0150,.0028,.0014),(-.0060,.0105,.0044,.0019)],k=.003,n=7)
    e.egg((.0005,.0000,.0062),(.0080,.0100,.0062),.0030,op=1,R=rot(0,0,8));e.egg((-.0045,.0205,.0070),(.0070,.0045,.0030),.0025,op=1,R=rot(0,0,25));e.egg((.0082,-.0035,.0040),(.0030,.0046,.0026),.0032);e.egg((.0050,.0065,.0020),(.0045,.0050,.0030),.004)
    a=math.radians(q['earr']);s=q['ears'];# rows: ear's x (ahead), y, z (away)
    Z=nrm([math.cos(a),.05,math.sin(a)*1.]);X=nrm(np.cross([0,1,0],Z)*-1.);X=nrm(np.array([-math.sin(a),0,math.cos(a)]));Y=np.cross(Z,X);tl=math.radians(-8);X,Y=X*math.cos(tl)+Y*math.sin(tl),Y*math.cos(tl)-X*math.sin(tl);R=np.stack([X,Y,Z]);o=np.array(q['ear'])
    for m in(1,-1):
        R2=R*np.array([m,1,1]);o2=o*np.array([m,1,1])
        for i,(t,op,i0,n,k,_) in enumerate(e.p):
            f=Clay();f.p=[(t,op,0,n,k if i or op else .0060,(0,0,0))];f.s=e.s[i0:i0+n];c.put(f,R2,o2,s)
    return c
WHO=['father','mother','teen','child','smallest']
def FACES():
    n=dict(nosrx=(.88,.80,.9));o=lambda h,l=1.:dict(openx=(1.,h,l));z=lambda v:dict(muz_=(0,0,v))
    return dict(father=face(0.,0.,cheekr=(.020,.0165,.024),**n,**o(.92,.95)),
      mother=face(.10,1.,**n,**o(.94),chin_=(0,.004,-.001),gon_=(-.002,.004,0),jawm_=(-.002,.004,0),cheek_=(-.001,.002,.001),muz_=(0,.001,-.0022),mouth_=(0,.0018,0)),
      teen=face(.30,.35,**n,**o(.92)),child=face(.68,.5,**n,**o(.92)),smallest=face(1.,.3,**n,**o(.94)))
