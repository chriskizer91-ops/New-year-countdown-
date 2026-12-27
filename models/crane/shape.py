"""the measures of the bird, used by the sculptor (sculpt.py) and by the living model (model.py).   metres; x along her from tail to bill, y up, z to her right"""
import numpy as np,math
TAU=2*math.pi
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# one skin from the tail to the bill: x, half width, up, down
PROFILE=np.array([
(-.345,.005,.004,.006),(-.330,.021,.012,.020),(-.300,.039,.022,.036),(-.250,.063,.040,.060),(-.190,.086,.061,.087),(-.110,.109,.083,.118),(-.030,.122,.098,.140),(.050,.124,.102,.147),(.120,.114,.097,.139),(.180,.097,.087,.119),(.230,.079,.074,.097),(.280,.063,.062,.077),(.340,.0495,.0505,.0600),(.410,.0400,.0415,.0470),(.500,.0335,.0350,.0375),(.600,.0290,.0305,.0315),(.700,.0258,.0275,.0278),(.780,.0242,.0262,.0260),(.830,.0243,.0268,.0265),(.862,.0258,.0290,.0280),(.888,.0272,.0308,.0292),(.910,.0270,.0304,.0290),(.930,.0246,.0278,.0268),(.947,.0205,.0236,.0232),(.960,.0162,.0188,.0190),(.970,.0128,.0150,.0156),(.978,.0104,.0122,.0128)])
X0,XN0,XN1,X1=-.345,.270,.800,.978                    # body | neck | head
SEC=dict(body=(X0,XN0,206,288),neck=(XN0,XN1,214,144),head=(XN1,X1,180,288))      # from, to, rings, corners round
from scipy.interpolate import PchipInterpolator as _P
_pr=_P(PROFILE[:,0],PROFILE[:,1:])
def surface(x,ph):
    """x (n,), ph (m,) round her, 0 = back, pi = belly, + = right.   (n,m,3)"""
    q=_pr(np.clip(x,X0,X1));a,t,b=q[:,0:1],q[:,1:2],q[:,2:3];c,s=np.cos(ph)[None],np.sin(ph)[None];bd=ss(.36,.20,x)[:,None]        # bd: body, not neck
    k=np.where(c>0,t,b);y=k*c;z=a*s*(1-.13*bd*np.clip(-c,0,1)**1.5)*(1-.05*bd*np.clip(c,0,1)**2);y=y-bd*.012*np.clip(-c,0,1)**6;return np.stack([np.broadcast_to(x[:,None],y.shape),y,z],-1)
# the eye
EYE_X,EYE_PH,EYE_R=.917,math.radians(69),.0078
# the bill
BILL0,BILL1,GAPE=.950,1.122,-.0030
# legs: length of shin and foot bone, and how thick the leg is from knee to foot: along, fore and aft, across
TIBIA,TARSUS=.335,.325
LEG=np.array([(0,.006,.005),(.012,.030,.022),(.035,.049,.036),(.065,.050,.037),(.10,.040,.031),(.14,.028,.024),(.175,.0170,.0155),(.200,.0112,.0104),(.225,.0092,.0084),(.270,.0085,.0078),(.305,.0104,.0095),(.325,.0140,.0118),(.340,.0152,.0126),(.355,.0136,.0118),(.380,.0098,.0090),(.420,.0076,.0070),(.520,.0070,.0063),(.600,.0076,.0070),(.635,.0098,.0094),(.655,.0100,.0098),(.660,.0088,.0092)])
FEATHERED=.190
_lg=_P(LEG[:,0],LEG[:,1:])
def leg_r(q):return _lg(np.clip(q,0,.66))
