"""one shape for every material of bodies.py, in lantern light, on the mirror.   python3 examples/bodies_test.py still 1 3"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from runner import *
import bodies as b
film=Film(end=4.,out=OUT+'bodies');act=film.act
MATS=[b.SKIN,b.WOOL,b.KNIT,b.HAIR,b.FEATHER,b.LEATHER,b.EYE,b.mat(.35,1.2,0,.3,.1,.8,stars=1.,rim=.5,light=(.35,.75,1.),grain='hide',per=30,deep=.002)]
RGB=[(.42,.25,.17),(.34,.045,.04),(.62,.34,.035),(.12,.055,.024),(.62,.60,.56),(.055,.035,.022),(.02,.012,.008),(.03,.04,.06)]
def egg(m,rgb,at,r,n=220):
    u,v=np.meshgrid(np.linspace(0,TAU,n),np.linspace(.0,math.pi,n//2),indexing='ij');X=np.stack([np.cos(u)*np.sin(v)*r[0]*(1+.12*np.sin(3*u)*np.sin(v)**4),np.cos(v)*r[1],np.sin(u)*np.sin(v)*r[2]],-1);i,j=np.meshgrid(np.arange(n-1),np.arange(n//2-1),indexing='ij');p=i*(n//2)+j;I=np.stack([p,p+1,p+n//2,p+n//2,p+1,p+n//2+1],-1).reshape(-1,3);X=X.reshape(-1,3).astype(np.float32);N=b.normals(X,I);N*=np.sign((N*X).sum(1).mean())
    W=np.zeros((len(X),14),np.float32);W[:,:3]=X+at;W[:,3:6]=N;W[:,6:9]=rgb;W[:,9]=m;W[:,10]=1;W[:,11]=(u*r[0]).ravel();W[:,12]=(v*r[1]).ravel();return W,I
def row(T):
    o=[]
    for k in range(8):W,I=egg(k,RGB[k],(-1.75+.5*k,.50+(.0 if k!=7 else .25*math.sin(T)),0),(.17,.42 if k!=6 else .17,.17));o.append(b.body(W,I,MATS,ss=2,key=(-.5,.5,.7,.02,.02,.035)))
    return o
N_=60;R_=np.random.default_rng(3);L0=np.stack([R_.uniform(-14,14,N_),R_.uniform(.5,9,N_),-R_.uniform(3,30,N_)],1);L0[:4]=[[-2.6,1.2,.9],[2.5,.9,1.1],[.3,1.75,-1.3],[-.9,.30,1.5]]
@act(0,2)
def near(T):A,U,d=lanterns(L0,math.pi/2+0*L0[:,0],np.where(np.arange(N_)<4,.4,1.),1.,T,np.arange(N_)*7%365);return dict(cam=((0,1.15,4.6),(0,.62,0),40),bodies=row(T),A=A,Ad=d,U=U,Ud=d,focus=4.6,K=14.)
@act(2,4)
def far(T):A,U,d=lanterns(L0,math.pi/2+0*L0[:,0],np.where(np.arange(N_)<4,.4,1.),1.,T,np.arange(N_)*7%365);return dict(cam=((2,1.6,14),(0,2.6,-6),50),bodies=row(T),A=A,Ad=d,U=U,Ud=d)
if __name__=='__main__':film.main()
