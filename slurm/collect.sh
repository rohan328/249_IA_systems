#!/bin/bash
#SBATCH --job-name=p249_collect
#SBATCH --output=slurm_logs/collect_%j.out
#SBATCH --error=slurm_logs/collect_%j.err
#SBATCH --partition=gpuqs
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --gres=gpu:1
#SBATCH --mem=64G
#SBATCH --time=1-00:00:00
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=hpc-user@sjsu.edu

# ============================================================
# SJSU HPC - Project 249 Collection Stage (detector inference)
# ============================================================

# Source bashrc FIRST (before set -u) to avoid HPC unbound variable issues
source ~/.bashrc

set -euo pipefail

# Activate conda environment
conda activate project249

PROJECT_ROOT="${HOME}/project249"
cd "${PROJECT_ROOT}"

mkdir -p slurm_logs

echo "=== Collection started at $(date) on $(hostname) ==="

module purge
module load nvhpc-hpcx-cuda12/24.11

python -c "import torch; print(f'GPU: {torch.cuda.get_device_name(0)}')"

python scripts/run_real.py --settings "${PROJECT_ROOT}/run.json" --stage collect

echo "=== Collection completed at $(date) ==="