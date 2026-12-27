"""THE FAMILY, sculpted from nothing but arithmetic and baked onto a light net.    python3 sculpt.py [who ...]   -> family.npz
   heads.py skin.py hair.py body.py clothes.py say what everybody looks like, clay.py and sculpt.cpp are the hands"""
import sys,time;from hair import *;from clothes import *;import clothes
from model import BONES,HB
B_={k:i for i,k in enumerate(BONES)}
LOOKS=dict(father=dict(tone=(.40,.232,.155),hair=(.045,.028,.019),iris=(.10,.055,.028),line=(.066,-.012,-.064),kw=dict(stubble=.42,lipred=.1)),
 mother=dict(tone=(.45,.275,.195),hair=(.12,.055,.024),iris=(.10,.095,.045),line=(.066,.004,-.055),kw=dict(brow=.85,lipred=1.)),
 teen=dict(tone=(.43,.255,.175),hair=(.09,.045,.022),iris=(.11,.075,.035),line=(.066,-.002,-.055),kw=dict()),
 child=dict(tone=(.45,.27,.19),hair=(.10,.055,.028),iris=(.11,.06,.03),line=(.070,.002,-.050),kw=dict(brow=.8,freckle=.35)),
 smallest=dict(tone=(.47,.285,.205),hair=(.12,.065,.032),iris=(.12,.065,.03),line=(.066,-.002,-.045),kw=dict(brow=.75,rosy=1.35)))
def headparts(who,q,J,k,H=.0011):
    """everything above the collar, in the head's own place, then set on the neck"""
    K=LOOKS[who];hs=TALL[who][4];e=J['eyes'];o=[];c=head(q,neck=.17);lo,hi=(-.10,q['chin'][1]-.125,-.125),(.10,.130,.135);X,N,I=c.mesh(lo,hi,H*.9)
    col=paint(q,X,N,K['tone'],K['hair'],line=hairline(q,*K['line']),**K['kw']);E=np.array(q['eye']);R=eyeR(q);p=(np.stack([np.abs(X[:,0]),X[:,1],X[:,2]],1)-E)@R.T;a,hu,hl=q['open'];u=np.clip(p[:,0]/a,-1,1);tp=hu*np.maximum(1-u*u,0)**.6;lid=ss(tp+q['crease']*1.9,tp+q['crease']*.7,p[:,1])*ss(-.0025,.0006,p[:,1]-tp*.25)*ss(1.22,.80,np.abs(p[:,0])/a)*(p[:,2]>0)
    im=1+9*ss(.050,.020,np.linalg.norm((X-[0,q['tip'][1]+.004,q['tip'][2]-.012])*[.75,.72,1],axis=1))+14*ss(1.45,1.,np.abs(p[:,0])/a)*ss(.017,.010,np.abs(p[:,1]))*(p[:,2]>0)+10*ss(.013,.006,np.abs(X[:,1]-q['mouth'][1]))*ss(.030,.022,np.abs(X[:,0]))*(X[:,2]>.04);im*=np.where(X[:,1]<q['chin'][1]-.045,.15,1);hatted=who in HATS;im*=np.where((X[:,1]>.075)|(X[:,2]<-.03),.08,1)
    o.append(part(X,N,I,col,SKIN,'skin',lid=lid,want=17000,im=im**1.0))
    # under the locks lies a thin coat of hair, so that no skin looks through
    g=hairline(q,*K['line'],soft=.010)(X)*ss(.05,.03,np.abs(np.linalg.norm((X-np.array(q['ear'])*np.where(X[:,:1]>0,1,-1)**np.array([1,0,0]))*[1,.8,1],axis=1))*0);f_=np.nonzero(g[I].min(1)>.02)[0];u,T_=np.unique(I[f_],return_inverse=True);T_=T_.reshape(-1,3);Y=X[u]+N[u]*(.0042*ss(.02,.9,g[u])-.0004)[:,None];yy=X[u];s_=yy[:,2]*1.2+yy[:,0]*.2 if who=='mother' else np.arctan2(yy[:,0],yy[:,2]+.01)*.09;o.append(part(Y,normals(Y,T_),T_,np.array(K['hair'])*(.62+.35*fbm(np.stack([s_*300,yy[:,1]*20,0*s_],1),2,3))[:,None],HAIR,'hair',s=s_,t=yy[:,1]+np.abs(yy[:,0]),want=3500,tl=0*s_))
    Ex,Ie,C=eyeball(q,K['iris'],n=40,m=26);sg=1 if (normals(Ex,Ie)*Ex).sum()>0 else -1
    for s in(1,-1):Y=Ex+E*[s,1,1];o.append(part(Y,normals(Y,Ie)*sg,Ie,C,EYE,'eye'+('L' if s>0 else 'R'),want=9**9))
    X,N,I=lashes(q,{'mother':1.05,'teen':.75,'child':.75,'smallest':.85}.get(who,.40)).mesh((-.07,-.02,.03),(.07,.03,.10),.0005);u=(np.abs(X[:,0])-E[0])/a;o.append(part(X,N,I,np.array(K['hair'])*.30,HAIR,'skin',lid=ss(1.12,.55,np.abs(u)),want=1000))
    F=c
    if who=='mother':                                                                          # her hair lies on the scarf and the shoulders
        F=Clay();F.p=list(c.p);F.s=list(c.s);y=(J['neck'][1]-e[1])/hs;z=(-.010*TALL[who][0]-e[2])/hs;an=np.linspace(0,2*math.pi,25);F.tube(np.c_[np.sin(an)*.088,np.full(25,y+.014),z+np.cos(an)*.088,np.full(25,.037)],k=.02);sh=(J['armL']-e)/hs;F.tube([(-sh[0],sh[1]-.012,z,.066),(0,sh[1]+.012,z,.090),(sh[0],sh[1]-.012,z,.066)],k=.03);F.tube([(0,sh[1]-.02,z-.002,.155,0,0,1,.74),(0,sh[1]-.30,z+.004,.160,0,0,1,.76)],k=.03);F.egg((.208,sh[1]+.015,z+.004),(.104,.17,.052),.015,both=True);F.egg((0,-.022,.086),(.058,.078,.058),.012)
    fld=F.field((-.20,-.44,-.19),(.20,.15,.17),.0022) if who=='mother' else F.field((-.13,-.20,-.15),(.13,.15,.135),.0016);T,thin=style(who,q,fld)
    for pl,U,W_,fl,tp in T:
        H2=.0015 if who=='mother' else .0012;X,N,I=lockclay(pl,U,W_,fl,tp).mesh(pl.min((0,1))-.012,pl.max((0,1))+.012,H2);s,t,li,_=lockst(X,pl,U);g=np.random.default_rng(1).random(len(pl))[li];L_=np.linalg.norm(np.diff(pl,axis=1),axis=2).sum(1)[li];o.append(part(X,N,I,np.array(K['hair'])*((.70+.62*g)*(1+.35*ss(.4,1.,t/L_)))[:,None],HAIR,'hair',s=s,t=t,want=dict(mother=28000,father=7000,teen=15000,child=17000,smallest=13500)[who],tl=t/L_))
    for pl,U,w in thin:X,N,I,t=ribbons(pl[:,::2] if pl.shape[1]%2 else pl[:,::2],U[:,::2],w);o.append(part(X,N,I,np.array(K['hair'])*1.25,HAIR,'hair',s=t*0,t=t*.1,want=9**9,tl=t))
    if hatted:
        X,N,I,col,s,t=hat(q,HATS[who]);o.append(part(X,N,I,col,KNIT,'hat',s=s,t=t,want=9000))
        if HATS[who]['pom']:X,N,I,col,s,t=pom(q,HATS[who]);o.append(part(X,N,I,col,WOOL,'hat',s=s,t=t,want=5500))
    for p in o:p['X']=(p['X']*hs+e).astype(np.float32);p['X0']=p['X'];p['s']=p['s']*hs;p['t']=p['t']*hs
    return o
def dress(who):
    C=COL[who];o=[];h=TALL[who][0];X,Q,X0,J,k,g=trousers(who);p=dict(jeans(who,X,Q,X0,J,k,C['trs']),want=7000)
    if who=='mother':                                                                          # under a long coat nobody needs the upper half: it could only look through
        f_=p['X0'][p['I']][:,:,1].max(1)<.66;u,T_=np.unique(p['I'][f_],return_inverse=True);p['I']=T_.reshape(-1,3).astype(np.int32)
        for a in('X','N','col','s','t','X0'):p[a]=p[a][u]
    o.append(p)
    if who=='father':X,Q,X0,J,k=coat(who,trous=g);P_=wool(who,X,Q,X0,J,k,C['coat'],open_x=-.045,buttons=(.965,1.075,1.185,1.295),bx=-.022,pockets=(.112,.955,.062,.016,.30),fold=dict(skirt=(7,.0045)));o+=P_;o.append(collar(who,P_[0]['X'],P_[0]['N'],J,k,C['coat'],stand=.040,leaf=.066,point=.045));o.append(roll(who,J,k,C['neck']))
    if who=='mother':X,Q,X0,J,k=coat(who,trous=g,flare=1.42,waist=.78,gx=(1.0,1.12),sleeves=(.071,.058,.052),blow=.5);P_=wool(who,X,Q,X0,J,k,C['coat'],open_x=.030,buttons=(.80,.92,1.17,1.265),bx=.010,pockets=(.105,.885,.058,.012,.42),belt=(J['waist'][1]+.042,.021),fold=dict(skirt=(11,.013),sleeve=.005));o+=P_;o.append(collar(who,P_[0]['X'],P_[0]['N'],J,k,C['coat'],stand=.034,leaf=.075,point=.035));o.append(scarf(who,J,k,C['scarf'],P_[0]['X'],P_[0]['N'],end=.25))
    if who=='teen':X,Q,X0,J,k=coat(who,trous=g,ease=1.25,sleeves=(.078,.066,.054),gx=(1.0,1.03),gs=(1.01,1.05));P_=wool(who,X,Q,X0,J,k,C['coat'],open_x=-.030,pockets=(.112,.905,.062,.020,.0),big=.13,yoke=True,vent=False,buttons=(.80,.90,1.00,1.10,1.20),bx=-.012,belt=(J['waist'][1]-.015,.010),fold=dict(skirt=(7,.004),sleeve=.007,buckle=.005));o+=P_;o.append(hood(who,J,k,C['coat']));o.append(roll(who,J,k,C['neck'],r=.056))
    if who in('child','smallest'):P_,J,k=puffer(who,C['coat'],rows=.066 if who=='child' else .072);o+=P_
    if who=='child':o.append(scarf(who,J,k,C['scarf'],P_[0]['X'],P_[0]['N'],end=.19,side=-1,seed=5))
    o+=cuffs(who,J,k,dict(father=(.115,.115,.125),mother=(.12,.030,.030),teen=(.30,.26,.21),child=(.018,.085,.095),smallest=(.34,.05,.04))[who])
    for p in o:
        if 'want' not in p:p['want']={'scarf':8000}.get(p['kind'],22000 if p['kind']=='coat' and len(p['I'])>200000 else 900 if p['kind']=='coat' else 5500)
    return o,J,k
# ---------------------------------------------------------------- which bones carry what
def carried(p,who,J,k):
    """-> (n, bones) how much"""
    X=p['X0'];n=len(X);W=np.zeros((n,len(BONES)));h=TALL[who][0];hs=TALL[who][4];kind=p['kind'];x,y,z=X.T;L_=x>0
    def lr(name,w):W[:,B_[name+'L']]+=w*L_;W[:,B_[name+'R']]+=w*~L_
    if kind in('hat','eyeL','eyeR') or kind=='hair' and who!='mother':W[:,B_[{'eyeL':'eyeL','eyeR':'eyeR'}.get(kind,'head')]]=1
    if kind=='hair' and who=='mother':ny=J['neck'][1];a=ss(ny-.02,ny+.10,y);W[:,B_['head']]=a;b=ss(ny-.13,ny-.0,y);W[:,B_['neck']]=(1-a)*b;W[:,B_['chest']]=(1-a)*(1-b)
    if kind=='skin':
        q=FACE[who];e=J['eyes'];u=(X-e)/hs;cy=q['chin'][1];yl=np.interp(u[:,2],[-.08,-.02,.012,.05],[-.055,-.055,cy-.004,cy-.030]);a=ss(-.034,.004,u[:,1]-yl);b=ss(cy-.115,cy-.050,u[:,1]);lid=p['lid'];W[:,B_['head']]=a*(1-lid);lr('lid',lid*a);W[:,B_['neck']]=(1-a)*b;W[:,B_['chest']]=(1-a)*(1-b)
    if kind=='neckcloth':ny=J['neck'][1];a=.55*ss(ny-.02,ny+.05,y);W[:,B_['neck']]=a;W[:,B_['chest']]=1-a
    if kind=='scarf':ny=J['neck'][1];a=.6*ss(ny-.035,ny+.03,y);W[:,B_['neck']]=a;W[:,B_['chest']]=1-a
    wa,ch,hi=J['waist'][1],J['chest'][1],J['hip'][1]
    if kind in('coat','trousers'):
        s1=ss(wa-.075*h/1.8,wa+.055*h/1.8,y);s2=ss(ch-.10*h/1.8,ch+.05*h/1.8,y);T=np.stack([1-s1,s1*(1-s2),s2],1)
    if kind=='coat':
        s,t,d,ax=armpos(X,J);S=np.where(L_[:,None],J['armL'],J['armR']);qn=((X-S)*np.where(L_[:,None],nrm([.90,-.43,0]),nrm([-.90,-.43,0]))).sum(1);r=k*1.;arm=ss(-.050*r,.050*r,qn)*ss(.185*r,.115*r,d)*(lambda q,g:q+(1-q)*g)(ss(.130*r,.075*r,d)*ss(J['armL'][1]-.105*r,J['armL'][1]-.03*r,y),ss(.2,.8,p['arm']));arm=np.maximum(arm,p['arm']*ss(.16,.34,t))
        fo=ss(.86,1.14,t);u=np.clip((t-.12)/.76,0,1);lr('arm',arm*(1-fo)*np.maximum(1-2*u,0));lr('hat',arm*(1-fo)*(1-np.abs(2*u-1)));lr('art',arm*(1-fo)*np.maximum(2*u-1,0));lr('elb',arm*fo);cl_=ss(.050*r,.135*r,np.abs(x))*ss(J['armL'][1]-.13*r,J['armL'][1]-.03*r,y)*.75
        b=1-arm;W[:,B_['chest']]+=b*T[:,2]*(1-cl_);lr('clav',b*T[:,2]*cl_);W[:,B_['waist']]+=b*T[:,1]
        # the skirt of a coat goes with the thighs, more in front than behind
        lo=ss(hi+.045*h/1.8,hi-.12*h/1.8,y);az=np.arctan2(np.abs(x),z);g=lo*np.interp(az,[0,.5,1.3,2.2,3.15],[.94,.97,.88,.58,.44]);l=ss(-.055*k,.055*k,x);pv=b*T[:,0];W[:,B_['hip']]+=pv*(1-g);W[:,B_['thiL']]+=pv*g*l;W[:,B_['thiR']]+=pv*g*(1-l)
    if kind=='trousers':
        g=ss(hi+.035*h/1.8,hi-.085*h/1.8,y);l=ss(-.022*k,.022*k,x);kn=J['kneL'][1];sn=ss(kn+.060*h/1.8,kn-.060*h/1.8,y+.0*z);W[:,B_['waist']]=T[:,1]+T[:,2];pv=T[:,0];W[:,B_['hip']]=pv*(1-g)
        for K,m in(('L',l),('R',1-l)):W[:,B_['thi'+K]]=pv*g*m*(1-sn);W[:,B_['kne'+K]]=pv*g*m*sn
    if kind in('coat','trousers') and len(p['I'])>3000:                                        # passed on from neighbour to neighbour, so that cloth bends and does not break
        M_=near_(p['I'],n);g_=np.maximum(np.asarray(M_.sum(1)),1)
        for _ in range(16 if kind=='coat' else 6):W=.45*W+.55*(M_@W)/g_
    # the half bones: they turn half as far, and keep elbows and knees from folding flat
    for a,b,c in HB:
        for K in 'LR':
            i,j,m=B_[a.replace('*',K)],B_[b.replace('*',K)],B_[c.replace('*',K)];w=np.minimum(W[:,i],W[:,j]);W[:,i]-=w;W[:,j]-=w;W[:,m]+=2*w
    return W/np.maximum(W.sum(1,keepdims=True),1e-9)
def four(W):ix=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,ix,1);w/=np.maximum(w.sum(1,keepdims=True),1e-9);return ix.astype(np.uint8),w.astype(np.float32)
def loose(p,who,J,k):
    """how freely the wind can move a spot, 0..1"""
    X=p['X0'];n=len(X);kind=p['kind'];h=TALL[who][0];y=X[:,1]
    if kind=='hair':
        t=p['tl']
        if who=='mother':return ss(J['neck'][1]+.12,J['neck'][1]-.16,y)*.9+.10*t**2
        return .22*t**2*ss(J['eyes'][1]+.05,J['eyes'][1]-.03,y)
    if kind=='scarf':return p['hang']*ss(J['neck'][1]-.02,J['neck'][1]-.24*h/1.67,y)
    if kind=='coat' and who in('father','mother','teen'):return (1-p['arm'])*ss(J['hip'][1]+.02,HEM[who],y)**1.5*{'mother':.62,'father':.30,'teen':.16}[who]
    return np.zeros(n)
# ---------------------------------------------------------------- baking
def bake(p):
    """fewer corners; each keeps what the fine sculpture has round it: direction, colour"""
    X,N,I=p['X'],p['N'],p['I'];p['fine']=len(I)
    if len(I)<=p['want']:return p
    im=p.get('im');im=np.ones(len(X)) if im is None else im;u,T=coarser(X,I,p['want'],im,len_w=2e-2);kd=cKDTree(X[u]);j=kd.query(X)[1];ok=(N*N[u][j]).sum(1).clip(0,1)+1e-3;n=len(u);o=dict(p)
    avg=lambda v:np.stack([np.bincount(j,ok*v[:,q],n) for q in range(v.shape[1])],1)/np.maximum(np.bincount(j,ok,n),1e-9)[:,None]
    a=nrm(avg(N));o['N']=nrm(a*.75+N[u]*.25).astype(np.float32);o['col']=avg(p['col']).astype(np.float32);o['X']=X[u];o['I']=T;o['X0']=p['X0'][u]
    for f_ in('s','t','lid','hang','arm','tl'):
        if f_ in p:o[f_]=p[f_][u]
    return o
def lod(I,X,want,im=None):u,T=coarser(X,I,want,im,len_w=2e-2);return u[T].astype(np.int32)
near_=near;FACE=FACES()
def person(who,out,log=print):
    t0=time.time();q=FACE[who];P_,J,k=dress(who);log(who,'dressed',round(time.time()-t0));P_+=headparts(who,q,J,k);fine=sum(len(p['I']) for p in P_);log(who,'fine',f'{fine:,}',round(time.time()-t0));P_=[bake(p) for p in P_];W=np.concatenate([carried(p,who,J,k) for p in P_]);ix,w=four(W);n=np.cumsum([0]+[len(p['X']) for p in P_]);X=np.concatenate([p['X'] for p in P_]);N=np.concatenate([p['N'] for p in P_]);I=np.concatenate([p['I']+n[i] for i,p in enumerate(P_)]);far=np.concatenate([lod(p['I'],p['X'],max(60,int(len(p['I'])*(.13 if p['kind']!='eyeL' and p['kind']!='eyeR' else .06))))+n[i] for i,p in enumerate(P_)])
    ao,_=open_(X,N,I,170,900,bias=.006);e=J['eyes'];hs=TALL[who][4];lo,hi=e-np.array([.17,.17,.17])*hs,e+np.array([.17,.19,.17])*hs;nr=(X[:,1]>e[1]-.15*hs)&(np.abs(X-e).max(1)<.17*hs);a2,_=open_(X,N,I,220,1000,lo,hi,bias=.0014);ao=np.where(nr,np.minimum(a2,ao+.15),ao);o0=0
    for p in P_:                                                                              # what is dark at rest must not stay black when it moves into the open
        i=slice(o0,o0+len(p['X']));o0=i.stop
        if p['kind']=='skin':u=(p['X']-e)/hs;fl=mix(.34,.60,ss(q['chin'][1]+.012,q['chin'][1]-.012,u[:,1]));ao[i]=np.maximum(ao[i],fl)
        elif p['kind'] in('coat','neckcloth','trousers','scarf'):
            pit=np.linalg.norm((np.stack([np.abs(p['X'][:,0]),p['X'][:,1],p['X'][:,2]],1)-J['armL']-np.array([.012*k,-.10*k,0]))*[1,.75,.8],axis=1);ao[i]=np.maximum(ao[i],.45 if p['kind']=='trousers' else mix(.60,.22,ss(.10*k,.19*k,pit)))
        W_=near_(p['I'],len(p['X']));k_=np.maximum(np.asarray(W_.sum(1)).ravel(),1)
        for _ in range(3 if p['kind']=='skin' else 1):ao[i]=.5*ao[i]+.5*(W_@ao[i])/k_
    out[who]=dict(X=X,N=N,I=I,far=far,col=np.concatenate([p['col'] for p in P_]),m=np.concatenate([np.full(len(p['X']),p['m']) for p in P_]),ao=ao,s=np.concatenate([p['s'] for p in P_]),t=np.concatenate([p['t'] for p in P_]),ix=ix,w=w,loose=np.concatenate([loose(p,who,J,k) for p in P_]),J=J,fine=fine,k=k,parts=[(p['kind'],int(p['m']),len(p['X']),len(p['I']),p['fine']) for p in P_],eye=np.array(q['eye'])*hs,eyr=q['eyr']*hs,open=np.array(q['open'])*hs,mouth=np.r_[np.array(q['mouth'])*hs,q['mw']*hs]);log(who,'baked',len(X),'corners',len(I),'triangles',round(time.time()-t0));return out
def shared(out):
    """one boot and one hand for everybody"""
    from model import FINGERS
    h=hand();n=len(h['X']);tone=np.ones(3);col=(1-.14*h['crease'])[:,None]*(1+np.array([.10,.02,.0])*h['nail'][:,None]);p=bake(dict(X=h['X'],N=h['N'],I=h['I'],col=col.astype(np.float32),X0=h['X'],s=h['X'][:,0]+h['X'][:,2],t=h['X'][:,1],want=4400,im=1+3*ss(.05,.09,h['X'][:,0])));X=p['X'];BJ=handjoints();W=np.zeros((len(X),len(FINGERS)+2));names=['wrist','hand']+FINGERS
    # each finger is the part of the hand that is nearest to its bones; joints share
    D=[];Tt=[]
    for f in 'IMRPT':
        d=np.full(len(X),9.);tt=np.full(len(X),-1.)
        for i in range(3):
            a,di,l=BJ[f+str(i)];hh,dd=seg(X,a,a+di*l);dd=np.linalg.norm(X-a-np.clip(hh,-.0 if i==0 else 0,1)[:,None]*di*l,axis=1);b=dd<d;d=np.where(b,dd,d);tt=np.where(b,i+np.clip(hh,-1,1.2),tt)
        r=FING[f][2] if f!='T' else THUMB[2];D.append(d/r);Tt.append(tt)
    D=np.array(D);best=D.argmin(0)
    for i in range(len(X)):
        f='IMRPT'[best[i]];t=Tt[best[i]][i];g=(ss(-.22,.16,t) if f!='T' else ss(-.10,.35,t))*ss(2.4,1.7,D[best[i],i])*(X[i,0]>(.055 if f!='T' else .0));w1=ss(.85,1.15,t);w2=ss(1.85,2.15,t);W[i,names.index(f+'0')]=g*(1-w1);W[i,names.index(f+'1')]=g*w1*(1-w2);W[i,names.index(f+'2')]=g*w1*w2;W[i,1]=1-g
    wr=ss(.012,-.022,X[:,0]);W*=(1-wr)[:,None];W[:,0]=wr;ix,w=four(W);ao,_=open_(X,p['N'],p['I'],160,700,bias=.0012);out['hand']=dict(X=X,N=p['N'],I=p['I'],far=lod(p['I'],X,560),col=p['col'],ao=ao,s=p['s'],t=p['t'],ix=ix,w=w,fine=len(h['I']),joints={a:b for a,b in BJ.items()})
    P_=[];
    for b,wn in zip(boot(),(3000,1500,1300)):n=len(b['X']);tint=np.zeros(n) if 'plain' in b else np.ones(n);P_.append(dict(bake(dict(b,s=b['X'][:,0]+b['X'][:,2],t=b['X'][:,1],X0=b['X'],want=wn)),tint=0 if 'plain' in b else 1))
    n=np.cumsum([0]+[len(p['X']) for p in P_]);X=np.concatenate([p['X'] for p in P_]);I=np.concatenate([p['I']+n[i] for i,p in enumerate(P_)]);N=np.concatenate([p['N'] for p in P_]);ao,_=open_(X,N,I,160,700,bias=.0025);toe=ss(.085,.120,X[:,2])*ss(.0,-.02,X[:,1]);leg=ss(.030,.085,X[:,1])*.6;W=np.stack([(1-toe)*(1-leg),toe,(1-toe)*leg],1);ix,w=four(np.c_[W,0*leg]);out['boot']=dict(X=X,N=N,I=I,far=np.concatenate([lod(p['I'],p['X'],int(len(p['I'])*.13))+n[i] for i,p in enumerate(P_)]),col=np.concatenate([p['col'] for p in P_]),m=np.concatenate([np.full(len(p['X']),p['m']) for p in P_]),tint=np.concatenate([np.full(len(p['X']),p['tint']) for p in P_]),ao=ao,s=np.concatenate([p['s'] for p in P_]),t=np.concatenate([p['t'] for p in P_]),ix=ix,w=w,fine=sum(p['fine'] for p in P_));return out
if __name__=='__main__':
    import pickle;f=lambda w:WORK+'baked_'+w+'.pkl';todo=sys.argv[1:] or ['shared']+WHO
    for w in todo:
        out={};shared(out) if w=='shared' else person(w,out);pickle.dump(out,open(f(w)+'.new','wb'));os.replace(f(w)+'.new',f(w))
    if all(os.path.exists(f(w)) for w in ['shared']+WHO):
        out={}
        for w in ['shared']+WHO:out.update(pickle.load(open(f(w),'rb')))
        from pack import pack;pack(out,HERE+'/family.new.npz');os.replace(HERE+'/family.new.npz',HERE+'/family.npz')
