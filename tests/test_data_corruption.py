"""Split leakage, deterministic point corruption, KITTI parsing, and source integrity."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from sparse_trust.corruption import assign_lines, corrupt
from sparse_trust.data import KittiFrames, create_splits
from sparse_trust.features import extract_features
from sparse_trust.utils import read_ids, read_json, sha256, stable_seed, write_json

ROOT = Path(__file__).resolve().parents[1]


class DataTests(unittest.TestCase):
    def test_standard_partitions_deterministic_disjoint_and_immutable(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            create_splits(ROOT / "third_party/kitti_train.txt", ROOT / "third_party/kitti_val.txt", output / "a")
            create_splits(ROOT / "third_party/kitti_train.txt", ROOT / "third_party/kitti_val.txt", output / "b")
            sizes = {"detector_train": 3712, "monitor_train": 1884, "calibration": 942, "test": 943}
            seen = set()
            for name, expected in sizes.items():
                ids = read_ids(output / "a" / f"{name}.txt")
                self.assertEqual(len(ids), expected)
                self.assertFalse(seen & set(ids))
                seen.update(ids)
                self.assertEqual(sha256(output / "a" / f"{name}.txt"), sha256(output / "b" / f"{name}.txt"))
            with self.assertRaises(FileExistsError):
                create_splits(ROOT / "third_party/kitti_train.txt", ROOT / "third_party/kitti_val.txt", output / "a")

    def test_dropout_determinism_and_empirical_retention(self):
        points = np.random.default_rng(0).normal(size=(10000, 4))
        centers = np.linspace(-1, 1, 64)
        first, audit = corrupt(points, "000010", "dropout_025", centers)
        second, _ = corrupt(points, "000010", "dropout_025", centers)
        np.testing.assert_array_equal(first, second)
        self.assertLess(abs(audit["retained_fraction"] - .25), .02)
        self.assertEqual(sum(audit["line_occupancy"]), len(first))

    def test_line_reduction_and_nested_kept_centers(self):
        centers = np.linspace(-.4, .04, 64)
        points = np.column_stack([np.ones(64), np.zeros(64), np.tan(centers), np.ones(64)])
        np.testing.assert_array_equal(assign_lines(points, centers), np.arange(64))
        first, _ = corrupt(points, "1", "lines_32", centers)
        second, _ = corrupt(points, "1", "lines_16", centers)
        self.assertEqual(len(first), 32)
        self.assertEqual(len(second), 16)
        np.testing.assert_array_equal(second, first[::2])

    def test_features_no_ground_truth_and_zero_points(self):
        rows = extract_features(np.empty((0, 4)), np.array([[10., 0, 0, 4, 2, 2, .3]]), np.array([.9]), 100)
        self.assertEqual(rows[0]["zero_points"], 1)
        self.assertEqual(rows[0]["density"], 0)
        self.assertAlmostEqual(rows[0]["range"], 10)
        self.assertNotIn("correct", rows[0])

    def test_kitti_camera_bottom_to_lidar_center(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for subdir in ["calib", "label_2", "velodyne", "image_2"]:
                (root / "training" / subdir).mkdir(parents=True)
            (root / "training/calib/000001.txt").write_text("P2: 100 0 50 0 0 100 50 0 0 0 1 0\nR0_rect: 1 0 0 0 1 0 0 0 1\nTr_velo_to_cam: 0 -1 0 0 0 0 -1 0 1 0 0 0\n")
            (root / "training/label_2/000001.txt").write_text("Car 0 0 0 0 0 100 60 2 2 4 0 1 10 0\n")
            np.array([[10, 0, -1, .5]], dtype="<f4").tofile(root / "training/velodyne/000001.bin")
            Image.new("RGB", (100, 100)).save(root / "training/image_2/000001.png")
            dataset = KittiFrames(root)
            self.assertEqual(dataset.validate(["000001"])["validated_frames"], 1)
            label = dataset.labels("000001")[0]
            np.testing.assert_allclose(label["box"][:6], [10, 0, 0, 4, 2, 2])
            self.assertAlmostEqual(label["box"][6], -np.pi / 2)

    def test_json_is_standards_compliant(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "values.json"
            write_json(path, {"nan": np.nan, "inf": np.inf, "int": np.int64(3), "float": np.float64(.2)})
            self.assertEqual(read_json(path), {"nan": None, "inf": None, "int": 3, "float": .2})

    def test_stable_seed_changes_by_condition(self):
        self.assertEqual(stable_seed("42", "clean"), stable_seed("42", "clean"))
        self.assertNotEqual(stable_seed("42", "clean"), stable_seed("42", "lines_32"))

    def test_bundled_upstream_hashes(self):
        for source in read_json(ROOT / "third_party/sources.json")["sources"]:
            self.assertEqual(sha256(ROOT / "third_party" / source["filename"]), source["sha256"])
