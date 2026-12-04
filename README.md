# Does Relative Point Support Improve Trust under Sparse-LiDAR Shift?

## Team Members
- Rohan Ohlan

## Selected Track
Safety and Evaluation

## Abstract
LiDAR detectors can produce confident but incorrect 3D boxes when objects receive too few supporting points because of distance, occlusion, reduced sensor resolution, or point corruption. This project tests whether a lightweight post-hoc trust monitor can flag such unreliable predictions without retraining the detector.

Following the proposal feedback, the main detector is VoxelNeXt, a modern fully sparse detector, with PointPillars kept as a historical baseline. Both produce Car detections on clean and artificially sparsified KITTI point clouds (random dropout and simulated 32- and 16-line inputs). The monitor adds relative point support: the observed point count in a predicted box minus the count expected for a clean, correct detection at the same range and geometry. It is compared with native confidence, confidence plus range, and a post-NMS density-and-geometry baseline (LMD-lite), on a fixed candidate set with coverage-based selective risk.

The registered endpoint (risk at 80% coverage on 32-line input) was not met for either detector, and it turned out to be uninformative because 83–90% of candidates are incorrect. Secondary analyses show a small gain on clean data and a clear loss under heavy sparsity, because the clean-anchored expectation does not transfer. Full results are in `artifacts/kitti_ap_corrected/`.

An exploratory follow-up, suggested by the course instructor and run after the test was opened, fixes most of that transfer failure by learning the expected support on all densities (and, further, training the monitor on sparse scans). Once the monitor sees sparse data, though, relative support adds little over LMD-lite. The conclusion: relative support carries information, but a trust signal is only as good as its definition of normal.

## Demo video

https://github.com/user-attachments/assets/e71f5214-aecf-4cdb-8e07-8e8559f991ab

The video walks through real locked-test KITTI scans: a 64-line scan cut to 16 lines, a correct car that the clean-anchored monitor drops, a far car it rescues, the test-set tally (118 correct cars lost, 60 rescued at 16 lines), both anchoring fixes, the LMD-lite comparison and the takeaway. It is rendered frame by frame from [`demo/short.html`](demo/short.html). See [Interactive demo](#interactive-demo) to run the pages yourself and [docs/VIDEO_SCRIPT.md](docs/VIDEO_SCRIPT.md) for the narration script.

## Project details

This repository implements the attached proposal and its feedback. **VoxelNeXt (CVPR 2023) is the primary detector. PointPillars is the historical comparison.** A frozen detector emits post-NMS Car boxes. A separate lightweight monitor estimates each candidate's probability of being correct and flags unreliable boxes.

The main question is whether a clean-anchored point-support residual adds information beyond native confidence and a strong post-NMS feature baseline under sparse-input shift. A negative result is valid.

## Setup and reproduction

Two paths share one codebase. **A. CPU validation** checks the whole analysis pipeline in minutes on synthetic detector outputs, with no GPU or dataset. **B. Full KITTI experiment** trains or loads the detectors, runs inference on clean and sparsified scans, fits the monitors and evaluates them. Run every command from the repository root.

### 1. Environment

**CPU (path A, and the analysis stages of path B).** Python ≥ 3.10:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -e .         # numpy, pandas, scipy, scikit-learn, matplotlib (requirements.txt)
```

**GPU (path B: training and inference).** Linux or WSL2, an NVIDIA GPU, CUDA 11.8 and PyTorch 2.1.2, plus the project's OpenPCDet branch, which ships in this repo as a git bundle:

```bash
conda create -n project249 python=3.10 -y && conda activate project249
python -m pip install torch==2.1.2 torchvision==0.16.2 --index-url https://download.pytorch.org/whl/cu118
python -m pip install setuptools==69.5.1 wheel ninja numpy==1.26.4
python -m pip install spconv-cu118==2.3.6 numba==0.67.0 tensorboardX easydict scikit-image tqdm SharedArray opencv-python pyquaternion
git clone https://github.com/open-mmlab/OpenPCDet.git external/OpenPCDet
git -C external/OpenPCDet fetch ../../third_party/openpcdet_project249.bundle project249:project249
git -C external/OpenPCDet checkout project249
TORCH_CUDA_ARCH_LIST=8.6 python -m pip install --no-build-isolation -e external/OpenPCDet
python -m pip install --no-deps -e .
python scripts/fetch_sources.py --offline   # writes the machine-specific detector configs
```

Exact pins, a Docker image (`Dockerfile`), what each OpenPCDet commit changes and the versions actually used are in [docs/GPU_RUN.md](docs/GPU_RUN.md). Set `TORCH_CUDA_ARCH_LIST` to your GPU (8.6 = RTX 30xx).

### 2. Path A: CPU validation (no GPU, no dataset)

```bash
python scripts/run_demo.py --output artifacts/validation --frames 96 --bootstrap 1000
python scripts/run_tests.py
```

Run the synthetic pipeline first: the ten integration tests in `tests/test_workflow.py` read its outputs from `artifacts/validation/`, which is not in git, so on a fresh clone they fail until it exists. With it, all 45 tests pass.

The synthetic run exercises actual corruption, geometry, matching, feature extraction, model fitting, all baselines/ablations, four training regimes, final-test evaluation, bootstrap intervals, figures, reports, and the two-backbone comparison. Its detector outputs are **explicitly synthetic fixtures**: it does not load a neural detector, measure KITTI AP, or support the research hypothesis, and AP is marked inapplicable rather than fabricated. Open `artifacts/validation/voxelnext/report/report.html` in a browser (self-contained, no server needed).

### 3. Dataset: KITTI 3D Object Detection

Download from the [official KITTI 3D object page](https://www.cvlibs.net/datasets/kitti/eval_object.php?obj_benchmark=3d) (free registration): Velodyne point clouds (29 GB), left color images (12 GB), calibration and training labels. Then extract into `data/kitti/training/{velodyne,image_2,calib,label_2}` and validate:

```bash
python scripts/download_kitti.py --archive-dir ~/Downloads --destination data/kitti --extract
sparse-trust validate-data --kitti data/kitti --ids splits/test.txt
python scripts/prepare_detector_data.py     # OpenPCDet infos + GT database from the 3,712 detector-training frames only
```

The frame splits are committed in `splits/` (3,712 detector-training; 1,884 monitor-training / 942 calibration / 943 locked test) with SHA-256 hashes in `splits/manifest.json`. Details: [docs/DATA_DOWNLOAD.md](docs/DATA_DOWNLOAD.md).

### 4. Checkpoints

Both trained detectors are in this repository (80 epochs, batch 1, AMP, seed 666, trained only on the 3,712 detector-training frames):

| Detector | Checkpoint (epoch 80) | Size | SHA-256 | Provenance |
| --- | --- | --- | --- | --- |
| VoxelNeXt (primary) | [checkpoint_epoch_80.pth](https://github.com/rohan328/249_IA_systems/raw/main/openpcdet_output/project249/voxelnext_kitti_8gb/registered249/ckpt/checkpoint_epoch_80.pth) | 85 MB | `cd33fa2d…ad4a7` | [voxelnext.provenance.json](checkpoints/voxelnext.provenance.json) |
| PointPillars | [checkpoint_epoch_80.pth](https://github.com/rohan328/249_IA_systems/raw/main/openpcdet_output/project249/pointpillars_kitti_8gb/registered249/ckpt/checkpoint_epoch_80.pth) | 55 MB | `183fca46…6eb23` | [pointpillars.provenance.json](checkpoints/pointpillars.provenance.json) |

The pipeline expects them at `checkpoints/<detector>.pth` and checks each file against the full SHA-256 in its provenance record:

```bash
cp openpcdet_output/project249/voxelnext_kitti_8gb/registered249/ckpt/checkpoint_epoch_80.pth checkpoints/voxelnext.pth
cp openpcdet_output/project249/pointpillars_kitti_8gb/registered249/ckpt/checkpoint_epoch_80.pth checkpoints/pointpillars.pth
```

Training logs: `artifacts/training_logs/` and `openpcdet_output/…/train_*.log`. Configs: `configs/voxelnext_kitti_8gb.yaml`, `configs/pointpillars_kitti_8gb.yaml`.

### 5. Training (optional: skip if you use the checkpoints above)

```bash
python scripts/train_detectors.py                          # both detectors, 80 epochs each, then registers checkpoints/<detector>.pth
python scripts/train_detectors.py --detectors pointpillars --resume   # continue an interrupted run
```

The registered checkpoints were trained on a SLURM cluster (Tesla P100 12 GB) with the same script through `sbatch slurm/train_voxelnext.sh` and `sbatch slurm/train_pointpillars.sh`; see [slurm/README.md](slurm/README.md).

### 6. Inference on clean and sparsified scans

```bash
python scripts/configure_run.py                 # writes run.json with concrete local paths
python scripts/gpu_smoke.py --settings run.json  # CUDA kernels + both detectors on one training frame
python scripts/run_real.py --settings run.json --stage sensor
python scripts/run_real.py --settings run.json --stage collect
```

`collect` is the inference stage. It runs each frozen detector on every held-out frame (3,769) under six inputs (clean; random dropout keeping 75/50/25% of points; simulated 32- and 16-line scans) and saves every post-NMS Car box with its score, point support and correctness label to `artifacts/kitti/<detector>/collection/`. It resumes from completed shards, and it must run at OpenPCDet commit `84534c9`, which the checkpoints record (`git -C external/OpenPCDet checkout 84534c9`).

### 7. Monitor fitting, evaluation and reports

```bash
git -C external/OpenPCDet checkout project249                  # official evaluator restored
python repair249/verify_gpu.py --repo external/OpenPCDet        # checks the KITTI evaluator before AP
python scripts/run_real.py --settings run.json --stage fit
python scripts/run_real.py --settings run.json --stage evaluate
python scripts/run_real.py --settings run.json --stage report
python scripts/run_real.py --settings run.json --stage compare
```

`--stage all` runs steps 6–7 in one go. Outputs per detector: `fitted/` (monitors, frozen thresholds), `results/` (metrics, primary endpoint with 1,000-resample bootstrap, official KITTI AP3D_R40), `report/report.html`, and `comparison/comparison.md` across detectors. Fitted models and the locked final test refuse to be overwritten. The authoritative results of this project are already in `artifacts/kitti_ap_corrected/`. They come from `repair249/reevaluate.py`, which re-ran evaluation with the restored evaluator on the frozen candidates and monitors (see [repair249/README.md](repair249/README.md)). The exploratory analyses (post-hoc, not the registered endpoint) rerun from those outputs and the collected candidates:

```bash
python scripts/exploratory_low_coverage.py --results-root artifacts/kitti_ap_corrected
python scripts/exploratory_anchoring.py --collection-root artifacts/kitti --results-root artifacts/kitti_ap_corrected
```

### Documentation map

| Read | For |
| --- | --- |
| [docs/IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md) | What was run, results, exploratory follow-ups |
| [docs/RESULTS_GUIDE.md](docs/RESULTS_GUIDE.md) | How to read every output file and metric |
| [docs/PROTOCOL.md](docs/PROTOCOL.md), [docs/REQUIREMENTS_TRACEABILITY.md](docs/REQUIREMENTS_TRACEABILITY.md) | Registered protocol; proposal and feedback checklist |
| [docs/GPU_RUN.md](docs/GPU_RUN.md), [docs/DATA_DOWNLOAD.md](docs/DATA_DOWNLOAD.md), [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Full setup detail and recovery |
| [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) | Seeds, determinism, audit checklist |
| [docs/CODE_GUIDE.md](docs/CODE_GUIDE.md), [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md), [FILE_GUIDE.md](FILE_GUIDE.md) | Code architecture, table schemas, file inventory |

## Registered primary endpoint

At score >= 0.05 and 80% fixed-candidate coverage on simulated 32-line KITTI inputs:

`Delta80 = risk(proposed) - risk(baseline)`

The primary claim succeeds only if the upper bound of the 95% paired frame-bootstrap confidence interval is below zero against **both native confidence and LMD-lite**, using 1,000 resamples. VoxelNeXt determines the main conclusion. PointPillars tests whether the finding also appears in the historical detector. Threshold-frozen operational results, official KITTI AP3D_R40, false negatives, calibration, other corruptions, and all ablations are reported separately.

**Outcome on KITTI:** the criterion was not met for either detector (Δ = 0, CI [0, 0]). On KITTI this endpoint cannot separate methods: 83–90% of score ≥ 0.05 candidates are incorrect, so every method reaches the oracle risk floor at 80% coverage. See [the implementation status](docs/IMPLEMENTATION_STATUS.md) for the secondary metrics and the exploratory analyses.

## Results at a glance

All numbers are from the 943 locked test frames at score ≥ 0.05.

| | VoxelNeXt | PointPillars |
| --- | --- | --- |
| Moderate AP3D_R40: clean / 32 lines / 16 lines | 74.6 / 65.4 / 38.3 | 73.9 / 65.5 / 42.2 |
| Registered Δ80 vs native and vs LMD-lite (32 lines) | 0.00 pp, CI [0.00, 0.00] | 0.00 pp, CI [0.00, 0.00] |
| Error AUROC, clean: proposed vs native | 0.990 vs 0.986 | 0.990 vs 0.988 |
| Mean relative support of correct boxes, 16 lines (clean anchor → mixed anchor) | −1.38 → +0.01 | −1.41 → +0.00 |

**Exploratory (post-hoc) results for VoxelNeXt at 16 lines**, risk at coverage equal to the share of correct boxes, minus native confidence, with the correct cars lost and rescued relative to native:

| Monitor | Δ risk vs native (pp, 95% CI) | Lost / rescued | AURC |
| --- | --- | --- | --- |
| Native confidence | 0 | – | 0.6967 |
| Proposed, clean anchor (registered) | +6.00 [+3.47, +7.62] | 118 / 60 | 0.7067 |
| Fix 1: mixed-density anchor | +1.55 [−0.51, +2.84] | 57 / 42 | 0.6980 |
| Fix 2: mixed anchor + sparse monitor training | −0.52 [−2.45, +0.20] | 32 / 37 | 0.6950 |
| LMD-lite (registered) | +0.21 [−1.46, +0.93] | 24 / 22 | 0.6960 |
| LMD-lite, sparse monitor training | +0.21 [−1.62, +0.71] | 18 / 16 | 0.6954 |

Sources: `artifacts/kitti_ap_corrected/exploratory/anchoring/` and `demo/variants.json` (from `scripts/export_demo_variants.py`). These analyses were defined after the test was opened, use no multiplicity correction and do not replace the registered result.

## Interactive demo

`demo/` holds three Three.js pages built from real KITTI test scans (frames 001391 and 007012) and the locked VoxelNeXt results:

| Page | Length | Content |
| --- | --- | --- |
| [`demo/index.html`](demo/index.html) | 1:54 | The original story: the failure at 16 lines and the mixed-density fix |
| [`demo/extended.html`](demo/extended.html) | 3:04 | Adds sparse monitor training, the LMD-lite comparison and a six-monitor 16-line scoreboard |
| [`demo/short.html`](demo/short.html) | 1:57 | Two-minute cut of the extended story; source of the rendered video |

The pages load their data with `fetch`, so serve the folder rather than opening the files directly:

```bash
python -m http.server 8000 --directory demo
```

Then open http://localhost:8000/short.html. **Space** plays or pauses and **H** hides the controls. Narration clips are in `demo/audio*/` (Microsoft neural voice, made by `scripts/make_demo_voice.py`); the scene and scoreboard data come from `scripts/export_demo_scene.py` and `scripts/export_demo_variants.py`. The MP4 renderer (`scripts/render_demo_video.py`, headless Chromium plus ffmpeg) is on the `video-renderer` branch.

## Main components

| Path | Purpose |
| --- | --- |
| `src/sparse_trust/` | Complete portable analysis package and lazy CUDA detector integration |
| `scripts/` | Download, setup, training, checkpoint registration, stage runner, validation |
| `configs/` | Explicit low-memory detector configs and the registered experiment protocol |
| `splits/` | Committed detector/monitor frame lists and SHA-256 manifest |
| `tests/` | Known-answer geometry/statistics tests, upstream differential tests, integrity tests |
| `docs/` | Setup, design, results, reproducibility, limitations, traceability and video-script guides |
| `demo/` | Three.js demo pages, KITTI scene data, exploratory variant scores and narration clips |
| `renders/` | Rendered demo video (`short.mp4`) and its poster frame |
| `project_proposal.md`, `project_proposal.pdf` | Original project proposal |
| `CMPE 249 Project Check-in ….md` | Mid-project check-in (Nov 27, 2026): progress, preliminary results and questions |
| `slurm/`, `slurm_logs/` | SJSU HPC job scripts and the detector-training logs (Tesla P100 12 GB) |
| `third_party/` | Pinned official configs, split lists, evaluator source for tests, licenses |
| `artifacts/kitti_ap_corrected/` | **Authoritative real KITTI results**: tables, reports, figures, official AP files, the backbone comparison and the `exploratory/` analyses (low coverage, mixed-density anchoring, bird's-eye examples). The per-candidate `*.csv.gz` tables (80–670 MB each) are not tracked; `repair249/reevaluate.py` regenerates them |
| `artifacts/training_logs/` | Full 80-epoch OpenPCDet training logs for both detectors |
| `artifacts/validation_*` | Recorded results of the CPU test suite |
| `openpcdet_output/` | Training checkpoints. `checkpoint_epoch_80.pth` is the registered checkpoint; copy it to `checkpoints/<detector>.pth` |
| `repair249/` | Diagnosis and scripts for the evaluator repair |
| `third_party/openpcdet_project249.bundle` | The project's OpenPCDet commits (see [GPU_RUN.md](docs/GPU_RUN.md)) |

Not in git, regenerated or kept locally: `artifacts/kitti/` (the first real run, whose AP values are **invalid** because of the broken evaluator overlap code; its collections and fitted monitors feed the corrected run), `artifacts/validation/` and `artifacts/my_validation/` (synthetic CPU-validation outputs), `inputs/` (proposal and instructor feedback), and the KITTI data itself.

The package uses Python, NumPy, pandas, SciPy, scikit-learn, and Matplotlib. CUDA stages additionally require PyTorch and OpenPCDet. XGBoost is an implemented optional capacity ablation. This project does not reproduce full LidarMetaDetect and does not claim that LMD-lite is that method.
