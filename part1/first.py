"""PART 1, shots 1 to 5: one star for each note, the one that does not go out, two lights far away, the truck stops, the sky comes on"""
from base import *
from base import _az,_E3,_fall_at
from middle import ice,LP
import heavens as H,salt as SALT
# SHOTS
# ---------------------------------------------------------------- 1  one star for each note
@act(1)
def notes(T):
    cam,e,a,f=eye_(0,T,.3*float(ss(3,6,T)));q=dict(cam=cam,focus=40.,K=10.);b=daylight(T)
    if b:q['behind']=b
    if 9.4<T<14:d=wet.drop_impact(T,10.23,CROWN[0],CROWN[1],size=.105,seed=5,slow=.42);q['bodies']=list(d['bodies']);q['beads']=d['beads'];q['envat']=(CROWN[0],.15,CROWN[1])
    return more.rise_out(lay(q,T,film,contact=False),T,3.,6.5,things=(0,.2))
# ---------------------------------------------------------------- 2  the one that does not go out.  first we look down into the water: every star that falls throws a net of light over the salt.  then the view rises
CLOSE2=[(float(r[0]),float(r[3]),float(r[4]),float(r[1])) for r in star.RAIN if 18.3<r[0]<24.2 and np.hypot(r[3]-4.2,r[4]+16.9)<2.6]
@act(2)
def stays(T):
    cam,e,a,f=eye_(1,T);s=star.star(T);foc=mix(2.55,float(np.linalg.norm(e-V(4,0,-17))),float(ss(24.,26.,T)));q=dict(cam=cam,focus=foc,K=8.);b=daylight(T)
    if b:q['behind']=b
    if T>26:q['truck']=with_lamps(T,driving(T),False)
    q=lay(q,T,film);L=[(x,z,k*(1.25*math.exp(-(T-t)/.16)+.80*math.exp(-(T-t)/.75))*float(ss(0,.05,T-t)*ss(3.4,2.,T-t))) for t,x,z,k in CLOSE2 if 0<T-t<3.4]
    if T>LAND_:L.append((s['at'][0],s['at'][2],s['power']*(1.+2.2*math.exp(-(T-LAND_)/.30))*float(ss(0,.05,T-LAND_))*mix(1.,.62,float(ss(26.5,29.5,T)))))
    if not L:return q
    return LP.lay(q,LP.caustic(T,lamps=[(x,.17,z,*(ICE2*.0085*k)) for x,z,k in L],mesh=.062,reach=1.5,sharp=1.05,strong=.9,crisp=1.))
LAND_=star.LAND;ICE2=V(.42,.72,1.30)
# ---------------------------------------------------------------- 3  the star calls, the lights answer.  from high up: one wave of light runs over the whole bed of the lake.  then through a long lens: one light is two
@act(3,span=(34.40,38.45))
def calls(T):
    cam,e,a,f=eye_(2,T,.25);q=dict(cam=cam,focus=60.,K=0.,gsky=.42,gstar=1.2,truck=with_lamps(T,driving(T),False,road_=.6),amp=.0008);q=lay(q,T,film,contact=False);q['truck']=and_(q['truck'],SALT.wave(q,T));return q
@act(3,span=(38.45,42.49))
def two(T):
    cam,e,a,f=eye_(2,T,.10);old=float(swell(T,39.45,.55,.7));q=dict(cam=cam,focus=150.,K=40.,truck=with_lamps(T,driving(T),True,road_=1.),gsky=.34,gstar=1.5,amp=.0010+.0036*old,rough=.004+.03*old);return lay(q,T,film,contact=False,ours=False)
# ---------------------------------------------------------------- 4  it lies in the way
@act(4)
def way_(T):
    cam,e,a,f=eye_(3,T);s=star.star(T);old=max(float(swell(T,t,.5,.7)) for t in(46.52,47.75,49.01));q=lay(dict(cam=cam,focus=.90,K=17.,gsky=.42,truck=with_lamps(T,driving(T),True,road_=1.6,ball=.7)),T,film,contact=False)
    return LP.lay(q,ice(T,s['at'],s['power']*.10*(1+.5*old),mesh=.040,sharp=1.1,reach=.75,strong=.75))
# ---------------------------------------------------------------- 5  the lamps go out and the sky comes on
_SH=[(t,min(k,1.45)) for t,k in star.SONG.note if 50.5<t<53.7 and k>.75];_LATE=[(54.60,.55),(55.59,.9),(56.11,.6)]
def SHOWER(T):
    """the run of notes at 0:51: every note is a shooting star out of one point high above us, small ones between.  then only three more, and it is still"""
    ts=np.array([t for t,_ in _SH+_LATE]);return H.shower(T,ts,radiant=(-6,58),some=13.,between=(50.2,53.7),big=[k for _,k in _SH+_LATE],seed=11,light=1.45,view=((-33,33),(3.5,20)))
@act(5)
def dark(T):
    cam,e,a,f=eye_(4,T);t=driving(T);q=dict(cam=cam,focus=18.,K=12.,amp=calm_(T,.0005),truck=with_lamps(T,t,True,road_=.8,ball=.5));F_=foam(T)
    if len(F_):q['parts']=F_
    b=deepen(T)
    if b:q['behind']=b
    q=lay(q,T,film);return H.into(q,SHOWER(T)) if T<57.9 else q
