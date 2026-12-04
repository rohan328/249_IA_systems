# Troubleshooting and recovery

## Wrong Python or missing commands

Run `python --version` and `python -m pip show sparse-lidar-trust-249`. Activate your environment and run `python -m pip install -e .` from the repository root. Alternatively, the CPU checks run directly with `python scripts/run_tests.py` and `python scripts/run_demo.py --output artifacts/new_check` without installing the package itself, as long as the analysis dependencies are installed.

## CUDA not available

`nvidia-smi` must work on the host. In Python, `torch.cuda.is_available()` must be true. A CPU-only PyTorch wheel cannot execute OpenPCDet detector inference. Install the documented CUDA wheel in the separate GPU environment, and confirm driver/container GPU access. The CPU demo is software validation, not a replacement for CUDA research inference.

## Extension import or ABI errors

Keep NumPy, PyTorch, CUDA toolkit, spconv, and compiled OpenPCDet extensions consistent with the GPU guide. Rebuild OpenPCDet after changing the PyTorch/CUDA versions. Do not mix a compiled extension from another environment. The actual CUDA smoke script validates kernels before the long run. SharedArray/scikit-image/OpenCV require native system libraries; the supplied Dockerfile installs common build/runtime prerequisites.

## Out-of-memory during training or inference

Use the supplied batch-one, AMP configurations and close other GPU processes. `MAX_JOBS=2` controls build parallelism, not GPU model memory. Additional architecture/voxel-limit changes must be disclosed as a different detector config and followed by retraining/provenance registration. In the real run, batch-one inference ran on an 8 GB RTX 3060 Ti; training ran on 12 GB P100s, so training peak memory on an 8 GB card has not been measured.

## Missing point clouds, calibrations, images, or labels

Use the exact layout in `DATA_DOWNLOAD.md`; avoid an extra nested directory from ZIP extraction. All four archive types are required. Images provide dimensions/FOV even though the models are LiDAR-only. KITTI Raw and KITTI-360 files cannot be substituted. The validation command gives the exact missing filename.

## Login page or expired dataset URL downloaded

Use the official KITTI portal and refresh the authorized link. `download_kitti.py` rejects non-ZIP content. Keep partial downloads for consistent resume; the script only appends when HTTP Range/validator semantics are valid. You can always download with your browser and use the offline extraction route.

## Checkpoint provenance rejected

Compare the actual checkpoint/config SHA-256 with the registration. Refreshing path-dependent configs after registration can change their hash; register only after configuration is fixed. Do not replace the registered hash to conceal a changed model. Document/re-register a new experiment with its actual training source. Unknown training IDs or any overlap with monitor frames are intentionally rejected.

## Sensor fit mismatch on resume

Use the same committed monitor-training split, sensor model, checkpoint/config, seed, and source commit. A changed signature must use a separate extraction directory. The old shards should not be mixed with a new detector or corruption model.

## A frame/condition shard was interrupted

Only final `.json.gz` shards are reused. Incomplete `.tmp` files are replaced when that frame is rerun. Completed shards are never regenerated during a compatible resume. The merged table is derived from the shards and can be reconstructed without detector inference. Do not edit shard contents by hand.

## A final-test lock exists without completed results

An interrupted or failed final run keeps `FINAL_TEST_LOCK.json` and partial outputs. Preserve it and the failure log. Diagnose the concrete failure before a new run directory is opened, and record the correction. A completed result can always be reported again through the `report` stage without refitting or retesting. Avoid repeated final-test model selection.

## A metric is blank or null

AUROC requires both labels; accepted risk requires accepted candidates; recall requires eligible GT. Synthetic runs explicitly have no official KITTI AP. The data dictionary distinguishes these cases. Zero would be a fabricated numerical result, so undefined/inapplicable values remain explicit.

## Very long official AP runtime

The required frozen-threshold evaluations cover many accepted sets. Identical sets are cached. Detector inference is not repeated for monitors. Keep all metric/feature ablations in the saved tables; report generation can be repeated independently. If a run needs interruption, retain outputs/logs and respect the final-test lock rather than silently reducing the evaluation matrix.

## Workflow tests fail on a fresh clone

The ten tests in `tests/test_workflow.py` read the synthetic validation outputs in `artifacts/validation/`, which are not in git. Run `python scripts/run_demo.py --output artifacts/validation` once, then `python scripts/run_tests.py`.

## Reproducing provided synthetic models on a different scikit-learn version

Run the demo afresh on that environment instead of loading a pickle from a different scikit-learn version. The provided validation manifest records actual versions used. Synthetic reports remain available as HTML/CSV without loading any estimator files.
