"""THE STAR FROM VERY CLOSE: it is a whole galaxy, a hand wide.   T is always the second of "Still Water"
     g=Galaxy()                                   once;   g.sheets(T,wave) three pictures of it, one above the other, as light (dots x dots x 3), radius R=1 is at EDGE of the half width
     in_water(B,q,c,at,T,size,sheets,...)         lies in the lake: every look is bent by the water that is really there (q['G']), so it trembles with every ring
     in_drop(B,c,at,r,T,size,sheets,...)          floats in a drop of water, seen through the round lens of the drop
     net(B,q,c,at,T,...)                          the moving net of light it throws on the salt
     drop(T,at,r,foot)                            the drop itself: a body of clear water that rises out of the lake on a neck, comes loose, trembles, floats
   every second can be drawn at once, nothing remembers the picture before"""
import math,numpy as np,cv2,bodies
from star import on,_plane,F32,TAU,V,ss,mix,smooth
from scipy.special import j0
EDGE=.80;N_=640
class Galaxy:
    """every point runs on its own oval way round the middle; the ovals lie a little turned against one another, and where they come close together one sees the arms.  so it can turn for ever without winding up"""
    def __init__(s,n=52000,seed=2027):
        g=np.random.default_rng(seed);u=g.random(n);a=np.where(g.random(n)<.24,.012+.20*g.random(n)**1.3,np.clip(-.30*np.log(1-u*.965),.02,1.02));s.a=a;s.f0=g.uniform(0,TAU,n);s.w=.30/(a+.16);s.tw=4.15*np.log((a+.10)/.10)                          # how far each oval is turned
        s.e=1-.30*ss(.05,.30,a)*ss(1.1,.75,a);s.h=np.where(a<.2,g.normal(size=n)*.55,g.normal(size=n)*.33);s.lay=np.digitize(s.h,[-.22,.22]);s.jx=g.normal(size=(n,2))*(.006+.020*a[:,None])
        b=.10+g.random(n)**-.55*.10;b=np.minimum(b,2.6);warm=ss(.36,.04,a)[:,None];k=g.random((n,1));col=mix(np.array([[.50,.66,1.35]]),np.array([[.86,.80,1.18]]),k);col=np.where(g.random((n,1))<.10,np.array([[1.25,.62,.80]]),col);col=mix(col,np.array([[1.25,.98,.70]]),warm);s.col=(col*b[:,None]*(.55+.8*warm)).astype(F32)
        m=n//30;s.big=np.zeros(n,bool);s.big[:m]=True;s.col[:m]*=6.*(.4+g.random((m,1))**2);s.ph=g.uniform(0,TAU,n)
        # rose clouds that sit in the arms, where stars are born
        k=150;q=g.choice(np.nonzero((a>.22)&(a<.86))[0],k,replace=False);s.knot=q;s.kc=mix(np.array([[1.30,.30,.62]]),np.array([[.62,.36,1.35]]),(g.random((k,1))<.45)*1.)*(.5+g.random((k,1)));s.kr=g.uniform(1.0,2.6,k)
    def where(s,T,i=slice(None)):
        a,f=s.a[i],s.f0[i]+s.w[i]*T*.62;x,y=a*np.cos(f),a*s.e[i]*np.sin(f);t=s.tw[i]-.085*T;c,q=np.cos(t),np.sin(t);return np.stack([x*c-y*q,x*q+y*c],1)+s.jx[i]
    def sheets(s,T,wave=None,open_=1.,n=N_):
        """wave(r): how much brighter every ring r of it is now.  open_ 0..1: how far it has unfolded"""
        p=s.where(T+6.*(1-open_)**2);r=np.hypot(p[:,0],p[:,1]);l=(1+.35*np.sin(T*2.2+s.ph)*s.big)*ss(1.04,.80,s.a)
        if wave is not None:l=l*wave(r)
        if open_<1:l=l*ss(0,.25,open_*1.25-s.a)
        k=n/2*EDGE;x,y=p[:,0]*k+n/2,p[:,1]*k+n/2;o=[]
        # where the stars stand close there is dust and shine between them
        c4=n//4;d=np.zeros(c4*c4*3);j=(np.clip(y/4,0,c4-1).astype(int)*c4+np.clip(x/4,0,c4-1).astype(int))
        d=np.stack([np.bincount(j,(s.col[:,q]*l*(~s.big)),c4*c4) for q in range(3)],-1).reshape(c4,c4,3).astype(F32);q=n/640;h1=cv2.GaussianBlur(d,(0,0),1.3*q);h2=cv2.GaussianBlur(d,(0,0),4.5*q)
        kn=np.zeros((c4,c4,3),F32);w=s.where(T+6.*(1-open_)**2,s.knot);lk=l[s.knot]
        jj=np.clip((w[:,1]*k+n/2)/4,0,c4-1).astype(int)*c4+np.clip((w[:,0]*k+n/2)/4,0,c4-1).astype(int);kn=np.stack([np.bincount(jj,s.kc[:,q_]*lk,c4*c4) for q_ in range(3)],-1).reshape(c4,c4,3).astype(F32);kn=cv2.GaussianBlur(kn,(0,0),1.7*q)*11*q*q
        # dark lanes on the inner side of the arms
        lane=self_lane(T+6.*(1-open_)**2,c4)
        haze=cv2.resize((h1*.030+h2*.055)*lane[...,None]+kn*.10*lane[...,None],(n,n),interpolation=cv2.INTER_CUBIC);haze=np.maximum(haze,0);l_=haze.mean(2);l_=l_+cv2.GaussianBlur(l_,(0,0),14*q);calm=(1.9/(1+(l_/.16)**1.0)).astype(F32)                                 # the eye closes a little where it is brightest: the arms are to be seen beside the heart
        for z in range(3):
            i=s.lay==z;xi,yi=x[i]-.5,y[i]-.5;x0,y0=np.floor(xi).astype(int),np.floor(yi).astype(int);fx,fy=xi-x0,yi-y0;ok=(x0>0)&(x0<n-2)&(y0>0)&(y0<n-2);im=np.zeros((n*n,3))
            C_=s.col[i]*l[i][:,None]
            for dx,dy,w_ in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
                jx=(y0+dy)*n+x0+dx
                for ch in range(3):im[:,ch]+=np.bincount(jx[ok],(C_[:,ch]*w_)[ok],n*n)
            im=im.reshape(n,n,3).astype(F32);im=cv2.GaussianBlur(im,(0,0),.62*q)*.80;o.append((im+haze*(.15 if z==0 else .55 if z==1 else .30))*calm[...,None])
        return o
_LN={}
def self_lane(T,n):
    """how much light the dust lets through: a dark thread along the inner side of each arm"""
    y,x=(np.mgrid[0:n,0:n]+.5)/n*2-1;x,y=x/EDGE,y/EDGE;r=np.hypot(x,y)+1e-6;a=np.arctan2(y,x)-(4.15*np.log((r+.10)/.10)-.085*T);lane=np.exp(-((np.mod(a+.62,math.pi)-math.pi/2)/.20)**2);w=.5+.5*np.sin(a*9+r*31)*np.sin(r*47-a*5);return (1-.62*lane*(.55+.45*w)*ss(.05,.18,r)*ss(1.05,.6,r)).astype(F32)
def _map(tex,x,z,size,yaw=0.):
    """light of a sheet at places (x,z) metres from its middle; size: metres from the middle to its edge"""
    n=tex.shape[0];k=n/2*EDGE/size;c,s=math.cos(yaw),math.sin(yaw);return cv2.remap(tex,((x*c-z*s)*k+n/2-.5).astype(F32),((x*s+z*c)*k+n/2-.5).astype(F32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def _window(c,h,w,at,R,more=1.):
    sx,sy,z,_=on(c,np.array([[at[0]+R*math.cos(a),at[1],at[2]+R*math.sin(a)] for a in np.linspace(0,TAU,24)]))
    if (z<.05).any():return 0,w,0,h
    return max(0,int(sx.min())-8),min(w,int(sx.max())+9),max(0,int(sy.min())-8),min(h,int(sy.max())+9)
def in_water(B,q,c,at,T,size,sheets,light=1.,deep=(.030,.020,.010),yaw=.4,veil=.35):
    """sheets: from the lowest to the highest"""
    h,w=B.shape[:2];x0,x1,y0,y1=_window(c,h,w,(at[0],0,at[2]),size/EDGE*1.15)
    if x1<=x0 or y1<=y0:return
    for tex,d in zip(sheets,deep):
        X,Z_,t,cs=_plane(c,h,w,x0,x1,y0,y1,q,d);F_=veil+(1-veil)*np.clip(1-cs,0,1)**4;B[y0:y1,x0:x1]+=_map(tex,X-at[0],Z_-at[2],size,yaw)*((1-F_)*light*(cs>1e-4))[...,None].astype(F32)
_NT=None
def _nets(T,n=512,pace=1.):
    """a net of light: rays that a few long waves gather into bright threads.  a picture that repeats at its edges"""
    global _NT
    if _NT is None:g=np.random.default_rng(8);k=[(a,b) for a in range(-6,7) for b in range(0,7) if 2.<math.hypot(a,b)<6.6 and (b>0 or a>0)];g.shuffle(k);k=np.array(k[:26],float);_NT=(k,g.uniform(0,TAU,len(k)),np.sqrt(np.hypot(*k.T))*1.15,(.0105/np.hypot(*k.T)**1.35)*g.uniform(.7,1.3,len(k)))
    k,p,w,am=_NT;m=n//4;y,x=np.mgrid[0:m,0:m]/m;hx=hy=0.;hxx=hyy=hxy=0.
    for (a,b),ph,o,A in zip(k,p,w,am):
        f=TAU*(a*x+b*y)+ph-o*T*pace;s,c_=np.sin(f)*A,np.cos(f)*A;hxx=hxx-c_*(TAU*a)**2;hyy=hyy-c_*(TAU*b)**2;hxy=hxy-c_*TAU*TAU*a*b
    return hxx.astype(F32),hyy.astype(F32),hxy.astype(F32)
def net_picture(T,n=512,focus=1.,pace=1.):
    a,b,c=[cv2.resize(np.pad(v,2,mode='wrap'),(n+n//32,)*2,interpolation=cv2.INTER_CUBIC)[n//64:n//64+n,n//64:n//64+n] for v in _nets(T,n,pace)];J=np.abs((1+focus*a)*(1+focus*b)-(focus*c)**2);p=np.minimum(1/(J+.09),7.).astype(F32);k=n//32;p=np.pad(p,k,mode='wrap');p=.45*cv2.GaussianBlur(p,(0,0),n/512*1.6)+.40*cv2.GaussianBlur(p,(0,0),n/512*5.)+.30*cv2.GaussianBlur(p,(0,0),n/512*13.);return p[k:-k,k:-k]
def net(B,q,c,at,T,power,col,reach=.9,cell=.42,focus=1.,dim=.45,run=None,up=.05,pace=1.):
    """the net on the salt round a light at at: brightest under it, gone at reach metres.  run: only as far as this it has come yet"""
    h,w=B.shape[:2];x0,x1,y0,y1=_window(c,h,w,(at[0],0,at[2]),reach)
    if x1<=x0 or y1<=y0 or power<=0:return
    X,Z_,t,cs=_plane(c,h,w,x0,x1,y0,y1,q,.020);dx,dz=X-at[0],Z_-at[2];r=np.sqrt(dx*dx+dz*dz)+1e-6;n=512;P_=net_picture(T,n,focus,pace)
    # seen from the light the threads lie further apart the further out they are
    s=np.log1p(r/.10)*.10/r/cell*1.9+.35/cell;fp=t/c.f*n*s/np.maximum(cs,.05);u,v=((dx*s)%1)*n,((dz*s)%1)*n;g=cv2.remap(P_,u.astype(F32),v.astype(F32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);g=1+(g-1)*np.clip(1.6-fp/6.,0,1)
    I=(np.maximum(g,0)-.80).clip(0)**1.5*(up*up/(r*r+up*up))**.55*ss(reach,reach*.25,r)
    if run is not None:I=I*ss(run,run*.80,r)
    I=I*(1-(dim+(1-dim)*np.clip(1-cs,0,1)**4))*(cs>1e-4)*power;al,gx,gz=salt(q,X,Z_);rel=np.clip(1-(gx*dx+gz*dz)/r*1.2,.3,1.8);B[y0:y1,x0:x1]+=(I*al*rel)[...,None].astype(F32)*np.asarray(col,F32)
def salt(q,X,Z_):
    """how white the salt is at a place, and which way it leans"""
    from star import _salt
    M=_salt();n=M.shape[0];g=cv2.remap(M,((X/20*n-.5)%(n-1.01)).astype(F32),((Z_/20*n-.5)%(n-1.01)).astype(F32),cv2.INTER_LINEAR);return g[...,0],g[...,1]*.8,g[...,2]*.8
# ================================================================ the drop
def _solve(ys,F):
    """for every height the widest place where the shape F(r,y)<0 ends"""
    r=np.linspace(0,.40,900);f=F(r[None],ys[:,None])<0;j=np.where(f.any(1),f.shape[1]-1-np.argmax(f[:,::-1],1),0);j1=np.minimum(j+1,len(r)-1);lo,hi=r[j],r[j1]
    for _ in range(9):m=(lo+hi)/2;k=F(m,ys)<0;lo,hi=np.where(k,m,lo),np.where(k,hi,m)
    return np.where(f.any(1),(lo+hi)/2,0.)
def _smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def _turned(y,r,n=128,wob=None):
    """a body from its outline, bottom to top"""
    a=np.arange(n)*TAU/n;R=r[:,None]*np.ones(n)
    if wob is not None:R=R*wob(y[:,None],a[None])
    X=np.stack([R*np.cos(a),np.repeat(y[:,None],n,1),R*np.sin(a)],-1).reshape(-1,3);m=len(y);i=np.arange(m-1)[:,None]*n+np.arange(n);j=np.arange(m-1)[:,None]*n+(np.arange(n)+1)%n;I=np.stack([i,i+n,j,j,i+n,j+n],-1).reshape(-1,3)
    c0,c1=len(X),len(X)+1;X=np.concatenate([X,[[0,y[0],0],[0,y[-1],0]]]);k=np.arange(n);k1=(k+1)%n;I=np.concatenate([I,np.stack([np.full(n,c0),k,k1],1),np.stack([np.full(n,c1),(m-1)*n+k1,(m-1)*n+k],1)]);return X,I
def drop(T,at,r,t0=106.06,t1=108.67,fade=1.):
    """the lake lets go of a drop.  at: the middle of the drop now;  r its radius;  t0 the water begins to swell, t1 the neck tears.  gives bodies"""
    h=float(at[1]);u=T-t1;ys0=-.012;tr=.020*math.exp(-max(u,0)/.55)*math.sin(u*TAU/.44+math.pi/2*0) if u>0 else 0.;ph=T*1.9
    sx,sy=1-tr*.8+.008*math.sin(ph),1+tr*1.6-.012*math.sin(ph);o=[]
    wob=lambda y,a:1+.006*np.sin(2*a+T*1.3)*np.sin((y-h)/r*1.5+.7)+.004*np.sin(3*a-T*1.7)
    ball=lambda q,y:np.sqrt((q/sx)**2+((y-h)/sy)**2)-r
    if u<=0:
        far=max(h/r,0.);neck=r*float(np.interp(far,[0,.8,1.4,2.,2.6,3.2],[1.0,.95,.70,.44,.25,.05]));k=r*float(np.interp(far,[0,1,2,3.2],[.55,.60,.55,.25]))
        over=lambda y:np.maximum(y-(h-.55*r),0);foot=lambda q,y:q-(neck+(r*1.75)*np.exp(-np.maximum(y,0)/(r*(.12+.13*far)))*float(ss(-.4,.8,far)))+over(y)**2/(r*.32)
        F=lambda q,y:_smin(ball(q,y),foot(q,y),k)
        top=h+r*sy+.02;ys=np.concatenate([np.linspace(ys0,.02,40)[:-1],np.linspace(.02,top,170)]) if top>.03 else np.linspace(ys0,max(top,.004),120);R=_solve(ys,F);ok=np.nonzero(R>1e-4)[0]
        if len(ok)<4 or ys[ok[-1]]<.0015:return []
        ys,R=ys[:ok[-1]+1],R[:ok[-1]+1];y1=ys[-1];ys=np.r_[ys[:-1],y1-.00005];o.append(_turned(ys,np.maximum(R,.0004),wob=wob))
    else:
        th=np.linspace(-math.pi/2,math.pi/2,120);tail=1.35*math.exp(-u/.13);y=np.sin(th);q=np.cos(th);y=np.where(y<0,y*(1+tail*np.exp(-(q/.34)**2)),y);ys=h+y*r*sy;R=np.maximum(q*r*sx,.0004);ys=ys+np.arange(120)*1e-7;o.append(_turned(ys,R,wob=wob))
        a=math.exp(-u/.16)*(h-r)*.75                                                              # what stays behind sinks back into the lake
        if a>.003:ys=np.linspace(ys0,a,80);v=np.clip(ys/a,0,1);R=np.where(ys<0,r*1.7,r*1.55*np.exp(-np.maximum(ys,0)/(r*.42))*(1-v**6)**.5+.0004);o.append(_turned(ys,np.maximum(R,.0004)))
    B=[]
    for X,I in o:
        N=bodies.normals(X,I);W=np.zeros((len(X),14),F32);W[:,:3]=X+[at[0],0,at[2]];W[:,3:6]=N;W[:,6:9]=1;W[:,10]=ss(-.0005,.012,X[:,1]) if u<=0 or X[:,1].min()<0 else 1.;B.append(bodies.clear(W,I,most=9,fade=fade))
    return B
def puddle(T,at,r,t,run=.42):
    """the drop touches paper: it sinks into itself, becomes a flat clear lens and is gone"""
    u=(T-t)/run
    if not 0<=u<1.6:return []
    k=float(ss(0,1,u));th=np.linspace(-math.pi/2,math.pi/2,90);sq=r*(1-.90*k);R=np.maximum(np.cos(th)*r*(1+.75*k),.0004);ys=np.sin(th)*sq+np.arange(90)*1e-7+at[1]-r+sq;X,I=_turned(ys,R);N=bodies.normals(X,I);W=np.zeros((len(X),14),F32);W[:,:3]=X+[at[0],0,at[2]];W[:,3:6]=N;W[:,6:9]=1;W[:,10]=1;return [bodies.clear(W,I,most=8,fade=float(ss(1.55,.7,u)))]
def in_drop(B,c,at,r,T,size,sheets,light=1.,tilt=(.55,.25),yaw=.4,ior=1.333,un=False):
    """the galaxy inside the drop, bent and enlarged by its round wall.  tilt: how it lies (radians towards us, sideways)"""
    h,w=B.shape[:2];sx,sy,z,D=on(c,at)
    if z<.08:return
    R=int(r*c.f/z*1.12)+3;x0,x1,y0,y1=max(0,int(sx)-R),min(w,int(sx)+R+1),max(0,int(sy)-R),min(h,int(sy)+R+1)
    if x1<=x0 or y1<=y0:return
    a=((np.arange(x0,x1)+.5-c.cx)/c.f)[None];b=((c.cy-np.arange(y0,y1)-.5)/c.f)[:,None];d=np.stack([getattr(c,'f'+k)+a*getattr(c,'r'+k)+b*getattr(c,'u'+k) for k in 'xyz'],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);e=(np.array([c.px,c.py,c.pz])-at)/r
    bb=d@e;q=bb*bb-(e@e-1);hit=q>0;t=-bb-np.sqrt(np.maximum(q,0));p=e+d*t[...,None];ci=np.clip(-(p*d).sum(-1),0,1);k=1/ior;kk=k*ci-np.sqrt(1-k*k*(1-ci*ci));g=d*k+p*kk[...,None]
    wy=(at[1]+r*p[...,1])*(-1 if un else 1);hit=hit*ss(-.001,.016,wy)                                                    # what is still under the lake is not seen through the drop
    n=np.array([math.sin(tilt[1]),math.cos(tilt[0])*math.cos(tilt[1]),math.sin(tilt[0])]);n/=np.linalg.norm(n);X_=np.cross(n,[0,0,1.]);X_/=np.linalg.norm(X_);Y_=np.cross(n,X_);gn=g@n;edge=np.clip((q)/.10,0,1)*(1-(1-ci)**5)
    for tex,dz in zip(sheets,(-.05,0.,.05)):
        s=(dz-(p@n))/np.where(np.abs(gn)<1e-3,1e-3,gn);f=p+g*s[...,None];ins=(s>0)&((f*f).sum(-1)<1.);B[y0:y1,x0:x1]+=_map(tex,(f@X_)*r,(f@Y_)*r,size,yaw)*(hit*ins*edge*light)[...,None].astype(F32)
