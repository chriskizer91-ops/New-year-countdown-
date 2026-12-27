"""REALITY PUTS ON A SHOW: the New Year countdown to "8-Bit Evasion", 2:45.   T is the song's own second; midnight is 143.95 (2:23.95).
   python3 film/show.py still 12.5 90 125 138.9 157        full-size pictures into nightshow/out/look
   python3 film/show.py go 0 2 & python3 film/show.py go 1 2       films it in pieces (two workers), carries on where it stopped
   python3 film/show.py join show.mp4                      SONG=path/to/8-Bit-Evasion.mp3 adds the song (it is not in the repo)
   SIZE=3840x2160 OUT=out/finale4k SPAN=4318,4942 … go     only the grand finale, in 4K.   SIZE=480x270 OUT=out/rough: a quick rough film"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,os.path.join(HERE,'..','nightshow','engine')]
from runner import *
film=Film(end=164.75,song=os.environ.get('SONG'),out=os.path.join(HERE,'..','out','show'),sign=(161.5,164.6,.905));act=film.act
S_=Song(HERE+'/eight_bit_evasion.json');KI,CL,TI,NO=S_.kick,S_.clap,S_.tick,S_.note;lvl=S_.lvl;Z=143.95
def hitk(T,L=KI,d=.22,a=0.,b=999.):return S_.hitk(T,L,d,a,b)
STROKE=lambda T:TAU*(T-.95)/4.                                                                    # one beat of the whale's tail in two bars of the song
import finale as CD
exec(open(HERE+'/acts.py').read())                                                                 # the acts up to the count; it opens count.py: the numbers and midnight
if __name__=='__main__':film.main()
