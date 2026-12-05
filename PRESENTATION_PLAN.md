# FYP-1 Defense — Slide-by-Slide Presentation Plan (7–10 min)

## Context
Mid-year (FYP-1) progress defense of "AI Fake Video Detection Through Cloth Simulation".
Audience: FYP evaluators (technical, skeptical, time-limited). Goal: convince them the
*idea* is sound, the *scope* is deliberate, and the completed phases were engineered with
judgement (every pivot justified). Phases 1–2 (frames, garment segmentation) are shown as
**done with evidence**. Pose estimation onward is shown as **under research: methodology
and workflow only, no results**.

### Required presentation format (from the department)
The talk must cover, in this order:
1. Problem statement and elaboration
2. Scope: what is part of the project and what is not
3. Goals: achieved and future
4. Development / R&D: review of related applications; overview of the system architecture
   and design, including important requirements, constraints and limitations; summarized
   literature review; methodology of work
5. Prototype, or data collection and preprocessing for experiments

| Format item | Slides |
|---|---|
| 1. Problem statement & elaboration | 2, 3, 4 |
| 2. Scope | 5 |
| 3. Goals achieved / future | 6 (achieved), 18 (future) |
| 4. Related applications + literature review | 7, 8, 9 |
| 4. Architecture & design | 10 |
| 4. Requirements, constraints, limitations | 11 |
| 4. Methodology of work | 12, 15, 16, 17 |
| 5. Data collection, preprocessing & prototype | 13, 14 |

Delivery rule of thumb: ~130 words/min spoken, one idea per slide, visuals > bullets
(max 3–4 bullets, ≤8 words each). Each pivot slide follows **Tried → Problem → Fix → Why**.

Reusable visuals already in repo: `report/figures/method_full_pipeline.png`,
`method_pipeline.png`, `method_massspring.png`, `method_residual.png`, `arch_highlevel.png`,
`ui_annotate.png`, `ui_isolate.png`, `ui_simulate.png`, `ui_result_fake.png`;
`cotracker_repo/assets/teaser.png`, `sam2_repo/assets/model_diagram.png`.

## Technical correction to make before building slides
The brief says "pose estimation by tracking points using CoTracker3". In the code these are
two separate steps (README.md, Phase 2/3):
- **Pose** = MediaPipe Pose → body skeleton joints (shoulders, elbows, hips, knees).
- **CoTracker3** = tracks a grid of points *on the cloth* across frames (re-seeded every 15 frames).
Present them as two steps. Evaluators who know CoTracker will catch the conflation.
Both steps, MediaPipe pose **and** CoTracker3 cloth tracking, are presented as
**under research** (methodology only, no results).

---

## Slide flow (19 slides, ~11:10: over the limit, see slide 7 note)

### 1. Title — 0:10
Title, names, supervisor. No logo.
Say: one-line hook — "Can physics catch what pixels can't?"

### 2. Problem Statement — 0:35  *(Format 1)*
Visual: one real vs one AI-generated frame side by side; ask "which is fake?"
Points: text-to-video models (Sora, Veo, Kling) now photorealistic; detectors trained on
one generator's artifacts break on the next generator.
Statement (one line on slide): *"We need a detector that relies on something generators
do not model, so it works on generators it has never seen."*

### 3. How Video Generators Work — 0:30  *(Format 1)*
Visual: flow diagram, text prompt → random noise → denoise step by step → video frames.
- Trained on millions of videos: pixels only
- Learns what motion looks like
- Each frame: statistically plausible pixels
Callout: *"Generators model appearance, not forces: no gravity, no material, no Newton."*

### 4. Why Cloth? — 0:30  *(Format 1)*
Bullets on the left; photo of loose clothing in motion on the right (dummy Unsplash image until a dataset frame is added).
- No fixed geometry: hard to keep consistent
- Obeys known physics: gravity, stretch, damping
- Driven by the body: predictable from the skeleton
- Physics is the same for every generator

### 5. Scope: In and Out — 0:35  *(Format 2)*
Two columns.
- **In scope:** fully AI-generated videos of one moving, clothed person; upper and lower
  garment visible; pipeline on local GPU or Colab; real/fake verdict with evidence.
- **Out of scope:** deepfakes (face swap / lip-sync on real footage, where cloth is real),
  videos with no person or no visible clothing, audio, real-time / live streams.
Say: this pre-empts "why not deepfakes?" — the body and cloth there are genuine.

### 6. Goals Achieved (FYP-1) — 0:30  *(Format 3)*
Four tiles with green checks: frame extraction at 30 fps; garment segmentation with
SAM 2.1 + box prompts; reproducible pipeline on local GPU and Colab; Deliverable II
(requirements, design, methodology) documented. Future goals are on slide 15.

### 7. R&D: Related Applications & Literature Review — 0:45  *(Format 4)*
Three columns, with a one-line "gap" at the bottom.
- **Related applications:** Intel FakeCatcher (face blood-flow signal), Microsoft Video
  Authenticator (blending artifacts), commercial detectors such as Hive and Reality
  Defender (learned artifacts). All look at faces or pixel artifacts, not body physics.
  *(Not in the report: team to verify these before presenting.)*
- **Generators vs physics:** Physics-IQ, VideoPhy, Kang et al. → generators fail physical
  laws even when photorealistic.
- **Detectors:** FaceForensics++, Wang et al., Ojha et al. (appearance) and Sarkar et al.
  (shadows, geometry). Appearance-based detectors do not generalise to new generators.
- **Gap:** no detector uses cloth dynamics as a generator-agnostic signal.
Say: tools we build on — SAM 2, BlazePose, CoTracker3; cloth models — Baraff & Witkin,
Provot, position-based dynamics.

### 8. Competitor Analysis — 0:45  *(Format 4)*
Table: competitor | what it checks | limitation | our difference.
- Intel FakeCatcher: face blood flow; needs a visible face → we use body and clothing.
- Microsoft Video Authenticator: face-swap blending edges; real footage only → fully
  generated video has no blend edge, we test physics.
- Hive, Reality Defender: learned artifacts; retrain per generator, score only → same
  physics for every generator, explains when and why.
- Sarkar et al.: physical consistency in still images → we build on it with moving cloth.
Closing line: no published detector uses cloth physics on AI-generated videos of people.
*(Competitor descriptions are not from the report: verify before presenting.)*

### 9. Literature Review — 0:45  *(Format 4)*
Table condensed from `report/chapters/ch3_literature.tex`: work | finding | limitation |
how we build on it. Rows: Physics-IQ; VideoPhy; Kang et al.; Ojha et al. + Wang et al.;
Provot + Baraff & Witkin; SAM 2 + BlazePose + CoTracker3.

### 10. System Architecture & Design — 0:40  *(Format 4)*
Visual: `report/figures/arch_highlevel.png` (layers: presentation, perception, motion,
physics & features, decision, data storage).
- Pipeline of independent stages
- Stages exchange data through stored files
- Pretrained models reused (SAM 2.1, MediaPipe, CoTracker3)
- GPU-heavy stages can run on Colab

### 11. Requirements, Constraints & Limitations — 0:40  *(Format 4)*
Three columns.
- **Key requirements:** segment upper + lower garment every frame; track garment points
  with quality checks; verdict + confidence + implausible timestamps; run on an ~8 GB GPU
  or Colab; no video sent to third parties.
- **Constraints:** small dataset (9 real, 5 fake); laptop-class GPU (~8 GB) or free Colab;
  2D video of 3D cloth; one academic year.
- **Limitations:** one person per video; manual box prompts per video; tight clothing
  gives little free fabric; camera roughly still.

### 12. Methodology: Pipeline Overview — 0:30  *(Format 4)*
Visual: `report/figures/method_full_pipeline.png` with phases colour-coded
**green = done** (Frames, Segmentation), **amber = under research** (Pose, CoTracker3
cloth tracking, Physics, Classifier).
Say: iterative method — decide → test on 2 contrasting videos → full batch → audit;
every problem logged. Roadmap for the rest of the talk.

### 13. Data Collection & Preprocessing — 0:40  *(Format 5)*
- **Dataset:** 14 videos of one person in motion (9 real, 5 AI-generated), sorted into
  `real/` and `fake/` folders.
- **Frame extraction:** tried 10 fps → 100 ms gaps miss cloth swings; moved to **30 fps**
  (33 ms), resized to 512 px width, numbered filenames for SAM 2.
Visual: timeline of one swing sampled at 10 vs 30 fps.

### 14. Prototype: Garment Segmentation — 0:55  *(Format 5)*
Tried → Problem → Fix → Why.
- **Tried YOLOv8 / YOLOv11** → detects the whole person, no "cloth" class.
- **Switched to SAM 2.1** video predictor: pixel masks propagated across frames.
  GPU issues (false OOM, PyTorch–CUDA mismatch) solved.
- **Point prompts** gave whole-body or empty masks → **user draws one box** per garment on
  the first frame; SAM 2.1 tracks it through the video.
Visual: `report/figures/ui_annotate.png` → `ui_isolate.png` (box → mask).
Say: manual box = seconds per video, large accuracy gain.

### 15. Under Research: Pose & Cloth Point Tracking — 0:40  *(Format 4, methodology)*
Label slide clearly "Methodology (in progress)".
- **Why reference points:** cloth moves *because* the body moves.
- **Pose:** MediaPipe skeleton joints per frame → the "driver".
- **Cloth tracking:** CoTracker3 follows a grid of points on the garment mask; re-seeded
  every 15 frames so points hidden by rotation are replaced; automatic quality checks.
Visual: `cotracker_repo/assets/teaser.png` or skeleton + dot grid overlay sketch.

### 16. Under Research: Physics Simulation & Classifier — 0:45  *(Format 4, methodology)*
- Cloth as a **mass-spring mesh** (`method_massspring.png`): F = m·a, gravity,
  Hooke's law springs, damping; points near joints anchored to the skeleton.
- Simulate how the cloth *should* move given the real body motion, compare to how it
  *does* move → **residual** (`method_residual.png`) + features: stretch, drape vs
  gravity, acceleration smoothness, gravity-violation rate.
- Features → interpretable **classifier → real / fake**, evaluated per video on
  held-out generators; verdict reported with timestamps.
Say: "Real cloth obeys physics so the gap is small; generated cloth has no physics, so the
gap should be larger." No numbers shown (per decision).

### 17. Under Research: Model Training & Verdict — 0:40  *(Format 4, methodology)*
Visual: flow, physics features per segment → average per video → train classifier
(logistic regression) → leave-one-video-out evaluation → verdict; plus the planned verdict
screen (`ui_result_fake.png`).
- Trained on physics features: residual, strain, drape, gravity law, smoothness
- Video is the unit: no segment leakage
- AUC, confound checks, held-out generators
- Output: real / fake, confidence, timestamps, law violated

### 18. Future Work (FYP-2) — 0:35  *(Format 3)*
Two columns.
- **Research roadmap:** validate pose and cloth tracking; physics simulation and features;
  classifier with confidence score; explainable report and demo UI; test on unseen generators.
- **Dataset:** loose clothing (dresses, skirts, scarves); subject fills the frame; matched
  framing between real and fake; 30+ videos per class; fakes from several generators.

### 19. Questions — 0:10
One-sentence takeaway: *"We detect fake videos by checking physics, not pixels."*
Then "Questions?".

Total ≈ 9:40. If running long, merge slides 3 and 4 and shorten slide 7 to the gap line.

---

## Delivery notes
- Open with the "which is fake?" question — gets evaluators engaged in first 30 s.
- Pivot slides (11, 12): say the failure out loud — it shows engineering judgement.
- Never read bullets; bullets are cues, the sentence is spoken.
- Rehearse with a timer twice; checkpoints: slide 7 at ~3:00, slide 11 at ~5:30.

## Prepared Q&A (backup slides or verbal)
1. *Why not just a deepfake detector?* → those target face artifacts; fully generated video
   has no "original" to compare, and artifacts change per generator.
2. *Manual boxes aren't scalable?* → one box per garment per video; automation tested and
   reduced accuracy; future work.
3. *2D video, but cloth is 3D?* → acknowledged simplification; comparison is consistent
   across real and fake, so the classifier learns relative differences.
4. *Tight clothing has little free fabric?* → scope favours loose garments; dataset plan
   targets dresses, skirts, loose shirts.
5. *Dataset size?* → current set is small (9 real / 5 fake); expanding in FYP-2 with framing
   matched between classes.
6. *Generators will learn physics?* → then the detector still forces them to pay the cost
   of real simulation; and features are generator-agnostic.

## Implementation

Built locally as `presentation/FYP1_Defense.pptx` (16:9, 19 slides, simple theme:
all-white slides with no card backgrounds or filled boxes, Calibri, one teal accent; green
"Completed" and amber "Under research" status labels as plain text). Speaker notes on every slide hold
the timing and the "Say" lines above. Figures come from `report/figures/` and
`cotracker_repo/assets/teaser.png`.

Dummy images to replace (each is captioned "dummy" on the slide):
- Slide 2: two Unsplash photos standing in for a real and an AI-generated frame.
- Slide 4: Unsplash photo of loose clothing in motion.
- Slide 12: crop of SAM 2's own example masks (`sam2_repo/assets/sa_v_dataset.jpg`);
  replace with `visualize_masks.py` output.

Still to add by hand: team and supervisor names on slide 1.

### Design versions
- **`presentation/FYP1_Defense_final.pptx`: the deck to present.** v3 content (slide order,
  citations, References slide, green/amber phases) in the first design: teal accent, grey
  cards, filled boxes, status pills, dark navy title and closing slides.
- `presentation/FYP1_Defense.pptx`: hand-edited source deck.
- `presentation/FYP1_Defense_v2.pptx`: navy serif titles, coral accent.
- `presentation/FYP1_Defense_v3.pptx`: monochrome "SIMPLE." style (Century Gothic titles,
  letter-spaced kickers). Phases coloured green (completed) and amber (under research) on the
  status labels and pipeline boxes. Adds slide 19, **References** (IEEE style, from
  `report/references.bib`), with citation numbers [1]–[12] on the competitor, literature and
  related-applications slides. 20 slides.

## Verification
- Every technical claim traced to README.md, TROUBLESHOOTING.md, PHASE4_LOG.md and
  `report/chapters/` (related applications on slide 6 excepted: team to verify).
- Each of the 5 required format items has at least one slide (see mapping table).
- Timed rehearsal lands between 8 and 9:30 min.
- No Phase 3/4 numbers appear on any slide.
