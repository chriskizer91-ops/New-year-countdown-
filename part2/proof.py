"""the second pair of eyes on year.py.  it takes nothing from the project's own moon table: the sky is worked out again here
   python3 part2/proof.py sky      the moon of all 365 nights by Meeus, Astronomical Algorithms, 2nd edition (chapters 25, 47, 48, 49, 54), against the paper, dot by dot
   python3 part2/proof.py song     when does every flame really light, and are there always exactly 365?
   python3 part2/proof.py way      30 pictures a second over the whole song: jumps, speed, turning, the lens, the water
   python3 part2/proof.py          all three.  it ends with 'clean' or with a list"""
import sys,os,math,json,datetime as dt;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import numpy as np
BAD=[]
def bad(*a):BAD.append(' '.join(str(x) for x in a));print('   !!',BAD[-1],flush=True)
sin,cos,rad=(lambda d:math.sin(math.radians(d))),(lambda d:math.cos(math.radians(d))),math.radians
# ---------------------------------------------------------------- the sky, once more
J2000=dt.datetime(2000,1,1,12);DT=69/86400                                                          # delta T: 69 seconds in 2026
jde=lambda t:2451545+(t-J2000).total_seconds()/86400+DT
utc=lambda j:J2000+dt.timedelta(days=j-2451545-DT)
# table 47.A and 47.B, all terms above .002 degrees: D M M' F, sine of the longitude (1e-6 degrees), cosine of the distance (metres)
LR=[(0,0,1,0,6288774,-20905355),(2,0,-1,0,1274027,-3699111),(2,0,0,0,658314,-2955968),(0,0,2,0,213618,-569925),(0,1,0,0,-185116,48888),(0,0,0,2,-114332,-3149),(2,0,-2,0,58793,246158),(2,-1,-1,0,57066,-152138),(2,0,1,0,53322,-170733),(2,-1,0,0,45758,-204586),(0,1,-1,0,-40923,-129620),(1,0,0,0,-34720,108743),(0,1,1,0,-30383,104755),(2,0,0,-2,15327,10321),(0,0,1,2,-12528,0),(0,0,1,-2,10980,79661),(4,0,-1,0,10675,-34782),(0,0,3,0,10034,-23210),(4,0,-2,0,8548,-21636),(2,1,-1,0,-7888,24208),(2,1,0,0,-6766,30824),(1,0,-1,0,-5163,-8379),(1,1,0,0,4987,-16675),(2,-1,1,0,4036,-12831),(2,0,2,0,3994,-10445),(4,0,0,0,3861,-11650),(2,0,-3,0,3665,14403),(0,1,-2,0,-2689,-7003),(2,0,-1,2,-2602,0),(2,-1,-2,0,2390,10056),(1,0,1,0,-2348,6322),(2,-2,0,0,2236,-9884)]
LB=[(0,0,0,1,5128122),(0,0,1,1,280602),(0,0,1,-1,277693),(2,0,0,-1,173237),(2,0,-1,1,55413),(2,0,-1,-1,46271),(2,0,0,1,32573),(0,0,2,1,17198),(2,0,1,-1,9266),(0,0,2,-1,8822),(2,-1,0,-1,8216),(2,0,-2,-1,4324),(2,0,1,1,4200),(2,1,0,-1,-3359),(2,-1,-1,1,2463),(2,-1,0,1,2211),(2,-1,-1,-1,2065)]
def heaven(j):
    """moon and sun as seen from the middle of the earth: longitude, latitude (degrees), distance (km)"""
    T=(j-2451545)/36525;L=218.3164477+481267.88123421*T-.0015786*T*T;D=297.8501921+445267.1114034*T-.0018819*T*T;M=357.5291092+35999.0502909*T-.0001536*T*T;m=134.9633964+477198.8675055*T+.0087414*T*T;F=93.2720950+483202.0175233*T-.0036539*T*T;E=1-.002516*T-.0000074*T*T
    a=lambda q:q[0]*D+q[1]*M+q[2]*m+q[3]*F;A1,A2,A3=119.75+131.849*T,53.09+479264.290*T,313.45+481266.484*T
    lo=sum(q[4]*E**abs(q[1])*sin(a(q)) for q in LR)+3958*sin(A1)+1962*sin(L-F)+318*sin(A2);r=sum(q[5]*E**abs(q[1])*cos(a(q)) for q in LR);la=sum(q[4]*E**abs(q[1])*sin(a(q)) for q in LB)-2235*sin(L)+382*sin(A3)+175*sin(A1-F)+175*sin(A1+F)+127*sin(L-m)-115*sin(L+m)
    Ms=357.52911+35999.05029*T;C=(1.914602-.004817*T)*sin(Ms)+.019993*sin(2*Ms)+.000289*sin(3*Ms);e=.016708634-.000042037*T;R=1.000001018*(1-e*e)/(1+e*cos(Ms+C));S=280.46646+36000.76983*T+C-.00569                # .00569: the light of the sun is eight minutes old
    return (L+lo/1e6)%360,la/1e6,385000.56+r/1000,S%360,R*149597870.7
def lit(j):
    """chapter 48: the lit part of the disc (0 to 1), and the way from the sun, 0 to 360 degrees: under 180 it grows"""
    lo,la,d,s,R=heaven(j);psi=math.acos(cos(la)*cos(lo-s));i=math.atan2(R*math.sin(psi),d-R*math.cos(psi));return (1+math.cos(i))/2,(lo-s)%360
def phase(deg,near):
    """the moment the moon is that far ahead of the sun: 0 new, 90 first quarter, 180 full, 270 last quarter"""
    j=near
    for _ in range(12):x=((lit(j)[1]-deg+180)%360)-180;j-=x/12.19
    return j
def phases49(k):
    """chapter 49, the main terms, as a second way to the same moment (new moon for whole k, full for k+.5)"""
    T=k/1236.85;J=2451550.09766+29.530588861*k+.00015437*T*T;M=2.5534+29.10535670*k;m=201.5643+385.81693528*k+.0107582*T*T;F=160.7108+390.67050284*k-.0016118*T*T;O=124.7746-1.56375588*k;E=1-.002516*T
    new=abs(k-round(k))<.1;c=[(-.40720,m),(.17241*E,M),(.01608,2*m),(.01039,2*F),(.00739*E,m-M),(-.00514*E,m+M),(.00208,2*M),(-.00111,m-2*F),(-.00057,m+2*F),(.00056*E,2*m+M),(-.00042,3*m),(.00042*E,M+2*F),(.00038*E,M-2*F),(-.00024*E,2*m-M),(-.00017,O)] if new else [(-.40614,m),(.17302*E,M),(.01614,2*m),(.01043,2*F),(.00734*E,m-M),(-.00515*E,m+M),(.00209,2*M),(-.00111,m-2*F),(-.00057,m+2*F),(.00056*E,2*m+M),(-.00042,3*m),(.00042*E,M+2*F),(.00038*E,M-2*F),(-.00024*E,2*m-M),(-.00017,O)]
    J+=sum(a*sin(x) for a,x in c)+.000325*sin(299.77+.107408*k);g=.2070*E*sin(M)+.0024*E*sin(2*M)-.0392*sin(m)+.0116*sin(2*m)-.0073*E*sin(m+M)+.0067*E*sin(m-M)+.0118*sin(2*F);P=g
    Q=5.2207-.0048*E*cos(M)+.0020*E*cos(2*M)-.3299*cos(m)-.0060*E*cos(m+M)+.0041*E*cos(m-M);W=abs(cos(F));gam=(P*cos(F)+Q*sin(F))*(1-.0048*W);u=0.0059+.0046*E*cos(M)-.0182*cos(m)+.0004*cos(2*m)-.0005*cos(M+m);return J,F%360,gam,u   # gam, u: chapter 54, how the shadow passes
MON='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split();DAYS=[dt.date(2026,1,1)+dt.timedelta(i) for i in range(365)];call=lambda i:f'{DAYS[i].day:02} {MON[DAYS[i].month-1]}'
evening=lambda i,h=27:jde(dt.datetime(2026,1,1)+dt.timedelta(i,hours=h))                              # nine in the evening six hours west of Greenwich, as the engine says: 03:00 the next day in UTC
def sky():
    import year as y,paper
    rows=y.TABLE;K=range(365);L=np.array([lit(evening(i)) for i in K]);mine,ahead=L[:,0],L[:,1]
    print('THE SKY.  worked out here, against shots.json and against the paper');d=np.abs(mine-y.MOON);print(f'  lit part, table of shots.json: at most {d.max():.3f} off (night {rows[int(d.argmax())][1]}), {(d>.0101).sum()} nights more than .01 off')
    if d.max()>.0125:bad('the table is wrong on',[rows[i][1] for i in np.nonzero(d>.0125)[0]])
    if [r[1] for r in rows]!=[call(i) for i in K] or [r[0] for r in rows]!=list(K):bad('the dates of the table are not the 365 days of 2026')
    # the paper itself, dot by dot: how much of the painted disc is lit, and on which side
    P=paper.sheets();N,D,CY=paper.N,paper.D,paper.CY;yy,xx=np.mgrid[0:N,0:N];X,Y=(xx-N/2+.5)/(D/2),(CY-yy-.5)/(D/2);r=np.hypot(X,Y);disc=r<.965;M0=np.asarray(P[int(np.argmin(mine))],float)/127.5;gain=np.asarray(P[int(np.argmax(mine))],float)/127.5-M0
    f=np.zeros(365);side=np.zeros(365);dec=y.state(100.)['dec']
    for i in K:
        m=np.asarray(P[i],float)/127.5-M0;on=(m>.42*gain)&disc;f[i]=on.sum()/disc.sum();side[i]=(on*X).sum()/max(on.sum(),1)
    q=np.abs(f-mine);print(f'  lit part, painted on the paper: at most {q.max():.3f} off (night {call(int(q.argmax()))}: painted {f[q.argmax()]:.3f}, true {mine[q.argmax()]:.3f}), half of the nights less than {np.median(q):.3f}')
    if q.max()>.06:bad('the paper shows another moon on',[call(i) for i in np.nonzero(q>.06)[0]])
    wax=ahead<180;ok=(mine>.97)|(mine<.03);wrong=[call(i) for i in K if not ok[i] and (side[i]>0)!=wax[i]];print(f'  light on the right while it grows, on the left while it shrinks (north of the equator): {365-ok.sum()-len(wrong)} of {365-ok.sum()} nights right')
    if wrong:bad('lit from the wrong side',wrong)
    print('  the thirteen full moons and the quarters, in the time of the film (UTC-6), and the lantern nearest to each')
    ev=[]
    for deg,nm in((0,'new'),(90,'first quarter'),(180,'full'),(270,'last quarter')):
        j=evening(0)-3
        while True:
            j=phase(deg,j+(0 if not ev or ev[-1][1]!=nm else 29.53))
            if ev and ev[-1][1]==nm and j-ev[-1][0]<20:j=phase(deg,ev[-1][0]+29.9)
            t=utc(j)-dt.timedelta(hours=6)
            if t.year>2026:break
            ev.append((j,nm))
    ev=[(j,n) for j,n in sorted(ev) if (utc(j)-dt.timedelta(hours=6)).year==2026];full=[]
    for j,n in ev:
        t=utc(j)-dt.timedelta(hours=6);i=int(np.argmin([abs(evening(i)-j) for i in K]));a,b=max(i-1,0),min(i+1,364);best={'new':mine,'full':-mine}.get(n,np.abs(mine-.5));got={'new':f,'full':-f}.get(n,np.abs(f-.5));w=range(max(i-3,0),min(i+4,365));k=min(w,key=lambda k:got[k]);k2=min(w,key=lambda k:best[k])
        note=''
        if n in('new','full'):
            e=round((t-dt.datetime(2000,1,6)).days/29.530588861*2)/2;c=[phases49(k_+h) for k_ in range(318,336) for h in(0,.5)];c=min(c,key=lambda q:abs(q[0]-j));g,u=abs(c[2]),c[3]
            if n=='new' and g<1.5433+u:note='  ECLIPSE OF THE SUN, '+('total' if u<0 and g<.9972 else 'a ring' if g<.9972 else 'partial')+f', middle of the shadow {g:.2f} earth radii off'
            if n=='full' and (1.0128-u-g)/.545>0:note=f'  ECLIPSE OF THE MOON, {min((1.0128-u-g)/.545,9):.2f} of its width in the shadow, '+('total' if (1.0128-u-g)/.545>1 else 'partial')
            if abs(c[0]-j)*1440>4:bad('chapters 47 and 49 disagree',t)
        if n=='full':full.append(i)
        print(f"    {t:%d %b %H:%M} {n:14} lantern {call(i)}  painted {f[i]:.2f}  true {mine[i]:.3f}{note}")
        if n in('new','full') and abs(mine[k]-mine[i])>.012:bad(n,'moon painted on',call(k),'but it stood on',call(i))
        if n in('first quarter','last quarter') and abs(f[i]-mine[i])>.06:bad(n,call(i),'is painted',round(f[i],2),'and was',round(mine[i],2))
    if [int(x) for x in y.FULL]!=full:print('    year.py calls these its full moons:',[call(int(x)) for x in y.FULL if x not in full],'instead of',[call(x) for x in full if x not in list(y.FULL)])
    if int(dec[61])!=paper.COPPER or int(dec[223])!=paper.RING:bad('3 March or 12 August carries the wrong paper')
    others=[i for i in K if i not in(61,223) and dec[i]!=i]
    if others:bad('wrong moon on',[call(i) for i in others])
def sheet(to=None):
    """all 365 lanterns as the painter really draws them, one line for every month, and the side of the light measured in that picture"""
    import year as y,cv2;from stage2 import Stage2
    W,H=2560,1440;S=Stage2(W,H);y.dress(S);T=100.;st=y.state(T);f0=26.;c=np.array([0,40.,0]);dz=60.;m,d=y.MONTH,y.DAY;p=np.stack([(d-16)*1.02,40.+(6.5-m)*1.30-.5,np.full(365,-dz)],1)
    st.update(pos=p,size=np.ones(365),yaw=np.arctan2(-p[:,2],-p[:,0]),lean=(np.zeros(365),np.zeros(365)),fire=np.full(365,.85),fade=np.ones(365),wet=np.zeros(365),below=np.ones(365));st['moonk'][223]=4
    B=S.picture(dict(cam=(c,c-[0,0,1],2*math.degrees(math.atan(16.4*H/W/dz))),focus=dz,K=0.,expo=6.2,gsky=.25,gstar=0.,turn=.889,amp=.001,r0=.5,t=T,grain=0.,vig=0.,glow=.05,**y.rows(T,s=st)));k=W/2/16.4
    if to:cv2.imwrite(to,B[...,::-1],[1,93]);print('  ',to)
    g=B.astype(float).mean(2);L=np.array([lit(evening(i)) for i in range(365)]);wrong=[];n=0
    for i in range(365):
        if i in(61,223) or not .16<L[i,0]<.84:continue
        u,v=W/2+p[i,0]*k,H/2-(p[i,1]+.63-40)*k;a=g[int(v-.10*k):int(v+.12*k)];l,r=a[:,int(u-.15*k):int(u-.04*k)].mean(),a[:,int(u+.04*k):int(u+.15*k)].mean();n+=1
        if (r>l)!=(L[i,1]<180):wrong.append(call(i))
    print(f'  in the drawn picture the light is on the right side of the moon on {n-len(wrong)} of {n} nights')
    if wrong:bad('drawn the wrong way round',wrong)
# ---------------------------------------------------------------- the song
def song():
    import year as y
    G=json.load(open(HERE+'/song.json'));S={k:np.array(G[k],float).reshape(-1,2) for k in('kick','clap','tick','note')};KIND={'deep drum':'kick','clap':'clap','tick':'tick','note':'note'};al=np.sort(np.concatenate([S[k][:,0] for k in S]));off=lambda t,a=al:float(np.abs(a-t).min())
    print('THE SONG.  when does the flame of each night really jump up?')
    ts=np.arange(0,100,1/500.);F=np.array([y.light(t) for t in ts]);d=np.diff(F,axis=0);on=np.zeros(365);cue=np.array([r[3] for r in y.TABLE])
    lt=np.arange(64,68,1/500.);L=np.array([y.lit_little(t) for t in lt]);on[y.LITTLE]=lt[1+int(np.argmax(np.diff(L)))]
    for i in range(365):
        if i==y.LITTLE:continue
        first=np.nonzero(F[:,i]>.75*y.BASE[i]+.02)[0][0];a,b=max(int((cue[i]-1)*500),0),int((cue[i]+1)*500);on[i]=ts[1+a+int(np.argmax(d[a:b,i]))]
        if ts[first]<cue[i]-.04 and i not in(0,120,364):bad(call(i),'burns already at',round(ts[first],2),'and its sound comes at',cue[i])
    e=np.abs(on-cue);s=np.array([off(t) for t in on]);print(f'  against the table: at most {e.max():.3f} s off ({call(int(e.argmax()))}); against the nearest real sound in song.json: at most {s.max():.3f} s ({call(int(s.argmax()))})')
    for i in np.nonzero((e>.04)|(s>.04))[0]:
        print(f'    {call(i)}: table {cue[i]}, jumps at {on[i]:.2f}, nearest sound {al[np.argmin(np.abs(al-on[i]))]:.2f}')
        if i!=y.LITTLE:bad(call(i),'does not light on its sound')
    kinds=[i for i in range(365) if off(cue[i],S[KIND[y.TABLE[i][4]]][:,0])>.04];print(f'  names of the sounds in the table: {len(kinds)} of 365 name a kind of sound that is not there within .04 s (the seconds are right)')
    print('  the lightings of the great moon:',[f'{near:.3f}' for near in sorted(set(round(float(y.PHASE[y.GROUP==g].min()),3) for g in range(5)))])
    n=0;worst=1.
    for T in np.arange(math.ceil(y.near(91.43)),y.near(171.47)-.01,1/3):                              # every third of a second
        st=y.state(T);q=y.rows(T);n+=1;k=np.sort(q['Ad']);want=np.sort(st['dec'])
        if len(k)!=365 or len(set(k.tolist()))!=365 or (k!=want).any():bad(f'at {T:.2f} there are {len(k)} lanterns above the water, {len(set(k.tolist()))} different ones')
        if not np.isfinite(q['A']).all() or not np.isfinite(q['U']).all():bad(f'at {T:.2f} a number is broken')
        p=st['pos'];D=np.linalg.norm(p[:,None]-p[None],axis=2)+9*np.eye(365);worst=min(worst,D.min())
        out=[call(i) for i in np.nonzero(st['fire']<=0)[0] if i!=y.LITTLE]
        if out:bad(f'at {T:.2f} dark:',out[:9])
        if (st['fade']<.99).any():bad(f'at {T:.2f} see-through:',[call(i) for i in np.nonzero(st['fade']<.99)[0]][:9])
    print(f'  looked {n} times between the last arrival (91.43) and the first one that sinks (171.47): 365 different lanterns every time' if not any('lanterns above' in b for b in BAD) else '',f'| two middles never nearer than {worst:.2f} m')
# ---------------------------------------------------------------- the way
class GATHER:
    """the one exception: while the great moon gathers (131.11 to 136) 365 embers cross 120 m away, each 20 to 30 dots high, and some go through each other"""
    def __init__(s,y):pass
    def __contains__(s,t):return 131.1<t<136
def way(show=6):
    import year as y,measure as me                                                              # measure knows the layout and the cameras the film really uses
    FPS=30;ts=np.arange(int(182.64*FPS))/FPS+1e-4;cut=[c for c in y.CUTS[1:-1]];S=[me.state(t) for t in ts];P=np.array([s['pos'] for s in S]);Z=np.array([s['size'] for s in S]);YA=np.array([s['yaw'] for s in S]);AX=np.array([s['lean'][0] for s in S]);AZ=np.array([s['lean'][1] for s in S]);FD=np.array([s['fade'] for s in S]);FI=np.array([s['fire'] for s in S]);E=np.array([np.concatenate([np.ravel(v) for v in me.lens(t)]) for t in ts])
    sh=np.array([y.shot(t) for t in ts]);same=(sh[1:]==sh[:-1]);same2=same[1:]&same[:-1];vis=FD>.01;C=P+Z[...,None]*np.array([0,.45,0])
    print('THE WAY.  30 pictures a second, all 365 lanterns, the cuts left out')
    # where in the picture, 1080 lines high
    e,a,f=E[:,:3],E[:,3:6],E[:,6];u=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True);Fw=u(a-e);R=u(np.cross(Fw,[0,1,0]));U=np.cross(R,Fw);q=C-e[:,None];z=np.einsum('tni,ti->tn',q,Fw);k=540/np.tan(np.radians(f)/2);X=np.einsum('tni,ti->tn',q,R)/np.maximum(z,.05)*k[:,None];Y=np.einsum('tni,ti->tn',q,U)/np.maximum(z,.05)*k[:,None];hz=Z/np.maximum(z,.05)*k[:,None];inn=vis&(z>.2)&(np.abs(X)<960+hz*.5)&(np.abs(Y)<540+hz*.6)&(C[...,1]>-.55*Z)
    def top(name,v,unit_,limit=None,only=None,n=show):
        """the worst of a table (picture, night), one line a shot"""
        w=np.where(only,v,0) if only is not None else v;o=[]
        for j in range(19):
            m=sh[:len(w)]==j
            if m.any():b=w[m];i=np.unravel_index(int(b.argmax()),b.shape);o.append((float(b[i]),j+1,float(ts[:len(w)][m][i[0]]),call(i[1])))
        o.sort(reverse=True);print(f'  {name}: '+', '.join(f'{v_:.3g} {unit_} (shot {j}, {t:.2f}, {c})' for v_,j,t,c in o[:n]))
        if limit and o[0][0]>limit:
            for v_,j,t,c in o:
                if v_>limit:bad(f'{name}: {v_:.3g} {unit_} in shot {j} at {t:.2f}, {c}, the limit is {limit}')
        return o
    d=np.diff(P,axis=0);sp=np.linalg.norm(d,axis=2)*FPS;ok=same[:,None]&vis[1:]&vis[:-1];top('fastest way of a lantern in the picture',sp,'m/s',14,ok&(inn[1:]|inn[:-1]));top('fastest anywhere',sp,'m/s',None,ok,3)
    ac=np.linalg.norm(d[1:]-d[:-1],axis=2)*FPS*FPS;ok2=same2[:,None]&vis[2:]&vis[:-2];top('hardest push',ac,'m/s2',14,ok2&inn[1:-1]);j3=np.linalg.norm(np.diff(P,3,axis=0),axis=2)*1000;s3=(sh[3:]==sh[:-3])[:,None]&vis[3:]&vis[:-3];top('sharpest corner',j3,'mm in one picture',12,s3&inn[2:-1])
    dots=np.hypot(np.diff(X,axis=0),np.diff(Y,axis=0));top('way in the picture, 1080p, between two pictures',dots,'dots',45,ok&inn[1:]&inn[:-1]);rel=hz[1:];top('the same, in heights of the lantern itself',dots/np.maximum(rel,8),'heights',.6,ok&inn[1:]&inn[:-1])
    dy=np.abs(np.angle(np.exp(1j*np.diff(YA,axis=0))))*FPS*57.3;top('turning round itself',dy,'degrees/s',60,ok&inn[1:]);le=np.degrees(np.hypot(AX,AZ));top('leaning',le,'degrees',16,inn);top('change of the lean',np.degrees(np.hypot(np.diff(AX,axis=0),np.diff(AZ,axis=0)))*FPS,'degrees/s',25,ok&inn[1:])
    top('change of size',np.abs(np.diff(Z,axis=0))/Z[1:]*FPS,'of itself a second',1.,ok&inn[1:]);top('fading in or out in one picture',np.abs(np.diff(FD,axis=0)),'of 1',None,same[:,None]&(inn[1:]|inn[:-1])&(FI[1:]<=0)&(FI[:-1]<=0))
    # the wheel
    w=np.array([math.degrees(y.turned(t)) for t in ts]);ro=np.array([math.degrees(y.rock(t)) for t in ts]);m=ts<131.11;v=np.diff(w)*FPS;r=np.diff(w+ro)*FPS;print(f'  the wheel: turns at most {np.abs(r[m[1:]]).max():.2f} degrees a second, {w[m][-1]:.1f} in all before the cut, rocks {np.abs(ro).max():.2f} degrees')
    if np.abs(r).max()>8 or np.abs(ro).max()>3.001:bad('the wheel is faster than 8 degrees a second or rocks more than 3')
    # the lens: the paper itself, a barrel .36 of the size thick
    h=np.clip((e[:,None,1]-P[...,1])/Z,0,1.02);near=np.linalg.norm(np.stack([e[:,None,0]-P[...,0],e[:,None,1]-P[...,1]-h*Z,e[:,None,2]-P[...,2]],-1),axis=-1)/Z-.36;near=np.where(vis,near*Z,99);o=[]
    for j in range(19):m=sh==j;b=near[m];i=np.unravel_index(int(b.argmin()),b.shape);o.append((float(b[i]),j+1,float(ts[m][i[0]]),call(i[1]),bool(inn[m][i])))
    o.sort();print('  nearest to the lens: '+', '.join(f'{v_:.2f} m (shot {j}, {t:.2f}, {c}{"" if s_ else ", not in the picture"})' for v_,j,t,c,s_ in o[:show]))
    if o[0][0]<.5:bad('a lantern comes through the lens',o[0])
    # the water: from its lighting on no rim may dip in again before its time
    on=np.array([r[3] for r in y.TABLE]);wet=[]
    for i in range(365):
        up=ts>on[i]+(8.1 if i==0 else 1.3 if i<10 else 1.05);low=P[:,i,1]<-.035;lim=y.TOUCH if i!=y.LITTLE else 101.17
        if i==y.LITTLE:up&=(ts<101.1)|((ts>101.2)&(ts<166.6))
        b=up&low&(ts<(lim if i!=y.LITTLE else 166.6))&vis[:,i]
        if b.any():wet.append((call(i),round(float(ts[b][0]),2),round(float(P[b,i,1].min()),2)))
    print(f'  under the water after coming up and before the settling: {len(wet)} lanterns',wet[:8])
    if wet:bad('under the water when they should not be:',wet[:12])
    t0=y.TOUCH;at=[y.places(t0-1/30)[0][:,1],y.places(t0)[0][:,1],y.places(t0+1/30)[0][:,1]];print(f'  the great landing at {t0:.3f}: one picture before it the rims are {at[0].min():.3f} to {at[0].max():.3f} m high, on it {at[1].min():.3f} to {at[1].max():.3f}')
    if np.abs(np.delete(at[1],y.LITTLE)).max()>.02:bad('not everybody lands on the drum')
    # two at the same place
    o=[];
    for n in range(0,len(ts),3):
        k_=np.nonzero(inn[n]&(hz[n]>14))[0]                                                      # everybody who is seen at least 14 dots high
        if len(k_)<2:continue
        g=np.abs(P[n,k_][:,None]-P[n,k_][None]);s_=Z[n,k_][:,None]+Z[n,k_][None];m_=np.maximum(np.hypot(g[...,0],g[...,2])/(.36*s_),g[...,1]/(.5*s_))+99*np.eye(len(k_));i=np.unravel_index(int(m_.argmin()),m_.shape);o.append((float(m_[i]),float(ts[n]),call(k_[i[0]]),call(k_[i[1]]),float(z[n,k_[i[0]]])))
    o.sort();print('  two that come closest in the picture (under 1 they cut into each other): '+', '.join(f'{v_:.2f} at {t:.2f} ({c} and {d_}, {z_:.0f} m away)' for v_,t,c,d_,z_ in o[:4]),f'| {sum(q[0]<1 for q in o)} pictures of {len(o)} under 1');late=[q for q in o if q[0]<1];print('    under 1, by shot:',{j:(sum(1 for q in late if y.shot(q[1])==j-1),min(q for q in late if y.shot(q[1])==j-1)[:4]) for j in sorted({y.shot(q[1])+1 for q in late})})
    for q in o:
        if q[0]<.93 and q[1] not in GATHER(y):bad('two lanterns cut into each other',q);break
    return dict(ts=ts,P=P,S=S,inn=inn,X=X,Y=Y,hz=hz,z=z)
if __name__=='__main__':
    c=sys.argv[1:] or['sky','song','way']
    for n in c:dict(sky=sky,sheet=lambda:sheet(HERE+'/pictures/every night.jpg'),song=song,way=way)[n]();print()
    print('clean' if not BAD else f'{len(BAD)} things are not right:\n  '+'\n  '.join(BAD))
