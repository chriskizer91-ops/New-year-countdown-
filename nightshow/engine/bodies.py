"""any sculpted body in the film's own light: people, cranes, guests.   a moment holds  bodies=[body(V,I,MATS,...), ...]
   V  (n,14) floats in the world (metres, x right, y up, z towards the viewer):  pos3 nrm3 rgb3 mat ao s t e
        rgb  its own colour, linear (dark cloth .03-.08, skin .25-.5, white feathers .6).   ao 0..1 how open the spot is.   s,t  metres along the surface, for the grain.   e  how much of the material's own light
   I  (k,3) triangles.   MATS  a list of mat(...).   key=(dx,dy,dz,r,g,b): a far light, pointing TO the light (the old family's lc was .05-.3).   ss: 2, or 3 for close or thin things
   the lanterns and lamps of the moment light it by themselves (bl: how strongly, 9 as a rule, 14 close to a lantern; amb: how much violet night, .75), the sky fills in, the mirror shows it, and depth sorts it against lanterns, truck, whale, birds and sparks"""
import numpy as np,math
KIND=dict(none=0,knit=1,woven=2,hair=3,pores=4,feather=5,hide=6)
def mat(rough=.7,spec=1.,sheen=0.,soft=0.,thru=0.,wet=0.,stars=0.,rim=0.,light=(0,0,0),grain='none',per=0.,deep=0.,silk=0.,metal=0.):
    """rough .1 glass .5 leather .9 wool; sheen: soft bright edge of wool and down; soft .5 skin; thru: light from behind shines through; wet 0..1; stars: the night inside; rim: its own light along the edge
       grain: knit woven hair pores feather hide;  per: how many a metre;  deep: metres (.0005);  silk: the long highlight of hair (across t: let t run along the hair)"""
    return [rough,spec,sheen,soft,thru,wet,stars,rim,*light,KIND[grain],per,deep,silk,metal]
SKIN=mat(.48,1.,.15,.55,.12,0,grain='pores',per=900,deep=.00005);WOOL=mat(.92,.4,.9,.15,.05,grain='woven',per=260,deep=.0006);KNIT=mat(.92,.4,1.,.2,.08,grain='knit',per=120,deep=.0014);QUILT=mat(.55,.8,.35,.1,grain='woven',per=900,deep=.0001)
HAIR=mat(.38,1.,.3,.2,.2,grain='hair',per=420,deep=.0005,silk=.8);EYE=mat(.08,1.,0,.3,0,1.);LEATHER=mat(.45,1.,.1,grain='hide',per=300,deep=.0003);DENIM=mat(.9,.4,.35,grain='woven',per=600,deep=.0003);FEATHER=mat(.6,.8,.5,.25,.6,grain='feather',per=60,deep=.0006);RUBBER=mat(.4,.8,0,0,0,.3)
def body(V,I,mats,**k):
    """key, bl, amb, glow, fade, ss, mirror (0: not in the mirror)"""
    return dict(V=np.ascontiguousarray(np.asarray(V,np.float32).reshape(-1,14)),I=np.ascontiguousarray(np.asarray(I,np.uint32)).ravel(),M=np.ascontiguousarray(np.asarray(mats,np.float32).reshape(-1,16)),**k)
def clear(V,I,**k):
    """a body of clear water: light bends into it and out again, sky and lanterns stand upside down inside.  V as always (ao: how much of it is there, 0 lets it melt into what is behind), triangles must look outwards.  fade, ior 1.333, most 8 (how often a look may be bent), mirror"""
    return body(V,I,[mat()],clear=True,**k)
def normals(X,I):
    I=np.asarray(I).reshape(-1,3);a,b,c=X[I[:,0]],X[I[:,1]],X[I[:,2]];f=np.cross(b-a,c-a);N=np.zeros_like(X)
    for k in range(3):N+=np.stack([np.bincount(I[:,k],f[:,j],len(X)) for j in range(3)],1)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-20)
def carry(V,w,ix,M):
    """bones: V rest (n,14), ix (n,4) which bones, w (n,4) how much, M (b,3,4) from rest to now.  gives V in its new pose"""
    q=np.einsum('nk,nkij->nij',w.astype(np.float32),np.asarray(M,np.float32)[ix]);o=V.copy();o[:,:3]=np.einsum('nij,nj->ni',q[:,:,:3],V[:,:3])+q[:,:,3];n=np.einsum('nij,nj->ni',q[:,:,:3],V[:,3:6]);o[:,3:6]=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-20);return o
def place(V,at=(0,0,0),yaw=0.,size=1.):
    """set a body down in the world.  yaw turns it about y the way the family was turned"""
    c,s=math.cos(yaw),math.sin(yaw);R=np.array([[c,0,-s],[0,1,0],[s,0,c]],np.float32);o=V.copy();o[:,:3]=V[:,:3]@R.T*size+np.asarray(at,np.float32);o[:,3:6]=V[:,3:6]@R.T;return o
