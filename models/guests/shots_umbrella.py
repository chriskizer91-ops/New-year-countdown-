FOLK=lambda T,at,yaw,acts=None,**k:fam().family(T,at,yaw,acts or {},**k)
@act(72.17,88.19)
def under8(T):
    c=cam(8,T);op=1-.27*sum(ss(t-.45,t+.30,T) for t in(77.5,78.0,78.84,79.75))/1.0*.90+ .972*ss(80.17,83.2,T);br=mix(1,.10,np.clip(sum(ss(t-.5,t+.35,T) for t in(77.5,78.0,78.84,79.83))/4,0,1))+.55*ss(80.3,83.2,T)
    g=G.umbrella(T,(0,24,-17),20.,beats=[74.86,86.15],open_=op,lit=W_.petals(8),light=[72.17,73.36,74.86,76.16,86.15],bright=br,eye=c[0]);return G.into(dict(cam=c,focus=24.,K=4.,expo=6.6,amp=.0012,**field(60,((-40,40),(8,40),(-60,20)),12,T,.12,near=[(-9.,9.,-14.),(7.5,8.,-9.)])),g)
@act(88.19,96.18)
def half9(T):
    c=cam(9,T);g=G.umbrella(T,(0,26,-46),27.,beats=[88.6,92.6],lit=[(80.,p,W_.RGB[W_.COLOURS[p%7]],.55,True) for p in range(16)],light=[88.2-1.2,90.5,93.35],bright=.9,eye=c[0])
    q=dict(cam=c,focus=40.,K=4.,expo=6.6,amp=.0012,r0=.62,**field(110,((-60,60),(1.5,34),(-110,-14)),12,T,.12));q['bodies']=FOLK(T,(-.2,0,2.),0.,{'smallest':[('point',.8,{})],'child':[('up',.6)],'father':[('up',.6)],'mother':[('up',.7)],'teen':[('up',.8)]},key=(.2,.6,-.5,.16,.14,.22));return G.into(q,g)
@act(96.18,104.18)
def beside10(T):
    c=cam(10,T);g=G.umbrella(T,(0,26,-46),27.,beats=[96.18,100.18],lit=W_.petals(10),light=[97.67-1.,101.66-1.],bright=.8,eye=c[0]);q=dict(cam=c,focus=46.,K=5.,expo=6.6,amp=.0012,**field(110,((-60,60),(1.5,44),(-110,-10)),12,T,.12))
    q['bodies']=crane().crane(T,((96.,22.,19.,-9.),(98.5,17.,22.,-14.),(101.,9.,26.,-20.),(104.4,-3.,30.,-25.)),'fly',detail=1);return G.into(q,g)
@act(260,268)
def crown(T):
    """close: the crown is closed, the veils begin as light"""
    c=((10.5,14.5,4.5),(-.8,26.2,-17.5),50);g=G.umbrella(T,(0,24,-17),20.,beats=[],lit=[(200.,p,W_.RGB[W_.COLOURS[p%7]],.8,True) for p in range(16)],light=[260.6],bright=.9,eye=c[0]);return G.into(dict(cam=c,focus=20.,K=4.,expo=6.6,amp=.0012,**field(40,((-40,40),(8,40),(-60,20)),12,T,.12,near=[(-5.,15.,-15.,.8)])),g)
