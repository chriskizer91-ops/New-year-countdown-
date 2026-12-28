RED4=dict(at=(-.92,0,-.32),size=.90)
def lamps3(T):return field(60,((-9,9),(.5,5.5),(-24,-3.5)),3,T,.05,.55,near=[(-1.75,.60,-2.2),(1.75,.42,-1.5),(.62,1.3,-3.2)])
@act(16.15,32.15)
def choir3(T):
    c=cam(3,T);ey={'red':0,'orange':1,'green':2,'violet':3,'teal':4,'rose':5,'blue':6};t0=[W_.cues(3,'eyes')[ey[n]]['t'] for n in W_.CHOIR];rise=[ss(t-.9,t+.25,T)*.45+ss(t+.5,min(t+3.4,28.1),T)*.55 for t in t0]
    g=G.choir(T,(0,0,-.2),sing=W_.sing(),rise=rise,cam=c[0],lamp=(-1.75,.9,-.4));f=float(np.interp(T,[16.15,18.8,24.8],[1.2,1.3,2.25]));return G.into(dict(cam=c,focus=f,K=24.,expo=6.6,amp=.0009,deep=(.006,.006,.026,7.),**lamps3(T)),g)
@act(200,210)
def frogs(T):
    """the seven side by side, to judge them"""
    return G.into(dict(cam=((0,.36,2.35),(0,.27,0),30),focus=2.3,K=8.,expo=6.6,amp=.0009,**lamps3(T)),*[G.frog(T-200,((i-3)*.44,0,0),0.,.40,k,[1.+.0*i],seed=i*.37,cam=(0,.36,2.35),lamp=(-1.5,1.2,1.)) for i,k in enumerate((0,1,6,2,3,7,4))])
def close_(T,k,t0,note,yaw=.25,cz=.85):
    g=G.frog(T-t0,(0,0,0),yaw,.36,k,[note],fine=True,cam=(0,.27,cz),lamp=(-.8,.8,.8),seed=k*.37,gaze=(0,.27,cz));return G.into(dict(cam=((0,.27,cz),(0,.135,0),27),focus=cz-.12,K=5.,expo=6.6,amp=.0008,**field(40,((-9,9),(.25,5.5),(-22,-2.2)),3,T,.05,.55,near=[(-1.0,.72,.6),(1.9,.9,-1.9),(.55,1.05,-2.6)])),g)
for i_,k_ in enumerate((0,1,2,3,4,6,7)):act(210+2*i_,212+2*i_)(lambda T,k=k_,t0=210+2*i_:close_(T,k,t0,1.))
@act(32.15,48.17)
def nose4(T):
    c=cam(4,T);sg=lambda col:[t for t in (W_.tones(col,41.,43.) and [r[0] for r in W_.tones(col,41.,43.)] or [])+[x['t'] for x in W_.cues(4,'sing') if x.get('colour')==col]];big=[x['t'] for x in W_.cues(4) if x['id'] in('croak',)]
    red=G.frog(T,(-.92,0,-.32),.95,.90,0,sg('red')+big,seed=0.,gaze=(-.14,.62,-.28),cam=c[0],lamp=(-.1,.35,.5),wide=.62);up_=red['top'];g=[red,G.frog(T,A3(-.72,up_[1]+.005,-.30),1.35,.24,4,sg('blue')+[41.13],seed=.4,gaze=(-.14,.70,-.28),up=(.05,1,.02),seat=.35,cam=c[0],lamp=(-.1,.35,.5))]
    for x,z,h,k,y,n in((-.42,-1.2,.36,2,.2,'green'),(.30,-1.0,.52,1,-.2,'orange'),(.70,-1.0,.46,6,-.4,'violet'),(.80,-1.7,.31,7,-.4,'rose'),(-1.55,-1.0,.36,3,.5,'teal')):g.append(G.frog(T,(x,0,z),y,h,k,sg(n),seed=k*.37,gaze=(-.14,.6,-.28),cam=c[0]))
    q=dict(cam=c,focus=float(np.interp(T,[32,43.5],[2.2,1.7])),K=28.,expo=6.6,amp=.0008,**field(60,((-9,9),(.5,5.5),(-24,-3.5)),3,T,.05,.55,near=[(.98,.02,-.20,.42),(-1.9,.8,-2.6)]));q['bodies']=fam().family(T,only=['child'],at={'child':((-.14,0,-.28),-math.pi/2)},acts={'child':[('crouch',1.,{}),('look',1.,(-.62,.66,-.29)),('smile',float(ss(33,36,T)))]},key=(.35,.25,.75,.17,.10,.06));return G.into(q,*g)
@act(230,232)
def palm(T):
    """a frog as small as a hand, and what a head and a hand have to hold"""
    return G.into(dict(cam=((0,.22,.62),(0,.12,0),30),focus=.6,K=5.,expo=6.6,**field(40,((-9,9),(.25,5.5),(-22,-2.2)),3,T,.05,.55)),G.frog(T-230,(0,.06,0),.2,.12,4,[1.],up=(.15,1,.1),seat=-.10,tuck=1.,cam=(0,.22,.62),lamp=(-.5,.5,.5)))
