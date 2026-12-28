"""cloth that hangs, reckoned anew for every picture from the pose alone: nothing is remembered from the picture before, so any second can be drawn at once and nothing can jump.
   a coarse net over the coat goes where the bones say, then its threads pull, it falls, and legs, ground and seat hold it up (famcloth.cpp).  the fine coat follows the net"""
import os,subprocess,ctypes as ct,numpy as np,hashlib
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
HERE=os.path.dirname(os.path.abspath(__file__));P=lambda a:a.ctypes.data_as(ct.c_void_p);F_=ct.c_float;_C=None
def lib():
    global _C
    if _C is None:
        src=HERE+'/famcloth.cpp';d=os.environ.get('NIGHTSHOW_BUILD',os.path.expanduser('~/.cache/nightshow'));os.makedirs(d,exist_ok=True);o=os.path.join(d,'family_cloth_'+hashlib.md5(open(src,'rb').read()).hexdigest()[:10]+'.so')
        if not os.path.exists(o):t=o+f'.{os.getpid()}';subprocess.check_call(['g++','-O3','-march=native','-ffast-math','-shared','-fPIC','-w','-o',t,src]);os.replace(t,o)
        _C=ct.CDLL(o)
    return _C
f32=lambda a:np.ascontiguousarray(np.asarray(a,np.float32));i32=lambda a:np.ascontiguousarray(np.asarray(a,np.int32))
class Net:
    """X N I: the net at rest.  free 0..1: how little the bones have to say there.  hang 0..1: how much it falls"""
    def __init__(s,X,N,I,free,hang):
        s.X=f32(X);s.N=f32(N);s.I=i32(I);n=len(X);e=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]).astype(np.int64);k=np.sort(e,1);u,inv,cnt=np.unique(k,axis=0,return_inverse=True,return_counts=True);inv=inv.ravel();opp=np.concatenate([I[:,2],I[:,0],I[:,1]]);o=np.argsort(inv,kind='stable');st=np.cumsum(np.r_[0,cnt]);two=np.nonzero(cnt==2)[0];B=np.stack([opp[o[st[two]]],opp[o[st[two]+1]]],1)
        # a skirt has pleats: round the body it gives, downwards it does not
        s.e=i32(np.concatenate([u,B]));s.l=f32(np.maximum(np.linalg.norm(X[s.e[:,0]]-X[s.e[:,1]],axis=1),1e-4));v=np.abs(X[u[:,1]]-X[u[:,0]]);wide=(np.minimum(hang[u[:,0]],hang[u[:,1]])>.3)*np.clip(1-1.25*v[:,1]/s.l[:len(u)],0,1);s.kind=i32(np.r_[np.zeros(len(u)),np.ones(len(B))]);s.give=f32(np.r_[.42-.34*wide,np.full(len(B),.10)]);s.press=f32(np.r_[.010+.012*wide,np.full(len(B),.016)]);A=coo_matrix((np.ones(2*len(u)),(np.r_[u[:,0],u[:,1]],np.r_[u[:,1],u[:,0]])),shape=(n,n)).tocsr();s.st=i32(A.indptr);s.nb=i32(A.indices);s.free=f32(free);s.hang=f32(hang);s.rim=np.zeros(n,bool);s.rim[u[cnt==1].ravel()]=True
        r=np.random.default_rng(1).permutation(len(s.e));s.e=s.e[r].copy();s.l=s.l[r].copy();s.give=s.give[r].copy();s.press=s.press[r].copy();s.kind=s.kind[r].copy()
    def bind(s,X,N,nk=6,away=.004):
        """which corners of the net a fine corner follows, and how much"""
        c=s.X[s.I].mean(1);fn=np.cross(s.X[s.I[:,1]]-s.X[s.I[:,0]],s.X[s.I[:,2]]-s.X[s.I[:,0]]);fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
        if (fn*s.N[s.I[:,0]]).sum()<0:fn=-fn
        k=min(24,len(c));d,j=cKDTree(c).query(X,k=k);best=np.full(len(X),9.);ix=np.zeros((len(X),3),int);w=np.zeros((len(X),3));w[:,0]=1
        for q in range(k):
            T=s.I[j[:,q]];a,b,e=s.X[T[:,0]],s.X[T[:,1]],s.X[T[:,2]];u,v,p=b-a,e-a,X-a;uu,uv,vv,pu,pv=[(x*y).sum(1) for x,y in((u,u),(u,v),(v,v),(p,u),(p,v))];D=np.maximum(uu*vv-uv*uv,1e-14);t=(vv*pu-uv*pv)/D;r=(uu*pv-uv*pu)/D;W=np.clip(np.stack([1-t-r,t,r],1),0,1);W/=W.sum(1,keepdims=True);g=np.linalg.norm(X-(a*W[:,:1]+b*W[:,1:2]+e*W[:,2:]),axis=1)+.05*np.maximum(.3-(fn[j[:,q]]*N).sum(1),0);m=g<best;best[m]=g[m];ix[m]=T[m];w[m]=W[m]
        return ix,w
    def hang_(s,goal,R,caps,out,ground,seat,sc,n=60):
        """goal, R: where the bones put every corner, and how they turn it.  caps rows: a b (ends, 3+3) radius radius.  out: for each cap and corner the way out of it (0 0 0: the way cloth looks there).  -> places, turns"""
        x=f32(goal).copy();g=x.copy();Q=f32(R).copy();nn=f32((Q.reshape(-1,3,3)@s.N[:,:,None])[:,:,0]);c=f32(caps).reshape(-1,8);out=f32(out);lib().hang(len(x),P(x),P(g),P(nn),P(out),P(s.free),P(s.hang),len(s.e),P(s.e),P(s.l),P(s.kind),P(s.give),P(s.press),len(c),P(c),F_(ground),F_(seat[0]),F_(seat[1]),F_(sc),n);lib().turns(len(x),P(s.X),P(x),P(s.N),len(s.I),P(s.I),P(s.st),P(s.nb),P(Q));return x,Q
def spread(ix,w,nv,nc,I,times,nk):
    """the shares passed on to the neighbours, so that the fine cloth shows no corners of the net"""
    r=np.repeat(np.arange(nv),ix.shape[1]);W=coo_matrix((w.ravel(),(r,ix.ravel())),shape=(nv,nc)).tocsr();e=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]);A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(nv,nv)).tocsr();A.data[:]=1;g=np.asarray(A.sum(1)).ravel();D=coo_matrix((1/np.maximum(g,1),(np.arange(nv),np.arange(nv))),shape=(nv,nv)).tocsr()@A;lone=g==0
    for _ in range(times):W=.4*W+.6*(D@W)
    if lone.any():pass
    W=W.tocsr();n=np.diff(W.indptr);k=min(nk,int(n.max()));ox=np.zeros((nv,k),np.int64);ow=np.zeros((nv,k),np.float32)
    row=np.repeat(np.arange(nv),n);o=np.lexsort((-W.data,row));pos=np.arange(len(o))-np.repeat(W.indptr[:-1],n);m=pos<k;ox[row[o][m],pos[m]]=W.indices[o][m];ow[row[o][m],pos[m]]=W.data[o][m];return ox,ow/np.maximum(ow.sum(1,keepdims=True),1e-9)
