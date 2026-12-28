"""sets the new heads into a model.py, whoever has changed it since:   python3 put_heads_in.py model.py        (says what it did; does nothing twice)
   nine small places; everything else of the heads is in faces.py and heads.npz"""
import sys,re
f=sys.argv[1];s=open(f).read()
if 'faces.put(' in s:print('the heads are already in');sys.exit()
def once(what,pat,new,n=1):
    global s
    s2,k=re.subn(pat,lambda m:new(m) if callable(new) else new,s,flags=re.S)
    if k<n:sys.exit(f'NOT DONE: did not find the place for: {what}')
    s=s2;print('ok',what)
once('the heads go on',r"(O,M=load\(os\.path\.join\(HERE,'family\.npz'\)\));",lambda m:m[1]+";import faces;faces.put(O,M);")
once('no more moving of old mouths',r"\n        if w in LIP:.*?(?=\n        # head: what a smile)",'')
once('no more old smile',r"\n        # head: what a smile.*?(?=\n        if w in POCKET)","\n        X=d['X'];q=X-J['eyes']")
once('no more painted parting',r"\n        if w=='mother':u=q/hs;t_=[^\n]*",'')
once('the moods, fine and far',r"for a in\('smile','brow','capL','capR'\):i,D=d\[a\];k_=inv\[i\]>=0;mo_\[a\]=\(inv\[i\]\[k_\],D\[k_\]\)",
 "for a in('capL','capR'):i,D=d[a];k_=inv[i]>=0;mo_[a]=(inv[i][k_],D[k_])\n            for a,(i,D,Dn) in d['mood'].items():k_=inv[i]>=0;mo_[a]=(inv[i][k_],D[k_],Dn[k_])")
once('the grain of hair and hats',r"g=~np\.isin\(m,\(2,3\)\)",'g=~np.isin(m,(2,3,26,27,29))')
once('materials',r"    import bodies as b\n    return (\[b\.mat\(.*?\)\])\n",lambda m:"    import bodies as b,faces\n    return faces.mats("+m[1]+")\n")
once('new poses',r"def P_smile\(w,T,k\):return dict\(sm=1\.\)",'''def P_smile(w,T,k):return dict(sm=1.)
def P_wonder(w,T,k):
    """lips a little open, brows up"""
    return dict(wo=1.)
def P_tender(w,T,k):
    """soft lids, the inner ends of the brows a little up"""
    return dict(te=1.,sm=.6)
def P_shut(w,T,k):return dict(li=1.)
def P_eyes(w,T,k):
    """only the eyes: to=(to their left, up), -1..1"""
    x,y=k.get('to',(0,0));return dict(gz=V(.19*y if y>0 else .36*y,.40*x))'''+('' if 'import famgest' in s else '''
def P_blow(w,T,k):
    """cheeks full, lips round: on a star, a candle"""
    return dict(bw=1.)'''))
once('eyes and lids',r"gz=o\['gz'\];bl=np\.clip\(o\['li'\]\+blink\(T,ph\),0,1\);om=.*?\*\.75\n","import faces;gz=faces.gaze(o['gz']);ld=faces.lids(o,m,1-(1-float(np.clip(o['li'],0,1)))*(1-faces.blink(T,ph)),gz[0]);cv=o.get('cv',0.)\n")
once('the eyes meet at what is near',r"R_\(V\(0,gz\[1\]\+sg\*\.02,0\)\)","R_(V(0,gz[1]+sg*(.02-cv),0))")
once('lids go with the eyes',r"R_\(V\(-gz\[0\]\*\.62\+bl\*shut,0,0\)\)","R_(V(ld,0,0))")
once('looking: the head more, the eyes less',r"s\.o\['rn'\]=mix\(s\.o0\['rn'\],V\(-pt\*\.30,yw\*\.30,0\),a\);s\.o\['rd'\]=mix\(s\.o0\['rd'\],V\(-pt\*\.48,yw\*\.50,s\.o0\['rd'\]\[2\]\*\.5\),a\);s\.o\['gz'\]=mix\(s\.o0\['gz'\],V\(np\.clip\(pt\*\.30,-\.32,\.32\),np\.clip\(yw\*\.28,-\.42,\.42\)\),a\)",
 "s.o['rn']=mix(s.o0['rn'],V(-pt*.32,yw*.30,0),a);s.o['rd']=mix(s.o0['rd'],V(-pt*.54,yw*.50,s.o0['rd'][2]*.5),a);s.o['gz']=mix(s.o0['gz'],V(pt*.20,yw*.26),a);s.o['cv']=a*math.atan(s.d['meta']['eye'][0]/max(np.linalg.norm(v),.25))")
once('moods and the light in the eyes',r"for a,k in\(\('smile',s\.o\['sm'\]\),\('brow',s\.o\['br'\]\),\('capL',down\('L'\)\),\('capR',down\('R'\)\)\):\n            if abs\(k\)>\.001:i,D=L\['mo'\]\[a\];Vv\[i,:3\]\+=D\*float\(k\)\n",
 "for a,k in(('capL',down('L')),('capR',down('R'))):\n            if abs(k)>.001:i,D=L['mo'][a];Vv[i,:3]+=D*float(k)\n        import faces\n        faces.move(Vv,L,s.d['meta'],s.o)\n        lt=getattr(s,'light',None);faces.glint(Vv,s.d['meta'],(-.35,.65,.7) if lt is None else s.G['head'].T@(s.Y.T@np.asarray(lt[0],float)),s.o,.45 if lt is None else lt[1])\n")
once('where the light in the eyes comes from',r"    out=\[\];Mt=mats\(\)\n    for w,q in bodies_at\(T,where,yaw,acts,only,at,habits\)\.items\(\):\n",
 "    out=[];Mt=mats();gl=kw.pop('glint',None)                                                   # glint=(x,y,z): the place in the world whose light stands in their eyes; without it: the key\n    for w,q in bodies_at(T,where,yaw,acts,only,at,habits).items():\n        if gl is not None:q.light=(np.asarray(gl(T) if callable(gl) else gl,float)-q.world(q.p['eyes']),.62)\n        elif key is not None:q.light=(key[:3],float(np.clip(2.2*sum(key[3:]),.12,1.)))\n        else:q.light=((-.35,.8,.5),float(np.clip(.12*kw.get('amb',.75),.05,.4)))\n")
once('full cheeks whenever somebody blows, whoever wrote the pose',r"        Bd\[w\]=Body\(w,o,T,p,yw\)\n","        o['bw']=max(o.get('bw',0.),max([a for n,a,k in A[w] if n=='blow']+[0.]))\n        Bd[w]=Body(w,o,T,p,yw)\n")
open(f,'w').write(s)
