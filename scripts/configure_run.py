"""Discover concrete local paths and create a complete run configuration without empty fields."""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sparse_trust.utils import write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kitti", type=Path, default=ROOT / "data/kitti")
    parser.add_argument("--repo", type=Path, default=ROOT / "external/OpenPCDet")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/kitti")
    parser.add_argument("--settings", type=Path, default=ROOT / "run.json")
    parser.add_argument("--xgboost", action="store_true")
    args = parser.parse_args()
    settings = {"kitti": str(args.kitti.resolve()), "openpcdet": str(args.repo.resolve()),
                "output": str(args.output.resolve()), "xgboost": args.xgboost, "detectors": {}}
    for detector in ["voxelnext", "pointpillars"]:
        paths = {"config": ROOT / f"configs/{detector}_kitti_8gb.yaml",
                 "checkpoint": ROOT / f"checkpoints/{detector}.pth", "provenance": ROOT / f"checkpoints/{detector}.provenance.json"}
        for path in paths.values():
            if not path.is_file():
                raise FileNotFoundError(f"Missing {path}; finish docs/GPU_RUN.md first")
        settings["detectors"][detector] = {key: str(path.resolve()) for key, path in paths.items()}
    if not (args.repo / "pcdet").is_dir() or not (args.kitti / "training").is_dir():
        raise FileNotFoundError("The OpenPCDet checkout or KITTI training directory is missing")
    write_json(args.settings, settings)
    print(f"Ready: python scripts/run_real.py --settings {args.settings} --stage all")


if __name__ == "__main__":
    main()
