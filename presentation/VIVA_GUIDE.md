# DripDetector.io — Viva Guide (FYP-1)

Prepared for the team presenting tomorrow. Read Part 1 tonight, skim Part 2 for gaps,
and practise Part 3 out loud. Every number here comes from the repo (`PHASE4_LOG.md`,
`feature_analysis.txt`, `qc_report.json`, `calibration_result.json`, `report/chapters/`)
or the code itself.

---

## Part 0 — Fix before you present (5 minutes, do it tonight)

| Issue | Risk in the viva | Fix |
|---|---|---|
| **Slide 2 "Which is fake?" shows two real Unsplash stock photos** | An evaluator asks "which one is fake?" and the honest answer is "neither". | Replace with one real frame and one fake frame from the dataset (e.g. `real/Man jumping` and `fake/Man jumping`), and delete citations [16], [17]. If you can't, say upfront: "illustrative stock photos". |
| **Slide 4 photo, cover and closing photo panel are stock images [19]** | "Is this from your dataset?" | Say "illustrative image, credited as [19]", or swap in a dataset frame. |
| **Slide 14 "Garment mask" image is SAM 2's own example, not your output** | "Show us your mask." | Replace it with a `visualize_masks.py` overlay from your own data. |
| **Reference [15] Kling URL was not verified** | Minor. | Open `klingai.com` once to confirm it. |
| **Talk length ≈ 11+ minutes** | Cut off before Future Work. | Drop or skim slide 6 (it repeats slides 7–8). Rehearse with a timer. |
| **Have `PHASE4_LOG.md` open on the laptop** | You may be asked for evidence. | It holds every experiment and number in Part 1.4. |

---

## Part 1 — What you must know cold

### 1.1 The 30-second story

> Video generators learn what motion *looks like* from pixels, not the forces that cause it.
> Clothing is driven by the body and obeys well-known physics (gravity, stretch, damping),
> so given the real skeleton motion we can predict how real cloth *should* move. If the
> observed cloth departs from physics, the video is likely generated. Because physics
> doesn't change between Sora, Veo or Kling, the signal should hold on generators we
> have never seen, and we can say *when* and *which law* was broken.

### 1.2 Status: say it the same way every time

| Phase | What the slides say | The truth (know this) |
|---|---|---|
| 1 Frame extraction | Completed | Completed. 30 fps, 512 px, JPEG q95, `0000.jpg`. |
| 2 Garment segmentation | Completed | Completed. SAM 2.1 small + one box per garment; every video checked visually. |
| 2b Pose (MediaPipe) | Under research | Implemented and run on all videos. |
| 3 Cloth point tracking | Under research | Implemented: CoTracker3, re-seed every 15 frames, QC. 19 of 28 garment tracks pass QC outright; 9 flagged for review. |
| 4 Physics + features | Under research | Implemented and tested on 14 videos. **Pilot result: no physics feature separates real from fake once camera framing is controlled.** The cause is the dataset, not a proven flaw in the idea (see 1.4). |
| 5 Classifier | Under research | Only a leave-one-video-out *preview* exists; it is weak (35.7% accuracy). |
| 6 Report / UI | Under research | UI screens are designs (mock-ups), not a working app. |

**Golden rule:** never claim a result you don't have. If asked "does it work?", the
honest answer is the pilot finding in 1.4. Evaluators reward a team that found and
diagnosed its own confound. They punish a team caught overclaiming.

### 1.3 Numbers to memorise

| Item | Value |
|---|---|
| Dataset | 14 videos: 9 real, 5 AI-generated, one person each |
| Real content | Exercise and sport (boxing, knee thrust, side lunges, jumping, basketball) |
| Fake content | Mostly dancing, plus jumping and badminton |
| Frame rate / width | 30 fps / 512 px wide, aspect ratio kept |
| Why not 10 fps | 100 ms gaps miss cloth swings; velocity and acceleration get aliased |
| Segmentation | SAM 2.1 *small* (Hiera-S), box prompts on frame 1, propagated through video |
| Pose | MediaPipe Pose (BlazePose): 33 landmarks per frame |
| Seeds | 8×8 grid over each garment's mask bounding box; keep points inside the mask |
| Re-seeding | Every 15 frames (0.5 s), so the video is cut into 15-frame segments |
| Tracker | CoTracker3 offline (`scaled_offline.pth`); visibility threshold 0.6 (default 0.9 was too strict) |
| QC pass rule | Visibility ≥ 90% and mask containment ≥ 90%; jump rate also reported |
| QC result | 28 garment tracks: 19 PASS, 9 REVIEW; worst is `fake/man dancing` upper (visibility 0.68) |
| Mesh | Each point joined by springs to its k = 4 nearest neighbours; rest length from the seed frame |
| Anchors | Points closest to the skeleton, chosen by rank (20%), follow the body; they rotate and scale with the limb (two-joint local frame) |
| Integrator | Semi-implicit Euler, Δt = 1/30 s, 4 sub-steps per frame |
| Chosen constants | Gravity 400 / stiffness 320 / damping 16 (image units) |
| Subject size | Torso ≈ 62 px tall in real videos vs ≈ 134 px in fakes |
| Hardware | ~8 GB laptop GPU, or Google Colab (free T4) |

### 1.4 The pilot finding (the most important thing in this guide)

What happened on the 14 videos, in order. Know this story even if nobody asks.

1. **First result looked great, but it was wrong.** The raw pixel residual separated real
   from fake (fakes ~2× larger). Then an anchor audit showed that with the original 60 px
   anchor radius, **100% of points on real videos were pinned to the skeleton**, so no
   physics was running on them at all. Fix: choose anchors by rank (closest 20%), giving
   the same anchor/free split on every video.
2. **Every pixel-valued feature differed by ~2×; every dimensionless one by almost nothing.**
   That pattern is a *scale* difference, not physics. Measured: fake subjects are about
   twice as large in frame (torso 62 px vs 134 px; video-level AUC 0.867, p = 0.029).
3. **After dividing by torso length**, the residual's video-level AUC fell from 0.733 to
   0.556 (chance is 0.5).
4. **The physics model did not beat a "clothes glued to the body" baseline.**
   Skill = E_rigid / E_physics was 0.925 on real videos (above 1 would mean physics helps).
   Fitted stiffness always ran to the top of the search range.
5. **Material-independent laws** ("loose fabric hangs down, not up") also showed no
   separation: inversion-rate AUC 0.600, p95 hang angle AUC 0.622.
6. **Best scale-free features (video level):** strain rate AUC 0.689 (p = 0.30), drape
   angle 0.667. None are significant with 14 videos.
7. **Classifier preview** (logistic regression, 12 features, leave-one-video-out):
   accuracy 35.7% (5/14), AUC 0.711, p = 0.24. That is overfitting: 12 features on
   14 videos.

**Why this is a dataset limit, not proof the idea fails:**
- **Resolution:** the real torsos are ~62 px tall, so CoTracker's 1–2 px jitter is 15–25%
  of every distance. Measured "stretch" is 12% on *both* classes, which is tracker noise,
  not fabric.
- **Clothing:** mostly tight athletic wear, with little free-hanging fabric for physics to act on.
- **Framing:** the fakes are framed about 2× closer than the reals.
- **Size:** 9 vs 5 videos. No video-level test can reach significance at this size.
- **Content:** the fakes are mostly dancing, the reals mostly sport.

**What it changed:** the dataset requirements on the Future Work slide (loose clothing,
subject fills the frame, matched framing, 30+ videos per class, several generators,
same motions in both classes) come directly from this.

**One-line version for the viva:**
> "On our 14-video pilot the pipeline runs end to end, but once we controlled for camera
> framing no physics feature separated the classes significantly. We traced that to the
> dataset (small subjects, tight clothing, mismatched framing, n = 14), and the FYP-2
> dataset is designed to remove each of those causes."

---

## Part 2 — Concepts to bridge knowledge gaps

Short primers on anything an evaluator could probe. Each ends with the sentence to say.

**Diffusion video generators.** They start from random noise and repeatedly "denoise" it,
guided by the text prompt, until frames emerge (DDPM [18]). Sora uses a diffusion
transformer over spacetime patches [13]. They are trained to make pixels statistically
plausible; there is no physics engine and no explicit forces.
*Say:* "They model the distribution of how motion looks, not the dynamics that cause it."

**Deepfake vs fully generated video.** A deepfake edits a real video (face swap,
lip-sync), so the body and clothes are genuine and obey physics. A fully generated video
synthesises everything. *Say:* "Our signal only exists when the cloth itself was generated,
which is why deepfakes are out of scope."

**SAM 2 / SAM 2.1.** Promptable segmentation for images and video. You give a box or points
on one frame; it segments the object and propagates the mask using a memory of earlier
frames. It is zero-shot (no training for "clothing"). *Say:* "The box gives it a boundary;
a single point is ambiguous between shirt, person and background."

**MediaPipe Pose / BlazePose.** A lightweight network giving 33 body landmarks per frame
(x, y in pixels plus a relative depth and a visibility score); it tracks one person.
*Say:* "The skeleton is the driver: cloth moves because the body moves."

**CoTracker3.** A transformer that tracks many points *jointly* through a clip and outputs,
per point per frame, a position and a visibility. Joint tracking uses the correlation
between neighbouring points to survive brief occlusion. Optical flow (e.g. Lucas–Kanade)
only links frame pairs, so errors accumulate and points are lost at occlusions.

**Mass-spring cloth.** Cloth as particles joined by springs.
- **Gravity:** F = m·g, pulling down the image.
- **Hooke's law:** F = k·(current length − rest length) along the spring.
- **Damping:** v ← v·(1 − c·Δt), which removes energy like friction and air resistance.
- Newton: a = F/m.
- *Our version:* structural springs only (k = 4 nearest neighbours). No bending, shear,
  self-collision or body collision; a known MVP simplification.

**Semi-implicit (symplectic) Euler.** Update velocity first, then position using the
*new* velocity. It is far more stable for springs than explicit Euler. Implicit
integration (Baraff & Witkin [7]) allows huge steps but each step costs a linear solve.
We don't need big steps (4 sub-steps per 1/30 s frame), so the simple method is enough.

**Anchors.** Points nearest the skeleton are treated as "worn on the body": they follow
the real limb (translated, rotated and scaled with a two-joint local frame) and are not
simulated. Without anchors the simulated cloth would free-fall off the body.

**Residual and skill.**
- **Residual:** the mean distance between simulated and observed point positions.
- **Skill:** E_rigid / E_physics, the error of a "glued to body" prediction divided by the
  physics prediction's error. Above 1 means physics explains the motion better than rigid
  following.
- *Why skill exists:* minimising error alone always picks infinitely stiff cloth, because
  hugging the body is a decent prediction for *any* video, real or fake.

**AUC (area under the ROC curve).** The probability that a randomly chosen fake scores
higher than a randomly chosen real. 0.5 = chance, 1.0 = perfect. It is threshold-free and
not distorted by class imbalance (9 vs 5).

**Mann–Whitney U test.** A rank-based test of whether two groups differ, with no
normality assumption; it is mathematically tied to AUC. Used for the p-values.

**Video-level evaluation / pseudo-replication.** The 15-frame segments of one video share
the subject, camera and clothing, so they are not independent samples. Counting 274
segments as 274 samples inflates significance. *Say:* "The video is the unit, so n = 14,
not 274."

**Leave-one-video-out (LOO).** Train on 13 videos, test on the held-out one, repeat 14
times. It is the honest way to use every video for testing when data is tiny.

**L2-regularised logistic regression.** A linear model giving a probability. The L2
penalty shrinks the weights, which reduces overfitting. Its coefficients map to physical
features, so the verdict can be explained. Deep models need far more data.

**Confound.** A difference between classes that isn't the thing you claim to measure.
Here, subject size in frame and tracking quality. Check: if a non-physics *diagnostic*
feature (body size) separates the classes as well as your physics does, your physics
claim isn't supported.

**Normalisation by torso length.** Pixel distances scale with how close the camera is.
Dividing by the median shoulder-to-hip distance makes features comparable between close
and far subjects.

**Why gravity isn't 9.81.** The simulation runs in image units (px/s²), and the
pixel-to-metre scale is unknown and differs per video, so gravity had to be fitted. It
turned out to be unidentifiable: any value from 25 to 400 fit within 1%. That is
plausible for tight clothing, which is driven by the body far more than by its own weight.

**Why the "gravity law" features exist.** "Loose fabric hangs down, not up" holds for
every fabric whatever its stiffness, so it needs no simulation and no material fitting.
- **Inversion rate:** the share of samples where an edge that hung down at rest now points up.
- **p95 hang angle:** how far from vertical hanging fabric gets at its extremes.
- **Validated** on synthetic data: flipping 10% of frames reads 0.095; flipping 30% reads 0.286.

---

## Part 3 — Tricky questions with answers

Answers are what to *say*. Keep each to 2–4 sentences, then stop.

### A. Novelty and premise

**A1. "Isn't this just a deepfake detector? Those already exist."**
Existing detectors look at faces (FakeCatcher reads blood flow in facial pixels; Video
Authenticator finds face-swap blending edges) or at learned pixel artifacts. Fully
generated videos have no blend edge and may not show a face clearly. We test the physics
of the body's clothing instead, a different signal for a different problem.

**A2. "How do you know no one has done this?"**
Don't say "no one has". Say: "In our review we found physics-based detection only for
static cues such as shadows and perspective (Sarkar et al.) and benchmarks of generator
physics (Physics-IQ, VideoPhy). We found no published detector that uses cloth dynamics.
We'd welcome a pointer if you know of one."

**A3. "Generators are improving. What happens when they learn physics?"**
Kang et al. found generators imitate their closest training example rather than learning
physical laws, and scaling didn't fix it. Physics-IQ found physical understanding is
largely unrelated to visual realism. If generators do learn physics, the detector moves to
finer laws (material consistency over time), and the generator must pay the cost of real
simulation. It's an arms race, but physics is a harder target than pixel artifacts.

**A4. "Why cloth and not hair, water or shadows?"**
Clothing is present in almost every video of a person. It has no fixed shape, so it's
hard for a generator to keep consistent. Its motion is *driven by the body*, which we can
measure, so we have a reference to predict it from. Hair is a candidate for later; water
and shadows don't appear in most videos of people.

**A5. "Your title claims generator-agnostic. Have you tested an unseen generator?"**
No, not yet. It's a hypothesis, and it is the key FYP-2 test: train on some generators and
test on held-out ones. Physics is the same across generators, so the signal *should*
transfer, but we haven't shown it yet.

**A6. "Can real videos also break 'physics' as you measure it?"**
Yes:
- tracking errors
- motion blur
- slow motion or speed ramps
- camera shake
- people pulling or touching their clothes
- wind

That is why we report evidence and confidence rather than a hard rule, run quality control
on tracks, and why the classifier must learn the *normal range* of real videos rather than
expect zero residual.

### B. Scope and assumptions

**B1. "Why exclude deepfakes? They're the main threat."**
In a deepfake the body and clothing are real footage, so they obey physics, and our signal
doesn't exist there. Face-manipulation detection is a mature field (FaceForensics++); we
target the newer, less-covered case of fully generated people.

**B2. "What about tight clothing, or no visible clothing?"**
Tight clothing leaves little free fabric and gives a weak signal; that's one reason the
pilot was inconclusive. The system should *abstain* ("insufficient evidence") rather than
guess. The FYP-2 dataset deliberately includes loose garments.

**B3. "Multiple people? Moving camera?"**
Out of scope for now: MediaPipe tracks one person, and we assume a roughly still camera.
Anchors ride on the body, which absorbs some camera motion, but a panning camera adds
apparent motion to everything. Camera-motion compensation is future work.

**B4. "What if a video is 24 or 25 fps?"**
*Know this:* `extract_frames.py` samples to 30 fps by skipping frames, so 60 fps input
becomes 30 fps. But it does **not** add frames, so a 24 fps video keeps 24 fps while the
physics assumes Δt = 1/30 s.

*Say:* "Videos above 30 fps are downsampled correctly. For slower videos we need to use the
native frame interval in the physics; it's a known item to fix before FYP-2."
Check the native fps of your 14 videos tonight if you can.

**B5. "Video compression? Social-media re-encoding?"**
Compression adds blocking and noise, which raises tracker jitter. We haven't tested it.
Robustness to re-encoding is part of FYP-2 evaluation.

### C. Design choices (Phases 1–2)

**C1. "Why 30 fps? Why not 60?"**
At 10 fps the 100 ms gaps miss cloth swings, and velocity/acceleration get aliased. 30 fps
is the most common capture rate, giving 33 ms steps. 60 fps would mean more frames, GPU
memory and time, and many source videos are only 30 fps.

**C2. "Why resize to 512 px? Doesn't that lose detail you need?"**
It keeps SAM 2 and CoTracker inside ~8 GB of GPU memory. The trade-off is real: our real
subjects ended up ~62 px tall, which hurt measurement. That's why the dataset requires
subjects to fill the frame (torso ≥ ~150 px). Processing at higher resolution is an option
with more memory.

**C3. "Why not YOLO? YOLOv8 has a segmentation model."**
YOLOv8-seg does produce masks, but its pretrained classes (COCO) have *person*, not
*shirt* or *trousers*. It segments the whole person. Getting garments would mean training
on a clothing dataset. SAM 2 is zero-shot, separates upper and lower garments from a box,
and propagates masks through video with memory.

**C4. "Why manual boxes? That doesn't scale."**
It's one box per garment, drawn once per video: seconds of work. Automatic and
single-point prompts gave whole-body or empty masks. For scale, a clothing detector or
human-parsing model could draw the box automatically and SAM 2 would track it; that's a
planned extension.

**C5. "Why SAM 2.1 small, not large?"**
GPU memory: it fits an ~8 GB laptop GPU. The larger model is more accurate on small
objects and can run on Colab if needed.

**C6. "How do you know the masks are right?"**
Every video's masks and skeleton overlays were checked visually. Quality control on the
tracks also measures *mask containment* (share of tracked points inside the garment mask),
which cross-checks the masks and the tracks against each other.

**C7. "Why JPEG frames, not PNG?"**
SAM 2's video loader reads a folder of numbered JPEGs. Quality 95 keeps compression
artifacts negligible.

### D. Tracking (Phase 3)

**D1. "Why re-seed every 15 frames?"**
When the body turns, the seeded surface rotates out of view and those points are lost for
good, whatever the tracker. Re-seeding every 0.5 s replaces them with points on the
surface now visible. It's short enough to recover lost points, and long enough to measure
velocity and acceleration within a segment.

**D2. "Doesn't re-seeding break continuity?"**
Each 15-frame segment is analysed on its own, with its own rest shape, so features never
span a re-seed boundary. Per-video results are averages over segments.

**D3. "Why did you lower CoTracker's visibility threshold from 0.9 to 0.6?"**
With 0.9, visibility read as low as 14% on videos whose points stayed inside the mask 85%
of the time, so correct tracks were being discarded. At 0.6, visibility agreed with the
independent mask-containment check.

**D4. "How good is tracking? Show us numbers."**
Of 28 garment tracks (14 videos × 2 garments), 19 pass both 90% thresholds and 9 are
flagged for visual review. The worst is the fake "man dancing" upper garment, with
visibility 0.68. Fast motion is the main cause.

**D5. "Couldn't worse tracking on fakes look like 'bad physics'?"**
Yes, and we test for exactly that. Tracking quality (`visible_frac`) is logged as a
diagnostic feature; if it separates the classes as well as the physics features do, the
physics claim isn't supported. In the pilot it did (AUC 0.583 at segment level, similar
to the physics features). That's one reason we don't claim a result yet.

### E. Physics (Phase 4)

**E1. "Why a 2D simulation of 3D cloth?"**
Monocular video only gives 2D image motion; full 3D cloth reconstruction from one video is
an open research problem. Our anchors scale with limb length, which partly handles motion
toward or away from the camera. The comparison is applied the same way to real and fake,
so the classifier learns relative differences. Accepted limitation.

**E2. "Why a mass-spring model instead of FEM or position-based dynamics?"**
We need *measurable* parameters (stiffness, damping) to fit per garment. In
position-based dynamics, stiffness depends on solver iterations, not a physical constant.
FEM is far heavier and needs a 3D mesh and material model we can't observe. Mass-spring
(Provot) is the simplest model whose parameters mean something.

**E3. "Your simulation predicted worse than gluing clothes to the body. Doesn't that kill the idea?"**
It shows our *2D mass-spring model on this data* doesn't beat rigid following. Likely
causes:
- tight clothing that genuinely moves with the body
- tiny subjects with noisy tracks
- 2D projection
- drift over open-loop rollouts

That's why we added material-independent laws (the gravity law) that need no simulation.
The model is one feature family, not the whole method.

**E4. "Why fit stiffness/damping per video? Couldn't that fit fake motion too?"**
A different fabric genuinely has different stiffness, so one global value is wrong. To
stop over-fitting we fit on the first 30% of a video and evaluate on the remaining 70%,
and choose by *skill* over a rigid baseline, not raw error. Motion not produced by physics
should be fitted by no material better than the baseline.

**E5. "Why is stiffness always at the edge of your search range?"**
Because a stiffer model hugs the body, and hugging the body is a decent prediction for any
video. Raw-error minimisation therefore always prefers infinitely stiff cloth; we call it
the degeneracy. That's why we score by skill, and why we chose constants on plausibility
(keeping free motion alive) rather than raw fit.

**E6. "How do you choose anchors?"**
By rank: the fraction of points closest to the skeleton (20%) is anchored, the rest
simulated. A fixed distance threshold (60 px) had anchored 100% of points on small real
subjects, so no physics ran on them. Ranking gives every video the same anchor/free split.

**E7. "Why only k = 4 springs? Real cloth has shear and bending."**
The tracked points form an irregular cloud, not a grid; 4 nearest neighbours approximate
structural springs. Shear, bending and self-collision were left out deliberately for the
MVP and are listed as known simplifications.

**E8. "Why smooth before taking acceleration?"**
Acceleration is a second derivative; dividing by a small Δt twice turns 1–2 px of jitter
into huge spikes (values over 13,000 before the fix). A 3-frame moving average within runs
of visible frames, never across an occlusion, brought values to a consistent range.

**E9. "Why didn't you test 'sway correlates with angular acceleration'?"**
For any bounded motion, that correlation is negative by a mathematical identity
(integration by parts), so it would pass on fake video too. It measures nothing.

### F. Evaluation and results

**F1. "Do you have accuracy numbers?"**
Give the 1.4 one-liner. If pressed for figures:
- the classifier preview reached 35.7% leave-one-video-out accuracy (AUC 0.711, not
  significant), which is overfitting with 12 features on 14 videos
- no physics feature is significant at video level once framing is controlled

"We chose not to put pilot numbers on the slides because they reflect the dataset's
confounds, not the method."

**F2. "Your early residual showed a 2× gap. Why not report that?"**
Because we diagnosed it as camera framing: every pixel-valued feature differed by ~2×
because fake subjects are ~2× larger in frame. Dividing by torso length removed it
(AUC 0.733 → 0.556). Reporting it would have been reporting framing, not physics.

**F3. "Why logistic regression and not a neural network?"**
- 14 videos (planned 60+): too few for deep models.
- Interpretable coefficients map to physical laws, which gives explainability.
- The L2 penalty controls overfitting.

A deep model on raw video would also learn appearance shortcuts, which defeats the point.

**F4. "How will you prove generalisation?"**
Leave-one-*generator*-out: train on fakes from some generators, test on a generator never
seen in training. Report AUC per held-out generator.

**F5. "What sample size do you need?"**
At least 30 per class (60+ videos), from several generators, matched in motion and
framing. With 14, nothing at video level can reach significance.

**F6. "Class imbalance (9 vs 5)?"**
We use AUC, which doesn't depend on class balance, and leave-one-video-out. The new
dataset will be balanced.

**F7. "How do you avoid shortcut learning?"**
Build the dataset so shortcuts can't separate the classes:
- the same motions in both classes
- matched framing and resolution
- both loose and tight clothing in both classes
- several generators

Also check every feature against diagnostic confounds (subject size, tracking quality).

**F8. "How will you get fakes with matched framing?"**
*Suggested answer:* image-to-video generation from the first frame of our own real
recordings, so subject, background and framing match exactly. Prompts describe the same
motion. Use several generators (Sora, Veo, Kling, Runway and others, as access allows).
Record our own real videos with loose clothing for consent and licensing.

### G. Explainability and output

**G1. "How do you produce timestamps?"**
Features are computed per 15-frame segment. Segment *i* covers frames 15i to 15i + 14,
which is seconds 0.5i to 0.5i + 0.5 at 30 fps. The segments with the strongest violations
are listed with the law each breaks (e.g. fabric hanging upward, excessive stretch).

**G2. "Is the verdict screen real?"**
No, it's the planned interface (a design mock-up), labelled as such. Phase 6 is future work.

**G3. "What does 'confidence' mean?"**
The classifier's predicted probability. We'd calibrate it on held-out data so that "80%"
really means right about 80% of the time.

### H. Competitors and literature

**H1. "FakeCatcher claims 96% accuracy. Why would anyone use yours?"**
That figure is Intel's own, reported for face videos. FakeCatcher needs a clear face with
visible skin colour changes. Ours targets full-body generated video, needs no face, and
explains *where* physics broke. They're complementary signals, not rivals.

**H2. "Isn't Microsoft Video Authenticator discontinued or limited?"**
It was announced by Microsoft in September 2020 with limited availability, not as a public
tool. We cite it as representative of face-blending detection, not as a product we
benchmarked.

**H3. "Hive and Reality Defender detect AI video already."**
They're commercial, learned detectors that score content and attribute generators. They
must keep retraining as generators change, and they give a score, not a physical reason.
Physics is a generator-independent, explainable signal that could feed such systems.

**H4. "What did Sarkar et al. show and how do you build on it?"**
Generated *images* break projective geometry and shadow consistency, and detectors built on
those cues transfer across generators. We extend the idea from static geometry in one image
to the dynamics of a deformable material over time.

**H5. "What's the difference between Physics-IQ and VideoPhy?"**
- **Physics-IQ:** generators continue real physical events and are scored against what
  actually happened. Physical understanding is weak and unrelated to realism.
- **VideoPhy:** humans and an automatic rater judge whether videos obey physical
  commonsense; the best model passes 39.6%.

Both *measure* generators; neither is a detector. We turn the premise into one.

**H6. "Why cite cloth-animation papers?"**
They supply the physics model: Provot's mass-spring model and Baraff & Witkin's
particle-based cloth with implicit integration. We use them for *measurement* by fitting
their parameters to real footage, rather than for animation.

### I. Engineering and practicality

**I1. "How long does one video take?"**
Don't invent a number. "Segmentation (SAM 2) and tracking (CoTracker3) dominate; they run
on a laptop GPU or Colab. Per-video timing will be measured and reported in FYP-2." If you
know your actual timings, give them.

**I2. "What broke during development?"**
Pick two from `TROUBLESHOOTING.md`:
- CUDA "out of memory" with GBs free: a PyTorch–CUDA build mismatch (cu121 build vs a
  CUDA 13 driver). Fixed by reinstalling for cu126.
- CoTracker's hidden 0.9 visibility threshold, fixed by subclassing the predictor.

**I3. "Why Colab?"**
The ~8 GB laptop GPU was at its limit. Colab's free T4 runs Phases 1–3, with Google Drive
holding the data between sessions.

**I4. "Is any video sent to third parties?"**
No: processing is local or on our own Colab session, and the dataset isn't in the public
repository.

### J. Ethics

**J1. "What if you label a real video fake?"**
A false accusation harms the person shown. So the system reports evidence and confidence,
can abstain, and is meant to support a human reviewer, never be the sole basis of a
decision.

**J2. "Couldn't publishing your features help generator makers evade you?"**
Possibly. That's true of all detection research. Physics is costly to fake correctly, and
features are described at the level needed for evaluation.

**J3. "Consent and copyright of your videos?"**
Only videos we have the right to use; none are published. For FYP-2 we plan to record our
own real videos with consent.

### K. Traps hidden in your own slides

| Slide | The trap | Answer |
|---|---|---|
| 2 | "Which is fake?" with two stock photos | Fix it tonight (Part 0). |
| 3 | "Denoise step by step" for all generators? | Most current video generators are diffusion-based; the point is that they learn appearance, not forces. |
| 5 | "Runs on local GPU or on Cloud": which cloud? | Google Colab. |
| 6 vs 8 | The same competitors appear twice | Slide 6 is the overview; slide 8 is the detailed comparison. |
| 9 | "No video sent to third parties" vs using Colab | Colab is our own session and storage; nothing goes to an outside detection service. |
| 10 | Pose is amber but listed in the completed Phase 2 | Pose extraction runs; it's amber because its use as the simulation driver is still being validated. |
| 12 | "14 videos" | Be ready for "that's tiny": it was a pilot to build and debug the pipeline. |
| 13 | "Sampled at 30 fps" | B4 (videos below 30 fps). |
| 14 | "Tried YOLOv8 / YOLOv11" | C3 (YOLO-seg exists, but has no garment classes). |
| 15 | CoTracker image is from the CoTracker project | Say so; it's credited [10]. |
| 16 | "Tested on unseen generators" | Not yet: planned (A5, F4). |
| 17 | "Leave-one-video-out evaluation" | Know LOO (Part 2) and the preview result (F1). |
| 18 | "Goals Achieved" lists only Phases 1–2 | Pose, tracking and physics code also exist, but we only count goals as achieved once validated. |
| 20–22 | IEEE references | [1]–[12] are from the report; [13]–[27] are web, software and image sources with access dates. |

---

## Part 4 — How to handle the hard moments

- **You don't know:** "That's a good point we haven't tested. We'd approach it by X."
  Never guess a number.
- **They push on the negative pilot:** stay calm and make it a strength: "We built checks
  specifically to catch confounds, and they caught one. Without them we'd have reported a
  framing difference as a physics result."
- **They call the idea unproven:** agree. "It's a hypothesis with a working pipeline and a
  clear test plan. FYP-2 is the test."
- **Two teammates start answering:** agree in advance who owns which area:
  - problem and literature
  - Phases 1–2
  - physics and tracking
  - evaluation and future work
- **Questions mid-slide:** answer briefly, then "we cover more of that on slide N" and move on.
