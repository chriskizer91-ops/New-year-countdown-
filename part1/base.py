"""PART 1, what all shots share: the camera of the story, the last daylight, the truck and its two lights, the eye that opens in the dark, the water, the paper.   show.py opens it, then first.py middle.py last.py (the shots)"""
import sys,os,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from star import *
from runner import *
import star,runner,more
W,H=runner.W,runner.H;C=star.C;P=star.P
# ================================================================ whose turn it is: in a melt two shots are asked for the same second, and each must stay itself
NOW=[None];_shot=star.shot;star.shot=lambda T:_shot(T) if NOW[0] is None else NOW[0]
car=star._other('truck');wet=star._other('water');wet_=None
def _contact():
    """models/water: whatever stands in the water gets a wet edge.  opened by its own path, because three folders have a contact.py"""
    global wet_
    if wet_ is None:
        d=os.path.realpath(os.path.join(HERE,'..','models','water'));import importlib.util as il
        sp=il.spec_from_file_location('wet',d+'/wet.py');wet_=il.module_from_spec(sp);sys.modules['wet']=wet_;sp.loader.exec_module(wet_)
    return wet_
hat=lambda v:np.asarray(v,float)/np.linalg.norm(v)
s5=lambda a,b,x:float(smooth((x-a)/(b-a)))
# ================================================================ a few stars of the list fall elsewhere: where the story's own words want them.  only where they fall, not where they come back
def _look(e,az,d):a=math.radians(az);return e[0]-d*math.sin(a),e[2]-d*math.cos(a)                     # az degrees to the left of straight ahead
def _fall_at(L):
    for t,(x,z) in L.items():
        i=int(np.argmin(np.abs(RAIN[:,0]-t)));RAIN[i,3:5]=x,z;d=star._far[i]=np.linalg.norm(V(x,0,z)-_lens(t)[0]);star.WIDE[i]=.045+.0042*d;star.DEEP[i]=.0052*(.55+.45*RAIN[i,1])*(star.WIDE[i]/.075)**.9;star.RUN[i]=.95+.030*d;star.DUR[i]=np.clip(.80+.012*d,.85,1.35);star.HIGH[i]=2.+.30*d;star.GONE[i]=t-star.DUR[i]
_E3=V(1.2,.5,-21.);CROWN=(1.15,-8.7)
_lens=star.lens
# ================================================================ the last daylight of the year
SUN=hat(V(-.57,0,-.82));DAY=((2.26,1.,.85,2.5),(10.08,.60,.8,2.2),(18.29,.30,.7,2.6))                # second of the chord, how much, how long it swells before, how long it breathes out
def dawn(T):return sum(a*float(swell(T,t,u,d)) for t,a,u,d in DAY)
def daylight(T,k=1.):
    """a hook for behind=: apricot low on the left horizon, behind the clouds; the mirror gets the same"""
    a=dawn(T)*k
    if a<.004:return None
    def paint(X,c,un):
        h,w=X.shape[:2];st=2;x=((np.arange(0,w,st)+.5-c.cx)/c.f).astype(F32)[None];y=((c.cy-np.arange(0,h,st)-.5)/c.f).astype(F32)[:,None];d=[getattr(c,'f'+q)+x*getattr(c,'r'+q)+y*getattr(c,'u'+q) for q in 'xyz'];l=1/np.sqrt(d[0]**2+d[1]**2+d[2]**2);dy=d[1]*l*(-1 if un else 1);hz=np.sqrt(np.maximum(1-dy*dy,1e-6));ca=np.clip((d[0]*SUN[0]+d[2]*SUN[2])*l/hz,-1,1);az=np.arccos(ca)*np.sign(d[0]*SUN[2]-d[2]*SUN[0]);e=np.maximum(dy,0)
        L=X[::st,::st].mean(2);far=cv2.blur(L,(int(w/st*.42)|1,1))+1e-5;open_=np.clip(L/far,.25,1.25)**2.2                                      # clouds stay what they are: dark shapes in front of it
        n=.86+.14*np.sin(az*23+1.7)*np.sin(az*9+.6);band=.86+.14*np.sin(e*260+az*3)*np.exp(-e*20)
        I1=np.exp(-e/.0085)*np.exp(-(az/.34)**2)*band;I2=np.exp(-e/.040)*np.exp(-(az/.50)**2)*n;I3=np.exp(-e/.16)*np.exp(-(az/.70)**2)
        o=(I1[...,None]*np.array([1.15,.50,.17])*.105+I2[...,None]*np.array([1.,.36,.16])*.070+I3[...,None]*np.array([1.,.34,.30])*.030)*open_[...,None]*a*(dy>-.004)[...,None]
        X+=cv2.resize(o.astype(F32),(w,h),interpolation=cv2.INTER_LINEAR)
    return paint
# ================================================================ the road of the truck, and what one sees of it from far away
END_AT=V(-12.5,0,-19.5);YAW1=.55;ARC=25.;_togo=PchipInterpolator(*np.array(SHOTS[4]['road'],float).T)
togo=lambda T:float(_togo(np.clip(T,26.32,57.40))) if T>26.32 else 430.+18.*(26.32-T)
def road(d):
    """d metres before the end of the way: place, yaw"""
    a=min(d,21.75);y=YAW1+a/ARC;p=END_AT-ARC*V(math.sin(y)-math.sin(YAW1),0,-(math.cos(y)-math.cos(YAW1)));return (p-V(math.cos(y),0,math.sin(y))*(d-a),y)
SEAM=(53.09,54.11)
_az=lambda T:(lambda u:math.degrees(math.atan2(-u[0],-u[2])))(road(togo(T))[0]-_E3)                  # where the lights stand, seen from shot 3
_fall_at({10.23:CROWN,18.38:(3.15,-16.75),18.55:(4.95,-17.9),21.27:(3.1,-18.6),23.28:(5.0,-16.9),24.05:(3.45,-17.35),38.71:_look(_E3,_az(38.71)-6.,60.),39.43:_look(_E3,_az(39.43)+4.,85.),40.95:_look(_E3,_az(40.95)-9.,48.),41.46:_look(_E3,_az(41.46)-.9,62.),43.76:_look((4.37,0,-16.25),19.,15.),45.26:_look((4.41,0,-16.26),45.,10.),57.88:(-7.4,-17.7),58.17:(-4.7,-17.3),58.40:(-2.0,-17.0),58.90:(.7,-16.75),59.40:(3.35,-16.45),60.79:(-15.,-58.),62.30:(9.,-52.),63.20:(-1.,-75.)})
def _nod(u,w=.95,d=.42):
    """a soft spring: 0, up, a little down, 0"""
    return math.exp(-u/d)*math.sin(TAU*u/w)*float(ss(0,.16,u)) if u>0 else 0.
def driving(T,**k):
    """the truck at second T: rolling, nodding over the seam, standing"""
    d=togo(T);p,y=road(d);v=(togo(T-.1)-togo(T+.1))/.2;a=(togo(T-.35)-2*d+togo(T+.35))/.35**2                                                # a: how hard it brakes (m/s2, minus is slowing down ...)
    kick=float(swell(T,57.40,.9,.30));pitch=.004-.024*kick+.012*_nod(T-57.55,1.25,.5)+.021*_nod(T-SEAM[0])-.018*_nod(T-SEAM[1])+.004*math.sin(T*2.1)*float(ss(57,54,T));heave=.016*_nod(T-SEAM[0])+.014*_nod(T-SEAM[1])-.010*kick
    lamps=float(ss(58.98,58.62,T));q=dict(lamps=lamps,brake=.9*float(ss(54.6,55.4,T)*ss(58.6,58.1,T)),beam=.060,steer=.0 if d>21.75 or d<.02 else -.11*float(ss(0,1.5,d)*ss(22.5,19,d)),pitch=pitch,roll=.010*_nod(T-SEAM[0]-.05,.8),heave=heave,spin=-d/.47,cabin=.10*lamps,wet=.55,lampsU=lamps);q.update(k);return car.parked((p[0],p[2]),y,T,**q)
LAMPS_AT=(V(2.27,1.24,-.62),V(2.27,1.24,.62))
def headlights(T,q):
    """the two lights as an eye sees them: a hard core, a glow in the damp air, and a long pillar.  for own="""
    B_,t_=car.frame(q);at=[B_@p+t_ for p in LAMPS_AT];f=B_@V(1,0,0);on_=float(ss(58.98,58.62,T));born=float(ss(26.05,26.75,T));part=float(ss(36.70,37.30,T))                 # one light until the wave of light reaches it, then two
    return at,f,on_*born,part
WARM=V(1.,.50,.165)
def disc(B,c,L,p,col,g,rim_=.35):
    """a light that is out of focus: a round soft window, a little brighter at its edge"""
    sx,sy,z,_=star.on(c,p);h,w=B.shape[:2]
    if z<.05:return 0.
    co=min(L.K*abs(1/z-1/L.focus),L.maxc)
    if co<1.5 or not(-2*co<sx<w+2*co and -2*co<sy<h+2*co):return co
    R=int(co*1.3+4);x0,x1,y0,y1=max(0,int(sx)-R),min(w,int(sx)+R+1),max(0,int(sy)-R),min(h,int(sy)+R+1);q=np.hypot((np.arange(x0,x1)+.5-sx)[None],(np.arange(y0,y1)+.5-sy)[:,None]).astype(F32)/co;I=1/(1+np.exp(np.clip((q-1)/(.035+.6/co),-30,30)))*(1-rim_+rim_*np.clip(q,0,1.05)**5*1.6);B[y0:y1,x0:x1]+=(I*g)[...,None]*np.asarray(col,F32);return co
def glitter(B,c,L,p,col,g,T,slope=.050,seed=0.):
    """the road of light that a lamp lays over moving water, broken into dashes by the waves"""
    h,w=B.shape[:2];sx,sy,z,_=star.on(c,V(p[0],0,p[2]))
    if z<.5:return
    hw=int(.16*w);x0,x1=max(0,int(sx)-hw),min(w,int(sx)+hw);y0=max(0,int(sy))
    if x1<=x0 or y0>=h-2:return
    X,Z,t,cs=star._plane(c,h,w,x0,x1,y0,h);ex,ey,ez=c.px-X,c.py,c.pz-Z;lx,ly,lz=p[0]-X,p[1],p[2]-Z;a=1/np.sqrt(ex*ex+ey*ey+ez*ez);b=1/np.sqrt(lx*lx+ly*ly+lz*lz);hx,hy,hz=ex*a+lx*b,ey*a+ly*b,ez*a+lz*b;u=hat(V(p[0]-c.px,0,p[2]-c.pz));al=(hx*u[0]+hz*u[2])/hy;ac=(hx*-u[2]+hz*u[0])/hy;fp=t/c.f                 # how a small wave must lean to show the lamp here
    A_=X*u[0]+Z*u[2];K_=-X*u[2]+Z*u[0];n=0.
    for i,(k1,k2,v,q) in enumerate(((31,9,1.3,.9),(53,-17,1.9,.8),(97,23,2.7,.62),(151,-41,3.6,.5),(233,60,4.6,.4))):n=n+q*np.sin(A_*k1+K_*k2-T*v*1.6+seed+i*1.7)*np.exp(-(fp*np.sqrt(k1*k1/np.maximum(cs,.01)**1.2+k2*k2)*.42)**2)
    I=np.exp(-(al/slope)**2-(ac/(slope*.34))**2)*(.30+1.5*np.clip(n-.35,0,2)**1.4)*np.clip(1-np.maximum(cs,0),0,1)**5*(cs>1e-4);co=min(L.K*abs(1/max(z,1)-1/L.focus),L.maxc)
    I=(I*g).astype(F32);row=np.minimum(L.K*np.abs(1/np.maximum(np.median(t,1),.05)-1/L.focus),L.maxc)                                                       # soft where the lens is soft
    if row.max()>2:
        o=I*np.clip(1-row/3,0,1)[:,None];lv=(3.,8.,18.,40.)
        for i,a_ in enumerate(lv):k=np.clip(1-np.abs(np.log(np.maximum(row,1e-3)/a_))/math.log(2.4),0,1) if i<3 else np.clip(1-np.log(a_/np.maximum(row,1e-3))/math.log(2.4),0,1);o=o+cv2.GaussianBlur(I,(0,0),a_*.55)*k[:,None]
        I=o
    B[y0:h,x0:x1]+=I[...,None]*np.asarray(col,F32)
def lamplight(T,q,power=1.,road_=0.,ball=1.):
    """road_: how strongly the water shows a road of light.   ball: the glow in the air"""
    at,f,on_,part=headlights(T,q);col=WARM;m=(at[0]+at[1])/2
    if on_<=.002:return lambda *a:None
    def own(layer,X,Z,w,h,cc,un,S,S2,S3,tl,amb,ln,t):
        B,Zm,c=star._view(X,Z,w,h,cc);L=ln._obj;e=V(c.px,c.py,c.pz)
        for i,p in enumerate(at):
            p=mix(m,p,part);u=e-p;D=np.linalg.norm(u);see=float(ss(-.05,.75,f@u/D));g=on_*see*power*(1.+.8*float(swell(T,33.12,.15,.35))+1.1*float(swell(T,36.94,.12,.40))+.5*float(swell(T,37.41,.12,.35)))
            if g<.01:continue
            pm=p*[1,-1 if un else 1,1]
            if layer==0:
                if not un and road_>0:glitter(B,c,L,p,col,g*road_*.10,T,seed=i*2.)
                glow(B,c,L,pm,ball*g*(.45 if un else 1.)*.7,col,D,T);continue
            co=disc(B,c,L,pm,col,.115*g)
            if co<4:spark(B,Zm,c,L,p,1.05*g,col,T,un,seed=.21+i*.4,halo=1.3,veil=1.6)
            glow(B,c,L,pm,ball*g*(.45 if un else 1.)*.3,col,D,T)
    return own
def glow(B,c,L,p,g,col,D,T):
    """light that stands in damp air: a wide soft ball, and from far away a thin pillar"""
    sx,sy,z,_=star.on(c,p);h,w=B.shape[:2];s=h/1080 if h<w else .5
    if z<.2 or not -300<sx<w+300 or not -300<sy<h+300:return
    r=(26+520./max(D,8.)**.5)*s;R=int(4.2*r);x0,x1,y0,y1=max(0,int(sx)-R),min(w,int(sx)+R+1),max(0,int(sy)-R),min(h,int(sy)+R+1)
    if x1<=x0 or y1<=y0:return
    X=(np.arange(x0,x1)+.5-sx).astype(F32)[None];Y=(np.arange(y0,y1)+.5-sy).astype(F32)[:,None];q=np.sqrt(X*X+Y*Y);ed=np.clip(1-q/R,0,1)**1.5;I=.040*(1+(q/(.30*r))**2)**-1.5+.009*np.exp(-(q/(1.5*r))**2);J=(.012*np.exp(-(X/(1.2*s+.02*r))**2)*np.exp(-np.abs(Y)/(1.0*r))+.008*np.exp(-(Y/(1.0*s+.012*r))**2)*np.exp(-np.abs(X)/(1.6*r)))*float(ss(25,90,D));B[y0:y1,x0:x1]+=((I+J)*ed*g)[...,None].astype(F32)*np.asarray(col,F32)
def with_lamps(T,q,near,**k):
    """near: the truck itself is drawn, else only its lights"""
    f=lamplight(T,q,**k)
    if not near:return dict(x=1e6,z=1e6,yaw=0.,lamps=0.,own=f)
    o=q['own']
    def own(layer,*a):
        if layer==0:f(0,*a)
        o(layer,*a)
        if layer==1:star.edges_rest(film,*a[:4]);f(1,*a)
    return dict(q,own=own)
# ---------------------------------------------------------------- what its wheels do to the water
def wheels(T,back=3.2):
    """rows for star.Sea: second x z width depth speed"""
    o=[];t=math.floor(T*9)/9
    while t>max(T-back,40.):
        v=(togo(t-.05)-togo(t+.05))/.1
        if v>.25:
            p,y=road(togo(t));f=V(math.cos(y),0,math.sin(y));s=V(-f[2],0,f[0])
            for k in(-.87,.87):q=p+f*1.55+s*k;o.append((t,q[0],q[2],.16,.0052*min(v/5,1.),1.25))
        t-=1/9
    for t,x in zip(SEAM,(1.53,-1.36)):
        if t<T<t+4:
            p,y=road(togo(t));f=V(math.cos(y),0,math.sin(y));s=V(-f[2],0,f[0])
            for k in(-.87,.87):q=p+f*x+s*k;o.append((t,q[0],q[2],.20,.014,1.2))
    return o
def foam(T):
    """a white thread that runs out along the seam when the wheels cross it, and a few drops"""
    o=[np.zeros((0,11))];p,y=road(togo(SEAM[0]));f=V(math.cos(y),0,math.sin(y));s=hat(V(-f[2],0,f[0])*1.+f*.22);m=p+f*1.53
    for j,t in enumerate(SEAM):
        u=T-t
        if not 0<u<4.2:continue
        for k in(-.87,.87):
            g=np.random.default_rng((5,j,int(k>0)));n=420;a=g.normal(size=n)*.35+g.choice([-1,1],n)*g.random(n)**1.6;run=(1-math.exp(-u/.55));y_=k+a*(.25+.95*run);x=m+np.outer(y_,s)+np.outer(g.normal(size=n)*.045*(1+u*.8)+.20*np.sin(y_*2.3+j)+.10*np.sin(y_*6.1+j)+.05*np.sin(y_*15.),f);x[:,1]=.006;b=float(ss(0,.10,u))*np.exp(-u/(.7+1.5*g.random(n)))*ss(4.2,3.2,u)*ss(1.05,1.6,np.abs(y_));r=(.006+.012*g.random(n)**2)*(1+.4*u);o.append(np.concatenate([x,x+[0,.001,0],r[:,None],np.outer(b*(.008+.034*g.random(n)**2),[.80,.70,1.0]),(b*.05)[:,None]],1))
            n=70;v=np.stack([f[0]*g.uniform(.2,1.6,n)+s[0]*g.normal(size=n)*.7,g.uniform(.5,2.1,n),f[2]*g.uniform(.2,1.6,n)+s[2]*g.normal(size=n)*.7],1);w=u-g.random(n)*.12;q=m+s*k+v*w[:,None]-np.outer(4.9*w*w,[0,1,0])+[0,.03,0];q0=q-(v-np.outer(9.8*w,[0,1,0]))*.016;i=(w>0)&(q[:,1]>0);o.append(np.concatenate([q[i],q0[i],(.004+.007*g.random(n)**3)[i,None],np.tile([[.30,.26,.36]],(i.sum(),1)),np.full((i.sum(),1),.4)],1))
    return np.concatenate(o)
# ================================================================ more stars than anybody counts: what an eye sees when it has got used to the dark
_X=[]
def dust(stage):
    """directions, colour and strength of fine stars, thick where the Milky Way is; and the order in which an eye finds them"""
    if not _X:
        g=np.random.default_rng(2026);n=60000;y=g.random(n)**.85;a=g.uniform(0,TAU,n);c=np.sqrt(1-y*y);d=np.stack([np.cos(a)*c,y,np.sin(a)*c],1);lo=stage.sk2;u=((a/TAU+.889)%1*512).astype(int)%512;v=np.clip(np.sqrt(y)*64,0,63).astype(int);w=lo[v,u].sum(1);w=ss(np.percentile(w,45),np.percentile(w,97),w);k=(g.random(n)<.10+.90*w)&(y>.035);d,w=d[k],w[k];m=len(d);b=np.minimum(.020*g.random(m)**-.62,.42)*(1-np.exp(-d[:,1]*9));t=g.random((m,1));col=mix(np.array([[1.,.80,.62]]),np.array([[.66,.80,1.15]]),t)
        _X.append((d,col,b,np.clip(.72-.5*np.log10(b/.02)/1.3+.35*g.random(m),0,1),g.uniform(0,TAU,m),g.uniform(.8,3.,m)))
    return _X[0]
def deepen(T,k=1.):
    """hook for behind=: the darker the eye, the further apart are the Milky Way and the night between"""
    a=k*float(ss(58.8,62.4,T)*ss(68.5,64.3,T))
    if a<=0:return None
    def paint(X,c,un):
        L=X.mean(2);y=(np.arange(X.shape[0])+.5-c.cy)/c.f;m=.030;g=np.clip((np.maximum(L,1e-5)/m),.3,6.)**(.42*a);X*=g[...,None]
    return paint
_used=keys((58.62,0.),(63.4,1.),(82.95,1.),(94.,.95),(99.24,.85),(131.96,.80),(133.2,.42),(148.5,.36),(165.12,.34),(172.,.34),(181.,.0),(185.,0.))
def deepsky(T,film):
    """rows for shoot=: they come on one after the other, the bright ones first"""
    a=float(_used(T)[0])
    if a<=.002:return None
    d,c,b,o,p,w=dust(film.S);e,at_,fv=star.lens(T);f=hat(at_-e);see=np.abs(d[:,[0,2]]@f[[0,2]])>-1
    k=(ss(o*.80,o*.80+.20,a) if T<66 else a*np.ones(len(b)))*b*(1+.30*np.sin(T*w+p));i=k>.0015;g=star.blur(T)*H/1080*.5;s=np.hypot(H/1080*(.50+.55*np.minimum(b[i]/.3,1)),g);return np.concatenate([d[i],c[i]*k[i,None],s[:,None]],1)
# ================================================================ water: two shots may be open at once (a melt), and the truck makes waves
star.SQUARE.update({5:(-24,-40,42,1536),7:(-4,-24,16,1536),9:(1,-22,7,1536),10:(1,-22,7,1536),11:(-3,-27,16,1536),12:(-3,-27,16,1536)})
star.CLOSE.clear();star.CLOSE.update({1:(2.55,-18.55,2.9,1536,3072),3:(2.6,-18.6,2.4,1024,3072),8:(3.05,-18.1,2.0,1024,3072),9:(3.1,-19.4,2.6,1024,3072),10:(3.1,-19.4,2.6,1024,3072)})
star.MORE[:]=[r for r in star.MORE if not 83<r[0]<93]
_SEA={};_POOL={};CALM={1:.0045}                                                                          # how restless the close water of a shot is
def _keep(D,j,make):
    if j not in D:
        while len(D)>1:D.pop(next(iter(D)))
        D[j]=make()
    return D[j]
def sea(T):
    j=star.shot(T);s=_keep(_SEA,j,lambda:star.Sea(*star.SQUARE.get(j,(-6,-27,20,1024))));return s.at(T,wheels(T) if 50<T<62 and j==4 else ())
def pool_(j):x,z,S,n,m=star.CLOSE[j];return _keep(_POOL,j,lambda:star._other('water').Pool(x,z,S,n,m,breath=CALM.get(j,.010),clear=.46,salt=1.15,light=1.4))
AIR={}                                                                                                 # a wind over the water of shot j: f(T) gives h(x,z)
def pool(T):
    j=star.shot(T);g=sea(T)
    if j not in star.CLOSE:return g
    if j in AIR:
        f=AIR[j](T)
        if f is not None:w=_SEA[j];w.h+=f(w.x[None],w.z[:,None])
    return {k:v for k,v in pool_(j).at(T,wake=_SEA[j]).items() if k in('G','patch','near','r0','floor','famb')}
# ================================================================ one moment
def lay(q,T,film,contact=True,steps=(),things=(),**k):
    """star.py lays in the rain, the star, the lanterns and the eye;  then everything that stands in the water gets its wet edge.   things: drops that fall into close water (models/water)"""
    x=deepsky(T,film);j=star.shot(T)
    if x is not None:q['shoot']=x if q.get('shoot') is None else np.concatenate([q['shoot'],x])
    if things and j in star.CLOSE:
        sea(T);o=pool_(j).at(T,*things,wake=_SEA[j])
        for n in('G','patch','near','r0','floor','famb'):q.setdefault(n,o[n])
        if o.get('bodies'):q['bodies']=list(q.get('bodies') or [])+list(o['bodies'])
        for n in('beads','parts'):
            if o.get(n) is not None and len(o[n]):q[n]=o[n] if q.get(n) is None else np.concatenate([q[n],o[n]])
    q=star.into(q,T,film,**k)
    if contact and (any(not b.get('clear') for b in q.get('bodies') or []) or q.get('A') is not None and len(q['A']) or (q.get('truck') or {}).get('x',1e6)<1e5):q=_contact().contact(q,T,steps=steps)
    return q
def and_(q,f):
    """one more brush for a truck, or for no truck"""
    if q is None:q=dict(x=1e6,z=1e6,yaw=0.,lamps=0.)
    o=q.get('own')
    def own(layer,*a):
        if o:own_=o;own_(layer,*a)
        f(layer,*a)
    return dict(q,own=own)
def eye_(j,T,hand=None):
    """the camera of shot j (from 0) at second T, held by somebody"""
    s=SHOTS[j]['camera'];e,a,f=star.lens(T);h=hand if hand is not None else (s['hand'] if isinstance(s['hand'],(int,float)) else .5)
    return cam_(e,a,f,T,h),e,a,f
def calm_(T,least=.0003):
    """a smoother mirror than star.sees gives: with more wind the mirror images of fine star drawings and of the Milky Way fall into little blocks.  it still breathes with the low drum"""
    return least+.0008*float(star.breath(T))
film=Film(end=185.,song=os.environ.get('SONG'),out=os.path.join(HERE,'..','out','part1'))
def act(j,melt=0.,span=None):
    """shot j (from 1) of the story.  its function is asked with NOW set, so that star.py answers for this shot and no other.   span: only these seconds of it (a cut inside a shot)"""
    s=SHOTS[j-1];a,b=span or (float(s['from']),float(s['to']))
    def w(f):
        def g(T):
            if 'goal' not in star._C:NOW[0]=None;star.catalog(film.S)                                  # who goes home to which star: reckoned once, with the camera of the last shot
            NOW[0]=j-1;lo=a-melt
            if lo-.034<T<lo:T=lo+.0005                                                             # a cut falls between two pictures: the first one of a shot must not be reckoned as the last of the one before
            try:return f(T)
            finally:NOW[0]=None
        g.__name__=f.__name__;film.act(a,b,melt=melt)(g);return g
    return w
