# How exercise-in-3d works

One 3D figure, one small pose file per move, and checks that run before anything renders.

![Bird dog, made with these scripts](examples/bird_dog.webp)

![Exercises with weights and machines, made with these scripts](examples/equipment.webp)

| File | What it is |
|---|---|
| `move.py` | **Start here.** One command that takes a move from an empty card to a finished loop, and refuses to go on until the stage before passes |
| `cards.py`, `cards/*.json` | The move card: segments, contacts, clearances, straight limbs, sources, cue. The only place they are written; the checks and the GIF's credits come from it |
| `moves/*.py` | Your moves in the working copy, one pose file each |
| `examples/` | One finished pose per position, which `move.py new` starts from, and one exercise for each weight and machine. Those, `dead_bug`, `bird_dog` and `hip_flexor_stretch` also have a finished card |
| `equipment.py` | Dumbbells, a kettlebell and five gym machines, and the parts to build another |
| `place.py` | Where every prop is at a moment: standing still, sliding, or going along with a hand or foot. `python place.py` explains it |
| `figure.py`, `base/` | Builds the person (body, clothes, hair, joints) from the MakeHuman base mesh |
| `solver.py` | Turns a move's key poses into joint angles: planted feet, bending knees, reaching arms, hand shapes |
| `lint.py`, `sense.py` | The checks. They pose the real clothed body on every step and name collisions, missed contacts, bad joints, stretched skin, jerks, lost balance, floating, hidden or tiny parts and anything cut off by the picture, with times. About 2 s a move |
| `look.sh` | The checks and a preview strip in one go, for while you pose |
| `preview.py` | The strip alone: any angle, collisions in red, no rendering |
| `fit.py` | Nudges the key poses you name until the contacts and collisions pass. Saves to `moves/fits.json`, which is applied by itself |
| `one.py`, `contact.py` | Single real frames, close-ups of a part (`one.py <name> 2.5 640 hand.L`), and where the skin and clothes really are in cm |
| `make.sh` | Renders, encodes and checks the finished loop: `render.py`, `encode.py`, `strip.py`. `twins.py` finds frames that look the same, so each is rendered once |
| `tests/run.py` | Known-bad poses that the checks must catch, good ones they must leave alone, and broken cards they must refuse. Run it after changing a check |
| `setup.sh` | Makes a working copy with its own Python and the figure built |

## Set up

Never work in this folder. Make a working copy:

    sh setup.sh ~/moves-work && cd ~/moves-work

It needs Python 3.13 (or `uv`, which fetches it), because `bpy` 5.1 runs on no other version, and about 1 GB of disk for `bpy`, `numpy` and `pillow` in the copy's own `venv`. Run any single script the same way: `venv/bin/python lint.py <name>`.

## Make a move

    venv/bin/python move.py new glute_bridge supine "Glute bridge"
    venv/bin/python cards.py              # what each field of the card means
    venv/bin/python move.py next glute_bridge
    venv/bin/python move.py save glute_bridge ~/Desktop

`next` runs the cheapest check that hasn't passed yet: card, pose (2 s), strip, real frames with close-ups of the hands and feet (about a minute), full loop (minutes). It says what to fix, or shows you a picture and waits for `yes` or `no`. `save` copies `glute-bridge.gif` (480 px on its long side) and `glute-bridge.webp` (full size) to a folder. The GIF carries its sources in its comment. `stats` shows tries and time.

If you improved a check or a starting pose, `move.py share-tools` runs the tests and puts it in the skill's folder, where you commit it.

- A contact passes when the *nearest* point touches, so `back` can't see an arched back. `lowback` can.
- `fit.py <name> both.*.pos.1 body.0.2 ...` takes off the last centimetre or two. It can't rescue a wrong pose, and it can't help with key poses made by `swing()`: change the numbers in their pose function.
- Closer look: `sh look.sh <name> 4 380 "40:35,18:14"` (moments, pixels, extra views as turn:elevation from the move's own camera).
- If you call `render.py` yourself after changing a move, delete `build/frames/<name>` first. `move.py` and `make.sh` do that for you.

## Writing poses

Metres and degrees. Hand positions and directions are `(out, fwd, up)`, where *out* is away from the midline on either side, so the same pose works for both hands.

- `H(wrist, fingers point, palm faces, elbow points, grip, space)`. Grips: open, soft, flat, lace, fist, hold, bow, claw, grasp, rest. Spaces: `arm` (a direction from that arm's own shoulder; its length is how straight the arm is, 1 = locked, .99 a 17 degree bend, .97 a 28 degree bend; best for long sweeping arms), `chest` (from between the shoulders, moves with the torso), `pelvis`, `head`, `world` (from the floor under the figure), `leg` (up = 0 hip, 1 knee, 2 ankle), `thigh` (same place, but directions turn with the leg, for a hand resting on it).
- Standing: `stance=(half foot distance, toe-out)`, `pelvis=(left, fwd, up)`, `hips`, `spine`, `head` = `(bend fwd, bend left, turn left)`, `heel` = lift in degrees. Feet stay planted.
- Off the feet: `body=(left, fwd, up, bend fwd, side, turn)` puts the middle of the hips anywhere (-90 bend = on the back, 90 = face down, side ±90 = side-lying). `feet`/`footL`/`footR` = `K(ankle, toes point, sole faces, knee points)`.
- `view=dict(az, el, height, target)`: az 0 = from the front, + = toward the figure's left; height = metres shown; target is (left, BACK, up), so for someone on their back, + is toward the head.
- A prop's `at` is (left, FWD, up), the other way round from `target`.
- The `arm` space is exact when every key of that hand uses it. Mixed with `world` keys, give a straight arm a length of about 1.13.
- Alternating moves: write one function of the start time per limb and use it at 0 and half the loop. `examples/bird_dog.py` does this.
- Sizes in metres: hip to knee .417, knee to ankle .421, ankle to sole .069, shoulder to elbow .242, elbow to wrist .256. Standing, the hip joint is .90 up and the shoulder 1.34. The chest is about .13 in front of the shoulders. Thighs are level in a squat with `pelvis` up at about -.47.
- Hands close to the shoulders push the elbows out and back. Raise the hands or move them forward first, and turn the elbow direction only after that.
- `examples/hip_flexor_stretch.py` is a ready half kneel. A planted knee stays still only if the hips travel on an arc round it, which its `hip()` does. It also shows a pelvic tuck: tip `body` back and bend `spine` forward by about twice that. `tucked` in the card checks it.
- Lying moves look as if they float without a mat. `supine.py` has a mat and a start lying flat on the back with the low back down.
- `props`: boxes (chair, wall, mat), rollers and balls. Weights and machines have their own section below.
- `examples/all_fours.py` is a ready start on hands and knees. `prone.py` is a ready face-down start with hands behind the back. `one.py <name> 0,2.5 640` renders single real frames.
- Extra channels, all optional: `upper` = `(bend fwd, bend left, turn left)` for the upper back alone, `glide` = degrees the head slides forward (+) or back (-) without tipping, `breath` = 0 to about 1.5, swells belly and ribs. A prop can carry `move=[(t,(left,fwd,up) offset)]` to slide along the loop.
- `venv/bin/python contact.py <name> t1,t2` prints where the skin and clothes really are in cm (lowest, rearmost, frontmost point per body part). Use it to make hands, head and hips meet the floor, a wall or a roller.
- Palm flips: give a key pose halfway through, or the forearm can turn the long way round. `lint.py` reports that as forearm twist.

## Weights and machines

Start from the example that uses the equipment you need, and change the poses:

    venv/bin/python move.py new shoulder_press standing "Shoulder press" dumbbell_curl

| Equipment | In a pose file | Example |
|---|---|---|
| Dumbbells | `props=dumbbell('hand.L')+dumbbell('hand.R')`, or `dumbbell(at=(left,fwd))` on the floor | `dumbbell_curl` |
| Kettlebell | `kettlebell()` in both hands, `kettlebell('hand.L')` in one, `kettlebell(None,at=(left,fwd))` on the floor | `kettlebell_deadlift` |
| Kettlebell at the chest | `goblet()` | `goblet_squat` |
| Lat pulldown | `lat_pulldown()` | `lat_pulldown` |
| Seated cable row | `cable_row()` | `seated_cable_row` |
| Leg press | `leg_press()` | `leg_press` |
| Chest press | `chest_press()` | `chest_press` |
| Leg extension | `leg_extension()` | `leg_extension` |

- You pose the body, and the equipment follows: a weight stays in the fist, a foot plate stays on the soles, a lever turns with the shin, and the weight stack rises with the cable. So a machine can't drift away from the hands.
- `holding(point, fingers, palm, elbow, space='world')` gives the hand pose that closes round a handle. Use `space='chest'` for something held against the body, so it leans with the trunk. It uses the grip `hold`, which leaves room for one.
- `swing([(t, 0), (t, 1), ...], pose)` runs a pose function along an arc, so a hand on a lever or a foot on a hinge doesn't cut the corner. The examples all use it.
- The figure faces fwd with its hips at `(0, 0, hip)`. Machines take the same `hip` height and `lean` as the pose, so pass both the same numbers.
- Extra checks: something held that goes through the floor or out of the picture, a rigid lever that changes length, and a body held up by nothing but the weights in its hands. Nothing checks that a cable lines up with its handle, or that a dark weight shows against the dark trousers, so look at those yourself.

### Another machine

Build it in your move file. If it turns out well, move it to `equipment.py` and run `share-tools`. Points are `(left, fwd, up)` in metres from the floor under the hips.

| Part | What it makes |
|---|---|
| `seat(hip, lean=0, depth=.42, back=.53, front=.31)` | Seat pad on a post, with a back rest `back` long. `back=0` leaves it out |
| `stack((left, fwd), by, rate, h=1.25)` | Weight stack whose top plates rise `rate` metres for every metre the part `by` travels |
| `handles(hip, out=.27, fwd=.02)` | A grip on each side of the seat |
| `bar(name, A, B, r=.022)` | Round bar or cable from A to B. `('hand.L', (x,y,z))` is an end that goes along. `rigid=True` makes the check say when a lever changes length |
| `box(name, size, at, color, rot)` | Box. `rot` is degrees about (left, fwd, up): + about left tips the front edge down |
| `pad(name, size, at, rot)` | The same, padded |

For example, a pulley cable to a straight bar in both hands, with its stack:

    from equipment import seat, stack, bar, STEEL, WIRE
    props = seat(.50, back=0) + stack((0, 1.1), 'hands', 1.) + [
        dict(kind='roller', name='bar', radius=.0145, length=.5, at=(0,0,0), on='hands', color=STEEL),
        bar('cable', ('hands', (0,0,0)), (0, 1.0, .70), .005, WIRE)]

`python place.py` lists what a prop can go along with, and `cable_row()` in `equipment.py` is a whole machine made this way.

## What it can't do yet

- The body doesn't feel the floor or props, and weight doesn't change how it moves. Nothing squashes or stops on contact, so give every contact a rule and let `lint.py` measure it. Lying hips sit at about 0.10 m and kneeling hips at about 0.50 m, plus the thickness of any pad under the knees.
- Free feet stay flat at the toes, so a tucked-toe kneel or a plank needs a toe bend added.
- The shoulder blade follows the arm by itself. Squeezing or sliding the blades, as at the end of a row, can't be shown yet; `upper` gives a hint of it.
- Side-lying needs `spine` bent up (about 15 side) so the lower shoulder stays above the floor.

## Credits

Body, joints and skin weights: MakeHuman base mesh, CC0 (`base/LICENSE-CC0.md`, from makehumancommunity/makehuman at a8bc2d5). Clothes, hair, posing and motion were made here. No footage of anyone is included.

The poses in `examples/` and `tests/` were made by looking at these:

| Pose | Source |
|---|---|
| `dead_bug`, `bird_dog`, `dumbbell_curl`, `kettlebell_deadlift`, `lat_pulldown`, `leg_press`, `chest_press`, `leg_extension`, `goblet_squat`, `seated_cable_row`, `hip_flexor_stretch` | Listed in their cards |
| `chin_to_forehead` | [dariiasmiles's reel](https://www.instagram.com/reel/Dg3axRnBpsA/) |
| `open_book` | [HSS](https://www.hss.edu/health-library/move-better/posture-workout) |
| `wall_angels`, `doorway_stretch` | [Cleveland Clinic](https://health.clevelandclinic.org/posture-exercises) |
| `upper_back_extension` | [University of Michigan](https://hr.umich.edu/node/74292) |
| `dead_hang`, `wall_slides`, `breathing_90_90`, `side_breathing`, `kneeling_breathing` | live_with_lukas's reels: [1](https://www.instagram.com/reel/De-7fdWo6YD/), [2](https://www.instagram.com/reel/Dd0DA-IIL0J/), [3](https://www.instagram.com/reel/DgfvrZRIHHP/), [4](https://www.instagram.com/reel/Dez93IuI4pO/) |
| `owl_looks_back`, `hold_up_the_sky`, `draw_the_bow`, `separate_heaven_earth`, `hands_hold_the_feet`, `punch_with_angry_eyes`, `bounce_on_the_toes` (Eight Brocades) | [Rosanna Cantavella's video](https://www.youtube.com/watch?v=fJeKRSarg6s) (CC BY) and [Alexander Callegari's photos](https://commons.wikimedia.org/wiki/Category:Baduanjin_qigong) (CC BY-SA 3.0) |
