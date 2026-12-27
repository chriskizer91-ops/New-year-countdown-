"""THE FAMILY: father, mother, teen, child and the smallest one, in winter clothes, with faces, hands and a skeleton.   see NOTES.md
       import model as fam
       bodies=fam.family(T,(x,0,z),yaw,acts={'smallest':[('lantern',1.)]},wind=.3)          a moment holds bodies=[...]
       bodies=fam.people(T,where,lc,up,yaw)                                                 what kit.people(B,c,T,where,lc,up,under,yaw) drew, as bodies
   everything is a smooth function of the second T.  yaw 0: they look away from the viewer, along -z, like the old figures"""
import sys,os,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
FINGERS=[f+str(i) for f in 'IMRPT' for i in range(3)]
BONES=['hip','waist','chest','neck','head','eyeL','eyeR','lidL','lidR']+[a+s for a in('clav','arm','elb','thi','kne','ank','toe','hsh','hel','hth','hkn','hat','art') for s in 'LR']
HB=[('arm*','clav*','hsh*'),('arm*','chest','hsh*'),('art*','elb*','hel*'),('hip','thi*','hth*'),('thi*','kne*','hkn*')]
B_={k:i for i,k in enumerate(BONES)};NB=len(BONES);HAND0={'L':NB,'R':NB+17};ALL=NB+34
V=lambda *a:np.array(a,float);TAU=2*math.pi
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
mix=lambda a,b,t:a+(b-a)*t
nrm=lambda v:np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
rad=lambda *a:np.radians(np.array(a,float))
def R_(r):
    """a turn: its axis, as long as its angle (radians)"""
    r=np.asarray(r,float);a=math.sqrt(r@r)
    if a<1e-9:return np.eye(3)
    k=r/a;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*(K@K)
def half(A,B,t=.5):
    """a turn between two turns"""
    D=B@A.T;c=np.clip((np.trace(D)-1)/2,-1,1);a=math.acos(c)
    if a<1e-6:return A
    if a>3.13:a=3.13
    ax=np.array([D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1]])/(2*math.sin(a));return R_(ax*a*t)@A
def fr(x,up):x=nrm(x);z=nrm(np.cross(x,up));return np.stack([x,np.cross(z,x),z])
# ---------------------------------------------------------------- who they are (the same order, places and tempers as engine/folk.py)
WHO=[dict(name='father',x=0.,h=1.03,ph=.3,late=.25,jump=.3,one=1,sp=1.),dict(name='mother',x=.80,h=.955,ph=1.9,late=.35,jump=.2,one=0,sp=1.1),dict(name='teen',x=1.52,h=.945,ph=4.,late=.15,jump=.7,one=2,sp=1.2),dict(name='child',x=-.74,h=.82,ph=5.,late=.08,jump=.9,one=0,sp=1.2),dict(name='smallest',x=-1.36,h=.70,ph=2.4,late=.02,jump=1.,one=0,sp=1.35)]
BY={q['name']:q for q in WHO};NAMES=[q['name'] for q in WHO];TALL=dict(father=(1.80,0.),mother=(1.67,.05),teen=(1.65,.28),child=(1.41,.62),smallest=(1.15,1.))
POCKET=dict(father=(.130,.888),mother=(.124,.818),teen=(.128,.858))                     # where the wrist is when the hand is in the pocket
TONE=dict(father=(.40,.232,.155),mother=(.45,.275,.195),teen=(.43,.255,.175),child=(.45,.27,.19),smallest=(.47,.285,.205));BOOT=dict(father=(.075,.045,.027),mother=(.050,.030,.022),teen=(.060,.050,.045),child=(.055,.035,.028),smallest=(.20,.030,.026))
_D={}
LIP=dict(father=(.0050,.10),mother=(.0045,.08),teen=(.0035,.08))      # mouth: metres down, part wider
def data():
    """opened once"""
    if _D:return _D
    sys.path.insert(0,HERE);from pack import load
    O,M=load(os.path.join(HERE,'family.npz'));H,HM=O['hand'],M['hand'];F=O['boot'];fj=HM['joints']
    for w in NAMES:
        d=O[w];m=M[w];J={k:np.array(v) for k,v in m['J'].items()};h,y=TALL[w];P_=[];hs=h/1.80*(1.+.04*y);bs=h/1.80*(1+.06*y);d.update(J=J,h=h,sc=h/1.8,hs=hs,meta=m)
        if w in LIP:                 # grown-ups: a longer upper lip, a wider mouth, no dark furrow under the nose.  the lips move down as a whole, chin and nose stay
            k=m['eye'][0]/.0318;q=d['X']-J['eyes'];mo=np.array(m['mouth']);dy,wd=LIP[w];sk=(d['m']==0)*ss(.050*k,.084*k,q[:,2])*ss(.040*k,.012*k,np.abs(q[:,0]));u=(q[:,1]-mo[1])/k;f=np.where(u>0,ss(.0165,.003,u),ss(-.030,-.006,u))*sk
            g=np.exp(-(q[:,0]/(.012*k))**2)*ss(.0045,.009,u)*ss(.024,.017,u)*(q[:,2]>mo[2]-.016*k)*(d['m']==0);t=(.75*g)[:,None];d['N']=nrm(d['N']*(1-t)+nrm(V(0,-.12,1.)+np.stack([q[:,0]/(.05*k),0*u,0*u],1))*t);d['ao']=np.maximum(d['ao'],.80*g);lum=d['col'].mean(1);ref=np.median(d['col'][(g>.5)],0) if (g>.5).any() else d['col'].mean(0);d['col']=d['col']*(1-.6*g[:,None])+np.maximum(d['col'],ref)*(.6*g[:,None])
            d['X']=d['X']+np.stack([q[:,0]*wd*f,-dy*k*f,0*f],1).astype(d['X'].dtype);m['mouth']=(mo[0],mo[1]-dy*k,mo[2],mo[3]*(1+wd))
        # head: what a smile and raised brows do
        X=d['X'];q=X-J['eyes'];mo=np.array(m['mouth']);ax=np.abs(q[:,0]);sg=np.sign(q[:,0]);sk=(d['m']==0)&(X[:,1]>J['eyes'][1]-.16*h);k=m['eye'][0]/.0318;g=lambda c,r:np.exp(-((np.stack([ax,q[:,1],q[:,2]],1)-c)**2).sum(1)/(r*k)**2)*sk;c1=g([mo[3]*1.02,mo[1],mo[2]-.012*k],.0180);c2=g([mo[3]*1.50,mo[1]+.024*k,mo[2]-.020*k],.021);D=np.stack([sg*(c1*.0066+c2*.0012),c1*.0044+c2*.0044,-c1*.0030+c2*.0027],1)*k;i=np.nonzero(np.abs(D).max(1)>2e-5)[0];d['smile']=(i,D[i].astype(np.float32));b=np.exp(-((q[:,1]-m['eye'][1]-.026*k)/(.011*k))**2)*ss(.045,.062,q[:,2]/k)*sk*ss(.062*k,.045*k,ax);D=np.stack([0*b,b*.0042*k,0*b],1);i=np.nonzero(b>.02)[0];d['brow']=(i,D[i].astype(np.float32))
        if w in POCKET:i=(d['m']==4)&(X[:,2]>.02);u=np.hypot(np.abs(X[:,0])-POCKET[w][0],X[:,1]-POCKET[w][1]);i=np.nonzero(i)[0][np.argsort(u[i])[:14]];d['pocket']=V(*POCKET[w],X[i,2].mean()-.014)
        if w=='mother':u=q/hs;t_=(ss(-.003,.003,u[:,1]-(.071-.42*np.abs(u[:,0])))*(d['m']==0)*(u[:,2]>-.02))[:,None];d['col']=d['col']*(1-t_)+np.array([.085,.036,.016])*t_                # the skin between the roots of the hair
        i=(d['m']==6)&(X[:,1]<.17*h);d['ao']=np.where(i,np.maximum(d['ao'],.78),d['ao'])
        # a shoulder in a sleeve sinks a little when the arm hangs
        for s,sg in(('L',1),('R',-1)):S=J['arm'+s]+V(sg*.050,.046,0)*d['sc'];b=np.exp(-(((X-S)*[1,.9,.8])**2).sum(1)/(.058*d['sc'])**2)*np.isin(d['m'],(4,5));D=-d['N']*(b*.013*d['sc'])[:,None];i=np.nonzero(b>.03)[0];d['cap'+s]=(i,D[i].astype(np.float32))
        V_=[_v(d['X'],d['N'],d['col'],d['m'],d['ao'],d['s'],d['t'])];ix=[d['ix']];wt=[d['w']];I=[d['I']];fa=[d['far']];lo=[d['loose']];n=len(X);d['hand']={};d['fj']={}
        for s,sg in(('L',1),('R',-1)):
            dd=nrm(J['wri'+s]-J['elb'+s]);up=V(sg*.95,.35,.10);back=nrm(up-dd*(up@dd));Z=np.cross(dd,back);Z=Z if Z[2]>0 else -Z;R=np.stack([dd,back,Z]);hx=H['X'].copy();hx[:,1:]*=(1-.42*ss(.0,-.035,hx[:,0]))[:,None];X2=hx*hs@R+J['wri'+s];flip=np.linalg.det(R)<0;V_.append(_v(X2,H['N']@R,H['col']*np.array(TONE[w])*V(1.04,.97,.96),0*H['ao'],H['ao'],H['s']*hs,H['t']*hs));ix.append(H['ix']+HAND0[s]);wt.append(H['w']);f=lambda I_:I_[:,::-1] if flip else I_;I.append(f(H['I'])+n);fa.append(f(H['far'])+n);lo.append(np.zeros(len(X2)));n+=len(X2);d['hand'][s]=R;d['fj'][s]={a:(np.array(v[0])*hs@R+J['wri'+s],nrm(np.array(v[1])@R),v[2]*hs) for a,v in fj.items()}
            a=.14*sg;c,q_=math.cos(a),math.sin(a);R=np.array([[c,0,q_],[0,1,0],[-q_,0,c]]);X3=F['X']*[sg,1,1]*bs;X3[:,[0,2]]*=(1-.26*ss(.022,.055,X3[:,1]/bs))[:,None];at=np.array([J['ank'+s][0],.090*bs,J['ank'+s][2]]);V_.append(_v(X3@R.T+at,(F['N']*[sg,1,1])@R.T,F['col']*np.where(F['tint'][:,None]>.5,np.array(BOOT[w]),1),F['m'],F['ao'],F['s']*bs,F['t']*bs));ix.append(np.array([B_['ank'+s],B_['toe'+s],B_['kne'+s],B_['ank'+s]])[F['ix']]);wt.append(F['w']);f=lambda I_:I_[:,::-1] if sg<0 else I_;I.append(f(F['I'])+n);fa.append(f(F['far'])+n);lo.append(np.zeros(len(X3)));n+=len(X3)
        W=np.concatenate(V_).astype(np.float32);ix=np.concatenate(ix);wt=np.concatenate(wt).astype(np.float32);lo=np.concatenate(lo).astype(np.float32);I=np.concatenate(I).astype(np.uint32);fa=np.concatenate(fa).astype(np.uint32);d['lod']=[]
        for T_ in(I,fa):
            u=np.unique(T_);new=np.zeros(n,np.uint32);new[u]=np.arange(len(u));L=lo[u];mv=np.nonzero(L>.004)[0];inv=np.full(n,-1);inv[u]=np.arange(len(u));mo_={}
            for a in('smile','brow','capL','capR'):i,D=d[a];k_=inv[i]>=0;mo_[a]=(inv[i][k_],D[k_])
            sk_=skirt(d,w,W[u],ix[u],wt[u]);d['lod'].append(dict(pit=armpit(d,W[u],ix[u],wt[u],new[T_]) if T_ is I else None,sk=sk_,hem=sk_[0],V=W[u],ix=ix[u],w=wt[u],I=new[T_],mv=mv,lo=L[mv],mo=mo_,rest=W[u,:3][mv]))
        _D[w]=d
    return _D
def skirt(d,w,V_,ix,wt):
    """the part of a coat below the hips, and how it hangs on the thighs when its owner sits: (corners, weights)"""
    J=d['J'];h=d['h'];hi=J['hip'][1];D=np.zeros((len(V_),NB),np.float32);ok=(ix<NB).all(1);np.put_along_axis(D,np.minimum(ix,NB-1).astype(int),np.where(ix<NB,wt,0),1);leg=[B_[k] for k in('hip','thiL','thiR','hthL','hthR')];S_=D[:,leg].sum(1);i=np.nonzero(ok&np.isin(V_[:,9],(4,5,8))&(V_[:,1]<hi+.045*h/1.8)&(V_[:,1]>.15*h)&(S_>.3)&(D[:,B_['kneL']]+D[:,B_['kneR']]<.01))[0]
    x,y=V_[i,0],V_[i,1];g=.97*ss(hi+.045*h/1.8,hi-.07*h/1.8,y);l=ss(-.055,.055,x/d['sc']);W=D[i].copy();s_=S_[i];W[:,leg]=0;a=s_*(1-g);b=s_*g*l;c=s_*g*(1-l);m1=np.minimum(a*l,b);m2=np.minimum(a*(1-l),c);W[:,leg[0]]=a-m1-m2;W[:,leg[1]]=b-m1;W[:,leg[2]]=c-m2;W[:,leg[3]]=2*m1;W[:,leg[4]]=2*m2;kn=J['kneL'][1];sn=ss(kn+.055*h/1.8,kn-.060*h/1.8,y)          # what is longer than the knee hangs over it
    for a_,b_,c_ in(('thiL','kneL','hknL'),('thiR','kneR','hknR')):t=W[:,B_[a_]].copy();u=t*sn;m=np.minimum(u,t-u);W[:,B_[a_]]=t-u-m;W[:,B_[b_]]+=u-m;W[:,B_[c_]]+=2*m
    return i,W/np.maximum(W.sum(1,keepdims=True),1e-9)
EVEN=40
def armpit(d,V_,ix,wt,I):
    """the cloth round the shoulder joints: corners, their neighbours, how much, and what the evening-out took from them at rest"""
    J=d['J'];sc=d['sc'];X=V_[:,:3].astype(float);n=len(X);c=np.isin(V_[:,9],(4,5));w=np.zeros(n);dp=np.zeros(n)
    for j,sg in(('L',1),('R',-1)):f=1.42 if (V_[:,9]==5).any() and sc<.8 else 1.12;q=(X-J['arm'+j]-V(sg*.010,-.090*f,0)*sc)*[1.,.78,.9];w=np.maximum(w,1-ss(.100*f*sc,.200*f*sc,np.linalg.norm(q,axis=1)));q=(X-J['arm'+j]-V(sg*.012,-.125*f,0)*sc)*[1.,.9,.7];dp=np.maximum(dp,1-ss(.055*f*sc,.125*f*sc,np.linalg.norm(q,axis=1)))
    w*=c;i=np.nonzero(w>.01)[0]
    if not len(i):return None
    e=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]).astype(np.int64);e=np.unique(np.sort(e,1),axis=0);e=np.concatenate([e,e[:,::-1]]);inv=np.full(n,-1);inv[i]=np.arange(len(i));e=e[(inv[e[:,0]]>=0)&c[e[:,1]]];a=inv[e[:,0]];o=np.argsort(a,kind='stable');a=a[o];b=e[o,1];st=np.searchsorted(a,np.arange(len(i)));cnt=np.bincount(a,minlength=len(i));k=8;nb=np.repeat(i[:,None],k,1)
    for t in range(k):m=cnt>t;nb[m,t]=b[st[m]+t]
    P_=even(X.astype(np.float32),i,nb);return dict(i=i,nb=nb,w=w[i].astype(np.float32)[:,None],left=X[i,0]>0,deep=dp[i][:,None],dl=(X[i]-P_).astype(np.float32),on=cnt>2)
def even(X,i,nb,n=EVEN):
    u,loc=np.unique(np.concatenate([i[:,None],nb],1),return_inverse=True);loc=loc.reshape(len(i),-1);P_=X[u].copy();a=loc[:,0];b=loc[:,1:]
    for _ in range(n):P_[a]=.4*P_[a]+.6*P_[b].mean(1)
    return P_[a]
def _v(X,N,c,m,ao,s,t):
    m=np.broadcast_to(m,len(X));a=np.abs(N).argmax(1);g=~np.isin(m,(2,3));s=np.where(g,np.where(a==0,X[:,2],X[:,0]),s);t=np.where(g,np.where(a==1,X[:,2],X[:,1]),t)      # the grain, seen from the side a spot looks to
    o=np.zeros((len(X),14),np.float32);o[:,:3]=X;o[:,3:6]=N;o[:,6:9]=c;o[:,9]=m;o[:,10]=ao;o[:,11]=s;o[:,12]=t;return o
def mats():
    """skin eye hair knit wool quilt denim leather cord rubber"""
    import bodies as b
    return [b.mat(.70,.34,.24,.42,.10,0,grain='pores',per=900,deep=.00006),b.mat(.08,1.,0,.3,0,1.),b.mat(.60,.34,.14,.25,.16,grain='hair',per=520,deep=.0002,silk=.45),b.mat(.92,.4,1.,.2,.08,grain='knit',per=150,deep=.0010),b.mat(.92,.4,.55,.15,.05,grain='pores',per=520,deep=.00022),b.mat(.58,.55,.28,.40,.06,grain='pores',per=1100,deep=.00004),b.mat(.9,.4,.35,grain='pores',per=900,deep=.00012),b.mat(.50,.8,.1,grain='pores',per=420,deep=.00018),b.mat(.9,.4,.5),b.mat(.75,.3)]
# ================================================================ poses.   a pose says some things about a body; what it does not say stays as it was
#   hip  middle of the hips against standing, metres of a man of 1.80;  rh rw rc rn rd  turns of hips, waist, chest, neck, head;  cL cR shoulders
#   dL dR  from the shoulder to the wrist, 1 = the arm's whole length;  pL pR  where the elbow points;  hL hR  fingers' direction, bL bR  back of the hand, wL wR  how much of that (0: the hand follows the arm)
#   kL kR  curl of index, middle, ring, little finger, thumb, and spread;  fL fR  ball of the foot against standing (x y z), turned out, heel up;  qL qR  where the knee points
#   gz  eyes up/left;  sm  smile;  br  brows;  li  lids;  mirrored for the right side by M()
M=lambda v:np.asarray(v,float)*[-1,1,1]
def both(o,**k):
    """the same for left and right"""
    for a,v in k.items():v=np.asarray(v,float);o[a+'L']=v;o[a+'R']=M(v) if a in 'dphbq' else v*[1,-1,-1] if a=='c' else v*[-1,1,1,1,1] if a=='f' else v
    return o
def rest(w,T):
    """standing easily, the weight on one leg, breathing"""
    q=BY[w];ph=q['ph'];y=TALL[w][1];sd=1 if math.sin(ph*5)>0 else -1;s1=.5+.5*math.sin(T*.31+ph*2);k=.75+.25*s1;sw=.006*math.sin(T*.83+ph)+.004*math.sin(T*1.37+ph*2);o=dict(hip=V(sd*.045*k+sw,-.014,.0),rh=rad(-2,-3*sd,4.6*k*sd),rw=rad(2.,3*sd,-5.2*k*sd),rc=rad(2.,2.*math.sin(T*.41+ph),-2.2*k*sd),rn=rad(4+1.0*math.sin(T*.53+ph),2.*math.sin(T*.37+ph*1.7),1.*sd),rd=rad(-5+1.2*math.sin(T*.47+ph),4*math.sin(T*.29+ph*2.),1.5*sd),gz=rad(4.,2*math.sin(T*.6+ph)),sm=.55,br=.0,li=0.,cL=V(0,0,0),cR=V(0,0,0))
    puff=.10*(w in('child','smallest'));both(o,d=V(.17+puff,-.955,.05),p=V(.45,0,-1),h=V(0,-1,.1),b=V(.95,0,.30),w=.15,k=V(.22,.30,.38,.46,.25,.15),f=V(.006,0,0,0,0),q=V(.10,0,1.))
    fr_='R' if sd>0 else 'L';o['f'+fr_]=(o['f'+fr_]+(V(.040,0,.075,math.radians(15),math.radians(3)) if fr_=='L' else V(-.040,0,.075,-math.radians(15),math.radians(3))));return o
def P_up(w,T,k):
    """looks up: into the sky"""
    ph=BY[w]['ph'];a=k.get('deg',1.);return dict(rc=rad(-5*a,2.*math.sin(T*.41+ph),0),rn=rad((-8+.8*math.sin(T*.53+ph))*a,3.*math.sin(T*.33+ph),0),rd=rad((-19+1.6*math.sin(T*.47+ph))*a,6*math.sin(T*.27+ph*2.),3*math.sin(ph*3)),gz=rad(9.*a,0),sm=.65,br=.6)
def P_smile(w,T,k):return dict(sm=1.)
def P_point(w,T,k):
    """one arm out, ahead and up, the finger out"""
    ph=BY[w]['ph'];s=1 if k.get('side','R')=='L' else -1;j='L' if s>0 else 'R';up=k.get('up',.50);d=nrm(V(s*k.get('out',.20),up+.02*math.sin(T*1.1+ph),.86))*.965;m=lambda v:np.asarray(v,float)*[s,1,1];return {'d'+j:d,'p'+j:m(V(.55,-1,-.1)),'h'+j:d*[1,1.05,1]+V(0,.04,0),'b'+j:m(V(.45,.85,-.35)),'w'+j:.9,'k'+j:V(.02,.80,.95,1.05,.55,0.),'c'+j:rad(0,-s*10,s*12),'rc':rad(-3,-s*7,0),'rw':rad(-2,-s*4,0)}
def P_cheer(w,T,k):
    """arms up.  side: 'L', 'R' or both.  narrow 0..1: close to the body, for those who stand shoulder to shoulder"""
    q=BY[w];ph,sp=q['ph'],q['sp'];na=k.get('narrow',0.);o=dict(out=mix(.62,.12,na),sm=1.,br=.9,rc=rad(-7,3*math.sin(T*1.9+ph),0),rw=rad(-3,0,2*math.sin(T*2.1+ph)));sd=k.get('side','LR')
    for j,s in(('L',1),('R',-1)):
        if j in sd:wv=.10*math.sin(T*3.3*sp+ph+s);d=nrm(V(s*((.30+.10*q['jump'])*(1-.55*na)+wv*(1-.5*na)),1.,.10+.05*math.sin(T*2.6*sp+ph)))*(.94+.03*math.sin(T*4.1*sp+ph+s));o.update({'d'+j:d,'p'+j:V(s*mix(1.,.45,na),.15,mix(.55,1.,na)),'h'+j:d+V(s*.10,.0,.02),'b'+j:V(s*.45,0,-1.),'w'+j:.85,'k'+j:V(.10,.08,.12,.18,.10,1.),'c'+j:rad(-4,0,s*24)})
    a=k.get('hop',0.)*q['jump'];u=T*2.7*sp+ph;y=.5-.5*math.cos(u*2);o['hop']=a*.085*y**1.6;o['hip']=V(.012*math.sin(T*1.6*sp+ph),-.012-.030*a*(1-y)**2,0)
    return o
def P_pocket(w,T,k):
    """hands in the pockets"""
    o={}
    for j,s in(('L',1),('R',-1)):
        if j in k.get('side','LR'):o.update({'pk'+j:1.,'d'+j:V(s*.02,-.88,.18),'p'+j:V(s*.62,.0,-1.),'h'+j:V(-s*.24,-.93,-.38),'b'+j:V(s*.50,-.20,.84),'w'+j:1.,'k'+j:V(.18,.18,.2,.22,.1,-.3),'c'+j:rad(0,0,s*4)})
    return o
def P_reach(w,T,k):
    """a hand out to the side, low: to be taken (see 'hold')"""
    j=k['side'];s=1 if j=='L' else -1;return {'d'+j:V(s*.50,-.80,.10),'p'+j:V(s*.35,-.3,-1),'h'+j:V(s*.35,-.9,.15),'b'+j:V(-s*.1,.1,.9),'w'+j:.9,'k'+j:V(.62,.66,.70,.74,.5,0.)}
def P_kneel(w,T,k):
    """on one knee (the right one)"""
    y=TALL[w][1];sw=.004*math.sin(T*.9+BY[w]['ph']);return dict(hip=V(.01+sw,-.412+.012*y,-.09),rh=rad(9,0,1),rw=rad(9,0,0),rc=rad(7,0,0),rn=rad(4,0,0),rd=rad(-6,0,0),fL=V(.045,0,.255-.02*y,rad(6)[0],0),fR=V(.0,0.,-.475+.06*y,rad(2)[0],rad(66)[0]),qL=V(.22,.35,1.),qR=V(-.12,-.55,1.))
def P_crouch(w,T,k):
    """low, both feet on the ground, the arms on the knees"""
    sw=.004*math.sin(T*.8+BY[w]['ph']);o=dict(hip=V(sw,-.520,-.150),rh=rad(20,0,0),rw=rad(15,0,0),rc=rad(8,0,0),rn=rad(-4,0,0),rd=rad(-14,0,0));both(o,f=V(.050,0,.045,rad(17)[0],rad(17)[0]),q=V(.42,.5,1.),d=V(-.10,-.50,.70),p=V(1.,-.35,-.1),h=V(-.55,-.45,.75),b=V(.4,.9,.3),w=.8,k=V(.3,.35,.4,.45,.3,0.));return o
def P_bend(w,T,k):
    """bent forward, hands on the knees"""
    sw=.004*math.sin(T*.8+BY[w]['ph']);o=dict(hip=V(sw,-.075,-.150),rh=rad(30,0,0),rw=rad(13,0,0),rc=rad(6,0,0),rn=rad(-10,0,0),rd=rad(-16,0,0));both(o,f=V(.03,0,.0,rad(8)[0],0),q=V(.20,.2,1.),d=V(-.03,-.93,.28),p=V(1.,.1,-.5),h=V(-.25,-.85,.40),b=V(.35,.45,1.),w=.9,k=V(.35,.35,.4,.45,.3,.5));return o
def P_lantern(w,T,k):
    """kneeling, both hands at the rim of a paper lantern half a metre high.  lantern() says where it hangs"""
    o=P_kneel(w,T,k);o.update(rh=rad(4,0,1),rw=rad(5,0,0),rc=rad(3,0,0),rn=rad(4,0,0),rd=rad(1+1.0*math.sin(T*.5),2*math.sin(T*.37),0),gz=rad(-6,0),sm=.55,br=.5);return o
def P_sit(w,T,k):
    """on the edge of something: where = the edge, its height in where[1]"""
    ph=BY[w]['ph'];y=TALL[w][1];sw=lambda s:.035*math.sin(T*1.15*BY[w]['sp']+ph+s*.9);o=dict(hip=None,sit=1.,rh=rad(-9,0,0),rw=rad(7,0,0),rc=rad(4,0,0),rn=rad(2,0,0),rd=rad(-4,0,0));o['seat']=1.
    for j,s in(('L',1),('R',-1)):o['f'+j]=V(s*.02,-.340+.04*y,.440-.07*y+sw(s),s*rad(5)[0],rad(16)[0]);o['q'+j]=V(s*.10,.5,1.)
    both(o,d=V(.20,-.875,-.16) if y<.5 else V(.27,-.83,-.12),p=V(.6,0,-1.),h=V(.18,-.45,1.),b=V(.15,1.,.35),w=.95,k=V(.30,.30,.34,.38,.2,.25));return o
def P_ride(w,T,k):
    """on somebody's shoulders"""
    o=dict(rh=rad(4,0,0),rw=rad(0,0,2*math.sin(T*.9)),rc=rad(-3,0,0),ride=1.);both(o,q=V(1.05,.30,1.),d=V(-.10,-.46,.56),p=V(1.,-.1,-.2),h=V(-.25,-.30,1.),b=V(.35,.95,.2),w=.9,k=V(.42,.42,.46,.5,.3,.3));return o
def P_carry(w,T,k):
    """somebody sits on these shoulders: the hands hold the small legs"""
    o=dict(rn=rad(9,0,0),rd=rad(-7,0,0));both(o,d=V(-.10,-.13,.42),p=V(.65,-1.,.0),h=V(-.45,.72,.05),b=V(.30,.15,1.),w=.95,k=V(.75,.78,.80,.82,.55,0.),c=rad(0,0,4));return o
def P_walk(w,T,k):
    """slowly.  s: metres walked so far (or speed: metres a second)"""
    h=TALL[w][0];st=.64*h;s=k['s'] if 's' in k else T*k.get('speed',.62);f=s/st+BY[w]['ph'];o={};A=.62*st/2/(h/1.8)
    def foot(u):
        u=u%1.
        if u<.62:v=u/.62;z=A*(1-2*v);ptc=-.20*(1-ss(0,.22,v))+.72*ss(.55,1,v)**1.5;y_=0.
        else:v=(u-.62)/.38;m=-2*A*.38/.62;z=(2*v**3-3*v*v+1)*-A+(v**3-2*v*v+v)*m+(-2*v**3+3*v*v)*A+(v**3-v*v)*m;ptc=mix(.72,-.20,float(ss(0,.8,v)));y_=.060*math.sin(math.pi*v)**2
        return z,y_+.12*max(-ptc,0)*1.2,ptc
    for j,s_,p in(('L',1,0.),('R',-1,.5)):z,y_,pt=foot(f+p);o['f'+j]=V(-s_*.022,y_,z,s_*rad(4)[0],pt);o['q'+j]=V(s_*.05,0,1.);a=math.sin((f+p)*TAU+.4);o['d'+j]=V(s_*(.18+.09*(w in('child','smallest'))),-.945,.05-.17*a);o['w'+j]=.1;o['p'+j]=V(s_*.35,0,-1.);o['k'+j]=V(.25,.32,.40,.46,.25,.1)
    c=math.cos(f*TAU*2);sn=math.sin(f*TAU);o.update(hip=V(.018*math.cos((f-.31)*TAU),-.030-.012*c,0),rh=rad(3,-5*math.cos(f*TAU),2.2*math.cos((f-.31)*TAU)),rw=rad(2,3*math.cos(f*TAU),-2*math.cos((f-.31)*TAU)),rc=rad(1,5*math.cos(f*TAU),0));return o
POSES={k[2:]:v for k,v in list(globals().items()) if k.startswith('P_')};POSES['lookup']=P_up
def slerp(u,v,a):
    c=float(np.clip(u@v,-1,1));w=math.acos(c)
    if w<1e-4:return u
    if w>3.1:v=nrm(v+np.array([.05,.03,.04]));w=math.acos(float(np.clip(u@v,-1,1)))
    return (math.sin((1-a)*w)*u+math.sin(a*w)*v)/math.sin(w)
def arc(u,v,by,a):
    """from one direction to another, the long way round past the side 'by'; as fast in the middle as an even turn"""
    far=float(ss(.5,-.6,u@v));m=nrm(nrm(u+v+by*.35)*(1-far)+by*far);return nrm(slerp(slerp(u,m,a),slerp(m,v,a),a))
def lay(o,p,a):
    """lay a pose over what is there, a of it"""
    if a<=0:return
    turn_={}
    for j in 'LR':
        if 'd'+j in p and 'pk'+j not in p and 'pk'+j in o:o['pk'+j]*=1-a
        if 'd'+j in p:turn_[j]=float(ss(.7,-.6,nrm(o['d'+j])@nrm(p['d'+j])))*4*a*(1-a)
    for k,v in p.items():
        if v is None or k=='out':continue
        old=o.get(k)
        if old is None:o[k]=v*a if np.ndim(v)==0 or k in('hop','pkL','pkR') else v;continue
        if k in('dL','dR','hL','hR') and a<1:                                                  # arms and hands go round outside the body, on an arc
            s=1 if k[1]=='L' else -1;o[k]=arc(nrm(old),nrm(v),nrm(V(s*p.get('out',.62),-.05 if k[0]=='d' else .1,.80)),a)*mix(np.linalg.norm(old),np.linalg.norm(v),a);continue
        o[k]=mix(np.asarray(old,float),np.asarray(v,float),a) if np.ndim(v) else mix(old,v,a)
        if k[:1] in 'pb' and k[1:] in turn_:o[k]=o[k]+(V(0,-1.6,-.9) if k[0]=='p' else V(0,1.5,-1.0))*turn_[k[1:]]      # on the way past the side the elbow hangs and the palm looks down
# ---------------------------------------------------------------- the skeleton
class Body:
    """one person at one second"""
    def __init__(s,w,o,T,at,yaw):
        s.w=w;s.o=o;s.T=T;s.d=data()[w];s.at=np.asarray(at,float);s.yaw=yaw;c,q=math.cos(yaw),math.sin(yaw);s.Y=np.array([[c,0,-q],[0,1,0],[q,0,c]])@np.diag([-1.,1,-1]);s.sc=s.d['sc'];s.G={};s.p={};s.to={};s.trunk()
    def give(s,j,P_,a,h,b):
        """a place in the world for a hand; later ones lie over earlier ones"""
        s.to.setdefault(j,[]).append((P_,a,h,b))
    world=lambda s,p:s.Y@np.asarray(p,float)+s.at
    own=lambda s,p:s.Y.T@(np.asarray(p,float)-s.at)
    def trunk(s,root=None):
        o,J,G,p=s.o,s.d['J'],s.G,s.p;sc=s.sc;hp=J['hip']+o['hip']*sc
        if o.get('seat',0):a=o['seat'];hp=mix(hp,V(0,.092*sc,-.135*sc),a)
        hp=hp+V(0,o.get('hop',0.)*sc,0)
        if root is not None:hp=root[0]
        G['hip']=(np.eye(3) if root is None else root[1])@R_(o['rh']);p['hip']=hp
        for a,b,r in(('waist','hip','rw'),('chest','waist','rc'),('neck','chest','rn'),('head','neck','rd')):p[a]=p[b]+G[b]@(J[a]-J[b]);G[a]=G[b]@R_(o[r])
        for j in 'LR':p['clav'+j]=p['chest']+G['chest']@(J['clav'+j]-J['chest']);G['clav'+j]=G['chest']@R_(np.asarray(o['c'+j])+V(0,0,-.11 if j=='L' else .11));p['arm'+j]=p['clav'+j]+G['clav'+j]@(J['arm'+j]-J['clav'+j]);p['thi'+j]=p['hip']+G['hip']@(J['thi'+j]-J['hip'])
        p['eyes']=p['head']+G['head']@(J['eyes']-J['head'])
    def look(s,target,a):
        """turn neck, head and eyes to a place in the world; far places only as far as a neck can"""
        if a<=0:return
        for _ in range(2):
            v=s.own(target)-s.p['eyes'];v=s.G['chest'].T@v;yw=math.atan2(v[0],v[2]+1e-9);pt=math.atan2(v[1],math.hypot(v[0],v[2]));lim=lambda x,m:m*math.tanh(x/m);yw=lim(yw,1.25);pt=lim(pt,1.05);s.o['rn']=mix(s.o0['rn'],V(-pt*.30,yw*.30,0),a);s.o['rd']=mix(s.o0['rd'],V(-pt*.48,yw*.50,s.o0['rd'][2]*.5),a);s.o['gz']=mix(s.o0['gz'],V(np.clip(pt*.30,-.32,.32),np.clip(yw*.28,-.42,.42)),a);s.trunk(s.root)
    root=None
    def limb(s,a,m,e,A,B,Cc,pole,tgt,Grest_pole):
        """two bones reach for a place: law of cosines, the joint towards the pole"""
        J=s.d['J'];l1=np.linalg.norm(J[m]-J[a]);l2=np.linalg.norm(J[e]-J[m]);v=tgt-A;D=np.linalg.norm(v)+1e-9;mx=(l1+l2)*.9985;Dm=mx-(l1+l2)*.02*math.log1p(math.exp((mx-D)/((l1+l2)*.02))) if D>mx*.9 else D;Dm=max(Dm,abs(l1-l2)*1.02+.01);u=v/D;c=(l1*l1+Dm*Dm-l2*l2)/(2*l1*Dm);c=min(max(c,-1),1);pl=pole-u*(pole@u);pl=nrm(pl);k=A+u*(l1*c)+pl*(l1*math.sqrt(max(1-c*c,0)));e_=A+u*Dm
        n0=nrm(np.cross(J[m]-J[a],Grest_pole));n1=nrm(np.cross(k-A,pl) if abs(nrm(k-A)@pl)<.98 else np.cross(u,pl));F0=lambda x:fr(x,np.cross(n0,x));F1=lambda x:fr(x,np.cross(n1,x));s.G[a]=F1(k-A).T@F0(J[m]-J[a]);s.G[m]=F1(e_-k).T@F0(J[e]-J[m]);s.p[m]=k;s.p[e]=e_
    def limbs(s):
        o,J,G,p,sc=s.o,s.d['J'],s.G,s.p,s.sc
        for j,sg in(('L',1),('R',-1)):
            L=np.linalg.norm(J['elb'+j]-J['arm'+j])+np.linalg.norm(J['wri'+j]-J['elb'+j]);t=p['arm'+j]+o['d'+j]*L;hd,bk,hw=nrm(o['h'+j]),o['b'+j],o['w'+j]
            if o.get('pk'+j,0)>0 and s.w in POCKET:t=mix(t,p['hip']+G['hip']@(s.d['pocket']*[sg,1,1]-J['hip']),o['pk'+j])
            for P_,a,h2,b2 in s.to.get(j,()):t=mix(t,s.own(P_),a);hw=mix(hw,1.,a);hd=arc(hd,nrm(s.Y.T@np.asarray(h2,float)),nrm(V(sg*.5,-.3,1.)),a)      # places in the world for this hand
            s.limb('arm'+j,'elb'+j,'wri'+j,p['arm'+j],None,None,np.asarray(o['p'+j],float),t,V(0,0,-1));fd=nrm(p['wri'+j]-p['elb'+j]);f=arc(fd,hd,nrm(V(sg*.3,.2,1.)),hw);b=nrm(bk-f*(bk@f))
            for P_,a,h2,b2 in s.to.get(j,()):                                                    # the hand rolls over its front from one palm to the other, never the short way back
                b1=s.Y.T@nrm(b2);b1=nrm(b1-f*(b1@f));r=math.atan2(sg*(np.cross(b,b1)@f),b@b1);r=r+TAU if r<-.5*math.pi else r;b=R_(f*(sg*r*a))@b
            Z=np.cross(f,b)*(1 if np.linalg.det(s.d['hand'][j])>0 else -1);G['wri'+j]=np.stack([f,b,Z]).T@s.d['hand'][j]
            # legs: the ball of the foot is where it stands
            f_=o['f'+j];yw,pt=f_[3],f_[4];b0=J['toe'+j];ball=V(b0[0],b0[1],b0[2])+V(*f_[:3])*sc+V(0,o.get('hop',0.)*sc,0)
            if o.get('seat',0):ball=mix(ball,V(b0[0],0,0)+V(*f_[:3])*sc,o['seat'])
            Ry=R_(V(0,yw,0));Rf=Ry@R_(V(pt,0,0))
            if s.root is not None:Rr=s.root[1];foot=s.ridefeet[j];ank=foot[0];G['ank'+j]=foot[1];G['toe'+j]=foot[1]
            else:ank=ball+Rf@(J['ank'+j]-b0);G['ank'+j]=Rf;G['toe'+j]=Ry@R_(V(min(pt,0)+max(pt,0)*.12,0,0))
            s.limb('thi'+j,'kne'+j,'ank'+j,p['thi'+j],None,None,np.asarray(o['q'+j],float) if s.root is None else s.root[1]@np.asarray(o['q'+j],float),ank,V(0,0,1));p['toe'+j]=p['ank'+j]+G['ank'+j]@(b0-J['ank'+j])
    def matrices(s):
        o,J,G,p=s.o,s.d['J'],s.G,s.p;M_=np.zeros((ALL,3,4),np.float32);T=s.T;ph=BY[s.w]['ph'];br=.5+.5*math.sin(T*1.55+ph)
        def put(i,G_,at,r,S=None):A=G_ if S is None else G_*S;M_[i,:,:3]=A;M_[i,:,3]=at-A@r
        for b in('hip','waist','chest','neck','head'):put(B_[b],G[b],p[b],J[b],np.array([1+.010*br,1.,1+.022*br]) if b=='chest' else None)
        m=s.d['meta'];eR=lambda sg:J['eyes']+np.array(m['eye'])*[sg,1,1];gz=o['gz'];bl=np.clip(o['li']+blink(T,ph),0,1);om=np.array(m['open'])/m['eyr'];shut=math.asin(min(.98,om[1]))+math.asin(min(.98,om[2]))*.75
        for j,sg in(('L',1),('R',-1)):
            e=eR(sg);at=p['head']+G['head']@(e-J['head']);put(B_['eye'+j],G['head']@R_(V(0,gz[1]+sg*.02,0))@R_(V(-gz[0],0,0)),at,e);put(B_['lid'+j],G['head']@R_(V(-gz[0]*.62+bl*shut,0,0)),at,e)
            for b in('clav','arm','elb','thi','kne','ank','toe'):put(B_[b+j],G[b+j],p[b+j],J[b+j])
            # the upper arm turns about itself little by little on its way down: nothing at the shoulder, all of it at the elbow
            u0=nrm(G['clav'+j]@(J['elb'+j]-J['arm'+j]));u1=nrm(p['elb'+j]-p['arm'+j]);x=np.cross(u0,u1);sn=np.linalg.norm(x);sw=R_(x/max(sn,1e-9)*math.atan2(sn,u0@u1))@G['clav'+j];put(B_['art'+j],G['arm'+j],p['arm'+j],J['arm'+j]);put(B_['hat'+j],half(sw,G['arm'+j]),p['arm'+j],J['arm'+j]);put(B_['arm'+j],sw,p['arm'+j],J['arm'+j]);G['sw'+j]=sw
            for h_,a,b,c in(('hsh','clav'+j,'sw'+j,'arm'+j),('hel','arm'+j,'elb'+j,'elb'+j),('hth','hip','thi'+j,'thi'+j),('hkn','thi'+j,'kne'+j,'kne'+j)):put(B_[h_+j],half(G[a],G[b]),p[c],J[c])
            # the hand and its fingers
            i0=HAND0[j];Gw=G['wri'+j];r=J['wri'+j];put(i0,half(G['elb'+j],Gw,.35),p['wri'+j],r);put(i0+1,Gw,p['wri'+j],r);R=s.d['hand'][j];ku=o['k'+j]
            for n,f in enumerate('IMRPT'):
                Gf,q0,r0=Gw,p['wri'+j],r;c=ku[n]
                for i in range(3):
                    a,di,l=s.d['fj'][j][f+str(i)];q0=q0+Gf@(a-r0);r0=a
                    if f!='T':ax=nrm(np.cross(R[1],R[0]))*1.;an=c*(1.25,1.45,.85)[i];sp=(ku[5]-.35*c)*(.13,.02,-.09,-.20)[n]*(i==0);D=R_(ax*-an if False else nrm(np.cross(di,-R[1]))*an)@R_(nrm(np.cross(di,R[2]))*sp)
                    else:D=R_(nrm(np.cross(di,nrm(-R[1]*.55-R[2]*.85)))*c*(.55,.55,.70)[i])
                    Gf=Gf@D;put(i0+2+n*3+i,Gf,q0,a)
        return M_
    def outside(s,X,a):
        """a skirt lies on the legs, not in them"""
        p=s.p;sc=s.sc;Y=s.Y;X=X.astype(float)
        for j in 'LR':
            for A,B,ra,rb in((p['thi'+j],p['kne'+j],.106,.122),(p['kne'+j],p['ank'+j],.122,.112)):
                A=Y@A+s.at;B=Y@B+s.at;v=B-A;t=np.clip((X-A)@v/(v@v),0,1);q=X-A-t[:,None]*v;l=np.linalg.norm(q,axis=1);R=mix(ra,rb,t)*sc;e=.012*sc;n=l+e*np.log1p(np.exp(np.clip((R-l)/e,-30,30)));X+=q*((n/np.maximum(l,1e-6)-1)*a)[:,None]
        return X.astype(np.float32)
    def skin(s,wind=.3,lod=0,wdir=(1.,0,.25)):
        """the body in the world"""
        L=s.d['lod'][lod];M_=s.matrices();Y=s.Y.astype(np.float32);M2=np.einsum('ij,bjk->bik',Y,M_);M2[:,:,3]+=s.at.astype(np.float32);Vv=L['V']
        Vv=Vv.copy();down=lambda j:float(ss(-.72,-.97,((s.G['chest'].T@(s.p['elb'+j]-s.p['arm'+j]))[1])/np.linalg.norm(s.p['elb'+j]-s.p['arm'+j])))
        for a,k in(('smile',s.o['sm']),('brow',s.o['br']),('capL',down('L')),('capR',down('R'))):
            if abs(k)>.001:i,D=L['mo'][a];Vv[i,:3]+=D*float(k)
        ix,w=L['ix'],L['w'];q=M2.reshape(-1,12)[ix[:,0]]*w[:,:1]
        for k in(1,2,3):
            i=np.nonzero(w[:,k]>.003)[0]
            if len(i):q[i]+=M2.reshape(-1,12)[ix[i,k]]*w[i,k,None]
        seat=float(s.o.get('seat',0.));i,W2=L['sk']
        if seat>.001 and len(i):q[i]=mix(q[i],W2@M2[:NB].reshape(NB,12),seat).astype(np.float32)
        o=Vv.copy();x,y,z=Vv[:,0],Vv[:,1],Vv[:,2];o[:,0]=q[:,0]*x+q[:,1]*y+q[:,2]*z+q[:,3];o[:,1]=q[:,4]*x+q[:,5]*y+q[:,6]*z+q[:,7];o[:,2]=q[:,8]*x+q[:,9]*y+q[:,10]*z+q[:,11];x,y,z=Vv[:,3],Vv[:,4],Vv[:,5];a=q[:,0]*x+q[:,1]*y+q[:,2]*z;b=q[:,4]*x+q[:,5]*y+q[:,6]*z;c=q[:,8]*x+q[:,9]*y+q[:,10]*z;l=1/np.sqrt(a*a+b*b+c*c+1e-12);o[:,3]=a*l;o[:,4]=b*l;o[:,5]=c*l
        if seat>.001 and len(i):o[i,:3]=s.outside(o[i,:3],seat)
        pt=L['pit']
        if pt is not None:
            j=pt['i'];P_=even(o[:,:3],j,pt['nb']);Q=q[j];D=pt['dl'];l=np.linalg.norm(D,axis=1);d_=np.stack([(Q[:,4*k:4*k+3]*D).sum(1) for k in range(3)],1);d_*=(l/np.maximum(np.linalg.norm(d_,axis=1),1e-9))[:,None];
            fn=np.zeros((len(j),1),np.float32)
            for a,m_ in(('L',pt['left']),('R',~pt['left'])):u0=s.d['J']['elb'+a]-s.d['J']['arm'+a];u1=s.G['chest'].T@(s.p['elb'+a]-s.p['arm'+a]);f=.88*float(ss(.55,1.25,math.acos(np.clip(nrm(u0)@nrm(u1),-1,1))));d_[m_]*=1-f*pt['deep'][m_];fn[m_]=.6+.4*f/.88       # far from rest the armpit loses its own folds
            o[j,:3]+=pt['w']*(P_+d_-o[j,:3])
            if fn.any():o[j,3:6]=nrm(o[j,3:6]+pt['w']*fn*np.maximum(pt['deep'],.35)*(nrm(even(o[:,3:6],j,pt['nb'],14))-o[j,3:6]))
        if seat<.001 and s.root is None:                                                             # a hem that reaches the ground lies on it
            i=L['hem'];o[i,1]=np.maximum(o[i,1],s.at[1]+.004+.004*np.sin(L['V'][i,0]*40.))
        mv=L['mv']
        if wind>0 and len(mv):                                                                   # hair, scarf and hem in the wind
            r=L['rest'];lo=L['lo'];T=s.T;ph=BY[s.w]['ph'];gust=.62+.38*math.sin(T*.47+ph)*math.sin(T*.23+1.3);u=T*2.1-r[:,1]*7+r[:,0]*5+r[:,2]*4+ph;a=lo*wind*gust;d=nrm(np.array(wdir,float));sd=np.array([-d[2],0,d[0]]);k1=(.075+.040*np.sin(u)+.018*np.sin(u*2.3+1.7))*a;k2=(.030*np.sin(u*.8+2.1)+.014*np.sin(u*1.9))*a;o[mv,:3]+=(k1[:,None]*d+k2[:,None]*sd+np.array([0,1.,0])*((.020+.016*np.sin(u*.9+.7))*a)[:,None]).astype(np.float32)
        return o,L['I']
def blink(T,ph):
    """now and then, softly"""
    o=0.
    for per,off in((4.7,ph*1.7),(7.9,ph*2.9)):u=(T+off)%per-.5*per;o=max(o,math.exp(-(u/.075)**4))
    return o
# ================================================================ the family
def _acts(acts,w,T):
    a=acts(w,T) if callable(acts) else (acts or {}).get(w,());a=a(T) if callable(a) else a;o=[]
    for q in a or ():q=(q,1.) if isinstance(q,str) else tuple(q);o.append((q[0],float(q[1]),q[2] if len(q)>2 else {}))
    return o
def places(where,yaw,only=None):
    """where everybody stands: {who: (place, yaw)}"""
    c,s=math.cos(yaw),math.sin(yaw);wh=np.asarray(where,float);dy=dict(father=0.,mother=.05,teen=.12,child=-.05,smallest=-.10);return {q['name']:(wh+V(q['x']*c,0,q['x']*s),yaw+dy[q['name']]) for q in WHO if only is None or q['name'] in only}
REST=dict(father=[('pocket',1.,dict(side='R'))],mother=[('pocket',1.,dict(side='L'))],teen=[('pocket',1.,{})],child=[],smallest=[])
def bodies_at(T,where=(0,0,0),yaw=0.,acts=None,only=None,at=None,habits=True):
    """-> {who: Body}: skeletons, before their skins are put on.  at={who:(place,yaw)} sets somebody down by hand"""
    where=where(T) if callable(where) else where;yaw=yaw(T) if callable(yaw) else yaw;pl=places(where,yaw,only)
    for k,v in (at or {}).items():
        if only is None or k in only:v=v(T) if callable(v) else v;pl[k]=(np.asarray(v[0],float),v[1])
    A={w:_acts(acts,w,T) for w in pl};Bd={};holds=[];looks={};hand=[]
    if habits and {'child','smallest'}<=set(pl):
        free=1-max([a for w in('child','smallest') for n,a,k in A[w] if n in('kneel','lantern','crouch','sit','ride','free','carry')]+[0]);free=float(np.clip(free,0,1));near=np.linalg.norm(pl['child'][0]-pl['smallest'][0]);free*=float(ss(.95,.75,near))
        if free>0 and not any(n=='hold' for w in('child','smallest') for n,_,_ in A[w]):up=max([a for w in('child','smallest') for n,a,k in A[w] if n in('cheer','bend')]+[0]);holds.append(('smallest','child',free*(1-float(ss(0,.5,up)))))
    if habits and {'father','child'}<=set(pl):
        a=1-max([a for n,a,k in A['father'] if n in('carry','sit','kneel','lantern','crouch','bend','walk','free')]+[a for n,a,k in A['child'] if n in('sit','kneel','lantern','crouch','ride','walk','bend')]+[0]);a*=1-float(ss(.0,.6,max([a_ for n,a_,k in A['father'] if n=='cheer' and 'L' in k.get('side','LR')]+[a_ for n,a_,k in A['child'] if n=='cheer']+[0])));a*=float(ss(.95,.80,np.linalg.norm(pl['child'][0]-pl['father'][0])))
        if a>0:hand.append(('father','child',a))
    for w,(p,yw) in pl.items():
        o=rest(w,T)
        if habits:
            for n,a,k in REST[w]:
                b=1-max([a_ for n_,a_,k_ in A[w] if n_ in('walk','sit','ride','carry','kneel','crouch','bend','lantern','free')]+[0]);lay(o,POSES[n](w,T,k),max(b,0))
        for n,a,k in A[w]:
            if n=='look':looks[w]=(k if not isinstance(k,dict) else k['at'],a)
            elif n=='turn':yw=yw+a
            elif n=='hold':holds.append((w,k if isinstance(k,str) else k['with'],a))
            elif n=='free' or a<=0:continue
            elif n=='carry':lay(o,POSES[n](w,T,k),a)
            else:lay(o,POSES[n](w,T,k),a)
        Bd[w]=Body(w,o,T,p,yw)
    for w,(tg,a) in looks.items():tg=tg(T) if callable(tg) else tg;b=Bd[w];b.o0=dict(b.o);b.look(np.asarray(tg,float),a)
    # somebody sits on somebody's shoulders
    for w in list(pl):
        for n,a,k in A[w]:
            if n=='ride' and a>0:
                c=Bd[k.get('on','father')];b=Bd[w];J=c.d['J'];nk=c.p['neck']+c.G['chest']@(V(0,.062,-.112)*c.sc);G=c.G['chest'];b.at=c.at;b.yaw=c.yaw;b.Y=c.Y;b.root=(nk+V(0,.075*b.sc,0),half(np.eye(3),G,.6));b.ridefeet={};b.trunk(b.root)
                for j,sg in(('L',1),('R',-1)):an=c.p['chest']+G@(V(sg*.142,-.010,.190)*c.sc);b.ridefeet[j]=(an,b.root[1]@R_(V(.45,0,0))@R_(V(0,sg*.10,0)))
                if w in looks:b.o0=dict(b.o);tg=looks[w][0];b.look(np.asarray(tg(T) if callable(tg) else tg,float),looks[w][1])
                for j,sg in(('L',1),('R',-1)):c.give(j,c.world(b.ridefeet[j][0]+G@(V(sg*.030,.055,.050)*c.sc)),a,c.Y@(G@V(-sg*.55,.35,-.35)),c.Y@(G@V(sg*.45,.1,.9)))
                for j,sg in(('L',1),('R',-1)):e=c.p['eyes']+c.G['head']@(V(sg*.082,.098,.010)*c.sc);b.give(j,c.world(e),a,c.Y@(c.G['head']@V(-sg*.30,.10,1.)),c.Y@(c.G['head']@V(sg*.95,.35,.0)))
    for w in Bd:
        for n,a,k in A[w]:
            if n=='lantern' and a>0:
                b=Bd[w];rim,_=rim_of(b,k.get('size',.5));q=.250*k.get('size',.5)
                for j,sg in(('L',1),('R',-1)):hs=b.d['hs'];pt=rim+V(sg*q,0,-.02);hd=nrm(V(-sg*.10,.10,1.));bk=nrm(V(sg*.86,-.48,-.05));b.give(j,b.world(pt-hd*.080*hs+bk*.020*hs),a,b.Y@hd,b.Y@bk);b.o['k'+j]=mix(b.o['k'+j],V(.34,.38,.42,.46,.35,.05),a)
    for a_,b_,k in holds:
        if a_ in Bd and b_ in Bd and k>0:clasp(Bd[a_],Bd[b_],k)
    for a_,b_,k in hand:
        A_,Bb=Bd[a_],Bd[b_];sg=1. if A_.own(Bb.world(Bb.p['armL']))[0]>0 else -1.;j='L' if sg>0 else 'R';u,v=Bb.world(Bb.p['armL']),Bb.world(Bb.p['armR']);n=nrm(A_.at-Bb.at);t=mix((u+v)/2,u if (u-v)@n>0 else v,.62)+V(0,.082*Bb.sc,0)-Bb.Y@V(0,0,.050*Bb.sc);A_.give(j,t-A_.Y@V(0,0,.030),k,-n*.80+V(0,-.36,0)+A_.Y@V(0,0,.42),V(0,1.,0)+n*.35);A_.o['k'+j]=mix(A_.o['k'+j],V(.30,.32,.34,.38,.2,.3),k);A_.o['p'+j]=mix(np.asarray(A_.o['p'+j],float),V(sg*.5,-1.,-.35),k)
    for b in Bd.values():b.limbs()
    return Bd
def clasp(a,b,k):
    """two hands meet: palm to palm, between the two"""
    d=b.at-a.at;d[1]=0;n=nrm(d);out=[]
    for q,m in((a,n),(b,-n)):out.append('L' if q.own(q.at+m)[0]>0 else 'R')
    A,Bb=a.world(a.p['arm'+out[0]]),b.world(b.p['arm'+out[1]]);la,lb=[.302*q.d['h'] for q in(a,b)];g=np.linalg.norm((Bb-A)*[1,0,1]);t=la/(la+lb);P_=mix(A,Bb,t);r=lambda S,l:math.sqrt(max((l*.93)**2-((P_-S)*[1,0,1])@((P_-S)*[1,0,1]),.01));P_[1]=max(A[1]-r(A,la),Bb[1]-r(Bb,lb))-.045;ahead=nrm(a.Y@V(0,0,1.)+b.Y@V(0,0,1.));P_=P_+ahead*.045+V(0,.010*math.sin(a.T*.9),0)+ahead*.012*math.sin(a.T*.7)
    for q,m,j,ld in((a,n,out[0],0.),(b,-n,out[1],1.)):
        hs=q.d['hs'];hd=nrm(m*.42+V(0,-.86,0)+ahead*(.30));bk=nrm(-m*.92+V(0,-.42,0)*1.+ahead*(.16 if ld else -.10));palm=hd*.066*hs-bk*.019*hs;q.give(j,P_-palm+ahead*(.010 if ld else -.012),k,hd,bk);q.o['k'+j]=mix(q.o['k'+j],V(.52,.56,.60,.64,.75 if ld else .6,0.),k)
        q.o['p'+j]=mix(np.asarray(q.o['p'+j],float),V((1 if j=='L' else -1)*.35,-.5,-1.),k)
def rim_of(b,size=.5):
    """the rim of the lantern that somebody kneeling holds, in that person's own space"""
    sc=b.d['h'];return V(0,.345*sc+.006*math.sin(b.T*1.1),.425*sc),size
def lantern(T,where=(0,0,0),yaw=0.,who='smallest',size=.5,acts=None,only=None,at=None):
    """-> (middle of the rim, yaw) of the lantern in the hands of who.  give it to kit.lanterns(pos,yaw,size,fire,T,k): the flame stands in the middle of the rim, .10 size above it"""
    pl=places(where(T) if callable(where) else where,yaw(T) if callable(yaw) else yaw,None);p=(at or {}).get(who) or pl[who];p=p(T) if callable(p) else p;b=Body(who,rest(who,T),T,p[0],p[1]);r,_=rim_of(b,size);return b.world(r),p[1]
def family(T,where=(0,0,0),yaw=0.,acts=None,wind=.3,only=None,at=None,key=None,lod=0,ss_=None,habits=True,wdir=(1.,0,.25),**kw):
    """the bodies of a moment.
       acts   {who: [(pose, amount) or (pose, amount, more), ...]}, or acts(who,T) -> such a list.  poses are laid over each other in their order, amounts may slide from 0 to 1
              up point cheer pocket walk kneel lantern crouch bend sit ride carry smile;  ('look',a,(x,y,z)) a place in the world;  ('hold',a,'child') take a hand;  ('turn',radians)
       key    (dx,dy,dz,r,g,b) a far light.   lod 0 fine, 1 far away (an eighth of the triangles; good below 180 dots).   more: bl amb glow fade mirror of bodies.body"""
    import bodies as b
    out=[];Mt=mats()
    for w,q in bodies_at(T,where,yaw,acts,only,at,habits).items():
        X,I=q.skin(wind,lod,wdir);k=dict(kw)
        if key is not None:k['key']=key
        out.append(b.body(X,I,Mt,ss=ss_ or (3 if lod else 2),**k))
    return out
def eased(up,w):
    """the same up(q), but a swell: it starts w seconds earlier and is there at the same second.  the film's own up() throws the arms up in .18 s: good for small soft figures, a jerk for people.
       up is a function that remembers its second under the name T or r (seconds since midnight): it is asked again for the seconds just ahead"""
    import types
    try:
        code=up.__code__;c=up.__closure__ or ();on=[n in('T','r') and isinstance(x.cell_contents,(int,float,np.floating)) for n,x in zip(code.co_freevars,c)]
        if w<=0 or not any(on):return up
        at=lambda dt:types.FunctionType(code,up.__globals__,None,up.__defaults__,tuple(types.CellType(x.cell_contents+dt) if y else x for x,y in zip(c,on)))
    except(AttributeError,ValueError):return up
    n=13;F=[at(w*(i+.5)/n) for i in range(n)];k=np.sin(math.pi*(np.arange(n)+.5)/n)**2;k/=k.sum();return lambda q:sum(a*float(f(q)) for a,f in zip(k,F))
def people(T,where,lc=(.05,.04,.06),up=lambda q:0.,yaw=0.,wind=.3,lod=1,look=None,ease=.8,**kw):
    """drop-in for kit.people: the same places, the same up(q) (0 arms down .. 1 in the air, q has 'late'), lc the colour of the light in front of them.  returns bodies: q['bodies']=people(T,where,lc,up)
       ease: seconds by which the arms start earlier, to arrive on the hit without a jerk (0: exactly up(q))"""
    up=eased(up,ease)
    def acts(w,t):
        q=BY[w];u=float(np.clip(up(q),0,1));side={0:'LR',1:'R',2:'L'}[q['one']];a=[('up',.75+.25*u)]
        if look is not None:a.append(('look',1.,look))
        if u>0:a.append(('cheer',u,dict(side=side,narrow=1. if w in('father','mother','teen') else 0.,hop=u if q['jump']>.45 else 0.)))
        return a
    lc=np.asarray(lc,float);d=V(.94*math.sin(yaw),.34,-.94*math.cos(yaw));return family(T,where,yaw,acts,wind,key=(*d,*(lc*1.05)),lod=lod,**kw)
def changeover(film,g,**kw):
    """the finished film with this family in place of the old figures, its choreography untouched:  after all acts are there (last line before film.main()), changeover(film,globals())
       it asks every act's own hook where kit.people stood, in what light and with what up(q), and gives the act bodies instead"""
    def wrap(f):
        def h(T):
            got=[];q=f(T)
            if q.get('after') and q.get('afterU'):
                old=g['people'];g['people']=lambda B,c,T_,where,lc,up,under=False,yaw=0.:got.append((T_,where,lc,up,yaw))
                try:q['after'](None,None)
                finally:g['people']=old
            if got:q.pop('after');q.pop('afterU');q['bodies']=list(q.get('bodies') or [])+[b for a in got for b in people(*a,**kw)]
            return q
        h.__name__=f.__name__;return h
    film.acts=[(a,b,wrap(f),w) for a,b,f,w in film.acts]
