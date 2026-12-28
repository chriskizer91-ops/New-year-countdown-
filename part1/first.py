"""PART 1, shots 1 to 5: one star for each note, the one that does not go out, two lights far away, the truck stops, the sky comes on"""
from base import *
from base import _az,_E3,_fall_at
from middle import ice,LP
# SHOTS
# ---------------------------------------------------------------- 1  one star for each note
@act(1)
def notes(T):
    cam,e,a,f=eye_(0,T,.3*float(ss(3,6,T)));q=dict(cam=cam,focus=40.,K=10.);b=daylight(T)
    if b:q['behind']=b
    if 9.4<T<14:d=wet.drop_impact(T,10.23,CROWN[0],CROWN[1],size=.055,seed=5,slow=.42);q['bodies']=list(d['bodies']);q['beads']=d['beads'];q['envat']=(CROWN[0],.15,CROWN[1])
    return more.rise_out(lay(q,T,film,contact=False),T,3.,6.5,things=(0,.2))
# ---------------------------------------------------------------- 2  the one that does not go out
@act(2)
def stays(T):
    cam,e,a,f=eye_(1,T);q=dict(cam=cam,focus=2.85,K=14.);b=daylight(T)
    if b:q['behind']=b
    if T>26:q['truck']=with_lamps(T,driving(T),False)
    return lay(q,T,film)
# ---------------------------------------------------------------- 3  one light is two
def soft_star(T,g=.055):
    """our star much too near for a long lens: a pale round window"""
    q=star.star(T)
    def own(layer,X,Z,w,h,cc,un,S,S2,S3,tl,amb,ln,t):
        if layer==1 and not un:
            B,_,c=star._view(X,Z,w,h,cc);sx,sy,z,_z=star.on(c,q['at']);r=min(ln._obj.K*abs(1/z-1/ln._obj.focus),ln._obj.maxc) if z>.05 else 0
            if r>2:                                                                                 # the water round it is lit too: a wide pale pool, and long soft bands where the light lies on small waves
                x_,y_=(np.arange(w)+.5-sx)[None]/r,(np.arange(h)+.5-sy)[:,None]/r;I=np.exp(-(x_/3.3)**2-(y_/1.05)**2)*(.72+.28*np.sin(y_*5.2+.9*np.sin(x_*.8+T*.5)-T*.8));B+=(I*g*.17*q['power'])[...,None]*np.array([.36,.56,1.2],F32)
            disc(B,c,ln._obj,q['at'],V(.46,.68,1.22),g*.92*q['power'],.62)
    return own
@act(3)
def two(T):
    e,a,f=star.lens(T);t=driving(T);old=float(swell(T,37.05,.55,.9));q=dict(cam=cam_(e,a,f,T,.10),focus=150.,K=70.,truck=and_(with_lamps(T,t,T>36.5,road_=1.),soft_star(T)),gsky=.34,gstar=1.5,amp=.0010+.0040*old,rough=.004+.03*old);return lay(q,T,film,contact=False,ours=False)
# ---------------------------------------------------------------- 4  it lies in the way
@act(4)
def way_(T):
    cam,e,a,f=eye_(3,T);s=star.star(T);old=max(float(swell(T,t,.5,.7)) for t in(46.52,47.75,49.01));q=lay(dict(cam=cam,focus=.90,K=17.,gsky=.42,truck=with_lamps(T,driving(T),True,road_=1.6,ball=.7)),T,film,contact=False)
    return LP.lay(q,ice(T,s['at'],s['power']*.10*(1+.5*old),mesh=.040,sharp=1.1,reach=.75,strong=.75))
# ---------------------------------------------------------------- 5  the lamps go out and the sky comes on
@act(5)
def dark(T):
    cam,e,a,f=eye_(4,T);t=driving(T);q=dict(cam=cam,focus=18.,K=12.,amp=calm_(T,.0005),truck=with_lamps(T,t,True,road_=.8,ball=.5));F_=foam(T)
    if len(F_):q['parts']=F_
    b=deepen(T)
    if b:q['behind']=b
    return lay(q,T,film)
