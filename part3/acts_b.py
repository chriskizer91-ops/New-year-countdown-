"""THE GUESTS, shots 11 to 18: a light to hold, the smallest knocks, the ground answers, seven lamps on a hill, the dance, the oldest and the smallest, everybody once, one more invitation.   T is the second of the song.   see show.py, tones.py, people.py
     python3 part3/acts_b.py still 113.9 123.4 150.6      only this half (SIZE=960x540: quick ones), into nightshow/out/<name>/look
     python3 part3/acts_b.py pictures [123.4 ...]         full size into part3/pictures, and the sheet of this half
     python3 part3/acts_b.py motion | flash | same        measured: how even the bodies move, how often a quarter of the picture flashes, is the last picture the first one dot for dot
   order: small tools, PEOPLE (their hands, one function for each gesture), the eight shots, measuring.   what differs from the story stands in CHANGES.md"""
import sys,os
if __name__=='__main__':                                                                                 # by itself: open the show with only this half, then use what the show opened
    os.environ['HALF']='b';HERE_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE_)
    import show,acts_b;acts_b.main(sys.argv[1:] or ['help']);sys.exit()
from show import film,act
from runner import *
import more
from more import STILL,settle,together,threads
import tones as t,people as p,bodies as BO
G=t.model('guests');CR=t.model('crane');WET=t.model('water','wet');fam=p.fam;W_=t.W_
RGB=t.RGB;KIND=t.KIND;SIZE_=t.SIZE;soft5=t.soft5;path=t.path;kick=t.kick;swell=t.swell
CLEAR=(.003,.006,.020,.022);MURK=(.004,.007,.022,.9);DARK=(.0022,.0030,.0105,.9)                                                    # how water looks into the deep: all of the turtle, or only what stands out of it
cue=lambda n,i:[c['t'] for c in t.cues(n,i)]
up_=lambda a,b,T:float(ss(a,b,T));ease=lambda a,b,T:float(soft5(a,b,T))
contact=lambda q,T,**k:WET.contact(q,T,**k)
def dot(q,r,c,k=1.):
    """a small light in the air: a core, a halo, a breath"""
    q=np.asarray(q,float);c=np.asarray(c,float);w=c*.55+.45*c.max();return [[*q,*(q+1e-4),r,*(w*1.7*k),0.],[*q,*(q+1e-4),r*2.6,*(c*.42*k),0.],[*q,*(q+1e-4),r*8,*(c*.035*k),0.]]
# where the camera goes another way than the story's: see CHANGES.md
t.LENS.update({13:[[116.18,[0,16,1],[0,-4,-.4],52],[118.18,[.1,20.5,.4],[.1,-6,-.9],52],[120.18,[.3,28.5,-1.],[.3,-6,-2.4],54],[122.18,[.9,43,-3.2],[.9,-6,-4.1],58],[124.18,[1.2,62,-3.7],[1.2,-6,-4.4],58]],
               17:[[144.19,[0,25,43],[0,10.4,-24],62],[152.2,[0,23.5,40.5],[0,10.4,-24],62]]})
# ================================================================ PEOPLE: models/family has pat, palm, touch and wave of its own now; mine stand in only where it has none.  exchange them here, nowhere else
def gesture(name,a,mine,**k):
    """-> (rows for acts, a function that lays hands or None)"""
    return (p.do(name,a,**k),None) if p.has(name) else ([],mine)
def _p_low(w,T,k):
    """over crouch: the chest goes down between the knees, the face stays to be seen"""
    v=lambda *a:np.radians(np.array(a,float));sw=.004*math.sin(T*.8);o=dict(hip=V(sw,-.545,-.10),rh=v(44,0,0),rw=v(24,0,0),rc=v(12,0,0),rn=v(-26,0,0),rd=v(-34,2*math.sin(T*.6),0));fam.both(o,q=V(.80,.35,1.),f=V(.075,0,.045,math.radians(30),math.radians(14)));return o
if 'low' not in fam.POSES:fam.POSES['low']=_p_low
FLAT=(.02,.02,.03,.05,.10,.35);BOWL=(.22,.20,.22,.28,.20,.25);FIST=(1.05,1.10,1.12,1.10,.75,0.)
def _give(b,j,wrist,a,h,bk,curl,pole=None):
    """a hand of b goes to a place in the world: where its wrist is, where the fingers point, where the back of the hand looks"""
    h=t.unit(h);bk=np.asarray(bk,float);bk=t.unit(bk-h*(bk@h));b.give(j,np.asarray(wrist,float),a,h,bk);b.o['k'+j]=mix(np.asarray(b.o['k'+j],float),V(*curl),a)
    if pole is not None:b.o['p'+j]=mix(np.asarray(b.o['p'+j],float),b.Y.T@np.asarray(pole,float),a)
def pat(b,j,where,high,a=1.,fwd=(0,0,1)):
    """a flat hand over the water: where it falls, how high it is just now.  the heel of the hand follows a little later than the fingers"""
    hs=b.d['hs'];f_=np.asarray(fwd,float);w=min(high*2.0,.55);h=f_*math.cos(w)+V(0,math.sin(w),0);_give(b,j,np.asarray(where,float)+V(0,high+.020*hs,0)-h*.085*hs,a,h,V(0,1,0)-f_*.2,FLAT,pole=V(0,.35,0)-f_*.6+b.Y@V(.8 if j=='L' else -.8,0,0))
def palm(b,j,where,close=0.,a=1.,fwd=(0,0,1)):
    """an open hand that looks up under a light; close 0..1: the fingers come round it"""
    hs=b.d['hs'];h=np.asarray(fwd,float)+V(0,mix(.10,.30,close),0);_give(b,j,np.asarray(where,float)-t.unit(h)*.088*hs+V(0,-.024*hs,0),a,h,V(0,-1,0),mix(np.array(BOWL),np.array(FIST),close),pole=V(0,-1.,0)+b.Y@V(.35 if j=='L' else -.35,0,-.6))
def rest_on(b,j,where,out,a=1.,fingers=(0,1,0)):
    """a hand lies on something: where, and the way out of it"""
    hs=b.d['hs'];out=t.unit(out);h=np.asarray(fingers,float);h=t.unit(h-out*(h@out));_give(b,j,np.asarray(where,float)+out*.016*hs-h*.070*hs,a,h,out,(.10,.08,.10,.14,.12,.55),pole=V(0,-1.,0)+out*.2)
def warm_hand(bodies,at,col,k,far=.13):
    """a light in a hand: the skin round it glows as red as what comes through it"""
    if k<=0:return bodies
    o=[]
    for b in bodies:
        V_=b['V'];d=V_[:,:3]-np.asarray(at,float);r=np.sqrt((d*d).sum(1));i=np.nonzero(((V_[:,9]==0)|(V_[:,9]==3))&(r<far))[0]                       # skin, and the wool of a mitten
        if not len(i):o.append(b);continue
        V2=V_.copy();M2=np.concatenate([b['M'],b['M'][:1]]).copy();M2[-1,8:11]=col;V2[i,9]=len(M2)-1;V2[i,13]=k*np.exp(-(r[i]/.045)**1.3)*np.clip((far-r[i])/.05,0,1);o.append(dict(b,V=np.ascontiguousarray(V2),M=np.ascontiguousarray(M2)))
    return o
# ================================================================ 11  a light to hold
PALM=V(0,1.24,.32);TEEN=V(-.42,0,-.06);SING11=[(c['t'],c['colour']) for c in t.cues(11,'sing')];CLOSE,OPEN,ANSWER=cue(11,'close')[0],cue(11,'open')[0],cue(11,'answer')[0]
NEST=[V(.030*math.cos(a)*(i>0),.010+.006*(i%2),.026*math.sin(a)*(i>0)) for i,a in enumerate(np.arange(7)*TAU/6)]
THREAD=threads([(PALM[0],5.2,PALM[2],5.2-PALM[1]-.02)],wind=.006,seed=4,dew=1.6,seen=2.2)
def lights11(T):
    """the little lights: (place, colour, how bright)"""
    o=[]
    for i,(s_,c) in enumerate(SING11):
        if T<s_-1.15:continue
        run=float(np.clip((T-s_+1.15)/1.15,0,1));q=V(PALM[0],mix(5.2,PALM[1],1-(1-run)**1.15),PALM[2])
        if T>s_:q=PALM+NEST[i]*up_(s_,s_+.35,T)
        back=T-OPEN-.05*i
        if back>0:q=mix(PALM+NEST[i],PALM,up_(0,.25,back))+V(0,2.2*back**2.2,0)
        o.append((q,np.array(RGB[c]),(1+.8*kick(T,[s_],.18))*up_(s_-1.15,s_-.9,T)))
    return [q for q in o if q[0][1]<5]
@act(*t.CUT[11])
def hold(T):
    c=t.lens(11,T);clo=up_(CLOSE-.42,CLOSE+.02,T)*(1-up_(OPEN-.40,OPEN+.02,T));an=kick(T,[ANSWER],.75,.10)*up_(112.17,111.3,T);yaw=p.to(TEEN,PALM+V(.10,0,.12));L=lights11(T);lum=sum(k for _,_,k in L);sm=.25+.75*up_(CLOSE-.3,CLOSE+.7,T);see=1-up_(OPEN+.05,OPEN+.8,T);wonder=up_(OPEN+.2,OPEN+.8,T)
    look=mix(PALM+V(.0,-.02,0),V(.30,3.3,1.5),up_(OPEN+.1,OPEN+1.3,T));f=V(math.sin(yaw),0,-math.cos(yaw));mo=V(-1.75,0,-2.3);row,own=gesture('palm',1.,lambda q:palm(q['teen'],'L',PALM,clo,1.,f),at=tuple(PALM+V(0,-.012,0)),shut=clo,side='L')
    B_=p.five(T,{'teen':(TEEN,yaw),'mother':(mo,p.to(mo,(-.4,0,0)))},{'teen':[p.look(look),p.do('smile',sm),p.do('up',.35*wonder),row],'mother':[p.look((-.3,1.5,0),.9),p.do('smile',.8)]},key=(-.55,.45,.62,.105+.02*an,.060+.05*an,.045+.12*an),wind=.10,hands=own,bl=11.)
    parts=[];lights=[[*V(.75,2.5,1.0),*(np.array([.22,.36,.95])*.36*an)],[*V(.8,1.7,-1.2),*(np.array([.62,.25,.95])*.05)]]
    for q,c_,k in L:
        lie=(1 if q[1]<PALM[1]+.2 else 0);parts+=dot(q,.0052,c_,k*(1-.55*lie)*(1-clo*lie));lights.append([*(q+V(0,.05,0)),*(c_*.0016*k*(1-.75*clo))])
    if lum>0:B_=[*warm_hand(B_[:1],PALM,(1.,.13,.03),1.9*min(lum/7,1)*(.22+.78*clo)*see),*B_[1:]]
    if clo*see>0:                                                                                            # what leaks out between the fingers
        gl=clo*see*(1+.10*math.sin(T*5.));FI=PALM+V(.012,-.020,.045);parts+=[[*a,*(a+1e-4),w_,*(np.array(rgb_)*k*gl),0.] for a,w_,k,rgb_ in((FI,.030,.16,(1.,.16,.03)),(FI,.075,.050,(1.,.10,.03)),(FI,.17,.006,(1.,.14,.06)))];lights.append([*(PALM+V(.10,.10,.10)),*(np.array([1.,.22,.07])*.010*gl)])
    p_,l_,_=THREAD(T,(),c[0]);g=G.umbrella(T,(2.,30.,-16.),24.,beats=[ANSWER],light=[ANSWER-1.12],open_=1.,bright=1.1+1.2*an,eye=c[0],rain=1.0)
    q=dict(cam=c,focus=float(np.linalg.norm(np.asarray(c[0])-V(-.30,1.45,.08))),K=30.,expo=6.8,amp=.0011,gsky=.38,gstar=.8,famb=(.0035+.004*an,.0030+.007*an,.0085+.020*an),bodies=B_);q=together(q,t.field(24,((-26,26),(.9,9),(-46,-12)),T,12,near=[(1.35,1.62,-2.6,.5),(-2.9,2.5,-6.,.8),(2.6,1.15,-5.2,.7)]))
    q['parts']=np.concatenate([np.asarray(parts,float).reshape(-1,11),p_,np.asarray(g['parts'],float).reshape(-1,11)]);q['lights']=np.array(lights);return contact(t.on_water(q,g['rings'],.28+1.6*an),T)
# ================================================================ 12  the smallest knocks
PAT=cue(12,'pat');SM12=V(.05,0,-.40);HAND12=V(-.07,0,-.12);LAMP12=V(.56,.02,-.13);high12=path((112.17,.30),(112.9,.30),(113.35,.215),(113.55,.21),(PAT[0],0.),(PAT[0]+.045,0.),(PAT[0]+.155,.10),(PAT[1],0.),(116.3,0.))
def poke12(w,T,dt):
    for k,a in zip(PAT,(1.,.8)):
        if hit(k,T,dt):w.drop(HAND12[0],HAND12[2]+.02,.060,-.017*a)
LAND12=dict(act='land',way=(1.9,-6.,-2.3),on=(112.17,112.50,112.80))
@act(*t.CUT[12],((-1.6,-2.,4.,1024,.75),poke12))
def smallest_knocks(T):
    c=t.lens(12,T,hand=.3*up_(114.3,114.0,T));h=float(high12(T)[0]);yaw=p.to(SM12,(.0,0,1.));dn=up_(112.40,112.90,T);go=up_(112.75,113.35,T);fl=1-.62*up_(115.45,115.95,T);wait=up_(114.3,115.2,T)
    look=mix(mix(V(.45,.45,.9),V(-.10,.30,.95),dn),V(-.05,.10,1.1),wait);row,own=gesture('pat',go,lambda q:pat(q['smallest'],'R',HAND12,h,go,V(.12,0,1)),at=tuple(HAND12),times=list(PAT),side='R');B_=p.five(T,{'smallest':(SM12,yaw)},{'smallest':[p.do('crouch'),*([] if own is None else [('low',mix(.35,1.,go))]),p.look(look,.95 if own is None else .62),p.do('smile',.12),row]},key=(.80,.30,.55,.085,.040,.022),wind=.12,hands=own,amb=.62,bl=13.)
    q=dict(cam=c,focus=float(np.interp(T,[112.17,116.18],[1.98,1.62])),K=30.,expo=6.8,amp=.0008,gsky=.10,gstar=.6,famb=(.0022,.0020,.0062),lampk=.13,bodies=B_);q=together(q,t.rosy(T,LAMP12,.36,fl))
    q['bodies']=q['bodies']+CR.crane(T,LAND12['way'],'land',on=LAND12['on'],detail=1,cam=c,key=(-.6,.4,.5,.05,.045,.09))
    r=[[HAND12[0],HAND12[2]+.02,.05+.62*u,.010+.018*u,*(np.array([1.,.55,.42])*.20*a*math.exp(-u/.7)*min(1,u/.05)),0.] for s_,a in zip(PAT,(1.,.75)) for u in [T-s_] if 0<u<2.4];return contact(t.on_water(q,r),T)
# ================================================================ 13  the ground answers
S13=dict(at=(0,-8.8,-2.2),yaw=-.35,size=22.);KNOCK=cue(13,'knock');ORDER=G.plate_order(S13['at'],S13['yaw'],S13['size'],(0,0));LIT13=[(r[0],r[1],r[2],(.62 if i==0 else 1.15-.040*i) if i<13 else (.62,.55,.55,.55,.55,.30)[i-13],r[4]) for i,r in enumerate(W_.answer(ORDER))]
AT13=dict(father=((.05,0,-.75),.2),mother=((.85,0,-.35),-.9),teen=((-.75,0,-.55),.9),child=((-.45,0,.35),2.2),smallest=((.25,0,.35),-2.7));RING13=[(2.5*math.cos(a)+.12*math.sin(i*5),.0,-.1+2.5*math.sin(a),.40) for i,a in enumerate(np.arange(11)*TAU/11+.2)]
FROG13=dict(zip(t.CHOIR,[(3.5*math.cos(a),-.1+3.5*math.sin(a)) for a in np.arange(7)*TAU/7+.5]))
def seams(g,seam=1.,field_=1.):
    """how bright the edges between the plates are, and the plates themselves (the last 28 stuffs of the shell: 14 edges, 14 plates)"""
    b=dict(g['bodies'][-1] if len(g['bodies'][-1]['M'])>=28 else g['bodies'][0]);M=np.array(b['M'],np.float32).reshape(-1,16).copy();M[-28:-14,8:11]*=np.asarray(seam,np.float32);M[-14:,8:11]*=field_;b['M']=np.ascontiguousarray(M);return dict(g,bodies=[b if len(x['M'])==len(b['M']) else x for x in g['bodies']])
@act(*t.CUT[13])
def answers(T):
    c=t.lens(13,T,roll=180-5*up_(118,124.1,T));lift=ease(119.6,123.05,T);far=up_(118.5,122.5,T);dk=.02+.98*up_(117.3,121.6,T)**1.3;wk=up_(116.9,117.7,T);g=G.salt(T,**S13,notes=[],wake=.004+.206*up_(118.,123.,T),lit=LIT13,feet=(0,0),head_up=.12+1.60*lift,turn_=.30*lift,open_=.95*up_(121.6,123.0,T),smile=1.,gaze=c[0],key=(-.35,.80,-.48,.085*dk,.100*dk,.140*dk),cam=c[0],lamp=(-20,60,-20),pool=[(0,0,4.5,.8*up_(116.9,117.6,T))])
    q=dict(cam=c,focus=float(np.interp(T,[116.2,124.2],[16,62])),K=4.,expo=6.6,amp=.0010,gsky=.42,deep=(mix(.0015,.0085,wk),mix(.0018,.0055,wk),mix(.0045,.0270,wk),.6*(.022/.6)**wk));q=together(q,t.field(40,((-62,62),(3,16),(-50,40)),T,13,near=[(-3.6,5.2,3.0,.8),(4.6,8.8,-4.2,.9),*RING13]))
    q=together(q,dict(bodies=p.five(T,{w:(V(*a),y) for w,(a,y) in AT13.items()},{w:[p.look((a[0]*2.2,0,a[2]*2.2),.6),p.do('bend',.35)] for w,(a,_) in AT13.items()},key=(.2,.9,.3,mix(.34,.62,far),mix(.22,.42,far),mix(.14,.30,far)),lod=1)))
    u=[T-s_ for s_ in KNOCK];q=t.on_water(q,[[0,-.2,.3+8.*x,.10+.12*x,*(np.array([1.,.62,.28])*a*math.exp(-x/1.0)*min(1,x/.06)),0.] for x,a in zip(u,(.42,.34)) if 0<x<3.6]);fr=[]
    g=seams(g,1.,.80);g['bodies']=[dict(b,amb=b.get('amb',1.)*dk,bl=b.get('bl',1.)*mix(.25,1.,dk)) for b in g['bodies']]        # until the ground answers there is only dark water under them
    for i,(n,(x,z)) in enumerate(FROG13.items()):fr.append(G.frog(T,(x,0,z),p.to((x,0,z),(0,0,0))+math.pi/2*0,SIZE_[n]*1.3,KIND[n],[],seed=i*.37,glow=.55+.75*far,halo=.9+1.3*far,cam=c[0]))
    return G.into(q,g,*fr)
# ================================================================ 14  seven lamps on a hill
RISE14=path((124.18,-6.4),(125.2,-3.9),(126.05,-.6),(126.7,1.25),(127.3,2.15),(128.,2.55));HEAD14=lambda T:(5.4,float(RISE14(T)[0]),-12.5);HILL=('red','orange','violet','green','teal','rose','blue');LAMP14=cue(14,'lamp');BREATH=cue(14,'breath')[0];BIG14=1.7
def salt14(T,eye=None):return G.salt_at(T,HEAD14(T),math.pi-.90,19.,head_up=.05,parts=('head',),wake=.55,open_=.66*up_(127.5,128.25,T)+.10*swell(T,[129.69],.3,.8),smile=.75,breath=up_(130.1,130.8,T)*(1-up_(BREATH,132.4,T)),wet=.85,notes=[],neck=(9.5,-9.,-9.5),gaze=mix(V(-1.,1.6,6.),V(-5.,.9,-3.5),up_(129.0,129.69,T)),cam=eye,lamp=(-6.,7.,2.),key=(-.62,.40,.66,.105,.084,.074))
_S={}
def spots14():
    if 14 not in _S:c=t.lens(14,128.2,0.);_S[14]=[s_['spot'] for s_ in G.seats(salt14(128.2,c[0]),c)][::-1]                          # red on the brow, which comes out first, and the last ones down the neck
    return _S[14]
@act(*t.CUT[14])
def hill(T):
    c=t.lens(14,T);g=salt14(T,c[0]);gust=up_(BREATH-.05,BREATH+.30,T)*(1-up_(BREATH+.5,132.2,T));sw=gust*.9
    q=dict(cam=c,focus=16.,K=8.,expo=6.7,amp=.0012,gsky=.45,deep=DARK);q=together(q,t.field(66,((-40,40),(4,24),(-90,-26)),T,12,near=[(-1.2-sw*.35,3.4,-5.5),(-6.2-sw*.35,4.6,-9.),(1.2-sw*.3,6.4,-10.),(-6.6-.25*sw,1.15,-5.6,.5),(-3.5-.3*sw,1.75,4.4,.42)]))
    look={w:(5,3.2,-12) for w in p.WHO};a=p.group((-3.6,0,-3.5),0.);act_={w:[p.look(v,.9)] for w,v in look.items()};act_['smallest']=[p.do('point',up_(124.8,125.3,T)*(1-up_(129,130,T))),p.look((4,2.6,-12),.9)]
    q=together(q,dict(bodies=p.five(T,a,act_,key=(.70,.35,.55,.20,.115,.065),wind=.3+1.5*gust,habits=True)));S_=G.seats(g,spots=spots14());fr=[];w_=G.runoff(g,T,124.3,131.5);wp=np.array(w_[0],float).reshape(-1,11);wp[:,7:10]*=.34*up_(130.4,127.0,T)+.03;g=dict(g,parts=wp,rings=w_[1])
    for i,n in enumerate(HILL):
        s_=S_[i];on=up_(LAMP14[i]-.05,LAMP14[i]+.03,T)
        if s_['at'][1]>-.3:fr.append(G.frog(T,s_['at'],math.atan2(c[0][0]-s_['at'][0],c[0][2]-s_['at'][2])+.35*math.sin(i*2.),SIZE_[n]*BIG14,KIND[n],[LAMP14[i]],seed=i*.37,up=s_['up'],seat=3.,glow=.75*on,halo=.55,cam=c[0],rings=[]))
    if T>BREATH-.1:                                                                                          # what she breathes out: soft, warm, over them and away
        n_=np.asarray(g['nose'],float)+V(-.3,.9,.4);st=more.steam(T,n_,(-.90,.02,.44),(BREATH,),lamps=[[-6,3,-6,.30,.19,.12]],amb=(.060,.048,.080),long=1.3,seed=5,size=9.,wind=(-1.2,.25,.5),thick=4.5);q['parts']=np.concatenate([np.asarray(q.get('parts',np.zeros((0,11))),float).reshape(-1,11),st])
    return G.into(q,g,*fr)
# ================================================================ 15  the dance on her back
BOW,LEAP,ARMS,FEET=cue(15,'bow')[0],cue(15,'leap')[0],cue(15,'arms')[0],cue(15,'light')[1];AT15=dict(mother=(-2.4,0,-3.0),child=(-3.4,0,-.6),smallest=(2.9,0,.3),father=(3.4,0,-2.2),teen=(1.9,0,-5.4));SEAT15=dict(red=(-4.6,-3.9),orange=(1.55,2.1),violet=(-1.75,2.5),green=(-.95,1.75),teal=(4.9,-3.4),rose=(-2.7,1.2),blue=(.55,2.9))
STROKE15=lambda T:2.05+1.5*(T-132.18)/8.          # above the water between .4 and 1.5: never there
@act(*t.CUT[15])
def dance(T):
    c=t.lens(15,T);M_=(0,0,-2.4);q=dict(cam=c,focus=8.,K=10.,expo=6.6,amp=.0012,gsky=.42,deep=(.0022,.0040,.0150,.34));q=together(q,t.field(60,((-40,40),(3,24),(-90,-14)),T,12,near=[(-2.6,2.9,1.2,.6),(3.4,3.3,-.6,.7),(-5.2,1.3,-6.5,.7),(5.6,2.2,-8.,.8)]))
    a=up_(ARMS-.75,ARMS,T)*(1-up_(139.3,140.2,T));clap=up_(134.4,135.16,T)*(1-up_(136.4,137.,T));do={'mother':[p.do('bend',up_(131.6,BOW+.05,T)*(1-up_(133.2,134.2,T))),p.do('cheer',a),p.do('smile'),p.look((0,1.2,-2.4),.7)]}
    for w in('child','smallest','father','teen'):do[w]=[p.do('cheer',max(a,clap*(w in('child','smallest'))),hop=1. if w!='father' else .3),p.do('smile'),p.look((0,1.4,-2.4),.6)]
    q=together(q,dict(bodies=p.five(T,{w:(V(*x),p.to(x,M_)) for w,x in AT15.items()},do,key=(-.2,.55,.75,.20,.125,.085),wind=.4)+CR.crane(T,(0,-2.4,0),'dance',who=0,bow=BOW,leap=LEAP,cam=c,key=(-.2,.55,.75,.14,.10,.10))))
    lit=[(s_,n,None,.42 if s_>136 else .34,s_>136) for s_ in(135.16,FEET) for n in range(13)];g=G.salt(T,(0.6,-5.4,-3.4),-.55,17.,notes=[],stroke=STROKE15(T),wake=.26,lit=lit,feet=(0,-2.4),parts=('shell','limbs'),cam=c[0],pool=[(0,-2.4,4.,.10)],key=(.2,.85,.45,.012,.014,.026));g=seams(g,(1.35,.62,.16),.24+.46*up_(FEET-.02,FEET+.45,T)*(1-.5*up_(138.6,140.1,T)));u=G.umbrella(T,(4,27,-60),26.,beats=[BOW,136.17],light=[133.69-1.1,137.69-1.1],bright=.6,eye=c[0]);fr=[]
    for i,(n,(x,z)) in enumerate(SEAT15.items()):fr.append(G.frog(T,(x,0,z),math.atan2(-x,-2.4-z) if z<0 else (1.25 if x<0 else -1.25),SIZE_[n],KIND[n],[135.16,137.69],seed=i*.37,glow=.20,halo=.45,cam=c[0]))
    return contact(G.into(q,g,u,*fr),T)
# ================================================================ 16  the oldest and the smallest
LID=cue(16,'lid')[0];SING16=[(c['t'],c['colour']) for c in t.cues(16,'sing')]
def skin_at(g,y,z,toward=(-1,0,0)):
    """the outermost spot of her head at a height and a depth, seen from one side: place and the way out.   so that a hand lies on her whoever moulds her again"""
    d=np.asarray(toward,float);best=None
    for b in g['bodies']:
        X=b['V'][:,:3];r=np.hypot(X[:,1]-y,X[:,2]-z);i=np.nonzero(r<.035)[0]
        if len(i):
            j=i[np.argmax(X[i]@d)];s_=X[j]@d
            if best is None or s_>best[0]:best=(s_,X[j].astype(float),t.unit(b['V'][j,3:6]))
    return (best[1],best[2]) if best else (g['nose'],d)
def salt16(T,eye,touch):return G.salt_at(T,(2.9,.70,-.35),math.pi/2,8.,parts=('head',),wake=.18,open_=.72*(1-up_(142.6,LID,T)),smile=.4+.6*up_(142.4,LID,T),notes=[],calm=.95,touch=touch,neck=(4.6,-3.2,-1.),gaze=(.2,1.0,1.4),cam=eye,lamp=(-1.6,2.6,3.),key=(-.45,.40,.80,.10,.068,.054),wet=.0)
@act(*t.CUT[16])
def oldest(T):
    c=t.lens(16,T,hand=0.);l=max(((s_,np.array(RGB[n])*kick(T,[s_],.55,.05)) for s_,n in SING16 if T>s_-.05),key=lambda a:a[0],default=(0,np.zeros(3)))[1];n_=_S.get(16) or _S.setdefault(16,skin_at(salt16(142.,c[0],[]),.78,.10));g=salt16(T,c[0],[(*n_[0],.22,tuple(l))]);N_,O_=skin_at(g,.78,.10);sm=V(n_[0][0]-.40,0,.06);row,own=gesture('touch',1.,lambda q_:rest_on(q_['smallest'],'R',N_,O_),at=tuple(N_+O_*.012),normal=tuple(O_),side='R')
    q=dict(cam=c,focus=float(np.interp(T,[140.19,144.19],[3.9,3.4])),K=18.,expo=6.6,amp=.0010,gsky=.42,deep=MURK);q=together(q,t.field(44,((-30,30),(2.2,18),(-60,-12)),T,12,size=.8,near=[(-1.55,1.62,-1.9,.42),(-1.05,.26,.50,.34)]))
    q=together(q,dict(bodies=p.five(T,{'smallest':(sm,p.to(sm,(2.,0,.02)))},{'smallest':[p.look((1.9,1.45,.35),.9),p.do('smile'),row]},key=(-.35,.40,.80,.20,.12,.07),wind=.1,hands=own)))
    q['lights']=np.array([*[list(r) for r in q.get('lights',[])],[*(N_+O_*.10+V(0,0,.08)),*(l*.010)]]);q=G.into(q,g);q['parts']=np.concatenate([np.asarray(q.get('parts',np.zeros((0,11))),float).reshape(-1,11),np.array([[*(N_+O_*.02),*(N_+O_*.02+1e-4),w_,*(l*k),0.] for w_,k in((.030,.22),(.09,.10),(.28,.018))],float)]);return contact(q,T)
# ================================================================ 17  everybody, once
KN=cue(17,'knock');WAVE=cue(17,'wave')[0];S17=dict(at=(15.5,-10.5,-19),yaw=-.62,size=22.);BACK17=V(14.,0,-11.);U17=(-34,36,-66)
FLY17=((142.,-14,17.5,27),(146.5,-5.5,18.8,26.5),(151.,3.5,21.,25.5),(154.,10,23.,24))
@act(*t.CUT[17])
def everybody(T):
    c=t.lens(17,T);pe,pl=W_.everybody();rise=up_(KN[0]-.05,KN[0]+.1,T);g1=G.umbrella(T,U17,27.,beats=[144.19,148.19,KN[1]],lit=pe,light=[144.2,146.69-1.1,148.2,KN[1]],bright=.52,eye=c[0]);g1['bodies']=[dict(b,mirror=.4) for b in g1['bodies']]
    g2=G.salt(T,**S17,notes=[],wake=.17,lit=pl,head_up=.45,open_=.75,smile=.8,key=(.15,.9,.40,.060,.080,.120),gaze=(0,3,-10),cam=c[0],pool=[(BACK17[0],BACK17[2],6.,.7)]);sg=W_.sing(144.,152.3,extra=[(KN[0],x) for x in t.COLOURS]);fr=[];wh={}
    for i,n in enumerate(t.CHOIR):a_=-2.7+i*.9;x,z=BACK17[0]+4.6*math.sin(a_),BACK17[2]+3.6*math.cos(a_);wh[n]=(x,z);fr.append(G.frog(T,(x,0,z),math.atan2(-x*.3,1.),SIZE_[n]*1.7,KIND[n],sg[i],seed=i*.37,glow=.35+.5*rise,halo=.7,cam=c[0]))
    br=.8+.35*sum(up_(x-.1,x+.1,T) for x in cue(17,'lantern'));rg=[(BACK17[0]+3.4*math.cos(a),.0,BACK17[2]+2.9*math.sin(a),.5) for a in np.arange(9)*TAU/9]
    q=dict(cam=c,focus=70.,K=3.,expo=6.6,amp=.0011,gsky=.42,deep=(.003,.006,.020,.016));q=together(q,t.field(106,((-60,60),(1.5,46),(-120,0)),T,12,fire=br,near=[(-13.,18.5,22.,1.),(15.,21.,20.,1.),(-21.,11.,8.,1.),(25.,12.,2.,1.),*rg]))
    a=up_(WAVE-.8,WAVE,T);q=together(q,dict(bodies=p.five(T,p.group(BACK17,math.pi),{w:[p.do('wave' if p.has('wave') and w in('father','teen','smallest') else 'cheer',a,**({} if p.has('wave') and w in('father','teen','smallest') else dict(hop=.6))),p.do('up',.5)] for w in p.WHO},key=(.2,.7,.6,.34,.24,.17),lod=1,habits=True)))
    b=CR.crane(T,FLY17,'fly',rate=1.0,detail=0,cam=c,key=(.3,.5,.7,.13,.11,.12));q['bodies']=q['bodies']+t.feathers(b,T,144.,152.2,.6);q=t.on_water(q,W_.rings(T,wh,speed=2.4,width=.07,power=.5));return G.into(q,g1,g2,*fr)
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
    return settle(q,T,158.,158.95,(158.,158.95))
# ================================================================ by itself: pictures and measuring
BEST=(106.75,113.90,123.40,128.75,137.69,142.90,150.60,154.90)
def main(a):
    import show
    if a[0]=='pictures':
        d=HERE_+'/pictures';os.makedirs(d,exist_ok=True)
        for T in [float(x) for x in a[1:]] or BEST:f=f'{d}/t{T:06.2f}.jpg';cv2.imwrite(f,show.picture(T)[...,::-1],[1,90]);print(f,flush=True)
        L=[f'{d}/t{T:06.2f}.jpg' for T in BEST];L=[f for f in L if os.path.exists(f)];show.sheet(L,f'{d}/half_b.jpg',cols=2,w=960)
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
