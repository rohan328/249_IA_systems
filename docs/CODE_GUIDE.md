# Code walkthrough

Every authored Python module has a module docstring explaining its purpose. Functions document important coordinate conventions, data boundaries, or algorithm choices. Every code and data folder has a README (`demo/` and `renders/` are described in the main README). `FILE_GUIDE.md` inventories the packaged files, including generated artifacts. Bundled upstream files are preserved with original licenses and external attribution rather than rewritten as if authored here.

## Data flow

```mermaid
flowchart TD
  A["KITTI and registered frame lists"] --> B["Frozen detectors and raw corruptions"]
  A --> C["Clean training sensor reference"]
  C --> B
  B --> D["Master candidates, features, labels"]
  D --> E["Clean-correct expected support"]
  D --> F["Training regimes and clean calibration"]
  E --> F
  F --> G["Frozen monitors and thresholds"]
  D --> H["Locked test candidates"]
  G --> I["Paired evaluation and official AP"]
  H --> I
  I --> J["Reports and backbone comparison"]
```

This diagram shows data dependencies; it does not imply that GT labels are monitor inputs. The inference feature list is explicitly selected in `features.py`.

## Source modules

| Module | Responsibility and what to read first |
| --- | --- |
| `__init__.py` | Package identity/version |
| `__main__.py` | Enables `python -m sparse_trust` |
| `cli.py` | All analysis-stage arguments and dispatch; use `--help` |
| `utils.py` | Stable hash-based seeds, streamed SHA-256, portable JSON, versions/manifests |
| `data.py` | Frozen splits, KITTI point/label/calibration parsing, box coordinate conversion, input validation |
| `geometry.py` | Exact upright oriented IoU via convex polygon intersection; chunked points-in-box counting |
| `corruption.py` | Training-only 64-center fitting, raw-point dropout/line selection, complete corruption audits |
| `matching.py` | Official eligibility wrapper plus proposal-specific native-score greedy one-to-one TP/FP labels |
| `features.py` | Inference-only features, residual representations/interactions, declared feature sets |
| `detector.py` | Lazy PyTorch imports, frozen CUDA inference, FOV filtering, dense-head/detector score overrides, official projection |
| `collection.py` | Checkpoint provenance checks, sensor fitting, resumable shards and merged candidate/frame tables |
| `monitors.py` | Expected support/scale forests, positive-slope calibration, isotonic, all logistic regimes and optional XGBoost |
| `metrics.py` | Tie groups, fractional coverage, exact full risk curves, calibration, frame-cluster bootstrap |
| `official.py` | Official AP adapter and explicitly separate rematched object recall |
| `experiment.py` | Fit/calibration boundaries, model/threshold hashes, final-test lock, all evaluations/exports |
| `reporting.py` | Measured result tables, Markdown/self-contained HTML, standalone scientific figures |
| `comparison.py` | Required VoxelNeXt/PointPillars comparison and scoped conclusions |
| `demo.py` | Marked synthetic detector fixtures that exercise the production analysis functions |

## Entry scripts

`download_kitti.py` safely extracts official archives and resumes authorized transfers. `fetch_sources.py` refreshes pinned sources or rebuilds generated configs offline. `prepare_detector_data.py` creates only detector-training infos and the augmentation database. `train_detectors.py` trains both fixed-epoch backbones, captures logs, and registers provenance. `register_checkpoint.py` handles separately verified existing checkpoints. `configure_run.py` writes settings from concrete existing files. `gpu_smoke.py` exercises actual kernels and both detectors on detector-training data. `run_real.py` runs all production stages or one selected stage. `run_demo.py` runs the CPU validation. `run_tests.py` runs the complete standard-library test suite. `document_tree.py` regenerates folder explanations and the file inventory. `package_project.py` creates a reproducible deliverable archive and checksums.

Post-hoc and presentation scripts sit outside the registered pipeline and never touch the locked results: `exploratory_low_coverage.py` and `exploratory_anchoring.py` (exploratory analyses in `artifacts/kitti_ap_corrected/exploratory/`), `render_rejection_examples.py` (bird's-eye examples), and `export_demo_scene.py`, `export_demo_variants.py` and `make_demo_voice.py` (data and narration for the Three.js pages in `demo/`).

## Algorithms worth inspecting

`RiskRanking.groups` collapses ties rather than breaking them using row order. At a coverage boundary, its risk uses the error fraction of the tied group and accepts an expected fraction of that group. `curve` uses the expected number of errors at each position in a tie, equivalent to averaging all permutations. The tests compare this against exhaustive permutations in a small known case.

`paired_bootstrap` samples **frames**, converts the draw counts into candidate weights, then recalculates each method's coverage cut. It includes frames with no candidate rows. A test compares its confidence interval with explicit frame replication, providing an independent oracle.

`match_candidates` obtains difficulty/ignore eligibility from `clean_data` in real extraction and asserts agreement with the CPU implementation. It then applies the proposal's different score-greedy labeling rule. The pinned ordinary Python upstream function is extracted with AST for CPU differential tests without importing CUDA or faking an official AP evaluator.

`OpenPCDetDetector.predict` uses the actual upstream dataset preprocessing and `generate_prediction_dicts` conversion. VoxelNeXt has a filtering score threshold in its dense head; lowering only detector post-processing would silently truncate the master candidates. The adapter sets both relevant thresholds to 0.01.

## Safe modifications

Change a scientific setting only before final-test evaluation, in a separately named experiment with documented config/protocol changes. Use calibration outputs for model selection. Keep the primary detector and primary test fixed. A code correction after a discovered bug should preserve failed-run logs and disclose why rerunning was necessary. Generated reports can be recreated freely from completed results because that does not refit or retest models.

## Memory and runtime choices

Raw point support is chunked per box and does not allocate a full points×boxes tensor. Checkpoints are hashed in 1 MB chunks. Collection writes one atomic compressed shard per frame/condition and can resume safely. Risk curves are streamed to gzip CSV. Expected-support forests are bounded in depth, and all CPU estimators use one worker for reproducibility. Official AP is cached by exact retained candidate IDs. The merged candidate tables and logistic fitting remain in memory; the proposal's 32 GB machine should be checked against actual candidate counts before a very high-output detector is substituted.
