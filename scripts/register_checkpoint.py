"""Register a checkpoint with an explicit, auditable training-data provenance assertion."""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sparse_trust.utils import git_commit, manifest, read_ids, sha256, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--detector", choices=["voxelnext", "pointpillars"], required=True)
    parser.add_argument("--training-source", required=True, help="Concrete training run log path or documented model-zoo provenance URL")
    parser.add_argument("--train-ids", type=Path, default=ROOT / "splits/detector_train.txt")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--confirm-train-only", action="store_true", help="Assert the listed frames are the complete detector training set")
    args = parser.parse_args()
    if not args.confirm_train_only:
        parser.error("--confirm-train-only is required; never assert this without supporting provenance")
    ids = read_ids(args.train_ids)
    if len(ids) != 3712:
        raise ValueError("Expected exactly 3712 documented detector-training frames")
    if args.output.exists():
        raise FileExistsError("Provenance record already exists")
    write_json(args.output, manifest(detector=args.detector, checkpoint_sha256=sha256(args.checkpoint),
        config_sha256=sha256(args.config), upstream_commit=git_commit(args.repo),
        detector_train_ids=ids, train_ids_sha256=sha256(args.train_ids), training_source=args.training_source,
        assertion="Checkpoint was trained on exactly the listed detector-training frames; no held-out monitor frames were used"))
    print(f"Registered {args.detector} checkpoint at {args.output}")


if __name__ == "__main__":
    main()
