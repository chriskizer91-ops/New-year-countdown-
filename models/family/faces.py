"""the heads at work: put on the bodies, and what they can do.   model.py calls it; heads.npz is made by sculpt_heads.py
   what a face shows is held in a few numbers of the pose o:  sm quiet smile .. 1 broad   wo wonder, lips a little open   bw blowing   te tenderness   br brows up   li lids down (1 shut)   gz eyes up, to the left (radians)"""
import os,json,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
NAMES=['open','jaw','smile','round','puff','low','brow','inner','line']
SKIN,EYE,HAIR,FUR,GLINT,HATKNIT,HATWOOL=range(24,31);GRAIN=(HAIR,FUR,HATKNIT)                 # material numbers of heads.  0..23 belong to bodies
_D={}
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def mats(M):
    """the materials of the bodies, and after them ours"""
    import bodies as b
    M=list(M)[:24];M+=[b.mat()]*(24-len(M));return M+[b.mat(.62,.40,.22,.55,.10),b.mat(.60,.10,0,.30,0,0),b.mat(.56,.34,.22,.32,.18,grain='pores',per=1200,deep=.00007,silk=.34),b.mat(.70,.22,.10,.25,.10,grain='pores',per=1200,deep=.00005),b.mat(.5,0,0,0,0,0,light=(1.25,.98,.62)),b.mat(.92,.4,1.,.2,.08,grain='knit',per=150,deep=.0010),b.mat(.92,.4,.9,.2,.10,grain='pores',per=520,deep=.0003)]
# ---------------------------------------------------------------- the file
def save(D,f):
    from pack import sq,planes,octa,order
    out={};meta={}
    for w,d in D.items():
        X=np.asarray(d['X'],float);o,new,I=order(X,d['I'],d['m'].astype(np.int64));I=new[I];far=new[d['far']];X=X[o];lo=X.min(0);sc=float(np.ptp(X,0).max());p=lambda k,a:out.__setitem__(w+'_'+k,sq(a));zz=lambda v:((v<<1)^(v>>31)).astype(np.uint32)
        Xi=np.round((X-lo)/sc*65535).astype(np.int32);p('X',planes(zz(np.diff(Xi,axis=0,prepend=0)).astype(np.uint32)));p('N',np.diff(octa(d['N'][o]),axis=0,prepend=np.int8(0)).T);C=np.round(np.sqrt(np.clip(d['col'][o],0,1))*255).astype(np.uint8);p('col',np.diff(C,axis=0,prepend=np.uint8(0)).T);p('ao',np.diff(np.round(d['ao'][o]*255).astype(np.uint8),prepend=np.uint8(0)));p('st',planes(np.round(np.stack([d['s'][o],d['t'][o]],1)*4000).clip(-32000,32000).astype(np.int16)));p('m',d['m'][o].astype(np.uint8));p('loose',np.round(d['loose'][o]*255).astype(np.uint8));p('ix',d['ix'][o].astype(np.uint8).T);p('w',np.round(d['w'][o]*255).astype(np.uint8).T)
        R=I.astype(np.int64);hi=np.maximum.accumulate(R.ravel());p('I',planes(zz((np.r_[-1,hi[:-1]]+1-R.ravel()).astype(np.int32))));p('far',planes(zz(np.diff(far.ravel().astype(np.int64),prepend=0).astype(np.int32))));mo={}
        for k in NAMES:i,Dx,Dn=d['mood'][k];j=np.argsort(new[i]);i=new[i][j];p('mi_'+k,planes(np.diff(i,prepend=0).astype(np.uint32)));q=float(np.abs(Dx).max());p('mx_'+k,planes(np.round(Dx[j]/q*32000).astype(np.int16)));p('mn_'+k,np.round(np.clip(Dn[j],-1.27,1.27)*100).astype(np.int8).T);mo[k]=(len(i),q)
        meta[w]=dict(n=len(X),t=len(I),f=len(far),lo=lo.tolist(),sc=sc,mood=mo,**d['meta'])
    out['meta']=np.frombuffer(json.dumps(meta).encode(),np.uint8);np.savez(f,**out)
def load(f=None):
    from pack import un,deocta
    z=np.load(f or HERE+'/heads.npz');M=json.loads(z['meta'].tobytes());O={};uz=lambda v:((v>>1).astype(np.int64)^-(v&1).astype(np.int64))
    for w,m in M.items():
        g=lambda a,dt,sh:un(z[w+'_'+a],dt,sh);wide=lambda a,by,c,dt:np.ascontiguousarray(g(a,np.uint8,(by,-1)).T).reshape(c,-1).view(dt);n=m['n'];d={}
        d['X']=(np.cumsum(uz(wide('X',12,n,np.uint32)),0)/65535*m['sc']+np.array(m['lo'])).astype(np.float32);d['N']=deocta(np.cumsum(g('N',np.int8,(2,n)).T,0,dtype=np.int8)).astype(np.float32);d['col']=((np.cumsum(g('col',np.uint8,(3,n)).T,0,dtype=np.uint8)/255.)**2).astype(np.float32);d['ao']=np.cumsum(g('ao',np.uint8,(n,)),dtype=np.uint8).astype(np.float32)/255;st=wide('st',4,n,np.int16).astype(np.float32)/4000;d['s'],d['t']=st[:,0],st[:,1];d['m']=g('m',np.uint8,(n,)).copy();d['loose']=g('loose',np.uint8,(n,)).astype(np.float32)/255;d['ix']=g('ix',np.uint8,(4,n)).T.astype(np.int64);v=g('w',np.uint8,(4,n)).T.astype(np.float32);d['w']=v/v.sum(1,keepdims=True)
        e=uz(wide('I',4,m['t']*3,np.uint32).ravel());new=e==0;hi=np.cumsum(new)-1;d['I']=np.where(new,hi,hi+1-e).reshape(-1,3).astype(np.uint32);d['far']=np.cumsum(uz(wide('far',4,m['f']*3,np.uint32).ravel())).reshape(-1,3).astype(np.uint32);d['mood']={}
        for k,(c,q) in m['mood'].items():i=np.cumsum(wide('mi_'+k,4,c,np.uint32).ravel().astype(np.int64));d['mood'][k]=(i,wide('mx_'+k,6,c,np.int16).astype(np.float32)/32000*q,g('mn_'+k,np.int8,(3,c)).T.astype(np.float32)/100)
        O[w]=d
    return O,M
def put(O,M,f=None):
    """the old heads come off (everything that hangs on the head alone, skin, eyes, hair), the new ones go on.   O,M: what pack.load gave"""
    H,HM=load(f)
    for w,h in H.items():
        d=O[w];m=M[w];n=len(d['X']);e=np.array(m['J']['eyes']);u=d['X']-e;alone=(d['w'][:,0]>.99)&np.isin(d['ix'][:,0],(4,5,6,7,8));off=np.isin(d['m'],(0,1,2))|(alone&(u[:,1]>-.10));new=np.cumsum(~off)-1;keep=~off
        for k in('I','far'):T=d[k];d[k]=new[T[keep[T].all(1)]].astype(np.uint32)
        for k in('X','N','col','ao','ix','w','m','loose','s','t'):d[k]=d[k][keep]
        n=len(d['X']);sh=(e-np.array(HM[w]['at'])).astype(np.float32);h['X']=h['X']+sh
        for k in('X','N','col','ao','ix','w','m','loose','s','t'):d[k]=np.concatenate([d[k],h[k].astype(d[k].dtype)])
        for k in('I','far'):d[k]=np.concatenate([d[k],h[k]+n]).astype(np.uint32)
        d['mood']={k:(i+n,a,b) for k,(i,a,b) in h['mood'].items()}
        for k in('eye','eyr','open','mouth','iris'):m[k]=HM[w][k]
        m['at']=e.tolist()
    return O,M
# ---------------------------------------------------------------- at every second
def moods(o):
    """how much of each movement: from the numbers of the pose"""
    c=lambda k,d=0.:float(np.clip(o.get(k,d),0,1.2));sm,wo,bw,te,br=c('sm'),c('wo'),c('bw'),c('te'),float(o.get('br',0.));fr=(1-.70*min(wo,1))*(1-min(bw,1));s=sm**1.6*fr;up=max(float(o['gz'][0]),0.)
    li=float(o.get('_li',0.));return dict(open=.42*wo*(1-bw),jaw=.42*wo*(1-bw),round=.34*wo*(1-bw)+bw,puff=bw,smile=s+.35*te*fr,low=min((.58*s+.45*te+.40*bw+1.1*up)*(1-li)+.36*li,1.1),brow=.55*br+.60*wo,inner=.75*te+.30*wo+.55*bw,line=min(bw*1.25,1.))
def move(V,L,m,o):
    """the face of this moment: V the body at rest (changed), L the level of detail it belongs to"""
    for a,k in moods(o).items():
        if abs(k)>.001:
            i,D,Dn=L['mo'][a]
            if a=='line':V[i,6:9]+=D*k
            else:V[i,:3]+=D*k;V[i,3:6]+=Dn*k
    turnlids(V,L,m,o.get('_ld',0.))
def gaze(gz,cross=0.):
    """eyes never roll away: the head does the rest"""
    a=float(gz[0]);a=.19*math.tanh(a/.19) if a>0 else .36*math.tanh(a/.36);b=.40*math.tanh(float(gz[1])/.40);return a,b
def lids(o,m,bl,a):
    """how far the upper lids turn: they go with the eyes, and shut softly.  a: eyes up"""
    q=np.array(m['open'])/m['eyr'];shut=math.asin(min(.98,q[1]))+math.asin(min(.98,q[2]))*.70;o['_li']=bl;h=.16*min(max(float(o.get('te',0.)),0),1)+.05*min(max(float(o.get('sm',0.)),0),1)-.10*min(max(float(o.get('wo',0.)),0),1);x=h+(1-h)*bl;o['_ld']=-a*.80*(1-bl)+x*shut;return o['_ld']
def turnlids(V,L,m,th):
    """a lid slides over the ball.  bones alone would cut through it half way, so every spot is set where, after the bones, it is right"""
    if abs(th)<1e-4:return
    if '_lid' not in L:
        k=np.isin(L['ix'],(7,8));w=(L['w']*k).sum(1);i=np.nonzero(w>.002)[0];L['_lid']=(i,w[i].astype(float),np.where((L['ix'][i]*k[i]).max(1)==7,1.,-1.))
        # skin that gets stretched over the ball lies a little further out, or the ball would look through between two corners
        X=L['V'][:,:3]-np.array(m['at']);sx=np.where(X[:,0]>0,1.,-1.);u=X-np.array(m['eye'])*np.stack([sx,0*sx+1,0*sx+1],1);r=np.linalg.norm(u,axis=1)/m['eyr'];q=np.isin(L['V'][:,9],(SKIN,))&(r>.93)&(r<1.05)&(u[:,1]>-.1*m['eyr'])&(u[:,2]>.1*m['eyr'])&((u*L['V'][:,3:6]).sum(1)>.25*r*m['eyr']);j=np.nonzero(q)[0];L['_out']=(j,u[j]*((1.05-r[j])*.9/r[j])[:,None])
        d=u/np.maximum(np.linalg.norm(u,axis=1),1e-9)[:,None];s_=(L['V'][:,9]==SKIN)&(u[:,2]>0)&((d*L['V'][:,3:6]).sum(1)>-.45)&(r>.99)&(r<1.9);from scipy.spatial import cKDTree;c=np.nonzero(s_)[0];near=cKDTree(L['V'][s_&(w>.002),:3]).query(L['V'][c,:3])[0]/m['eyr'];f=np.zeros(len(w));f[c]=np.exp(-(near/.17)**2)*(u[c,1]>-.35*m['eyr'])       # the seam lies in skin that keeps still: on the lid every step would be drawn out into stripes
        j=np.nonzero(f>.01)[0];l=np.nonzero((L['V'][:,9]==FUR)&(w>.002))[0];L['_ball']=(j,d[j],f[j][:,None]*.95,l,d[l]*(.0016+.0016*ss(.40,-.10,d[l,0]*sx[l]))[:,None])
    j,D=L['_out'];V[j,:3]+=D*min(abs(th)/.10,1.)
    k=float(ss(.25,.85,th))                                                                         # a shut lid is a smooth ball, and the lashes lie on its edge
    if k>0:j,d,f,l,dl=L['_ball'];f=f*k;q=V[j,3:6]*(1-f)+d*f;V[j,3:6]=q/np.maximum(np.linalg.norm(q,axis=1),1e-9)[:,None];V[j,10]=np.maximum(V[j,10],.84*f[:,0]);V[l,:3]+=dl*k
    i,w,sg=L['_lid'];e=np.array(m['at'])+np.array(m['eye'])*np.stack([sg,0*sg+1,0*sg+1],1);y,z=(V[i,:3]-e)[:,1:].T;c,s=np.cos(w*th),np.sin(w*th);ty,tz=c*y-s*z,s*y+c*z;a,b=1-w+w*math.cos(th),w*math.sin(th);d=np.maximum(a*a+b*b,.02);V[i,1]=(a*ty+b*tz)/d+e[:,1];V[i,2]=(a*tz-b*ty)/d+e[:,2]
def glint(V,m,L,o,power):
    """one lantern in every eye, on the same side of both: it stands between where the eye looks and where the light is.   V rest (changed), L where the light is, seen from the head"""
    i=np.nonzero(V[:,9]==GLINT)[0]
    if not len(i):return
    a,b=gaze(o['gz']);c=np.array([math.sin(b)*math.cos(a),math.sin(a),math.cos(b)*math.cos(a)]);L=np.asarray(L,float);L=L/(np.linalg.norm(L)+1e-9);h=c*1.35+(L*np.array([.75,.55,.5])+np.array([0,.34,0]));h=h/np.linalg.norm(h)
    # as the eye itself sees it: undo its turn (first about y, then about x)
    x,y,z=h;x,z=x*math.cos(b)-z*math.sin(b),x*math.sin(b)+z*math.cos(b);y,z=y*math.cos(a)-z*math.sin(a),y*math.sin(a)+z*math.cos(a);v=np.array([x,y]);r=np.linalg.norm(v)+1e-9;mx=m['iris']*.60;v=v/r*mx*math.tanh(r/mx);x,y=v;z=math.sqrt(max(1-x*x-y*y,.01));ax=np.array([-y,x,0.]);s=np.linalg.norm(ax);an=math.atan2(s,z);k=ax/max(s,1e-9)
    K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);R=np.eye(3)+math.sin(an)*K+(1-math.cos(an))*(K@K)
    for sg in(1,-1):e=np.array(m['at'])+np.array(m['eye'])*[sg,1,1];j=i[(V[i,0]-m['at'][0])*sg>0];V[j,:3]=(V[j,:3]-e)@R.T+e;V[j,3:6]=V[j,3:6]@R.T
    V[i,13]=power*(1-min(max((float(o.get('_li',0.))-.45)/.3,0.),1.))
def blink(T,ph):
    """now and then, softly: a third of a second"""
    o=1.
    for per,off in((4.7,ph*1.7),(7.9,ph*2.9)):u=(T+off)%per-.5*per;o*=1-math.exp(-(u/.125)**2)
    return 1-o
