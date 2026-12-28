"""One light for each tone.   Reads the list "tones" and the cues of part3/shots.json, and serves frogs, petals, plates, flippers, rings, feathers and lanterns alike.
       import word as W
       W.sing()                     seven lists of seconds, one for each frog, in the order of the choir (red green orange blue violet rose teal)     choir(T,...,sing=W.sing())
       W.petals(8), W.petals(10)    rows for umbrella(..., lit=): the sixteen that light up one by one and stay;  the word, each tone in petals of its colour
       W.answer(order)              rows for salt(..., lit=): plate after plate, the rim, the four flippers, the head  (shot 13).  order: plate_order(...)
       W.everybody()                (petals, plates) of shot 17: every tone in both, in the same colour;  the last three knocks
       W.rings(T,where)             a ring on the water for every tone, where={colour:(x,z)}     W.light(T,colour) 0..1: how bright a colour is just now, for feathers and lanterns
   times are the song's own seconds.  a row is (second, number, colour as light, strength, stays)"""
import json,os,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));SHOTS=json.load(open(os.environ.get('SHOTS',HERE+'/../../part3/shots.json')))
COLOURS=['red','orange','green','teal','blue','violet','rose']                                       # low to high, as they stand round the circle
RGB=dict(red=(1.,.20,.06),orange=(1.,.46,.06),green=(.42,.92,.12),teal=(.06,.92,.60),blue=(.12,.50,1.),violet=(.52,.26,1.),rose=(1.,.22,.50))
KIND=dict(red=0,orange=1,green=2,teal=3,blue=4,violet=6,rose=7)                                        # the number k of each frog
CHOIR=['red','green','orange','blue','violet','rose','teal']                                           # the order in which choir() seats them
TONES=[(r[0],r[1],r[2]) for r in SHOTS[0]['tones']['rows']];WORD=[(r[0],r[1],r[2]) for r in SHOTS[0]['tones']['rows'] if r[3]=='word']
def tones(colour=None,a=0.,b=1e9,word=False):return [r for r in (WORD if word else TONES) if a<=r[0]<=b and (colour is None or r[2]==colour)]
def cues(shot,id_=None):return [c for c in SHOTS[shot-1]['cues'] if id_ is None or c.get('id')==id_]
def at(shot,id_,nr=0):return cues(shot,id_)[nr]['t']
def sing(a=16.1,b=1e9,word=False,extra=()):
    """seconds for each frog.  extra: (second, colour) more"""
    return [sorted([r[0] for r in tones(c,a,b,word)]+[t for t,c2 in extra if c2==c]) for c in CHOIR]
def petals(shot=8,strength=1.):
    """which petal, when, in which colour"""
    if shot==8:return [(c['t'],i,RGB[c['colour']],strength,True) for i,c in enumerate(cues(8,'petal'))]
    o=[];n={}
    for c in cues(shot,'word'):                                                                          # every colour owns petals i, i+7, i+14; the second word takes the others
        if c['t'] in n:continue
        j=COLOURS.index(c['colour']);own=[p for p in range(16) if p%7==j];k=n.setdefault(c['colour'],0);n[c['colour']]+=1;o+=[(c['t'],p,RGB[c['colour']],(.75+.4*min(c['strength'],1.3))*strength,False) for p in (own if shot!=10 else [own[k%len(own)],own[k%len(own)]+0][:1])]
    return o
PLATE_OF=dict(red=(2,),orange=(1,3),green=(0,4),teal=(6,10),blue=(7,11),violet=(5,9),rose=(8,12))        # which plates have which tone: the middle one the lowest, always in pairs
def plates(shot=17,strength=1.):return [(c['t'],p,RGB[c['colour']],(.75+.4*min(c['strength'],1.3))*strength,False) for c in cues(shot,'word') for p in PLATE_OF[c['colour']]]
def answer(order=range(13)):
    """the ground answers"""
    o=[(c['t'],int(p),None,1.,True) for c,p in zip(cues(13,'plate'),order)]+[(at(13,'rim'),13,None,1.,True)]+[(c['t'],14+i,None,1.,True) for i,c in enumerate(cues(13,'flipper'))]+[(at(13,'head'),18,None,1.,True)];return o
def everybody():
    """shot 17: petals and plates of one colour together, then the knocks: each adds its light and keeps it"""
    k=[c['t'] for c in cues(17,'knock')];pe=petals(17,.8)+[(k[1],p,RGB[COLOURS[p%7]],.55,True) for p in range(16)];pl=plates(17,.9)+[(k[2],p,None,.65,True) for p in range(19)];return pe,pl
def light(T,colour,hold=.55,word=False):
    """0..1, quick up, slow down: only for light"""
    v=0.
    for t,s,_ in tones(colour,T-4*hold,T+.05,word):v=1-(1-v)*(1-min(1,s)*(math.exp(-max(T-t,0)/hold) if T>=t else max(0,1+(T-t)/.05)))
    return v
def rings(T,where,word=False,speed=1.5,life=3.4,width=.035,power=.55):
    """rows for on_water(): a ring for every tone, from the one who sang it"""
    o=[]
    for t,s,c in tones(None,T-life,T,word):
        if c in where:u=T-t;x,z=where[c];o.append([x,z,.16+speed*u,width*(1+1.2*u),*(np.array(RGB[c])*power*min(s,1.4)*min(1,u/.08)*math.exp(-u/1.05)*(1-u/life)),0.])
    return np.array(o).reshape(-1,8)
