> `painter.patch` is already in the shared painter (`nightshow/engine`). It stays here only as a record; do not apply it again. Round two needs no change in the painter.

# Water close up, and CONTACT for everybody

Real shapes of clear water, drawn by arithmetic. Every drop is a lens: the night stands upside down inside it.
And `contact.py`: whatever touches the lake stands **in** it, near and far. `pictures/contact.jpg`, `pictures/contact_far.jpg`.

## Contact: the last thing before a moment goes to the painter

```python
import sys;sys.path.insert(0,'.../models/water')
from wet import contact,foot,tyre,rim,pushes,boots,cut      # wet.py is contact.py under a name of its own

q=dict(cam=...,bodies=family(...),truck=...,A=...)          # any moment, near or far
q=contact(q,T)                                              # all bodies, the truck's tyres and floating lanterns get their wet edge
```

It cuts the true outline out of every body, lets the water climb 2 to 3 mm round it, lays a thin bright line in the colour of the nearest lanterns and a soft shade, sets bodies down a little into the water and makes their lowest 3 cm wet. The truck of `models/truck` draws the dark and the rings round its tyres by itself; `contact` adds the glint along every block of the tread. Nothing in the painter is changed: not called, not used = the same dot for dot.

**Names.** The truck and the crane each have a `contact.py` of another kind, and Python keeps only one file of a name. So say `from wet import ...`. If the names do meet, ours hands their calls on to their own file. Tested in both orders.
For the crane use either its own hook or this, not both.

| Word | What it does |
|---|---|
| `sink=.013` | how far bodies that stand on the surface are set down, metres. **boots .013, crane .009, frog of size .36 .0035**. One body may carry its own: `body['sink']=.004` |
| `climb=.0026` | how high the water climbs, metres. A body may carry its own: `body['climb']=.0009` for the crane, whose thin toes otherwise get an even gold wire |
| `steps=L` | rings: rows (second, x, z, how hard 0..1.5). The crane's own `rings(way,act)` fit as they are |
| `pushes(f,t0,t1)` | makes such rows out of any `f(T)` that gives feet: who came down, was lifted, slid. Reckon it **once for the whole shot**. For the family: `L=pushes(lambda t:boots(fam,t,where,yaw,acts,only),0,12)` |
| `feet=[...]` | things that are no body: `foot(x,z,yaw,wide,long,'sole'/'ellipse'/'box',deep)`, `tyre(x,z,yaw)`, `rim(x,z,size)`. Also a function of T; then it makes the rings by itself |
| `pool=W` | close shots with true water: the same through `Pool.at`; `things=[drop_impact(..),step(..)]`, `breath`, `wake` go along |
| `line shade rings wet` | how strong each of them is (1). A tyre in the dark likes `line=1.8` |
| `bodies=False`, `truck=False`, `lanterns=False` | leave these out. One body: `body['dry']=True` |

It wraps the moment's `afterU`; an `afterU` of your own goes in **before** contact() is called. Call contact() once, last.

Time at 1920x1080: five people and the truck far away .03 s; tyre and frog .09; crane .06; three people filling the picture .13; wading .14, three people walking with rings .21.

## True water, close

```python
from model import *                                    # 0.6 s
W=Pool(-.6,-.8,1.2)                                    # a square of near water: corner x, z, side in metres.  make it once, not in every picture
q=W.at(T,drop_impact(T,3.,0,0,slow=.17),step(T,2.,.2,.1))
return contact(dict(cam=...,focus=distance,K=4,bodies=[...]),T,pool=W,things=[...])      # with somebody standing in it
```

| Call | What it does |
|---|---|
| `Pool(x0,z0,size,n=1024,fn=2048,depth=.02,...)` | near water over sculpted salt. `depth` .02 the film's water, .0055 salt that is drying. `clear` (r0) .30 shows the salt, .45 is nearer to the film's mirror. `breath` 0 still, .022 calm, .06 lively. **new `pace=.42`**: how fast it breathes; 1 is real and restless. `net` .85 sharpness of the net of light, `caus` its strength. `salt`, `light` brightness. `crystals`, `big` their number and size |
| `W.at(T,*things,contacts=,wake=)` | gives G, patch, near, r0, floor, amp, famb, bodies, beads, parts. `wake=` takes a kit.Water |
| `drop_impact(T,t0,x,z,size=.014,slow=1,seed=3)` | hollow, crown, jet, last drop, rings. Real seconds for 14 mm: crown tallest .08 to .12, jet from .17, its drop loose .30, over at .6. `slow=.17` stretches that to 3.5 s. Another `seed`, another crown |
| `step(T,t0,x,z,size=.09,strong=1)` | rings and a few drops from a foot (size: half its length) |
| `hanging(T,at,box,n,least,most,hero=,round_=1)` | drops in the air, no two alike, up to 15 % out of round. `hero` rows x y z radius: keep them under .013 |
| `lenses(kit.spray(...),eye)` | gives (beads, parts): spray that looks big enough becomes true drops |

Settings that look best: camera 10 to 40 cm over the water, `K` 3 to 5, `focus` on the drop, one small lantern (size .26) one metre behind it, others far.
Extra moment keys of the painter: `pop` (glints in drops, 1.6), `gather` (bright rim, .35), `envat`, `envstar`.

The fall of the crown: from .08 s on the whole edge draws back into the foot, so no piece of wall is left standing.

`python3 look.py pictures` draws the water, `strip` the motion, `largest` measures it. `python3 contact_look.py pictures` draws contact, `time` measures it. `boots.py` (red stand-ins) is no longer used: the family's own boots stand in `boots.jpg`.

## Round two: what changed

- Crown: opens like a flower, edge torn unevenly, 9 to 11 threads instead of 14 to 17, bent outward, each loses its drops at its own time. The foot runs out into the first ripple; its dark ring is gone.
- Jet: one curve from the water to the round end; both dark collars gone.
- Salt: flat plates with clean faces, no upright wall steeper than 68 degrees, so no saw teeth.
- The "thin line at the edge of the patch" was the lake's own salt ridge, exactly where the patch ended (it is there without a patch too). The patch is larger now, the ridge lies whole inside.
- Glints, one real second at 30 pictures a second: the busiest tenth went on and off 4 to 5 times a second, now 3. Spots that jump by more than 60 of 255 in one picture: 3.2 % before, .8 % now (close), .6 % and .1 % (drying).

## Measured

- Walking family and wading crane, 32 pictures: the strongest change from one picture to the next is at most 1.08 (walking) and 1.10 (wading) times its neighbours; without contact 1.08 and 1.06. Nothing pops.
- Crown and jet at `slow=.17`, twelve different drops: at most 11.7 mm between two pictures, and those are free drops falling at 2 m a second. The torn edge of the wall sinks at most 6.9 mm.

## Weak spots

- The glint on a tyre in the dark is thin; what you see there is mostly the truck's own line.
- From more than about 8 metres the wet edge is hardly to be seen. It only takes the floating look away.
- The soles of the family's boots are thick slabs; close up that shows more than the water does.
- The foot of the crown still remembers a glass a little, and one fold of water stays visible at the foot of the jet.
- Contact does not know shadows: a line can catch a lantern that stands behind somebody's leg.
- What moves faster than about 1 m a second needs `Water` of the kit (wakes), not these rings.
- The net of light falls from straight above, not from each lantern. The splash throws no shadow.
- All drops of a picture see the night from one common point. Flying spray does not show in them.
- Make the square larger than the shot, or its end can show from high up.
- At real speed the crown is over in 10 pictures: use `slow`.
- Glints were tested for one second at half size, not in a whole film.
