"""THE FAMILY, sculpted from nothing but arithmetic and baked onto a light net.    python3 sculpt.py [who ...]   -> family.npz
   heads.py skin.py hair.py body.py clothes.py say what everybody looks like, clay.py and sculpt.cpp are the hands"""
import sys,time,pickle;from hair import *;from clothes import *;import clothes
from model import BONES,AT,LT,FINGERS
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
    C=COL[who];o=[];h=TALL[who][0];X,Q,X0,J,k,g=trousers(who);p=dict(jeans(who,X,Q,X0,J,k,C['trs']),want=10500)
    if who=='mother':                                                                          # under a long coat nobody needs the upper half: it could only look through
        f_=p['X0'][p['I']][:,:,1].max(1)<.80;u,T_=np.unique(p['I'][f_],return_inverse=True);p['I']=T_.reshape(-1,3).astype(np.int32)
        for a in('X','N','col','s','t','X0','lip'):p[a]=p[a][u]
    o.append(p)
    if who=='father':X,Q,X0,J,k=coat(who,trous=g,ease=1.30,flare=1.10);P_=wool(who,X,Q,X0,J,k,C['coat'],open_x=-.045,buttons=(.965,1.075,1.185,1.295),bx=-.022,pockets=(.112,.955,.062,.016,.30),fold=dict(skirt=(7,.0055),sleeve=.007,buckle=.0045));o+=P_;o.append(collar(who,P_[0]['X'],P_[0]['N'],J,k,C['coat'],stand=.040,leaf=.066,point=.045));o.append(roll(who,J,k,C['neck']))
    if who=='mother':X,Q,X0,J,k=coat(who,trous=g,flare=1.44,waist=.80,ease=1.15,gx=(1.0,1.10),sleeves=(.078,.066,.060),blow=.5);P_=wool(who,X,Q,X0,J,k,C['coat'],open_x=.030,buttons=(.86,.97,1.17,1.265),bx=.010,pockets=(.105,.885,.058,.012,.42),belt=(J['waist'][1]+.042,.021),fold=dict(skirt=(9,.0060),sleeve=.006,buckle=.004));o+=P_;o.append(collar(who,P_[0]['X'],P_[0]['N'],J,k,C['coat'],stand=.034,leaf=.075,point=.035));o.append(scarf(who,J,k,C['scarf'],P_[0]['X'],P_[0]['N'],end=.25))
    if who=='teen':X,Q,X0,J,k=coat(who,trous=g,ease=1.45,flare=1.06,sleeves=(.084,.074,.062),gx=(1.0,1.03),gs=(1.01,1.05));P_=wool(who,X,Q,X0,J,k,C['coat'],open_x=-.030,pockets=(.112,.905,.062,.020,.0),big=.13,yoke=True,vent=False,buttons=(.80,.90,1.00,1.10,1.20),bx=-.012,belt=(J['waist'][1]-.015,.010),fold=dict(skirt=(7,.004),sleeve=.007,buckle=.005));o+=P_;o.append(hood(who,J,k,C['coat']));o.append(roll(who,J,k,C['neck'],r=.056))
    if who in('child','smallest'):P_,J,k=puffer(who,C['coat'],rows=.066 if who=='child' else .072);o+=P_
    if who=='child':o.append(scarf(who,J,k,C['scarf'],P_[0]['X'],P_[0]['N'],end=.19,side=-1,seed=5))
    for p in o:                                                                                # hems, elbows and the hollows of the knees keep more corners: there cloth bends
        if len(p['I'])>200000 and p['kind'] in('coat','trousers'):
            n=len(p['X']);e=np.concatenate([p['I'][:,[0,1]],p['I'][:,[1,2]],p['I'][:,[2,0]]]);l=np.asarray(p['lip'])>.5;d=cKDTree(p['X'][l]).query(p['X'])[0];im=1+12*ss(.013,.004,d)*(1-.5*l);y=p['X0'][:,1]
            if p['kind']=='trousers':im+=np.exp(-((y-J['kneL'][1])/(.075*h))**2)*(3+6*ss(.02,-.04,p['X0'][:,2]))
            else:t=armpos(p['X0'],J)[1];im+=4*p['arm']*np.exp(-((t-1)/.22)**2)
            p['im']=im
        if 'want' not in p:p['want']={'scarf':8000}.get(p['kind'],25000 if p['kind']=='coat' and len(p['I'])>200000 else 900 if p['kind']=='coat' else 5500)
    return o,J,k
# ---------------------------------------------------------------- which bones carry what
def stations(t,at):
    """a sleeve or a trouser leg hangs on a row of small bones along its middle: each spot on the two next to it.  t: 0 the first joint, 1 the bend, 2 the end"""
    at=np.array(at);t=np.clip(t,at[0],at[-1]);i=np.clip(np.searchsorted(at,t,'right')-1,0,len(at)-2);f=(t-at[i])/(at[i+1]-at[i]);W=np.zeros((len(t),len(at)));r=np.arange(len(t));W[r,i]=1-f;W[r,i+1]+=f;return W
def legpos(X,J,k):
    a,b,c=[J[q+k] for q in('thi','kne','ank')];ha=(a[1]-X[:,1])/(a[1]-b[1]);hc=1+(b[1]-X[:,1])/(b[1]-c[1]);return np.where(ha<1,ha,hc)
def carried(p,who,J,k):
    """-> (n, bones) how much"""
    kind=p['kind'];X=p['X' if kind in('coat','trousers') else 'X0'].astype(float);n=len(X);W=np.zeros((n,len(BONES)));h=TALL[who][0];hs=TALL[who][4];x,y,z=X.T;L_=x>0;u=h/1.8
    def lr(name,w):W[:,B_[name+'L']]+=w*L_;W[:,B_[name+'R']]+=w*~L_
    if kind in('hat','eyeL','eyeR') or kind=='hair' and who!='mother':W[:,B_[{'eyeL':'eyeL','eyeR':'eyeR'}.get(kind,'head')]]=1
    if kind=='hair' and who=='mother':ny=J['neck'][1];a=ss(ny-.02,ny+.10,y);W[:,B_['head']]=a;b=ss(ny-.13,ny-.0,y);W[:,B_['neck']]=(1-a)*b;W[:,B_['chest']]=(1-a)*(1-b)
    if kind=='skin':
        q=FACE[who];e=J['eyes'];v=(X-e)/hs;cy=q['chin'][1];yl=np.interp(v[:,2],[-.08,-.02,.012,.05],[-.055,-.055,cy-.004,cy-.030]);a=ss(-.034,.004,v[:,1]-yl);b=ss(cy-.115,cy-.050,v[:,1]);lid=p['lid'];W[:,B_['head']]=a*(1-lid);lr('lid',lid*a);W[:,B_['neck']]=(1-a)*b;W[:,B_['chest']]=(1-a)*(1-b)
    if kind=='neckcloth':ny=J['neck'][1];a=.55*ss(ny-.02,ny+.05,y);W[:,B_['neck']]=a;W[:,B_['chest']]=1-a
    if kind=='scarf':ny=J['neck'][1];a=.6*ss(ny-.035,ny+.03,y);W[:,B_['neck']]=a;W[:,B_['chest']]=1-a
    wa,ch,hi=J['waist'][1],J['chest'][1],J['hip'][1]
    if kind in('coat','trousers'):
        s1=ss(wa-.075*u,wa+.055*u,y);s2=ss(ch-.10*u,ch+.05*u,y);T=np.stack([1-s1,s1*(1-s2),s2],1);side=ss(-.055*k,.055*k,x) if kind=='coat' else ss(-.022*k,.022*k,x);leg=side[:,None]*0
        LS=[stations(legpos(X,J,K),LT) for K in 'LR'];AS=stations(armpos(X,J)[1],AT)
        def halves(a,b,half):                                                                  # a turn between two turns, where two parts meet
            m=np.minimum(W[:,a].sum(1),W[:,b].sum(1))
            for q in(a,b):t=W[:,q].sum(1);W[:,q]*=(1-m/np.maximum(t,1e-9))[:,None]
            W[:,half]+=2*m
        legs={K:[B_[f'l{i}{K}'] for i in range(len(LT))] for K in 'LR'};arms={K:[B_[f'a{i}{K}'] for i in range(len(AT))] for K in 'LR'}
    if kind=='coat':
        s,t,d,ax=armpos(X,J);S=np.where(L_[:,None],J['armL'],J['armR']);qn=((X-S)*np.where(L_[:,None],nrm([.90,-.43,0]),nrm([-.90,-.43,0]))).sum(1);r=k;arm=ss(-.050*r,.050*r,qn)*ss(.200*r,.125*r,d)*(lambda q,g:q+(1-q)*g)(ss(.130*r,.075*r,d)*ss(J['armL'][1]-.105*r,J['armL'][1]-.03*r,y),ss(.2,.8,p['arm']));arm=np.maximum(arm,p['arm']*ss(.16,.34,t))
        cl_=ss(.050*r,.135*r,np.abs(x))*ss(J['armL'][1]-.13*r,J['armL'][1]-.03*r,y)*.75
        for K,on in(('L',L_),('R',~L_)):W[:,arms[K]]=(arm*on)[:,None]*AS
        b=1-arm;W[:,B_['chest']]+=b*T[:,2]*(1-cl_);lr('clav',b*T[:,2]*cl_);W[:,B_['waist']]+=b*T[:,1]
        lo=ss(hi+.045*u,hi-.12*u,y);az=np.arctan2(np.abs(x),z);g=lo*np.interp(az,[0,.5,1.3,2.2,3.15],[.94,.97,.88,.58,.44]);pv=b*T[:,0];W[:,B_['hip']]+=pv*(1-g)       # the skirt of a coat goes with the thighs, more in front than behind (famcloth.py then lets it hang)
        for K,m in(('L',side),('R',1-side)):W[:,legs[K]]+=(pv*g*m)[:,None]*LS['LR'.index(K)]
    if kind=='trousers':
        g=ss(hi+.035*u,hi-.095*u,y-.25*z);W[:,B_['waist']]=T[:,1]+T[:,2];pv=T[:,0];W[:,B_['hip']]=pv*(1-g)
        for K,m in(('L',side),('R',1-side)):W[:,legs[K]]=(pv*g*m)[:,None]*LS['LR'.index(K)]
    if kind in('coat','trousers') and len(p['I'])>3000:                                        # passed on from neighbour to neighbour, so that cloth bends and does not break
        M_=near_(p['I'],n);g_=np.maximum(np.asarray(M_.sum(1)),1)
        for _ in range(12 if kind=='coat' else 6):W=.45*W+.55*(M_@W)/g_
    if kind in('coat','trousers'):
        for K in 'LR':
            halves([B_['hip']],legs[K][:3],B_['hth'+K])
            if kind=='coat':halves([B_['chest'],B_['clav'+K]],arms[K][:4],B_['hsh'+K])
    return W/np.maximum(W.sum(1,keepdims=True),1e-9)
NW=6
def few(W):ix=np.argsort(-W,1)[:,:NW];w=np.take_along_axis(W,ix,1);w/=np.maximum(w.sum(1,keepdims=True),1e-9);return ix.astype(np.uint8),w.astype(np.float32)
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
    for f_ in('s','t','lid','hang','arm','tl','lip'):
        if f_ in p:o[f_]=p[f_][u]
    return o
def tuck(p,J):
    """the cloth turned in at a hem stays inside, also after the corners have become fewer"""
    if 'lip' not in p:return p
    X=p['X'].astype(float).copy();X1=X.copy();ax=armpos(X,J)[3].astype(float) if p['kind']=='coat' else X*0+[0,1.,0];ax=np.where((p['arm'] if 'arm' in p else X[:,0]*0)[:,None]>.5,ax,[0,1.,0]);I=p['I'];l=np.asarray(p['lip'])>.5;inn=l[I].any(1);out=I[~inn];T=I[inn]
    if not len(T):return p
    c=X[out].mean(1);n=nrm(np.cross(X[out[:,1]]-X[out[:,0]],X[out[:,2]]-X[out[:,0]]));n*=np.sign((n*p['N'][out].mean(1)).sum(1))[:,None];S=np.concatenate([c,X[out[:,0]]*.6+c*.4,X[out[:,1]]*.6+c*.4,X[out[:,2]]*.6+c*.4]);n=np.concatenate([n]*4);kd=cKDTree(S);B=np.array([[1,1,1],[1,1,0],[0,1,1],[1,0,1],[2,1,1],[1,2,1],[1,1,2]],float);B/=B.sum(1,keepdims=True);free=np.zeros(len(X),bool);free[T.ravel()]=True;free&=l;edge=cKDTree(X[out].reshape(-1,3)).query(X)[0]<.0012;worst=0
    for k in range(40):
        q=np.einsum('bk,tkc->tbc',B,X[T]);d,j=kd.query(q.reshape(-1,3));v=((q.reshape(-1,3)-S[j])*n[j]).sum(1);u=np.where(d<.012,np.maximum(v+.0030,0),0).reshape(len(T),-1);worst=u.max()
        if worst<5e-4:break
        i=u.argmax(1);D=-n[j].reshape(len(T),-1,3)[np.arange(len(T)),i]*(u.max(1)*.7)[:,None];M=np.zeros_like(X);w=np.zeros(len(X))
        for a in range(3):np.add.at(M,T[:,a],D*u.max(1)[:,None]);np.add.at(w,T[:,a],u.max(1))
        m=free&~edge&(w>0);M[m]/=w[m][:,None];M-=ax*(M*ax).sum(1,keepdims=True);X[m]+=M[m];v=X-X1;L=np.linalg.norm(v,axis=1,keepdims=True);X=X1+v*np.minimum(1,.011/np.maximum(L,1e-9))                # inwards only, never down
    return dict(p,X=X.astype(np.float32))
def lod(I,X,want,im=None):u,T=coarser(X,I,want,im,len_w=2e-2);return u[T].astype(np.int32)
near_=near;FACE=FACES()
def cage(p,want=1900):
    """an even, coarse net over a coat: what is reckoned when it hangs (famcloth.py)"""
    I=p['I'][(p['lip'][p['I']]<.5).all(1)];u0,I=np.unique(I,return_inverse=True);I=I.reshape(-1,3);u,T=coarser(p['X'][u0],I,want,None,len_w=.6);j=u0[u];return dict(X=p['X'][j],N=p['N'][j],I=T,X0=p['X0'][j],arm=p['arm'][j],kind='coat')
def pieces(who,what,log=print):
    """'body': the clothes.  'head': everything above the collar.  each fine piece is baked and kept by itself, so that one can be made again without the other"""
    t0=time.time();f=WORK+what+'_'+who+'.pkl'
    if what=='body':P_,J,k=dress(who)
    else:J=joints(who);h,y,_,w,_=TALL[who];P_=headparts(who,FACE[who],J,h/1.80*w*(1+.13*y))
    P_=[bake(p) for p in P_]
    if what=='body':
        for p in P_:
            if 'lip' in p and p['kind']=='coat':p['cage']=cage(p)
    pickle.dump([{a:b for a,b in p.items() if a!='im'} for p in P_],open(f+'.new','wb'));os.replace(f+'.new',f);log(who,what,f"{sum(p['fine'] for p in P_):,} fine triangles,",sum(len(p['I']) for p in P_),'kept',round(time.time()-t0),'s',flush=True)
def person(who,out,log=print):
    """clothes and head put together: which bones carry what, and how open every spot is"""
    t0=time.time();q=FACE[who];J=joints(who);h,y,_,w_,_=TALL[who];k=h/1.80*w_*(1+.13*y);P_=[p for a in('body','head') for p in pickle.load(open(WORK+a+'_'+who+'.pkl','rb'))];P_=[tuck(p,J) for p in P_]
    W=np.concatenate([carried(p,who,J,k) for p in P_]);ix,w=few(W);n=np.cumsum([0]+[len(p['X']) for p in P_]);X=np.concatenate([p['X'] for p in P_]);N=np.concatenate([p['N'] for p in P_]);I=np.concatenate([p['I']+n[i] for i,p in enumerate(P_)]);far=np.concatenate([lod(p['I'],p['X'],max(60,int(len(p['I'])*(.13 if p['kind']!='eyeL' and p['kind']!='eyeR' else .06))))+n[i] for i,p in enumerate(P_)])
    ao,_=open_(X,N,I,170,900,bias=.006);e=J['eyes'];hs=TALL[who][4];lo,hi=e-np.array([.17,.17,.17])*hs,e+np.array([.17,.19,.17])*hs;nr=(X[:,1]>e[1]-.15*hs)&(np.abs(X-e).max(1)<.17*hs);a2,_=open_(X,N,I,220,1000,lo,hi,bias=.0014);ao=np.where(nr,np.minimum(a2,ao+.15),ao);o0=0
    for p in P_:                                                                              # what is dark at rest must not stay black when it moves into the open
        i=slice(o0,o0+len(p['X']));o0=i.stop
        if p['kind']=='skin':v=(p['X']-e)/hs;fl=mix(.34,.60,ss(q['chin'][1]+.012,q['chin'][1]-.012,v[:,1]));ao[i]=np.maximum(ao[i],fl)
        elif p['kind'] in('coat','neckcloth','trousers','scarf'):
            pit=np.linalg.norm((np.stack([np.abs(p['X'][:,0]),p['X'][:,1],p['X'][:,2]],1)-J['armL']-np.array([.012*k,-.10*k,0]))*[1,.75,.8],axis=1);a=ss(h*.53,h*.42,p['X'][:,1])*(np.abs(p['X'][:,0])<.05*h);ao[i]=np.maximum(ao[i],mix(.42,.55,a) if p['kind']=='trousers' else mix(.60,.24,ss(.10*k,.19*k,pit)))
        W_=near_(p['I'],len(p['X']));k_=np.maximum(np.asarray(W_.sum(1)).ravel(),1)
        for _ in range(3 if p['kind'] in('skin','trousers') else 1):ao[i]=.5*ao[i]+.5*(W_@ao[i])/k_
    kd=['skin','hair','eyeL','eyeR','hat','neckcloth','scarf','coat','trousers'];tag=np.concatenate([np.full(len(p['X']),kd.index(p['kind'])) for p in P_])
    out[who]=dict(X=X,N=N,I=I,far=far,col=np.concatenate([p['col'] for p in P_]),m=np.concatenate([np.full(len(p['X']),p['m']) for p in P_]),tint=tag,ao=ao,s=np.concatenate([p['s'] for p in P_]),t=np.concatenate([p['t'] for p in P_]),ix=ix,w=w,loose=np.concatenate([loose(p,who,J,k) for p in P_]),J=J,fine=sum(p['fine'] for p in P_),k=k,parts=[(p['kind'],int(p['m']),len(p['X']),len(p['I']),p['fine']) for p in P_],eye=np.array(q['eye'])*hs,eyr=q['eyr']*hs,open=np.array(q['open'])*hs,mouth=np.r_[np.array(q['mouth'])*hs,q['mw']*hs])
    c=next(p['cage'] for p in P_ if 'cage' in p);n=len(c['X']);ix,w=few(carried(c,who,J,k));out['cage_'+who]=dict(X=c['X'],N=c['N'],I=c['I'],far=c['I'][:1],col=np.zeros((n,3)),ao=c['arm'],s=np.zeros(n),t=np.zeros(n),ix=ix,w=w,fine=0);log(who,'together',len(X),'corners',len(I),'triangles; net for the coat',n,round(time.time()-t0),'s',flush=True);return out
def shared(out):
    """one boot and one mitten for everybody"""
    h=mitten();p=bake(dict(h,want=5200,im=np.ones(len(h['X']))));kd=cKDTree(h['X']);j=kd.query(p['X'])[1];ix,w=few(h['W'][j]);ao,_=open_(p['X'],p['N'],p['I'],160,700,bias=.0014);out['mitten']=dict(X=p['X'],N=p['N'],I=p['I'],far=lod(p['I'],p['X'],640),col=p['col'],m=np.full(len(j),KNIT),tint=np.round(h['tint'][j]),ao=np.maximum(ao,.4),s=p['s'],t=p['t'],ix=ix,w=w,fine=len(h['I']),joints=handjoints())
    P_=[]
    for b,wn in zip(boot(),(3000,1500,1300)):n=len(b['X']);tint=np.zeros(n) if 'plain' in b else np.ones(n);P_.append(dict(bake(dict(b,s=b['X'][:,0]+b['X'][:,2],t=b['X'][:,1],X0=b['X'],want=wn)),tint=0 if 'plain' in b else 1))
    n=np.cumsum([0]+[len(p['X']) for p in P_]);X=np.concatenate([p['X'] for p in P_]);I=np.concatenate([p['I']+n[i] for i,p in enumerate(P_)]);N=np.concatenate([p['N'] for p in P_]);ao,_=open_(X,N,I,160,700,bias=.0025);toe=ss(.085,.120,X[:,2])*ss(.0,-.02,X[:,1]);leg=ss(.030,.085,X[:,1])*.6;W=np.stack([(1-toe)*(1-leg),toe,(1-toe)*leg],1);ix,w=few(np.c_[W,*[0*leg]*3]);out['boot']=dict(X=X,N=N,I=I,far=np.concatenate([lod(p['I'],p['X'],int(len(p['I'])*.13))+n[i] for i,p in enumerate(P_)]),col=np.concatenate([p['col'] for p in P_]),m=np.concatenate([np.full(len(p['X']),p['m']) for p in P_]),tint=np.concatenate([np.full(len(p['X']),p['tint']) for p in P_]),ao=ao,s=np.concatenate([p['s'] for p in P_]),t=np.concatenate([p['t'] for p in P_]),ix=ix,w=w,fine=sum(p['fine'] for p in P_));return out
if __name__=='__main__':
    # python3 sculpt.py                    everything, about 8 minutes
    # python3 sculpt.py body father teen   only their clothes;   head mother   only her head;   join   only put the pieces together again (seconds)
    a=sys.argv[1:];what=[q for q in a if q in('body','head','join','boots')];who=[w for w in a if w in WHO] or WHO
    for w in who:
        for q in('body','head'):
            if not a or q in what:pieces(w,q)
    if not a or 'boots' in what:o=shared({});pickle.dump(o,open(WORK+'shared.pkl','wb'))
    if (not a or 'join' in what) and all(os.path.exists(WORK+f'{q}_{w}.pkl') for w in WHO for q in('body','head')) and os.path.exists(WORK+'shared.pkl'):
        from pack import pack;out=pickle.load(open(WORK+'shared.pkl','rb'))
        for w in WHO:person(w,out)
        pack(out,HERE+'/family.new.npz');os.replace(HERE+'/family.new.npz',HERE+'/family.npz')
