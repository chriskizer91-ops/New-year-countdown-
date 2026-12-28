# The film, 11:33

**What Christopher asked for (27 December 2026)**

- About 10 minutes at 1080p. (The four songs came to 11:33, and Christopher said that is fine: do not trim them.) In several pieces if needed, as long as the change from one to the next isn't jarring.
- **Only the grand finale in 4K**, because that is where the fine detail is. The rest looks right in 1080p.
- On YouTube as a playlist, cast to a large TV. Meant for the kids before midnight, so the exact start doesn't matter. It should also show what can be made this way.
- A slow show, then a real countdown, then a short exciting finale. Like something filmed in real life, a step beyond drone shows, "like reality is putting on a show": lanterns, the whale, birds, sky and water.
- The truck may start things; the film is not about the truck. Its spray becomes lanterns and slowly becomes the numbers.
- What he is after is **the picture landing on the beat of the song**. He picks the songs.
- Better 3D models, made by sub-agents: the little family first, then anything else that is used.

## People: only from behind or as silhouettes (Christopher, 28 December)

The stars of this film are **the sky and the lights**. The real family watches this countdown at home, so the film needs no faces.

- No human face, not even in profile, not even small and readable. From behind, or a dark shape against the light. Nothing else.
- Never larger than a third of the picture height, no close hands or mittens, and in most shots nobody at all.
- Every shot of the stories that lived from a face is replaced by something the sky, the water, the lanterns or the guests do. Each part has its own small hero instead: part 1 the fallen star, part 2 the little lantern of the night without a moon, part 3 the smallest blue frog, part 4 the whale and 2027.
- The faces are kept for a later film: `models/family` (faces.py, heads.npz, pictures/heads_*.jpg).
- The violet and rose 2027 is approved.

## The four parts

Lengths follow the songs he picks. Everything happens in one place on one night, so the parts belong together.

| Part | Song | What happens |
|---|---|---|
| **1 Still Water**, 3:05 | *Still Water*, arrived | The last light goes. One star falls on the water for each note. Far away two headlights. The truck stops, the engine goes quiet, and the stars draw full circles over it and under it. Threads of light join stars into a crane, a turtle, an umbrella and a whale: the guests of later parts. The brightest fallen star lies on the salt as a tiny galaxy, rises out of the lake inside a drop, and lights the first lantern on the deepest drum. Then five, then more than anyone brought |
| **2 Every Night of the Year**, 3:03 | *Every Night of the Year*, arrived | A lantern for every night of the year, each with its real moon. They fill month by month. Fireflies lift the little lantern of the night without a moon (12 August). A comet, falling August stars, cranes. In the hush the little one goes out and is lit again by its own reflection; the black sun of that day answers. All 365 become a wheel, a full moon, a flower, and touch the water in one moment |
| **3 The Guests**, 2:40 | *The Guests*, arrived | Word gets round. Shapes under the mirror, wings in the dark. **Christopher picked three: the Choir** (seven glowing frogs, each its own note), **Umbrella** (a jellyfish as big as a building, in the air) **and Old Salt** (a turtle the size of an island, under the water). They arrive one after another, each on its own sound in the song, each a small surprise. The whale is only heard, and seen once as a shadow, so that part 4 keeps its leap |
| **4 Reality Puts On A Show**, 2:45 | *8-Bit Évasion* | The finished film in `film/`, filmed again with the better models: time stands still, the whale, the count, midnight |

**The stories of parts 1 to 3 are approved** (Christopher, 27 December 2026: "these are all good stories"). They stand shot by shot in `part1/STORY.md`, `part2/STORY.md`, `part3/STORY.md`, the same as data in `shots.json`. A fallen star lights the first lantern, the dark night of 12 August is lit again from its own reflection, the ground under the family is Old Salt. Still to be seen by Christopher before filming: the family, the whale and the truck, then test pictures of the scenes.

## The three songs (27 December 2026)

Christopher made them in Suno as covers of *8-Bit Évasion*. All four together: 11:33, kept whole. What `listen.py` heard is in `part1/song.json`, `part2/song.json`, `part3/song.json`; the songs themselves never go into the repo.

| Song | Length | Speed | Key | Lands hardest at |
|---|---|---|---|---|
| Still Water | 3:05 | breathes: about 119.5 at the start, 115 at the end | C minor | 0:34, 0:51, 1:23, 1:39, **2:12**, 2:20, 2:29, 2:45 |
| Every Night of the Year | 3:03 | about 121 | E flat major | 0:32, 0:40, 1:47, 2:03, **2:18**, 2:27, 2:43, 2:47 |
| The Guests | 2:40 | 120, steady | C minor | 0:22, 0:30, 1:20, 1:28, 1:36, **1:56**, 2:24, 2:30 |

Still Water slows down like a person playing: never lay an even grid of beats over it, use the sounds themselves (`kick clap tick note`).

## Credits, at the very end of part 4

Christopher asked for these (27 December 2026). They come up slowly, one under the other, over the dark water after the last note, while the embers of 2027 sink:

> NOIZY STUDIO PRODUCTIONS
> a film by noiz and Claude
> music made with Suno

noiz is Christopher's artist name; Noizy Studio Productions is the name for the work the two do together. The finished 2:45 film carries only the first line, so its ending needs a few seconds more of quiet picture after the song.

## Cuts that don't jar

- **Every part ends and begins on the same picture:** dark still water, the Milky Way in it, the same camera (`cam=((0,2.6,0),(0,4,-60),48)`), nothing else. The last 3 seconds settle into it, the first 3 rise out of it. Sound: only a fade to and from silence. A pause between two YouTube videos then lands in stillness.
- **Never put a break inside part 4.** Playlists can pause or show an ad between two videos, and between "1" and midnight that would ruin everything. So part 4 is one video, and since one video has one size, it is a 4K file: the finale filmed in 4K, everything before it enlarged from 1080p. `film/mix4k.py` does exactly that.
- If all four parts together fit into one file that can be handed over, also make the whole film as one video: no pauses at all.

## Order of work

Something good must be ready to watch at every step. New Year's Eve is a Thursday.

1. **Models.** One sub-agent for each job below. The lead shows Christopher pictures of each, in the film's own light, before any filming.
2. **Part 4 again**, with the new models. Rough film, checks, then 1080p, then the finale in 4K. From here on there is a countdown better than the finished one.
3. **Part 1, 2, 3**, as his songs arrive. For each: listen, tell him the idea in a few lines, 4 to 6 pictures, rough film, film.
4. **Hand over** each part as one file, ready for YouTube, with the order for the playlist.

Filming time on 2 processors: the whole film at 1080p about 3 hours and a half, the finale in 4K about 40 minutes.

## Jobs for sub-agents

Each works in its own folder `models/<name>/`, touches nothing else, and hands back: the model, a function that gives it a pose for a second `T`, five pictures (front, back, side, close, and at its real size in the film), and the time one picture takes. The lead alone puts models into the painter and keeps the look the same: warm light from lanterns, violet and rose air, dark water.

Before building anything, look through the Digital Studio repo (`catalog/catalog.html`, `PARTS.md`): some of it may already be there. The full truck is in the Hollow Creek repo.

He likes models sculpted very fine (a million triangles or more) and then baked onto a simpler one.

| Job | Now | What is wanted | Size in the film |
|---|---|---|---|
| **The family** (first) | `nightshow/engine/folk.py`: five soft figures in winter coats, only from behind | Real people: faces that can be seen from the side and lit by lanterns, hair and cloth that move, hands. Poses: standing, looking up, pointing, holding hands, a child on shoulders, sitting on the roof rack, lighting a lantern, cheering | 100 dots high in 1080p, up to half the picture in part 1 |
| **The whale** | 107,000 triangles, night sky in her skin | Finer close up: eye, lip, grooves, barnacles, water running off. A calf | half to all of the picture |
| **Birds** | feathered, one kind | A crane or heron for close shots: takes off from the water, lands on it. Keep the small ones for flocks | 20 to 900 dots |
| **The truck** | a light version of the crawler from Hollow Creek | The full one from the Hollow Creek repo: open doors, light inside, wet body | up to the whole picture |
| **Fire** | sparks and shells made of streaks | For the 4K finale: glitter, long willow trails, sparks that light the smoke and the water | the whole picture |
| **Water close up** | mirror, rings, wake | Boots and wheels in two centimetres of water, drops that carry the sky, salt under it | the lower half |
| **New guests** (part 3) | none | Chosen from five on 27 December 2026: the Choir, Umbrella, Old Salt. Octave (octopus) and Ringlet (sea serpent) stay in the folder for another film | varies |

## Checks before anything is sent

1. `python3 nightshow/engine/listen.py` on every song, and look at the picture it draws.
2. Full-size stills of the busiest moments.
3. A rough film, `check`: every jump is a cut or a beat, no single dark pictures.
4. Light against sound on the big moments: within one picture (33 ms).
5. `nightshow/tests/flash.py`: 3 flashes a second at most.
6. All pictures counted.
7. Then ask him where it felt right. He can hear it and see it move.
