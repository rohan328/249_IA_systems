"""KITTI layout validation, immutable frame splits, calibration, and label loading."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

from .utils import read_ids, sha256, write_json


def create_splits(detector_train: Path, detector_val: Path, output: Path, seed: int = 249) -> dict:
    """Freeze 1884/942/943 monitor frames; assert disjointness from detector training."""
    train_ids, heldout = read_ids(detector_train), read_ids(detector_val)
    if len(train_ids) != 3712 or len(heldout) != 3769:
        raise ValueError("Expected the standard OpenPCDet 3712/3769 KITTI split")
    if set(train_ids) & set(heldout):
        raise ValueError("Detector train and validation frames overlap")
    output.mkdir(parents=True, exist_ok=True)
    if any((output / (name + ".txt")).exists() for name in ["monitor_train", "calibration", "test"]):
        raise FileExistsError("Split lists already exist; refusing to change a registered experiment")
    shuffled = np.random.default_rng(seed).permutation(sorted(heldout))
    partitions = {"detector_train": sorted(train_ids), "monitor_train": sorted(shuffled[:1884]),
                  "calibration": sorted(shuffled[1884:2826]), "test": sorted(shuffled[2826:])}
    for name, ids in partitions.items():
        (output / f"{name}.txt").write_text("\n".join(ids) + "\n")
    record = {"seed": seed, "counts": {k: len(v) for k, v in partitions.items()},
              "hashes": {k: sha256(output / f"{k}.txt") for k in partitions},
              "detector_train_source_sha256": sha256(detector_train),
              "heldout_source_sha256": sha256(detector_val)}
    write_json(output / "manifest.json", record)
    return record


@dataclass
class Calibration:
    """Rectified KITTI camera calibration with explicit homogeneous transforms."""

    rect_from_velo: np.ndarray
    projection: np.ndarray

    @classmethod
    def read(cls, path: Path) -> "Calibration":
        matrices = {}
        for line in path.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            key, values = line.split(":", 1)
            matrices[key] = np.fromstring(values, sep=" ")
        rotation, transform = np.eye(4), np.eye(4)
        rotation[:3, :3] = matrices["R0_rect"].reshape(3, 3)
        transform[:3] = matrices["Tr_velo_to_cam"].reshape(3, 4)
        return cls(rotation @ transform, matrices["P2"].reshape(3, 4))

    def camera_to_lidar(self, camera_xyz: np.ndarray) -> np.ndarray:
        return (np.linalg.inv(self.rect_from_velo) @ np.r_[camera_xyz, 1])[:3]

    def fov_mask(self, points: np.ndarray, image_shape: tuple[int, int]) -> np.ndarray:
        xyz1 = np.column_stack([points[:, :3], np.ones(len(points))])
        rect = xyz1 @ self.rect_from_velo.T
        projected = rect @ self.projection.T
        uv = projected[:, :2] / np.maximum(projected[:, 2:3], 1e-8)
        height, width = image_shape
        return (rect[:, 2] >= 0) & (uv[:, 0] >= 0) & (uv[:, 0] < width) & (uv[:, 1] >= 0) & (uv[:, 1] < height)


class KittiFrames:
    """Read raw object-detection frames; no detector features or GT enter corruptions."""

    def __init__(self, root: str | Path):
        self.root = Path(root)
        if not (self.root / "training").is_dir():
            raise FileNotFoundError(f"Missing {self.root / 'training'}; see docs/DATA_DOWNLOAD.md")

    def points(self, frame_id: str) -> np.ndarray:
        values = np.fromfile(self.root / "training/velodyne" / f"{frame_id}.bin", dtype="<f4")
        if values.size % 4 or not np.all(np.isfinite(values)):
            raise ValueError(f"Invalid float32 xyzi point cloud for frame {frame_id}")
        return values.reshape(-1, 4)

    def calibration(self, frame_id: str) -> Calibration:
        return Calibration.read(self.root / "training/calib" / f"{frame_id}.txt")

    def image_shape(self, frame_id: str) -> tuple[int, int]:
        with Image.open(self.root / "training/image_2" / f"{frame_id}.png") as image:
            return image.height, image.width

    def labels(self, frame_id: str) -> list[dict]:
        """Convert camera bottom centers to LiDAR box centers using OpenPCDet's convention."""
        calibration = self.calibration(frame_id)
        labels = []
        for index, line in enumerate((self.root / "training/label_2" / f"{frame_id}.txt").read_text().splitlines()):
            parts = line.split()
            if not parts:
                continue
            values = np.array(list(map(float, parts[1:])))
            height, width, length = values[7:10]
            center = calibration.camera_to_lidar(values[10:13])
            center[2] += height / 2
            labels.append({"gt_id": str(index), "name": parts[0], "truncated": values[0],
                           "occluded": int(values[1]), "alpha": values[2], "bbox": values[3:7].tolist(),
                           "box": [*center, length, width, height, -(np.pi / 2 + values[13])],
                           "location": values[10:13].tolist(), "dimensions": [length, height, width],
                           "rotation_y": values[13]})
        return labels

    def validate(self, frame_ids: list[str]) -> dict:
        """Fail before expensive inference if any requested input is missing or malformed."""
        for frame_id in frame_ids:
            for directory, suffix in [("velodyne", "bin"), ("calib", "txt"), ("label_2", "txt"), ("image_2", "png")]:
                path = self.root / "training" / directory / f"{frame_id}.{suffix}"
                if not path.is_file():
                    raise FileNotFoundError(path)
            self.points(frame_id)
            self.labels(frame_id)
            self.image_shape(frame_id)
        return {"validated_frames": len(frame_ids), "root": str(self.root.resolve())}


def annotation_from_labels(labels: list[dict]) -> dict:
    """Build the exact array names/layout accepted by OpenPCDet's KITTI evaluator."""
    return {"name": np.array([g["name"] for g in labels]),
            "truncated": np.array([g["truncated"] for g in labels]),
            "occluded": np.array([g["occluded"] for g in labels]),
            "alpha": np.array([g["alpha"] for g in labels]),
            "bbox": np.array([g["bbox"] for g in labels]).reshape(-1, 4),
            "dimensions": np.array([g["dimensions"] for g in labels]).reshape(-1, 3),
            "location": np.array([g["location"] for g in labels]).reshape(-1, 3),
            "rotation_y": np.array([g["rotation_y"] for g in labels])}
