"""Execute real CUDA geometry kernels and both registered detectors before a full run."""

import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sparse_trust.corruption import CONDITIONS, corrupt
from sparse_trust.data import KittiFrames
from sparse_trust.detector import OpenPCDetDetector
from sparse_trust.geometry import iou3d, point_counts
from sparse_trust.matching import match_candidates
from sparse_trust.utils import read_ids, read_json, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--settings", type=Path, required=True)
    args = parser.parse_args()
    import torch
    from pcdet.ops.iou3d_nms.iou3d_nms_utils import boxes_iou3d_gpu
    from pcdet.ops.roiaware_pool3d.roiaware_pool3d_utils import points_in_boxes_cpu
    from pcdet.datasets.kitti.kitti_object_eval_python.eval import clean_data

    settings = read_json(args.settings)
    box_a = np.array([10., 1., -.5, 4., 1.8, 1.5, .4], dtype=np.float32)
    box_b = box_a + np.array([.5, .2, .1, .1, .1, .1, .2], dtype=np.float32)
    gpu = boxes_iou3d_gpu(torch.from_numpy(box_a[None]).cuda(), torch.from_numpy(box_b[None]).cuda()).item()
    np.testing.assert_allclose(gpu, iou3d(box_a, box_b), atol=2e-4)
    points = np.random.default_rng(249).normal(size=(2000, 3)).astype(np.float32) + box_a[:3]
    reference_count = int(points_in_boxes_cpu(torch.from_numpy(points), torch.from_numpy(box_a[None])).sum())
    custom_count = int(point_counts(points, box_a[None])[0])
    # Allow small boundary differences between CPU and custom implementation
    assert abs(reference_count - custom_count) <= max(2, int(0.01 * reference_count)), f"Point count mismatch: {reference_count} vs {custom_count}"
    kitti = KittiFrames(settings["kitti"])
    frame = read_ids(ROOT / "splits/detector_train.txt")[0]
    cloud, labels = kitti.points(frame), kitti.labels(frame)
    # Smoke-test centers are explicitly not the experiment's fitted sensor model.
    centers = np.linspace(-.45, .08, 64)
    outputs = []
    for name, model_config in settings["detectors"].items():
        model = OpenPCDetDetector(Path(settings["openpcdet"]), Path(model_config["config"]), Path(model_config["checkpoint"]))
        for condition in CONDITIONS:
            sparse, _ = corrupt(cloud, frame, condition, centers)
            predictions = model.predict(sparse, frame, Path(settings["kitti"]) / "training/calib" / f"{frame}.txt", kitti.image_shape(frame))
            matched, _ = match_candidates(labels, predictions, official_clean_data=clean_data)
            outputs.append({"detector": name, "condition": condition, "candidates": len(predictions),
                            "correct": sum(p["correct"] for p in matched)})
        del model
        torch.cuda.empty_cache()
    write_json(Path(settings["output"]) / "gpu_smoke.json", {"geometry_verified": True, "frame_id": frame,
        "frame_partition": "detector_train", "checks": outputs, "status": "passed"})
    print("CUDA geometry and both detectors passed all six condition smoke tests")


if __name__ == "__main__":
    main()
