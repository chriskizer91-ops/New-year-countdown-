HEAD14=lambda T:(5.4,mix(-6.2,2.55,ss(124.18,128.0,T)),-12.5)
def salt14(T,**k):
    lid=ss(127.5,128.25,T);b=ss(130.1,130.8,T)*(1-ss(130.87,132.4,T));return G.salt_at(T,HEAD14(T),math.pi-.90,19.,head_up=.05,parts=('head',),under=k.pop('under',0.),wake=.55,open_=lid,smile=.35,breath=b,wet=1.,notes=[],neck=(9.5,-9.,-9.5),gaze=mix(np.array([-1.,1.6,6.]),np.array([-5.,.9,-3.5]),ss(129.0,129.7,T)),cam=k.pop('eye',None),lamp=(-6.,7.,2.),key=(-.62,.40,.66,.105,.084,.074),**k)
SPOTS={}
def spots14():
    if 14 not in SPOTS:c=cam(14,128.2,0.);SPOTS[14]=[s_['spot'] for s_ in G.seats(salt14(128.2,eye=c[0]),c)]
    return SPOTS[14]
@act(124.18,132.19)
def hill(T):
    c=cam(14,T);g=salt14(T,eye=c[0]);F=field(70,((-40,40),(4,24),(-90,-26)),12,T,.12,near=[(-1.2,3.4,-5.5),(-6.2,4.6,-9.),(1.6,6.2,-10.),(-5.2,.62,-4.6,.5)])
    q=dict(cam=c,focus=16.,K=8.,expo=6.7,amp=.0012,deep=MURK,**F);q['bodies']=fam().family(T,(-3.6,0,-3.5),0.,{'smallest':[('point',ss(125.0,125.4,T)*(1-ss(129,130,T)),{}),('up',.5)],'father':[('up',.4)],'mother':[('up',.5)],'child':[('up',.6)],'teen':[('up',.5)]},wind=.3+1.5*ss(130.87,131.1,T)*(1-ss(131.3,132.2,T)),key=KEY)
    lamps=[c_['t'] for c_ in W_.cues(14,'lamp')];S_=G.seats(g,spots=spots14());fr=[];w_=G.runoff(g,T,124.3,131.5);g=dict(g,parts=w_[0],rings=w_[1])
    for i,(n,h) in enumerate(zip(('red','orange','violet','green','teal','rose','blue'),(.70,.52,.46,.36,.36,.31,.24))):
        s_=S_[i];on=float(ss(lamps[i]-.10,lamps[i]+.06,T))
        if s_['at'][1]>-.3:fr.append(G.frog(T,s_['at'],math.atan2(c[0][0]-s_['at'][0],c[0][2]-s_['at'][2])+.35*math.sin(i*2.),h,W_.KIND[n],[lamps[i]],seed=i*.37,up=s_['up'],seat=3.,glow=.6*on,halo=1.,cam=c[0],rings=[]))
    return G.into(q,g,*fr)
@act(140.19,144.19)
def hand16(T):
    """the oldest and the smallest, nose to nose: what it sings lights up in her skin.  (in the film it lays a foot on her: part3/frogs.py)"""
    c=((-1.5,1.25,6.4),(1.35,1.10,-.2),42);t_=[(x['t'],x['colour'],x['strength']) for x in W_.cues(16,'sing')];li=np.zeros(3);H_=A3(.50,.93,-.10)
    for t,col,s_ in t_:u=T-t;li=li+np.array(W_.RGB[col])*(min(1.,s_+.35)*(ss(-.05,.06,u)*math.exp(-max(u,0)/.42)))
    g=G.salt_at(T,(2.9,.84,-.35),math.pi/2,8.,parts=('head',),under=0.,wake=.35,open_=1-ss(142.6,143.86,T),smile=ss(142.4,143.86,T),notes=[],neck=(4.6,-3.2,-1.),gaze=(.2,1.05,2.0),cam=c[0],lamp=(-1.6,2.6,3.),key=(-.45,.40,.80,.10,.068,.054),wet=.0,calm=.93,touch=[(*H_,.24,li*.45)])
    if 16 not in SPOTS:SPOTS[16]=G.spot(g,H_)
    P_,N_=G.on_skin(g,SPOTS[16])
    F=field(46,((-30,30),(2.2,18),(-60,-12)),12,T,.12,.8,near=[(-1.55,1.62,-1.9,.42),(-.95,.30,.55,.34)]);q=dict(cam=c,focus=6.3,K=9.,expo=6.6,amp=.0010,deep=MURK,**F)
    sg=[t for t,_,_ in t_];g2=G.frog(T,(P_[0]-.80,0,P_[2]+.35),1.15,.80,W_.KIND['blue'],sg,gaze=g['eyes'][0],glow=.4,halo=.3,cam=c[0],lamp=(-1.6,2.6,3.))
    q['lights']=list(q.get('lights',[]))+[(H_[0]-.06,H_[1]+.02,H_[2]+.10,*(li*.011))];return G.into(q,g,g2)
@act(240,250)
def old(T):
    """a portrait: the oldest looks at us and smiles, and the smallest sits between her eyes"""
    c=((-2.8,2.5,11.4),(-.1,2.95,0),36);lid=1-.9*math.exp(-((T-243.2)/.16)**2)
    g=G.salt_at(T,(1.5,2.55,-2.2),math.pi-.92,13.,head_up=.05,parts=('head',),under=0.,wake=.50,open_=.92*lid,smile=.9,notes=[],neck=(4.2,-4.6,-10.),gaze=(-3.0,2.3,12.),cam=c[0],lamp=(-6.,5.,6.),key=(-.60,.35,.70,.13,.088,.070),wet=.25,breath=.5-.5*math.cos((T-240)*TAU/6.),lit=[(230.,18,(1.,.52,.14),.40,True)])
    if 240 not in SPOTS:SPOTS[240]=G.spot(g,g['head']+g['turn']@A3(0,.50,.62)*g['hs'],.25)
    P_,N_=G.on_skin(g,SPOTS[240]);q=dict(cam=c,focus=12.4,K=7.,expo=6.6,amp=.0011,deep=MURK,**field(60,((-40,40),(2,24),(-90,-14)),12,T,.12,near=[(-5.6,3.4,-1.5),(6.4,5.2,-7.),(-7.8,6.2,-9.)]))
    return G.into(q,g,G.frog(T,P_-N_*.02,math.atan2(c[0][0]-P_[0],c[0][2]-P_[2]),.62,W_.KIND['blue'],[243.6],up=N_,seat=1.6,glow=.45,halo=.4,gaze=c[0],cam=c[0],lamp=(-6.,5.,6.),rings=[]))
PLACE13=((0,-12,-3),-.35,30.)
def village(T,k=1.):
    '''lanterns that the family has set down on the water round themselves'''
    return field(26,((-9,9),(.30,.36),(-9,7)),4,T,.0,.8)
@act(116.18,124.18)
def answer13(T):
    c=cam(13,T);k=ss(118.,122.,T);od=G.plate_order((0,-12,-3),-.35,30.,(0,0));g=G.salt(T,(0,-12,-3),-.35,30.,notes=[],wake=.10+.25*ss(120.,123.,T),lit=W_.answer(od),feet=(0,0),head_up=.12+.18*ss(121.5,124.,T),open_=.25,key=(.25,.9,.30,.050,.070,.110),cam=c[0],pool=[(0,0,4.5,.55)])
    q=dict(cam=c,focus=float(np.interp(T,[116.2,124.2],[16,86])),K=4.,expo=6.6,amp=.0010,deep=CLEAR,**field(60,((-34,34),(3,16),(-38,30)),13,T,.12,near=[(-3.1,2.2,2.0),(2.6,1.8,-3.2)]));q['bodies']=fam().family(T,(0,0,-.4),0.,{'smallest':[('look',.5,(0,0,-3))],'child':[('look',.4,(0,0,-3))]},wind=.2,key=(.2,.9,.3,.20,.14,.10))
    u=[T-t for t in (116.18,116.53)];q=G.on_water(q,[[0,-.4,.4+7.5*x,.10+.10*x,*(np.array([1.,.62,.28])*.34*math.exp(-x/1.0)*min(1,x/.1)),0.] for x in u if 0<x<3.5]);return G.into(q,g)
@act(144.19,152.2)
def everybody17(T):
    c=cam(17,T);pe,pl=W_.everybody();kn=[x['t'] for x in W_.cues(17,'knock')];g1=G.umbrella(T,(-6,40,-56),27.,beats=[144.19,148.19,kn[1]],lit=pe,light=[144.2,148.2,kn[1]],bright=.52,eye=c[0])
    g2=G.salt(T,(2,-11,-24),-.6,24.,notes=[],wake=.30,lit=pl,head_up=.4,open_=1.,smile=.6,key=(.15,.9,.40,.060,.080,.120),gaze=(0,3,-10),cam=c[0],pool=[(0,-12,5.,.45)]);sg=W_.sing(144.,152.3,extra=[(kn[0],x) for x in W_.COLOURS]);fr=[]
    for i,(n,h) in enumerate(zip(W_.CHOIR,(.70,.36,.52,.24,.46,.31,.36))):
        a_=-2.5+i*.83;x,z=3.4*math.sin(a_),-12.+3.0*math.cos(a_);fr.append(G.frog(T,(x,0,z),math.atan2(-x*.3,1.),h*1.0,W_.KIND[n],sg[i],seed=i*.37,glow=.5*float(ss(kn[0]-.05,kn[0]+.1,T)),halo=.8,cam=c[0]))
    br=.8+.35*sum(float(ss(x['t']-.1,x['t']+.1,T)) for x in W_.cues(17,'lantern'));F=field(120,((-52,52),(1.5,46),(-120,6)),12,T,.12,1.,near=[(-17.,20.,22.,1.),(19.,24.,18.,1.),(-24.,12.,4.,1.),(27.,14.,-2.,1.)],fire=br)
    q=dict(cam=c,focus=75.,K=3.,expo=6.6,amp=.0011,deep=(.003,.006,.020,.016),**F);wv=float(ss(148.7,149.25,T));q['bodies']=fam().family(T,(0,0,-12),math.pi,{n:[('up',.6),('cheer',wv*w)] for n,w in dict(father=.8,mother=.9,teen=.9,child=1.,smallest=1.).items()},key=(.2,.8,.5,.22,.16,.12))+list(crane().crane(T,((143.,-19.,15.,-8.),(146.,-13.5,12.5,-1.),(149.,-7.5,11.5,4.),(152.,.5,12.5,3.),(155.,9.,15.,-2.)),'fly',detail=1))
    q=G.on_water(q,W_.rings(T,{n:(3.4*math.sin(-2.5+i*.83),-12.+3.*math.cos(-2.5+i*.83)) for i,n in enumerate(W_.CHOIR)},speed=2.4,width=.07,power=.5));return G.into(q,g1,g2,*fr)

@act(250,258)
def eye_test(T):
    """the lids from near: 250 shut, 251 a crack, 252 as always, 253 wide"""
    o=[0.,.3,.75,1.][min(int(T-250),3)];c=((-2.2,3.6,5.2),(-1.05,3.45,0),36);g=G.salt_at(T,(1.4,2.9,-2.2),math.pi+.30,13.,parts=('head',),under=0.,wake=.4,open_=o,notes=[],neck=(3.5,-7.,-8.5),gaze=(-2.2,3.4,5.),cam=c[0],lamp=(-5.,4.,5.),key=(-.60,.35,.70,.13,.088,.070));return G.into(dict(cam=c,focus=5.2,K=5.,expo=6.6,deep=MURK),g)
