#!/bin/bash
#SBATCH --job-name=p249_gpu_smoke
#SBATCH --output=slurm_logs/gpu_smoke_%j.out
#SBATCH --error=slurm_logs/gpu_smoke_%j.err
#SBATCH --partition=gpuqs
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --gres=gpu:1
#SBATCH --mem=32G
#SBATCH --time=01:00:00
#SBATCH --exclude=cs002

# ============================================================
# SJSU HPC - Project 249 GPU Smoke Test
# Quick verification of CUDA kernels + detector inference
# ============================================================

# Source bashrc FIRST (before set -u) to avoid HPC unbound variable issues
source ~/.bashrc

# GPU 0 on cs002 is stuck at 100% util. Avoid that node.
# Use nvidia-smi to verify GPU health
nvidia-smi

set -euo pipefail

# Activate conda environment
conda activate project249

PROJECT_ROOT="${HOME}/project249"
cd "${PROJECT_ROOT}"

mkdir -p slurm_logs

echo "=== GPU Smoke Test started at $(date) on $(hostname) ==="
echo "GPU: $(nvidia-smi --query-gpu=name --format=csv,noheader)"

module purge
module load nvhpc-hpcx-cuda12/24.11

# Set CUDA environment for OpenPCDet compilation (required on SJSU HPC)
export CUDA_HOME=/opt/ohpc/pub/apps/nvidia/nvhpc/24.11/Linux_x86_64/24.11/cuda/12.6
export PATH=$CUDA_HOME/bin:$PATH
export LD_LIBRARY_PATH=$CUDA_HOME/lib64:$LD_LIBRARY_PATH
export CC=/usr/bin/gcc
export CXX=/usr/bin/g++

python -c "import torch; print(f'PyTorch: {torch.__version__}, CUDA: {torch.version.cuda}, GPU available: {torch.cuda.is_available()}, Device: {torch.cuda.get_device_name(0)}')"

# cd "${PROJECT_ROOT}/external/OpenPCDet"
# pip install -e . --no-build-isolation 2>&1 | tail -5

# cd "${PROJECT_ROOT}"

python scripts/gpu_smoke.py --settings "${PROJECT_ROOT}/run.json"

echo "=== GPU Smoke Test completed at $(date) ==="
cat "${PROJECT_ROOT}/artifacts/kitti/gpu_smoke.json" 2>/dev/null || echo "gpu_smoke.json not found yet"