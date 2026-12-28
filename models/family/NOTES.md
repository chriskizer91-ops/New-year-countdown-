# The family

*`painter2.patch` is joined into `nightshow/engine` since 28 December: do not apply it again, the file is only a record.*

Father (navy coat, grey cap), mother (red coat, long hair, scarf), teenager (olive coat, mustard cap), child (teal puffer, orange scarf), smallest (yellow puffer, red pom hat). Same people, order, sizes and colours as `folk.WHO`. Everything is sculpted by arithmetic here; nothing is somebody else's. All five wear mittens.

## Use

```python
sys.path.insert(0,'models/family');import model as fam
q['bodies']=fam.family(T,(x,0,z),yaw,acts,wind=.3,key=(.86,.20,.46,.25,.135,.060))
```

`yaw` 0 looks away from us, `pi` towards us. `acts` is `{who:[(pose,amount,more),...]}` or a function `acts(who,T)`. Poses lie over each other in their order; let amounts slide from 0 to 1 with `ss()`. `only=['smallest']` draws one person, `at={'smallest':((x,y,z),yaw)}` puts somebody elsewhere (both may be functions of T). `more` is a `dict`; its values may be functions of T. Every place is metres in the world.

| Pose | |
|---|---|
| (none) | stands, breathes, blinks, sways; father's hand on the child's shoulder, child and smallest hold hands (`habits=False`: not) |
| `up` `smile` `pocket` `point` | look up, smile, hands in pockets, arm out |
| `kneel` `knees` `stoop` `crouch` `bend` | one knee (`knee='L'`); both knees (`sit` 0..1 back on the heels); both knees and low over the water (`deep`); squat; bend down |
| `lean` `inhale` `blow` `laugh` | these only add, they go with every other pose. `inhale`: back straight, shoulders up. `blow`: leaning in |
| `cheer` | arms up, bent elbows, everybody a little different and not at the same moment. `side` 'L','R','LR'; `hop` 0..1; `narrow` 0..1 for those who stand shoulder to shoulder |
| `sit` `ride` `carry` | on an edge with swinging legs; smallest on father's shoulders |
| `walk` | slow walk (move `where` along) |
| `step` | feet that land on given places at given seconds, see below |
| `('look',a,(x,y,z))` `('hold',a,'child')` `('turn',radians)` | look at a place, take a hand, turn |

**Hands that have a place** (the arms find it by themselves; if it is too far the back leans, just as much as is missing):

| | |
|---|---|
| `cup` | two mittens, a bowl under a small light. `at`; `tip` -1 fingers down into the water, 0 level, 1 fingers up, from below into a lantern; `open_` 0..1. Without `at`: a hand's breadth before the face |
| `rim` | two hands on the rim of a lantern that moves by itself. `lantern=function of T` that gives `dict(pos,yaw,tilt,size)`, as for `kit.lantern_rows`. The head keeps out of the paper |
| `rim` for many | `an=fam.share_rim({who:(place,yaw)},L)` finds room for everybody, then `('rim',1.,dict(lantern=L,angles=an[who]))` |
| `pat` | a flat hand on the water. `at`, `times=[113.87,114.17]` |
| `palm` | an open hand on which something sits. `at` is where it sits, `shut` 0..1 |
| `touch` | a hand resting on something large. `at`, `normal`: which way that surface looks |
| `wave` | goodbye. `side`, `speed`, `high` |
| `round` `knee` | an arm round somebody (`whom`), both hands on the knees |
| `pickup` | `('pickup',p,'smallest')` for father: 0 she stands in front of him, .35 his hands are under her arms, 1 she sits on his arm. She should stand .36 m before him and look at him |

Example, the smallest finds a star on the water:

```python
acts={'smallest':[('stoop',ss(0,1.6,T)),('look',.8,star),('cup',ss(1.4,2.4,T),dict(at=star,tip=lambda T:-.8*(1-ss(3,4,T))))]}
```

Footfalls:

```python
s=fam.Stroll('smallest',[(91.95,-1.9,-15.1),(92.45,-1.5,-15.2),...])       # second, x, z; left and right in turn
fam.family(T,(0,0,0),0,acts={'smallest':[('step',1.,s)]},at={'smallest':s.at},only=['smallest'])
```

**Does it work out?** `print(fam.check(fam.bodies_at(T,where,yaw,acts,only,at)))` says which hand does not get to its place and whose head is in the paper. For a half-size lantern close over the water: `knees` with `sit=.9`, half a metre from its middle.

**Boots in the water:** soles, knees and hems stand 1.3 cm in it. For shots where a boot is higher than 40 dots: `B=fam.family(...);q['bodies']=B;q['parts']=fam.contact(B,cam[0])` draws the dark line and the thin wet edge round them.

**Hands before a lantern:** give the moment `round=1.` Then the paper is round for the eye and what stands in front of it stays in front. This needs `painter2.patch` in `nightshow/engine` (then `sh nightshow/engine/build.sh`). Without the patch everything works, only hands before the paper can vanish behind it. The finished film stays the same, dot for dot (five pictures compared, 0 dots differ).

`fam.lantern(T,where,yaw,'smallest',size)` with the pose `lantern` works as before.

**In the finished film:** `fam.changeover(film,globals())` as the last line before `film.main()` in `film/show.py`. Its places, light and timing stay. Only the arms start up to .8 s earlier, so that they arrive on the hit without a jerk (`ease=0`: exactly as it was).

`look.py` holds a working moment for each: `front back side close smallest shoulders roof motion film gestures`. `ONLY=rim,pat PANEL=640x640x2 python3 look.py gestures` draws some large; `STRIP=lift FROM=.2 TO=3.3 COUNT=8 python3 look.py strip` one after the other in time (`walk`, `lift`, `goodbye`, `rim`...). `PICTURES=folder` says where they go.

## Light

Faces want a warm light from the side: `key` as above, or a lantern nearer than a metre. Without one they are silhouettes. A light straight from the front makes them flat. A star in the hands (`part1/star.py`, `warm()`) lights skin only (material 0): let it light the mittens too, they are material 3.

## Numbers

Between two pictures 1/30 s apart, the fastest of all points of everybody in the scene (cm), and how much that step changes from one picture to the next. A snap would show as a large change out of nothing. About 1 cm of change is always there: it is the eyelids, when somebody blinks. In the two pats it is the hand that turns round on the water. The last column is how far a hand is from the place it should hold.

| | step | change of step | hand off its place |
|---|---|---|---|
| arms up in 1.2 s, with a hop | 10.36 | 2.35 |  |
| kneeling down in 2 s | 2.64 | 2.04 |  |
| both knees, then stoop | 2.66 | 1.43 |  |
| crouching down in 1.6 s | 2.88 | 2.17 |  |
| cup: into the water, up, open | 4.02 | 1.56 | 0.01 |
| breath in 1 s, blow in .5 s | 2.78 | 0.65 |  |
| standing, wind .4 | 1.25 | 1.10 |  |
| walking .62 m/s | 8.47 | 4.67 |  |
| sitting, legs swinging | 1.10 | 0.98 |  |
| two hands on a rim that moves | 1.35 | 1.10 | 0.00 |
| five pairs of hands on a rim that moves | 1.25 | 1.10 | 0.44 |
| two pats on the water | 2.52 | 2.43 | 0.01 |
| palm that closes in .6 s | 1.88 | 0.79 | 0.00 |
| hand on a nose, laid there in 1.2 s | 2.83 | 0.51 | 0.00 |
| wave, begun in .8 s | 11.18 | 2.24 |  |
| walk with given footfalls | 10.14 | 4.47 |  |
| father lifts the smallest in 3 s | 7.25 | 4.03 |  |

Places picked by chance, near and far (300, all poses, `cup pat palm touch`, moving slowly): in 293 of them nobody's head, shoulder or elbow changes its step by more than 3 cm. The rest are places that nobody could reach, or inside the person's own body: there an elbow or the head can still jump. `fam.check` names a hand that does not arrive.

Triangles near / far: father 110,895 / 16,257, mother 128,392 / 41,444, teenager 135,313 / 41,982, child 120,664 / 33,270, the smallest 134,800 / 42,069. All five add about 1.0 s to a 1920x1080 picture from the front, 2.1 s in a close shot, 0.2 to 0.3 s far away (`lod=1`); opening them takes about 1.5 s once.

`painter2.patch` leaves the finished film as it was: five stills of it (13.5, 57.5, 93.4, 138.9, 156.9 s, 960x540) drawn with and without, not one dot differs.

`python3 look.py measure` (with `ONLY=wave,lifts` only those) and `python3 look.py cost` measure again.

## How it is made

`body.py` `clothes.py` `heads.py` `hair.py` say what everybody looks like, `sculpt.py` makes it, `famcloth.py/.cpp` holds the coats: a net of about 980 knots a coat, solved anew for every pose from nothing, so a picture never depends on the one before. `famgest.py` holds knees, backs and hands. `model.py` puts it together.

`FAMILY_WORK=folder python3 sculpt.py body father mother` sculpts bodies, `head father`, `boots`; `join` makes `family.npz`. Bodies about 1.5 minutes each.

New heads (made in a folder of their own): `put_heads_in.py model.py` finds all its places in this `model.py` (tried on a copy, all fifteen).

## Weak spots

- Faces and hair here are still the old ones: grown-ups only from behind, from the side, or small, until the new heads are in.
- Coats of those who sit: the lap has small frills at the edge. Fine from three metres, not for a close shot.
- With a lantern between us and a face, the face is hidden by the paper. Put the camera beside, not behind.
- Father's and the smallest's mittens can sink up to a centimetre into a puffer jacket when he lifts her.
- Walking, seen straight from the side and near: a small pale patch between the legs at the widest step.
- Mittens cannot hold anything thin. No bare fingers: they were not good enough for a close shot.
- Teenager's cuffs are a little ragged when seen very close.
- `wave` begun in less than .6 s looks hurried. `up` that rises in .2 s without `ease` jerks.

## The heads, kept for a later film

`faces.py`, `face_*.py` and `heads.npz` hold five new heads in the manner of an animated film, with moods (`smile wonder tender shut eyes blow`), living eyes and lids; `sculpt_heads.py` makes them, `look_heads.py` draws them (`pictures/heads_*.jpg`). They are in `model.py` already (`put_heads_in.py` says how). **In the New Year Countdown nobody's face is shown**: Christopher wants the family from behind or as silhouettes there. Still weak for a close shot: hair like modelling clay, plain skin.
