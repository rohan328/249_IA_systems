"""Proposal score-greedy labels with KITTI difficulty/ignore eligibility from clean_data.

This is deliberately separate from official AP threshold-dependent matching. KITTI's
3D evaluator does NOT suppress unmatched predictions overlapping 2D DontCare regions;
DontCare suppression in upstream compute_statistics_jit applies only to metric=0.
"""

from __future__ import annotations

import numpy as np

from .geometry import iou3d

DIFFICULTIES = {"easy": (40, 0, .15), "moderate": (25, 1, .30), "hard": (25, 2, .50)}


def eligibility(labels: list[dict], predictions: list[dict], difficulty: str = "moderate") -> tuple[np.ndarray, np.ndarray]:
    """CPU transcription of upstream clean_data for Car; -1 unrelated, 1 ignore, 0 valid."""
    min_height, max_occlusion, max_truncation = DIFFICULTIES[difficulty]
    ground_truth_status = []
    for gt in labels:
        invalid_difficulty = (gt["occluded"] > max_occlusion or gt["truncated"] > max_truncation or
                              gt["bbox"][3] - gt["bbox"][1] <= min_height)
        if gt["name"].lower() == "car":
            ground_truth_status.append(1 if invalid_difficulty else 0)
        else:
            ground_truth_status.append(1 if gt["name"].lower() == "van" else -1)
    prediction_status = []
    for prediction in predictions:
        height = abs(prediction["bbox"][3] - prediction["bbox"][1])
        prediction_status.append(1 if height < min_height else (0 if prediction.get("name", "Car").lower() == "car" else -1))
    return np.array(ground_truth_status), np.array(prediction_status)


def match_candidates(labels: list[dict], predictions: list[dict], difficulty: str = "moderate", official_clean_data=None) -> tuple[list[dict], int]:
    """One-to-one >=.70 IoU, descending native score; valid GT takes priority over ignores.

    On GPU extraction the actual upstream clean_data function is passed in. Its
    statuses must agree with our CPU implementation before a frame is processed.
    """
    gt_status, dt_status = eligibility(labels, predictions, difficulty)
    if official_clean_data is not None:
        from .data import annotation_from_labels
        gt_anno = annotation_from_labels(labels)
        dt_anno = {"name": np.array([p.get("name", "Car") for p in predictions]),
                   "bbox": np.array([p["bbox"] for p in predictions]).reshape(-1, 4)}
        n_gt, official_gt, official_dt, _ = official_clean_data(gt_anno, dt_anno, 0, list(DIFFICULTIES).index(difficulty))
        if not np.array_equal(gt_status, official_gt) or not np.array_equal(dt_status, official_dt):
            raise RuntimeError("KITTI eligibility changed upstream; reconcile evaluator before running")
        gt_status, dt_status = np.array(official_gt), np.array(official_dt)
    used = set()
    results = [None] * len(predictions)
    order = sorted(range(len(predictions)), key=lambda i: (-predictions[i]["score"], i))
    boxes = [np.asarray(g["box"]) for g in labels]
    for index in order:
        prediction = predictions[index]
        result = {"correct": 0, "ignored": bool(dt_status[index] != 0), "matched_gt_id": None,
                  "match_iou": 0.0, "ignore_reason": "prediction_height_or_class" if dt_status[index] else ""}
        if not result["ignored"]:
            overlaps = [(j, iou3d(np.asarray(prediction["box"]), boxes[j])) for j in range(len(labels))
                        if j not in used and gt_status[j] >= 0]
            eligible = [(j, overlap) for j, overlap in overlaps if gt_status[j] == 0 and overlap >= .70]
            ignored = [(j, overlap) for j, overlap in overlaps if gt_status[j] == 1 and overlap >= .70]
            available = eligible or ignored
            if available:
                chosen, overlap = max(available, key=lambda pair: pair[1])
                used.add(chosen)
                result.update(matched_gt_id=labels[chosen]["gt_id"], match_iou=overlap,
                              correct=int(gt_status[chosen] == 0), ignored=bool(gt_status[chosen] == 1),
                              ignore_reason="ignored_gt" if gt_status[chosen] == 1 else "")
        results[index] = result
    return results, int(np.count_nonzero(gt_status == 0))
