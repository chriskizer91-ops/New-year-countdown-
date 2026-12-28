"""the pictures of contact.py.      python3 contact_look.py pictures      -> pictures/contact.jpg (close: boots, crane, tyre, frog) and pictures/contact_far.jpg (walking, wading, far away)
     python3 contact_look.py still boots crane tyre frog walk wade far     (into NIGHTSHOW_OUT, with and without)       python3 contact_look.py time"""
import sys,os,time,math,importlib.util as iu
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.environ.get('NIGHTSHOW_ENGINE',os.path.join(HERE,'..','..','nightshow','engine')),HERE]
from runner import *
import wet;K_=sys.modules['_water_contact']
from wet import contact,pushes,boots as soles
OWN=('contact','model','bird','shape','clay','pack','body','skin','cues','look','clothes','sculpt')
def load(n):
    """a model of another folder.  they all call their file model.py: one after the other, never two at once"""
    if 'm_'+n in sys.modules:return sys.modules['m_'+n]
    was={k:sys.modules.pop(k,None) for k in OWN};p=os.path.join(HERE,'..',n);sys.path.insert(0,p);s=iu.spec_from_file_location('m_'+n,p+'/model.py');m=iu.module_from_spec(s);sys.modules['m_'+n]=m;s.loader.exec_module(m)
    if n=='family':m.family(0.,(0,0,0),0.,only=['child'])
    if n=='crane':m.crane(0,(0,0,0),'stand')
    if n=='guests':m.frog(0.,(0,0,0),0.,.3,1,[])
    sys.path.remove(p)
    for k in OWN:sys.modules.pop(k,None)
    sys.modules.update({k:v for k,v in was.items() if v is not None});return m
def night(T,near=(),n=60,seed=5,box=((-20,20),(1.,15),(-44,-7)),size=1.):
    r=np.random.default_rng(seed);p=np.stack([r.uniform(*b,n) for b in box],1);s=np.full(n,size);y=r.uniform(-.5,.5,n)
    if len(near):q=np.array(near,float);p=np.concatenate([q[:,:3],p]);s=np.concatenate([q[:,3],s]);y=np.concatenate([0*q[:,0]+.3,y])
    A,U,d=lanterns(p,math.pi/2+y,s,1.,T,np.arange(len(p)));return dict(A=A,Ad=d,U=U,Ud=d)
KEY=(.86,.20,.46,.12,.065,.030);WAY=[(-1.2,0),(1.2,.2)];V_=.62;WALK=dict(where=lambda T:(0.,0.,1.2-V_*T),acts=lambda w,T:[('walk',1.,dict(speed=V_))],only=['father','child','smallest'])
S={}
def scene(T0,sink,crop=None):
    def g(f):S[f.__name__]=(f,T0,sink,crop);return f
    return g
@scene(2.,.013,(.20,.57,.53,.90))
def boots(T):return dict(cam=((.25,.50,2.5),(.12,.24,0),25),focus=2.45,K=14.,bodies=load('family').family(T,(-.2,0,0),math.pi,only=['father','mother','child'],key=KEY),**night(T,[(-.9,.55,.5,.36),(1.2,.75,-.5,.4),(2.0,1.5,-2.2,.6)]))
@scene(2.,.009,(.36,.55,.68,.87))
def crane(T):return dict(cam=((.35,.30,1.35),(.02,.12,0),24),focus=1.38,K=9.,bodies=load('crane').crane(T,(0,0,0),'stand'),**night(T,[(-.62,.35,.1,.26),(.7,.42,-.7,.32),(-1.,.9,-2.,.5)]))
@scene(2.,.013)
def tyre(T):return dict(cam=((2.55,.27,2.70),(1.55,.075,1.0),17),focus=2.0,K=6.,expo=9.,truck=load('truck').parked((0,0),0.,T,lamps=.55,cabin=.6,wet=1.),**night(T,[(2.55,.16,1.55,.20),(.95,.20,1.75,.20),(3.6,1.6,-.6,.5),(-1.6,1.3,-2.6,.6),(1.2,.9,3.5,.6)]))
@scene(2.,.0035,(.22,.42,.78,.98))
def frog(T):g=load('guests').frog(1.0,(0,0,0),.25,.36,1,[1.6]);return dict(cam=((.05,.26,1.15),(.0,.11,0),26),focus=1.1,K=7.,bodies=g['bodies'],lights=g['lights'],**night(T,[(-.75,.42,.2,.26),(.8,.5,-.8,.32),(.3,1.0,-2.,.5)]))
@scene(2.35,.013)
def walk(T):F=load('family');return dict(cam=((1.35,.50,2.35),(-.02,.34,.05),32),focus=2.6,K=12.,bodies=F.family(T,yaw=0.,key=KEY,**WALK),**night(T,[(-.9,.55,.5,.36),(1.2,.75,-.5,.4),(2.0,1.5,-2.2,.6)]))
@scene(3.3,.009)
def wade(T):return dict(cam=((.50,.62,2.1),(.05,.20,.05),30),focus=2.12,K=9.,bodies=load('crane').crane(T,WAY,'wade'),**night(T,[(-.62,.35,.1,.26),(.7,.42,-.7,.32),(-1.,.9,-2.,.5)]))
@scene(2.,.013)
def far(T):return dict(cam=((1.5,1.75,2.),(-3.6,5.4,-40),46),bodies=load('family').people(T,(-6.5,0,-15.),(.05,.04,.07),lambda q:0.),truck=load('truck').parked((-12.5,-19.5),.55,T,lamps=.55,beam=.03),rough=.008,**night(T,[(-9.6,2.2,-14.,1.),(-3.0,3.2,-16.5,1.),(-6.,5.6,-17,1.)],box=((-34,34),(3,22),(-80,-16))))
def steps_of(n):
    if n=='walk':return pushes(lambda t:soles(load('family'),t,yaw=0.,**WALK),0,6)
    return load('crane').rings(WAY,'wade') if n=='wade' else ()
_S=[]
def draw(q,T):
    if not _S:_S.append(Stage2(W,H))
    z=dict(BASE);z.update(q);z['t']=T;return _S[0].picture(z).copy()
def two(n):
    f,T,sink,crop=S[n];q=f(T);L=steps_of(n);o=[draw(q,T),draw(contact(q,T,steps=L,sink=sink,line=1.8 if n=='tyre' else 1.,climb=.0009 if n in('crane','wade') else .0026),T)]
    if crop:o=[i[int(crop[1]*H):int(crop[3]*H),int(crop[0]*W):int(crop[2]*W)] for i in o]
    return o
def sheet(names,cols,w,h,right=()):
    """every tile: with contact; the small one in its corner: the same without"""
    o=[]
    for n in names:
        a,b=two(n);b=cv2.resize(b,(w,h),interpolation=cv2.INTER_AREA if b.shape[1]>w else cv2.INTER_CUBIC);k=.30;x,y=int(w*k),int(h*k);l=w-x-14 if n in right else 14;b[h-y-14:h-14,l:l+x]=cv2.resize(a,(x,y),interpolation=cv2.INTER_AREA);cv2.rectangle(b,(l-1,h-y-15),(l+x,h-14),(214,196,206),1,cv2.LINE_AA);cv2.putText(b,'before',(l+8,h-24),cv2.FONT_HERSHEY_SIMPLEX,.55,(236,226,232),1,cv2.LINE_AA);o.append(b);print(n,flush=True)
    return np.vstack([np.hstack(o[i:i+cols]) for i in range(0,len(o),cols)])
if __name__=='__main__':
    P_=os.path.join(HERE,'pictures')+'/';a=sys.argv[1:]
    if a[:1]==['pictures']:
        if len(a)<2 or 'contact' in a:cv2.imwrite(P_+'contact.jpg',sheet(('boots','crane','tyre','frog'),2,960,540,right=('tyre',))[...,::-1],[1,90])
        if len(a)<2 or 'far' in a:cv2.imwrite(P_+'contact_far.jpg',np.vstack([sheet(('walk','wade'),2,960,540,right=('walk','wade')),np.hstack([i[H*48//108:H*102//108,W*17//192:W*113//192] for i in two('far')])])[...,::-1],[1,90])
    elif a[:1]==['still']:
        for n in a[1:]:
            for k,i in enumerate(two(n)):cv2.imwrite(OUT+'c_%s_%d.jpg'%(n,k),i[...,::-1],[1,92])
    elif a[:1]==['time']:
        G=K_._go;U=[]
        def go(*z):t=time.perf_counter();G(*z);U.append(time.perf_counter()-t)
        K_._go=go
        for n in(a[1:] or S):
            f,T,sink,_=S[n];q=f(T);L=steps_of(n);pr=[];U.clear()
            for _ in range(4):t=time.perf_counter();c=contact(q,T,steps=L,sink=sink);pr.append(time.perf_counter()-t);draw(c,T)
            print('%-6s prepare %.3f s   in the water %.3f s   (best of 4, %dx%d)'%(n,min(pr),min(U),W,H),flush=True)
