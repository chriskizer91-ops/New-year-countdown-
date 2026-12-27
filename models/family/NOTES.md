# The family

Father (navy coat, grey cap), mother (red coat, long hair, scarf), teenager (olive coat, mustard cap), child (teal puffer, orange scarf), smallest (yellow puffer, red pom hat). Same people, order, sizes and colours as `folk.WHO`, now with faces, hands, hair and clothes. Everything is sculpted by arithmetic here; nothing is somebody else's.

## Use

```python
sys.path.insert(0,'models/family');import model as fam
q['bodies']=fam.family(T,(x,0,z),yaw,acts,wind=.3,key=(.86,.20,.46,.25,.135,.060))
```

`yaw` 0 looks away from us, `pi` towards us. `acts` is `{who:[(pose,amount,more),...]}` or a function `acts(who,T)`. Poses lie over each other in their order; let amounts slide from 0 to 1 with `ss()`. `only=['smallest']` draws one person, `at={'smallest':((x,y,z),yaw)}` puts somebody elsewhere (both may be functions of T).

| Pose | |
|---|---|
| (none) | stands, breathes, blinks, sways; father's hand on the child's shoulder, child and smallest hold hands (`habits=False`: not) |
| `up` `smile` `pocket` `crouch` `bend` `kneel` | look up, smile, hands in pockets, squat, bend down, one knee on the ground |
| `cheer` | arms up. `side` 'L','R','LR'; `hop` 0..1; `narrow` 0..1 for those who stand shoulder to shoulder |
| `point` `sit` `walk` | arm out; on an edge with swinging legs; slow walk (move `where` along) |
| `ride` `carry` | smallest on father's shoulders |
| `lantern` | kneeling, two hands at the rim. `fam.lantern(T,where,yaw,'smallest',size)` (with the same `at=` if you used one) gives the middle of the rim and the yaw for `kit.lanterns`; the flame stands .10 of the size above it |
| `('look',a,(x,y,z))` `('hold',a,'child')` `('turn',radians)` | look at a place in the world, take a hand, turn |

`look.py` holds a working moment for each: `front back side close smallest shoulders roof motion film`.

**In the finished film:** `fam.changeover(film,globals())` as the last line before `film.main()` in `film/show.py`. Its places, light and timing stay. Only the arms start up to .8 s earlier, so that they arrive on the hit without a jerk (`ease=0`: exactly as it was).

## Light

Faces want a warm light from the side: `key` as above, or a lantern nearer than a metre. Without one they are silhouettes. A light straight from the front makes them flat.

## Numbers

- Sculpted: 2.5 to 3.0 million triangles a person. Baked: 104 to 129 thousand a person, 598,574 for all five. `lod=1`: 168,952 for all five, good below about 180 dots.
- Extra drawing time in 1080p, posing included: 0.2 s at film size, 1.2 s when five people fill the picture, 1.9 s for two children close up. Opens in 1 to 2 seconds.
- Largest step between two pictures 1/30 s apart: standing 1.4 cm, arms up in 1.2 s with a hop 9.3 cm, walking 8.5 cm, kneeling 1.1 cm, sitting 1.2 cm. In the finished film's own dances 17.3 cm.

`python3 look.py measure` and `python3 look.py cost` measure again. `python3 sculpt.py father mother` (then the others) sculpts again: about 7 minutes in two halves.

## Weak spots

- Not for a face that fills the picture: skin is smooth, hair is in thick locks. Up to half the picture height is fine.
- Hands in pockets: a bit of cuff shows. Teenager's cuffs are a little ragged.
- Puffer sleeves lose their quilting under the arm; a pale fleck can show in father's armpit.
- Standing in a row with nothing to do they look a little stiff. Give each one something to look at.
- `up` that rises in .2 s without `ease` jerks (48 cm in one picture).
- At film size, strong light from behind makes bright dots along the outlines.
