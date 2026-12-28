"""where something stands in the water: a dark line, a thin bright edge where the water climbs, soft rings.    the same file lies beside the truck and beside the crane.
     contact(X, D, c, groups, sky=(r,g,b), k=1.)     X a picture of the water (H,W,3), D its depth or None, c the camera
         groups: [(shapes, strength), ...]     shapes: rows x z yaw half-length half-width round, all that belongs to one foot or one tyre.   k: how wide line and rings are (1 a tyre, .42 a toe)
     hook(groups, ...)     the same as a function for  afterU=  of a moment: it draws into the mirror, so the water shakes it like everything else"""
import numpy as np,math
def _ground(c,X,Y):
    """the spot of the water every place in the picture shows"""
    a=(X-c.cx)/c.f;b=(c.cy-Y)/c.f;d=[f+a*r+b*u for f,r,u in((c.fx,c.rx,c.ux),(c.fy,c.ry,c.uy),(c.fz,c.rz,c.uz))];k=np.where(d[1]<-1e-4,c.py/np.maximum(-d[1],1e-4),1e4);return c.px+d[0]*k,c.pz+d[2]*k,k*np.sqrt(d[0]**2+d[1]**2+d[2]**2),d[1]<-1e-4
def contact(X,D,c,groups,sky=(.030,.020,.052),k=1.):
    H,W=X.shape[:2];far=.30*k
    for S,st in groups:
        if st<=.003:continue
        q=[]
        for x,z,yaw,l,w,rd in S:
            for u in(-1,1):
                for v in(-1,1):
                    a,b=u*(l+far),v*(w+far);p=(x+a*math.cos(yaw)-b*math.sin(yaw)-c.px,-c.py,z+a*math.sin(yaw)+b*math.cos(yaw)-c.pz);d=p[0]*c.fx+p[1]*c.fy+p[2]*c.fz
                    if d>.05:q.append((c.cx+c.f*(p[0]*c.rx+p[1]*c.ry+p[2]*c.rz)/d,c.cy-c.f*(p[0]*c.ux+p[1]*c.uy+p[2]*c.uz)/d))
        if len(q)<4:continue
        q=np.array(q);x0,y0=np.maximum(np.floor(q.min(0)).astype(int),0);x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+1,(W,H))
        if x1-x0<3 or y1-y0<1:continue
        nx,ny=(2,4) if (x1-x0)*(y1-y0)<4e5 else (1,2);xs=x0+(np.arange((x1-x0)*nx)+.5)/nx;ys=y0+(np.arange((y1-y0)*ny)+.5)/ny;gx,gz,dist,ok=_ground(c,xs[None].astype(np.float32),ys[:,None].astype(np.float32));d=None
        for x,z,yaw,l,w,rd in S:
            cy,sy=math.cos(yaw),math.sin(yaw);a=np.abs((gx-x)*cy+(gz-z)*sy)-(l-rd);b=np.abs(-(gx-x)*sy+(gz-z)*cy)-(w-rd);e=np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-rd;d=e if d is None else np.minimum(d,e)
        d=d/k;o=np.maximum(d,0);fade=np.clip(1-o/.30,0,1)**1.5;dark=(.62*np.exp(-(o/.016)**1.5)+.34*np.exp(-o/.085))*fade;rim=(np.exp(-((d-.030)/.010)**2)*.42+np.exp(-((d-.105)/.022)**2)*.16+np.exp(-((d-.20)/.03)**2)*.07);f=lambda q:q.reshape(y1-y0,ny,x1-x0,nx).mean((1,3))
        m=f(np.where(ok,dark,0.))*st;r=f(np.where(ok,rim,0.))*st
        if D is not None:v=D[y0:y1,x0:x1]>f(dist)-.05;m=m*v;r=r*v
        Q=X[y0:y1,x0:x1];Q*=(1-m[...,None]).astype(np.float32);Q+=(r[...,None]*(np.asarray(sky)+.55*Q)).astype(np.float32)
def hook(groups,sky=(.030,.020,.052),k=1.):return lambda U,cu:contact(U,None,cu,groups,sky,k)
