#!/bin/bash
#SBATCH --job-name=p249_fit_eval
#SBATCH --output=slurm_logs/fit_eval_%j.out
#SBATCH --error=slurm_logs/fit_eval_%j.err
#SBATCH --partition=gpuqm
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=7-00:00:00
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=hpc-user@sjsu.edu

# ============================================================
# SJSU HPC - Project 249 Fit + Evaluate + Report (CPU stages)
# Can run on CPU partition after collection completes
# ============================================================

# Source bashrc FIRST (before set -u) to avoid HPC unbound variable issues
source ~/.bashrc

set -euo pipefail

# Activate conda environment
conda activate project249

PROJECT_ROOT="${HOME}/project249"
cd "${PROJECT_ROOT}"

mkdir -p slurm_logs

echo "=== Fit/Evaluate/Report started at $(date) on $(hostname) ==="

# Fit experiment (monitor model training)
echo "=== Fitting monitor models ==="
python scripts/run_real.py --settings "${PROJECT_ROOT}/run.json" --stage fit

# Evaluate
echo "=== Evaluating ==="
python scripts/run_real.py --settings "${PROJECT_ROOT}/run.json" --stage evaluate

# Report
echo "=== Generating reports ==="
python scripts/run_real.py --settings "${PROJECT_ROOT}/run.json" --stage report

# Compare backbones
echo "=== Comparing backbones ==="
python scripts/run_real.py --settings "${PROJECT_ROOT}/run.json" --stage compare

echo "=== Fit/Eval/Report completed at $(date) ==="

if [ -f "${PROJECT_ROOT}/artifacts/kitti/comparison/comparison.md" ]; then
    echo "--- Comparison ---"
    head -50 "${PROJECT_ROOT}/artifacts/kitti/comparison/comparison.md"
fi