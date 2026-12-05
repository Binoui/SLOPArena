# Video to skeletal animation on our own rigs

Research slice for the animation-approach decision (2026-11-11). The question: can we keep the motion in a generated video of our own character, instead of throwing it away and re-authoring 5-10 key poses, and turn it into a Unity Humanoid clip on the character's real rig?

Labels: [vendor] = the vendor's claim, not independently shown; [paper] = the authors' own result; [third-party] = an aggregator or blog, not the owner of the fact; [unverified] = I could not find a primary source. Read-only research: nothing was installed, run or bought.

## Summary

- **Usable today, and built for exactly our case: Puppeteer's video-guided animation stage** (Seed3D, NeurIPS 2025, Apache-2.0). It renders the rigged mesh as frame 1, has a commercial image-to-video model animate it, then optimizes root and per-joint rotations of *that* rig against point tracks, optical flow, depth and silhouette, using differentiable rendering. That is the do-it-yourself route from question 5, already written and published [paper: https://arxiv.org/html/2508.10898v1; code: https://github.com/Seed3D/Puppeteer].
- **Licence catch:** its default tracker (CoTracker3) and depth model (Video Depth Anything Large) are CC-BY-NC. Both have Apache-2.0 swaps: TAPNext / TAPNext++ and Video Depth Anything Small.
- **Second open option: MoCapAnything V2** (MIT code and weights, SIGGRAPH Asia 2026). It takes a video plus any rigged asset and outputs BVH rotations, has a free Hugging Face demo, and its stated inputs include custom FBX rigs. It is not tested on stylized or generated video.
- **Not usable for us:** every SMPL / SMPL-X pipeline (GVHMR, TRAM, WHAM, PromptHMR, the GENMO/GEM-SMPL release). The SMPL-X licence bans "production of other artifacts for commercial purposes" without a paid Meshcapade licence, and Meshcapade now belongs to Epic. GVHMR's own code licence also bans commercial use.
- **Commercially clean human options:** NVIDIA GEM-X (SOMA body, Apache code plus the NVIDIA Open Model Licence, released 2026-10-30) and Meta SAM 3D Body (MHR rig under Apache-2.0, weights under the SAM Licence). Both assume human proportions, and neither has any evidence on cartoon input.
- **Commercial services** (Move AI, DeepMotion, Rokoko Vision, QuickMagic, Autodesk Flow Studio, Plask) are cheap to try at $0.04-0.20 per second. All of them solve a human skeleton and then retarget it. I found no evidence of any of them on AI-generated cartoon footage.
- **Rig-specific generators** (AnimaX, NVIDIA's Joints Camera Action, SkelMo, AnimaSpark) are papers without usable releases. AnimaX code is still "Coming Soon", and the NVIDIA authors excluded AnimaX from their comparison for that reason. Neither Tripo nor Meshy offers generative or video-driven motion on a custom rig: both offer preset libraries, and Meshy adds a text-to-motion feature for biped rigs that Meshy itself rigged.
- **Biggest pitfalls:** the video models output about 24 fps (Seedance 2.5, Wan 2.2 5B), so a 0.3 s attack is about 7 frames, and Puppeteer itself samples at 10 fps. The Puppeteer authors list rapid large rotations, motion blur, occlusion and off-model drift as failure cases. Generated motion also tends toward realistic physics, which the owner has rejected.
- **What I would trial first:** Puppeteer's animation stage, with Apache-2.0 trackers and depth swapped in, on one Seedance 2.5 clip of one fighter whose first frame is our own render. Then, instead of taking its output whole, use it for spacing and overlap between our existing Opus key poses. Use MoCapAnything V2's free demo on the same clip as a zero-setup baseline. Why: this keeps the owner-approved poses and the real rig, costs about $1-2 per take, and tests the one route with published code that fits a known rigged mesh to generated video.

## 1. Video generation as a motion source

Only the facts this route needs. Frame rate matters most: at 24 fps an attack of 0.3 s is about 7 frames, and fast limbs blur.

| Model | Access, price | Length | Output fps | Frame conditioning | Motion or pose control | Weights |
|---|---|---|---|---|---|---|
| Seedance 2.5 (ByteDance) | BytePlus ModelArk, billed per token: about $1.16 per 5 s at 720p 16:9, $0.51 at 480p, $2.84 at 1080p [third-party, citing ModelArk: https://www.cometapi.com/seedance-2-5-api-pricing/]. The owner paid about $1.17 for 8 s at 720p on 2026-10-21 | 4-30 s [https://docs.byteplus.com/docs/en/modelark/seedance-2-5.md] | 24 fps, measured by third parties [https://blog.segmind.com/seedance-2-5-review-five-real-world-use-cases-and-exactly-what-each-one-costs/]. The official doc states no output fps | `first_frame`, plus optional `last_frame`. Up to 30 reference images, 10 videos and 10 audio clips in omni-reference mode [BytePlus doc] | No pose parameter. No `camera_fixed` parameter in the 2.5 doc; camera is set by prompt only. Reference video input is accepted (24-60 fps, 2-30 s) [BytePlus doc] | Closed |
| Kling 3.0 Motion Control | fal.ai: V3 Pro $0.168/s, V3 Standard $0.126/s, v2.6 Standard $0.07/s [https://fal.ai/kling-motion-control; https://fal.ai/models/fal-ai/kling-video/v3/pro/motion-control] | Not stated on fal | Not verified (third-party pages say anything from 24 to 60 fps) | Character image plus driving video | Transfers motion from a driving video onto the character image | Closed |
| Kling 3.0 image to video | Third-party listings, around $0.08-0.17/s [third-party: https://costbench.com/software/ai-media-apis/kling-api/] | 3-15 s [third-party] | Not verified | Start and end frames [third-party: https://vercel.com/ai-gateway/models/kling-v3.0-i2v/about] | None | Closed |
| Veo 3.1 (Google) | $0.40/s standard, $0.10-0.12/s Fast, $0.05-0.08/s Lite [third-party trackers: https://benchlm.ai/media-pricing/veo] | Not verified | Not verified | First and last frame, reference images [https://developers.googleblog.com/introducing-veo-3-1-and-new-creative-capabilities-in-the-gemini-api/] | None | Closed |
| Wan 3.0 (Alibaba) | About $0.10/s at 720p on fal [third-party: https://morphic.com/resources/models/wan-3-0] | Up to 30 s | Not verified | Not verified | Not verified | Closed, despite claims otherwise [third-party: same page] |
| Wan 2.2 Animate 14B (local) | Free. A Q4_K_M GGUF is said to fit in 10-12 GB [single unofficial source: https://prompthero.com/ai-models/lightweight-wan2-2-animate-lora-12gb-gguf-version-download]. The official card gives no VRAM figure | 77-frame chunks, chainable [https://docs.comfy.org/tutorials/video/wan/wan2-2-animate] | About 16 fps (inferred from 77 frames ≈ 4.81 s) | Reference image | DWPose skeleton from a driving video, so human motion only | Apache-2.0 [https://huggingface.co/Wan-AI/Wan2.2-Animate-14B] |
| Wan 2.2 TI2V 5B (local, ours today) | Free | Short | 24 fps (model card) | First frame | Fun Control | Apache-2.0 |
| LTX-2 + Pose IC-LoRA (local) | Free under a revenue cap: the LTX community licence is said to be free under $10M ARR [third-party: https://invideo.io/blog/ltx-ai-video-generator/; licence PDF: https://static.lightricks.com/legal/ltx-2-open-weights-license-0.X.pdf, not read] | Not checked | Not checked | Image to video | Pose IC-LoRA [https://cnb.cool/ai-models/Lightricks/LTX-2-19b-IC-LoRA-Pose-Control] | 12 GB not confirmed. One page gives 32 GB for FP8 distilled variants |

For this route:

- **Seedance 2.5 remains the pick.** It has a first-frame mode, the owner already prefers it on a move, and its first-and-last-frame mode can pin the end pose to one of our keys.
- **No independent benchmark** of "stays on-model as a stylized 3D character" exists that I could find. The owner's own 2026-10-21 comparison is the best evidence we have.
- **No API documents slow-motion output.** Prompting "slow motion" and retiming is a plausible way to beat the 24 fps blur, but it is [unverified]. Generated slow motion may change the motion, not only stretch it.
- **Motion-transfer models (Kling Motion Control, Wan Animate) are a different route:** they need a driving performance, and they extract it as human pose (DWPose). They suit re-skinning a human performance onto a character, not authoring a new move.

## 2. Open-source monocular video to 3D human motion

Every one of these methods solves a human body model, so to reach our rig its output has to be retargeted. Big heads and short legs break their shape assumptions, and I found no benchmark on stylized or cartoon input. PEAR (Jan 2026) separates head size from body shape, which its authors say should help stylized characters, but that is a design claim without a stylized test [https://arxiv.org/html/2601.22693v1].

| Method | Body model | Licence, commercial use | World trajectory | Hands | Notes |
|---|---|---|---|---|---|
| GVHMR (ZJU) | SMPL / SMPL-X | Custom ZJU licence: "Any modification based on this work must be open-source and prohibited for commercial use" [https://raw.githubusercontent.com/zju3dv/GVHMR/main/LICENSE]. **No** | Yes (gravity-view coordinates) | No | Last news on 2025-03-08 [https://github.com/zju3dv/GVHMR] |
| TRAM, WHAM | SMPL | SMPL licence applies (see below). **No** | Yes (TRAM uses SLAM) | No | Not checked further: excluded by the body-model licence |
| PromptHMR (-Vid) | SMPL-X | SMPL-X licence. **No** | Yes (TRAM-style SLAM plus metric depth) [https://arxiv.org/html/2504.06397v2] | Via SMPL-X | Repo code licence not found |
| GENMO / GEM-SMPL (NVIDIA) | SMPL | "NVIDIA OneWay Noncommercial License" [third-party mirror of https://github.com/NVlabs/GENMO]. **No** | Yes | No | |
| **GEM-X** (NVIDIA, v1.1, 2026-10-30) | SOMA, 77 joints | Code Apache-2.0, model under the NVIDIA Open Model Licence, "ready for commercial or non-commercial use" [https://huggingface.co/nvidia/GEM-X]. **Yes** | Yes (world-space motion; `--camera-mode static` for a fixed camera) | Separate hand model; its weights are gated by EgoHand [https://github.com/NVlabs/GEM-X] | EMDB-2 W-MPJPE₁₀₀ 267 mm: world motion is far weaker than per-frame pose. Outputs `.pt` files, not BVH or FBX. Its retargeting example targets a Unitree robot. No VRAM figure (tested on an A100 80 GB) |
| **SAM 3D Body** (Meta, Nov 2025) | MHR (Momentum Human Rig) | Weights and code under the SAM Licence, which a model card describes as royalty-free for commercial use [https://huggingface.co/gokayokyay/sam-3d-body]. MHR itself is Apache-2.0 [https://github.com/facebookresearch/MHR]. **Probably yes**; read the SAM Licence before shipping | No: single image only [https://github.com/facebookresearch/sam-3d-body] | Hand decoder refinement | Per frame only, so it needs our own temporal smoothing. Includes an MHR↔SMPL converter, but SMPL would bring its licence back |

**The SMPL-X licence** (and SMPL's, which works the same way) restricts use to non-commercial purposes. It explicitly bans "use in a commercial service, or production of other artifacts for commercial purposes", and offers commercial licensing through Meshcapade [https://smpl-x.is.tue.mpg.de/modellicense.html]. Epic Games acquired Meshcapade in February 2026 and plans to fold SMPL technology into MetaHuman and Unreal [https://www.gamesmarket.global/epic-games-acquires-meshcapade-and-will-establish-a-presence-in-tubingen/]. So a commercial SMPL licence for a Unity game is now a question for Epic, and its price is [unverified].

For us, this whole family is the wrong shape. It recovers *human* motion, then a retarget onto a monkey or turtle with a big head has to undo the human proportions. Even then the result is realistic human motion, which the owner rejected.

## 3. Commercial video-to-mocap services

| Service | Price | Output | Custom rig | Notes |
|---|---|---|---|---|
| Move AI, Move One (single camera) | $18 / $48 / $225 / $490 a month for 60 / 180 / 240 / 700 credits. Gen 1 costs 1 credit per second, Gen 2 costs 2. Free plan: 30 one-time credits. 60 s maximum per recording [https://docs.move.ai/knowledge/move-one-pricing] | Not stated on the pricing doc | Not stated | Gen 2 is gated to higher tiers [third-party] |
| DeepMotion Animate 3D | Free plan: 60 s a month, personal and **non-commercial** only. Studio: unlimited, the first 7,200 credits at priority. 1 credit = 1 s; hands add 0.5 credit/s [https://www.deepmotion.com/pricing-animate3d] | FBX, BVH, MP4; GLB for custom characters | Upload of your own FBX or GLB | API through sales. Commercial use needs a paid plan |
| Rokoko Vision | Free: 30 s a month. $12 / $28 / $70 a month (monthly billing) for 600 / 3,000 / 15,000 s [https://www.rokoko.com/pricing] | FBX | Custom-character retargeting from Basic, in Studio | Commercial terms for Vision output are not stated on the page |
| QuickMagic (also behind Reallusion iClone Video Mocap) | Plans not verifiable on the official page. Through iClone: $2.50 per operation, up to 60 s [https://www.cgchannel.com/2025/10/reallusion-launches-ai-motion-capture-service-video-mocap/] | FBX, BVH, BIP, VMD, UE and others [https://www.quickmagic.ai/] | Not described | Hands and face options; rights "depend on plan" |
| Autodesk Flow Studio (ex-Wonder Dynamics; also took over RADiCAL's technology) | Free (watermarked; includes AI MoCap with FBX export), Lite $10, Standard $45, Pro $95 a month. AI MoCap costs 10 credits per second [third-party: https://www.cgchannel.com/2025/08/autodesk-cuts-prices-of-flow-studio-subscriptions/; https://digitalproduction.com/2025/08/13/flow-studio-prices-drop-tiers-multiply-features-shift]. The official compare page returned 403 | FBX, body and hands | Not verified | RADiCAL's Motion and Canvas went to Autodesk [https://linkedin.com/company/radicalmotion, a repost; date not verified] |
| Plask | Free: 15 s a day. $18 / $50 a month (annual billing) for 10 min / 1 h [https://plask.ai/pricing] | FBX, GLB, BVH | Not stated | Still lists plans; activity not verified |
| Meshcapade MoCapade | Now Epic (see §2) | | | New sign-ups not advisable |
| Cascadeur Video Mocap | Indie $19 a month, for revenue under $100k [third-party: https://toolradar.com/tools/cascadeur] | FBX, DAE | Yes (Cascadeur rigs) | Its main value for us is the cleanup tools (AutoPhysics, interpolation, animation layers in 2026.2) [https://www.cgchannel.com/2026/08/nekki-releases-cascadeur-2026-2-with-animation-layers/] |

- **Fit:** all of these are human-pose solvers with a retarget step. No page I read mentions animated, cartoon or AI-generated input, and none documents 60 fps output from 24 fps video.
- **Cost:** a single test clip costs cents, so one Rokoko or DeepMotion free-tier pass on a Seedance clip would answer the "does it survive our proportions" question in an afternoon. I expect it to fail on the non-human fighters (monkey, turtle) and give mocap-looking motion on the rest. That is an expectation, not evidence.

## 4. Animating a given rigged character without a human body model

| Work | What it does | Code, licence | Usable now? |
|---|---|---|---|
| **Puppeteer** (Seed3D; NeurIPS 2025 spotlight) | Auto-rig, then *video-guided animation of a given rig*: render frame 1, generate video with Kling or Jimeng, optimize root and joint rotations against CoTracker3 tracks, DPFlow flow, Video Depth Anything depth, mask and RGB through PyTorch3D [https://arxiv.org/html/2508.10898v1] | Apache-2.0. The animation stage takes `mesh.obj` + `rig.txt` [https://github.com/Seed3D/Puppeteer; https://github.com/Seed3D/Puppeteer/tree/main/animation] | **Yes.** We can skip its auto-rig and feed our own rig (see §5) |
| **MoCapAnything V1/V2** (Huawei; V2 accepted to SIGGRAPH Asia 2026) | Video plus any rigged asset → 3D joints → IK → BVH rotations. V2 is end-to-end and needs the rest pose plus one reference pose-rotation pair. Claims about 20× faster inference than mesh-based pipelines and about 10° rotation error (6.5° on unseen skeletons) [paper: https://arxiv.org/abs/2604.28130] | MIT for code and V2 weights. HF demo on ZeroGPU [https://github.com/animotionlab26/MocapAnything; https://animotionlab.github.io/MoCapAnything] | **Yes, to try.** Evaluated only on Truebones Zoo and Objaverse renders. Nothing on generated or stylized video. Says non-anatomical joints (props, reins) are harder |
| AnimaX (Beihang, Tsinghua, HKU, **VAST**; 2025) | Joint video + multi-view pose-map diffusion → triangulation → IK, for arbitrary skeletons [https://anima-x.github.io/] | Code "Coming Soon". NVIDIA's JCA paper (Oct 2026) states AnimaX's "code, weights, and evaluation benchmark are not publicly available" [https://arxiv.org/html/2610.28632] | **No.** VAST makes Tripo, but Tripo ships no such feature (below) |
| Joints, Camera, Action! (NVIDIA, Technion, Bar-Ilan; 2026-10-20) | Co-generates video + 3D joint motion for any rig on Wan 2.2 I2V-A14B with LoRA. Inputs: rig, a rendered image and its 2D joints [https://arxiv.org/html/2610.28632] | No release stated | **No (watch).** Its design matches our "frame 1 is our render" idea closely. Limits: static camera, training rigs skew to bipeds, no contact handling |
| SkelMo (CityU HK; 2026-06) | Driving video (may be generated) + rigged mesh → joint positions → IK. Trained on humans, stylized humanoids, quadrupeds; clips up to 40 frames [https://arxiv.org/html/2606.01518] | Project page only | **No** |
| AnimaSpark (2026-06) | Renders mesh + skeleton layers, generates video, tracks the 2D joints, lifts to 3D [https://arxiv.org/abs/2606.10988] | No code link | **No** |
| AKD (UCLA, NVIDIA; CVPR 2025) | Score distillation from a video diffusion model straight into a rigged asset's joint angles [https://research.nvidia.com/labs/cosmos-lab/akd/] | Not verified | Research. Needs a large video model in the loop |
| ActionMesh (Meta; CVPR 2026) | Video → animated mesh as vertex deformation, rig-free [https://huggingface.co/facebook/ActionMesh/blob/main/README.md] | Code public | **No for us:** no skeleton out, and it needs ≥32 GB VRAM |
| HY-Motion 1.0 (Tencent; 2025-12-30) | Text to human motion, 1B parameters | "tencent-hunyuan-community" licence [https://huggingface.co/tencent/HY-Motion-1.0]. Whether it excludes the EU, as other Hunyuan licences do, is [unverified] | **No:** needs 24-26 GB, human skeleton, text only [https://github.com/Tencent-Hunyuan/HY-Motion-1.0] |

**What Tripo and Meshy actually offer (November 2026):**

- **Tripo:** a `retarget` endpoint that applies **preset** animations (100+, of which 90+ are biped) to a model rigged by Tripo's own Auto Rig, at 10 credits per animation, with GLB/FBX output and an in-place option [https://developers.tripo3d.com/en/models/animation; https://developers.tripo3d.com/en/docs/animations-retarget]. It has no text-to-motion and no video-to-motion. A partner page lists video-to-animation as research only [https://80.lv/partners/tripo].
- **Meshy:** preset library actions at 3 credits each, plus **text-to-motion**: 2-10 s, `prime` (FBX, 10 credits) or `swift` (BVH, 3 credits), for biped rigs only. Clips apply through the Animation API to a Meshy rigging task, and output fps can be set to 24/25/30/60 [https://docs.meshy.ai/api/text-to-motion; https://docs.meshy.ai/api/animation]. The Animation API does not take a user-uploaded rig. A text-to-motion clip can be downloaded as a standalone FBX/BVH and retargeted ourselves. Its style (generic mocap-like or not) is [unverified].

## 5. The do-it-yourself route: track our known rig through the video

Puppeteer's animation stage is the published version of this route, and it is the right baseline. Its recipe [paper, §video-guided animation: https://arxiv.org/html/2508.10898v1]:

1. Render the rigged mesh from a chosen view as frame 1. Generate an image-to-video clip of about 5 s; the authors generate several and keep the clearest. Extract frames at 10 fps.
2. Per frame, optimize root translation, root rotation (quaternions) and each joint's rotation. Frame 1 is fixed at the rest pose. No neural network parameters are trained.
3. Losses: RGB, mask, optical flow and depth (scale/shift-aligned) through a PyTorch3D render, plus the reprojection of 3D joints and vertices onto CoTracker3 tracks. Visibility is set on frame 1 by ray casting. Smoothness weights are 3-4 orders of magnitude below the other terms.
4. Cost: about 20 min on one A100 for a 10K-vertex mesh and a 5 s clip. A 70K-vertex mesh took about 90 min. Time scales roughly linearly with frames.

Changes for our use:

- **Our rig instead of theirs.** The input is `mesh.obj` + `rig.txt` [repo README], so a Blender export of our skeleton plus a decimated proxy mesh should fit. Adding Unity Humanoid joint limits and our IK helpers as constraints would be new code.
- **Licence-clean components:**

  | Role | Puppeteer default | Commercial-safe swap |
  |---|---|---|
  | Point tracker | CoTracker3, mostly CC-BY-NC [https://github.com/facebookresearch/co-tracker] | TAPNext or TAPNext++, code and checkpoints Apache-2.0 [https://github.com/google-deepmind/tapnet]. TAPNext++ claims about 40× longer stable tracking and re-detection after occlusion [https://arxiv.org/pdf/2604.10582] |
  | Depth | Video Depth Anything Large, CC-BY-NC, 23.6 GB in FP16 | Video Depth Anything Small, Apache-2.0, 6.8 GB in FP16 at 32×518² on an A100 [https://github.com/DepthAnything/Video-Depth-Anything]. Depth Anything 3 Base is reportedly Apache-2.0 too, but Large's licence is contested [third-party] |
  | Flow | DPFlow | Licence not checked |

  AllTracker's licence conflicts between MIT (model card) and CC-BY-NC (demo Space) [https://huggingface.co/aharley/alltracker/blob/main/README.md], so avoid it until the GitHub file is read. On 2026 benchmarks, Track-On variants and TAPNext edge out CoTracker3 by a few points [third-party leaderboard: https://www.sota2.com/research/sota/point-tracking-on-davis-tap-vid]. Whether a CC-BY-NC tool's *output* may ship in a commercial game is a legal grey zone; the swaps avoid the question.
- **Pinning both ends.** Seedance's `last_frame` lets the clip end on another of our approved key poses. The fitted motion then runs from one owner-approved pose to the next.
- **Using the fit as spacing, not as poses.** Keep our Opus key poses at their ticks and take only the *timing, arcs and overlap between them* from the fitted curve. This attacks the stated problem (robotic in-betweens) without handing pose authority to the video model. This is my proposal, not something a paper tested.
- **12 GB card.** No VRAM figure is published for the animation stage. Puppeteer ran on an A100. With VDA-Small, a decimated mesh and short clips it may fit, but that is [unverified]. Running it on a rented GPU would add cost.

Known pitfalls, from the Puppeteer authors and the constraints above:

- **Fast motion:** "Rapid motion with large joint rotations is hard to align precisely" [paper]. Our attacks are exactly this. Sampling 24 fps video at 10 fps, as Puppeteer does, would discard a 0.3 s attack almost entirely, so we would track every frame and still have only about 7 frames for a 0.3 s move. Slow-motion prompting plus retiming is the obvious mitigation and is [unverified].
- **Motion blur and temporal inconsistency** in generated video "degrade tracking" [paper]. This is also the off-model failure: when the video model morphs the character, the tracks follow pixels that no longer belong to our mesh.
- **Occlusion:** "single-view optimization struggles when key joints stay occluded throughout" [paper]. A second generated view would need the two generations to agree in 3D, which video models do not guarantee. AnimaX trains for multi-view consistency for this reason.
- **Depth ambiguity:** monocular depth is relative and gets scale/shift alignment, so forward and back motion (a jab toward camera) is weakly constrained. Choose a side view for attacks.
- **Parts without skeleton DoF:** "fine-scale deformations, such as hair or cloth, are not captured" [paper]. Our tail and cloth chains have joints, so they will fit, but noisily. Rigid props (sword, plank, shell) are not modelled as such.
- **Realism bias:** a faithful fit reproduces the video's physics. If Seedance's motion reads realistic or floaty, the fit will too. This is the owner's existing objection to mocap.

## 6. Evidence from practice

- **I found no first-hand report** (devlog, postmortem, forum thread with results) of a game shipping animation made as AI video → video mocap → retarget, and none on cartoon-style generated footage specifically. Searches turned up vendor and listicle content only. The gist of that content is that output needs cleanup for jitter, foot sliding and wrong limbs, usually in Cascadeur [third-party: https://zekaiwork.com/ai-tools/deepmotion/; https://www.strayspark.studio/blog/ai-mocap-indie-developers-2026-comparison]. Treat it as unverified.
- **The best real evidence is the research above:** Puppeteer's results on stylized Objaverse characters driven by Kling/Jimeng videos, with the failure list in §5. SkelMo trains on stylized humanoids but evaluates on its own 100-model set. JCA's NVIDIA authors still list biped-skewed training and a static camera as limits in October 2026.
- **Disconfirming signal:** Wan Animate and Kling Motion Control extract *human* pose from the driving clip, and some Kling users add "cartoon, anime" to negative prompts to keep realism [third-party]. So the motion-transfer tools are tuned toward realistic humans, the opposite of our style target.

## Recommendation

1. **Trial A (first, about a day of agent work plus about $3-5 of Seedance):**
   - Take one fighter and one move that already has approved key poses.
   - Render frame 1 and the last key from a side camera, then generate 2-3 Seedance 2.5 first-and-last-frame takes at 720p; also try a slow-motion prompt.
   - Fit with Puppeteer's animation stage, with TAPNext and VDA-Small swapped in, on the real rig.
   - Compare three versions in the 360 move review: (a) the current clip, (b) the raw fit, (c) our keys with the fit's spacing between them.
2. **Trial B (same clips, about an hour):** MoCapAnything V2's free HF demo with the character's FBX, as a learned baseline that needs no optimization setup.
3. **Skip for now:**
   - SMPL-based open models: licence.
   - Commercial mocap services: human solvers, unproven on our proportions. Optionally run one Rokoko free-tier pass to confirm.
   - Tripo and Meshy animation: presets only, on their own rigs.
4. **Watch:** NVIDIA JCA (code release) and AnimaX (code still "Coming Soon"). Either would replace the optimization step with a single forward pass on our rig.
