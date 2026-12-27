"""stills of every shape of the year, through the camera of its own shot.  lanterns only; the old family stands in for the new one
   SIZE=960x540 python3 part2/look.py still 9 34.9 …      python3 part2/look.py pictures      python3 part2/look.py measure      python3 part2/look.py film 131 139   (a small strip of pictures)"""
import sys,os,time;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import year;from year import *
from runner import *;import runner
W,H=runner.W,runner.H;PIC=os.path.join(HERE,'pictures')
FAMILY=V(0,0,-24);sys.path.insert(1,os.path.join(HERE,'..','models','family'))
try:import model as fam
except Exception as e:fam=None;print('the new family cannot be opened, the old one stands in:',e)
CLOSE=dict(smallest=(-1.1,0,-23.),child=(-1.75,0,-24.2),father=(-.5,0,-24.8),mother=(.45,0,-25.),teen=(1.,0,-25.2))     # shots 12 and 18: round the lantern, faces to us
def family(T,see,yaw=0.,close=False,kneel=0.,light=9.):
    """the five of them as bodies: they stand in the picture at their true depth, in front of one lantern and behind another.  see: what they look at"""
    if fam is None:f=lambda B,c,un:people(B,c,T,FAMILY,(.22,.13,.06),lambda q:0.,un,yaw);return dict(after=lambda B,c:f(B,c,False),afterU=lambda B,c:f(B,c,True))
    at={w:(V(*p),math.pi+math.atan2(-(see[0]-p[0]),see[2]-p[2])*.6) for w,p in CLOSE.items()} if close else None
    return dict(bodies=fam.family(T,FAMILY,yaw,acts=lambda w,t:([('kneel',kneel)] if w=='smallest' and kneel else [])+[('look',.85,tuple(see))],at=at,wind=.3,bl=light))
def num(s,T,a,b):
    """the lens table of shots.json says '28 to 8' in words: read it, and slide"""
    import re
    q=[float(x) for x in re.findall(r'\d+\.?\d*',str(s))];return q[0] if len(q)<2 or 'from' in str(s) else mix(q[0],q[1],(T-a)/(b-a))
def scene(T):
    j=year.shot(T);s=SHOTS[j];a,b=s['from'],s['to'];c=s['camera'];eye,at,fov=lens(T);st=year.state(T);lt=st['pos'][year.LITTLE]+V(0,.25,0);q=dict(cam=(eye,at,fov),focus=num(c['focus'],T,a,b),K=float(c['K'])*1.,amp=.0010,expo=6.2,r0=.50,gstar=1.,gsky=.55,**rows(T,s=st))
    if j==1:q.update(family(T,(0,3.,-40)))
    if j==3:q.update(family(T,(2.5,8,-28.5)))
    if j==6:q.update(family(T,lt,yaw=0.,light=11.),lights=year.lamp(T));q.update(focus=float(np.linalg.norm(eye-V(-1.33,.3,-24.5))))
    if j==11:q.update(family(T,lt,close=True,kneel=float(ss(104.6,106.6,T)*(1-ss(115.4,116.6,T))),light=12.),lights=year.lamp(T));q.update(focus=float(np.linalg.norm(eye-V(-1.,.3,-22.6))))
    if j==13:q.update(family(T,(0,40,-60)),rough=.012,amp=.004)
    if j==14:q.update(family(T,(0,42,-125)),**moonlight(T))
    if j==15:q.update(family(T,(0,15,-36)),rough=.012,amp=.004)
    if j==16:q.update(family(T,(0,40,-23)),rough=.006,amp=.003)
    if j==17:q.update(family(T,lt if T>163 else (0,9,-14),close=True,kneel=float(ss(168.,169.,T)),light=11.),lights=year.lamp(T),rough=.010,amp=.003)
    if j==18:e=float(ss(177.,171.,T));q.update(rough=.008*e,amp=mix(.0010,.0026,e))
    if j==0:q.update(focus=float(np.linalg.norm(eye-V(0,.5,-12.2))) if 6<T<12 else q['focus'],lampk=.06)
    w=float(ss(5.,3.,T)+ss(177.6,179.64,T))                                                          # the first and the last picture are the same one: STILL, point 9 of STORY.md
    if w>0:q.update(gstar=mix(1.,.8,w),gsky=mix(.55,.5,w),amp=mix(q['amp'],.0008,w),rough=q.get('rough',0.)*(1-w),focus=1/mix(1/q['focus'],1/30.,w),K=mix(q['K'],8.,w))
    return q
film=Film(end=182.64,out=OUT+'film')
for s_ in SHOTS:film.act(float(s_['from']),float(s_['to']))(scene)
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else 'help'
    if c in('still','pictures'):
        ts=[float(x) for x in sys.argv[2:]] or [9,34.9,65.2,80,107.3,125,138.3,150,166.7,176];d=PIC if c=='pictures' else LOOK;os.makedirs(d,exist_ok=True);dress(film);film.draw(int(9*FPS)) if c=='pictures' else None
        for t in ts:t0=time.time();b=film.draw(int(round(t*FPS)));dt=time.time()-t0;f=f'{d}/t{t:06.2f}.jpg';cv2.imwrite(f,b[...,::-1],[1,90]);print(f,round(dt,2),'s',flush=True)
    elif c=='measure':import measure;measure.main()
    else:print(__doc__)
