# 3D exercise library

One 3D figure, one small file per move. Every move becomes a looping GIF/WebP and an animation in the web viewer.

![Bird dog, made with these scripts](examples/core_2_bird_dog.webp)

| File | What it is |
|---|---|
| `figure.py` | Builds the person (body, clothes, hair, joints) into `build/figure.blend` and `rest.npz` |
| `solver.py` | Turns a move's key poses into joint angles: planted feet, bending knees, reaching arms, hand shapes |
| `moves/*.py` | One file per move. `moves/info.json` holds its set, reps, cue and teacher link |
| `examples/*` | Starting poses, and a finished dead bug and bird dog with their cards. Not in the library |
| `move.py` | **Start here.** One command that takes a move from an empty card to the library, and refuses to go on until the stage before passes |
| `cards.py`, `cards/*.json` | The move card: segments, contacts, clearances, straight limbs, sources, reps, cue. The only place they are written; the checks and the library entry come from it |
| `sense.py` | What people used to spot by eye, measured: balance, floating, hovering, hidden or tiny parts, stiff hands |
| `tests/run.py` | Known-bad poses that the checks must catch, broken cards they must refuse, and all finished moves, which must stay clean. Run it after changing a check |
| `moves/known.json` | Finished moves with a fault that a newer check found, and why it stands for now |
| `lint.py`, `lint_all.sh` | **Run first.** Poses the real clothed body on every step and names collisions, missed contacts, bad joints, stretched skin, jerks and parts cut off by the picture, with times. About 2 s a move |
| `preview.py` | Fast picture strip from any angle, about 4 s, with collisions in red. No rendering |
| `fit.py` | Nudges the key poses you name until the contacts and collisions pass. Saves to `moves/fits.json`, which is applied by itself |
| `twins.py` | Finds frames that look the same so each is rendered once (the posture set went from 827 renders to 367) |
| `body.py` | Builds `build/body.npz`, the body that lint, preview and fit use. Run once after `figure.py` |
| `setup.sh` | Makes a working copy with its own Python and the figure built |
| `look.sh`, `make.sh` | The two commands you need: `look.sh` checks and previews a move while you pose it, `make.sh` renders, encodes, crops and checks the finished loop |
| `strip.py` | Moments of a finished loop side by side, plus the seam |
| `render.py` | Frames, then the loop in `out/` (320 px GIF, WebP and a still) |
| `one.py`, `contact.py` | Single real frames, and where the skin and clothes really are in cm |
| `export_web.py` | `web/figure.glb` and `web/moves.json` for the page `web/index.html` |
| `base/` | The MakeHuman body the figure is built from, CC0 |

## Set up

Never work in this folder. Make a working copy:

    sh setup.sh ~/moves-work && cd ~/moves-work

It needs Python 3.13 (or `uv`, which fetches it), because `bpy` 5.1 runs on no other version, and about 1 GB of disk for `bpy`, `numpy` and `pillow` in the copy's own `venv`. The scripts use `venv/bin/python` by themselves. Run any single script the same way: `venv/bin/python lint.py <file>`.

There are two homes, and the working copy joins them:

- **The skill** (this folder) holds the scripts, the tests and 21 starter moves. `move.py share-tools` writes improvements back here.
- **The library** holds the moves you add: poses, cards, loops, credits and the web page. It is `$EXERCISE_LIBRARY`, or `~/exercise-library`. `setup.sh` remembers which one it was given. A library move with the same file name as a starter move replaces it.

## Add a move

    venv/bin/python move.py new core_2_glute_bridge supine "Glute bridge"
    venv/bin/python cards.py              # what each field of the card means
    venv/bin/python move.py next core_2_glute_bridge

`next` runs the cheapest check that hasn't passed yet: card, pose (2 s), strip, real frames (40 s), full loop (minutes). It says what to fix, or shows you a picture and waits for `yes` or `no`. `add` puts the move in the library, writes its credits and lists the files the page needs. `stats` shows tries and time. If you improved a check or a starting pose, `move.py share-tools` runs the tests and puts it in the skill's folder, where you commit it. `examples/core_1_dead_bug.py` and `.json` are a finished move and its card.

Try things on another library with `EXERCISE_LIBRARY=<folder>`.

Moves made before the card exist without one: their `rules=` and `allow=` are in the move file, and `look.sh` and `make.sh` work on them as before.

- A contact passes when the *nearest* point touches, so `back` can't see an arched back. `lowback` can.
- `fit.py <file> both.*.pos.1 body.0.2 ...` takes off the last centimetre or two. It can't rescue a wrong pose.
- Closer look: `sh look.sh <file> 4 380 "40:35,18:14"` (moments, pixels, extra views as turn:elevation from the move's own camera).
- If you call `render.py` yourself after changing a move, delete `build/frames/<file>` first. `move.py` and `make.sh` do that for you.

## Writing poses

Metres and degrees. Hand positions and directions are `(out, fwd, up)`, where *out* is away from the midline on either side, so the same pose works for both hands.

- `H(wrist, fingers point, palm faces, elbow points, grip, space)`. Grips: open, soft, flat, lace, fist, bow, claw, grasp, rest. Spaces: `arm` (a direction from that arm's own shoulder; its length is how straight the arm is, 1 = locked, .99 a 17 degree bend, .97 a 28 degree bend; best for long sweeping arms), `chest` (from between the shoulders, moves with the torso), `pelvis`, `head`, `world` (from the floor under the figure), `leg` (up = 0 hip, 1 knee, 2 ankle), `thigh` (same place, but directions turn with the leg, for a hand resting on it).
- Standing: `stance=(half foot distance, toe-out)`, `pelvis=(left, fwd, up)`, `hips`, `spine`, `head` = `(bend fwd, bend left, turn left)`, `heel` = lift in degrees. Feet stay planted.
- Off the feet: `body=(left, fwd, up, bend fwd, side, turn)` puts the middle of the hips anywhere (-90 bend = on the back, 90 = face down, side ±90 = side-lying). `feet`/`footL`/`footR` = `K(ankle, toes point, sole faces, knee points)`.
- `view=dict(az, el, height, target)`: az 0 = from the front, + = toward the figure's left; height = metres shown; target is (left, BACK, up), so for someone on their back, + is toward the head.
- A prop's `at` is (left, FWD, up), the other way round from `target`.
- The `arm` space is exact when every key of that hand uses it. Mixed with `world` keys, give a straight arm a length of about 1.13.
- Alternating moves: write one function of the start time per limb and use it at 0 and half the loop. `examples/core_2_bird_dog.py` does this.
- A whole leg is about .838 m from hip to ankle.
- Floor moves look as if they float without a mat. `supine.py` has a mat and a start lying flat on the back with the low back down.
- `props`: boxes (chair, wall, mat) and rollers. They show in the GIF and the viewer.
- `examples/all_fours.py` is a ready start on hands and knees. `prone.py` is a ready face-down start with hands behind the back; `dumbbell.py` returns a hex dumbbell as props. `one.py <file> 0,2.5 640` renders single real frames.
- `render.py --encode-only` needs the same `--px` the frames were rendered at, or it swaps some frames for near twins.
- Extra channels, all optional (added with the Posture set): `upper` = `(bend fwd, bend left, turn left)` for the upper back alone, `glide` = degrees the head slides forward (+) or back (-) without tipping, `breath` = 0 to about 1.5, swells belly and ribs (GIFs and sheets, not the viewer). A prop can carry `move=[(t,(left,fwd,up) offset)]` to slide along the loop.
- `python contact.py <file> t1,t2` prints where the skin and clothes really are in cm (lowest, rearmost, frontmost point per body part). Use it to make hands, head and hips meet the floor, a wall or a roller.
- Palm flips: give a key pose halfway through, or the forearm can turn the long way round. `lint.py` reports that as forearm twist.

## What it can't do yet

- The body doesn't feel the floor or props. Nothing squashes or stops on contact, so give every contact a rule and let `lint.py` measure it. Lying hips sit at about 0.10 m and kneeling hips at about 0.50 m.
- Free feet stay flat at the toes, so a tucked-toe kneel or a plank needs a toe bend added.
- The shoulder blade follows the arm by itself. Moves about squeezing or sliding the blades need a manual channel.
- Side-lying needs `spine` bent up (about 15 side) so the lower shoulder stays above the floor.

## Credits

Body, joints and skin weights: MakeHuman base mesh, CC0 (`base/LICENSE-CC0.md`, from makehumancommunity/makehuman at a8bc2d5). Clothes, hair, posing and motion were made here.
Eight Brocades posed against Rosanna Cantavella's video (YouTube fJeKRSarg6s, CC BY) and Alexander Callegari's photos (Wikimedia Commons, CC BY-SA 3.0). No footage is included.
Neck set: posed by eye from dariiasmiles's reel (instagram.com/reel/Dg3axRnBpsA). No footage is included.
Posture set: posed from written instructions (HSS, Cleveland Clinic, Harvard Health, University of Michigan) and live_with_lukas's reels. No footage is included.

## The page

`<library>/web/` is a small site: `index.html`, `figure.glb`, `moves.json` and `loops/`. Every move plays in 3D, and a move you added also shows its loop on its card. It needs a web server, because it fetches its data:

    python3 -m http.server -d ~/exercise-library/web

three.js and the fonts load from public CDNs. `index.html` groups moves by `set` on its own and needs no edit.

## Big loops
`make.sh` puts them in `out/big/<file>.webp`, cropped tight for a phone. If a hand reaches the top edge, crop again with more room: `PAD=56 venv/bin/python tight.py build/frames out/big <file> <file>`.
