"""the film machine: acts on a clock, stills, pieces, joining, checking.   see examples/looks.py and GUIDE.md
     film=Film(end=60.,song='song.wav');act=film.act
     @act(0,8)
     def first(T):return dict(cam=cam_((0,1.6,5),(0,3,-20),50,T),...)
     if __name__=='__main__':film.main()
   then:  python3 my.py still 3 7.5      full-size pictures into out/look (LOOK them over before filming)
          python3 my.py go 0 2 & python3 my.py go 1 2     films in pieces of 45 pictures, carries on where it stopped
          python3 my.py join film.mp4    python3 my.py check
   an act can melt out of the one before it:  @act(64.46,82.95,WATER,melt=.6)   from .6 seconds before 64.46 both are drawn, each with its own water that has run warm, and mixed in light; at 64.46 it is whole.
     its function and the one before are then asked for seconds a little outside their own time.   melt=(.3,.3): .3 before the cut and .3 after it
   a moment may also hold  clock= (a second for twinkling stars and grain of its own; 'end': counts down to the last picture of the film)  and  calm= (0..1: how much of the moving water has come to rest).  more.settle uses both
   SIZE=3840x2160 films in 4K, SIZE=480x270 OUT=out/rough makes a quick rough film, ONLY=12,40 only the acts at those seconds, SPAN=300,600 only those pictures"""
from kit import *
W,H=[int(v) for v in os.environ.get('SIZE','1920x1080').split('x')]
FILM=dict(expo=9.,glow=.16,vig=.42,grain=2.2,fade=1.,satu=1.05,lift=0.)                              # what develop() does when a moment does not say
class Light(Stage2):
    """the stage, but a moment with raw=True comes back as light, before the camera has made a picture of it"""
    def develop(s,B,q):return B if q.get('raw') else Stage2.develop(s,B,q)
class Film:
    def __init__(s,end,song=None,out='out/film',base=None,sign=None,best=2):
        """end: seconds.  song: a sound file for join.  sign=(from,to,height): NOIZY STUDIO PRODUCTIONS"""
        s.end,s.song,s.out,s.base,s.best=end,song,os.environ.get('OUT',out),dict(BASE,**(base or {})),best;s.N=int(end*FPS);s.acts=[];s.S=None;s.w={};s.melts={};s.sign=sign
    def act(s,a,b,water=None,melt=0.):
        """from second a to b.  water=((x0,z0,side,dots,speed),poke[,head start in seconds]): a square of water that moves; poke(w,t,dt) touches it with w.drop(x,z,radius,depth).  melt: seconds in which it grows out of the act before it, whole at a; or (seconds before a, seconds after a)"""
        def w(f):
            s.acts.append((a,b,f,water))
            if np.any(melt):s.melts[a]=tuple(melt) if np.ndim(melt) else (melt,0.)
            return f
        return w
    def ready(s):
        if s.S is None:
            s.acts.sort(key=lambda a:a[0]);s.cut=[int(round(a[0]*FPS)) for a in s.acts]+[s.N];s.S=Light(W,H,best=s.best);s.tex=smoke_tex()
            m=s.melts;s.soft=[(int(round((a[0]-m.get(a[0],(0,0))[0])*FPS)),int(round((a[0]+m.get(a[0],(0,0))[1])*FPS))) for a in s.acts]      # the pictures of every melt
            for j in range(1,len(s.acts)):assert s.soft[j-1][1]<=s.soft[j][0]>=s.cut[j-1] and s.soft[j][1]<=s.cut[j+1],f'melt at {s.acts[j][0]}: longer than the acts beside it'
            if s.sign:from sign import Sign;s.SG=Sign(W,H,size=.030)
    def moment(s,j,i):
        """everything that stands in picture i of act j"""
        T=i/FPS+1e-4;a,b,f,wt=s.acts[j][:4];q=dict(s.base);q.update(f(T));c=q.pop('clock',None);q['t']=T if c is None else (i-s.N+1)/FPS+1e-4 if c=='end' else c
        if wt:
            z0,poke=wt[0],wt[1]
            if j not in s.w or s.w[j].T>T+.02:s.w[j]=Water(*z0[:4],z0[4],max(a-s.melts.get(a,(0,))[0]-(wt[2] if len(wt)>2 else .5),0),poke)
            q.update(s.w[j].to(T))
        k=q.pop('calm',0.)
        if k>=1:q.pop('G',0);q.pop('patch',0)
        elif k>0 and 'G' in q:q['G']=[g*np.float32(1-k) for g in q['G']]
        pf=q.pop('puffs',None)
        if pf is not None and len(pf):
            pf=np.ascontiguousarray(np.asarray(pf,np.float32)[np.argsort(np.asarray(pf)[:,2])]);old=q.get('behind')
            def beh(X,cc,un):
                if old:old(X,cc,un)
                C.smoke(P(X),X.shape[1],X.shape[0],ct.byref(cc),P(s.tex),256,P(pf),len(pf),un)
            q['behind']=beh
        return q
    def draw(s,i):
        """picture number i, as it will stand in the film"""
        s.ready();T=i/FPS+1e-4;j=max(0,int(np.searchsorted(s.cut,i,'right'))-1);k=next((k for k in(j,j+1) if 0<k<len(s.acts) and s.soft[k][0]<=i<s.soft[k][1]),0);s.w={n:w for n,w in s.w.items() if n in((k-1,k) if k else (j,))}
        if not k:o=s.S.picture(s.moment(j,i))
        else:                                                                                       # two acts at once: their light is added, and only then does the camera look at it
            p0,p1=s.soft[k];w=float(ss(0,1,(i+1-p0)/(p1-p0+1)));L=[]
            for n in(k-1,k):q=dict(FILM,**s.moment(n,i));L.append((s.S.picture(dict(q,raw=True)),q))  # one after the other: two acts may share a pool or a cache
            (X,qa),(Y,qb)=L;q={n:mix(qa[n],qb[n],w) for n in FILM};q['t']=qb['t'];o=s.S.develop(np.ascontiguousarray(X*np.float32((1-w)*qa['expo']/q['expo'])+Y*np.float32(w*qb['expo']/q['expo'])),q)
        if s.sign and T>s.sign[0]-.7:o=s.SG.on(o,T,s.sign[0],s.sign[1],y=s.sign[2])
        return o
    def still(s,ts):
        os.makedirs(LOOK,exist_ok=True)
        for t in ts:t0=time.time();b=s.draw(int(round(float(t)*FPS)));f=LOOK+'f%06.2f.jpg'%float(t);cv2.imwrite(f,b[...,::-1],[1,92]);print(f,round(time.time()-t0,1),'s',flush=True)
    def go(s,a,b):
        s.ready();os.makedirs(s.out,exist_ok=True);only=[float(x) for x in os.environ['ONLY'].split(',')] if os.environ.get('ONLY') else None;U=s.cut;L=[]
        for j in range(len(s.acts)):
            for x in range(U[j],U[j+1],45):L.append((j,x,min(x+45,U[j+1])))
        if only:L=[q for q in L if any(s.acts[q[0]][0]<=t<s.acts[q[0]][1] for t in only)]
        if os.environ.get('SPAN'):u_,v_=[int(x) for x in os.environ['SPAN'].split(',')];L=[(j,max(x,u_),min(y,v_)) for j,x,y in L if y>u_ and x<v_]
        w=[0]*b;own={}                                                                              # whole acts stay with one worker, so that their water is driven only once
        for j in sorted(set(q[0] for q in L),key=lambda j:-(U[j+1]-U[j])):
            if U[j+1]-U[j]>400:continue
            k=int(np.argmin(w));own[j]=k;w[k]+=U[j+1]-U[j]
        long=[q for q in L if q[0] not in own]
        for j,x,y in [q for q in L if own.get(q[0],-1)==a]+[q for n,q in enumerate(long) if n%b==a]:
            f_=f'{s.out}/{x:05d}.mp4'
            if os.path.exists(f_):continue
            e=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','veryfast','-threads','1','-x264-params','aq-mode=3:keyint=45','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f_+'.part.mp4'],stdin=subprocess.PIPE);t0=time.time()
            for i in range(x,y):e.stdin.write(s.draw(i).tobytes())
            e.stdin.close()
            if e.wait()==0:os.replace(f_+'.part.mp4',f_)
            print(s.acts[j][2].__name__,x,y,round((time.time()-t0)/(y-x),2),'s a picture',flush=True)
    def pieces(s):return sorted(x for x in os.listdir(s.out) if x.endswith('.mp4') and 'part' not in x)
    def join(s,f):
        open(s.out+'/list.txt','w').write(''.join(f"file '{x}'\n" for x in s.pieces()));snd=['-i',s.song,'-map','0:v','-map','1:a','-c:a','aac','-b:a','256k'] if s.song else []
        subprocess.check_call(['ffmpeg','-loglevel','error','-y','-f','concat','-i',s.out+'/list.txt',*snd,'-c:v','copy','-t',str(s.end),'-movflags','+faststart',f]);print(f,round(os.path.getsize(f)/1e6),'MB')
    def main(s):
        a=sys.argv[1:] or ['help']
        if a[0]=='still':s.still(a[1:])
        elif a[0]=='go':s.go(int(a[1]),int(a[2]))
        elif a[0]=='join':s.join(a[1])
        elif a[0]=='check':import check;check.look(s.out,s.N,[x[0] for x in s.acts if x[0] not in s.melts])      # a melt is no cut: if the picture jumps there, something is wrong
        else:print(__doc__)
