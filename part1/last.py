"""PART 1, shots 14 to 16: every star that fell comes back as a lantern, the ring from above, everything goes home"""
from base import *
import people as PP
# ---------------------------------------------------------------- 14  more than they brought
@act(14)
def more_(T):
    cam,e,a,f=eye_(13,T);B,Q=PP.around(T);return lay(dict(cam=cam,focus=12.,K=10.,bodies=B,amp=calm_(T,.0005)),T,film)
# ---------------------------------------------------------------- 15  the ring of a fallen star, from very high above.  nobody can be seen from there
_HI=((-.70,-.52,3.3),(.80,-.16,4.6),(.62,.66,9.5),(-.86,.34,6.6),(-.34,.74,13.))                    # where the first five are in the picture (-1..1 each way) and how deep under the lens, at 160.9
def high_(T):
    e0,a0,f0=star.lens(160.9);e=star.lens(T)[0];F_=hat(a0-e0);R=hat(np.cross(F_,[0,1.,0]));U=np.cross(R,F_);n=math.tan(math.radians(f0)/2);i=np.arange(5);w=np.stack([np.sin(T*.5+i*1.9),0*i,np.cos(T*.43+i*1.3)],1)*.12
    return np.array([e+R*(x*n*d*16/9)+U*(y*n*d)+F_*d for x,y,d in _HI])+w+np.outer(.55+.12*np.sin(i*2.),[0,-1,0])*(T-160.9)
@act(15)
def rings_(T):
    cam,e,a,f=eye_(14,T);q=lay(dict(cam=cam,focus=120.,K=11.,amp=.00025),T,film,contact=False)
    i=np.arange(5);x=lantern_rows(high_(T),yaw=i*2.4+.06*T,tilt=(.05*np.sin(T*.8+i*1.7),.05*np.sin(T*.67+i*2.9)),size=star.SIZE5*1.55,fire=1.0,flick=np.sin(T*9+i*1.7)*.5,seed=i*.618%1,tint=star.TINT5,up=(.010,.009,.026),fade=1.,side=1.);q['A']=np.concatenate([q['A'],x]);q['Ad']=np.full(len(q['A']),-1);p_=high_(T)+[0,.2,0];q['parts']=np.concatenate([q['parts']]+[np.concatenate([p_,p_+[0,1e-3,0],np.full((5,1),r_),np.tile([[l_,.50*l_,.17*l_]],(5,1)),np.zeros((5,1))],1) for r_,l_ in((.30,.065),(.75,.014))]);return q      # the first five float beside us up here
# ---------------------------------------------------------------- 16  everything goes home
@act(16)
def home(T):
    cam,e,a,f=eye_(15,T,.5*float(ss(180.9,177,T)));B,Q=PP.home(T);q=dict(cam=cam,focus=40.,K=8.)
    if B:q['bodies']=B
    return more.settle(lay(q,T,film),T,180.9,184.4,things=(182.6,184.4))
