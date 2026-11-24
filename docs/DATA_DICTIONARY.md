# Candidate, frame, model, and result data dictionary

All CSV files use UTF-8 headers, decimal numeric values, and gzip where named `.gz`. Read frame IDs as strings to preserve leading zeroes. Boolean ignore flags are normalized by the package loader. Metadata JSON is standards compliant: undefined numbers become null.

## Candidate table

| Column(s) | Definition / units |
| --- | --- |
| `candidate_id` | Stable detector:condition:frame:post-NMS-index ID |
| `detector` | `voxelnext` or `pointpillars` |
| `frame_id` | Six-digit original frame ID |
| `split` | `monitor_train`, `calibration`, or `test` |
| `condition` | One of six declared clean/corruption names |
| `score` | Native detector confidence, [0,1] |
| `score_logit` | logit(score clipped to [1e-6,1-1e-6]) |
| `range` | Horizontal sqrt(x²+y²) of predicted center, meters |
| `length`, `width`, `height` | Predicted box dimensions, meters |
| `volume` | Product of predicted dimensions, m³ |
| `yaw` | LiDAR box heading, radians |
| `point_count` | Raw corrupted-cloud points inside oriented predicted box |
| `log_point_count` | log(1+point_count), natural log |
| `zero_points` | Indicator point_count=0 |
| `density` | point_count / predicted volume, points/m³ |
| `frame_points` | Total raw corrupted frame points before FOV/range/voxelization |
| `frame_support_ratio` | frame_points / clean monitor-training median raw count |
| `box_0` ... `box_6` | LiDAR x,y,z center,length,width,height,yaw |
| `bbox_0` ... `bbox_3` | Official image projection xmin,ymin,xmax,ymax, pixels |
| `dimension_0` ... `dimension_2` | Official camera dimensions length,height,width, meters |
| `location_0` ... `location_2` | Official rectified-camera bottom-center x,y,z, meters |
| `rotation_y`, `alpha` | KITTI camera rotation and observation angle, radians |
| `correct` | Fixed one-to-one Moderate TP=1, incorrect=0 |
| `ignored` | True excludes the row from selective/calibration metrics |
| `matched_gt_id` | GT annotation line ID, empty when unmatched |
| `match_iou` | Matched upright oriented IoU3D, zero when unmatched |
| `ignore_reason` | Empty, `ignored_gt`, or `prediction_height_or_class` |

Only the declared inference features in `features.py` enter models. IDs, split, condition, GT correspondence, correctness, and ignore flags are never estimator input columns. GT is used for supervised training targets and evaluation only.

## Augmented feature tables

`all_candidates_with_features.csv.gz` contains every partition/condition with the following additions. `scored_candidates.csv.gz` contains final-test candidates with the same additions and all model probabilities.

| Column | Definition |
| --- | --- |
| `expected_log_support` | Frozen E[log(1+count) / range,predicted geometry] estimate |
| `relative_support` | Observed log support minus expected log support |
| `support_ratio` | exp(clipped relative support); +1-smoothed count ratio |
| `standardized_support` | Relative support divided by frozen estimated scale, min scale 0.1 |
| `score_x_support` | Native score times relative support |
| `range_x_support` | Horizontal range times relative support |
| `q__REGIME__METHOD` | Predicted correctness probability for that fitted model |

When flagging a box, use risk `r=1-q`; larger risk means less trusted. Choosing a threshold on q accepts candidates with q>=cutoff.

## Frame registry and corruption audits

`frames.json` includes frame/split/condition/detector, `eligible_gt`, `candidate_count`, and `gt_labels`. Labels retain camera and LiDAR box representations for official AP and auditability. Empty candidate frames are retained. `corruption_audits.json` stores input/retained point counts, fractions, seeds, 64-center occupancy, and 180-bin elevation histograms with edges in radians.

## Saved estimators and manifests

`models.joblib` contains expected support and scale forests; temperature/Platt/isotonic calibration objects; fitted LR models keyed by `(regime,method)`; fixed feature sets; selected hyperparameters; and support-fitting frame metadata. XGBoost appears only when requested.

`collection/manifest.json` declares `data_kind` (`KITTI` or `SYNTHETIC`), source, packages, detector, and seeds. Real `collection_signature.json` also hashes the checkpoint, config, sensor model, and split lists for safe resumption. `fit_manifest.json` fingerprints data/models/thresholds and predeclares the primary endpoint. `FINAL_TEST_LOCK.json` records that evaluation was opened; `results_manifest.json` confirms completion and scopes the scientific conclusion. A lock without completed results indicates an interrupted/failed run.

## Result tables

| File | Grain / meaning |
| --- | --- |
| `metrics.csv` | One row per method/regime/condition/native-score subset; selective/calibration/error-ranking metrics |
| `detector_summary.csv` | Native output counts, recall/FNs/prevalence and official AP at 0.01/0.05/0.10 |
| `operational_thresholds.csv` | Frozen clean-calibration threshold, achieved test coverage/risk, fixed-label and rematched recall, official AP |
| `primary_endpoint.csv` | Paired proposed-minus-native/LMD-lite bootstrap comparisons at 0.05 and 0.10 |
| `risk_coverage.csv.gz` | Full tie-averaged curve at every integer acceptance count |
| `official_ap/*.json` | Native/retained-set official KITTI outputs; synthetic runs explicitly mark inapplicable |
| `main_results.csv` | Main clean-training, 0.05-score report slice |
| `ablation_results.csv` | All mandatory feature/model ablations in the main regime |
| `training_regimes.csv` | Native/LMD-lite/proposed across all four training regimes |
| `score010_sensitivity.csv` | All sensitivity results at native score >=0.10 |
| `decoupling_diagnostics.csv` | Score/support relationships stratified by condition and correctness |
| `corruption_summary.csv` | Mean/min/max point retention by condition |
| `backbone_comparison.csv` | Both detectors' main methods under each condition, never pooled candidates |

All risk, calibration, AUROC/AUPRC, recall, and CI delta values use proportions unless the column explicitly says percentage points. Official AP3D_R40 is on the KITTI percentage scale. Nulls/blank cells are mathematically undefined/inapplicable metrics, not unfinished values.
