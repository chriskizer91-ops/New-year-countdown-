"""THE GUESTS: part 3 of the New Year countdown, 2:40.   T is the song's own second.  the story: STORY.md, its numbers: shots.json, what became different: CHANGES.md
   python3 part3/show.py still 1.2 6.9 29.2                       full-size pictures into nightshow/out/<name>/look  (SIZE=960x540: quick ones)
   python3 part3/show.py go 0 2 & python3 part3/show.py go 1 2    films it in pieces (two workers), carries on where it stopped
   python3 part3/show.py join part3.mp4                           SONG=path/to/The-Guests.mp3 adds the song (it is not in the repo)
   python3 part3/show.py check                                    after filming: every jump must be a cut or a sound
   python3 part3/show.py pictures [best|all]                      the twelve strongest moments full size and a sheet of thirty into part3/pictures
   python3 part3/show.py flash 83 87                              how often a quarter of the picture flashes there (small pictures, nothing is kept)
   python3 part3/show.py strip 77.5 79 80.5 82                    a strip of small pictures into nightshow/out/<name>
   shots 1 to 10 stand in acts_a.py, 11 to 18 in acts_b.py; tones.py is the light of every tone, frogs.py the frogs that move, people.py the five dark figures from behind.  HALF=a or HALF=b opens only one half"""
import sys,os,gc;HERE=os.path.dirname(os.path.abspath(__file__));ENG=os.environ.get('NIGHTSHOW_ENGINE',os.path.join(HERE,'..','nightshow','engine'))
os.environ.setdefault('NIGHTSHOW_OUT',os.path.join(HERE,'..','nightshow','out','part3'));sys.path[:0]=[p for p in(HERE,ENG) if p not in sys.path]
from runner import *
import runner,tones as t
HERE=os.path.dirname(os.path.abspath(__file__))
sys.modules.setdefault('show',sys.modules[__name__])                                              # the halves say  from show import film,act
film=Film(end=t.END,song=os.environ.get('SONG'),out=OUT+'film',base=dict(amp=.0008,gstar=.8,gsky=.55));act=film.act
def tidy(draw,n=[0]):
    """a moment and its painter hold each other; without this one worker grows to 5.7 GB, with it to 4.3"""
    def f(i):
        n[0]+=1
        if n[0]%4==0:gc.collect()
        return draw(i)
    return f
film.draw=tidy(film.draw)
half=os.environ.get('HALF','ab')
if 'a' in half:import acts_a
if 'b' in half:
    try:
        import acts_b
        if hasattr(acts_b,'acts'):acts_b.acts(film)                                                    # the second half lays its eight moments down itself
    except ModuleNotFoundError as e:
        if e.name!='acts_b':raise
        print('  part 3: acts_b.py is not there yet, shots 11 to 18 are missing',file=sys.stderr)
def gaps():
    """seconds nobody has filmed yet get the empty picture, so that the clock stays whole"""
    import more
    A=sorted(film.acts,key=lambda a:a[0]);x=0.;o=[]
    for a in A+[(film.end,)]:
        if a[0]>x+.02:o.append((x,a[0]))
        x=max(x,a[1] if len(a)>1 else x)
    for a,b in o:act(a,b)(lambda T:dict(more.STILL))
gaps()
BEST=(7.00,28.20,47.75,71.50,93.40,110.30,113.30,119.00,129.80,138.00,143.20,150.60)
ALL=(2.90,5.40,7.00,14.70,28.20,33.80,41.20,47.75,49.60,55.45,57.95,60.30,66.70,71.50,80.17,86.60,93.40,101.00,104.60,107.20,110.30,113.30,116.62,119.00,122.90,129.80,138.00,143.20,150.60,154.90)
def picture(T):return film.draw(int(round(float(T)*FPS)))
def sheet(files,out,cols=3,w=853):
    from PIL import Image,ImageDraw,ImageFont
    F_=ImageFont.truetype(FONTS+'Poppins-Regular.ttf',22);I=[]
    for f in files:im=Image.open(f).convert('RGB').resize((w,w*9//16),Image.LANCZOS);ImageDraw.Draw(im).text((14,w*9//16-38),os.path.basename(f)[1:-4].lstrip('0'),font=F_,fill=(235,235,235),stroke_width=2,stroke_fill=(0,0,0));I.append(im)
    n=(len(I)+cols-1)//cols;S=Image.new('RGB',(w*cols,(w*9//16)*n))
    for k,im in enumerate(I):S.paste(im,((k%cols)*w,(k//cols)*(w*9//16)))
    S.save(out,quality=90);print(out)
def pictures(a):
    """best: the twelve, full size (SIZE=1920x1080).   all: the sheet of thirty; its pictures are drawn into nightshow/out, a picture that is there already is taken as it is"""
    d=HERE+'/pictures';w=OUT+'sheet/';os.makedirs(d,exist_ok=True);os.makedirs(w,exist_ok=True)
    if not a or 'best' in a:
        for T in BEST:
            if half=='ab' or (T<104.18)==(half=='a'):t0=time.time();f=f'{d}/t{T:06.2f}.jpg';cv2.imwrite(f,picture(T)[...,::-1],[1,90]);print(f,round(time.time()-t0,1),'s',flush=True)
    if not a or 'all' in a:
        for T in ALL:
            f=f'{w}t{T:06.2f}.jpg'
            if not os.path.exists(f) and (half=='ab' or (T<104.18)==(half=='a')):cv2.imwrite(f,picture(T)[...,::-1],[1,92]);print(f,flush=True)
        L=[f'{w}t{T:06.2f}.jpg' for T in ALL]
        if all(os.path.exists(f) for f in L):sheet(L,d+'/all.jpg',5,640)
def flash(a,b,fps=15):
    """pairs of a rise and a fall of a tenth of full light within one second, and over how much of the picture"""
    n=int((b-a)*fps);L=[]
    for i in range(n):x=(cv2.resize(picture(a+i/fps),(48,27),interpolation=cv2.INTER_AREA)/255.)**2.2;L.append(x@[.2126,.7152,.0722])
    L=np.array(L);lo=L[0].copy();hi=L[0].copy();d=np.zeros(L[0].shape,int);U=[];D=[]
    for x in L[1:]:up=(x-lo>.1)&(d!=1);dn=(hi-x>.1)&(d!=-1);U.append(up);D.append(dn);d=np.where(up,1,np.where(dn,-1,d));lo=np.where(up|dn,x,np.minimum(lo,x));hi=np.where(up|dn,x,np.maximum(hi,x))
    U,D=np.array(U,int),np.array(D,int);q=[max((np.minimum(U[i:i+fps].sum(0),D[i:i+fps].sum(0))>=k).mean() for i in range(max(1,len(U)-fps+1))) for k in(1,2,3,4)];M_=L.mean(axis=(1,2));print(f'{a} to {b}: mean light {M_.min():.3f} to {M_.max():.3f}; in the worst second {q[0]*100:.0f} % of the picture flashes once, {q[1]*100:.0f} % twice, {q[2]*100:.0f} % three times, {q[3]*100:.0f} % four times',flush=True)
def strip(ts,cols=6,w=480):
    I=[cv2.resize(picture(x)[...,::-1],(w,w*9//16),interpolation=cv2.INTER_AREA) for x in ts];I+=[np.zeros_like(I[0])]*(-len(I)%cols);f=f'{OUT}strip_{float(ts[0]):06.2f}.jpg';os.makedirs(OUT,exist_ok=True);cv2.imwrite(f,np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]),[1,90]);print(f,flush=True)
if __name__=='__main__':
    a=sys.argv[1:] or ['help']
    if a[0]=='pictures':pictures(a[1:])
    elif a[0]=='flash':flash(float(a[1]),float(a[2]))
    elif a[0]=='strip':strip(a[1:])
    else:film.main()
