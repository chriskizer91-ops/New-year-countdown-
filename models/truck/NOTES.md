> `painter.patch` is already in the shared painter (`nightshow/engine`). It stays here only as a record; do not apply it again.

*`painter2.patch` is joined into `nightshow/engine` since 28 December: do not apply it again, the file is only a record.*
>
> **`painter2.patch` is new and not joined yet.** Once, in the repository's folder: `patch -p1 < models/truck/painter2.patch && sh nightshow/engine/build.sh`. It changes `paint.ispc`, `rig.inc` and one line of `stage2.py`, made against the engine of 27 December, 23:34. The finished film stays the same: 14 full-size stills between second 8 and 157, byte for byte equal with and without it. Without the patch the truck still draws, but with the old drops, blank mirrors, no reflection in the windscreen and a darker body.

# The truck

The crawler out of *Hollow Creek* (Christopher's own game), sculpted again for the night on the mirror: doors that open, a lit cabin with quilted seats, a dash that glows, rain on the lacquer, mud low down, tyres two centimetres deep in the water.

## Put it in a moment

    import sys; sys.path.insert(0,'models/truck'); from model import *
    truck=tr(road,yaw,T,spin=x/.47,lamps=1.,beam=.075, cabin=.4,wet=1.)                          # driving: the kit's own `tr`, and more
    truck=parked((0,-2),0.,T,lamps=.35, cabin=1.,doors=(0,ease(T,3.,1.5),0,0,0))                  # standing; a door opens from second 3 to 4.5

| setting | what it does |
|---|---|
| `doors` | front left, front right, rear left, rear right, tailgate. 0 shut … 1 open (62, 62, 65, 65, 86 degrees). Always through `ease(T,start,seconds)`; 1.5 s is a good door |
| `cabin` | the light inside, 0…1. It falls through the glass and out of open doors on the water; `spill` (6) says how strongly |
| `wet` | 0 dry … 1 straight out of the spray: few round drops with a small night in them, a few slow runs, dark wet rubber |
| `mud` | (how much, how high in metres), (.75, .95) |
| `load` | (cases, rolled blankets, orange boards) on the roof; 0 takes one down |
| `deep` | how far the tyres stand in the water, .024 |
| `contact` | dark line and small ring where the tyres meet the water, 0…1 (1) |
| `white` | how white the paint is at night (.32); `skylight` (1) the soft violet light from the sky on everything, `edge` (1) the thin warm edge |
| `light` | how strongly lanterns light the truck (2.3) |
| `drops` | 0 takes the drops off a wet truck (1) |
| `panes`, `mirrors` | how strongly the windows reflect (2.4); mirrors 1 with a picture, 0 blank |
| `charm` | the fire of the paper lantern under the mirror; left out, it follows the cabin's light, 0 takes the lantern away. `charm_size` (.074), `charm_moon` (213, which moon). It sways a little by itself; `swing=(a,b)` in radians takes over, for a truck that shakes |
| `detail` | `'auto'`: the light version when the truck is shorter than about 270 dots in the picture, else the full one. `'full'`, `'light'` force it. In one shot that crosses the border, force one |
| `lamps brake steer pitch roll heave beam lampsU` | as before |

All of these go into `tr(...)` or `parked(...)`. **Changing them afterwards in the finished truck does nothing**: the painter reads them when the truck is made.

The mirrors and the windscreen are small pictures of their own: a second eye behind the glass sees sky, water and lanterns, and in the mirrors the truck itself. A lantern shows in the windscreen only if it hangs where the glass can see it: in front of the truck, high, a little to the side. `look.py front` has three such lanterns.

`contact.py` is the shared way of setting something into the water: `contact(X,D,c,groups,...)`, or `hook(groups)` as `afterU` of a moment. A group is ([(x,z,yaw,half length,half width,roundness),...], strength). The crane uses the same file.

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

Fine sculpture 1,590,000 (more than 3 million after the light has cut it finer) triangles; drawn: full 533,000, light 194,000. Drawing time in 1080p, measured in one go on a busy machine, new truck (old truck): 1.24 s more a picture at its size in the film (0.80), 1.6 s when it fills the picture (1.6), 3.1 s from two metres (3.1), 3.9 s for the drops from one metre (3.9), 3.4 s from the driver's seat.

## Weak spots

- Tyres and wheels are still the darkest part. They have a ring and an edge now, but the rims are hard to read without a lantern low beside them.
- Most drops stand still, only the few runs move. Drops do not fall off and do not grow.
- Mud is drawn, not modelled: from closer than a metre it is flat.
- The mirrors show sky, water, lanterns and the truck, but no people, birds or whale. The outside mirrors are a little too clean for glass that has been through spray.
- In the side windows and the rear window a near lantern reflects as a soft round glow, not as a lantern.
- At film size it takes about half as long again as the old one (see above). Switching off `mirrors`, `panes` or `contact` saves nothing you could measure.
- The cabin's light does not know people: they get it through `warm(...)`, but throw no shadow on the water.
- The windows are fixed panes; seat belts and wipers do not move. The lantern under the mirror sways gently but does not know when the truck brakes: give it `swing`.
- The tyres' blocks are plain blocks: from two metres one sees it.
- Opening a door through somebody who stands in its way is not prevented: let the door arrive first.
