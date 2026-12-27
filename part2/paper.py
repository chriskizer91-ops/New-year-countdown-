"""the paper of parts 1 to 3: the real moon of every night, and no letters.
   python3 part2/paper.py           bakes plain.npy into the build folder (96 MB, about a minute).  year.py does it by itself when it is missing
   python3 part2/paper.py look      lays the special ones on one sheet
   sheets 0 to 364: the nights of 2026.   365: 3 March, the moon in the shadow of the earth.   366: 12 August, the ring of fire round the black sun
   The two special ones need paper.patch in the painter for their colour and for the ring that can be turned up:
     cd nightshow/engine && patch -p0 < ../../part2/paper.patch && sh build.sh      (without it they still show, copper as red paper, the ring at once)"""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));ENG=os.environ.get('ENGINE',os.path.join(HERE,'..','nightshow','engine'))
if ENG not in sys.path:sys.path.insert(0,ENG)
import numpy as np,cv2,math
from where import BUILD,LOOK
FILE=BUILD+'plain.npy';COPPER,RING=365,366
N=512;D=392;CY=236                                                                                 # the moon on its sheet: bigger than on the paper with the date, and nearer to the belly of the lantern
def bake():
    import assets as a                                                                             # the same moon, the same brush as the paper with letters
    gauss=lambda x,s:cv2.GaussianBlur(x.astype(np.float32),(0,0),s);y,x=np.mgrid[0:N,0:N].astype(np.float32);r=np.hypot(x-N/2+.5,y-CY+.5)/(D/2);an=np.arctan2(CY-y,x-N/2)
    e=cv2.resize(a.edge,(D,D),interpolation=cv2.INTER_AREA);y0,x0=CY-D//2,(N-D)//2;wash=1+.03*a.WASH
    w=np.clip(np.minimum(np.minimum(x,N-1-x),np.minimum(y,N-1-y))/26.,0,1);w=w*w*(3-2*w)
    def sheet(m,line=1.):
        o=np.ones((N,N),np.float32);q=o[y0:y0+D,x0:x0+D];q[:]=q*(1-e)+cv2.resize(m,(D,D),interpolation=cv2.INTER_AREA)*e
        o*=1-.55*line*np.exp(-((r-.995)*D/2/2.4)**2);o*=1-.20*line*np.exp(-((r-1.075)*D/2/1.8)**2);return o
    done=lambda o:np.round(np.clip(1+(o*wash-1)*w,0,2)*127.5).astype(np.uint8)
    t=FILE+f'.{os.getpid()}.tmp';M=np.lib.format.open_memmap(t,'w+',np.uint8,(367,N,N))
    for i in range(365):M[i]=done(sheet(a.moon(a.E[i])))
    # the shadow of the earth: the whole moon still shines through, darkest where the middle of the shadow is, a lighter edge at the lower left.  everything above 1 is what the painter turns to copper
    n=a.A.shape[0];gy,gx=np.mgrid[0:n,0:n]/n*2-1;d=np.hypot(gx-.34,gy+.30);A_=np.clip(a.A,.4,1.35);cu=1.10+(.16+.62*np.clip(d/1.42,0,1)**1.9)*(.30+.95*(A_-.52)/.55)
    q=done(sheet(np.clip(cu,1.08,1.98).astype(np.float32),.8));q[r>.985]=np.minimum(q[r>.985],127);M[365]=q
    # the black sun: a thin bright ring, a few flames on it, and the corona, long to both sides
    s=a.moon(a.E[223]);o=sheet(s,0.);k=np.exp(-((r-1.004)/.017)**2)*1.7+np.exp(-((r-1.004)/.05)**2)*.30
    for q,h,b in((.62,.055,.05),(2.55,.075,.04),(-.9,.05,.06),(-2.35,.040,.05)):k+=np.exp(-(np.angle(np.exp(1j*(an-q)))/b)**2-((r-1.03)/h)**2)*.9
    ray=.62+.38*np.cos(2*(an-.35))+.22*np.sin(an*9+1)*np.sin(an*5)+.12*np.sin(an*23+2);k+=np.where(r>1,np.exp(-(r-1)/(.075+.07*np.clip(ray,0,1.3)))*.55*np.clip(ray,.15,1.3),0);o=np.where(r<.985,np.minimum(o,.34),np.maximum(o,1.))+gauss(k,.8);M[366]=done(o)
    M.flush();del M;os.replace(t,FILE);return FILE
def sheets():
    if not os.path.exists(FILE):bake()
    return np.load(FILE,mmap_mode='r')
def patched():
    """does the painter know copper?"""
    try:return 'copper' in open(BUILD+'paint.ispc').read()
    except OSError:return False
if __name__=='__main__':
    if sys.argv[1:]!=['look']:print(bake())
    else:M=sheets();os.makedirs(LOOK,exist_ok=True);cv2.imwrite(LOOK+'paper.jpg',np.hstack([M[i] for i in(0,24,365,223,366)]));print(LOOK+'paper.jpg')
