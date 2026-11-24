"""Resumable detector extraction, clean-training normalization, and candidate tables."""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .corruption import CONDITIONS, corrupt, fit_centers
from .data import KittiFrames
from .features import extract_features
from .matching import match_candidates
from .utils import git_commit, json_safe, manifest, read_ids, read_json, sha256, write_json


def fit_sensor(kitti: Path, splits: Path, output: Path, seed: int = 249) -> None:
    """Fit elevation centers and global support median on monitor-training raw clouds."""
    dataset = KittiFrames(kitti)
    ids = read_ids(splits / "monitor_train.txt")
    counts = [len(dataset.points(frame)) for frame in ids]
    centers = fit_centers(((frame, dataset.points(frame)) for frame in ids), seed)
    write_json(output, {"centers_radians": centers, "clean_training_median_points": float(np.median(counts)),
                        "fit_frame_ids": ids, "fit_split_sha256": sha256(splits / "monitor_train.txt"),
                        "seed": seed, "method": "ordered 1D kmeans-64 on 128 deterministic points/frame"})


def validate_provenance(provenance: dict, checkpoint: Path, splits: Path, detector: str) -> None:
    """Reject unknown training frames, hash mismatches, or monitor-frame contamination."""
    required = ["detector", "checkpoint_sha256", "detector_train_ids", "training_source", "config_sha256", "upstream_commit"]
    missing = [name for name in required if name not in provenance]
    if missing:
        raise ValueError(f"Missing checkpoint provenance fields: {missing}")
    if provenance["detector"] != detector or provenance["checkpoint_sha256"] != sha256(checkpoint):
        raise ValueError("Detector/checkpoint provenance mismatch")
    expected_train = set(read_ids(splits / "detector_train.txt"))
    if set(provenance["detector_train_ids"]) != expected_train:
        raise ValueError("Checkpoint must be documented as trained on exactly the 3712 detector-training frames")
    for partition in ["monitor_train", "calibration", "test"]:
        if expected_train & set(read_ids(splits / (partition + ".txt"))):
            raise ValueError("Detector/monitor split leakage")


def collect(kitti: Path, splits: Path, sensor: Path, repo: Path, config: Path, checkpoint: Path,
            provenance_path: Path, detector_name: str, output: Path, seed: int = 249) -> None:
    """Infer each condition once. Per-frame shards support safe interruption/resumption."""
    from .detector import OpenPCDetDetector
    from pcdet.datasets.kitti.kitti_object_eval_python.eval import clean_data

    provenance = read_json(provenance_path)
    validate_provenance(provenance, checkpoint, splits, detector_name)
    if provenance["config_sha256"] != sha256(config) or provenance["upstream_commit"] != git_commit(repo):
        raise ValueError("Config or OpenPCDet commit differs from checkpoint provenance")
    sensor_record = read_json(sensor)
    if sensor_record["fit_split_sha256"] != sha256(splits / "monitor_train.txt"):
        raise ValueError("Elevation model was fitted on a different split")
    centers = np.array(sensor_record["centers_radians"])
    dataset = KittiFrames(kitti)
    partitions = {name: read_ids(splits / (name + ".txt")) for name in ["monitor_train", "calibration", "test"]}
    run_signature = {"checkpoint_sha256": sha256(checkpoint), "config_sha256": sha256(config),
                     "sensor_sha256": sha256(sensor), "seed": seed, "detector": detector_name,
                     "split_hashes": {name: sha256(splits / (name + ".txt")) for name in partitions},
                     "upstream_commit": git_commit(repo), "master_threshold": .01}
    output.mkdir(parents=True, exist_ok=True)
    signature_path = output / "collection_signature.json"
    if signature_path.exists() and read_json(signature_path) != run_signature:
        raise ValueError("Resume inputs changed; choose a new extraction directory")
    write_json(signature_path, run_signature)
    model = OpenPCDetDetector(repo, config, checkpoint)
    for partition, ids in partitions.items():
        for position, frame in enumerate(ids):
            raw = dataset.points(frame)
            labels = dataset.labels(frame)
            for condition in CONDITIONS:
                shard = output / "shards" / condition / f"{frame}.json.gz"
                if shard.exists():
                    continue
                cloud, audit = corrupt(raw, frame, condition, centers, seed)
                predictions = model.predict(cloud, frame, kitti / "training/calib" / f"{frame}.txt", dataset.image_shape(frame))
                matched, n_gt = match_candidates(labels, predictions, official_clean_data=clean_data)
                boxes = np.array([p["box"] for p in predictions]).reshape(-1, 7)
                features = extract_features(cloud, boxes, np.array([p["score"] for p in predictions]), sensor_record["clean_training_median_points"])
                rows = []
                for index, (prediction, feature, label) in enumerate(zip(predictions, features, matched)):
                    rows.append({"candidate_id": f"{detector_name}:{condition}:{frame}:{index:04d}",
                                 "detector": detector_name, "frame_id": frame, "split": partition, "condition": condition,
                                 **feature, **label, **{f"box_{i}": v for i, v in enumerate(prediction["box"])},
                                 **{f"bbox_{i}": v for i, v in enumerate(prediction["bbox"])},
                                 **{f"dimension_{i}": v for i, v in enumerate(prediction["dimensions"])},
                                 **{f"location_{i}": v for i, v in enumerate(prediction["location"])},
                                 "rotation_y": prediction["rotation_y"], "alpha": prediction["alpha"]})
                payload = {"rows": rows, "frame": {"frame_id": frame, "split": partition, "condition": condition,
                                                     "detector": detector_name, "eligible_gt": n_gt, "gt_labels": labels,
                                                     "candidate_count": len(rows)}, "audit": audit}
                shard.parent.mkdir(parents=True, exist_ok=True)
                temporary = shard.with_suffix(".tmp")
                with gzip.open(temporary, "wt") as stream:
                    json.dump(json_safe(payload), stream, allow_nan=False)
                temporary.replace(shard)
            if position % 25 == 0:
                print(f"{detector_name}: {partition} {position + 1}/{len(ids)} frames", flush=True)
    merge_shards(output, manifest(**run_signature, data_kind="KITTI"))


def merge_shards(output: Path, run_manifest: dict) -> None:
    """Materialize analysis tables from completed shards; include zero-candidate frames."""
    rows, frames, audits = [], [], []
    for shard in sorted((output / "shards").glob("*/*.json.gz")):
        with gzip.open(shard, "rt") as stream:
            record = json.load(stream)
        rows.extend(record["rows"])
        frames.append(record["frame"])
        audits.append(record["audit"])
    if not rows:
        raise ValueError("No detector candidates emitted; inspect inference and score thresholds")
    table = pd.DataFrame(rows)
    if table.candidate_id.duplicated().any():
        raise ValueError("Duplicate candidate IDs")
    table.to_csv(output / "candidates.csv.gz", index=False, compression="gzip")
    write_json(output / "frames.json", frames)
    write_json(output / "corruption_audits.json", audits)
    write_json(output / "manifest.json", run_manifest)
