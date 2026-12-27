"""colours of skin, eyes and brows"""
from heads import *
def paint(q,X,N,tone,hair,brow=1.,rosy=1.,seed=1,freckle=0.,stubble=0.,lipred=.4,line=None):
    """the colour of every spot of a face (linear).  tone: skin, hair: colour of the brows"""
    n=len(X);ax=np.abs(X[:,0]);x,y,z=X.T;tone=np.asarray(tone,float);c=np.tile(tone,(n,1));g=lambda p,r:np.exp(-(((np.stack([ax,y,z],1)-np.asarray(p))/np.asarray(r))**2).sum(1))
    b=fbm(X*38,3,seed);c*=(1+.10*b)[:,None];rose=np.array([1.12,.72,.66]);front=ss(.0,.03,z)
    k=.55*g(np.array(q['fat'])+[.004,.010,.02],(.021,.017,.03))+.45*g(q['tip'],(.014,.012,.02))+.25*g(q['chin'],(.02,.012,.02))
    er=np.linalg.norm((np.stack([ax,y,z],1)-np.array(q['ear']))/np.array([.022,.034,.03]),axis=1);k=k+.65*ss(1.15,.7,er)*ss(.055,.068,ax)
    k=np.clip(k*rosy*(1+.35*fbm(X*70,2,seed+5)),0,1)[:,None];c=c*(1-k)+c*rose*1.02*k
    eye=np.array(q['eye']);under=g(eye+[0,-.0105,.012],(.017,.0060,.03))+.8*g(eye+[0,.010,.010],(.018,.0055,.03));c*=(1-.18*np.clip(under,0,1))[:,None]*np.where(under[:,None]>.01,1,1);c*=1-np.clip(under,0,1)[:,None]*np.array([.0,.06,.02])
    if stubble:
        m=np.clip(g((.0,q['mouth'][1]-.012,q['chin'][2]),(.055,.036,.05))+.7*g((.045,q['mouth'][1]-.006,.03),(.02,.034,.05)),0,1)*ss(.0,.012,z+.02);c*=(1-stubble*m*(.75+.25*fbm(X*1200,1,9)))[:,None]*(1-m[:,None]*stubble*np.array([.25,.0,-.12]))
    d=lips(q).dist(X);w=.85*ss(.0013,-.0003,d)*ss(q['mw']*1.10,q['mw']*.90,ax);lip=tone*mix((.93,.70,.66),(.92,.56,.53),lipred);c=c*(1-w[:,None])+lip*w[:,None]*(1+.10*fbm(X*np.array([900,60,60]),2,3))[:,None]
    M=mouthcurve(q,41,1.02);from scipy.spatial import cKDTree;dm=cKDTree(M[:,:2]).query(X[:,:2])[0];sl=ss(.0014,.0003,dm)*ss(.03,.05,z);c*=(1-.72*sl)[:,None]
    if freckle:f=ss(.42,.75,noise(X*420,31))*np.clip(g((.026,q['tip'][1]+.008,q['tip'][2]-.018),(.026,.014,.03)),0,1);c*=(1-freckle*f)[:,None]
    nos=g(q['nos'],(.0040,.0032,.0060));c*=(1-.45*np.clip(nos*1.3,0,1))[:,None]
    # edge of the lids: wet and rosy inside, dark above
    R=eyeR(q);p=(np.stack([ax,y,z],1)-eye)@R.T;a,hu,hl=q['open'];u=np.clip(p[:,0]/a,-.999,.999);tp=hu*(1-u*u)**.6*(1+q['lean']*u);bt=-hl*(1-u*u)**.72;inz=(p[:,2]>0)&(np.linalg.norm(p,axis=1)<q['eyr']+.004);du=np.abs(p[:,1]-tp);dl=np.abs(p[:,1]-bt);side=np.abs(p[:,0])<a*1.04
    e1=np.where(inz&side,ss(.0016,.0005,du),0);c=c*(1-.75*e1[:,None]);e2=np.where(inz&side,ss(.0014,.0004,dl),0)[:,None];c=c*(1-.5*e2)+tone*np.array([1.,.52,.48])*.5*e2
    # brows, hair by hair
    B=browline(q);k=cKDTree(B[:,:3]).query(np.stack([ax,y,z],1));i=k[1];dz=(y-B[i,1]);t=i/(len(B)-1);wd=B[i,3];d=np.abs(dz)/wd;lat=ax-B[i,0];str_=fbm(np.stack([(ax*.9-y*1.1*(1-.6*t))*520,(y+ax*.35)*90,0*y],1),2,seed+11);m=ss(1.15,.35,d+.30*str_)*ss(.0125,.0095,k[0])*np.where((i==0)|(i==len(B)-1),ss(.0030,.0008,np.abs(lat)),1);m=np.clip(m*brow,0,1)[:,None];c=c*(1-m)+np.asarray(hair,float)*(1+.5*str_[:,None])*m
    if line is not None:                                                                                 # the skin under the hair
        m=line(X)[:,None]*(.86+.14*noise(np.stack([ax*400,y*60,z*400],1),6)[:,None]);c=c*(1-m)+np.asarray(hair,float)*.8*m
    return np.clip(c,.002,.9)
def browline(q,n=60):
    """middle of the brow, and how wide it is"""
    b=np.array(q['brow']);s=q.get('browy',.0);p=curve(np.array([[b[0][0]+.0125,b[0][1]+.0010+s,b[0][2]+.008],[b[1][0],b[1][1]+.0045+s,b[1][2]+.008],[b[2][0]+.0010,b[2][1]+.0015+s,b[2][2]+.008]]),n);t=np.linspace(0,1,n);w=q.get('browr',.0040)*(np.clip(t/.10,.35,1)**.6*(1-.72*ss(.45,1,t)));return np.c_[p,w]
def eyeball(q,iris,n=56,m=44):
    """a ball with a cornea.  nought is its middle, it looks ahead.  -> places, triangles, colours"""
    t=np.linspace(0,1,m)**1.35*math.pi*.62;p=np.linspace(0,2*math.pi,n,endpoint=False);T,Ph=np.meshgrid(t,p,indexing='ij');ri=q.get('irisr',.50);r=q['eyr']*(1+.050*np.exp(-(T/(ri*.86))**4));X=(np.stack([np.sin(T)*np.cos(Ph),np.sin(T)*np.sin(Ph),np.cos(T)],-1)*r[...,None]).reshape(-1,3);i,j=np.meshgrid(np.arange(m-1),np.arange(n),indexing='ij');a=i*n+j;b=i*n+(j+1)%n;I=np.stack([a,a+n,b,b,a+n,b+n],-1).reshape(-1,3)
    T,Ph=T.ravel(),Ph.ravel();iris=np.asarray(iris,float);k=T/ri;fib=.5+.5*fbm(np.stack([np.cos(Ph)*9,np.sin(Ph)*9,k*1.5],1),3,4);C=np.tile([.50,.455,.42],(len(T),1))*(1-.25*ss(1.2,2.6,k))[:,None];C=C*(1-.35*ss(1.6,3.2,k)[:,None]*np.array([0,1,1]));ic=iris*(.55+.9*fib)[:,None]*(1+1.1*ss(.2,-.8,np.sin(Ph)*k)[:,None])*(1.25-.35*k)[:,None];ic=ic*(1-.80*ss(.80,1.0,k))[:,None];w=ss(1.06,.96,k)[:,None];C=C*(1-w)+ic*w;pu=ss(.47,.40,k)[:,None];C=C*(1-pu)+.0025*pu;return X.astype(np.float32),I.astype(np.int32),np.clip(C,.002,.8)
