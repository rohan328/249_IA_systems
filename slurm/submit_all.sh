#!/bin/bash
#SBATCH --job-name=p249_master
#SBATCH --output=slurm_logs/master_%j.out
#SBATCH --error=slurm_logs/master_%j.err
#SBATCH --partition=cpuqs
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=00:10:00

# ============================================================
# SJSU HPC - Project 249 Master Launcher
# Submits the full pipeline with proper SLURM dependencies
# ============================================================

set -euo pipefail

PROJECT_ROOT="${HOME}/project249"
cd "${PROJECT_ROOT}"

mkdir -p slurm_logs

echo "=== Master launcher started at $(date) ==="
echo "Project root: ${PROJECT_ROOT}"

# ------------------------------------------------------------
# Submit jobs with dependencies
# ------------------------------------------------------------

# Job 1: Setup (CPU, ~2 hours)
echo "Submitting setup job..."
JOB1_ID=$(sbatch --parsable slurm/00_setup.sh)
echo "Setup job ID: ${JOB1_ID}"

# Job 2: Training (GPU, up to 7 days) - depends on setup
echo "Submitting training job (depends on setup)..."
JOB2_ID=$(sbatch --dependency=afterok:${JOB1_ID} --parsable slurm/01_train.sh)
echo "Training job ID: ${JOB2_ID}"

# Job 3: Experiment (GPU, up to 2 days) - depends on training
echo "Submitting experiment job (depends on training)..."
JOB3_ID=$(sbatch --dependency=afterok:${JOB2_ID} --parsable slurm/02_experiment.sh)
echo "Experiment job ID: ${JOB3_ID}"

echo "=== Pipeline submitted ==="
echo "Job chain: ${JOB1_ID} -> ${JOB2_ID} -> ${JOB3_ID}"
echo ""
echo "Monitor with:"
echo "  squeue -u \$USER"
echo "  squeue -j ${JOB1_ID},${JOB2_ID},${JOB3_ID}"
echo ""
echo "Logs in: ${PROJECT_ROOT}/slurm_logs/"
echo ""
echo "To cancel all:"
echo "  scancel ${JOB1_ID} ${JOB2_ID} ${JOB3_ID}"