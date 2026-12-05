# AI Fake Video Detection Through Cloth Simulation

This project detects AI-generated videos of humans by analyzing whether clothing
motion obeys real physics, rather than relying on generator-specific visual
artifacts. Fabric dynamics (gravity, stretch, draping, collision with the body)
are governed by well-understood physical principles that generative video
models don't explicitly simulate, so this approach aims to be
generator-agnostic — able to generalize to newer or unseen generators rather
than overfitting to one model's cosmetic fingerprints.

## Pipeline Status

- [x] Phase 1: Frame extraction from video (30fps)
- [x] Phase 2: Cloth segmentation (SAM2 video predictor, box-prompted upper/lower
      garment masks) and body pose extraction (MediaPipe)
- [x] Phase 3: Cloth point tracking with periodic re-seeding (CoTracker3)
- [~] Phase 4: Physics-based cloth simulation and residual computation —
      implemented and tested; on the current 14-video dataset the residual does
      **not** yet separate real from fake once camera framing is controlled
      for. See [PHASE4_LOG.md](PHASE4_LOG.md) and [PHASE4_PHYSICS.md](PHASE4_PHYSICS.md).
- [ ] Phase 5: Classifier training and evaluation
- [ ] Phase 6: Demo interface

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for a log of problems hit during
development and what fixed each one.

---

# Setup Guide

Follow these steps in order, from the project root, in **Windows PowerShell**.
Total time is dominated by downloads (about 3 GB for PyTorch alone).

## 0. Prerequisites

| Need | Notes |
|---|---|
| Python 3.10 – 3.12 (64-bit) | Developed and tested with 3.12. Check with `python --version`. 3.9 and older, and 3.13 and newer, **will not install**: the pinned mediapipe 0.10.21 and torch 2.5.1 have no builds for them. |
| Git | Needed to clone SAM2 and CoTracker. |
| NVIDIA GPU + driver | Needed for SAM2 (Phase 2) and CoTracker (Phase 3). Check with `nvidia-smi`. No GPU? See [Running without a GPU](#running-without-a-gpu). |
| Free disk space | About 10 GB for packages and caches, plus room for your dataset and outputs. |

**Low on space on `C:`?** pip downloads and unpacks large wheels under
`%LOCALAPPDATA%\Temp` and `%LOCALAPPDATA%\pip\Cache`. To keep that on another
drive, run this in the same terminal before installing anything (it only lasts
for that terminal session):
```powershell
mkdir D:\pip-tmp -Force
$env:TEMP = "D:\pip-tmp"; $env:TMP = "D:\pip-tmp"; $env:PIP_CACHE_DIR = "D:\pip-cache"
```
Once everything is installed you can delete `D:\pip-tmp` and `D:\pip-cache`.

## 1. Create and activate a virtual environment

If `python --version` is outside 3.10 – 3.12 but a supported version is
installed, create the venv with it explicitly, e.g. `py -3.12 -m venv .venv`.
An existing `.venv` built on an unsupported Python must be deleted and
recreated; reinstalling packages into it will not work.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```
If activation is blocked, run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and retry.

Confirm you are using the venv's pip (the path must end in `.venv\...`):
```powershell
pip --version
```

## 2. Install PyTorch (do this before anything else)

```powershell
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```
- If it crashes with a `MemoryError` during caching, add `--no-cache-dir`.
- If `nvidia-smi` reports a newer CUDA version than 12.1, use a newer build tag
  such as `cu124` or `cu126` instead of `cu121`. A mismatch between the
  PyTorch build and the driver caused spurious out-of-memory errors during
  development (see TROUBLESHOOTING.md).

Verify — the second value must be `True`:
```powershell
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

## 3. Install the remaining Python packages

```powershell
pip install -r requirements.txt
```
`requirements.txt` deliberately does not list torch/torchvision (step 2 installs
them from PyTorch's own index) and pins `mediapipe==0.10.21` with
`protobuf>=4.25.3,<5`, `numpy==1.26.4` and `opencv-*==4.11.0.86`. Don't
"upgrade" those: mediapipe 0.10.30+ removed `mp.solutions`, mediapipe 0.10.21
requires `numpy<2` (OpenCV 5.x requires `numpy>=2`), and a mismatched protobuf
crashes `extract_pose.py`. (0.10.14 is no longer downloadable from PyPI for
Python 3.12 on Windows.)

## 4. Clone and install SAM2 and CoTracker

Clone SAM2 into `sam2_repo`, **not** `sam2` — naming it `sam2` collides with the
installed Python package.
```powershell
git clone https://github.com/facebookresearch/sam2.git sam2_repo
pip install -e ./sam2_repo

git clone https://github.com/facebookresearch/co-tracker.git cotracker_repo
pip install -e ./cotracker_repo
```
Installing these can change package versions. After both finish, run
`pip check` and fix anything it reports before continuing.

## 5. Download model checkpoints

```powershell
mkdir checkpoints, cotracker_checkpoints -Force
Invoke-WebRequest -Uri "https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_small.pt" -OutFile "checkpoints/sam2.1_hiera_small.pt"
Invoke-WebRequest -Uri "https://huggingface.co/facebook/cotracker3/resolve/main/scaled_offline.pth" -OutFile "cotracker_checkpoints/scaled_offline.pth"
```

## 6. Copy the SAM2 configs

The `configs/` folder is already in the repo. If it is missing:
```powershell
Copy-Item -Recurse sam2_repo/sam2/configs configs
```

## 7. Add your dataset

`dataset/` is not included in the repository. Create it yourself:
```
dataset/
  real/    <- real video files (.mp4, .mov, .avi, .mkv, .webm)
  fake/    <- AI-generated video files (same extensions)
```
Avoid trailing spaces in filenames (Windows silently drops them and frame
extraction then writes nothing).

## 8. Check the install

```powershell
python -c "import torch, cv2, mediapipe as mp, sam2, scipy; from cotracker.predictor import CoTrackerPredictor; print('cuda:', torch.cuda.is_available(), '| mediapipe pose:', mp.solutions.pose.Pose)"
```
If this prints without an error, the environment is ready.

---

# Running the Pipeline

Run from the project root with the venv active. Each step reads the previous
step's output folder.

## Phase 1 — Frames
```powershell
python extract_frames.py --input dataset --output frames --fps 30 --width 512
```

## Phase 2 — Segmentation and pose

**Annotate garment boxes** (interactive, needs a display): click-and-drag a box
around the upper garment, then the lower garment, per video. Use `--redo` to
re-annotate videos already in `prompts.json`.
```powershell
python annotate_prompts.py --frames frames --output prompts.json
```

**Segment garments with SAM2:**
```powershell
python segment_video.py --frames frames --prompts prompts.json --output masks --checkpoint checkpoints/sam2.1_hiera_small.pt --config configs/sam2.1/sam2.1_hiera_s.yaml
```
Keep `--config` as the package-relative path shown above, not an absolute path.

**Extract body pose:**
```powershell
python extract_pose.py --frames frames --output pose
```

## Phase 3 — Point tracking

**Sample seed points** (re-seeds a fresh grid every 15 frames so points lost to
body rotation are replaced):
```powershell
python sample_seed_points.py --masks masks --output seed_points --grid-size 8 --reseed-interval 15
```

**Track with CoTracker** (add `--limit N` to test on a few videos first):
```powershell
python track_points.py --frames frames --seed-points seed_points --output trajectories --checkpoint cotracker_checkpoints/scaled_offline.pth
```

**QC check** (visibility, mask containment and jump rates against 90%
thresholds; inspect flagged videos with `visualize_frames.py`):
```powershell
python qc_trajectories.py --trajectories trajectories --masks masks --frames frames
```

## Phase 4 — Physics simulation and features

```powershell
# 1. Fit each video's own cloth material (add --quick for a fast coarse pass)
python fit_material.py --trajectories trajectories --pose pose --output material_fits.json

# 2. Simulate cloth driven by the real skeleton motion
python run_simulation.py --all --trajectories trajectories --pose pose --output simulated_trajectories --material-fits material_fits.json

# 3. Build the per-segment feature table
python compute_features.py --trajectories trajectories --simulated simulated_trajectories --pose pose --material-fits material_fits.json --output phase4_features.csv

# 4. Analyse real-vs-fake separation (add --plots for feature_plots.png)
python analyze_features.py --features phase4_features.csv
```
Optional checks:
```powershell
python quick_residual_check.py --video "real/<video name>"      # numeric gap for one video
python visualize_simulation.py --video "real/<video name>"      # overlay simulated vs observed points
python batch_residual_check.py                                    # raw vs size-normalised residual, all videos
python calibrate_physics.py --quick                               # fit global gravity/stiffness/damping on real videos
```

---

# Running without a GPU

- **Phase 3 tracking:** use `track_points_lk.py` (classical Lucas-Kanade
  optical flow, CPU only) in place of CoTracker:
  ```powershell
  python track_points_lk.py --frames frames --seed-points seed_points --output trajectories
  ```
- **Phases 1–3 on Google Colab:** `fyp_pipeline_colab.ipynb` runs them on the
  free T4 GPU and mounts Google Drive so data survives disconnects. Create
  `MyDrive/FYP/` containing `dataset/` and `prompts.json`, upload the pipeline
  scripts to `MyDrive/FYP/scripts/`, then run the notebook's cells in order.
  When re-uploading a changed script, delete the old copy first — Colab saves
  the new one as `name (1).py` and the cell keeps running the old file.

# Common problems

| Symptom | Fix |
|---|---|
| `ERROR: No matching distribution found for torch==...+cuXXX` | Install torch from the PyTorch index (step 2); don't put `+cu` pins in `requirements.txt`. |
| `ResolutionImpossible` mentioning protobuf | Keep `protobuf>=4.25.3,<5` with `mediapipe==0.10.21`. |
| `ResolutionImpossible` mentioning numpy | Keep `numpy==1.26.4` and `opencv-*==4.11.0.86`; mediapipe 0.10.21 needs `numpy<2`. |
| `No matching distribution found for mediapipe==0.10.14` | That version was removed from PyPI; pull the latest `requirements.txt` (pins 0.10.21) and reinstall. |
| `ModuleNotFoundError: No module named 'sam2'` | The clone folder must be `sam2_repo`, then `pip install -e ./sam2_repo`. |
| `torch.cuda.is_available()` is `False` | Wrong venv active, CPU-only torch, or driver/build mismatch — recheck step 2. |
| CUDA out-of-memory with GBs free | Driver mismatch (reinstall with a newer `cuXXX` tag) or a stuck driver state (full reboot). |
| Screen flickers / crash during tracking | Don't open File Explorer thumbnail views on frame folders while a GPU job runs. |
| `C:` fills up during install | Use the cache/temp redirect in step 0. |

More detail on each is in [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

---

# Project Structure

| File | Purpose |
|---|---|
| `extract_frames.py` | Phase 1 — extracts frames from raw videos at a fixed fps |
| `annotate_prompts.py` | Phase 2 — interactive box-prompt annotation tool (local only) |
| `segment_video.py` | Phase 2 — SAM2 video predictor, upper/lower garment masks |
| `extract_pose.py` | Phase 2 — MediaPipe Pose skeleton extraction |
| `sample_seed_points.py` | Phase 3 — samples garment tracking points with periodic re-seeding |
| `track_points.py` | Phase 3 — CoTracker3 tracking |
| `track_points_lk.py` | Phase 3 — CPU-only Lucas-Kanade alternative |
| `qc_trajectories.py` | Phase 3 — automated QC checks on tracked trajectories |
| `cloth_simulator.py` | Phase 4 — mass-spring cloth simulator |
| `fit_material.py` / `calibrate_physics.py` | Phase 4 — per-video and global physics-constant fitting |
| `run_simulation.py` | Phase 4 — simulates cloth from tracked skeleton motion |
| `compute_features.py` | Phase 4 — per-segment feature table (`phase4_features.csv`) |
| `analyze_features.py` | Phase 4 — real-vs-fake separation analysis |
| `quick_residual_check.py` / `batch_residual_check.py` | Phase 4 — residual sanity checks |
| `visualize_*.py` | Utilities — annotated images/overlays for manual review |
| `fyp_pipeline_colab.ipynb` | Consolidated Colab notebook for Phases 1-3 via Google Drive |

**Folders excluded from this repo (generated locally, see `.gitignore`):**
`dataset/`, `frames/`, `masks/`, `pose/`, `seed_points/`, `trajectories/`,
`checkpoints/`, `cotracker_checkpoints/`, `sam2_repo/`, `cotracker_repo/`,
`.venv/`, `fyp_env/`, `sanity_checks/`, `frame_review/`, `visualizations/`.
They are regenerated locally (or on Colab) by following the steps above.
