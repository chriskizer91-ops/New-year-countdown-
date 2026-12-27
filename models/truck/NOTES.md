> `painter.patch` is already in the shared painter (`nightshow/engine`). It stays here only as a record; do not apply it again.

# The truck

The crawler out of *Hollow Creek* (Christopher's own game), sculpted again for the night on the mirror: doors that open, a lit cabin with quilted seats, a dash that glows, rain on the lacquer, mud low down, tyres two centimetres deep in the water.

## Put it in a moment

It needs one new part in the painter. Once, in the repository's folder:

    patch -p1 < models/truck/painter.patch && sh nightshow/engine/build.sh

(or keep a patched copy of the engine elsewhere and set `NIGHTSHOW_ENGINE`). The patch adds one file (`rig.inc`), one block at the end of `paint.ispc`, one line at the end of `comp.cpp` and six short lines in `stage2.py`; if another model's patch went in first and the ends no longer match, put the same blocks at the end by hand. Films that do not use it stay the same dot for dot (checked on seconds 13, 18, 28 and 38 of `looks.py`). Without the patch `model.py` quietly gives the old light truck.

    import sys; sys.path.insert(0,'models/truck'); from model import *
    truck=tr(road,yaw,T,spin=x/.47,lamps=1.,beam=.075, cabin=.4,wet=1.)                          # driving: the kit's own `tr`, and more
    truck=parked((0,-2),0.,T,lamps=.35, cabin=1.,doors=(0,ease(T,3.,1.5),0,0,0))                  # standing; a door opens from second 3 to 4.5

| setting | what it does |
|---|---|
| `doors` | front left, front right, rear left, rear right, tailgate. 0 shut … 1 open (62, 62, 65, 65, 86 degrees). Always through `ease(T,start,seconds)`; 1.5 s is a good door |
| `cabin` | the light inside, 0…1. It falls through the glass and out of open doors on the water; `spill` (6) says how strongly |
| `wet` | 0 dry … 1 straight out of the spray: drops, runs, dark wet rubber |
| `mud` | (how much, how high in metres), (.75, .95) |
| `load` | (cases, rolled blankets, orange boards) on the roof; 0 takes one down |
| `deep` | how far the tyres stand in the water, .02 |
| `detail` | `'auto'`: the light version when the truck is shorter than about 270 dots in the picture, else the full one. `'full'`, `'light'` force it. In one shot that crosses the border, force one |
| `lamps brake steer pitch roll heave beam lampsU` | as before |

## Places for people

Metres in the truck's own space: x forward, y up from the water, z to its right (so -z is the driver's side). `world(truck,(x,y,z))` gives the place in the world, `heading(truck,h)` the yaw for somebody who looks h degrees to the left of where the truck looks, `key=warm(truck,place)` the cabin's light on them.

| `STAND` (feet) | x | z | looks |
|---|---|---|---|
| front_left, front_right | .10 | -1.38, 1.38 | away from the truck |
| rear_left, rear_right | -.92 | -1.42, 1.42 | away from the truck |
| tailgate | -3.05 | 0 | backwards |

They stand in the opening, inside the swing of the open door: the tip of a front door comes to (.37, 1.78), of a rear door to (-.58, 1.72), the raised tailgate covers x down to -3.04 at 2.1 high.

| `ROOF` (seat on the rack's rail) | x | y | z | looks |
|---|---|---|---|---|
| two on each side | -.55, -1.12 | 2.225 | ±.68 | outward, legs over the edge |
| one at the back | -2.06 | 2.215 | 0 | backwards |

The rail is a tube 3 cm thick; the floor of the rack is at y 2.13, the roof at 2.00. Take the load off first: `load=(1,0,0)` keeps only the cases, (0,0,0) for somebody at the back.

| `SIT` (the cushion under them) | x | y | z |
|---|---|---|---|
| driver, front | -.28 | 1.19 | ∓.38 |
| bench_left, bench_middle, bench_right | -1.03 | 1.16 | -.45, 0, .45 |
| sill_left, sill_right (open tailgate, looking back, feet on the bumper at y .86) | -2.27 | 1.07 | ∓.30 |

The driver's eyes are at (-.37, 1.78, -.38), the steering wheel's middle at (.28, 1.24, -.38). A foot on the running board: y .66, z ±.98, x -.5 to .6.

## What is in the folder

`sculpt.py` makes everything: `cut` takes the truck out of the game's kit (`kit.js`, needs node and the Hollow-Creek- folder beside this one), cuts the doors loose and gives them thickness, frames, seals, hinges and inner faces; `bake` reckons the light (`bake.cpp`, Embree; about 20 minutes); `pack` makes it small (`simp.mjs`, meshoptimizer). What it needs is named at its top. `truck.npz` is the result, `model.py` opens it, `look.py` draws the pictures (`still front …`, `motion`, `time`).

Fine sculpture 1,590,000 (more than 3 million after the light has cut it finer) triangles; drawn: full 533,000, light 194,000. Drawing time in 1080p: 0.85 s more a picture at its size in the film (the old truck, measured the same way, about 2.4 s), 1.5 s when it fills the picture, 3.3 s for a wheel from two metres, 4.9 s from the driver's seat, 0.2 s when it is far away.

## Weak spots

- The black parts (bumpers, arches, headlamp frame) are black plastic at night: without a lantern within three metres they are nearly a silhouette. Hang one there.
- Drops stand still. In a shot of several seconds close up on the paint one would miss them running.
- Mud is drawn, not modelled: from closer than a metre it is flat.
- The mirrors show the sky, not the truck or people. The water shows everything.
- The cabin's light does not know people: they get it through `warm(...)`, but throw no shadow on the water.
- The windows are fixed panes; seat belts, wipers and the little lantern under the mirror do not swing.
- The tyres' blocks are plain blocks: from two metres one sees it.
- Opening a door through somebody who stands in its way is not prevented: let the door arrive first.
