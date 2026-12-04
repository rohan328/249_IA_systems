# Project 249 AP evaluation repair

> **Status (applied and executed).** The repair was applied to OpenPCDet as commit `70cbeaf` on the `project249` branch (see `docs/GPU_RUN.md`), `verify_gpu.py` passed, and `reevaluate.py` produced `artifacts/kitti_ap_corrected/`, the authoritative results. Corrected Moderate AP3D_R40 on clean input is 74.62 (VoxelNeXt) and 73.92 (PointPillars). The notes below were written before the run and are kept as the diagnosis record; statements such as "not yet known" or "HEAD 9007e4f" describe that moment.

## Confirmed cause
Commit 92c0c8f27e065fd72a0b519d7e60d18409db71ff replaces the official overlap functions with broken CPU implementations. HEAD 9007e4f retains them.

1. BEV receives five columns [x,z,length,width,rotation_y], but box_overlap_cpu reads indices 3,4,6 as if given seven columns. Index 6 is out of bounds. Without Numba bounds checks this can produce invalid values instead of a useful exception.
2. d3_box_overlap_cpu treats camera boxes [x,y,z,length,height,width,rotation_y] as LiDAR-like boxes: it uses x/y as the ground plane and z as vertical, and assumes centered vertical coordinates. KITTI needs x/z ground plane and bottom-centered y with height at index 4.
3. Multiplying overlap lengths on four separating axes is not polygon intersection area. Even identical unrotated rectangles double-count their area; rotated rectangles require actual polygon intersection. The interval formula is also incorrect for containment.

Reproduction on the submitted function, with the Numba decorator removed to inspect its arithmetic: identical camera boxes [0,1.5,20,4,1.5,1.8,0] yield IoU -1.5, expected 1. BEV evaluation raises IndexError for index 6 on a five-column array. Removing the decorator changes error visibility, not the wrong formulas.

This explains why image AP remains high while BEV/3D AP collapses. The project labels use sparse_trust.geometry.iou3d, a separate function unaffected by this commit. The original GPU smoke test checks the detector CUDA IoU extension, not the KITTI evaluator's overlap implementation.

## Required reruns
No 80-epoch detector training, no collection, and no monitor fitting are required for this evaluator-only repair. Reuse the existing collected candidates and frozen monitors. Rerun evaluation, reports, and comparison. Existing final-test results are preserved as an invalid-evaluator run; the correction is documented and does not change the hypothesis or endpoint.

The actual source matches the original sparse_trust implementation except for blank-line handling in calibration files. The git history also contains compatibility changes in 84534c9 and a Path import in 9007e4f; those are preserved. The final commit deletes many dataset ImageSets files; this repair does not restore them or require them for cached-prediction evaluation. Restore the appropriate registered splits separately if future training or collection requires them.

## Run from the project root, in your existing project249 environment
Extract this archive so the repair249 folder is directly inside project249. The following uses the OpenPCDet path in the supplied run.json:

```bash
python repair249/apply_fix.py --repo external/OpenPCDet
python repair249/verify_gpu.py --repo external/OpenPCDet
python repair249/reevaluate.py --project . --settings run.json --output artifacts/kitti_ap_corrected
```

Use the actual OpenPCDet location consistently if it differs from external/OpenPCDet. The reevaluation script reads the original artifact and repository paths from run.json. Output must be a new directory. The script checks the repair hash and input presence, runs the GPU diagnostic again, and then evaluates both detectors using the original collection and fitted directories. Reports and comparison go under artifacts/kitti_ap_corrected.

Do not simply rerun scripts/run_real.py --stage evaluate: it skips a detector if its existing results_manifest.json is present. Do not delete FINAL_TEST_LOCK.json to bypass that behavior. This package writes a distinct correction run.

The original machine must still have collection/candidates.csv.gz for both detectors. These are missing from the uploaded results archive. If absent there too, recover them from collection shards or another backup before considering repeated inference. Do not use synthetic validation tables.

## GPU test and limits
verify_gpu.py tests actual installed BEV/3D overlaps for identical, shifted, separated, vertically shifted and rotated boxes. It also checks that 50 perfect predictions receive 100 AP_R40 for image/BEV/3D across all difficulties. Any failure stops reevaluation. It exercises the retained lazy CUDA compilation change in rotate_iou.py. If compilation fails, retain the error and fix CUDA/Numba compatibility; do not restore the broken CPU fallback.

Locally verified: broken-function reproduction; restored overlap integration with independent CPU polygon clipping for five analytical examples; backup creation; installer idempotence; script syntax. CUDA and full real-data reevaluation could not be executed in this environment. Corrected KITTI AP numbers are not yet known.

## Findings that will remain after the AP repair
Risk@80% uses the separate candidate labels. The original primary-condition Risk@80% values already attain the oracle lower bound for native/LMD-lite/proposed: VoxelNeXt 0.8182113903 (1,453 correct of 9,991), PointPillars 0.8651555261 (1,467 correct of 13,599). The exact expression is 1 - correct/(0.8*N). Fixing official AP will not create improvement in this endpoint. Keep the registered result and describe lower-coverage follow-ups as exploratory.

## Contents
- apply_fix.py: guarded replacement of only the known broken eval.py; backs up original bytes.
- eval.py.restored: exact evaluator from 84534c9, before the broken CPU fallback.
- repair_manifest.json: source commits and before/after SHA-256 hashes.
- verify_gpu.py: actual CUDA evaluator diagnostic and perfect-prediction AP check.
- reevaluate.py: reuse frozen candidates/monitors; regenerate evaluation/reports/comparison in a fresh output directory with correction provenance.
- README.md: diagnosis, commands, validation and limitations.

The restored evaluator is from OpenPCDet; its license is included as OpenPCDet_LICENSE.
