# Octave and Ringlet: unchanged guests, kept so that they can still be looked at
@act(300,310)
def octave(T):
    t=T-300;g=G.octave(t);F=field(100,((-40,40),(4,26),(-80,-24)),8,t,.12);L_=np.array(g['lamps']);F=more(F,L_[:,:3],L_[:,3],t,L_[:,4]);return G.into(dict(cam=((0,1.7,12.5),(-.2,4.4,-10),58),focus=20.,K=5.,expo=6.6,amp=.0011,**F),g)
@act(310,320)
def ringlet(T):
    t=T-310+4;g=G.ringlet(t,ticks=[.2+.5*i for i in range(20)],look=(4,1.2,-9));return G.into(dict(cam=((0,1.7,12),(3.,6.5,-22),62),focus=24.,K=5.,expo=6.6,amp=.0011,**field(120,((-60,50),(4,34),(-90,-20)),9,t,.12)),g)
