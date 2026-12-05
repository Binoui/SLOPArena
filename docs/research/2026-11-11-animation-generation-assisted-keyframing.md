# Animation generation: assisted keyframing, LLM animation, procedural polish, licences

Research slice (2026-11-11) for the decision "keep improving the in-house GenRA-style pipeline or change approach". The scope here is assisted-keyframing tools, LLM-driven animation, physics and procedural polish, and asset licences. Read-only web research: nothing was installed, bought or run.

Labels: [vendor] = the vendor's own claim, not independently shown; [unverified] = I looked and could not confirm it from a primary page; [interpretation] = my reading of a legal or technical text, not legal advice.

## Summary

- **Nothing on the market takes our key poses on our stylized rigs and returns hand-keyed-quality in-betweens from the command line.** Every learned in-betweener found (Cascadeur, MotionMaker, Unity, StraySpark, Motorica) is trained mostly on realistic human mocap and pulls motion toward realism, which the owner has rejected.
- **Cascadeur 2026.2 is the only close fit.** It has AI Inbetweening, AutoPhysics, Secondary Motion, Easing, a Tween Machine, a Python API, and (since August 2026) a local MCP server. The catches: the in-betweener was trained on about 5 h of mostly locomotion mocap plus Nekki's own game clips. The Python API is documented mainly for rigging. Headless or batch running is undocumented. Linux is officially Ubuntu 20.04–22.04 only. Indie (€19/month, or €8/month billed yearly) requires revenue under $100k.
- **Maya MotionMaker, the Unity AI Animation Generator, Higgsfield for Blender, StraySpark Inbetween and Motorica do not fit.** Each fails on one or more of: locomotion only, text or video input instead of key poses, Windows or cloud only, or no scripting.
- **Physics trackers (ProtoMotions 3, MaskedMimic, PHC) are robotics and mocap research frameworks.** They need a per-character RL setup, and their whole purpose is to make motion physically plausible, which works against exaggerated 0.3 s cartoon attacks.
- **No published LLM-animation system shows parity with hand-keyed animation.** GenRA's own evidence is a 74.5% preference over Puppeteer, an automatic baseline. Recent benchmarks find vision models weak at judging fine-grained human motion, which matches our ~50% reviewer agreement.
- **The cheap, scriptable win is in our own Python layer.** Two published, simple methods target exactly the "stops pose to pose, no overlap" complaint: the cartoon animation filter (Wang et al. 2006, a few dozen lines of NumPy) and lag-plus-spring overlap on child chains. A proper easing and spacing model is a third.
- **Licences:** Unity Asset Store clips may be modified and shipped embedded in the game. They may **not** be used to train a model, or "as inputs for artificial intelligence or machine learning model programs", without the publisher's consent. They may not be redistributed raw in a mod kit. Mixamo is the same, except that Adobe's text bans training but does not expressly ban use as inference input.
- **What I would trial first:**
  1. A one-week in-house "polish pass": cartoon filter, chain lag and springs, easing and spacing, applied on top of today's keys. It costs nothing, stays scriptable and deterministic, and directly targets the defect.
  2. In parallel, one month of Cascadeur Indie. The owner and an agent take two existing attacks through Inbetweening, AutoPhysics and Secondary Motion, then test whether the MCP server or Python API can drive those steps. That decides whether Cascadeur can become a batch stage or stays a hand tool.

## 1. Cascadeur (current: 2026.2.x)

### Version and features that turn sparse keys into motion

The current line is 2026.2, publicly released around 4–6 August 2026, with point releases up to 2026.2.3 listed in the release notes index [source: https://digitalproduction.com/2026/08/03/cascadeur-2026-2-adds-animation-layers/; https://cascadeur.com/help/category/312]. 2026.1 shipped around April 2026 [source: https://cascadeur.com/blog/view/cascadeur-2026-1-new-renderer-ue-live-link].

| Feature | What it does (from Cascadeur docs) | Relevance to us |
|---|---|---|
| AI Inbetweening | Generates animation on a timeline interval "based on the poses stored in the interval's keyframes". It needs at least two keys, and the nearest keys may be at most 120 frames apart. Since 2025.3 it is an interpolation type ("AI" button) [source: https://cascadeur.com/help/category/278]. 2026.2 retrained it on "larger datasets" [vendor; source: https://cascadeur.com/blog/view/cascadeur-2026-2-animation-layers-easing-new-languages] | Directly our use case, but see the training-data caveat below |
| AutoPhysics | Suggests "a physically accurate version" as a ghost, which you then snap onto the animation. Frames are coloured green (sound), red (no physical solution) or blue (needs a recalculation). Priority Frame keeps a pose intact, and Keep global rotation/translation (0–100) limit drift [source: https://cascadeur.com/help/tools/physics_tools/autophysics] | Adds weight and ballistic arcs; may soften poses we chose on purpose |
| Fulcrum points, ballistic trajectories | The AutoPhysics timeline marks intervals with no fulcrum as ballistic (orange) and those with few or many fulcrums as weak or strong [source: same page; https://cascadeur.com/help/category/44] | Useful for jumps and aerials |
| Secondary Motion | An AutoPhysics option that makes motion "more smooth and accentuated". It is snapped on via "Snap with additional motion" and has per-controller settings. The docs warn it amplifies itself if applied twice [source: https://cascadeur.com/help/category/195] | This is the overlap and follow-through we lack |
| Easing (2026.2) | Changes frame spacing within an interval without changing the path [source: 2026.2 blog above] | Spacing control |
| Tween Machine | Breakdown tool ("TweenMachine.Tween machine", "Attract to interpolation position") [source: https://cascadeur.com/help/category/301] | Breakdowns |
| Motion Generation (ex Root Motion, 2026.1) | Generative tool that creates animation from a trajectory, given at least a start and an end key [source: https://cascadeur.com/help/category/312]. The 2026.1 blog describes it as diffusion-based motion style transfer from a reference clip [source: 2026.1 blog above] | The two descriptions conflict [unverified which is current]. Feeding vendor clips as reference has licence issues (§6) |
| Animation Unbaking | Turns dense keys into fewer keys with automatic interpolation; non-AI [source: https://cascadeur.com/help/category/221; https://cascadeur.com/help/category/285] | Could import our baked clips for editing |
| Video Mocap | Listed as an AI tool [source: https://cascadeur.com/help/category/285] | Realistic look; low fit |
| Collision Penetration Cleaning | Removes intersections; since 2026.2 it accounts for fulcrums and is on by default in AutoPhysics with ground or kinematic colliders [source: 2026.2 blog] | Useful for sword-through-body issues |
| Point constraints in AutoPhysics (2026.1) | Props stay attached to a hand during AutoPhysics and Ragdoll [source: 2026.1 blog] | Needed for the two-handed sword, plank and shell |

**Quality evidence and limits.**
- Founder Eugene Dyabin (December 2025) said the in-betweener was trained on "about five hours of motion" from Xsens suits, "most of it is walking and running", plus animations from Shadow Fight 3, Shadow Fight 4 and Spine. He said it "works best with locomotion", and that action moves need action poses as input [source: https://80.lv/articles/cascadeur-talks-inbetweening-ethical-ai-training-the-future-of-the-ai-vs-anti-ai-debate].
- The help docs say the in-betweener's output "is not always physically accurate" and that it works only for humanoids [source: https://cascadeur.com/help/category/278, as quoted in search results; I could not read the Limitations section in full, so treat this as unverified].
- I found **no independent evaluation** of Cascadeur in-betweening on fighting or action clips. The only evidence is vendor tutorials and indie spotlights. A realistic-mocap training set suggests output closer to Shadow Fight than to cartoony snap [interpretation].

### Automation

- **Python API.** In-app, via the `csc` module. Cascadeur describes its coverage as "somewhat uneven": about 20,000 lines, focused "mainly on rig generation and rigging tool implementation" [source: https://cascadeur.com/help/category/215]. A Tools Manager can run animation tools by name, and there is a long list of action IDs that includes `AutoPhysicsTool.Snap to Auto Physics`, `Scene.Inbetween interpolation switcher`, `TweenMachine.Tween machine`, `View.MotionGeneration_Run`, and FBX import and export (`File.Import.Animation.Fbx...`, `File.Export.Animation.Fbx...`) [source: https://cascadeur.com/help/category/301]. So the steps we need appear callable from inside the app. **No action ID for Secondary Motion is listed.**
- 2026.2 added PySide/QML custom UI and Python stub files [source: 2026.2 blog]. Digital Production notes that the stubs "do not expand API coverage" [source: https://digitalproduction.com/2026/08/03/cascadeur-2026-2-adds-animation-layers/].
- **Headless, CLI or batch:** not documented anywhere I found [unverified; assume it needs a running GUI session].
- **MCP:** 2026.2 added a local MCP server, started and stopped from Scripts → MCP, which writes its connection details to the Event log [source: https://cascadeur.com/help/category/320]. Its transport, exposed tools and security model are unpublished [source: Digital Production above]. With the server, an agent could drive a GUI session that a person has opened. That is the best automation story among the commercial tools, but it is unproven.

### Formats, rigs, platform

- **Export:** Indie, Pro and Teams export CASC, FBX, DAE, USD and glTF. Free exports CASC only, limited to 300 frames and 120 joints per scene [source: https://cascadeur.com/plans].
- **Mixamo rigs:** documented path: import the FBX, then build the rig with the Quick Rigging Tool from a Cascadeur-to-Mixamo joint mapping table [source: https://cascadeur.com/help/getting_started/import_fbxdae/using_mixamo_rig_in_cascadeur]. The page does not cover fingers, tails or props [unverified]. Quick Rigging templates for Auto Rig Pro and meshy.ai arrived in 2026.1 [source: https://cascadeur.com/help/category/312]. A 120-joint cap applies only to Free; our 60–70-joint rigs plus tails fit under it anyway.
- **Linux:** "officially supported only on Ubuntu 20.04 – 22.04.1". Other distributions, including Ubuntu derivatives, are unsupported, though the docs give workarounds (`QT_QPA_PLATFORM=xcb`, missing-library hints). It ships as an archive, not an AppImage [source: https://cascadeur.com/help/installation/ubuntu; https://cascadeur.com/plans]. CachyOS is unsupported but may run [unverified].

### Pricing and licence

| Plan | Price | Commercial use |
|---|---|---|
| Free | €0 | "Only non-commercial use", CASC export only |
| Indie | €19/month or €8/month billed yearly ($19 / $96 per the FAQ) | Revenue or funding under $100k per year |
| Pro | €49/month or €33/month billed yearly | "Commercial use with no limits" |
| Teams | €49 per seat per month | Unlimited |

[source: https://cascadeur.com/plans]. Yearly Indie and Pro licences become perpetual builds after the minimum term [source: search snippet of https://cascadeur.com/ru/education; unverified on an English page].

## 2. Other assisted-keyframing and AI animation tools

| Tool | State, Nov 2026 | Takes our key poses? | Scriptable? | Verdict |
|---|---|---|---|---|
| **Maya MotionMaker** | Shipped free in Maya 2026.1 (June 2025). "Bring your own data" training on your own mocap or hand-keyed motion was announced July 2026 [source: https://blogs.autodesk.com/media-and-entertainment/motionmaker-bring-your-own-data-amplifies-stylized-animation/; https://digitalproduction.com/2026/07/24/maya-2027-2-trains-motionmaker/] | Partly. It generates "from a motion path or set of keyframes" and can "continue an animation that was started manually", but only on Autodesk's standard characters, then retargets. Biped motion is walk, run and jump; attacks are "under consideration" [source: https://blogs.autodesk.com/media-and-entertainment/2025/10/15/ai-powered-motionmaker-for-animation-your-top-questions-answered/] | A `motionMaker` command is mentioned [source: Digital Production above]; Python coverage unverified | No: no attacks, needs a Maya licence and retargeting. Bring-your-own-data needs a hand-keyed corpus we do not own |
| **Unity AI Animation Generator** (Unity 6.2+) | Text to Motion and Video to Motion write a `.anim` with Duration and seed controls [source: https://docs.unity3d.com/Packages/com.unity.ai.assistant@2.6/manual/Animation/animation-create.html] | No key-pose input documented | No scripting API documented | No: generic realistic motion, prompt-only |
| **Unity Animation Rigging** | Runtime constraints; Damped Transform damps position and rotation from a source [source: https://docs.unity3d.com/Packages/com.unity.animation.rigging@1.3/manual/constraints/DampedTransform.html] | n/a (adds follow-through at runtime) | Yes (components) | Possible runtime overlap for tails and cloth (visual only); baking it into clips is undocumented on that page |
| **Higgsfield for Blender** | Released September 2026, Blender 5.1+, Windows and macOS, cloud credits; returns a weighted rig with keyframes [source: https://digitalproduction.com/2026/09/23/higgsfield-brings-ai-generation-into-blender-oh-goodey/] | Input not stated; not described as in-betweening user keys | Blender add-on; no Linux | No |
| **StraySpark Inbetween** | Windows app, 0.14.0 dated 30 Oct 2026, on sale 2 Nov 2026. Local AI fills 0.4–2.5 s gaps "through your keys" on humanoids; macOS and Linux "in 2027" [source: https://www.strayspark.studio/blog/ai-inbetweening-on-your-own-pc] | Yes, the closest concept to ours [vendor] | No CLI mentioned | Not now (Windows only, new, numbers are the vendor's own) |
| **Motorica** | Seed-funded; turns root-motion paths into full-body FBX; pricing on request [source: search snippets of directories and https://www.gamedeveloper.com/business/genai-animation-startup-motorica-raises-5-million-pounds-in-investment; I found no primary product docs] | No (paths, locomotion) | Unverified | No |
| **Animaj AIS in-betweener** (SIGGRAPH 2026) | Open source, Apache-2.0, repo pushed 2026-10-07. Trained "in ~2 hours on a RTX 4070". Maya plugin; learns breakdowns and interpolation per character from production rig-controller data (Pocoyo) [source: https://github.com/animaj-lab/mib-ais; https://arxiv.org/abs/2605.02742; https://www.animaj.com/post/inside-animajs-siggraph-2026-paper-anton-rael-on-ai-motion-in-betweening] | Yes: built for stylized keyframe animation, the closest match in kind | Python, CLI scripts | Interesting but blocked on data. It needs a corpus of finished hand-keyed clips per character, and vendor clips cannot legally be that corpus (§6). Reported gain: a "3.5x speedup" for animators, not autonomous quality |
| **Blender MCP servers** | Official Blender Lab MCP: Blender 5.1+, add-on 1.0.3, "will execute LLM generated code in Blender without any guards" [source: https://www.blender.org/lab/mcp-server/]. Community `ahujasid/mcp-for-blender`: MIT, last push 2026-11-04 [source: GitHub API] | n/a | Yes | No quality gain: they expose the same Python API our agents already use through headless Blender |
| **Blender spring and jiggle add-ons** | Wiggle 2 original last pushed April 2024 (GPL-3.0) [source: GitHub API, https://github.com/shteeve3d/blender-wiggle-2]; Blender 5 forks "Wiggle Bones" (with a Bake Wiggle tool) and a Wiggle 2 maintenance fork exist [source: https://extensions.blender.org/add-ons/wiggle-bones/; https://extensions.blender.org/add-ons/wiggle-2/]; Spring Bones breaks on 5.0 (fork exists); SpringFX is paid, baking via layered actions [source: https://superhivemarket.com/products/springfx/docs] | n/a (post-pass on tails and cloth) | Bake is scriptable through bpy [interpretation] | Usable for tails and cloth chains, but a 30-line damped spring in our own toolkit is simpler and deterministic |

## 3. LLMs and agents that author skeletal animation

**MacPaw GenRA.**
- Paper published 2026-09-03 at the 7th OpenSUN3D workshop (ECCV 2026). A multimodal LLM gets the rig hierarchy, multiview renders, instructions and optional demonstrations, and predicts sparse joint keyframes that are "converted into smooth animation curves" [source: https://research.macpaw.com/publications/genra.md].
- Evaluation: 1,080 blind judgments on 40 assets, a 74.5% tie-aware preference over **Puppeteer**, plus 83% lower median time and 84% lower cost. **No comparison against hand-keyed animation, and no limitations section** [source: same].
- Puppeteer, the baseline, animates by rendering the rigged mesh, generating a text-to-video clip and fitting the skeleton to it [source: https://arxiv.org/html/2508.10898v1]. Beating it says nothing about vendor-pack quality.
- Code: `MacPaw/GenRA`. Created 2026-08-12, last commit 2026-08-15 ("Publishing GenRA code and project page"), no releases. The only activity since is an automated Wiz scan issue on 2026-10-21. Licence: a "Commons Clause" condition on top of a base licence. OpenAI Responses API only, USD in and out, no critic or review loop in the README [source: GitHub API and https://github.com/MacPaw/GenRA]. **Nothing new since October 2026.** Our own toolkit is already past it: real rigs, IK, Humanoid output, procedural interpolation.

**Related agent work, 2026.**
- *ArtiMo* (arXiv 2608.20699, Aug 2026) renders articulated-object animations into "compact keyframes and motion cues" for a VLM critic that diagnoses errors, with up to three critic and actor rounds. It is about articulated objects (URDF), not characters. The abstract gives no number for what the critic loop adds [source: https://arxiv.org/abs/2608.20699].
- *Cutscene Agent* (arXiv 2604.25318) uses vision subagents that review rendered frames [source: search result https://arxiv.org/html/2604.25318; not read in full].

**LLM planning plus a learned motion prior.**
- *Iterative Motion Editing with Natural Language* turns instructions into edit operations through an LLM, then runs diffusion keyframe interpolation [source: https://ar5iv.labs.arxiv.org/html/2312.11538].
- *CondMDI*, *ActionPlan* (arXiv 2603.13500) and a CVPR 2026 multi-level keyframe diffusion model do keyframe- and text-conditioned in-betweening [source: https://arxiv.org/html/2603.13500; https://cvpr.thecvf.com/virtual/2026/poster/38659].
- These target SMPL-style human bodies trained on mocap datasets [interpretation from the field; I did not check each paper's dataset]. They would add realism, not cartoon snap.
- *Scalable Motion In-betweening via Diffusion and Physics-Based Character Adaptation* (single-author arXiv preprint, April 2025) claims "style-consistent" results on stylized characters. No venue, and no confirmed code [source: https://arxiv.org/abs/2504.09413].

**Do video-watching critics work?** The evidence is against trusting them for motion detail.
- TAG-Bench reports that "directly using raw video inputs proved unreliable, as MLLMs often fail to capture fine-grained temporal details in human motion", and calls MLLMs "appearance-biased" [source: https://arxiv.org/pdf/2512.01803].
- Animation2Code finds that human agreement itself is lower on temporal judgments (0.73 vs 0.81), and that task metrics beat VLM-as-a-judge [source: https://arxiv.org/pdf/2606.28593].
- HuM-Eval pairs a VLM for global quality with pose and 3D-stability checks for detail [source: https://www.alphaxiv.org/abs/2604.25361].
- I found **no study measuring VLM agreement with animators on character animation quality**. Our ~50% benchmark agreement is consistent with these papers.

**What measurably helped, by the papers' own evidence:**
1. Few-shot demonstrations on the same rig (GenRA's design).
2. Critic loops on rendered output, but only shown for coarse errors such as direction, magnitude and causality (ArtiMo), not for timing feel.
3. Learned priors for breakdowns and interpolation trained on the *same character's* hand-keyed data (Animaj AIS).

Nothing found closes the gap to hand-keyed vendor motion autonomously.

## 4. Physics-based refinement

| Project | State | Fit |
|---|---|---|
| **ProtoMotions 3** (NVIDIA) | v3.3 released 2026-11-10, Apache-2.0. Backends: Newton 1.0, IsaacLab 3.0, IsaacGym, MuJoCo. The October 2026 news is the Metatron policy for the **Unitree G1 robot** and a major refactor [source: https://github.com/NVlabs/ProtoMotions, GitHub API] | Active and mature, but aimed at simulated humans and robots trained on mocap. Using it means building a physics body per fighter (tails, props) and training tracking policies. It produces plausible, not exaggerated, motion |
| **MaskedMimic** | SIGGRAPH Asia 2024; one controller completes motion from partial goals such as masked keyframes or text [source: https://research.nvidia.com/labs/par/maskedmimic/]. Integrated into ProtoMotions [source: ProtoMotions README] | Same caveats; trained on human mocap |
| **PHC** | Last push 2025-08-21, licence not asserted (NOASSERTION) [source: GitHub API, ZhengyiLuo/PHC] | Superseded by ProtoMotions; mocap imitation |
| **DeepMimic / AMP lineage** | DeepMimic showed RL tracking of mocap *or keyframed* clips; AMP replaces tracking with a style reward [source: https://arxiv.org/pdf/2104.02180] | Proves keyframe tracking is possible, but physical tracking softens non-physical snaps and holds by design |
| **Cascadeur AutoPhysics** | Productized physics correction with Priority Frames and keep-rotation/translation sliders (§1) | The practical version of this idea for keyframes |
| **Spring, jiggle and damped bones** | Blender add-ons and Unity Damped Transform (§2) | Mature and cheap. Right tool for tails, cloth chains and ears; not for body weight |

Assessment: full physics tracking is the wrong tool for 18–150-frame cartoon attacks with deliberate holds and smears [interpretation]. Use springs for appendages, and Cascadeur AutoPhysics or our own centre-of-mass checks for body weight.

## 5. Animation principles as algorithms

| Method | What it does | Cost to add to our Python toolkit | What it visibly buys | Failure modes |
|---|---|---|---|---|
| **Cartoon animation filter** (Wang, Drucker, Agrawala, Cohen, SIGGRAPH 2006) | x*(t) = x(t) − x(t)'' ⊗ A·G(σ, ±Δt): subtract a smoothed, scaled acceleration, which equals convolving with an inverted Laplacian of Gaussian. Its "ringing" produces anticipation before and follow-through after each acceleration. σ is set automatically per DOF from the dominant frequency of velocity changes, σ(t) = 2π/ω*(t). On mocap the authors filtered each DOF independently except root horizontal translation, used A = 3, and kept feet planted with IK [source: https://grail.cs.washington.edu/wp-content/uploads/2015/08/wang-2006-tca.pdf, §3–4.3] | Small: NumPy convolution per channel, plus our existing IK for foot, hand and prop contacts | Anticipation and overshoot at every start and stop, which removes the dead "arrive and freeze" | Rubbery wobble if A is high; it can push poses past Humanoid muscle limits; rotations must be filtered in a continuous space (unwrapped Euler, or quaternion log around a reference); it breaks contacts and two-handed grips without IK fix-up. Its squash and stretch part needs bone scale, which Unity Humanoid clips do not carry [interpretation from Unity's Humanoid muscle model; not re-verified here] |
| **Successive breaking of joints / chain lag** | Delay each child joint's rotation curve by k frames, growing with distance from the driver (hips → spine → chest → neck → head; shoulder → elbow → wrist; tail roots → tips) | Small | Overlap: the body no longer moves as one block | Too much lag reads as floaty; lag must be shorter on snappy attacks; it fights pose accuracy on the hit frame, so pin the contact keys |
| **Damped spring per chain** (mass-spring-damper on keyframe curves) | Simulate a critically or under-damped spring that follows the keyed rotation; a 2025 paper automates follow-through on Blender F-curves this way with parametric overshoot, non-destructively [source: https://ejournal.unidayan.ac.id/index.php/JIU/article/download/2678/420] | Small (30–50 lines) | Follow-through and settle for tails, cloth, hair and loose limbs | Frame-rate dependence (we are on a fixed 60 Hz, so fine); looping clips need a periodic solve or a warm start |
| **Wiggly splines** (Kass & Anderson 2008) | Splines with phase control for oscillating overlap [source: https://typeset.io/pdf/animating-oscillatory-motion-with-overlap-wiggly-splines-28jihruns6.pdf] | Medium | Controllable, loop-friendly oscillation | More maths than a spring for a similar look |
| **Rubber-like exaggeration** (Kwon & Lee 2008) | Splits links into sub-joints and bends them with Bézier curves and springs, breaking link lengths [source: https://diglib.eg.org/handle/10.2312/CGF.v27i6pp1677-1686] | High; needs extra bones and reskinning | Rubber-hose arcs | Not representable in Humanoid clips; skip |
| **Easing and spacing control** | Explicit per-interval ease curves (slow-in or slow-out, fast-in), moving holds, and breakdowns "favoring" one key. Cascadeur added the same in 2026.2 | Small; we already own the interpolation | Snap: fast travel with time spent near the extremes, which is the hand-keyed signature | Needs good per-move defaults; this is where timing taste lives |
| **Learned breakdowns** (Animaj AIS; Motion AutoStyling, SIGGRAPH Asia 2025 TC [source: https://scholars.hkbu.edu.hk/en/publications/motion-autostyling-via-seperable-modelling-of-posing-and-dynamic-/]) | Predict breakdown poses and interpolation type from data | High; needs a training corpus | Character-specific timing | No legal corpus today (§6) |

The first, second, third and sixth rows are all deterministic signal processing on curves we already produce. Each can sit behind a per-move parameter so the owner can compare A/B filmstrips and videos.

## 6. Licences (primary texts)

### Unity Asset Store (Terms of Service and EULA, "Last updated: December 4, 2024")

[source: https://unity.com/legal/as-terms]

| Question | Answer | Governing text |
|---|---|---|
| (a) Modify and ship in our game | **Yes**, embedded in the game with substantial original content | EULA 2.2.1: licence "(a) to incorporate the Asset, together with substantial, original content not obtained through the Unity Asset Store, into an electronic application … ("Licensed Product") as an embedded component of that Licensed Product, such that the Asset does not comprise a substantial portion of the Licensed Product; (b) to reproduce, publicly display, publicly perform, transmit, and distribute the Asset as incorporated and embedded in that Licensed Product; … (e) except as set forth in 2.2.1.1 below, modify the Assets in connection with (a), (b), (c), and (d)." |
| (b) Train an ML model | **No**, unless the publisher (and/or Unity) gives express consent | EULA 2.2.1.1: END-USER may not "(g) use the Unity Asset Store or Assets for purposes such as training an artificial intelligence or machine learning model without the express consent from the Provider and/or Unity. This restriction includes the gathering, aggregation, extraction, scraping or any usage of the Unity Asset Store and/or Assets for dissemination, sale, or distribution, as well as using such Assets and/or the Unity Asset Store for data sets, in the creation process, or as inputs for artificial intelligence or machine learning model programs, whether for commercial or non-commercial purposes." Repeated as Terms 3.8(v). |
| (c) Reference or analysis input to AI tools | **No without consent** [interpretation]. "As inputs for artificial intelligence or machine learning model programs" covers feeding a clip to an LLM or VLM as a few-shot example (GenRA demonstrations), as a style reference to a diffusion tool (Cascadeur Motion Generation), or as reference video for a critic. A human animator looking at a clip is not addressed. | Same clause |
| (d) Mod kit or Steam Workshop redistribution | **Not as raw clips** [interpretation]. Distribution is licensed only "as incorporated and embedded" in the Licensed Product. Mods that reference the game's own animations at runtime without containing the files are a different case and appear to be fine. | EULA 2.2.1(b) above; 2.2.1.1: may not "(b) enable a customer or user of a Licensed Product to sell, transfer, distribute, lease, or lend the Assets for commercial gain …; (c) without express authorization, monetize an Asset in a Licensed Product where the Licensed Product's primary purpose is to create user-generated content; (d) … distribute, transfer, license, sublicense … any Asset except as expressly permitted in this EULA" |

Individual packs can carry "Restricted Asset Terms" that override the EULA (EULA 2.2.2). A publisher can also grant the consent that 2.2.1.1(g) requires, so asking the vendor of a specific pack in writing is the clean path for (b) and (c).

### Mixamo (Adobe)

- **Official FAQ** (archived copy captured 2026-11-05; page says "Last updated on Sep 14, 2021"): "You can use both characters and animations royalty free for personal, commercial, and non-profit projects including: … Create video games." [source: https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html via https://web.archive.org/web/20261105220906/https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html; the live page returns 403 to scripts]. The FAQ says nothing about redistribution or AI.
- **Adobe General Terms of Use** ("Published October 3, 2025. Effective as of October 3, 2025.") govern [source: https://www.adobe.com/legal/terms.html]:
  - §3.6 Content Files: a licence "to use the Content Files to create your end use … into which the Content Files, or derivations thereof, are embedded … You may modify the Content Files prior to embedding them in the End Use. You may reproduce and distribute Content Files only in connection with your End Use, however, under no circumstances can you distribute the Content Files on a stand-alone basis, outside of the End Use."
  - §17: you must not "(C) use the Services or Software, or any content, data, output, or other information received or derived from the Services or Software, to directly or indirectly create, train, test, or otherwise improve any machine learning algorithms or artificial intelligence system, including but not limited to any architectures, models, or weights."
  - Treating Mixamo clips as "Content Files" is my reading [interpretation]. A widely cited community FAQ, not Adobe staff, says "the only thing you can't do is distribute the raw character and animation files" and that Mixamo content can't be used for "training machine-learning models" [source: https://community.adobe.com/questions-696/mixamo-faq-licensing-royalties-ownership-eula-and-tos-589400].

| Question | Answer |
|---|---|
| (a) Modify and ship | **Yes** (FAQ; §3.6) |
| (b) Train an ML model | **No** (§17(C)) |
| (c) Reference input to AI tools | **Ambiguous** [interpretation]. §17(C) bans uses that "create, train, test, or otherwise improve" AI. A single inference call with a clip as input is not expressly listed, unlike Unity's "as inputs" wording. Any loop that tunes prompts or toolkit parameters against Mixamo clips edges toward "test … or otherwise improve". |
| (d) Mod kit or Workshop | **Not as raw files** (§3.6 "under no circumstances … on a stand-alone basis, outside of the End Use") |

### Licence implications for this decision

- Vendor clips can be bought and shipped, retimed, or edited by hand or by our tools as embedded game content.
- They cannot become the training corpus that a learned in-betweener (Animaj AIS, MotionMaker bring-your-own-data) would need. Feeding Unity Asset Store clips to an LLM or VLM as few-shot examples or as critic reference needs the publisher's written consent.
- Cascadeur's Inbetweening is trained on Nekki's own data [source: 80.lv interview above], so using it raises no input-data issue on our side.

## Sources not reachable or not verified

- Cascadeur Inbetweening "Limitations" section: the page is about 336k characters and mostly embedded images; I could not extract it.
- Cascadeur headless or CLI operation: no documentation found.
- Cascadeur MCP tool list: unpublished.
- MotionMaker platform support (Linux) and Python coverage: not found.
- Motorica: no primary product or pricing page found.
- Cascadeur on Arch/CachyOS: no first-hand report found.
