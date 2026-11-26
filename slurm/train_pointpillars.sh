#!/bin/bash
#SBATCH --job-name=p249_train_pp
#SBATCH --output=slurm_logs/train_pp_%j.out
#SBATCH --error=slurm_logs/train_pp_%j.err
#SBATCH --partition=gpuqm
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --gres=gpu:1
#SBATCH --mem=32G
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=hpc-user@sjsu.edu
#SBATCH --exclude=cs002

# ============================================================
# SJSU HPC - Project 249 PointPillars Training Only
# Use --resume flag to continue from interrupted checkpoint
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

mkdir -p slurm_logs artifacts/training_logs checkpoints

RESUME_FLAG=""
if [ "${1:-}" = "--resume" ]; then
    RESUME_FLAG="--resume"
    echo "Resume mode enabled"
fi

echo "=== PointPillars training started at $(date) on $(hostname) ==="

module purge
module load nvhpc-hpcx-cuda12/24.11

# Set CUDA environment for OpenPCDet compilation (required on SJSU HPC)
export CUDA_HOME=/opt/ohpc/pub/apps/nvidia/nvhpc/24.11/Linux_x86_64/24.11/cuda/12.6
export PATH=$CUDA_HOME/bin:$PATH
export LD_LIBRARY_PATH=$CUDA_HOME/lib64:$LD_LIBRARY_PATH
export CC=/usr/bin/gcc
export CXX=/usr/bin/g++

python -c "import torch; print(f'PyTorch: {torch.__version__}, CUDA: {torch.version.cuda}, GPU: {torch.cuda.get_device_name(0)}')"

# cd "${PROJECT_ROOT}/external/OpenPCDet"
# pip install -e . --no-build-isolation 2>&1 | tail -10

# cd "${PROJECT_ROOT}"

python scripts/train_detectors.py --detectors pointpillars --workers 8 ${RESUME_FLAG} 2>&1 | tee "${PROJECT_ROOT}/slurm_logs/train_pointpillars_${SLURM_JOB_ID}.log"

python scripts/register_checkpoint.py \
    --detector pointpillars \
    --checkpoint "${PROJECT_ROOT}/checkpoints/pointpillars.pth" \
    --config "${PROJECT_ROOT}/configs/pointpillars_kitti_8gb.yaml" \
    --repo "${PROJECT_ROOT}/external/OpenPCDet" \
    --training-source "${PROJECT_ROOT}/artifacts/training_logs/pointpillars.log" \
    --output "${PROJECT_ROOT}/checkpoints/pointpillars.provenance.json" \
    --confirm-train-only

echo "=== PointPillars training completed at $(date) ==="