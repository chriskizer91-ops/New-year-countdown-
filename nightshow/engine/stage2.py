"""the bigger stage: everything of stage.py, and whales, northern lights, stars that move, true depth.   picture(scene)"""
from stage import *
import levi
C.birds.argtypes=[p,i,i,p,p,i,p,i,p];C.ztest.argtypes=[p];C.aurora.argtypes=[p,i,i,p,p,i,i];C.whale.argtypes=[p,p,i,i,p,p,i,p,i,i,i,p,p,p,i,p,p,f,f,f,f,f,p,f,p]
C.bodyv.argtypes=[p,p,i,i,p,p,i,p,i,i,i,p,p,p,p,p,i,p,p,p,f,f,f,p]
C.rig.argtypes=[p,p,i,i,p,p,i,i,i,i,p,p,p,p,p,p,p,p,p,i,p,f,p,f]
# water close up: see near.ispc.  a moment may hold  near=, beads= and bodies with clear=True;  models/water/model.py makes all three
class Env(ct.Structure):_fields_=[('p',p),('n',i),('lv',i),('off',i*14)]+[(k,f) for k in 'fr fg fb r0 sx sy sz fake pop'.split()]+[('cau',p),('flo',p),('cn',i),('fn',i)]+[(k,f) for k in 'x0 z0 size deep'.split()]
class Near(ct.Structure):_fields_=[('x0',f),('z0',f),('size',f),('n',i),('h',p),('cau',p),('fn',i),('flv',i),('foff',i*14),('f',p)]+[(k,f) for k in 'hi lo peak deep caus glint wetk tr tg tb sub lk'.split()]
C.envpack.argtypes=[p,i,p,p,p,p,p,i];C.clear_tree.argtypes=[p,p,i,p,p];C.clearv.argtypes=[p,p,i,i,p,p,i,p,p,i,p,p,f,f,i,i];C.beads.argtypes=[p,p,i,i,p,p,i,i,p,p,f,f,i];C.mips4.argtypes=[p,i,p,i];C.bokeh.argtypes=[f];C.planeblur.argtypes=[p,i,i,p,p];C.water2.argtypes=[p,p,i,i,p,p,p,p,p,p,i,i,i,i,p,i,p,i,i,p,i,i,f]
EDGES=hasattr(C,'edges_strips') and os.environ.get('EDGES','1')!='0'                         # a painter that does not know them yet paints as before
if EDGES:C.edges_open.argtypes=[p,p,i,i,f,i];C.edges_bodies.restype=p;C.edges_strips.restype=p
class Wat2(ct.Structure):_fields_=Wat._fields_+[('rim',p),('col',p)]
def chain(n,ch,least=4):
    o=[];t=0
    while n>=least:o.append(t);t+=n*n*ch;n//=2
    return o,t
SKIN=None
def whale_mesh(pose,scale=1.,shift=(0,0,0)):
    """a pose in the whale's own space (x forward y left z up, metres) -> vertices in the world, scale times as big"""
    global SKIN
    if SKIN is None:SKIN=levi.Skin()
    V=SKIN(pose);o=np.empty((len(V),9),np.float32);o[:,0]=V[:,0]*scale+shift[0];o[:,1]=V[:,2]*scale+shift[1];o[:,2]=-V[:,1]*scale+shift[2];o[:,3]=V[:,3];o[:,4]=V[:,5];o[:,5]=-V[:,4];o[:,6:]=V[:,6:];T=lambda q:np.array([q[0]*scale+shift[0],q[2]*scale+shift[1],-q[1]*scale+shift[2]]);S=[(T(a),T(b)) for a,b,_ in SKIN.S];return np.ascontiguousarray(o),S
def world2whale(pts,scale,shift=(0,0,0)):
    q=(np.asarray(pts,float)-np.asarray(shift))/scale;return np.stack([q[:,0],-q[:,2],q[:,1]],1)
def turn(d,ax,a):
    """turn directions round an axis"""
    ax=np.asarray(ax,float)/np.linalg.norm(ax);c,s=math.cos(a),math.sin(a);return d*c+np.cross(ax,d)*s+np.outer(d@ax,ax)*(1-c)
class Stage2(Stage):
    C.leviathan.argtypes=[p,p,i,i,p,p,i,p,i,i,i,p,p,p,p,i,p,p,p,p,f,p];C.levi_sheet.argtypes=[p,p,i,i,f,p]
    def near_whale(s,X,Z,w,h,cc,wq,q,un,S,S2,wl,amb,ln,t,deep):
        nq=wq['near'];V=nq['V'];hue=np.array(wq.get('hue',(.55,.50,1.,.35,.75,1.)),np.float32);pr=np.array([wq['scale'],wq.get('glow',1.),t,wq.get('wave',-99.),wq.get('lit',1.),*nq['prm']],np.float32);pr=np.concatenate([pr,np.array([0.,1.,0.,0.,0.,.035],np.float32)[max(len(pr)-14,0):],np.zeros(8,np.float32)])
        for mode in((2,1) if un else (0,)):
            if mode==2 and V[:,1].min()>0 or mode!=2 and V[:,1].max()<0:continue
            fd=wq.get('fade',1.)*(wq.get('mirror',1.) if mode==1 else 1.)
            if fd>0:C.leviathan(P(X),P(Z),w,h,ct.byref(cc),P(V),len(V),P(nq['I']),len(nq['I'])//3,mode,wq.get('ss',q.get('wss',2)),ct.byref(nq['M']),ct.byref(S),ct.byref(S2),P(wl),len(wl),P(amb),ct.byref(ln),P(pr),P(hue),fd,P(deep))
    def picture(s,q):
        """as stage.py, and:  whales=[dict(V,scale,glow,wave,lit,hue(6),fade,S)]  aurora=(n,6) rows  wheel=angle of the stars, trail=(angle,copies)  shoot=extra star rows
           bodies=[body(...)] any sculpted body, see bodies.py
           parts (n,11): streaks with depth, drawn above and mirrored below;  partsU: only below;  behind, afterU, after: hooks"""
        W,H=s.W,s.H;cq=q['cam'];c=camera(cq[0],cq[1],cq[2],W,H,cq[3] if len(cq)>3 else 0.);mx,my=s.mx,s.my;UW,UH=W+2*mx,H+2*my;cu=Cam.from_buffer_copy(c);cu.cx+=mx;cu.cy+=my;t=q.get('t',0.);br=ct.byref
        S=Sky(s.sky.ctypes.data,s.sky.shape[1],s.sky.shape[0],q.get('turn',.889),q.get('gsky',.6));S2=Sky(s.sk2.ctypes.data,512,64,S.turn,S.gain);S3=Sky(s.sk3.ctypes.data,512,64,S.turn,S.gain);ln=Lens(q.get('focus',60.),q.get('K',0.)*H/1080,q.get('maxc',70.)*H/1080)
        B=np.zeros((H,W,3),np.float32);U=np.zeros((UH,UW,3),np.float32);D=np.full((UH,UW),3000.,np.float32);DA=np.full((H,W),3000.,np.float32);C.sky_fill(P(B),W,H,br(c),br(S),0,H,0);C.sky_fill(P(U),UW,UH,br(cu),br(S),0,UH,1);sb=min(max(ln.K*abs(1/3000-1/ln.focus),0),ln.maxc)
        st=s.star_list(S.turn,t,H).copy();gs=q.get('gstar',1.)*.055*(H/1080)**2;wh=q.get('wheel',0.);tr=q.get('trail')
        if gs>0:
            for j in range(tr[1] if tr else 1):
                sj=st.copy()
                if wh or tr:d=turn(sj[:,:3].astype(float),q.get('pole',(.25,.62,-.74)),wh-(tr[0]*j/tr[1] if tr else 0));up=d[:,1]>0;sj=sj[up];sj[:,:3]=d[up];sj[:,3:6]=s.st0[up]*(1-np.exp(-np.maximum(d[up,1:2],0)*9))
                g=gs/(1 if not tr else tr[1]**.62);sj[:,6]=np.sqrt(sj[:,6]**2+(sb*.5)**2);sj=np.ascontiguousarray(sj.astype(np.float32));C.stars(P(B),W,H,br(c),P(sj),len(sj),0,g);C.stars(P(U),UW,UH,br(cu),P(sj),len(sj),1,g)
        if q.get('shoot') is not None and len(q['shoot']):z=np.ascontiguousarray(np.asarray(q['shoot'],np.float32));C.stars(P(B),W,H,br(c),P(z),len(z),0,(H/1080)**2);C.stars(P(U),UW,UH,br(cu),P(z),len(z),1,(H/1080)**2)
        for a in q.get('aurora',[]):
            a=np.ascontiguousarray(np.asarray(a,np.float32));C.aurora(P(B),W,H,br(c),P(a),len(a),0);C.aurora(P(U),UW,UH,br(cu),P(a),len(a),1)
        if sb>1.2:B=cv2.GaussianBlur(B,(0,0),sb*.45);U=cv2.GaussianBlur(U,(0,0),sb*.45)
        E30=np.zeros((0,30),np.float32);A=np.asarray(q.get('A',E30),np.float32).reshape(-1,30);Ad=np.asarray(q.get('Ad',[]),np.int32);UL=np.asarray(q.get('U',E30),np.float32).reshape(-1,30);Ud=np.asarray(q.get('Ud',[]),np.int32);eye=np.array(cq[0]);fw=np.array([c.fx,c.fy,c.fz])
        T=q.get('truck');lg=self_light(A,UL,q);L=q.get('lights')
        if L is not None and len(L):lg=np.ascontiguousarray(np.concatenate([lg,np.asarray(L,np.float32)]).astype(np.float32))
        tl=lg.copy();tl[:,3:]*=q.get('tl',1.);wl=lg if len(lg)<90 else lg[np.argsort(-lg[:,3:].sum(1))[:90]];wl=np.ascontiguousarray(wl.copy());wl0=wl.copy();wl[:,3:]*=q.get('wl',1.)*max(1.,lg[:,4].sum()/max(wl[:,4].sum(),1e-9));amb=np.array(q.get('tamb',[[.010,.008,.022],[.006,.005,.014],[.004,.0015,.003],[.0,.0,.0]]),np.float32).ravel()*q.get('tambk',1.);deep=np.array(q.get('deep',(.004,.007,.022,.10)),np.float32)
        if q.get('behind'):q['behind'](U,cu,1);q['behind'](B,c,0)
        PT=np.ascontiguousarray(np.asarray(q.get('parts',np.zeros((0,11))),np.float32).reshape(-1,11));BF=PT[:,10]<-5;BR=PT[BF].copy();PT=np.ascontiguousarray(PT[~BF]) # BIRDROWS
        if len(BR):BR[:,3:6]=BR[:,:3]-BR[:,3:6];BR[:,10]=-BR[:,10]-10;BR=np.ascontiguousarray(BR)
        kd=np.array(q.get('birdkey',(-.15,.55,-.82)),float);kd=np.ascontiguousarray((kd/np.linalg.norm(kd)).astype(np.float32));PM=PT.copy();PM[:,[1,4]]*=-1;PU=q.get('partsU');PM=np.ascontiguousarray(np.concatenate([PM,np.asarray(PU,np.float32)])) if PU is not None and len(PU) else PM
        CL=[b for b in q.get('bodies',[]) if b.get('clear')];BD=q.get('beads');BD=None if BD is None or not len(BD) else np.asarray(BD,np.float32).reshape(-1,11);NR=q.get('near');EV=None
        for b in CL:
            if 'tree' not in b:n_=len(b['I'])//3;nd=np.empty((2*n_+2,8),np.float32);tr_=np.empty(n_*3,np.uint32);k_=C.clear_tree(P(b['V']),P(b['I']),n_,P(nd),P(tr_));b['tree']=(nd[:k_].copy(),tr_)
        def world(X,Z,w,h,cc,L_,d,un,ln=ln,env=False):
            if EDGES and not env:C.edges_open(P(X),P(Z),w,h,q.get('expo',9.)*q.get('edge',4.),un)      # soft edges, see edges.inc
            C.ztest(None)
            for wq in q.get('whales',[]):
                if wq.get('near') is not None:s.near_whale(X,Z,w,h,cc,wq,q,un,S,S2,wl,amb,ln,t,deep);continue            # the finer one of models/whale
                V=wq['V'];hue=np.array(wq.get('hue',(.55,.50,1.,.35,.75,1.)),np.float32);w_ss=q.get('wss',2)
                for mode in((2,1) if un else (0,)):
                    if mode==2 and V[:,1].min()>0 or mode!=2 and V[:,1].max()<0:continue
                    fd=wq.get('fade',1.)*(wq.get('mirror',1.) if mode==1 else 1.)
                    if fd>0:C.whale(P(X),P(Z),w,h,br(cc),P(V),len(V),P(SKIN.I),len(SKIN.I)//3,mode,w_ss,br(S),br(S2),P(wl),len(wl),P(amb),br(ln),wq['scale'],wq.get('glow',1.),t,wq.get('wave',-99.),wq.get('lit',1.),P(hue),fd,P(deep))
            own=T.get('own') if T is not None else None                                            # a truck that brings its own painter: solid first, people in it and round it, then its glass
            if own:own.scene=(L_,d,s,q);own(0,P(X),P(Z),w,h,br(cc),un,br(S),br(S2),br(S3),tl,amb,br(ln),t)
            for bq in q.get('bodies',[]):
                if bq.get('clear'):continue
                V=bq['V'];kb=np.array(bq.get('key',(0,1,.3,0,0,0)),np.float32);bv=wl0.copy();bv[:,3:]*=bq.get('bl',9.);am=np.ascontiguousarray((amb*bq.get('amb',.75)).astype(np.float32))
                for mode in((2,1) if un else (0,)):
                    if mode==2 and V[:,1].min()>0 or mode!=2 and V[:,1].max()<0:continue
                    fd=bq.get('fade',1.)*(bq.get('mirror',1.) if mode==1 else 1.)
                    if fd>0:C.bodyv(P(X),P(Z),w,h,br(cc),P(V),len(V),P(bq['I']),len(bq['I'])//3,mode,bq.get('ss',2),P(bq['M']),br(S),br(S2),br(S3),P(bv),len(bv),P(am),br(ln),P(kb),t,bq.get('glow',1.),fd,P(deep))
            if T is not None and not own:
                pp,n=s.truck_parts(T);pr=props(T.get('lampsU',T.get('lamps',1.)) if un else T.get('lamps',1.),T.get('brake',0.));mud=np.array(T.get('mud',[.5,1.2]),np.float32);C.truck(P(X),P(Z),w,h,br(cc),pp,n,un,q.get('tss',2),P(pr),br(S),br(S2),br(S3),P(tl),len(tl),P(amb),.55,br(ln),T['x'],1.2,T['z'],P(mud))
            C.ztest(P(Z))
            if len(L_):z=(L_[:,:3]-eye)@fw;o=np.argsort(-z,kind='stable');L2,d2=np.ascontiguousarray(L_[o]),np.ascontiguousarray(d[o]);C.lantern_round(ct.c_float(q.get('round',0.)));C.lanterns(P(X),P(Z),w,h,br(cc),P(L2),P(d2),len(L2),br(ln),P(s.paper),s.paper.shape[0],P(s.dec),512,s.best);C.lantern_round(ct.c_float(0.))
            if own:own(1,P(X),P(Z),w,h,br(cc),un,br(S),br(S2),br(S3),tl,amb,br(ln),t)
            if len(BR):C.birds(P(X),w,h,br(cc),P(BR),len(BR),br(ln),un,P(kd))
            if EV is not None and not env:
                it=[(-float((b['V'][:,:3].mean(0)-eye)@fw),b) for b in CL]
                if BD is not None:z_=-((BD[:,:3]-eye)@fw);o=np.argsort(z_,kind='stable');it+=[(float(z_[k[0]]),np.ascontiguousarray(BD[k])) for k in (o if CL else [o]) for k in [np.atleast_1d(k)] if len(k)]
                for _,b in sorted(it,key=lambda a:a[0]):
                    if isinstance(b,dict):
                        if not un or b.get('mirror',1.)>0:C.clearv(P(X),P(Z),w,h,br(cc),P(b['V']),len(b['V']),P(b['tree'][1]),P(b['tree'][0]),un,br(EV),br(ln),b.get('fade',1.)*(b.get('mirror',1.) if un else 1.),b.get('ior',1.333),b.get('most',8),b.get('see',1))
                    else:C.beads(P(X),P(Z),w,h,br(cc),P(b),len(b),un,br(EV),br(ln),t,q.get('ior',1.333),q.get('bss',2))
            Q=PM if un else PT
            if len(Q):C.drops(P(X),w,h,br(cc),P(Q),len(Q),br(ln),-1 if un else 1)
            C.ztest(None)
            if EDGES:C.edges_close()
        C.bokeh(q.get('bokeh',9. if CL or BD is not None or NR is not None else 3.2))
        if CL or BD is not None or NR is not None:EV=s.around(q,S,world,A,Ad,lg,CL,BD,NR,t,s_=(gs,wh,tr) if gs>0 else None)
        world(U,D,UW,UH,cu,UL,Ud,1)
        if q.get('afterU'):q['afterU'](U,cu)
        es=8.;EW,EH=int(W/es)+2,int(H/es)+2;X,Y=np.meshgrid((np.arange(EW)+.5)*es,(np.arange(EH)+.5)*es);a=(X-c.cx)/c.f;b=(c.cy-Y)/c.f;dy=c.fy+a*c.ry+b*c.uy;tt=np.where(dy<-1e-4,c.py/np.maximum(-dy,1e-4),1e4);tt=np.minimum(tt,1e4);px=(c.px+(c.fx+a*c.rx+b*c.ux)*tt).astype(np.float32).ravel();pz=(c.pz+(c.fz+a*c.rz+b*c.uz)*tt).astype(np.float32).ravel();E=np.zeros((5,EW*EH),np.float32);C.ground_light(P(px),P(pz),EW*EH,P(E),P(lg),len(lg))
        if T is not None and T.get('lamps',1.)>0:
            cy,sy=math.cos(T['yaw']),math.sin(T['yaw']);u=(px-T['x'])*cy+(pz-T['z'])*sy-2.6;v=-(px-T['x'])*sy+(pz-T['z'])*cy
            for sd in(-.62,.62):d=np.hypot(u,v-sd)+.1;an=np.arctan2(v-sd,np.maximum(u,.01));g=np.exp(-(an/.30)**2)*(1-np.exp(-(np.maximum(u,0)/1.6)**2))/(1+(d/7.)**2)*(u>0)*T.get('beam',.05)*T.get('lamps',1.);E[0]+=g;E[1]+=g*.90;E[2]+=g*.72
        if T is not None and T.get('ground'):T['ground'](E,px,pz)                                   # light that falls out of its doors
        G=q.get('G');pt=q.get('patch',(0.,0.,1.,0))
        if G is None:G=[np.zeros((2,2,3),np.float32)];pt=(1e9,1e9,1.,2)
        Gp=(p*len(G))(*[g.ctypes.data for g in G]);TT=T or dict(x=1e6,z=1e6,yaw=0.);w=(Wat2 if EDGES else Wat)(pt[0],pt[1],pt[2],pt[3],q.get('amp',.0016),t,q.get('r0',.5),q.get('floor',1.),*q.get('famb',(.0035,.0030,.0085)),q.get('caus',.03),0.,float(EDGES),0,0,TT['x'],TT['z'],math.cos(TT['yaw']),math.sin(TT['yaw']),.62,q.get('rough',0.),*([C.edges_bodies(),C.edges_strips()] if EDGES else []))
        rg=q.get('rough',0.);sv=.24*rg*.39*c.f*.62                                              # the shaken mirror looks at a picture that is already smooth down its length
        if rg>0 and sv>.6:U=np.ascontiguousarray(cv2.GaussianBlur(U,(1,2*int(sv*2.6)+1),sigmaX=.01,sigmaY=sv)) # smooth down
        if NR is not None:
            nn=NR['h'].shape[0];of,_=chain(NR['fn'],4);nr=Near(*pt[:3],nn,NR['h'].ctypes.data,NR['cau'].ctypes.data,NR['fn'],len(of),(i*14)(*of),NR['floor'].ctypes.data,float(NR['h'].max()),float(NR['h'].min()),NR.get('peak',0.),NR['deep'],NR.get('caus',1.),NR.get('glint',.02),NR.get('wet',.8),*NR.get('tint',(6.,3.,2.)),NR.get('sub',.55),NR.get('light',1.));C.water2(P(B),None,W,H,br(c),br(w),br(nr),br(EV),P(U),P(D),UW,UH,mx,my,Gp,len(G),s.saltp,s.sn,len(s.salt),P(E),EW,EH,es)
            if ln.K>0:C.planeblur(P(B),W,H,br(c),br(ln))
        else:C.water(P(B),W,H,0,H,br(c),br(w),P(U),P(D),UW,UH,mx,my,Gp,len(G),s.saltp,s.sn,len(s.salt),P(E),EW,EH,es)
        world(B,DA,W,H,c,A,Ad,0)
        if q.get('after'):q['after'](B,c)
        return s.develop(B,q)
    def around(s,q,S,world,A,Ad,lg,CL,BD,NR,t,s_=None,N=None,M=None):
        """everything that stands round the water, seen from where the water is: what drops show upside down inside them.  one square picture of the whole sky"""
        N=N or q.get('envn',704);M=M or 1024;at=q.get('envat')
        if at is None:X=[b['V'][::97,:3] for b in CL]+([BD[:,:3]] if BD is not None else []);X=np.concatenate(X) if X else None;at=np.asarray(q['cam'][0])*[1,.3,1] if X is None else np.median(X,0)
        at=np.array(at,float);at[1]=max(at[1],.03);F=[];h2=N//2+3;br=ct.byref;ln=Lens(60.,0.,1.)
        for R,U,D in(((0,0,1),(0,1,0),(1,0,0)),((0,0,-1),(0,1,0),(-1,0,0)),((-1,0,0),(0,1,0),(0,0,1)),((1,0,0),(0,1,0),(0,0,-1)),((1,0,0),(0,0,1),(0,1,0))):
            top=D[1]>.5;h=N if top else h2;c=Cam(*at,*R,*U,*D,N/2,N/2,N/2);X=np.zeros((h,N,3),np.float32);Z=np.full((h,N),3000.,np.float32);C.sky_fill(P(X),N,h,br(c),br(S),0,h,0)
            if s_ is not None:
                st=s.star_list(S.turn,t,1080);sj=st
                if s_[1]:d=turn(st[:,:3].astype(float),q.get('pole',(.25,.62,-.74)),s_[1]);up=d[:,1]>0;sj=st[up];sj[:,:3]=d[up]
                sj=np.ascontiguousarray(sj.astype(np.float32));C.stars(P(X),N,h,br(c),P(sj),len(sj),0,.055*q.get('gstar',1.)*q.get('envstar',.30))
            for a in q.get('aurora',[]):a=np.ascontiguousarray(np.asarray(a,np.float32));C.aurora(P(X),N,h,br(c),P(a),len(a),0)
            if q.get('behind'):q['behind'](X,c,0)
            world(X,Z,N,h,c,A,Ad,0,ln=ln,env=True);F.append((X,c,h))
        of,tot=chain(M,3);o=np.empty(tot,np.float32);C.envpack(P(o),M,(p*5)(*[a[0].ctypes.data for a in F]),(Cam*5)(*[a[1] for a in F]),(i*5)(*[N]*5),(i*5)(*[a[2] for a in F]),(i*14)(*of),len(of))
        g=np.zeros(5,np.float32);xz=np.array([at[0],at[2]],np.float32);C.ground_light(P(xz[:1].copy()),P(xz[1:].copy()),1,P(g),P(lg),len(lg));am=q.get('famb',(.0035,.0030,.0085));k=.55*q.get('floor',1.);sd=np.array([g[3],math.sqrt(max(1-g[3]**2-g[4]**2,.05)),g[4]]);sd/=np.linalg.norm(sd)
        lk=NR.get('light',1.) if NR is not None else 1.;e=Env(o.ctypes.data,M,len(of),(i*14)(*of),k*(g[0]*lk+am[0]),k*.94*(g[1]*lk+am[1]),k*.86*(g[2]*lk+am[2]),q.get('r0',.5),*sd,q.get('gather',.35),q.get('pop',1.6));e.keep=(o,F,NR)
        if NR is not None:x0,z0,sz=[float(a) for a in q['patch'][:3]];e.cau=NR['cau'].ctypes.data;l=min(1,int(math.log2(NR['fn']/512)));of_,_=chain(NR['fn'],4);e.flo=NR['floor'].ctypes.data+of_[l]*4;e.cn=NR['h'].shape[0];e.fn=NR['fn']>>l;e.x0,e.z0,e.size,e.deep=x0,z0,sz,NR['deep']
        return e
