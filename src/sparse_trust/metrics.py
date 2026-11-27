"""Tie-averaged selective risk, calibration, and paired frame-cluster bootstrap."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score


class RiskRanking:
    """Cache score tie groups; bootstrap changes frame weights, never breaks ties by labels."""

    def __init__(self, correct, quality):
        self.correct = np.asarray(correct, dtype=float)
        self.quality = np.asarray(quality, dtype=float)
        if len(self.correct) != len(self.quality) or not np.all(np.isfinite(self.quality)):
            raise ValueError("Invalid quality/label arrays")
        self.order = np.argsort(-self.quality, kind="stable")
        sorted_quality = self.quality[self.order]
        self.starts = np.r_[0, np.flatnonzero(np.diff(sorted_quality)) + 1] if len(self.order) else np.array([], dtype=int)

    def groups(self, weights=None):
        if not len(self.order):
            return np.array([]), np.array([])
        weights = np.ones(len(self.order)) if weights is None else np.asarray(weights, dtype=float)
        counts = np.add.reduceat(weights[self.order], self.starts)
        errors = np.add.reduceat((weights * (1 - self.correct))[self.order], self.starts)
        valid = counts > 0
        return counts[valid], errors[valid]

    def risk(self, coverage: float, weights=None) -> float:
        """Accept an expected fractional share of a boundary tie, including isotonic plateaus."""
        if not 0 < coverage <= 1:
            raise ValueError("Coverage must lie in (0,1]")
        counts, errors = self.groups(weights)
        if not len(counts):
            return float("nan")
        target = coverage * counts.sum()
        accepted = np.clip(target - np.r_[0, np.cumsum(counts)[:-1]], 0, counts)
        return float(np.sum(accepted * errors / counts) / target)

    def curve(self) -> tuple[np.ndarray, np.ndarray]:
        """Expected risk at each integer acceptance count under uniform within-tie ordering."""
        counts, errors = self.groups()
        if not len(counts):
            return np.array([]), np.array([])
        cumulative_count, cumulative_errors = 0, 0.0
        risks = []
        for count, error in zip(counts.astype(int), errors):
            steps = np.arange(1, count + 1)
            risks.extend((cumulative_errors + steps * error / count) / (cumulative_count + steps))
            cumulative_count += count
            cumulative_errors += error
        return np.arange(1, cumulative_count + 1) / cumulative_count, np.array(risks)


def quality_metrics(correct, quality) -> dict:
    """All probabilities are correctness probabilities; AUROC/AUPRC target errors."""
    y, q = np.asarray(correct, dtype=int), np.asarray(quality, dtype=float)
    if not len(y):
        return {"count": 0, **{k: None for k in ["error_prevalence", "risk60", "risk80", "risk90", "aurc", "error_auroc", "error_auprc", "ece15", "brier", "nll"]}}
    ranking = RiskRanking(y, q)
    _, risks = ranking.curve()
    q_clipped = np.clip(q, 1e-7, 1 - 1e-7)
    assignments = np.minimum((np.clip(q, 0, 1) * 15).astype(int), 14)
    ece = sum(np.mean(assignments == b) * abs(y[assignments == b].mean() - q[assignments == b].mean())
              for b in range(15) if np.any(assignments == b))
    both_classes = len(np.unique(y)) == 2
    return {"count": len(y), "error_prevalence": float(1 - y.mean()),
            **{f"risk{int(c * 100)}": ranking.risk(c) for c in [.6, .8, .9]},
            "aurc": float(risks.mean()), "error_auroc": float(roc_auc_score(1 - y, 1 - q)) if both_classes else None,
            "error_auprc": float(average_precision_score(1 - y, 1 - q)) if both_classes else None,
            "ece15": float(ece), "brier": float(np.mean((q - y) ** 2)),
            "nll": float(-np.mean(y * np.log(q_clipped) + (1 - y) * np.log1p(-q_clipped)))}


def frozen_threshold(quality, coverage: float = .8) -> float:
    """Freeze the kth-highest clean-calibration score; all boundary ties are accepted."""
    q = np.sort(np.asarray(quality, dtype=float))[::-1]
    if not len(q):
        raise ValueError("No calibration candidates")
    return float(q[max(0, int(np.ceil(len(q) * coverage)) - 1)])


def paired_bootstrap(frame_ids, correct, proposed, baseline, all_frames: list[str], n_resamples: int = 1000,
                     seed: int = 249, coverage: float = .8) -> dict:
    """Sample frames, including empty frames, with replacement and recompute the coverage cut.

    Candidate multiplicities are the sampled frame multiplicities. Both methods use
    exactly the same sampled frames. No candidate-level independent bootstrap is used.
    """
    if n_resamples < 1 or len(set(all_frames)) != len(all_frames) or not all_frames:
        raise ValueError("Bootstrap requires positive repeats and unique test frames")
    lookup = {str(frame): i for i, frame in enumerate(all_frames)}
    candidate_frames = np.array([lookup[str(frame)] for frame in frame_ids], dtype=int)
    proposed_ranking, baseline_ranking = RiskRanking(correct, proposed), RiskRanking(correct, baseline)
    rng, deltas = np.random.default_rng(seed), []
    for _ in range(n_resamples):
        draws = rng.integers(0, len(all_frames), size=len(all_frames))
        multiplicities = np.bincount(draws, minlength=len(all_frames))[candidate_frames]
        difference = proposed_ranking.risk(coverage, multiplicities) - baseline_ranking.risk(coverage, multiplicities)
        if np.isfinite(difference):
            deltas.append(difference)
    delta = proposed_ranking.risk(coverage) - baseline_ranking.risk(coverage)
    lower, upper = np.quantile(deltas, [.025, .975]) if deltas else [np.nan, np.nan]
    return {"delta": delta, "delta_percentage_points": 100 * delta,
            "ci95_lower": lower, "ci95_upper": upper, "ci95_percentage_points": [100 * lower, 100 * upper],
            "n_resamples": n_resamples, "valid_resamples": len(deltas), "seed": seed,
            "success": bool(np.isfinite(upper) and upper < 0)}
