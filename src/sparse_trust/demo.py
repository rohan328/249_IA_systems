"""Honest synthetic end-to-end validation; no pretrained network or KITTI performance claim."""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np

from .collection import merge_shards
from .corruption import CONDITIONS, corrupt, fit_centers
from .experiment import evaluate_experiment, fit_experiment
from .features import extract_features
from .geometry import point_counts
from .matching import match_candidates
from .utils import json_safe, manifest, stable_seed, write_json


def synthetic_frame(frame_id: str, seed: int) -> tuple[np.ndarray, list[dict]]:
    """Four objects at diverse ranges plus a 64-elevation background point cloud."""
    rng = np.random.default_rng(stable_seed(frame_id, "fixture", seed=seed))
    labels, clouds = [], []
    for index, distance in enumerate([10., 22., 38., 58.]):
        box = np.array([distance + rng.uniform(-2, 2), rng.uniform(-8, 8), -.5,
                        rng.uniform(3.7, 4.8), rng.uniform(1.5, 2.0), rng.uniform(1.3, 1.8), rng.uniform(-.5, .5)])
        count = max(10, int(1200 / (1 + distance / 8) ** 1.6 * rng.uniform(.6, 1.4)))
        local = rng.uniform(-.49, .49, (count, 3)) * box[3:6]
        c, s = np.cos(box[6]), np.sin(box[6])
        local[:, :2] = local[:, :2] @ np.array([[c, s], [-s, c]])
        clouds.append(np.column_stack([local + box[:3], rng.uniform(0, 1, count)]))
        labels.append({"gt_id": str(index), "name": "Car", "box": box.tolist(),
                       "bbox": [100. + index * 80, 100., 160. + index * 80, 170.],
                       "truncated": 0., "occluded": 0, "alpha": 0., "dimensions": [box[3], box[5], box[4]],
                       "location": [box[1], -box[2] + box[5] / 2, box[0]], "rotation_y": -box[6] - np.pi / 2})
    n = 2600
    angle = rng.choice(np.linspace(-.4, .04, 64), n) + rng.normal(0, .0002, n)
    azimuth, radius = rng.uniform(-.7, .7, n), rng.uniform(3, 70, n)
    background = np.column_stack([radius * np.cos(azimuth), radius * np.sin(azimuth), radius * np.tan(angle), rng.uniform(0, 1, n)])
    return np.concatenate([background, *clouds]).astype(np.float32), labels


def fixture_predictions(points: np.ndarray, labels: list[dict], frame_id: str, condition: str, detector: str, seed: int) -> list[dict]:
    """Simulate predictions only to exercise code; this explicitly uses synthetic truth."""
    rng = np.random.default_rng(stable_seed(frame_id, condition, detector, "mock_predictions", seed=seed))
    boxes = np.array([gt["box"] for gt in labels])
    counts = point_counts(points, boxes)
    predictions = []
    for gt, count in zip(labels, counts):
        if count < 3 and rng.random() < .5:
            continue
        box = np.array(gt["box"])
        failure_probability = .10 + .48 * np.exp(-count / 18) + (.05 if detector == "pointpillars" else 0)
        failed = rng.random() < failure_probability
        box[0] += rng.uniform(.9, 1.8) if failed else rng.normal(0, .035)
        score = float(np.clip(rng.beta(7, 2.3) - (0.08 if failed else 0), .02, .99))
        predictions.append({**gt, "box": box.tolist(), "score": score})
        if rng.random() < .08:
            predictions.append({**gt, "box": box.tolist(), "score": score * .80})
    # Empty-region FPs span both nested candidate thresholds.
    for i in range(3):
        box = [rng.uniform(5, 68), rng.uniform(10, 20), -.5, 4., 1.8, 1.5, rng.uniform(-1, 1)]
        predictions.append({"name": "Car", "box": box, "bbox": [20., 20., 70., 90.],
                            "score": float(rng.choice([.035, .075, .2, .65, .88])),
                            "dimensions": [4., 1.5, 1.8], "location": [box[1], 1., box[0]], "alpha": 0., "rotation_y": 0.})
    return sorted(predictions, key=lambda p: -p["score"])


def generate_collection(output: Path, detector: str, n_frames: int = 96, seed: int = 249) -> None:
    """Generate actual corrupted clouds/features/matches in the production table schema."""
    if n_frames < 48:
        raise ValueError("Use at least 48 fixture frames to exercise every fitting stage")
    ids = [f"{i:06d}" for i in range(n_frames)]
    partitions = {frame: "monitor_train" if i < n_frames // 2 else "calibration" if i < 3 * n_frames // 4 else "test"
                  for i, frame in enumerate(ids)}
    training_ids = [f for f in ids if partitions[f] == "monitor_train"]
    centers = fit_centers(((f, synthetic_frame(f, seed)[0]) for f in training_ids), seed)
    median = float(np.median([len(synthetic_frame(f, seed)[0]) for f in training_ids]))
    write_json(output / "sensor.json", {"centers_radians": centers, "fit_frame_ids": training_ids,
                                        "clean_training_median_points": median, "data_kind": "SYNTHETIC"})
    for frame in ids:
        raw, labels = synthetic_frame(frame, seed)
        for condition in CONDITIONS:
            cloud, audit = corrupt(raw, frame, condition, centers, seed)
            predictions = fixture_predictions(cloud, labels, frame, condition, detector, seed)
            # Include a real zero-candidate final-test frame in the frame registry.
            if frame == ids[-1]:
                predictions = []
            matches, n_gt = match_candidates(labels, predictions)
            boxes = np.array([p["box"] for p in predictions]).reshape(-1, 7)
            features = extract_features(cloud, boxes, np.array([p["score"] for p in predictions]), median)
            rows = []
            for index, (prediction, feature, match) in enumerate(zip(predictions, features, matches)):
                rows.append({"candidate_id": f"{detector}:{condition}:{frame}:{index:04d}", "frame_id": frame,
                             "split": partitions[frame], "condition": condition, "detector": detector,
                             **feature, **match, **{f"box_{i}": v for i, v in enumerate(prediction["box"])},
                             **{f"bbox_{i}": v for i, v in enumerate(prediction["bbox"])},
                             **{f"dimension_{i}": v for i, v in enumerate(prediction["dimensions"])},
                             **{f"location_{i}": v for i, v in enumerate(prediction["location"])},
                             "rotation_y": prediction["rotation_y"], "alpha": prediction["alpha"]})
            payload = {"rows": rows, "frame": {"frame_id": frame, "split": partitions[frame], "condition": condition,
                                                "detector": detector, "eligible_gt": n_gt, "candidate_count": len(rows), "gt_labels": labels},
                       "audit": audit}
            path = output / "shards" / condition / f"{frame}.json.gz"
            path.parent.mkdir(parents=True, exist_ok=True)
            with gzip.open(path, "wt") as stream:
                json.dump(json_safe(payload), stream)
    merge_shards(output, manifest(detector=detector, data_kind="SYNTHETIC", seed=seed, n_frames=n_frames))


def run_demo(output: Path, n_frames: int = 96, bootstrap: int = 1000, seed: int = 249) -> None:
    """Run both fixture detectors and every mandatory regime and ablation."""
    from .reporting import build_report

    if output.exists() and any(output.iterdir()):
        raise FileExistsError("Demo output is nonempty; choose a fresh output directory")
    for detector in ["voxelnext", "pointpillars"]:
        root = output / detector
        print(f"Generating {detector} synthetic fixture", flush=True)
        generate_collection(root / "collection", detector, n_frames, seed)
        fit_experiment(root / "collection", root / "fitted", seed)
        evaluate_experiment(root / "collection", root / "fitted", root / "results", bootstrap, seed)
        build_report(root / "collection", root / "results", root / "report")
    from .comparison import compare_backbones
    compare_backbones(output / "voxelnext/results", output / "pointpillars/results", output / "comparison")
    write_json(output / "VALIDATION_MANIFEST.json", manifest(data_kind="SYNTHETIC", n_frames=n_frames,
        bootstrap_resamples=bootstrap, detectors=["voxelnext", "pointpillars"],
        statement="Software validation only. No KITTI AP, checkpoint training, or scientific performance claim."))
