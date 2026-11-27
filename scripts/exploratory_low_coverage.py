"""EXPLORATORY (not registered) low-coverage selective-risk analysis.

The registered endpoint (risk at 80% coverage) is uninformative on KITTI: 83-90% of
score>=0.05 candidates are incorrect, so every reasonable ranking rejects only errors
in its bottom 20% and all methods reach the oracle floor 1 - correct / (0.8 * N).
Differences between rankings can only appear in the high-confidence region where
correct boxes live. This script re-reads the frozen, already-scored final-test
candidates (no refitting, no new inference, no new labels) and reports:

* selective risk at low coverages (5/10/15/20%) and at the coverage equal to the
  correct-candidate fraction (where the oracle risk is exactly zero);
* the oracle risk at each coverage, for reference;
* paired frame-bootstrap intervals (1,000 resamples, coverage cut recomputed in every
  resample) for proposed minus native and proposed minus LMD-lite.

Outputs are written to <results-root>/exploratory and are labelled as exploratory.
They must not be reported as the registered primary claim.

Usage (from the project root):
    python scripts/exploratory_low_coverage.py --results-root artifacts/kitti_ap_corrected
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sparse_trust.metrics import RiskRanking, paired_bootstrap  # noqa: E402
from sparse_trust.reporting import markdown_table  # noqa: E402
from sparse_trust.utils import manifest, read_json, sha256, stable_seed, write_json  # noqa: E402

DETECTORS = ("voxelnext", "pointpillars")
COVERAGES = (0.05, 0.10, 0.15, 0.20)
METHODS = ("native", "platt", "confidence_range", "lmd_lite", "proposed", "no_global", "lmd_no_global")
BASELINES = ("native", "lmd_lite")


def oracle_risk(prevalence: float, coverage: float) -> float:
    """Lowest achievable accepted-error rate at a coverage, given the error prevalence."""
    return max(0.0, (prevalence - (1 - coverage)) / coverage) if prevalence > 1 - coverage else 0.0


def analyse(results: Path, detector: str, score_mins, regime: str, bootstrap: int, seed: int):
    run = read_json(results / "results_manifest.json")
    if run["detector"] != detector or run.get("data_kind") != "KITTI":
        raise ValueError(f"{results} is not a KITTI result set for {detector}")
    test_frames = [str(f) for f in run["test_frame_ids"]]
    columns = ["frame_id", "condition", "score", "correct", "ignored"] + [f"q__{regime}__{m}" for m in METHODS]
    table = pd.read_csv(results / "scored_candidates.csv.gz", usecols=columns, dtype={"frame_id": str})
    table["ignored"] = table.ignored.astype(str).str.lower().isin(["true", "1"])
    point_rows, interval_rows = [], []
    for condition in sorted(table.condition.unique()):
        for score_min in score_mins:
            subset = table[(table.condition == condition) & (table.score >= score_min) & (~table.ignored)]
            y = subset.correct.to_numpy()
            prevalence = 1 - y.mean()
            # Coverage at which a perfect ranking accepts exactly the correct boxes.
            coverages = list(COVERAGES) + [round(float(y.mean()), 6)]
            for method in METHODS:
                # Monotone transforms of the score: rank by native score (as the registered evaluator does).
                q = subset.score.to_numpy() if method == "platt" else subset[f"q__{regime}__{method}"].to_numpy()
                ranking = RiskRanking(y, q)
                for coverage in coverages:
                    point_rows.append({"detector": detector, "regime": regime, "condition": condition,
                                       "score_min": score_min, "method": method, "count": len(y),
                                       "error_prevalence": prevalence, "coverage": coverage,
                                       "coverage_is_correct_fraction": coverage == coverages[-1],
                                       "risk": ranking.risk(coverage),
                                       "oracle_risk": oracle_risk(prevalence, coverage)})
            proposed = subset[f"q__{regime}__proposed"].to_numpy()
            for baseline in BASELINES:
                other = subset[f"q__{regime}__{baseline}"].to_numpy()
                for coverage in coverages:
                    record = paired_bootstrap(subset.frame_id.to_numpy(), y, proposed, other, test_frames,
                                              bootstrap, stable_seed(detector, condition, score_min, coverage,
                                                                     baseline, "exploratory", seed=seed), coverage)
                    interval_rows.append({"detector": detector, "regime": regime, "condition": condition,
                                          "score_min": score_min, "baseline": baseline, "coverage": coverage,
                                          "coverage_is_correct_fraction": coverage == coverages[-1],
                                          "delta": record["delta"], "ci95_lower": record["ci95_lower"],
                                          "ci95_upper": record["ci95_upper"],
                                          "proposed_better": bool(record["ci95_upper"] < 0),
                                          "proposed_worse": bool(record["ci95_lower"] > 0),
                                          "valid_resamples": record["valid_resamples"], "seed": record["seed"]})
            print(f"{detector} {condition} score>={score_min}: done", flush=True)
    return pd.DataFrame(point_rows), pd.DataFrame(interval_rows)


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--results-root", type=Path, required=True, help="Folder holding <detector>/results")
    cli.add_argument("--regime", default="clean", help="Training regime to analyse (registered primary: clean)")
    cli.add_argument("--bootstrap", type=int, default=1000)
    cli.add_argument("--seed", type=int, default=249)
    args = cli.parse_args()
    output = args.results_root / "exploratory"
    output.mkdir(parents=True, exist_ok=True)
    points, intervals = [], []
    for detector in DETECTORS:
        p, i = analyse(args.results_root / detector / "results", detector, (0.05, 0.10), args.regime,
                       args.bootstrap, args.seed)
        points.append(p)
        intervals.append(i)
    points, intervals = pd.concat(points), pd.concat(intervals)
    points.to_csv(output / "low_coverage_risk.csv", index=False)
    intervals.to_csv(output / "low_coverage_intervals.csv", index=False)

    primary = intervals[np.isclose(intervals.score_min, .05)].copy()
    primary["coverage"] = primary.apply(
        lambda r: f"{r.coverage:.3f} (=correct fraction)" if r.coverage_is_correct_fraction else f"{r.coverage:.2f}", axis=1)
    primary["delta_pp"] = 100 * primary.delta
    primary["ci95_pp"] = primary.apply(lambda r: f"[{100 * r.ci95_lower:.2f}, {100 * r.ci95_upper:.2f}]", axis=1)
    verdict = np.where(primary.proposed_better, "proposed better",
                       np.where(primary.proposed_worse, "proposed worse", "no clear difference"))
    primary["verdict"] = verdict
    view = primary[["detector", "condition", "baseline", "coverage", "delta_pp", "ci95_pp", "verdict"]]
    risk_view = points[np.isclose(points.score_min, .05) & points.method.isin(["native", "lmd_lite", "proposed"]) &
                       np.isclose(points.coverage, .10)]
    risk_view = risk_view.pivot_table(index=["detector", "condition"], columns="method", values="risk").reset_index()
    oracle = points[np.isclose(points.score_min, .05) & np.isclose(points.coverage, .10) & (points.method == "native")]
    risk_view = risk_view.merge(oracle[["detector", "condition", "oracle_risk"]], on=["detector", "condition"])

    lines = [
        "# EXPLORATORY low-coverage selective risk (not the registered endpoint)", "",
        "**Status:** exploratory, defined after the locked test was opened. It reuses the frozen monitors, "
        "fixed candidate sets and labels. It does not change or replace the registered primary result, "
        "which did not meet its success criterion.", "",
        "**Why:** at score >= 0.05 between 83% and 90% of candidates are incorrect, so at 60/80/90% coverage "
        "every method already attains the oracle floor `1 - correct/(coverage*N)`. Ranking differences can "
        "only appear at coverages below the correct-candidate fraction (about 10-17%).", "",
        f"Regime: `{args.regime}` (monitors trained on clean frames). Paired frame bootstrap: "
        f"{args.bootstrap} resamples, coverage cut recomputed in each resample. Delta = proposed - baseline "
        "in percentage points of accepted-error rate; negative favours the proposed monitor. "
        "No multiplicity correction is applied across the many cells below.", "",
        "## Accepted-error rate at 10% coverage (score >= 0.05)", "", markdown_table(risk_view), "",
        "## Paired intervals (score >= 0.05)", "", markdown_table(view), "",
        "The 0.10 score-floor sensitivity rows are in `low_coverage_intervals.csv`.",
    ]
    (output / "exploratory_report.md").write_text("\n".join(lines) + "\n")
    write_json(output / "exploratory_manifest.json", manifest(
        status="exploratory_not_registered", regime=args.regime, coverages=list(COVERAGES) + ["correct_fraction"],
        bootstrap_resamples=args.bootstrap, seed=args.seed,
        inputs={d: sha256(args.results_root / d / "results" / "scored_candidates.csv.gz") for d in DETECTORS}))
    print(f"Exploratory analysis written to {output}")


if __name__ == "__main__":
    main()
