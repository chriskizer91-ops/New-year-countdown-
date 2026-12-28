"""the seven of the choir on the sculptor's table: seven different characters, each sculpted by itself and baked into frogs.npz.
   python3 sculpt_frogs.py [red orange ...] [h=.0045]     one unit long, sits on y=0, looks towards +z, x to the right"""
import sys,os,time,numpy as np;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from clay import *
from sculpt import rx,ry,rz,both,cells
from sculpt_salt import tidy
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));lerp=lambda a,b,t:a+(b-a)*t;c3=lambda *v:np.array(v,float)
#        body: half width, height, length, lean | head: half width, height, length, its place y | snout w h l | eye: radius, x y z | mouth: height, how much it smiles, how far round (degrees), how it bends | warts, limbs, toes, pads, cheeks | throat: radius
BASE=dict(b=(.245,.190,.375,26),h=(.240,.150,.240,.430),s=(.170,.095,.150),e=(.078,.160,.560,.200),m=(.392,.040,104,2.2),wart=.3,lim=1.,toe=1.,pad=1.,cheek=.3,sac=.200)
WHO=dict(
 red   =dict(k=0,b=(.300,.215,.385,22),h=(.292,.150,.235,.415),s=(.235,.090,.150),e=(.069,.196,.530,.185),m=(.368,.056,90,2.4),wart=1.,lim=1.18,toe=.92,pad=1.05,cheek=.8,sac=.232),          # the old bass: broad, warts, heavy lids
 orange=dict(k=1,b=(.285,.225,.350,24),h=(.262,.166,.235,.430),s=(.185,.100,.135),e=(.080,.165,.572,.190),m=(.388,.086,102,1.9),wart=.35,lim=1.02,toe=.95,pad=1.05,cheek=1.,sac=.212),        # the merry fat one
 green =dict(k=2,b=(.222,.178,.375,30),h=(.236,.142,.240,.440),s=(.165,.090,.155),e=(.090,.164,.578,.200),m=(.395,.062,104,2.2),wart=.0,lim=.92,toe=1.12,pad=1.2,cheek=.35,sac=.196),          # the tree frog, all eyes
 teal  =dict(k=3,b=(.198,.165,.395,33),h=(.212,.130,.225,.455),s=(.150,.085,.130),e=(.086,.146,.605,.185),m=(.418,.034,84,2.0),wart=.15,lim=.84,toe=1.20,pad=1.0,cheek=.1,sac=.182),            # the thin shy one, eyes on hills
 violet=dict(k=6,b=(.232,.180,.390,29),h=(.232,.138,.262,.440),s=(.138,.080,.215),e=(.080,.160,.560,.185),m=(.395,.050,104,2.4),wart=.0,lim=.95,toe=1.10,pad=1.0,cheek=.2,sac=.202),            # the singer: long face, dreamy
 rose  =dict(k=7,b=(.300,.250,.330,14),h=(.272,.165,.215,.405),s=(.180,.100,.110),e=(.080,.158,.535,.195),m=(.368,.056,74,1.8),wart=.2,lim=.92,toe=.70,pad=.95,cheek=.7,sac=.200),              # the round one, nearly a ball
 blue  =dict(k=4,b=(.212,.175,.300,24),h=(.262,.172,.225,.440),s=(.170,.100,.120),e=(.110,.166,.572,.180),m=(.382,.064,84,1.9),wart=.0,lim=.90,toe=.86,pad=1.25,cheek=.6,sac=.192))           # the smallest: a child, big head, enormous eyes
SKIN=dict(red=((.195,.027,.012),(.060,.008,.010),(.36,.19,.10),(.30,.10,.03)),orange=((.250,.096,.012),(.110,.028,.006),(.44,.31,.14),(.34,.22,.05)),green=((.042,.118,.020),(.012,.050,.012),(.40,.40,.24),(.34,.33,.09)),teal=((.008,.088,.070),(.004,.026,.030),(.30,.36,.30),(.10,.30,.22)),
 violet=((.075,.026,.135),(.026,.010,.060),(.34,.27,.34),(.30,.18,.40)),rose=((.165,.034,.070),(.080,.012,.032),(.42,.27,.27),(.40,.16,.18)),blue=((.010,.060,.155),(.004,.014,.050),(.30,.36,.42),(.05,.20,.34)))            # back, dark pattern, belly, light pattern
def frog(name,h=.0045):
    t0=time.time();w=dict(BASE);w.update(WHO[name]);F=Field((-.66,-.03,-.62),(.66,.80,.68),h);bw,bh,bl,ba=w['b'];hw,hh,hl,hy=w['h'];sw,sh,sl=w['s'];er,ex,ey,ez=w['e'];my,mc,ma,mp=w['m'];li,to,pa,ck=w['lim'],w['toe'],w['pad'],w['cheek'];k=.07
    F.add(ell((0,.075+bh,-.13),(bw,bh,bl),rx(ba)),k);F.add(ell((0,hy,.17),(hw,hh,hl),rx(8)),.10);F.add(ell((0,hy-.022,.20+sl*.62),(sw,sh,sl)),.08);F.add(ell((0,hy-.105,.19),(hw*.76,.110,.165)),.09)
    d0=lambda s:np.array([s*.62,.10,1.])/np.sqrt(.62**2+.01+1);ec=lambda s:c3(s*ex,ey,ez)
    F.add(both(lambda s:ell(ec(s)-d0(s)*er*.23,(er*1.16,er*1.14,er*1.16))),.055)                      # eye hills
    if ck:F.add(both(lambda s:ell((s*hw*.74,my-.030,.20),(.070+.03*ck,.060+.02*ck,.085))),.06)               # cheeks
    if name=='red':F.add(ell((0,.265,.215),(.205,.085,.150)),.06)                                              # a second chin
    # hind legs: one soft bow from the hip over the knee to the heel, no balls
    hip,knee,heel,ank=c3(.62*bw,.055+bh,-.36),c3(bw+.115,.205,-.045),c3(bw+.055,.060,-.350),c3(bw+.125,.024,-.110)
    F.add(both(lambda s:cap(hip*[s,1,1],lerp(hip,knee,.62)*[s,1,1]+[0,.018,0],.112*li,.086*li)),.08);F.add(both(lambda s:cap(lerp(hip,knee,.55)*[s,1,1]+[0,.016,0],knee*[s,1,1],.084*li,.044*li)),.07);F.add(both(lambda s:cap(knee*[s,1,1]+[0,-.012,-.012],lerp(knee,heel,.45)*[s,1,1],.046*li,.055*li)),.075);F.add(both(lambda s:cap(lerp(knee,heel,.40)*[s,1,1],heel*[s,1,1],.054*li,.034*li)),.035)
    F.add(both(lambda s:cap(heel*[s,1,1]-[0,.012,0],ank*[s,1,1],.036*li,.022*li)),.035)
    for a,l in((-16,.150),(10,.215),(36,.190),(64,.120)):                                                      # four long toes, with room between them
        def toe(s):
            d=np.array([s*np.sin(np.radians(a)),0,np.cos(np.radians(a))]);p=ank*[s,1,1];q=p+d*l*to*.5+[0,.006,0];e=p+d*l*to;return [cap(p,q,.0165*li,.0115),cap(q,e-[0,.010,0],.0115,.0095),ell(e-[0,.0125,0],(.0235*pa,.0105,.0235*pa))]
        F.add(both(toe),.014)
    # arms
    sho,elb,wri=c3(bw*.72,.300,.075),c3(bw+.052,.175,.130),c3(bw*.90,.040,.262);F.add(both(lambda s:cap(sho*[s,1,1],elb*[s,1,1],.066*li,.041*li)),.055);F.add(both(lambda s:cap(elb*[s,1,1],lerp(elb,wri,.5)*[s,1,1],.041*li,.042*li)),.03);F.add(both(lambda s:cap(lerp(elb,wri,.4)*[s,1,1],wri*[s,1,1],.042*li,.024*li)),.03)
    for a,l in((-38,.105),(6,.140),(50,.115)):
        def fin(s):
            d=np.array([s*np.sin(np.radians(a)),0,np.cos(np.radians(a))]);p=wri*[s,1,1]-[0,.012,0];e=p+d*l*to;return [cap(p,e-[0,.014,0],.0175*li,.0100),ell(e-[0,.0165,0],(.0245*pa,.0105,.0245*pa))]
        F.add(both(fin),.014)
    def on(y,z,most):                                                                                            # how far out the skin is at this height and depth
        x=np.linspace(.0,.46,460);v=F.at(np.stack([x,x*0+y,x*0+z],1));return min(float(x[int(np.argmax(v>0))]) if v[0]<0 and v.max()>0 else most,most)
    fo=[(on(hy+.070,.04,hw*.9)-.004,hy+.070,.04),(on(hy+.015,-.06,hw*.95)-.004,hy+.015,-.06),(on(.360,-.25,bw*.8)-.004,.360,-.25),(.12,.315,-.42)]
    F.add(both(lambda s:chain([(s*x,y,z) for x,y,z in fo],[.010,.013,.012,.006])),.035)           # the fold down the back
    dx=on(hy+.022,.060,hw*.98);F.add(both(lambda s:ell((s*(dx-.004),hy+.022,.060),(.011,.034,.034),rx(20))),.016)                              # ear drum
    Lp=[]                                                                                                        # the smile: a fine line with a soft lip over it
    def ring_at(a):r=np.radians(a);u=abs(a)/ma;return np.array([np.sin(r)*.98,0,np.cos(r)]),np.array([0,my+mc*u**mp-.006*np.exp(-((a)/12.)**2),.16])
    An=np.linspace(-ma,ma,90)
    for a in An:
        d,c=ring_at(a);p=np.array([c+d*t for t in np.linspace(.08,.52,260)]);v=F.at(p);j=int(np.argmax(v>0));Lp.append(p[j] if v.max()>0 else p[-1])
    Lp=np.array(Lp);rad=np.linalg.norm((Lp-c3(0,0,.16))[:,[0,2]],axis=1);m_=44                                   # the smile ends where the head ends: behind it the ray would find the arm
    while m_<88 and abs(rad[m_+1]-rad[m_])<.016 and abs(rad[88-m_]-rad[89-m_])<.016:m_+=1
    m_=m_ if m_==88 else m_-2;Lp,An=Lp[89-m_-(m_==88):m_+1+(m_==88)],An[89-m_-(m_==88):m_+1+(m_==88)];print(name,'mouth to',round(float(An[-1])),'of',ma,'degrees')
    n=len(Lp);F.add(chain(Lp+[0,.017,0],[.010*min(1,.3+min(i,n-1-i)/9) for i in range(n)]),.022);F.add(chain(Lp-[0,.018,0],[.007*min(1,.2+min(i,n-1-i)/9) for i in range(n)]),.022);
    from scipy.ndimage import gaussian_filter1d
    for i,a in enumerate(An):
        d,c=ring_at(a);p=np.array([c+d*t for t in np.linspace(.08,.56,320)]);v=F.at(p);j=np.nonzero(v<0)[0];q=p[min(j[-1]+1,len(p)-1)] if len(j) else Lp[i];Lp[i]=q if np.linalg.norm(q-Lp[i])<.04 else Lp[i]
    Lp=gaussian_filter1d(Lp,1.6,axis=0,mode='nearest');F.add(chain(Lp-c3(0,0,.001),[.0098*min(1,.35+min(i,n-1-i)/7) for i in range(n)]),.012,carve=True)
    F.add(both(lambda s:ell((Lp[0 if s<0 else -1]+[-s*.010,-.006,.004]),(.020,.017,.020))),.045)                       # the corner of the mouth
    zt=.20+sl*1.62;F.add(both(lambda s:ell((s*.044,hy+.022,zt-.004),(.0120,.0100,.012))),.022,carve=True);F.add(both(lambda s:ell((s*ex,ey,ez),(er*1.02,)*3)),.010,carve=True)
    def rim_(s):
        d=d0(s);u=np.cross(d,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(u,d);t=np.linspace(0,2*np.pi,37);return chain([tuple(ec(s)+d*er*.50+(u*np.cos(a)+v*np.sin(a))*er*.955) for a in t],[er*.105]*37)
    F.add(both(rim_),.010)                                                                                      # a soft rim the lids slide under
    # the throat: a piece of skin under the lip that can become a balloon
    ax=c3(0,-.42,.907);ax/=np.linalg.norm(ax);up=c3(0,1,0)-ax*ax[1];up/=np.linalg.norm(up);ce=c3(0,my-.085,.13);nf,nu=96,49;ph=np.arange(nf)/nf*2*np.pi;th=np.radians(np.linspace(0,82,42));S0=np.zeros((nf,42,3))
    dr=lambda t,p:ax*np.cos(t)[...,None]+(up*np.cos(p)[...,None]+c3(1,0,0)*np.sin(p)[...,None])*np.sin(t)[...,None]
    def hit(D):
        t=np.linspace(.02,.46,240,dtype=np.float32);o=np.zeros(D.shape[:-1]+(3,));sh_=D.reshape(-1,3);v=F.at((ce+sh_[:,None]*t[None,:,None]).reshape(-1,3)).reshape(len(sh_),-1);j=np.maximum((v>0).argmax(1),1);j=np.where((v>0).any(1),j,len(t)-1);a,b=v[np.arange(len(j)),j-1],v[np.arange(len(j)),j];q=t[j-1]+(t[j]-t[j-1])*np.clip(-a/(b-a+1e-9),0,1);return (ce+sh_*q[:,None]).reshape(o.shape)
    TT,PP=np.meshgrid(th,ph);S0=hit(dr(TT,PP));yaw=np.degrees(np.abs(np.arctan2(S0[...,0],S0[...,2]-.16)));la=np.degrees(np.arctan2(Lp[:,0],Lp[:,2]-.16));lipy=np.interp(yaw,la[la>=0],Lp[la>=0,1]);ok=(S0[...,1]<lipy-.040)&(np.abs(S0[...,0])<hw*.80)&(S0[...,2]>.10);rad=np.linalg.norm(S0-ce,axis=-1);ok&=np.logical_and.accumulate(np.abs(np.diff(rad,axis=1,prepend=rad[:,:1]))<.016,axis=1);last=np.array([th[max(np.argmin(o)-1 if not o.all() else 41,4)] for o in ok]);last=np.minimum(last,np.radians(66))
    from scipy.ndimage import gaussian_filter1d;from scipy.ndimage import minimum_filter1d;last=gaussian_filter1d(minimum_filter1d(last,9,mode='wrap'),2.6,mode='wrap');u=np.linspace(0,1,nu);S1=hit(dr(last[:,None]*(1-u[None]),np.repeat(ph[:,None],nu,1)));SN=F.grad(S1.reshape(-1,3).astype(np.float32)).reshape(S1.shape)
    # fine skin, light net
    fine=F.skin(pull=1);nfine=len(fine[2])*2;del fine;st=2 if h<.008 else 1;H=Field(F.lo,F.lo+h*(F.n-1),h*st);H.n=(F.n-1)//st+1;H.F=F.F[::st,::st,::st].copy();P,N,Q=H.skin(pull=2)
    for _ in range(3):P=P-F.grad(P)*np.clip(F.at(P),-H.h*.4,H.h*.4)[:,None]
    N=F.grad(P);T=tris(Q,P);ao=F.shade(P,N,reach=(.03,.08,.16,.3))
    back=lambda P,N:sst(-.20,.42,N[:,1]+.9*(P[:,1]-.30))
    def bump(P,N):
        ax_=np.abs(P[:,0]);calm=sst(er*1.12,er*1.5,np.linalg.norm(np.stack([ax_-ex,P[:,1]-ey,P[:,2]-ez],1),axis=1))*sst(.02,.05,np.linalg.norm(np.stack([ax_-.044,P[:,1]-hy-.022,P[:,2]-zt],1),axis=1));b,e,i=cells(P,24.,3);b2,e2,i2=cells(P,62.,7);B_=np.clip(N[:,1]*1.2+.35,0,1);W=w['wart'];g=np.clip((i-(.62 if W<.5 else .40))*3,0,1)*B_;return calm*(.0095*W*g*np.clip(1-b/.40,0,1)**1.1+.0014*(1-b2/.6)*np.clip(1-W*.3,0,1)*(.35+.65*B_)+.0012*fbm(P*40,3,5))
    e_=h*.9;d=bump(P,N);g=np.stack([bump(P+e_*np.eye(3,dtype=np.float32)[j],N)-bump(P-e_*np.eye(3,dtype=np.float32)[j],N) for j in range(3)],1)/(2*e_);g-=N*(g*N).sum(1,keepdims=True);n_=N-g;X=P+N*d[:,None];n_/=np.linalg.norm(n_,axis=1,keepdims=True)
    # colours: a dark pattern on the back, bands on the legs, a line of light down each side, a pale belly
    cb,cd,ce_,cl=[c3(*v) for v in SKIN[name]];aP=np.abs(P[:,0]);leg=((aP>bw+.0)&(P[:,1]<.31)).astype(float);ba_=np.maximum(back(P,N),.85*sst(bw-.05,bw+.05,aP)*sst(.35,.29,P[:,1])*sst(-.95,-.2,N[:,1]));m1=.5+.5*fbm(P*6,4,31);m2=.5+.5*fbm(P*22,3,32);b,e,i=cells(P*[1,1,.8],dict(red=8,orange=9,green=7,teal=11,violet=8,rose=9,blue=8.5)[name],5)
    band=sst(.15,.65,np.sin(P[:,2]*27+aP*13+2*m1))*leg;spots=(1-sst(.19,.25,b))*(i>.30)*(1-leg)*sst(-.1,.35,N[:,1]);net_=np.exp(-(e/.085)**2)*(1-leg);dl=np.full(len(P),9.);q=np.nonzero((P[:,2]>-.1)&(np.abs(P[:,1]-my-mc*.4)<.12))[0]
    for a,b_ in zip(Lp[:-1],Lp[1:]):t=np.clip((P[q]-a)@(b_-a)/((b_-a)@(b_-a)+1e-9),0,1);dl[q]=np.minimum(dl[q],np.linalg.norm(P[q]-a-t[:,None]*(b_-a),axis=1))
    ed=np.linalg.norm(np.stack([aP-ex,P[:,1]-ey,P[:,2]-ez],1),axis=1);ringl=np.exp(-((b-.31)/.045)**2)*(i>.30)*(1-leg)*sst(0,.4,N[:,1])*sst(.045,.075,dl)*sst(er*1.25,er*1.5,ed)*sst(.27,.33,P[:,1])
    pat=dict(red=.75*sst(.52,.75,m1)*(1-.6*(i>.4)*np.exp(-(b/.25)**2)),orange=sst(.2,.7,np.sin(P[:,2]*24+3*np.sin(aP*9)+1.5*m1))*(1-leg)*.8,green=.35*spots,teal=net_*.9,violet=.45*sst(.55,.8,m1),rose=.55*spots,blue=spots)[name];pat=np.maximum(pat,band*(.75 if name not in('rose','green') else .35))
    line=np.exp(-((aP-(hw*.86-.36*np.clip(-P[:,2]-.02,0,1)*hw))/.017)**2)*sst(.27,.36,P[:,1])*(P[:,2]<.12)*sst(-.44,-.30,P[:,2])
    if name in('red','orange'):line=line*.35
    if name=='violet':line=np.maximum(line,np.exp(-(P[:,0]/.012)**2)*sst(.3,.4,P[:,1])*(P[:,2]<.33)*.9)
    col=lerp(ce_[None]*(.80+.35*m2)[:,None],cb[None]*(.62+.75*m2)[:,None]*(.75+.5*m1)[:,None],ba_[:,None]);col=lerp(col,cd[None],(pat*ba_)[:,None]);col=lerp(col,cl[None],(np.clip(line+.55*ringl*(name in('green','rose','violet','red')),0,1)*ba_*.85)[:,None])
    tip=sst(.040,.012,P[:,1])*(aP>bw*.55);col=lerp(col,lerp(cl,ce_,.5)[None]*.9,(tip*.55)[:,None])                         # paler fingertips
    col=col*(1-.82*np.exp(-(dl/.0085)**2))[:,None];lips=np.exp(-((dl-.022)/.012)**2);col=lerp(col,col*1.35+.01,(lips*.5)[:,None]);col=col*(1-.45*np.exp(-((ed-er*1.06)/.016)**2))[:,None]
    glow=np.clip(.8*ringl+line*.8+.25*(1-ba_)*0,0,1)*ba_
    print(f'{name}: fine {nfine:,} triangles, baked {len(T):,}, {time.time()-t0:.0f} s',flush=True);return dict(P=X,N=n_,ao=ao,col=np.clip(col,0,1),glow=glow,T=T,S=S1,SN=SN,par=np.array([bw,bh,hw,hy,er,ex,ey,ez,my,w['sac'],ma,mc],np.float32))
def pack(o,name,D):
    P,T,N,ao,col,glow=tidy(D['P'],D['T'],D['N'],D['ao'],D['col'],D['glow']);lo,hi=P.min(0),P.max(0);u8=lambda a:(np.clip(a,0,1)*255).round().astype(np.uint8)
    o.update({name+'_b':np.stack([lo,hi]).astype(np.float32),name+'_p':((P-lo)/(hi-lo)*65535).round().astype(np.uint16),name+'_n':(N*127).round().astype(np.int8),name+'_a':u8(ao),name+'_c':u8(np.sqrt(col)),name+'_g':u8(glow),name+'_t':np.diff(T.ravel(),prepend=0).astype(np.int32),name+'_s':np.concatenate([D['S'],D['SN']],-1).astype(np.float32),name+'_w':D['par']})
if __name__=='__main__':
    a=sys.argv[1:];h=[float(x[2:]) for x in a if x.startswith('h=')] or [.0045];f=os.environ.get('FROGS',HERE+'/frogs.npz');o=dict(np.load(f)) if os.path.exists(f) else {}
    for n in [x for x in a if x in WHO] or list(WHO):pack(o,n,frog(n,h[0]))
    np.savez_compressed(f,**o);print(f,round(os.path.getsize(f)/1e6,2),'MB')
