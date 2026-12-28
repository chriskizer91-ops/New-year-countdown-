"""PART 4 WITH THE NEW MODELS: the finished film of film/show.py, 2:45, and nine quiet seconds after its last note.   T is the song's own second; midnight is 143.95.
   python3 film/show4.py still 13 46.5 89.3 156.9 169        full-size pictures into nightshow/out/look
   python3 film/show4.py go 0 2 & python3 film/show4.py go 1 2      films it in pieces into out/show4 (not more than two workers)
   python3 film/show4.py join part4.mp4                      SONG=path/to/song.mp3 adds the song; silence after its end
   SPAN=4318,5235 SIZE=3840x2160 OUT=out/finale4k ... go     the grand finale in 4K, then python3 film/mix4.py out/show4 out/finale4k part4.mp4 song.mp3
   film/show.py still draws the old film, unchanged.   what is new stands in new4.py, midnight's fireworks in fire4.py"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,os.path.join(HERE,'..','nightshow','engine')]
import show as old
from runner import *
import new4
class Film4(Film):
    """the clock, with three lines at the end and with silence where the song is over"""
    def ready(s):
        if s.S is None:
            Film.ready(s);s.CR=new4.Credits(W,H)
            if not hasattr(Film,'moment'):                                                          # the runner does not know clock and calm yet
                pic=s.S.picture
                def picture(q):
                    c=q.pop('clock',None);q.pop('calm',None)
                    if c=='end':q['t']=(s.i-s.N+1)/FPS+1e-4
                    return pic(q)
                s.S.picture=picture
    def draw(s,i):s.ready();s.i=i;return s.CR.on(Film.draw(s,i),i/FPS+1e-4)
    def join(s,f):
        open(s.out+'/list.txt','w').write(''.join(f"file '{x}'\n" for x in s.pieces()));snd=['-i',s.song,'-map','0:v','-map','1:a','-af','apad','-c:a','aac','-b:a','256k'] if s.song else []
        subprocess.check_call(['ffmpeg','-loglevel','error','-y','-f','concat','-i',s.out+'/list.txt',*snd,'-c:v','copy','-t',str(s.end),'-movflags','+faststart',f]);print(f,round(os.path.getsize(f)/1e6),'MB')
film=Film4(end=new4.END,song=os.environ.get('SONG'),out=os.path.join(HERE,'..','out','show4'));film.acts=list(old.film.acts);new4.changeover(film,old.__dict__)
if __name__=='__main__':film.main()
