"""water is sculpted new for every picture (model.py, water.cpp), so nothing baked lies in this folder.  this script counts it, and lays the salt of a pool ready so that the first picture does not wait
   python3 sculpt.py                       how fine everything is, and how long it takes
   python3 sculpt.py pool X Z SIDE DOTS    sculpts the salt of one pool into nightshow/build/near (the same numbers as in Pool)"""
import sys,time
from model import *
def count():
    for n,t in(('drop touches the water',.006),('crown, young',.05),('crown, tallest',.12),('jet comes up',.20),('last drop is loose',.34)):
        a=time.time();d=drop_impact(t,0.,cell=.00042);b=d['bodies'][0];print('%-24s %8d triangles %8d corners   %.1f s'%(n,len(b['I'])//3,len(b['V']),time.time()-a),flush=True)
    a=time.time();W=Pool(-.45,-.62,.9,fn=3072);print('salt of 90 x 90 cm: %d crystals on %d x %d places = %.1f million triangles of height, one every %.2f mm   %.1f s'%(230000*.81,3072,3072,2*3072**2/1e6,.9/3072*1e3,time.time()-a))
    import boots;V,I=boots.boot();print('one boot: %d triangles, %d corners'%(len(I),len(V)))
if __name__=='__main__':
    if sys.argv[1:2]==['pool']:x,z,s=map(float,sys.argv[2:5]);Pool(x,z,s,fn=int(sys.argv[5]) if len(sys.argv)>5 else 2048)
    else:count()
