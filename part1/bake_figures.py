"""makes figures.npz once: the four guests of the later parts as clouds of star places that move.   python3 part1/bake_figures.py
   for each guest and each of 16 moments of one beat of its wings: 9000 places on its skin (x right, y up, about 2 wide), how much each is on the edge of what we see, and how sharply the skin bends there"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from star import *;import star
N,M=9000,16
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def meshes(b):
    o=[];I=[];n=0
    for x in b:V=np.asarray(x['V']);o.append(V[:,:3].astype(float));I.append(np.asarray(x['I']).reshape(-1,3).astype(np.int64)+n);n+=len(V)
    return np.concatenate(o),np.concatenate(I)
def view(az,el):
    """the look goes along f; right, up"""
    f=np.array([math.sin(az)*math.cos(el),math.sin(el),-math.cos(az)*math.cos(el)]);r=unit(np.cross(f,[0,1,0]));return r,np.cross(r,f),f
def bake(at_,P_,az,el,edges=1.,seed=1,skip=None,still=False,flat=.10,rims=1.3,N=N):
    """at_(k/M): list of bodies.  flat, rims: how many of the stars lie anywhere on the skin, how many on its lines"""
    X,I=meshes(at_(0.));
    r,u,f=view(az,el);g=np.random.default_rng(seed)
    def nr(X):a,b,c=X[I[:,0]],X[I[:,1]],X[I[:,2]];n=np.cross(b-a,c-a);A=np.linalg.norm(n,axis=1);return n/(A[:,None]+1e-20),A
    n,A=nr(X);c=X[I].mean(1)
    # how much the skin bends: triangles in a small box of the picture and depth, how different they look
    s=np.ptp(X@r);q=np.floor(np.stack([c@r,c@u,c@f],1)/s*150).astype(np.int64);q-=q.min(0);key=q[:,0]*4000000+q[:,1]*2000+q[:,2];_,j=np.unique(key,return_inverse=True);m=np.stack([np.bincount(j,n[:,i]*A) for i in range(3)],1);a=np.bincount(j,A);bend=1-np.linalg.norm(m,axis=1)/(a+1e-20);bend=np.clip(bend[j]*2.2,0,1)
    rim=(1-np.abs(n@f))**2.2;w=A*(flat+edges*bend**1.3*.9+rims*rim)
    if skip is not None:w*=skip(X[I].mean(1))
    i=g.choice(len(I),N,p=w/w.sum());v=g.random((N,2));o=v.sum(1)>1;v[o]=1-v[o]
    out=np.zeros((M,N,3),np.float32);tri=I[i]
    for k in range(M):
        X,_=meshes(at_(k/M));a,b,c=X[tri[:,0]],X[tri[:,1]],X[tri[:,2]];x=a+(b-a)*v[:,:1]+(c-a)*v[:,1:];nn=unit(np.cross(b-a,c-a));out[k,:,0]=x@r;out[k,:,1]=x@u;out[k,:,2]=(1-np.abs(nn@f))**1.6
    if still:c_=np.abs(X[tri[:,0]][:,2]+9)<.3;out[...,:2]-=np.median(out[:,c_,:2],1,keepdims=True)*[0,1]
    m=out[...,:2].reshape(-1,2);lo,hi=np.percentile(m,.3,0),np.percentile(m,99.7,0);out[...,:2]=(out[...,:2]-(lo+hi)/2)/(hi-lo)[0]*2;return out,bend[i].astype(np.float32)
def craneskin(c):
    """her neck and her legs are thin: they get their share of the stars"""
    x,z=c[:,0]-c[:,0].min(),np.abs(c[:,2]+9);return np.where((x>.92)&(z<.1),11.,np.where(x<.32,16.,np.where(z<.17,.55,3.6+8*np.clip((z-.17)/.8,0,1))))
def shell(c):
    """the hind flippers stand on edge to us and would be two bright sticks"""
    return np.where((c[:,2]>19)&(np.abs(c[:,0])>17-(c[:,2]-19)*1.35),.12,1.)
def on_skin(V,kind,s,t,flip=0):
    """places on her skin by its own two numbers (s along her, t round her): which four dots of the mesh, and how much of each"""
    from scipy.spatial import cKDTree
    k=np.nonzero(np.abs(V[:,8]-kind)<.5)[0];q=V[k][:,6:8]*[1,2.2];d,j=cKDTree(q).query(np.stack([np.asarray(s,float),np.asarray(t,float)*2.2],1),k=4);w=1/(d+1e-4)**2;return k[j],(w/w.sum(1,keepdims=True)).astype(np.float32)
def whale_(P=TAU,az=-.26,el=.36,twist=.80,grow=1.28):
    """the whale from the side and a little from below: her eye, her mouth, the grooves of her throat, both halves of her fluke.   the fluke is turned towards us round the axis of her tail and drawn a little larger, else one would only see its edge.   the last five dots are the light in her eye"""
    M_w=star._other('whale');w=M_w.whale;raw=lambda k:w(0.,((-60,30,-30),(0,30,-30),(60,30,-30)),60.,4.,k*P,amp=1.0)['V']
    def at_(k):
        V=np.array(raw(k),float);fl=V[:,8]>1.5;bo=V[:,8]<.5;j=V[fl&(V[:,6]<.12)][:,:3].mean(0);a=V[bo&(V[:,6]>13.4)][:,:3].mean(0)-V[bo&(np.abs(V[:,6]-11.8)<.2)][:,:3].mean(0);a/=np.linalg.norm(a);x=(V[fl,:3]-j)*grow
        rot=lambda x:x*math.cos(twist)+np.cross(a,x)*math.sin(twist)+np.outer(x@a,a)*(1-math.cos(twist));V[fl,:3]=j+rot(x);V[fl,3:6]=rot(V[fl,3:6]);return V
    V=at_(0.);X=V[:,:3];r,u,f=view(az,el);g=np.random.default_rng(4);s=np.ptp(X@r);key=np.unique(np.floor(X/s*170).astype(np.int64),axis=0,return_inverse=True)[1].ravel();n=np.bincount(key)[key];c_=V[:,3:6]@f;fin=V[:,8]>.5
    w_=(.13+1.5*(1-np.abs(c_))**2.4+.10*fin)/n;i=g.choice(len(V),9500,p=w_/w_.sum());ES,ET=M_w.EYE_S,M_w.EYE_T;sd=np.sign(V[(V[:,8]<.5)&(np.abs(V[:,6]-ES)<.4)&(np.abs(np.abs(V[:,7])-ET)<.2)&(c_<0),7].mean());L=[]
    line=lambda kind,a,b,n,k,wob=0.:L.append((kind,np.asarray(a,float)*np.ones(n),np.asarray(b,float)*np.ones(n)+wob*g.normal(size=n),np.full(n,k)))
    q=np.linspace(0,TAU,130,endpoint=False)
    for z,k in((1.,1.5),(.56,1.0)):line(0,ES+.37*z*np.cos(q),sd*(ET+.205*z*np.sin(q)),130,k)                                                     # her eye: a ring, a smaller ring, and a light in it
    q=np.linspace(.12,.88,110);line(0,ES-.95+1.9*q,sd*(ET-.30-.06*np.sin(q*np.pi)),110,.75)                                                   # its brow
    q=np.linspace(0,1,420);line(0,-4.5+2.95*q,sd*(MOUTH(q)),420,1.15,.004)                                                                       # her mouth: it ends below and in front of her eye
    for j,t in enumerate(np.linspace(2.02,3.0,8)):q=np.linspace(0,1,230);line(0,-3.7+.25*j+(8.1-.25*abs(j-3))*q,sd*t,230,.62*(1-.35*(j%2)),.003)                 # the grooves of her throat
    I_=[];W_=[];K_=[]
    for kind,a,b,k in L:
        ii,ww=on_skin(V,kind,a,b);I_.append(ii);W_.append(ww);K_.append(k)
    I_,W_,K_=(np.concatenate(x) for x in(I_,W_,K_))
    # the outline of the fluke: for each step along each half its foremost and its last dot, as we see them
    fl=np.nonzero(V[:,8]>1.5)[0];p2=np.stack([X[fl]@r,X[fl]@u],1);E=hull_(p2,fl);ei,ew=on_skin(V,0,[ES]*5,[sd*ET]*5);o=np.zeros((M,len(i)+len(I_)+len(E)+5,3),np.float32)
    for k in range(M):
        V=at_(k/M);X=V[:,:3];Y=np.stack([X@r,X@u],1);c_=np.abs(V[:,3:6]@f);b_=np.maximum((1-c_[i])**1.7,.24*fin[i]);o[k]=np.concatenate([np.concatenate([Y[i],b_[:,None]],1),np.concatenate([(Y[I_]*W_[...,None]).sum(1),K_[:,None]],1),np.concatenate([Y[E],np.full((len(E),1),.78)],1),np.concatenate([(Y[ei]*ew[...,None]).sum(1),np.full((5,1),4.)],1)])
    m=o[...,:2].reshape(-1,2);lo,hi=np.percentile(m,.2,0),np.percentile(m,99.8,0);o[...,:2]=(o[...,:2]-(lo+hi)/2)/(hi-lo)[0]*2;return o,np.ones(o.shape[1],np.float32)
MOUTH=lambda q:1.86-.04*np.sin(q*np.pi)-.11*q**4
def hull_(p,idx,n=260):
    """the dots on the outer edge of a flat figure: what one touches when one comes from outside"""
    a=np.zeros((1400,1400),np.uint8);lo=p.min(0);s=1300/np.ptp(p,axis=0).max();q=((p-lo)*s+40).astype(int);a[q[:,1],q[:,0]]=255;a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8));c=max(cv2.findContours(a,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0,:]
    from scipy.spatial import cKDTree
    l=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];t=np.linspace(0,l[-1],int(n*1.7));e=np.stack([np.interp(t,l,c[:,0]),np.interp(t,l,c[:,1])],1);return idx[cKDTree(q).query(e)[1]]
def threads(D):
    """the umbrella gets its ribs and forty long threads: they are light, not skin"""
    o,b=D;g=np.random.default_rng(5);x=o[0,:,0];cx=0;top=o[0,:,1].max();E=[]
    for k in range(M):
        w=TAU*k/M;beat=.5+.5*math.cos(w);hem=np.percentile(np.abs(o[k,:,0]),99.7);y0=np.percentile(o[k,np.abs(o[k,:,0])>.86*hem,1],12);tp=o[k,:,1].max();P=[]
        for j in range(20):
            a=TAU*(j+.5)/20;t=np.linspace(.06,1,90);R=np.sin(t*np.pi/2);P.append(np.stack([hem*R*math.cos(a),y0+(tp-y0)*np.cos(t*np.pi/2)**.9+.17*hem*R*math.sin(a),np.full(90,.45+.35*(math.sin(a)<0))],1))
        a=np.linspace(0,TAU,900,endpoint=False);sc=.018*np.abs(np.sin(a*10));P.append(np.stack([hem*np.cos(a)*(1+sc),y0+.17*hem*np.sin(a)-sc*1.5,.6+.4*(np.sin(a)<0)],1))
        for j in range(44):
            a=TAU*(j+.31)/44+.05*math.sin(j*3.);t=np.linspace(0,1,46);L=.62+.42*math.sin(j*2.4)**2;q=t*(5.+j%3)-w+j*1.7;P.append(np.stack([hem*math.cos(a)*(1-.10*t)+.045*t*np.sin(q),y0+.17*hem*math.sin(a)-L*t+.012*np.cos(q),(1.0*(1-t)**.6+.12)*np.ones(46)],1))
        E.append(np.concatenate(P).astype(np.float32))
    E=np.stack(E);o=np.concatenate([o,E],1);m=o[...,:2].reshape(-1,2);lo,hi=np.percentile(m,.1,0),np.percentile(m,99.9,0);o[...,:2]=(o[...,:2]-(lo+hi)/2)/(hi-lo)[0]*2;return o,np.concatenate([b,np.ones(E.shape[1],np.float32)])
if __name__=='__main__':
    D={};cr=star._other('crane').crane;G=star._other('guests');only=sys.argv[1:]
    if os.path.exists(HERE+'/figures.npz'):z=np.load(HERE+'/figures.npz');D={k:(z[k],z[k+'_b']) for k in('crane','turtle','umbrella','whale') if k in z}
    for n,f in dict(crane=lambda:bake(lambda k:cr(3.+k,((0,-9,1.5,-9),(12,9,1.5,-9)),'fly',phase=None,rate=1.,amp=.62),None,.30,.86,edges=1.6,seed=1,skip=craneskin,still=True),turtle=lambda:bake(lambda k:G.salt(2.,(0,0,0),.0,30.,stroke=TAU*k)['bodies'][:1],None,.75,-1.05,seed=2,skip=shell,flat=.012,rims=3.2,edges=.35,N=15000),
        umbrella=lambda:threads(bake(lambda k:[b for b in G.umbrella(k*4.,(0,26,-46),29.,beats=[-4,0,4,8])['bodies'][1:7]],None,.2,.14,seed=3)),whale=whale_).items():
        if not only or n in only:D[n]=f();print(n,flush=True)
    np.savez_compressed(HERE+'/figures.npz',**{k:v[0].astype(np.float16) for k,v in D.items()},**{k+'_b':v[1].astype(np.float16) for k,v in D.items()});print(os.path.getsize(HERE+'/figures.npz')//1000,'KB')
    im=[]
    for k,(o,b) in D.items():
        for j in (0,4,8,12):
            a=np.zeros((360,480),np.float32);x=((o[j,:,0]*.42+.5)*480).astype(int);y=((.5-o[j,:,1]*.75)*360).astype(int);z=(x>=0)&(x<480)&(y>=0)&(y<360);np.add.at(a,(y[z],x[z]),.25+.9*o[j,z,2]);im.append(a)
    im=np.vstack([np.hstack(im[i:i+4]) for i in range(0,len(im),4)]);cv2.imwrite(os.environ.get('NIGHTSHOW_OUT','.')+'/figures.png',np.clip(im*200,0,255).astype(np.uint8))
