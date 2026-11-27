"""Documented command-line entry points for every production and validation stage."""

from __future__ import annotations

import argparse
from pathlib import Path


def parser() -> argparse.ArgumentParser:
    cli = argparse.ArgumentParser(description="Project 249: clean-to-sparse LiDAR trust monitoring")
    sub = cli.add_subparsers(dest="command", required=True)
    demo = sub.add_parser("demo", help="Run both synthetic fixture detectors, all analyses, and reports on CPU")
    demo.add_argument("--output", type=Path, required=True)
    demo.add_argument("--frames", type=int, default=96)
    demo.add_argument("--bootstrap", type=int, default=1000)
    split = sub.add_parser("split", help="Freeze the standard KITTI monitor frame partitions")
    split.add_argument("--detector-train", type=Path, default=Path("third_party/kitti_train.txt"))
    split.add_argument("--detector-val", type=Path, default=Path("third_party/kitti_val.txt"))
    split.add_argument("--output", type=Path, default=Path("splits"))
    validate = sub.add_parser("validate-data", help="Validate every input needed for inference")
    validate.add_argument("--kitti", type=Path, required=True)
    validate.add_argument("--ids", type=Path, required=True)
    sensor = sub.add_parser("fit-sensor", help="Fit 64 elevation centers and the clean frame-count median")
    sensor.add_argument("--kitti", type=Path, required=True)
    sensor.add_argument("--splits", type=Path, default=Path("splits"))
    sensor.add_argument("--output", type=Path, required=True)
    collect = sub.add_parser("collect", help="Extract post-NMS candidates and features with a frozen CUDA detector")
    for flag in ["kitti", "repo", "config", "checkpoint", "provenance", "sensor", "output"]:
        collect.add_argument("--" + flag, type=Path, required=True)
    collect.add_argument("--detector", choices=["voxelnext", "pointpillars"], required=True)
    collect.add_argument("--splits", type=Path, default=Path("splits"))
    fit = sub.add_parser("fit", help="Fit expected support, every baseline/regime/ablation, and freeze thresholds")
    fit.add_argument("--collection", type=Path, required=True)
    fit.add_argument("--output", type=Path, required=True)
    fit.add_argument("--xgboost", action="store_true", help="Optional nonlinear capacity ablation; requires xgboost")
    evaluate = sub.add_parser("evaluate", help="Run the locked final test, paired bootstrap, and official AP")
    for flag in ["collection", "fitted", "output"]:
        evaluate.add_argument("--" + flag, type=Path, required=True)
    evaluate.add_argument("--bootstrap", type=int, default=1000)
    report = sub.add_parser("report", help="Generate complete Markdown/HTML reports, tables, and figures")
    for flag in ["collection", "results", "output"]:
        report.add_argument("--" + flag, type=Path, required=True)
    compare = sub.add_parser("compare", help="Generate the required modern versus historical backbone comparison")
    compare.add_argument("--voxelnext", type=Path, required=True, help="VoxelNeXt results directory")
    compare.add_argument("--pointpillars", type=Path, required=True, help="PointPillars results directory")
    compare.add_argument("--output", type=Path, required=True)
    for command in [demo, split, sensor, collect, fit, evaluate]:
        command.add_argument("--seed", type=int, default=249)
    return cli


def main(argv=None) -> None:
    args = parser().parse_args(argv)
    if args.command == "demo":
        from .demo import run_demo
        run_demo(args.output, args.frames, args.bootstrap, args.seed)
    elif args.command == "split":
        from .data import create_splits
        print(create_splits(args.detector_train, args.detector_val, args.output, args.seed))
    elif args.command == "validate-data":
        from .data import KittiFrames
        from .utils import read_ids
        print(KittiFrames(args.kitti).validate(read_ids(args.ids)))
    elif args.command == "fit-sensor":
        from .collection import fit_sensor
        fit_sensor(args.kitti, args.splits, args.output, args.seed)
    elif args.command == "collect":
        from .collection import collect
        collect(args.kitti.resolve(), args.splits, args.sensor, args.repo.resolve(), args.config.resolve(), args.checkpoint,
                args.provenance, args.detector, args.output, args.seed)
    elif args.command == "fit":
        from .experiment import fit_experiment
        fit_experiment(args.collection, args.output, args.seed, args.xgboost)
    elif args.command == "evaluate":
        from .experiment import evaluate_experiment
        evaluate_experiment(args.collection, args.fitted, args.output, args.bootstrap, args.seed)
    elif args.command == "report":
        from .reporting import build_report
        build_report(args.collection, args.results, args.output)
    elif args.command == "compare":
        from .comparison import compare_backbones
        compare_backbones(args.voxelnext, args.pointpillars, args.output)


if __name__ == "__main__":
    main()
