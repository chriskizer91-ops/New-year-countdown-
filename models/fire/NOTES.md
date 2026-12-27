# Fire

Nothing here is sculpted or baked: it is counted fresh for every picture, so there is no `sculpt.py` and no npz. `model.py` is the fire, `cues.py` a whole programme for midnight on the song's drums, `look.py` draws the pictures.

Every star is thrown into real air (brake grows with speed squared, gravity, wind, and the speed the shell still had) and sheds hundreds of sparks that stop, hang, cool from white-hot over gold to ember red, sink, and go out on the water.

## Use

```python
sys.path.insert(0,'models/fire');import model as fire,cues
LIST=[(t,kind,(x,y,z),size,colours)]           # t the second it BURSTS, place in metres (camera looks to -z), size its radius in metres, colours a tuple of names or None
q=fire.into(q,T,LIST)                          # last thing you do to a moment: adds sparks, light, smoke, the camera's eye.  bodies and lanterns that are in q as A/U are lit by it
q=fire.into(q,r,cues.MIDNIGHT,haze=.8*ss(0,3,r))    # r = seconds after midnight = T-143.95
lc=np.array(fire.key(q['lights'],(-8.5,0,-23))[3:])*.3     # the fire on the family, for people(); all six numbers for body(key=)
```

In `film/count.py` this takes the place of `CD.fires` and `CD.puffs` (give back no rows there, or the old fire burns too). For the family close to the water give the act's `water` the function `fire.ripples(LIST)`: then each ember that lands also moves the water.

`into(gain, near, lights, expo, haze)`: gain how bright the sparks are; near how strongly the smoke glows; lights how strongly water, lanterns and people are lit; expo=False leaves the camera's eye alone; haze 0..1 mist low over the water. `show(T,LIST)` gives the plain rows.

## Kinds

| Kind | What it does | Good size |
|---|---|---|
| willow | golden hair, burns 5.5 s, hangs, droops, touches the water after about 4 s | 90-110 |
| crown | brocade crown, 320 threads, silver tips, 4 s | 70-95 |
| glitter | dark sparks, each flares once by itself. `('silver',)` | 75-90 |
| palm | 15 thick fronds | 70-95 |
| peony | points without tails, two colours: burns the first, turns to the second | 55-85 |
| chrys | coloured heads that draw gold or silver lines | 70 |
| ring, saturn | two rings in one another; a planet with its ring | 65 |
| crackle | a gold flower, every star ends in a tiny soft crack | 70 |
| strobe | tiny silver points that blink, each for itself: only far away (z -420 or more) | 80-150 |
| comet | climbs and dies there on the second t. size = how thick (.3 to 3) | .5 |
| rain | golden curtain. place = middle of its upper edge, size = half its width, 7 s | 150 |
| embers | round the family: place = middle on the water, size = half the width, 9 s | 9-17 |

A minus behind the kind (`'crown-'`) means no comet climbs before it: used at the stroke of midnight. A sixth entry is a seed. Every number of a shell stands in its own function in `model.py`. Colours: gold lemon amber red orange green aqua blue violet rose white silver, or three numbers.

## Measured

Extra time in 1080p, one worker: one shell .35-.4 s, family at the water .4 s, busiest second of the finale (732,000 sparks) 1.1 s: 2.7 s for the whole picture, 6.6 s in 4K. The first picture of a run takes 3 s more while its shells are thrown; after that each shell is kept.
Flashes at the busiest five seconds (11 to 16 after midnight): 2 in a second at most (3 are allowed). `python3 look.py clip` makes that test again, `python3 look.py motion` measures every movement.
Between two pictures 1/30 s apart: stars in the first instant of a burst up to 9.5 m (25 of 1920 points at the film's camera), sparks 5 m, smoke 1.5 m, embers near the family .11 m. Everything is slower after half a second.

## Weak spots

- Gold sparks in front of the gold 2027 eat a little of the numbers; keep crowns above y 180 and out at x 170 or more, as in `cues.py`.
- Smoke is soft light in billows, not a volume: sparks are never behind it. Do not fly through it.
- In 1080p the far water shows a fine weave under very bright bursts. It comes from the painter's water and is nearly gone in 4K.
- Smoke is drawn in a small picture (960 wide) and made large: right for the sky, too soft close to the camera.
- Not tried: more shells at once than in `cues.py`. By my estimate a dozen large ones together mean a million sparks and about three seconds a picture.
- Far sparks that fall in the water show a short glint, rings only within 70 m.
