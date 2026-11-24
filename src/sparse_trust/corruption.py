"""Training-only elevation-center fitting and deterministic raw-point corruption."""

from __future__ import annotations

import numpy as np
from sklearn.cluster import KMeans

from .utils import stable_seed

CONDITIONS = ("clean", "dropout_075", "dropout_050", "dropout_025", "lines_32", "lines_16")


def elevation(points: np.ndarray) -> np.ndarray:
    """Compute elevation in radians; reflectance does not enter the transformation."""
    return np.arctan2(points[:, 2], np.linalg.norm(points[:, :2], axis=1))


def assign_lines(points: np.ndarray, centers: np.ndarray) -> np.ndarray:
    """Assign to nearest sorted center using O(N) memory rather than Nx64 distances."""
    centers = np.asarray(centers)
    if len(centers) != 64 or np.any(np.diff(centers) <= 0):
        raise ValueError("Exactly 64 strictly ordered frozen centers are required")
    return np.searchsorted((centers[:-1] + centers[1:]) / 2, elevation(points))


def fit_centers(clouds, seed: int = 249, per_frame: int = 128) -> np.ndarray:
    """Fit 1D k-means to a bounded deterministic sample of clean training frames only."""
    samples = []
    for frame_id, points in clouds:
        if len(points):
            rng = np.random.default_rng(stable_seed(frame_id, "elevation_fit", seed=seed))
            samples.append(elevation(points)[rng.choice(len(points), min(per_frame, len(points)), replace=False)])
    angles = np.concatenate(samples) if samples else np.array([])
    if len(angles) < 64 or len(np.unique(angles)) < 64:
        raise ValueError("Insufficient distinct training elevations to fit 64 centers")
    model = KMeans(n_clusters=64, random_state=seed, n_init=3, max_iter=150)
    return np.sort(model.fit(angles.reshape(-1, 1)).cluster_centers_.ravel())


def corrupt(points: np.ndarray, frame_id: str, condition: str, centers: np.ndarray, seed: int = 249) -> tuple[np.ndarray, dict]:
    """Corrupt before preprocessing; record seeds, fractions, occupancy, and histograms."""
    if condition not in CONDITIONS:
        raise ValueError(f"Unknown condition {condition}")
    corruption_seed = stable_seed(frame_id, condition, seed=seed)
    if condition == "clean":
        mask = np.ones(len(points), dtype=bool)
    elif condition.startswith("dropout"):
        probability = {"dropout_075": .75, "dropout_050": .50, "dropout_025": .25}[condition]
        mask = np.random.default_rng(corruption_seed).random(len(points)) < probability
    else:
        stride = 2 if condition == "lines_32" else 4
        mask = assign_lines(points, centers) % stride == 0
    retained = points[mask].copy()
    bins = np.linspace(-np.pi / 2, np.pi / 2, 181)
    audit = {"frame_id": frame_id, "condition": condition, "seed": corruption_seed,
             "original_points": len(points), "retained_points": len(retained),
             "retained_fraction": len(retained) / len(points) if len(points) else 0.0,
             "line_occupancy": np.bincount(assign_lines(retained, centers), minlength=64).tolist(),
             "elevation_histogram": np.histogram(elevation(retained), bins=bins)[0].tolist(),
             "elevation_histogram_edges": bins.tolist()}
    return retained, audit
