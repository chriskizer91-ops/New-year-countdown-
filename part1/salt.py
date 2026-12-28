"""PART 1, what lies under the water: one wave of light runs out from the star over the whole bed of the lake, and for a second one sees how far it goes, and that something very large is drawn in the salt.   nobody says what it is.  part 3 does
     q['truck']=and_(q.get('truck'),wave(q,T))          a brush, as every small light of this part
   FROM, AT0: where and when the wave sets off;  AT1: when it is at the end of the plain, FAR metres away"""
from star import *
from star import _plane,_view
from scipy.spatial import cKDTree
FROM=V(4.,0,-17.);AT0,AT1,FAR,FAST=34.40,36.94,245.,1.50
_A=FAR/(math.exp(FAST*(AT1-AT0))-1);front=lambda T:_A*(math.exp(FAST*(T-AT0))-1) if T>AT0 else 0.;when=lambda r:np.log1p(r/_A)/FAST          # it sets off slowly and gets faster and faster: in the picture it climbs evenly
BIG=60.;TURN=.62                                                   # the great drawing repeats after so many metres; which way it lies
_T={}
def _edges(P_,X,Z,box):
    """how far each place is from the nearest border between two cells; which cell; how far from its middle"""
    d,i=cKDTree(P_,boxsize=box).query(np.stack([X,Z],-1),k=2);a,b=P_[i[...,0]],P_[i[...,1]];l=np.linalg.norm((b-a+box/2)%box-box/2,axis=-1);return ((d[...,1]**2-d[...,0]**2)/(2*l)).astype(F32),i[...,0],d[...,0].astype(F32)
def _pyramid(a,n):
    o=[a]
    for _ in range(n):a=cv2.resize(a,(a.shape[1]//2,a.shape[0]//2),interpolation=cv2.INTER_AREA);o.append(a)
    return o
def _make():
    """two drawings, both repeat: the great one (BIG metres), and the cells of the salt (32 m).   first the lines, then what shimmers between them"""
    if _T:return _T
    g=np.random.default_rng(12);n=2048;S=BIG;x=(np.arange(n)+.5)/n*S;X,Z=np.meshgrid(x,x);X=(X+.34*np.sin(Z*TAU/S*4)+.16*np.sin(Z*TAU/S*11+X*TAU/S*3))%S;Z=(Z+.34*np.sin(X*TAU/S*3+1)+.16*np.sin(X*TAU/S*10+2))%S
    P_=np.array([((q+.5*(r%2))*S/4,(r+.0)*S/4) for r in range(4) for q in range(4)]);P_=(P_+g.normal(size=P_.shape)*1.15)%S;e,i,d=_edges(P_,X,Z,S);line=lambda e,w:np.exp(-(e/w)**2);L=line(e,.115)+.50*line(e-.36,.055)
    v=(np.stack([X,Z],-1)-P_[i]+S/2)%S-S/2;ang=np.arctan2(v[...,1],v[...,0]);u=d/(d+e+1e-4)                                      # 0 in the middle of a plate, 1 at its border
    for q,k in((.15,.6),(.26,.55),(.36,.6),(.45,.60),(.54,.64),(.62,.66),(.70,.7),(.78,.74),(.86,.80)):L+=k*.50*line((u-q)*(d+e),.050)*(.70+.30*np.cos(ang*12+i*1.7+q*40))                         # ring in ring, each the shape of its plate
    ray=np.zeros((n,n),F32)
    for j,(m,f_) in enumerate(((11,1.),(23,.8),(41,.6))):ray+=f_*(.5+.5*np.cos(ang*m+i*1.7+j*2.+1.3*np.sin(d*1.1+i)+.6*np.sin(ang*3+i*2.1)))**(6+4*j)
    F=ray*ss(.05,.30,u)*ss(1.,.86,u)*.60+line(d,.34)*1.6;_T['great']=_pyramid(np.stack([np.minimum(L,1.3),F],-1).astype(F32),6)
    m=1024;S=32.;h=1.45;c=[]
    for r in range(int(S/(h*.8421))):
        for q in range(int(round(S/h))):c.append(((q+.5*(r%2))*S/round(S/h),r*S/int(S/(h*.8421))))
    P_=(np.array(c)+g.normal(size=(len(c),2))*.17*h)%S;x=(np.arange(m)+.5)/m*S;X,Z=np.meshgrid(x,x);X=(X+.10*np.sin(Z*TAU/S*9)+.06*np.sin(Z*TAU/S*23+X*TAU/S*5))%S;Z=(Z+.10*np.sin(X*TAU/S*8+1))%S;e,i,d=_edges(P_,X,Z,S);tone=g.random(len(P_))[i];_T['cells']=_pyramid(np.stack([line(e,.034)*(.40+.60*tone)+.26*line(e,.12),.5*tone*ss(.0,.35,e)],-1).astype(F32),6);return _T
def _look(P_,u,v,lod):
    """a drawing that repeats, looked at from so far that lod steps of it fall into one dot.  u v: how many times it has repeated"""
    o=np.zeros(u.shape+(2,),F32);row=lod.min(1),lod.max(1)
    for l,t in enumerate(P_):
        lo,hi=(-9 if l==0 else l-1),(99 if l==len(P_)-1 else l+1);k=np.nonzero((row[1]>lo)&(row[0]<hi))[0]
        if not len(k):continue
        s=slice(k[0],k[-1]+1);n=t.shape[0];w=np.clip(1-np.abs(np.clip(lod[s],0,len(P_)-1)-l),0,1);U,W_=((u[s]*n-.5)%n+1).astype(F32),((v[s]*n-.5)%n+1).astype(F32);o[s]+=cv2.remap(np.pad(t,((1,1),(1,1),(0,0)),mode='wrap'),U,W_,cv2.INTER_LINEAR)*w[...,None].astype(F32)
    return o
COLD,DEEP_=V(.50,.80,1.30),V(.46,.34,1.20)
def wave(q,T,light=1.):
    """the brush.   what has just been reached is white with light; then it is violet, and sinks away"""
    tx=_make();u=T-AT0
    def own(layer,X_,Z_,w,h,cc,un,S,S2,S3,tl,amb,ln,t):
        if layer or un or u<=0 or T>AT1+3.6:return
        B,_,c=_view(X_,Z_,w,h,cc);y0=int(max(0,c.cy-c.f*.75));X,Z,t_,cs=_plane(c,h,w,0,w,y0,h);ok=cs>.004;j=np.nonzero(ok.any(1))[0]
        if not len(j):return
        y0+=j[0];X,Z,t_,cs=(k[j[0]:] for k in(X,Z,t_,cs));cs=np.maximum(cs,.004);dx,dz=X-FROM[0],Z-FROM[2];r=np.sqrt(dx*dx+dz*dz);age=(u-when(r)).astype(F32);R=front(T)
        hot=np.exp(-np.maximum(age,0)/.16)*ss(-.05,.02,age);glow_=np.exp(-np.maximum(age,0)/.85)*ss(-.02,.10,age);sink=float(ss(AT1+3.4,AT1+.4,T));near=1/(1+(r/75)**1.1)                                 # the light gets thinner the further it has to go
        fp=t_/c.f;ex,ez=X-c.px,Z-c.pz;l=1/np.sqrt(ex*ex+ez*ez+1e-6);ex*=l;ez*=l;long=fp/cs;N=5;cy,sy=math.cos(TURN),math.sin(TURN);G=0.;M=0.;wob=.05*np.sin(X*1.7+Z*.9+T*1.3)*np.exp(-t_/60)
        for i in range(N):
            a=((i+.5)/N-.5)*np.minimum(long,40);x,z=X+ex*a+wob,Z+ez*a;b=np.maximum(fp,long/N);G=G+_look(tx['great'],(x*cy+z*sy)/BIG,(-x*sy+z*cy)/BIG,np.log2(np.maximum(b*2048/BIG,1e-3)));M=M+_look(tx['cells'],x/32,z/32,np.log2(np.maximum(b*1024/32,1e-3)))
        G=G/N;M=M/N;in_=ss(7.,15.,r+1.6*np.sin(X*.5)*np.sin(Z*.43+1))*ss(230.,120.,r)                                       # round the star only cracks; then the great drawing begins, and the cracks step back
        I_=(G[...,0]*1.55+G[...,1]*.80)*in_;J=(M[...,0]*.52+M[...,1]*.14)*(1-.80*in_);see=np.clip(cs*9,0,1)**.35*near*sink
        crest=np.exp(-((r-R)/(.30+.055*R))**2)*ss(0,.12,u)*(.5+.5*near);k1=((I_+J)*(1.35*hot+.62*glow_)+.10*hot+.030*glow_)*see+crest*.16*sink*np.clip(cs*12,0,1)**.5
        t1=np.clip(age/.7,0,1)[...,None];col=(COLD*(1-t1)+DEEP_*t1).astype(F32);B[y0:]+=(k1*.085*light*ok[j[0]:])[...,None].astype(F32)*col
    return own
