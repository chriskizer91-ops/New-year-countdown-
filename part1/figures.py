"""PART 1, "the sky draws": the guests of the later parts, first seen as living figures of stars.   figures.npz holds their moving places (bake_figures.py made it out of the real models)
     H.into(q,guest(T,'whale',(95.63,95.89,...),at=(2,20),size=70))
   on every note one more piece of the animal comes together: a bright line runs along it, stars out of the whole neighbourhood gather behind that line and stay.  then it moves, slowly, as long as one looks
     at (az,el), size (degrees wide), roll (degrees), turn (-1 looks to the other side), dim: numbers or functions of T.   beat=(second,seconds a beat) or f(T): its wings, .5 is the end of the stroke down.   off=(a,b): the stars let go again"""
import os,numpy as np,heavens as H
from heavens import F32,ss,mix,look,frame
HERE=os.path.dirname(os.path.abspath(__file__));_D={}
LOOKS=dict(crane=dict(col=((1.,.93,.82),(.62,.80,1.25),(1.,.50,.42)),line=(1.,.96,.88)),turtle=dict(col=((.70,1.,.92),(.40,.72,1.2),(1.,.86,.50)),line=(.80,1.,.95)),umbrella=dict(col=((1.,.62,.86),(.60,.52,1.3),(1.,.82,.60)),line=(1.,.82,.96)),whale=dict(col=((.72,.88,1.22),(.45,.60,1.30),(1.,.84,.62)),line=(.86,.95,1.2)))
def _load(n):
    if n in _D:return _D[n]
    z=np.load(HERE+'/figures.npz');o=z[n].astype(F32);b=z[n+'_b'].astype(F32);g=np.random.default_rng(7);r=o[0];N=len(b)
    if n=='umbrella':u=-r[:,1]
    elif n=='whale':u=-r[:,0]+.055*np.random.default_rng(8).normal(size=N)                                                                # from her mouth on the right to her tail
    elif n=='turtle':h=np.array([r[:,0].min(),r[:,1].max()]);u=np.hypot(r[:,0]-h[0]*.62,(r[:,1]-h[1]*.62))
    else:h=r[np.argmax(r[:,0]-r[:,1])][:2];u=np.hypot(r[:,0]-h[0],r[:,1]-h[1])
    u=np.argsort(np.argsort(u))/N if n!='umbrella' else (u-u.min())/np.ptp(u);x=g.random(N);m=.30*(1-x)**-.42;m=np.minimum(m,3.2)                    # many small stars, few great ones
    a=g.uniform(0,2*np.pi,N);R=g.gamma(2.,.30,N);far=np.stack([np.cos(a),np.sin(a)*.8],1)*R[:,None];_D[n]=dict(o=o,b=b,u=u.astype(F32),m=m,far=far,w=g.uniform(1.2,4.5,N),p=g.uniform(0,6.28,N),c=g.choice(3,N,p=(.58,.30,.12)))
    if n=='whale':m[9500:]=np.clip(m[9500:]*1.25,.55,1.7);c=_D[n]['c'];c[9500:]=c[9500:]%2;m[-5:]=3.2;c[-5:]=2                                    # her drawn lines, and the light in her eye
    return _D[n]
class guest(H.Piece):
    def __init__(s,T,name,ts,at=(0,20),size=40.,roll=0.,turn=1,dim=1.,beat=(0.,4.),light=1.,off=None,gather=1.25,run=.42,amp=1.):
        f=lambda x:x(T) if callable(x) else x
        s.T,s.ts=T,np.asarray(ts,float);s.on=T>s.ts[0]-gather-.3 and (off is None or T<off[1]+.8)
        if not s.on:return
        D=_load(name);L=LOOKS[name];o=D['o'];M=len(o);x=(float(np.ravel(beat(T))[0]) if callable(beat) else (T-beat[0])/beat[1])%1*M;i=int(x);t=x-i;p=[o[(i+j)%M] for j in(-1,0,1,2)];q=p[1]+.5*t*(p[2]-p[0]+t*(2*p[0]-5*p[1]+4*p[2]-p[3]+t*(3*(p[1]-p[2])+p[3]-p[0])))        # smooth through the sixteen moments
        if amp!=1:q=o.mean(0)+(q-o.mean(0))*amp
        n=len(s.ts);k=np.minimum((D['u']*n).astype(int),n-1);loc=D['u']*n-k;t_=s.ts[k]+loc*run+.34*(D['p']/6.28)**2.2;a=np.clip((T-t_+gather)/gather,0,1);come=a*a*a*(a*(a*6-15)+10);age=T-t_                                           # when the line reaches each star
        out=0*come
        if off is not None:e=np.clip((T-off[0]-.35*D['u'])/(off[1]-off[0]),0,1);out=e*e*(3-2*e)
        away=(1-come)+out*.55;xy=q[:,:2]*[turn,1]+D['far']*away[:,None];rim=q[:,2]
        new=np.exp(-np.maximum(age,0)/.16)*(age>=0);old=np.exp(-np.maximum(age,0)/.9)*(age>=0);tw=1+.28*np.sin(T*D['w']+D['p'])
        I=D['m']*(.26+1.35*rim)*tw*(np.where(age<0,.10*come**2+.03*ss(0,.3,a),1.)+.85*new+.55*old)*(1-out)**1.5*f(dim)*light
        s.xy,s.I=xy*f(size)/2,I;s.c=np.asarray(L['col'])[D['c']];s.c=mix(s.c,np.asarray(L['line']),np.clip(new,0,1)[:,None]);s.m=D['m'];s.f=(f(at),f(roll));s.new=new
    def paint(s,k):
        if not s.on:return
        c=look(*s.f[0]);r,u=frame(c,s.f[1]);x=np.tan(np.radians(s.xy));d=c+x[:,:1]*r+x[:,1:]*u;d/=np.linalg.norm(d,axis=1,keepdims=True);v=s.I>.012
        if v.any():
            k.points(d[v],s.c[v]*(s.I[v]*.050)[:,None],.62+.20*np.minimum(s.m[v],2))
            b=v&((s.m>1.15)|(s.new>.25))
            if b.any():k.points(d[b],s.c[b]*(np.minimum(s.I[b],3.)*.0036)[:,None],4.0)
