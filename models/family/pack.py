"""the baked family, folded small: small whole numbers, packed with lzma"""
import numpy as np,lzma,json
FL=[dict(id=lzma.FILTER_LZMA2,preset=9|lzma.PRESET_EXTREME,lc=0,lp=0,pb=0)]
def sq(a):return np.frombuffer(lzma.compress(np.ascontiguousarray(a).tobytes(),format=lzma.FORMAT_RAW,filters=FL),np.uint8)
def un(b,dt,sh):return np.frombuffer(lzma.decompress(b.tobytes(),format=lzma.FORMAT_RAW,filters=FL),dt).reshape(sh)
def planes(a):a=np.ascontiguousarray(a);return a.view(np.uint8).reshape(len(a),-1).T.copy()            # like with like: every byte place by itself
def octa(N):
    n=N/(np.abs(N).sum(1,keepdims=True)+1e-9);u=n[:,:2].copy();b=n[:,2]<0;s=np.where(u>=0,1,-1);u[b]=((1-np.abs(n[:,1::-1]))*s)[b];return np.round(u*127).astype(np.int8)
def deocta(u):
    u=u.astype(np.float32)/127;z=1-np.abs(u).sum(1);b=z<0;s=np.where(u>=0,1,-1);v=u.copy();v[b]=((1-np.abs(u[:,::-1]))*s)[b];n=np.c_[v,z];return n/np.linalg.norm(n,axis=1,keepdims=True)
def order(X,I,part):
    """corners in the order in which triangles that lie side by side meet them"""
    q=((X-X.min(0))/(np.ptp(X,0).max()+1e-9)*1023).astype(np.int64)
    def spread(v):v=(v|v<<16)&0x030000FF;v=(v|v<<8)&0x0300F00F;v=(v|v<<4)&0x030C30C3;return (v|v<<2)&0x09249249
    code=spread(q[:,0])|spread(q[:,1])<<1|spread(q[:,2])<<2;c=np.min(code[I],1)+(part[I[:,0]].astype(np.int64)<<32);I=I[np.argsort(c,kind='stable')];u,f=np.unique(I.ravel(),return_index=True);new=np.full(len(X),-1);o=u[np.argsort(f)];rest=np.setdiff1d(np.arange(len(X)),o);o=np.r_[o,rest];new[o]=np.arange(len(X));return o,new,I
def fold(d,name,out,meta,st):
    X=np.asarray(d['X'],np.float64);part=np.asarray(d.get('m',np.zeros(len(X))),np.int64);o,new,I=order(X,np.asarray(d['I']),part);I=new[I];far=new[np.asarray(d['far'])];X=X[o];lo=X.min(0);sc=float(np.ptp(X,0).max());g=lambda k:np.asarray(d[k])[o];M=dict(n=len(X),t=len(I),f=len(far),lo=lo.tolist(),sc=sc)
    put=lambda k,a:out.__setitem__(name+'_'+k,sq(a));Xi=np.round((X-lo)/sc*16383).astype(np.int32);dX=np.diff(Xi,axis=0,prepend=0);zz=lambda v:((v<<1)^(v>>31)).astype(np.uint32);put('X',planes(zz(dX).astype(np.uint16)));No=octa(g('N'));put('N',np.diff(No,axis=0,prepend=np.int8(0)).T);C=np.round(np.sqrt(np.clip(g('col'),0,1))*255).astype(np.uint8);put('col',np.diff(C,axis=0,prepend=np.uint8(0)).T);put('ao',np.diff(np.round(g('ao')*255).astype(np.uint8),prepend=np.uint8(0)))
    R=I.astype(np.int64);hi=np.maximum.accumulate(R.ravel());put('I',planes(zz((np.r_[-1,hi[:-1]]+1-R.ravel()).astype(np.int32))));put('far',planes(zz(np.diff(far.ravel().astype(np.int64),prepend=0).astype(np.int32))))
    ix,w=g('ix'),g('w');M['nw']=ix.shape[1];w8=np.round(w*255).astype(np.int32);w8[:,0]+=255-w8.sum(1);ix=np.where(w8>0,ix,0).astype(np.uint8);put('ix',ix.T);put('w',np.clip(w8,0,255).astype(np.uint8)[:,1:].T);m=g('m').astype(np.uint8) if 'm' in d else np.zeros(len(X),np.uint8);put('m',m)
    if 'loose' in d:put('loose',np.round(g('loose')*255).astype(np.uint8))
    if 'tint' in d:put('tint',g('tint').astype(np.uint8))
    a=np.isin(m,st);M['nst']=int(a.sum())
    if a.any():put('st',planes(np.round(np.stack([g('s')[a],g('t')[a]],1)*4000).astype(np.int32).clip(-32000,32000).astype(np.int16)))
    meta[name]=M
def pack(b,f):
    out={};meta={}
    for k,d in b.items():
        fold(d,k,out,meta,[2,3] if k!='boot' else [])
        if k=='mitten':meta[k]['joints']={a:[list(map(float,v[0])),list(map(float,v[1])),float(v[2])] for a,v in d['joints'].items()}
        elif k!='boot' and k[:4]!='cage':meta[k].update(J={a:list(map(float,v)) for a,v in d['J'].items()},k=float(d['k']),fine=int(d['fine']),eye=list(map(float,d['eye'])),eyr=float(d['eyr']),open=list(map(float,d['open'])),mouth=list(map(float,d['mouth'])),parts=d['parts'])
        meta[k]['fine']=int(d['fine'])
    out['meta']=np.frombuffer(json.dumps(meta).encode(),np.uint8);np.savez(f,**out);import os;print(f,round(os.path.getsize(f)/1e6,2),'MB');return meta
def load(f):
    z=np.load(f);meta=json.loads(z['meta'].tobytes());O={};uz=lambda v:((v>>1).astype(np.int32)^-(v&1).astype(np.int32))
    for k,M in meta.items():
        n=M['n'];g=lambda a,dt,sh:un(z[k+'_'+a],dt,sh);wide=lambda a,by,cnt,dt:np.ascontiguousarray(g(a,np.uint8,(by*1,-1)).T).reshape(cnt,-1).view(dt)
        d={};d['X']=(np.cumsum(uz(wide('X',6,n,np.uint16).astype(np.uint32)),0)/16383*M['sc']+np.array(M['lo'])).astype(np.float32);d['N']=deocta(np.cumsum(g('N',np.int8,(2,n)).T,0,dtype=np.int8)).astype(np.float32);d['col']=((np.cumsum(g('col',np.uint8,(3,n)).T,0,dtype=np.uint8)/255.)**2).astype(np.float32);d['ao']=np.cumsum(g('ao',np.uint8,(n,)),dtype=np.uint8).astype(np.float32)/255
        e=uz(wide('I',4,M['t']*3,np.uint32).ravel());
        # every number is told by how far it lies below the largest so far
        new=e==0;hi=np.cumsum(new)-1;R=np.where(new,hi,hi+1-e);d['I']=R.reshape(-1,3).astype(np.uint32);d['far']=np.cumsum(uz(wide('far',4,M['f']*3,np.uint32).ravel())).reshape(-1,3).astype(np.uint32)
        d['ix']=g('ix',np.uint8,(M['nw'],n)).T.astype(np.int64);w=g('w',np.uint8,(M['nw']-1,n)).T.astype(np.float32)/255;d['w']=np.c_[1-w.sum(1),w].astype(np.float32);d['m']=g('m',np.uint8,(n,))
        for a in('loose','tint'):
            if k+'_'+a in z:d[a]=g(a,np.uint8,(n,)).astype(np.float32)/(255 if a=='loose' else 1)
        d['s'],d['t']=d['X'][:,0]+d['X'][:,2],d['X'][:,1].copy()
        if M['nst']:q=wide('st',4,M['nst'],np.int16).astype(np.float32)/4000;a=np.isin(d['m'],[2,3]);d['s'][a]=q[:,0];d['t'][a]=q[:,1]
        O[k]=d
    return O,meta
