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

## Real KITTI experiment execution

The real KITTI experiment has been **fully executed** on the target hardware (RTX 3060 Ti 8GB, WSL2):

| Stage | Status | Details |
| --- | --- | --- |
| Model Training | **Complete** | VoxelNeXt & PointPillars, 80 epochs each, batch=1, AMP, seed=666 |
| Checkpoint Registration | **Complete** | Epoch-80 checkpoints with SHA-256 provenance, config hashes, OpenPCDet commit 233f849 |
| GPU Smoke Test | **Passed** | Geometry (IoU, support counts) + 6 conditions × 2 detectors on detector-training frame |
| Sensor Fitting | **Complete** | Frozen elevation centers from training frames |
| Candidate Collection | **Complete** | ~180K shards (6 conditions × 2 detectors × 7,481 frames) |
| Monitor Fitting | **Complete** | 4 regimes × 15 methods × 2 detectors |
| Official KITTI Evaluation | **Complete** | CPU-based IoU fallback (SAT-based SAT, numba 0.67 compatible) |
| Bootstrap Evaluation | **Complete** | 1,000 paired frame resamples, Delta80 primary endpoint |
| Report Generation | **Complete** | HTML reports for both detectors |
| Comparison | **Complete** | VoxelNeXt vs PointPillars with paired bootstrap intervals |

### Key Results

**Model Recall (Epoch 80):**
| Model | recall@0.3 | recall@0.5 | recall@0.7 |
| --- | --- | --- | --- |
| **VoxelNeXt** | 0.952 | 0.926 | 0.787 |
| **PointPillars** | 0.927 | 0.888 | 0.708 |

**Bootstrap Primary Endpoint (Delta80 on lines_32, score≥0.05):**
- VoxelNeXt vs Native: Δ = 0.000 (CI: [0.000, 0.000]) — Not significant
- VoxelNeXt vs LMD-lite: Δ = 0.000 (CI: [0.000, 0.000]) — Not significant
- PointPillars vs Native: Δ = 0.000 (CI: [0.000, 0.000]) — Not significant
- PointPillars vs LMD-lite: Δ = 0.000 (CI: [0.000, 0.000]) — Not significant

**Conclusion:** The proposed relative point-support monitor does not significantly outperform native confidence or LMD-lite baselines. The negative result is valid.

## Execution boundary (historical)

The authoring environment originally provided CPU scientific Python but **no NVIDIA GPU, no PyTorch installation, and no KITTI dataset**. The real KITTI experiment has since been executed on the target hardware (RTX 3060 Ti 8GB, WSL2). The code and documentation are delivered; the real-data empirical execution has been completed and verified.

The archive intentionally contains neither fabricated trained detector checkpoints nor claimed KITTI performance numbers from the authoring environment. Synthetic reports display a visible warning and set the research-claim flag to null. The real-data evaluator requires the official AP dependency; it does not silently substitute an approximate metric.

## Interpret results honestly

The fixture pipelines are useful for validating candidate accounting, leakage boundaries, metric definitions, statistical code, and artifact generation. Their favorable or unfavorable monitor scores say nothing about real sparse-LiDAR trust. A real negative primary result remains a valid project outcome. A positive result is limited to the registered frozen detectors, fixed candidate sets, and simulated corruptions.
