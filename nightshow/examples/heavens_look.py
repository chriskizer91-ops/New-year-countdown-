"""the sky by itself: every piece of engine/heavens.py in a small film of its own, 106 seconds.   python3 examples/heavens_look.py still 8 14 20 ...   (or go / join / check, see engine/runner.py)
   python3 examples/heavens_look.py pictures [15 16 ...]        draws the pictures look/15 to look/20 again.       copy the piece you need and change it"""
import sys,os;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from runner import *;from more import *;import heavens as H
film=Film(end=106.,out=OUT+'heavens',base=dict(amp=.0008,gstar=.8,gsky=.5));act=film.act;B=film.base;HOME=STILL['cam'];UP=((0,2.6,0),(0,14,-60),54)
drift=lambda c,T,t0,v=.05:((c[0][0]+(T-t0)*v,c[0][1],c[0][2]),*c[1:])                                    # nobody stands quite still

# 1  the stars draw circles: longer on 4, 6, 8, whole on 10; from 13 they let go, home again on 16
@act(0,18)
def circles(T):return H.into(dict(B,cam=drift(HOME,T,0)),H.trails(T,1,10,steps=((1,0),(4,.04),(6,.14),(8,.40),(10,1.)),let=(13,16)))

# 2  threads of light join real stars: one arrives with every note, then they let go and the stars go on
NOTES=np.arange(0,8,.5)
def drawn(t0,name,at,size,off,**k):
    return lambda T:H.into(dict(B,cam=drift(UP,T,t0)),H.figures(T,name,t0+1.5+NOTES,at=at,size=size,off=(t0+off,t0+off+1.8),**k))
act(18,32)(drawn(18,'whale',(-14,16.5),46,11.5))
act(32,45)(drawn(32,'crane',(-14,16.5),46,11.))
act(45,57)(drawn(45,'turtle',(-15,17),29,10.))
act(57,69)(drawn(57,'umbrella',(-15,18),31,10.))

# 3  a great comet, slow, over the whole sky
@act(69,79)
def comet_(T):return H.into(dict(B,cam=drift(HOME,T,69)),H.comet(T,66,82))

# 4  the moon comes out of the water
@act(79,89)
def moon_(T):return H.into(dict(B,cam=drift(HOME,T,79,.12)),H.moonrise(T,79,88))

# 5  12 August 2026: the shadow comes from the left, dark on 93, light again on 99
@act(89,101)
def august_(T):return H.into(dict(B,cam=drift(HOME,T,89)),H.eclipse(T,93,99,t1=81))

# 6  shooting stars out of one point: the great ones on 102, 103 and 104.5
@act(101,106)
def shower_(T):return H.into(dict(B,cam=HOME),H.shower(T,(102,103,104.5),some=5,between=(100.5,106.5)))

PICTURES=(('15 star trails',8.6),('15 star trails, whole circles',11.),('16 threads of light',24.3),('16 whale of stars',28.8),('16 crane of stars',42.4),('16 turtle of stars',54.7),('16 umbrella of stars',66.7),('17 great comet',74.),('18 black sun',96.),('18 diamond ring',92.93),('19 moonrise',83.6),('19 moon and its road',87.6),('20 shooting stars',104.52))
def pictures(only=()):
    d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','look');os.makedirs(d,exist_ok=True);film.ready()
    for name,t in PICTURES:
        if only and name.split()[0] not in only:continue
        cv2.imwrite(f'{d}/{name}.jpg',film.draw(int(round(t*FPS)))[...,::-1],[1,90]);print(name,flush=True)
if __name__=='__main__':pictures(sys.argv[2:]) if sys.argv[1:2]==['pictures'] else film.main()
