# Animation generation: where we fall short of vendor clips, and the routes compared

**Date:** 2026-11-11. **Status:** research for an owner decision; nothing was installed, bought or changed in the toolkit.

The owner asked how to bring in-house animation up to the level of the vendor packs (Mixamo for the basics, Grruzam for Wibou), and whether GenRA is still the right tool. This record has two parts: a measurement of our own clips against vendor clips on the same rig, and a comparison of the outside routes. The outside routes are detailed in three slices:

- [Motion models and in-betweeners](2026-11-11-animation-generation-motion-models.md)
- [Video to animation on a known rig](2026-11-11-animation-generation-video-to-rig.md)
- [Assisted keyframing, LLM animators, procedural polish and licences](2026-11-11-animation-generation-assisted-keyframing.md)

## Summary

- **Our takes animate the arms on a body that mostly stays put. Vendor clips move the whole body from the pelvis and the feet.** On the same rig, a vendor attack turns the pelvis 173° and ours 50°; the vendor's stance changes by 1.41 body lengths and ours by 0.39; the vendor's pelvis and spine are never at rest and ours rest for 24% of the clip.
- **The loss happens in the key poses.** The poses we approve are timid next to the vendor's, so no in-betweening method can add what the keys lack. Disney Research and ETH report the same limit in learned models: generated motion is "mostly bound within the convex hull of the input conditions" ([Interactive Generative Motion Editing via Scheduled Inpainting](https://arxiv.org/html/2607.29133v1), appendix C).
- **Overlap is not the difference.** Vendor clips show no more child-trails-parent lag than ours. The October and November flow work reduced stops; the larger gap is how much of the body moves and how far.
- **No outside tool makes cartoony, hand-keyed motion on our rigs.** Every learned motion source found is trained on motion capture and looks like it. NVIDIA says of its own model that it "cannot create cartoon motions".
- **Keep GenRA for what it is alone in doing:** bold key poses on our real rigs, with props, contacts and the Unity return trip. Change what it is asked for: keys built from the feet and pelvis up, with body targets.
- **Trial order:** (1) body-first keys on one attack, free; (2) NVIDIA Kimodo as in-betweener and run-cycle source, free and local; (3) only if those fall short, a month of Cascadeur or the video-to-rig fit.
- **Licence finding:** the Unity Asset Store EULA forbids using store assets "as inputs for artificial intelligence or machine learning model programs" without the publisher's consent. Our style references and this measurement fall under that wording.

## The measured gap

### Method

- **Vendor set:** the 44 hand-made attack clips of the liveliness corpus (`tools/genra/benchmarks/flow-corpus.json`): 30 Grruzam great-sword and katana attacks, 10 Kevin Iglesias attacks and the old Bonk's four. They are retargeted onto Sir Bonk and sampled at 60 Hz as the game plays them (rig pack `bonk-unity-corpus`).
- **Our set, same rig:** the last full take of each of 15 Sir Bonk attack briefs (normals, aerials, Q, R hit, E, F).
- **Our set, roster:** the last full take of 49 one-shot briefs across Sir Bonk, Nyx, Dusty, Manki, FightGuy, Bashie and Wibou.
- **Runs:** Wibou's vendor run against his four rejected takes (rig pack `wibou-unity-loco`), and the other vendor runs against the GenRA runs in the game.
- Distances are in body lengths (hips to head at bind). Angles are world-space ranges over the clip, which saturate at 180°. Values are medians.
- Scripts and data are local and ignored: `tmp/anim-gap-20261111/` (`gap.py`, `gap2.py`, `gap3.py`, `run_gap.py`; side-by-side videos `side-by-side-attack.mp4` and `side-by-side-run.mp4`).

### Attacks on the same rig (Sir Bonk)

| Median per clip | Vendor (44) | Ours (15) | Ours as a share |
|---|---:|---:|---:|
| Pelvis turn | 173° | 50° | 29% |
| Change in stance width (body lengths) | 1.41 | 0.39 | 28% |
| Furthest pelvis-and-spine pose from the start (mean degrees) | 58° | 18° | 30% |
| Foot path, left / right (body lengths) | 5.4 / 4.4 | 2.2 / 1.6 | 39% |
| Pelvis shift sideways / forward (body lengths) | 0.27 / 0.35 | 0.13 / 0.15 | 45% |
| Busiest hand path (body lengths) | 12.1 | 5.5 | 46% |
| Busiest hand peak speed (body lengths per second) | 45 | 22 | 49% |
| Spine winding, chest against pelvis | 116° | 57° | 49% |
| Weapon tip path (body lengths) | 42 | 22 | 52% |
| Chest turn | 180° | 97° | 54% |
| Head travel (body lengths) | 1.15 | 0.76 | 66% |
| Pelvis drop and rise (body lengths) | 0.18 | 0.19 | 106% |
| Ticks with pelvis and spine at rest | 0% | 24% | |
| Clip left after the last real movement | 0% | 16% | |

We already crouch and rise as much as the vendor clips. We turn, step and shift weight a third to a half as much.

### Across the roster

The gap is wider on the other fighters (49 one-shot takes): pelvis turn 19° against 173°, spine winding 34° against 116°, sideways pelvis shift 0.02 body lengths against 0.27, foot path 0.8 to 1.0 against 4.4 to 5.4, and 60% of the main joints moving on a tick against 86%. Nyx's real-form moves turn the pelvis 2° to 9°.

### What does not differ

| Measure (roster set) | Vendor | Ours |
|---|---:|---:|
| Child trails parent along the spine and arms (ticks) | 0.05 | 0.15 |
| Joints speeding up and slowing down together (mean correlation) | 0.45 | 0.48 |
| Body speed, peak over mean | 3.3 | 3.5 |
| Fastest hand, unevenness of speed (Gini) | 0.52 | 0.52 |
| Full-body poses a spline needs per second, within 2° | 43 | 25 |

The shape of the timing is the same. The amount of movement is not. Vendor clips do carry more frame-to-frame detail (43 poses a second against 25), which matters once the poses themselves are right.

The known flow numbers still hold: 0.32 stops per joint per second against 0.86, and 6% frozen joint-ticks against 13%.

### The run

| Wibou run, one cycle | Vendor | Round 1 | Round 2 | Round 3 | Round 4 |
|---|---:|---:|---:|---:|---:|
| Spine lean from vertical | 56° | 30° | 33° | 60° | 22° |
| Hips bob | 13.9 cm | 9.9 | 12.2 | 6.1 | 5.5 |
| Knee bend range | 138° | 134° | 97° | 102° | 67° |
| Foot pitch range | 94° | 51° | 57° | 60° | 54° |
| Foot lift (body lengths) | 1.1 | 1.1 | 0.93 | 0.95 | 0.60 |
| Off-hand elbow range | 78° | 1° | 52° | 14° | 12° |
| Pelvis roll | 0.8° | 1.1° | 6.4° | 5.2° | 7.9° |
| Pelvis yaw | 4° | 20° | 12° | 8° | 12° |
| Hips fore-and-aft | 5.2 cm | 0 | 0 | 0 | 0 |

- Each round fixed the channel the owner named and lost others. Round 3 matched the vendor's lean but kept short knees and a small bob, and the owner read it as crouching.
- The vendor run barely turns or rolls the pelvis and counter-turns the chest 38°. Ours turn and roll the pelvis, which reads as a waddle.
- Eight of our nine runs and walks have no fore-and-aft hip movement at all, and the ninth has 1 cm. Every vendor run has 1.7 to 5.2 cm.
- The owner-approved image sheet for round 4 was itself a moderate run (lean near 22°), and the keys then lost more of its leg extension.

A run is one whole-body pattern. Chasing it one numeric target at a time failed four times.

### Why our keys come out timid

- **The briefs ask for small turns.** Squire's Cut was briefed with a hip turn of 25-35° and a chest turn of 45-60°, with the right toes fixed; the Rising Cut with 20-30° and 40-50°, with the left toes fixed. The authoring model delivered what was asked.
- **The toolkit treats the body as an anchor.** The guide says to keep the actor fixed, pose the spine and head first, and save the foot positions before editing hips or spine. Feet are re-solved onto fixed points afterwards. Stepping or pivoting is never the easy path.
- **Brief targets are about the hand or the weapon.** A take passes when the tip is in the right place, however little the body did to put it there.
- **Every check penalises large motion** (Humanoid limits, wrists, clearances, flips, the 2 cm key lock), and nothing rewards it.
- **Keys are approved from still sheets.** A timid pose looks fine alone. The owner said it per move ("even for a jab like slice this looks too little", Squire's Cut, 2026-10-21), and the fix stayed in that one brief.

### Limits of this measurement

- It shows what differs, and it matches the owner's notes. It does not yet show that bolder keys close the gap. Trial 1 tests that.
- Our set is the last full take per brief, not always the exact clip in the game: some were retimed or cut at export.
- The roster comparison mixes move types. The same-rig table is the fair one: weapon swings against weapon swings.
- Vendor clips are measured in place, as the game plays them. Their foot and pelvis paths include weight that travelled with root motion in the source.

## The outside routes

| Route | What it gives | Fit | Cost | Main risks |
|---|---|---|---|---|
| **GenRA, body-first keys** (ours) | Bold key poses on the real rig, props and contacts included | The only source of cartoon extremes on our rigs | Free; a brief and toolkit change | In-betweens stay procedural; runs stay hard |
| **NVIDIA Kimodo** | Motion between our full-body keys, or from text; runs and transitions with weight | Commercial use allowed; fits 12 GB with the text encoder on the CPU; 30 fps; body only | Free, local | Mocap look; only the keyed frame is guaranteed, so timing can drift; adult proportions; needs gated Llama 3 access |
| **Cascadeur 2026.2** | AI in-betweening between two keys, AutoPhysics, secondary motion, easing; a local MCP server since August 2026 | The only product built around keyframes | €19 a month (Indie, revenue under $100k) | In-betweener trained on about 5 h of mostly walking and running; no documented headless mode; Linux support is Ubuntu only, and its plans page lists Arch as unsupported |
| **Video to rig** (Seedance first and last frame, then Puppeteer's fit) | The motion in a generated video, on our rig | Apache-2.0 code; its default tracker and depth model are non-commercial and need swapping | About $1 to $2 a take, plus setup; may need a rented GPU | 24 fps; fast rotations, blur and off-model drift are the authors' own failure cases; realistic physics |
| **Text-to-motion services** (Uthana, Unity AI, Cartwheel, Meshy) | Motion from a prompt | None accepts our key poses | $0.03 to $0.10 a second | Mocap look; no control over poses |
| **Video mocap services** (Move AI, DeepMotion, Rokoko) | A human skeleton solved from video | Human proportions only | $0.04 to $0.20 a second | No evidence on cartoon or generated footage |
| **Our own polish pass** (cartoon filter, easing, springs) | Anticipation, overshoot and settle on existing curves | Scriptable, deterministic | Free | Cannot add body movement the keys lack |

Ruled out:

- **HY-Motion 1.0:** text only, 24 GB at least, and its licence "does not apply in the European Union, United Kingdom and South Korea" (checked in `License.txt`).
- **Everything on SMPL or SMPL-X** (GVHMR, TRAM, WHAM, PromptHMR): non-commercial body-model licence.
- **UniMate, MoMask++, CondMDI:** non-commercial weights or training data.
- **AnimaX and NVIDIA's Joints, Camera, Action:** no released code. Worth watching: either would put generated motion on our rig in one pass.
- **Tripo and Meshy animation:** preset clips on rigs they made.
- **Physics trackers** (ProtoMotions, MaskedMimic): robotics frameworks whose purpose, physical plausibility, works against snappy attacks.
- **Upstream GenRA:** no commit since 2026-08-15. Its published evidence is a preference over Puppeteer, not over hand-keyed animation. Our toolkit is already past it.

## What upstream GenRA does that we do not

Read on 2026-11-11: the [project page](https://research.macpaw.com/projects/genra), the paper (ECCV 2026 OpenSUN3D workshop) and the code at revision `5f4ffb8`, still the latest.

| Upstream | Ours | Worth taking? |
|---|---|---|
| **Exemplars in the prompt.** Animator-made clips on the same rig, decimated to sparse keys, show the model "joint usage, temporal structure, transform magnitude, and target motion style" | The model can load a reference clip but is never shown a good clip's keys or sizes | **Yes.** Magnitude is our gap. The clips must be ones we may pass to a model: our own approved clips first, vendor clips only with consent |
| **Keys per joint, each at its own times** | Full-body poses on shared ticks, so the body arrives together | **Yes**, for the pelvis, spine and feet leading the arms |
| **Refinement returns sparse keys.** Untouched keys are kept exactly; the dense curve is never resampled | A revision restarts from the previous script or dense clip. One revision moved approved keys 24 cm | **Yes**, for owner notes on one limb or one interval |
| Scale and translation on every joint, for squash and stretch | Rotation, plus hip translation | Later. Humanoid clips carry no bone scale, so each rig needs helper bones |
| A hold key before every change, and slerp with a smoothstep per segment | Catmull-Rom through the keys | No. Both stop the body at every key, which is the fault we removed |
| Local Euler offsets in JSON, no solver | Character-frame poses, IK, Humanoid limits | No. Their limitations section asks for solvers and kinematic tools |

Upstream's evidence for exemplars is qualitative ("greater motion specificity and stylistic consistency than zero-shot"), and nothing in the paper compares against hand-keyed animation.

## Recommendation

**Keep GenRA as the key-pose and rig layer, and stop treating it as the source of motion between keys.**

### Trial 1: body-first keys on one attack (free, about half a day)

- **Move:** Sir Bonk's Squire's Cut. The current take, the vendor bar on the same rig and the owner's earlier note all exist.
- **Change:** build the keys from the ground up. Stance and step or pivot first, then pelvis turn, spine winding and weight over the front foot at contact, then the arms. The brief carries body targets beside the weapon targets: a pelvis turn of 90° or more, a chest turn of 150° or more, a visible stance change, and no rest before the exit hold.
- **Show the owner:** old keys beside new keys from the side and from above, then one motion take on the real prefab beside the current clip.
- **Reading the result:**
  - The owner clearly prefers it: the body targets become brief defaults, and the toolkit gains stance, pivot and weight-shift helpers.
  - The keys look right but the motion between them still reads robotic: in-betweens are the next target, and trial 2 decides how.
  - The keys cannot be made bold without breaking limits or contacts: fix the toolkit's foot handling first.

#### Trial 1 result (run the same day)

The owner on the first keys: "this already looks better". On the take rendered on the real prefab beside the current clip: "much better".

| Whole clip, at game speed | Current | New | Vendor median |
|---|---:|---:|---:|
| Pelvis turn | 59° | 116° | 173° |
| Chest turn | 120° | 180° | 180° |
| Change in stance width (body lengths) | 0.39 | 0.94 | 1.41 |
| Hand peak speed (body lengths per second) | 25 | 39 | 45 |

- **Brief:** `tools/genra/briefs/bonk-sir-g1-squires-cut-body.json`, the same plank path, no vendor reference, authored at twice the game length.
- **Runs:** keys `20261111-143359` ($0.98, 6 minutes), keys pass 2 `20261111-150139` (wider step and torso pitch), motion `20261111-150517` ($0.30). The motion is the toolkit's default flow through the keys; the model's own edits made it worse and it kept the starting take.
- **Lesson:** the first keys met every body target at its floor. A target has to state the wanted value.
- **Clip:** `Assets/Art/Experiments/GenRA/bonk/bonk_sir_g1_squires_cut_body_20261111.anim`, game length, unbound. Render: `artifacts/genra-unity-clips/20261111-151226-render-trial1-squires-cut-body/`.
- **Known flaws:** the plank grazes his bucket on the way home, and he settles almost still after game tick 38.
- **Made default the same day:** the guide's "Body first for attacks" section, the `body-targets` and `fixed-foot` brief lint, the `body:` numbers and warning in `genra check`, and the workflow note. 53 of the 63 grounded attack briefs in `tools/genra/briefs/` carry no body target.

### Trial 2: Kimodo on the run and on the trial 1 keys (free, one to two days)

- **Owner step:** request Hugging Face access to `meta-llama/Meta-Llama-3-8B-Instruct` and create a read token. Installing Kimodo also needs the owner's approval.
- **Run:** one text-only take and one with the approved contact and passing poses as keys, retargeted through Humanoid muscles, in place, at 60 Hz. Compare with the vendor run and round 4 on the real prefab.
- **Attack:** the trial 1 keys as full-body constraints. Check that the keys still land on their ticks and whether any snap survives.
- **Reading the result:** if the run gains weight and the attack goes soft, split the pipeline: Kimodo for loops and locomotion, our keys and procedural layers for attacks. If both go soft, drop learned in-betweening.

#### Trial 2 result (run the same day, without the text encoder)

The saved Hugging Face token has no access to the gated Llama 3 model (HTTP 403), which is what stopped Kimodo in June. Kimodo's own code treats an empty prompt as all-zero text features, so a stub encoder is enough for motion driven by constraints alone. The SOMA-RP-v1 weights from June were already on disk. It loads in 3 seconds, uses 1.2 GB of VRAM and generates 2 seconds of motion in under 3 seconds. Scripts: `tmp/kimodo-trial/` (`kload.py`, `kgen.py`, `krun.py`, and `retarget.py`, which maps our rig to SOMA and back through world rotations; its key round trip is exact).

**Between the approved Squire's Cut keys** (12 full-body keys over 61 frames at 30 fps, three seeds, constraint guidance 2 to 5):

| | Toolkit flow | Kimodo |
|---|---:|---:|
| Key drift on our rig, wind-up to follow-through | 0 cm | 15 to 24 cm (right hand 23 to 31 cm) |
| Pelvis turn | 116° | 92° |
| Chest turn | 180° | 126° |
| Hand peak speed (body lengths per second) | 28 | 14 |
| Foot slide while down, left / right | 0.23 / 0.22 m | 0.37 / 0.42 m |

Kimodo softens the attack: it gives up the keys where they are fast and far apart, halves the hand's peak speed and shrinks the turn. Its optional post-process that pins keys exactly is a compiled module this install does not have. The softening is what its model card predicts ("cannot create cartoon motions").

**A run from a root path alone** (the root must cover 4.5 m/s; asking for 6.5 m/s also gave 4.4): Kimodo runs, with a stride of 16 to 17 frames, close to Wibou's 32 ticks. One cycle, put on Wibou in place with his sword arm kept from round 4:

| Wibou run, one cycle | Vendor | Round 4 | Kimodo |
|---|---:|---:|---:|
| Spine lean | 56° | 22° | 6° |
| Hips bob | 13.9 cm | 5.5 | 4.8 |
| Knee bend range | 138° | 67° | 73° |
| Foot pitch range | 94° | 54° | 90° |
| Hips fore-and-aft | 5.2 cm | 0 | 8.6 |
| Pelvis roll | 0.8° | 7.9° | 10.4° |

It is a believable human jog: the feet roll and the hips move fore and aft, which our takes never had. It is also upright and small, further from the vendor's sprint than round 4 in lean and no better in bob.

**Reading:** drop Kimodo as an in-betweener for attacks. For runs it is a realistic base that would still need the whole stylization (lean, bob, knee lift) painted on top. Not tested: a text prompt (needs the owner's Llama 3 access), the v1.2 weights, and the key-pinning post-process.

#### Example feed, first test (same day)

The owner on the Kimodo result: the attack "was not good especially with sword", the run's "bottom part is nice, the top part is not", "vendor is clearly better. lets feed our current anims". `tools/genra/exemplars.py` now puts up to three matching library clips into every authoring prompt as digests (body numbers and sparse keys per part).

Test: the Squire's Cut plank path with every body number and body target removed from the brief, keys authored once without examples and once with three great-sword digests (`tmp/exemplar-trial/`). Both arms had the guide's new "Body first" section, which states the approved take's scale.

| Keys, wind-up to follow-through | Current clip | No examples | Examples | Hand-set targets |
|---|---:|---:|---:|---:|
| Pelvis turn | 58° | 112° | 110° | 111° |
| Shoulder turn | 93° | 155° | 171° | 176° |
| Spine winding | 54° | 43° | 61° | 70° |
| Change in distance between the feet | 0.24 m | 0.29 | 0.18 | 0.56 |
| Right foot travel, front to back | 0.10 m | 0.05 | 0.06 | 0.41 |
| Head ahead of the hips, range | | 0.19 m | 0.19 | 0.48 |

- One run per arm, so small differences are noise.
- The guide change alone doubled the pelvis turn. The examples added chest turn and spine winding and nothing for the feet, the weight or the lean.
- Only enforced targets moved the feet. The model meets what the check enforces and treats the rest as advice.
- Next step proposed: derive each attack's body targets from its picked examples and enforce them, so no brief needs them written by hand.

#### Example feed with enforced targets: Wibou's run (same day)

The owner: "lets try with wibou's run instead". `exemplars.example_targets` now derives targets from a brief's examples and `run.py` adds them to the check. For a run they come from the first example's gait; for an attack from the examples' body numbers. Two new target kinds carry them: `channel` (a statistic of a named joint curve) and `body` (a body-report number).

Brief `tools/genra/briefs/wibou-run-examples.json`: 409 words and 8 targets of its own (katana, clearances, floor), where round 4's brief had 1,900 words and 56 hand-written targets. The 29 derived targets come from his current run. The vendor run passes all 29; round 4 misses most of them.

| One cycle | Vendor | Round 4 | New take |
|---|---:|---:|---:|
| Trunk lean | 56° | 22° | 50° |
| Hips bob | 13.9 cm | 5.5 | 14.3 |
| Knee bend range | 138° | 67° | 145° |
| Foot pitch range | 94° | 54° | 83° |
| Off-arm elbow range | 78° | 12° | 64° |
| Hips fore-and-aft | 5.2 cm | 0 | 4.0 |
| Pelvis roll | 0.8° | 7.9° | 0° |

- **Keys** (`20261111-161108`, 5 minutes): already a sprint. The owner: "this is bgetter. from the game camera its good, from side camera meh. his feets are going a bit crazy, and his torso is rotating too much".
- **Both notes were measurable and both were my targets' fault.** The feet rolled 148° against the example's 94° because the derived targets were floors, and a floor reads as "more is fine": they are bands now. The torso twisted 67° about the trunk while the from-above measure read 14°, so the first direction asked for more: `curves.channels` now has "Chest twist about the trunk", which reads correctly on a leaning body.
- **Motion** (`20261111-162217`, 9 minutes, $1.87): passes every target. It is not a copy: its joints sit a mean 40 cm from the vendor run's at the best phase, further than round 4's 36 cm.
- **Clip:** `Assets/Art/Experiments/GenRA/wibou/wibou_run_examples_20261111.anim`, unbound. Render beside the current run: `artifacts/genra-unity-clips/20261111-163302-render-wibou-run-examples/`.
- **My read of the render:** far closer than any earlier round, and still behind the vendor run from the side: he sits lower over bent knees where the vendor's stride flies, and he carries the katana low.
- **The owner's verdict:** "its like a half way crouch with very high steps. like a silly walk tbh. not sure if this is the right direction".

What the owner saw is measurable, and none of the 29 targets measured it (`tmp/exemplar-trial/shape.py`):

| One cycle | Vendor | New take |
|---|---:|---:|
| Foot against its hip joint, furthest behind | 80 cm | 53 cm |
| Foot against its hip joint, furthest ahead | 6 cm | 60 cm |
| Knee against its hip joint, highest | 19 cm below | 6 cm above |
| Trunk and thigh, straightest | 179° | 155° |
| Trunk and thigh, most folded | 64° | 33° |

- The vendor's legs work behind the body: the foot lands under the hip and drives back until trunk and leg make one line. The new take keeps a jogger's leg cycle, centred under the hips and reaching ahead, under a 50° lean, so he folds at the waist and lifts his knees past his hips.
- **Every target was a range of one channel. A pose is how the channels line up at the same tick, and ranges do not carry that.** The same amounts of lean, knee bend and foot roll make a sprint or a silly walk.
- Three more targets (foot never far ahead of the hip, trunk and rear leg in one line at push-off, knee below the hip) would fix this flaw. Each round so far has exposed the next thing the numbers missed, and the end of that road is the clip we already own.
- **Reading:** example-derived targets set amounts cheaply and do not set the pose. For a move we hold a good clip of, authoring from nothing toward that clip is the wrong direction. The untested alternative is to start from the clip itself (its sparse keys on the target rig as the first result) and have the model change only what the brief names.

#### The same run, directed pose by pose (same day)

The owner: "i'm curious if the issue is it not simply that we're lacking direction ourselves". The prompt of the take above gave one sentence about the run itself, all of it sizes, and asked for "feet rolling heel to toe", which is a walk's mechanics. Rounds 1 to 4 had up to 1,900 words and described a textbook sprint (knee to hip height, foot landing ahead of the hips) that the vendor run does not do.

Brief `tools/genra/briefs/wibou-run-directed.json`: the same 29 derived targets and no new ones, 1,179 words that describe each beat as measured on the vendor run (`tmp/exemplar-trial/phases.py`), and a strip of the vendor run's poses as a third image. The example tables now give a loop's feet and knees against the hip joints. Three clearance targets were loosened because the vendor run itself misses them: its arms ride 1 to 2 mm from the body.

| One cycle | Vendor | Example-fed take | Directed take |
|---|---:|---:|---:|
| Foot against its hip joint, furthest behind | 80 cm | 53 cm | 80 cm |
| Foot against its hip joint, furthest ahead | 6 cm | 60 cm | 6 cm |
| Knee against its hip joint, highest | 19 cm below | 6 cm above | 23 cm below |
| Trunk and thigh, straightest | 179° | 155° | 172° |
| Hips over the floor | 87 to 101 cm | 97 to 111 cm | 87 to 103 cm |
| Sword fist against the hips | 30 cm behind, 22 right, 35 above | 24 ahead, 56 right, 20 below | 38 behind, 17 right, 37 above |
| Mean joint distance to the vendor run | 0 | 40 cm | 14 cm |

- **Keys** (`20261111-193208`, 6 minutes, $0.92): the legs were right at once, with no target on them. Direction alone did it.
- **Motion** (`20261111-193914`, 7 minutes, cost not reported): stopped on a plateau with one target failing, the free forearm touching the coat at tick 23 (0 mm, wanted 1 mm). Toes on the floor through the stance, hips at the vendor's height.
- **Clip:** `Assets/Art/Experiments/GenRA/wibou/wibou_run_directed_20261111.anim`, unbound. Render beside the current run: `artifacts/genra-unity-clips/20261111-194724-render-wibou-run-directed/`.
- **The owner on that take:** "at least it looks good. the feets are fucked though, i think we overcorrected with that then don't rotate with leg". Measured: each foot held its angle to the floor while the shin swung round it, so the ankle closed to 7 degrees against the shin (the vendor's never closes past 72). The cause was the earlier fix for "feet going crazy": bands on the foot's pitch in the world, which a foot posed against the floor meets. `curves.channels` now has an ankle angle (foot against shin) and the derived targets hold that in place of world pitch. Revision `20261111-195226` (4 minutes, $0.82) passes: ankle 85 to 160 degrees (vendor 72 to 166), legs unchanged. Clip `wibou_run_directed_r2_20261111.anim`, render `artifacts/genra-unity-clips/20261111-195654-render-wibou-run-directed-r2/`.
- **The owner on the revision:** "this one looks good. close copy of original".
- **A target must measure a part against the part that carries it.** A foot against the floor, a chest from above on a leaning trunk and a foot against its first tick each passed while the pose was wrong.
- **Reading:** the owner's guess holds. The model reaches the vendor run's poses when the direction describes them, and no number of size targets replaces that. Directed this closely from one clip, the take is a near copy (14 cm), so it proves the method and is not a reason to replace the run. What transfers is the way of directing: measure a reference at pose level, then describe each beat as parts against each other.

#### Does the system know a good take from a bad one? (same day)

The owner: "my worry is that our system doesn't understand when it's good or not. we got there by copying something, what if i want to make another run".

Test: the toolkit's reviewer (`review.py`, Opus 5.5 at high effort) on three of the day's takes, blind: a neutral brief with no pose direction (`tmp/exemplar-trial/brief-judge.json`), no example targets and no style reference. Reviews are under `artifacts/genra-reviews/20261111-20*-judge-*`.

| Take | The owner | The reviewer |
|---|---|---|
| Example-fed (`162217`) | "a half way crouch with very high steps. like a silly walk" | Revise. "good leg mechanics: heel strike, stance compression, a near-straight push-off"; fix the locked katana "and this run is at the roster's level" |
| Directed, first motion (`193914`) | "the feets are fucked... they don't rotate with leg" | Revise, for arm clearances. "the ankle pitch is good" |
| Directed, feet fixed (`195226`) | "this one looks good" | Revise, for arm clearances, a level pelvis and unbent toes |

- The reviewer gave the same verdict and nearly the same list to all three. It did not see either flaw the owner saw at once, and it praised the legs of the silly walk.
- What it sends the good take back for, the finished vendor run also does: arms within millimetres of the body, a pelvis that rolls under 1 degree. Its notes come from our rules of thumb and the check report, not from the picture.
- So the worry holds. Every take the owner rejected today had passed its checks, and the reviewer cannot separate them either. Judgment sits in the owner's eye and in a reference; the system has neither on its own.
- **Reading:** the system can measure "is this like the reference the owner picked" (pose table, joint distance) and cannot answer "is this good". So the owner's judgment belongs before authoring, on the reference: a clip or a video of the move wanted, approved first. A new run then needs a reference of that run, from a clip library, from a video measured into a pose table (not built), or from a held clip plus named departures (not tested).

#### One sentence to a move: Wibou's forward slash (2026-11-12)

The owner: "for next animations of characters i wont have concrete reference. how do i say 'make an animation for wibou doing a forward slash' and get a good result". The trial ran that sentence with no other input from him.

What the system did, in order:

1. **Chose the nearest finished clip.** `python -m genra.exemplars catalogue sword` prints one line per sword attack. His three ground attacks are all overhead or rising cuts, so a level cut is new to his kit; his ground attack 1 is the nearest body.
2. **Measured it on his own body.** The katana set in pack `bonk-unity-corpus` sits on Sir Bonk's short legs, where its wide stance floats the feet 30 to 50 cm, so the three ground attacks were built into a pack on Wibou (`wibou-unity-ground`, references `g1` to `g3`). `python -m genra.exemplars poses wibou-g1 --ticks=... --strip=...` gave each beat as parts against each other and a pose strip.
3. **Wrote the brief from the table** (`tools/genra/briefs/wibou-forward-slash.json`, 1,300 words, 23 targets): body beats borrowed from `g1` (coil 68 degrees, a 26 cm drop into a 1.35 m lunge, rear leg straight, pelvis through 190 degrees), and a blade path of the move's own (level, right to left at chest height, never above the shoulders).
4. **Keys** (`20261112-120659`, 6 minutes, $1.26): pass.
5. **Motion.** The toolkit's flow through the keys with no model call (`run.py BRIEF --keys RUN --dry-run` writes `initial-result.json`) moved well and failed six checks between keys: both feet 6 to 9 cm under the floor, the tip 34 cm under it in the recovery. One model pass on those (`20261112-121401`, 2 minutes, $0.49): pass.
6. **Render** on the real prefab beside `g1`: `artifacts/genra-unity-clips/20261112-121641-render-wibou-forward-slash/`. Clip `Assets/Art/Experiments/GenRA/wibou/wibou_forward_slash_20261112.anim`, unbound.

| | New slash | His ground attack 1 |
|---|---:|---:|
| Pelvis coil in the wind-up | 68° | 68° |
| Pelvis turn over the move | 189° | 188° |
| Legs and hips, mean distance to `g1` | 4.6 cm | 0 |
| Arms and katana, mean distance to `g1` | 39.6 cm | 0 |

- **The lower body is `g1`'s, within 5 cm.** The brief let the animator load `g1`, and it took the legs and hips whole. The arms and the blade are new. So the take is a new cut on a borrowed body, which is what the brief asked for and is the honest description of this route.
- Machine time was about 10 minutes and $1.75. Choosing, measuring and writing the brief took the agent about 25 minutes by hand; that is the part to turn into a procedure.
- The beat finder is rough (it took a recovery flick for the contact on one clip); ticks were named by hand.
- **The owner's verdict:** "it reads as the same animation with less polish. wasn't that the point?" The trial fails: he asked for a new move and got his ground attack 1 with a plainer arm.

With the legs equal, the difference is isolated in what the animator authored itself (`tmp/slash-trial/polish.py`):

| Over the clip | His ground attack 1 | New slash |
|---|---:|---:|
| Katana tip path | 42.6 m | 24.4 m |
| Tip peak speed | 93 m/s | 73 m/s |
| Ticks with the tip above half its peak speed | 23 | 11 |
| Tip peak acceleration | 3,221 m/s² | 1,359 m/s² |
| Sword arm, rotation travelled per joint | 694° | 495° |
| Off arm, rotation travelled per joint | 495° | 349° |
| Hips path | 124 cm | 89 cm |
| Child joint against its parent | 0.9 ticks apart | in unison |

- The part the animator authored is small and plain again: the blade travels 57% as far, snaps at 42% of the acceleration and is fast for half as long. This is the day-one finding one level up. On day one the body stood still under a moving arm; with the body borrowed, the arm and blade are the timid part.
- **Conclusion of the two days.** Directed from a finished clip, GenRA reproduces the clip and adds nothing. Whatever it authors itself comes out below a finished clip, and neither the checks nor the reviewer notice. It does not yet make a new move at vendor level from a sentence. What it does make is the body-first level of the Squire's Cut: better than our earlier clips, under the vendor's.

### Trial 3, only if needed

- **Cascadeur Indie for a month:** take two attacks through Inbetweening, AutoPhysics and Secondary Motion by hand, then test whether its MCP server can drive those steps for an agent.
- **Video to rig:** two or three Seedance takes that start and end on our renders of approved keys, fitted with Puppeteer's animation stage using TAPNext and Video Depth Anything Small.

Neither is first: both pull toward realistic motion, and both cost more setup than trials 1 and 2.

### Smaller changes worth making either way

- Add a body report to the checks: pelvis turn, spine winding, stance change, rest share and dead tail, as warnings.
- Show a top view on the keys board. Rotation does not read from the side.
- Keep the body moving through the recovery. A plain recovery is not a still one.

## Licence note

The Unity Asset Store EULA (last updated 2024-12-04), section 2.2.1.1(g), says the end user may not use assets "for purposes such as training an artificial intelligence or machine learning model without the express consent from the Provider and/or Unity", and extends this to using assets "for data sets, in the creation process, or as inputs for artificial intelligence or machine learning model programs, whether for commercial or non-commercial purposes".

What that touches here:

- **References in rig packs.** Rig packs carry vendor clips as entry, exit and style references for the authoring model and the director: `oldrun` and `swordrun` in Sir Bonk's pack, and the vendor idle that most of a vendor-animated fighter's moves start from.
- **This measurement.** A script measured the retargeted vendor clips, and the model writing this record read the numbers and two rendered filmstrips.
- **A learned in-betweener trained on vendor clips** (Animaj's method, MotionMaker's bring-your-own-data) is out without consent.

Options for the owner: ask the publishers (Grruzam first) for written consent to use the clips as references, or stop passing vendor clips to models and state the body targets from our own approved clips. Consent is the cleaner path while any fighter still starts its moves from a vendor idle. Shipping and modifying the clips inside the game is allowed either way. Mixamo's terms ban training and stand-alone redistribution; whether a clip may be shown to a model once as reference is unclear there. Details and the quoted clauses are in the [assisted keyframing slice](2026-11-11-animation-generation-assisted-keyframing.md#6-licences-primary-texts).

This is a plain reading of the text, not legal advice.
