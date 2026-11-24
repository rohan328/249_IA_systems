"""Independent geometric invariants and closed-form reference cases."""

import unittest

import numpy as np

from sparse_trust.geometry import iou3d, point_counts


class GeometryTests(unittest.TestCase):
    def setUp(self):
        self.box = np.array([0., 0., 0., 4., 2., 2., 0.])

    def test_identical_box_has_unit_iou(self):
        self.assertAlmostEqual(iou3d(self.box, self.box), 1)

    def test_translated_axis_aligned_closed_form(self):
        other = self.box.copy()
        other[0] = 2
        self.assertAlmostEqual(iou3d(self.box, other), 1 / 3)

    def test_vertical_intersection(self):
        other = self.box.copy()
        other[2] = 1
        self.assertAlmostEqual(iou3d(self.box, other), 1 / 3)

    def test_perpendicular_boxes(self):
        other = self.box.copy()
        other[6] = np.pi / 2
        self.assertAlmostEqual(iou3d(self.box, other), 1 / 3)

    def test_symmetry_and_yaw_periodicity(self):
        other = self.box + np.array([1, .3, .1, .2, .1, .2, .7])
        self.assertAlmostEqual(iou3d(self.box, other), iou3d(other, self.box))
        other[6] += 2 * np.pi
        self.assertAlmostEqual(iou3d(self.box, other), iou3d(other, self.box))

    def test_no_overlap_and_degenerate_dimensions(self):
        other = self.box.copy()
        other[0] = 100
        self.assertEqual(iou3d(self.box, other), 0)
        other[3] = 0
        self.assertEqual(iou3d(self.box, other), 0)

    def test_rotated_support_and_small_chunks(self):
        box = self.box.copy()
        box[6] = np.pi / 2
        points = np.array([[0, 1.8, 0, 0], [1.8, 0, 0, 1], [0, 0, 1, 1], [0, 0, 1.1, 1]])
        self.assertEqual(point_counts(points, box[None], chunk_size=1)[0], 2)
        np.testing.assert_array_equal(point_counts(points, box[None], 1), point_counts(points, box[None], 100))

    def test_empty_points_and_boxes(self):
        self.assertEqual(point_counts(np.empty((0, 4)), self.box[None])[0], 0)
        self.assertEqual(len(point_counts(np.empty((0, 4)), np.empty((0, 7)))), 0)
