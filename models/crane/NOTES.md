> `painter.patch` is already in the shared painter (`nightshow/engine`). It stays here only as a record; do not apply it again. The second round needed no change to the painter.

# The crane

One red-crowned crane for shots where she fills the picture. Everything is arithmetic: `sculpt.py` lays about 7,700 small feathers like roof tiles on her body, neck and head (32 million triangles, six seconds), and bakes them into `crane.npz` (1.3 MB). `bird.py` hangs 68 flight feathers on real wing bones, each a sheet of its own on a quill of its own. `model.py` moves her.

## Put her into a moment

```python
import sys; sys.path.insert(0,'models/crane')
from model import crane, rings, ripples, drops, sharp, wet

b = crane(T, ((0,-5,1.5,-9),(1.4,-1,1.,-6),(2.7,3,1.3,-3)), 'fly', rate=1.5)      # rows: second, x, y, z
return dict(cam=cam, bodies=b, focus=sharp(b,cam), afterU=wet(b), ...)          # wet: only when her feet are in the water
```

Give her the camera, `crane(..., cam=cam)`: far away her legs then stay one calm line and the lantern's glint in her eye stays visible. `wet(b)` sets the toes into the water (dark line, small ring).

`crane(T, way, act, phase=None, size=1., detail=0, ends=0., cam=None, ...)` gives a list of bodies.

| act | way | also |
|---|---|---|
| `fly`, `glide` | rows (t,x,y,z) or a function of T | `rate` beats a second (1.5), `glide` 0..1 or a function of T, `amp`, `k` (another number, another bird) |
| `walk` | points (x,z) | `on=(…)` a foot comes down at each of these seconds, right foot first (`first=1`: left). Slow seconds make her walk, quick ones run, uneven ones are welcome. `ready`, `close`: when she sets off and closes her feet |
| `takeoff` | (x,z,yaw) where she stands | `t0` = first step. She runs 2.05 s and 5.4 m, then `air` rows say where she goes |
| `land` | (x,z,yaw) first touch | `t0` = the touch. She comes from 3.5 m up in 2.3 s, runs out 0.7 m, folds her wings by +2 s. `air` = rows before |
| `journey` | none | `start`, `t_off`, `air`, `t_down`, `end`: both of them in one go |
| `wade` | points (x,z) | `t0`, `speed` .34 m/s, `stride` 2.05 s |
| `stand` | (x,z,yaw) | `one=(from,to)` on one leg, `one=True` always; `look` 0..1 how much she looks round |
| `dance` | (x,z,yaw) middle of the two | `who` 0 or 1, `t0`, `bar` 2 s: bow (bar 1), call to the sky (bar 2), leap (lands exactly on bar 3), turn about each other (bars 3 and 4), again from the other side |

**On the drums.** Give the seconds and she keeps them:

```python
crane(T, ((-1.2,-.86),(.15,-.75)), 'walk',    on=(8.15,9.15,10.15,10.84), cam=cam)                       # four slow steps
crane(T, (0,0,0),       'takeoff', on=(62.52,62.85,63.15,63.66,63.84), off=64.16, air=rows, cam=cam)     # runs, then her toes leave the water at 64.16
crane(T, (1.9,-6,0),    'land',    on=(112.17,112.5,112.8), cam=cam)                                     # first touch, then two more steps
crane(T, (0,-2.4,0),    'dance',   who=0, bow=132.19, leap=136.17, cam=cam)                              # bow deepest, leap lands
```

The same words go into `rings(act=…, way=…, on=…)`, so rings and drops fall on the same seconds. Read off the finished mesh, feet come down within 0.02 s of the second asked for, and the toes leave the water 0.04 to 0.06 s after `off`. At running speed a foot can stay down only about 0.14 s, so if `off` is more than 0.27 s after the last step she puts in one light step of her own, 0.17 s before `off` (in the example at 63.99); after a landing she adds steps until she has come to rest. Keep two steps at least 0.15 s apart.

- **Yaw** is the truck's: 0 looks along x, pi/2 towards the viewer. Her feet stand still on the water; nothing slides.
- **phase**: one full turn (6.283) is one wing beat; 0 = wings highest, strongest push at 1.38. To put the push on a drum: `phase=1.38+6.283*rate*(T-drum)`.
- **detail**: 0 close (751,000 triangles), 1 up to about 350 dots (153,000), 2 up to about 120 dots (60,000).
- **ends**: 0 as in nature (white fingers, black inner wing), 1 = the finger tips are black as well.
- `key bl amb glow fade ss mirror` go straight to the painter. `ss=3` for the face.

**Water.** `L=rings(way,'land',t0=…)` gives (second, x, z, how hard) for every footfall. `ripples(L)` is the poke for a square of moving water, `drops(T,L)` rows for `parts`.

**Any pose at all.** `model.REST` lists every joint; change what you like and give it to `model.body_of(pose)`.

## Look and measure

`python3 look.py side front ...` draws the pictures (`SIZE=960x540` small), `python3 look.py measure` says how far she moves between two pictures, `cost film` how long she takes.

## The small change to the painter

`painter.patch` (one line in `paint.ispc`): a body's `e` may be negative; then only (1+e) of the light from behind comes through there. So a lantern behind the wing shows darker bands where feathers lie over each other. Without it she works too, the wing only glows more evenly. Bodies that do not use it stay the same, dot for dot.

## Weak spots

- The painter throws no shadows: the wing does not darken the body, and a lantern right behind the body still tints its edge.
- In a real crane every small feather moves by itself; here the ones on neck and belly are relief and bend with the skin. From closer than half a metre you see it.
- The painter blurs a body as one piece. Use `sharp`, or her face and her tail can never be sharp and soft at once.
- In the run, a picture or two in every wing beat shows the wing exactly edge-on from the side: the finger feathers then look like loose white threads (62.95 and 63.42 in `running`). A camera a little higher or in front avoids it.
- Seen from the front, the edge of the folded shoulder is still a little frayed.
- Wings fold in about a second. Between a quarter and half open some feathers pass through each other; do not hold a close-up there.
- Do not cut into the run of `takeoff` with the camera nearer than 2 m: her feet move at 10 m a second, for a moment 13.
