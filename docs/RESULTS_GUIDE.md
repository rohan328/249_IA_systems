# Understand the outputs at every step

Use this guide with either an actual KITTI run or the included synthetic validation. The pipeline intentionally uses the same schemas for both, but every manifest/report states the data kind. **Synthetic outputs validate software; they cannot establish the project's research claim.**

## 1. Input validation and detector provenance

Read `splits/manifest.json` and confirm counts 3,712 / 1,884 / 942 / 943. Never split candidates independently. The original standard split source files differ in ordering from sorted committed frame lists; their source hashes are recorded separately.

For a real run, inspect `checkpoints/*.provenance.json`. Each file identifies the checkpoint/config hashes, upstream source commit, exact detector-training IDs, and training source. A config or checkpoint hash failure means the experiment is not the one that was registered. Fix the input mismatch before inference.

`data/kitti/detector_data_manifest.json` confirms the augmentation database source. `gpu_smoke.json` confirms actual CUDA kernels and both detectors ran; its metrics on one detector-training frame are diagnostic and are not final-test performance.

## 2. Sensor expectation and corruption checks

Inspect the run-level `sensor.json`. It contains 64 sorted elevation centers, the clean monitor-training median point count, fitting frame IDs and split hash. None may come from calibration or test frames.

In each `collection/corruption_audits.json`, every frame/condition has:

- `seed`: deterministic corruption seed.
- `original_points` and `retained_points`: raw counts before detector preprocessing.
- `retained_fraction`: actual fraction, not the nominal condition label.
- `line_occupancy`: 64-bin counts after corruption.
- `elevation_histogram` and edges: angular distribution.

Dropout retained fractions should be near 0.75/0.50/0.25, with ordinary sampling variation. Simulated line_32 should have zero occupancy on odd center indices; line_16 should have zero occupancy except indices divisible by four. Their retained-point fractions need not equal exactly one half/one quarter because elevation-center occupancies are not uniform. `report/figures/corruption_validation.png` and `report/corruption_summary.csv` summarize these checks.

## 3. Master detector candidates and labels

`collection/candidates.csv.gz` contains every post-NMS Car box at native score >=0.01. Example inspection:

```python
import pandas as pd
t = pd.read_csv("artifacts/validation/voxelnext/collection/candidates.csv.gz", dtype={"frame_id": str})
print(t.groupby(["split", "condition"]).agg(candidates=("candidate_id", "size"), correct=("correct", "sum"), ignored=("ignored", "sum")))
print(t[["candidate_id", "score", "range", "point_count", "correct", "ignored", "matched_gt_id", "match_iou"]].head())
```

For a real run, replace only the concrete run directory in that inspection command with your output location. The package does not require source-code changes.

`correct=1` is a one-to-one IoU>=0.70 match to eligible Moderate Car GT. An unmatched or duplicate box is incorrect unless ignored by the selected policy. `ignored=True` removes a candidate from trust-risk calculations; it does not erase it from the master table. The official evaluator handles ignores independently for AP.

`collection/frames.json` also includes frames with zero candidates and all eligible GT counts. Their objects still contribute false negatives and their frame IDs remain in the bootstrap sampling universe. Do not infer the number of test frames from candidate rows alone.

## 4. Expected support and monitor fitting

`fitted/support_fit.json` lists the clean-correct fitting frames/candidate count. It must be a subset of monitor-training only. `fitted/selection.json` records the selected logistic C for every method and regime, along with its **clean calibration** AURC and Brier score. These are selection metrics, not held-out research results.

`fitted/thresholds.json` records thresholds for every method/regime and score subset. Keys such as `clean|0.05|proposed` identify the training regime, native-score minimum, and method. Operational thresholds accept all ties. They can retain more than 80% even on clean calibration when many predictions share a score, particularly with isotonic regression.

`fitted/models.joblib` contains fitted estimators. Load only your own trusted model files; joblib/pickle is executable serialization. Refit on the target environment if scikit-learn versions differ. Do not transfer the synthetic fixture models into a real experiment.

## 5. The primary research answer

Open `results/primary_endpoint.csv`. Use the two rows with `score_min=0.05`. They compare proposed with native and LMD-lite at 80% matched coverage on line_32 inputs.

| Field | How to read it |
| --- | --- |
| `delta` | Proposed risk minus baseline risk; negative is better |
| `delta_percentage_points` | The same difference multiplied by 100 |
| `ci95_lower`, `ci95_upper` | Percentile paired frame-bootstrap interval on the proportion scale |
| `n_resamples`, `valid_resamples` | Requested and finite replicates; check for degenerate empty samples |
| `success` | True only if the upper interval bound is below zero |

For example, a delta of -0.03 means 3 percentage points fewer incorrect accepted boxes at the same candidate coverage. An interval crossing zero does not meet the registered criterion, even if the point estimate is favorable. Both comparisons must pass. The 0.10 rows are the predeclared candidate-threshold sensitivity.

**Check for a floor effect before interpreting a zero delta.** Compare each method's `risk80` with the oracle floor `max(0, (p − 0.2) / 0.8)`, where `p` is `error_prevalence`. If every method equals the floor, the endpoint cannot separate rankings and a [0, 0] interval is uninformative. This is the case on the real KITTI run (`artifacts/kitti_ap_corrected`), where `p` is 0.83–0.90. Use AURC, error AUROC and the exploratory low-coverage risk in `exploratory/` (from `scripts/exploratory_low_coverage.py`) to describe ranking differences. Label them exploratory.

Start with VoxelNeXt. PointPillars is secondary. `comparison/comparison.md` scopes the conclusion across the two detectors without pooling their different candidate sets. Synthetic manifests set `primary_claim_supported` to null even if a fixture's computed interval happens to be favorable.

## 6. Ranking across conditions

`results/metrics.csv` contains every method × regime × corruption × native-score subset. The main slice is `regime=clean`, `score_min=0.05`. Other regimes are ablations, not replacements for the primary clean-to-sparse test.

Risk60/80/90 and AURC are lower-is-better. Error AUROC and error AUPRC are higher-is-better. AUPRC targets incorrect candidates and should be interpreted alongside error prevalence; a random ranking's expected precision is related to that prevalence. Compare methods on the same condition/candidate set. Do not compare different corruption conditions as if they contained identical emitted boxes.

`results/risk_coverage.csv.gz` keeps the complete curves. `report/figures/risk_coverage.png` visualizes native, confidence+range, LMD-lite, and proposed curves across all six conditions. Isotonic ties are averaged. Temperature and positive Platt scaling preserve mathematical native order, so their AURC must match native confidence even if their calibration improves.

`report/ablation_results.csv` includes raw support, density, residual representations, global-support removal, and interaction removal. Compare `lmd_lite` against `proposed` for incremental value; compare residual representations with `no_interactions` for a controlled additive comparison.

## 7. Calibration is a separate question

ECE15, Brier score, and NLL are lower-is-better and use predicted correctness probabilities. `calibration_and_decoupling.png` includes a line_32 reliability plot. Good calibration can coexist with poor error ranking, and a strictly monotone calibration transformation can change NLL/ECE without changing AURC. Do not claim better selective ranking from calibration alone.

Blank CSV metrics or JSON null indicate an undefined quantity, such as AUROC on a single-class subset or risk when no candidates are accepted. They are not missing implementations or zero error.

## 8. Operational threshold transfer and missed objects

`results/operational_thresholds.csv` applies the **same clean-calibration cutoff** on each condition. Check achieved coverage before comparing its accepted risk. A method that accepts almost nothing can have a low risk while providing little useful coverage.

`accepted_recall` uses the original fixed TP labels. `rematched_object_recall` additionally rematches retained boxes with the proposal's score-greedy rule, so a retained duplicate can recover an object whose originally matched candidate was rejected. This supplemental recall is not an official AP statistic. AP uses the official evaluator's matching independently.

`results/detector_summary.csv` reports native candidates, false negatives, recall, prevalence, and official Easy/Moderate/Hard AP3D_R40 at score floors 0.01, 0.05, and 0.10. The 0.01 row is the master detector output before monitoring. Official AP values are percentages (0–100); candidate risk and recall are fractions (0–1).

`results/official_ap/` stores the actual evaluator outputs for native subsets and every frozen-threshold selection. All retained boxes keep their original detector scores/order. The monitor cannot recover objects the detector never emitted; report missed objects even if accepted risk improves.

## 9. Diagnose a positive or negative result

Read `decoupling_diagnostics.csv` and the confidence/support figure. Inspect native confidence versus observed support, relative-support means for correct versus incorrect boxes, and the correct-candidate residual distribution across conditions. If confidence still rises with support and already ranks errors well, residual information may add little. If LMD-lite matches proposed, ordinary density/range features may suffice. If correct sparse candidates have a shifted residual distribution, the clean expectation may fail to transfer. These are diagnostic associations, not causal proofs.

Read all cross-corruption outputs: use line tests for the dropout-trained model and dropout tests for the line-trained model. Compare corruption-aware models separately. Report all conditions even when they weaken the hypothesis.

## 10. Submission and reproducibility artifacts

`report/report.md` and the self-contained `report/report.html` are generated reports with measured tables and interpretations. The HTML can be printed to PDF through a browser. Figures are standalone PNG files. All candidates with residual features are saved in `results/all_candidates_with_features.csv.gz`; test candidates additionally have every model probability in `scored_candidates.csv.gz`.

Keep collection/fit/results manifests, split lists, provenance records, training logs, and the final-test lock with your submission archive. `FILE_GUIDE.md` explains every packaged file. The project includes the original inputs so a reviewer can trace changes back to the proposal and feedback.
