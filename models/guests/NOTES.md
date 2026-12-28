# The guests of part 3

Three play in the film: the **Choir** (seven frogs), **Umbrella** (the jellyfish in the sky) and **Old Salt** (the old turtle). Octave and Ringlet are still here, unchanged.
Pictures: `pictures/together.jpg` first (second 150.6, everybody at once), then `1_`, `4_`, `5_`; `motion.jpg` shows the moves.

## Use

```python
import sys; sys.path.insert(0,'models/guests'); import model as G; import word as W      # T = the song's own seconds
q=dict(cam=c,...)                                                                          # a moment as always
g=G.choir(T,(0,0,-.2),sing=W.sing(),rise=[1]*7,cam=c[0])                                   # rise 0..1 for each: .45 only the eyes, 1 it sits.  who sings before that is a light under the water
f=G.frog(T,(x,y,z),yaw,.24,4,[41.13],gaze=(..),cam=c[0])                                   # one: 0 red 1 orange 2 green 3 teal 4 blue 6 violet 7 rose
u=G.umbrella(T,(0,26,-46),29.,beats=[..],lit=W.petals(8),light=[..],eye=c[0])              # open_ 0..1;  lit: petals;  light: seconds of a ring of light down the threads
s=G.salt(T,(0,-12,-3),-.35,30.,lit=W.answer(G.plate_order((0,-12,-3),-.35,30.,(0,0))),feet=(0,0),cam=c[0])      # the whole animal
s=G.salt_at(T,(2.9,.84,-.35),math.pi/2,8.,parts=('head',),under=0.,open_=1.,smile=.5,gaze=(..),neck=(..),cam=c[0])       # only her head, put down by its middle
q=G.into(q,g,f,u,s)                                                                        # puts bodies, light, sparks and rings into the moment.  do this last
```

**Changed since the first round:** in `umbrella` the word `lit` now means the petals. What used to be `lit` (seconds of the rings of light) is called `light`.

A frog on something: `at` = the point, `up` = which way the ground looks there, `seat` = how round it is in metres (a head .35, a hollow hand -.10), `tuck=1` feet together. Seven on her head: `spots=[s['spot'] for s in G.seats(salt_once,cam)]` once, then `G.seats(g,spots=spots)` in every picture: they stay on her skin.
A hand on her nose: `G.spot(g,(x,y,z))` once, `at,normal=G.on_skin(g,spot)` in every picture, then the family's pose `touch`. `touch=[(x,y,z,radius,(r,g,b))]` in `salt` is the coloured light under the hand, `calm=.93` keeps her head still.
Water that runs off her: `G.runoff(g,T,from,to)`.
`under` 0..1 says how much of a body can be seen below the water. Old Salt's head wants 0 (else a pale outline shows), the whole turtle under the feet 1. `choir` does it by itself.

## One light for each tone (`word.py`)

It reads `part3/shots.json`. A row is (second, number, colour, strength, stays).

| | |
|---|---|
| `W.sing()` | seven lists for the seven frogs |
| `W.petals(8)` | the sixteen petals that light up one by one and stay. `W.petals(10)`: the word again |
| `W.answer(order)` | plate after plate outward from the feet, then the rim, the flippers, the head (shot 13) |
| `W.everybody()` | petals and plates in the same colour, then the three knocks (shot 17) |
| `W.light(T,'teal')` | 0..1, how bright a colour is now: feathers, lanterns, a hand |
| `W.rings(T,{colour:(x,z)})` | a ring on the water for every tone |

## Moments that work

`python3 look.py still 26.65 47.45 86.65 97.75 122.95 128.75 142.25 150.6` : the second is the song's second, the camera comes from `shots.json`.
200 the seven side by side, 210 to 223 each one close, 230 the frog as small as a palm, 240 Old Salt's portrait, 250 to 253 her lids, 260 Umbrella close, 300 Octave, 310 Ringlet.
`hand` makes the pictures, `strip` the motion picture, `steps`, `cost` and `flash 116.1 120.4` measure. Code to copy: `shots_choir.py`, `shots_umbrella.py`, `shots_salt.py`.

## Measured

| | ready in | to move, a picture | triangles | largest step in 1/30 s | largest change of that step | on the screen |
|---|---|---|---|---|---|---|
| seven frogs | .8 s (one: .3) | .36 s | 1.78 M | red one sings 2.8 cm, blue one .9 | 1.15 cm, .56 | 26 of 1080 points, 7 |
| a blink | | | | 1.1 cm | .73 cm | 8 |
| Umbrella | 1.2 s | .31 s | 1.69 M | edge on a beat 21 cm, opening in 3 s 35 cm (she is 40 m wide) | 3.0 cm, 1.9 | 11 |
| Old Salt, all of her | 2.5 s | .76 s | 5.04 M | swimming 26 cm (60 m) | .7 cm | 2 |
| Old Salt, her head | .6 s | .26 s | 1.86 M | rising 14 cm, eye opens 11 cm (head 6.6 m) | .3 cm, 3.6 | 10, 7 |
| nose to nose | | | | 2.0 cm | .9 cm | 11 |

60 pictures of each, every corner. "Ready" is the first time in a program, "to move" is without the painting; a machine shared with others.

How much of the picture flashes in the worst second (allowed: 25 % three times a second):

| Shot | once | twice | three times |
|---|---|---|---|
| 3, the eyes come, 16.2 to 24 | 27 % | 1 % | 0 |
| 3, they sing, 24 to 28 | 8 % | 0 | 0 |
| 8, sixteen petals, 83.2 to 86.6 | 6 % | 0 | 0 |
| 13, plate by plate, 116.1 to 120.4 | 52 % | 19 % | 1 % |
| 14, the hill, 125.9 to 128.4 | 5 % | 0 | 0 |
| 16, the hand, 140.6 to 143.9 | 2 % | 0 | 0 |
| 17, everybody, 144.2 to 146.4 and 149.9 to 151.6 | 2 % | 0 | 0 |

Measured on small pictures, 15 a second.

## Sculpting again

`python3 sculpt_frogs.py [red blue ...]` (about 40 s, all seven), `python3 sculpt_salt.py` (her head), `python3 sculpt.py octo ring`. Umbrella and the shell are arithmetic, worked out when they are opened.
Each frog's proportions are one line in `sculpt_frogs.py` (`WHO`), its way of carrying itself is in `guests_choir.py` (`CHAR`).

## Weak spots

- **Never seen moving.** Steps are measured, but no second of it has been filmed. Look first at a short moving test of shot 3 and shot 16.
- The seven on Old Salt's head are 24 to 70 cm on a head of 6.6 m. Seen from the family they are coloured lamps, not frogs; the two on the neck are the hardest to see. True to the story, but nobody will count eyes there.
- In shot 17 frogs, people and the crane are a few dots high. The colours tell it, the figures do not.
- Shot 13 lights up half of the picture with the drums. It stays inside the rule of three a second, and is the closest to it of all shots here. Measure the finished shot.
- Old Salt's eye rings are thick and still look a little like a frame. When she looks far forward, much of the brown of the eye shows.
- Her shell is somewhat glossy where the light falls flat; the border of a plate that is lit on one side only has a slightly stepped edge when enlarged.
- The upper edge of a full throat is a clear line on the big red one when he is very near.
- Shot 4 in my picture has only the child and the frogs. The four others who watch are still to be added when the shot is made.
- The first moments of the red one (16.15) are dark on purpose; if a bright room swallows him, raise `bright`.
