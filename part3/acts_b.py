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
import more,heavens as H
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
t.LENS.update({16:[[140.19,(.22,.26,1.62),(.42,.26,-.10),36.],[144.19,(.25,.25,1.46),(.46,.255,-.10),36.]],
               13:[[116.18,[0,8.6,.5],[0,-4,-.2],52],[118.18,[.1,14.5,.3],[.1,-6,-.7],52],[120.18,[.3,28.5,-1.],[.3,-6,-2.4],54],[122.18,[.9,43,-3.2],[.9,-6,-4.1],58],[124.18,[1.2,62,-3.7],[1.2,-6,-4.4],58]],
               17:[[144.19,[0,25,43],[0,10.4,-24],62],[152.2,[0,23.5,40.5],[0,10.4,-24],62]]})
# ================================================================ 11  a light to hold: seven small lights for the smallest
SING11=[(c['t'],c['colour']) for c in t.cues(11,'sing')];CLOSE,OPEN,ANSWER=cue(11,'close')[0],cue(11,'open')[0],cue(11,'answer')[0];BLUE=np.array(RGB['blue'])
YAW11=.52;S11=.30;P11=V(0,0,0);fwd11=V(math.sin(YAW11),0,math.cos(YAW11));side11=V(math.cos(YAW11),0,-math.sin(YAW11));NOSE11=fwd11*.225+V(0,.150,0);TOP11=5.2
THREAD=threads([(NOSE11[0],TOP11,NOSE11[2],TOP11-.17)],wind=.006,seed=4,dew=1.6,seen=2.2)
SPOT11=[fwd11*math.cos(a)*r+side11*math.sin(a)*r+V(0,.012,0) for a,r in((-.95,.27),(.62,.33),(-.42,.36),(1.12,.27),(.18,.42),(-1.45,.27))]                                # where they lie down on the water, a half circle before it
TURN11=109.85;B11=F.Frog('blue',(0,0,YAW11),S11,fine=True).hop(TURN11,(-.03,-.05,YAW11+math.pi-1.22),air=.34,pre=.34)                         # then it hears the light arrive up there, and turns round in one hop
B11.body(lambda T:dict(dz=.085*F.soft5(CLOSE-.26,CLOSE+.0,T)*F.soft5(CLOSE+.55,CLOSE+.12,T)-.03*F.soft5(CLOSE-.52,CLOSE-.26,T)*F.soft5(CLOSE,CLOSE-.2,T)-.05*F.soft5(OPEN-.5,OPEN-.05,T)*F.soft5(109.4,109.0,T),       # it leans to the last one, and takes it;  then it sits up
                       dy=.020*F.soft5(CLOSE-.3,CLOSE,T)*F.soft5(CLOSE+.4,CLOSE+.1,T)-.030*F.pulse(T,CLOSE+.22,.2,.14)+.014*math.sin(T*7.5)*F.ss(CLOSE+.3,CLOSE+.7,T)*F.ss(OPEN,OPEN-.4,T),
                       pitch=-.05*F.soft5(104.3,104.8,T)*F.soft5(106.1,105.8,T)+.05*F.soft5(CLOSE-.3,CLOSE,T)*F.soft5(CLOSE+.5,CLOSE+.1,T)+.20*F.soft5(OPEN-.35,OPEN+.25,T)*F.soft5(109.5,109.1,T)+.12*F.soft5(TURN11+.05,TURN11+.6,T)))
HUE11=[(CLOSE,'violet'),(106.67,'blue'),(106.90,'teal'),(107.15,'green'),(107.40,'orange'),(107.65,'red'),(107.90,'rose'),(OPEN,'rose')]
def hue11(T):
    """what colour it is from inside: one after another"""
    x=[a for a,_ in HUE11];C=np.array([RGB[n] for _,n in HUE11]);u=float(np.interp(T,x,np.arange(len(x))));i=int(min(u,len(x)-2));f=u-i;return C[i]*(1-ss(.25,.75,f))+C[i+1]*ss(.25,.75,f)
def lights11(T):
    """the little lights: (place, colour, how bright)"""
    o=[]
    for i,(s_,c) in enumerate(SING11):
        if T<s_-1.3:continue
        last=i==len(SING11)-1;hang=V(NOSE11[0],.235 if not last else NOSE11[1]+.006,NOSE11[2]);u=float(np.clip((T-s_+1.3)/(1.3 if last else .92),0,1));q=V(hang[0],mix(TOP11,hang[1],1-(1-u)**1.5),hang[2]);col=np.array(RGB[c]);k=up_(s_-1.3,s_-1.,T)*(1+.9*kick(T,[s_],.22))
        if not last:
            v=float(soft5(s_-.42,s_,T));q=mix(q,SPOT11[i],v)+V(0,.050*math.sin(math.pi*v),0);q=q+V(.006*math.sin(T*1.3+i*2),0,.006*math.cos(T*1.1+i*3))*up_(s_,s_+.5,T)     # from the end of the thread it floats down to the water
            back=T-OPEN-.10-.07*i
            if back>0:a_=1.1*i+3.2*back;r_=.30*math.exp(-back*1.7);z_=V(NOSE11[0]+r_*math.cos(a_),.20+3.0*back**2.0,NOSE11[2]+r_*math.sin(a_));q=mix(q,z_,ease(0,.45,back))
        else:
            q=q+V(.004*math.sin(T*2.1),.004*math.sin(T*1.7),0);k*=1-up_(CLOSE-.05,CLOSE+.03,T)                                                      # this one it swallows
        o.append((q,col,k))
    b=T-OPEN
    if b>=0:
        c=np.array([1.,.86,.70]);o.append((V(NOSE11[0],NOSE11[1]+.02+.25*b+23.8*(b/2)**3.1,NOSE11[2]),c,2.2*up_(0,.05,b)))                                         # and out it comes again, all colours in one
    return [q for q in o if q[0][1]<34]
t.LENS[11]=[[104.18,(.66,.165,1.06),(.07,.150,.08),32.],[106.7,(.60,.155,.93),(.075,.140,.09),32.],[108.1,(.57,.145,.90),(.07,.150,.08),33.],[109.95,(.50,.075,.83),(-.02,.56,-.08),64.],[111.3,(.50,.072,.82),(-.02,.57,-.08),64.],[112.17,(.51,.075,.84),(-.02,.55,-.08),64.]]
_u11=t.unit(V(-.52,0,-.91));U11=V(.50,0,.83)+_u11*31.+V(0,25.5,0)
@act(*t.CUT[11])
def hold(T):
    c=t.lens(11,T);an=kick(T,[ANSWER],.95,.10)*up_(112.17,111.3,T);L=lights11(T);who=[(s_,SPOT11[i] if i<6 else NOSE11) for i,(s_,_) in enumerate(SING11)];look=NOSE11+V(0,.9,0)*(1-up_(104.2,104.5,T))+V(0,.35,.05)
    for s_,q in who:look=mix(look,q,ease(s_-.30,s_-.02,T))                                                    # from one to the next
    look=mix(look,V(.50,.16,.95),ease(CLOSE+.35,CLOSE+.75,T));look=mix(look,V(NOSE11[0]-.05,.35+2.0*max(T-OPEN,0)**2,NOSE11[2]-.6*max(T-OPEN,0)),ease(OPEN-.15,OPEN+.15,T));look=mix(look,V(U11[0]*.5,13.,U11[2]*.5),ease(TURN11-.45,TURN11,T))
    ink=ease(CLOSE+.02,CLOSE+.22,T)*(1-up_(OPEN,OPEN+.55,T));beat=1+.35*kick(T,[106.67,106.85,107.15,107.35],.22);blue=B11(T,[OPEN],gaze=look,cam=c[0],lamp=(1.4,1.2,1.2),blink=[CLOSE+.02,CLOSE+.36],inner=(hue11(T) if ink>0 else BLUE,max(.52*ink*beat,.05)),key=(-.5,.55,.60,.045+.10*an,.048+.10*an,.085+.17*an),bl=10.,bright=1.1)
    parts=[];lights=[[.95,.55,.75,*(np.array([1.,.50,.25])*.045)],[-.5,.35,-.55,*(np.array([.45,.35,1.])*.030)],[.3,3.,-1.,*(np.array([.42,.46,1.])*1.6*an)]];R=[]
    for (q,c_,k) in L:parts+=dot(q,.0050,c_,.85*k);lights.append([*(q+V(0,.03,0)),*(c_*.0011*k)])
    for i,(s_,n) in enumerate(SING11[:6]):R+=t.ring(T,s_,SPOT11[i][0],SPOT11[i][2],n,.55,speed=.32,width=.007,life=2.6,r0=.02,crests=3)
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
    c=t.lens(13,T,roll=180-5*up_(118,124.1,T));lift=ease(119.6,123.05,T);far=up_(118.5,122.5,T);dk=.02+.98*up_(117.3,121.6,T)**1.3;wk=up_(116.9,117.7,T);g=G.salt(T,**S13,notes=[],wake=.004+.206*up_(118.,123.,T),lit=LIT13,feet=(0,0),head_up=.12+1.60*lift,turn_=.30*lift,open_=.95*up_(121.6,123.0,T),smile=1.,gaze=c[0],key=(-.35,.80,-.48,.085*dk,.100*dk,.140*dk),cam=c[0],lamp=(-20,60,-20),pool=[(0,0,4.5,.8*up_(116.9,117.6,T))])
    q=dict(cam=c,focus=float(np.linalg.norm(np.asarray(c[0]))),K=4.,expo=6.6,amp=.0010,gsky=.42,deep=(mix(.0015,.0085,wk),mix(.0018,.0055,wk),mix(.0045,.0270,wk),.6*(.022/.6)**wk));q=together(q,t.field(40,((-62,62),(3,16),(-50,40)),T,13,near=[(-3.6,5.2,3.0,.8),(4.6,8.8,-4.2,.9),*RING13]),t.rosy(T,(.62,.0,.35),.40,1.))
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
RISE14=path((124.18,-6.4),(125.2,-3.9),(126.05,-.6),(126.7,1.25),(127.3,2.15),(128.,2.55));HEAD14=lambda T:(5.4,float(RISE14(T)[0]),-12.5);HILL=('red','orange','violet','green','teal','rose','blue');LAMP14=cue(14,'lamp');BREATH=cue(14,'breath')[0];BIG14=1.7
LIT14=[(a,18,RGB[n],.15,False) for a,n in zip(LAMP14,HILL)]+[(cue(14,'eye')[0] if cue(14,'eye') else 128.18,18,(1.,.52,.14),.34,True)]                       # every lamp runs through the lines of her skin in its own colour, and when she looks they stay golden, like her shell
def salt14(T,eye=None):return G.salt_at(T,HEAD14(T),math.pi-.90,19.,head_up=.05,parts=('head',),wake=.55,open_=.66*up_(127.5,128.25,T)+.10*swell(T,[129.69],.3,.8),smile=.75,breath=up_(130.1,130.8,T)*(1-up_(BREATH,132.4,T)),wet=.85,notes=[],lit=LIT14,hold=.9,neck=(9.5,-9.,-9.5),gaze=mix(V(-1.,1.6,6.),V(-5.,.9,-3.5),up_(129.0,129.69,T)),cam=eye,lamp=(-6.,7.,2.),key=(-.62,.40,.66,.105,.084,.074))
_S={}
def spots14():
    if 14 not in _S:c=t.lens(14,128.2,0.);_S[14]=[s_['spot'] for s_ in G.seats(salt14(128.2,c[0]),c)][::-1]                          # red on the brow, which comes out first, and the last ones down the neck
    return _S[14]
@act(*t.CUT[14])
def hill(T):
    c=t.lens(14,T);g=salt14(T,c[0]);gust=up_(BREATH-.05,BREATH+.30,T)*(1-up_(BREATH+.5,132.2,T));sw=gust*.9
    q=dict(cam=c,focus=16.,K=8.,expo=6.7,amp=.0012,gsky=.45,deep=DARK);q=together(q,t.field(66,((-40,40),(4,24),(-90,-26)),T,12,near=[(-1.2-sw*.35,3.4,-5.5),(-6.2-sw*.35,4.6,-9.),(1.2-sw*.3,6.4,-10.),(-6.6-.25*sw,1.15,-5.6,.5),(-3.5-.3*sw,1.75,4.4,.42)]))
    look={w:(1.6,3.4,-14) for w in p.WHO};a=p.group((-.9,0,-6.4),0.);act_={w:[p.look(v,.9)] for w,v in look.items()};act_['smallest']=[p.do('point',up_(124.8,125.3,T)*(1-up_(129,130,T))),p.look((1.6,3.0,-14),.9)]
    q=together(q,dict(bodies=p.five(T,a,act_,key=(.70,.45,-.55,.040,.026,.026),amb=.32,bl=3.,wind=.3+1.5*gust,habits=True)));S_=G.seats(g,spots=spots14());fr=[];w_=G.runoff(g,T,124.3,131.5);wp=np.array(w_[0],float).reshape(-1,11);wp[:,7:10]*=.34*up_(130.4,127.0,T)+.03;g=dict(g,parts=wp,rings=w_[1])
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
LID=cue(16,'lid')[0];SING16=[(c['t'],c['colour']) for c in t.cues(16,'sing')];S16=.30;TOUCH=SING16[0][0]
def fine_eye(f):
    """her eye is as large as the picture here: the same eye with a finer net, so that the lantern in it has a clean edge"""
    def g(*a,**k):
        d=G.salt.__globals__;old=d['eye_'];d['eye_']=lambda *x,**y:old(*x,**dict(y,n=300,m=760))
        try:return f(*a,**k)
        finally:d['eye_']=old
    return g
@fine_eye
def salt16(T,eye,touch=()):return G.salt_at(T,(1.17,.195,-.36),math.pi/2+.30,3.35,parts=('head',),wake=.20,open_=.80*(1-up_(142.55,LID,T)),smile=.35+.65*up_(142.3,LID,T),notes=[],calm=1.,touch=touch,neck=(2.1,-1.5,-.7),gaze=(.02,.10,.30),cam=eye,lamp=(-1.0,1.5,2.2),key=(-.45,.45,.80,.10,.070,.058),wet=.0)
@act(*t.CUT[16])
def oldest(T):
    c=t.lens(16,T,hand=0.)
    if 16 not in _S:
        g0=salt16(142.,c[0]);nz=np.asarray(g0['nose'],float);sp=G.spot(g0,(nz[0]+.035,.135,nz[2]+.17),.04);N_,O_=G.on_skin(g0,sp);d=V(-1.,0,.30);d/=np.linalg.norm(d);at_=N_*[1,0,1]+d*.165;yw=math.atan2(N_[0]-at_[0],N_[2]-at_[2]);b=F.Frog('blue',(at_[0]-.02,at_[2],yw),S16,fine=True)
        b.body(lambda T:dict(dz=.10*F.soft5(140.2,TOUCH,T),dy=.02*F.soft5(140.2,TOUCH,T)-.02*F.ss(142.8,143.8,T),pitch=.34*F.soft5(140.15,TOUCH-.05,T),roll=.05*F.soft5(140.2,TOUCH,T)));b.hand('R' if d[2]<0 else 'L',lambda T:(N_+O_*.004,O_,F.soft5(140.10,TOUCH,T),V(0,.75,0)+d*-.8));_S[16]=(sp,N_,O_,b,at_)
    sp,N_,O_,b,at_=_S[16];l=max(((s_,np.array(RGB[n])*kick(T,[s_],.60,.05)) for s_,n in SING16 if T>s_-.05),key=lambda a:a[0],default=(0,np.zeros(3)))[1];g=salt16(T,c[0],[(*N_,.12,tuple(l))]);ey=np.asarray(g['eyes'][1 if g['eyes'][1][2]>g['eyes'][0][2] else 0],float)
    blue=b(T,[LID+.3] if False else [],gaze=mix(ey,N_+V(0,.06,0),.35*up_(141.,141.6,T)),cam=c[0],lamp=(-1.0,1.5,2.2),blink=[141.35,LID+.02],inner=(l/max(l.max(),1e-3) if l.max()>.05 else BLUE,.05+.30*float(l.max())),key=(-.55,.45,.70,.060,.066,.105))
    q=dict(cam=c,focus=float(np.linalg.norm(np.asarray(c[0])-mix(at_+[0,.10,0],ey,.30))),K=17.,expo=6.6,amp=.0010,gsky=.42,deep=MURK);q=together(q,t.field(44,((-30,30),(1.6,16),(-60,-9)),T,12,size=.8,near=[(-1.15,.95,-1.6,.40),(-.95,.30,-.9,.30),(-.35,1.55,-2.9,.5)]))
    q['lights']=np.array([*[list(r) for r in q.get('lights',[])],[*(N_+O_*.07+V(0,0,.05)),*(l*.0042)]]);q=G.into(q,g,blue);q['parts']=np.concatenate([np.asarray(q.get('parts',np.zeros((0,11))),float).reshape(-1,11),np.array([[*(N_+O_*.02),*(N_+O_*.02+1e-4),w_,*(l*k),0.] for w_,k in((.016,.22),(.05,.09),(.16,.016))],float)]);R=[]
    for s_,n in SING16:R+=t.ring(T,s_,at_[0],at_[2],n,.34,speed=.45,width=.010,life=2.0,r0=.10,crests=2)
    return contact(t.waves(q,R),T)
# ================================================================ 17  everybody, once
KN=cue(17,'knock');WAVE=cue(17,'wave')[0];S17=dict(at=(16.8,-10.5,-19),yaw=-.62,size=22.);BACK17=V(15.3,0,-11.);U17=(-43,36,-66);WORD17=[c['t'] for c in t.cues(17,'word')][:13]
FLY17=((142.,-14,17.5,27),(146.5,-5.5,18.8,26.5),(151.,3.5,21.,25.5),(154.,10,23.,24))
@act(*t.CUT[17])
def everybody(T):
    c=t.lens(17,T);pe,pl=W_.everybody();rise=up_(KN[0]-.05,KN[0]+.1,T);g1=G.umbrella(T,U17,27.,beats=[144.19,148.19,KN[1]],lit=pe,light=[144.2,146.69-1.1,148.2,KN[1]],bright=.52,eye=c[0]);g1['bodies']=[dict(b,mirror=.4) for b in g1['bodies']]
    g2=G.salt(T,**S17,notes=[],wake=.17,lit=pl,head_up=.45,open_=.75,smile=.8,key=(.15,.9,.40,.060,.080,.120),gaze=(0,3,-10),cam=c[0],pool=[(BACK17[0],BACK17[2],6.,.7)]);sg=W_.sing(144.,152.3,extra=[(KN[0],x) for x in t.COLOURS]);fr=[];wh={}
    for i,n in enumerate(t.CHOIR):a_=-2.7+i*.9;x,z=BACK17[0]+4.6*math.sin(a_),BACK17[2]+3.6*math.cos(a_);wh[n]=(x,z);fr.append(G.frog(T,(x,0,z),math.atan2(-x*.3,1.),SIZE_[n]*1.7,KIND[n],sg[i],seed=i*.37,glow=.35+.5*rise,halo=.7,cam=c[0]))
    br=.8+.35*sum(up_(x-.1,x+.1,T) for x in cue(17,'lantern'));rg=[(BACK17[0]+3.4*math.cos(a),.0,BACK17[2]+2.9*math.sin(a),.5) for a in np.arange(9)*TAU/9]
    q=dict(cam=c,focus=70.,K=3.,expo=6.6,amp=.0011,gsky=.42,deep=(.003,.006,.020,.016));q=together(q,t.field(106,((-60,60),(1.5,46),(-120,0)),T,12,fire=br,near=[(-13.,18.5,22.,1.),(15.,21.,20.,1.),(-21.,11.,8.,1.),(25.,12.,2.,1.),*rg]))
    a=up_(WAVE-.8,WAVE,T);q=together(q,dict(bodies=p.five(T,p.group(BACK17,0.),{w:[p.do('wave' if p.has('wave') and w in('father','teen','smallest') else 'cheer',a,**({} if p.has('wave') and w in('father','teen','smallest') else dict(hop=.6))),p.do('up',.5)] for w in p.WHO},key=(.0,.6,-.8,.10,.085,.10),lod=1,habits=True)))
    b=CR.crane(T,FLY17,'fly',rate=1.0,detail=0,cam=c,key=(.3,.5,.7,.13,.11,.12));q['bodies']=q['bodies']+t.feathers(b,T,144.,152.2,.6);q=t.on_water(q,W_.rings(T,wh,speed=2.4,width=.07,power=.5));return H.into(G.into(q,g1,g2,*fr),H.figures(T,'frog',WORD17,at=(27.5,8.9),size=14.5,roll=3.,light=2.,body=.75,start=144.25))                       # and the smallest one stands in the sky: a thread for every tone of the word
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
