"""sculpts the crane very fine (about ten million triangles), then bakes it onto the light bird that model.py moves.
     python3 sculpt.py          half a minute.  writes crane.npz
   the body is one skin from tail to bill, covered in feathers laid like roof tiles, each with its own place, size, tip and shade; the flight feathers are sculpted barb by barb"""
import numpy as np,cv2,math,os,time
from scipy.interpolate import PchipInterpolator as _P
from shape import *
HERE=os.path.dirname(os.path.abspath(__file__))+'/';R=np.random.default_rng(1227);T0=time.time();TRI=[0]
WHITE=np.array([.640,.620,.590]);BLACK=np.array([.0165,.0155,.0185]);RED=np.array([.46,.030,.018])
def vnoise(h,w,fy,fx,seed,wrap=False):
    """soft noise -1..1 on a grid, fy x fx waves"""
    r=np.random.default_rng(seed);g=r.uniform(-1,1,(max(int(fy),1)+3,max(int(fx),1)+(0 if wrap else 3))).astype(np.float32)
    if wrap:g=np.concatenate([g,g[:,:3]],1)
    y=np.linspace(0,max(int(fy),1),h).astype(np.float32);x=(np.arange(w)/w*max(int(fx),1)).astype(np.float32);X,Y=np.meshgrid(x+1,y+1);return cv2.remap(g,X,Y,cv2.INTER_CUBIC)
def blur(a,sy,sx,wrap=True):
    p=int(sx*3+2) if wrap else 0;b=np.concatenate([a[:,-p:],a,a[:,:p]],1) if p else a;b=cv2.GaussianBlur(b,(0,0),sigmaX=max(sx,.01),sigmaY=max(sy,.01),borderType=cv2.BORDER_REPLICATE);return b[:,p:b.shape[1]-p] if p else b
def grid_normals(P,wrap=True):
    dx=np.gradient(P,axis=0);dp=np.roll(P,-1,1)-np.roll(P,1,1) if wrap else np.gradient(P,axis=1);n=np.cross(dp,dx);return n/(np.linalg.norm(n,axis=2,keepdims=True)+1e-20)
# ------------------------------------------------ colours
def crown(x,p):p=np.abs(p);return p<np.radians(56)*np.sqrt(np.clip(1-((x-.922)/.031)**2,0,1))
def white_nape(x):return (x<.905)*np.radians(np.interp(x,[.560,.62,.68,.74,.80,.86,.893,.904],[0,14,30,48,66,80,76,40]))*(x>.560)
def is_black(x,p):
    p=np.abs(p);low=.462-.090*(p/math.pi)**1.6+.010*np.sin(p*7);return (x>low)&(p>white_nape(x))
# ------------------------------------------------ the skin with its feathers
def section(name,x0,x1,nx,nph,fx,fp,feather):
    """nx x nph corners in the end, fx fp times finer while sculpting.   feather(x) -> length, width, lift"""
    NX,NP=(nx-1)*fx+1,nph*fp;x=np.linspace(x0,x1,NX);ph=np.arange(NP)/NP*TAU;P0=surface(x,ph);N0=grid_normals(P0);dx=(x1-x0)/(NX-1);rad=np.linalg.norm(np.diff(P0[:,:,1:],axis=1,append=P0[:,:1,1:]),axis=2).sum(1)/TAU
    H=np.zeros((NX,NP),np.float32);ID=np.zeros((NX,NP),np.int32);TIP=np.zeros((NX,NP),np.float32);tone=[1.];tint=[0.];blk=[False];red=[False];x_=x1+.03;k=0;row=0
    while x_>x0:
        L,W,lift=feather(x_);rr=np.interp(x_-L*.5,x,rad);n=max(int(round(TAU*rr/(W*.86))),8);off=(row%2)*.5
        for j in range(n):
            p=(j+off+R.uniform(-.20,.20))/n*TAU;xb=x_+R.uniform(-.22,.22)*L;l=L*R.uniform(.86,1.16);w=W*R.uniform(.9,1.15);lf=lift*R.uniform(.7,1.25);k+=1;pc=(p+math.pi)%TAU-math.pi;xt=xb-l*.72;tone.append(R.normal(1,.035));tint.append(R.uniform(-1,1));cr=bool(crown(xt,pc));red.append(cr);blk.append(bool(is_black(xt,pc)) and not cr)
            i0,i1=int(max((xb-l*1.02-x0)/dx,0)),int(min((xb-x0)/dx+1,NX-1));
            if i1<=i0:continue
            r=np.interp(np.clip(xb-l*.6,x0,x1),x,rad);jw=int(w*.62/(r*TAU/NP))+1;jj=np.arange(-jw,jw+1)+int(p/TAU*NP);a=((xb-x[i0:i1+1])/l)[:,None];b=(jj*(TAU/NP)-p)[None]*r/(w*.5)
            sk=R.uniform(-.25,.25);b=b-sk*a*a;fr=1+.05*np.sin(b*19+k)+.04*np.sin(b*43+2.1*k);ol=np.sqrt(np.clip(1-np.clip((a/fr-.42)/.58,0,1)**2.4,0,1));e=np.clip((ol-np.abs(b))*6,0,1);h=lf*(.12+a*(1-.10*b*b)-.18*np.clip(a-.86,0,1))*(e>0)*(.55+.45*e)
            if cr:h=h*.15
            J=jj%NP;A=H[i0:i1+1][:,J];m=h>A;A[m]=h[m];H[i0:i1+1,J]=A;B=ID[i0:i1+1][:,J];B[m]=k;ID[i0:i1+1,J]=B
        x_-=L*.36;row+=1
    tone,tint,blk,red=map(np.array,(tone,tint,blk,red));cr=red[ID];cr=cr|crown(np.broadcast_to(x[:,None],H.shape),(ph+math.pi)%TAU-math.pi)
    if name=='head':   # the bare red skin has small warts instead of feathers
        g=vnoise(NX,NP,NX*.42*.3,NP*.30*.3,5,True);g2=vnoise(NX,NP,NX*.05,NP*.05,6,True);w_=blur(cr.astype(np.float32),5,5);H=H*(1-w_)+w_*(.00050+.00052*np.clip(g*1.6,-.6,1)+.0003*g2)
    H=blur(H,1.2,1.2)
    # softer, larger shapes
    big=np.zeros_like(H)
    if name=='body':big+=.0035*vnoise(NX,NP,9,14,1,True)+.0016*vnoise(NX,NP,24,36,2,True)
    if name=='neck':big+=.0009*vnoise(NX,NP,16,7,3,True)
    if name=='head':
        XX=np.broadcast_to(x[:,None],H.shape);p=(ph+math.pi)%TAU-math.pi;ap=np.abs(p)[None];lump=lambda x_,p_,sx,sp:np.exp(-((XX-x_)/sx)**2-((ap-math.radians(p_))/math.radians(sp))**2)
        big+=.0022*lump(EYE_X-.002,48,.016,11)-.0016*lump(EYE_X+.018,70,.010,15)+.0016*lump(.893,100,.018,26)-.0024*lump(EYE_X,69,.0080,17)+.0008*lump(.940,100,.010,16)-.0008*lump(.88,60,.012,14)+.0010*lump(.872,30,.014,30)
        groove=np.exp(-((ap-math.radians(97)-(.975-XX)*9)/math.radians(6.5))**2)*ss(.936,.955,XX);big-=.0011*groove
    P=P0+N0*(H+big)[...,None];N=grid_normals(P);TRI[0]+=2*(NX-1)*NP
    cav=blur(H,2.4*fx,2.4*fp)-H;cav2=blur(H,.8*fx,.8*fp)-H;lf=np.array([feather(q)[2] for q in np.linspace(x0,x1,40)]);lf=np.interp(x,np.linspace(x0,x1,40),lf)[:,None];ao=np.clip(1.02-.55*np.clip(cav/lf,-.2,1)-.55*np.clip(cav2/lf,-.1,1),.25,1)
    tn=tone[ID][...,None];ti=tint[ID][...,None];C=np.where(blk[ID][...,None],BLACK*(1+(tn-1)*3),WHITE*tn*(1+ti*np.array([.018,.0,-.030])))
    if name=='head':w_=blur(cr.astype(np.float32),2,2)[...,None];mott=(1+.28*vnoise(NX,NP,NX*.03,NP*.03,8,True)+.22*g)[...,None];C=C*(1-w_)+RED*mott*w_
    # bake: every corner of the light skin takes the mean of the fine one round it
    def low(a,ch=None):b=np.stack([blur(a[...,c].astype(np.float32),fx*.42,fp*.42) for c in range(a.shape[-1])],-1) if a.ndim==3 else blur(a.astype(np.float32),fx*.42,fp*.42);return b[::fx,::fp]
    n=low(N);n[...,0]*=1.25;n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9;p=low(P)-np.array([1.,0,0])*x[::fx][:,None,None];print(name,'fine',NX,'x',NP,'feathers',k,round(time.time()-T0,1),'s',flush=True)
    return dict(p=np.round(p/2e-5).astype(np.int16),n=np.round(n*127).astype(np.int8),c=np.round(np.sqrt(np.clip(low(C),0,1))*255).astype(np.uint8),a=np.round(np.clip(low(ao),0,1)*255).astype(np.uint8))
def f_body(x):q=ss(.12,.30,x);return mixf(.052,.028,q),mixf(.030,.016,q),mixf(.0036,.0017,q)
mixf=lambda a,b,t:a+(b-a)*t
def f_neck(x):q=ss(.26,.46,x);return mixf(.028,.013,q),mixf(.016,.0072,q),mixf(.0017,.00075,q)
def f_head(x):q=ss(.80,.90,x);return mixf(.0120,.0062,q),mixf(.0068,.0036,q),mixf(.00070,.00036,q)
OUT={}
def keep(n,d):
    for k,v in d.items():OUT[n+'_'+k]=v
keep('body',section('body',*SEC['body'],5,5,f_body));keep('neck',section('neck',*SEC['neck'],6,6,f_neck));keep('head',section('head',*SEC['head'],4,4,f_head))
# ------------------------------------------------ feathers, barb by barb:   along the quill x across (-1 the hidden, broad side .. +1 the front side)
NT,NW=97,15
def plume(seed,barbs,splits,loose,waves):
    """returns what the light feather needs: how far its edge reaches, slopes, shade, how much light comes through"""
    r=np.random.default_rng(seed);fy,fx=24,32;H_,W_=(NT-1)*fy+1,(NW-1)*fx+1;t=np.linspace(0,1,H_)[:,None].astype(np.float32);x=np.linspace(-1,1,W_)[None].astype(np.float32);ax=np.abs(x)
    ph=t*barbs*math.pi*2+vnoise(H_,W_,60,3,seed+1)*.9;h=.16*np.cos(ph)*(1-.35*ax)+.030*np.cos(ph*3+ax*90)                      # barbs and barbules, in mm
    lo,hi=vnoise(H_,W_,waves,1.5,seed+2),vnoise(H_,W_,waves*3.3,2,seed+3);sd=np.where(x<0,vnoise(H_,1,waves*1.4,1,seed+4),vnoise(H_,1,waves*1.4,1,seed+5));und=(.75*lo+.40*hi+.5*sd)*ax*1.1;h=h+und
    edge=np.ones((H_,2),np.float32);dark=np.zeros((H_,W_),np.float32)
    for s in range(2):
        for q in range(int(r.poisson(splits))):
            c=r.uniform(.16,.97);w=r.uniform(.004,.013);d=r.uniform(.10,.55)*loose*(1.3 if c>.7 else .8);v=np.clip(1-np.abs(t[:,0]-c)/w,0,1);edge[:,s]-=d*v**.8;side=(x>0) if s else (x<0);dark=np.maximum(dark,(np.clip(1-np.abs(t-c)/(w*.55),0,1)*np.clip((ax-(1-d*1.5))/(d*1.5),0,1)*side))
        edge[:,s]*=1-.05*loose*(1+vnoise(H_,1,170,1,seed+9+s)[:,0])
    st=vnoise(H_,W_,260,2,seed+6)*.6+vnoise(H_,W_,90,2,seed+7)*.5;tone=1+.085*st-.35*dark-.05*(1-ax)**6;thru=np.clip(.86+.20*st-.28*np.exp(-(ax/.10)**2)+.10*ax,0,1.2)*(1-.5*np.clip(1-t/.14,0,1))
    TRI[0]+=2*(H_-1)*(W_-1);hs=cv2.GaussianBlur(h,(0,0),sigmaX=fx*.45,sigmaY=fy*.45);gy=np.gradient(hs,axis=0)/(480./(H_-1));gx=np.gradient(hs,axis=1)/(27./((W_-1)/2));lw=lambda a:cv2.GaussianBlur(a.astype(np.float32),(0,0),sigmaX=fx*.45,sigmaY=fy*.45)[::fy,::fx]
    e=np.stack([np.minimum.reduceat(edge[:,s],np.r_[0,np.arange(fy//2,H_,fy)])[:NT] for s in range(2)],1);return dict(e=np.round(np.clip(e,0,1)*255).astype(np.uint8),s=np.clip(np.round(np.stack([lw(gy),lw(gx)],-1)*400),-127,127).astype(np.int8),t=np.round(np.clip(lw(tone)*127,0,255)).astype(np.uint8),l=np.round(np.clip(lw(thru)*200,0,255)).astype(np.uint8))
PL=[plume(11,640,5,.8,16),plume(23,640,8,.9,18),plume(37,620,4,.7,14),plume(41,420,6,.9,12),plume(53,420,9,1.,13),plume(67,430,5,.8,12),plume(79,430,7,.8,13),plume(83,300,5,1.,9),plume(97,300,8,1.2,10),plume(101,360,5,.9,11)]           # 0-2 hand, 3-4 arm, 5-6 the long loose ones, 7-8 covers, 9 tail
for k in PL[0]:OUT['plume_'+k]=np.stack([p[k] for p in PL])
print('feathers',round(time.time()-T0,1),'s',flush=True)
# ------------------------------------------------ legs: plates and joints
def leg():
    nq,na,f1,f2=331,24,6,16;NQ,NA=(nq-1)*f1+1,na*f2;q=np.linspace(0,.66,NQ);ph=np.arange(NA)/NA*TAU;r=leg_r(q);c,s=np.cos(ph)[None],np.sin(ph)[None];h=np.zeros((NQ,NA),np.float32);sk=ss(FEATHERED+.004,FEATHERED+.02,q)[:,None]      # ph 0 = front
    w_=(ph+math.pi)%TAU-math.pi;fr=np.exp(-(w_/.95)**4)[None];pl=(q/.0048)%1;pl=np.minimum(pl,1-pl)*2;plate=np.clip(pl*4,0,1)[:,None]*fr+(1-fr)*np.clip(.55+.8*vnoise(NQ,NA,150,14,21,True),0,1);h+=.00042*plate*sk
    H=np.zeros((NQ,NA),np.float32);C=np.where(sk[...,None]>.5,np.array([.030,.029,.033]),WHITE)*np.ones((NQ,NA,1));C=C*(1+.22*vnoise(NQ,NA,40,5,22,True)[...,None]*sk[...,None])
    for i in range(900):                                                                       # the feathers of the thigh, falling down over the shin
        qb=R.uniform(-.02,FEATHERED-.022);l=R.uniform(.024,.036);p=R.uniform(0,TAU);rr=float(leg_r(np.array([qb+l*.6]))[0].mean());w=min(R.uniform(.013,.018),rr*1.7);i0,i1=int(max(qb/.66*(NQ-1),0)),int(min((qb+l)/.66*(NQ-1),NQ-1));a=((q[i0:i1+1]-qb)/l)[:,None];jw=min(int(w*.55/(rr*TAU/NA))+1,NA//2-1);jj=np.arange(-jw,jw+1)+int(p/TAU*NA);b=(jj*(TAU/NA)-p)[None]*rr/(w*.5);ol=np.sqrt(np.clip(1-np.clip((a*(1+.05*np.sin(b*23+i))-.4)/.6,0,1)**2.2,0,1));hh=.0022*(.12+a)*(np.abs(b)<ol);J=jj%NA;A=H[i0:i1+1][:,J];m=hh>A;A[m]=hh[m];H[i0:i1+1,J]=A;cc=C[i0:i1+1][:,J];cc[m]=WHITE*R.normal(1,.04);C[i0:i1+1,J]=cc
    H=blur(H,1.5,1.5);D=h+H;P=np.stack([(r[:,:1]+D)*c,np.broadcast_to(-q[:,None],D.shape),(r[:,1:]+D)*s],-1);N=grid_normals(P);N*=np.sign((N*np.stack([c*np.ones_like(D),0*D,s*np.ones_like(D)],-1)).sum(-1).mean());TRI[0]+=4*(NQ-1)*NA
    cav=blur(D,8,10)-D;ao=np.clip(1-cav/.0009*.55,.3,1);lw=lambda a:np.stack([blur(a[...,k].astype(np.float32),f1*.42,f2*.42) for k in range(a.shape[-1])],-1)[::f1,::f2];p=lw(P);p[...,1]+=q[::f1][:,None];n=lw(N);n/=np.linalg.norm(n,axis=2,keepdims=True);return dict(p=np.round(p/2e-6).astype(np.int16),n=np.round(n*127).astype(np.int8),c=np.round(np.sqrt(np.clip(lw(C),0,1))*255).astype(np.uint8),a=np.round(lw(ao[...,None])[...,0]*255).astype(np.uint8))
keep('leg',leg())
# ------------------------------------------------ the bill: two halves, a long nostril, a worn tip
def bill(up):
    nq,na,f1,f2=121,32,8,16;NQ,NA=(nq-1)*f1+1,na*f2;u=np.linspace(0,1,NQ);k=[0,.12,.25,.4,.6,.8,.93,.985,1];w=_P(k,[.0104,.0090,.0078,.0066,.0053,.0039,.0026,.0013,.0002])(u)[:,None];hh=_P(k,[.0152,.0132,.0112,.0092,.0073,.0054,.0036,.0018,.0003] if up else [.0125,.0098,.0076,.0060,.0048,.0035,.0022,.0010,.0002])(u)[:,None]
    ph=np.arange(NA)/NA*TAU;c,s=np.cos(ph)[None],np.sin(ph)[None];y=np.where(c>0,np.abs(c)**.85*hh,-np.abs(c)**.6*.0012*np.clip(hh/.005,0,1));z=w*np.sign(s)*np.abs(s)**(.80)*(1-.16*np.clip(c,0,1)*(c<.9));drop=-.0030*ss(.72,1,u)[:,None]*(1. if up else .8);U_=np.broadcast_to(u[:,None],y.shape)
    d=np.zeros_like(y);no=np.zeros_like(y)
    if up:
        yy=y/hh;no=np.exp(-((U_-.265)/.085)**4-((yy-.42)/.115)**2)*(np.abs(s)>.2);gr=np.exp(-((U_-.30)/.26)**4-((yy-.44)/.22)**2)*(np.abs(s)>.2);d-=.0011*gr+.0016*no
    d+=.00022*vnoise(NQ,NA,14,4,31+up,True)+.00010*vnoise(NQ,NA,60,3,33+up,True)+.00006*vnoise(NQ,NA,30,40,35+up,True)
    X=np.stack([u[:,None]*(BILL1-BILL0)*(1. if up else .985)+0*y,(y+drop) if up else -(y)+drop,z if up else z],-1);N=grid_normals(X);out=np.stack([0*y,(c if up else -c)+0*y,s+0*y],-1);N*=np.sign((N*out).sum(-1).mean());X=X+N*d[...,None];N2=grid_normals(X);N2*=np.sign((N2*N).sum(-1).mean());TRI[0]+=2*(NQ-1)*NA
    C=np.stack([np.interp(u,[0,.18,.45,.8,1],q) for q in((.085,.135,.215,.285,.33),(.080,.128,.190,.235,.265),(.050,.074,.096,.120,.150))],-1)[:,None]*(1+.16*vnoise(NQ,NA,40,5,41+up,True)+.08*vnoise(NQ,NA,150,9,43+up,True))[...,None]*(1-.85*no[...,None]);lw=lambda a:np.stack([blur(a[...,j].astype(np.float32),f1*.42,f2*.42) for j in range(a.shape[-1])],-1)[::f1,::f2]
    ao=np.clip(1-1.0*no-.35*np.clip(-c,0,1),.15,1)*np.interp(u,[0,.10,.2],[.55,.9,1])[:,None];n=lw(N2);n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9;return dict(p=np.round(lw(X)/1e-5).astype(np.int16),n=np.round(n*127).astype(np.int8),c=np.round(np.sqrt(np.clip(lw(C),0,1))*255).astype(np.uint8),a=np.round(lw(ao[...,None])[...,0]*255).astype(np.uint8))
keep('billu',bill(True));keep('billd',bill(False))
OUT['fine_triangles']=np.array(TRI[0]);np.savez_compressed(HERE+'crane.npz',**OUT);print('fine sculpture:',f'{TRI[0]:,}','triangles;  crane.npz',round(os.path.getsize(HERE+'crane.npz')/1e6,2),'MB',round(time.time()-T0,1),'s')
