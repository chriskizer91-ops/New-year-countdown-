"""THE PEOPLE OF PART 2: five small dark shapes, always from behind.  nobody has a face here (PLAN.md).   both halves of the film use it:   import people as folks
     folks.shapes(T,see,...)           -> dict(bodies=[...]) to lay into a moment: the five in their row at WHERE, backs to us, dark against the light in front of them
        see     the place they look at (x,y,z), or a function of who's name
        dark    how much of the colour of their clothes is left (0 a cut-out, 1 the coats as they are).   edge: a thin line of light round them, (dx,dy,dz,r,g,b) pointing to the light
     folks.water(q,T)                  the last word of a moment with people: boots stand IN the water (models/water)
     folks.other('crane')              opens models/crane/model.py under a name of its own: several models have files of the same name
     folks.high(cam)                   how tall the father stands in the picture, as a share of its height: never more than .33"""
import sys,os,math;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[p for p in(HERE,os.environ.get('ENGINE',os.path.join(HERE,'..','nightshow','engine'))) if p not in sys.path]
import numpy as np
from kit import ss,mix,V
WHERE=V(0,0,-24);NAMES=('smallest','child','father','mother','teen')
def other(name):
    """opens models/<name>/model.py under a name of its own (they are all called model, and bring files of the same names)"""
    import importlib.util as il
    k='model_'+name
    if k not in sys.modules:
        d=os.path.realpath(os.path.join(HERE,'..','models',name));own={x[:-3] for x in os.listdir(d) if x.endswith('.py')};had={n:sys.modules.pop(n) for n in own if n in sys.modules};sp=il.spec_from_file_location(k,d+'/model.py');m=il.module_from_spec(sp);sys.modules[k]=m;sys.path.insert(0,d)
        try:sp.loader.exec_module(m)
        finally:sys.path.remove(d);[sys.modules.pop(n,None) for n in own];sys.modules.update(had)
    return sys.modules[k]
def shapes(T,see=(0,20,-60),where=WHERE,dark=.22,edge=(.0,.5,-.86,.20,.12,.06),bl=1.6,amb=.42,lod=0,wind=.28,**k):
    d=os.path.realpath(os.path.join(HERE,'..','models','family'));sys.path.append(d) if d not in sys.path else None      # it opens its faces.py only when it is asked to draw
    fam=other('family');f=see if callable(see) else (lambda w:see)
    B=fam.family(T,where,0.,{w:[('look',.55 if w in('father','mother') else .75,tuple(f(w)))] for w in NAMES},wind=wind,lod=lod,key=edge,bl=bl,amb=amb,**k)      # heads only half as high as they could: seen from behind, a head laid far back would show its chin
    for b in B:v=b['V'].copy();v[:,6:9]*=dark;b['V']=v
    return dict(bodies=B)
def high(cam,where=WHERE,tall=1.8):
    e,a,f=[np.asarray(x,float) for x in cam[:3]];w=(a-e)/np.linalg.norm(a-e);return tall/(2*math.tan(math.radians(float(f))/2)*abs((where-e)@w))
def water(q,T,**k):
    d=os.path.join(HERE,'..','models','water')
    if d not in sys.path:sys.path.append(d)
    from wet import contact
    return contact(q,T,**k)
