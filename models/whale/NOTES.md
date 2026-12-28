# The whale, close up, and her calf

*`painter2.patch` is joined into `nightshow/engine` since 28 December: do not apply it again, the file is only a record.*

The same whale as in the film: glass, night sky in her skin, a harp for a mouth. She holds when her eye fills the picture. The calf is an animal of its own: round head, one large dark eye, a small smile, rosy cheeks.

**First put the painter in** (once):

```
cd nightshow/engine && patch -p1 < ../../models/whale/painter2.patch && sh build.sh
```

It changes `paint.ispc` (only her skin, `leviskin`), `leviathan.inc` and one line of `stage2.py`. The finished film does not use any of it: eight stills came out the same dot for dot. Until the patch is in, everything still works, but she wears her old turquoise skin, and says so when she is loaded.
`painter.patch` is the first round. It is already in the shared painter and stays here only as a record: do not apply it again.

## Use

```python
import sys; sys.path.insert(0,'models/whale')
from model import whale,calf,pair,runoff,wet_since,singing,rolling
whales=[whale(T,WAY,d,scale,stroke,amp=.9,roll=4,glow=1.2,lit=1.2)]          # the arguments of kit.whale: put it in the old one's place
whales=pair(T,WAY,d,scale,stroke,glow=1.2,lit=1.2)                           # [mother, calf], the calf close under her flipper
whale(...,sing=singing(T,notes),wave=rolling(T,notes))                       # she sings: notes = the seconds of the tune
whale(...,blaze=1)                                                           # she stands in front of bright fire
her=lambda t,**k:whale(t,WAY,d(t),scale,stroke(t),amp=1.,**k)                # the leap, wet: she must be a function of time
q=dict(whales=[her(T,wet=wet_since(T,t0),wet_run=T-t0)],parts=runoff(T,her,start=t0-1))   # t0: the second she comes up
```

`WAY`, `d`, `scale`, `stroke` and every setting of `levi.swim` work as before. New ones:

| | |
|---|---|
| `fine` | 0 far away, 1 the film, 2 when her head or more fills the picture |
| `sing` | 0 her mouth is calm, one soft line that goes up at its end (this is the default) … 1 open, the harp glows. `singing(T,notes)` opens it before the note, holds it, closes it slowly, and never jumps, also when notes follow each other quickly |
| `blaze` | 0 … 1. In front of fireworks: a pale edge all round, mist and stars shining from inside, the fire comes a little through her. **The finale needs it:** in `film/new4.py`, function `leap`, add `blaze=1` to the call. Without it she is darker and flatter there |
| `eye` | 0 shut … 1 open. By itself: soft lids and a slow blink about every 7 s |
| `look` | (forward, up) in radians. By itself: slowly from one thing to the next |
| `wet`, `wet_run` | how wet the skin is, 0…1, and for how many seconds the water has run |
| `stars`, `eye_light`, `spark` | how many stars, how much the amber glows, how strong the kind light in the eye is. 1 is normal |
| `rim` | how wide her bright edge is, in metres (.026) |
| `pair`: `small out up back quick calf_` | size of the calf (.46), where it swims (metres / scale; where it is now they never touch, a metre and a half stays free), how much quicker its tail beats, settings for the calf alone |
| `runoff`: `much dry r start` | how much water, how slowly it dries up, how thick, the first second her way is known |

`w['eyes']` gives both eyes: place, outwards, tailwards, up. Point the camera with it. She mirrors at most 90 lanterns, so for a picture of the eye keep fewer than that and hang one 2 to 3 m from it.

`python3 sculpt.py` makes the sculpture again (32.0 million triangles, about a minute) and bakes it into `whale.npz`; `python3 look.py` draws the pictures; `python3 look.py measure flicker` measures how she moves and how quietly her stars stand.

## What changed in the second round

- **Calf:** round short head, large dark warm eye, a smile line, 9 thin strings, almost no folds.
- **Mother:** round eye, the lid lifted at its outer end, mouth calm unless she sings.
- **Singing mouth:** a long leaf that closes round at the front; rounded gums; a dark throat with a little warmth and a few stars far inside; 23 thin strings on each side, no two alike, a wall right behind them, so no string hangs in front of open sky.
- **Shoulders:** near the root both skins lie on one common surface. No edge, no plug.
- **Skin:** night blue everywhere. The bright colour is only a thin line on her outline, measured on the picture itself. No turquoise milk, no brown patches.
- **Stars:** round from every side, never smaller than the dots of the picture need them.
- **Water:** threads bend with her movement, tear and end as drops.

## What it costs

1080p, on a shared machine with four processors. Film size: 1.2 s a picture (before .84; the common shoulders and the mouth cost it). Whole whale at `fine=2`: 3.2 s. Head fills the picture: 4.1 s. The eye: 5.4 s. Mother and calf, both `fine=2`: 7.2 s. Triangles: 747,984 in the film, 2,701,886 close up; calf 690,002 and 2,553,509.

## Motion and flicker

Largest step of any corner in 1/30 s: mother 28 cm (the tips of a tail on an animal 40 m long), calf 17 cm. From one step to the next it changes by at most 8 cm, calf 10 cm: single corners in the fold behind the flipper (looked at corner by corner over two stretches of .6 s: at most 31 of 130,000 change by more than 3 cm, all of them there). In the leap 160 cm, the speed of the film's way. Singing adds nothing.

Stars over one second, 30 pictures of 960x540, about 62,000 dots on her skin: a dot differs from the middle of its neighbours in time by 3.2 of 255 (before 6.9); dots that jump by more than a tenth: 1.8 % (before 7.4 %).

## Weak spots

- Nearer than about 2 m the finest stars in the folds of the eye stretch into short dashes. A few dashes are also left at the root of the flipper.
- Behind the shoulder a small fold catches the light when the flipper lies far back. Seen only when the shoulder fills the picture.
- The skin of the shoulder itself has no stars: a quiet place about a metre wide.
- Seen exactly from the front, the singing mouth is a harp on each side with a narrow nose between: strange and beautiful, not cute. From the side or from three quarters it is best.
- The calf's tail seen exactly from its edge looks like a needle. Choose the moment (T=2.75 in `look.py`).
- The barnacles are few and plain; do not fill the picture with one.
- `start=` matters: before the first point of her way the old spline runs wild, and there is no water without it.
