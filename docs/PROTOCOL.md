# Scientific protocol and concrete implementation decisions

This is the updated protocol after incorporating the proposal feedback. The original proposal is `project_proposal.md` / `project_proposal.pdf` in the repository root (the feedback text is kept locally in `inputs/`, which is not in git). This protocol was fixed before the final test. What was run, the outcome, and the analyses added after the test was opened (labelled exploratory) are in [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md).

## Research question and detector roles

Does a clean-anchored, range- and geometry-conditioned point-support residual improve error ranking for a frozen modern LiDAR detector under sparse-input shift, beyond confidence, range, and ordinary density features? Does the result also appear for PointPillars?

VoxelNeXt, a fully sparse, non-query detector from CVPR 2023, is primary. Its official KITTI example configuration is pinned to VoxelNeXt source commit `b5b7d393cd1d0ecbbaeaca365b453b488791035d` and runs using the VoxelNeXt implementation in OpenPCDet commit `233f849829b6ac19afb8af8837a0246890908755`. PointPillars uses the same OpenPCDet source. A source manifest records exact file hashes. We do not claim VoxelNeXt is the latest 2026 detector or that conclusions generalize to all detectors.

The supplied detector configurations use batch size one, mixed precision, no road-plane augmentation dependency, and a fixed final checkpoint at epoch 80. These are disclosed computational choices, not a claim to reproduce a paper's exact training recipe or AP. Detector training uses OpenPCDet's `--fix_random_seed`, whose fixed value is 666. The monitor, splits, corruptions, and bootstrap use seed 249.

## Data and leakage boundaries

Use the labeled KITTI object-detection training set (7,481 frames), not the unlabeled official test server. The standard OpenPCDet split supplies 3,712 detector-training frames and 3,769 held-out frames. Sort held-out IDs, shuffle with NumPy `default_rng(249)`, then allocate 1,884 monitor-training, 942 calibration, and 943 locked-test frames. Committed lists and hashes are authoritative.

All corruption versions of a frame stay in the same partition. Detectors train only on the 3,712 detector-training frames. The ground-truth augmentation database contains only those frames. Automatic upstream post-training evaluation is redirected to detector-training data to prevent choosing a checkpoint on monitor frames. The fixed epoch is chosen before any monitor evaluation.

Elevation centers and the clean point-count median use only clean monitor-training raw clouds. The expected-support model uses only clean, correct, nonignored monitor-training detections. Logistic models use monitor-training detections under their declared regime. Hyperparameters and calibration transformations use clean calibration. Clean-calibration thresholds are frozen before final evaluation. Test rows never enter any fitting function. `fit_bundle` rejects incorrect partition labels and overlapping frame IDs.

Frame-random KITTI splits may retain temporal correlation. The requested frame bootstrap does not repair sequence-level dependence; this is a stated limitation rather than an undisclosed split change.

## Input conditions

| Name | Raw point operation |
| --- | --- |
| `clean` | Identity |
| `dropout_075` | Independent point retention, p=0.75 |
| `dropout_050` | Independent point retention, p=0.50 |
| `dropout_025` | Independent point retention, p=0.25 |
| `lines_32` | Keep center indices 0,2,...,62 |
| `lines_16` | Keep center indices 0,4,...,60 |

Each corruption seed is the first four bytes of SHA-256 over the seed, frame ID, and condition, interpreted little endian. Corruption occurs before FOV filtering, range masking, point shuffling, voxelization, or detector inference. Reflectance is retained unchanged.

Fit 64 ordered elevation centers by 1D k-means using a deterministic sample of up to 128 points from every clean monitor-training cloud, three initializations, seed 249, and at most 150 iterations. Freeze the centers. Assign nearest centers through the midpoints between sorted centers. The sample bound keeps fitting affordable on 32 GB RAM. Aggregate and per-frame retained fractions, line occupancy, and elevation histograms are saved. These are **simulated scan-line reductions**, not recovered hardware ring IDs. No unverified external KITTI-64-to-32/16 transformation is claimed; the proposal's explicit center-fitting method is used.

## Candidates and labels

Run each detector once per frame and condition. Set the detector-level and, for VoxelNeXt, dense-head score floor to 0.01. Keep post-NMS Car candidates with native score >=0.01 as the master set. Save IDs permanently. Compare every monitor on the same nonignored subset at native score >=0.05 (primary) and >=0.10 (sensitivity). Do not rerun NMS or rescore boxes for official AP.

For correctness, process predictions by descending native score. Match one-to-one to unused Moderate-eligible Car GT boxes at upright oriented IoU3D >=0.70. Prefer eligible GT over ignored GT, then choose maximum IoU. Record the GT ID and IoU. Duplicates after a used eligible GT are FPs unless they validly associate with a different unused ignored/eligible object.

Eligibility comes from the actual pinned OpenPCDet `clean_data` function during CUDA extraction. A portable implementation is differentially tested against that source on CPU. For Moderate, Car GT requires image height >25 pixels, occlusion <=1, and truncation <=0.30; Van and out-of-difficulty Car GT are ignored. Predictions below 25 pixels are ignored. Exact height boundaries follow upstream code. For 3D AP, OpenPCDet does not suppress unmatched predictions through 2D DontCare overlap: that branch applies only to `metric == 0`. We follow the selected implementation and explicitly test this behavior.

The proposal's score-greedy candidate labels are separate from official AP's threshold-dependent matching. Official AP is always delegated to OpenPCDet, never approximated from candidate labels. The proposal uses >=0.70 for candidate labels; upstream AP uses its own exact threshold comparisons.

## Features and expected support

Base features: native score; clipped score logit; horizontal box-center range; predicted length, width, height, volume, yaw; raw corrupted-cloud point count in the oriented predicted box; log(1+count); zero-point flag; count/volume; frame point count; frame point count divided by the clean monitor-training median. Ground truth, ignore flags, matches, and corruption names are excluded from model inputs.

Fit an 80-tree random forest with depth <=6 and minimum leaf size 8 to predict `log(1+count)` from range and predicted geometry, using only clean-correct training detections. It estimates the conditional mean on the log scale. Freeze this model. Define:

```
relative_support = log(1+observed_count) - expected_log_support
support_ratio = exp(relative_support)
standardized_support = relative_support / max(predicted_residual_scale, 0.1)
```

The ratio is `(1+observed)/(1+expected)` rather than an undefined raw ratio when expected counts approach zero. Its exponent is clipped to [-12,12] for numerical stability. The scale model is a 60-tree depth-4 forest fitted to clean-training out-of-bag absolute expectation residuals times sqrt(pi/2). The final expectation is fitted on all eligible clean training detections; clean training monitor features use that fitted expectation. This can compress in-sample residuals and is a known modeling limitation, not a hidden use of test data.

## Models and ablations

Use standardized logistic regression with C in {0.01,0.1,1,10}, max_iter=3000. Select C by minimum clean-calibration AURC, breaking ties by Brier score. No further test-driven selection is permitted.

| Method | Features or fit |
| --- | --- |
| `native` | Native confidence |
| `temperature` | Positive inverse temperature on score logit, zero intercept, clean calibration |
| `platt` | Positive slope plus intercept on score logit, clean calibration |
| `isotonic` | Nondecreasing clean-calibration correctness fit |
| `confidence_range` | Score, score logit, range |
| `lmd_lite` | All base features |
| `proposed` | LMD-lite + relative support + score×support + range×support |
| `raw_count` | Confidence, geometry, frame support, count/log count/zero flag |
| `density_only` | Confidence, geometry, frame support, density |
| `relative_only` | Confidence, geometry, frame support, relative support |
| `support_ratio` | LMD-lite + ratio, no interactions |
| `standardized_residual` | LMD-lite + standardized support, no interactions |
| `no_interactions` | LMD-lite + additive relative support |
| `no_global` | Proposed without frame point count and frame-support ratio |
| `lmd_no_global` | LMD-lite without those global features |
| `xgboost_capacity` | Optional depth-3 nonlinear model on proposed features, fixed 150 trees |

Compare representation ablations against `no_interactions` to avoid confounding residual representation with the presence of interactions. The critical comparison is `lmd_lite` versus `proposed`. `lmd_lite` versus `no_interactions` isolates an additive residual. Full LidarMetaDetect is not reproduced: reflectance and pre-NMS proposal statistics are outside this baseline.

## Training regimes

`clean` trains on clean candidates only and is the primary clean-to-sparse transfer study. `corruption_aware` includes all six versions of every training frame. `dropout_to_lines` trains only on the three dropout conditions; inspect its line-condition results for cross-corruption transfer. `lines_to_dropout` trains only on line_32/16; inspect its dropout results. These fixed frame/condition mixtures keep all emitted candidates; candidate counts need not be identical between conditions. Every regime uses the same frozen clean-only expected-support model and clean calibration.

## Statistical definitions

Coverage is the accepted fraction of the fixed nonignored candidate subset. Risk is the incorrect fraction among accepted candidates. Matched-coverage evaluation accepts an expected fractional share of a boundary tie. Curves include every integer acceptance count; within a score tie, errors are averaged over uniform permutations. AURC is the mean risk over counts 1,...,N, so it has no arbitrary risk value at zero coverage. Positive-slope calibrators use native confidence for ranking metrics to avoid machine-precision sigmoid saturation creating artificial ties. Calibration metrics use their actual probabilities. Isotonic plateaus remain tie-averaged.

Report risk at 60/80/90%, full curves/AURC, error AUROC and average precision (AUPRC), 15 equal-width correctness ECE, Brier score, and Bernoulli NLL. Error prevalence and class-degenerate undefined metrics are explicit. Undefined values serialize to JSON null and blank CSV cells, never zero.

Primary condition: simulated 32-line, clean training, score >=0.05, 80% coverage. Draw 943 test frames with replacement 1,000 times, include empty frames in the sampling universe, apply each sampled frame's multiplicity to all its candidates, and recompute the coverage cutoff in each resample. Use identical paired samples for proposed and each baseline. Percentile 2.5/97.5 quantiles form the 95% interval. `Delta80 = proposed risk - baseline risk`. Require both upper bounds below zero, against native confidence and LMD-lite. Repeat the same comparison at score >=0.10 as sensitivity.

## Frozen operational thresholds and detector metrics

For each method/regime/native-score subset, choose the kth-highest clean-calibration quality with k=ceil(0.8N); accept all scores >=that threshold, including all boundary ties. Apply it unchanged on every test condition. Report achieved coverage, fixed-label accepted risk, candidate-label recall, and official Easy/Moderate/Hard KITTI AP3D_R40. For AP, retain ignored candidates if they pass the threshold and allow the official evaluator to handle ignores. Preserve native scores and order. Native AP is also computed before monitoring.

Candidate-label recall is TP labels divided by eligible GT count, with false negatives reported separately. Accepted recall based on fixed labels is explicitly named; it can differ from rematching retained boxes when a monitor keeps a duplicate but removes the originally matched box. Official AP independently rematches the retained set. See the data dictionary for any separately recomputed object recall.

## Reproducibility and claim boundaries

Save complete candidate rows, original/corrupted counts and seeds, per-line/elevation audits, frame registries including empty detections, split hashes, all fitted models, calibration thresholds, selected C values, source/config/checkpoint hashes and provenance, versions, exact primary-test settings, confidence intervals, curves, reports, and cross-backbone tables. The final-test lock prevents silent overwrite and remains if a run fails; investigate its log rather than selecting a favorable rerun.

This monitor ranks emitted boxes and cannot detect objects absent from the candidate set. Simulated line reduction is not a real lower-resolution sensor experiment. Neither positive ranking results nor calibrated probabilities constitute a safety guarantee.
