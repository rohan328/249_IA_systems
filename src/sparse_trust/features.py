"""Inference-only candidate features and predeclared feature-set ablations."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .geometry import point_counts

GEOMETRY = ["range", "length", "width", "height", "volume", "yaw"]
CONFIDENCE = ["score", "score_logit"]
SUPPORT = ["point_count", "log_point_count", "zero_points", "density"]
GLOBAL = ["frame_points", "frame_support_ratio"]
BASIC = CONFIDENCE + GEOMETRY + SUPPORT + GLOBAL
EXPECTED_INPUT = GEOMETRY


def extract_features(points: np.ndarray, boxes: np.ndarray, scores: np.ndarray, clean_median: float) -> list[dict]:
    """Support uses corrupted raw points, including points later masked by the detector."""
    counts = point_counts(points, boxes)
    rows = []
    for box, score, count in zip(boxes, scores, counts):
        score = float(score)
        clipped = np.clip(score, 1e-6, 1 - 1e-6)
        volume = float(np.prod(box[3:6]))
        if volume <= 0 or not np.all(np.isfinite(box)) or not 0 <= score <= 1:
            raise ValueError("Nonphysical detector box or invalid score")
        rows.append({"score": score, "score_logit": float(np.log(clipped / (1 - clipped))),
                     "range": float(np.linalg.norm(box[:2])), "length": float(box[3]),
                     "width": float(box[4]), "height": float(box[5]), "volume": volume,
                     "yaw": float(box[6]), "point_count": int(count), "log_point_count": float(np.log1p(count)),
                     "zero_points": int(count == 0), "density": float(count / volume),
                     "frame_points": len(points), "frame_support_ratio": len(points) / max(clean_median, 1)})
    return rows


def add_relative_support(table: pd.DataFrame, expected, scale) -> pd.DataFrame:
    """Frozen clean-correct expectation and scale models add three support representations."""
    table = table.copy()
    expected_log = expected.predict(table[EXPECTED_INPUT])
    residual = table.log_point_count.to_numpy() - expected_log
    table["expected_log_support"] = expected_log
    table["relative_support"] = residual
    # Ratio is (1+observed)/(1+expected), avoiding division by zero for empty boxes.
    table["support_ratio"] = np.exp(np.clip(residual, -12, 12))
    table["standardized_support"] = residual / np.maximum(scale.predict(table[EXPECTED_INPUT]), .1)
    table["score_x_support"] = table.score * residual
    table["range_x_support"] = table["range"] * residual
    return table


def feature_sets() -> dict[str, list[str]]:
    """Every mandatory ablation is fixed before examining final-test labels."""
    stem = CONFIDENCE + GEOMETRY + GLOBAL
    proposed = BASIC + ["relative_support", "score_x_support", "range_x_support"]
    return {"confidence_range": CONFIDENCE + ["range"], "lmd_lite": BASIC,
            "proposed": proposed, "raw_count": stem + ["point_count", "log_point_count", "zero_points"],
            "density_only": stem + ["density"], "relative_only": stem + ["relative_support"],
            "support_ratio": BASIC + ["support_ratio"], "standardized_residual": BASIC + ["standardized_support"],
            "no_interactions": BASIC + ["relative_support"],
            "no_global": [c for c in proposed if c not in GLOBAL],
            "lmd_no_global": [c for c in BASIC if c not in GLOBAL]}
