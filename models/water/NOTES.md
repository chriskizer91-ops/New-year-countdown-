> `painter.patch` is already in the shared painter (`nightshow/engine`). It stays here only as a record; do not apply it again.

# Water close up

Real shapes of clear water, drawn by arithmetic. Every drop is a lens: the night stands upside down inside it.
Needs the painter with `painter.patch` in it: `cd nightshow/engine && patch -p1 < ../../models/water/painter.patch`, then `NIGHTSHOW_BUILD=... sh build.sh`. Old moments stay the same dot for dot (8 seconds of the film compared, difference 0).

```python
from model import *                                    # 0.6 s
W=Pool(-.6,-.8,1.2)                                    # a square of near water: corner x, z, side in metres.  make it once, not in every picture
q=W.at(T,drop_impact(T,3.,0,0,slow=.17),step(T,2.,.2,.1),contacts=[meniscus(boot)])
return dict(cam=..., focus=distance, K=4, **q)         # bodies of your own: q['bodies']+=[boot]
```

| Call | What it does |
|---|---|
| `Pool(x0,z0,size,n=1024,fn=2048,depth=.02,...)` | near water over sculpted salt. `depth` .02 the film's water, .0055 salt that is drying (ridges stand out, wet glints). `clear` (r0) .30 shows the salt, .45 is nearer to the film's mirror. `breath` 0 still, .022 calm, .06 lively. `net` .85 sharpness of the net of light, `caus` its strength. `salt`, `light` brightness. `crystals`, `big` their number and size |
| `W.at(T,*things,contacts=,wake=)` | gives G, patch, near, r0, floor, amp, famb, bodies, beads, parts. `wake=` takes a kit.Water, so the truck's waves run through the pool |
| `drop_impact(T,t0,x,z,size=.014,slow=1,seed=3)` | hollow, crown, jet, last drop, rings. Real seconds for 14 mm: crown tallest .12, jet from .17, last drop loose .33, over at .6. `slow=.17` stretches that to 3.5 s. Another `seed`, another crown |
| `step(T,t0,x,z,size=.09,strong=1)` | rings and a few drops from a foot (size: half its length) |
| `meniscus(body)` or `meniscus((x,z,yaw,width,length))` | the water climbs at boots or wheels, with a contact shade. One call for each leg |
| `hanging(T,at,box,n,least,most,hero=)` | drops in the air, trembling. `hero` rows x y z radius |
| `lenses(kit.spray(...),eye)` | gives (beads, parts): spray that looks big enough becomes true drops |

Settings that look best: camera 10 to 40 cm over the water, `K` 3 to 5, `focus` on the drop, one small lantern (size .26) one metre behind it, others far.
Extra moment keys of the painter: `pop` (glints in drops, 1.6), `gather` (bright rim, .35), `envat` (from where the drops see the night), `envstar`.

`python3 look.py pictures` draws the set, `strip` the motion, `largest` measures it. `sculpt.py` counts triangles. Nothing baked lies here: water is sculpted new for every picture. `boots.py` are stand-ins.

Cost in 1080p, on a busy machine: near water 1 s, with drops 1 s, with boots 1.5 s, the truck shot 1 to 3 s, jet 2.5 s, crown 4.5 to 7 s more per picture.

## Weak spots

- The net of light falls from straight above, not from each lantern. The splash throws no shadow.
- All drops of a picture see the night from one common point; something very close to a drop stands a little wrong in it. Flying spray does not show in them.
- Where the square ends, the old water begins; from high up the end of a salt ridge shows. Make the square larger than the shot.
- Threads under .8 mm tear from one picture to the next. At real speed the crown is over in 10 pictures: use `slow`.
- Drops of 2 to 3 cm radius are larger than real ones.
- Very small steep rings can look dotted; `n=1536` helps.
- Tested in stills only; look for shimmer in the salt before a long slow move.
