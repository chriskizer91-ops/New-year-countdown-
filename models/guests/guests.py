"""THE GUESTS of part 3.   each is a function of the second T and gives a dict: bodies=[...], and what else it brings: parts (streaks of light), lights (rows x y z r g b), rings (rows for on_water), lamps
     choir(T,...)  frog(T,...)   seven small frogs, each its own character and its own note       guests_choir.py
     umbrella(T,...)             a jellyfish as wide as a village square, in the air              guests_umbrella.py
     salt(T,...)  salt_at(...)   Old Salt, the ground itself: a turtle under the water            guests_salt.py
     word.py                     one light for each tone, out of part3/shots.json
     octave(T,...)  ringlet(T,...)   two more who wait for another film                            here
   join(a,b,...) puts several of these dicts together, into(moment,a,b,...) hangs them into a moment.   metres, x right, y up, z towards the viewer.  see NOTES.md and look.py"""
from guests_tools import *
from guests_tools import _C
from guests_choir import frog,choir,SEATS
from guests_umbrella import umbrella
from guests_salt import salt,salt_at,seats,spot,on_skin,runoff,plate_order
# ═══════════════════════════════════════════════════════════ 2  OCTAVE
def curl(L,n,lean,c,d,s1,wob):
    """a line that stands up, leans and rolls itself in like a young fern.  gives points in its own plane, angle, length along it"""
    s=np.linspace(0,L,n);h=s[1]-s[0];k=c/(L-s+d)*ss(s1-1.2,s1+1.6,s);a=lean*(1-ss(0,s1*1.1,s))*1.+np.cumsum(k)*h+wob(s);x=np.cumsum(np.sin(a))*h;y=np.cumsum(np.cos(a))*h;return x-x[0],y-y[0],a,s
# the eight: where it comes out of the water (x, z), how long, which way it bends (degrees, 0 = to the right), how far it leans back first, how much it rolls in, how thick
ARMS=[(-11.5,-8.0,1.00,8,-.36,2.9,1.),(-7.9,-2.9,.50,-4,.15,2.3,.62),(-5.2,-15.0,1.10,186,-.30,3.0,1.),(-.6,-20.0,.86,2,-.40,2.9,.9),(8.6,-20.5,.98,172,-.42,3.1,1.),(12.6,-13.5,1.16,184,-.26,2.8,1.05),(9.7,-4.6,.98,192,-.46,3.0,.95),(2.2,-23.,1.12,10,-.34,3.0,1.)]
def dry(I,V,y=-.03):
    """only what is over the water"""
    return I[(V[:,1][I]>y).any(1)]
def octave(T,at=(0,0,0),arms=ARMS,up=None,notes=None,size=1.,hold=1.,head=True,look=(-.36,.0,1.),peek=1.,bright=1.,lampsize=1.05,headat=(4.1,0,-15.2),headsize=4.5):
    """eight arms come up round the family, one for every note of the scale, and each takes a lantern to hold.   up: eight numbers 0..1, how far each arm is out.   notes: eight lists of seconds, an arm lights up along its cups on its note.   peek 0..1: how far the head is out"""
    up=np.ones(8) if up is None else np.asarray(up,float);notes=notes or [[.3+.25*i+2*j for j in range(-1,8)] for i in range(8)];at=np.asarray(at,float);n,m=460,64;L=12.6;pr_=[];bod=[];lamps=[];lights=[]
    mats=[B.mat(.42,1.,.15,.45,.15,.75,grain='pores',per=22,deep=.0011,light=(1.,.50,.34),rim=.02),B.mat(.38,1.,.1,.6,.3,.7,light=(1.,.72,.46)),B.mat(.08,1.,0,.2,0,1.,light=(1.,.7,.3))]
    for i in range(8):
        u=up[i]
        if u<=.002:continue
        ax_,az_,hi,sd,ln,cu,tk=arms[i];ph=i*2.4;LL=L*hi;c=mix(cu+1.1,cu,u)+.10*math.sin(T*.6+ph);wob=lambda s:.05*np.sin(s*.55-T*1.1+ph)*np.minimum(s/3,1)+.035*np.sin(s*1.1-T*1.7+ph*2)*np.minimum(s/3,1)
        x,y,a,s=curl(LL,n,ln+.05*math.sin(T*.5+ph),c,1.12*hi,LL*.46,wob);side=math.radians(sd);pl=A3(math.cos(side),0,-math.sin(side));bn=np.cross(pl,A3(0,1,0));base=at+A3(ax_,-1.2-(1-u)*9.8*hi,az_)*size;out=.10*np.sin(s*.5-T*.8+ph)*np.minimum(s/4,1)
        C=base+(pl*x[:,None]+A3(0,1,0)*y[:,None]+bn*out[:,None])*size;t=unit(np.gradient(C,axis=0));nn=unit(np.cos(a)[:,None]*pl-np.sin(a)[:,None]*A3(0,1,0));bb=np.cross(t,nn);bb=unit(bb);nn=np.cross(bb,t)
        w0=int(np.argmin(np.abs(C[:n//3,1])));pr_+=[*ripples(T+i*.6,C[w0,0],C[w0,2],.5*size*tk)] if u>.02 else []
        r=(.56*(1-s/LL)**.80+.052)*size*tk*(1+.03*np.sin(s*2.-T*1.6+ph));con=np.cumsum((s[1]-s[0])*size/r);p=np.linspace(0,TAU,m+1)[:-1];cp,sp=np.cos(p),np.sin(p);fl=np.where(sp>0,.80,1.0)                      # flat where the cups are
        X=C[:,None]+r[:,None,None]*(bb[:,None]*cp[None,:,None]+nn[:,None]*(sp*fl)[None,:,None]);N=nor(X,False,True,C[:,None])
        back=ss(.55,-.35,sp)[None]*np.ones((n,1));v=p[None]/TAU*8;b1,b2,k=cells2(con[:,None]*1.05*np.ones((1,m)),v*np.ones((n,1)),i,.45);on=(k>.30);rs=.13+.16*k;spot=(1-ss(rs-.03,rs+.02,b1))*on*back;rg=np.exp(-((b1-rs-.045)/.030)**2)*on*back;mot=vn2(con[:,None]*2.2+0*v,v*2.+0*con[:,None],i+5)*.6+vn2(con[:,None]*6+0*v,v*6+0*con[:,None],i+9)*.4;hot=swell(T,notes[i],.18,.6);run=np.exp(-((con/con[-1]-1.25*np.clip((T-min([q for q in notes[i] if q>T-3.2],default=1e9))/1.1,0,2))/.10)**2);gl=(.045+.30*hot+.62*run)*bright
        rgb=mix(np.array([.66,.40,.31]),mix(np.array([.36,.085,.105]),np.array([.60,.27,.17]),(s/LL)[:,None])[:,None],back[...,None]);rgb=rgb*(.62+.76*mot)[...,None];rgb=mix(rgb,rgb*np.array([.45,.22,.50]),spot[...,None]);rgb=mix(rgb,np.array([.72,.46,.36]),(rg*.8)[...,None]);rgb=rgb*(.88+.24*h1(np.floor(con*3))[:,None,None])
        V=vt(X,N,rgb,0,1.,(p*.5)[None]*r[:,None],s[:,None],rg*gl[:,None]*.22);parts_=[(V,net(n,m,False,True))]
        # the cups, two rows, smaller and smaller
        u0=np.arange(con[0]+.3,con[-1]-.2,.50);q=np.interp(u0,con,np.arange(n));j=q.astype(int);f=(q-j)[:,None];J=np.minimum(j+1,n-1);g=lambda Z:Z[j]*(1-f)+Z[J]*f;cc,t_,n_,b_,rr=g(C),unit(g(t)),unit(g(nn)),unit(g(bb)),np.interp(u0,con,r);keep=cc[:,1]>-.6;alt=np.where(np.arange(len(u0))%2,1.,-1.);cc,t_,n_,b_,rr,alt,u1=[z[keep] for z in(cc,t_,n_,b_,rr,alt,u0)]
        w=np.linspace(0,TAU,15)[:-1];pr=np.array([[1.0,-.10],[1.12,.16],[1.06,.34],[.84,.40],[.66,.30],[.50,.08],[0.02,.02]]);an=.46;nd=unit(n_*.88+b_*(alt*an)[:,None]);bd=unit(np.cross(t_,nd));ctr=cc+nd*(rr*.80)[:,None];rc=rr*.37
        Y=ctr[:,None,None]+rc[:,None,None,None]*(pr[None,:,None,0,None]*(bd[:,None,None]*np.cos(w)[None,None,:,None]+t_[:,None,None]*np.sin(w)[None,None,:,None])+pr[None,:,None,1,None]*nd[:,None,None])
        if len(Y):
            e1,e2=np.roll(Y,-1,2)-np.roll(Y,1,2),np.gradient(Y,axis=1);M=unit(np.cross(e2,e1));M=M*np.sign(((M[:,1]*(Y[:,1]-ctr[:,None])).sum(-1)).mean()+1e-9);gc=np.interp(u1,con,gl);ee=np.array([0,.05,.55,1.,.7,.25,.12])[None,:,None]*gc[:,None,None]*np.ones((1,1,14));rg_=np.array([.70,.50,.40])*np.array([1,1,1.05,1.1,.9,.6,.5])[None,:,None,None];I0=net(7,14,False,True);K=len(Y);parts_.append((vt(Y,M,rg_*np.ones(Y.shape[:-1]+(1,)),1,np.array([.6,.8,1,1,.8,.6,.5])[None,:,None],0,0,ee),(I0[None]+np.arange(K)[:,None,None]*98).reshape(-1,3)))
        V,I=weld(parts_);bod.append(B.body(V,dry(I,V),mats,ss=2,bl=9.,key=SOFT));z=int(n*.90);eye=C[z:].mean(0);hc=C[int(n*.74):].mean(0)
        low=C[int(n*.70):];lamps.append([*(low[np.argmin(low[:,1])]+A3(0,-.55*lampsize*size*min(1,tk+.1),0)),lampsize*size*min(1,tk+.12)*sm(u*hold*1.0),1.+.5*hot]);lights.append([*lamps[-1][:3],*(np.array([1.,.55,.30])*.5*hot*bright)])
    if head and peek>.001:
        P,N,ao,I=finer('octo')
        if 'octom' not in _C:b1,b2,k=cells3(P,4.3,11);on=(k>.35)*ss(.45,.85,np.linalg.norm((P-A3(0,.35,.75))*A3(.8,1,1),axis=1));m1,m2,m3=cells3(P,9.,3);_C['octom']=((1-ss(.20,.24,b1))*on,np.exp(-((b1-.28)/.030)**2)*on,(.70+.6*m3*(1-ss(.1,.5,m1)))*(.8+.4*vn2(P[:,0]*3+7,P[:,2]*3+P[:,1]*2,3)))
        sp,rg,mot=_C['octom'];hs=headsize*size;br=.5+.5*math.sin(T*.9);X=P.copy();w=ss(-.2,-1.,X[:,2])*ss(.1,.7,X[:,1]);X=X*(1+.030*br*w)[:,None];f=unit(np.asarray(look,float));f2=unit(A3(f[0],0,f[2]));Rm=frame(f2);pos=at+np.asarray(headat,float)*size+A3(0,(-1.30+1.09*peek)*hs+.10*math.sin(T*.7)*size,0);belly=ss(.25,-.15,N[:,1])[:,None];hot=max(swell(T,q,.18,.6) for q in notes)
        rgb=mix(np.array([.36,.085,.105]),np.array([.62,.36,.28]),belly);rgb=mix(rgb,np.array([.58,.24,.17])*np.ones_like(rgb),np.exp(-(np.linalg.norm(P-A3(0,.35,.5),axis=1)/.55)**2)[:,None]*.6);rgb=mix(rgb,rgb*np.array([.45,.22,.50]),sp[:,None]);rgb=rgb*(1.25*mot)[:,None];rgb=mix(rgb,np.array([.72,.46,.36]),(rg*.8)[:,None]);Lh=[(vt(X,N,rgb,0,ao,P[:,0]*hs,(P[:,1]-P[:,2])*hs,rg*(.06+.25*hot)*bright*(1-belly[:,0])),I)];bl=math.exp(-(frac(T/5.3)*5.3-2.6)**2/.045)
        for s_ in(-1,1):
            ec=A3(s_*.560,.485,.455);d=unit(A3(s_*.32,.04,1)+A3(*(Rm.T@f))*A3(.5,1,0));Lh.append(eyeball(ec,.212,d,(.36,.105,.012),(.15,.030,.006),2,pupil=.48,wide=1.5,glow=.0,n=90,m=240));Lh.append(lid(ec,.214,d,mix(.50,.97,bl),np.array([.36,.09,.10]),0));Lh.append(rim(ec,.219,d,.90,.028,np.array([.15,.028,.045]),0))
        V,I=weld(Lh);V=put(V,Rm,pos,hs);bod.append(B.body(V,dry(I,V),mats,ss=2,bl=9.,key=SOFT))
    return dict(bodies=bod,lamps=lamps,lights=lights,parts=pr_)
# ═══════════════════════════════════════════════════════════ 3  RINGLET
class Way:
    """a road for a long body: half circles over the water, shallow dips between them, and at the end a neck that comes up and bends down to look.   arches: (x, z, radius, heading in degrees) one after the other, head last; each arch stands across its own heading"""
    def __init__(s,arches,neck,dip=2.2):
        P=[]
        for x,z,R,hd in arches:a=np.linspace(math.pi,0,60);d=A3(math.cos(math.radians(hd)),0,-math.sin(math.radians(hd)));P.append(A3(x,0,z)+d*(np.cos(a)*R)[:,None]+A3(0,1,0)*(np.sin(a)*R)[:,None])
        Q=[]
        def dips(p,q):
            u=np.linspace(0,1,40)[1:-1,None];return p+(q-p)*sm(u)*.6+(q-p)*u*.4-A3(0,1,0)*dip*np.sin(u*math.pi)**.8
        first=P[0][0]-(P[0][1]-P[0][0])*0+A3(0,-6,0);Q.append(np.linspace(first,P[0][0],20)[:-1])
        for i,p in enumerate(P):
            Q.append(p)
            if i+1<len(P):Q.append(dips(p[-1],P[i+1][0]))
        nk=np.asarray(neck,float);Q.append(dips(P[-1][-1],nk[0]))
        from scipy.interpolate import CubicSpline;k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(nk,axis=0),axis=1)**.5)];Q.append(CubicSpline(k,nk)(np.linspace(0,k[-1],120)));Q=np.concatenate(Q);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];keep=np.r_[True,np.diff(l)>1e-6];Q,l=Q[keep],l[keep]
        s.L=l[-1];g=np.arange(0,s.L,.05);X=np.stack([np.interp(g,l,Q[:,j]) for j in range(3)],1)
        from scipy.ndimage import gaussian_filter1d;s.X=gaussian_filter1d(X,14,axis=0,mode='nearest');s.g=g
    def __call__(s,q):return np.stack([np.interp(q,s.g,s.X[:,j]) for j in range(3)],1)
ARCH=[(-34,-52,8.,-18),(-15,-44,7.4,-14),(3,-35.5,6.6,-16),(17,-25,5.2,-34)];NECK=[(24.6,-1.2,-20),(24.8,2.0,-18.8),(23.9,6.0,-17.4),(21.0,9.0,-16.0),(17.4,9.2,-14.8),(14.9,7.6,-13.9)]
def weave(a,b,q):
    """the cloth on his back: a (n,m) along in patches, b across -1..1, q number of the patch.   gives how much ivory, how much saffron, how much light"""
    x=frac(a)*8;y=(b*.5+.5)*8;tri=np.abs(frac(x/2)-.5)*2;k=(h1(q,3.)*6).astype(int);iv=np.zeros(a.shape);sf=iv.copy();li=iv.copy();e=lambda v,w=.12:ss(.5-w,.5+w,v)
    zig=e(.5+.5*np.sin((y+tri*2.2)*math.pi*.75),.18);dia=np.abs(frac(x/4)-.5)*4+np.abs(frac(y/4)-.5)*4;chk=((np.floor(x)+np.floor(y))%2);st=e(.5+.5*np.sin(x*math.pi),.2);step=e(.5+.5*np.sin((np.floor(y)+np.floor(tri*4)*.5)*math.pi*.5),.1)
    P=[(zig,0*zig,0*zig),(e(1.25-dia*.75),e(dia-1.05,.1)*e(1.85-dia,.1),1*(dia<.33)),(chk,0*chk,0*chk),(st*(np.abs(y-4)>1.1),1.*(np.abs(y-4)<=.8),0*st),(step,0*step,0*step),(e(np.abs(dia-1.)*2.),e(.75-dia,.1),1*(dia<.25))]
    for i,(u,v,w) in enumerate(P):m=k==i;iv=np.where(m,u,iv);sf=np.where(m,v,sf);li=np.where(m,w,li)
    ed=np.minimum(frac(a),1-frac(a));brd=ed<.06;iv=np.where(brd,0,iv);sf=np.where((ed>.018)&(ed<.05),1.,np.where(brd,0,sf));return iv,sf,li
def ringlet(T,way=None,head=None,ticks=None,body=130.,look=None,bright=1.,size=1.,fin=1.):
    """a body so long that nobody sees both ends.   way: Way(...), head: metres along it, give it a slow function of T (left out: he arrives in the first seconds and stops at the end of the way), ticks: a light runs along his side on each.  look: a point his face turns to"""
    if way is None:way=_C.setdefault('way',Way(ARCH,NECK))
    hd=(way.L-1.6-6.*math.exp(-max(T,0)/2.2)) if head is None else head;dq=.075;q=np.arange(0,min(body,hd-1.),dq);n,m=len(q),72;C=way(hd-q);t=-unit(np.gradient(C,axis=0));R0=1.0*size
    r=R0*(.62+.38*ss(0,9,q))*(1-.85*ss(body*.72,body,q))*(1+.018*np.sin(q*.9+T*2.2));up=A3(0,1,0)
    # the back keeps to the outside of every bend
    bend=np.gradient(t,axis=0);side=np.cross(t,up);from scipy.ndimage import gaussian_filter1d as gf
    hz=unit(np.stack([t[:,0],0*q,t[:,2]],1)+1e-6);bn=unit(np.cross(hz,up));bn=unit(gf(bn,40,axis=0,mode='nearest'));bn=unit(bn-(bn*t).sum(1,keepdims=True)*t);nn=np.cross(bn,t);nn=unit(nn)
    p=np.linspace(0,TAU,m+1)[:-1];cp,sp=np.cos(p),np.sin(p);rad=1+.05*np.maximum(sp,0)**6-.05*np.maximum(-sp,0)**2;X=C[:,None]+(r[:,None]*rad)[...,None]*(bn[:,None]*cp[None,:,None]*.94+nn[:,None]*sp[None,:,None]);seen=C[:,1]>-1.6*R0
    a=(q/ (4.2*size))[:,None]*np.ones((1,m));no=np.floor(a);b=(np.arctan2(sp,np.abs(cp)+1e-9)/(math.pi/2))[None]*np.ones((n,1));w2=np.arctan2(cp,sp+0)[None]/ (math.pi*.62)*np.ones((n,1));top=ss(-.42,-.30,b);iv,sf,li=weave(a,np.clip(w2,-1,1),no)
    N=nor(X,False,True,C[:,None]);sc=.5;sx=(q/(sc*size))[:,None]+.5*(np.arange(m)//3%2)[None];ring_=(frac(q/(.62*size))[:,None]*np.ones((1,m)));bel=ss(-.40,-.55,b);seam=np.minimum(ring_,1-ring_);N=unit(N-t[:,None]*(bel*.55*np.where(ring_<.5,-1,1)*np.exp(-(seam/.13)**2))[...,None])
    ground=np.array([.010,.050,.075]);ivory=np.array([.68,.60,.46]);saf=np.array([.68,.30,.03]);coral=np.array([.62,.085,.05]);sfc=np.where((h1(no,9.)>.5)[...,None],saf,coral);rgb=ground+0*iv[...,None];rgb=mix(rgb,ivory,(iv*top)[...,None]);rgb=mix(rgb,sfc,(sf*top)[...,None]);under=np.array([.50,.45,.34]);rgb=mix(rgb,under,bel[...,None]);line=np.exp(-((b+.36)/.035)**2)
    tw=np.zeros(n) if ticks is None else sum(np.exp(-((q-22.*(T-t0))/2.6)**2)*(T>t0-.2)*math.exp(-max(T-t0,0)/1.8) for t0 in ticks);dot=np.exp(-((frac(q/(.70*size))-.5)/.17)**2)[:,None]*np.exp(-((b+.36)/.055)**2);e=(dot*(.30+1.9*tw[:,None])+.25*line*(.10+tw[:,None])+li*top*(.25+1.4*tw[:,None]))*bright
    rgb=rgb*(1-.8*np.clip(line+dot,0,1))[...,None]
    mats=[B.mat(.40,1.,.30,.25,.1,.75,grain='hide',per=16,deep=.0022,light=(.42,1.,.82),rim=.05),B.mat(.5,.8,.3,.5,1.,.6,light=(.42,1.,.82),rim=.8),B.mat(.06,1.,0,.2,0,1.,light=(.9,.8,.5)),B.mat(.42,1.,.25,.4,.2,.75,light=(.42,1.,.82),rim=.05)]
    ok=seen[:-1]&seen[1:];I=net(n,m,False,True).reshape(n-1,m,2,3)[ok].reshape(-1,3);Vb=vt(X,N,rgb,0,1.,(p[None]*r[:,None]),q[:,None],e);bod=[B.body(Vb,dry(I,Vb),mats,ss=2,bl=9.,key=MOON)]
    # the long fin on his back: a ribbon that ripples from the head to the tail
    fh=fin*size*(.95*ss(1.5,8,q)*(1-ss(body*.6,body*.95,q))+.12)*(1+.16*np.sin(q*2.1)+.12*np.sin(q*5.3))*mix(.10,1.,ss(.1,2.6,C[:,1]));v=np.linspace(0,1,14);wv=(.30*np.sin(q*.75-T*2.4)+.12*np.sin(q*1.9-T*3.9))[:,None]*v[None]**1.5;F=C[:,None]+nn[:,None]*(r[:,None]*.98+fh[:,None]*v[None]*np.cos(wv*.8))[...,None]+bn[:,None]*(fh[:,None]*np.sin(wv))[...,None]*1.2-t[:,None]*(fh[:,None]*.55*v[None]**1.6)[...,None];NF=nor(F);ray=np.exp(-((frac(q/(.34*size))-.5)/.13)**2)[:,None];col=mix(np.array([.030,.30,.30]),np.array([.55,.20,.10]),(v[None]**1.6)[...,None])*(1.-.45*ray[...,None]);If=net(n,14).reshape(n-1,13,2,3)[ok].reshape(-1,3)
    Vf=vt(F,NF,col*np.ones((n,14,1)),1,1.,0,0,(np.exp(-((v-.97)/.05)**2)[None]*(.35+1.2*tw[:,None])+.10*ray*v[None])*bright);bod.append(B.body(Vf,dry(If,Vf),mats,ss=2,bl=9.,fade=.62,key=MOON))
    # his face
    P,N,ao,I=finer('ring');c0=way(np.array([hd]))[0];f0=-t[0]*-1.;f0=unit(way(np.array([hd]))[0]-way(np.array([hd-1.5]))[0]);f=f0
    if look is not None:f=unit(mix(f0,unit(np.asarray(look,float)-c0),.55))
    f=unit(turn(f,(0,1,0),.05*math.sin(T*.7)));Rm=frame(f);hs=1.42*size
    if 'ringm' not in _C:b1,b2,k=cells3(P,6.,4);_C['ringm']=(np.exp(-((b1-.26)/.05)**2)*(k>.4),(1-ss(.05,.17,b1))*(k>.4))
    rg,dt=_C['ringm'];up_=ss(-.25,.2,N[:,1]);crown=ss(.10,-.5,P[:,2]);rgb=mix(np.array([.50,.45,.34]),np.array([.012,.075,.095]),up_[:,None]);nose=ss(.62,1.0,P[:,2])*up_;rgb=mix(rgb,np.array([.30,.11,.06]),(nose*.6)[:,None]);rgb=mix(rgb,np.array([.62,.30,.05]),(rg*up_*(P[:,2]<.35))[:,None]);w=ss(-.55,-1.05,P[:,2])[:,None]
    Xh=P*hs;Lh=[(vt(Xh,N,rgb,3,ao,P[:,0]*hs,P[:,2]*hs,dt*up_*.55*bright),I)];bl=math.exp(-(frac(T/4.9)*4.9-.6)**2/.035)
    for s_ in(-1,1):
        ec=A3(s_*.365,.205,.315);d=unit(A3(s_*.62,.06,1.));Lh.append(eyeball(ec*hs,.169*hs,d,(.66,.30,.05),(.14,.05,.015),2,pupil=.62,glow=.05,n=90,m=240));Lh.append(lid(ec*hs,.171*hs,d,mix(.46,.97,bl),np.array([.014,.085,.105]),3));Lh.append(rim(ec*hs,.169*hs,d,1.03,.024*hs,np.array([.006,.03,.04]),3))
        # little fins for ears, and two feelers
        u=np.linspace(0,1,60)[:,None];v2=np.linspace(-1,1,56)[None];fl=.12*math.sin(T*2.1+s_);ang=v2*.75+.25;l=(.62+.10*np.cos(v2*9*math.pi*.5))*u;dirv=np.stack([s_*np.cos(ang)*.80*np.ones_like(u),np.sin(ang)*np.ones_like(u),-(.55+.25*v2)*np.ones_like(u)],-1);E=A3(s_*.47,.10,-.12)+dirv*l[...,None]+np.stack([0*l,.10*u*np.sin(v2*14)*u,s_*0*l+ (fl*u*u)],-1);Lh.append((vt(E*hs,nor(E),mix(np.array([.02,.20,.22]),np.array([.60,.22,.08]),np.ones_like(v2)[...,None]*u[...,None]**1.5)*(1-.4*np.exp(-((frac(v2*5)-.5)/.14)**2))[...,None],1,1.,0,0,np.exp(-((u-.97)/.04)**2)*.5*bright*np.ones_like(v2)),net(60,56)))
        w_=np.linspace(0,1,60);wb=np.stack([s_*(.22+.42*w_+.10*np.sin(w_*4-T*1.6)),-.14-.55*w_**1.3+.05*np.sin(w_*5-T*2),.80+.30*w_-.55*w_**2],1);tb=unit(np.gradient(wb,axis=0));bb=unit(np.cross(tb,A3(0,0,1)));nb=np.cross(tb,bb);pp=np.linspace(0,TAU,11)[:-1];rr=.020*(1-w_*.8)+.030*np.exp(-((w_-1)/.05)**2);Y=wb[:,None]+rr[:,None,None]*(bb[:,None]*np.cos(pp)[None,:,None]+nb[:,None]*np.sin(pp)[None,:,None]);Lh.append((vt(Y*hs,nor(Y,False,True,wb[:,None]),np.array([.40,.20,.06]),3,1.,0,0,(np.exp(-((w_-1)/.05)**2)*1.2*bright)[:,None]),net(60,10,False,True)))
    V,I=weld(Lh);back=-A3(0,0,-.95)*hs;bod.append(B.body(put(V,Rm,c0+f0*.80*hs),I,mats,ss=2,bl=9.,key=MOON))
    cr=np.nonzero((C[:-1,1]>0)!=(C[1:,1]>0))[0];pr_=[x for j,i in enumerate(cr) for x in ripples(T+j*.7,C[i,0],C[i,2],r[i]*.9,(.035,.080,.080))]
    return dict(bodies=bod,head=c0+f0*.8*hs,way=way,lights=[],parts=pr_)
