# Learned motion generators and in-betweeners (November 2026)

This is one research slice of the animation-approach decision (2026-11-11). The owner wants hand-keyed, asset-store-quality motion and is deciding whether to keep improving the current pipeline (Opus-authored key poses, then procedural interpolation) or change approach. This slice covers open motion models, commercial text-to-motion and AI in-betweening products, and whether any of them can fill motion between key poses authored on our own rigs.

Labels: [source: URL] means read on that page today. "Vendor claim" means the company says so and I found no independent check. "Unverified" means I looked and could not confirm it. Nothing was installed, downloaded or run.

## Summary

- **No learned generator targets cartoon or hand-keyed motion out of the box.** Every usable model was trained on mocap or mostly mocap, outputs 20 to 30 fps, and has a human-proportioned skeleton. NVIDIA states it plainly: Kimodo "cannot create cartoon motions or non-physically plausible motions" [source: https://huggingface.co/nvidia/Kimodo-SOMA-RP-v1.2]. Disney Research reports that current generative motion models "struggle to sample highly exaggerated" motion [source: https://arxiv.org/html/2607.29133v1, Appendix C].
- **Usable today for our main case (our key poses → generated in-betweens): NVIDIA Kimodo only.** It takes sparse full-body keyframes, hand/foot targets and text, has a commercial-use licence (NVIDIA Open Model License), and fits in 12 GB with the text encoder on the CPU. There is also a community Unity Editor bridge that retargets through Humanoid muscle space and bakes an `AnimationClip`. The catch: what it generates between keys will look like mocap.
- **Not usable:**
  - HY-Motion 1.0: text only, 24 to 26 GB minimum VRAM, and a licence that "does not apply in the European Union, United Kingdom and South Korea". If the owner is based in France (the French keyboard and site suggest so; not confirmed), the June 2026 clip has no licence either.
  - UniMate: arbitrary skeletons with exact keyframe in-betweening, but its weights are CC BY-NC.
  - MoMask++ and SnapMoGen: Snap non-commercial licence.
  - Models trained only on HumanML3D (MoMask, CondMDI, the blocking-pose detailer): AMASS is licensed for non-commercial research only.
- **The most relevant research is Animaj's SIGGRAPH 2026 in-betweener** (Apache-2.0 code and weights). It was trained on 8.5 hours of single-rig production animation for Pocoyo and trains in about 2 hours on an RTX 4070. It is rig-specific, though, and their rig assets forbid commercial use and use as training data. To benefit, we would have to train it on our own hand-keyed clips, which we do not have in volume. Asset-store clips cannot be used: the Unity Asset Store terms forbid training on them.
- **Commercial products** (Uthana, which also powers Unity AI's text to motion, plus Cartwheel, SayMotion, Meshy and MotionMaker) are text or video to motion with retargeting. None of them takes our key poses as constraints. Tripo's "animation" is a library of preset clips.
- **The closest commercial fit is Cascadeur**, an animator's tool with AI in-betweening between two poses and physics-based weight. Pro costs €33 a month on an annual plan, and it officially runs on Ubuntu Linux only.
- **What I would trial first: Kimodo with our approved key poses as full-body constraints**, through the Unity bridge, on the run cycle and one attack, compared side by side with the vendor clip. It is the only model that accepts our keys, it is free, commercial use is allowed, and it fits the machine. The blocker that stalled it in June is fixable by the owner: request access to `meta-llama/Meta-Llama-3-8B-Instruct` on Hugging Face. Expect better weight shift and transitions but softer, mocap-like timing. The trial answers whether that trade is worth it.

## Open models

### Comparison

| Model | Version and date | Conditioning | Skeleton, output, fps, length | Fits 12 GB? | Licence (weights) and commercial output | Fit for us |
|---|---|---|---|---|---|---|
| **NVIDIA Kimodo** | SOMA-RP v1.2, 2026-10-15 (first release 2026-03-16) | Text; sparse full-body keyframes; hand/foot position and rotation; 2D root path and waypoints; foot contacts (trained, not exposed in the API) | SOMA 30-joint internally, exported as 77 joints; NPZ, BVH; 30 fps; 10 s max | Yes: about 17 GB all on GPU, under 3 GB with `TEXT_ENCODER_DEVICE=cpu` | NVIDIA Open Model License: "ready for commercial use"; NVIDIA "claims no ownership rights in outputs". The SMPL-X variant uses the R&D licence (non-commercial) | **Best open option for our keys** |
| **NVIDIA ARDY** | 2026-07-10; SOMA checkpoints 2026-10-15 | Streaming text plus the same constraint types as Kimodo | SOMA at 30 fps; "Core" skeleton at 20 fps | Not stated | NVIDIA Open Model; code Apache-2.0 | Real-time variant; no advantage for offline authoring |
| **NVIDIA MotionBricks** | SIGGRAPH 2026, code public | Velocity, heading and style commands; "smart primitives"; in-betweening demo | SOMA, G1 | Not stated | Repo licence shows as NOASSERTION on GitHub (unverified) | Runtime locomotion; not an authoring tool |
| **Tencent HY-Motion 1.0** | 1.0 and Lite, 2025-12-30; no newer version | Text only (duration estimated by an LLM). Keyframe support: "considering" for future versions | SMPL-H; 30 fps; trained on clips up to 12 s | No: 26 GB (1.0) or 24 GB (Lite) minimum | Tencent community licence; **excludes EU, UK and South Korea**; above 1M MAU needs a licence | Ruled out |
| **UniMate** (Princeton and others) | SIGGRAPH Asia 2026; preview checkpoints 2026-09-27; "bring your own rig" 2026-10-05 | Text; exact keyframe in-betweening (`--keep_frames`); per-joint editing | Any rig (GLB, glTF, FBX); 60-frame windows | Not stated | Code MIT; **weights CC BY-NC 4.0** | Research only; the code could be retrained |
| **AnyTop** | Pretrained models 2025-04-12 | Text, arbitrary topology | Truebones Zoo skeletons | Not stated | Code MIT; the processed dataset was withheld over "licensing clarification" | Research only |
| **Animaj AIS-BiLSTM** | SIGGRAPH 2026; repo updated 2026-10-07 | Sparse keyposes in rig-controller space; fills the gaps between them | One rig (596 controller values); 24 fps | Yes: 13.7M parameters; "the CPU is fast enough" | Code, weights and HF dataset Apache-2.0; **the rig assets in the repo are non-commercial and forbid training** | Method fits; we would need our own training data |
| **MoMask / MoMask++** | MoMask 2024; MoMask++ (SnapMoGen) NeurIPS 2025 | Text | HumanML3D (SMPL 22 joints) | Probably | MoMask code MIT but trained on HumanML3D (AMASS, non-commercial); SnapMoGen under a Snap non-commercial licence | Ruled out |
| **CondMDI** | SIGGRAPH 2024 | Text; sparse or partial keyframes | HumanML3D | Probably | Code MIT; HumanML3D data is non-commercial | Ruled out by data licence |
| **Blocking-pose detailing** (Goel, Tevet, Liu, Fatahalian) | arXiv 2025-09 | Coarse, loosely timed blocking poses | HumanML3D, 60-frame clips | n/a | Code "will release" (not found) | Research only, but the idea matches our need |

Sources for the table: Kimodo [README https://github.com/nv-tlabs/kimodo; constraints, limitations and skeleton docs under https://github.com/nv-tlabs/kimodo/tree/main/docs/source/key_concepts; model card https://huggingface.co/nvidia/Kimodo-SOMA-RP-v1.2; licence https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/]. ARDY [https://github.com/nv-tlabs/ardy; https://research.nvidia.com/labs/sil/projects/ardy/]. MotionBricks [https://nvlabs.github.io/motionbricks/]. HY-Motion [README and License.txt at https://github.com/Tencent-Hunyuan/HY-Motion-1.0; paper https://arxiv.org/html/2512.23464v1]. UniMate [https://github.com/Friedrich-M/UniMate]. AnyTop [https://github.com/Anytop2025/Anytop]. AIS [https://github.com/animaj-lab/mib-ais; https://huggingface.co/AnimajSAS/AIS_BI_LSTM_v0; https://huggingface.co/datasets/AnimajSAS/mib_rig_controllers_values]. MoMask [https://github.com/EricGuo5513/momask-codes]; SnapMoGen licence [https://github.com/snap-research/SnapMoGen]. CondMDI [https://github.com/setarehc/diffusion-motion-inbetweening]. Goel et al. [https://arxiv.org/html/2509.16064v1]. AMASS licence: "License for non-commercial scientific research purposes" [https://amass.is.tue.mpg.de/license.html].

### NVIDIA Kimodo in detail

- **Constraints.** Kimodo supports "sparse full-body keyframe" (root plus all body joint *positions* at chosen frames), "sparse end-effector" (wrist or heel position and rotation, any subset), "dense root 2D path" and "sparse root 2D waypoint". It is "trained to excel mostly at sparse keyframes": stay under 20 constrained frames per type. "The model by itself can generate foot skating and will not exactly hit constraints". An optional post-process "smoothly adjusts joints" so the keys are hit exactly [source: docs/source/key_concepts/constraints.md and limitations.md in the repo].
- **What happens between keys is up to the model.** A maintainer: "the model pose is only constrained at the specific timestep given. There is no guarantee what happens before or after the constraint". Whether a pose is reached early or exactly on the key "is completely up to the random seed and text prompt" [source: https://github.com/nv-tlabs/kimodo/issues/21]. For us, that is a timing risk on fast attacks.
- **Skeleton.** The model works on `somaskel30`, which "removes most finger and hand detail", and all training data uses "one single set of identity parameters" (a single adult body) [source: docs/source/key_concepts/skeleton.md]. No fingers: "Kimodo only generates motion for body joints" [source: https://github.com/nv-tlabs/kimodo/issues/28]. Tails, cloth chains and props are out of scope; our existing procedural layers would still drive them.
- **Training data and style.** About 700 hours of optical mocap (Bones Rigplay 1). Coverage: "locomotion, gestures, everyday activities, common object interactions, videogame combat, dancing", plus mood styles such as tired, angry or drunk [source: limitations.md]. It "cannot create cartoon motions" [source: model card].
- **Text encoder blocker (why the ComfyUI node never ran).** The encoder "relies on the **gated** `meta-llama/Meta-Llama-3-8B-Instruct` model". You need approved access on Hugging Face plus a token [source: docs/source/getting_started/installation.md]. A community pull request adds `TEXT_ENCODER_MODE=dummy` for constraint-only generation without Llama. It is still open, not merged [source: https://github.com/nv-tlabs/kimodo/pull/11]. Llama 3's own licence terms were not re-checked here.
- **Unity bridge.** "Kimodo Bridge for Unity" (Apache-2.0, v0.2.x, updated 2026-10-15, 11 stars) runs Kimodo behind a local FastAPI server. It retargets "onto any Unity Humanoid through Mecanim muscle space" and authors full-body, hand/foot and waypoint keys with Scene-view gizmos ("pose the whole rig, or switch individual joints off"). It bakes to `.anim` and claims "~8 GB VRAM works with the text encoder on the CPU" [source: https://github.com/Amin-HP/Kimodo-Unity]. It is a one-person community project, so treat it as a starting point, not a dependency.
- **Commercial use of the outputs.** The weights are "commercially usable" and NVIDIA "claims no ownership rights in outputs" [source: NVIDIA Open Model License page]. All repository files are Apache-2.0, and "generating motions with the pre-trained models are subject to the model licenses" (maintainer reply to a commercial-game licensing question filed on 2026-10-28) [source: https://github.com/nv-tlabs/kimodo/issues/55].
- **Export quality.** There were BVH export bugs: a non-standard rest pose (#15, closed), T-pose rest support (#26, closed), and joint jitter from the Euler conversion path (#43, an open pull request) [source: https://github.com/nv-tlabs/kimodo/issues]. Going through Humanoid muscle space in Unity (as the bridge does) avoids BVH.

### HY-Motion 1.0: why it is ruled out

- Text only. A user asked for Kimodo-style keyframe constraints, and Tencent replied that it is "evaluating various control mechanisms for our future roadmap" [source: https://github.com/Tencent-Hunyuan/HY-Motion-1.0/issues/50]. The model does not support seamless loops or in-place animation [source: README].
- It needs 26 GB (1.0) or 24 GB (Lite) at minimum, with tips to reduce memory (one seed, short prompt, under 5 s) [source: README]. The June 2026 clip shows it can be squeezed onto this machine, but it is unsupported.
- **Licence:** "THIS LICENSE AGREEMENT DOES NOT APPLY IN THE EUROPEAN UNION, UNITED KINGDOM AND SOUTH KOREA". The licence also says: "You must not use … Output … outside the Territory" [source: https://github.com/Tencent-Hunyuan/HY-Motion-1.0/blob/master/License.txt]. When asked directly, Tencent pointed to its legal team instead of answering [source: https://github.com/Tencent-Hunyuan/HY-Motion-1.0/issues/49].
- Training data: over 3,000 hours of pretraining (video-derived, mocap, and "3D animation assets, hand-crafted by professional artists for game production … limited in quantity"), all retargeted to one neutral SMPL-H skeleton and resampled to 30 fps [source: https://arxiv.org/html/2512.23464v1, §2.1]. Users report foot sliding and floating [source: issue #38] and failures retargeting to Mixamo FBX because of hips and rest-pose differences [source: issue #42]. Those are the same problems that stalled our June attempt.

### Animaj AIS: the closest research to our problem

- The paper is framed for keyframe animation production: many recent methods "assume data, styles, and problem formulations that don't match professional workflows" [source: https://arxiv.org/abs/2605.02742]. Animaj says it runs in its Pocoyo production pipeline, with a Maya plugin that keys the in-betweens "as breakdowns" and leaves the animator's keys untouched [source: https://www.animaj.com/post/inside-animajs-siggraph-2026-paper-anton-rael-on-ai-motion-in-betweening; repo README].
- It is a small BiLSTM (13.7M parameters) over one rig's controller values at 24 fps. Training "~2 hours on a RTX 4070" [source: repo README; model card].
- **Licence conflict to note:** code, weights and the HF dataset card all say Apache-2.0. The Pocoyo rig files in the repo, however, carry a separate Animaj licence that bans commercial use (games named explicitly) and use "as training, fine-tuning, or validation data" [source: https://github.com/animaj-lab/mib-ais/blob/main/assets/LICENSE].
- What it would take for us: a corpus of our own hand-keyed clips per rig, or on one shared Humanoid representation. Animaj had 8.5 hours of production data for one rig. We have neither the clips nor a licence to train on vendor packs. The Asset Store terms forbid training AI or ML models on store assets [source: https://support.unity.com/hc/en-us/articles/16455448218516-Can-I-use-assets-to-train-AI-models; https://unity.com/legal/as-terms]. So it is a method to keep in mind, not something to use today.

### Other models

- **UniMate** does what we would want structurally: any rig, an LLM labels joints on your own GLB or FBX, and in-betweening holds keyframes exactly ("the constraint holds exactly rather than being encouraged by a loss"). It also offers per-joint editing ("hold chosen joints … regenerate the rest"). However, its checkpoints are CC BY-NC 4.0, its training data includes Mixamo clips under Adobe's terms, and the authors say "many motions and skeletons still fail" [source: https://github.com/Friedrich-M/UniMate].
- **Blocking-pose detailing** (Goel et al.) targets "coarse, imprecisely timed blocking poses". It reports that CondMDI, which treats keys as exact, "struggles when faced with coarsely specified input" (worst foot skate and FID in their table). Their own limitation: "generated motions can suffer from common artifacts like footskate", and two T-poses for a jump are "unlikely to yield a detailed jumping motion". No code was found [source: https://arxiv.org/html/2509.16064v1].
- **Style transfer.** SMooDi (style-conditioned motion diffusion) has MIT code [source: https://github.com/neu-vi/SMooDi]. Its training data and usefulness for cartoon style were not checked. I found no open model trained to stylize motion toward cartoon timing.

## Commercial products

| Product | What it does | Our rig | Export | API | Price | Output rights | Independent evidence |
|---|---|---|---|---|---|---|---|
| **Uthana** | Text to motion (v1 to 3.0), video to motion, locomotion, stitch and loop, library search | Upload "any bipedal rig" with named bones; auto-rig outputs a Mixamo-compatible skeleton, fingers optional | FBX, GLB, BVH at 24, 30 or 60 fps | GraphQL; also on Replicate | Pay as you go: T2M 3.0 $0.10/s, T2M 2.0 $0.03/s, stitch and loop $0.01/s; no new subscriptions since 2026-08 | "Paid usage includes commercial use of generated outputs, subject to Uthana's Terms of Use" (terms not read) | None found beyond promotional reviews |
| **Unity AI (Animation Generator)** | Text to motion; video to motion; loop and stationary modes since 1.5.0-pre.1 (2026-01-05) | Humanoid `.anim` in the project | `.anim` | Editor only | T2M about 12 credits per second (49 to 122 per clip); credits come with a Unity AI subscription | "You own all your input and output data"; you are responsible for rights | None found |
| **Cascadeur** (Nekki) | Keyframe animation tool: AI in-betweening between two poses (since 2025.1), per-track AI interpolation (2025.3), root motion (2026.1), layers and easing (2026.2), AutoPhysics | Mixamo rigs supported via a joint-mapping guide; exports to Unity Humanoid | FBX, DAE (Indie); plus USD, glTF (Pro) | Not checked (Python scripting unverified) | Indie €8/mo annual (under $100k revenue); Pro €33/mo annual; perpetual after 12 months | Free tier non-commercial; paid tiers commercial | Trade press only; no side-by-side quality test found |
| **Cartwheel** | "Swing Sketch" and "Swing Choreo" generation; video capture; "performance edits" | Character upload and "Cartographer" retargeting free | Formats not named on the pricing page | Batch API on Basic and Pro | Credits: Swing Sketch 1/s, edits 0.5 per regenerated second; plan prices not shown | Not on the pricing page | None found |
| **Autodesk MotionMaker** (Maya) | Generative locomotion cycles; since Maya 2027.2, train custom models on mocap **or keyframe** data | Must retarget to Autodesk's standard character definition | Maya keys (then FBX via Maya) | Maya | Maya Indie $330/yr (eligibility caps); full Maya $2,010/yr | Not checked | Sheridan College artists: better for crowds than hero characters |
| **DeepMotion SayMotion** | Text to motion, "inpainting" to extend and blend | Custom upload not described on the product page | FBX, GLB, BVH, MP4 | Not checked | 2026 pricing not readable; 2024: 1 credit per 10 s or per edit | Terms not read | None found |
| **Meshy** | Text to motion (biped only) plus a preset library; retargets onto a Meshy-rigged character | Characters must come from a Meshy rigging task; own FBX upload not described | GLB, FBX, USDZ; FBX at 24, 25, 30 or 60 fps | REST | Text to motion costs credits (amount not shown) | Not checked | None found |
| **Tripo** | **Preset** clips retargeted to a Tripo-rigged model (100+ presets, creature sets) | Tripo rig; naming targets include Mixamo and Unity | GLB, FBX | REST | Not checked | Not checked | Not generative; we already use Tripo for models |
| **Motorica** | Locomotion generation; Maya workflow: key the root, upload, generate up to 20 s | Retarget afterwards | FBX | Not checked | Not checked | Not checked | 2026 product status unverified |
| **Krikey** | Consumer text and video to animation with in-house characters | Not designed for custom game rigs | FBX on Pro (about $15/mo, third-party figures) | No | See left | Not checked | Aimed at video makers, not game rigs |

Sources: Uthana [https://uthana.com/pricing; https://uthana.com/models/text-to-motion; https://uthana.com/llms.txt]. Unity AI [https://docs.unity3d.com/Packages/com.unity.ai.assistant@2.6/manual/Animation/animation-create.html; changelog https://docs.unity3d.com/Packages/com.unity.ai.generators@1.7/changelog/CHANGELOG.html; credits https://docs.unity.com/en-us/ai/credits/credits-about; ownership https://unity.com/legal/unityai-models-partners; the only listed animation partner is Uthana: https://unity.com/legal/third-party-ai-terms]. Cascadeur [https://cascadeur.com/plans; https://www.cgchannel.com/2025/04/nekki-releases-cascadeur-2025-1-with-ai-based-inbetweening/; https://cascadeur.com/blog/view/cascadeur-2025-2-brings-massive-ai-inbetweening-workflow-upgrades; https://cascadeur.com/blog/view/cascadeur-2025-3-new-inbetweening-quadrupeds; 2026.1 and 2026.2 summaries at https://www.cgchannel.com/tag/ai-inbetweening/; Mixamo guide https://cascadeur.com/help/getting_started/import_fbxdae/using_mixamo_rig_in_cascadeur; Unity export https://cascadeur.com/help/getting_started/export_fbxdae/export_to_unity]. Cartwheel [https://getcartwheel.com/pricing]. MotionMaker [https://www.cgchannel.com/2026/07/maya-2027-2-lets-you-train-your-own-ai-animation-models/]. SayMotion [https://www.deepmotion.com/saymotion; 2024 pricing https://www.cgchannel.com/2024/10/deepmotion-rolls-out-ai-text-to-animation-service-saymotion-2-4]. Meshy [https://docs.meshy.ai/api/animation]. Tripo [https://developers.tripo3d.com/en/docs/animations-retarget]. Motorica [Maya quickstart PDF https://static1.squarespace.com/static/63650e2ece9c2f59c302558c/t/66958fa4b66bdf117f2df4bb/1721077670282/Quickstart_guide_maya.pdf]. Krikey [https://www.krikey.ai/pricing; figures from third-party listings, unverified].

Notes:

- **Unity AI's text to motion is Uthana.** Unity's partner list names Uthana as the only animation provider [source: https://unity.com/legal/third-party-ai-terms]. Uthana's own API is cheaper for a 1 to 2 s clip ($0.10 to $0.20 at v3) and adds 60 fps export and stitch and loop.
- **Uthana is generative, not exact.** Its V3 page says the output is generative, "not an exact final-pose constraint", and that subtle styles "may need exaggeration to read clearly" [source: https://uthana.com/models/text-to-motion]. Its documented length is 4 to 10 s, longer than most of our attacks.
- **Cascadeur is the only product built around keyframes**, which is the workflow we already have. Our poses could become its keys, with AI in-betweening and AutoPhysics adding weight. The in-betweener is limited to two poses and 120 frames (2025.2). Its training data and how it handles very short attack windows are not documented.
- **MotionMaker custom training is the only commercial path that learns *our* style.** It trains on "keyframe animation data" locally (Autodesk's example: 40 minutes of data, about 7 hours on an RTX A2000). It generates locomotion cycles, not attacks, and we would need the hand-keyed source data first [source: CG Channel, above].

## Stylized motion: what the evidence says

- **No open model or dataset targets cartoon or hand-keyed 3D body motion.**
  - Kimodo: "cannot create cartoon motions".
  - HY-Motion: hand-keyed game assets are a minority of its data, "relatively expensive and limited in quantity".
  - UniMate and AnyTop: trained on Mixamo (largely mocap), Objaverse and Truebones.
  - Animaj's production set is the one hand-keyed cartoon corpus I found. Its rig assets carry a no-training licence, although the HF dataset card says Apache-2.0. Treat it as unusable until Animaj confirms.
- **Exaggeration is a known weakness.** Disney Research|Studios and ETH: "current generative motion models struggle to sample highly exaggerated or periodic motions that are far away from the input conditions … the generated motion is mostly bound within the convex hull of the input conditions". Their workaround is to add extra constraints at the motion's extremes [source: https://arxiv.org/html/2607.29133v1, Appendix C]. For us, that means dense keys on every extreme, which is what we already author.
- **No evidence found of snappy timing or squash and stretch from a learned 3D body generator.** The squash-and-stretch benchmarks I found score 2D video models, not skeletal motion [source: https://arxiv.org/pdf/2604.15299].
- **Mocap look plus cleanup is the common experience,** but the sources are vendor blogs and trade articles, not controlled tests. Example: one indie studio blog says AI motion suits NPC and background characters, with hero characters still needing professional work [https://www.strayspark.studio/blog/ai-mocap-indie-developers-2026-comparison; seen only through a search summary, unverified]. The MotionMaker artists' verdict (better for crowds than hero characters) points the same way.

## The use we care about: our key poses, learned in-betweens

**Which tools can do it today, with commercial rights:**

1. **Kimodo** (open, local): full-body keys on SOMA, plus optional text.
2. **Cascadeur** (paid desktop tool): two-pose AI in-betweening inside an animator's application.
3. **Animaj AIS** (open code): only after training on our own data.

UniMate can do it technically, but not commercially. None of Uthana, Cartwheel, SayMotion, Meshy, Tripo or Unity AI accepts keyframes as input.

**What the Kimodo route takes:**

1. Express each approved key pose as Humanoid muscle values (we already have them as Unity Humanoid poses).
2. Map them onto SOMA joint positions at the key frames, at SOMA's adult proportions. The bridge does this through Mecanim. A short-legged, big-headed pose becomes an adult pose with the same joint angles, so contacts and reach will shift.
3. Generate at 30 fps with a short text hint ("a person does a spinning sword slash").
4. Turn on post-processing so the keys are hit exactly.
5. Retarget back through Humanoid muscle space onto our rig.
6. Resample to 60 Hz.
7. Re-apply our existing procedural layers for props, tail, cloth and fingers. The model outputs none of them.

**Known and likely failure modes:**

| Risk | Evidence | Severity for us |
|---|---|---|
| Keys hit, motion between them reads as mocap: soft, realistic, no cartoon overshoot | Kimodo model card; Disney convex-hull finding | High: this is the style the owner rejected before |
| Timing drift around keys (pose reached early or late; only the keyed frame is guaranteed) | Kimodo issue #21 | High for 0.3 to 0.6 s attacks |
| Very short clips: at 30 fps, a 0.3 s attack is 9 frames, leaving 1 to 3 generated frames between keys | Arithmetic from the 30 fps output | High: little room for the model to add anything; post-processing and resampling may just smooth our snap away |
| 60 Hz | Every model here outputs 20 to 30 fps (Kimodo 30, HY-Motion 30, ARDY 20 to 30, AIS 24) | Medium: resampling is easy, but keys must sit on even 60 Hz frames, and contact frames between samples get blended |
| Foot sliding | Kimodo limitations; HY-Motion #38; Goel et al. | Low for attacks (no root motion), medium for the run |
| Retargeting distortion on non-human proportions | One fixed SOMA identity; HY-Motion #42; our June stall | Medium: Humanoid muscle space helps; the monkey's tail and the turtle's shell need our own layers |
| No fingers, props, tails or cloth | Kimodo #28 | Medium: keep our procedural and IK layers for these |
| Setup | Gated Llama encoder; dummy-encoder pull request #11 not merged | Low: the owner requests access once |

**What it could plausibly fix in the current pipeline:** weight shift and transitions between keys in loops and locomotion (run, idle, fall), where mocap realism is less of a problem. The owner's run-cycle complaint is "body stops pose to pose, weak weight shift", and that is exactly what a mocap prior supplies. It is less likely to help attacks, where the owner wants snap and exaggeration.

## Suggested trial (one to two days, no spend)

1. **Owner:** request Hugging Face access to `meta-llama/Meta-Llama-3-8B-Instruct` and create a read token.
2. Install Kimodo (Python 3.10) and the Unity bridge in a scratch project with one character, such as FightGuy, as a Humanoid. Use `TEXT_ENCODER_DEVICE=cpu`.
3. **Run cycle:** generate with our approved contact and passing poses as full-body keys, plus a text-only take. Compare with the vendor run and our fourth procedural take at 60 Hz on the same rig.
4. **One attack** (about 0.5 s) with three to five keys: check whether the keys still land on their frames after resampling, and whether the motion keeps any snap.
5. **Decide:** if the run gains weight but attacks go soft, a split pipeline is plausible (Kimodo for loops and locomotion, our keys plus procedural layers for attacks). If both go soft, drop learned in-betweening for now. Then compare Cascadeur Pro on the same run as the commercial alternative; its Linux build is supported on Ubuntu only, and CachyOS is unverified.

## Not verified

- Uthana, Cartwheel, SayMotion, Meshy and Tripo terms of use (ownership of outputs). Only pricing and product pages were read.
- Kimodo's minimum clip length and its quality on clips under 1 s; Kimodo-Unity's 8 GB VRAM claim on our machine; Llama 3 licence terms.
- Cascadeur's in-betweener training data, Python API, and whether it runs on CachyOS.
- The licence of MotionBricks' code and weights (GitHub reports no standard licence).
- Any independent, side-by-side quality comparison of these products against hand-keyed clips. None was found.
