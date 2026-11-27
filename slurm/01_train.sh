#!/bin/bash
#SBATCH --job-name=p249_train
#SBATCH --output=slurm_logs/01_train_%j.out
#SBATCH --error=slurm_logs/01_train_%j.err
#SBATCH --partition=gpuqm
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --gres=gpu:1
#SBATCH --mem=64G
#SBATCH --time=7-00:00:00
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
# SJSU HPC - Project 249 Detector Training (GPU stage)
# Trains both VoxelNeXt and PointPillars on 3712 frames (80 epochs each)
# Uses gpuqm partition (7-day limit) for ample time
# ============================================================

# Activate conda environment
conda activate project249

# Project root
PROJECT_ROOT="${HOME}/project249"
cd "${PROJECT_ROOT}"

mkdir -p slurm_logs artifacts/training_logs checkpoints

echo "=== Training job started at $(date) on $(hostname) ==="
echo "Project root: ${PROJECT_ROOT}"
echo "GPU: $(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null || echo 'unknown')"
echo "CUDA_VISIBLE_DEVICES: ${CUDA_VISIBLE_DEVICES}"

# Load CUDA module (match what OpenPCDet expects)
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
# Train detectors - can run sequentially or in parallel
# train_detectors.py trains both by default, but we can also
# run them separately for better fault tolerance
# ------------------------------------------------------------

# Option A: Train both sequentially (simpler, uses 1 GPU)
echo "=== Training VoxelNeXt (80 epochs) ==="
python scripts/train_detectors.py --detectors voxelnext --workers 8 2>&1 | tee "${PROJECT_ROOT}/slurm_logs/train_voxelnext_${SLURM_JOB_ID}.log"

echo "=== Training PointPillars (80 epochs) ==="
python scripts/train_detectors.py --detectors pointpillars --workers 8 2>&1 | tee "${PROJECT_ROOT}/slurm_logs/train_pointpillars_${SLURM_JOB_ID}.log"

# ------------------------------------------------------------
# Register checkpoints with provenance
# ------------------------------------------------------------
echo "=== Registering checkpoints ==="
python scripts/register_checkpoint.py \
    --detector voxelnext \
    --checkpoint "${PROJECT_ROOT}/checkpoints/voxelnext.pth" \
    --config "${PROJECT_ROOT}/configs/voxelnext_kitti_8gb.yaml" \
    --repo "${PROJECT_ROOT}/external/OpenPCDet" \
    --training-source "${PROJECT_ROOT}/artifacts/training_logs/voxelnext.log" \
    --output "${PROJECT_ROOT}/checkpoints/voxelnext.provenance.json" \
    --confirm-train-only

python scripts/register_checkpoint.py \
    --detector pointpillars \
    --checkpoint "${PROJECT_ROOT}/checkpoints/pointpillars.pth" \
    --config "${PROJECT_ROOT}/configs/pointpillars_kitti_8gb.yaml" \
    --repo "${PROJECT_ROOT}/external/OpenPCDet" \
    --training-source "${PROJECT_ROOT}/artifacts/training_logs/pointpillars.log" \
    --output "${PROJECT_ROOT}/checkpoints/pointpillars.provenance.json" \
    --confirm-train-only

echo "=== Training completed at $(date) ==="