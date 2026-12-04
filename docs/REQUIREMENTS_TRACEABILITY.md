# Proposal and feedback implementation checklist

“Implemented” means code is present. The real GPU/KITTI experiment has since been executed for both detectors (results in `artifacts/kitti_ap_corrected/`); the only item not run is the optional XGBoost ablation. See `IMPLEMENTATION_STATUS.md` for the execution record and outcome.

| Source requirement | Implementation | Verification/output |
| --- | --- | --- |
| Modern detector as main backbone | VoxelNeXt primary; official config and code commits pinned | Both configs, source manifest, comparison module |
| PointPillars retained as secondary | Shared adapter and complete separate run | Two fixture end-to-end runs; both detectors trained and evaluated on KITTI |
| Test whether decoupling persists across backbones | All feature/monitor metrics on both; per-backbone claim, no pooling | `comparison.md`, decoupling plots/statistics |
| KITTI Car, official Easy/Moderate/Hard AP3D_R40 | `official.py` delegates to pinned evaluator | Native and retained-set AP JSON; not approximated on CPU |
| Document checkpoint provenance, no monitor-test training | Strict hashes and exact train ID checks; train-only DB/config | Registration checks, `checkpoints/*.provenance.json` for both executed checkpoints |
| Standard 3712/3769 split; 50/25/25 held-out | Committed 1884/942/943 lists, seed 249 | Split determinism/disjointness/immutability tests |
| Every corruption of a frame stays in one split | Frame-indexed generation/collection; loader rejects cross-split IDs | Candidate/schema and split tests |
| Train clean, corruption-aware, both cross-corruption directions | Four fixed regimes | 720 metric rows per backbone in executed fixture |
| Expected support clean-correct train only and frozen | Dedicated expectation/scale fit plus fitting record | Integration check against actual candidate IDs/counts |
| Dropout p=0.75/0.50/0.25 before preprocessing | Raw-point deterministic Bernoulli retention | Empirical/determinism test, per-frame seeds/audits |
| 64 frozen elevation centers; alternating/every-fourth selection | Training-only 1D k-means; nearest-center assignment | Line occupancy/nesting tests; histograms/fractions |
| Public transform preferred if reproducible | No specific verified external transform adopted; explicit proposal fallback used | Disclosed in protocol and source references |
| Fixed post-NMS master at score 0.01 | Both detector and VoxelNeXt dense-head thresholds lowered | Adapter source; real smoke script exercises inference |
| Nested score subsets 0.05/0.10 | Shared candidate masks; never rerun NMS | Invariant method-count tests; all sensitivity outputs |
| Moderate labels, native-score order, one-to-one IoU>=0.70 | `matching.py` exact upright oriented geometry | Closed-form geometry and duplicate/prioritization tests |
| Selected-evaluator ignore and DontCare policy | Actual upstream clean_data wrapper, explicit 3D DontCare behavior | Differential 90 randomized cases plus known-answer tests |
| All proposed basic features | Explicit allowlist in `features.py` | Feature tests and saved complete candidate schema |
| Expected log point support conditioned on range/geometry | Clean-correct random-forest conditional mean | Serialized estimator and fit metadata |
| Proposed LR plus predeclared interactions | Support, confidence×support, range×support | Model feature sets; full inference without GT test |
| Native confidence baseline | Native quality | Exact per-candidate output |
| Temperature, positive Platt, isotonic | Constrained calibration + isotonic | Monotonicity, known calibration metrics, tie tests |
| Confidence+range baseline | Standardized logistic | All four regimes executed on fixtures |
| Strong LMD-lite baseline | Confidence, range, geometry, support/density, frame support | Critical comparison and baseline naming kept explicit |
| Optional XGBoost capacity ablation | Fixed XGBClassifier configuration and CLI switch | Optional dependency; **not executed** in the real run |
| Raw count vs density vs relative support | Three fixed feature ablations | Ablation CSVs |
| Additive vs ratio vs standardized residual | Additive no-interactions, +1-smoothed ratio, conditional-scale residual | Declared formulas/features and report |
| With/without global frame support | Proposed no_global and LMD no_global | Ablation CSVs |
| With/without interactions | Proposed vs no_interactions | Ablation CSVs |
| Matched coverage vs clean-calibration-frozen thresholds | Fractional tie-average coverage and frozen kth-quality cutoff | Separate metrics/operational outputs |
| Primary 80% line_32 endpoint | Registered clean regime, score 0.05 | Two paired baseline intervals per detector |
| 1000 paired frame-bootstrap samples, recut each draw | Weighted frame multiplicities and exact tie groups | Explicit replication oracle; 1000-resample executed runs |
| Claim only if both upper bounds <0 | Literal conjunction; synthetic claim always null | Results manifests and comparison scopes |
| Risk60/80/90, curves/AURC | Complete streamed curves, tie-averaged risks | Exhaustive tie-permutation oracle |
| Error AUROC/AUPRC | Incorrect class and 1-q | Single-class undefined handling tested |
| Correctness ECE15/Brier/NLL | Equal-width bins and clipped log-likelihood | Known-answer unit tests |
| AP, recall, candidate counts, error prevalence, FNs | Detector summary at 0.01/0.05/0.10; official AP adapter | Output schemas and real-run code |
| Preserve native order for retained-set AP | Official annotation builder sorts by native score | No monitor score substitution |
| Inspect negative result explanations | Confidence/support and expectation-transfer diagnostics | Generated figure and decoupling CSV |
| One row per candidate with features/matches/ignores | Raw table plus all-partition residual feature export and test model scores | Export coverage integration test |
| Record sources, configs, checkpoint hash, splits, seeds, versions | Source/collection/fit/results/checkpoint manifests | Source hash tests, frozen input checks |
| Milestone deliverables | Complete stage runners, tests, tables, reports, reproducibility guide | Every stage executed on fixtures and on real KITTI |
| Literature review referenced by proposal | Focused survey and method mapping | `literature_sota_survey.md` |
| Explain every file/folder, readable code | Module docstrings, folder READMEs, full file guide | Documentation generator + completeness audit |
| Run/download/interpretation guides | README and three detailed guides | Concrete commands, no empty configuration templates |
| Honest executed results and limitations | Synthetic watermarking; registered endpoint reported as not met, with the oracle-floor explanation; post-hoc analyses labelled exploratory | `IMPLEMENTATION_STATUS.md`, `artifacts/kitti_ap_corrected/` |
