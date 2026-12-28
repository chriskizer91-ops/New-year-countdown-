"""the body of the crane: takes a pose, gives back corners for the shared painter.   model.py decides the poses; see NOTES.md
   every flight feather is a sheet of its own on a quill of its own, hung on real bones: shoulder, elbow, wrist, tip"""
import numpy as np,math,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[p for p in(HERE,os.environ.get('NIGHTSHOW_ENGINE',os.path.join(HERE,'..','..','nightshow','engine'))) if p not in sys.path]
from shape import *;from scipy.interpolate import CubicSpline,PchipInterpolator
import bodies as _b
D2R=math.pi/180;lerp=lambda a,b,t:a+(b-a)*t
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
ZB=np.load(os.path.join(HERE,'crane.npz'))
# materials.  12 black flight feathers  11 feathers that lie on the body  10 black quill  0 down  1 fine feathers of neck and head  2 flight feathers  3 quill  4 covers  5 leg  6 bill  7 eye  8 bare red skin  9 lid  13 the glint in the eye
def mats(thru=.9):
    m=_b.mat;return [m(.70,.55,.55,.35,.06,grain='pores',per=520,deep=.00007),m(.66,.55,.55,.30,.04,grain='pores',per=850,deep=.00015),m(.46,.9,.22,.25,1.9*thru,grain='pores',per=700,deep=.00007),m(.34,1.,.1,.2,.35),m(.62,.6,.45,.35,.16+.2*thru,grain='pores',per=600,deep=.00010),m(.58,.75,.16,.18,0,.03,grain='hide',per=420,deep=.00006),m(.34,1.,0,.25,.05,0),m(.07,1.,0,.2,0,1.),m(.44,1.,.15,.5,.05,.12,grain='pores',per=1300,deep=.00006),m(.72,.45,.12,.2,0,0),m(.75,.25,.1,.2,.1),m(.66,.55,.50,.35,.06,grain='pores',per=600,deep=.00010),m(.58,.30,.05,.15,.45*thru,grain='pores',per=700,deep=.00007),m(.5,0,0,0,0,0,light=(1.50,.86,.36))]
def rows(n):return np.arange(n)
def net(nx,nw,wrap=False,o=0):
    """two triangles for every cell of a grid"""
    i,j=np.meshgrid(np.arange(nx-1),np.arange(nw if wrap else nw-1),indexing='ij');a=i*nw+j;b=i*nw+(j+1)%nw;return np.stack([a,b,a+nw,b,b+nw,a+nw],-1).reshape(-1,3)+o
# ================================================= the wing: where everything is hung.  s runs along the bones: 0 shoulder 1 elbow 2 wrist 3 tip
HUM,ULN,HAN=.235,.275,.170
NP_,NS,NTt=10,15,9;NF=NP_+NS+NTt
i=np.arange(NP_)[::-1];j=np.arange(NS);k=np.arange(NTt)
F_s=np.r_[2.10+.86*(i/9)**.9,2.02-.93*j/14,1.00-.74*k/8]
F_len=np.r_[[.300,.318,.340,.366,.396,.428,.456,.470,.462,.425][::-1],.298+.012*np.sin(j/14*3)+.007*np.sin(j*2.4),[.345,.400,.430,.470,.478,.497,.470,.462,.412]]
F_o=np.r_[[71,63.5,56,48.5,41,34,27,20,13,6.][::-1],lerp(76,87,j/14),lerp(88,97,k/8)]           # direction when open: degrees back from straight out
F_f=np.r_[92-.4*i,lerp(90,84,j/14),lerp(84,88,k/8)]                                        # and when folded
F_wo=np.r_[[.025,.0245,.024,.023,.0215,.0195,.0175,.016,.0145,.013][::-1],.027+0*j,lerp(.032,.040,k/8)]
F_wi=np.r_[[.036,.0365,.037,.0375,.038,.038,.0375,.0365,.035,.032][::-1],.040+0*j,lerp(.043,.042,k/8)]
F_em=np.r_[[0,0,0,0,.12,.34,.46,.50,.50,.44][::-1],0*j,0*k]                                      # how much the finger feathers narrow
F_roll=np.r_[0*i,lerp(0,8,j/14),lerp(22,68,k/8)]                                           # folded: turns up over the back
F_droop=np.r_[0*i+.40,lerp(.25,.45,j/14),.85+.05*np.sin(k*2.1)-.03*k]                            # folded: gravity
F_droopo=np.r_[0*i,0*j+.02,lerp(.05,.22,k/8)]
F_cam=np.r_[0*i+.16,.30+0*j,.34+0*k]                                                       # their own curve, downwards
F_kind=np.r_[[0,1,0,1,2,0,1,2,0,2],3+(j%2),5+(k%2)];F_black=np.r_[0*i,0*j+1,0*k+1].astype(bool)
F_in=np.r_[0*i+14.,0*j+13,lerp(14,19,k/8)]*D2R                                                 # folded: they lean in towards the tail
F_shift=np.stack([-np.r_[0*i,0*j,lerp(.0,.115,k/8)],np.r_[0*i,0*j,lerp(.008,.024,(k/8)**.7)],-np.r_[0*i,0*j,lerp(.004,.048,k/8)]],1);F_back=np.r_[0*i,0*j,lerp(0,.07,(k/8)**1.5)]                       # folded: the long ones slide up over the back.   open: they draw in under the arm
F_rise=np.r_[0*i,0*j,lerp(.02,.13,k/8)]
F_layer=np.arange(NF)
TT=np.linspace(0,1,97)
def outline(em,kind=0,b0=0.):
    """how wide a feather is along its quill"""
    t=TT;w=ss(b0-.02,b0+.20,t)*np.clip(1-np.clip((t-.36)/.643,0,1)**2.1,0,1)**.80 if kind==2 else ss(.035,.20,t)*np.clip(1-np.clip((t-.62)/.384,0,1)**2.2,0,1)**.55 if kind==1 else ss(.035,.20,t)*np.sqrt(np.clip(1-np.clip((t-.70)/.305,0,1)**2.3,0,1));return w*(1-em*ss(.40,.60,t))
SINK=.0095                                                                                             # how deep the toes lie in the water
class Part:pass
class Bird:
    """detail 0: for shots where she fills the picture;  1: up to about 350 dots;  2: far"""
    def __init__(s,detail=0,ends=0.):
        s.d=detail;st=[1,2,3][detail];s.V0=[];s.I=[];s.n=0;s.sl={};W=ZB
        def put(name,n,I,col,ao,mat,sc,tc):
            a=np.zeros((n,14),np.float32);a[:,6:9]=col;a[:,9]=mat;a[:,10]=ao;a[:,11]=sc;a[:,12]=tc;s.V0.append(a);s.I.append(I+s.n);s.sl[name]=slice(s.n,s.n+n);s.n+=n
        # the skin: three grids that meet
        s.skin=[];prev=None
        for nm in('body','neck','head'):
            x0,x1,nx,nph=SEC[nm];q=st if nm!='neck' or detail<2 else 2;ix=np.unique(np.r_[np.arange(0,nx,q),nx-1]);jp=np.arange(0,nph,{1:1,2:2,3:4 if nm!='neck' else 2}[q] if nm!='neck' else {1:1,2:2}[q]);p=W[nm+'_p'][ix][:,jp]*2e-5;x=np.linspace(x0,x1,nx)[ix];nr=W[nm+'_n'][ix][:,jp]/127.;c=(W[nm+'_c'][ix][:,jp]/255.)**2;ao=W[nm+'_a'][ix][:,jp]/255.;ph=((jp/nph*TAU+math.pi)%TAU)-math.pi;rr=np.abs(p[...,1:]).max((1,2));m=np.zeros(p.shape[:2]);m[:]=0 if nm=='body' else 1
            if nm=='head':m[(c[...,0]>.14)&(c[...,1]<.09)]=8
            if nm=='neck':m[x<.42]=0
            s.skin.append((nm,x,p.reshape(-1,3),nr.reshape(-1,3),len(jp)));put(nm,p.shape[0]*p.shape[1],net(len(ix),len(jp),True),c.reshape(-1,3),ao.ravel(),m.ravel(),(ph[None]*rr[:,None]).ravel(),np.repeat(x,len(jp))*.16)
            if prev:   # sew it to the one before
                o,n1=prev;o2,n2=s.sl[nm].start,len(jp);g=math.gcd(n1,n2);a,b=n1//g,n2//g;L=[]
                for u in range(g):
                    A=[o+(u*a+v)%n1 for v in range(a+1)];B=[o2+(u*b+v)%n2 for v in range(b+1)];ia=ib=0
                    while ia<a or ib<b:
                        if ib>=b or (ia<a and (ia+1)/a<=(ib+1)/b):L.append([A[ia],A[ia+1],B[ib]]);ia+=1
                        else:L.append([A[ia],B[ib+1],B[ib]]);ib+=1
                s.I.append(np.array(L))
            prev=(s.sl[nm].start+(len(ix)-1)*len(jp),len(jp))
        s.gx=np.linspace(.08,.86,157);s.Wk=CubicSpline([0,.12,.27,.43,.60,.76,.90,1.],np.eye(8),bc_type='clamped')((s.gx-.08)/.78)
        # bill, eye, lids
        for nm in('billu','billd'):
            u=st;p=W[nm+'_p'][::u,::min(u,2)]*1e-5;n=W[nm+'_n'][::u,::min(u,2)]/127.;c=(W[nm+'_c'][::u,::min(u,2)]/255.)**2;a=W[nm+'_a'][::u,::min(u,2)]/255.;setattr(s,nm,(p.reshape(-1,3)+[BILL0,GAPE,0],n.reshape(-1,3)));put(nm,p.shape[0]*p.shape[1],net(p.shape[0],p.shape[1],True),c.reshape(-1,3),a.ravel(),6,0,0)
        s._eyes(put);s._wing(put,W,st,ends);s._rest(put,W,st);s._legs(put,W,st)
        s.V0=np.concatenate(s.V0);s.I=np.concatenate(s.I).astype(np.uint32);s.tri=len(s.I)
    # ------------------------------------------------ eyes
    def _eyes(s,put):
        nr,na=[(20,36),(9,18),(6,10)][s.d];v=np.linspace(.02,1.75,nr);a=np.arange(na)/na*TAU;s.eye=[]
        for sd in(1,-1):
            p0=surface(np.array([EYE_X]),np.array([EYE_PH*sd]))[0,0];e=1e-3;t1=surface(np.array([EYE_X+e]),np.array([EYE_PH*sd]))[0,0]-p0;t2=surface(np.array([EYE_X]),np.array([EYE_PH*sd+.03]))[0,0]-p0;n=np.cross(t1,t2);n*=np.sign(n[2]*sd);n=unit(unit(n)+[.16,.02,0]);u=unit(np.array([0,1.,0])-n*n[1]);r=np.cross(u,n)*1.;c0=p0-n*EYE_R*.50;q=np.cos(v)[:,None,None]*n+np.sin(v)[:,None,None]*(np.cos(a)[None,:,None]*r+np.sin(a)[None,:,None]*u);f=v;col=np.where((f<.37)[:,None],[.002,.002,.002],np.where((f<.93)[:,None],np.array([.40,.135,.026])*(.45+.9*ss(.36,.86,f))[:,None],[.004,.003,.003]))
            s.eye.append((c0+EYE_R*q.reshape(-1,3),q.reshape(-1,3),c0,n,u,r));put('eye%d'%sd,nr*na,net(nr,na,True),np.repeat(col,na,0),1.,7,0,0);put('gl%d'%sd,10,np.array([[0,i+1,(i+1)%9+1] for i in range(9)]),1.,1.,13,0,0);s.V0[-1][:,13]=1.
        s.lid=(np.linspace(0,1,[7,4,3][s.d]),np.arange([48,24,12][s.d])/[48,24,12][s.d]*TAU)
        for sd in(1,-1):
            n1,n2=len(s.lid[0]),len(s.lid[1]);w=np.repeat(s.lid[0],n2);put('lid%d'%sd,n1*n2,net(n1,n2,True),np.array([.020,.017,.019])*(1+.9*np.exp(-((w-.25)/.2)**2))[:,None],.8,9,0,0)
    def _head(s,V,fr,blink,jaw,glint=1.):
        C,T,U,Rr=fr;M=np.stack([T,U,Rr],1);x0=.86;to=lambda p:(p-[x0,0,0])@M.T+C
        for nm in('billu','billd'):
            p,n=getattr(s,nm)
            if nm=='billd' and jaw:c,q=math.cos(jaw),math.sin(jaw);R=np.array([[c,q,0],[-q,c,0],[0,0,1.]]);h=np.array([.935,-.003,0]);p=(p-h)@R.T+h;n=n@R.T
            V[s.sl[nm],:3]=to(p);V[s.sl[nm],3:6]=n@M.T
        for (p,q,c0,n,u,r),sd in zip(s.eye,(1,-1)):
            g=unit(n*.80+u*.52+r*.30*np.sign(r[0]));g1=unit(np.cross(g,[0,0,1.]));g2=np.cross(g,g1);w=np.arange(9)/9*TAU;gr=EYE_R*.17*glint;gp=np.concatenate([[0*g],np.cos(w)[:,None]*g1+np.sin(w)[:,None]*g2])*gr+c0+g*EYE_R*1.06;V[s.sl['gl%d'%sd],:3]=to(gp);V[s.sl['gl%d'%sd],3:6]=g@M.T;V[s.sl['gl%d'%sd],13]=max(glint,.2)**-.9;V[s.sl['eye%d'%sd],:3]=to(p);V[s.sl['eye%d'%sd],3:6]=q@M.T;w,a=s.lid;ca,sa=np.cos(a),np.sin(a);lift=np.where(sa>0,.66-.9*blink*.66,.86-.9*blink*1.0)*np.abs(sa)**.8;ov=np.stack([1.0*np.sign(ca)*np.abs(ca)**.9,np.sign(sa)*lift],1);an=np.minimum(np.hypot(*ov.T),1.2)*.92;di=unit(np.stack([ov[:,0],ov[:,1]],1)+1e-9);inn=np.cos(an)[:,None]*n+np.sin(an)[:,None]*(di[:,:1]*r+di[:,1:]*u);P0=c0+inn*EYE_R*1.045;ph=EYE_PH*sd;px=EYE_X+.0125*ca*r[0]*np.sign(r[0]);pp=ph+sd*(-.40*sa);P1=np.concatenate([surface(np.array([x]),np.array([q]))[0] for x,q in zip(px,pp)])-n*.0016 if not hasattr(s,'_lp%d'%sd) else getattr(s,'_lp%d'%sd);setattr(s,'_lp%d'%sd,P1);w=w[:,None,None];L=P0*(1-w)+P1*w+n*(.0006*np.sin(np.pi*np.clip(w*1.25,0,1))+.0002*np.sin(w*19));dw=np.gradient(L,axis=0);da=np.roll(L,-1,1)-np.roll(L,1,1);N=unit(np.cross(da,dw));N*=np.sign((N@n).mean());V[s.sl['lid%d'%sd],:3]=to(L.reshape(-1,3));V[s.sl['lid%d'%sd],3:6]=N.reshape(-1,3)@M.T
    # ------------------------------------------------ feathers as sheets
    def sheets(s,B,D,N,bn,bs,G,g):
        """n feathers of one group g.   B base, D direction, N upper side;  bn bs (n,nt): how far each has turned up and to its front side along the way;  G (n,3,nt) or None: extra pull (gravity).   -> centre line, frames, corners, normals"""
        S=np.cross(N,D);cb,sb=np.cos(bn)[...,None],np.sin(bn)[...,None];cs,s_=np.cos(bs)[...,None],np.sin(bs)[...,None];d=cb*cs*D[:,None]+sb*N[:,None]+cb*s_*S[:,None]
        if G is not None:d=d+G
        d=unit(d);n=cb*N[:,None]-sb*D[:,None];n=unit(n-(n*d).sum(-1,keepdims=True)*d);sd=np.cross(n,d);dt=np.diff(g.t,prepend=0.);m=.5*(d+np.concatenate([d[:,:1],d[:,:-1]],1));C=B[:,None]+np.cumsum(m*dt[None,:,None],1)*g.L[:,None,None]
        P=C[:,:,None]+d[:,:,None]*g.fw[...,None]+sd[:,:,None]*g.sw[...,None]+n[:,:,None]*g.hw[...,None];Nn=n[:,:,None]-d[:,:,None]*g.sl[...,0:1]+sd[:,:,None]*(g.cv-g.sl[...,1])[...,None];return C,d,n,sd,P,Nn
    def group(s,L,wo,wi,out,kind,x,t,W,rake=.85,camb=.10,splits=1.):
        """what never changes about a group of feathers"""
        g=Part();n=len(L);it=np.round(t*96).astype(int);ix=np.round((x+1)*7).astype(int);g.t=t;g.L=np.asarray(L,float);g.x=x;w=out[:,it] if out.ndim==2 else np.broadcast_to(out[it],(n,len(t)));e=W['plume_e'][kind][:,it]/255.;e=1-(1-e)*splits*(1-ss(.78,.92,t))[None,:,None];wl=w*np.asarray(wi)[:,None]*e[:,:,0];wr=w*np.asarray(wo)[:,None]*e[:,:,1];g.sw=np.where(x<0,wl[...,None],wr[...,None])*x;W_=np.where(x<0,wl[...,None],wr[...,None]);rk=np.minimum(rake*W_,(1.002-t)[None,:,None]*g.L[:,None,None]);g.fw=np.abs(x)**1.15*rk;g.hw=-camb*W_*np.abs(x)**1.8;g.cv=2*camb*1.8/2*np.sign(x)*np.abs(x)**.8+0*g.sw
        g.sl=W['plume_s'][kind][:,it][:,:,ix]/400.;g.tone=W['plume_t'][kind][:,it][:,:,ix]/127.;g.thru=W['plume_l'][kind][:,it][:,:,ix]/200.;g.n=n;g.nt,g.nx=len(t),len(x);g.wm=np.maximum(wl,wr);g.wl,g.wr=wl,wr;g.sc=(t[None,:,None]*g.L[:,None,None]+np.arange(n)[:,None,None]*.37+0*g.sw).ravel();g.tc=(g.sw*.14+np.arange(n)[:,None,None]*.11).ravel();i=net(g.nt,g.nx);g.I=(i[None]+np.arange(n)[:,None,None]*g.nt*g.nx).reshape(-1,3);return g
    def _wing(s,put,W,st,ends):
        x=np.array([-1,-.857,-.714,-.571,-.429,-.286,-.143,0,.143,.286,.429,.571,.714,.857,1.]) if s.d==0 else np.array([-1,-.571,-.143,.143,.571,1.]) if s.d==1 else np.array([-1,0,1.]);t=TT[::[1,3,8][s.d]]
        f=s.fl=s.group(F_len,F_wo,F_wi,np.stack([outline(e,k,b) for e,k,b in zip(F_em,(F_s<2.05)*1+(F_s<1.05)*1,F_back/F_len)]),F_kind,x,t,W,splits=np.where(F_black,np.where(F_s>1.05,.22,.5),.35)[:,None,None]);W4=np.array([.655,.640,.615]);K4=np.array([.0165,.0155,.0190]);col=np.where(F_black[:,None],K4,W4)[:,None,None]*f.tone[...,None]
        if ends:col[:NP_]=lerp(col[:NP_],K4*f.tone[:NP_,...,None],(ends*ss(.18,.42,t))[None,:,None,None])
        s.qk=[7,5,3][s.d];s.qt=t;qi=np.nonzero(np.isin(t,s.qt))[0];s.qi=qi;qa=np.arange(s.qk)/s.qk*TAU;s.qa=qa;qr=.0021*(F_len/.45)[:,None]*(1-.80*s.qt)**1.1+.0002;qr=np.where((F_s<1.05)[:,None],qr*(.01+.99*ss(0,.12,s.qt[None]-(F_back/F_len)[:,None])),qr);s.qr=qr
        nd=s.cov=Part();r=np.random.default_rng(5);SS,VV,EX,LN,WD,UP=[],[],[],[],[],[]
        def row(n,s0,s1,v,ex,ln,wd,up,jit=1.):
            q=(np.arange(n)+.5+r.uniform(-.25,.25,n)*jit)/n;SS.extend(lerp(s0,s1,q));VV.extend(np.clip(v+r.uniform(-.05,.05,n)*jit,0,1.05));EX.extend(ex+r.uniform(-.004,.004,n)*jit);LN.extend(np.interp(q,np.linspace(0,1,len(ln)),ln)*r.uniform(.93,1.07,n));WD.extend(wd*r.uniform(.94,1.08,n));UP.extend([up]*n)
        k=1 if s.d<2 else .6;m=lambda n:max(int(n*k),4)
        for a,v in enumerate((.02,.20,.38,.56,.74,.90)):row(m(38 if a else 44),.10+.05*(a%2),2.93,v,.001 if a==0 else 0,(.052,.050,.044,.034),.037 if a else .030,1)
        row(m(34),.12,2.95,1.,.006,(.070,.080,.084,.080,.060),.046,1);row(m(34),.12,2.95,1.,.024,(.095,.120,.148,.152,.145,.125,.110),.048,1,.5)
        for a,v in enumerate((.05,.34,.62,.90)):row(m(30),.15+.05*(a%2),2.9,v,0,(.050,.048,.036),.030,-1)
        row(m(34),.15,2.93,1.,.014,(.118,.118,.090),.050,-1,.35)
        row(3,2.06,2.16,.0,.004,(.125,.105,.085),.028,1,0.)                                        # the thumb
        nd.s,nd.v,nd.ex,nd.L,nd.w,nd.up=map(np.array,(SS,VV,EX,LN,WD,UP));n=len(nd.s);nd.th=np.arange(n)>=n-3
        cx=np.array([-1,-.571,-.143,.143,.571,1.]) if s.d==0 else np.array([-1,0,1.]);ct=TT[::12] if s.d==0 else TT[::24] if s.d==1 else TT[::48];co=ss(-.10,.22,TT)*np.sqrt(np.clip(1-np.clip((TT-.52)/.485,0,1)**2.2,0,1));g=nd.g=s.group(nd.L,nd.w*.5,nd.w*.5,co,7+(np.arange(n)%2),cx,ct,W,rake=.55,camb=.16,splits=.08);cu=np.where(nd.up>0,1.,-.9)[:,None,None];g.hw=g.hw*cu;g.cv=g.cv*cu;ccol=W4*(1+r.normal(0,.03,(n,1))+r.uniform(-1,1,(n,1))*np.array([.012,0,-.02]));nd.sk=r.normal(0,3.,n)*D2R
        gc=(ccol[:,None,None]*g.tone[...,None])
        # the arm itself under the feathers
        s.ac=np.array([.150,.115,.085,.060,.040,.024,.012,.005,.0012,0,.0012,.005,.012,.024,.040,.060,.085,.115,.150]);s.asd=np.r_[np.ones(9),0,-np.ones(9)];s.aq=np.linspace(0.02,3.0,[40,22,12][s.d])
        s.lay=[]
        for sd in(1,-1):
            put('fl%d'%sd,f.n*f.nt*f.nx,f.I,col.reshape(-1,3),1.,np.repeat(np.where(F_black,12,2),f.nt*f.nx),f.sc,f.tc);qn=len(s.qt)*s.qk;put('qu%d'%sd,f.n*qn,(lambda j:np.concatenate([j[np.repeat(s.qt[:-1]>=b/l-.001,2*s.qk)]+i*qn for i,(b,l) in enumerate(zip(F_back,F_len))]))(net(len(s.qt),s.qk,True)),np.repeat(np.where(F_black[:,None],np.array([.020,.018,.020]),np.array([.46,.40,.31])),qn,0),.95,np.repeat(np.where(F_black,10,3),qn),0,0)
            put('co%d'%sd,n*g.nt*g.nx,g.I,gc.reshape(-1,3),1.,4,g.sc,g.tc);put('ar%d'%sd,len(s.aq)*19,net(len(s.aq),19),W4*.98,.92,4,np.tile(s.ac,len(s.aq)),np.repeat(s.aq*.2,19))
    # bones and frames along the wing
    def bones(s,p,k):
        o,h=p['open'][k],p['hand'][k];oo=float(ss(0,1,np.clip(o,0,1)));A1=lerp(89,20,o)*D2R;A2=lerp(-80,-13,o)*D2R;A3=lerp(99,9,h)*D2R;fi=lerp(-63.,p['el'][k],float(ss(0,.62,np.clip(o,0,1))))*D2R;tw=lerp(-7.,p['tw'][k],oo)*D2R;b1,b2=p['b1'][k]*D2R*oo,p['b2'][k]*D2R*oo;S=lerp(np.array([.150,.062,.073]),np.array([.150,.052,.070]),oo)
        def frame(f,b,t):
            a,q,n=f;c,z=math.cos(b),math.sin(b);q,n=c*q+z*n,c*n-z*q;c,z=math.cos(t),math.sin(t);return (c*a+z*n,q,c*n-z*a)
        f0=frame((np.array([1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0])),fi,tw);f1=frame(f0,b1,p['t1'][k]*D2R*oo);f2=frame(f1,b2,p['t2'][k]*D2R*oo);di=lambda f,A:math.cos(A)*f[1]-math.sin(A)*f[0];E=S+HUM*di(f0,A1);Wr=E+ULN*di(f1,A2);H=Wr+HAN*di(f2,A3);q=np.linspace(-.3,3.3,109);K=np.array([S-(E-S)*.3,S,E,Wr,H,H+(H-Wr)*.3]);kp=np.array([-.3,0,1,2,3,3.3]);X=np.stack([np.interp(q,kp,K[:,c]) for c in range(3)],1);w=np.exp(-.5*(np.arange(-9,10)/3.2)**2);w/=w.sum();sm=lambda a:np.stack([np.convolve(np.pad(a[:,c],9,mode='edge'),w,'valid') for c in range(3)],1);X=sm(X);i=np.clip((q).astype(int),0,2)*(q>0);F=[unit(sm(np.array([f0[c],f1[c],f2[c]])[i])) for c in range(3)]
        SF=S+.030*f0[0]+.010*f0[2]*0;WF=Wr+.014*f2[0]+.006*di(f2,A3);HF=H+.010*f2[0]+.012*di(f2,A3);bow=.022*oo;LK=np.array([SF,lerp(SF,WF,.25)-f0[0]*bow*.7,lerp(SF,WF,.5)-f0[0]*bow,lerp(SF,WF,.75)-f1[0]*bow*.7,WF,lerp(WF,HF,.5)+f2[0]*.003,HF]);LE=np.stack([np.interp(np.clip(q,0,3),[0,.5,1,1.5,2,2.5,3],LK[:,c]) for c in range(3)],1);LE=sm(LE);LE[q>=2.85]=LE[q>=2.85];return dict(q=q,X=X,a=F[0],o=F[1],n=F[2],LE=LE,oo=oo,o_=o,h=h,S=S,f0=f0)
    @staticmethod
    def at(b,k,s):
        q=(np.asarray(s)+.3)/3.6*108;i=np.clip(q.astype(int),0,107);f=(q-i)[:,None];return b[k][i]*(1-f)+b[k][i+1]*f
    def wings(s,V,p,down):
        """V corners in her own frame (filled in place).  down: where down is, in her frame"""
        for k,sd in enumerate((1,-1)):
            dn=down*[1,1,sd];b=s.bones(p,k);hs=np.clip((F_s-2.0)/.11,0,1);o=lerp(b['o_'],b['h'],hs);o=np.where(F_s>1.9,o,b['o_']);ooF=ss(0,1,np.clip(o,0,1));f=s.fl;a,q,n=[unit(s.at(b,c,F_s)) for c in 'aon'];sp=p['spread'][k];th=lerp(F_f,F_o,o);mid=th[4];pr=np.arange(NF)<NP_;th=np.where(pr,lerp(mid,th,1+.14*(sp-1)*b['oo']),th)*D2R;D=np.cos(th)[:,None]*q-np.sin(th)[:,None]*a;ti=(F_in*(1-ooF))[:,None];D,n=D*np.cos(ti)-n*np.sin(ti),n*np.cos(ti)+D*np.sin(ti);D=unit(D+np.array([0,1.,0])*(F_rise*(1-ooF))[:,None]);n=unit(n-(n*D).sum(1,keepdims=True)*D)
            lay=lerp(.0010*F_layer-.0025,.0004*F_layer-.004+.0009*np.clip(F_layer-24,0,99),ooF)[:,None];B=s.at(b,'X',F_s)+D*(.004-F_back*ooF)[:,None]+n*lay+F_shift*(1-ooF)[:,None];ro=(lerp(F_roll,0*F_roll,ooF)+lerp(2.5,6.+.45*np.clip(F_layer-24,0,99),ooF))*D2R;S0=np.cross(n,D);n=n*np.cos(ro)[:,None]-S0*np.sin(ro)[:,None]
            t=f.t[None];ld=(p['load'][k]*np.where(pr,1.,np.where(F_s>1.05,.35,.18))*(.6+.4*F_len/.45)*ooF)[:,None];bn=-F_cam[:,None]*lerp(1.,.62,ooF)[:,None]*t+ld*(.25*t+.75*t**2.2);bs=np.where(pr,-.20,.0)[:,None]*t**1.5*lerp(.4,1,ooF)[:,None]
            dr=lerp(F_droop,F_droopo,ooF)[:,None,None]*(1.15*t[...,None]**1.9);C,d,nn,sdv,P,Nn=s.sheets(B,D,n,bn,bs,dn*dr,f);tip=p.get('flut',(0,0))[k]
            # who lies over whom: light that must pass two or three feathers is weaker, and it is darker between them
            lay_=np.zeros((f.n,f.nt,f.nx));up=np.zeros_like(lay_)
            for e in(-2,-1,1,2):
                j=np.clip(np.arange(f.n)+e,0,f.n-1);ok=(np.arange(f.n)+e>=0)&(np.arange(f.n)+e<f.n);r=P-B[j][:,None,None];tl=np.clip((r*D[j][:,None,None]).sum(-1)/f.L[j][:,None,None],0,1.2);lt=(r*np.cross(n[j],D[j])[:,None,None]).sum(-1);it=np.minimum((tl*(f.nt-1)).astype(int),f.nt-1);jj=j[:,None,None];ho,hi=f.wr[jj,it],f.wl[jj,it];w=np.where(lt>0,ho,hi);c=np.clip((w-np.abs(lt))/.004+.5,0,1)*(tl<1)*ok[:,None,None];lay_+=c;up+=c*(1. if e>0 else .35)/(1 if abs(e)==1 else 2)
            cv=1-ss(.09,.20,t*f.L[:,None])[...,None];e=.52**lay_*(1-.88*cv)*f.thru;ao=np.clip(1-.20*np.minimum(up,1.5)-.25*cv,.3,1);z=s.sl['fl%d'%sd];M=np.array([1,1,sd]);V[z,:3]=P.reshape(-1,3)*M;V[z,3:6]=Nn.reshape(-1,3)*M;V[z,13]=(e.ravel()-1).clip(-.97,0);V[z,10]=ao.ravel()
            z=s.sl['qu%d'%sd];qi=s.qi;ca,sa=np.cos(s.qa)[None,None,:,None],np.sin(s.qa)[None,None,:,None];nq=ca*nn[:,qi][:,:,None]+sa*sdv[:,qi][:,:,None];V[z,:3]=((C[:,qi][:,:,None]+nq*s.qr[:,:,None,None]+nn[:,qi][:,:,None]*(.25*s.qr[:,:,None,None])).reshape(-1,3))*M;V[z,3:6]=nq.reshape(-1,3)*M;V[z,13]=0
            # covers
            c=s.cov;g=c.g;X,LE=s.at(b,'X',c.s),s.at(b,'LE',c.s);a,q,n=[unit(s.at(b,h,c.s)) for h in 'aon'];oc=np.where(c.s>1.9,lerp(b['o_'],b['h'],np.clip((c.s-2.0)/.11,0,1)),b['o_']);od=np.argsort(F_s);th=lerp(np.interp(c.s,F_s[od],F_f[od]),np.interp(c.s,F_s[od],F_o[od]),oc)*D2R+c.sk;ooC=ss(0,1,np.clip(oc,0,1));th=np.where(c.th,lerp(95.,30+p['alula'][k]*0,ooC)*D2R,th);D=np.cos(th)[:,None]*q-np.sin(th)[:,None]*a;ti=(np.interp(c.s,F_s[od],F_in[od])*.75*(1-ooC))[:,None];D,n=D*np.cos(ti)-n*np.sin(ti),n*np.cos(ti)+D*np.sin(ti);dist=np.linalg.norm(X-LE,axis=1);ch=c.v*dist+np.maximum(c.ex,0);tap=lerp(1.,.55,ss(2.1,2.95,c.s));hb=s.thick(ch,c.up)*tap;ht=s.thick(ch+c.L*.9,c.up)*tap+c.up*.0034;hb=hb+np.where(np.abs(c.L-.16)<.0,0,0);fo=ss(1,0,ooC)
            il=np.interp(c.s,F_s[od],lay[od,0]);big=((c.up>0)&(c.L>.088)&~c.th)*ooC;top=np.where(c.up>0,il+.0045+.0025*big,np.minimum(il-.0050,-.003))*ss(-.01,.05,ch);B=LE*(1-c.v)[:,None]+X*c.v[:,None]+D*c.ex[:,None]+n*(hb+top)[:,None]+np.stack([np.interp(c.s,F_s[od],F_shift[od,z]) for z in range(3)],1)*(.45*fo*c.v)[:,None];ang=np.arctan2(ht-hb,c.L*.9)+c.th*p['alula'][k]*D2R;n2=n*np.cos(ang)[:,None]-D*np.sin(ang)[:,None];D2=D*np.cos(ang)[:,None]+n*np.sin(ang)[:,None];rl=(lerp(F_roll[-1]*.75,0,ooC)*ss(1.,.25,c.s)+4*c.up)*D2R;S0=np.cross(n2,D2);n2=n2*np.cos(rl)[:,None]-S0*np.sin(rl)[:,None];tt=g.t[None]
            ts=np.clip((c.ex+c.L)[:,None]*tt/np.interp(c.s,F_s[od],F_len[od])[:,None],0,1);cb=-(.22*c.up)[:,None]*tt;cb=lerp(cb,-np.interp(c.s,F_s[od],F_cam[od])[:,None]*.62*ts+np.interp(c.s,F_s[od],ld[od,0])[:,None]*(.25*ts+.75*ts**2.2)-.02*tt,big[:,None])       # the long ones bend with the flight feathers under them
            _,_,_,_,P,Nn=s.sheets(B,D2,n2,cb,0*tt+0*c.s[:,None],dn*(.12*fo)[:,None,None]*tt[...,None],g);Nn=Nn+(fo*(c.up>0)*ss(1.3,.6,c.s))[:,None,None,None]*np.array([.42,.10,.18]);z=s.sl['co%d'%sd];V[z,:3]=P.reshape(-1,3)*M;V[z,3:6]=unit(Nn.reshape(-1,3))*M;V[z,13]=0;V[z,10]=(np.clip(.80+.30*tt[...,None],0,1)*np.where(c.up>0,1.,.86)[:,None,None]+0*g.sw).ravel()
            X,LE=s.at(b,'X',s.aq),s.at(b,'LE',s.aq);a,q,n=[unit(s.at(b,h,s.aq)) for h in 'aon'];oc=np.where(s.aq>1.9,lerp(b['o_'],b['h'],np.clip((s.aq-2.0)/.11,0,1)),b['o_']);th=lerp(np.interp(s.aq,F_s[od],F_f[od]),np.interp(s.aq,F_s[od],F_o[od]),oc)*D2R;D=np.cos(th)[:,None]*q-np.sin(th)[:,None]*a;dist=np.linalg.norm(X-LE,axis=1)[:,None];tap=lerp(1.,.5,ss(2.1,2.95,s.aq))[:,None];cc=s.ac[None]*tap;u=np.minimum(cc/np.maximum(dist,1e-4),1)[...,None];h=np.where(s.asd>0,s.thick(cc,1),s.thick(cc,-1)*.45)*np.abs(s.asd)*tap-s.asd*.0012;top=ss(1,0,ss(0,1,np.clip(oc,0,1)))*np.interp(s.aq,[0,.6,1.1,2,3],[-.022,-.012,.002,.004,.002]);P=LE[:,None]*(1-u)+X[:,None]*u+D[:,None]*np.maximum(cc-dist,0)[...,None]+n[:,None]*(h+top[:,None]*np.clip(s.asd,0,1))[...,None];N=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)));z=s.sl['ar%d'%sd];V[z,:3]=P.reshape(-1,3)*M;V[z,3:6]=N.reshape(-1,3)*M;V[z,13]=0
    @staticmethod
    def thick(c,up):
        """how far the skin of the arm lies above (up 1) or below (-1) the plane of the feathers, c metres behind the front edge"""
        a=np.interp(c,[0,.004,.012,.025,.045,.08,.14,.22,.4],[0,.0068,.0120,.0150,.0140,.0095,.0052,.0034,.0024]);b=-np.interp(c,[0,.004,.012,.025,.05,.09,.16,.4],[0,.0050,.0080,.0090,.0070,.0045,.0030,.0022]);return np.where(np.asarray(up)>0,a,b)
    # ------------------------------------------------ feathers that sit on the body: shoulders, tail, tail covers, belly
    def _rest(s,put,W,st):
        r=np.random.default_rng(9);A=[]
        def add(x,ph,L,w,out,lift,g,wing,curl):A.append((x,ph,L,w,out,lift,g,wing,curl))            # out: turns away from the middle; lift: degrees off the skin; g gravity; wing: how much it goes with the wing
        for a,x in enumerate(np.linspace(.165,-.052,9)):
            for b in range(7):
                ph=(16+8.5*b+(a%2)*4.2);f=a/8;add(x+r.uniform(-.008,.008),ph,lerp(.070,.112,f)*r.uniform(.92,1.08),lerp(.040,.054,f),lerp(2,8,b/6),lerp(5,8.,f)+.5*b,.10,.55*(b/6)**1.3,-.25)
        nsc=len(A)
        for a,x in enumerate((-.20,-.235,-.265,-.295)):
            for b in range(16):ph=(b+.5*(a%2))/16*360-180;add(x,ph,lerp(.090,.105,a/3)*r.uniform(.9,1.1),.040,0,0.,.30,0,-.25)
        for a,x in enumerate((.095,.055,.015,-.025,-.07,-.12,-.165)):
            for b in range(17):ph=180+(b-8+.5*(a%2))*11.;w=abs(ph-180);q=float(ss(22,60,w)*ss(-.10,-.03,x));add(x,ph,lerp(.080,.112,q)*r.uniform(.9,1.12),lerp(.042,.046,q),0,2.5+4*q,.10+.75*q,0,-.35)
        s.skirt=len(A)
        for a,w in enumerate((60,68,75)):                                                          # outside
            for b,x in enumerate(np.linspace(.115,-.085,11)):
                for g in(-1,1):add(x+.009*(a%2)+r.uniform(-.005,.005),180+g*(w+r.uniform(-2,2)),lerp(.128,.172,a/2)*(1-.30*ss(.05,.115,x))*(1-.25*ss(-.03,-.085,x))*r.uniform(.9,1.1),.044,0,2.,1.5,0,-.15)
        for a,x in enumerate((.128,.108,.088)):                                                    # in front
            for b,w in enumerate(np.linspace(6,60,7)):
                for g in(-1,1):add(x+r.uniform(-.005,.005),180+g*(w+3*(a%2)+r.uniform(-2,2)),(.105-.008*a)*r.uniform(.9,1.1),.042,0,2.,1.5,0,-.15)
        nq=len(A)
        A=np.array(A);one=np.ones(len(A));mir=np.concatenate([A[:nsc],A[:nsc]]);mir=np.concatenate([mir,A[nsc:]]);sg=np.r_[np.ones(nsc),-np.ones(nsc),np.ones(nq-nsc)];s.bx=mir;s.bs=sg;s.nsc=nsc;s.skirt+=nsc;n=len(mir);x=np.array([-1,-.571,-.143,.143,.571,1.]) if s.d==0 else np.array([-1,0,1.]);t=TT[::8] if s.d==0 else TT[::24];co=ss(-.10,.22,TT)*np.sqrt(np.clip(1-np.clip((TT-.50)/.505,0,1)**2.1,0,1));s.rg=s.group(mir[:,2],mir[:,3]*.5,mir[:,3]*.5,co,7+(np.arange(n)%2),x,t,W,rake=.55,camb=.20,splits=.25);col=np.array([.650,.632,.604])*(1+r.normal(0,.03,(n,1)));put('re',n*s.rg.nt*s.rg.nx,s.rg.I,(col[:,None,None]*s.rg.tone[...,None]).reshape(-1,3),1.,np.repeat(np.where((mir[:,0]<-.21)&(mir[:,5]<1),4,11),s.rg.nt*s.rg.nx),s.rg.sc,s.rg.tc)
        x0=mir[:,0];ph=mir[:,1]*D2R*sg;e=1e-3;f=lambda x,p:np.stack([surface(np.array([a]),np.array([b]))[0,0] for a,b in zip(x,p)]);P=f(x0,ph);T1=unit(f(x0-e,ph)-P);T2=unit(f(x0,ph+.01)-P);N=unit(np.cross(T2,T1));N*=np.sign((N*(P-np.stack([x0,0*x0,0*x0],1))).sum(1))[:,None];o=mir[:,4]*D2R*sg;D=unit(T1*np.cos(o)[:,None]+T2*np.sin(o)[:,None]);q=ss(-.215,-.27,x0)[:,None];up=np.where(P[:,1]>-.014,1.,-1.)
        D=unit(lerp(D,unit(np.stack([-1+0*up,(-.014+.006*up-P[:,1])/mir[:,2]*.95,P[:,2]*5.],1)),q));N=unit(lerp(N,np.stack([0*up,up,P[:,2]*9.],1),q));N=unit(N-(N*D).sum(1,keepdims=True)*D)                     # the covers above and below the tail lie flat on it
        l=mir[:,5]*D2R;s.rB,s.rD,s.rN=P-N*.002,unit(D*np.cos(l)[:,None]+N*np.sin(l)[:,None]),unit(N*np.cos(l)[:,None]-D*np.sin(l)[:,None])
        # tail
        m=12;s.tu=np.linspace(-1,1,m);L=.180-.022*np.abs(s.tu)**2;x=np.linspace(-1,1,15)[::[1,2,7][s.d]] if s.d!=1 else np.array([-1,-.571,-.143,.143,.571,1.]);t=TT[::[3,6,16][s.d]];to=ss(-.02,.3,TT)*np.sqrt(np.clip(1-np.clip((TT-.78)/.225,0,1)**2.6,0,1));s.tg=s.group(L,0*L+.035,0*L+.035,to,0*s.tu.astype(int)+9,x,t,W);put('ta',m*s.tg.nt*s.tg.nx,s.tg.I,np.array([.74,.72,.69])*s.tg.tone.reshape(-1,1),1.,2,s.tg.sc,s.tg.tc)
    def rest(s,V,p,down):
        m=s.bx;t=s.rg.t[None];B,D,N=s.rB.copy(),s.rD.copy(),s.rN.copy();oo=[float(ss(0,1,np.clip(p['open'][k],0,1))) for k in(0,1)];nsc=s.nsc
        for k,sd in enumerate((1,-1)):                                                             # the shoulder feathers go a little way with the arm
            z=slice(k*nsc,(k+1)*nsc);an=np.clip(p['el'][k],-20,70)*D2R*oo[k]*m[z,7]*sd;c,q=np.cos(-an),np.sin(-an);pv=np.array([0,.045,.060*sd])
            def rot(v,o=0):v=v-o;return np.stack([v[:,0],v[:,1]*c-v[:,2]*q,v[:,1]*q+v[:,2]*c],1)+o
            li=(1-oo[k])*(9*D2R)*np.sin(np.clip(m[z,1]-10,0,60)/60*np.pi)[:,None];D[z],N[z]=D[z]*np.cos(li)+N[z]*np.sin(li),N[z]*np.cos(li)-D[z]*np.sin(li);B[z]=rot(B[z],pv);D[z]=rot(D[z]);N[z]=rot(N[z])
        pt=p['tpitch']*D2R*ss(-.225,-.29,m[:,0]);c,q=np.cos(pt),np.sin(pt)                                            # the covers of the tail go up and down with it
        B[:,0]+=.285;B[:,1]+=.010
        for v in(B,D,N):v[:,0],v[:,1]=v[:,0]*c+v[:,1]*q,v[:,1]*c-v[:,0]*q
        B[:,0]-=.285;B[:,1]-=.010
        _,_,_,_,P,Nn=s.sheets(B,D,N,m[:,8:9]*t,0*t+0*m[:,:1],down*((m[:,6:7,None]*np.where(np.arange(len(m))>=s.skirt,p.get('hang',1.),1.)[:,None,None])*t[...,None]),s.rg);z=s.sl['re'];V[z,:3]=P.reshape(-1,3);V[z,3:6]=Nn.reshape(-1,3);V[z,10]=np.clip(.60+.25*(m[:,0]<-.21)[:,None,None]+.6*t[...,None]+0*s.rg.sw,0,1).ravel();sp,pi=p['tail'],p['tpitch']*D2R;a=s.tu*(6+32*sp)*D2R;D=np.stack([-np.cos(a)*math.cos(pi),np.full(12,math.sin(pi)),np.sin(a)],1);N=np.tile([math.sin(pi),math.cos(pi),0.],(12,1));N[:,2]+=.22*s.tu;N=unit(N-(N*D).sum(1,keepdims=True)*D);B=np.stack([np.full(12,-.285),-.010-.0014*np.abs(s.tu)*6,.012*s.tu],1);t=s.tg.t[None];_,_,_,_,P,Nn=s.sheets(B,D,N,-.16*t+0*a[:,None],.0*t+0*a[:,None],down*(.10*t[...,None]+0*a[:,None,None]),s.tg);z=s.sl['ta'];V[z,:3]=P.reshape(-1,3);V[z,3:6]=Nn.reshape(-1,3);V[z,13]=(s.tg.thru.ravel()*.6-1).clip(-.97,0)
    # ------------------------------------------------ legs
    def _legs(s,put,W,st):
        u,a=[1,2,4][s.d],[1,2,4][s.d];s.lq=np.linspace(0,.66,331)[::u];p=W['leg_p'][::u,::a]*2e-6;s.lp=(p,W['leg_n'][::u,::a]/127.);c=(W['leg_c'][::u,::a]/255.)**2;ao=W['leg_a'][::u,::a]/255.;m=np.where(c[...,1]>.15,0,5);na=p.shape[1];q_=s.lq[:,None,None];p=p*np.array([1.,0,1.])*(1-.24*np.exp(-((q_-.336)/.024)**2))+p*np.array([0,1.,0]);a_=np.arange(na)/na*TAU;rad=np.stack([np.cos(a_),0*a_,np.sin(a_)],1)[None];rad=rad*np.sign((rad*s.lp[1]).sum());bare=ss(.17,.21,q_);nn_=s.lp[1]*(1-.80*bare)+unit(rad*np.linalg.norm(s.lp[1][...,[0,2]],axis=2,keepdims=True)+s.lp[1]*[0,1,0])*(.80*bare);s.lp=(p,unit(nn_));s.lw=bare;s.tq=np.linspace(0,1,[30,14,8][s.d]);s.ta=np.arange([12,8,5][s.d])/[12,8,5][s.d]*TAU;s.toes=[(-30,.092,.0062),(2,.118,.0068),(33,.100,.0063),(168,.030,.0048)]
        for sd in(1,-1):
            put('leg%d'%sd,p.shape[0]*na,net(p.shape[0],na,True),c.reshape(-1,3),ao.ravel(),m.ravel(),(np.tile(np.arange(na)/na*.05,p.shape[0])),np.repeat(s.lq,na));nq,nn=len(s.tq),len(s.ta);tq=np.repeat(s.tq,nn);cl=np.where((tq>.86)[:,None],[.012,.011,.012],np.array([.034,.033,.037])*(1+.35*np.cos(tq*3*TAU+.4))[:,None]);put('toe%d'%sd,4*nq*nn,(net(nq,nn,True)[None]+np.arange(4)[:,None,None]*nq*nn).reshape(-1,3),np.tile(cl,(4,1)),.9,5,np.tile(tq*.1,4),np.tile(np.tile(s.ta*.006,nq),4))
        r=np.random.default_rng(3);ia,ja,L,w=[],[],[],[]
        for k,q in enumerate(np.linspace(.021,.158,9)):
            m=11 if k<6 else 9
            for j in range(m):ia.append(np.argmin(abs(s.lq-q-r.uniform(-.004,.004))));ja.append(int(((j+.5*(k%2)+r.uniform(-.12,.12))/m%1.)*na));L.append(lerp(.056,.036,k/8)*r.uniform(.9,1.1));w.append(lerp(.038,.021,k/8))
        s.hi,s.hj=np.array(ia),np.array(ja);n=len(ia);x=np.array([-1,-.571,-.143,.143,.571,1.]) if s.d==0 else np.array([-1,0,1.]);t=TT[::12] if s.d==0 else TT[::48];co=ss(-.10,.22,TT)*np.sqrt(np.clip(1-np.clip((TT-.50)/.505,0,1)**2.1,0,1));w=np.array(w);s.hg=s.group(L,w*.5,w*.5,co,7+(np.arange(n)%2),x,t,W,rake=.55,camb=.20,splits=.8);col=np.array([.650,.632,.604])*(1+r.normal(0,.03,(n,1)))
        for sd in(1,-1):put('hose%d'%sd,n*s.hg.nt*s.hg.nx,s.hg.I,(col[:,None,None]*s.hg.tone[...,None]).reshape(-1,3),np.clip(.62+.5*t[None,:,None]+0*s.hg.sw,0,1).ravel(),11,s.hg.sc,s.hg.tc)
    def leg(s,V,sd,K,F,side,fwd,g,toe,gy=0.,fat=1.):
        """K knee and F foot in the world, side: her right, fwd: where the toes point when they stand, g: 1 on the ground.   toe=(fold 0..1, drop degrees)"""
        L=F-K;d=np.linalg.norm(L);mx=(TIBIA+TARSUS)*.9985;L=L/d;so=.022;lim=.955*mx;st=float(ss(.6,1.,toe[0])*ss(60,82,toe[1])*ss(104,90,toe[1]));d=d-(1-g)*(1-st)*so*math.log1p(math.exp(min((d-lim)/so,40.)));d=min(d,mx);F=K+L*d;r=unit(side-(side@L)*L);h=np.cross(L,r);x=(TIBIA**2-TARSUS**2+d*d)/(2*d);y=math.sqrt(max(TIBIA**2-x*x,0));A=K+L*x+h*y;t1,t2=unit(A-K),unit(F-A);q=s.lq;w=ss(TIBIA-.024,TIBIA+.024,q)[:,None];T=unit(t1*(1-w)+t2*w);dq=np.diff(q,prepend=0.)[:,None];C=K+np.cumsum(T*dq,0);end=K+(t1*TIBIA+t2*TARSUS);i1=np.searchsorted(q,TIBIA+TARSUS)-1;C+=(end-C[min(i1,len(q)-1)])*ss(TIBIA-.05,TIBIA+.05,q)[:,None];C-=r*(sd*.024*ss(.13,0.,q))[:,None];C-=t1*(.026*ss(.15,0.,q))[:,None]                      # the top of the thigh lies inside the belly
       
        Fr=np.cross(r,T);p,n=s.lp;p=p*(1+(fat-1)*s.lw*np.array([1.,0,1.]));z=s.sl['leg%d'%sd];sw=p[...,2]*sd;V[z,:3]=(C[:,None]+Fr[:,None]*p[...,0:1]-T[:,None]*p[...,1:2]+r*sw[...,None]).reshape(-1,3);V[z,3:6]=(Fr[:,None]*n[...,0:1]-T[:,None]*n[...,1:2]+r*(n[...,2]*sd)[...,None]).reshape(-1,3)
        i,j=s.hi,s.hj;q0,n0=p[i,j],n[i,j];sg=np.array([1,-1,sd]);ax=np.stack([Fr[i],T[i],np.broadcast_to(r,(len(i),3))],1);B=C[i]+np.einsum('ni,nij->nj',q0*sg,ax);N=unit(np.einsum('ni,nij->nj',n0*sg,ax));tn=lambda A,B:unit(A-(A*B).sum(1,keepdims=True)*B);D=tn(T[i],N);i2=np.minimum(i+np.round(s.hg.L/(s.lq[1]-s.lq[0])).astype(int),len(s.lq)-1);N2=unit(np.einsum('ni,nij->nj',n[i2,j]*sg,ax));D2=tn(T[i],N2);wr=np.arctan2(-(D2*N).sum(1),(D2*D).sum(1))[:,None];ln=5*D2R;D,N=D*math.cos(ln)+N*math.sin(ln),N*math.cos(ln)-D*math.sin(ln);tt=s.hg.t[None];_,_,_,_,P,Nn=s.sheets(B-N*.0005,D,N,-wr*tt-.06*tt,0*tt+0*q0[:,:1],None,s.hg);z=s.sl['hose%d'%sd];V[z,:3]=P.reshape(-1,3);V[z,3:6]=Nn.reshape(-1,3)
        fold,drop=toe;dr=drop*D2R;fa=math.cos(dr)*Fr[-1]+math.sin(dr)*T[-1];fa=unit(fa);f=unit(fwd*g+fa*(1-g));up=unit(np.array([0,1.,0])*g+unit(np.cross(r,f)*1.)*(1-g)) if 1 else 0;up=unit(up-(up@f)*f);rr=np.cross(f,up);u=s.tq;nn=len(s.ta);o=[];on=[];cu=(1-g)*fold
        for an,ln,ra in s.toes:
            sp=lerp(.16,1.,g*(1-fold)+(1-g)*(1-fold)) if abs(an)<90 else 1.;a_=an*D2R*sp*sd if abs(an)<90 else math.pi-(math.pi-an*D2R)*sd;dh=math.cos(a_)*f+math.sin(a_)*rr;pi0,pi1=lerp(-10,-6,g),lerp(-46*cu-6,5.,g);
            if abs(an)>90:pi0,pi1=lerp(-30,-9,g),lerp(-20,-8,g)
            pt=(pi0*(1-u)+pi1*u)*D2R+(-.16*np.sin(np.clip((u-.84)/.16,0,1)*1.5));t=np.cos(pt)[:,None]*dh+np.sin(pt)[:,None]*up;c=F+up*(.0115 if abs(an)<90 else .018)*0+np.cumsum(t*np.diff(u,prepend=0.)[:,None],0)*ln;lo=c[:,1]-gy;R=ra*fat*(1-.38*u)*(1+.16*np.cos(u*3*TAU+.4)*(u<.86))*np.sqrt(np.clip(1-np.clip((u-.80)/.205,0,1)**1.6,0.0004,1));c=c+np.array([0,1.,0])*(g*(np.maximum(R*.92-SINK-lo,0)))[:,None];n1=np.cross(np.cross(t,up),t);n1=unit(n1);n2=np.cross(t,n1);N=np.cos(s.ta)[None,:,None]*n1[:,None]+np.sin(s.ta)[None,:,None]*n2[:,None];o.append((c[:,None]+N*R[:,None,None]).reshape(-1,3));on.append(N.reshape(-1,3))
        z=s.sl['toe%d'%sd];V[z,:3]=np.concatenate(o);V[z,3:6]=np.concatenate(on)
    # ------------------------------------------------ all together
    def pose(s,p):
        """p: see model.py, REST.   gives the corners in the world"""
        V=s.V0.copy();size=p['size'];cy,sy=math.cos(p['yaw']),math.sin(p['yaw']);f=np.array([cy,0,sy]);r=np.array([-sy,0,cy]);u=np.array([0,1.,0]);a,b=p['pitch']*D2R,p['roll']*D2R;T=math.cos(a)*f+math.sin(a)*u;U=math.cos(a)*u-math.sin(a)*f;U,Q=math.cos(b)*U+math.sin(b)*r,math.cos(b)*r-math.sin(b)*U;M=np.stack([T,U,Q],1);down=M.T@np.array([0,-1.,0])
        # neck: the line it follows, in her own frame
        th=s.Wk@(np.asarray(p['neck'],float)-p['pitch']*(np.arange(8)>=0))*D2R;w0=ss(0,.10,(s.gx-.08)/.78);th=th*w0;ps=s.Wk@(np.asarray(p['nyaw'],float))*D2R*w0;gx=s.gx;t=np.stack([np.cos(th)*np.cos(ps),np.sin(th),np.cos(th)*np.sin(ps)],1);n=np.stack([-np.sin(th)*np.cos(ps),np.cos(th),-np.sin(th)*np.sin(ps)],1);rr=np.stack([-np.sin(ps),0*ps,np.cos(ps)],1);tl=p['tilt']*D2R*ss(.45,.95,(gx-.08)/.78)[:,None];n,rr=n*np.cos(tl)+rr*np.sin(tl),rr*np.cos(tl)-n*np.sin(tl);dx=gx[1]-gx[0];m=.5*(t+np.concatenate([t[:1],t[:-1]]));m[0]=0;C=np.array([.08,0,0])+np.cumsum(m,0)*dx
        for nm,x,P,N,nj in s.skin:
            q=np.clip((x-.08)/dx,0,len(gx)-1.0001);i=q.astype(int);e=(q-i)[:,None];g=lambda a:a[i]*(1-e)+a[i+1]*e;c,t_,n_,r_=g(C),unit(g(t)),unit(g(n)),unit(g(rr));ov=np.where(x<.08,x-.08,np.where(x>.86,x-.86,0.))[:,None];c=c+t_*ov;R=np.stack([t_,n_,r_],2);z=s.sl[nm];R=np.repeat(R,nj,0);V[z,:3]=np.einsum('nij,nj->ni',R,P)+np.repeat(c,nj,0);V[z,3:6]=np.einsum('nij,nj->ni',R,N)
        s._head(V,(C[-1],t[-1],n[-1],rr[-1]),p['blink'],p['jaw']*D2R,p.get('glint',1.)*float(ss(.75,.35,p['blink'])));s.wings(V,p,down);p=dict(p,hang=s._hang(p,M,size));s.rest(V,p,down)
        z=slice(0,s.sl['leg1'].start);V[z,:3]=V[z,:3]@M.T;V[z,3:6]=V[z,3:6]@M.T
        for k,sd in enumerate((1,-1)):
            K=M@(np.array([.026,-.088,.052*sd])+0);ft=p['feet'][k];F=np.asarray(ft['at'],float)
            if ft.get('body',0):F=K+M@F
            else:F=(F-np.asarray(p['pos'],float))/size
            yw=ft.get('yaw',p['yaw']);s.leg(V,sd,K,F,Q,np.array([math.cos(yw),0,math.sin(yw)]),ft['g'],ft['toe'],-p['pos'][1]/size,p.get('leg',1.))
        V[:,:3]=V[:,:3]*size+np.asarray(p['pos'],np.float32);return V
    def _hang(s,p,M,size):
        """how much her belly feathers hang over the thighs: fully when the legs are under her, not in flight"""
        o=0.
        for k,sd in enumerate((1,-1)):
            ft=p['feet'][k];F=np.asarray(ft['at'],float);F=M@F if ft.get('body',0) else (F-np.asarray(p['pos'],float))/size-M@np.array([.026,-.088,.052*sd]);o+=.5*float(ss(.05,.60,-F[1]/(np.linalg.norm(F)+1e-9)))
        return .10+.90*o
    def head_at(s,p):
        V=s.pose(p);return V[s.sl['eye1'],:3].mean(0),V[s.sl['billu'],:3][-1]
