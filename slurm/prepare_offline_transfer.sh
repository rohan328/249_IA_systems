#!/bin/bash
# ============================================================
# Local Preparation Script for SJSU HPC Offline Transfer
# Run THIS LOCALLY (with internet) before transferring to HPC
# ============================================================

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${PROJECT_ROOT}"

echo "=== Preparing Project 249 for offline HPC transfer ==="
echo "Project root: ${PROJECT_ROOT}"

# ------------------------------------------------------------
# 1. Clone OpenPCDet at pinned commit
# ------------------------------------------------------------
OPENPCDET_COMMIT="233f849829b6ac19afb8af8837a0246890908755"
echo "=== [1/5] Cloning OpenPCDet at ${OPENPCDET_COMMIT} ==="
mkdir -p external
if [ ! -d "external/OpenPCDet" ]; then
    git clone https://github.com/open-mmlab/OpenPCDet.git external/OpenPCDet
    cd external/OpenPCDet
    git checkout "${OPENPCDET_COMMIT}"
    cd "${PROJECT_ROOT}"
else
    echo "OpenPCDet already exists, verifying commit..."
    cd external/OpenPCDet
    if [ "$(git rev-parse HEAD)" != "${OPENPCDET_COMMIT}" ]; then
        echo "WARNING: Commit mismatch, updating..."
        git fetch origin
        git checkout "${OPENPCDET_COMMIT}"
    fi
    cd "${PROJECT_ROOT}"
fi

# ------------------------------------------------------------
# 2. Fetch and verify pinned sources (generates configs)
# ------------------------------------------------------------
echo "=== [2/5] Fetching/verifying pinned sources ==="
python scripts/fetch_sources.py

# ------------------------------------------------------------
# 3. Verify all required files exist for offline operation
# ------------------------------------------------------------
echo "=== [3/5] Verifying offline-ready files ==="
REQUIRED_FILES=(
    "third_party/voxelnext_kitti.original.yaml"
    "third_party/pointpillar.original.yaml"
    "third_party/kitti_dataset.original.yaml"
    "third_party/kitti_train.txt"
    "third_party/kitti_val.txt"
    "third_party/openpcdet_clean_data_source.py"
    "third_party/OpenPCDet_LICENSE"
    "third_party/VoxelNeXt_LICENSE"
    "third_party/sources.json"
    "configs/voxelnext_kitti_8gb.yaml"
    "configs/pointpillars_kitti_8gb.yaml"
    "configs/kitti_detector_train_only.yaml"
    "external/OpenPCDet/.git"
)

ALL_OK=true
for f in "${REQUIRED_FILES[@]}"; do
    if [ -e "${PROJECT_ROOT}/${f}" ]; then
        echo "  ✓ ${f}"
    else
        echo "  ✗ MISSING: ${f}"
        ALL_OK=false
    fi
done

if [ "${ALL_OK}" != "true" ]; then
    echo "ERROR: Some required files are missing"
    exit 1
fi

# ------------------------------------------------------------
# 4. Install build dependencies locally (for reference)
# ------------------------------------------------------------
echo "=== [4/5] Build dependencies needed in HPC conda env ==="
cat << 'BUILDDEPS'
On HPC, the conda environment 'project249' MUST have these packages pre-installed
(do this once on HPC with internet, or transfer conda packages):

conda install -n project249 -c conda-forge -c pytorch -c nvidia \
    python=3.10 pytorch torchvision torchaudio pytorch-cuda=12.1 \
    numpy scipy pandas scikit-learn matplotlib pyyaml pillow joblib \
    pybind11 setuptools wheel ninja cmake

# If no internet on HPC at all, pre-create the env locally and transfer:
# conda create -n project249 python=3.10 --dry-run | grep -E "^\s+[a-z]" | awk '{print $1}' > conda_packages.txt
# Then on HPC: conda create -n project249 --offline --file conda_packages.txt
BUILDDEPS

# ------------------------------------------------------------
# 5. Create transfer package (optional - for easy rsync)
# ------------------------------------------------------------
echo "=== [5/5] Creating transfer manifest ==="
cat > "${PROJECT_ROOT}/TRANSFER_MANIFEST.txt" <<EOF
Project 249 - Offline HPC Transfer Manifest
Generated: $(date)
Git commit: $(git rev-parse HEAD 2>/dev/null || echo "unknown")

Required directories/files to transfer:
- src/                    # sparse_trust package
- scripts/                # All Python scripts
- configs/                # Generated detector configs
- splits/                 # Frozen frame splits + manifest.json
- third_party/            # Pinned upstream sources (OFFLINE READY)
- external/OpenPCDet/     # Pre-cloned OpenPCDet at commit ${OPENPCDET_COMMIT}
- data/kitti/             # KITTI dataset (training/velodyne, image_2, calib, label_2)
- downloads/              # KITTI zip archives (optional, for re-extraction)
- slurm/                  # SLURM job scripts
- pyproject.toml
- requirements.txt
- README.md
- docs/

NOT needed on HPC (can skip):
- .git/                   # Unless you want git history
- artifacts/validation/   # Synthetic validation outputs
- __pycache__/, .venv/    # Will be recreated on HPC

Transfer command (from local machine):
  rsync -avz --exclude='.git' --exclude='__pycache__' --exclude='.venv' \\
        --exclude='artifacts/validation' --exclude='*.pyc' \\
        ~/project249/ hpc-user@coe-hpc3.sjsu.edu:~/project249/

On HPC after transfer:
  cd ~/project249
  chmod +x slurm/*.sh
  sbatch slurm/submit_all.sh

IMPORTANT - HPC conda env 'project249' must have these packages pre-installed:
  python=3.10 pytorch torchvision torchaudio pytorch-cuda=12.1
  numpy scipy pandas scikit-learn matplotlib pyyaml pillow joblib
  pybind11 setuptools wheel ninja cmake
EOF

echo ""
echo "=== Preparation complete ==="
echo "Transfer manifest written to: ${PROJECT_ROOT}/TRANSFER_MANIFEST.txt"
echo ""
echo "Next steps:"
echo "1. Ensure HPC conda env 'project249' has build dependencies (see manifest)"
echo "2. Transfer project to HPC (see manifest for rsync command)"
echo "3. On HPC: cd ~/project249 && chmod +x slurm/*.sh"
echo "4. On HPC: sbatch slurm/submit_all.sh"