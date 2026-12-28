# New Year Countdown: guide for Claude

Christopher (artist name **noiz**) can't code and uses a phone. He sends ideas and songs, you make the film. Explain in plain words, prove with pictures and simple numbers, send first pictures early. Creative choices are yours unless he makes them. Every film is signed **NOIZY STUDIO PRODUCTIONS**.

**Read `PLAN.md` first:** what he asked for, the four parts, the order of work, the jobs for sub-agents.

He gives you the finished 2:45 film and the songs by hand. They are not in the repo and never go in: `.gitignore` keeps them out. This repo is public.

## Start

```
sh nightshow/setup.sh                              # once: about 2 minutes, 1.6 GB on disk
python3 film/show.py still 13.5 57.5 93.4 125 138.9 156.9      # should look like pictures/ : then everything works
```

`nightshow/GUIDE.md` explains the tools, everything a moment may hold, and the rules learned the hard way. Read it before you change anything.

## The finished film

Song: *8-Bit Évasion*, 120 beats a minute, a bar is 2 seconds, sounds land at x.95. Its map is `film/eight_bit_evasion.json`. `T` is always the song's own second.

| Seconds | Act | |
|---|---|---|
| 0 | still | notes are stars that fall on the water |
| 6.65 | arrive, slow, lift, above, among | the truck; time stands still at 11.95; drops open into lanterns; the camera leaves with them |
| 31.95 | call, beneath | something large under the mirror |
| 43.95 | fold, murmur, inside, storm | each note folds a lantern into a bird; the flock dives at 63.15, .45, .64 |
| 63.95 | keys, dance, pool | northern lights played like a piano |
| 79.95 | visit, breach, overhead | she breathes at 80.47 and 84.47, leaps at 87.4 and does not come down |
| 95.95 | all1, all2, lean, wall | everybody dances; she dives and hits the water at 107.96 |
| 111.95 | counting (`count.py`) | the spray becomes the 10 by 123.95, then two seconds a number: lanterns, birds, stars, water, northern lights, fire, the whale, 3 only in the water, all colours, one beam |
| 143.95 | midnight (`count.py`, `finale.py`) | the burst, a wheel of stars; three shoves at 155.45, .65, .81; 2027 at 155.95; she leaps over it; bare tune from 160.46 |

`film/show.py` opens `acts.py`, which opens `count.py`. `finale.py` holds the numbers' points and their flights.

## Filming it

```
python3 film/show.py go 0 2 & python3 film/show.py go 1 2                      # 1080p, about 50 minutes, into out/show
SPAN=4318,4942 SIZE=3840x2160 OUT=out/finale4k python3 film/show.py go 0 2 &   # the grand finale in 4K, about 40 minutes
SPAN=4318,4942 SIZE=3840x2160 OUT=out/finale4k python3 film/show.py go 1 2
python3 film/mix4k.py out/show out/finale4k part4.mp4 "8-Bit Evasion.mp3"      # one 4K file, no seam at midnight
python3 film/show.py check ; python3 nightshow/tests/flash.py part4.mp4
```

Not more than two workers on an 8 GB machine. Background jobs may stop when you end your answer: stay with them, or start the same command again, it carries on.

New parts: one folder each (`part1/`, `part2/`, `part3/`) with its own `show.py` like `nightshow/examples/looks.py`. Models in `models/<name>/`. Tools that other films could use belong in `nightshow/`; tell Christopher when they change, because lantern-engine and Digital Studio hold copies.

## What he liked and what he changed

- "Gorgeous": the whole look, in 1080p. Keep it.
- The truck's spray becoming lanterns that rise into the sky.
- Numbers must form **slowly**.
- Not about the truck. Lanterns, night sky, whale, birds, water.
- **No faces.** The family is seen only from behind or as silhouettes, small; the sky and the lights are the stars. The faces are saved in `models/family` for another film.
- The violet and rose 2027 of `film/show4.py` (not all gold): "I do like the new violet and rose 2027".
- Only the grand finale needs 4K.
- The picture landing on the beat is what he is chasing.
- He makes the music in Suno and picks the songs. You write prompts (`SONGS.md`).

## Hand over

One finished file per part, never pieces he has to join. 155 MB has gone through in one go; the real limit is not known. If a file is refused, make it just small enough and say so. If YouTube shows a 4K video only in 1080p on the TV: wait until it has finished processing, then trim the last picture away in YouTube Studio, which makes it process again.
