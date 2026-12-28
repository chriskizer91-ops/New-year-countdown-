"""PART 2, EVERY NIGHT OF THE YEAR: one lantern for every night of the year, 3:03.   T is the song's own second.   the story: STORY.md, where the nights are: year.py, the people: people.py
   python3 part2/show.py still 9 34.9 65.2 78             full-size pictures into nightshow/out/look  (SIZE=960x540: quick ones)
   python3 part2/show.py go 0 2 & python3 part2/show.py go 1 2       films it in pieces, not more than two workers.  stopped? the same command carries on
   SONG=path/to/song.mp3 python3 part2/show.py join part2.mp4 ;  python3 part2/show.py check
   python3 part2/show.py pictures a       the pictures of shots 1 to 10 into part2/pictures, and a sheet of them (b: the rest)
   python3 part2/show.py strip 63 67.6 12 [name]          a strip of small pictures, to see something move
   shots 1 to 10 are in acts_a.py, 11 to 19 in acts_b.py.  both say:   from show import *   and then   @act(0,16.08)
   a shot that nobody has written yet shows the year alone, through the camera of the story"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[p for p in(HERE,os.environ.get('ENGINE',os.path.join(HERE,'..','nightshow','engine'))) if p not in sys.path]
sys.modules['show']=sys.modules[__name__]                                                           # started by hand it is called __main__: the two halves must meet the same film
from runner import *
import runner,paper,year
END=182.64
class Film2(Film):
    """the clock, with the paper of the real moons.  what no half has written yet is filled with the year alone"""
    def ready(s):
        if s.S is None:
            for j,q in enumerate(year.SHOTS):
                a,b=float(q['from']),float(q['to'])
                if not any(x[0]<b-.05 and x[1]>a+.05 for x in s.acts):s.acts.append((a,b,plain,None))
            Film.ready(s);s.S.dec=paper.sheets()
    def act(s,a,b,water=None,melt=0.):
        """a shot's first picture may lie up to half a picture before its second: there the year would still stand as in the shot before it, for one picture.  so nobody is asked for a second outside its own shot"""
        put=Film.act(s,a,b,water,melt);lo=-1e9 if np.any(melt) else a+.006
        def w(f):put(lambda T:f(min(max(T,lo),b-1e-4)));s.acts[-1][2].__name__=f.__name__;return f
        return w
film=Film2(end=END,song=os.environ.get('SONG'),out=OUT+'part2',base=dict(amp=.0010,expo=6.2,r0=.50,gstar=1.,gsky=.55,wheel=0.))
act=film.act
def plain(T):c=year.SHOTS[year.shot(T)]['camera'];return dict(cam=year.lens(T),focus=year.near_(T) if hasattr(year,'near_') else 14.,K=4.,**year.rows(T))
MISSING=[]
for _n in('acts_a','acts_b'):
    if not os.path.exists(os.path.join(HERE,_n+'.py')):MISSING.append(_n);continue
    _k=len(film.acts);_m=__import__(_n)
    if len(film.acts)==_k and hasattr(_m,'add'):_m.add(film)                                        # a half that lays its moments on a film by add(film)
def pictures(half):
    """one picture for every shot, at its strongest moment, and all of them on one sheet"""
    m=sys.modules['acts_'+half];ts=getattr(m,'BEST',None) or [(x[0]+x[1])/2 for x in sorted(film.acts,key=lambda x:x[0]) if x[0]>=92];d=os.path.join(HERE,'pictures');os.makedirs(d,exist_ok=True);o=[]
    for t in ts:
        b=film.draw(int(round(t*FPS)));f=f'{d}/t{t:06.2f}.jpg';cv2.imwrite(f,b[...,::-1],[1,90]);print(f,flush=True);o.append(cv2.resize(b,(960,540),interpolation=cv2.INTER_AREA))
    sheet(o,f'{d}/shots {half}.jpg',ts)
def sheet(o,f,ts,cols=3):
    h,w=o[0].shape[:2];o=[x.copy() for x in o]
    for x,t in zip(o,ts):cv2.putText(x,f'{t:.2f}',(int(w*.012),int(h*.965)),0,w/1500,(232,226,240),1,cv2.LINE_AA)
    o+=[np.zeros_like(o[0])]*(-len(o)%cols);cv2.imwrite(f,np.vstack([np.hstack(o[i:i+cols]) for i in range(0,len(o),cols)])[...,::-1],[1,89]);print(f,flush=True)
def strip(a,b,n,name='strip'):
    ts=np.linspace(a,b,n);os.makedirs(LOOK,exist_ok=True);o=[cv2.resize(film.draw(int(round(t*FPS))),(480,270),interpolation=cv2.INTER_AREA) for t in ts];sheet(o,LOOK+name+'.jpg',ts,4)
if __name__=='__main__':
    if MISSING:print('not there yet:',*MISSING,file=sys.stderr)
    a=sys.argv[1:]
    if a[:1]==['pictures']:[pictures(h) for h in(a[1:] or ['a','b']) if 'acts_'+h in sys.modules]
    elif a[:1]==['strip']:strip(float(a[1]),float(a[2]),int(a[3]),*a[4:5])
    elif a[:1]==['look']:                                                                          # many small pictures on one sheet:  look name 9 12 15 …
        os.makedirs(LOOK,exist_ok=True);ts=[float(x) for x in a[2:]];sheet([film.draw(int(round(t*FPS))) for t in ts],LOOK+a[1]+'.jpg',ts,2)
    elif not a or a[0] not in('still','go','join','check'):print(__doc__)
    elif a[0] in('check','join') and not os.path.isdir(OUT+'part2'):print('no film yet: first  python3 part2/show.py go 0 2  and  go 1 2')
    else:film.main()
