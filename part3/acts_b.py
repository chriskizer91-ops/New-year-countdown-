"""THE GUESTS, shots 11 to 18: a light to hold, the smallest knocks, the ground answers, seven lamps on a hill, the dance, the oldest and the smallest, everybody once, one more invitation.   T is the second of the song.   see show.py, tones.py, people.py
     python3 part3/acts_b.py still 113.9 123.4 150.6      only this half (SIZE=960x540: quick ones), into nightshow/out/<name>/look
     python3 part3/acts_b.py motion | flash | same        measured: how even the bodies move, how often a quarter of the picture flashes, is the last picture the first one dot for dot
   order: small tools, the eight shots, measuring.   what differs from the story stands in CHANGES.md"""
import sys,os
if __name__=='__main__':                                                                                 # by itself: open the show with only this half, then use what the show opened
    os.environ['HALF']='b';HERE_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE_)
    import show,acts_b;acts_b.main(sys.argv[1:] or ['help']);sys.exit()
from show import film,act
from runner import *
import more
from more import STILL,settle,together,threads
import tones as t,people as p,frogs as F
G=t.model('guests');CR=t.model('crane');WET=t.model('water','wet');W_=t.W_
RGB=t.RGB;KIND=t.KIND;SIZE_=t.SIZE;soft5=t.soft5;path=t.path;kick=t.kick;swell=t.swell
CLEAR=(.003,.006,.020,.022);MURK=(.004,.007,.022,.9);DARK=(.0022,.0030,.0105,.9)                                                    # how water looks into the deep: all of the turtle, or only what stands out of it
cue=lambda n,i:[c['t'] for c in t.cues(n,i)]
up_=lambda a,b,T:float(ss(a,b,T));ease=lambda a,b,T:float(soft5(a,b,T))
contact=lambda q,T,**k:WET.contact(q,T,**k)
def dot(q,r,c,k=1.):
    """a small light in the air: a core, a halo, a breath"""
    q=np.asarray(q,float);c=np.asarray(c,float);w=c*.55+.45*c.max();return [[*q,*(q+1e-4),r,*(w*1.7*k),0.],[*q,*(q+1e-4),r*2.6,*(c*.42*k),0.],[*q,*(q+1e-4),r*8,*(c*.035*k),0.]]
# where the camera goes another way than the story's: see CHANGES.md
t.LENS.update({13:[[116.18,[0,8.6,.5],[0,-4,-.2],52],[118.18,[.1,14.5,.3],[.1,-6,-.7],52],[120.18,[.3,28.5,-1.],[.3,-6,-2.4],54],[122.18,[.9,43,-3.2],[.9,-6,-4.1],58],[124.18,[1.2,62,-3.7],[1.2,-6,-4.4],58]]})
# ================================================================ 11  a light to hold: seven small lights for the smallest
SING11=[(c['t'],c['colour']) for c in t.cues(11,'sing')];CLOSE,OPEN,ANSWER=cue(11,'close')[0],cue(11,'open')[0],cue(11,'answer')[0];BLUE=np.array(RGB['blue'])
YAW11=.52;S11=.30;P11=V(0,0,0);fwd11=V(math.sin(YAW11),0,math.cos(YAW11));side11=V(math.cos(YAW11),0,-math.sin(YAW11));NOSE11=fwd11*.225+V(0,.150,0);TOP11=5.2
THREAD=threads([(NOSE11[0],TOP11,NOSE11[2],TOP11-.17)],wind=.006,seed=4,dew=1.6,seen=2.2)
SPOT11=[fwd11*math.cos(a)*r+side11*math.sin(a)*r+V(0,.012,0) for a,r in((-.95,.27),(.62,.33),(-.42,.36),(1.12,.27),(.18,.42),(-1.45,.27))]                                # where they lie down on the water, a half circle before it
EAT11=sorted([(CLOSE,6)]+list(zip((106.85,107.01,107.16,107.35,107.51,107.84),(0,4,1,2,5,3))))        # it swallows the last one first, and then the others jump after it, one on every note
TURN11=109.85;B11=F.Frog('blue',(0,0,YAW11),S11,fine=True).hop(TURN11,(-.03,-.05,YAW11+math.pi-1.22),air=.34,pre=.34)                         # then it hears the light arrive up there, and turns round in one hop
B11.body(lambda T:dict(dz=.085*F.soft5(CLOSE-.26,CLOSE+.0,T)*F.soft5(107.84+.30,107.84+.02,T)-.03*F.soft5(CLOSE-.52,CLOSE-.26,T)*F.soft5(CLOSE,CLOSE-.2,T)-.05*F.soft5(OPEN-.30,OPEN-.02,T)*F.soft5(109.4,109.0,T),       # it leans to the last one, and takes it;  then it sits up
                       dy=.020*F.soft5(CLOSE-.3,CLOSE,T)*F.soft5(107.84+.2,107.84,T)-.012*sum(F.pulse(T,s_+.07,.09,.05) for s_,_ in EAT11)+.010*math.sin(T*7.5)*F.ss(107.9,108.0,T)*F.ss(OPEN,OPEN-.1,T),
                       pitch=-.05*F.soft5(104.3,104.8,T)*F.soft5(106.1,105.8,T)+.07*F.soft5(CLOSE-.3,CLOSE,T)*F.soft5(107.84+.3,107.84,T)+.20*F.soft5(OPEN-.35,OPEN+.25,T)*F.soft5(109.5,109.1,T)+.12*F.soft5(TURN11+.05,TURN11+.6,T)))
def hue11(T):
    """what colour it is from inside: that of the light it has just swallowed, on the very note"""
    C=np.array(RGB[SING11[EAT11[0][1]][1]])
    for s_,i in EAT11[1:]:C=mix(C,np.array(RGB[SING11[i][1]]),float(ss(s_-.02,s_+.06,T)))
    return C
def lights11(T,mouth):
    """the little lights: number -> (place, colour, how bright, where it was a moment ago).   they come down the thread, lie on the water, and jump into its mouth in a bow"""
    o={}
    for i,(s_,c) in enumerate(SING11):
        eat=next(a for a,j in EAT11 if j==i);last=i==6;air=.24 if last else .42
        if T<s_-1.3 or T>eat+.03:continue
        def at_(x):
            hang=V(NOSE11[0],.235 if not last else NOSE11[1]-.018,NOSE11[2]);u=float(np.clip((x-s_+1.3)/(1.3 if last else .92),0,1));q=V(hang[0],mix(TOP11,hang[1],1-(1-u)**1.5),hang[2])
            if last:q=q+V(.004*math.sin(x*2.1),.004*math.sin(x*1.7),0)
            else:v=float(soft5(s_-.42,s_,x));q=mix(q,SPOT11[i],v)+V(0,.050*math.sin(math.pi*v),0);q=q+V(.006*math.sin(x*1.3+i*2),0,.006*math.cos(x*1.1+i*3))*up_(s_,s_+.5,x)     # from the end of the thread it floats down to the water
            w=float(np.clip((x-eat+air)/air,0,1))
            if w>0:w=w**1.45;top=mix(q,mouth,.5)+V(0,.02 if last else .15,0);q=(1-w)**2*q+2*w*(1-w)*top+w*w*mouth                                     # first slowly up, then quicker and quicker into its mouth
            return q
        k=up_(s_-1.3,s_-1.,T)*(1+.9*kick(T,[s_],.22))*(1+.8*up_(eat-air,eat-.06,T))*(1-up_(eat-.01,eat+.03,T));o[i]=(at_(T),np.array(RGB[c]),k,at_(T-.05) if T>eat-air else None)
    return o
t.LENS[11]=[[104.18,(.66,.165,1.06),(.07,.150,.08),32.],[106.7,(.60,.155,.93),(.075,.140,.09),32.],[108.1,(.57,.145,.90),(.07,.150,.08),33.],[109.95,(.50,.075,.83),(-.02,.56,-.08),64.],[111.3,(.50,.072,.82),(-.02,.57,-.08),64.],[112.17,(.51,.075,.84),(-.02,.55,-.08),64.]]
_u11=t.unit(V(-.52,0,-.91));U11=V(.50,0,.83)+_u11*31.+V(0,25.5,0)
@act(*t.CUT[11])
def hold(T):
    c=t.lens(11,T);an=kick(T,[ANSWER],.95,.034)*up_(112.17,111.3,T);L=lights11(T,NOSE11);look=NOSE11+V(0,.9,0)
    for i,(s_,_) in enumerate(SING11):
        if i in L:look=mix(look,L[i][0]+V(0,.02,0),ease(s_-1.25 if not i else s_-.62,s_-.95 if not i else s_-.20,T))                        # it follows each one all the way down
        else:look=mix(look,SPOT11[i] if i<6 else NOSE11,ease(s_-.62,s_-.20,T))
    look=mix(look,NOSE11+fwd11*.12+V(0,-.05,0),ease(CLOSE-.05,CLOSE+.25,T))
    look=mix(look,V(.50,.16,.95),ease(107.72,107.98,T));look=mix(look,V(NOSE11[0]-.05,.35+2.0*max(T-OPEN,0)**2,NOSE11[2]-.6*max(T-OPEN,0)),ease(OPEN-.10,OPEN+.20,T));look=mix(look,V(U11[0]*.5,13.,U11[2]*.5),ease(TURN11-.45,TURN11,T))
    ink=ease(CLOSE-.02,CLOSE+.08,T)*(1-up_(OPEN,OPEN+.55,T));beat=.80+.55*kick(T,[s_ for s_,_ in EAT11],.20);blue=B11(T,[OPEN],gaze=look,cam=c[0],lamp=(1.4,1.2,1.2),blink=[CLOSE+.02,107.95],inner=(hue11(T) if ink>0 else BLUE,max(.52*ink*beat,.05)),key=(-.5,.55,.60,.045+.10*an,.048+.10*an,.085+.17*an),bl=10.,bright=1.1)
    M11=np.asarray(blue['nose'],float)+-.012*fwd11+V(0,-.028,0);L=lights11(T,M11)
    parts=[];lights=[[.95,.55,.75,*(np.array([1.,.50,.25])*.045)],[-.5,.35,-.55,*(np.array([.45,.35,1.])*.030)],[.3,3.,-1.,*(np.array([.42,.46,1.])*1.6*an)]];R=[]
    for q,c_,k,old_ in L.values():
        parts+=dot(q,.0050,c_,.85*k);lights.append([*(q+V(0,.03,0)),*(c_*.0011*k)])
        if old_ is not None:parts+=[[*q,*old_,.0040,*(c_*.55*k),0.]]                                                                                       # and a tail, so that the eye can follow
    b=T-OPEN
    if 0<=b:
        y=.02+.25*b+23.8*(b/2)**3.1;q=V(NOSE11[0],NOSE11[1]+y,NOSE11[2])
        if q[1]<34:c_=np.array([1.,.86,.70]);k=2.2*up_(0,.05,b);parts+=dot(q,.0050,c_,.85*k);lights.append([*(q+V(0,.03,0)),*(c_*.0011*k)])                       # and out they come again, all colours in one
    for i,(s_,n) in enumerate(SING11[:6]):R+=t.ring(T,s_,SPOT11[i][0],SPOT11[i][2],n,.55,speed=.32,width=.007,life=2.6,r0=.02,crests=3)
    for s_,i in EAT11[1:]:R+=t.ring(T,s_-.42,SPOT11[i][0],SPOT11[i][2],SING11[i][1],.30,speed=.30,width=.006,life=1.4,r0=.015,crests=1)
    R+=t.ring(T,CLOSE+.18,0,0,BLUE,.5,speed=.5,width=.010,life=2.0,r0=.12,crests=2)+t.ring(T,OPEN,0,0,(1.,.86,.7),.7,speed=.7,width=.012,life=2.4,r0=.12,crests=3)
    p_,l_,_=THREAD(T,(),c[0]);away=ease(110.9,112.2,T);seen=up_(107.9,109.4,T);g=G.umbrella(T,(U11[0],U11[1]+7.*away,U11[2]),19.,beats=[ANSWER],light=[ANSWER-1.05],lit=[(ANSWER-.02+.0*i,i,RGB[t.COLOURS[i%7]],.92,False) for i in range(16)] if T>ANSWER-.1 else [],open_=1.,bright=(.10+.16*seen+1.0*an)*(1-.8*away),eye=c[0],rain=1.0)
    foc=float(np.linalg.norm(np.asarray(c[0])-V(.04,.12,.07)));q=dict(cam=c,focus=foc,K=mix(26.,5.,up_(108.2,109.6,T)),expo=6.8,amp=.0010,gsky=.42,gstar=.85,turn=.925,famb=(.0035+.004*an,.0030+.005*an,.0085+.014*an));q=together(q,t.field(26,((-26,26),(.9,9),(-46,-9)),T,12,near=[(-2.15,.66,-1.9,.42),(1.75,1.35,-3.6,.5),(-3.75,1.75,-4.6,.6),(.35,1.0,-4.4,.5)],fire=1-.35*ink),dict(parts=np.concatenate([np.asarray(parts,float).reshape(-1,11),p_]),lights=np.array(lights)))
    return contact(t.waves(G.into(q,blue,dict(g,rings=[]),rings=.5),R),T)
# ================================================================ 12  the smallest knocks
PAT=cue(12,'pat');LAMP12=V(.52,.0,-.16);S12=.30;YAW12=.50
def poke12(w,T,dt):
    for k,a in zip(PAT,(1.,.7)):
        if hit(k,T,dt):w.drop(0,.02,.075,-.020*a)
        if hit(k+.09,T,dt):w.drop(0,.02,.055,.011*a)
LAND12=dict(act='land',way=(4.68,-3.2,-1.95),on=(112.17,112.50,112.80))                       # behind the lantern, where the picture would be empty: small, middle, tall
ASLEEP12=[(-7.4,-15.),(-4.9,-20.5),(-3.6,-11.2),(-1.9,-16.5),(-.2,-22.),(1.5,-13.2),(3.2,-19.),(5.4,-14.6),(7.3,-20.),(8.4,-11.8),(10.6,-16.4),(12.6,-21.),(14.4,-13.4),(17.2,-18.)]                       # all the other lanterns have lain down on the water and burn low: everybody waits
B12=F.Frog('blue',(0,0,YAW12),S12,fine=True).hop(PAT[0],(0,0,YAW12),air=.36,pre=.42).hop(PAT[1],(0,0,YAW12),air=.18,pre=.08)
B12.body(lambda T:dict(pitch=-.12*F.soft5(112.3,112.75,T)*F.soft5(113.25,112.95,T),dy=-.02*F.soft5(112.3,112.75,T)*F.soft5(113.25,112.95,T)-.030*F.soft5(114.7,115.6,T),dz=.05*F.soft5(114.7,115.6,T)))
t.LENS[12]=[[112.17,(-.62,.20,1.42),(.16,.165,-.05),34.],[114.17,(-.50,.185,1.24),(.17,.150,-.05),34.],[116.18,(-.42,.175,1.12),(.17,.135,-.05),34.]]
@act(*t.CUT[12],((-1.6,-2.,4.,1024,.75),poke12))
def smallest_knocks(T):
    c=t.lens(12,T,hand=.3*up_(113.9,113.6,T));fl=1-.66*up_(115.45,115.95,T);look=mix(V(.35,.42,1.),V(.10,-.03,.28),ease(112.45,112.8,T));look=mix(look,V(-.1,.45,1.2),ease(113.30,113.6,T));look=mix(look,V(.12,-.10,.26),ease(114.25,114.9,T))
    blue=B12(T,[],gaze=look,cam=c[0],lamp=(1.2,.35,.35),blink=[112.62,114.62],lids=1.+.12*up_(114.9,115.4,T),head=(0,.0,.34*ease(114.95,115.75,T)),inner=(BLUE,.05),key=(-.55,.45,.60,.020,.026,.060),amb=.7,bl=12.)
    q=dict(cam=c,focus=float(np.linalg.norm(np.asarray(c[0])-V(0,.12,.06))),K=12.,expo=6.8,amp=.0008,gsky=.46,gstar=.9,famb=(.0026,.0024,.0075),lampk=.13);q=together(q,t.lamps(T,[(x+.02*math.sin(T*.5+i),.0,z,.95+.1*math.sin(i*2.3),(.50+.10*math.sin(i*3.1+T*.8))*mix(1.,.62,1-(fl-.34)/.66)) for i,(x,z) in enumerate(ASLEEP12)],seed=40),t.rosy(T,LAMP12,.36,fl))
    q['bodies']=list(q.get('bodies',[]))+CR.crane(T,LAND12['way'],'land',on=LAND12['on'],detail=1,cam=c,key=(-.75,.30,.45,.16*fl+.02,.090*fl+.02,.066*fl+.03));r=[]
    for s_,a in zip(PAT,(1.,.8)):r+=t.ring(T,s_,0,.02,(.46,.50,.95),.34*a,speed=.62,width=.015,life=2.6,r0=.06,crests=4,fade=.9)
    return contact(t.waves(G.into(q,blue),r,bend=.42),T)
# ================================================================ 13  the ground answers
S13=dict(at=(0,-8.8,-2.2),yaw=-.35,size=22.);KNOCK=cue(13,'knock');ORDER=G.plate_order(S13['at'],S13['yaw'],S13['size'],(0,0));LIT13=[(r[0],r[1],r[2],(.62 if i==0 else 1.15-.040*i) if i<13 else (.62,.55,.55,.55,.55,.30)[i-13],r[4]) for i,r in enumerate(W_.answer(ORDER))]
RING13=[(3.7*math.cos(a)+.12*math.sin(i*5),.0,-.1+3.7*math.sin(a),.42) for i,a in enumerate(np.arange(11)*TAU/11+.2)]
FROG13=dict(zip([n for n in t.CHOIR if n!='blue'],[(2.75*math.cos(a),-.1+2.75*math.sin(a)) for a in np.arange(6)*TAU/6+.5]));PLATE13=cue(13,'plate')[0]
B13=F.Frog('blue',(0,-.1,2.6),.36,fine=True).hop(PLATE13,(0,-.1,2.6-1.9),air=.30,pre=.30)                                    # it has knocked, and the answer is so large that it jumps;  where it lands the first plate lights up
def seams(g,seam=1.,field_=1.):
    """how bright the edges between the plates are, and the plates themselves (the last 28 stuffs of the shell: 14 edges, 14 plates)"""
    b=dict(g['bodies'][-1] if len(g['bodies'][-1]['M'])>=28 else g['bodies'][0]);M=np.array(b['M'],np.float32).reshape(-1,16).copy();M[-28:-14,8:11]*=np.asarray(seam,np.float32);M[-14:,8:11]*=field_;b['M']=np.ascontiguousarray(M);return dict(g,bodies=[b if len(x['M'])==len(b['M']) else x for x in g['bodies']])
@act(*t.CUT[13])
def answers(T):
    c=t.lens(13,T,roll=180-5*up_(118,124.1,T));lift=ease(119.6,123.05,T);far=up_(118.5,122.5,T);dk=.02+.98*up_(117.3,121.6,T)**1.3;wk=up_(116.9,117.7,T);g=G.salt(T,**S13,notes=[],wake=mix(.17*up_(116.25,116.95,T),.004+.206*up_(118.,123.,T),wk),lit=LIT13,feet=(0,0),head_up=.12+1.60*lift,turn_=.30*lift,open_=.95*up_(121.6,123.0,T),smile=1.,gaze=c[0],key=(-.35,.80,-.48,.085*dk,.100*dk,.140*dk),cam=c[0],lamp=(-20,60,-20),pool=[(0,0,4.5,.8*up_(116.9,117.6,T))])
    q=dict(cam=c,focus=float(np.linalg.norm(np.asarray(c[0]))),K=4.,expo=6.6,amp=.0010,gsky=mix(.80,.42,wk),gstar=mix(6.,.85,wk),floor=mix(1.8,1.,wk),famb=tuple(np.array([.0035,.0030,.0085])*mix(2.1,1.,wk)),deep=(mix(.0024,.0085,wk),mix(.0026,.0055,wk),mix(.0085,.0270,wk),.22*(.022/.22)**wk));q=together(q,t.field(40,((-62,62),(3,16),(-50,40)),T,13,near=[(-3.6,5.2,3.0,.8),(4.6,8.8,-4.2,.9),*RING13]),t.rosy(T,(.62,.0,.35),.40,1.))
    u=[T-s_ for s_ in KNOCK];R=[];fr=[]
    for x,a in zip(u,(1.,.8)):
        if 0<x<3.6:
            for j,(w_,l_) in enumerate(((.13,.36),(.075,.20),(.055,.13),(.045,.085))):                              # one great crest and three finer ones after it, as water does it
                r_=.3+8.*x-j*(.62+.10*x)
                if r_>.05:R.append([0,-.2,r_,w_*(1+.45*x)*min(1.,.30+r_*.26),*(np.array([1.,.47,.13])*a*l_*math.exp(-x/1.1)*min(1,x/.06)),0.])
    g=seams(g,1.,.80);g['bodies']=[dict(b,amb=b.get('amb',1.)*dk,bl=b.get('bl',1.)*mix(.25,1.,dk)) for b in g['bodies']]        # until the ground answers there is only dark water under them
    fr.append(B13(T,[],cam=c[0],lamp=(0,6,0),gaze=(0,-.5,-1.),inner=(BLUE,.10+.55*far),key=(.2,.9,.3,.10,.09,.13)))
    for i,(n,(x,z)) in enumerate(FROG13.items()):fr.append(G.frog(T,(x,0,z),p.to((x,0,z),(0,0,0))+math.pi/2*0,SIZE_[n]*1.3,KIND[n],[],seed=i*.37,glow=.55+.75*far,halo=.9+1.3*far,cam=c[0]))
    return t.waves(G.into(q,g,*fr),R,bend=1.4)
# ================================================================ 14  seven lamps on a hill
RISE14=path((124.18,-4.35),(124.52,-3.92),(125.2,-2.95),(126.02,-1.62),(127.03,.02),(128.,1.33),(129.,2.24),(130.,2.55));HEAD14=lambda T:(5.4,float(RISE14(T)[0]),-12.5);HILL=('red','orange','violet','green','teal','rose','blue');LAMP14=cue(14,'lamp');BREATH=cue(14,'breath')[0];BIG14=1.7
LIT14=[(a,18,RGB[n],.15,False) for a,n in zip(LAMP14,HILL)]+[(cue(14,'eye')[0] if cue(14,'eye') else 128.18,18,(1.,.52,.14),.34,True)]                       # every lamp runs through the lines of her skin in its own colour, and when she looks they stay golden, like her shell
def salt14(T,eye=None):return G.salt_at(T,HEAD14(T),math.pi-.90,19.,head_up=.05,parts=('head',),wake=.55,open_=.66*up_(127.5,128.25,T)+.10*swell(T,[129.69],.3,.8),smile=.75,breath=up_(130.1,130.8,T)*(1-up_(BREATH,132.4,T)),wet=.85,notes=[],lit=LIT14,hold=.9,neck=(9.5,-9.,-9.5),gaze=mix(V(-1.,1.6,6.),V(-5.,.9,-3.5),up_(129.0,129.69,T)),cam=eye,lamp=(-6.,7.,2.),key=(-.62,.40,.66,.205,.164,.144))
_S={}
def spots14():
    if 14 not in _S:c=t.lens(14,128.2,0.);_S[14]=[s_['spot'] for s_ in G.seats(salt14(128.2,c[0]),c)][::-1]                          # red on the brow, which comes out first, and the last ones down the neck
    return _S[14]
def ways14(g):
    """where water runs on her: 170 ways, each from somewhere on top always downhill over the skin, until it can only fall.   in her own measure.   downhill is taken at one fixed second, so that every piece of the film finds the same ways"""
    if 'ways' not in _S:
        from scipy.spatial import cKDTree
        P,M=(np.asarray(v,float) for v in G.salt.__globals__['headclay']()[:2]);P,M=P[::6],M[::6];dn=salt14(128.2)['turn'].T@V(0,-1.,0);K=cKDTree(P);r=np.random.default_rng(14);w=np.nonzero(M@dn<-.35)[0];w=w[r.integers(0,len(w),170)];X=P[w].copy();N=M[w].copy();L=[X+N*.004]
        for _ in range(40):
            d=dn-N*(N@dn)[:,None];X=X+d/np.maximum(np.linalg.norm(d,axis=1),.25)[:,None]*.022;i=K.query(X)[1];X,N=P[i].copy()*.5+X*.5,M[i].copy();L.append(X+N*.004)
        _S['ways']=(np.array(L),r.random(170),r.uniform(.75,1.3,170))
    return _S['ways']
def pour14(g,T):
    """the water that comes up with her runs down over her skin in small bright beads with a tail, and the line where she stands in it shines.   the faster she rises the more"""
    v=max(float(RISE14(T)[0]-RISE14(T-.1)[0])/.1,0.);L,ph,sp=ways14(g);n,m=L.shape[:2];o=[];W=np.einsum('ij,nmj->nmi',g['turn'],L)*g['hs']+g['head'];run=1.15*g['hs']*.022;k=up_(124.7,125.6,T)*(1-up_(128.2,131.6,T))
    if k>.01:
        for q in range(2):                                                                                       # two beads on every way, one after the other
            per=2.3/sp;c=T/per+ph+q*.5;u=(c%1.)*per;s_=(.35*u+.55*u*u)*sp*1.9/(g['hs']*.022);j=np.arange(m);e_=k*ss(0,.25,u)*(.55+.45*np.sin(ph*40+q))
            for l_,(b0,b1,li,ra) in enumerate(((0,.9,1.,.017),(.9,2.6,.34,.012),(2.6,5.2,.12,.010))):
                x0,x1=np.clip(s_-b0,0,n-1.001),np.clip(s_-b1,0,n-1.001);f=lambda x:W[x.astype(int),j]*(1-(x%1.))[:,None]+W[x.astype(int)+1,j]*(x%1.)[:,None];A_,B_=f(x0),f(x1);on=(A_[:,1]>.03)&(B_[:,1]>.03)&(s_<n+2);o.append(np.concatenate([A_,B_,np.full((m,1),ra),np.array([.86,.76,1.])*(li*e_)[:,None]*.75,np.zeros((m,1))],1)[on])
    X=np.concatenate([b['V'][:,:3] for b in g['bodies']]);w=np.nonzero(np.abs(X[:,1]-.03)<.03)[0]
    if len(w)>60:                                                                                            # the line where she stands in the water
        C_=X[w].mean(0);a=np.arctan2(X[w,2]-C_[2],X[w,0]-C_[0]);h=((a+math.pi)/TAU*150).astype(int)%150;d=np.hypot(X[w,0]-C_[0],X[w,2]-C_[2]);R_=np.zeros(150);np.maximum.at(R_,h,d);ok=R_>0;j=np.arange(150);R_=np.interp(j,j[ok],R_[ok]);R_=np.convolve(np.r_[R_[-3:],R_,R_[:3]],np.ones(7)/7,'valid')+.05;an=(j+.5)/150*TAU-math.pi;P_=np.stack([C_[0]+R_*np.cos(an),np.full(150,.02),C_[2]+R_*np.sin(an)],1);e_=(.05+.10*min(v/1.4,1.))*(.6+.4*np.sin(j*.9+T*2.3)*np.sin(j*.37-T*1.4));o.append(np.concatenate([P_,np.roll(P_,-1,0),np.full((150,1),.030),np.array([.70,.60,.90])*e_[:,None],np.zeros((150,1))],1))
    return o
@act(*t.CUT[14])
def hill(T):
    c=t.lens(14,T);g=salt14(T,c[0]);gust=up_(BREATH-.05,BREATH+.30,T)*(1-up_(BREATH+.5,132.2,T));sw=gust*.9
    q=dict(cam=c,focus=16.,K=8.,expo=6.7,amp=.0012,gsky=.45,deep=DARK);q=together(q,t.field(66,((-40,40),(4,24),(-90,-26)),T,12,near=[(-1.2-sw*.35,3.4,-5.5),(-6.2-sw*.35,4.6,-9.),(1.2-sw*.3,6.4,-10.),(-6.6-.25*sw,1.15,-5.6,.5),(-3.5-.3*sw,1.75,4.4,.42)]))
    look={w:(1.6,3.4,-14) for w in p.WHO};a=p.group((-.9,0,-6.4),0.);act_={w:[p.look(v,.9)] for w,v in look.items()};act_['smallest']=[p.do('point',up_(124.8,125.3,T)*(1-up_(129,130,T))),p.look((1.6,3.0,-14),.9)]
    q=together(q,dict(bodies=p.five(T,a,act_,key=(.70,.45,-.55,.040,.026,.026),amb=.32,bl=3.,wind=.3+1.5*gust,habits=True)));S_=G.seats(g,spots=spots14());fr=[];w_=G.runoff(g,T,124.3,131.5,n=150);wp=np.array(w_[0],float).reshape(-1,11);wp[:,7:10]*=.6*up_(131.0,128.0,T)+.03;wp=np.concatenate([wp,*pour14(g,T)]);g=dict(g,parts=wp,rings=w_[1])
    for i,n in enumerate(HILL):
        s_=S_[i];on=up_(LAMP14[i]-.05,LAMP14[i]+.03,T)
        if s_['at'][1]>-.3:fr.append(G.frog(T,s_['at'],math.atan2(c[0][0]-s_['at'][0],c[0][2]-s_['at'][2])+.35*math.sin(i*2.),SIZE_[n]*BIG14,KIND[n],[LAMP14[i]],seed=i*.37,up=s_['up'],seat=3.,glow=.75*on,halo=.55,cam=c[0],rings=[]))
    if T>BREATH-.1:                                                                                          # what she breathes out: soft, warm, over them and away
        n_=np.asarray(g['nose'],float)+V(-.3,.9,.4);st=more.steam(T,n_,(-.90,.02,.44),(BREATH,),lamps=[[-6,3,-6,.30,.19,.12]],amb=(.060,.048,.080),long=1.3,seed=5,size=9.,wind=(-1.2,.25,.5),thick=4.5);q['parts']=np.concatenate([np.asarray(q.get('parts',np.zeros((0,11))),float).reshape(-1,11),st])
    return G.into(q,g,*fr)
# ================================================================ 15  the dance on her back: a roundabout of light
BOW,LEAP,ARMS,FEET=cue(15,'bow')[0],cue(15,'leap')[0],cue(15,'arms')[0],cue(15,'light')[1];CLAP15=cue(15,'clap')[0];M15=V(0,0,-2.4);DOWN15=cue(15,'light')[0]
STROKE15=lambda T:2.05+1.5*(T-132.18)/8.          # above the water between .4 and 1.5: never there
BIG15=(DOWN15,CLAP15,LEAP,ARMS,FEET);SMALL15=(132.54,DOWN15,134.53,CLAP15,LEAP,137.17,ARMS,FEET,139.5)                     # on these seconds they land: the heavy ones only on the strong sounds, the small ones in between too
R15=dict(red=3.75,rose=3.35,orange=3.6,teal=3.35,violet=3.55,blue=3.35,green=3.3);TH15={n:i*TAU/7+.35 for i,n in enumerate(R15)};SPIN15=.33;Z15=2.05
def round15(n,T,out=0.):a=TH15[n]+SPIN15*(T-132.19);r=R15[n]+out;return (M15[0]+r*math.sin(a),M15[2]+r*math.cos(a),a+math.pi/2-.10)
F15={}
for _n in R15:
    _big=_n in('red','orange','violet');_f=F.Frog(_n,round15(_n,132.19),SIZE_[_n]*Z15*(1.15 if _n=='blue' else 1.),fine=False);_o=132.19
    for _t in (BIG15 if _big else SMALL15):
        _l=_t+(0. if _n!='blue' else .0);_gap=_l-_o;_a=min({'red':.36,'orange':.40,'violet':.42}.get(_n,.36),_gap*.62);_f.hop(_l,round15(_n,_l),air=_a,pre=min(.36,_gap-_a-.07),hard={'red':1.5,'orange':1.2,'violet':1.1}.get(_n,.7));_o=_l
    F15[_n]=_f
_g=np.random.default_rng(15);_N=760;DUST15=dict(a=_g.uniform(0,TAU,_N),r=3.9+3.6*_g.random(_N)**.8,y=.45+5.4*_g.random(_N)**1.35,w=_g.uniform(.75,1.3,_N),p=_g.uniform(0,TAU,_N),k=_g.uniform(.4,1.,_N)**2,c=_g.integers(0,7,_N),b=_g.random(_N))
def dust15(T,eye):
    """hundreds of small lights that go round with them, higher and higher; on every sound a wave of light climbs through them"""
    D=DUST15;u=T-132.19;a=D['a']+(SPIN15*1.15*D['w'])*u;y=D['y']+.16*np.sin(u*1.1+D['p'])+.10*u*D['b'];r=D['r']+.25*np.sin(u*.7+D['p']*2);P_=np.stack([M15[0]+r*np.sin(a),y,M15[2]+r*np.cos(a)],1);dt=.004;a2=a-(SPIN15*1.15*D['w'])*dt*1.;Q=np.stack([M15[0]+r*np.sin(a2),y-.002,M15[2]+r*np.cos(a2)],1)
    k=D['k']*(.75+.25*np.sin(T*(2+2*D['b'])+D['p']))
    for s_ in BIG15:
        v=T-s_
        if 0<=v<2.2:k=k*(1+2.4*np.exp(-((y-5.*v)/.8)**2)*math.exp(-v/1.2))
    C=np.array([RGB[n] for n in t.COLOURS])[D['c']];C=np.where(D['b'][:,None]<.55,np.array([1.,.66,.30]),C);e=np.asarray(eye,float);d=np.linalg.norm(P_-e,axis=1);h_=(e-M15)*[1,0,1];h_/=np.linalg.norm(h_);fr_=((P_-M15)@h_)/r;k=k*ss(1.6,3.2,d)*(1-.92*ss(.15,.65,fr_)*ss(4.2,2.6,y));R_=np.maximum(.0075,.0011*d);W=C*.55+.45*C.max(1,keepdims=True);z=np.zeros((_N,1))
    return np.concatenate([np.concatenate([P_,Q,R_[:,None],W*(k*1.7)[:,None],z],1),np.concatenate([P_,Q,R_[:,None]*4.5,C*(k*.055)[:,None],z],1)])
S15=dict(at=(.2,-2.15,-2.7),yaw=-.55,size=8.2);ORDER15=G.plate_order(S15['at'],S15['yaw'],S15['size'],(0,-2.4))
t.LENS[15]=[[132.19,(-5.9,4.0,6.6),(-.2,1.15,-2.3),50.],[136.19,(.2,4.3,8.4),(0,1.15,-2.4),50.],[140.19,(3.8,3.85,7.6),(.15,1.30,-2.4),50.]]
@act(*t.CUT[15])
def dance(T):
    c=t.lens(15,T);q=dict(cam=c,focus=float(np.linalg.norm(np.asarray(c[0])-M15))-1.2,K=9.,expo=6.6,amp=.0009,gsky=.42,turn=.908,deep=(.003,.006,.020,.045),r0=.16);q=together(q,t.field(44,((-40,40),(3,24),(-90,-18)),T,12))
    beat=kick(T,BIG15,.55,.05);q=together(q,dict(bodies=CR.crane(T,(0,-2.4,0),'dance',who=0,bow=BOW,leap=LEAP,cam=c,detail=1,size=1.75,key=(-.2,.75,.60,.16,.125,.13))));R=[];fr=[]
    for n,f_ in F15.items():
        on=kick(T,[x for x in f_.falls and [q_[0] for q_ in f_.falls]],.50);x,z=f_.state(T)[0][:2];fr.append(f_(T,[],gaze=(0,1.1,-2.4) if n in('blue','rose') else None,cam=c[0],lamp=(0,3.,-2.4),inner=(RGB[n],.05+.17*on),key=(0,.9,.35,.060+.05*beat,.050+.05*beat,.075+.06*beat)))
        for s_,a_,b_,h in f_.falls:R+=t.ring(T,s_,a_,b_,n,.55*min(h,1.),speed=.95,width=.022,life=1.7,r0=.12*SIZE_[n]/.4,crests=2,fade=.8)
    lit=[(s_+.035*o_,n,RGB[t.COLOURS[(n+2*j)%7]],.62,s_==FEET) for j,s_ in enumerate(BIG15) for o_,n in enumerate(ORDER15)]                     # every landing runs out through the plates in colours;  the last one stays
    g=G.salt(T,**S15,notes=[],stroke=STROKE15(T),wake=.30,lit=lit,feet=(0,-2.4),parts=('shell','limbs'),cam=c[0],pool=[(0,-2.4,4.,.22)],key=(.2,.85,.45,.030,.036,.060));g=seams(g,(1.35,.78,.30),.85+.35*up_(FEET-.02,FEET+.45,T)*(1-.5*up_(138.9,140.1,T)))
    u=G.umbrella(T,(0,6.9,-2.4),8.8,beats=[BOW,CLAP15,ARMS],light=[DOWN15-1.0,ARMS-1.0],lit=t.petals(8,.40),bright=.50,eye=c[0],rain=1.)
    q=G.into(q,g,*fr);u['bodies']=[dict(b_,ss=2) for b_ in u['bodies']];q=G.into(q,u,rings=.35);q['parts']=np.concatenate([np.asarray(q.get('parts',np.zeros((0,11))),float).reshape(-1,11),dust15(T,c[0])]);return contact(t.waves(q,R),T)
# ================================================================ 16  the oldest and the smallest
W16=(.26,.08);PRESS16=(.145,.006);                                                            # how far before her the smallest sits, and how deep its palm presses into her soft nose (metres)
LID=cue(16,'lid')[0];SING16=[(c['t'],c['colour']) for c in t.cues(16,'sing')];S16=.30;TOUCH=SING16[0][0]
t.LENS[16]=[[140.19,(.13,.25,1.62),(.35,.25,-.10),36.],[144.19,(.16,.225,1.30),(.385,.225,-.10),36.]]
def fine_eye(f):
    """her eye is as large as the picture here: the same eye with a finer net, so that the lantern in it has a clean edge"""
    def g(*a,**k):
        d=G.salt.__globals__;old=d['eye_'];d['eye_']=lambda *x,**y:old(*x,**dict(y,n=300,m=760))
        try:return f(*a,**k)
        finally:d['eye_']=old
    return g
def salt16(T,eye,touch=(),lit=None,gaze=(-.03,.12,-.12)):return G.salt_at(T,(1.17,.195,-.36),math.pi/2+.30,3.35,parts=('head',),wake=.20,open_=.80*(1-up_(142.55,LID,T)),smile=.35+.65*up_(142.3,LID,T),notes=[],calm=1.,touch=touch,neck=(2.1,-1.5,-.7),gaze=gaze,cam=eye,lamp=(-1.0,1.5,2.2),key=(-.45,.45,.80,.10,.070,.058),wet=.0,lit=lit,hold=.8)
def edge16(g,c,y=.10):
    """the place on her nose that the lens sees as its outline, y metres above the water: there a foot that lies on it is seen from the side, and nobody has to guess whether it touches"""
    V_=g['bodies'][0]['V'];X=V_[V_[:,9]!=10,:3].astype(float);e,a=(np.asarray(v,float) for v in c[:2]);f=t.unit(a-e);r=t.unit(np.cross(f,[0,1,0]));k=np.nonzero(abs(X[:,1]-y)<.004)[0];s=((X[k]-e)@r)/((X[k]-e)@f);return G.spot(g,X[k[s.argmin()]],.03)
@act(*t.CUT[16])
def oldest(T):
    c=t.lens(16,T,hand=0.)
    if 16 not in _S:
        g0=fine_eye(salt16)(142.,c[0]);sp=edge16(g0,t.lens(16,142.2,hand=0.));N_,O_=G.on_skin(g0,sp);yw=math.pi/2-.12;fw,sd=V(math.sin(yw),0,math.cos(yw)),V(math.cos(yw),0,-math.sin(yw));at_=N_*[1,0,1]-fw*PRESS16[0]+sd*.055;al=V(0,1,0);al=al-O_*(al@O_);b=F.Frog('blue',(at_[0],at_[2],yw),S16,fine=True)
        b.body(lambda T:dict(dz=.06*F.soft5(140.2,TOUCH,T)+.035*F.soft5(142.7,LID,T),dy=.02*F.soft5(140.2,TOUCH,T)+.004*math.sin(T*2.1),pitch=.16*F.soft5(140.15,TOUCH-.05,T)-.04*F.soft5(142.6,LID,T)))
        b.hand('L',lambda T:(N_+O_*(.055*(1-F.soft5(TOUCH-.20,TOUCH,T))-PRESS16[1])+V(0,.03,0)*(1-F.soft5(140.25,TOUCH,T)),O_,F.soft5(139.95,TOUCH-.10,T),al));_S[16]=(sp,N_,O_,b,at_)
    sp,N_,O_,b,at_=_S[16];s0,l0=max(((s_,np.array(RGB[n])) for s_,n in SING16 if T>s_-.034),key=lambda a:a[0],default=(0,np.zeros(3)));l=l0*kick(T,[s0],.75);u=T-s0
    g=fine_eye(salt16)(T,c[0],(),[(s_,18,RGB[n],.42,False) for s_,n in SING16]+[(LID,18,(1.,.52,.17),.40,True)],mix(V(-.45,.55,.35),V(-.02,.17,-.14),ease(140.05,TOUCH+.05,T)));V0=g['bodies'][0]['V'];d_=np.linalg.norm(V0[:,:3]-N_.astype(np.float32),axis=1);skin=(V0[:,9]<2.5)|(V0[:,9]==9);M0=np.array(g['bodies'][0]['M'],np.float32).reshape(-1,16);M0[2,8:11]=M0[1,8:11]
    if l.max()>0:                                                                                           # her lines and what shines in her skin have the pure colour of the tone, and go back to gold
        q_=l/float(l.max());k_=float(kick(T,[s0],1.0));gold=np.array([1.,.50,.15]);M0[:3,8:11]=mix(M0[:3,8:11],q_,k_)
        if len(M0)>9:M0[9,8:11]=mix(gold,q_,k_)
    g['bodies'][0]['M']=np.ascontiguousarray(M0);far_=0.
    for s_,n in SING16:                                                                                     # each tone sets out under the foot in its own colour and runs through her skin, wider and weaker; her golden lines take it over as it passes
        v=T-s_
        if not -.034<v<2.4:continue
        f_=.06+.62*max(v,0)**.8;w=(np.exp(-((d_-f_)/(.07+.10*max(v,0)))**2)*.62*math.exp(-max(v,0)/.80)+.90*ss(f_+.05,f_*.2,d_)*math.exp(-max(v,0)/.42))*(1+min(v,0)/.034)*skin;w=np.clip(w,0,.9)[:,None].astype(np.float32);V0[:,6:9]=V0[:,6:9]*(1-w)+np.asarray(RGB[n],np.float32)*W16[0]*w;nx=min([x_ for x_,_ in SING16 if x_>s_],default=1e9);V0[:,13]+=w[:,0]*W16[1]*(1-up_(nx-.03,nx+.30,T))*math.exp(-max(v,0)/.9)
        far_=max(far_,f_)
    V0[:,13]*=.36*(1-.85*ss(far_,far_+.30,d_)*(1-up_(LID,LID+.1,T)))
    ey=np.asarray(g['eyes'][1 if g['eyes'][1][2]>g['eyes'][0][2] else 0],float)
    blue=b(T,[],gaze=mix(ey,N_+V(0,.08,0),.25*up_(141.,141.6,T)),cam=c[0],lamp=(-1.0,1.5,2.2),blink=[141.35],lids=1-.93*ease(LID-.30,LID+.12,T),inner=(l0 if u<9 and T>TOUCH-.04 else BLUE,.05+.30*float(l.max())),key=(-.55,.45,.70,.060,.066,.105))
    q=dict(cam=c,focus=float(np.linalg.norm(np.asarray(c[0])-mix(at_+[0,.10,0],ey,.30))),K=17.,expo=6.6,amp=.0010,gsky=.42,deep=MURK);q=together(q,t.field(44,((-30,30),(1.6,16),(-60,-9)),T,12,size=.8,near=[(-1.15,.95,-1.6,.40),(-.95,.30,-.9,.30),(-.35,1.55,-2.9,.5)]))
    q['lights']=np.array([*[list(r) for r in q.get('lights',[])],[*(N_+O_*.07+V(0,0,.05)),*(l*.0060)]]);q=G.into(q,g,blue);q['parts']=np.concatenate([np.asarray(q.get('parts',np.zeros((0,11))),float).reshape(-1,11),np.array([[*(N_+O_*.008),*(N_+O_*.008+1e-4),w_,*(l*k),0.] for w_,k in((.010,.07),(.040,.045),(.14,.010))],float)]);R=[]
    for s_,n in SING16:R+=t.ring(T,s_,at_[0],at_[2],n,.34,speed=.45,width=.010,life=2.0,r0=.10,crests=2)
    return contact(t.waves(q,R),T)
# ================================================================ 17  everybody, once: the picture for the wall.  a tower of guests in a wreath of lanterns, and the water doubles it
KN=cue(17,'knock');WAVE=cue(17,'wave')[0];LIGHT17=cue(17,'light');WORD17=[c['t'] for c in t.cues(17,'word')]
M17=V(0,0,-4.);S17=dict(at=(0,.15,-4.),yaw=math.pi,size=7.2);U17=(0,8.35,-4.);R17=8.3;PEOPLE17=V(0,0,12.6);Z17=3.3;CS17=3.5;WR17=15.4
t.LENS[17]=[[144.19,(0,5.0,28.6),(0,1.35,-4.),54.],[152.2,(0,4.7,26.6),(0,1.25,-4.),54.]]
AT17={n:(x,M17[2]+z) for n,x,z in(('orange',-5.0,.4),('rose',-3.5,2.7),('teal',-1.95,3.9),('green',1.95,3.9),('violet',3.35,2.5),('red',5.1,.2))}
STROKE17=lambda T:4.3+2.35*ease(147.3,WAVE,T)+.10*math.sin(T*.9)                                     # her arms: they lie low, and when the family waves they are wide open
def ground17(g,at):
    """where the shell is under each place: its highest skin there"""
    if 17 not in _S:
        X=g['bodies'][0]['V'];o=[]
        for x,z in at:d=np.hypot(X[:,0]-x,X[:,2]-z);k=np.nonzero(d<.35)[0];o.append(int(k[X[k,1].argmax()]))
        _S[17]=o
    X=g['bodies'][0]['V'];return [(X[i,:3].astype(float),X[i,3:6].astype(float)) for i in _S[17]]
def crane17(T,way,c):
    """on top of everybody: she stands, bows on 148.19, calls to the sky, leaps, and lands on the last knock with open wings"""
    k=dict(who=0,apart=0.,bow=LIGHT17[1],leap=KN[3]);P_=CR.plan('dance',CR._sw(way,'dance',CS17),**k)
    if not hasattr(P_,'calm17'):
        r0=P_.root;P_.root=lambda x:(lambda q_:(q_[0],q_[1],q_[2]+.95*(1-ease(148.25,149.7,x))))(r0(x))     # at first from the side, and with the call she turns to us                                                                              # before her first bow the dance would turn her round: there she simply stands
        f0=P_.bars;P_.bars=lambda x:max(f0(x),0.);P_.calm17=1
        for i in(0,1):r=[q_ for q_ in P_.st.r[i] if q_[1]>P_.t0];P_.st.r[i]=[(-1e9,*r[0][1:])]+r[1:]
    return CR.crane(min(T,KN[3])+.22*max(T-KN[3],0),way,'dance',size=CS17,detail=1,cam=c,key=(.1,.6,.75,.15,.12,.13),**k)
def wreath17(T):
    """27 lanterns, one on top and thirteen pairs down to the water; the mirror makes it round.   with the first word it closes: every tone lights a pair, from the water upwards, and the kick the one on top;  with the second word its light climbs once more"""
    L=[]
    for j in range(14):
        n=13-j;t0=WORD17[n] if j else LIGHT17[0];t1=WORD17[13+n] if j else KN[3];f_=.05+.50*up_(t0-.02,t0+.03,T)+.75*kick(T,[t0],.35)+.45*kick(T,[t1],.45)+.55*kick(T,[KN[3]],.9)+.22*sum(kick(T,[x_],.3) for x_ in KN[:3])
        for sg in((1,-1) if j else (1,)):k=sg*j;a=math.pi/2+k*(math.pi/2-.055)/13;L.append((M17[0]+WR17*math.cos(a)+.05*math.sin(T*.5+k),max(WR17*math.sin(a)-.62,.02)+.05*math.sin(T*.6+k*2),M17[2]-1.,1.25,f_))
    return t.lamps(T,L,seed=70)
@act(*t.CUT[17])
def everybody(T):
    c=t.lens(17,T,hand=.2);pe,pl=W_.everybody();pe=[(a_,b_,c_,.72*d_,e_) for a_,b_,c_,d_,e_ in pe];rise=up_(KN[0]-.05,KN[0]+.1,T)
    g2=G.salt(T,**S17,stroke=STROKE17(T),notes=[],calm=1.,wake=.30,lit=pl+[(144.19,p_,None,.55,True) for p_ in range(19)],feet=(M17[0],M17[2]),head_up=.22,open_=.9,smile=1.,key=(.15,.9,.40,.138,.184,.276),gaze=(0,3.,20),cam=c[0],lamp=(0,8,10))
    g1=G.umbrella(T,U17,R17,beats=[LIGHT17[0],LIGHT17[1],KN[3]],lit=pe,light=[144.2,LIGHT17[0]-1.1,LIGHT17[1],KN[1]],bright=.36,eye=c[0],rain=1.)
    for b_ in g1['bodies']:
        if len(b_['V'])>1e5:b_['ss']=2                                                                    # so far away 4 samples a point do as well as 9: .7 s a picture less
    sg=W_.sing(144.,152.3,extra=[(KN[0],x) for x in t.COLOURS]+[(KN[3],x) for x in t.COLOURS]);fr=[];gr=ground17(g2,list(AT17.values())+[(0.,M17[2]+.2)])
    for (n,(x,z)),(p_,n_) in zip(AT17.items(),gr):i=t.CHOIR.index(n);fr.append(G.frog(T,p_-n_*.03,math.atan2(x*.5,6.),SIZE_[n]*Z17,KIND[n],sg[i],seed=i*.37,up=mix(V(0,1,0),n_,.6),seat=4.,glow=.25+.35*rise,halo=.28 if n in('red','orange') else .45,cam=c[0],gaze=(0,2.,25),rings=[]))
    hd=G.spot(g2,g2['head']+V(0,3.,.5),.3) if 170 not in _S else _S[170];_S[170]=hd;p_,n_=G.on_skin(g2,hd);i=t.CHOIR.index('blue');fr.append(G.frog(T,p_-n_*.03,0.,SIZE_['blue']*Z17*1.25,KIND['blue'],sg[i],seed=i*.37,up=n_,seat=1.4,glow=.35+.35*rise,halo=.4,cam=c[0],gaze=(0,2.,25),rings=[]))      # the smallest sits on the head of the oldest
    q=dict(cam=c,focus=28.,K=4.,expo=6.6,amp=.0010,gsky=.42,deep=(.003,.006,.020,.05));q=together(q,wreath17(T),t.field(40,((-80,80),(2,44),(-140,-45)),T,12))
    a=up_(WAVE-.8,WAVE,T);q=together(q,dict(bodies=p.five(T,p.group(PEOPLE17,0.),{w:[p.do('wave' if p.has('wave') and w in('father','teen','smallest') else 'cheer',a,**({} if p.has('wave') and w in('father','teen','smallest') else dict(hop=.6))),p.do('up',.5)] for w in p.WHO},key=(.0,.6,-.8,.05,.045,.05),amb=.3,bl=3.,lod=1,habits=True)))
    top=gr[-1][0];b=crane17(T,(top[0],top[2],math.pi/2),c)
    for x in b:x['V'][:,1]+=top[1]-.02
    q['bodies']=q['bodies']+t.feathers(b,T,144.,152.2,.6)
    q=G.into(q,g1,g2,*fr);q['lights']=np.concatenate([np.asarray(q['lights'],float).reshape(-1,6),[[0,3.4,9.5,.62,.50,.36]]]);return q                                        # a lamp before her face, so that it does not stand dark before her bright shell
# ================================================================ 18  one more invitation
RUN=cue(18,'run');OFF=cue(18,'off')[0];HER=t.model('whale')
def _air(way,to,speed):
    """from the last thing her run knows, in one bow, to where she is lost"""
    from scipy.interpolate import CubicHermiteSpline as H_;P_=CR.plan('takeoff',way,on=tuple(RUN),off=OFF);b=P_.tb;h=H_([b,159.],[P_.cs(b),to],[P_.cs(b,1),speed]);return tuple((x,*h(x)) for x in(155.75,156.5,157.3,158.1,159.))
WAY18=(-3.,-9.5,-.95);AIR=_air(WAY18,(6.5,10.5,-62.),(.9,2.4,-13.))
OUT18=dict([('orange',cue(18,'shadow')[1]),('red',cue(18,'shadow')[2])]+[(c['colour'],c['t']) for c in t.cues(18,'sing')])
GO18=dict(way=WAY18,on=tuple(RUN),off=OFF,air=AIR)
def shadow(T):
    """where she is: every corner of her, metres.   only for a mask"""
    d=5.0*(T-154.19)+22.4;st=float(np.interp(T,[152,155.0,155.82,157.2,159],[0,1.4,4.6,6.4,7.4]));pts=((-26,-7.2,-31),(-12,-6.4,-33),(4,-6,-34.5),(20,-6,-38),(40,-7,-44));w=HER.whale(T,pts,d/SC18,SC18,st,amp=1.25,roll=14,fine=0);return w['V'][:,:3]
SC18=1.
def shade(q,T,dark=.80):
    """her shadow: no body.   where she is the mirror gives back less, and her edge glints a little"""
    a=up_(153.75,154.6,T)*up_(157.8,156.3,T)
    if a<=0:return q
    X=shadow(T);q=dict(q);old=q.get('afterU')
    def f(U,c):
        if old:old(U,c)
        H_,W_i=U.shape[:2];k=540./W_i;d=X-np.array([c.px,c.py,c.pz]);z=d@np.array([c.fx,c.fy,c.fz]);x=(c.cx+c.f*(d@np.array([c.rx,c.ry,c.rz]))/z)*k;y=(c.cy-c.f*(d@np.array([c.ux,c.uy,c.uz]))/z)*k;m=np.zeros((int(H_*k),540),np.float32);x,y=np.round(x).astype(int),np.round(y).astype(int);g=(x>=0)&(x<540)&(y>=0)&(y<m.shape[0]);m[y[g],x[g]]=1
        m=cv2.erode(cv2.dilate(m,np.ones((5,5),np.uint8)),np.ones((5,5),np.uint8));s_=cv2.GaussianBlur(m,(0,0),2.2);e=np.clip(cv2.GaussianBlur(m,(0,0),1.6)-cv2.GaussianBlur(m,(0,0),5.),0,1);s_,e=(cv2.resize(v,(W_i,H_),interpolation=cv2.INTER_CUBIC) for v in(s_,e));U*=(1-a*dark*np.clip(s_,0,1)+a*.55*e)[...,None].astype(np.float32)
    q['afterU']=f;return q
@act(*t.CUT[18])
def invitation(T):
    q=dict(STILL,focus=40.,K=8.);k={n:up_(OUT18[n]+.55,OUT18[n]-.02,T)*(.9+.1*math.sin(T*1.7+x)) for n,(x,z) in t.POINTS.items()};u=t.points(T,[(n,*t.POINTS[n],k[n]) for n in t.POINTS]);c=STILL['cam'];go=up_(158.9,157.,T)
    if len(u):q['partsU']=u
    if go>0:q['bodies']=CR.crane(T,GO18['way'],'takeoff',on=GO18['on'],off=GO18['off'],air=GO18['air'],detail=1,cam=c,key=(-.5,.5,.6,.10*go,.08*go,.11*go),fade=go)
    if T<158.:
        r=[]
        for s_,x,z,h in CR.rings(act='takeoff',**GO18):r+=t.ring(T,s_,x,z,(.72,.60,.80),.17*min(h,1.),speed=.9,width=.020,life=2.2,r0=.08,crests=2)
        q=t.voice(q,T,152.80,153.60,.60);q=shade(q,T);q=contact(t.on_water(q,r),T)
    return settle(q,T,158.,158.95,(158.93,159.25))                                      # the last point goes out on the last note, not before it
# ================================================================ by itself: pictures and measuring
def main(a):
    import show
    if a[0]=='pictures':show.pictures(a[1:])
    elif a[0]=='flash':
        for x,y in((104.2,112.1),(116.2,120.),(124.2,132.1),(132.2,140.1),(144.2,152.1),(152.3,157.)):show.flash(x,y)
    elif a[0]=='motion':                                                                                 # the largest way of any corner between two pictures: metres, and dots of a picture 1920 wide
        for n in [int(x) for x in a[1:]] or range(11,19):
            i0,i1=(int(round(x*FPS)) for x in t.CUT[n]);j=[k for k,q in enumerate(film.acts) if abs(q[0]-t.CUT[n][0])<.01][0];R=[]
            for i in range(i0+1,i1-2,4):
                A_,B_=(film.moment(j,k) for k in(i,i+1));e,at_,fov=(np.asarray(v,float) for v in A_['cam'][:3]);f_=t.unit(at_-e);r_=t.unit(np.cross(f_,[0,1,0]));u_=np.cross(r_,f_);px=540/math.tan(math.radians(float(fov))/2)
                for k,(x,y) in enumerate(zip(A_.get('bodies',[]),B_.get('bodies',[]))):
                    X,Y=x['V'][::7,:3].astype(float),y['V'][::7,:3].astype(float)
                    if X.shape!=Y.shape:continue
                    d=np.linalg.norm(Y-X,axis=1);pr=lambda Q:np.stack([((Q-e)@r_),((Q-e)@u_)],1)/np.maximum((Q-e)@f_,.3)[:,None]*px;s_=pr(X);w=np.linalg.norm(pr(Y)-s_,axis=1);w[((X-e)@f_<.35)|(abs(s_[:,0])>960)|(abs(s_[:,1])>540)]=0;R.append((w.max(),d.max(),i/FPS,k))
            R.sort(reverse=True);print(f'shot {n}: largest step {max(q[1] for q in R)*100:.0f} cm;  on the screen '+', '.join(f'{q[0]:.0f} dots at {q[2]:.2f} (body {q[3]}, {q[1]*100:.0f} cm)' for q in R[:4]),flush=True)
    elif a[0]=='same':x=film.draw(0).astype(int);print('the last picture against the first: largest difference',abs(film.draw(film.N-1).astype(int)-x).max(),'of 255')          # stars and grain count down to the last one: more.settle
    else:sys.argv=['acts_b.py',*a];film.main()
HERE_=os.path.dirname(os.path.abspath(__file__))
