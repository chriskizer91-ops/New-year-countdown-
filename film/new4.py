"""THE FINISHED FILM CHANGES OVER: the family, the whale, the truck, true drops, cranes and real fireworks step into film/acts.py and film/count.py, which stay as they are.
     import show,new4;new4.changeover(show.film,show.__dict__)      afterwards show.film.acts holds the new acts; show4.py does this for its own copy of the clock
   beats, cuts and cameras are the old ones.  new are:  the first five seconds (they grow out of STILL), the slow moment round 11.95, the fold (lanterns become cranes), midnight, and nine quiet seconds after the last note
   a model that is missing or knows a setting not yet is no reason to stop: the old figure stands in, and the terminal says so"""
import sys,os,math,importlib.util,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));MODELS=os.path.join(HERE,'..','models');sys.path[:0]=[p for p in(HERE,os.path.join(HERE,'..','nightshow','engine')) if p not in sys.path]
from kit import *
import stage as ST
TAU=2*math.pi;V=lambda *a:np.array(a,float);Z=143.95;END=174.5;LAST=162.64                         # midnight; the last picture; the last note of the tune
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t;s5=lambda a,b,x:(lambda t:t*t*t*(t*(t*6-15)+10))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def say(*a):print('  part 4:',*a,file=sys.stderr,flush=True)
# ================================================= the models: each folder has a model.py of its own, so each gets a name of its own here
def load(name,file='model'):
    d=os.path.join(MODELS,name)
    try:
        if d not in sys.path:sys.path.append(d)
        s=importlib.util.spec_from_file_location(f'm4_{name}',os.path.join(d,file+'.py'));m=importlib.util.module_from_spec(s);sys.modules[f'm4_{name}']=m;s.loader.exec_module(m);return m
    except Exception as e:say(f'models/{name} is not there ({type(e).__name__}: {e}), the old one stands in');return None
_told=set()
def ask(f,*a,may=(),**k):
    """calls f; settings named in may are left out one after the other if this version of the model does not know them"""
    may=[m for m in may if m in k]
    while True:
        try:return f(*a,**k)
        except TypeError as e:
            bad=[m for m in may if m in str(e)] or ([] if 'unexpected keyword' not in str(e) else may[-1:])
            if not bad:raise
            for m in bad:
                k.pop(m,None);may.remove(m)
                if m not in _told:_told.add(m);say(f'{getattr(f,"__name__",f)} does not know {m} yet')
FAM,WH,TR,WA,CR_=[load(n) for n in('family','whale','truck','water','crane')];FI=load('fire');import fire4
if FI:fire4.use(FI)
try:import more
except ImportError:more=None;say('nightshow/engine/more.py is not there yet: STILL comes from new4.py')
# ================================================= STILL, the picture all parts share (values: part2/STORY.md).  nightshow/engine/more.py does this better when it is there
STILL=more.STILL if more else dict(BASE,cam=((0,2.6,0),(0,4,-60),48),wheel=0.,gstar=.8,gsky=.5,expo=6.2,amp=.0008,focus=60.,K=0.,rough=0.,caus=.03,fade=1.,famb=(.0035,.0030,.0085))
THINGS=('A','Ad','U','Ud','parts','partsU','lights','whales','bodies','beads','aurora','puffs','shoot','truck','near','G','patch','after','afterU','behind','envat')
def _to_still(q,e,k):
    q={n:v for n,v in q.items() if n not in('wheel','trail') and (k>0 or n not in THINGS)};num=lambda v:isinstance(v,(int,float,np.integer,np.floating)) and not isinstance(v,bool)
    if 0<k<1:
        for n in('A','U'):
            if q.get(n) is not None and len(q[n]):a=np.array(q[n],np.float32);a[:,13]*=k;a[:,29]*=float(ss(0,.35,k));q[n]=a
        for n in('parts','partsU'):
            if q.get(n) is not None and len(q[n]):a=np.array(q[n],float).reshape(-1,11);b=a[:,10]<-5;a[:,7:10]*=k;a[b,6]*=k;a[~b,10]*=k;q[n]=a
        for n,j in(('lights',slice(3,6)),('beads',slice(10,11)),('puffs',slice(9,10))):
            if q.get(n) is not None and len(q[n]):a=np.array(q[n],float);a[:,j]*=k;q[n]=a
        if q.get('aurora') is not None:q['aurora']=[np.asarray(a)*[1,1,1,1,k,1] for a in q['aurora']]
        for n in('whales','bodies'):
            if q.get(n) is not None:q[n]=[dict(b,fade=b.get('fade',1.)*k) for b in q[n]]
    if e>=1:return dict(STILL,**{n:q[n] for n in THINGS if n in q})
    o=dict(q);u=lambda v:v/np.linalg.norm(v)
    for n in set(STILL)|{n for n,v in q.items() if num(v)}:
        a,b=q.get(n,STILL.get(n)),STILL.get(n,q.get(n))
        if n=='cam':E0,A0,E1,A1=[np.asarray(v,float) for v in(a[0],a[1],b[0],b[1])];w=E0*(1-e)+E1*e;o[n]=(w,w+u(u(A0-E0)*(1-e)+u(A1-E1)*e)*math.exp(mix(math.log(np.linalg.norm(A0-E0)),math.log(np.linalg.norm(A1-E1)),e)),mix(a[2],b[2],e),mix(a[3] if len(a)>3 else 0.,0.,e))
        elif n=='focus':o[n]=1/mix(1/max(a,1e-3),1/max(b,1e-3),e)
        elif num(a) and num(b):o[n]=mix(a,b,e) if n not in('tss','wss','bss') else a
        elif n=='famb':o[n]=tuple(mix(np.asarray(a,float),np.asarray(b,float),e))
    return o
def settle(q,T,t0,t1,things):
    if more:return more.settle(q,T,t0,t1,things)
    return dict(_to_still(q,float(s5(t0,t1,T)),1-float(s5(*things,T))),clock='end')
def rise_out(q,T,t0,t1,things):
    if more:return more.rise_out(q,T,t0,t1,things)
    return _to_still(q,1-float(s5(t0,t1,T-1e-4)),float(s5(*things,T-1e-4)))
# ================================================= everything that takes the place of something old
def changeover(film,g):
    """film: a clock with the old acts in it (it gets new ones); g: the namespace the old acts look their things up in"""
    old={f.__name__:f for _,_,f,_ in film.acts};water={f.__name__:w for _,_,f,w in film.acts};span={f.__name__:(a,b) for a,b,f,_ in film.acts};new={};NW={}
    NO,KI,CD,STROKE,hitk,act_ev=g['NO'],g['KI'],g['CD'],g['STROKE'],g['hitk'],g['ev']
    # ---- the whale: fine skin only where she is close
    def fineness(T):return 2 if 40<=T<43.95 or 75.9<=T<91.95 else 1 if T<111 else 0 if T>143 else 1
    def wetness(T):return .35 if 79<T<87.1 else 1. if 87.1<=T<96 else 1. if T>154 else .6
    kit_whale=g['whale']
    def shade(T):return .75 if 79.95<=T<87.1 else .55 if 87.1<=T<91.95 else .32 if 91.95<=T<95.95 else .55 if 95.95<=T<112 else 1.        # the far lamps make her belly white: less of them, more of her own stars
    if WH:
        def whale4(T,pts,d,scale,stroke,**k):
            k=dict(dict(fine=fineness(T),wet=wetness(T)),**k);k['lit']=k.get('lit',.3)*shade(T);k['glow']=k.get('glow',1.)*(1.25 if 87.1<=T<112 else 1.)
            return ask(WH.whale,T,pts,d,scale,stroke,may=('wet','fine'),**k)
        g['whale']=whale4
        nose_=lambda t:g['nose'](kit_whale(t,g['SW'],mix(53.5,88,(t-79.95)/7.2),1.75,STROKE(t)));_ns={}             # where her nose is does not need her skin
        def bpos(t):
            if t not in _ns:_ns[t]=nose_(t)+V(0,.2,0)
            return _ns[t]
        g['bpos']=bpos;w0=water['visit'];NW['visit']=(w0[0],lambda w,t,dt:[w.drop(*(lambda p_:(p_[0],p_[2]))(nose_(t)),1.5,-.010) if q_ else None for q_ in [int(t*30)%6==0 and dt>0]],*w0[2:])
        new['visit']=lambda T:dict(old['visit'](T),rough=.002)
    # ---- the truck
    if TR:
        def tr4(path,yaw,T,**k):return ask(TR.tr,path,yaw,T,may=('detail','cabin','wet','spill','load'),**dict(dict(cabin=.26,wet=.8,detail='full' if T<18.4 else 'light'),**k))
        g['tr']=tr4;home=dict(g['home']);home_=ask(TR.finish,dict(home,cabin=1.,doors=(.95,0.,.9,0.,0.),wet=.4,detail='light',spill=6.));g['home']=home_
    RIDE=dict(father='driver',mother='front',child='bench_right',smallest='bench_middle',teen='bench_left');LOW=dict(teen=-.22,father=-.24,mother=-.15,child=-.06)       # the long ones sit deep, under the roof
    def riders(T,q):
        """it does not drive empty"""
        if not(FAM and TR and hasattr(TR,'SIT')):return []
        at={w:(TR.world(q,np.asarray(TR.SIT[s][:3],float)+[0,LOW.get(w,0.),0]),TR.heading(q,TR.SIT[s][3])) for w,s in RIDE.items()};dim=q.get('cabin',.3)/.42;m=TR.world(q,(-.3,2.0,0.));c=TR.world(q,(-.5,1.4,0));d=unit(m-c);A_=dict(father=[('sit',1.)],mother=[('sit',1.),('smile',.6)],teen=[('sit',1.),('smile',.5)],child=[('sit',1.),('up',.4),('smile',1.)],smallest=[('sit',1.),('up',.3),('smile',1.)])
        return ask(FAM.family,T,(0,0,0),0.,A_,.05,at=at,key=(*d,.20*dim,.115*dim,.050*dim),lod=1,habits=False,amb=.12+.38*min(dim,1.),may=('amb','habits','lod'))
    # ================================================= 1  the fixed picture all parts share lets go.  the first notes fall where its eye can see them
    N1=g['N1'];P1=np.array(g['P1_'],float);e_=s5(1.2,4.4,np.array(N1));near=P1.copy();far=P1.copy();far[:,0]*=1.55;far[:,2]=-8.4-.62*np.abs(P1[:,2]);P1=far*(1-e_)[:,None]+near*e_[:,None]
    def poke1(w,t,dt):
        for q,p_ in zip(N1,P1):
            if hit(q,t,dt):w.drop(p_[0],p_[2],.075,-.010)
    def still(T):q=dict(old['still'](T),parts=fallen(T,N1,P1),fade=1.);q.pop('wheel',None);return dict(rise_out(q,T,.25,5.4,(0,.10)),fade=1.)
    new['still']=still;NW['still']=((-11,-20,24,1536,.75),poke1)
    # ================================================= 2  the truck comes, with everybody in it
    def ride(n,a,b):
        def f(T):
            q=old[n](T)
            if n=='arrive' and TR and q.get('truck'):                                               # the six glows sat where the old truck had its lamps
                P_=np.array(q['parts'],float);t=q['truck']
                for i,o in enumerate([(2.25,1.24,-.62),(2.25,1.24,.62),(-.25,2.20,-.47),(-.25,2.20,-.157),(-.25,2.20,.157),(-.25,2.20,.47)]):w=TR.world(t,o);P_[-6+i,:3]=w;P_[-6+i,3:6]=w
                P_[-6:,6]*=np.array([1.,1.,.8,.8,.8,.8])*mix(1.,.52,float(ss(9.6,11.4,T)));q['parts']=P_
            if a<T<b and q.get('truck'):q['bodies']=list(q.get('bodies') or [])+riders(T,q['truck'])
            return q
        f.__name__=n;return f
    new['arrive']=ride('arrive',10.6,11.95);new['lift']=ride('lift',15.95,19.2)
    # ================================================= 3  time stands still: drops that hang in the air and carry the night upside down
    SLOW,lin=g['SLOW'],g['lin'];s1=SLOW(12.75);x1=float(lin(np.array([s1]))[0,0]);eye1=V(x1-4.6,.44,3.25);at1=V(x1-1.7,.64,.5);f1=(at1-eye1)/np.linalg.norm(at1-eye1);r1=np.cross(f1,[0,1,0]);r1/=np.linalg.norm(r1);u1=np.cross(r1,f1);rg=np.random.default_rng(41);h_=[(.47,-.300,-.115,.0190),(.52,.385,.085,.0205),(.56,.215,-.200,.0145),(.62,-.130,.225,.0115),(.60,.470,-.060,.0125),(.66,.330,-.245,.0098),(.72,.120,-.150,.0088),(.80,.520,.200,.0110),(.78,-.480,.215,.0092),(.88,.300,.235,.0100),(.64,.060,-.262,.0070),(.95,-.200,-.270,.0100)]
    for q in range(40):d=.52+.95*rg.random()**1.2;h_.append((d,1.25*d*(rg.random()-.5)*1.05,.66*d*(rg.random()-.5)*1.05,(.0026+.0095*rg.random()**1.9)*(.55+.45*d/.8)))
    HERO=np.array([(*(eye1+f1*d+r1*a*d/.62+u1*e*d/.62),R) if i<12 else (*(eye1+f1*d+r1*a+u1*e),R) for i,(d,a,e,R) in enumerate(h_)])
    def drops(T):
        """slow time runs a hundredth part of ours: they are thrown, and then they only tremble"""
        s=SLOW(T);h=ask(WA.hanging,(s-s1)/.04,at=eye1+f1*1.9+u1*.05,box=(2.8,1.2,2.2),n=190,least=.0022,most=.0130,seed=11,slow=.04,wind=(9.2,.55,.25),hero=HERO)['beads'];h=np.asarray(h,np.float32);h=h[h[:,1]>.03];h=h.copy();h[:,10]*=float(ss(11.98,12.35,T));return h
    _wk=[];_pool=[]
    def slow(T):
        q=old['slow'](T)
        if TR:on=float(ss(12.9,13.9,T));q['truck']=ask(TR.finish,dict(q['truck'],wet=1.,cabin=mix(.05,.42,on),detail='full',spill=2.));q['bodies']=riders(T,q['truck'])       # the lamp inside comes up while the eye goes over to her
        if WA:
            q['beads']=drops(T);e=float(s5(12.55,13.75,T));fo=q['focus'];q['focus']=math.exp(mix(math.log(.66),math.log(fo),e));q['K']=1/(1/46.+abs(1/fo-1/q['focus'])/mix(5.6,3.,e))       # she is never more than about five dots out of focus, and always less and less: more than that tears the spray at her edges
            x0,z0,S,n,sp=water['slow'][0]                                                             # its own waves are laid into water that is drawn close up
            if not _wk or _wk[0].T>T+.02:_wk[:]=[Water(x0,z0,S,n,sp,10.45,water['slow'][1])]
            if not _pool:_pool.append(WA.Pool(-6.6,-4.4,10.4,n=2048,fn=3072,crystals=26000,big=.012,clear=.46,salt=1.,breath=.010))
            _wk[0].to(T);x=q['truck']['x'];o=_pool[0].at(T,contacts=[WA.meniscus((x+wx,z,0.,.30,.32),.005) for wx in(1.53,-1.36) for z in(-.87,.87)],wake=_wk[0]);q.update({n:o[n] for n in('G','patch','near','r0','floor','amp','famb') if n in o})
        return q
    new['slow']=slow
    if WA:NW['slow']=None
    # ================================================= 4  a note: a lantern folds itself into a crane
    N5,n5,P55,D5=g['N5'],g['n5'],g['P55'],g['D5'];RT=np.random.default_rng(55).uniform(1.75,2.15,n5);PH5=np.random.default_rng(56).uniform(-.5,.5,n5);SZ5=np.random.default_rng(57).uniform(.80,1.,n5)
    def fold(T):
        q=old['fold'](T)
        if not CR_:return q
        B_=[];L=[];cam=np.asarray(q['cam'][0],float)
        for i in range(n5):
            u=T-N5[i]-.02
            if u<=0:continue
            p0=P55[i]+V(0,.42,0);d=D5[i]+V(.55*(-1)**i*(i%4)-.3*(i%3-1),.30*((i*3)%5-2),0)
            way=lambda t,p0=p0,d=d,t0=N5[i]+.02:p0+d*(.42*max(t-t0,0)+.30*max(t-t0,0)**1.55)+V(0,.10,0)*max(t-t0,0)**2+V(0,-.10,0)*float(ss(0,.5,t-t0))
            pos=way(T);far=np.linalg.norm(pos-cam);grow=float(ss(-.05,.62,u));warm=math.exp(-u/.75);sz=SZ5[i]*(.10+.90*grow)
            B_+=ask(CR_.crane,T,way,'fly',phase=1.0+TAU*RT[i]*u+PH5[i],size=sz,detail=1 if far<9 else 2,may=('amb','bl','glow'),key=(*unit(V(-.55,-.75,.35)),.14+.75*warm,.070+.33*warm,.060+.10*warm),bl=1.3,amb=.85,fade=float(ss(.0,.12,u)));L.append([*pos,.10+.5*warm,.055+.26*warm,.02+.09*warm])
        q['parts']=np.zeros((0,11));q['bodies']=B_;q['lights']=L;return q
    new['fold']=fold
    # ================================================= 9  the water that runs off her is hers now
    if WH and hasattr(WH,'runoff'):
        def breach(T):
            q=old['breach'](T);p=np.asarray(q['parts'],float);k=(np.abs(p[:,6]-.06)<1e-6)&(np.abs(p[:,7]-.40)<1e-6)&(np.abs(p[:,10]-.3)<1e-6)
            try:r=WH.runoff(T,g_breach,start=87.6);q['parts']=np.concatenate([p[~k],np.asarray(r,float).reshape(-1,11)])
            except Exception as e:
                if 'runoff' not in _told:_told.add('runoff');say('runoff:',type(e).__name__,e)
            return q
        BR,BDS=g['BR'],g['BDS'];g_breach=lambda t,**k:g['whale'](t,BR,float(BDS(t)),2.05,STROKE(t)+1.4,amp=mix(1.25,.7,ss(88,90,t)),roll=mix(0,-38,ss(87.6,90.5,t)),wings=1.2,**k)
        new['breach']=breach
    # ================================================= 11  midnight, and what comes after the last note
    new['midnight']=midnight_(g,old['midnight'],hitk);A=[]
    for a,b,f,w in film.acts:n=f.__name__;A.append((a,END if n=='midnight' else b,new.get(n,f),NW.get(n,w)))
    for a,b,f,w in A:
        if f.__name__=='<lambda>':f.__name__='visit'
    film.acts=A
    if FAM:FAM.changeover(film,g)
    return film
unit=lambda v:v/np.linalg.norm(v)
# ================================================= the family goes home
WHO=('smallest','child','father','mother','teen');OFF=dict(father=0.,mother=.8,teen=1.52,child=-.74,smallest=-1.36);LEAVE=dict(smallest=161.8,child=161.8,father=162.05,mother=162.3,teen=162.65);SPEED=1.0;TO=-2.24
_way={}
def going(w):
    """where one of them is, which way he looks and how far he has walked, thirty times a second: they turn as they set off"""
    if w not in _way:
        n=int((END+1-160)*60);t=160+np.arange(n)/60.;y=TO*s5(LEAVE[w],LEAVE[w]+2.1,t);v=SPEED*ss(LEAVE[w]+.45,LEAVE[w]+2.2,t);x=np.cumsum(np.sin(y)*v)/60;z=np.cumsum(-np.cos(y)*v)/60;s=np.cumsum(v+.30*np.abs(np.gradient(y,1/60.)))/60;_way[w]=(t,x,z,y,s)
    return _way[w]
def home_at(w,T,HOME):t,x,z,y,s=going(w);f=lambda a:float(np.interp(T,t,a));return (HOME[0]+OFF[w]+f(x),0.,HOME[2]+f(z)),f(y),f(s)
def family(T,HOME,lc,up,key=None):
    """from midnight on: they cheer, they watch, and after the last note they go home, out of the picture to the left"""
    if not FAM:return []
    if T<161.2:return FAM.people(T,HOME,lc,up)
    at={w:home_at(w,T,HOME) for w in WHO}
    def acts(w,T_):
        s=at[w][2];a=float(ss(LEAVE[w]+.1,LEAVE[w]+1.1,T));back=float(ss(LEAVE[w]-.4,LEAVE[w]+1.3,T));o=[('up',.75*(1-back))]
        if a>0:o.append(('walk',a,dict(s=s)))
        if w in('child','smallest'):o+=[('smile',.7),('free',float(ss(161.2,162.1,T)*(1-ss(165.,167.,T))))]      # the little ones let go of each other's hand, turn, and take it again on the other side (measured: at this pace of the arms the elbow does not flip)
        return o
    lc=np.asarray(lc,float);return ask(FAM.family,T,HOME,0.,acts,.3,at={w:(at[w][0],at[w][1]) for w in WHO},key=(0.,.34,-.94,*(lc*1.05)),lod=1,may=('lod',))
# ================================================= midnight
def midnight_(g,oldmid,hitk):
    CD,FB,CB,count_q,curtain_,PFX,CDS=g['CD'],g['FB'],g['CB'],g['count_q'],g['curtain'],g['PFX'],g['CDS'];C0,U1,U2,U3,LIVE=CD.C0,CD.U1,CD.U2,CD.U3,CD.LIVE;FAR=V(-8.5,0,-23)
    few=np.nonzero(FB.k<.17)[0];K_,W_,O_,PH_,RT_=FB.k[few],FB.w[few],FB.o[few],FB.ph[few],FB.rt[few];gb=np.random.default_rng(44);warmb=np.array([[.40,.215,.070]])*(.7+.9*gb.random(len(few))[:,None])
    def sparks(r):
        """as before, but what sinks after the last tone goes on glowing: embers, all the way down to the water"""
        p,c,l=CD.sparks(r);f=np.maximum(r-CD.HUSH-.1-1.5*U3,0);k=(f>.6);dn=(U1>=.5)
        if k.any():
            old=np.exp(-np.maximum(f-.6,0)/1.5);l0=l/np.maximum(old,1e-12);w=1-np.exp(-f/2.2);l=np.where(dn,l0*np.exp(-np.maximum(f-.6,0)/(2.2+2.2*U2))*(.75+.45*np.sin(r*(3+5*U2)+CD.PH[2])*w),l);c=c*(1-w)[:,None]+np.array([1.,.40,.10])*w[:,None]
        return p,c,l
    def birds_(r,T,e):
        """a third of them, and while the number stands they fly an arch over it.  their edge is lit by the fire"""
        n=float(s5(9.6,12.0,r));up=float(ss(15.5,24.,r))
        def at(t):
            q=t-Z;v_=min(max((q-14.)/6.,0),1);a=K_*TAU+(Z*.50+.42*(q-.62*(6*(v_**3-v_**4/2)+max(q-20.,0))))*W_;R=60+150*float(ss(0,1.6,q))+22*O_[:,0]*2+150*float(ss(16,26,q));x=R*np.cos(a);z=C0[2]+R*.62*np.sin(a);y=mix(100,118,ss(0,2,q))+34*O_[:,1]*1.6+18*np.sin(a*2+t*.5)+22*float(ss(8.3,11.5,q))
            n_=float(s5(9.6,12.0,q));k=-z/330.;X=x/k;low=2.6+k*(100+92/(1+(X/178.)**6)-2.6)+k*26*(1+O_[:,1])+k*7*np.sin(a*3+t*.4);y=y*(1-n_)+low*n_+190*float(ss(16,27,q))**1.3;return np.stack([x,y,z],1)
        p=at(T);v=(p-at(T-.05))/.05;col=(CB[few]*.16+warmb*.30+np.array([[.016,.010,.030]]))*(e*(1+.30*hitk(T))*(1-float(ss(21,25,r))));return birds(p,v,PH_+RT_*T,3.9,col,T)
    n=260;g_=np.random.default_rng(9);lx=g_.uniform(-95,95,n);lz=-g_.uniform(28,170,n);lt=np.concatenate([g_.uniform(.8,6.,130),g_.uniform(8.6,16.,130)]);ly=g_.uniform(0,TAU,n);OUT_=np.random.default_rng(19).uniform(20.2,26.6,n)
    def lamps_(r,T,e):
        k=np.nonzero(r>lt)[0]
        if not len(k):k=np.array([0])
        u=np.maximum(r-lt[k],0);tune=sum(math.exp(-(r-t)/.28) for t in CD.TUNE if r>=t);out=1-ss(OUT_[k],OUT_[k]+1.6,r);A,U_,d=lanterns(np.stack([lx[k]+.4*u*np.sin(ly[k]),.05+.9*u**1.25,lz[k]],1),ly[k]+.2*T,1.,1.15*ss(0,.25,u)*(1+.6*np.exp(-u/.3)+.6*tune)*e*(.03+.97*out),T,k)
        for q in(A,U_):q[:,29]*=ss(.0,.30,out)
        m=out>0;return dict(A=A[m],Ad=d[m],U=U_[m],Ud=d[m])
    def eye_(r):return float(np.mean([fire4.eye(max(r-.1*j,1e-3)) if FI else 6.4/(1+.8*CDS.lum(max(r-.1*j,1e-3)))**.55 for j in range(6)]))
    WF=[(-330,-190,-330),(-292,-110,-318),(-250,-8,-306),(-196,96,-296),(-104,160,-290),(20,176,-290),(140,146,-292),(222,10,-306),(262,-80,-318),(310,-180,-330)];SC=6.8                 # she leaps over the number, higher than before, and hardly ever stands before a digit
    pf_=g['levi'].Path(g['world2whale'](WF,SC));dx=lambda x0:float(np.interp(x0,pf_.C[:,0]*SC,pf_.L));DF=g['_P']([154.4,155.70,156.2,157.0,158.0,158.9,159.9,161.2],[dx(-320)-6,dx(-252),dx(-206),dx(-90),dx(90),dx(216),dx(256)+4,dx(300)+18])
    def leap(T,e):return g['whale'](T,WF,float(DF(T)),SC,g['STROKE'](T)+1.,amp=1.,roll=-24,wave=mix(-6,18,ss(155.9,157.6,T)),glow=2.6*1.45*e,lit=.50*e,hue=(.62,.52,1.15,1.15,1.30,1.9))
    def midnight(T):
        r=T-Z;p,c,l=sparks(r+1e-3);p0=sparks(max(r-1/60,1e-3))[0];kick=math.exp(-r/.5);am=(1+1.6*kick+.8*math.exp(-abs(r-12.2)/.5)*(r>12.))*(1-float(ss(16,20,r)));expo=eye_(r);wide=(6.4/expo);e=wide**.78
        ex=[birds_(r,T,e)];wh=[]
        if 154.6<T<161.1:
            wh=[leap(T,e)];ex+=[splash(T,155.82,V(-250,0,-306),4200,56,51,(.62,.62,.95),.0,6.,.36,.25),splash(T,158.95,V(223,0,-306),4600,50,52,(.66,.62,.90),.0,6.5,.36,.25)]
        lamp=[]
        if not FI:F_,lp=CD.fires(r);F_=F_[F_[:,1]>.05].copy();F_[:,6]*=.72;F_[:,7:10]*=.5;ex.append(F_);lamp=[[q[0],q[1],q[2],*(V(*q[3:])*1.1e4)] for q in lp]      # the old fire
        A=lamps_(r,T,e**1.1)
        tl_=math.radians(mix(7.4,11.0,float(ss(.05,1.6,r)))-2.0*float(ss(9.5,12.,r))+.32*wob(T,7.,.9)*am);y_=-math.pi/2+math.radians(.40*wob(T,1.,.8)*am);eye=V(0,2.6+.02*wob(T,5.),0);at_=eye+100*V(math.cos(y_)*math.cos(tl_),math.sin(tl_),math.sin(y_)*math.cos(tl_));fov=mix(45.,51.,float(ss(-.05,.9,r)))
        au=[curtain_(T,-560,-640,640,70,240*(1+.2*hitk(T)),(.030+.040*hitk(T))*e*float(ss(.3,1.5,r))*(1-.45*float(ss(10.5,12.5,r)))*(1-float(ss(17.5,24,r))),1)]
        up=lambda f:float(ss(f['late'],f['late']+.3,r)*(1-.7*ss(8.6,9.8,r)*(1-ss(11.5+.3*f['late'],11.9+.3*f['late'],r)))*(1-ss(15.2+.8*f['jump'],16.6+1.*f['jump'],r)))
        q=count_q(T,p,c,l*(.9+1.2*math.exp(-r/.8)),ex,lamp,fam=False,A=A,prev=p0,aurora=au,whales=wh,cam=(eye,at_,fov,math.radians(.5*wob(T,11.,.7)*am)),expo=expo,gsky=.50*e,gstar=1.*e,fade=1.,amp=.022,rough=.050)
        fine_=1-.34*float(ss(.7,1.7,r)*ss(4.6,3.2,r))                                                  # while the burst gathers into the wheel its sparks are finer: two bright things at once are one too many
        if fine_<1:n_=int((((l*(.9+1.2*math.exp(-r/.8)))>.004)&(p[:,1]>.05)).sum());q['parts'][:n_,6]*=fine_
        lv=(c*l[:,None]).mean(0)
        if FI:q=fire4.into(q,r)
        lc=lv*1.4
        for a in np.asarray(q.get('lights') if q.get('lights') is not None else [],float).reshape(-1,6)[1:]:d=np.linalg.norm(a[:3]-FAR);lc=lc+a[3:]/2.6e4*(330./max(d,60.))**2*.6
        q['bodies']=family(T,FAR,np.maximum(lc*.048,.012).astype(np.float32),up);q.pop('wheel',None)
        q=settle(q,T,164.2,173.3,(172.7,173.6))
        if r<15:q['wheel']=1.19*(1-float(s5(.4,14.6,r)))                                             # while the stars wheel, the sky turns back to where every part begins and ends
        return q
    return midnight
# ================================================= three lines over dark water
LINES=[('NOIZY STUDIO PRODUCTIONS',.036,.40,165.4,.722),('a film by noiz and Claude',.034,.17,166.4,.807),('music made with Suno',.034,.17,167.4,.879)];GONE=(172.45,173.4)
class Credits:
    """in the manner of sign.py: letters far apart, the light behind them goes down a little as they come up.  the darkness goes away again with them, the last picture is untouched"""
    def __init__(s,W,H):
        from sign import Sign
        s.W,s.H=W,H;s.L=[(Sign(W,H,t,size=z,track=k),a,y) for t,z,k,a,y in LINES]
    def on(s,im,T):
        out=1-float(ss(*GONE,T))
        if T<=LINES[0][3]-.4 or out<=0:return im
        W,H=s.W,s.H;p=im.astype(np.float32);y=(np.arange(H)+.5)/H;d=np.zeros(H)
        for S,a,yy in s.L:d=1-(1-d)*(1-.62*float(ss(a-.5,a+1.2,T))*np.exp(-((y-yy)/.075)**2))
        x=(np.arange(W)+.5)/W;m=(.46*out)*d[:,None]*np.exp(-np.abs((x-.5)/.36)**3)[None];p*=(1-m)[...,None]
        for S,a,yy in s.L:
            k=float(ss(a,a+.95,T))*out*.94
            if k<=0:continue
            for x_,l in S.L:
                w,h=l.size;cx,cy=W/2+x_*(1+.006*(T-a)),H*yy;x0,y0=int(np.floor(cx-w/2)),int(np.floor(cy-h/2));from_=(1,0,-(cx-w/2-x0),0,1,-(cy-h/2-y0));a_=np.asarray(l.transform((w+1,h+1),0,from_,3),np.float32)[...,None]/255*k;q=p[y0:y0+h+1,x0:x0+w+1];q+=(np.array([250,243,232],np.float32)-q)*a_[:q.shape[0],:q.shape[1]]
        return (p+.5).clip(0,255).astype(np.uint8)
