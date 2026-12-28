"""what a face can do: smooth fields that move the spots of a head.   rest is a closed mouth with a quiet smile
   open    the lips let go of each other      jaw    the chin goes down        smile   corners up, cheeks up
   round   small pursed lips, a little ahead  puff   full cheeks               low     the lower lids come up (what makes a smile true)
   brow    brows up                           inner  their inner ends up: tenderness, asking"""
from face_shape import *
NAMES=['open','jaw','smile','round','puff','low','brow','inner']
def near_mouth(q,X):
    ax=np.abs(X[:,0]);dy=X[:,1]-mouthy(q,X[:,0]);mz=np.interp(ax,q['_mx'],q['_mz']);g=gap(q,X[:,0]);s=np.clip(dy/np.maximum(g*.9,.00035),-1,1);return ax,dy,mz,g,s,ax/q['mw']
def closed(q,X):
    """how the lips come together"""
    ax,dy,mz,g,s,u=near_mouth(q,X);f=np.exp(-(np.maximum(np.abs(dy)-g,0)/(.0020+.0060*np.sqrt(np.maximum(1-(u/1.05)**2,0))))**2)*(X[:,2]>mz-.020)*(X[:,2]>.03);t,b=[np.interp(ax,q['_gx'],q[k]) for k in('_gt','_gb')];s=np.clip(dy/np.maximum(np.where(dy>0,t,b)*.9,.00030),-1,1);return np.stack([0*g,np.where(s>0,-s*t,-s*b)*.94*f,0*g],1)
def lidweight(q,X):
    """1 on the edge of the upper lid, 0 above its fold and at the corners"""
    p=(np.stack([np.abs(X[:,0]),X[:,1],X[:,2]],1)-np.array(q['eye']))@eyeR(q).T;a,hu,hl=q['open'];u=np.clip(p[:,0]/a,-1,1);tp=hu*np.maximum(1-u*u,0)**.6;c=q['crease'];return ss(tp+c*2.3,tp+c*.75,p[:,1])*ss(-.0020,.0008,p[:,1]-tp*.30)*np.maximum(1-(p[:,0]/(a*1.03))**2,0)**.52*(p[:,2]>0)
def fields(q,X,N,still=0.):
    """-> {name: (n,3) how far every spot goes}"""
    ax,dy,mz,g,s,u=near_mouth(q,X);sg=np.sign(X[:,0]);sg[sg==0]=1;S=np.stack([ax,X[:,1],X[:,2]],1);k=q['mw']/.0215;fr=ss(.0,.03,X[:,2]);O=np.zeros(len(X));G=lambda c,r:np.exp(-(((S-np.asarray(c,float))/np.asarray(r,float))**2).sum(1));v=lambda x,y,z:np.stack([x,y,z],1);o={}
    op=1-still;E_=np.sqrt(np.maximum(1-(u/.88)**2,0));fo=np.exp(-(np.maximum(dy-g,0)/.0062)**2-(np.maximum(-dy-g,0)/.0105)**2)*fr        # still: the ends of the mouth stay shut.  E_: a soft oval
    o['open']=-closed(q,X)*np.reshape(op,(-1,1))+v(O,op*k*E_*fo*np.where(s>0,.0040*s,.0032*s)-q['smile']*.85*np.minimum(u,1.2)**2*np.exp(-(dy/.0135)**2)*ss(2.6,.8,u)*fr,O)
    lower=mix((s<0)*np.minimum(-s*1.5,1)*E_,ss(.014,-.034,dy)*.9,ss(.35,.90,u));w=lower*ss(.004,.050,X[:,2])*ss(.090,.052,ax)*ss(q['cut'][0][0]-.045,q['cut'][0][0]-.006,X[:,1]);h=X-np.array([0,-.012,.000]);an=.075;o['jaw']=v(-sg*.10*ax*w*np.exp(-(dy/.03)**2)*.6,-h[:,2]*an*w,h[:,1]*an*w*.6)
    m=np.exp(-((dy-.001)/.0150)**2)*ss(2.3,.95,u)*fr;ck=np.array(q['cheek']);cb=G(ck+[.000,.004,.020],(.0190,.0150,.030))
    o['smile']=v(sg*.0046*k*ss(.15,1.1,u)*m,(.0066*np.minimum(u,1.2)**2.0-.0010)*k*m,-.0026*ss(.4,1.2,u)*m)+N*(cb*.0036)[:,None]+v(O,cb*.0034,O)
    a,hu,hl=q['open'];E=np.array(q['eye']);R=eyeR(q);p=(S-E)@R.T;uu=np.clip(p[:,0]/a,-1,1);bt=-hl*np.maximum(1-uu*uu,0)**.72;lw=ss(bt-.0105,bt-.0005,p[:,1])*ss(bt*.25+.0016,bt*.55-.0006,p[:,1])*np.maximum(1-(p[:,0]/(a*1.12))**2,0)**.7*(p[:,2]>0);r0=np.linalg.norm(p,axis=1);p2=p.copy();p2[:,1]+=.0038*lw*(hl/.0085);on=ss(.0100,.0035,r0-q['eyr']);p3=p2*(r0/np.maximum(np.linalg.norm(p2,axis=1),1e-9))[:,None];D=((p3-p)*on[:,None]+(p2-p)*(1-on)[:,None])@R;D[:,0]*=sg;o['low']=D
    m2=np.exp(-(dy/.0135)**2)*ss(2.6,.8,u)*fr;f=np.exp(-(np.maximum(np.abs(dy)-g,0)/.0060)**2)
    o['round']=v(-X[:,0]*.56*m2,-q['smile']*np.minimum(u,1.2)**2*.9*m2+op*s*.0031*np.sqrt(np.maximum(1-(u/.66)**2,0))*f*fr,.0095*np.exp(-(u/1.05)**2)*np.exp(-(dy/.0125)**2)*fr)
    pb=G((ck[0]*.92,q['mouth'][1]+.005,ck[2]+.004),(.0200,.0180,.032));o['puff']=N*(pb*.0118)[:,None]
    B=np.array(q['brow']);yb=np.interp(ax,B[:,0],B[:,1]);bw=np.exp(-((X[:,1]-yb-.002)/.0120)**2)*ss(.066,.050,ax)*ss(.03,.05,X[:,2])*ss(-.0,.010,X[:,1]-q['open'][1]*.9);o['brow']=v(O,.0058*bw,-.0008*bw)
    ib=bw*np.exp(-((ax-.013)/.0140)**2);ob=bw*np.exp(-((ax-.050)/.013)**2);o['inner']=v(-sg*.0012*ib,.0056*ib-.0016*ob,O)
    return o
def bend(X,N,I,D,G0=None):
    """places and directions after a move"""
    G0=normals(X,I) if G0 is None else G0;Y=(X+D).astype(np.float32);G1=normals(Y,I);return Y,nrm(N+(G1-G0)*np.sign((G0*N).sum(1))[:,None])
def lashweight(q,X):
    u=np.minimum((np.abs(X[:,0])-q['eye'][0])/q['open'][0],1.);return np.maximum(1-(u*.93)**2,0)**.52
def roundlids(q,X,N,ao):
    """a lid is a piece of a ball: its directions and its light must be right when it is closed, too"""
    w=lidweight(q,X);E=np.array(q['eye'])*np.stack([np.where(X[:,0]>0,1,-1),1+0*w,1+0*w],1);r=nrm(X-E);w=ss(0,.40,w)[:,None]*.95;return nrm(N*(1-w)+r*w),np.maximum(ao,.86*w[:,0])
def corners(q,Xo,X,N):
    """the ends of the mouth: the slit runs out into smooth skin (from there on the line is only drawn: face_paint.py)"""
    ax,dy,mz,g,s,u=near_mouth(q,Xo);c=q['_quiet'];w=ss(SLIT-.08,SLIT+.03,u)*ss(1.75,1.35,u)*ss(.0085,.0050,np.abs(dy))*(Xo[:,2]>.03);i=np.nonzero(w>.003)[0];full=w.copy();w[i]*=ss(-.0016,-.0007,c.dist(Xo[i].astype(np.float32)));X,N=X.copy(),N.copy();P=X[i].astype(np.float32);h=.0008;G=lambda P:nrm(np.stack([c.dist(P+np.float32([h,0,0]))-c.dist(P-np.float32([h,0,0])),c.dist(P+np.float32([0,h,0]))-c.dist(P-np.float32([0,h,0])),c.dist(P+np.float32([0,0,h]))-c.dist(P-np.float32([0,0,h]))],1).astype(float))
    for _k in range(3):P=(P-G(P)*(c.dist(P)*w[i])[:,None]).astype(np.float32)
    X[i]=P;v=full[i][:,None];N[i]=nrm(N[i]*(1-v)+G(P)*v);return X,N,np.maximum(w,full*.75)
