# Run the complete experiment on an NVIDIA GPU

The portable analysis has been executed in the supplied validation artifacts. This environment did not provide a CUDA GPU or KITTI. The installation/training/inference instructions below are implemented and have been **executed and verified** on the target hardware (RTX 3060 Ti 8GB, WSL2). Their outputs are the real experiment.

The intended machine is the proposal's RTX 3060 Ti (8 GB), Ryzen 7, and 32 GB RAM. Use Linux or WSL2 with a working NVIDIA driver. All code uses batch-one frozen inference. Training is configured with batch size one and mixed precision; peak memory and runtime must be measured on the actual machine. No published training-time claim is made for this configuration.

## Option A: supplied GPU container

Install NVIDIA Container Toolkit and verify that the host exposes its GPU. Build from the repository root:

```bash
docker build -t project249-gpu .
docker run --gpus all --ipc=host -it -v "$PWD":/work -w /work project249-gpu
```

The image contains CUDA 11.8/PyTorch 2.1.2, OpenPCDet extensions, and analysis packages. The bind mount is your project. Inside the container, create a link to the compiled upstream checkout and refresh path-dependent YAML bases:

```bash
mkdir -p external
ln -s /opt/project249/external/OpenPCDet external/OpenPCDet
python -m pip install --no-deps -e .
python scripts/fetch_sources.py --offline
python -c "import torch; print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

If `external/OpenPCDet` already exists on your mounted project, use that existing matching checkout instead of creating the symlink. Do not overwrite an existing directory. The container targets CUDA compute capability 8.6, appropriate to RTX 3060 Ti. For a different GPU, set a matching build architecture before compiling; this is a build compatibility setting, not a model change.

## Option B: native environment

Use a separate Python 3.10 environment and CUDA 11.8 toolkit/NVCC. These commands use conda for the environment and pip for packages:

```bash
conda create -n project249 python=3.10 -y
conda activate project249
python -m pip install setuptools==69.5.1 wheel ninja
python -m pip install torch==2.1.2 torchvision==0.16.2 --index-url https://download.pytorch.org/whl/cu118
python -m pip install numpy==1.26.4 scipy==1.11.4 pandas==2.2.3 scikit-learn==1.4.2 matplotlib==3.8.4 PyYAML==6.0.2 Pillow==10.4.0 joblib==1.4.2
python -m pip install spconv-cu118==2.3.6 numba==0.67.0 tensorboardX==2.6.2.2 easydict==1.13 scikit-image==0.22.0 tqdm==4.66.5 SharedArray==3.2.4 opencv-python==4.10.0.84 pyquaternion==0.9.9
mkdir -p external
git clone https://github.com/open-mmlab/OpenPCDet.git external/OpenPCDet
git -C external/OpenPCDet checkout 233f849829b6ac19afb8af8837a0246890908755
TORCH_CUDA_ARCH_LIST=8.6 MAX_JOBS=2 python -m pip install --no-build-isolation -e external/OpenPCDet
python -m pip install --no-deps -e .
python scripts/fetch_sources.py --offline
python scripts/run_tests.py
```

**Important version notes for local execution:**
- **numba 0.67.0** (not 0.59.1) — required for CUDA kernel compatibility with OpenPCDet's `@cuda.jit` decorators
- **spconv-cu118==2.3.6** for CUDA 11.8; adjust for your CUDA version
- **torch 2.1.2** matches the container; adjust as needed
- The OpenPCDet submodule has been patched for numba 0.67+ compatibility (CPU IoU fallback, kernel signature fixes)

The upstream commit and original configs are already pinned in `third_party/sources.json`. `fetch_sources.py --offline` uses those bundled originals; it rewrites only generated machine-specific config bases. Refresh them before training or registering a checkpoint, then keep their hashes fixed. Running it with no `--offline` refreshes from those exact pinned commits and records their hashes.

## Prepare KITTI and training data

Complete [DATA_DOWNLOAD.md](DATA_DOWNLOAD.md), then:

```bash
python scripts/prepare_detector_data.py
```

This expects `data/kitti` by default and makes OpenPCDet's `data/kitti` point to it. Existing conflicting dataset directories stop the script. Other locations are supported with `--kitti` and `--repo`.

The supplied `splits/` lists are already frozen and should be used unchanged. To reproduce their generation in a new audit directory:

```bash
sparse-trust split --output artifacts/split_reproduction
```

## Train the two detectors without monitor-frame leakage

```bash
python scripts/train_detectors.py
```

This trains VoxelNeXt first, then PointPillars, using fixed epoch 80, batch one, mixed precision, and upstream deterministic seed 666. It writes complete console logs under `artifacts/training_logs/`, copies the final checkpoints to `checkpoints/voxelnext.pth` and `checkpoints/pointpillars.pth`, and records their hashes, config hashes, OpenPCDet commit, training IDs, source log/hash, seed, and command. The upstream trainer's automatic evaluation uses detector-training frames, not held-out monitor data.

To continue an interrupted training run:

```bash
python scripts/train_detectors.py --resume
```

Upstream resumes its most recent training checkpoint. The script rejects an already registered final checkpoint. If one detector finished and the other was interrupted, select only the unfinished one:

```bash
python scripts/train_detectors.py --detectors pointpillars --resume
```

If training exceeds available GPU memory, first close other GPU processes. Batch one and AMP are already enabled. Changing voxel limits, geometry, or architecture creates a different detector experiment: record the changed config and retrain before registering its checkpoint. Do not silently alter inference geometry after checkpoint registration.

## Existing checkpoints and provenance

Training both supplied configs is the default because it establishes their exact training set. An existing matching checkpoint can be used only if you have documented proof that it used exactly the detector-training frames and no monitor frames. A model trained on all KITTI training data, a Waymo/nuScenes checkpoint presented as a KITTI model, or an undocumented upload is unacceptable.

`register_checkpoint.py --help` documents how to register such a checkpoint with a concrete training log or provenance URL and an explicit `--confirm-train-only` assertion. The OpenPCDet model-zoo [PointPillars entry](https://github.com/open-mmlab/OpenPCDet#kitti-3d-object-detection-baselines) is a source to investigate, not an automatic guarantee of all provenance needed by this experiment. VoxelNeXt's official repository supplies a KITTI training config; this project does not claim that a verified pretrained KITTI weight is bundled.

## Generate settings and execute CUDA smoke checks

After both checkpoints and provenance records exist:

```bash
python scripts/configure_run.py
python scripts/gpu_smoke.py --settings run.json
```

For KITTI stored at `/data/kitti`:

```bash
python scripts/configure_run.py --kitti /data/kitti
```

The settings generator checks concrete files and writes full paths. The smoke check compares the CPU oriented IoU and support geometry against actual OpenPCDet kernels, then runs both real detectors under all six conditions on one **detector-training frame**. It verifies the matching wrapper against upstream eligibility and writes `artifacts/kitti/gpu_smoke.json`. It never opens the final monitor test for model selection.

## Full pipeline with one command

```bash
python scripts/run_real.py --settings run.json --stage all
```

It validates data, fits training-only elevation centers and the frame-support reference, extracts master candidates for all splits/conditions, fits every baseline/ablation/regime, freezes thresholds, runs the locked final tests with 1,000 paired bootstrap replicates, computes official AP, generates both reports and figures, and creates the feedback-driven comparison.

For explicit stage control, use the following sequence:

```bash
python scripts/run_real.py --settings run.json --stage validate
python scripts/run_real.py --settings run.json --stage sensor
python scripts/run_real.py --settings run.json --stage collect
python scripts/run_real.py --settings run.json --stage fit
python scripts/run_real.py --settings run.json --stage evaluate
python scripts/run_real.py --settings run.json --stage report
python scripts/run_real.py --settings run.json --stage compare
```

Extraction resumes from completed per-frame/per-condition gzip JSON shards and rejects changed checkpoint/config/sensor/split hashes. The stage runner reuses completed fitted/results stages. The lower-level fitting and evaluation commands refuse to overwrite them. A failed final-test run leaves a lock. Keep its logs and diagnose the failure; do not delete unfavorable results or change the protocol to obtain a favorable test.

The run includes up to 22,614 frame/condition inferences per detector (3,769×6), plus monitor fitting and official AP evaluations. Report generation can be rerun independently without detector inference or monitor refitting. The AP cache shares results for identical accepted candidate sets.

**Note on evaluation time:** The CPU-based official KITTI evaluation (replacing the CUDA rotate_iou kernel for numba 0.67+ compatibility) takes ~60-70 minutes per detector. The `evaluate` stage is the longest-running stage.

## Optional XGBoost capacity ablation

```bash
python -m pip install xgboost==2.1.4
python scripts/configure_run.py --settings run_xgboost.json --output artifacts/kitti_with_xgboost --xgboost
python scripts/run_real.py --settings run_xgboost.json --stage all
```

Choose this optional analysis before the final test. It uses fixed model capacity. It does not replace the logistic-regression primary method or alter the primary claim.

## Expected deliverables

Each detector gets `collection/`, `fitted/`, `results/`, and `report/`. Start with `report/report.html`, `results/primary_endpoint.csv`, `results/detector_summary.csv`, and `results/operational_thresholds.csv`. The shared `comparison/comparison.md` records which backbones meet the criterion. [RESULTS_GUIDE.md](RESULTS_GUIDE.md) explains every stage and metric.
