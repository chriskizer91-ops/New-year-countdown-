"""THE FAMILY: father, mother, teen, child and the smallest one, in winter clothes, with faces, hands and a skeleton.   see NOTES.md
       import model as fam
       bodies=fam.family(T,(x,0,z),yaw,acts={'smallest':[('lantern',1.)]},wind=.3)          a moment holds bodies=[...]
       bodies=fam.people(T,where,lc,up,yaw)                                                 what kit.people(B,c,T,where,lc,up,under,yaw) drew, as bodies
   everything is a smooth function of the second T.  yaw 0: they look away from the viewer, along -z, like the old figures"""
import sys,os,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:sys.path.insert(0,HERE)
import pack as _pack,famcloth as cloth                                                         # at once: later on others may have taken the folder off the path, or have a pack.py of their own
if os.path.exists(HERE+'/faces.py'):import faces as _faces
FINGERS=[f+str(i) for f in 'IMRPT' for i in range(3)]
AT=(0.,.16,.32,.48,.64,.76,.88,1.,1.12,1.24,1.36,1.55,1.75,2.);LT=(0.,.15,.30,.45,.60,.72,.82,.91,1.,1.09,1.18,1.28,1.42,1.60,1.80,2.)          # small bones in a row along arm and leg: 0 shoulder or hip, 1 elbow or knee, 2 wrist or ankle
BONES=['hip','waist','chest','neck','head','eyeL','eyeR','lidL','lidR']+[a+s for a in('clav','hsh','hth','ank','toe') for s in 'LR']+[f'a{i}{s}' for s in 'LR' for i in range(len(AT))]+[f'l{i}{s}' for s in 'LR' for i in range(len(LT))]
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
# wool: the mitten, its ribbed cuff.  each picks up a colour of hat or scarf
MITTEN=dict(father=((.090,.092,.110),(.055,.057,.070)),mother=((.56,.49,.39),(.40,.045,.040)),teen=((.50,.31,.035),(.30,.27,.22)),child=((.52,.105,.045),(.030,.17,.19)),smallest=((.42,.035,.036),(.60,.53,.45)))
_D={};SINK=.013                 # how deep soles, knees and hems stand in the water, metres of a man of 1.80
LIP=dict(father=(.0050,.10),mother=(.0045,.08),teen=(.0035,.08))      # mouth: metres down, part wider
def load(f):
    """family.npz.  heads that are put on afterwards (faces.py, heads.npz) take corners away and add their own: so every corner carries the number of its piece with it, in a seventh column of ix"""
    O,M=_pack.load(f)
    for w in NAMES:d=O[w];d['ix']=np.c_[d['ix'],d['tint'].astype(d['ix'].dtype)];d['w']=np.c_[d['w'],np.zeros(len(d['w']),d['w'].dtype)]
    fa=globals().get('_faces')
    if fa:
        sys.modules['faces']=fa
        if not hasattr(fa,'_own'):
            fa._own=fa.load
            def wide(*a):                                                                      # they know four bones a corner, bodies six
                was=sys.modules.get('pack');sys.modules['pack']=_pack
                try:H,HM=fa._own(*a)
                finally:sys.modules.pop('pack');sys.modules.update({} if was is None else dict(pack=was))
                for h in H.values():
                    for k in('ix','w'):h[k]=np.concatenate([h[k],np.zeros((len(h[k]),7-h[k].shape[1]),h[k].dtype)],1)
                return H,HM
            fa.load=wide
    return O,M
def data():
    """opened once"""
    if _D:return _D
    O,M=load(os.path.join(HERE,'family.npz'));import faces;faces.put(O,M);H,HM=O['mitten'],M['mitten'];F=O['boot'];fj=HM['joints']
    for w in NAMES:d=O[w];d['tint']=d['ix'][:,6];d['ix']=d['ix'][:,:6];d['w']=d['w'][:,:6]
    for w in NAMES:
        d=O[w];m=M[w];J={k:np.array(v) for k,v in m['J'].items()};h,y=TALL[w];P_=[];hs=h/1.80*(1.+.04*y);bs=h/1.80*(1.03+.09*y);ms=hs*(1.04+.10*y);d.update(J=J,h=h,sc=h/1.8,hs=ms,meta=m,k=m['k'])
        X=d['X'];q=X-J['eyes']
        if w in POCKET:i=(d['m']==4)&(X[:,2]>.02);u=np.hypot(np.abs(X[:,0])-POCKET[w][0],X[:,1]-POCKET[w][1]);i=np.nonzero(i)[0][np.argsort(u[i])[:14]];d['pocket']=V(*POCKET[w],X[i,2].mean()-.014)
        i=(d['m']==6)&(X[:,1]<.17*h);d['ao']=np.where(i,np.maximum(d['ao'],.78),d['ao'])
        V_=[_v(d['X'],d['N'],d['col'],d['m'],d['ao'],d['s'],d['t'])];ix=[d['ix']];wt=[d['w']];I=[d['I']];fa=[d['far']];lo=[d['loose']];n=len(X);d['hand']={};d['fj']={}
        for s,sg in(('L',1),('R',-1)):
            dd=nrm(J['wri'+s]-J['elb'+s]);up=V(sg*.95,.35,.10);back=nrm(up-dd*(up@dd));Z=np.cross(dd,back);Z=Z if Z[2]>0 else -Z;R=np.stack([dd,back,Z]);hx=H['X'].copy();hx[:,1:]*=(1+(.92/(1.04+.10*y)-1)*ss(-.004,-.035,hx[:,0]))[:,None];X2=hx*ms@R+J['wri'+s];flip=np.linalg.det(R)<0;V_.append(_v(X2,H['N']@R,H['col']*np.where(H['tint'][:,None]>.5,np.array(MITTEN[w][1]),np.array(MITTEN[w][0])),H['m'],H['ao'],H['s']*ms,H['t']*ms));ix.append(H['ix']+HAND0[s]);wt.append(H['w']);f=lambda I_:I_[:,::-1] if flip else I_;I.append(f(H['I'])+n);fa.append(f(H['far'])+n);lo.append(np.zeros(len(X2)));n+=len(X2);d['hand'][s]=R;d['fj'][s]={a:(np.array(v[0])*ms@R+J['wri'+s],nrm(np.array(v[1])@R),v[2]*ms) for a,v in fj.items()}
            a=.14*sg;c,q_=math.cos(a),math.sin(a);R=np.array([[c,0,q_],[0,1,0],[-q_,0,c]]);X3=F['X']*[sg,1,1]*bs;X3[:,[0,2]]*=(1-.26*ss(.022,.055,X3[:,1]/bs))[:,None];at=np.array([J['ank'+s][0],.090*bs,J['ank'+s][2]]);V_.append(_v(X3@R.T+at,(F['N']*[sg,1,1])@R.T,F['col']*np.where(F['tint'][:,None]>.5,np.array(BOOT[w]),1),F['m'],F['ao'],F['s']*bs,F['t']*bs));ix.append(np.array([B_['ank'+s],B_['toe'+s],B_['l14'+s]]+[B_['ank'+s]]*3)[F['ix']]);wt.append(F['w']);f=lambda I_:I_[:,::-1] if sg<0 else I_;I.append(f(F['I'])+n);fa.append(f(F['far'])+n);lo.append(np.zeros(len(X3)));n+=len(X3)
        W=np.concatenate(V_).astype(np.float32);ix=np.concatenate(ix);wt=np.concatenate(wt).astype(np.float32);lo=np.concatenate(lo).astype(np.float32);I=np.concatenate(I).astype(np.uint32);fa=np.concatenate(fa).astype(np.uint32);d['lod']=[]
        for T_ in(I,fa):
            for a in('capL','capR'):d.setdefault(a,(np.zeros(0,int),np.zeros((0,3),np.float32)))  # places for more small shapes
            u=np.unique(T_);new=np.zeros(n,np.uint32);new[u]=np.arange(len(u));L=lo[u];mv=np.nonzero(L>.004)[0];inv=np.full(n,-1);inv[u]=np.arange(len(u));mo_={}
            for a in('capL','capR'):i,D=d[a];k_=inv[i]>=0;mo_[a]=(inv[i][k_],D[k_])
            for a,(i,D,Dn) in d['mood'].items():k_=inv[i]>=0;mo_[a]=(inv[i][k_],D[k_],Dn[k_])
            tg=np.concatenate([d['tint'].astype(int),np.full(n-len(d['X']),-1)])[u];d['lod'].append(dict(V=W[u],ix=ix[u],w=wt[u],I=new[T_],mv=mv,lo=L[mv],mo=mo_,rest=W[u,:3][mv],tag=tg))
        # the coat hangs on a net of its own (famcloth.py)
        C=O['cage_'+w];Xc=C['X'].astype(float);sc=d['sc'];hi=J['hip'][1];short=w in('child','smallest');arm=C['ao'];low=ss(hi+(.03 if short else .09)*sc,hi-(.06 if short else .05)*sc,Xc[:,1])*(1-arm);pit=np.min([np.linalg.norm((Xc-J['arm'+s]-V(sg*.020,-.120,0)*sc)*[1.,.8,.8],axis=1) for s,sg in(('L',1),('R',-1))],0);free=np.maximum(np.maximum(.10,(.62 if short else 1.)*low),.38*ss(.200*sc,.080*sc,pit))
        NT=d['net']=cloth.Net(C['X'],C['N'],C['I'].astype(int),free,low*(.25 if short else 1.));d['netix'],d['netw']=C['ix'],C['w']
        for L in d['lod']:
            if L is d['lod'][0]:                                                                # how thick the trousers are, all the way down
                i=np.nonzero(L['tag']==8)[0];X=L['V'][i,:3].astype(float);y=X[:,1];s='L';H_,K_,A_=J['thiL'],J['kneL'],J['ankL'];t=np.where(y>K_[1],(H_[1]-y)/(H_[1]-K_[1]),1+(K_[1]-y)/(K_[1]-A_[1]));tc=np.clip(t,0,2);cx=np.interp(tc,[0,1,2],[H_[0],K_[0],A_[0]]);cz=np.interp(tc,[0,1,2],[H_[2],K_[2],A_[2]]);q=np.hypot(np.abs(X[:,0])-cx,X[:,2]-cz);at=np.linspace(.1,1.9,10);d['legr']=(at,np.array([np.percentile(q[(np.abs(t-a)<.14)&(np.abs(X[:,0])>cx*.8)],88) if ((np.abs(t-a)<.14)&(np.abs(X[:,0])>cx*.8)).sum()>9 else .1*sc for a in at]))
            L['low']=np.nonzero(np.isin(L['tag'],(6,7,8)))[0];i=np.nonzero(L['tag']==8)[0];X=L['V'][i,:3].astype(float);L['leg']={}
            for s,sg in(('L',1),('R',-1)):K_,A_=J['kne'+s],J['ank'+s];q=X[:,0]*sg>0;k_=i[q];y=X[q,1];H_=J['thi'+s];t=np.where(y>K_[1],(H_[1]-y)/(H_[1]-K_[1]),1+(K_[1]-y)/(K_[1]-A_[1]));m=t>.35;t=t[m];L['leg'][s]=(k_[m],t,np.where(t<1,mix(H_[2],K_[2],np.clip(t,0,1)),mix(K_[2],A_[2],t-1)))
            i=np.nonzero(L['tag']==8)[0];X=L['V'][i,:3].astype(float);q=d.setdefault('crotch',X[(np.abs(X[:,0])<.012*h)&(X[:,1]>J['kneL'][1]+.08*h),1].min() if L is d['lod'][0] else None);u=(.8*ss(.05*h,.008*h,np.abs(X[:,0]))*ss(q-.030*h,q+.030*h,X[:,1])).astype(np.float32);m=u>.01;i,u=i[m],u[m]          # between the legs the cloth belongs to the hip: when the legs open like scissors, front and back do not go through each other
            k=u*ss(q+.10*h,q+.02*h,L['V'][i,1]);L['V'][i,10]*=1-.42*k;L['V'][i,6:9]*=(1-.55*k)[:,None]                                              # and it is dark there
            c=np.argmin(L['w'][i],1);L['w'][i]*=(1-u)[:,None];L['ix'][i,c]=B_['hip'];L['w'][i,c]=u;L['w'][i]/=L['w'][i].sum(1,keepdims=True)
            i=np.nonzero(L['tag']==7)[0];a,b=NT.bind(L['V'][i,:3],L['V'][i,3:6]);inv=np.full(len(L['V']),-1);inv[i]=np.arange(len(i));T_=inv[L['I'].astype(int)];T_=T_[(T_>=0).all(1)];a,b=cloth.spread(a,b,len(i),len(Xc),T_,5,6);k=max(L['ix'].shape[1],a.shape[1]);p=lambda q,dt:np.concatenate([q,np.zeros((len(q),k-q.shape[1]),q.dtype)],1).astype(dt);L['ix']=p(L['ix'],np.int64);L['w']=p(L['w'],np.float32);L['ix'][i]=p(a,np.int64)+ALL;L['w'][i]=p(b,np.float32)
        _D[w]=d
    return _D
def _v(X,N,c,m,ao,s,t):
    m=np.broadcast_to(m,len(X));a=np.abs(N).argmax(1);g=~np.isin(m,(2,3,26,27,29));s=np.where(g,np.where(a==0,X[:,2],X[:,0]),s);t=np.where(g,np.where(a==1,X[:,2],X[:,1]),t)      # the grain, seen from the side a spot looks to
    o=np.zeros((len(X),14),np.float32);o[:,:3]=X;o[:,3:6]=N;o[:,6:9]=c;o[:,9]=m;o[:,10]=ao;o[:,11]=s;o[:,12]=t;return o
def mats():
    """skin eye hair knit wool quilt denim leather cord rubber"""
    import bodies as b,faces
    return faces.mats([b.mat(.70,.34,.24,.42,.10,0,grain='pores',per=900,deep=.00006),b.mat(.08,1.,0,.3,0,1.),b.mat(.60,.34,.14,.25,.16,grain='hair',per=520,deep=.0002,silk=.45),b.mat(.92,.4,1.,.2,.08,grain='knit',per=150,deep=.0010),b.mat(.92,.4,.55,.15,.05,grain='pores',per=520,deep=.00022),b.mat(.58,.55,.28,.40,.06,grain='pores',per=1100,deep=.00004),b.mat(.9,.4,.35,grain='pores',per=900,deep=.00012),b.mat(.50,.8,.1,grain='pores',per=420,deep=.00018),b.mat(.9,.4,.5),b.mat(.75,.3)])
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
    q=BY[w];ph=q['ph'];y=TALL[w][1];sd=1 if math.sin(ph*5)>0 else -1;s1=.5+.5*math.sin(T*.31+ph*2);k=.75+.25*s1;sw=.006*math.sin(T*.83+ph)+.004*math.sin(T*1.37+ph*2);o=dict(hip=V(sd*.040*k+sw,-.0040,.0),rh=rad(-1,-3*sd,3.6*k*sd),rw=rad(1.,3*sd,-4.4*k*sd),rc=rad(2.,2.*math.sin(T*.41+ph),-2.2*k*sd),rn=rad(4+1.0*math.sin(T*.53+ph),2.*math.sin(T*.37+ph*1.7),1.*sd),rd=rad(-5+1.2*math.sin(T*.47+ph),4*math.sin(T*.29+ph*2.),1.5*sd),gz=rad(4.,2*math.sin(T*.6+ph)),sm=.55,br=.0,li=0.,cL=V(0,0,0),cR=V(0,0,0))
    puff=.10*(w in('child','smallest'));both(o,d=V(.17+puff,-.955,.05),p=V(.45,0,-1),h=V(0,-1,.1),b=V(.95,0,.30),w=.15,k=V(.22,.30,.38,.46,.25,.15),f=V(.006,0,0,0,0),q=V(.05,0,1.))
    fr_='R' if sd>0 else 'L';o['f'+fr_]=(o['f'+fr_]+(V(.030,0,.070,math.radians(16),math.radians(2)) if fr_=='L' else V(-.030,0,.070,-math.radians(16),math.radians(2))));return o
def P_up(w,T,k):
    """looks up: into the sky"""
    ph=BY[w]['ph'];a=k.get('deg',1.);return dict(rc=rad(-5*a,2.*math.sin(T*.41+ph),0),rn=rad((-8+.8*math.sin(T*.53+ph))*a,3.*math.sin(T*.33+ph),0),rd=rad((-19+1.6*math.sin(T*.47+ph))*a,6*math.sin(T*.27+ph*2.),3*math.sin(ph*3)),gz=rad(9.*a,0),sm=.65,br=.6)
def P_smile(w,T,k):return dict(sm=1.)
def P_wonder(w,T,k):
    """lips a little open, brows up"""
    return dict(wo=1.)
def P_tender(w,T,k):
    """soft lids, the inner ends of the brows a little up"""
    return dict(te=1.,sm=.6)
def P_shut(w,T,k):return dict(li=1.)
def P_eyes(w,T,k):
    """only the eyes: to=(to their left, up), -1..1"""
    x,y=k.get('to',(0,0));return dict(gz=V(.19*y if y>0 else .36*y,.40*x))
def P_point(w,T,k):
    """one arm out, ahead and up, the finger out"""
    ph=BY[w]['ph'];s=1 if k.get('side','R')=='L' else -1;j='L' if s>0 else 'R';up=k.get('up',.50);d=nrm(V(s*k.get('out',.20),up+.02*math.sin(T*1.1+ph),.86))*.965;m=lambda v:np.asarray(v,float)*[s,1,1];return {'d'+j:d,'p'+j:m(V(.55,-1,-.1)),'h'+j:d*[1,1.05,1]+V(0,.04,0),'b'+j:m(V(.45,.85,-.35)),'w'+j:.9,'k'+j:V(.02,.80,.95,1.05,.55,0.),'c'+j:rad(0,-s*10,s*12),'rc':rad(-3,-s*7,0),'rw':rad(-2,-s*4,0)}
def P_pocket(w,T,k):
    """hands in the pockets"""
    o={}
    for j,s in(('L',1),('R',-1)):
        if j in k.get('side','LR'):o.update({'pk'+j:1.,'d'+j:V(s*.02,-.88,.18),'p'+j:V(s*.62,.0,-1.),'h'+j:V(-s*.24,-.93,-.38),'b'+j:V(s*.50,-.20,.84),'w'+j:1.,'k'+j:V(.18,.18,.2,.22,.1,-.3),'c'+j:rad(0,0,s*4)})
    return o
def P_reach(w,T,k):
    """a hand out to the side, low: to be taken (see 'hold')"""
    j=k['side'];s=1 if j=='L' else -1;return {'d'+j:V(s*.50,-.80,.10),'p'+j:V(s*.35,-.3,-1),'h'+j:V(s*.35,-.9,.15),'b'+j:V(-s*.1,.1,.9),'w'+j:.9,'k'+j:V(.62,.66,.70,.74,.5,0.)}
def P_sit(w,T,k):
    """on the edge of something: where = the edge, its height in where[1]"""
    ph=BY[w]['ph'];y=TALL[w][1];sw=lambda s:.035*math.sin(T*1.15*BY[w]['sp']+ph+s*.9);o=dict(hip=None,sit=1.,rh=rad(-9,0,0),rw=rad(7,0,0),rc=rad(4,0,0),rn=rad(2,0,0),rd=rad(-4,0,0));o['seat']=1.
    for j,s in(('L',1),('R',-1)):o['f'+j]=V(s*.02,-.340+.04*y,.440-.07*y+sw(s),s*rad(5)[0],rad(16)[0]);o['q'+j]=V(s*.10,.5,1.)
    both(o,d=V(.20,-.875,-.16) if y<.5 else V(.27,-.83,-.12),p=V(.6,0,-1.),h=V(.18,-.45,1.),b=V(.15,1.,.35),w=.95,k=V(.30,.30,.34,.38,.2,.25));return o
def P_ride(w,T,k):
    """on somebody's shoulders"""
    o=dict(rh=rad(4,0,0),rw=rad(0,0,2*math.sin(T*.9)),rc=rad(-3,0,0),ride=1.);both(o,q=V(.42,.62,1.),d=V(-.10,-.46,.56),p=V(1.,-.1,-.2),h=V(-.25,-.30,1.),b=V(.35,.95,.2),w=.9,k=V(.42,.42,.46,.5,.3,.3));return o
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
POSES={k[2:]:v for k,v in list(globals().items()) if k.startswith('P_')};POSES['lookup']=P_up;GEST={}
def slerp(u,v,a):
    c=float(np.clip(u@v,-1,1));w=math.acos(c)
    if w<1e-4:return u
    if w>3.1:v=nrm(v+np.array([.05,.03,.04]));w=math.acos(float(np.clip(u@v,-1,1)))
    return (math.sin((1-a)*w)*u+math.sin(a*w)*v)/math.sin(w)
def arc(u,v,by,a):
    """from one direction to another, the long way round past the side 'by'; as fast in the middle as an even turn"""
    far=float(ss(.5,-.6,u@v));m=nrm(nrm(u+v+by*.35)*(1-far)+by*far);return nrm(slerp(slerp(u,m,a),slerp(m,v,a),a))
def turn(u,v):
    """the shortest turn that takes one direction to another"""
    x=np.cross(u,v);n=np.linalg.norm(x);return R_(x/max(n,1e-9)*math.atan2(n,u@v))
def lay(o,p,a):
    """lay a pose over what is there, a of it"""
    if a<=0:return
    low=o.get('low',0.) if 'stand' in p else 0.;pw=p.get('pow',{});a0=a;D={j:(np.asarray(p['f'+j],float)-o['f'+j])[:3] for j in 'LR' if 'f'+j in p and 'f'+j in o and a<1}
    turn_={}
    for j in 'LR':
        if 'd'+j in p and 'pk'+j not in p and 'pk'+j in o:o['pk'+j]*=1-a
        if 'd'+j in p:turn_[j]=float(ss(.7,-.6,nrm(o['d'+j])@nrm(p['d'+j])))*4*a*(1-a)
    for k,v in p.items():
        if v is None or k in('out','pow','stand'):continue
        a=a0**pw[k[1:]] if k[1:] in pw and len(k)==2 else a0
        if k[0]=='+':o[k[1:]]=np.asarray(o.get(k[1:],0.),float)+np.asarray(v,float)*a;continue                       # only adds
        if low>0 and k in('hip','fL','fR','qL','qR','hop'):a=a*(1-low)                          # who kneels stays down, whatever the upper body does
        old=o.get(k)
        if old is None:o[k]=v*a if np.ndim(v)==0 else v;continue
        if k in('dL','dR','hL','hR') and a<1:                                                  # arms and hands go round outside the body, on an arc
            s=1 if k[1]=='L' else -1;o[k]=arc(nrm(old),nrm(v),nrm(V(s*p.get('out',.62),-.05 if k[0]=='d' else .1,.80)),a)*mix(np.linalg.norm(old),np.linalg.norm(v),a);continue
        o[k]=mix(np.asarray(old,float),np.asarray(v,float),a) if np.ndim(v) else mix(old,v,a)
        if k[:1] in 'pb' and k[1:] in turn_:o[k]=o[k]+(V(0,-1.6,-.9) if k[0]=='p' else V(0,1.5,-1.0))*turn_[k[1:]]      # on the way past the side the elbow hangs and the palm looks down
    for j,v in D.items():                                                                      # a foot that goes elsewhere is lifted on its way
        l=np.linalg.norm(v[[0,2]]);b=a0*(1-low)
        if l>.02:o['f'+j]=o['f'+j]+V(0,min(.30*l,.075)*4*b*(1-b),0,0,0)
# ---------------------------------------------------------------- the skeleton
class Body:
    """one person at one second"""
    def __init__(s,w,o,T,at,yaw):
        s.w=w;s.o=o;s.T=T;s.d=data()[w];s.at=np.asarray(at,float);s.yaw=yaw;c,q=math.cos(yaw),math.sin(yaw);s.Y=np.array([[c,0,-q],[0,1,0],[q,0,c]])@np.diag([-1.,1,-1]);s.sc=s.d['sc'];s.G={};s.p={};s.to={};s.trunk()
    def lower(s,d):
        """stands a finger's width in the water, not on it"""
        s.sink=d*s.sc;s.at=s.at-V(0,s.sink,0)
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
            v=s.own(target)-s.p['eyes'];v=s.G['chest'].T@v;yw=math.atan2(v[0],v[2]+1e-9);pt=math.atan2(v[1],math.hypot(v[0],v[2]));lim=lambda x,m:m*math.tanh(x/m);yw=lim(yw,1.25);pt=lim(pt,1.05);s.o['rn']=mix(s.o0['rn'],V(-pt*.32,yw*.30,0),a);s.o['rd']=mix(s.o0['rd'],V(-pt*.54,yw*.50,s.o0['rd'][2]*.5),a);s.o['gz']=mix(s.o0['gz'],V(pt*.20,yw*.26),a);s.o['cv']=a*math.atan(s.d['meta']['eye'][0]/max(np.linalg.norm(v),.25));s.trunk(s.root)
    root=None;sees=None
    def reach(s):
        """a place too far for the arms: the back helps, only as much as is missing"""
        need=getattr(s,'need',None);still=getattr(s,'still',{})
        if not need or s.root is not None:return
        o0={k:np.array(s.o[k],float) for k in('hip','rh','rw','rc','rn','rd')};q=np.zeros(2);J=s.d['J']
        for i in range(24):
            m=np.zeros(3);n=1e-4;lever=np.zeros(3)
            for j,P_,a in need:
                L=np.linalg.norm(J['elb'+j]-J['arm'+j])+np.linalg.norm(J['wri'+j]-J['elb'+j]);v=s.own(P_-V(0,still.get(j,0.),0))-s.p['arm'+j];D=np.linalg.norm(v)+1e-9;x=(D-.95*L)/(.025*L);e=.025*L*(math.log1p(math.exp(x)) if x<30 else x)*a;m+=v/D*e*e;n+=e;lever+=(s.p['arm'+j]-s.p['hip'])*e
            m/=n;r=lever/n
            if m@m<1e-10:break
            if i==0:q[0]=.8*np.linalg.norm(m)                                                    # somebody who picks a thing up from between the feet bends forwards, never backwards
            e=np.linalg.norm(m);u=m/e;R2=(r@r)*.10;g=V(u[2]*r[1]-u[1]*r[2],-u[0]*r[1]+u[1]*r[0]);q=q+.8*e*g/(g@g+R2+1.2*e*math.sqrt(r@r)+1e-9);q[1]*=.94;to_=V(1.3 if q[0]>0 else .22,.45);t=to_*np.tanh(q/to_)                 # forwards far, backwards little; and always a wish to stand straight
            for k,c in(('rh',.5),('rw',.3),('rc',.2),('rn',-.08),('rd',-.32)):s.o[k]=o0[k]+V(t[0],0,t[1])*c
            s.o['hip']=o0['hip']+V(.03*t[1],0,(.10*s.o.get('low',0.)-.10*(1-s.o.get('low',0.)))*t[0]);s.trunk(None)
        if s.sees is not None and n>1e-3:s.o0=dict(s.o,rn=o0['rn'],rd=o0['rd']);s.look(*s.sees)
    paper=None
    def inpaper(s,h=None):
        """how far the head is in the paper of the lantern in its hands (metres; below 0: it is free)"""
        L,a=s.paper;P_=s.own(L['pos']);ax,az=L.get('tilt',(0.,0.));up=s.Y.T@nrm(V(math.sin(ax),math.cos(ax)*math.cos(az),math.sin(az)));sz=float(L['size']);v=s.p['head']+s.G['head']@(V(0,.082,.012)*s.d['hs'])-P_;y=float(v@up);h=y/sz if h is None else h;s.inh=h;r=.265+.095*math.sin(math.pi/2*min(max(h,0),.6)/.6);r*=math.sqrt(max(1-max(h-.6,0)**2/.16,0.));return r*sz+.118*s.d['hs']-float(np.linalg.norm(v-up*y))
    def aside(s):
        """the head keeps out of the paper of a lantern that the hands hold: it goes back in the neck, and a little to one side"""
        if s.paper is None or s.root is not None:return
        a=s.paper[1];n0,d0=[np.array(s.o[k],float) for k in('rn','rd')];x=0.;e=.02;h=None
        for _ in range(8):
            z=s.inpaper(h)/e;h=s.inh;pen=e*(math.log1p(math.exp(z)) if z<30 else z)
            if pen<1e-4:break
            x+=.8*pen/(.20*s.d['hs']);t=1.05*math.tanh(x/1.05)*a;s.o['rn']=n0+V(-.45*t,0,0);s.o['rd']=d0+V(-.55*t,0,.10*t*(1 if BY[s.w]['ph']%2>1 else -1));s.trunk(None)
    def limb(s,a,m,e,A,B,Cc,pole,tgt,Grest_pole):
        """two bones reach for a place: law of cosines, the joint towards the pole"""
        J=s.d['J'];l1=np.linalg.norm(J[m]-J[a]);l2=np.linalg.norm(J[e]-J[m]);v=tgt-A;D=np.linalg.norm(v)+1e-9;so=.02 if a[0]=='a' else .0035;mx=(l1+l2)*(.9985 if a[0]=='a' else .9995);Dm=mx-(l1+l2)*so*math.log1p(math.exp((mx-D)/((l1+l2)*so))) if D>mx*.9 else D;Dm=max(Dm,abs(l1-l2)*1.02+.01);u=v/D;c=(l1*l1+Dm*Dm-l2*l2)/(2*l1*Dm);c=min(max(c,-1),1);pl=pole-u*(pole@u);pl=nrm(pl);k=A+u*(l1*c)+pl*(l1*math.sqrt(max(1-c*c,0)));e_=A+u*Dm
        n0=nrm(np.cross(J[m]-J[a],Grest_pole));n1=nrm(np.cross(k-A,pl) if abs(nrm(k-A)@pl)<.98 else np.cross(u,pl));F0=lambda x:fr(x,np.cross(n0,x));F1=lambda x:fr(x,np.cross(n1,x));s.G[a]=F1(k-A).T@F0(J[m]-J[a]);s.G[m]=F1(e_-k).T@F0(J[e]-J[m]);s.p[m]=k;s.p[e]=e_
    def foot(s,j):
        """where the ankle of somebody is who stands on the ground, and how the boot is turned"""
        J,f_=s.d['J'],s.o['f'+j];b0=J['toe'+j];R=R_(V(0,f_[3],0))@R_(V(f_[4],0,0));return b0+V(*f_[:3])*s.sc+V(0,s.o.get('hop',0.)*s.sc,0)+R@(J['ank'+j]-b0),R
    def limbs(s):
        o,J,G,p,sc=s.o,s.d['J'],s.G,s.p,s.sc
        for j,sg in(('L',1),('R',-1)):
            # legs: the ball of the foot is where it stands
            f_=o['f'+j];yw,pt=f_[3],f_[4];b0=J['toe'+j];ball=V(b0[0],b0[1],b0[2])+V(*f_[:3])*sc+V(0,o.get('hop',0.)*sc,0)
            if o.get('seat',0):ball=mix(ball,V(b0[0],0,0)+V(*f_[:3])*sc,o['seat'])
            Ry=R_(V(0,yw,0));Rf=Ry@R_(V(pt,0,0))
            if s.root is not None:foot=s.ridefeet[j];ank=foot[0];G['ank'+j]=foot[1];G['toe'+j]=foot[1]
            else:ank=ball+Rf@(J['ank'+j]-b0);G['ank'+j]=Rf;G['toe'+j]=Ry@R_(V(min(pt,0)+max(pt,0)*.12+float(ss(1.2,2.7,pt))*pt*.86,0,0))
            s.limb('thi'+j,'kne'+j,'ank'+j,p['thi'+j],None,None,np.asarray(o['q'+j],float) if s.root is None else s.root[1]@np.asarray(o['q'+j],float),ank,V(0,0,1));p['toe'+j]=p['ank'+j]+G['ank'+j]@(b0-J['ank'+j])
        for j,sg in(('L',1),('R',-1)):
            L=np.linalg.norm(J['elb'+j]-J['arm'+j])+np.linalg.norm(J['wri'+j]-J['elb'+j]);t=p['arm'+j]+o['d'+j]*L;hd,bk,hw=nrm(o['h'+j]),o['b'+j],o['w'+j]
            if o.get('pk'+j,0)>0 and s.w in POCKET:t=mix(t,p['hip']+G['hip']@(s.d['pocket']*[sg,1,1]-J['hip']),o['pk'+j])
            to=[(*(P_() if callable(P_) else (P_,h2,b2)),a) for P_,a,h2,b2 in s.to.get(j,())];to=[(P_,a,h2,b2) for P_,h2,b2,a in to]
            for P_,a,h2,b2 in to:t=mix(t,s.own(P_),a)                                           # places in the world for this hand
            s.limb('arm'+j,'elb'+j,'wri'+j,p['arm'+j],None,None,np.asarray(o['p'+j],float),t,V(0,0,-1));fd=nrm(p['wri'+j]-p['elb'+j]);mid=nrm(V(sg*.3,.2,1.));mid=mid if s.root is None else s.root[1]@mid;f=arc(fd,hd,mid,hw);b=nrm(bk-f*(bk@f))
            m=nrm(V(sg*.5,-.3,1.));m=m if s.root is None else s.root[1]@m
            for P_,a,h2,b2 in to:                                                                # fingers and palm turn past the front, on a way that depends only on where they come from and where they go: so no palm flips over on the way
                h1=nrm(s.Y.T@np.asarray(h2,float));b1=s.Y.T@np.asarray(b2,float);b1=nrm(b1-h1*(b1@h1));bm=turn(f,m)@b;be=turn(m,h1)@bm;r=math.atan2(sg*(np.cross(be,b1)@h1),be@b1);r=r+TAU if r<-.75*math.pi else r;f=arc(f,h1,m,a);b=R_(f*(sg*r*a))@(turn(m,f)@bm);b=nrm(b-f*(b@f))
            Z=np.cross(f,b)*(1 if np.linalg.det(s.d['hand'][j])>0 else -1);G['wri'+j]=np.stack([f,b,Z]).T@s.d['hand'][j]
    def matrices(s):
        o,J,G,p=s.o,s.d['J'],s.G,s.p;M_=np.zeros((ALL,3,4),np.float32);T=s.T;ph=BY[s.w]['ph'];br=.5+.5*math.sin(T*1.55+ph)
        s.row={};s.bend={}
        def put(i,G_,at,r,S=None):A=G_ if S is None else G_*S;M_[i,:,:3]=A;M_[i,:,3]=at-A@r
        for b in('hip','waist','chest','neck','head'):put(B_[b],G[b],p[b],J[b],np.array([1+.010*br,1.,1+.022*br]) if b=='chest' else None)
        m=s.d['meta'];eR=lambda sg:J['eyes']+np.array(m['eye'])*[sg,1,1];import faces;gz=faces.gaze(o['gz']);ld=faces.lids(o,m,1-(1-float(np.clip(o['li'],0,1)))*(1-faces.blink(T,ph)),gz[0]);cv=o.get('cv',0.)
        for j,sg in(('L',1),('R',-1)):
            e=eR(sg);at=p['head']+G['head']@(e-J['head']);put(B_['eye'+j],G['head']@R_(V(0,gz[1]+sg*(.02-cv),0))@R_(V(-gz[0],0,0)),at,e);put(B_['lid'+j],G['head']@R_(V(ld,0,0)),at,e)
            for b in('clav','ank','toe'):put(B_[b+j],G[b+j],p[b+j],J[b+j])
            # the upper arm turns about itself little by little on its way down: nothing at the shoulder, all of it at the elbow
            for a,m_,e_,base,nm,at,rc in(('arm','elb','wri',G['clav'+j],'a',AT,.055),('thi','kne','ank',G['hip'],'l',LT,.060)):
                a,m_,e_=a+j,m_+j,e_+j;u0=nrm(base@(J[m_]-J[a]));u1=nrm(p[m_]-p[a]);x=np.cross(u0,u1);sn=np.linalg.norm(x);sw=R_(x/max(sn,1e-9)*math.atan2(sn,u0@u1))@base;C_,tn,s.bend[nm+j]=bow(p[a],p[m_],p[e_],at,rc*s.sc);C0,_,_=bow(J[a],J[m_],J[e_],at,rc*s.sc);s.row[nm+j]=C_;s.row['0'+nm+j]=C0
                D=G[a]@sw.T;tw=math.atan2(V(D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1])@u1,np.trace(D)-1)      # how far it turns.  an arm has a side to which it never turns more than 110 degrees: there it may change its mind, unseen.  half way round (180) many a leaning arm passes
                if nm=='a' and sg*tw>1.92:tw-=sg*TAU
                for i,t in enumerate(at):put(B_[f'{nm}{i}{j}'],half(G[a],G[m_],tn[i]) if tn[i]>0 else R_(u1*(tw*float(ss(0,.8,t))))@sw,C_[i],C0[i])
                put(B_[('hsh' if nm=='a' else 'hth')+j],half(base,sw),p[a],J[a])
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
    def coat(s,M_,n):
        """the net of the coat for this pose -> a bone for each of its corners"""
        d=s.d;N=d['net'];q=np.einsum('nk,nkj->nj',d['netw'],M_.reshape(-1,12)[d['netix']]).reshape(-1,3,4);goal=(q[:,:,:3]@N.X[:,:,None])[:,:,0]+q[:,:,3];k=d['k'];caps=[];out=[];w=s.w;f=1.12 if w in('child','smallest') else 1.;pd=(.018 if w in('father','mother','teen') else .006)*s.sc
        for j in 'LR':
            C_=s.row['l'+j];C0=s.row['0l'+j]
            for a,b in((0,2),(2,4),(4,6),(6,8),(8,10),(10,12),(12,15)):caps.append([*C_[a],*C_[b],*(np.interp([LT[a],LT[b]],d['legr'][0],d['legr'][1])+pd)]);u=C0[b]-C0[a];v=N.X-C0[a];v=v-u*np.clip(v@u/(u@u),0,1)[:,None];out.append(v@M_[B_[f'l{(a+b)//2}{j}'],:,:3].T)      # which way out of this piece of leg: the way the cloth lay round it at rest
            pk=float(ss(.55,1.,s.o.get('pk'+j,0.)))*float(ss(.16,.0,max([q[1] for q in s.to.get(j,())]+[0.])))                                          # a hand that leaves its pocket lets go of the cloth first
            if pk>.001:g=s.G['wri'+j]@s.d['hand'][j].T;a=s.p['wri'+j]+g@V(.055,0,0)*d['hs'];caps.append([*a,*(a+g@V(.085,0,0)*d['hs']),.036*d['hs']*pk-.030*(1-pk),.034*d['hs']*pk-.030*(1-pk)]);out.append(goal*0)
        h=s.p['hip'];G=s.G['hip'];caps.append([*(h+G@V(.060,-.035,-.030)*s.sc),*(h+G@V(-.060,-.035,-.030)*s.sc),.128*k*f,.128*k*f]);out.append(goal*0);ride=s.root is not None;seat=float(s.o.get('seat',0.))
        x,Q=N.hang_(goal,q[:,:,:3],caps,np.concatenate(out),-9. if ride else s.sink+.004-2.*float(ss(0,.5,seat)),(s.sink+.004-2.*(1-float(ss(.3,1.,seat))) if seat>0 else -9.,.02),s.sc,n);o=np.zeros((len(x),3,4),np.float32);Q=Q.reshape(-1,3,3);o[:,:,:3]=Q;o[:,:,3]=x-(Q@N.X[:,:,None])[:,:,0];s.net_=x;return o
    sink=0.
    def skin(s,wind=.3,lod=0,wdir=(1.,0,.25)):
        """the body in the world"""
        L=s.d['lod'][lod];M_=s.matrices();M_=np.concatenate([M_,s.coat(M_,34 if lod else 70)]);Y=s.Y.astype(np.float32);M2=np.einsum('ij,bjk->bik',Y,M_);Vv=L['V']
        Vv=Vv.copy()
        down=lambda j:0.
        for a,k in(('capL',down('L')),('capR',down('R'))):
            if abs(k)>.001:i,D=L['mo'][a];Vv[i,:3]+=D*float(k)
        import faces
        faces.move(Vv,L,s.d['meta'],s.o)
        lt=getattr(s,'light',None);faces.glint(Vv,s.d['meta'],(-.35,.65,.7) if lt is None else s.G['head'].T@(s.Y.T@np.asarray(lt[0],float)),s.o,.45 if lt is None else lt[1])
        for j,(i,t,zc) in L['leg'].items():                                                        # behind a bent knee there is little room: the cloth there draws together
            th,r_,c_=s.bend['l'+j];f_=float(ss(.25,1.2,th))
            if f_>.001:ro=(r_*.85+np.maximum(np.abs(t-1)*.43*s.sc-c_*.9,0)/math.tan(min(th,2.8)/2))/f_;of=zc-Vv[i,2];m=of>0;Vv[i[m],2]=(zc[m]-ro[m]*np.tanh(of[m]/ro[m])).astype(np.float32)
        ix,w=L['ix'],L['w'];q=M2.reshape(-1,12)[ix[:,0]]*w[:,:1]
        for k in range(1,ix.shape[1]):
            i=np.nonzero(w[:,k]>.003)[0]
            if len(i):q[i]+=M2.reshape(-1,12)[ix[i,k]]*w[i,k,None]
        o=Vv.copy();x,y,z=Vv[:,0],Vv[:,1],Vv[:,2];o[:,0]=q[:,0]*x+q[:,1]*y+q[:,2]*z+q[:,3];o[:,1]=q[:,4]*x+q[:,5]*y+q[:,6]*z+q[:,7];o[:,2]=q[:,8]*x+q[:,9]*y+q[:,10]*z+q[:,11];x,y,z=Vv[:,3],Vv[:,4],Vv[:,5];a=q[:,0]*x+q[:,1]*y+q[:,2]*z;b=q[:,4]*x+q[:,5]*y+q[:,6]*z;c=q[:,8]*x+q[:,9]*y+q[:,10]*z;l=1/np.sqrt(a*a+b*b+c*c+1e-12);o[:,3]=a*l;o[:,4]=b*l;o[:,5]=c*l
        o[:,:3]+=s.at.astype(np.float32)                                                         # set down in the world last: far out, small numbers get lost
        if not s.o.get('seat',0.):                                          # what lies on the ground lies flat
            i=L['low'];y=o[i,1]-s.at[1]-s.sink;e=.006*s.sc;o[i,1]=s.at[1]+s.sink-.010*s.sc+e*np.logaddexp(0,(y+.010*s.sc)/e)
        mv=L['mv']
        if wind>0 and len(mv):                                                                   # hair, scarf and hem in the wind
            r=L['rest'];lo=L['lo'];T=s.T;ph=BY[s.w]['ph'];gust=.62+.38*math.sin(T*.47+ph)*math.sin(T*.23+1.3);u=T*2.1-r[:,1]*7+r[:,0]*5+r[:,2]*4+ph;a=lo*wind*gust;d=nrm(np.array(wdir,float));sd=np.array([-d[2],0,d[0]]);k1=(.075+.040*np.sin(u)+.018*np.sin(u*2.3+1.7))*a;k2=(.030*np.sin(u*.8+2.1)+.014*np.sin(u*1.9))*a;o[mv,:3]+=(k1[:,None]*d+k2[:,None]*sd+np.array([0,1.,0])*((.020+.016*np.sin(u*.9+.7))*a)[:,None]).astype(np.float32)
        return o,L['I']
def bow(A,B,C_,at,r):
    """places along two bones with a round corner instead of a sharp one; how much of the bend is done there (0..1); the bend, the roundness and how far it reaches"""
    l1,l2=np.linalg.norm(B-A),np.linalg.norm(C_-B);u,v=(B-A)/l1,(C_-B)/l2;th=math.acos(np.clip(u@v,-1,1));tg=math.tan(min(th,2.9)/2)+1e-6;c=.36*min(l1,l2)*math.tanh(r*tg/(.36*min(l1,l2)));r=c/tg;w=nrm(v-u*(u@v)) if th>1e-5 else u*0;P1=B-u*c;o=[];tn=[]
    for t in at:
        d=(t-1)*(l1 if t<1 else l2)
        if d<=-c:o.append(A+u*(t*l1));tn.append(0.)
        elif d>=c:o.append(B+v*d);tn.append(1.)
        else:q=(d+c)/(2*c);a=q*th;o.append(P1+u*(r*math.sin(a))+w*(r*(1-math.cos(a))) if th>1e-4 else B+u*d);tn.append(q)
    return np.array(o),tn,(th,r,c)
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
        free=1-max([a for w in('child','smallest') for n,a,k in A[w] if n in('kneel','knees','stoop','lantern','crouch','sit','ride','free','carry','step','cup','rim','pat','palm','touch','wave','pickup')]+[0]);free=float(np.clip(free,0,1));near=np.linalg.norm(pl['child'][0]-pl['smallest'][0]);free*=float(ss(.95,.75,near))
        if free>0 and not any(n=='hold' for w in('child','smallest') for n,_,_ in A[w]):up=max([a for w in('child','smallest') for n,a,k in A[w] if n in('cheer','bend')]+[0]);holds.append(('smallest','child',free*(1-float(ss(0,.5,up)))))
    if habits and {'father','child'}<=set(pl):
        a=1-max([a for n,a,k in A['father'] if n in('carry','sit','kneel','knees','stoop','lantern','crouch','bend','walk','step','free','cup','rim','pat','palm','touch','wave','round','pickup','point')]+[a for n,a,k in A['child'] if n in('sit','kneel','knees','stoop','lantern','crouch','ride','walk','step','bend')]+[0]);a*=1-float(ss(.0,.6,max([a_ for n,a_,k in A['father'] if n=='cheer' and 'L' in k.get('side','LR')]+[a_ for n,a_,k in A['child'] if n=='cheer']+[0])));a*=float(ss(.95,.80,np.linalg.norm(pl['child'][0]-pl['father'][0])))
        if a>0:hand.append(('father','child',a))
    for w,(p,yw) in pl.items():
        o=rest(w,T)
        if habits:
            for n,a,k in REST[w]:
                b=1-max([a_ for n_,a_,k_ in A[w] if n_ in('walk','step','sit','ride','carry','kneel','knees','stoop','crouch','bend','lantern','free','cup','rim','knee','pickup')]+[a_ for n_,a_,k_ in A[w] if n_ in('wave','pat','palm','touch','round') and k_.get('side','R')==k.get('side',k_.get('side','R'))]+[0]);lay(o,POSES[n](w,T,k),max(b,0))
        for n,a,k in A[w]:
            if n=='look':looks[w]=(k if not isinstance(k,dict) else k['at'],a)
            elif n=='turn':yw=yw+a
            elif n=='hold':holds.append((w,k if isinstance(k,str) else k['with'],a))
            elif n=='free' or a<=0 or n in GEST or n in('ride','lift') and n not in POSES:continue
            elif n=='pickup':lay(o,lifting(w,T,a),float(ss(0,.15,a)));continue
            elif n=='carry':lay(o,POSES[n](w,T,k),a)
            else:lay(o,POSES[n](w,T,k),a)
        st=next((k for n,a,k in A[w] if n=='step'),None)
        if st is not None:p,yw=(st if isinstance(st,Stroll) else st['on']).at(T)
        o['bw']=max(o.get('bw',0.),max([a for n,a,k in A[w] if n=='blow']+[0.]))
        Bd[w]=Body(w,o,T,p,yw)
        Bd[w].lower(SINK)
    for w,(tg,a) in looks.items():tg=tg(T) if callable(tg) else tg;b=Bd[w];b.o0=dict(b.o);b.sees=(np.asarray(tg,float),a);b.look(*b.sees)
    # somebody sits on somebody's shoulders
    for w in list(pl):
        for n,a,k in A[w]:
            if n=='ride' and a>0:
                c=Bd[k.get('on','father')];b=Bd[w];J=c.d['J'];nk=(c.p['armL']+c.p['armR'])/2+c.G['chest']@(V(0,.088,-.105)*c.sc+V(0,0,-.0)*b.sc);G=c.G['chest'];b.sink=0.;b.at=c.at;b.yaw=c.yaw;b.Y=c.Y;b.root=(nk+V(0,.012*b.sc,0),half(np.eye(3),G,.6));b.ridefeet={};b.trunk(b.root)
                for j,sg in(('L',1),('R',-1)):an=c.p['chest']+G@(V(sg*.128,-.030,.205)*c.sc);b.ridefeet[j]=(an,b.root[1]@R_(V(.45,0,0))@R_(V(0,sg*.10,0)))
                if w in looks:b.o0=dict(b.o);tg=looks[w][0];b.look(np.asarray(tg(T) if callable(tg) else tg,float),looks[w][1])
                for j,sg in(('L',1),('R',-1)):c.give(j,c.world(b.ridefeet[j][0]+G@(V(sg*.030,.055,.050)*c.sc)),a,c.Y@(G@V(-sg*.55,.35,-.35)),c.Y@(G@V(sg*.45,.1,.9)))
                for j,sg in(('L',1),('R',-1)):e=c.p['eyes']+c.G['head']@(V(sg*.082,.098,.010)*c.sc);b.give(j,c.world(e),a,c.Y@(c.G['head']@V(-sg*.30,.10,1.)),c.Y@(c.G['head']@V(sg*.95,.35,.0)))
    for w in Bd:
        for n,a,k in A[w]:
            if n=='lantern' and a>0:
                b=Bd[w];rim,_=rim_of(b,k.get('size',.5));q=.250*k.get('size',.5)
                for j,sg in(('L',1),('R',-1)):hs=b.d['hs'];pt=rim+V(sg*q,0,-.02);hd=nrm(V(-sg*.10,.10,1.));bk=nrm(V(sg*.86,-.48,-.05));b.give(j,b.world(pt-hd*.080*hs+bk*.020*hs),a,b.Y@hd,b.Y@bk);b.o['k'+j]=mix(b.o['k'+j],V(.34,.38,.42,.46,.35,.05),a)
    for w in list(pl):
        for n,a,k in A[w]:
            if n=='pickup' and a>0:lifted(Bd[w],Bd[k if isinstance(k,str) else k.get('whom','smallest')],a,T);Bd[k if isinstance(k,str) else k.get('whom','smallest')].sink=Bd[w].sink
    for w in list(pl):
        for n,a,k in A[w]:
            if n in GEST and a>0:GEST[n](Bd,w,a,k,T)
    for a_,b_,k in holds:
        if a_ in Bd and b_ in Bd and k>0:clasp(Bd[a_],Bd[b_],k)
    for a_,b_,k in hand:
        A_,Bb=Bd[a_],Bd[b_];sg=1. if A_.own(Bb.world(Bb.p['armL']))[0]>0 else -1.;j='L' if sg>0 else 'R';u,v=Bb.world(Bb.p['armL']),Bb.world(Bb.p['armR']);n=nrm(A_.at-Bb.at);t=mix((u+v)/2,u if (u-v)@n>0 else v,.62)+V(0,.082*Bb.sc,0)-Bb.Y@V(0,0,.050*Bb.sc);A_.give(j,t-A_.Y@V(0,0,.030),k,-n*.80+V(0,-.36,0)+A_.Y@V(0,0,.42),V(0,1.,0)+n*.35);A_.o['k'+j]=mix(A_.o['k'+j],V(.30,.32,.34,.38,.2,.3),k);A_.o['p'+j]=mix(np.asarray(A_.o['p'+j],float),V(sg*.5,-1.,-.35),k)
    for b in Bd.values():b.reach();b.aside();b.limbs()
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
    out=[];Mt=mats();gl=kw.pop('glint',None)                                                   # glint=(x,y,z): the place in the world whose light stands in their eyes; without it: the key
    for w,q in bodies_at(T,where,yaw,acts,only,at,habits).items():
        if gl is not None:q.light=(np.asarray(gl(T) if callable(gl) else gl,float)-q.world(q.p['eyes']),.62)
        elif key is not None:q.light=(key[:3],float(np.clip(2.2*sum(key[3:]),.12,1.)))
        else:q.light=((-.35,.8,.5),float(np.clip(.12*kw.get('amb',.75),.05,.4)))
        X,I=q.skin(wind,lod,wdir);k=dict(kw)
        if key is not None:k['key']=key
        out.append(b.body(X,I,Mt,ss=ss_ or (3 if lod else 2),**k))
    return out
def contact(bodies,cam,dark=.55,ring=.22,n=36,lit=(.16,.105,.17)):
    """where boots, knees and hands stand in the water: a fine dark line, and the thin bright edge that water has round everything that is wet.  rows for q['parts'] (only for shots in which a boot is higher than 40 dots)
         q['bodies']=B=fam.family(...); q['parts']=fam.contact(B,cam[0])     (cam[0]: where the camera stands.  join with np.concatenate if there are parts already)"""
    from scipy.spatial import cKDTree
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    o=[np.zeros((0,11))]
    for b in bodies:
        V_=np.asarray(b['V'])[:,:3];I=np.asarray(b['I']).reshape(-1,3);y=V_[:,1][I]-.0004;m=(y.min(1)<0)&(y.max(1)>0);T_=V_[I[m]].astype(float);y=y[m]
        if len(y)<8:continue
        P_=[]
        for a,c in((0,1),(1,2),(2,0)):x=y[:,a]*y[:,c]<0;t=(y[x,a]/(y[x,a]-y[x,c]))[:,None];P_.append(T_[x,a]+(T_[x,c]-T_[x,a])*t)
        P_=np.concatenate(P_)[:,[0,2]];e=cKDTree(P_).query_pairs(.022,output_type='ndarray');k,g=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P_),)*2),directed=False)
        for i in range(k):
            q=P_[g==i]
            if len(q)<10:continue
            c=(q.min(0)+q.max(0))/2;v=q-c;a=np.arctan2(v[:,1],v[:,0]);r=np.hypot(*v.T);an=np.linspace(-math.pi,math.pi,n,endpoint=False);w=np.exp(-((np.angle(np.exp(1j*(a[None]-an[:,None]))))/.16)**2)*r[None]**2+1e-12;R=(w*r[None]).sum(1)/w.sum(1);sz=min(1.,R.mean()/.03)
            for off,rad_,col,al in((.0008,.0021,(0,0,0),dark),(.0052,.0010,np.asarray(lit)*ring,0.)):
                L=np.stack([c[0]+(R+off)*np.cos(an),np.full(n,.0009),c[1]+(R+off)*np.sin(an)],1);to=np.stack([cam[0]-L[:,0],cam[2]-L[:,2]],1);to/=np.linalg.norm(to,axis=1,keepdims=True)+1e-9;f_=ss(-.05,.45,to[:,0]*np.cos(an)+to[:,1]*np.sin(an));h=((.65+.35*np.cos(an*2+i+1.))*f_)[:,None];o.append(np.concatenate([L,np.roll(L,-1,0),np.full((n,1),rad_),np.asarray(col,float)[None]*h*sz,(al*sz*f_)[:,None]],1))
    return np.concatenate(o)
import famgest as _g;_g.join(globals());lifted=_g.lifted;lifting=_g.lifting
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
