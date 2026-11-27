# Does Relative Point Support Improve Trust under Sparse-LiDAR Shift?

## Team Members
- Rohan Ohlan

## Selected Track
Safety and Evaluation

## Abstract
LiDAR detectors can produce confident but incorrect 3D boxes when objects receive too few supporting points because of distance, occlusion, reduced sensor resolution, or point corruption. This project tests whether a lightweight post-hoc trust monitor can flag such unreliable predictions without retraining the detector.

Following the proposal feedback, the main detector is VoxelNeXt, a modern fully sparse detector, with PointPillars kept as a historical baseline. Both produce Car detections on clean and artificially sparsified KITTI point clouds (random dropout and simulated 32- and 16-line inputs). The monitor adds relative point support: the observed point count in a predicted box minus the count expected for a clean, correct detection at the same range and geometry. It is compared with native confidence, confidence plus range, and a post-NMS density-and-geometry baseline (LMD-lite), on a fixed candidate set with coverage-based selective risk.

The registered endpoint (risk at 80% coverage on 32-line input) was not met for either detector, and it turned out to be uninformative because 83–90% of candidates are incorrect. Secondary analyses show a small gain on clean data and a clear loss under heavy sparsity, because the clean-anchored expectation does not transfer. Full results are in `artifacts/kitti_ap_corrected/`.

## Project details

This repository implements the attached proposal and its feedback. **VoxelNeXt (CVPR 2023) is the primary detector. PointPillars is the historical comparison.** A frozen detector emits post-NMS Car boxes. A separate lightweight monitor estimates each candidate's probability of being correct and flags unreliable boxes.

The main question is whether a clean-anchored point-support residual adds information beyond native confidence and a strong post-NMS feature baseline under sparse-input shift. A negative result is valid.

## Start here

1. Read [the implementation status](docs/IMPLEMENTATION_STATUS.md) to see the complete execution record.
2. Run the CPU checks below. The demo writes complete synthetic example outputs to `artifacts/my_validation/`.
3. Follow [data download instructions](docs/DATA_DOWNLOAD.md), then [the GPU run guide](docs/GPU_RUN.md).
4. Follow [the step-by-step result guide](docs/RESULTS_GUIDE.md) to inspect every stage.
5. Read [the scientific protocol](docs/PROTOCOL.md) and [proposal/feedback traceability](docs/REQUIREMENTS_TRACEABILITY.md).
6. Use [the architecture and code guide](docs/CODE_GUIDE.md), [data dictionary](docs/DATA_DICTIONARY.md), and [complete file inventory](FILE_GUIDE.md) to understand the code and outputs.

## CPU validation

Run these commands from this repository's root after unpacking:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python scripts/run_tests.py
python scripts/run_demo.py --output artifacts/my_validation --frames 96 --bootstrap 1000
```

The demo runs actual corruption, geometry, matching, feature extraction, model fitting, all baselines/ablations, four training regimes, final-test evaluation, bootstrap intervals, figures, reports, and the two-backbone comparison. Its detector outputs are **explicitly synthetic fixtures**. It does not load a neural detector, measure KITTI AP, or support the research hypothesis. AP is marked inapplicable rather than fabricated.

Open `artifacts/my_validation/voxelnext/report/report.html` in a browser. It contains embedded figures and works without a server. The PointPillars report is in the corresponding `pointpillars` directory; `comparison/comparison.md` compares the fixture runs.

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

**Outcome on KITTI:** the criterion was not met for either detector (Δ = 0, CI [0, 0]). On KITTI this endpoint cannot separate methods: 83–90% of score ≥ 0.05 candidates are incorrect, so every method reaches the oracle risk floor at 80% coverage. See [the implementation status](docs/IMPLEMENTATION_STATUS.md) for the secondary metrics and the exploratory low-coverage analysis.

## Main components

| Path | Purpose |
| --- | --- |
| `src/sparse_trust/` | Complete portable analysis package and lazy CUDA detector integration |
| `scripts/` | Download, setup, training, checkpoint registration, stage runner, validation |
| `configs/` | Explicit low-memory detector configs and the registered experiment protocol |
| `splits/` | Committed detector/monitor frame lists and SHA-256 manifest |
| `tests/` | Known-answer geometry/statistics tests, upstream differential tests, integrity tests |
| `docs/` | Setup, design, results, reproducibility, limitations, and traceability guides |
| `inputs/` | Original proposal and feedback plus the extracted proposal text |
| `third_party/` | Pinned official configs, split lists, evaluator source for tests, licenses |
| `artifacts/kitti_ap_corrected/` | **Authoritative real KITTI results**: tables, reports, figures, official AP files, the backbone comparison and the `exploratory/` low-coverage analysis. The per-candidate `*.csv.gz` tables (80–670 MB each) are not tracked; `repair249/reevaluate.py` regenerates them |
| `artifacts/training_logs/` | Full 80-epoch OpenPCDet training logs for both detectors |
| `artifacts/validation_*` | Recorded results of the CPU test suite |
| `openpcdet_output/` | Training checkpoints. `checkpoint_epoch_80.pth` is the registered checkpoint; copy it to `checkpoints/<detector>.pth` |
| `repair249/` | Diagnosis and scripts for the evaluator repair |
| `third_party/openpcdet_project249.bundle` | The project's OpenPCDet commits (see [GPU_RUN.md](docs/GPU_RUN.md)) |

Not in git, regenerated or kept locally: `artifacts/kitti/` (the first real run, whose AP values are **invalid** because of the broken evaluator overlap code; its collections and fitted monitors feed the corrected run), `artifacts/my_validation/` and `artifacts/validation/` (synthetic demo outputs), and the KITTI data itself.

The package uses Python, NumPy, pandas, SciPy, scikit-learn, and Matplotlib. CUDA stages additionally require PyTorch and OpenPCDet. XGBoost is an implemented optional capacity ablation. This project does not reproduce full LidarMetaDetect and does not claim that LMD-lite is that method.
