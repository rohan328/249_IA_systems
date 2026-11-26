#!/bin/bash
#SBATCH --job-name=p249_setup
#SBATCH --output=slurm_logs/00_setup_%j.out
#SBATCH --error=slurm_logs/00_setup_%j.err
#SBATCH --partition=gpuqs
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=04:00:00

# Source bashrc FIRST (before set -u) to avoid HPC unbound variable issues
source ~/.bashrc

set -euo pipefail

# ============================================================
# SJSU HPC - Project 249 Setup (CPU-only stage)
# Runs: extract KITTI, fetch_sources.py, prepare_detector_data.py
# ============================================================

# Activate conda environment
conda activate project249

# Project root (adjust if needed)
PROJECT_ROOT="${HOME}/project249"
cd "${PROJECT_ROOT}"

mkdir -p slurm_logs artifacts/training_logs checkpoints external data/kitti

echo "=== Job started at $(date) on $(hostname) ==="
echo "Project root: ${PROJECT_ROOT}"
echo "Python: $(which python)"
echo "CUDA_VISIBLE_DEVICES: ${CUDA_VISIBLE_DEVICES:-none}"

# ------------------------------------------------------------
# Step 1: Extract KITTI archives from ./downloads
# ------------------------------------------------------------

echo "=== [1/5] Extracting KITTI archives from ./downloads (SKIPPED already extracted) ==="
# if [ -d "${PROJECT_ROOT}/downloads" ]; then
#     python scripts/download_kitti.py --archive-dir "${PROJECT_ROOT}/downloads" --destination "${PROJECT_ROOT}/data/kitti" --extract
# else
#     echo "WARNING: ./downloads not found, skipping extraction (assuming data/kitti already populated)"
# fi

# ------------------------------------------------------------
# Step 2: Fetch pinned upstream sources and generate configs (OFFLINE)
# Uses bundled artifacts in third_party/
# ------------------------------------------------------------

echo "=== [2/5] Generating configs from bundled sources (offline) ==="
python scripts/fetch_sources.py --offline

# ------------------------------------------------------------
# Step 3: Verify OpenPCDet is present (must be pre-cloned for offline HPC)
# ------------------------------------------------------------
echo "=== [3/5] Verifying OpenPCDet checkout ==="
OPENPCDET_COMMIT="233f849829b6ac19afb8af8837a0246890908755"
if [ ! -d "${PROJECT_ROOT}/external/OpenPCDet" ]; then
    echo "ERROR: OpenPCDet not found at ${PROJECT_ROOT}/external/OpenPCDet"
    echo "HPC has no internet - you must pre-clone OpenPCDet at commit ${OPENPCDET_COMMIT}"
    echo "Run locally before transferring:"
    echo "  git clone https://github.com/open-mmlab/OpenPCDet.git external/OpenPCDet"
    echo "  cd external/OpenPCDet && git checkout ${OPENPCDET_COMMIT}"
    exit 1
fi
cd "${PROJECT_ROOT}/external/OpenPCDet"
CURRENT_COMMIT=$(git rev-parse HEAD)
if [ "${CURRENT_COMMIT}" != "${OPENPCDET_COMMIT}" ]; then
    echo "WARNING: OpenPCDet commit mismatch"
    echo "Expected: ${OPENPCDET_COMMIT}"
    echo "Found:    ${CURRENT_COMMIT}"
fi
cd "${PROJECT_ROOT}"

# ------------------------------------------------------------
# Step 4: Install OpenPCDet in development mode (offline - uses local deps)
# SKIPPED - already installed on HPC
# ------------------------------------------------------------
echo "=== [4/5] OpenPCDet install SKIPPED (already installed) ==="
# module purge
# module load nvhpc-hpcx-cuda12/24.11
# export CUDA_HOME=/opt/ohpc/pub/apps/nvidia/nvhpc/24.11/Linux_x86_64/24.11/cuda/12.6
# export PATH=$CUDA_HOME/bin:$PATH
# export LD_LIBRARY_PATH=$CUDA_HOME/lib64:$LD_LIBRARY_PATH
# export CC=/usr/bin/gcc
# export CXX=/usr/bin/g++
# cd "${PROJECT_ROOT}/external/OpenPCDet"
# pip install -e . --no-deps --no-build-isolation 2>&1 | tee "${PROJECT_ROOT}/slurm_logs/openpcdet_install_${SLURM_JOB_ID}.log"
# cd "${PROJECT_ROOT}"

# ------------------------------------------------------------
# Step 5: Fix OpenPCDet data/kitti symlink to point to our KITTI
# ------------------------------------------------------------
echo "=== [5/5] Fixing OpenPCDet data/kitti symlink ==="
OPENPCDET_KITTI_LINK="${PROJECT_ROOT}/external/OpenPCDet/data/kitti"
if [ -L "${OPENPCDET_KITTI_LINK}" ]; then
    CURRENT_TARGET=$(readlink -f "${OPENPCDET_KITTI_LINK}")
    EXPECTED_TARGET=$(readlink -f "${PROJECT_ROOT}/data/kitti")
    if [ "${CURRENT_TARGET}" != "${EXPECTED_TARGET}" ]; then
        echo "  Symlink points to ${CURRENT_TARGET}, updating to ${EXPECTED_TARGET}"
        rm "${OPENPCDET_KITTI_LINK}"
        ln -s "${PROJECT_ROOT}/data/kitti" "${OPENPCDET_KITTI_LINK}"
    else
        echo "  Symlink already correct"
    fi
elif [ -e "${OPENPCDET_KITTI_LINK}" ]; then
    echo "  WARNING: ${OPENPCDET_KITTI_LINK} exists but is not a symlink, removing"
    rm -rf "${OPENPCDET_KITTI_LINK}"
    ln -s "${PROJECT_ROOT}/data/kitti" "${OPENPCDET_KITTI_LINK}"
else
    echo "  Creating symlink"
    ln -s "${PROJECT_ROOT}/data/kitti" "${OPENPCDET_KITTI_LINK}"
fi

# ------------------------------------------------------------
# Step 6: Prepare detector training data (KITTI infos + GT database)
# ------------------------------------------------------------
echo "=== [6/6] Preparing detector training data ==="
python scripts/prepare_detector_data.py --workers 4

echo "=== Setup completed at $(date) ==="