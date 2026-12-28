"""how calm is the year?  walks through part 2 at 30 pictures a second without drawing (about 15 seconds)
   python3 part2/measure.py        for every shot: the farthest any lantern goes between two pictures (metres, and dots in 1080p through the lens of the shot),
                                   the hardest nudge (change of that movement from one picture to the next), who comes nearest to the lens, and the two that come closest to each other (under 1 they touch)"""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import year as y,numpy as np,acts_a as a_
CAMS={k:getattr(a_,'CAM%d'%k) for k in(1,2,3,4,5,6,7,10) if hasattr(a_,'CAM%d'%k)};CAMS[13]=y.lens13                       # the cameras the film really uses, where they are not those of shots.json
def lens(T):e,a,f=CAMS.get(y.shot(T)+1,y.lens)(T);return np.asarray(e,float),np.asarray(a,float),float(f)
state=lambda T:a_.lay2(T)[1] if 16.08<=T<24. else y.state(T)
def dots(e,a,f,p,H=1080):
    F=y.unit(a-e);R=y.unit(np.cross(F,[0,1,0]));U=np.cross(R,F);q=p-e;z=q@F;k=H/2/math.tan(math.radians(f)/2);return np.stack([k*(q@R),-k*(q@U)],1)/np.maximum(z,1e-3)[:,None],z
name=lambda i:y.TABLE[i][1]
def shot(j):
    s=y.SHOTS[j];ts=np.arange(math.ceil(s['from']*30-1e-6),math.ceil(s['to']*30-1e-6))/30+1e-4;P=None;o=dict(far=(0,),seen=(0,),points=(0,),nudge=(0,),lens=(99,),pair=(99,))
    def top(k,v,sign,T,*r):
        i=int((v*sign).argmax())
        if v[i]*sign>o[k][0]*sign:o[k]=(round(float(v[i]),3),name(i),round(float(T),2),*[q[i] if hasattr(q,'__len__') else q for q in r])
    for T in ts:
        st=state(T);p,sz=st['pos'],st['size'];vis=st['fade']>.01;e,a,f=lens(T);c=p+np.array([0,.5,0])*sz[:,None];xy,z=dots(e,a,f,c);on=vis&(z>.3)&(np.abs(xy[:,0])<1000)&(np.abs(xy[:,1])<580)&(c[:,1]>-.5*sz)
        d=np.where(vis,np.linalg.norm(c-e,axis=1)-.45*sz,99);top('lens',d,-1,T,on);w=np.nonzero(on&(d<25))[0]
        if len(w)>1:
            g=np.abs(c[w][:,None]-c[w][None]);q=sz[w][:,None]+sz[w][None];m=np.maximum(np.hypot(g[...,0],g[...,2])/(.36*q),g[...,1]/(.5*q))+99*np.eye(len(w));i=np.unravel_index(m.argmin(),m.shape)
            if m[i]<o['pair'][0]:o['pair']=(round(float(m[i]),2),name(w[i[0]]),name(w[i[1]]),round(float(T),2))
        if P is not None:
            mv=(p-P['p'])*(vis&P['vis'])[:,None];l=np.linalg.norm(mv,axis=1);both=on&P['on'];top('far',l,1,T,on);top('seen',l*both,1,T);top('points',np.linalg.norm(xy-P['xy'],axis=1)*both,1,T,np.round(z,1))
            if P['mv'] is not None:top('nudge',np.linalg.norm(mv-P['mv'],axis=1)*(both&P['both']),1,T)
        else:mv,both=None,on
        P=dict(p=p,vis=vis,on=on,xy=xy,mv=mv,both=both)
    return o
def main():
    for j,s in enumerate(y.SHOTS):
        o=shot(j);q=lambda k:' '.join(str(x) for x in o[k]);print(f"shot {j+1:2} from {s['from']:6.2f}   farthest in one picture: {q('far')} | in sight: {q('seen')} m | {q('points')} (dots, who, when, metres away) | nudge {q('nudge')} m | nearest to the lens {q('lens')} | closest pair {q('pair')}",flush=True)
if __name__=='__main__':main()
