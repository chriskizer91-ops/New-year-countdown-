"""Old Salt on the sculptor's table: her head in clay, baked into salt.npz (her shell is arithmetic: guests_salt.shell_).
   python3 sculpt_salt.py [head] [h=.0075]     one unit of the head is half its length, it looks towards +z, x to the right, y up;  the shell: one unit is half her length, she looks towards -z"""
import sys,os,time,numpy as np;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from clay import *
from sculpt import rx,ry,rz,both,cells
from scipy.interpolate import PchipInterpolator as Pch
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));lerp=lambda a,b,t:a+(b-a)*t
EYE=np.array([.392,.165,.385]);ER=.172;LOOK=np.array([.74,.03,.72])                      # where the eyeball sits, how big, which way it looks when she thinks of nothing
# the line of the mouth, seen from the side: how high it runs at each depth z.  hook in front, a long soft curve, and up at the end: she smiles by nature
MZ=np.array([-.14,-.06,.03,.14,.28,.44,.58,.70,.82,1.2]);MY=np.array([.120,.050,-.020,-.085,-.140,-.172,-.180,-.180,-.180,-.180]);mouth=Pch(MZ,MY)
MIN_Z=.05                                                                                  # behind this the lips are one skin
# the plates of her head, by hand (right half; x=0 stands alone)
SITE=[(0,.47,.42),(.140,.36,.60),(.27,.47,.20),(0,.60,.10),(.29,.53,-.06),(.47,.36,-.02),(.565,.10,-.02),(.545,-.10,.06),(.50,.24,-.30),(.55,.00,-.27),(0,.56,-.34),(.24,.49,-.42),(.42,.36,-.54),(.47,-.24,.03),(.40,-.25,.27),(.50,-.20,-.24),(.27,.12,.62),(.10,.50,-.66),(.30,.42,-.74),(.50,.12,-.56),(.52,-.10,-.52)]
def head(h=.0055):
    t0=time.time();F=Field((-.80,-.76,-1.16),(.80,.82,1.12),h);p=F.pts();x,y,z=p[...,0],p[...,1],p[...,2];ax=np.abs(x);E=lambda c,r,R=None:ell(c,r,R)[0](p);C=lambda a,b,ra,rb=None:cap(a,b,ra,rb)[0](p)
    S=lambda f:np.minimum(f(1),f(-1)) if False else smin(f(1),f(-1),.0)
    # the upper head
    U=E((0,.135,-.20),(.555,.455,.60));U=smin(U,E((0,.110,.30),(.390,.375,.46)),.20);U=smin(U,E((0,.030,.60),(.235,.265,.25)),.18);U=smin(U,C((0,.10,.70),(0,-.06,.80),.135,.095),.10);U=smin(U,E((0,.03,-.60),(.48,.43,.44)),.18)
    U=smin(U,S(lambda s:E((s*.400,-.060,-.02),(.190,.215,.29))),.15)                                                     # cheeks
    U=smin(U,S(lambda s:E((s*.345,.160,.330),(.205,.215,.235))),.14);U=smin(U,E((0,-.12,.775),(.155,.130,.085)),.08)       # the hill of the eye;  the hook of the beak
    mz=mouth(np.clip(z,-.12,1.2)).astype(np.float32);hook=.085*np.exp(-(np.sqrt(x*x+.0006)/.120)**1.5)*sst(.60,.80,z);my=mz-hook
    L=E((0,-.250,.12),(.335,.205,.54));L=smin(L,C((0,-.255,.42),(0,-.235,.655),.150,.072),.12);L=smin(L,E((0,-.20,-.30),(.45,.31,.50)),.16)      # the lower jaw and the throat
    cut=sst(MIN_Z-.06,MIN_Z+.04,z);G0=smin(U,L,.12);U1=smax(U,my-y,.022);L1=smax(L,y-(my-.012),.022);F.F=(lerp(G0,smin(U1,L1,.010),cut)).astype(np.float32);del E,C
    # the edge of the beak: a rim of horn all along the upper lip
    fu=Field(F.lo,F.lo+h*(F.n-1),h);fu.n=F.n;fu.F=U.astype(np.float32);Lp=[]
    def out(f,yy,zz):q=np.stack([np.linspace(0,.78,400),np.full(400,yy),np.full(400,zz)],1);v=f.at(q);return q[int(np.argmax(v>0)),0] if v[0]<0 else None
    for a in np.linspace(0,1,64):
        zz=lerp(.86,.07,a);yy=float(mouth(zz))+.028;q=out(fu,yy,zz)
        if q is not None:Lp.append((q,yy,zz))
    Lp=np.array(Lp);print('lip',Lp[0].round(3),Lp[len(Lp)//2].round(3),Lp[-1].round(3));n_=len(Lp)
    F.add(both(lambda s:chain([(s*(a-.016),b+.004,c) for a,b,c in Lp],[.030*min(1,(n_-i)/14)*min(1,.35+i/16) for i in range(n_)])),.045)
    # the corner of the mouth: the line runs on into the cheek, upwards, and the cheek lifts beside it
    cr=[(float(mouth(z_))+.004,z_) for z_ in np.linspace(.10,-.13,9)];F.add(both(lambda s:chain([(s*(out(F,y_,z_)-.002),y_,z_) for y_,z_ in cr],[.017*(1-i/9.5) for i in range(9)])),.025,carve=True)
    cb=[(-.115,.06),(-.060,-.045),(.025,-.130),(.115,-.180)];F.add(both(lambda s:chain([(s*(out(F,y_,z_)-.012),y_,z_) for y_,z_ in cb],[.020,.036,.034,.012])),.07)
    # brow, bags, the ring of skin round the eye
    d=LOOK/np.linalg.norm(LOOK);u=np.cross([0,1,0],d);u/=np.linalg.norm(u);v=np.cross(d,u)
    ring=lambda s,r,back,a0,a1,R0:[[(q[0]*s,q[1],q[2]) for q in [EYE+d*back+(u*np.cos(t)+v*np.sin(t))*r for t in np.linspace(a0,a1,26)]],[R0*(.35+.65*np.sin(np.pi*k/25)) for k in range(26)]]
    F.add(both(lambda s:chain(*ring(s,ER*1.26,.018,np.radians(-10),np.radians(196),.038))),.085)                           # brow
    F.add(both(lambda s:chain(*ring(s,ER*1.22,.020,np.radians(172),np.radians(372),.013))),.045);F.add(both(lambda s:chain(*ring(s,ER*1.52,-.020,np.radians(194),np.radians(346),.024))),.045)      # under the eye: a lid and a tired, friendly fold
    LINE=np.array([(out(F,y_,z_) or .5,y_,z_) for y_,z_ in [(float(mouth(z_)),z_) for z_ in np.linspace(.80,-.14,70)]])
    F.add(both(lambda s:ell((s*EYE[0],EYE[1],EYE[2]),(ER*1.150,)*3)),.030,carve=True)
    F.add(both(lambda s:ell((s*.050,.080,.825),(.024,.017,.05),rx(20))),.020,carve=True)                                   # nostrils
    F.add(both(lambda s:chain([(s*.10,-.42,.42),(s*.13,-.47,.12),(s*.12,-.49,-.2),(s*.10,-.46,-.55)],[.012,.022,.026,.02])),.06)           # loose skin under the chin
    P,N,Q=F.skin(pull=3);T=tris(Q,P);ao=F.shade(P,N,reach=(.03,.08,.16,.3));print('clay',len(P),len(T),round(time.time()-t0),'s',flush=True)
    # ------- what lies on the skin: plates, horn, wrinkles
    st=np.array([(s*a,b,c) for a,b,c in SITE for s in((1,) if a==0 else (1,-1))],np.float32);ref=np.abs(st)
    def zones(P,N):
        w=.018*np.stack([noise(P*7,1),noise(P*7,2),noise(P*7,3)],1);D=np.linalg.norm((P+w)[:,None]-st[None],axis=2);o=np.argsort(D,1)[:,:2];d1=np.take_along_axis(D,o[:,:1],1)[:,0];d2=np.take_along_axis(D,o[:,1:],1)[:,0];e=(d2-d1)*.5
        aP=np.abs(P[:,0]);ey=np.linalg.norm((np.stack([aP,P[:,1],P[:,2]],1)-EYE),axis=1);ey2=np.linalg.norm((np.stack([aP,P[:,1],P[:,2]],1)-(EYE+np.array([-.015,.035,.0]))),axis=1);lidz=sst(ER*1.74,ER*1.60,ey2);e=np.minimum(e+.05*sst(ER*2.0,ER*1.70,ey2),np.abs(ey2-ER*1.78)+.02*sst(.05,-.10,P[:,1]));my_=mouth(np.clip(P[:,2],-.12,1.2));horn=np.maximum(sst(.600,.625,P[:,2]-.34*np.clip(P[:,1],0,1)+.03*np.clip(np.abs(P[:,0])-.1,0,1)),sst(.085,.045,P[:,1]-my_)*sst(.02,.10,P[:,2])*sst(-.30,-.1,P[:,1]))
        horn=np.maximum(horn,sst(-.030,-.055,P[:,1]-my_)*sst(.34,.46,P[:,2]))                                              # the lower beak too
        low=sst(-.20,-.36,P[:,1]+.10*sst(.3,-.5,P[:,2]))*(1-horn);pl=(1-lidz)*(1-horn)*(1-low)*sst(-1.02,-.80,P[:,2]);return e,o[:,0],lidz,horn,low,pl,d1
    def bump(P,N):
        e,k,lidz,horn,low,pl,d1=zones(P,N);Pe=np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],1)-EYE;ey=np.linalg.norm(Pe,axis=1);an=np.arctan2(Pe[:,1],Pe@np.array([.697,0,-.717]))+.05*noise(P*9,61);crow=.0085*np.exp(-(((an*2.6+.5)%1-.5)/.12)**2)*np.exp(-((an+.05)/.62)**4)*sst(1.24,1.42,ey/ER)*sst(2.15,1.65,ey/ER)              # the wrinkles of somebody who has smiled for two hundred years
        b,e2,i2=cells(P*[1,1,1],10.,8);b3,e3,i3=cells(P,26.,5);wr=np.abs(noise(P*[5,26,7]+3,9));wr2=np.abs(noise(P*[7,9,22],10))
        r=pl*(-.0125*np.exp(-(e/.0125)**2)+.012*sst(0,.085,e)+.0010*np.sin(e*210+3*noise(P*9,4))*sst(.02,.05,e)*sst(.20,.10,e)-.0022*np.clip(noise(P*34,6),0,1))
        r=r+(1-pl)*(1-horn)*(1-lidz)*(.0070*sst(0,.12,e2)-.0035)*(1-.75*low)+lidz*(-.0060*np.exp(-(wr/.10)**2)*.8-.0025*np.exp(-(wr2/.12)**2))-low*.0080*np.exp(-(wr/.09)**2)
        return r+horn*(.0016*noise(P*[14,9,14],5)+.0005*noise(P*[60,40,60],15)-.0016*np.exp(-(noise(P*[7,3.5,7],16)/.05)**2))+.0034*fbm(P*8,4,3)+.0009*fbm(P*44,3,12)+(1-horn)*(1-lidz)*.0007*sst(.0,.35,cells(P,58.,21)[1])+lidz*.0008*sst(.0,.5,cells(P,60.,22)[1])-crow-lidz*(.0055*np.exp(-((ey/ER-1.42-.05*noise(P*9,51))/.022)**2)*sst(-.35,.25,noise(P*6,52)+.2)+.0040*np.exp(-((ey/ER-1.58-.05*noise(P*9,53))/.018)**2)*sst(-.1,.4,noise(P*7,54))+.0035*np.exp(-(noise(P*[16,16,16],55)/.07)**2)*sst(1.28,1.5,ey/ER))
    ee=h*.8;d=bump(P,N);g=np.stack([bump(P+ee*np.eye(3,dtype=np.float32)[k],N)-bump(P-ee*np.eye(3,dtype=np.float32)[k],N) for k in range(3)],1)/(2*ee);g-=N*(g*N).sum(1,keepdims=True);n=N-g;X=P+N*d[:,None];n/=np.linalg.norm(n,axis=1,keepdims=True)
    e,k,lidz,horn,low,pl,d1=zones(P,N);b,e2,i2=cells(P,10.,8)
    # colours
    c=lambda *v:np.array(v,float);cream=c(.40,.345,.245);hk=np.modf(np.abs(np.sin(k*12.9898+1.3)*43758.5))[0];m1=.5+.5*fbm(P*5,4,21);m2=.5+.5*fbm(P*17,4,22);ray=np.clip(.5+.9*fbm(np.stack([P[:,0]*9,P[:,1]*9,P[:,2]*9],1),4,23)+.5*(.09-e)/.09*0,0,1)
    dark=c(.022,.060,.062);amber=c(.190,.105,.036);moss=c(.060,.110,.070);plate=dark+(amber-dark)*(sst(.42,.78,ray)*(.55+.45*hk))[:,None];plate=lerp(plate,moss,(sst(.45,.8,m1)*.55)[:,None])*(.72+.55*m2)[:,None]
    seam=sst(.0165,.0055,e+.004*noise(P*31,41));col=lerp(plate,cream*(.62+.5*m2)[:,None],(seam*.92)[:,None])
    skin=lerp(c(.080,.112,.070),c(.200,.200,.112),(sst(.35,.7,m1)*.8+.2*m2)[:,None]);s2=np.exp(-(e2/.055)**2)*(1-low);skin=lerp(skin,cream*.80,(s2*.45)[:,None]);under=lerp(c(.33,.275,.175),c(.26,.19,.12),m1[:,None]);skin=lerp(skin,under*(.8+.4*m2)[:,None],low[:,None])
    lids=lerp(c(.105,.135,.088),c(.215,.215,.130),m2[:,None]);hornc=lerp(c(.400,.275,.118),c(.215,.128,.052),sst(.45,.80,.5+.5*noise(P*[7,4.,7],24)*.9+.35*(m2-.5))[:,None]);hornc=lerp(hornc,c(.46,.375,.225),(np.maximum(sst(.05,-.25,P[:,1])*.5*sst(.6,.8,P[:,2]),sst(.075,.02,np.abs(P[:,1]-mouth(np.clip(P[:,2],-.12,1.2))))*.7))[:,None])
    a=lambda w:w[:,None];col=col*a(pl)+skin*a((1-pl)*(1-horn)*(1-lidz))+lids*a(lidz*(1-horn))+hornc*a(horn);aP=np.abs(P)*[1,0,0]+P*[0,1,1];dl=np.full(len(P),9.);hk_=.085*np.exp(-(np.sqrt(P[:,0]**2+.0006)/.120)**1.5)*sst(.60,.80,P[:,2]);near=np.abs(P[:,1]-mouth(np.clip(P[:,2],-.14,1.2))+hk_)<.06
    for i in range(len(LINE)-1):
        q=aP[near];A0,B0=LINE[i].copy(),LINE[i+1].copy();q=q+np.stack([0*q[:,0],hk_[near],0*q[:,0]],1);t=np.clip((q-A0)@(B0-A0)/((B0-A0)@(B0-A0)+1e-9),0,1);dl[near]=np.minimum(dl[near],np.linalg.norm(q-A0-t[:,None]*(B0-A0),axis=1))
    wd=.013*sst(-.16,-.02,P[:,2])+.002;col=col*(1-.90*np.exp(-(dl/wd)**2))[:,None];gl_=np.exp(-(dl/.03)**2)
    spot=sst(.62,.72,.5+.5*noise(P*13,31))*sst(.2,.5,N[:,1])*(1-horn);col=col*(1-.35*spot)[:,None]
    glow=seam*pl*(1-gl_);zone=np.where(horn>.5,2,np.where(pl>.35,0,1));fine=len(T)*4
    print(f'head: with every bump {fine:,} triangles, baked {len(T):,}, {time.time()-t0:.0f} s',flush=True);return dict(P=X,N=n,ao=ao,col=np.clip(col,0,1),glow=glow,soft=low,zone=zone,T=T)
def tidy(P,T,*more):
    """neighbours lie next to each other, so that the file is small"""
    k=np.lexsort((P[:,2],P[:,1],np.floor((P[:,0]-P[:,0].min())/.05)));r=np.empty(len(P),int);r[k]=np.arange(len(P));T=r[T];T=T[np.argsort(T.min(1))];return (P[k],T,*[m[k] for m in more])
def pack_head(o,D):
    P,T,N,ao,col,glow,soft,zone=tidy(D['P'],D['T'],D['N'],D['ao'],D['col'],D['glow'],D['soft'],D['zone']);lo,hi=P.min(0),P.max(0);u8=lambda a:(np.clip(a,0,1)*255).round().astype(np.uint8)
    o.update(h_b=np.stack([lo,hi]).astype(np.float32),h_p=((P-lo)/(hi-lo)*65535).round().astype(np.uint16),h_n=(N*32000).round().astype(np.int16),h_a=u8(ao),h_c=u8(np.sqrt(col)),h_g=u8(glow),h_s=u8(soft),h_z=zone.astype(np.uint8),h_t=np.diff(T.ravel(),prepend=0).astype(np.int32))
if __name__=='__main__':
    a=sys.argv[1:];h=[float(x[2:]) for x in a if x.startswith('h=')];f=os.environ.get('SALT',HERE+'/salt.npz');o=dict(np.load(f)) if os.path.exists(f) else {}
    if 'head' in a or not a:pack_head(o,head(*(h or [.0075])))
    np.savez_compressed(f,**o);print(f,round(os.path.getsize(f)/1e6,2),'MB')
