> `painter.patch` is already in the shared painter (`nightshow/engine`). It stays here only as a record; do not apply it again.

# The whale, close up, and her calf

The same whale as in the film: glass, night sky in her skin, a harp for a mouth. Now she holds when her eye fills the picture. The calf is an animal of its own, not a small copy.

**First put the painter in** (once; it adds one new function and changes nothing that was there, seven seconds of the finished film came out the same dot for dot):

```
cd nightshow/engine && patch -p1 < ../../models/whale/painter.patch && sh build.sh
```

Without the patch every call still works and draws the old whale.

## Use

```python
import sys; sys.path.insert(0,'models/whale')
from model import whale,calf,pair,runoff,wet_since
whales=[whale(T,WAY,d,scale,stroke,amp=.9,roll=4,glow=1.2,lit=1.2)]          # the arguments of kit.whale: put it in the old one's place
whales=pair(T,WAY,d,scale,stroke,glow=1.2,lit=1.2)                           # [mother, calf], the calf close under her flipper
her=lambda t,**k:whale(t,WAY,d(t),scale,stroke(t),amp=1.,**k)                # the leap, wet: she must be a function of time
q=dict(whales=[her(T,wet=wet_since(T,t0),wet_run=T-t0)],parts=runoff(T,her,start=t0-1))   # t0: the second she comes up
```

`WAY`, `d`, `scale`, `stroke` and every setting of `levi.swim` work as before. New ones:

| | |
|---|---|
| `fine` | 0 far away, 1 the film, 2 when her head or more fills the picture |
| `eye` | 0 shut … 1 open. By itself: heavy lids and a slow blink about every 7 s |
| `look` | (forward, up) in radians. By itself: slowly from one thing to the next |
| `wet`, `wet_run` | how wet the skin is, 0…1, and for how many seconds the water has run |
| `stars`, `eye_light` | how many stars, how much the amber of the eye glows. 1 is normal |
| `pair`: `small out up back quick calf_` | size of the calf (.46), where it swims (metres / scale; where it is now they never touch, about a metre stays free), how much quicker its tail beats, settings for the calf alone |
| `runoff`: `much dry r start` | how much water, how slowly it dries up, how thick, the first second her way is known |

`w['eyes']` gives both eyes: place, outwards, tailwards, up. Point the camera with it. She mirrors at most 90 lanterns, so for a picture of the eye keep fewer than that and hang one 2 to 3 m from it.

`python3 sculpt.py` makes the sculpture again (24.6 million triangles, under a minute) and bakes it into `whale.npz`; `python3 look.py` draws the pictures; `python3 look.py measure` measures the motion.

## What it costs

1080p, on a shared machine with four processors. Film size: 0.84 s a picture, the old whale 0.62. Head fills the picture (`fine=2`): 2.7 s, old 1.5. Nearer than that: 5.3 s, old 2.2. The first picture takes 2 s more, the water .1 s. Triangles: 741,004 in the film, 2,675,375 close up, calf 684,018 and 2,517,802.

## Motion

Largest step of any corner in 1/30 s: mother 28 cm (the tips of a tail on an animal 40 m long), calf 19 cm. From one step to the next it changes by at most 2 cm. In the leap 160 cm, the same as the old whale: that is the speed of the film's way.

## Weak spots

- Nearer than about 2 m the finest stars near the folds of the eye stretch into short dashes.
- The threads of water are straight between two drops: right from ten metres, a little angular from two.
- The barnacles are few and plain; do not fill the picture with one.
- There is no tongue and no throat behind the harp, only dark.
- The calf's harp keeps the mother's number of strings, so they stand closer together.
- `start=` matters: before the first point of her way the old spline runs wild, and there is no water without it.
