# SJSU HPC - Project 249 SLURM Scripts

## Quick Start

```bash
# On SJSU HPC (login node coe-hpc3 / g17)
cd ~/project249

# Make scripts executable
chmod +x slurm/*.sh

# Submit entire pipeline (setup -> train -> experiment)
sbatch slurm/submit_all.sh
```

This submits 3 jobs with dependencies:
1. **Setup** (CPU, 2h) → 2. **Training** (GPU, 7 days) → 3. **Experiment** (GPU, 2 days)

---

## Offline HPC Workflow (SJSU HPC has no internet)

### 1. Prepare locally (with internet)
```bash
cd ~/project249
chmod +x slurm/prepare_offline_transfer.sh
./slurm/prepare_offline_transfer.sh
```
This:
- Clones OpenPCDet at pinned commit `233f849829b6ac19afb8af8837a0246890908755`
- Runs `fetch_sources.py` to generate configs and verify checksums
- Creates `TRANSFER_MANIFEST.txt` with rsync command

### 2. Transfer to HPC
```bash
# From local machine (adjust paths as needed)
rsync -avz --exclude='.git' --exclude='__pycache__' --exclude='.venv' \
      --exclude='artifacts/validation' --exclude='*.pyc' \
      ~/project249/ <sjsu-id>@coe-hpc3.sjsu.edu:~/project249/
```

### 3. On HPC (no internet needed)
```bash
cd ~/project249
chmod +x slurm/*.sh
sbatch slurm/submit_all.sh
```

**Key offline changes in SLURM scripts:**
- `fetch_sources.py --offline` uses bundled `third_party/` artifacts
- OpenPCDet must be pre-cloned (checked by `00_setup.sh`)
- `pip install -e . --no-deps` avoids PyPI access (deps in conda env)

---

## Individual Scripts

| Script | Partition | Time | Purpose |
|--------|-----------|------|---------|
| `00_setup.sh` | cpuqs | 2h | Fetch sources, clone OpenPCDet, prepare KITTI infos/GT DB |
| `01_train.sh` | gpuqm | 7d | Train **both** detectors sequentially (80 epochs each) |
| `train_voxelnext.sh` | gpuqm | 7d | Train VoxelNeXt only (`--resume` to continue) |
| `train_pointpillars.sh` | gpuqm | 7d | Train PointPillars only (`--resume` to continue) |
| `gpu_smoke.sh` | gpuqs | 1h | Quick CUDA + detector verification |
| `collect.sh` | gpuqs | 1d | Detector inference on all frames/conditions (GPU) |
| `fit_eval_report.sh` | cpuqm | 7d | Fit monitors, evaluate, generate reports, compare (CPU) |
| `02_experiment.sh` | gpuqs | 2d | **All stages**: configure, smoke, collect, fit, evaluate, report, compare |

---

## Partition Guide

| Partition | GPU Type | Time Limit | Best For |
|-----------|----------|------------|----------|
| `gpuqs` | P100/A100/H100 mix | 2 days | Short GPU jobs, inference, smoke tests |
| `gpuqm` | P100/A100/H100 mix | 7 days | **Training** (recommended) |
| `gpuql` | P100/A100/H100 mix | 14 days | Very long training runs |
| `cpuqs` | CPU only | 5 days | Setup, data prep |
| `cpuqm` | CPU only | 14 days | Fit/eval/report stages |

**Recommendation**: Use `gpuqm` for training (7-day limit gives ample time for 80 epochs × 2 detectors).

---

## GPU Module

```bash
module load nvhpc-hpcx-cuda12/24.11
# or
module load nvhpc-hpcx-cuda11/24.11
```

The scripts use CUDA 12 (nvhpc-hpcx-cuda12/24.11) by default. Change if needed.

---

## Conda Environment

All scripts activate `project249` conda env:
```bash
source ~/.bashrc
conda activate project249
```

Ensure this env has: `torch`, `openpcdet` dependencies, `sparse-lidar-trust-249` (installed via `pip install -e .` in setup).

---

## Resume Training

If training is interrupted (time limit, preemption, crash):

```bash
# VoxelNeXt
sbatch slurm/train_voxelnext.sh --resume

# PointPillars
sbatch slurm/train_pointpillars.sh --resume
```

OpenPCDet's `--resume` flag continues from latest checkpoint in `output/project249/.../registered249/ckpt/`.

---

## Monitor Jobs

```bash
# All your jobs
squeue -u $USER

# Specific jobs
./slurm/monitor.sh JOB_ID1 JOB_ID2

# Watch live
watch -n 30 'squeue -u $USER'
```

---

## What actually ran here

Only detector training used these scripts (jobs `train_voxelnext_167106` and `train_pointpillars_167107`, Tesla P100 12 GB; logs in `slurm_logs/`). Collection, fitting and evaluation ran on a local RTX 3060 Ti under WSL2, and the official AP was then re-evaluated into `artifacts/kitti_ap_corrected/` (see `repair249/README.md`). The `artifacts/kitti/` layout below is what the full pipeline writes; its official AP values are invalid in the real run.

## Expected Outputs

After full pipeline completes:

```
artifacts/kitti/
├── voxelnext/
│   ├── collection/      # Raw predictions per frame/condition
│   ├── fitted/          # Trained monitor models (joblib)
│   ├── results/         # Evaluation metrics (CSV, manifest)
│   └── report/          # report.html, report.md, figures
├── pointpillars/
│   └── (same structure)
├── comparison/
│   ├── comparison.md    # Backbone comparison table
│   ├── backbone_comparison.csv
│   └── paired_intervals.csv
└── gpu_smoke.json       # CUDA verification
```

---

## Troubleshooting

**CUDA out of memory**: Reduce workers in `train_detectors.py --workers 4` or use `--batch_size 1` (already set).

**OpenPCDet import error**: Re-run `pip install -e .` in `external/OpenPCDet` after loading CUDA module.

**Preempted on condo nodes**: Scripts use `gpuqm`/`gpuqs` (not condo). If you must use condo, add `--partition=condo` but expect preemption.

**Split manifest mismatch**: Re-run `scripts/fetch_sources.py` and ensure splits/manifest.json matches.

---

## Manual Stage-by-Stage (Alternative to submit_all.sh)

```bash
# 1. Setup (CPU)
sbatch slurm/00_setup.sh
# Wait for completion, check slurm_logs/00_setup_*.out

# 2. Train (GPU - 7 days)
sbatch slurm/01_train.sh
# OR train separately:
sbatch slurm/train_voxelnext.sh
sbatch slurm/train_pointpillars.sh

# 3. Configure + Smoke (GPU - quick)
sbatch --dependency=afterok:TRAIN_JOB_ID slurm/gpu_smoke.sh

# 4. Collect (GPU - 1 day)
sbatch --dependency=afterok:SMOKE_JOB_ID slurm/collect.sh

# 5. Fit/Eval/Report (CPU - can run while collect finishes)
sbatch --dependency=afterok:COLLECT_JOB_ID slurm/fit_eval_report.sh
```