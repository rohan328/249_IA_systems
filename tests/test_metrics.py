"""Known-answer selective risks, tie averaging, and an explicit clustered bootstrap oracle."""

import itertools
import unittest

import numpy as np

from sparse_trust.metrics import RiskRanking, frozen_threshold, paired_bootstrap, quality_metrics
from sparse_trust.monitors import MonotoneCalibration


class MetricTests(unittest.TestCase):
    def test_known_coverage_risk(self):
        ranking = RiskRanking([1, 1, 0, 0], [.9, .8, .7, .6])
        self.assertEqual(ranking.risk(.5), 0)
        self.assertAlmostEqual(ranking.risk(.75), 1 / 3)
        self.assertEqual(ranking.risk(1), .5)

    def test_boundary_tie_is_label_order_independent(self):
        for permutation in itertools.permutations([0, 1, 1]):
            ranking = RiskRanking(permutation, [.8, .8, .8])
            self.assertAlmostEqual(ranking.risk(.8), 1 / 3)
            np.testing.assert_allclose(ranking.curve()[1], [1 / 3] * 3)

    def test_aurc_matches_exhaustive_tie_permutations(self):
        values = []
        for permutation in itertools.permutations([0, 1, 1]):
            error = 1 - np.array([1, *permutation])
            values.append(np.mean(np.cumsum(error) / np.arange(1, 5)))
        metrics = quality_metrics([1, 0, 1, 1], [.9, .8, .8, .8])
        self.assertAlmostEqual(metrics["aurc"], np.mean(values))

    def test_cluster_bootstrap_matches_explicit_frame_replication(self):
        frames, y = np.array(["a", "a", "b", "c"]), np.array([1, 0, 1, 0])
        q, baseline = np.array([.8, .7, .6, .5]), np.array([.5, .8, .7, .6])
        all_frames = ["a", "b", "c", "empty"]
        actual = paired_bootstrap(frames, y, q, baseline, all_frames, n_resamples=100, seed=10)
        rng, differences = np.random.default_rng(10), []
        for _ in range(100):
            indices = []
            for draw in rng.integers(0, 4, size=4):
                indices.extend(np.flatnonzero(frames == all_frames[draw]))
            if indices:
                differences.append(RiskRanking(y[indices], q[indices]).risk(.8) - RiskRanking(y[indices], baseline[indices]).risk(.8))
        expected = np.quantile(differences, [.025, .975])
        np.testing.assert_allclose([actual["ci95_lower"], actual["ci95_upper"]], expected)

    def test_calibration_known_answers_and_single_class(self):
        metrics = quality_metrics([1, 0], [.5, .5])
        self.assertAlmostEqual(metrics["brier"], .25)
        self.assertAlmostEqual(metrics["nll"], np.log(2))
        self.assertAlmostEqual(metrics["ece15"], 0)
        self.assertIsNone(quality_metrics([1, 1], [.5, .9])["error_auroc"])
        self.assertIsNone(quality_metrics([], [])["risk80"])

    def test_frozen_threshold_accepts_boundary_ties(self):
        scores = np.array([.9, .8, .7, .7, .7])
        cutoff = frozen_threshold(scores, .6)
        self.assertEqual(cutoff, .7)
        self.assertEqual(np.mean(scores >= cutoff), 1)

    def test_temperature_and_positive_platt_preserve_order(self):
        scores = np.linspace(.05, .95, 30)
        correct = np.array([0, 1, 0, 0, 1, 0, 1, 0, 0, 1] * 3)
        for kind in ["temperature", "platt"]:
            model = MonotoneCalibration(kind).fit(scores, correct)
            self.assertGreater(model.slope, 0)
            self.assertTrue(np.all(np.diff(model.predict(scores)) > 0))

    def test_invalid_coverage_rejected(self):
        with self.assertRaises(ValueError):
            RiskRanking([1], [.9]).risk(0)
