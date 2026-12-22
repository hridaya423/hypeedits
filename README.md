# hypeedits

Two hype edits about AI, made in code by Claude Opus 5.6.

| [ONE LEFT](https://github.com/hridaya423/hypeedits/releases/download/v1/one-left.mp4) | [YOU CAN'T BLOW OUT THE SUN](https://github.com/hridaya423/hypeedits/releases/download/v1/you-cant-blow-out-the-sun.mp4) |
|---|---|
| [![A black hole made of the Navy's 1958 sentence](posters/one-left.jpg)](https://github.com/hridaya423/hypeedits/releases/download/v1/one-left.mp4) | [![The sun, with the words try blowing this out](posters/you-cant-blow-out-the-sun.jpg)](https://github.com/hridaya423/hypeedits/releases/download/v1/you-cant-blow-out-the-sun.mp4) |
| In 1958 the Navy said a machine would one day walk, talk, see, write, reproduce itself and be conscious of its existence. Five are done. 56 s. | Every doom line is a breath trying to blow out a match. Then the match becomes the sun. 60 s, also in [vertical](https://github.com/hridaya423/hypeedits/releases/download/v1/you-cant-blow-out-the-sun-vertical.mp4). |

Both are 1080p at 60 fps. The videos are in the [v1 release](https://github.com/hridaya423/hypeedits/releases/tag/v1).

## How they were made

- The picture is raw WebGL2 shaders, with no three.js. Each film is one web page that draws any frame from its time.
- The fire is a fluid simulation written in Python with PyTorch, in `flame/sim/`.
- The robot and tabletop shots in ONE LEFT were rendered in Blender, in `singularity/blender/`.
- The sun is NASA footage. The runner is motion capture, and the protein, the Go game and the zeta curve are real data.
- The pages are [HyperFrames](https://github.com/heygen-com/hyperframes) projects, rendered with [Strobe](https://github.com/hridaya423/strobe) and joined with ffmpeg.
- The soundtracks are licensed music and recorded effects, placed on the edit's own cue times by `audio/mix.py`.

## What is where

| Folder | Film |
|---|---|
| `singularity/` | ONE LEFT |
| `flame/` | YOU CAN'T BLOW OUT THE SUN |

In each one, `film/edit.js` is the edit, `film/scenes/` holds the shots, `film/engine.js` is the renderer and `audio/mix.py` is the sound. `CREDITS.md` gives the source of every on-screen claim, clip, track and recording.

This is the source, not a one-command build. The baked frames, music, sound effects and stock clips are left out, some for size and some because their licences don't allow sharing the files. The shell scripts also expect a Windows PC with an NVIDIA GPU, reachable over SSH as `win-pc`.
