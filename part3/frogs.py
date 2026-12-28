"""THE SEVEN ON THEIR FEET.   models/guests gives a frog that sits; here it gets bones, so that it can creep, turn, hop and land with weight.   metres, x right, y up, z towards the viewer, T the second of the song.  yaw 0 looks at the viewer, pi/2 to the right
     import frogs as F
     f=F.Frog('blue',(x,z,yaw),size=.24)                      who, where it sits, how large.  then what it does, in order:
     f.creep(33.0,34.8,(x,z,yaw),n=3)                         from here to there on its four feet, n rounds of steps: front left, hind right, front right, hind left.  the body leans away from the foot that is lifted.  turning on the spot is the same with only another yaw
     f.hop(47.32,(x,z,yaw),y=.5,air=.46)                      a hop that LANDS at 47.32, .46 s in the air: it gathers itself before, pushes, flies as a thrown thing flies, comes down on its hands and gives in.  y: how high the ground is there
     f.body(lambda T:dict(dy=,dz=,dx=,pitch=,roll=,twist=))   body language on top, in frog lengths and radians: down is dy<0, back is dz<0, pitch>0 the nose goes up
     f.hand('R',lambda T:(place,normal,amount))               a front foot goes to a place in the world and lies on it
     f.ride(t0,lambda T:(x,y,z))                              from t0 on it sits on something that moves: how far that has moved
     g=f(T,notes=[..],gaze=place,cam=eye,lamp=place,inner=(rgb,k),...)      the same as G.frog(...) gives, for G.into(q,g).    inner: light inside it, colour and how much.    everything else goes to G.frog
     f.falls                                                  (second, x, z, how hard) of every foot and every landing, for contact(steps=...) and rings
     F.walk_check(f,a,b)                                      measured: how far planted feet slide, the largest step of any corner"""
import sys,math,numpy as np
import tones as t
from scipy import sparse
G=t.model('guests')
F32=np.float32;V3=lambda *v:np.array(v,float);TAU=2*math.pi
def soft5(a,b,x):u=min(max((x-a)/(b-a),0.),1.);return u*u*u*(u*(u*6-15)+10)
def ss(a,b,x):u=min(max((x-a)/(b-a),0.),1.);return u*u*(3-2*u)
def ss_(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def pulse(T,at,up,down):
    """0..1: grows for `up` seconds, is there at `at`, lets go in `down`: no corner"""
    u=T-at;return soft5(-up,0,u) if u<0 else math.exp(-u/down)*(1+u/down)
_BL=dict(red=(.385,22,1.18),orange=(.350,24,1.02),green=(.375,30,.92),teal=(.395,33,.84),violet=(.390,29,.95),rose=(.330,14,.92),blue=(.300,24,.90))      # length and lean of the body, how thick the limbs are (sculpt_frogs.py)
KIND={'red':0,'orange':1,'green':2,'teal':3,'blue':4,'violet':6,'rose':7};SIZE=t.SIZE
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
mix=lambda a,b,k:np.asarray(a,float)*(1-k)+np.asarray(b,float)*k
rx=lambda a:np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);ry=lambda a:np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]);rz=lambda a:np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
def _cap(X,a,b,r0,r1):
    d=b-a;u=np.clip((X-a)@d/(d@d),0,1);return np.linalg.norm(X-a-u[:,None]*d,axis=1)-(r0+(r1-r0)*u),u
def _egg(X,c,r,A=None):
    q=X-c;q=q if A is None else q@A;k0=np.linalg.norm(q/r,axis=1);k1=np.linalg.norm(q/(np.asarray(r)**2),axis=1)+1e-9;return k0*(k0-1)/k1
def eyes_in(V):
    """the ball of an eye goes on behind the lids, and where the head is turned far it looks through the skin there as black specks: behind the front it wears the colour of the lid.   V: the corners of one whole frog, rows as in bodies.py, in any place and size"""
    e,l,th=80*200,2*34*70,192*112;a=len(V)-th-2*(e+l)
    for j in(a,a+e+l):
        X,N=V[j:j+e,:3].astype(float),V[j:j+e,3:6].astype(float);r=np.linalg.norm(X[0]-X[-1])/max(np.linalg.norm(N[0]-N[-1]),1e-9);c=(X-N*r).mean(0);L=V[j+e:j+e+l,:3].astype(float);u=N@unit(L[35]+L[34*70+35]-2*c);V[j:j+e,:3]=c+(X-c)*(1-.05*ss_(.30,.10,u))[:,None];k=ss_(.36,.28,u)[:,None];V[j:j+e,6:9]=V[j:j+e,6:9]*(1-k)+V[j+e:j+e+l,6:9].mean(0)*k;V[j:j+e,13]*=1-k[:,0];V[j:j+e,9][u<.32]=0
    return V
_R={}
_clay=G.frog.__globals__['clay']
def rig(name,fine):
    """the skeleton of one of the seven, and how much each corner of the skin belongs to each bone.   bones: 0 body, then for each side (left -1, right 1): thigh shank foot upper-arm forearm hand"""
    k=(name,bool(fine))
    if k in _R:return _R[k]
    P,_,I,*_r=_clay(name,fine);par=_r[4];bw,bh,hw,hy,er,ex,ey,ez=par[:8];bl,ba,li=_BL[name];X=P.astype(float);D=[];J={}
    body=np.minimum(_egg(X,V3(0,.075+bh,-.13),(bw,bh,bl),rx(math.radians(ba))),_egg(X,V3(0,hy,.17),(hw,.17,.24)));body=np.minimum(body,_egg(X,V3(0,hy-.10,.19),(hw*.8,.12,.17)));D.append(body);A=[np.ones(len(X))]
    for s in(-1,1):
        m=V3(s,1,1);hip,knee,heel,ank=V3(.62*bw,.055+bh,-.36)*m,V3(bw+.115,.205,-.045)*m,V3(bw+.055,.060,-.350)*m,V3(bw+.125,.024,-.110)*m;sho,elb,wri=V3(bw*.72,.300,.075)*m,V3(bw+.052,.175,.130)*m,V3(bw*.90,.040,.262)*m
        d,u=_cap(X,hip,knee,.112*li,.050*li);D.append(d);A.append(.02+.98*np.clip((u-.02)/.40,0,1)**1.3)
        d,u=_cap(X,knee,heel,.050*li,.040*li);D.append(d);A.append(np.ones(len(X)))
        d,u=_cap(X,heel,ank,.036*li,.024*li);toe=np.min([_cap(X,ank,ank+V3(s*math.sin(math.radians(a)),0,math.cos(math.radians(a)))*l,.02*li,.016)[0] for a,l in((-16,.13),(10,.19),(36,.17),(64,.11))],0);D.append(np.minimum(d,toe-.004));A.append(np.ones(len(X)))
        d,u=_cap(X,sho,elb,.066*li,.043*li);D.append(d);A.append(.02+.98*np.clip((u-.02)/.45,0,1)**1.3)
        d,u=_cap(X,elb,wri,.043*li,.028*li);D.append(d);A.append(np.ones(len(X)))
        fin=np.min([_cap(X,wri-[0,.012,0],wri-[0,.020,0]+V3(s*math.sin(math.radians(a)),0,math.cos(math.radians(a)))*l,.022*li,.016)[0] for a,l in((-38,.09),(6,.125),(50,.10))],0);D.append(fin-.002);A.append(np.ones(len(X)))
        J[s]=dict(hip=hip,knee=knee,heel=heel,f0=V3(ank[0],0,ank[2]+.10),sho=sho,elb=elb,wri=wri,h0=V3(wri[0],0,wri[2]+.045),l1=np.linalg.norm(knee-hip),l2=np.linalg.norm(heel-knee),a1=np.linalg.norm(elb-sho),a2=np.linalg.norm(wri-elb))
    D=np.array(D);A=np.array(A);side=np.array([0]+[-1]*6+[1]*6);D[(side[:,None]*X[None,:,0]<-.01)&(side[:,None]!=0)]=9.                                   # nothing of the left leg belongs to the right one
    W=np.exp(-(D-D.min(0))/.013)*A;W/=W.sum(0);T_=np.asarray(I).reshape(-1,3).astype(int);n=len(X);i=np.r_[T_[:,0],T_[:,1],T_[:,2]];j=np.r_[T_[:,1],T_[:,2],T_[:,0]];M=sparse.coo_matrix((np.ones(len(i)*2),(np.r_[i,j],np.r_[j,i])),(n,n)).tocsr();M.data[:]=1;M=sparse.diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M;W=W.T
    for _ in range(26 if fine else 13):W=.35*W+.65*(M@W)
    top=np.argsort(-W,axis=1)[:,:5];w=np.take_along_axis(W,top,1);w/=w.sum(1,keepdims=True);_R[k]=dict(J=J,ix=top,w=w.astype(F32),n=n,par=par,belly=np.exp(-np.maximum(X[:,1]-.16,0)/.10)*np.clip(1-np.abs(X[:,0])/(bw*1.1),0,1),X=X);return _R[k]
def _frame(a,n):a=unit(a);n=unit(n-a*(n@a));return np.stack([a,n,np.cross(a,n)],1)
def _bend(H,E,l1,l2,K):
    """the joint between two bones: where the knee is.  K: where it would be if it were simply carried along, halfway with the hip and halfway
    with the heel.  from there it settles until both bones have their length.  so it never whips round, however near the heel passes the hip"""
    for i in range(6):K=.5*(H+unit(K-H)*l1+E+unit(K-E)*l2)
    return K
def _turn(a,b):
    """the smallest rotation that takes direction a to direction b: nothing rolls over"""
    a,b=unit(a),unit(b);v=np.cross(a,b);c=float(a@b);k=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+k+k@k/max(1+c,.02)
class Frog:
    def __init__(s,name,at,size=None,fine=None,seed=None):
        """at=(x,z,yaw) or (x,z,yaw,y)"""
        s.name,s.size,s.kind=name,size or SIZE[name],KIND[name];s.at0=np.array([*at,*([0.] if len(at)<4 else [])],float);s.E=[];s.falls=[];s.B=[];s.H={};s.R=[];s.fine=fine;s.seed=KIND[name]*.37 if seed is None else seed;s.off={}
        J=rig(name,s._fine())['J'];s.home={('h',k):J[k]['f0'] for k in(-1,1)}|{('f',k):J[k]['h0'] for k in(-1,1)}
    def _fine(s):return (s.size>.55 if s.fine is None else s.fine)
    def last(s):return s.E[-1]['to'] if s.E else s.at0
    # ---------------- what it does
    def creep(s,t0,t1,to,n=2,sw=None,high=.075,on=None):
        """on: the seconds at which the feet come down, instead of n even rounds"""
        a=s.last();b=np.array([*to,*([a[3]] if len(to)<4 else [])],float);m=4*n if on is None else len(on);sw=sw or min(.34,1.9*(t1-t0)/m);sw=min(sw,.42);L=[]
        for i in range(m):
            leg=(('f',-1),('h',1),('f',1),('h',-1))[i%4];land=t0+sw+(t1-t0-sw)*i/max(m-1,1) if on is None else on[i];c=i//4;fr=1. if i>=m-4 else min(1.,(c+.92)/(m/4));L.append((land-sw,land,leg,fr))
        s.E.append(dict(k='creep',t0=t0,t1=t1,a=a,to=b,L=L,high=high))
        for x,land,leg,fr in L:p=s._world(s._mid(a,b,fr),s.home[leg]);s.falls.append((land,p[0],p[2],.28 if leg[0]=='f' else .34))
        return s
    def hop(s,land,to,y=None,air=.36,pre=.30,hard=1.,seat=0.,give=1.,ground=None):
        """seat: how round the ground is there, metres (a head .35);  or ground(x,z): how high it is at every place"""
        a=s.last();b=np.array([to[0],to[1],to[2],a[3] if y is None else y],float);s.E.append(dict(k='hop',t0=land-air-pre,t1=land,off=land-air,a=a,to=b,air=air,pre=pre,give=give,seat=seat,ground=ground,hm={l:s._world(b,p) for l,p in s.home.items()}));e=s.E[-1]
        if ground:
            for l,p in e['hm'].items():p[1]=ground(p[0],p[2])
        s.falls.append((land,b[0],b[1],1.1*hard));s.falls.append((land-air,a[0],a[1],.45*hard));return s
    def body(s,f):s.B.append(f);return s
    def hand(s,side,f):s.H[-1 if side=='L' else 1]=f;return s
    def ride(s,t0,f):s.R.append((t0,f));return s
    # ---------------- where it is
    @staticmethod
    def _mid(a,b,f):d=(b[2]-a[2]+math.pi)%TAU-math.pi;return np.array([a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,a[2]+d*f,a[3]+(b[3]-a[3])*f])
    def _world(s,b,p):return V3(b[0],b[3],b[1])+ry(b[2])@np.asarray(p,float)*s.size
    @staticmethod
    def _run(e,T):
        """how far a creep has come: sets off softly, goes evenly, comes to rest softly, and is a little quicker on each push"""
        u=min(max((T-e['t0'])/(e['t1']-e['t0']),0.),1.);r=.22;f=lambda u:(u*u/(2*r) if u<r else u-r/2 if u<1-r else 1-r-(1-u)**2/(2*r))/(1-r);m=len(e['L'])/2;return f(u)+.018*math.sin(u*m*TAU)*math.sin(u*math.pi)/max(m,1)*2
    def state(s,T):
        """(base x z yaw y, body dict, feet {leg:(place in the world, yaw, how far the heel is up, how much it is in the air)}, seat)"""
        cur=s.at0;feet={l:(s._world(cur,p),cur[2],0.,0.) for l,p in s.home.items()};o=dict(dx=0.,dy=0.,dz=0.,pitch=0.,roll=0.,twist=0.,sq=0.);seat=0.;g=9.8/s.size
        for e in s.E:
            if T<e['t0']:break
            a,b=e['a'],e['to']
            if e['k']=='creep':
                cur=s._mid(a,b,s._run(e,T))
                for x,y,leg,fr in e['L']:
                    if T<=x:continue
                    u=min((T-x)/(y-x),1.);tgt=s._mid(a,b,fr);p1=s._world(tgt,s.home[leg]);p0,y0,_,_=feet[leg];w=soft5(.04,.96,u);dw=(tgt[2]-y0+math.pi)%TAU-math.pi;h=math.sin(math.pi*min(u*1.02,1.))**1.2 if u<1 else 0.;feet[leg]=(p0+(p1-p0)*w+V3(0,e['high']*s.size*h,0),y0+dw*w,(.34 if leg[0]=='h' else .26)*math.sin(TAU*min(u,1.))**3*(u<1),h)
                    k=math.sin(math.pi*min((T-x+.08)/(y-x+.16),1.))**2 if T<y+.08 else 0.;o['dx']-=leg[1]*.030*k;o['roll']+=leg[1]*.045*k;o['pitch']+=(.035 if leg[0]=='f' else -.030)*k;o['dy']-=.010*k
                k=ss(e['t0'],e['t0']+.2,T)*ss(e['t1']+.25,e['t1']-.05,T);o['dy']-=.028*k;o['pitch']-=.04*k
                if T>e['t1']:u=T-e['t1'];o['dy']-=.030*pulse(T,e['t1']+.10,.16,.12)                               # it settles down
            else:
                off,land,air=e['off'],e['t1'],e['air'];q=min(1.,air/.30);pu=.06+.05*q;ta=off-pu;d=math.hypot(b[0]-a[0],b[1]-a[1])/s.size;tn=(b[2]-a[2]+math.pi)%TAU-math.pi
                gather=soft5(e['t0'],ta-.02,T)*(1 if T<ta else ss(off,ta,T));o['dy']-=(.040+.060*q)*gather;o['dz']-=.045*q*gather;o['pitch']-=.07*q*gather;o['sq']-=.05*q*gather
                if T>ta:
                    Fw=ry(-a[2])@V3(b[0]-a[0],b[3]-a[3],b[1]-a[1])/s.size                                              # the way, seen from where it sat
                    if 'o0' not in e:e['o0']=s.state(ta-1e-5)[1]                                           # wherever it was in its crouch, there the push begins
                    o0=e['o0'];L0=V3(o0['dx'],o0['dy'],o0['dz']);L1=V3(0,.10+.17*q,.05+.10*q*min(d/1.2,1.5)*(1 if Fw[2]>-.1 else -1)) if d>.05 else V3(0,.08+.15*q,.02);L2=Fw+V3(0,.030+.02*q,.0)
                    v=(L2-L1)/air+V3(0,.5*g*air,0)                                                              # thrown so that it is there on the second
                    if T<off:u=(T-ta)/pu;p=L0*(1+2*u)*(1-u)**2+L1*u*u*(3-2*u)+v*pu*(u**3-u*u)
                    elif T<land:u=T-off;p=L1+v*u-V3(0,.5*g*u*u,0)
                    else:
                        u=T-land;vy=(v-V3(0,g*air,0));w0=17.;dec=math.exp(-u*w0*.62);A=(L2-Fw);p=Fw+A*dec*(1+.62*w0*u)*V3(1,1,1);p=p+V3(0,max(vy[1],-9.*q-3)*e['give']*.55*u*math.exp(-u*w0*.80),0)+V3(0,0,.30*q*min(d,1.)*u*math.exp(-u*w0*.62))
                    tr=soft5(ta,land,T);R_=ry(-tn*tr);cu=s._mid(a,b,tr);cu[3]=a[3]+(b[3]-a[3])*tr;W=V3(a[0],a[3],a[1])+ry(a[2])@p*s.size;cur=np.array([W[0],W[2],a[2]+tn*tr,cu[3]]) if T<land else np.array([b[0],b[1],b[2],b[3]]);loc=ry(-cur[2])@(W-V3(cur[0],cur[3],cur[1]))/s.size
                    for i,n in enumerate(('dx','dy','dz')):o[n]=(loc[i] if n!='dy' else (W[1]-cur[3])/s.size)
                    up=.62*q*soft5(ta,off,T)*(1-soft5(off+.10*air,land-.10*air,T));dn=.30*q*soft5(off+.35*air,land,T)*(math.exp(-max(T-land,0)/.09)*(1+max(T-land,0)/.09));kp=1-soft5(ta,off,T);o['pitch']=o0['pitch']*kp+up-dn+(.05*q*math.sin(max(T-land,0)*19.)*math.exp(-max(T-land,0)/.12) if T>land else 0.);o['roll']=o0['roll']*kp
                    o['sq']=o0['sq']*kp+.09*q*soft5(ta,off,T)*(1-soft5(off+.2*air,land,T))-.11*q*e['give']*pulse(T,land+.055,.07,.075) if T<land+1.5 else 0.;o['dy']-=.075*q*e['give']*pulse(T,land+.075,.08,.085)
                    seat=e['seat']*0+(e['seat'] if T>=off else 0)
                    # the feet: planted, pushed off, trailing, drawn in, reaching
                    C_=s._torso(cur,o)
                    for leg in feet:
                        sd=leg[1];hm=e['hm'][leg]
                        if e['seat']:r2=float(((s.home[leg][[0,2]])**2).sum())*s.size**2;hm=hm-V3(0,r2/(2*e['seat']),0)
                        p0,y0,_,_=feet[leg];rest=s.home[leg]
                        if leg[0]=='h':
                            lg=V3(rest[0]*.95,-.22*q-.02,-.42-.42*q);tuck=rest+V3(0,.06,-.05);x=soft5(off,off+.20*air,T);y=soft5(off+.32*air,land-.12*air,T);air_=lg*(1-y)+tuck*y;aw=C_[0]@air_+C_[1];w=ss(land-.30*air,land+.03,T);p=p0*(1-x)+aw*x;p=p*(1-w)+hm*w;h=1.15*q*soft5(ta,off,T)*(1-x)+(2.3*q*(1-y)+.35*y)*x;h*=(1-w)
                        else:
                            tuck=rest+V3(0,.10,-.16);re=rest+V3(0,.03,.10);y=soft5(off+.30*air,land-.15*air,T);air_=tuck*(1-y)+re*y;aw=C_[0]@air_+C_[1];x=soft5(ta+.2*pu,off+.10*air,T);w=ss(land-.34*air,land,T);p=p0*(1-x)+aw*x;p=p*(1-w)+hm*w;h=(1.0*(1-y)-.25*y)*x*(1-w)
                        feet[leg]=(p,y0+((b[2]-y0+math.pi)%TAU-math.pi)*soft5(off,land,T),h,x*(1-w))
        for f in s.B:
            for n,v in f(T).items():o[n]=o.get(n,0.)+float(v)
        return cur,o,feet,seat
    def _torso(s,cur,o):
        """turn and place of the body in the world, for points in frog lengths"""
        c0=V3(0,.20,-.13);R=ry(cur[2])@ry(o['twist'])@rz(-o['roll'])@rx(-o['pitch'])@np.diag([1-.5*o['sq'],1+o['sq'],1-.5*o['sq']]);T0=V3(cur[0],cur[3],cur[1])+ry(cur[2])@(c0+V3(o['dx'],o['dy'],o['dz']))*s.size;return R*s.size,T0-R*s.size@c0
    def __call__(s,T,notes=(),gaze=None,cam=None,lamp=None,inner=None,under=None,water=True,key=None,amb=None,bl=None,**kw):
        cur,o,feet,seat=s.state(T);lift=V3(0,0,0)
        for t0,f in s.R:
            if T>=t0:lift=lift+np.asarray(f(T),float)
        S=s.size;A,b=s._torso(cur,o);b=b+lift;Ai=np.linalg.inv(A);loc=lambda p:None if p is None else tuple((Ai@(np.asarray(p,float)-b))*S);fine=s._fine();r=rig(s.name,fine);J=r['J']
        g=G.frog(T,(0,0,0),0.,S,s.kind,notes,gaze=loc(gaze),cam=loc(cam),lamp=loc(lamp),up=(0,1,0),seed=kw.pop('seed',s.seed),fine=fine,rings=[],**kw);B_=g['bodies'][0];Vx=eyes_in(B_['V'].copy());X=Vx[:,:3].astype(np.float64)/S;X[:,1]+=.004;n=r['n']
        Mr=[(A,b)]
        for sd in(-1,1):
            j=J[sd];to=lambda p:A@p+b
            p,yw,h,_=feet[('h',sd)];p=p+lift;Rf=ry(yw)@rx(h)*S;H=to(j['hip']);E=p+Rf@(j['heel']-j['f0']);far=np.linalg.norm(E-H)-(j['l1']+j['l2'])*S*.97
            if far>0:p=p+unit(H-E)*far;E=E+unit(H-E)*far
            K=_bend(H,E,j['l1']*S,j['l2']*S,to(j['knee'])+.5*(E-to(j['heel'])))
            R1=_turn(A@(j['knee']-j['hip']),K-H)@A;R2=_turn(A@(j['heel']-j['knee']),E-K)@A;Mr+=[(R1,H-R1@j['hip']),(R2,K-R2@j['knee']),(Rf,p-Rf@j['f0'])]
            p,yw,h,_=feet[('f',sd)];p=p+lift;Rf=ry(yw)@rx(h)*S;C=to(j['sho'])
            if sd in s.H:
                q=s.H[sd](T)
                if q is not None and q[2]>0:
                    pl,nn,a=np.asarray(q[0],float),unit(np.asarray(q[1],float)),float(q[2]);f0=ry(cur[2])@V3(0,0,1) if len(q)<4 else np.asarray(q[3],float);z=unit(f0-nn*(f0@nn));x=np.cross(nn,z);Rn=np.stack([x,nn,z],1)*S;m=.5-.5*math.cos(math.pi*a);p=p*(1-m)+pl*m;U,_,Vt=np.linalg.svd(Rf*(1-m)+Rn*m);Rf=U@np.diag([1,1,np.linalg.det(U@Vt)])@Vt*S
            E=p+Rf@(j['wri']-j['h0']);far=np.linalg.norm(E-C)-(j['a1']+j['a2'])*S*.975
            if far>0:p=p+unit(C-E)*far;E=E+unit(C-E)*far
            K=_bend(C,E,j['a1']*S,j['a2']*S,to(j['elb'])+.5*(E-to(j['wri'])))
            R1=_turn(A@(j['elb']-j['sho']),K-C)@A;R2=_turn(A@(j['wri']-j['elb']),E-K)@A;Mr+=[(R1,C-R1@j['sho']),(R2,K-R2@j['elb']),(Rf,p-Rf@j['h0'])]
        RR=np.array([m[0] for m in Mr]);TT=np.array([m[1] for m in Mr]);Y=X@A.T+b;N=Vx[:,3:6].astype(np.float64)
        Ni=np.linalg.inv(A).T;Nn=N@Ni.T;ix,w=r['ix'],r['w'].astype(np.float64);xs=X[:n];ns=N[:n];y=np.zeros((n,3));m_=np.zeros((n,3));RRi=np.array([np.linalg.inv(q).T for q in RR])*S
        for k in range(len(RR)):
            q=np.nonzero(ix==k);i=q[0];ww=w[q][:,None];y[i]+=ww*(xs[i]@RR[k].T+TT[k]);m_[i]+=ww*(ns[i]@RRi[k].T)
        Y[:n]=y;Nn[:n]=m_;Nn=unit(Nn)
        V=Vx.copy();V[:,:3]=Y;V[:,3:6]=Nn;M=np.asarray(B_['M'],F32).reshape(-1,16).copy()
        if inner is not None and inner[1]>0:                                                                # light inside: the skin is a paper lantern
            c=np.asarray(inner[0],float);k=float(inner[1]);X0=r['X'];e=.010+.080*r['belly']+.042*np.exp(-((X0[:,1]-.30)/.16)**2)*np.exp(-(X0[:,0]/.30)**2);M[[0,2,3],8:11]=c;V[:n,13]=V[:n,13]*(1+1.6*k)+e*k;V[:n,6:9]=V[:n,6:9]*(1-.62*min(k*1.3,1.))+(c*.15*min(k*1.3,1.)).astype(F32);li=np.abs(V[:,9]-3)<.1;V[li,6:9]=V[li,6:9]*(1-.62*min(k*1.3,1.))+(c*.15*min(k*1.3,1.)).astype(F32);V[li,13]+=(.010+.012)*k;nt=len(V)-r_throat(s.name)
        nt=len(V)-r_throat(s.name)                                                                          # the balloon wears the colour of the skin as long as it lies close to it: no pale leaf when it grows or shrinks
        if 'near' not in r:from scipy.spatial import cKDTree;q0=G.frog(0.,(0,0,0),0.,S,s.kind,(),fine=fine,rings=[])['bodies'][0]['V'][nt:,:3]/S;r['near']=(q0.astype(float),cKDTree(r['X']).query(q0.astype(float),k=4)[1])
        kk=min(float(inner[1])*1.3,1.) if inner is not None else 0.;u=(ss_(.02,.62,np.linspace(0,1,112))[None,:]*ss_(.030,.095,np.linalg.norm(Vx[nt:,:3]/S-r['near'][0],axis=1)).reshape(192,112)).reshape(-1,1);sk=V[r['near'][1]].mean(1);tc=V[nt:,6:9]*(1-.62*kk)+(np.asarray(inner[0],float)*.15*kk if kk else 0.);V[nt:,6:9]=sk[:,6:9]*(1-u)+tc*u;V[nt:,13:14]=sk[:,13:14]*(1-u)+np.maximum(V[nt:,13:14],.088*(kk/1.3 if kk<1 else float(inner[1])))*u
        b1=dict(B_,V=np.ascontiguousarray(V),M=np.ascontiguousarray(M),sink=.0035*(S/.36),**{n:v for n,v in(('key',key),('amb',amb),('bl',bl)) if v is not None});wl=G.frog.__globals__['water_line'];lo=float(V[:,1].min());on=cur[3]<.02 and water;b1['V'][:,1]-=.004*S if on else 0.
        ce=lambda p:(A@(np.asarray(p,float)/S)+b);o_=dict(g,bodies=wl(b1,1. if under is None else under) if on and lo<-.02 else [b1],throat=ce(g['throat']),nose=ce(g['nose']),top=ce(g['top']),eyes=ce(g['eyes']),feet={l:p[0]+lift for l,p in feet.items()},base=cur)
        sc=lambda R_:[[*(ce(q[:3])),*q[3:]] for q in R_];o_['lights']=sc(g['lights']) if ce(g['throat'])[1]>0 else []
        if len(g['parts']):o_['parts']=[[*ce(q[:3]),*(ce(q[:3])+1e-3),*q[6:]] for q in g['parts']]
        if inner is not None and inner[1]>0:c=np.asarray(inner[0],float)*float(inner[1]);o_['lights']=list(o_['lights'])+[[*o_['throat'],*(c*.010*(S/.24)**2)]]
        k=.5 if cur[3]<.02 and water else 0.;air=min(f[3] for f in feet.values());o_['rings']=[[*(f[0]+lift)[[0,2]],0.,.060*S,0,0,0,k*(1-f[3])] for f in feet.values()]+(G.feet_rings(T,cur[0],cur[1],.46*S,.5*(1-air),s.seed) if k and air<.5 else []);return o_
def r_throat(name):return 192*112                                                                            # the balloon is the last thing welded on
def rings(T,f,c=(.72,.60,.80),k=.30,**kw):
    """a ring on the water for every foot and every landing.   rows for t.waves / t.on_water"""
    o=[]
    for t0,x,z,h in f.falls:
        if t0<=T<t0+3.4:o+=t.ring(T,t0,x,z,c,k*h,speed=kw.get('speed',.55+.35*h),width=kw.get('width',.008+.008*h),life=kw.get('life',1.4+1.6*min(h,1.)),r0=.03,crests=1 if h<.5 else 3)
    return o
def walk_check(f,a,b,fps=60):
    """planted feet must not slide, and no corner may jump"""
    old=None;v=None;st=[];ch=[];sl=[]
    for i in range(int((b-a)*fps)):
        T=a+i/fps;V=f(T)['bodies'];X=np.concatenate([q['V'][:,:3] for q in V]);ft=f.state(T)[2]
        if old is not None and len(old[0])==len(X):
            d=X-old[0];st.append((np.linalg.norm(d,axis=1).max()*100,T))
            if v is not None:ch.append((np.linalg.norm(d-v,axis=1).max()*100,T))
            v=d;sl+=[np.linalg.norm(ft[l][0]-old[1][l][0])*100 for l in ft if ft[l][3]==0 and old[1][l][3]==0]
        old=(X,ft)
    print(f'{f.name} {a}..{b}: largest step {max(st)[0]:.1f} cm at {max(st)[1]:.2f}, largest change of step {max(ch)[0]:.1f} cm at {max(ch)[1]:.2f} (a sixtieth of a second), planted feet slide {max(sl) if sl else 0:.2f} cm',flush=True)
