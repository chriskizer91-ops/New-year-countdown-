"""Old Salt on the sculptor's table: her head in clay, baked into salt.npz (her shell is arithmetic: guests_salt.shell_).
   python3 sculpt_salt.py [h=.005]     one unit of the head is half its length, it looks towards +z, x to the right, y up;  the shell: one unit is half her length, she looks towards -z
   her head is ONE mosaic: a few large plates of horn (PLATES, by hand), the two sheaths of the beak, and small scales that fill what is left: finest round the eye.  the gold runs in the grooves between them"""
import sys,os,time,numpy as np;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from clay import *
from sculpt import rx,ry,rz,both,cells
from scipy.interpolate import PchipInterpolator as Pch
from scipy.spatial import cKDTree
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));lerp=lambda a,b,t:a+(b-a)*t;gs=lambda x,w:np.exp(-(x/w)**2)
EYE=np.array([.392,.165,.385]);ER=.172;LOOK=np.array([.74,.03,.72])                      # where the eyeball sits, how big, which way it looks when she thinks of nothing
LK=LOOK/np.linalg.norm(LOOK)
# the line of the mouth, seen from the side: how high it runs at each depth z.  hook in front, a long soft curve, and up at the end: she smiles by nature
MZ=np.array([-.14,-.06,.03,.14,.28,.44,.58,.70,.82,1.2]);MY=np.array([.120,.050,-.020,-.085,-.140,-.172,-.180,-.180,-.180,-.180]);mouth=Pch(MZ,MY)
MIN_Z=.05                                                                                  # behind this the lips are one skin
# the plates of her head, by hand (right half; x=0 stands alone).  each is a line from a to b with a thickness r: the next one begins where both are equally far
PLATES=[((0,.36,.66),(0,.43,.56),.060),((.125,.28,.66),(.165,.37,.54),.095),((.0,.50,.34),(0,.53,.22),.110),((.150,.47,.40),(.175,.51,.26),.070),                 # the bridge of the nose, the forehead
        ((.290,.425,.525),(.480,.395,.300),.118),((.255,.24,.56),(.250,.30,.545),.045),                                                                               # the brow: one long plate that hangs over the eye
        ((0,.60,.02),(0,.60,-.10),.150),((.27,.55,.02),(.24,.55,-.14),.150),((.46,.41,.04),(.47,.37,-.08),.095),((0,.55,-.38),(0,.52,-.46),.115),((.23,.49,-.40),(.21,.46,-.50),.130),((.42,.35,-.34),(.40,.33,-.46),.115),      # the crown
        ((.56,.22,-.01),(.565,.16,-.06),.085),((.565,.04,.03),(.57,.00,-.04),.065),((.555,.13,-.27),(.545,.06,-.33),.120),((.53,-.12,-.08),(.53,-.13,-.16),.090),((.50,-.14,-.40),(.48,-.16,-.46),.095),   # the cheek behind the eye
        ((.455,-.235,.12),(.47,-.24,.00),.075),((.30,-.38,.24),(.36,-.36,.08),.080),((.44,-.33,-.18),(.42,-.35,-.28),.080)]                                      # the jaw
BEAK=[([(0,.040,.84),(.10,.035,.79),(.20,.000,.70),(.285,-.040,.58),(.345,-.070,.46),(.40,-.085,.34),(.44,-.080,.22),(.47,-.050,.12)],[.085,.085,.080,.072,.060,.048,.036,.022],[(0,-.15,.86),(.12,-.10,.78),(.22,-.11,.68),(.30,-.115,.56),(.355,-.115,.44),(.40,-.105,.34),(.45,-.070,.20),(.495,-.010,.06),(.515,.060,-.05),(.520,.125,-.14)],[.10,.10,.095,.085,.07,.055,.040,.030,.023,.010]),
      ([(0,-.27,.70),(.14,-.27,.62),(.24,-.26,.50),(.32,-.245,.38),(.38,-.20,.27)],[.085,.085,.075,.055,.030],[(0,-.20,.72),(.16,-.20,.62),(.27,-.20,.48),(.34,-.18,.36),(.42,-.145,.22),(.475,-.085,.09),(.505,-.010,-.02),(.515,.055,-.10)],[.06,.06,.055,.045,.036,.030,.022,.010])]     # the horn of the beak, above and below: each two lines
NICKS=[(.115,.030,.016),(.205,.020,.011),(-.075,.022,.012),(-.255,.030,.015),(.315,.018,.010),(-.350,.020,.011)]                      # a long life: small pieces are missing from the edge.   x (how far round), how wide, how deep
def along(P,a,b):
    a,b=np.asarray(a,np.float32),np.asarray(b,np.float32);d=b-a;t=np.clip((P-a)@d/(d@d+1e-12),0,1);return np.linalg.norm(P-a-t[:,None]*d,axis=1)
class Mosaic:
    """which scale a place belongs to, and how far it is to the next one"""
    def __init__(s,P,N):
        r=np.random.default_rng(12);s.big=[];s.mid=[]
        for a,b,w in PLATES:
            for k in((1,) if a[0]==0 else (1,-1)):s.big.append(([((a[0]*k,a[1],a[2]),(b[0]*k,b[1],b[2]),w)],0,w))
        for B in BEAK:s.big.append(([((a[0]*k,*a[1:]),(b[0]*k,*b[1:]),(u+v)*.5) for L,W in(B[:2],B[2:]) for k in(1,-1) for a,b,u,v in zip(L,L[1:],W,W[1:])],2,.08))
        s.mid=np.array([np.mean([np.add(a,b)/2 for a,b,_ in L],0) for L,_,_ in s.big],np.float32);s.kind=np.array([k for _,k,_ in s.big]);s.rad=np.array([w for _,_,w in s.big])
        F=s.far(P).min(0);h=P[:,0]>=-.002;rs=s.size(P,N);o=r.permutation(np.nonzero(h&(F>rs*1.15))[0]);G={};S=[];cell=.03                        # the small ones: thrown on the right half, as close as they fit, then mirrored
        T=None;L_=[];Rr=[]
        for i in o:
            p,q=P[i],rs[i]
            if p[0]<q*.55:
                if p[0]>q*.22:continue
                p=p*[0,1,1]
            c=tuple(np.floor(p/.12).astype(int));ok=True
            for dx in(-1,0,1):
                for dy in(-1,0,1):
                    for dz in(-1,0,1):
                        for j in G.get((c[0]+dx,c[1]+dy,c[2]+dz),()):
                            if ((L_[j]-p)**2).sum()<(.86*(Rr[j]+q))**2:ok=False;break
                        if not ok:break
                    if not ok:break
                if not ok:break
            if ok:G.setdefault(c,[]).append(len(L_));L_.append(p);Rr.append(q)
        L_,Rr=np.array(L_,np.float32),np.array(Rr,np.float32);m=L_[:,0]>0;s.sp=np.concatenate([L_,L_[m]*[-1,1,1]]).astype(np.float32);s.sr=np.concatenate([Rr,Rr[m]]);s.tree=cKDTree(s.sp);print(len(s.big),'plates,',len(s.sp),'small scales',flush=True)
    def size(s,P,N):
        a=np.abs(P)*[1,0,0]+P*[0,1,1];d=np.linalg.norm(a-EYE,axis=1)/ER;q=.046+.010*sst(.2,.8,.5+.5*noise(P*4,71));q=lerp(q,.019+.014*sst(1.1,1.75,d),sst(2.0,1.45,d));q=lerp(q,.034,sst(-.55,-.85,P[:,2]));q=lerp(q,.040,sst(-.24,-.38,P[:,1])*sst(2.,2.4,d));return q
    def far(s,P):return np.stack([np.min([along(P,a,b)-w for a,b,w in L],0) for L,_,_ in s.big]).astype(np.float32)
    def at(s,P):
        """e: distance to the border, k: which (the small ones from 100 on), u: distance from its middle, m: its middle, r: how large, w: how large the two are that meet here"""
        w=.012*np.stack([noise(P*7,1),noise(P*7,2),noise(P*7,3)],1)+.0035*np.stack([noise(P*27,1),noise(P*27,2),noise(P*27,3)],1);Q=(P+w).astype(np.float32);B=s.far(Q);k=B.argmin(0);f1=np.take_along_axis(B,k[None],0)[0];np.put_along_axis(B,k[None],9.,0);k2=B.argmin(0);f2=np.take_along_axis(B,k2[None],0)[0]
        d,j=s.tree.query(Q,k=6,workers=2);d=d.astype(np.float32)-s.sr[j]*.80;o=np.argsort(d,1)[:,:2];sd=np.take_along_axis(d,o,1);sj=np.take_along_axis(j,o,1)                                       # small against small, small against large
        A=np.stack([f1,f2,sd[:,0],sd[:,1]],1);O=np.argsort(A,1)[:,:2];K=np.stack([k,k2,100+sj[:,0],100+sj[:,1]],1);a=np.take_along_axis(A,O,1);K=np.take_along_axis(K,O,1);e=(a[:,1]-a[:,0])*.5;M=np.concatenate([s.mid,np.zeros((100-len(s.mid),3),np.float32),s.sp]);R=np.concatenate([s.rad,np.zeros(100-len(s.rad)),s.sr]).astype(np.float32);kd=np.concatenate([s.kind,np.zeros(100-len(s.kind),int),np.ones(len(s.sp),int)])
        return dict(e=e,k=K[:,0],k2=K[:,1],mid=M[K[:,0]],r=R[K[:,0]],w=np.minimum(R[K[:,0]],R[K[:,1]]),kind=kd[K[:,0]],f=a[:,0])
def places(P):
    """round the eye: how far from its middle (in eyes), how far round (0 the back corner, pi/2 above, pi the front corner)"""
    a=np.abs(P)*[1,0,0]+P*[0,1,1]-EYE;u=np.array([LK[2],0,-LK[0]]);u/=np.linalg.norm(u);v=np.cross(LK,u);x,y,z=a@u,a@v,a@LK;return np.hypot(x,y)/ER,np.arctan2(y,x),z/ER,np.linalg.norm(a,axis=1)/ER
def head(h=.0055,anchors=None):
    t0=time.time();F=Field((-.80,-.76,-1.16),(.80,.82,1.12),h);p=F.pts();x,y,z=p[...,0],p[...,1],p[...,2];E=lambda c,r,R=None:ell(c,r,R)[0](p);C=lambda a,b,ra,rb=None:cap(a,b,ra,rb)[0](p)
    S=lambda f:np.minimum(f(1),f(-1))
    # the upper head
    U=E((0,.135,-.20),(.555,.455,.60));U=smin(U,E((0,.110,.30),(.390,.375,.46)),.20);U=smin(U,E((0,.030,.60),(.235,.265,.25)),.18);U=smin(U,C((0,.10,.70),(0,-.06,.80),.135,.095),.10);U=smin(U,E((0,.03,-.60),(.48,.43,.44)),.18)
    U=smin(U,S(lambda s:E((s*.400,-.060,-.02),(.190,.215,.29))),.15)                                                     # cheeks
    U=smin(U,S(lambda s:E((s*.345,.160,.330),(.205,.215,.235))),.14);U=smin(U,E((0,-.12,.775),(.155,.130,.085)),.08)       # the hill of the eye;  the hook of the beak
    U=smin(U,S(lambda s:E((s*.300,.300,.330),(.170,.150,.230))),.10)                                                     # between brow and forehead there is no ditch any more
    mz=mouth(np.clip(z,-.12,1.2)).astype(np.float32);hook=.085*np.exp(-(np.sqrt(x*x+.0006)/.120)**1.5)*sst(.60,.80,z);my=mz-hook
    for x0,w,d in NICKS:my=my+d*np.exp(-(np.abs((x-x0)/w))**2.6)*sst(.42,.52,z).astype(np.float32)                         # what is missing from the edge
    L=E((0,-.250,.12),(.335,.205,.54));L=smin(L,C((0,-.255,.42),(0,-.235,.655),.150,.072),.12);L=smin(L,E((0,-.20,-.30),(.45,.31,.50)),.16)      # the lower jaw and the throat
    cut=sst(MIN_Z-.06,MIN_Z+.04,z);G0=smin(U,L,.12);U1=smax(U,my-y,.016);L1=smax(L,y-(mz-hook-.012),.020);F.F=(lerp(G0,smin(U1,L1,.008),cut)).astype(np.float32);del E,C,G0,U1,L1,p,cut
    fu=Field(F.lo,F.lo+h*(F.n-1),h);fu.n=F.n;fu.F=U.astype(np.float32);Lp=[]
    def out(f,yy,zz):q=np.stack([np.linspace(0,.78,400),np.full(400,yy),np.full(400,zz)],1);v=f.at(q);return q[int(np.argmax(v>0)),0] if v[0]<0 else None
    # the edge of the beak: thinner than it was, and worn
    for a in np.linspace(0,1,64):
        zz=lerp(.86,.07,a);yy=float(mouth(zz))+.030;q=out(fu,yy,zz)
        if q is not None:Lp.append((q,yy,zz))
    Lp=np.array(Lp);n_=len(Lp);F.add(both(lambda s:chain([(s*(a-.018),b+.006,c) for a,b,c in Lp],[.026*min(1,(n_-i)/14)*min(1,.35+i/16) for i in range(n_)])),.050)
    # the corner of the mouth: the line runs on into the cheek, upwards, and the cheek lifts beside it
    cr=[(float(mouth(z_))+.004,z_) for z_ in np.linspace(.10,-.13,9)];F.add(both(lambda s:chain([(s*(out(F,y_,z_)-.002),y_,z_) for y_,z_ in cr],[.021*(1-i/10.5) for i in range(9)])),.025,carve=True)
    cb=[(-.115,.06),(-.060,-.045),(.025,-.130),(.115,-.180)];F.add(both(lambda s:chain([(s*(out(F,y_,z_)-.012),y_,z_) for y_,z_ in cb],[.020,.036,.034,.012])),.07)
    # the brow, a heavy plate;   the skin that holds the eye: it lies close round the ball and goes over into the cheek
    d=LK;u=np.cross([0,1,0],d);u/=np.linalg.norm(u);v=np.cross(d,u)
    ring=lambda s,r,back,a0,a1,R0:[[(q[0]*s,q[1],q[2]) for q in [EYE+d*back+(u*np.cos(t)+v*np.sin(t))*r for t in np.linspace(a0,a1,26)]],[R0*(.35+.65*np.sin(np.pi*k/25)) for k in range(26)]]
    F.add(both(lambda s:ell((s*(EYE-d*ER*.10)[0],(EYE-d*ER*.10)[1],(EYE-d*ER*.10)[2]),(ER*1.17,)*3)),.11)
    F.add(both(lambda s:chain(*ring(s,ER*1.26,.018,np.radians(12),np.radians(178),.038))),.085)
    F.add(both(lambda s:chain(*ring(s,ER*1.30,.004,np.radians(196),np.radians(338),.020))),.075)                          # a soft bag under it
    LINE=np.array([(out(F,y_,z_) or .5,y_,z_) for y_,z_ in [(float(mouth(z_)),z_) for z_ in np.linspace(.80,-.14,70)]])
    e_=EYE+d*ER*1.42;F.add(both(lambda s:ell((s*e_[0],e_[1],e_[2]),(ER*1.30,)*3)),.016,carve=True)                          # the opening for ball and lids
    F.add(both(lambda s:ell((s*.050,.080,.825),(.024,.017,.05),rx(20))),.020,carve=True)                                   # nostrils
    F.add(both(lambda s:chain([(s*.10,-.42,.42),(s*.13,-.47,.12),(s*.12,-.49,-.2),(s*.10,-.46,-.55)],[.012,.022,.026,.02])),.06)           # loose skin under the chin
    P,N,Q=F.skin(pull=3);T=tris(Q,P);ao=F.shade(P,N,reach=(.03,.08,.16,.3));print('clay',len(P),len(T),round(time.time()-t0),'s',flush=True)
    # ------- what lies on the skin
    MO=Mosaic(P,N)
    hk_=lambda P:.085*np.exp(-(np.sqrt(P[:,0]**2+.0006)/.120)**1.5)*sst(.60,.80,P[:,2]);lip=lambda P:P[:,1]-mouth(np.clip(P[:,2],-.14,1.2))+hk_(P)
    def bump(P):
        m=MO.at(P);e,r,w=m['e'],m['r'],m['w'];rho,az,dz,_=places(P);big=sst(.040,.075,r);horn=m['kind']==2;eye=sst(1.75,1.35,rho)*(dz>-.6)
        gw=lerp(.0050,.0095,sst(.035,.080,w));hi=lerp(.0065,.0170,big);hi=hi*(1-.75*(rho<1.75)*np.exp(-((az-2.35)/.45)**2)*(~horn));o=hi*(sst(0,1.,e/(.30*r+.016))-1.)-lerp(.0035,.0080,sst(.035,.080,w))*gs(e,gw)                                           # a plate is a low hill; between two of them a groove
        yr=e/(.0150+.004*np.sin(m['k']*3.1));o=o+big*(~horn)*(-.0015*np.exp(-((np.abs((yr+.45*noise(P*8,4))%1-.5))/.16)**2)*sst(.012,.022,e)*sst(.115,.060,e))                                  # a line for every hundred years
        o=o+(~horn)*big*(.0030*fbm(P*13,3,6)+.0007*fbm(P*48,2,12)-.0040*sst(.58,.72,.5+.5*noise(P*19,33))*sst(.02,.04,e))+(~horn)*(1-big)*.0012*fbm(P*50,2,12)                                      # worn, with small pits
        lr=lip(P);o=o+horn*sst(.004,.045,np.abs(lr+.006))*(.0013*noise(P*[26,6,26],5)+.0008*noise(P*[62,11,62],15)-.0058*gs(noise(P*[9,3.2,9],16),.045)*sst(.0,.35,noise(P*5,17)+.25)+.0030*fbm(P*9,3,3)-.0032*gs(((lr/.052+.55*noise(P*[5,3,5],58)+.15*noise(P*19,59))%1-.5),.12)*sst(.02,.05,np.abs(lr))*sst(-.35,.30,noise(P*6,57)+.1))                                # horn grows in upright strands, and has cracks
        a_=np.pi/2-np.abs(az-np.pi/2);cir=eye*(-.0052*gs(((rho+.035*noise(P*9,51)+.05*np.cos(az*2))/.150)%1-.5,.13)*sst(1.02,1.12,rho)*sst(-.55,.20,noise(P*[7,7,7],52)+.35))                 # folds round the eye
        cro=-.0085*gs(((az*2.7+.5+.05*noise(P*9,61))%1-.5),.105)*np.exp(-((az+.02)/.60)**4)*sst(1.12,1.32,rho)*sst(2.25,1.70,rho)                                                              # the wrinkles of somebody who has smiled for two hundred years
        l_=lip(P);mw=-.0050*gs(((l_/.030+.20*noise(P*8,56))%1-.5),.14)*sst(.012,.03,np.abs(l_))*sst(.11,.05,np.abs(l_))*sst(.10,-.02,P[:,2])*sst(-.24,-.14,P[:,2])
        th=sst(-.22,-.36,P[:,1]+.10*sst(.3,-.5,P[:,2]))*(~horn)*(1-big);return o+cir+cro+mw-th*.0075*gs(noise(P*[5,26,7]+3,9),.10)
    ee=h*.75;a=np.where(np.abs(N[:,1:2])<.9,np.array([[0,1.,0]]),np.array([[1.,0,0]]));t1=np.cross(a,N);t1/=np.linalg.norm(t1,axis=1,keepdims=True);t2=np.cross(N,t1);d=bump(P);n=N.copy()
    for t in(t1,t2):n=n-t*((bump(P+ee*t)-bump(P-ee*t))/(2*ee))[:,None]
    X=P+N*d[:,None];n/=np.linalg.norm(n,axis=1,keepdims=True)
    # where the film touches her (frogs, the small foot) the skin stays where it was
    if anchors is not None:
        wide=[0]*len(anchors[0])
        for _ in range(8):
            k=cKDTree(X)
            for i_,(p_,q_) in enumerate(zip(*anchors)):
                j=k.query(p_)[1];near=np.linalg.norm(X-p_,axis=1);w=np.exp(-(near/.012)**2);dl=(((p_-X)@q_)*w).sum()/w.sum();wide[i_]=max(wide[i_],float(np.clip(5*abs(dl),.055,.11)));X=X+(q_*dl)[None]*np.exp(-(near/wide[i_])**2)[:,None]
        for _ in range(4):                                                      # the last centimetre: the nearest corner goes exactly there
            for p_ in anchors[0]:j=np.linalg.norm(X-p_,axis=1).argmin();v_=p_-X[j];X=X+v_[None]*np.exp(-(np.linalg.norm(X-X[j],axis=1)/.045)**2)[:,None]
    m=MO.at(P);e,r,w,kd=m['e'],m['r'],m['w'],m['kind'];rho,az,dz,_=places(P);big=sst(.040,.075,r);horn=(kd==2);eye=sst(1.80,1.40,rho)*(dz>-.6);l_=lip(P)
    # colours
    c=lambda *v:np.array(v,float);a=lambda w:np.asarray(w,float)[:,None];rn=lambda s:np.random.default_rng(s).random(5000)[m['k']%5000]
    m1=.5+.5*fbm(P*5,4,21);m2=.5+.5*fbm(P*17,4,22);dr=P-m['mid'];ln=np.linalg.norm(dr,axis=1,keepdims=True);dr=dr/(ln+1e-6);U=ln[:,0]/(ln[:,0]+e+1e-6)
    ray=.5+.5*(.60*noise(dr*6.5+a(rn(1)*30),23)+.40*noise(dr*15.+a(rn(2)*30),24));ray=lerp(.45,sst(.46,.74,ray),sst(.12,.45,U))*sst(1.02,.62,U)                                                          # tortoiseshell, as on her back: amber that runs out from the middle
    night,amber,moss=c(.0160,.0210,.0360),c(.190,.088,.028),c(.034,.052,.022);plate=lerp(night,amber,a(ray*(.25+.75*rn(3))))*a((.70+.60*m2)*(.75+.5*rn(4)))
    small=lerp(c(.026,.029,.042),c(.092,.064,.044),a(sst(.30,.75,m1)*.6+.4*rn(5)))*a(.60+.55*m2);thr=sst(-.20,-.40,P[:,1]+.10*sst(.3,-.5,P[:,2]));small=lerp(small,c(.170,.125,.090)*a(.55+.65*m2),a(thr*.75));small=lerp(small,c(.120,.092,.080)*a(.55+.75*m2),a(eye*.85))
    hz=np.clip((np.abs(l_)-.004)/.20,0,1);hc=lerp(c(.250,.180,.105),c(.048,.035,.036),a(sst(.00,.46,hz+.13*noise(P*[16,3.5,16],25)+.10*(m2-.5))));hc=hc*a((1.+(.70*(.5+.5*noise(P*[34,6,34],26))-.38)*sst(.004,.045,np.abs(l_+.006)))*(1-.80*gs(l_+.007,.008))*(1-.90*sst(.004,-.006,l_)*sst(-.075,-.045,l_)*sst(.56,.42,P[:,2])*sst(-.14,.0,P[:,2]))*(1-.35*gs(((l_/.052+.55*noise(P*[5,3,5],58)+.15*noise(P*19,59))%1-.5),.13)*sst(.02,.05,np.abs(l_))*sst(-.35,.30,noise(P*6,57)+.1)))
    bd=(np.abs(l_)/.040+.75*noise(P*[4.5,3,4.5],58)+.12*noise(P*[13,8,13],59))%1;tk=sst(.35,.70,.5+.5*noise(P*[7,5,7],57));hc=hc*a(1+(.50*np.sin(np.pi*np.clip(bd,0,1))**2*bd-.12-.30*gs((bd+.5)%1-.5,.16))*(.35+.65*tk)*sst(.030,.070,np.abs(l_)))
    col=lerp(small,plate,a(big));col=np.where(horn[:,None],hc,col);edge=np.exp(-((e-.017)/.0075)**2)*sst(.03,.075,w);col=lerp(col,c(.250,.205,.150),a(edge*.42*(.35+.9*sst(.35,.7,m2))))                    # the rim of a plate is worn pale
    gr=gs(e,lerp(.0045,.0085,sst(.03,.08,w)));col=col*a(1-.80*gr);up=sst(.15,.75,N[:,1]);mo=sst(.50,.74,.5+.5*fbm(P*8,3,27))*sst(.034,.008,e)*up*(rho>1.3);col=lerp(col,moss*a(.5+m2),a(.75*mo))                          # moss, where the rain stands
    sm_=np.clip(sst(.52,.78,.5+.5*fbm(P*7,4,28))*(.30+.70*sst(.030,.006,e))*(.35+.65*up)+.9*sst(.40,.75,.5+.5*fbm(P*12,3,29))*gs(rho-1.22,.16)*sst(-1.9,-.9,az)*sst(.35,-.4,az)+.40*sst(.45,.8,.5+.5*noise(P*[15,11,15],30))*horn*sst(.050,.016,l_)*sst(.0,.010,l_)*sst(.44,.58,P[:,2]),0,1)          # salt: in the grooves, under the eye where it wept, along the edge of the beak
    col=lerp(col,c(.46,.44,.47),a(sm_*.55*(.45+.55*m2)))
    aP=np.abs(P)*[1,0,0]+P*[0,1,1];dl=np.full(len(P),9.);near=np.abs(l_)<.07
    for i in range(len(LINE)-1):
        q=aP[near];A0,B0=LINE[i].copy(),LINE[i+1].copy();q=q+np.stack([0*q[:,0],hk_(P)[near],0*q[:,0]],1);t=np.clip((q-A0)@(B0-A0)/((B0-A0)@(B0-A0)+1e-9),0,1);dl[near]=np.minimum(dl[near],np.linalg.norm(q-A0-t[:,None]*(B0-A0),axis=1))
    wd=.012*sst(-.17,-.06,P[:,2])+.002;col=col*(1-.92*gs(dl,wd))[:,None];gl_=gs(dl,.025)
    vein=.45+.75*sst(.25,.75,.5+.5*fbm(P*6,3,41));glow=(gs(e,lerp(.0040,.0062,sst(.03,.08,w)))+.16*np.exp(-e/.013)*sst(.03,.08,w))*lerp(.10,1.,sst(.040,.095,w))*vein*(1-gl_)*sst(1.30,1.62,rho)*sst(-1.02,-.72,P[:,2]);glow=glow*(1-.55*thr)*np.where(w>.028,sst(.0195,.0105,e),1.)*(1-gs(l_,.075)*sst(-.02,.10,P[:,2]))*(1-.85*(m['kind']==2)*sst(.32,.20,P[:,2]))
    deep=big*(~horn)*sst(.022,.050,e)*(sst(.40,.78,.5+.5*fbm(P*4.2,4,42))*.8+.2)*(1-ray*.7)                                                    # the night inside a plate
    seam=(e<.0245)&((big>.5)|((w>.028)&(glow>.02)))&(~horn);zone=np.where(seam,3,np.where(horn,2,np.where(big>.5,0,1)))
    g=np.random.default_rng(4);ws=np.clip(deep,0,None)**1.0*(e>.026);st=g.choice(len(P),700,replace=False,p=ws/ws.sum());ws=sm_**3*(ao>.25)*(1-.75*horn)*(1-.6*(P[:,1]<-.2));cc=g.choice(len(P),70,replace=False,p=ws/ws.sum());tr=cKDTree(P);cr=np.concatenate([tr.query(P[j]+g.normal(size=(int(n_),3))*w_)[1] for j,n_,w_ in zip(cc,g.geometric(1/24,70).clip(9,80),g.uniform(.008,.028,70))]);cx=np.unique(cr[sst(-.4,.2,N[cr,1])*(ao[cr]>.2)>g.random(len(cr))])
    print(len(cx),'crystals');print(f'head: {len(T):,} triangles, {time.time()-t0:.0f} s',flush=True);return dict(P=X,N=n,ao=ao,col=np.clip(col,0,1),glow=glow,deep=deep,zone=zone,T=T,star=st,salt=cx)
def tidy(P,T,*more):
    """neighbours lie next to each other, so that the file is small.  also gives where every point went"""
    k=np.lexsort((P[:,2],P[:,1],np.floor((P[:,0]-P[:,0].min())/.05)));r=np.empty(len(P),int);r[k]=np.arange(len(P));T=r[T];T=T[np.argsort(T.min(1))];return (P[k],T,r,*[m[k] for m in more])
def pack_head(o,D):
    P,T,r,N,ao,col,glow,deep,zone=tidy(D['P'],D['T'],D['N'],D['ao'],D['col'],D['glow'],D['deep'],D['zone']);lo,hi=P.min(0),P.max(0);u8=lambda a:(np.clip(a,0,1)*255).round().astype(np.uint8)
    o.update(h_b=np.stack([lo,hi]).astype(np.float32),h_p=((P-lo)/(hi-lo)*65535).round().astype(np.uint16),h_n=(N*2000).round().astype(np.int16),h_a=u8(ao),h_c=u8(np.sqrt(col)),h_g=u8(glow/1.4),h_s=u8(deep),h_z=zone.astype(np.uint8),h_t=np.diff(T.ravel(),prepend=0).astype(np.int32),h_star=np.sort(r[D['star']]).astype(np.int32),h_salt=np.sort(r[D['salt']]).astype(np.int32))
# where the film touches her: six of the seven frogs of shot 14 (red .. rose; blue sits on her neck), the small foot of shot 16.   place, and which way the skin looks
TOUCH=(np.array([(-0.06294, 0.41068, 0.59836), (-0.00516, 0.51102, 0.34723), (0.07491, 0.55739, 0.09851), (0.46312, 0.44914, 0.36615), (0.32882, 0.50618, -0.31906), (0.45491, 0.29779, -0.57018), (-0.04865, -0.08128, 0.89474)]),np.array([(-0.0172, 0.98906, 0.14651), (-0.00601, 0.99631, 0.08566), (0.0749, 0.99308, 0.09048), (0.13389, 0.98996, 0.04541), (0.17169, 0.98515, 0.00316), (0.31276, 0.94624, -0.08251), (-0.31219, -0.12026, 0.94238)]))
if __name__=='__main__':
    h=[float(x[2:]) for x in sys.argv[1:] if x.startswith('h=')];f=os.environ.get('SALT',HERE+'/salt.npz');o={};pack_head(o,head(*(h or [.005]),TOUCH));np.savez_compressed(f,**o);print(f,round(os.path.getsize(f)/1e6,2),'MB')
