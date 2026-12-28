# What became different

## No faces: the sky, the lights and the guests are the stars

The cuts, the seconds and the sounds are all as before. What a shot used to show with a human face is now done by a frog, a light or the sky.

| Shot | Before | Now |
|---|---|---|
| 1, 0.00 | the five rise into the picture, two small hands reach for the lantern | a blue light swims, knocks, and pushes the rosy lantern up to us; for half a second two golden eyes beside it |
| 2, 8.15 | the crane, the family behind her | the crane alone under her lanterns, and one light that circles her foot |
| 4, 32.15 | child and frog nose to nose | the smallest frog and the biggest; it ends as a hat on his head |
| 5, 48.17 | the family sits round the frogs | only frogs, and rings of colour out to the horizon |
| 6, 56.16 | the family looks up with the crane | the stars join up to an umbrella |
| 7, 64.16 | the family from behind | seven frogs in the front row, dark, from behind |
| 11, 104.18 | seven lights in the hand of the teenager | the smallest swallows a light and glows in seven colours |
| 12, 112.17 | a hand pats the water | the smallest hops twice |
| 13, 116.18 | the family on the plates | the smallest and six points of light, and a ring of lanterns |
| 15, 132.19 | the family dances with the crane | a roundabout of light: crane, frogs, umbrella, glass plates |
| 16, 140.19 | the child's hand on her nose | the foot of the smallest, and the colours in both of them |
| 17, 144.19 | everybody scattered over a wide view from above | one tower in a wreath of lanterns, doubled by the water |

In shots 9, 14 and 17 there are still five small dark figures, from behind. The model of the family is unchanged and is kept for another film.

## Smaller things, where the picture asked for something else than the first plan

- 16.15 The lanterns on the left light the seven stronger, so that they have their colours in a bright room too.
- 44.14 The smallest looks over one shoulder to all the singers behind it: before, its head whipped round within one picture.
- 77.50 The darker the umbrella gets, the more stars come out; at 79.83 one of them falls, and with it in its middle the umbrella opens at 80.17.
- 64.16 Twice as much light on the backs of the frogs, so that their colours are to be seen in a bright room.
- 88.19 These eight seconds stood still. Now the umbrella turns slowly, her petals light up on the tune, each tone in its own colour, and the mirror answers half a beat later.
- 96.18 The sky stands 18 degrees further round: the Milky Way is behind the umbrella.
- 106.51 It swallows the first light with its mouth, not with its forehead, and the six others jump into its mouth one after another, one on every tone, in a bow and with a small tail. It takes the colour of each on the same picture. All of them come out again as one white light.
- 112.17 The crane lands on the right behind the lantern and looks at the smallest: small, middle, tall. All other lanterns lie on the water far behind and sleep.
- 116.18 The two knocks are waves of gold that bend the mirror, not painted hoops.
- 116.18 The turtle is 22 m (half a shell), not 30, and the camera is turned by half a circle: from straight above her face was upside down and looked cross. Now it is the right way up and smiles.
- 116.18 The first second was the darkest of the part. Now light lies on the wet salt from the first picture, its cracks are to be seen and stars in them; after the second knock long pale lines come, faintly, that are no cracks: the edges of her plates. At 117.15 they light up.
- 124.18 The frogs are 1.7 times their size, and red sits in front on her brow: that part leaves the water first, and red is the first lamp (126.02).
- 124.18 She rises at a third of the speed: her brow breaks through on the second drum (124.52), she comes up a metre and a half a second at most and is up at 130. The line where she stands in the water shines, and water runs down over her skin in bright beads. Before, she popped up like a toy. With her finer, darker skin she gets twice the light, so that her cheek is to be read in a bright room.
- 124.18 Her eye opens to two thirds only: she has just been woken. So she looks older and kinder.
- 126.02 Each of the seven lamps runs once through the lines of her skin; from 128.18 on they are golden, as her shell was from above.
- 132.19 The umbrella is small here (8.8 m) and hangs low: only so its edge is a tent round the dance.
- 140.19 The foot lies on the edge of her nose as the lens sees it: the program looks for that edge itself, so that it also fits a new skin. Every tone is a soft wave of colour that starts under the foot and runs through her skin; her golden lines burn in the pure colour of the tone and go back to gold. Her eye comes down from the sky to the frog, and at the end both close their eyes.
- 140.19 She does not bob or blink in these four seconds, or the foot would slide on her nose.
- 144.19 New from the ground up. Before, the eye did not know where to look: umbrella on the left, turtle on the right, a frog of stars between them. Now everything stands on one middle line: the old one faces us and opens her arms, six frogs sit in a bow on her shell, the smallest on her head, the crane stands on top of everybody, over them the umbrella. A wreath of 27 lanterns closes with the word, pair by pair from the water upwards, the one on top on the drum (146.69). The water makes it a full circle. A lamp stands before her face, or it would be dark against her bright shell.
- 144.19 The frog of stars is gone: beside the tower it only took the eye away.
- 152.20 The crane ends at (6.5, 10.5, -62): in one even bow from her last step, without a bend in the air.
- 158.92 The last coloured point goes out on the last note, not a little before it.

## On the note

The light in a throat used to begin a tenth of a second before its tone. The breath still comes before, as it does with real singers, but the light now comes with the sound: dark one picture before it, full on it. That holds for every frog in every shot, and for the lights under the water in shot 2 (`on_the_note` in `tones.py`).

## Tools

- `frogs.py` is new: the frogs of `models/guests` can creep, turn, hop, sit and lay a foot on something. The model itself is not changed. `eyes_in` keeps the back of an eyeball from showing through the skin behind it.
- `tones.py`: rings may have up to five crests; `field` can keep a piece of the sky free of lanterns.
- Where a shot has its camera in the code (`t.LENS`), `shots.json` and `STORY.md` hold the same numbers.
- `tones.py`: `field` knows the first picture of a shot. In seven shots all lanterns stood 40 to 160 cm too high for one picture after the cut.
- `show.py` clears away after every fourth picture: a worker needs 4.4 GB at most instead of 5.7. The whole part takes two hours and a quarter with two workers, as before the last repairs.
