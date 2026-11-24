"""Official KITTI AP3D_R40 adapter; never substitutes a home-grown AP approximation."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .data import annotation_from_labels
from .matching import match_candidates


def candidate_annotation(table: pd.DataFrame) -> dict:
    """Retained predictions always keep native detector score and native-score order."""
    table = table.sort_values(["score", "candidate_id"], ascending=[False, True])
    return {"name": np.array(["Car"] * len(table)), "score": table.score.to_numpy(),
            "bbox": table[[f"bbox_{i}" for i in range(4)]].to_numpy().reshape(-1, 4),
            "dimensions": table[[f"dimension_{i}" for i in range(3)]].to_numpy().reshape(-1, 3),
            "location": table[[f"location_{i}" for i in range(3)]].to_numpy().reshape(-1, 3),
            "rotation_y": table.rotation_y.to_numpy(), "alpha": table.alpha.to_numpy()}


def official_ap(table: pd.DataFrame, frames: list[dict], data_kind: str) -> dict:
    """Official AP is unavailable on synthetic fixtures by design, never zero or invented."""
    if data_kind != "KITTI":
        return {"status": "not_applicable_synthetic_fixture", "Car_3d/easy_R40": None,
                "Car_3d/moderate_R40": None, "Car_3d/hard_R40": None}
    from pcdet.datasets.kitti.kitti_object_eval_python.eval import get_official_eval_result

    groups = {str(frame): group for frame, group in table.groupby("frame_id")}
    empty = table.iloc[:0]
    gt_annos = [annotation_from_labels(frame["gt_labels"]) for frame in frames]
    dt_annos = [candidate_annotation(groups.get(str(frame["frame_id"]), empty)) for frame in frames]
    text, values = get_official_eval_result(gt_annos, dt_annos, [0])
    return {"status": "official_openpcdet", "text": text, **{k: float(v) for k, v in values.items()}}


def rematched_object_recall(table: pd.DataFrame, frames: list[dict]) -> float | None:
    """Recompute proposal-style object recall after filtering, allowing duplicate recovery.

    This is a supplemental score-greedy recall, not an official AP statistic.
    """
    groups = {str(frame): group for frame, group in table.groupby("frame_id")}
    correct, total = 0, sum(frame["eligible_gt"] for frame in frames)
    for frame in frames:
        subset = groups.get(str(frame["frame_id"]))
        if subset is None:
            continue
        predictions = [{"name": "Car", "score": float(row.score),
                        "box": [getattr(row, f"box_{i}") for i in range(7)],
                        "bbox": [getattr(row, f"bbox_{i}") for i in range(4)]}
                       for row in subset.itertuples(index=False)]
        matched, _ = match_candidates(frame["gt_labels"], predictions)
        correct += sum(row["correct"] for row in matched)
    return correct / total if total else None
