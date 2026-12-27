# Five new guests for part 3

Christopher picks two or three. Pictures: `pictures/all.jpg` first, then `glimpses.jpg` (how each is seen first, only a little), `close.jpg`, `motion.jpg`.

| | Where, how big | What it does | Arrives on |
|---|---|---|---|
| **1 The Choir** | on the water, 24 to 70 cm | Seven small frogs, each with its own colour, size and note. When one sings, its throat swells into a patterned lamp and lights the others. | plucked notes, balafon or soft pops, one frog a note |
| **2 Octave** | round the family, arms 6 to 14 m long | Eight arms rise for the eight notes of a scale and each holds a lantern. Then a shy head looks over the water with all the lanterns in her eyes. | eight rising notes |
| **3 Ringlet** | over and under the mirror, 130 m long | He is so long that every arch closes into a whole ring with its reflection, and every piece of his back is another woven pattern. At the very end there is a kind face. | ticks, a hand percussion shuffle |
| **4 Umbrella** | in the sky, 58 m wide | A jellyfish like a rose window opens over everybody. Light runs down her threads and makes rings where it touches the water. | a wide held chord, airy flutes |
| **5 Old Salt** | under the mirror, 60 to 90 m | The cracks in the salt light up, and they are the plates of a turtle: the ground was somebody all along. On every note a ring of light walks through her shell. | the lowest bass note |

## Use

```python
import sys; sys.path.insert(0,'models/guests'); import model as G        # t = seconds since the guest's own beginning
g=G.choir(t,(0,0,-.2),sing=[[1.],[1.5],[1.9],[2.6],[.7],[1.25],[2.2]])    # one list of seconds for each frog
g=G.octave(t,up=[1]*8,notes=[[.3+.25*i] for i in range(8)],peek=1.)        # up 0..1 for each arm, peek 0..1 the head.  g['lamps']: x y z size fire
g=G.ringlet(t,ticks=[...],look=(4,1.2,-9))                                 # arrives in the first seconds.  head=metres(t) to drive him yourself
g=G.umbrella(t,(0,27,-46),29.,beats=[...],eye=cam[0])                      # eye is needed: it dims her near wall
g=G.salt(t,(3,-11,-15),-.50,30.,notes=[...],wake=1.)                       # wake 0..1 the light.  parts=('head',) for only the head
moment['bodies']+=g['bodies']                                              # and g['parts'], g['lights']: see guest() in look.py; lamps: more()
```

Everything else (`size`, `bright`, `yaw`) is explained at the top of each function. Moments that work, with camera and light, are in `look.py`: copy from there. Octave and the turtle's head want `deep=(.004,.007,.022,.9)` (murky water), the whole turtle `deep=(.003,.006,.020,.022)` (clear).

`python3 look.py still 1.1 21.2 31 41.3 51` the five · `hand` all pictures · `motion` the strip · `steps` movement · `cost` time · `python3 sculpt.py` sculpts again (some seconds each).

## Measured

| | fine sculpture | baked | drawn | extra seconds a picture, 1080p | largest step in 1/30 s | the same on the screen |
|---|---|---|---|---|---|---|
| Choir | 395,476 | 98,476 | 1.09 M | 3.2 (one frog close 1.5) | 4.2 cm | 31 of 1080 points |
| Octave | 551,566 | 137,544 | 1.09 M | 1.5 (close 3.0) | 12.9 cm (a blink; the rest 1.4) | 6 |
| Ringlet | 370,884 | 92,440 | 0.71 M | 0.8 (close 1.3) | 15.4 cm while he arrives | 4 |
| Umbrella | arithmetic | none | 1.23 M | 2.2 (from below 2.7) | 32.7 cm on her beat | 7 |
| Old Salt | 393,618 (head) | 98,132 | 4.88 M | 1.1 (head 0.4) | 27.5 cm, tips of the long arms | 3 |

Steps: 8 seconds of each, every picture (of very fine sheets every 3rd to 5th corner). Times: best of three on a machine shared with others; another run gave up to 1.8 times as much.
Throats start to swell .46 s before the note and are full on it; the light is the sharp part (.13 s).

## Weak spots

- Old Salt needs about 8 s the first time (the shell is worked out once in every worker), then 1 s a picture.
- The Choir close up is the fastest thing here: the big throat grows 31 points a picture. Check it in a moving test before the film. Skin still looks a little like shiny plastic.
- Octave: with the mirror she can look as if she had four eyes. Water moving in front of her or `peek` helps. Bright patch on the forehead, thin dark line where head meets water.
- Ringlet does not crawl once he has arrived: fins, breath and lights move, the arches stand still. Drive `head` slowly if he should. Edges of the woven pattern are stepped very close up.
- Umbrella: where the near rim ends there is a small step at both sides of the bell; the veils are thin from below.
- Old Salt: flippers are flat, her neck is long when only the head is out, and the family on her back is tiny and dark.
- The people in the pictures are the old faceless ones.
- Stills only. None of the five has been filmed yet.
