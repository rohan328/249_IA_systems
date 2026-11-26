#!/bin/bash
# ============================================================
# SJSU HPC - Project 249 Job Monitor
# Usage: ./monitor.sh [JOB_ID...]
# ============================================================

set -euo pipefail

if [ $# -eq 0 ]; then
    echo "=== All your jobs ==="
    squeue -u "$USER" --format="%.18i %.9P %.20j %.8u %.2t %.10M %.6D %R"
else
    echo "=== Specified jobs ==="
    squeue -j "$(IFS=,; echo "$*")" --format="%.18i %.9P %.20j %.8u %.2t %.10M %.6D %R"
fi

echo ""
echo "=== GPU usage (if on GPU node) ==="
if command -v nvidia-smi &> /dev/null; then
    nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu --format=csv
else
    echo "nvidia-smi not available on this node"
fi