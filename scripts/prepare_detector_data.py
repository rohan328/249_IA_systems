"""Build ONLY detector-training KITTI infos and the ground-truth augmentation database."""

import argparse
import pickle
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sparse_trust.utils import read_ids, sha256, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kitti", type=Path, default=ROOT / "data/kitti")
    parser.add_argument("--repo", type=Path, default=ROOT / "external/OpenPCDet")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    from easydict import EasyDict
    from pcdet.datasets.kitti.kitti_dataset import KittiDataset

    kitti, repo = args.kitti.resolve(), args.repo.resolve()
    if not (kitti / "training").is_dir():
        raise FileNotFoundError("Download and extract KITTI first")
    imagesets = kitti / "ImageSets"
    imagesets.mkdir(exist_ok=True)
    for source, destination in [(ROOT / "third_party/kitti_train.txt", imagesets / "train.txt"),
                                (ROOT / "third_party/kitti_val.txt", imagesets / "val.txt")]:
        if destination.exists() and destination.read_bytes() != source.read_bytes():
            raise ValueError(f"Existing split differs: {destination}")
        shutil.copyfile(source, destination)
    link = repo / "data/kitti"
    link.parent.mkdir(exist_ok=True)
    if link.exists() and link.resolve() != kitti:
        raise FileExistsError(f"Existing {link} points to a different dataset")
    if not link.exists():
        link.symlink_to(kitti, target_is_directory=True)
    config = EasyDict(yaml.safe_load((ROOT / "configs/kitti_detector_train_only.yaml").read_text()))
    dataset = KittiDataset(config, ["Car", "Pedestrian", "Cyclist"], training=False, root_path=kitti)
    dataset.set_split("train")
    infos = dataset.get_infos(num_workers=args.workers, has_label=True, count_inside_pts=True)
    expected = set(read_ids(ROOT / "splits/detector_train.txt"))
    if {str(row["point_cloud"]["lidar_idx"]) for row in infos} != expected:
        raise ValueError("Info files would contain the wrong detector-training frames")
    info_path = kitti / "kitti_infos_train.pkl"
    with info_path.open("wb") as stream:
        pickle.dump(infos, stream)
    dataset.create_groundtruth_database(info_path, split="train")
    write_json(kitti / "detector_data_manifest.json", {"train_ids_sha256": sha256(ROOT / "splits/detector_train.txt"),
        "infos_sha256": sha256(info_path), "frames": len(infos), "note": "No monitor frames were used in the augmentation database"})
    print("Detector train-only infos and augmentation database are ready")


if __name__ == "__main__":
    main()
