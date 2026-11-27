"""Integration contract checks on the complete executed two-backbone validation artifacts."""

import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sparse_trust.experiment import evaluate_experiment, load_table
from sparse_trust.monitors import REGIMES, fit_bundle, score_bundle
from sparse_trust.utils import read_json

ROOT = Path(__file__).resolve().parents[1]
VALIDATION = ROOT / "artifacts/validation"


class WorkflowTests(unittest.TestCase):
    def test_all_required_runs_and_bootstraps_completed(self):
        for detector in ["voxelnext", "pointpillars"]:
            root = VALIDATION / detector
            metadata = read_json(root / "results/results_manifest.json")
            self.assertEqual(metadata["status"], "completed")
            self.assertEqual(metadata["data_kind"], "SYNTHETIC")
            self.assertIsNone(metadata["primary_claim_supported"])
            intervals = pd.read_csv(root / "results/primary_endpoint.csv")
            self.assertTrue((intervals.n_resamples == 1000).all())
            self.assertEqual(len(intervals), 4)
            metrics = pd.read_csv(root / "results/metrics.csv")
            self.assertEqual(set(metrics.regime), set(REGIMES))
            self.assertEqual(metrics.condition.nunique(), 6)
            self.assertEqual(metrics.score_min.nunique(), 2)
            self.assertEqual(metrics.method.nunique(), 15)
            self.assertEqual(len(metrics), 6 * 4 * 2 * 15)

    def test_synthetic_ap_never_misrepresented(self):
        table = pd.read_csv(VALIDATION / "voxelnext/results/operational_thresholds.csv")
        self.assertEqual(set(table.ap_status), {"not_applicable_synthetic_fixture"})
        self.assertTrue(table.ap3d_moderate_r40.isna().all())

    def test_inference_does_not_require_ground_truth_or_condition(self):
        root = VALIDATION / "voxelnext"
        bundle = joblib.load(root / "fitted/models.joblib")
        table = load_table(root / "collection/candidates.csv.gz").head(20)
        _, expected = score_bundle(bundle, table, "clean")
        inference_only = table.drop(columns=["correct", "ignored", "matched_gt_id", "match_iou", "condition", "split"])
        _, actual = score_bundle(bundle, inference_only, "clean")
        for name in expected:
            np.testing.assert_allclose(expected[name], actual[name])

    def test_expected_support_fitted_on_clean_correct_training_only(self):
        root = VALIDATION / "voxelnext"
        record = read_json(root / "fitted/support_fit.json")
        table = load_table(root / "collection/candidates.csv.gz")
        clean = table[(table.split == "monitor_train") & (table.condition == "clean") & (table.correct == 1) & (~table.ignored)]
        self.assertEqual(record["fit_candidates"], len(clean))
        self.assertEqual(set(record["fit_frames"]), set(clean.frame_id))

    def test_fit_rejects_test_frames(self):
        table = load_table(VALIDATION / "voxelnext/collection/candidates.csv.gz")
        with self.assertRaises(ValueError):
            fit_bundle(table[table.split == "test"], table[table.split == "calibration"])

    def test_empty_candidate_frames_are_in_registry(self):
        root = VALIDATION / "voxelnext"
        frames = read_json(root / "collection/frames.json")
        zero_frames = [frame for frame in frames if frame["candidate_count"] == 0 and frame["split"] == "test"]
        self.assertEqual(len(zero_frames), 6)
        self.assertTrue(all(frame["eligible_gt"] > 0 for frame in zero_frames))

    def test_selected_candidates_identical_for_all_methods(self):
        metrics = pd.read_csv(VALIDATION / "voxelnext/results/metrics.csv")
        self.assertTrue((metrics.groupby(["condition", "regime", "score_min"])["count"].nunique() == 1).all())

    def test_monotone_calibration_ranking_invariance(self):
        metrics = pd.read_csv(VALIDATION / "voxelnext/results/metrics.csv")
        for _, group in metrics.groupby(["condition", "regime", "score_min"]):
            values = group.set_index("method")
            for method in ["temperature", "platt"]:
                self.assertAlmostEqual(values.loc["native", "aurc"], values.loc[method, "aurc"])

    def test_final_test_output_cannot_be_overwritten(self):
        root = VALIDATION / "voxelnext"
        with self.assertRaises(FileExistsError):
            evaluate_experiment(root / "collection", root / "fitted", root / "results", bootstrap=1000)

    def test_archive_extraction_checks_crc_and_traversal(self):
        spec = importlib.util.spec_from_file_location("download_kitti", ROOT / "scripts/download_kitti.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            good, bad = root / "good.zip", root / "bad.zip"
            with zipfile.ZipFile(good, "w") as archive:
                archive.writestr("training/label_2/000001.txt", "Car\n")
                archive.writestr("testing/label_2/000001.txt", "not needed\n")
            self.assertEqual(module.safe_extract(good, root / "data"), 1)
            self.assertEqual((root / "data/training/label_2/000001.txt").read_text(), "Car\n")
            self.assertFalse((root / "data/testing").exists())
            with zipfile.ZipFile(bad, "w") as archive:
                archive.writestr("../escape.txt", "bad")
            with self.assertRaises(ValueError):
                module.safe_extract(bad, root / "data")

    def test_complete_feature_export_covers_every_partition(self):
        root = VALIDATION / "voxelnext"
        table = load_table(root / "results/all_candidates_with_features.csv.gz")
        original = load_table(root / "collection/candidates.csv.gz")
        self.assertEqual(set(table.candidate_id), set(original.candidate_id))
        self.assertEqual(table.split.nunique(), 3)
        self.assertIn("relative_support", table)
        self.assertTrue(np.isfinite(table.relative_support).all())
