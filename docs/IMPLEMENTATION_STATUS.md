# Implementation and validation status

## What is delivered

The repository implements the full experiment from the proposal, with the feedback applied: VoxelNeXt is the primary detector and PointPillars the secondary one, and both go through the same corruption, feature, monitor and evaluation protocol. It contains the frozen KITTI frame lists, pinned upstream configurations, source code, tests, detector training and provenance scripts, the locked final evaluator, report generation and the corrected real-data results.

Metrics that are undefined (for example, AP on synthetic fixtures) are written as blank or null.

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

See `artifacts/validation_tests.txt`, `artifacts/validation_commands.json`, and `artifacts/validation_summary.json` for evidence. The fixture outputs themselves (`artifacts/validation/`) are not in git; regenerate them with `python scripts/run_demo.py --output artifacts/validation` before `run_tests.py`, because the ten `test_workflow.py` tests read them. Re-checked on a fresh clone on 2026-12-03: 45 of 45 pass after that step. The included run models were fitted using the versions in their manifests; refit rather than load model pickles across incompatible scikit-learn versions.

## Real KITTI experiment execution

The real KITTI experiment has been run end to end:

| Stage | Status | Details |
| --- | --- | --- |
| Model Training | **Complete** | VoxelNeXt & PointPillars, 80 epochs each, batch=1, AMP, seed=666, trained on exactly the 3,712 detector-training frames. The automatic post-training evaluation in `tools/train.py` crashed on a PyTorch `weights_only` load error, so no training-time validation AP exists |
| Checkpoint Registration | **Complete** | Epoch-80 checkpoints with SHA-256 provenance and config hashes. Provenance commit is the local compatibility commit `84534c9`, built on upstream OpenPCDet `233f849` |
| GPU Smoke Test | **Passed** | Geometry (IoU, support counts) + 6 conditions × 2 detectors on detector-training frame |
| Sensor Fitting | **Complete** | Frozen elevation centers from the 1,884 monitor-training frames |
| Candidate Collection | **Complete** | 22,614 shards per detector (6 conditions × 3,769 held-out frames: 1,884 monitor-train / 942 calibration / 943 test) |
| Monitor Fitting | **Complete** | 4 regimes × 15 methods × 2 detectors (XGBoost optional ablation not run) |
| Official KITTI Evaluation | **Complete (corrected)** | The first run (`artifacts/kitti`) used a broken CPU overlap fallback in the evaluator (OpenPCDet commit `92c0c8f`) and reported AP3D ≈ 0. It is **invalid for AP**. The official evaluator was restored (`repair249/`, SHA-256 `d9260a41…`) and evaluation was re-run into `artifacts/kitti_ap_corrected` with the same frozen candidates, labels and monitors. Candidate labels never used that function, so every non-AP metric is identical between the two runs |
| Bootstrap Evaluation | **Complete** | 1,000 paired frame resamples, Delta80 primary endpoint |
| Report Generation | **Complete** | HTML reports for both detectors |
| Comparison | **Complete** | VoxelNeXt vs PointPillars with paired bootstrap intervals |

### Key Results (use `artifacts/kitti_ap_corrected`)

**Detector performance on the 943 locked test frames (Car, score ≥ 0.05, official AP3D_R40):**

| Model | Condition | Easy | Moderate | Hard | Recall @ IoU 0.7 (Moderate GT) |
| --- | --- | --- | --- | --- | --- |
| **VoxelNeXt** | clean | 85.41 | 74.62 | 72.61 | 0.818 |
| **VoxelNeXt** | lines_32 | 80.81 | 65.39 | 61.62 | 0.727 |
| **VoxelNeXt** | lines_16 | 54.26 | 38.32 | 35.09 | 0.483 |
| **PointPillars** | clean | 83.56 | 73.92 | 71.36 | 0.806 |
| **PointPillars** | lines_32 | 79.50 | 65.46 | 61.64 | 0.734 |
| **PointPillars** | lines_16 | 59.58 | 42.21 | 38.52 | 0.529 |

All conditions and score floors are in `artifacts/kitti_ap_corrected/*/results/detector_summary.csv`.

**Registered primary endpoint (Delta80 on lines_32, score ≥ 0.05):** Δ = 0.000 with 95% CI [0.000, 0.000] for VoxelNeXt and PointPillars, against both native confidence and LMD-lite. The registered success criterion was **not met**.

**This is an uninformative result, not evidence of no effect.** At score ≥ 0.05, 83–90% of candidates are incorrect (for example 8,538 of 9,991 for VoxelNeXt on lines_32), and nearly all of them score below 0.3. Any reasonable ranking rejects only incorrect boxes in its bottom 20%. So native confidence, LMD-lite and the proposed monitor all reach the oracle floor `1 − correct / (0.8 · N)`, which is 0.8182 for VoxelNeXt and 0.8652 for PointPillars on lines_32. The same floor applies at 60% and 90% coverage. The endpoint therefore cannot separate methods, and the zero-width interval follows from that.

**Secondary findings (descriptive):**
- Clean data: the proposed monitor has the best error AUROC and AURC for both detectors (VoxelNeXt AUROC 0.990 vs native 0.986).
- Strong sparsity (lines_16, dropout_025): the clean-trained proposed monitor ranks *worse* than native confidence (VoxelNeXt lines_16 AURC 0.707 vs 0.697). Mean relative support of correct boxes falls from ≈0.03 (clean) to ≈−1.4, so the clean expectation model does not transfer.
- Thresholds frozen on clean calibration: LMD-lite and the proposed monitor accept fewer candidates under sparsity (35–75% coverage) at lower risk, with almost no recall loss.
- Calibration (ECE) of the logistic monitors degrades under sparsity. Variants without global frame-support features degrade less.
- Isotonic calibration's frozen threshold falls on a near-zero plateau tie, and the accept-all-ties rule then accepts 100% of candidates.

A post-hoc low-coverage analysis, where ranking differences can appear, is in `artifacts/kitti_ap_corrected/exploratory/` (produced by `scripts/exploratory_low_coverage.py`). It is exploratory and does not replace the registered result. It reports risk at 5/10/15/20% coverage and at the correct-candidate fraction, with 1,000-resample paired frame-bootstrap intervals and no multiplicity correction. The main findings at score ≥ 0.05:
- **lines_32 (primary condition):** no consistent difference. VoxelNeXt shows no clear difference against either baseline at any coverage. PointPillars favours the proposed monitor over LMD-lite at 10% coverage (−1.5 pp) and at the correct fraction (−0.7 pp), but not over native confidence.
- **Clean:** the proposed monitor beats native confidence at 15%, 20% and the correct fraction for both detectors (VoxelNeXt −2.7 pp at 15%). Against LMD-lite it is mostly not clearly different.
- **lines_16 and VoxelNeXt dropout_025:** the proposed monitor is clearly **worse** than both baselines, by up to about 6 pp. This is the clean-to-sparse transfer failure of the expected-support model.

**Why Δ80 saturated.** The saturation comes from the operating-point design, not from KITTI. Every candidate above score 0.05 was kept, so 83–91% are false positives. At 80% coverage that forces even an oracle to the same risk floor (0.818 for VoxelNeXt on 32-line input).

**Exploratory follow-up, suggested by the course instructor** (`scripts/exploratory_anchoring.py`, outputs in `artifacts/kitti_ap_corrected/exploratory/anchoring/`):
- The expectation model was refitted on correct monitor-training boxes from all densities, with the frame point ratio as an extra input.
- This re-centres correct sparse boxes at zero. For VoxelNeXt at 16 lines the mean residual moves from −1.38 to +0.01.
- It cuts the 16-line excess risk at the correct-share coverage from +6.00 to +1.55 pp (PointPillars: +2.37 to +0.85 pp).
- With mixed monitor training as well, VoxelNeXt AURC at 16 lines is 0.6950, against native 0.6967 and LMD-lite mixed-trained 0.6954. So once the monitor sees sparse data, the residual adds little.
- Re-fitting the clean-anchored monitor with the same script reproduces the registered numbers exactly.

`scripts/export_demo_variants.py` refits the same variants with the anchoring script's code and seeds and adds LMD-lite trained on mixed densities. VoxelNeXt at 16 lines, risk at the correct-share coverage minus native confidence, and correct cars lost / rescued against native:

| Monitor | Δ risk (pp) | Lost / rescued |
| --- | --- | --- |
| Proposed, clean anchor (registered) | +6.00 | 118 / 60 |
| Mixed-density anchor | +1.55 | 57 / 42 |
| Mixed anchor + mixed monitor training | −0.52 | 32 / 37 |
| LMD-lite (registered) | +0.21 | 24 / 22 |
| LMD-lite, mixed monitor training | +0.21 | 18 / 16 |

LMD-lite never shows the transfer failure, and the best anchoring fix only matches it. Relative support helps on clean data but adds little over LMD-lite under sparse LiDAR. The per-car scores and tallies are in `demo/variants.json`.

`scripts/render_rejection_examples.py` draws bird's-eye views of correct cars that the clean-anchored monitor drops at 16 lines (`exploratory/examples/`). The regenerated in-box point counts match the recorded ones.

## Demo and video

`demo/` contains three Three.js pages built from real locked-test KITTI scans (frames 001391 and 007012) and the numbers above: `index.html` (1:54, the failure and the mixed-density fix), `extended.html` (3:04, adds sparse training, LMD-lite and a six-monitor scoreboard) and `short.html` (1:57 cut of the extended story). Each narrates itself with neural-voice clips from `scripts/make_demo_voice.py`. `renders/short.mp4` is `short.html` rendered frame by frame (1920×1080, 30 fps, H.264 with AAC narration; the browser sound effects are not in the file) by `scripts/render_demo_video.py` on the `video-renderer` branch. The narration script is in [VIDEO_SCRIPT.md](VIDEO_SCRIPT.md).

## Where each stage ran

Detector training ran on the SJSU HPC cluster on Tesla P100 12 GB GPUs (`slurm/` scripts; logs in `slurm_logs/` and `artifacts/training_logs/`). Candidate collection, monitor fitting and the corrected evaluation ran on an RTX 3060 Ti 8 GB under WSL2.

## Synthetic validation

The CPU demo uses synthetic fixture detectors to check candidate accounting, leakage boundaries, metric definitions and the statistics code. Its monitor scores say nothing about real sparse-LiDAR trust, and its reports set the research-claim flag to null.
