# Reproduce and audit a run

Use the committed split lists and pinned upstream sources. Rebuilding a generated configuration on a new machine changes its absolute base-file path, so refresh configuration **before** training or checkpoint registration. The registered config hash must then remain fixed.

## OpenPCDet source

The exact OpenPCDet commits used by this project ship in `third_party/openpcdet_project249.bundle`; [GPU_RUN.md](GPU_RUN.md) gives the restore commands and what each commit does. Re-collect at `84534c9`, the commit the checkpoints record. Evaluate at the `project249` branch tip, which restores the official evaluator.

## Seeds and determinism

| Operation | Seed / rule |
| --- | --- |
| Detector training | OpenPCDet `--fix_random_seed`: 666 |
| Monitor frame partitions | NumPy default_rng(249) applied to sorted held-out frame IDs |
| Elevation point sample | SHA-256-derived seed of frame and `elevation_fit` |
| K-means and CPU estimators | 249; residual scale forest uses 250 |
| Raw corruptions | SHA-256-derived seed of frame and exact condition name |
| Paired bootstrap | SHA-256-derived seed of backbone and score minimum, rooted at 249 |

Deterministic corruption files/arrays and estimator random states do not imply bitwise identical GPU results on every CUDA/PyTorch/hardware combination. Record actual installed versions and device information from the provided manifests/smoke outputs. The saved candidate table is the authoritative analysis input for a completed run.

## Before the final test

Verify dataset layout; compare split hashes; inspect training-data provenance; run CUDA smoke checks; validate ignore/geometry tests; inspect only training/calibration outputs for model selection. Freeze `models.joblib`, `thresholds.json`, and `fit_manifest.json`. The registered main test uses the clean regime, simulated line_32, native score >=0.05, 80% coverage, and 1,000 paired frame resamples against native and LMD-lite.

## After the final test

Keep the exclusive test lock, completed result manifest, all tables, source/config/checkpoint/provenance metadata, and logs. Rebuilding a report does not repeat detector inference or model evaluation. Do not tune a new monitor on the locked-test results and present its interval as the preregistered primary result.

## File integrity

A packaged archive includes a fresh `CHECKSUMS.sha256`. The copy committed in this repository is from the original package, before the real run, and is stale: it lists synthetic files that are not in git and does not cover the KITTI results, demo or later edits. Rebuild the archive (below) to get a current one. On Linux/macOS, run from an unpacked archive's `project249` folder:

```bash
sha256sum -c CHECKSUMS.sha256
```

On macOS without `sha256sum`, use:

```bash
shasum -a 256 -c CHECKSUMS.sha256
```

The packaging script regenerates all folder documentation and the file inventory, hashes every packaged file except the checksum manifest itself, creates deterministic ZIP entries, and verifies the archive CRC. To build a new archive after authorized modifications:

```bash
python scripts/package_project.py --output ../project249_complete.zip
```

Downloaded data, external upstream builds, registered real detector checkpoints, Python caches, and local virtual environments are excluded from this source archive. Real detector checkpoints are represented by hashes/provenance and can be distributed separately when appropriate; synthetic analysis models and all validation outputs are included in the archive (in the git repository they are not tracked; regenerate them with `scripts/run_demo.py`).

## Core audit questions

Does the detector's documented training set exclude all monitor frames? Were elevation/expected-support fits confined to their declared clean-training inputs? Do all methods rank identical candidate IDs? Do monotone calibrators have identical ranking metrics to native confidence? Are ignored candidates excluded from trust risk but passed to the official AP policy? Are empty frames included in recall and bootstrap accounting? Does the primary claim require both paired upper bounds below zero? Do operational outputs show achieved coverage and missed objects? The tests and saved metadata address each question.
