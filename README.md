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

[![Two-minute demo video: a 64-line KITTI scan with VoxelNeXt boxes](renders/short_poster.jpg)](https://github.com/rohan328/249_IA_systems/raw/main/renders/short.mp4)

**[Watch the 2-minute demo (renders/short.mp4)](https://github.com/rohan328/249_IA_systems/raw/main/renders/short.mp4)** · 1:57, 1080p, narrated

The video walks through real locked-test KITTI scans: a 64-line scan cut to 16 lines, a correct car that the clean-anchored monitor drops, a far car it rescues, the test-set tally (118 correct cars lost, 60 rescued at 16 lines), both anchoring fixes, the LMD-lite comparison and the takeaway. It is rendered frame by frame from [`demo/short.html`](demo/short.html). See [Interactive demo](#interactive-demo) to run the pages yourself and [docs/VIDEO_SCRIPT.md](docs/VIDEO_SCRIPT.md) for the narration script.

## Project details

This repository implements the attached proposal and its feedback. **VoxelNeXt (CVPR 2023) is the primary detector. PointPillars is the historical comparison.** A frozen detector emits post-NMS Car boxes. A separate lightweight monitor estimates each candidate's probability of being correct and flags unreliable boxes.

The main question is whether a clean-anchored point-support residual adds information beyond native confidence and a strong post-NMS feature baseline under sparse-input shift. A negative result is valid.

## Start here

1. Read [the implementation status](docs/IMPLEMENTATION_STATUS.md) to see the complete execution record.
2. Run the CPU checks below. The synthetic run writes complete example outputs to `artifacts/validation/`.
3. Follow [data download instructions](docs/DATA_DOWNLOAD.md), then [the GPU run guide](docs/GPU_RUN.md).
4. Watch [the demo video](#demo-video) for the story in two minutes.
5. Follow [the step-by-step result guide](docs/RESULTS_GUIDE.md) to inspect every stage.
6. Read [the scientific protocol](docs/PROTOCOL.md) and [proposal/feedback traceability](docs/REQUIREMENTS_TRACEABILITY.md).
7. Use [the architecture and code guide](docs/CODE_GUIDE.md), [data dictionary](docs/DATA_DICTIONARY.md), and [complete file inventory](FILE_GUIDE.md) to understand the code and outputs.

## CPU validation

Run these commands from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python scripts/run_demo.py --output artifacts/validation --frames 96 --bootstrap 1000
python scripts/run_tests.py
```

Run the synthetic pipeline first: the ten integration tests in `tests/test_workflow.py` read its outputs from `artifacts/validation/`, which is not in git, so on a fresh clone they fail until it exists. With it, all 45 tests pass.

The synthetic run actual corruption, geometry, matching, feature extraction, model fitting, all baselines/ablations, four training regimes, final-test evaluation, bootstrap intervals, figures, reports, and the two-backbone comparison. Its detector outputs are **explicitly synthetic fixtures**. It does not load a neural detector, measure KITTI AP, or support the research hypothesis. AP is marked inapplicable rather than fabricated.

Open `artifacts/validation/voxelnext/report/report.html` in a browser. It contains embedded figures and works without a server. The PointPillars report is in the corresponding `pointpillars` directory; `comparison/comparison.md` compares the fixture runs.

## Full experiment

After preparing data, building OpenPCDet, and training/registering both checkpoints as described in the GPU guide:

```bash
python scripts/configure_run.py
python scripts/gpu_smoke.py --settings run.json
python scripts/run_real.py --settings run.json --stage all
```

This creates concrete paths from your machine; no blank configuration fields or source-code edits are required. The stage runner supports `validate`, `sensor`, `collect`, `fit`, `evaluate`, `report`, and `compare` individually. Candidate extraction resumes from completed frame/condition shards. Fitted models and final-test output are protected against accidental overwrite.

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
