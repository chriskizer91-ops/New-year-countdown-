"""the heads by themselves, in the light of the film.
   python3 look_heads.py turn WHO[,WHO]     six directions in three lights      moods WHO[,WHO]    what a face can do      sizes    200, 80, 30 dots high      five    portraits (SIZE=640x540)      row    all five in one picture      star    the smallest over a star, smiling and blowing      eyes    left right up down      measure    does anything jump?
   several at once: row+star.   SIZE as always, PX for square pictures; PICTURES the folder"""
import sys,os,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.environ.get('NIGHTSHOW_ENGINE',HERE+'/../../nightshow/engine'),HERE]
P_=int(os.environ.get('PX','480'));os.environ['SIZE']=os.environ.get('SIZE',f'{P_}x{P_}')
from runner import *
import model as fam
film=Film(end=60.,out=OUT+'heads',best=2);PIC=os.environ.get('PICTURES',LOOK);os.makedirs(PIC,exist_ok=True)
R_=np.random.default_rng(5);N_=70;L0=np.stack([R_.uniform(-34,34,N_),R_.uniform(3.,22,N_),-R_.uniform(16,80,N_)],1)
def lan(near,T,far=True):
    p=np.concatenate([np.array(near,float).reshape(-1,4)]+([np.c_[L0,np.full(N_,1.2)]] if far else []));k=np.arange(len(p))*7%365;A,U,d=lanterns(p[:,:3],math.pi/2+.4*np.sin(k),p[:,3],1.,T,k);return dict(A=A,Ad=d,U=U,Ud=d)
LIGHT=dict(side=dict(key=(-.86,.12,.52,.27,.150,.068)),low=dict(key=(-.25,-.80,.62,.27,.150,.068)),night=dict(amb=3.2,key=(-.25,.80,.55,.034,.040,.072)),dark=dict(),front=dict(key=(-.45,.35,.80,.27,.17,.095)))
def head(who,yaw=0.,light='side',T=2.,acts=(),dist=1.25,high=.36,up=0.,aim=None,gx=0.,gy=0.,at=None,**k):
    """one head, high metres of the world from top to bottom of the picture.  yaw 0 looks at us; aim: metres (left right, up) from the lens to what they look at"""
    e=fam.data()[who]['J']['eyes'];a=[('look',1.,(aim[0],e[1]+aim[1],dist*1.2))] if aim is not None else [];fv=2*math.degrees(math.atan(high/2/dist));p_=fam.bodies_at(T,(0,0,0),math.pi-math.radians(yaw),{who:a},[who],{who:((0,0,0),math.pi-math.radians(yaw))},False)[who];gx=gx+float(p_.world(p_.p['eyes'])[0])*.75;y=e[1]-.025+gy;cam=((gx,y+up,dist),(gx,y,0),fv);bd=fam.family(T,(0,0,0),math.pi-math.radians(yaw),acts={who:list(acts)+a},only=[who],at={who:((0,0,0),math.pi-math.radians(yaw))},wind=.25,ss_=3,habits=False,**{**LIGHT[light],**k});near=[(-1.3,e[1]+.15,-1.6,.42),(1.5,e[1]+.5,-2.6,.5)];return dict(cam=cam,focus=dist,K=22.,bodies=bd,t=T,**lan(near,T))
def draw(q):film.ready();d=dict(film.base);d.update(q);return film.S.picture(d).copy()
def out(n,rows,q=90):b=np.vstack(rows) if isinstance(rows,list) else rows;f=PIC+'/'+n+'.jpg';cv2.imwrite(f,b[...,::-1],[1,q]);print(f,b.shape,flush=True)
MOODS=[('rest',[]),('smile',[('smile',1.)]),('wonder',[('wonder',1.)]),('blow',[('blow',1.)]),('tender',[('tender',1.)]),('shut',[('shut',1.)])];EYES=[('left',(1,0)),('right',(-1,0)),('up',(0,1)),('down',(0,-1))]
def row(T=2.,acts=None,light='side',**k):
    """the five beside each other, looking up at the same lantern"""
    P=(-2.1,2.5,3.2);near=[(*P,.5),(2.9,1.9,-1.6,.5),(-1.4,2.3,-2.4,.5),(1.0,2.5,-3.2,.5)];return dict(cam=((-.10,1.36,5.4),(-.10,1.24,0),19.6),focus=5.3,K=20.,bodies=fam.family(T,(0,0,0),math.pi,acts=acts or (lambda w,t:[('look',.85,P),('smile',.5),('wonder',.35*(w in('teen','child')))]),wind=.3,ss_=3,glint=P,**{**LIGHT[light],**k}),t=T,**lan(near,T))
def five(T=2.):
    """six portraits"""
    o=[]
    for w,y,a in(('father',18,[('smile',.6)]),('mother',-22,[('tender',.8),('smile',.5)]),('teen',24,[('wonder',.45)]),('child',-16,[('smile',1.)]),('smallest',14,[('wonder',1.)]),('smallest',-26,[('smile',.9)])):o.append(draw(head(w,y,'front' if y>0 else 'side',acts=a,high=.34,gy=.012,aim=(-.5,.10))))
    return [np.hstack(o[:3]),np.hstack(o[3:])]
def star_(T=2.,blow=0.,light=1.):
    """the smallest over a star that lies in the hands: light from below"""
    e=fam.data()['smallest']['J']['eyes'];p=(0.,e[1]-.30,.26);return dict(cam=((-.34,e[1]-.02,1.05),(0,e[1]-.055,0),23.),focus=1.02,K=26.,bodies=fam.family(T,(0,0,0),math.pi,acts={'smallest':[('look',.75,p),('smile',.8*(1-blow)),('blow',blow)]},only=['smallest'],at={'smallest':((0,0,0),math.pi)},wind=.2,ss_=3,habits=False,amb=1.6,glint=p,key=(0,-.55,.75,.20*light,.115*light,.055*light)),t=T,lights=None,**lan([(1.0,e[1]+.35,-1.9,.4)],T))
def sizes():
    """540, 200, 80 and 30 dots from chin to hat"""
    rows=[]
    for px in(200,80,30):
        g=[]
        for w in fam.NAMES:
            for l in('side','low','night'):n=int(round(px*1.55));q=draw(head(w,-20 if l=='low' else 15,l,high=.40,lod=0 if px>90 else 1));g.append(cv2.resize(q,(n,n),interpolation=cv2.INTER_AREA))
        r=np.hstack(g);
        if r.shape[1]>1920:h=len(g)//2+1;r=np.vstack([np.hstack(g[:h]),np.hstack(g[h:]+[np.zeros_like(g[0])]*(2*h-len(g)))])
        rows.append(r)
    W_=max(r.shape[1] for r in rows);return [np.pad(r,((0,8),(0,W_-r.shape[1]),(0,0))) for r in rows]
def measure():
    """the largest step of any spot of a head, its own places, between two pictures 1/30 s apart: millimetres"""
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
    def run(name,acts,t0,t1,who=fam.NAMES):
        o=[]
        for w in who:
            was=None;v0=None;big=je=0
            for i in range(int((t1-t0)*30)+1):
                T=t0+i/30;b=fam.bodies_at(T,(0,0,0),0.,{w:acts(T)} if acts else None,[w],None,False)[w];V=b.skin(.3,0)[0][:,:3];m=b.d['lod'][0]['V'][:,9];X=(V-b.world(b.p['head']))@(b.Y@b.G['head']);X=X[np.isin(m,(24,25,27))]
                if was is not None:
                    v=X-was;big=max(big,np.linalg.norm(v,axis=1).max())
                    if v0 is not None:je=max(je,np.linalg.norm(v-v0,axis=1).max())
                    v0=v
                was=X
            o.append((big*1e3,je*1e3))
        print(f'{name:44s}'+'  '.join(f'{w} {a:.2f}/{b:.2f}' for w,(a,b) in zip(who,o)),'   (step / change of step, mm)',flush=True)
    run('by themselves, 12 s, with blinking',None,0,12);run('smile in .6 s',lambda T:[('smile',ss(.2,.8,T))],0,1);run('wonder in .5 s',lambda T:[('wonder',ss(.2,.7,T))],0,1);run('blow: .45 s in, .35 s out',lambda T:[('blow',ss(.2,.65,T)*(1-ss(.75,1.1,T)))],0,1.3);run('eyes from one side to the other in .4 s',lambda T:[('eyes',1.,dict(to=(2*ss(.2,.6,T)-1,0)))],0,1);run('eyes shut in .3 s',lambda T:[('shut',ss(.2,.5,T))],0,1)
if __name__=='__main__':
    ws=(sys.argv[2] if len(sys.argv)>2 else ','.join(fam.NAMES)).split(',')
    for c in sys.argv[1].split('+'):
        if c=='turn':
            for w in ws:out('heads_turn_'+w,[np.hstack([draw(head(w,y,l,high=.50 if w=='mother' else .42,gy=-.03 if w=='mother' else 0)) for y in(0,35,75,180,-75,-35)]) for l in(os.environ.get('LIGHTS','side,low,night').split(','))])
        if c=='moods':out(os.environ.get('NAME','heads_moods'),[np.hstack([draw(head(w,float(os.environ.get('YAW','18')),os.environ.get('LIGHTS','side'),acts=a,high=.30)) for _n,a in MOODS]) for w in ws])
        if c=='eyes':out('heads_eyes',[np.hstack([draw(head(w,0,'side',acts=[('eyes',1.,dict(to=t))],high=.30)) for _n,t in EYES]) for w in ws])
        if c=='row':out('heads_row',draw(row()))
        if c=='five':out('heads_five',five())
        if c=='star':out('heads_star',draw(star_()));out('heads_star_blow',draw(star_(blow=1.,light=1.15)))
        if c=='sizes':out('heads_sizes',sizes())
        if c=='measure':measure()
        if c=='one':out(os.environ.get('NAME','one'),[np.hstack([draw(head(w,float(y),os.environ.get('LIGHTS','side'),high=float(os.environ.get('HIGH','.36')),acts=eval(os.environ.get('ACTS','()')))) for y in sys.argv[3].split(',')]) for w in ws])
