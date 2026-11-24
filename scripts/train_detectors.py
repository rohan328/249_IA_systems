"""Train both backbones on the 3712 registered frames and register fixed epoch-80 checkpoints."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sparse_trust.utils import git_commit, manifest, read_ids, sha256, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT / "external/OpenPCDet")
    parser.add_argument("--detectors", nargs="+", choices=["voxelnext", "pointpillars"], default=["voxelnext", "pointpillars"])
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--resume", action="store_true", help="Let upstream resume its latest saved training checkpoint")
    args = parser.parse_args()
    repo = args.repo.resolve()
    import torch
    if not torch.cuda.is_available():
        raise RuntimeError("Training requires a CUDA GPU")
    expected_commit = "233f849829b6ac19afb8af8837a0246890908755"
    if git_commit(repo) != expected_commit:
        raise ValueError("OpenPCDet checkout differs from the pinned source")
    checkpoints, logs = ROOT / "checkpoints", ROOT / "artifacts/training_logs"
    checkpoints.mkdir(exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    for detector in args.detectors:
        target = checkpoints / f"{detector}.pth"
        if target.exists():
            raise FileExistsError(f"Registered checkpoint exists: {target}")
        config = ROOT / f"configs/{detector}_kitti_8gb.yaml"
        relative_config = Path("cfgs/project249") / config.name
        installed = repo / "tools" / relative_config
        installed.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(config, installed)
        training_output = repo / "output/project249" / config.stem / "registered249"
        if training_output.exists() and not args.resume:
            raise FileExistsError("Existing training output found; pass --resume to continue the same run")
        command = [sys.executable, "train.py", "--cfg_file", str(relative_config), "--batch_size", "1", "--epochs", "80",
                   "--workers", str(args.workers), "--extra_tag", "registered249", "--fix_random_seed", "--use_amp",
                   "--ckpt_save_interval", "10", "--max_ckpt_save_num", "2", "--wo_gpu_stat"]
        log_path = logs / f"{detector}.log"
        with log_path.open("a") as log:
            process = subprocess.Popen(command, cwd=repo / "tools", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in process.stdout:
                print(line, end="", flush=True)
                log.write(line)
                log.flush()
            if process.wait():
                raise RuntimeError(f"Training failed; inspect {log_path}")
        source_checkpoint = training_output / "ckpt/checkpoint_epoch_80.pth"
        if not source_checkpoint.is_file():
            raise FileNotFoundError(f"Fixed final checkpoint not found: {source_checkpoint}")
        shutil.copyfile(source_checkpoint, target)
        write_json(checkpoints / f"{detector}.provenance.json", manifest(detector=detector,
            checkpoint_sha256=sha256(target), config_sha256=sha256(config), upstream_commit=git_commit(repo),
            detector_train_ids=read_ids(ROOT / "splits/detector_train.txt"), training_source=str(log_path),
            training_log_sha256=sha256(log_path), command=command, detector_seed=666, fixed_epoch=80,
            note="Upstream fixed seed is 666; its post-training evaluation is redirected to detector-train frames by the supplied dataset config"))
        print(f"Trained and registered: {target}", flush=True)


if __name__ == "__main__":
    main()
