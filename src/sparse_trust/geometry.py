"""CPU reference geometry for center-based LiDAR boxes [x,y,z,length,width,height,yaw]."""

from __future__ import annotations

import numpy as np


def corners_bev(box: np.ndarray) -> np.ndarray:
    """Return counterclockwise oriented rectangle corners in the LiDAR xy plane."""
    x, y, _, length, width, _, yaw = box
    corners = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * [length / 2, width / 2]
    c, s = np.cos(yaw), np.sin(yaw)
    return corners @ np.array([[c, s], [-s, c]]) + [x, y]


def _cross(a: np.ndarray, b: np.ndarray) -> float:
    return float(a[0] * b[1] - a[1] * b[0])


def _clip_polygon(subject: np.ndarray, clip: np.ndarray) -> np.ndarray:
    """Sutherland–Hodgman clipping for two convex counterclockwise polygons."""
    output = list(subject)
    for a, b in zip(clip, np.roll(clip, -1, axis=0)):
        previous, output = output, []
        if not previous:
            break
        start = previous[-1]
        for end in previous:
            inside_end = _cross(b - a, end - a) >= -1e-10
            inside_start = _cross(b - a, start - a) >= -1e-10
            if inside_end != inside_start:
                direction = end - start
                denominator = _cross(b - a, direction)
                if abs(denominator) > 1e-12:
                    t = -_cross(b - a, start - a) / denominator
                    output.append(start + t * direction)
            if inside_end:
                output.append(end)
            start = end
    return np.asarray(output).reshape(-1, 2)


def iou3d(first: np.ndarray, second: np.ndarray) -> float:
    """Exact upright oriented 3D IoU, including a correct vertical intersection."""
    if np.any(np.asarray(first)[3:6] <= 0) or np.any(np.asarray(second)[3:6] <= 0):
        return 0.0
    # Cheap spatial rejection avoids polygon work for distant pairs.
    if np.linalg.norm(first[:2] - second[:2]) > (np.linalg.norm(first[3:5]) + np.linalg.norm(second[3:5])) / 2:
        return 0.0
    height = min(first[2] + first[5] / 2, second[2] + second[5] / 2) - max(first[2] - first[5] / 2, second[2] - second[5] / 2)
    if height <= 0:
        return 0.0
    polygon = _clip_polygon(corners_bev(first), corners_bev(second))
    if len(polygon) < 3:
        return 0.0
    area = abs(np.dot(polygon[:, 0], np.roll(polygon[:, 1], 1)) - np.dot(polygon[:, 1], np.roll(polygon[:, 0], 1))) / 2
    intersection = area * height
    return float(np.clip(intersection / (np.prod(first[3:6]) + np.prod(second[3:6]) - intersection), 0, 1))


def point_counts(points: np.ndarray, boxes: np.ndarray, chunk_size: int = 65536) -> np.ndarray:
    """Count support in oriented boxes without allocating an Npoints × Nboxes tensor."""
    counts = np.zeros(len(boxes), dtype=np.int64)
    for index, box in enumerate(boxes):
        c, s = np.cos(box[6]), np.sin(box[6])
        for start in range(0, len(points), chunk_size):
            delta = points[start:start + chunk_size, :3] - box[:3]
            local_x = delta[:, 0] * c + delta[:, 1] * s
            local_y = -delta[:, 0] * s + delta[:, 1] * c
            counts[index] += np.count_nonzero((np.abs(local_x) <= box[3] / 2 + 1e-6) &
                                              (np.abs(local_y) <= box[4] / 2 + 1e-6) &
                                              (np.abs(delta[:, 2]) <= box[5] / 2 + 1e-6))
    return counts
