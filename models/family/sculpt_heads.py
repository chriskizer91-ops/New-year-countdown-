"""the five heads: sculpted, baked, folded into heads.npz.      python3 sculpt_heads.py [who ...]      (the bodies are made by sculpt.py; only where the neck and the shoulders are comes from there)"""
import sys,os,time,pickle;from face_hair import *;from body import joints,TALL;from scipy.spatial import cKDTree
import face_moods as md,faces as fc
BONES=['hip','waist','chest','neck','head','eyeL','eyeR','lidL','lidR'];B_={k:i for i,k in enumerate(BONES)};HERE=os.path.dirname(os.path.abspath(__file__))
LOOKS=dict(father=dict(tone=(.40,.232,.155),hair=(.045,.028,.019),iris=(.150,.075,.033),lash=.25,kw=dict(stubble=.26,lipred=.10)),
 mother=dict(tone=(.455,.280,.200),hair=(.130,.058,.025),iris=(.130,.125,.050),lash=1.,kw=dict(lipred=.95)),
 teen=dict(tone=(.435,.260,.180),hair=(.090,.045,.022),iris=(.095,.120,.075),lash=.55,kw=dict(lipred=.35)),
 child=dict(tone=(.455,.275,.193),hair=(.105,.055,.027),iris=(.165,.080,.033),lash=.50,kw=dict(lipred=.35,freckle=.30)),
 smallest=dict(tone=(.475,.290,.208),hair=(.125,.065,.030),iris=(.175,.090,.034),lash=.70,kw=dict(lipred=.40,rosy=1.15)))
BIG=dict(father=1.,mother=1.,teen=1.,child=1.,smallest=1.)                                    # how large the heads are, times TALL[who][4]
def part(X,N,I,col,m,kind,s=None,t=None,**k):
    X=np.asarray(X,np.float32);n=len(X);return dict(X=X,N=np.asarray(N,np.float32),I=np.asarray(I,np.int32),col=np.broadcast_to(np.asarray(col,np.float32),(n,3)).copy(),m=m,kind=kind,s=X[:,0]+X[:,2] if s is None else np.asarray(s,np.float32),t=X[:,1] if t is None else np.asarray(t,np.float32),fine=len(I),**k)
def bake(p):
    """fewer corners; each keeps what the fine sculpture has round it: direction, colour"""
    X,N,I=p['X'],p['N'],p['I']
    if len(I)<=p['want']:return p
    im=p.get('im');im=np.ones(len(X)) if im is None else im;u,T=coarser(X,I,p['want'],im,len_w=2e-2);j=cKDTree(X[u]).query(X)[1];ok=(N*N[u][j]).sum(1).clip(0,1)+1e-3;n=len(u);o=dict(p);avg=lambda v:np.stack([np.bincount(j,ok*v[:,q],n) for q in range(v.shape[1])],1)/np.maximum(np.bincount(j,ok,n),1e-9)[:,None]
    o['N']=nrm(nrm(avg(N))*.75+N[u]*.25).astype(np.float32);o['col']=avg(p['col']).astype(np.float32);o.update({'dc':avg(p['dc']).astype(np.float32)} if 'dc' in p else {});o['X']=X[u];o['I']=T
    for f in('s','t','tl'):
        if f in p:o[f]=p[f][u]
    return o
def calm(q,p,X,dn,n=30):
    """cheeks that move without waves: the change of direction is evened out, away from lips and lids"""
    ax=np.abs(X[:,0]);dy=np.abs(X[:,1]-mouthy(q,X[:,0]));w=np.maximum(ss(.0045,.0100,dy),ss(q['mw']*1.08,q['mw']*1.35,ax))*ss(-.008,-.016,X[:,1])*(X[:,2]>0)*(1-np.ravel(p['cw']));w=w[:,None]*.9;T=p['I'];c=np.bincount(T.ravel(),minlength=len(X))[:,None]*2.+1e-9
    for _k in range(n):r=sum(np.stack([np.bincount(T[:,a],dn[T[:,(a+b)%3],j],len(X)) for j in range(3)],1) for a in range(3) for b in(1,2));dn=dn*(1-w)+r/c*w
    return dn
def disc(q,n=32):
    """the lantern in the eye: a small soft shape, a little taller than wide, on the ball where it looks ahead"""
    r=q['eyr']*1.034;a=np.linspace(0,2*math.pi,n,endpoint=False);k=q['irisr']*.175;c=np.sign(np.cos(a))*np.abs(np.cos(a))**.90*k*.86;s=np.sign(np.sin(a))*np.abs(np.sin(a))**.90*k*1.08;c,s=np.r_[0,c],np.r_[0,s];X=np.stack([c,s,np.sqrt(1-c*c-s*s)],1)*r;i=np.arange(n);return X,np.stack([0*i,i+1,(i+1)%n+1],1)
def parts(who,H=.0009,quick=False):
    """everything above the collar, in the head's own space"""
    K=LOOKS[who];q=FACES()[who];J=joints(who);hs=TALL[who][4]*BIG[who];e=J['eyes'];o=[];c=head(q,ear=who in('father','child'));X,N,I=c.mesh((-.10,q['cut'][0][0]-.115,-.125),(.10,.125,.135),H);col=paint(q,X,N,K['tone'],K['hair'],line=hairline(q,*LINE_[who]),**K['kw'])
    E=np.array(q['eye']);p=(np.stack([np.abs(X[:,0]),X[:,1],X[:,2]],1)-E)@eyeR(q).T;a,hu,hl=q['open'];ax=np.abs(X[:,0]);my=mouthy(q,X[:,0]);im=1+4*ss(.075,.050,np.linalg.norm(X-[0,-.02,.07],axis=1))+40*ss(1.4,1.,np.abs(p[:,0])/a)*ss(hu+.008,hu*.8,np.abs(p[:,1]))*(p[:,2]>0)+60*ss(.0085,.0040,np.abs(X[:,1]-my))*ss(q['mw']*1.45,q['mw']*1.05,ax)*(X[:,2]>.045);im*=np.where((X[:,1]<q['cut'][0][0]-.03)|(X[:,1]>.080)|(X[:,2]<-.02),.12,1);dc=(q['_c0']-col)*(ss(.52,.66,ax/q['mw'])*(np.abs(X[:,1]-my)<.004)*(X[:,2]>.04))[:,None];o.append(part(X,N,I,col,fc.SKIN,'skin',want=34000,im=im,dc=dc.astype(np.float32)))
    Ex,Ie,C_=eyeball(q,K['iris'],n=44,m=30);sg=1 if (normals(Ex,Ie)*Ex).sum()>0 else -1;Dx,Di=disc(q)
    for s,j in((1,'L'),(-1,'R')):o.append(part(Ex+E*[s,1,1],normals(Ex,Ie)*sg,Ie,C_,fc.EYE,'eye'+j,want=9**9));o.append(part(Dx+E*[s,1,1],nrm(Dx),Di,(.02,.02,.02),fc.GLINT,'eye'+j,want=9**9))
    X,N,I=lidrim(q,K['lash']).mesh((-.075,-.03,.02),(.075,.035,.115),.0005);o.append(part(X,N,I,np.array(K['hair'])*.22,fc.FUR,'lash',want=1600))
    b,bo,bu=brows(q,c);X,N,I=b.mesh((-.07,-.01,.02),(.07,.055,.115),.00055);S_=np.concatenate([bo,bo*[-1,1,1]]);s,t,li,_t=lockst(X,S_,np.concatenate([bu,bu*[-1,1,1]]));o.append(part(X,N,I,np.array(K['hair'])*(.80+.18*fbm(np.stack([s*900,t*60,0*s],1),2,4))[:,None],fc.FUR,'brow',s=s,t=t*.06,want=2400))
    F=head(q,ear=False);F.egg(np.array(q['ear'])+[-.004,.001,-.002],np.array([.0105,.0300,.0260])*q['ears'],.030,both=True)                     # ears under long hair are only a soft hill (their shells would look out between the locks)
    if who in('child','father'):F=c
    if who=='mother':                                                                          # her hair lies on the scarf and the shoulders
        y=(J['neck'][1]-e[1])/hs;z=(-.010*TALL[who][0]-e[2])/hs;an=np.linspace(0,2*math.pi,25);F.tube(np.c_[np.sin(an)*.070,np.full(25,y+.022),z+np.cos(an)*.070,np.full(25,.032)],k=.02);sh=(J['armL']-e)/hs;F.tube([(-sh[0],sh[1]-.012,z,.066),(0,sh[1]+.012,z,.090),(sh[0],sh[1]-.012,z,.066)],k=.03);F.tube([(0,sh[1]-.02,z-.002,.155,0,0,1,.74),(0,sh[1]-.30,z+.004,.160,0,0,1,.76)],k=.03);F.egg((.208,sh[1]+.015,z+.004),(.104,.17,.052),.015,both=True);F.egg((0,-.028,.070),(.056,.070,.050),.012)
    fld=F.field((-.24,-.50,-.22),(.24,.16,.20),.0024) if who=='mother' else F.field((-.14,-.21,-.16),(.14,.16,.145),.0016);X,N,I,sh_,s,t,tl,lk=hairnet(who,q,c,fld,H=(.0017 if who=='mother' else .0012)*(1.5 if quick else 1.));o.append(part(X,N,I,np.array(K['hair'])*sh_[:,None],fc.HAIR,'hair',s=s,t=t*.05,tl=tl,want=dict(mother=36000,father=11000,teen=24000,child=26000,smallest=24000)[who]))
    if who in HATS:
        X,N,I,col,s,t=hat(q,HATS[who]);o.append(part(X,N,I,col,fc.HATKNIT,'hat',s=s,t=t,want=9000))
        if HATS[who]['pom']:X,N,I,col,s,t=pom(q,HATS[who]);o.append(part(X,N,I,col,fc.HATWOOL,'hat',s=s,t=t,want=5500))
    return q,o,J,hs
def bones(p,q,who,J):
    """which bones carry a spot (in the head's own space), and how freely the wind can move it"""
    X=p['X'];n=len(X);W=np.zeros((n,len(BONES)));hs=TALL[who][4]*BIG[who];y=X[:,1]*hs+J['eyes'][1];kind=p['kind'];ny=J['neck'][1];lo=np.zeros(n);L_=X[:,0]>0
    if kind[:3]=='eye':W[:,B_[kind]]=1
    elif kind in('hat','brow'):W[:,B_['head']]=1
    elif kind=='hair':
        if who=='mother':a=ss(ny-.05,ny+.13,y);b=ss(ny-.13,ny,y);W[:,B_['head']]=a;W[:,B_['neck']]=(1-a)*b;W[:,B_['chest']]=(1-a)*(1-b);lo=ss(ny+.12,ny-.16,y)*.9+.10*p['tl']**2
        else:W[:,B_['head']]=1;lo=.20*p['tl']**2*ss(.05,-.03,X[:,1])*(who!='father')
    else:
        cy=q['cut'][0][0];yl=np.interp(X[:,2],[-.08,-.02,.012,.05],[-.055,-.055,cy-.002,cy-.028]);a=ss(-.034,.004,X[:,1]-yl);b=ss(cy-.115,cy-.050,X[:,1]);lid=md.lashweight(q,X) if kind=='lash' else md.lidweight(q,X);W[:,B_['head']]=a*(1-lid);W[:,B_['lidL']]=a*lid*L_;W[:,B_['lidR']]=a*lid*~L_;W[:,B_['neck']]=(1-a)*b;W[:,B_['chest']]=(1-a)*(1-b)
    return W,lo
def person(who,quick=False,log=print):
    t0=time.time();q,P_,J,hs=parts(who,.0012 if quick else .0009,quick);log(who,'clay',f"{sum(p['fine'] for p in P_):,}",round(time.time()-t0));P_=[bake(p) for p in P_];e=J['eyes'];M=dict(at=e.tolist(),hs=hs,eye=(np.array(q['eye'])*hs).tolist(),eyr=q['eyr']*hs,open=(np.array(q['open'])*hs).tolist(),mouth=[float(v)*hs for v in (*q['mouth'],q['mw'])],iris=q['irisr'],parts=[(p['kind'],int(p['m']),len(p['X']),len(p['I']),p['fine']) for p in P_])
    # the light that reaches every spot, the coat below included
    X=np.concatenate([p['X'] for p in P_])*hs+e;n=np.cumsum([0]+[len(p['X']) for p in P_]);I=np.concatenate([p['I']+n[i] for i,p in enumerate(P_)])
    for i,p in enumerate(P_):                                                                 # the lips meet
        if p['kind']=='skin':G0=normals(p['X'],p['I']);p['Xo']=p['X'].copy();D=md.closed(q,p['X']);p['X'],p['N']=md.bend(p['X'],p['N'],p['I'],D,G0);p['X'],p['N'],p['cw']=md.corners(q,p['Xo'],p['X'],p['N']);p['X'],p['N']=p['X'].astype(np.float32),p['N'].astype(np.float32)
    p=P_[0];u=p['Xo'];T=p['I'];w=np.exp(-((np.abs(u[:,0])-.041)/.017)**2-((u[:,1]-q['cheek'][1]-.002)/.017)**2)*(u[:,2]>.0)*(1-p['cw'])*ss(q['mw']*1.02,q['mw']*1.25,np.abs(u[:,0]));w=w[:,None]*.9       # cheeks without waves
    for _k in range(50):
        r=np.zeros_like(p['N'],dtype=float);[np.add.at(r,T[:,k],p['N'][T[:,(k+1)%3]]+p['N'][T[:,(k+2)%3]]) for k in range(3)];p['N']=nrm(p['N']*(1-w)+nrm(r)*w).astype(np.float32)
    N=np.concatenate([p['N'] for p in P_]);Xc=np.concatenate([p['X'] for p in P_])*hs+e;oc=[(Xc,N,I)];nh=len(X)
    if os.path.exists(HERE+'/family.npz'):
        from pack import load as pl
        O,M0=pl(HERE+'/family.npz');d=O[who];al=np.isin(d['m'],(0,1,2))|((d['w'][:,0]>.99)&np.isin(d['ix'][:,0],(4,5,6,7,8)));T=d['I'][~al[d['I']].any(1)].astype(np.int64);T=T[(d['X'][T][:,:,1]>J['chest'][1]-.05).all(1)];u,T=np.unique(T,return_inverse=True);oc.append((d['X'][u]+np.float32(e-np.array(M0[who]['J']['eyes'])),d['N'][u],T.reshape(-1,3)))
    m=np.cumsum([0]+[len(a[0]) for a in oc]);XX=np.concatenate([a[0] for a in oc]);ao=open_(XX,np.concatenate([a[1] for a in oc]),np.concatenate([a[2]+m[i] for i,a in enumerate(oc)]),120 if quick else 300,1100,e-.30*hs,e+.26*hs,bias=.0016)[0][:nh];W=[];lo=[]
    for i,p in enumerate(P_):
        z=slice(n[i],n[i+1]);a=ao[z];T=p['I'];nn=len(p['X']);C=np.bincount(T.ravel(),minlength=nn)*2.
        def sm(v):r=np.zeros(nn);[np.add.at(r,T[:,k],v[T[:,(k+1)%3]]+v[T[:,(k+2)%3]]) for k in range(3)];return r/np.maximum(C,1)
        if p['kind']=='skin':
            u=p['Xo'];ins=inside(q,u)>.4;a=np.maximum(a,mix(.42,.56,ss(q['cut'][0][0]+.012,q['cut'][0][0]-.012,u[:,1])))
            for _k in range(9):a=np.where(ins,a,.5*a+.5*sm(a))
            a=np.where(ins,.35,a);a=np.maximum(a,p['cw']*.86);p['N'],a=md.roundlids(q,u,p['N'],a)
        elif p['kind'][:3]=='eye':a=np.clip(a*1.15+.12,0,1)
        else:
            a=np.maximum(a,.30)
            for _k in range(2):a=.5*a+.5*sm(a)
        ao[z]=a;w_,l_=bones(p,q,who,J);W.append(w_);lo.append(l_)
    # what a face can do
    mood={k:[[],[],[]] for k in fc.NAMES}
    for i,p in enumerate(P_):
        if p['kind'] not in('skin','brow'):continue
        X0=p.get('Xo',p['X']);F=md.fields(q,X0,p['N'],p.get('cw',0.));G0=normals(p['X'],p['I'])
        for k,D in F.items():
            j=np.nonzero(np.abs(D).max(1)>1.5e-5)[0]
            if len(j):Y=(p['X']+D).astype(np.float32);dn=(normals(Y,p['I'])-G0)*np.sign((G0*p['N']).sum(1))[:,None]*(1-np.reshape(p.get('cw',0.),(-1,1)));dn=calm(q,p,X0,dn) if p['kind']=='skin' and k in('smile','puff') else dn;j=np.nonzero((np.abs(D).max(1)>1.5e-5)|(np.abs(dn).max(1)>.012))[0];mood[k][0].append(j+n[i]);mood[k][1].append(D[j]*hs);mood[k][2].append(dn[j])
    dc=P_[0]['dc'];j=np.nonzero(np.abs(dc).max(1)>.004)[0];mood['line']=[[j+n[0]],[dc[j]],[0*dc[j]]]                          # the drawn line at the ends of the mouth goes when the lips are round
    mood={k:(np.concatenate(a),np.concatenate(b).astype(np.float32),np.concatenate(c).astype(np.float32)) for k,(a,b,c) in mood.items()}
    W=np.concatenate(W);ix=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,ix,1);w/=np.maximum(w.sum(1,keepdims=True),1e-9);far=[]
    for i,p in enumerate(P_):k=p['kind'];u,T=coarser(p['X'],p['I'],max(8,int(len(p['I'])*(.05 if k[:3]=='eye' else .30 if k in('brow','lash') else .12))),p.get('im') if len(p.get('im',()))==len(p['X']) else None,len_w=2e-2) if len(p['I'])>40 else (np.arange(len(p['X'])),p['I']);far.append(u[T]+n[i])
    cat=lambda k:np.concatenate([p[k] for p in P_]);d=dict(X=Xc.astype(np.float32),N=cat('N'),I=I,far=np.concatenate(far),col=cat('col'),ao=np.clip(ao,0,1),m=np.concatenate([np.full(len(p['X']),p['m']) for p in P_]),s=cat('s')*hs,t=cat('t')*hs,ix=ix.astype(np.uint8),w=w.astype(np.float32),loose=np.concatenate(lo),mood=mood,meta=M);log(who,'baked',len(Xc),'corners',len(I),'triangles, far',len(d['far']),round(time.time()-t0),'s',flush=True);return d
if __name__=='__main__':
    qk=os.environ.get('QUICK')=='1';f=lambda w:WORK+'head_'+w+'.pkl';todo=sys.argv[1:] or WHO
    for w in todo:
        if w!='join':d=person(w,qk);pickle.dump(d,open(f(w)+'.new','wb'));os.replace(f(w)+'.new',f(w))
    if all(os.path.exists(f(w)) for w in WHO):D={w:pickle.load(open(f(w),'rb')) for w in WHO};fc.save(D,HERE+'/heads.new.npz');os.replace(HERE+'/heads.new.npz',HERE+'/heads.npz');print('heads.npz',round(os.path.getsize(HERE+'/heads.npz')/1e6,2),'MB')
