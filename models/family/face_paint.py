"""colours of faces and eyes: few and soft"""
from face_shape import *
def paint(q,X,N,tone,hair,rosy=1.,seed=1,freckle=0.,stubble=0.,lipred=.4,line=None):
    """the colour of every spot of a face (linear).  tone: skin, hair: colour under the hair"""
    n=len(X);ax=np.abs(X[:,0]);x,y,z=X.T;S=np.stack([ax,y,z],1);tone=np.asarray(tone,float);c=np.tile(tone,(n,1));g=lambda p,r:np.exp(-(((S-np.asarray(p,float))/np.asarray(r,float))**2).sum(1));c*=(1+.025*fbm(X*30,2,seed))[:,None]
    # warm where the blood is near: cheeks, tip of the nose, ears
    ck=np.array(q['cheek']);k=.62*g(ck+[.003,.000,.022],(.0215,.0170,.034))+.26*g(np.array(q['tip'])+[0,0,.004],(.013,.011,.018));er=np.linalg.norm((S-np.array(q['ear']))/np.array([.022,.034,.03]),axis=1);k=k+.45*ss(1.15,.6,er)*ss(.052,.068,ax);k=np.clip(k*rosy,0,1)[:,None];c=c*(1-k)+c*np.array([1.10,.70,.63])*k
    eye=np.array(q['eye']);a,hu,hl=q['open'];R=eyeR(q);p=(S-eye)@R.T;lidz=ss(1.35,.9,np.hypot(p[:,0]/(a*1.15),(p[:,1]-.002)/(hu+.006)))*(p[:,2]>0);c*=1-lidz[:,None]*np.array([.05,.12,.10])
    if stubble:m=np.clip(g((0,q['mouth'][1]-.016,q['chin'][2]+.01),(.050,.030,.045))+.55*g((.050,q['mouth'][1]-.004,.025),(.020,.034,.045)),0,1)*ss(.0,.02,z+.03);c*=1-(stubble*m)[:,None]*np.array([.62,.46,.34])
    if freckle:f=ss(.45,.72,noise(X*430,31))*np.clip(g((.024,q['tip'][1]+.006,q['tip'][2]-.016),(.024,.011,.03)),0,1);c*=(1-freckle*f)[:,None]*np.ones(3)
    # the mouth: a breath of colour on the lips, dark warm inside
    my=mouthy(q,x);mz=np.interp(ax,q['_mx'],q['_mz']);d=lips(q).dist(X);w=ss(.0014,-.0002,d)*ss(q['mw']*1.06,q['mw']*.80,ax);lip=tone*mix((.98,.78,.72),(1.00,.50,.46),lipred);c=c*(1-w[:,None])+lip*w[:,None]
    dy_=np.abs(y-my);u_=ax/q['mw'];q['_c0']=c.copy();ins=np.maximum(inside(q,X)*ss(.97,.88,u_),.66*ss(.0012,.0003,dy_)*ss(.62,.80,u_)*ss(1.04,.84,u_)*(z>.04));c=c*(1-ins[:,None])+np.array([.050,.014,.012])*ins[:,None]
    # rims of the lids
    u=np.clip(p[:,0]/a,-.999,.999);tp=hu*(1-u*u)**.6*(1+q['lean']*u);bt=-hl*(1-u*u)**.72;inz=(p[:,2]>0)&(np.linalg.norm(p,axis=1)<q['eyr']+.0036)&(np.abs(p[:,0])<a*1.03);e1=np.where(inz,ss(.0013,.0003,np.abs(p[:,1]-tp)),0)[:,None];c=c*(1-e1)+np.asarray(hair,float)*.40*e1;e2=np.where(inz,ss(.0012,.0002,np.abs(p[:,1]-bt)),0)[:,None];c=c*(1-e2*.55)+tone*np.array([.72,.36,.30])*.55*e2
    if line is not None:m=line(X)[:,None];c=c*(1-m)+np.asarray(hair,float)*.75*m                    # the skin under the hair
    return np.clip(c,.002,.9)
def eyeball(q,iris,n=56,m=44):
    """a ball that looks ahead: a large clear iris, lighter below, a dark soft edge.  -> places, triangles, colours"""
    t=np.linspace(0,1,m)**1.25*math.pi*.60;ph=np.linspace(0,2*math.pi,n,endpoint=False);T,Ph=np.meshgrid(t,ph,indexing='ij');ri=q['irisr'];r=q['eyr']*(1+.030*np.exp(-(T/(ri*.90))**4));X=(np.stack([np.sin(T)*np.cos(Ph),np.sin(T)*np.sin(Ph),np.cos(T)],-1)*r[...,None]).reshape(-1,3);i,j=np.meshgrid(np.arange(m-1),np.arange(n),indexing='ij');a=i*n+j;b=i*n+(j+1)%n;I=np.stack([a,a+n,b,b,a+n,b+n],-1).reshape(-1,3)
    T,Ph=T.ravel(),Ph.ravel();iris=np.asarray(iris,float);k=T/ri;fib=.5+.5*fbm(np.stack([np.cos(Ph)*7,np.sin(Ph)*7,k*1.2],1),2,4);C=np.tile([.56,.515,.49],(len(T),1))*(1-.22*ss(1.25,2.4,k))[:,None];low=ss(.35,-.95,np.sin(Ph)*k);ic=iris*(.80+.40*fib)[:,None]*(.75+1.75*low*ss(.35,.75,k))[:,None];ic=ic*(1-.78*ss(.80,1.0,k))[:,None];w=ss(1.05,.97,k)[:,None];C=C*(1-w)+ic*w;pu=ss(.50,.43,k)[:,None];C=C*(1-pu)+.0020*pu;return X.astype(np.float32),I.astype(np.int32),np.clip(C,.0015,.8)
