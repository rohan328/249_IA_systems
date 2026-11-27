#!/bin/bash
#SBATCH --job-name=p249_experiment
#SBATCH --output=slurm_logs/02_experiment_%j.out
#SBATCH --error=slurm_logs/02_experiment_%j.err
#SBATCH --partition=gpuqs
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --gres=gpu:1
#SBATCH --mem=64G
#SBATCH --time=2-00:00:00
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=hpc-user@sjsu.edu
#SBATCH --exclude=cs002

# Source bashrc FIRST (before set -u) to avoid HPC unbound variable issues
source ~/.bashrc

# GPU 0 on cs002 is stuck at 100% util. Avoid that node.
# Use nvidia-smi to verify GPU health
nvidia-smi

set -euo pipefail

# ============================================================
# SJSU HPC - Project 249 Full Experiment (GPU stage)
# Runs: configure_run.py, gpu_smoke.py, run_real.py --stage all
# Uses gpuqs partition (2-day limit) - should be sufficient for inference + analysis
# ============================================================

# Activate conda environment
conda activate project249

# Project root
PROJECT_ROOT="${HOME}/project249"
cd "${PROJECT_ROOT}"

mkdir -p slurm_logs artifacts/kitti

echo "=== Experiment job started at $(date) on $(hostname) ==="
echo "Project root: ${PROJECT_ROOT}"
echo "GPU: $(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null || echo 'unknown')"
echo "CUDA_VISIBLE_DEVICES: ${CUDA_VISIBLE_DEVICES}"

# Load CUDA module
module purge
module load nvhpc-hpcx-cuda12/24.11

# Set CUDA environment for OpenPCDet compilation (required on SJSU HPC)
export CUDA_HOME=/opt/ohpc/pub/apps/nvidia/nvhpc/24.11/Linux_x86_64/24.11/cuda/12.6
export PATH=$CUDA_HOME/bin:$PATH
export LD_LIBRARY_PATH=$CUDA_HOME/lib64:$LD_LIBRARY_PATH
export CC=/usr/bin/gcc
export CXX=/usr/bin/g++

# Verify PyTorch sees CUDA
python -c "import torch; print(f'PyTorch: {torch.__version__}, CUDA: {torch.version.cuda}, GPU available: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"N/A\"}')"

# Ensure OpenPCDet is installed
# cd "${PROJECT_ROOT}/external/OpenPCDet"
# pip install -e . --no-build-isolation 2>&1 | tail -10

# cd "${PROJECT_ROOT}"

# ------------------------------------------------------------
# Step 1: Configure run (discovers paths, creates run.json)
# ------------------------------------------------------------
echo "=== [1/4] Configuring run ==="
python scripts/configure_run.py \
    --kitti "${PROJECT_ROOT}/data/kitti" \
    --repo "${PROJECT_ROOT}/external/OpenPCDet" \
    --output "${PROJECT_ROOT}/artifacts/kitti" \
    --settings "${PROJECT_ROOT}/run.json"

# ------------------------------------------------------------
# Step 2: GPU smoke test (verifies CUDA kernels + detector inference)
# ------------------------------------------------------------
echo "=== [2/4] GPU smoke test ==="
python scripts/gpu_smoke.py --settings "${PROJECT_ROOT}/run.json"

# ------------------------------------------------------------
# Step 3: Full real-data experiment
# Stages: validate, sensor, collect, fit, evaluate, report, compare
# ------------------------------------------------------------
echo "=== [3/4] Running full experiment (all stages) ==="
python scripts/run_real.py --settings "${PROJECT_ROOT}/run.json" --stage all

# ------------------------------------------------------------
# Step 4: Summary
# ------------------------------------------------------------
echo "=== [4/4] Experiment summary ==="
if [ -f "${PROJECT_ROOT}/artifacts/kitti/comparison/comparison.md" ]; then
    echo "--- Comparison results ---"
    head -50 "${PROJECT_ROOT}/artifacts/kitti/comparison/comparison.md"
fi

if [ -f "${PROJECT_ROOT}/artifacts/kitti/voxelnext/report/report.html" ]; then
    echo "VoxelNeXt report: ${PROJECT_ROOT}/artifacts/kitti/voxelnext/report/report.html"
fi

if [ -f "${PROJECT_ROOT}/artifacts/kitti/pointpillars/report/report.html" ]; then
    echo "PointPillars report: ${PROJECT_ROOT}/artifacts/kitti/pointpillars/report/report.html"
fi

echo "=== Experiment completed at $(date) ==="