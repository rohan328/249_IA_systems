# Implementation and validation status

## What is delivered

The repository implements the proposal's complete experiment with the feedback incorporated: VoxelNeXt is primary, PointPillars is secondary, and each has the same corruption/feature/monitor/evaluation protocol. The package includes the original inputs, frozen real-KITTI frame lists, pinned official source/configuration artifacts, full source code, unit/integration tests, a resumable data extractor, detector training and provenance scripts, a locked final evaluator, complete report generation, result interpretation guides, and a file-by-file inventory.

There are no stub functions, empty scientific-result templates, `NotImplementedError` branches, or invented KITTI outcomes. Required paths are supplied through checked CLI arguments or generated from concrete existing files. Mathematically undefined or synthetic-inapplicable metrics are explicit null/blank values rather than fabricated numbers.

## Executed validation

| Check | Observed outcome |
| --- | --- |
| Automated unit/integration suite | **45 tests passed** |
| Geometry | Axis-aligned closed forms, perpendicular/rotated boxes, vertical intersection, empty sets, chunked oriented support counts passed |
| Matching | Duplicate, ignored Van/difficult Car, prediction-height boundaries, GT priority, empty detections, and 3D DontCare cases passed |
| Upstream differential eligibility | Actual pinned `clean_data` function agreed in 90 randomized cases and direct-wrapper check |
| Statistical metrics | Known risk/calibration answers, exhaustive tie-permutation AURC, monotone rank invariance, explicit frame-replication bootstrap oracle passed |
| Data isolation/integrity | Standard frozen partitions, no frame leakage, GT-free inference, expected-support training provenance, fixed candidate sets, final output overwrite protection passed |
| Download tooling | Actual local HTTP partial-content resume and full-content restart passed; safe ZIP extraction/traversal rejection passed |
| Complete VoxelNeXt fixture pipeline | 96 synthetic frames, all 6 conditions, all 4 regimes, all 15 methods, both score subsets, report generation completed |
| Complete PointPillars fixture pipeline | Same complete matrix completed |
| Bootstrap execution | 1,000 valid paired frame resamples for each baseline/score-floor comparison in both fixture runs |
| Full candidate accounting | 4,182 VoxelNeXt-fixture candidates; 4,166 PointPillars-fixture candidates; zero-candidate frames retained |
| Full result matrix | 720 metric rows per fixture backbone; all required baseline/ablation/regime combinations present |
| Generated reports | Both self-contained HTML/Markdown reports, CSV tables, complete risk curves, 3 PNG figures each, backbone comparison |
| Python/CLI verification | Source compilation and documented command help paths checked; exact commands/exit codes recorded |

See `artifacts/validation_tests.txt`, `artifacts/validation_commands.json`, and `artifacts/validation_summary.json` for evidence. The included run models were fitted using the versions in their manifests; refit rather than load model pickles across incompatible scikit-learn versions.

## Execution boundary

The authoring environment provides CPU scientific Python but **no NVIDIA GPU, no PyTorch installation, and no KITTI dataset**. Therefore these implemented paths could not be executed here:

- CUDA/OpenPCDet installation or Docker image build.
- Actual VoxelNeXt/PointPillars training, measured GPU-memory use, or trained KITTI checkpoints.
- Real KITTI detector inference and CUDA-geometry smoke checks.
- Official KITTI AP3D_R40 on real data.
- Optional XGBoost capacity ablation; its dependency is not installed here and the proposal makes it optional.

The archive intentionally contains neither fabricated trained detector checkpoints nor claimed KITTI performance numbers. Synthetic reports display a visible warning and set the research-claim flag to null. The real-data evaluator requires the official AP dependency; it does not silently substitute an approximate metric.

To complete the actual empirical study, use the exact commands in `GPU_RUN.md` on the proposal's GPU machine after obtaining KITTI. That guide trains both detectors with isolated provenance, runs CUDA smoke checks before final testing, and executes every remaining stage through `run_real.py`. The code and documentation are delivered; the real-data empirical execution remains unverified until those commands complete on the required hardware/data.

## Interpret results honestly

The fixture pipelines are useful for validating candidate accounting, leakage boundaries, metric definitions, statistical code, and artifact generation. Their favorable or unfavorable monitor scores say nothing about real sparse-LiDAR trust. A real negative primary result remains a valid project outcome. A positive result is limited to the registered frozen detectors, fixed candidate sets, and simulated corruptions.
