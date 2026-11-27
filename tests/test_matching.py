"""Duplicate/ignore/DontCare cases and differential tests against pinned upstream clean_data."""

import ast
import unittest
from pathlib import Path

import numpy as np

from sparse_trust.data import annotation_from_labels
from sparse_trust.matching import eligibility, match_candidates


def ground_truth(name="Car", index="0", x=10., height=60., occluded=0, truncated=0.):
    return {"name": name, "gt_id": index, "box": [x, 0, 0, 4, 2, 2, 0], "bbox": [0, 0, 50, height],
            "occluded": occluded, "truncated": truncated, "alpha": 0., "location": [0, 1, x],
            "dimensions": [4, 2, 2], "rotation_y": 0.}


def prediction(score=.9, x=10., height=60.):
    return {"name": "Car", "score": score, "box": [x, 0, 0, 4, 2, 2, 0], "bbox": [0, 0, 50, height]}


def upstream_clean_data():
    # Load ONLY the ordinary Python function via AST: the complete upstream module
    # imports a CUDA rotate-IoU extension and cannot be imported in CPU validation.
    path = Path(__file__).resolve().parents[1] / "third_party/openpcdet_clean_data_source.py"
    tree = ast.parse(path.read_text())
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "clean_data")
    namespace = {"np": np}
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), namespace)
    return namespace["clean_data"]


class MatchingTests(unittest.TestCase):
    def test_duplicate_detection_is_false_positive(self):
        labels, n_gt = match_candidates([ground_truth()], [prediction(.8), prediction(.95)])
        self.assertEqual([row["correct"] for row in labels], [0, 1])
        self.assertEqual(n_gt, 1)

    def test_ignored_van_and_difficult_car(self):
        for gt in [ground_truth("Van"), ground_truth(occluded=2), ground_truth(truncated=.31), ground_truth(height=25)]:
            result, n_gt = match_candidates([gt], [prediction()])
            self.assertTrue(result[0]["ignored"])
            self.assertEqual(n_gt, 0)

    def test_dontcare_is_not_3d_suppression(self):
        result, n_gt = match_candidates([ground_truth("DontCare")], [prediction()])
        self.assertFalse(result[0]["ignored"])
        self.assertEqual(result[0]["correct"], 0)
        self.assertEqual(n_gt, 0)

    def test_valid_gt_priority(self):
        gt = [ground_truth("Van", "van"), ground_truth(index="car")]
        result, _ = match_candidates(gt, [prediction()])
        self.assertEqual(result[0]["correct"], 1)
        self.assertEqual(result[0]["matched_gt_id"], "car")

    def test_prediction_height_boundary(self):
        result, _ = match_candidates([ground_truth()], [prediction(height=24.99)])
        self.assertTrue(result[0]["ignored"])
        result, _ = match_candidates([ground_truth()], [prediction(height=25)])
        self.assertFalse(result[0]["ignored"])

    def test_empty_predictions_preserve_ground_truth(self):
        result, count = match_candidates([ground_truth()], [])
        self.assertEqual(result, [])
        self.assertEqual(count, 1)

    def test_differential_upstream_eligibility_randomized(self):
        official = upstream_clean_data()
        rng = np.random.default_rng(249)
        for difficulty_index, difficulty in enumerate(["easy", "moderate", "hard"]):
            for _ in range(30):
                labels = [ground_truth(name=rng.choice(["Car", "Van", "DontCare", "Pedestrian"]),
                    index=str(i), height=float(rng.choice([20, 25, 40, 60])),
                    occluded=int(rng.integers(0, 4)), truncated=float(rng.choice([0, .15, .3, .5, .8]))) for i in range(10)]
                predictions = [prediction(height=float(rng.choice([20, 25, 40, 60]))) for _ in range(10)]
                gt_status, dt_status = eligibility(labels, predictions, difficulty)
                gt_anno = annotation_from_labels(labels)
                dt_anno = {"name": np.array(["Car"] * 10), "bbox": np.array([p["bbox"] for p in predictions])}
                _, expected_gt, expected_dt, _ = official(gt_anno, dt_anno, 0, difficulty_index)
                np.testing.assert_array_equal(gt_status, expected_gt)
                np.testing.assert_array_equal(dt_status, expected_dt)

    def test_actual_wrapper_with_upstream_function(self):
        result, _ = match_candidates([ground_truth()], [prediction()], official_clean_data=upstream_clean_data())
        self.assertEqual(result[0]["correct"], 1)
