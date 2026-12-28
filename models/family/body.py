"""bodies and clothes, standing with the arms a little out.  x to the person's left, y up from the ground, z ahead; metres"""
from clay import *
from scipy.sparse import coo_matrix,csr_matrix
WHO=['father','mother','teen','child','smallest']
#            tall  youth fem  girth head
TALL=dict(father=(1.80,0.,0.,1.05,1.10),mother=(1.67,.05,1.,.93,1.09),teen=(1.65,.28,.35,.90,1.09),child=(1.41,.62,.45,.93,1.09),smallest=(1.15,1.,.3,1.06,1.12))
def joints(who):
    """where the joints are"""
    h,y,f,w,hs=TALL[who];m=lambda a,b:(a+(b-a)*y)*h;sx=m(.1015,.0965)*(1-.075*f);hx=m(.0530,.0500)*(1+.05*f);J={}
    J['hip']=(0,m(.530,.492),0);J['waist']=(0,m(.603,.575),-.004);J['chest']=(0,m(.700,.668),-.010*h);J['neck']=(0,m(.838,.800),-.012*h);J['head']=(0,m(.872,.838),-.004*h)
    sh=m(.8160,.7600);ua,fa=m(.168,.163),m(.146,.141);w_=who in('child','smallest');a=math.radians(52 if w_ else 47);b=math.radians(47 if w_ else 41)     # everything is sewn with the arms well out: nothing grows together under them
    d1=np.array([math.sin(a),-math.cos(a),-.02]);d2=np.array([math.sin(b),-math.cos(b),.20]);d1/=np.linalg.norm(d1);d2/=np.linalg.norm(d2)
    for s,k in((1,'L'),(-1,'R')):
        M=np.array([s,1,1]);J['clav'+k]=(s*.022*h,sh+.004*h,.010);S=np.array([s*sx,sh,-.010*h]);J['arm'+k]=S;J['elb'+k]=S+d1*M*ua;J['wri'+k]=J['elb'+k]+d2*M*fa;J['thi'+k]=(s*hx,m(.522,.485),0);J['kne'+k]=(s*(hx+m(.002,.004)),m(.282,.265),.006*h);J['ank'+k]=(s*(hx+m(.004,.008)),m(.050,.054),-.006*h);J['toe'+k]=(s*(hx+m(.014,.022)),.018*h,.070*h)
    J={k:np.array(v,float) for k,v in J.items()};e=h-.115*hs;J['eyes']=np.array([0,e,.012*h]);return J
def frame(X,up):
    """rows: along X, up, across"""
    X=nrm(X);Z=nrm(np.cross(X,nrm(up)));return np.stack([X,np.cross(Z,X),Z])
def nude(who):
    """what the clothes fall on"""
    h,y,f,w,hs=TALL[who];J=joints(who);k=h/1.80*w*(1+.13*y);c=Clay();P_=lambda a,b,t:J[a]+(J[b]-J[a])*t;z=lambda *v:tuple(v)
    ch,wa,hi,ne=J['chest'],J['waist'],J['hip'],J['neck'];sh=J['armL'][1];up=(0,0,1);wst=(1-.10*f);
    c.tube([(0,hi[1]-.045*h,0,.150*k*(1+.08*f),0,0,1,.76),(0,hi[1]+.012*h,0,.160*k*(1+.05*f),0,0,1,.74),(0,wa[1]+.01*h,.0,.142*k*wst,0,0,1,.74+.10*y),(0,ch[1]+.02*h,-.002,.160*k*(1-.06*f),0,0,1,.73),(0,sh-.030*h,-.006,.150*k*(1-.05*f),0,0,1,.68)],k=.02,n=17)
    c.tube([(-J['armL'][0]*.86,sh-.004*h,-.010*h,.050*k),(0,sh+.012*h,-.010*h,.058*k),(J['armL'][0]*.86,sh-.004*h,-.010*h,.050*k)],k=.05);c.egg((.075*k,hi[1]-.02*h,-.050*k),(.078*k,.085*k,.075*k),.03,both=True)
    if f>.8:c.egg((.068*k,ch[1]+.012*h,.092*k),(.062*k,.062*k,.055*k),.04,both=True)
    else:c.egg((.065*k,ch[1]+.035*h,.072*k),(.075*k,.055*k,.040*k),.04,both=True)
    c.tube([(0,sh+.0*h,-.012*h,.062*k),(0,ne[1]+.03*h,-.008*h,.054*k)],k=.04)
    for s in 'LR':
        S,E,W=J['arm'+s],J['elb'+s],J['wri'+s];c.tube([(*S,.055*k),(*(S+(E-S)*.4),.046*k),(*E,.038*k),(*(E+(W-E)*.35),.039*k),(*W,.027*k)],k=.03,n=17)
        H,K,N=J['thi'+s],J['kne'+s],J['ank'+s];u=1-.17*y;c.tube([(*H,.086*k*u),(*(H+(K-H)*.45),.073*k*u),(*K,.055*k),(*(K+(N-K)*.32+np.array([0,0,-.012*k])),.054*k),(*N,.036*k)],k=.03,n=17)
    return c,J,k
# ---------------------------------------------------------------- cloth
def quadnet(c,lo,hi,h):
    """the same net as clay's, but as quads"""
    F=c.field(lo,hi,h);cnt=np.zeros(2,np.int32);L.net(P(F.F),P(F.n),P(F.lo),F_(h),3,P(cnt));X=np.empty((cnt[0],3),np.float32);Q=np.empty((cnt[1],4),np.int32);L.net_get(P(X),P(Q));N=F.grad(X);I=tris(Q,X);f=np.cross(X[I[:,1]]-X[I[:,0]],X[I[:,2]]-X[I[:,0]])
    if (f*N[I[:,0]]).sum()<0:Q=Q[:,::-1].copy()
    return X,Q
def keep(X,Q,m):Q=Q[m[Q].all(1)];u=np.unique(Q);ix=np.full(len(X),-1);ix[u]=np.arange(len(u));return X[u],ix[Q]
def biggest(X,Q):
    from scipy.sparse.csgraph import connected_components as cc
    n=len(X);e=np.concatenate([Q[:,[i,(i+1)%Q.shape[1]]] for i in range(Q.shape[1])]);g=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n));k=cc(g,directed=False)[1];return keep(X,Q,k==np.bincount(k).argmax())
def edges(Q):
    n=Q.shape[1];e=np.concatenate([Q[:,[i,(i+1)%n]] for i in range(n)]);k=np.sort(e,1);u,ix,c=np.unique(k,axis=0,return_index=True,return_counts=True);return u,e[ix[c==1]]
def near(Q,n):
    e=np.concatenate([Q[:,[i,(i+1)%Q.shape[1]]] for i in range(Q.shape[1])]);W=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();W.data[:]=1;return W
def tidyhem(X,Q,k=14):
    """cut edges smoothed along themselves, so that a hem is a line and not a saw"""
    u,b=edges(Q);n=len(X);M=coo_matrix((np.ones(len(b)*2),(np.r_[b[:,0],b[:,1]],np.r_[b[:,1],b[:,0]])),shape=(n,n)).tocsr();g=np.asarray(M.sum(1)).ravel();on=g>0;X=X.astype(float).copy()
    for _ in range(k):X[on]=.35*X[on]+.65*(M@X)[on]/g[on,None]
    W=near(Q,n);d=np.where(on,0,9)
    for j in range(3):d=np.minimum(d,np.where((W@(d<=j).astype(float))>0,j+1,9))
    for _ in range(3):q=(W@X)/np.asarray(W.sum(1));m=(d>0)&(d<3);X[m]=.5*X[m]+.5*q[m]
    return X.astype(np.float32),on
def drape(X,Q,body,pin,grow,thick=.006,fric=.35,steps=260,iters=14,blow=None,bend=.16,shear=.35,seed=3,damp=.985):
    """X,Q the garment as cut.  grow(middle,direction): how much longer each thread is than that"""
    a,b,c,d=Q.T;E=np.concatenate([np.stack(x,1) for x in((a,b),(b,c),(c,d),(d,a))]);E=np.unique(np.sort(E,1),axis=0);D=np.concatenate([np.stack([a,c],1),np.stack([b,d],1)]);n=len(X);M=near(Q,n);M2=(M@M).tocoo();m=(M2.row<M2.col)&(M2.data<1.5);B=np.stack([M2.row[m],M2.col[m]],1);C=np.concatenate([E,D,B]);st=np.r_[np.full(len(E),.95),np.full(len(D),shear),np.full(len(B),bend)].astype(np.float32);v=X[C[:,1]]-X[C[:,0]];l=np.linalg.norm(v,axis=1);rest=l*grow((X[C[:,0]]+X[C[:,1]])/2,v/np.maximum(l,1e-9)[:,None])
    r=np.random.default_rng(seed);o=r.permutation(len(C));C,st,rest=np.ascontiguousarray(C[o].astype(np.int32)),st[o].copy(),rest[o].astype(np.float32);x=np.ascontiguousarray((X+.0012*r.normal(size=X.shape)).astype(np.float32));w=np.where(pin,0,1).astype(np.float32);x[pin]=X[pin];bl=np.zeros_like(x) if blow is None else np.ascontiguousarray(blow(X).astype(np.float32));th=np.ascontiguousarray(np.broadcast_to(np.asarray(thick,np.float32),n)).copy();g=A(0,-9.8,0)
    L.fall(n,P(x),P(w),len(C),P(C),P(rest),P(st),P(body.F),P(body.n),P(body.lo),F_(body.h),P(th),F_(fric),F_(1/120),steps,iters,F_(damp),P(g),P(bl),90);return x
def finer(X,Q,k=1,extra=()):
    """every quad becomes four, and the net rounder (Catmull and Clark).  extra: arrays that go along"""
    for _ in range(k):
        n=len(X);m=Q.shape[1];e=np.concatenate([Q[:,[i,(i+1)%m]] for i in range(m)]);ks=np.sort(e,1);u,inv,cnt=np.unique(ks,axis=0,return_inverse=True,return_counts=True);inv=inv.ravel();f=len(Q);fid=np.tile(np.arange(f),m);Z=np.c_[X,*[np.asarray(a).reshape(n,-1) for a in extra]].astype(float);FP=Z[Q].mean(1);EM=(Z[u[:,0]]+Z[u[:,1]])/2;S=np.zeros_like(EM);np.add.at(S,inv,FP[fid]);bd=cnt==1;EP=np.where(bd[:,None],EM,(EM*2+S)/4)
        val=np.bincount(u.ravel(),minlength=n);bv=np.zeros(n,bool);bv[u[bd].ravel()]=True;Fs=np.zeros_like(Z);np.add.at(Fs,Q.ravel(),np.repeat(FP,m,0));fc=np.bincount(Q.ravel(),minlength=n);Es=np.zeros_like(Z);np.add.at(Es,u[:,0],EM);np.add.at(Es,u[:,1],EM);v=np.maximum(val,1)[:,None];VP=(Fs/np.maximum(fc,1)[:,None]+2*Es/v+(v-3)*Z)/v
        Bs=np.zeros_like(Z);ub=u[bd];np.add.at(Bs,ub[:,0],Z[ub[:,1]]);np.add.at(Bs,ub[:,1],Z[ub[:,0]]);VP[bv]=.75*Z[bv]+.125*Bs[bv];O=np.concatenate([VP,EP,FP]);E_=inv.reshape(m,f).T+n;c=np.arange(f)+n+len(u);Q=np.concatenate([np.stack([Q[:,i],E_[:,i],c,E_[:,i-1]],1) for i in range(m)]);X=O[:,:3];j=3;ex=[]
        for a in extra:w=np.asarray(a).reshape(n,-1).shape[1];ex.append(O[:,j:j+w]);j+=w
        extra=ex
    return (X,Q,*[e if e.shape[1]>1 else e[:,0] for e in extra])
def seam(d,w=.0022,deep=.0022):
    """a stitched line: a groove, the cloth swelling a little beside it"""
    return -deep*np.exp(-(d/w)**2)+.45*deep*np.exp(-((np.abs(d)-w*2.6)/(w*1.6))**2)
def rim(X,N,I):
    """the cut edge of a net: its corners, who is beside whom, and there: outwards, along, inwards; smoothed along the edge"""
    e=np.concatenate([I[:,[i,(i+1)%3]] for i in range(3)]);k=np.sort(e,1);u,ix,c=np.unique(k,axis=0,return_index=True,return_counts=True);b=e[ix[c==1]];vs=np.unique(b);n=len(X);id_=np.full(n,-1);id_[vs]=np.arange(len(vs));bi=id_[b];m=len(vs);Mb=coo_matrix((np.ones(len(b)*2),(np.r_[bi[:,0],bi[:,1]],np.r_[bi[:,1],bi[:,0]])),shape=(m,m)).tocsr();v=nrm(X[b[:,1]]-X[b[:,0]]);T=np.zeros((m,3));np.add.at(T,bi[:,0],v);np.add.at(T,bi[:,1],v);nn=N[vs].astype(float)
    for _ in range(14):T=nrm(T+Mb@T);nn=nrm(nn+Mb@nn)
    f=X[I].mean(1);inw=np.zeros((n,3))
    for j in range(3):
        for q in range(3):inw[:,q]+=np.bincount(I[:,j],f[:,q]-X[I[:,j],q],n)
    d=nrm(np.cross(nn,T));d=d*(1 if (d*inw[vs]).sum()>0 else -1);return vs,b,bi,Mb,nn,d
def evenhem(X,I,k=30,rings=6):
    """a cut edge made even: smoothed along itself, and the cloth beside it goes along, less and less"""
    n=len(X);X=X.astype(float);vs,b,bi,Mb,nn,d=rim(X,normals(X,I),I);p=X[vs].copy();g=np.maximum(np.asarray(Mb.sum(1)),1)
    for _ in range(k):p=.4*p+.6*(Mb@p)/g
    D=np.zeros((n,3));D[vs]=p-X[vs];W=near(I,n);on=np.zeros(n,bool);on[vs]=True
    for j in range(rings):w=np.asarray(W@on.astype(float)).ravel();new=(w>0)&~on;D[new]=((W@(D*on[:,None]))[new]/w[new,None])*(1-1/(rings-j+1));on|=new
    return (X+D).astype(np.float32)
LIPROWS=6
def lip(X,N,I,deep=.004,up=.016):
    """cloth is thick: its cut edges are rolled in"""
    vs,b,bi,Mb,nn,d=rim(X,N,I);n=len(X);r=deep/2;m=len(vs);P0=X[vs];rows=[P0-nn*r+r*(math.cos(a)*nn-math.sin(a)*d) for a in(.8,1.6,2.4,3.14159)]+[P0-nn*deep*1.05+d*up*.35,P0-nn*deep*1.2+d*up];X2=np.concatenate([X]+rows);prev=vs;T_=[I]
    for j in range(len(rows)):
        cur=n+j*m+np.arange(m);a,q=(b[:,0],b[:,1]) if j==0 else (prev[bi[:,0]],prev[bi[:,1]]);a1,q1=cur[bi[:,0]],cur[bi[:,1]];T_+=[np.stack([a,a1,q],1),np.stack([q,a1,q1],1)];prev=cur
    return X2.astype(np.float32),np.concatenate(T_).astype(np.int32),np.r_[np.arange(n),np.tile(vs,len(rows))]
def inside(cc,n,f):
    """what is turned in is darker"""
    m=(len(cc)-n)//LIPROWS;cc[n+4*m:]*=f;return cc
seg=lambda p,a,b:(lambda h:(h,np.linalg.norm(p-a-h[:,None]*(b-a),axis=1)))(((p-a)@(b-a))/float((b-a)@(b-a)))
def armpos(X,J):
    """which arm a spot belongs to and how far down it is: 0 shoulder, 1 elbow, 2 wrist; how far from the bone; which way the bone runs"""
    s=np.where(X[:,0]>0,1,-1);o=[]
    for k in 'LR':
        a,b,c=J['arm'+k],J['elb'+k],J['wri'+k];u,v=nrm(b-a),nrm(c-b);m=nrm(u+v);ha=(X-a)@u;hb=(X-b)@m;hc=(X-c)@v;low=hb>0;t=np.where(low,1+hb/np.maximum(hb-hc,1e-3),ha/np.maximum(ha-hb,1e-3));t=np.where(low&(hc>0),2+hc/np.linalg.norm(c-b),t);t=np.where((~low)&(ha<0),ha/np.linalg.norm(b-a),t);h1,d1=seg(X,a,b);h2,d2=seg(X,b,c);o.append((t,np.where(low,d2,d1),np.where(low[:,None],v,u)))
    L_=s>0;return s,np.where(L_,o[0][0],o[1][0]),np.where(L_,o[0][1],o[1][1]),np.where(L_[:,None],o[0][2],o[1][2])
def armround(X,J):
    """the way round the arm: 0 ahead, a quarter turn is outwards"""
    s,t,d,ax=armpos(X,J);S=np.where((s>0)[:,None],J['armL'],J['armR']);E=np.where((s>0)[:,None],J['elbL'],J['elbR']);o=np.where((t<1)[:,None],S,E);q=X-o;q=q-ax*(q*ax).sum(1,keepdims=True);f=np.array([0,0,1.])-ax*ax[:,2:3];f=nrm(f);w=np.cross(ax,f)*s[:,None];return np.arctan2((q*w).sum(1),(q*f).sum(1))
hills=lambda p,k=.75:2*np.abs(np.sin(np.pi*p))**k-1                                           # cloth: round hills, sharp valleys
