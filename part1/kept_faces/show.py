"""PART 1, "STILL WATER", 3:05: every shot of STORY.md from the first second to the last.   T is always the second of the song
   python3 part1/show.py still 24.8 62 78.9 133          full-size pictures into nightshow/out/look  (SIZE=960x540: quick ones)
   python3 part1/show.py go 0 2 & python3 part1/show.py go 1 2       films it in pieces, not more than two workers, carries on where it stopped
   python3 part1/show.py join part1.mp4                  SONG=path/to/song.mp3 adds the song.      python3 part1/show.py check
   star.py has the star, the rain, the rings, the 187 lanterns and the eye;  people.py everything about people;  this file the shots, the daylight, the headlights, the road, the boots' water and the paper.
   cameras and seconds are those of shots.json, except where CHANGES.md says so"""
import sys,os,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from star import *
from runner import *
import star,runner,more
W,H=runner.W,runner.H;C=star.C;P=star.P
# ================================================================ whose turn it is: in a melt two shots are asked for the same second, and each must stay itself
NOW=[None];_shot=star.shot;star.shot=lambda T:_shot(T) if NOW[0] is None else NOW[0]
import people as PP                                                                                 # after that line: people ask star, too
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
ways=lambda *K:star._path(list(K))                                                                  # (second, eye, looks at, angle)
WAY=star.OURS                                                                                        # shots whose camera is not that of the story, from 0.  reasons: CHANGES.md
# ================================================================ a few stars of the list fall elsewhere: where the story's own words want them.  only where they fall, not where they come back
def _look(e,az,d):a=math.radians(az);return e[0]-d*math.sin(a),e[2]-d*math.cos(a)                     # az degrees to the left of straight ahead
def _fall_at(L):
    for t,(x,z) in L.items():
        i=int(np.argmin(np.abs(RAIN[:,0]-t)));RAIN[i,3:5]=x,z;d=star._far[i]=np.linalg.norm(V(x,0,z)-_lens(t)[0]);star.WIDE[i]=.045+.0042*d;star.DEEP[i]=.0052*(.55+.45*RAIN[i,1])*(star.WIDE[i]/.075)**.9;star.RUN[i]=.95+.030*d;star.DUR[i]=np.clip(.80+.012*d,.85,1.35);star.HIGH[i]=2.+.30*d;star.GONE[i]=t-star.DUR[i]
_E3=V(4.44,.22,-14.03);CROWN=(1.05,-6.0)
def _way3(T):
    """shot 3: from behind our star, along the water, to the far light"""
    m=road(togo(T))[0];u=m-_E3;a=math.atan2(u[0],-u[2])+math.radians(3.0);return _E3,_E3+100*V(math.sin(a),.008,-math.cos(a)),12.-.6*float(ss(34.4,42.5,T))
_lens=star.lens
def _way12(T):
    """shot 12: round them, but only so far that no lantern stands before a face"""
    a=math.atan2(-18.87+16.941,6.166-3.809);b=math.atan2(-17.40+16.941,6.85-3.809);g=a+(b-a)*float(smooth((T-136.09)/7.6));return V(3.809+3.05*math.cos(g),1.05,-16.941+3.05*math.sin(g)),V(3.80,.76,-16.94),40.
def lens1(T,story=False):
    j=star.shot(T);return _lens(T,story) if story else _way3(T) if j==2 else _way12(T) if j==11 else _lens(T)
star.lens=lens1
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
_fall_at({10.23:CROWN,35.17:_look(_E3,_az(35.17)+5.2,95.),35.90:_look(_E3,_az(35.9)-11.,70.),41.46:_look(_E3,_az(41.46),62.),43.76:_look((4.37,0,-16.25),19.,15.),45.26:_look((4.41,0,-16.26),45.,10.),57.88:(-7.4,-17.7),58.17:(-4.7,-17.3),58.40:(-2.0,-17.0),58.90:(.7,-16.75),59.40:(3.35,-16.45),60.79:(-15.,-58.),62.30:(9.,-52.),63.20:(-1.,-75.)})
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
    B_,t_=car.frame(q);at=[B_@p+t_ for p in LAMPS_AT];f=B_@V(1,0,0);on_=float(ss(58.98,58.62,T));born=float(ss(26.05,26.75,T));part=float(ss(34.20,34.75,T))                 # one light until 34.40, then two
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
            p=mix(m,p,part);u=e-p;D=np.linalg.norm(u);see=float(ss(-.05,.75,f@u/D));g=on_*see*power*(1.+.8*float(swell(T,33.12,.15,.35)))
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
        if layer==1:f(1,*a)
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
            g=np.random.default_rng((5,j,int(k>0)));n=420;a=g.normal(size=n)*.35+g.choice([-1,1],n)*g.random(n)**1.6;run=(1-math.exp(-u/.55));y_=k+a*(.25+.95*run);x=m+np.outer(y_,s)+np.outer(g.normal(size=n)*.045*(1+u*.8)+.10*np.sin(y_*3.1+j)+.05*np.sin(y_*8.3),f);x[:,1]=.006;b=float(ss(0,.10,u))*np.exp(-u/(.7+1.5*g.random(n)))*ss(4.2,3.2,u);r=(.006+.012*g.random(n)**2)*(1+.4*u);o.append(np.concatenate([x,x+[0,.001,0],r[:,None],np.outer(b*(.020+.060*g.random(n)**2),[.80,.76,1.0]),(b*.12)[:,None]],1))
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
    a=k*float(ss(58.8,62.4,T))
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
# ================================================================ what is moved in star.py's own tables, so that light and people meet
star._way=keys((star.LAND,*SPOT),(105.7,*SPOT),(106.6,3.995,-.006,-17),(107.41,3.975,.020,-16.992),(108.7,3.89,.27,-16.965),(110.2,3.835,.455,-16.945),(121.8,3.835,.455,-16.945),(122.73,3.838,.400,-16.945),(123.78,3.83,.345,-16.945),(BURN,3.83,.345,-16.945))      # the first lantern is a little smaller and higher than star.py had it: the smallest holds it upright, and we see the face over it
_five_notes=((83.18,83.52,83.64,83.94,84.22),(87.19,87.58,87.73,87.89,88.38),(91.28,91.57,91.84,92.07,92.33));_L2R=('mother','father','teen','child','smallest')
for _r,_q in enumerate(_five_notes):
    for _t,_w in zip(_q,_L2R):
        _i=min(range(len(star.MORE)),key=lambda i:abs(star.MORE[i][0]-_t));_p=PP.SMALL.at(_t)[0] if _r==2 and _w=='smallest' else PP.ROW[_w];star.MORE[_i]=(_t,_p[0],_p[2],.07+.012*_r,.007+.002*_r,.9)
# ================================================================ water: two shots may be open at once (a melt), and the truck makes waves
star.SQUARE.update({5:(-19,-26,13,1536),9:(-4,-25,14,1536),10:(-4,-25,14,1536),11:(-4,-25,14,1536)})
star.CLOSE.update({5:(-15.1,-20.4,4.4,1280,3072)})
_SEA={};_POOL={}
def _keep(D,j,make):
    if j not in D:
        while len(D)>1:D.pop(next(iter(D)))
        D[j]=make()
    return D[j]
def sea(T):
    j=star.shot(T);s=_keep(_SEA,j,lambda:star.Sea(*star.SQUARE.get(j,(-6,-27,20,1024))));return s.at(T,wheels(T) if 50<T<62 and j==4 else ())
def pool_(j):x,z,S,n,m=star.CLOSE[j];return _keep(_POOL,j,lambda:star._other('water').Pool(x,z,S,n,m,breath=.010,clear=.46,salt=1.15,light=1.4))
def pool(T):
    j=star.shot(T);g=sea(T)
    if j not in star.CLOSE:return g
    return {k:v for k,v in pool_(j).at(T,wake=_SEA[j]).items() if k in('G','patch','near','r0','floor','famb')}
star.sea,star.pool=sea,pool
def warm(bodies,T):
    """star.py lets the light come red through bare fingers; now they wear mittens: the wool round the light glows from inside, brightest where it is thinnest"""
    s=star.star(T);k=float(ss(104.4,106.1,T)*ss(125,123.4,T))*min(s['power'],1.3)
    if k<=0:return bodies
    o=[]
    for b in bodies:
        V_=b['V'];d=V_[:,:3]-s['at'];r=np.sqrt((d*d).sum(1));i=np.nonzero(((V_[:,9]==0)|(V_[:,9]==3))&(r<.17))[0]
        if len(i)<50 or b.get('clear'):o.append(b);continue
        r=r[i];face=-(V_[i,3:6]*d[i]).sum(1)/r;V2=V_.copy();M2=np.concatenate([b['M'],b['M'][:1],b['M'][3:4]]).copy();M2[-1,8:11]=M2[-2,8:11]=(1.,.115,.018);e=k*(np.where(face>0,.75+.25*face,.36+.25*np.clip(1+face,0,1))*.00105/(r*r+.040**2))*np.clip((.17-r)/.08,0,1);V2[i,9]=np.where(V_[i,9]==3,len(M2)-1,len(M2)-2);V2[i,13]=e;o.append(dict(b,V=np.ascontiguousarray(V2),M=np.ascontiguousarray(M2)))
    return o
star.warm=warm
# ================================================================ one moment
def lay(q,T,film,close=False,things=(),contact=True,steps=(),**k):
    """star.py lays in the rain, the star, the lanterns and the eye;  then everything that stands in the water gets its wet edge.   close: true water round the feet (things: drops that fall into it)"""
    x=deepsky(T,film)
    if x is not None:q['shoot']=x if q.get('shoot') is None else np.concatenate([q['shoot'],x])
    j=star.shot(T)
    if close:sea(T)
    q=star.into(q,T,film,**({'sea_':False} if close else {}),**k)
    if close:
        o=_contact().contact(q,T,pool=pool_(j),wake=_SEA[j],things=things,steps=steps);q.update({n:o[n] for n in('G','patch','near','r0','floor','famb') if n in o});return o
    if 118<T<star.LET and q.get('A') is not None and len(q['A']):                                   # paper that does not burn yet: as pale as the sheet it was
        w_=float(ss(131.97,133.5,T))                                                                # the others are opened beside a flame: warm paper
        for n in('A','U'):
            A=q[n]=np.array(q[n]);
            for w in PP.WHO5:
                b_=PP.OPEN[w][1]
                if b_<T<b_+.5:d=np.linalg.norm(A[:,[0,2]]-PP.rim_of(w,T)[[0,2]],axis=1);i=int(np.argmin(d));A[i,LI['fade']]*=float(ss(b_+.06,b_+.42,T)) if d[i]<.1 else 1.
            k=np.clip(1-A[:,LI['fire']]/.45,0,1)[:,None]*(1-.55*PP.dim(T));A[:,LI['ar']:LI['ab']+1]=mix(A[:,LI['ar']:LI['ab']+1],np.array([mix(V(.088,.066,.074),V(.110,.074,.050),w_)]),k);A[:,LI['br']:LI['bb']+1]=mix(A[:,LI['br']:LI['bb']+1],np.array([mix(V(.060,.044,.050),V(.082,.055,.037),w_)]),k)
    if contact and (q.get('bodies') or q.get('A') is not None and len(q['A']) or (q.get('truck') or {}).get('x',1e6)<1e5):q=_contact().contact(q,T,steps=steps)
    return q
def eye_(j,T,hand=None):
    """the camera of shot j (from 0) at second T, held by somebody"""
    s=SHOTS[j]['camera'];e,a,f=star.lens(T);h=hand if hand is not None else (s['hand'] if isinstance(s['hand'],(int,float)) else .5)
    return cam_(e,a,f,T,h),e,a,f
film=Film(end=185.,song=os.environ.get('SONG'),out=os.path.join(HERE,'..','out','part1'))
def act(j,melt=0.):
    """shot j (from 1) of the story.  its function is asked with NOW set, so that star.py answers for this shot and no other"""
    s=SHOTS[j-1]
    def w(f):
        def g(T):
            if 'goal' not in star._C:NOW[0]=None;star.catalog(film.S)                                  # who goes home to which star: reckoned once, with the camera of the last shot
            NOW[0]=j-1;lo=float(s['from'])-melt
            if lo-.034<T<lo:T=lo+.0005                                                             # a cut falls between two pictures: the first one of a shot must not be reckoned as the last of the one before
            try:return f(T)
            finally:NOW[0]=None
        g.__name__=f.__name__;film.act(float(s['from']),float(s['to']),melt=melt)(g);return g
    return w
# SHOTS
# ---------------------------------------------------------------- 1  one star for each note
@act(1)
def notes(T):
    cam,e,a,f=eye_(0,T,.3*float(ss(3,6,T)));q=dict(cam=cam,focus=40.,K=10.);b=daylight(T)
    if b:q['behind']=b
    if 9.4<T<14:d=wet.drop_impact(T,10.23,CROWN[0],CROWN[1],size=.055,seed=5,slow=.42);q['bodies']=list(d['bodies']);q['beads']=d['beads'];q['envat']=(CROWN[0],.15,CROWN[1])
    return more.rise_out(lay(q,T,film,contact=False),T,3.,6.5,things=(0,.2))
# ---------------------------------------------------------------- 2  the one that does not go out
@act(2)
def stays(T):
    cam,e,a,f=eye_(1,T);q=dict(cam=cam,focus=2.85,K=14.);b=daylight(T)
    if b:q['behind']=b
    if T>26:q['truck']=with_lamps(T,driving(T),False)
    return lay(q,T,film)
# ---------------------------------------------------------------- 3  one light is two
def soft_star(T,g=.055):
    """our star much too near for a long lens: a pale round window"""
    q=star.star(T)
    def own(layer,X,Z,w,h,cc,un,S,S2,S3,tl,amb,ln,t):
        if layer==1 and not un:
            B,_,c=star._view(X,Z,w,h,cc);sx,sy,z,_z=star.on(c,q['at']);r=min(ln._obj.K*abs(1/z-1/ln._obj.focus),ln._obj.maxc) if z>.05 else 0
            if r>2:                                                                                 # the water round it is lit too: a wide pale pool, and long soft bands where the light lies on small waves
                x_,y_=(np.arange(w)+.5-sx)[None]/r,(np.arange(h)+.5-sy)[:,None]/r;I=np.exp(-(x_/3.3)**2-(y_/1.05)**2)*(.72+.28*np.sin(y_*5.2+.9*np.sin(x_*.8+T*.5)-T*.8));B+=(I*g*.17*q['power'])[...,None]*np.array([.36,.56,1.2],F32)
            disc(B,c,ln._obj,q['at'],V(.46,.68,1.22),g*.92*q['power'],.62)
    return own
def and_(q,f):
    """one more brush for a truck, or for no truck"""
    o=q.get('own')
    def own(layer,*a):o(layer,*a) if o else None;f(layer,*a)
    return dict(q,own=own)
@act(3)
def two(T):
    e,a,f=star.lens(T);t=driving(T);old=float(swell(T,37.05,.55,.9));q=dict(cam=cam_(e,a,f,T,.10),focus=150.,K=190.,truck=and_(with_lamps(T,t,T>36.5,road_=1.),soft_star(T)),gsky=.40,amp=.0010+.0052*old,rough=.004+.03*old);return lay(q,T,film,contact=False,ours=False)
# ---------------------------------------------------------------- 4  it lies in the way
@act(4)
def way_(T):
    cam,e,a,f=eye_(3,T);return lay(dict(cam=cam,focus=.85,K=46.,truck=with_lamps(T,driving(T),True,road_=1.6,ball=.7)),T,film,contact=False)
# ---------------------------------------------------------------- 5  the lamps go out and the sky comes on
WAY[4]=ways((50.56,(-5,.80,-1),(-5,1.3,-19),41),(58.6,(-5,.80,-1.),(-5,1.3,-19),41),(62.,(-5,.55,-4.4),(-6.0,7.4,-22),60),(64.1,(-5,.50,-5.4),(-6.6,14.6,-24),62),(64.46,(-5,.50,-5.5),(-6.6,14.6,-24),62))
@act(5)
def dark(T):
    cam,e,a,f=eye_(4,T);t=driving(T);q=dict(cam=cam,focus=18.,K=12.,truck=with_lamps(T,t,True,road_=.8,ball=.5));F_=foam(T)
    if len(F_):q['parts']=F_
    b=deepen(T)
    if b:q['behind']=b
    return lay(q,T,film)
# ================================================================ paper
_PG=None
def _paper():
    """a lantern of folded paper: rings of folds, one under the other.  its corners, once"""
    global _PG
    if _PG is None:
        n,m=96,61;y=np.linspace(0,1,m);r=more._prof(y*.985);a=np.arange(n)*TAU/n;i=np.arange(m-1)[:,None]*n+np.arange(n);j=np.arange(m-1)[:,None]*n+(np.arange(n)+1)%n;_PG=(y,r,a,np.stack([i,j,i+n,j,j+n,i+n],-1).reshape(-1,3))
    return _PG
def sheet_(at,size,u,yaw=0.,tint=(1.,1.,1.),fire=0.,F=None,fade=1.,crisp=1.):
    """u 0 a flat round of paper .. 1 the lantern.  at: the middle of its rim"""
    import bodies as b
    y,r,a,I=_paper();u=float(u);f=math.sqrt(max(1-min(u,1)**2,0));m=len(y);z=np.where(np.arange(m)%2==0,1.,-1.);rr=(r*(.55+.45*min(u,1)**.5)+.34*(1-min(u,1)**.5)*.9)*(1-.0*f)+z*(.010*min(u,1)+.055*f)*crisp;rr=np.maximum(rr*(y<.999)+.02,.004);h=y*u+.010*(np.arange(m)/m)
    ca,sa=np.cos(a+yaw),np.sin(a+yaw);X=np.stack([rr[:,None]*ca,np.repeat(h[:,None],len(a),1),rr[:,None]*sa],-1).reshape(-1,3);N=b.normals(X,I);N*=np.sign((N*np.stack([np.tile(ca,m),0*X[:,1],np.tile(sa,m)],1)).sum(1).mean() or 1);V_=np.zeros((len(X),14),np.float32);F=np.eye(3) if F is None else F;V_[:,:3]=(X*size)@F.T+at;V_[:,3:6]=N@F.T;crease=np.repeat(.5+.5*z*crisp,len(a));V_[:,6:9]=np.array([.60,.545,.47])*np.asarray(tint)**.3*(1-(.20+.42*f)*(1-crease[:,None]))*(1-.35*f*np.repeat((np.arange(m)%6==0)*1.,len(a))[:,None]);V_[:,10]=np.repeat(.55+.45*(.5+.5*z),len(a))*(.7+.3*u);V_[:,11]=np.tile(a*.3*size,m);V_[:,12]=np.repeat(y*size,len(a));V_[:,13]=fire
    return b.body(V_,np.concatenate([I,I[:,::-1]]),[b.mat(.8,.35,.5,.2,.85,grain='woven',per=420,deep=.0002,light=(1.,.50,.17))],fade=fade)
def papers(T,Q):
    """the flat stack, and those that are being opened"""
    o=[];st=PP.stack(Q['father'],T) if 'father' in Q else None
    if st is not None and st[2]>0:
        at,F,n=st
        for i in range(n):o.append(sheet_(at+F[:,1]*(.004+(.027-.012*PP.to(T,115.9,117.2))*i)+F[:,0]*.005*math.sin(i*2.1),.36+.012*math.sin(i*2.6),.066-.034*PP.to(T,115.9,117.2),yaw=i*.8,F=F))
    for i,w in enumerate(PP.WHO5):
        a,b_=PP.OPEN[w]
        if a-.75<T<b_+.46 and w in Q:
            p=PP.rim_of(w,T);s=star.SIZE5[i];b=Q[w];F=None
            if w=='smallest':
                b=Q['father'];c=1-PP.to(T,a-.75,a-.05)
                if st is not None and c>0:p=mix(p,st[0]+st[1][:,1]*.05,c)+b.Y@V(0,.02,.16)*math.sin(math.pi*c);y=PP.hat(mix(V(0,1.,0),st[1][:,1],c));F=PP._frame(st[1][:,0]-y*(st[1][:,0]@y),y)
            else:c=1-PP.to(T,a-.45,a+.1);p=p+(b.Y@V(0,-.08,-.08))*c
            v=float(ss(b_-.10,b_+.36,T));o.append(sheet_(p,s*mix(1.012,.965,v),PP.opened(w,T),yaw=i*2.4,F=F,crisp=1-v,fade=1. if w=='smallest' else float(ss(a-.45,a-.15,T))))   # its folds go smooth, and the painter's lantern grows out over it
    return o
_five=star.five
def five_(T):
    """star.py lets a lantern swell out of nothing; here it is a sheet of paper first, and the painter's lantern takes its place when it is open"""
    o=_five(T)
    if T<star.LET:o['there']=np.array([1. if T>PP.OPEN[w][1]+.08 else 0. for w in PP.WHO5])
    return o
star.five=five_
_HI=((-.70,-.52,3.3),(.80,-.16,4.6),(.62,.66,9.5),(-.86,.34,6.6),(-.34,.74,13.))                    # where they are in the picture (-1..1 each way) and how deep under the lens, at 160.9
def high_(T):
    e0,a0,f0=star.lens(160.9);e=star.lens(T)[0];F_=PP.hat(a0-e0);R=PP.hat(np.cross(F_,[0,1.,0]));U=np.cross(R,F_);n=math.tan(math.radians(f0)/2);i=np.arange(5);w=np.stack([np.sin(T*.5+i*1.9),0*i,np.cos(T*.43+i*1.3)],1)*.12
    return np.array([e+R*(x*n*d*16/9)+U*(y*n*d)+F_*d for x,y,d in _HI])+w+np.outer(.55+.12*np.sin(i*2.),[0,-1,0])*(T-160.9)
# ---------------------------------------------------------------- 6  counting boots
for _i,(_t,_p) in enumerate(((64.46,(.40,1.03)),(64.79,(.62,1.03)),(65.09,(.18,1.03)),(65.21,(.80,1.03)),(65.41,(.48,1.03)),(65.72,(.05,1.03)),(66.06,(.66,1.03)),(66.41,(.30,1.03)),(66.66,(.55,1.03)))):_j=int(np.argmin(np.abs(RAIN[:,0]-_t)));RAIN[_j,3:5]=PP.inside((_p[0],0,_p[1]))[[0,2]]
DROPS=[(t,*RAIN[int(np.argmin(np.abs(RAIN[:,0]-t))),3:5],.011+.006*(i%3)) for i,t in enumerate((64.46,64.79,65.09,65.41,65.72,66.06,66.41))]+[(69.77,*PP.inside((.56,0,1.06))[[0,2]],.014),(79.88,*PP.inside((-.52,0,1.20))[[0,2]],.016)]
star.GUIDE[:]=[(t,V(*(PP.inside((x,-.012,z)))*[1,0,1]+[0,-.012,0])) for t,x,z in((79.16,-.66,1.62),(79.53,-.46,1.72),(79.66,-.22,1.66),(80.06,.06,1.50),(80.23,.40,1.30))]
star.GUIDE+=[(t,V(p[1],-.012,p[2])) for t,p in zip((95.63,95.89,96.17,96.51,96.65),[r for r in PP.STEPS if 95.9<r[0]<97.4])]                        # each where the next boot comes down
_own=lambda *k:star._path([(t,PP.inside(e),PP.inside(a),f) for t,e,a,f in k])
WAY[5]=_own((63.8,(-.15,.125,2.95),(.42,.205,.9),25),(64.46,(-.15,.125,2.95),(.42,.205,.9),25),(71.,(-.22,.125,2.95),(.36,.205,.9),25),(74.6,(-1.10,.125,2.95),(-.46,.19,.9),22),(77.,(-1.38,.115,2.95),(-.72,.118,1.3),18.5),(82.95,(-1.40,.115,2.90),(-.68,.118,1.3),18.5))
def _drip(T):
    for t,x,z,a in DROPS:
        if t-.30<T<t+2.2:yield wet.drop_impact(T,t,x,z,size=a,seed=int(t*100)%97)
@act(6,melt=.5)
def boots(T):
    cam,e,a,f=eye_(5,T,.12);fo=float(keys((64,2.05),(70.4,2.0),(71.4,2.0),(77,1.75),(79.0,1.75),(80.6,2.6),(82.9,4.5))(T)[0]);t=PP.standing(T);B,Q=PP.boots(T);q=dict(cam=cam,focus=fo,K=16.,truck=t,bodies=B)
    return lay(q,T,film,close=True,things=list(_drip(T)),steps=[r for w in PP.BOOTS for r in _falls(PP.BOOTS[w],T)])
def _falls(tr,T,hard=.9):
    if hasattr(tr,'ft'):return [(t,p[0],p[1],hard) for j in 'LR' for _,t,p,_ in tr.ft[j][1:] if T-1.8<t<T]
    return [(t,p[0],p[2],hard) for j in 'LR' for t,p,_ in tr.f[j][1:] if T-1.8<t<T and p[1]<.02]
# ---------------------------------------------------------------- 7  four look up, one looks down
WAY[6]=ways((82.95,(-4.12,.92,-11.25),(-4.08,1.02,-15.),36.5),(88.6,(-4.0,.98,-10.8),(-3.95,1.14,-15.),38),(94.11,(-2.2,1.25,-9.0),(-1.55,1.62,-16.),47))
@act(7)
def row(T):
    cam,e,a,f=eye_(6,T);B,Q=PP.row(T);return lay(dict(cam=cam,focus=float(np.linalg.norm(e-V(-3.6,1,-15))),K=20.,bodies=B),T,film,steps=_falls(PP.SMALL,T,.7))
# ---------------------------------------------------------------- 8  stepping stones
@act(8)
def stones(T):
    cam,e,a,f=eye_(7,T,.45*float(ss(98.3,97.6,T)));B,Q=PP.stones(T);return lay(dict(cam=cam,focus=float(np.linalg.norm(e-Q['smallest'].at)),K=14.,bodies=B),T,film,steps=_falls(PP.SMALL,T,.8))
# ---------------------------------------------------------------- 9  hello
WAY[8]=ways((99.24,(4.98,.20,-17.63),(3.74,.300,-16.93),38),(103.,(4.95,.15,-17.62),(3.74,.290,-16.93),37),(106.8,(4.90,.10,-17.585),(3.74,.275,-16.93),35),(110.,(4.82,.36,-17.51),(3.74,.52,-16.93),34),(111.49,(4.81,.37,-17.50),(3.74,.53,-16.93),34))
HANDDROPS=((108.67,.012),(109.19,.010),(109.95,.011),(110.45,.008))
@act(9)
def hello(T):
    cam,e,a,f=eye_(8,T,.25);B,Q=PP.hello(T);S_=star.star(T)['at'];d0,d1=np.linalg.norm(e-S_),np.linalg.norm(e-Q['smallest'].world(Q['smallest'].p['eyes']));fo=float(mix(d0,d1,PP.to(T,100.9,102.4)*(1-.75*PP.to(T,102.9,103.6)*PP.to(T,108.4,107.2))));q=dict(cam=cam,focus=fo,K=13.,bodies=B);g=[wet.drop_impact(T,t,S_[0]+.02*math.sin(t*7),S_[2]+.03*math.cos(t*5),size=a_,seed=int(t*10)%89) for t,a_ in HANDDROPS if t-.35<T<t+2]
    return lay(q,T,film,close=True,things=g,steps=[(103.33,S_[0]-.02,S_[2]-.01,.5),(104.85,S_[0]-.03,S_[2]+.04,.6),(107.41,S_[0],S_[2],.8)])
# ---------------------------------------------------------------- 10 and 11  they come down to this height; the first lantern.  one take, no cut at 115.59
_T10=[(111.49,(5.86,.42,-16.62),(3.60,.60,-16.84),40),(113.6,(5.98,.47,-16.70),(3.58,.62,-16.84),41),(115.59,(6.20,.58,-16.85),(3.55,.66,-16.83),41),(119.,(6.32,.74,-17.02),(3.54,.72,-16.83),41),(131.,(6.18,.84,-17.22),(3.53,.75,-16.84),41),(134.,(6.18,.84,-17.22),(3.53,.75,-16.84),41),(136.09,(6.30,.86,-17.28),(3.53,.77,-16.84),41)];WAY[9]=WAY[10]=ways(*_T10)
def light_(T,j):
    cam,e,a,f=eye_(j,T,.35*float(ss(131.05,130.4,T)+ss(134.,134.8,T)));B,Q=PP.together(T);S_=star.star(T)['at'] if T<star.BURN else star.five(T)['pos'][0];q=dict(cam=cam,focus=float(np.linalg.norm(e-S_))+.12,K=20.,bodies=B+papers(T,Q));u=star.sees(T);d=PP.dim(T);q.update(gsky=u['gsky']*(1-.34*d),gstar=u['gstar']*(1-.25*d),expo=u['expo']-.45*d);return lay(q,T,film,steps=[r for w in PP.ARRIVE for r in _falls(PP.ARRIVE[w],T)])
@act(10)
def gather(T):return light_(T,9)
@act(11)
def first(T):return light_(T,10)
# ---------------------------------------------------------------- 12  then theirs
@act(12)
def theirs(T):
    cam,e,a,f=eye_(11,T);B,Q=PP.together(T);return lay(dict(cam=cam,focus=2.95,K=20.,bodies=B+papers(T,Q)),T,film)
# ---------------------------------------------------------------- 13  five go up, five go down
@act(13)
def letgo(T):
    cam,e,a,f=eye_(12,T);B,Q=PP.together(T);return lay(dict(cam=cam,focus=3.2,K=14.,bodies=B),T,film)
# ---------------------------------------------------------------- 14  more than they brought
@act(14)
def more_(T):
    cam,e,a,f=eye_(13,T);B,Q=PP.around(T);return lay(dict(cam=cam,focus=6.,K=10.,bodies=B),T,film)
# ---------------------------------------------------------------- 15  the ring of a fallen star
@act(15)
def rings_(T):
    cam,e,a,f=eye_(14,T);B,Q=PP.above(T);q=lay(dict(cam=cam,focus=120.,K=11.,bodies=B),T,film,contact=False)
    i=np.arange(5);x=lantern_rows(high_(T),yaw=i*2.4+.06*T,tilt=(.05*np.sin(T*.8+i*1.7),.05*np.sin(T*.67+i*2.9)),size=star.SIZE5*1.55,fire=1.0,flick=np.sin(T*9+i*1.7)*.5,seed=i*.618%1,tint=star.TINT5,up=(.010,.009,.026),fade=1.,side=1.);q['A']=np.concatenate([q['A'],x]);q['Ad']=np.full(len(q['A']),-1);p_=high_(T)+[0,.2,0];q['parts']=np.concatenate([q['parts']]+[np.concatenate([p_,p_+[0,1e-3,0],np.full((5,1),r_),np.tile([[l_,.50*l_,.17*l_]],(5,1)),np.zeros((5,1))],1) for r_,l_ in((.30,.065),(.75,.014))]);return q      # their own five were the first to rise: up here they float beside us
# ---------------------------------------------------------------- 16  everything goes home
@act(16)
def home(T):
    cam,e,a,f=eye_(15,T,.5*float(ss(180.9,177,T)));B,Q=PP.home(T);q=dict(cam=cam,focus=40.,K=8.)
    if B:q['bodies']=B
    return more.settle(lay(q,T,film),T,180.9,184.4,things=(182.6,184.4))
if __name__=='__main__':film.main()
