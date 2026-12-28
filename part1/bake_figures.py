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
def whale_(P=TAU):
    M_w=star._other('whale');w=M_w.whale;at_=lambda k:w(0.,((-60,30,-30),(0,30,-30),(60,30,-30)),60.,4.,k*P,amp=1.0)['V'];V=at_(0.);X=V[:,:3].astype(float);r,u,f=view(-.30,.80);g=np.random.default_rng(4)                                 # rising, seen a little from below: both arms spread, both sides of the fluke
    s=np.ptp(X@r);key=np.unique(np.floor(X/s*170).astype(np.int64),axis=0,return_inverse=True)[1].ravel();n=np.bincount(key)[key];N_=V[:,3:6].astype(float);w_=(.16+1.5*(1-np.abs(N_@f))**2.2+.5*(np.abs(V[:,7])>2.2)*(V[:,8]<.5)*(np.sin(V[:,7]*34)>.55))/n;ey=(V[:,8]<.5)&(np.hypot((V[:,6]-M_w.EYE_S)/.26,(np.abs(V[:,7])-M_w.EYE_T)/.13)<1);w_[ey]*=3;i=g.choice(len(V),N+4500,p=w_/w_.sum());o=np.zeros((M,len(i),3),np.float32)
    for k in range(M):V=at_(k/M);X=V[i,:3];o[k,:,0],o[k,:,1],o[k,:,2]=X@r,X@u,np.maximum(np.maximum((1-np.abs(V[i,3:6]@f))**1.6*(1+.5*(V[i,8]>.5)),.30*(V[i,8]>.5)),1.*ey[i])
    m=o[...,:2].reshape(-1,2);lo,hi=np.percentile(m,.2,0),np.percentile(m,99.8,0);o[...,:2]=(o[...,:2]-(lo+hi)/2)/(hi-lo)[0]*2;return o,g.random(len(i)).astype(np.float32)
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
