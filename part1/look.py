"""pictures of the great moments of part 1, through the cameras of the story.   see star.py
   python3 part1/look.py pictures [24.8 62 …]     full size into part1/pictures, and all.jpg
   SIZE=960x540 python3 part1/look.py still 24.8 …      quick ones;    strip 131.8 132.6 [n]    a strip of small pictures;    measure     how bright, how steady, how even
   the people stand, kneel and hold as the story says, but they do not act yet: that belongs to part1/show.py"""
import sys,os,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from star import *
import star,runner
from runner import *
W,H=runner.W,runner.H;PIC=os.path.join(HERE,'pictures');fam=star.poses(star._other('family'));car=star._other('truck');TR=((-12.5,-19.5),.55)
yaw_=lambda p,q=(4.,0,-17.):math.atan2(q[0]-p[0],-(q[2]-p[2]))
def crew(T,at,acts,wind=.22,lod=0,hands=None,**kw):
    """some of the five as bodies.  at {who:(place,yaw)}, acts {who:[...]} as in models/family; hands(bodies by name) may lay hands before the skins go on"""
    import bodies as b
    q=fam.bodies_at(T,(0,0,0),0.,acts,list(at),at,habits=False);Mt=fam.mats();o=[]
    if hands:hands(q);[x.limbs() for x in q.values()]
    for w,x in q.items():X,I=x.skin(wind,lod);o.append(b.body(X,I,Mt,ss=3 if lod else 2,**kw))
    return o,q
ROUND=dict(smallest=(3.52,0,-16.85),father=(3.64,0,-16.31),child=(3.35,0,-17.34),mother=(3.68,0,-17.86),teen=(4.29,0,-16.06))
def ring(T):return {w:(V(*p),yaw_(p)) for w,p in ROUND.items()}
def people(T):
    j=star.shot(T);S_=star.star(T)['at'];li=star.sees(T,True)
    if j==5:
        t=car.parked(*TR,T,cabin=1.,lamps=0.) if T<64 else truck_(T);st=dict(mother=(.10,1.38),teen=(-1.30,1.55),child=(-.35,1.60),smallest=(-.85,1.42));at={}
        for w,(x,z) in st.items():p=car.world(t,(x,0.,z));p[1]=0;at[w]=(p,math.pi/2+TR[1]-math.pi*.0+{'mother':1.2,'teen':.9,'child':1.5,'smallest':1.75}[w])
        return crew(T,at,{w:[('pocket',float(w!='smallest' and w!='child')),('look',.5,tuple(S_))] for w in at},**li)
    if j==6:
        at={w:(V(x,0,z),math.pi+a) for w,x,z,a in(('father',-5.5,-15,.05),('mother',-4.7,-15.1,0),('teen',-3.95,-14.95,-.05),('child',-3.2,-15.05,.05),('smallest',-2.5,-15,0))};up=(-1.,14.,6.);k=float(ss(90.3,91.0,T))
        return crew(T,at,{'father':[('look',.9,up)],'mother':[('point',float(ss(84.9,85.77,T)),dict(side='R')),('look',.9,up)],'teen':[('pocket',1.),('look',.9,up)],'child':[('point',float(ss(86.2,87.01,T)),dict(side='R')),('look',.9,up)],'smallest':[('turn',-1.2*k),('look',.9,tuple(mix(np.array(up),S_,k)))]},**li)
    if j==7:
        e,a,_=star.lens(T,True);d=a-e;d[1]=0;d/=np.linalg.norm(d);p=e+d*2.3;p[1]=0;s=float(np.linalg.norm(p-V(-2.5,0,-15)));m=float(ss(97.92,97.3,T));return crew(T,dict(smallest=(p,yaw_(p))),dict(smallest=[('walk',m,dict(s=s)),('look',.8,tuple(S_))]),**li)
    if j in(8,9,10,11,12):
        at=ring(T);w_=float(ss(103.0,104.9,T));top=tuple(S_+[.95*float(ss(LET+.3,LET+2.3,T)),.12*float(ss(BURN-.2,BURN+.4,T)),0])      # nobody looks straight up, there a neck does not know which way to turn
        dn=float(ss(107.0,109.6,T));ho=float(ss(122.7,125.0,T));go=float(ss(LET+1.2,LET-.1,T));L5=star.five(T);up_=float(ss(LET,LET+1.6,T));pa=float(ss(117.6,118.5,T)*ss(125.8,123.4,T))
        a=dict(smallest=[('kneel',1.),('knees',1.),('stoop',1-dn),('look',.85*dn-.35*ho,top),('smile',float(ss(101.2,102.,T)*ss(115.6,113,T)+ss(132.0,132.6,T))),('blow',float(star.swell(T,128.75,.45,.35)))])
        if T>111.45:a.update(child=[('crouch',1.),('look',.9,top),('smile',float(ss(132.1,132.9,T)))],father=[('kneel',1.),('look',.9,top),('smile',float(ss(132.3,133.,T)))],mother=[('bend',.9),('look',.9,top),('smile',float(ss(132.4,133.1,T)))],teen=[('bend',.5),('look',.9,top),('smile',float(ss(132.6,133.3,T)))])
        else:at={'smallest':at['smallest']}
        def hands(q):
            if ho<1 and w_>0:star.cup(q['smallest'],S_,w_,open_=float(ss(122.8,124.8,T)),dip=float(ss(107.9,106.5,T)))
            if ho>0:star.hold(q['smallest'],HANDS['smallest'](T),SIZE5[0],ho*go)
            if pa>0:star.hold(q['father'],L5['pos'][0],SIZE5[0],pa)
            for i,w in enumerate(WHO5):
                k=float(ss(LIT[i]-2.8,LIT[i]-1.2,T))*go
                if i and k>0 and w in q:star.hold(q[w],HANDS[w],SIZE5[i],k)
        return crew(T,at,a,hands=hands,**li)
    if j==13:
        at=dict(father=(V(4,0,-17),0.),smallest=(V(4,0,-17),0.),mother=(V(4.9,0,-17.1),0.),child=(V(3.2,0,-16.9),0.),teen=(V(5.7,0,-16.8),.1));up=(5.,16.,-50.);return crew(T,at,dict(father=[('carry',1.),('look',.8,up)],smallest=[('ride',1.),('look',.9,up),('cheer',float(ss(152.9,153.67,T)),dict(side='LR'))],mother=[('look',.9,up)],child=[('cheer',float(ss(148.8,149.53,T))),('look',.8,up)],teen=[('pocket',1.),('look',.9,up)]),**li)
    if j==14:
        at={w:(V(x,0,z),y) for w,x,z,y in(('father',4,-17,0.),('mother',4.9,-17.3,.5),('child',3.2,-16.9,-.6),('teen',5.7,-16.6,1.4))};at['smallest']=at['father'];return crew(T,at,dict(father=[('carry',1.),('up',1.)],smallest=[('ride',1.),('cheer',1.)],mother=[('up',1.)],child=[('cheer',1.)],teen=[('up',1.)]),lod=1,**li)
    if j==15 and T<176:
        at={w:(V(x,0,z),y) for w,x,z,y in(('father',-1.5,2.4,.1),('mother',-2.9,2.5,.15),('child',-2.2,2.2,.1),('teen',-3.6,2.3,.2))};at['smallest']=at['father'];up=(-2.,18.,-40.);return crew(T,at,dict(father=[('carry',1.),('look',.8,up)],smallest=[('ride',1.),('look',.9,up),('cheer',float(ss(167.4,168.21,T)*ss(171.,169.5,T)),dict(side='R'))],mother=[('look',.9,up)],child=[('look',.9,up)],teen=[('pocket',1.),('look',.9,up)]),**li)
    return [],{}
def truck_(T):
    d=lambda t0,w=1.5:car.ease(T,t0,w);return car.parked(TR[0],TR[1],T,lamps=float(ss(58.98,58.62,T)),cabin=float(ss(66.7,67.3,T)),doors=(0.,.85*d(66.9),0.,.85*d(73.0,1.9),0.))
def scene(T):
    j=star.shot(T);s=SHOTS[j];c=s['camera'];eye,at,fov=star.lens(T);hand=c['hand'] if isinstance(c['hand'],(int,float)) else .5;S_=star.star(T)['at'];fo=c['focus'] if isinstance(c['focus'],(int,float)) else float(mix(np.linalg.norm(eye-S_),1.55,ss(101,103,T)));B_,Q=people(T)
    if j==10:fo+=.3
    if j==5:fo=float(keys((64,2.1),(79,2.1),(80.4,4.),(82.9,14.))(T)[0])
    q=dict(cam=cam_(eye,at,fov,T,hand*float(ss(3,5,T)*ss(180.9,177,T))),focus=fo,K=c['K'])
    if B_:q['bodies']=B_
    if 57.3<T<82.95:q['truck']=truck_(T)
    return star.ends(star.into(q,T,film),T)
film=Film(end=185.,out=OUT+'film')
for s_ in SHOTS:film.act(float(s_['from']),float(s_['to']))(scene)
SHOW=[4.6,13.,24.8,37.,46.52,62.,78.9,80.3,92.,97.9,102.3,106.1,110.,113.5,122.,126.6,133.,140.3,147.5,150.6,155.6,160.,168.6,172.6,176.,180.9]
def sheet():
    import glob
    f_=sorted(glob.glob(PIC+'/t*.jpg'));I_=[cv2.resize(cv2.imread(x),(640,360),interpolation=cv2.INTER_AREA) for x in f_];n=4
    for x,i in zip(f_,I_):cv2.putText(i,os.path.basename(x)[1:-4].lstrip('0'),(14,346),0,.62,(20,10,10),4,16);cv2.putText(i,os.path.basename(x)[1:-4].lstrip('0'),(14,346),0,.62,(225,225,235),1,16)
    while len(I_)%n:I_.append(np.zeros_like(I_[0]))
    cv2.imwrite(PIC+'/all.jpg',np.vstack([np.hstack(I_[i:i+n]) for i in range(0,len(I_),n)]),[1,90]);print(PIC+'/all.jpg')
def measure():
    """how steady, how even, how bright.   movement: the largest between two pictures 1/30 s apart, dots of a 1080 picture"""
    film.ready();catalog(film.S);dot=lambda T,P_:(lambda e,a,f:(lambda F,u:np.stack([960+540/math.tan(math.radians(f/2))*(u@R)/np.maximum(u@F,.05) for F,R in[(F,nm(np.cross(F,[0,1,0])))]]+[540-540/math.tan(math.radians(f/2))*(u@np.cross(nm(np.cross(F,[0,1,0])),F))/np.maximum(u@F,.05)],-1)*np.where(u@F>.2,1,np.nan)[:,None])(nm(a-e),np.asarray(P_)-e))(*star.lens(T))
    def runs(name,f,a,b):
        """f(T) -> places (n,3); cuts are left out"""
        o=[];p0=None
        for i in range(int(a*30),int(b*30)):
            T=i/30+1e-4;p=f(T);cut=any(abs(T-c)<.034 for c in CUTS)
            if p0 is not None and not cut and len(p)==len(p0):o.append((np.nanmax(np.linalg.norm(p-p0,axis=1)),np.nanmax(np.append(np.linalg.norm(dot(T,p)-dot(T-1/30,p0),axis=1),0)),T))
            p0=p
        m=max(o);q=max(o,key=lambda x:x[1]);print(f'{name:34s} {m[0]*100:6.2f} cm at {m[2]:6.2f}      {q[1]:6.2f} dots at {q[2]:6.2f}',flush=True)
    runs('our star, lying and carried',lambda T:star.star(T)['at'][None],24.34,131.9);runs('the five lanterns, held and rising',lambda T:star.five(T)['pos'][[0]] if T<LET else star.five(T)['pos'],118.5,165)
    runs('the crowd over the water',lambda T:(lambda c,e:np.where(((c['u']>0)&(np.abs(dot(T,c['pos'])-[960,540])<[1000,600]).all(1))[:,None],c['pos'],np.nan))(star.crowd(T),0),148.6,165)
    st=film.S;cat=star._C;k=np.nonzero(WAVE>0)[0];K=len(k)
    # the way home: rows of shoot are  crowd, four, one and its halo, holes in the sky
    def far(T):
        h=lamps(T,film)['shoot'];A_=540/math.tan(math.radians(star.lens(T)[2]/2));return h[:K+5,:3]*(h[:K+5,3:6].sum(1)>.002)[:,None],h[:K+5,3:6].sum(1),A_
    a=[far(i/30+1e-4) for i in range(int(166*30),int(184.8*30))];mv=max((float(np.max(np.linalg.norm(q[0]-p[0],axis=1)*(np.abs(p[0]).sum(1)>0)*(np.abs(q[0]).sum(1)>0)))*q[2],166+i/30) for i,(p,q) in enumerate(zip(a,a[1:])));print('lanterns that are points of light: %.2f dots at %.2f'%mv)
    # the people: every corner of every skin
    for c0,c1 in((102.9,110.4),(117.4,125.),(128.,133.4),(136.2,146.)):
        o=[];p0=None
        for i in range(int(c0*30),int(c1*30)):
            q=people(i/30+1e-4)[0];p=[b['V'][:,:3] for b in q]
            if p0:o.append(max((float(np.linalg.norm(x-y,axis=1).max()),i/30) for x,y in zip(p,p0)))
            p0=p
        print('skin and cloth from %.1f to %.1f: %.2f cm at %.2f'%(c0,c1,max(o)[0]*100,max(o)[1]),flush=True)
    # light of single lanterns on their way, in the finished picture: all that is brighter than the sky round it, as real light
    for j in np.argsort(np.abs(cat['ARR'][k]-171.4))[[0,3,9]]:
        t=cat['ARR'][k[j]];o=[];s_=H/1080
        for i in range(int((t-2.2)*30),int((t+1.0)*30)):
            T=i/30+1e-4;g=lamps(T,film)['shoot'][j];e=star.lens(T)[0];x,y=dot(T,(e+g[:3]*100)[None])[0]*s_;b=(film.draw(i).astype(float)/255)**2.2;r=int(11*s_)+2;w=b[max(int(y)-r,0):int(y)+r,max(int(x)-r,0):int(x)+r].sum(-1);m_=np.median(w);o.append(np.maximum(w-m_-.02,0).sum())
        o=np.array(o);q=np.convolve(o,np.ones(3)/3,'valid');print(f'lantern {int(k[j])} home at {t:.2f}: light every tenth of a second',np.round(q[::3],1).tolist(),' least %.1f  at home %.1f'%(q.min(),q[-1]),flush=True)
    def spot(T,p=None,r=.012,draw=[None,None]):
        i=int(round(T*30))
        if draw[0]!=i:draw[:]=[i,cv2.cvtColor(film.draw(i),cv2.COLOR_RGB2GRAY).astype(float)]
        b=draw[1]
        if p is None:return b.mean()
        x,y=dot(T,np.asarray(p)[None])[0]*H/1080;R=max(1,int(r*H));w=b[max(int(y)-R,0):int(y)+R+1,max(int(x)-R,0):int(x)+R+1];return w.mean() if w.size else np.nan
    print('brightness, 0 to 255 (a dark spot on a television in a lit room should not be under 25)')
    for T in(24.8,30.,46.52,62.,88.,92.,97.9,101.,106.1,110.,113.5,122.,127.,128.9,133.,140.3):
        q=people(T)[1];S_=star.star(T)['at'];print(f'{T:7.2f}  whole picture {spot(T):4.0f}   the star {spot(T,S_,.004):4.0f}  ',' '.join(f"{w} {spot(T,b.world(b.p['eyes']+b.G['head']@V(0,-.030,.045)*b.sc)):3.0f}" for w,b in q.items()),flush=True)
    for a,b in((131.6,132.5),(148.3,149.2),(156.6,157.5)):print('whole picture from %.1f to %.1f:'%(a,b),[round(cv2.cvtColor(film.draw(i),cv2.COLOR_RGB2GRAY).mean(),1) for i in range(int(a*30),int(b*30),1)])
nm=lambda v:v/np.linalg.norm(v)
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else 'help';A_=[float(x) for x in sys.argv[2:]]
    if c in('still','pictures'):
        d=PIC if c=='pictures' else LOOK;os.makedirs(d,exist_ok=True)
        for t in A_ or SHOW:t0=time.time();b=film.draw(int(round(t*FPS)));dt=time.time()-t0;f_=f'{d}/t{t:06.2f}.jpg';cv2.imwrite(f_,b[...,::-1],[1,90]);print(f_,round(dt,2),'s',flush=True)
        if c=='pictures':sheet()
    elif c=='strip':
        n=min(int(A_[2]) if len(A_)>2 else 12,24);I_=[cv2.resize(film.draw(int(round(t*FPS)))[...,::-1],(480,270),interpolation=cv2.INTER_AREA) for t in np.linspace(A_[0],A_[1],n)];cv2.imwrite(LOOK+'strip.jpg',np.vstack([np.hstack(I_[i:i+4]) for i in range(0,n-n%4,4)]),[1,90]);print(LOOK+'strip.jpg')
    elif c=='sheet':sheet()
    elif c=='measure':measure()
    else:print(__doc__)
