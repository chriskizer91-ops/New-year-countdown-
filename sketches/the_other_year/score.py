"""the clock of the sketch.  everything the pictures do hangs on these lists: swap them for the notes, beats and drop of a real song and the film follows it"""
import numpy as np,json,os
from where import BUILD as H;D=json.load(open(H+'days.json'));ILL=np.array(D['ill']);DAY=D['day'];FPS=30
BPM=72.;BEAT=60/BPM;BAR=4*BEAT;at=lambda b,q=0.:b*BAR+q*BEAT
# notes: (time, how many lanterns it lights)
HITS=[(at(0,2),1)]+[(at(1,2+x*.5),1) for x in range(4)]+[(at(2,x*.25),1 if x%4 else 2) for x in range(16)]+[(at(3,x*.25),2) for x in range(16)]
left=365-sum(c for _,c in HITS);q=np.diff(np.round(np.linspace(0,left,33)**1.)).astype(int);HITS+=[(at(4,x*.25),int(q[x])) for x in range(32)]
NOTE=np.concatenate([np.full(c,t) for t,c in HITS]);assert len(NOTE)==365
MONTH=np.array([int(d[5:7])-1 for d in DAY[:365]]);OUT=np.array([at(6,m) for m in range(12)])+0.;MID=at(10)
RH=[at(11,2+x*.25) for x in range(18)];q=np.diff(np.round(np.linspace(0,1,19)**1.35*364)).astype(int);RISE=np.concatenate([[MID]]+[np.full(c,t) for t,c in zip(RH,q)]);near=[1,2,28,29,30,31,58];RISE[near]=MID+np.array([1.,3.,2.,1.5,2.5,3.5,4.])*BEAT*.75
SCENE=[('first',0,1.5),('drive',1.5,4),('year',4,6),('dark',6,10),('break',10,11.5),('rise',11.5,14.6)];END=at(14.6);N=int(round(END*FPS));CUT=[int(round(at(a)*FPS)) for _,a,_ in SCENE]+[N]
BEATS=np.arange(0,int(END/BEAT)+1)*BEAT
