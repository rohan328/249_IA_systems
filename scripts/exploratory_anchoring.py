"""EXPLORATORY (not registered) shift-aware anchoring check.

The registered monitor fits its expected-support model on clean, correct boxes only.
Under sparse input every box loses points, so correct sparse boxes get residuals in
the range of clean false positives and the monitor rejects them. This script tests a
lightweight fix: fit the expectation on correct boxes from ALL densities in the
monitor-training split, with the frame's point ratio as an extra input, so that the
residual measures support relative to what a correct box would have *in that frame*.

Variants (all logistic regression on the LMD-lite features + residual + interactions,
C chosen by AURC on clean calibration, exactly as in the registered pipeline):
  clean_anchor        expectation on clean correct boxes; monitor trained on clean
                      frames (re-fit of the registered "proposed" monitor)
  mixed_anchor        expectation on correct boxes of all densities + frame ratio;
                      monitor trained on clean frames
  mixed_anchor_mixed  same expectation; monitor trained on all training conditions

Native confidence and the registered LMD-lite and proposed scores are read from the
locked results for reference. Only monitor-training and calibration frames are used
for fitting; the test frames are scored once. Results are written to
<results-root>/exploratory/anchoring and must be reported as exploratory.

Usage (from the project root):
    python scripts/exploratory_anchoring.py --collection-root artifacts/kitti \
        --results-root artifacts/kitti_ap_corrected
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sparse_trust.features import BASIC, GEOMETRY  # noqa: E402
from sparse_trust.metrics import RiskRanking, paired_bootstrap, quality_metrics  # noqa: E402
from sparse_trust.reporting import markdown_table  # noqa: E402
from sparse_trust.utils import manifest, read_json, sha256, stable_seed, write_json  # noqa: E402

DETECTORS = ("voxelnext", "pointpillars")
SEED = 249
COLUMNS = ["candidate_id", "frame_id", "split", "condition", "score", "correct", "ignored", *BASIC]
COLUMNS = list(dict.fromkeys(COLUMNS))


def load(collection: Path) -> pd.DataFrame:
    table = pd.read_csv(collection / "candidates.csv.gz", usecols=COLUMNS,
                        dtype={"frame_id": str, "candidate_id": str})
    table["ignored"] = table.ignored.astype(str).str.lower().isin(["true", "1"])
    return table


def fit_expectation(train: pd.DataFrame, inputs: list[str], all_conditions: bool) -> RandomForestRegressor:
    rows = train[(train.correct == 1) & (~train.ignored)]
    if not all_conditions:
        rows = rows[rows.condition == "clean"]
    model = RandomForestRegressor(n_estimators=80, max_depth=6, min_samples_leaf=8, n_jobs=1, random_state=SEED)
    return model.fit(rows[inputs], rows.log_point_count), len(rows)


def with_residual(table: pd.DataFrame, expectation, inputs: list[str]) -> pd.DataFrame:
    table = table.copy()
    residual = table.log_point_count.to_numpy() - expectation.predict(table[inputs])
    table["relative_support"] = residual
    table["score_x_support"] = table.score * residual
    table["range_x_support"] = table["range"] * residual
    return table


def fit_monitor(train: pd.DataFrame, cal: pd.DataFrame, conditions) -> tuple:
    columns = BASIC + ["relative_support", "score_x_support", "range_x_support"]
    subset = train[train.condition.isin(conditions) & (~train.ignored)]
    best, best_key, chosen = None, (np.inf, np.inf), None
    for strength in [.01, .1, 1., 10.]:
        model = make_pipeline(StandardScaler(), LogisticRegression(C=strength, max_iter=3000, random_state=SEED))
        model.fit(subset[columns], subset.correct)
        metrics = quality_metrics(cal.correct, model.predict_proba(cal[columns])[:, 1])
        key = (metrics["aurc"], metrics["brier"])
        if key < best_key:
            best, best_key, chosen = model, key, strength
    return best, columns, chosen, len(subset)


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--collection-root", type=Path, required=True)
    cli.add_argument("--results-root", type=Path, required=True)
    cli.add_argument("--bootstrap", type=int, default=1000)
    args = cli.parse_args()
    output = args.results_root / "exploratory" / "anchoring"
    output.mkdir(parents=True, exist_ok=True)
    metric_rows, interval_rows, residual_rows, fit_rows = [], [], [], []
    for detector in DETECTORS:
        table = load(args.collection_root / detector / "collection")
        train = table[table.split == "monitor_train"]
        cal_all = table[(table.split == "calibration") & (table.condition == "clean") & (~table.ignored)]
        test = table[table.split == "test"]
        anchors = {"clean_anchor": (GEOMETRY, False), "mixed_anchor": (GEOMETRY + ["frame_support_ratio"], True)}
        scores = {}
        for anchor, (inputs, all_conditions) in anchors.items():
            expectation, n_fit = fit_expectation(train, inputs, all_conditions)
            tr, cal, te = (with_residual(part, expectation, inputs) for part in (train, cal_all, test))
            for cond in sorted(te.condition.unique()):
                r = te[(te.condition == cond) & (te.correct == 1) & (~te.ignored) & (te.score >= .05)]
                w = te[(te.condition == cond) & (te.correct == 0) & (~te.ignored) & (te.score >= .05)]
                residual_rows.append({"detector": detector, "anchor": anchor, "condition": cond,
                                      "correct_mean_residual": r.relative_support.mean(),
                                      "incorrect_mean_residual": w.relative_support.mean()})
            regimes = {"clean": ("clean",)}
            if anchor == "mixed_anchor":
                regimes["mixed"] = tuple(sorted(train.condition.unique()))
            for regime, conditions in regimes.items():
                name = anchor if regime == "clean" else "mixed_anchor_mixed"
                model, columns, chosen, n_train = fit_monitor(tr, cal, conditions)
                scores[name] = pd.Series(model.predict_proba(te[columns])[:, 1], index=te.candidate_id.to_numpy())
                fit_rows.append({"detector": detector, "variant": name, "expectation_inputs": "+".join(inputs),
                                 "expectation_fit_boxes": n_fit, "monitor_train_conditions": "+".join(conditions),
                                 "monitor_train_boxes": n_train, "C": chosen})
            print(f"{detector}: fitted {anchor}", flush=True)
        stored_cols = ["candidate_id", "q__clean__native", "q__clean__lmd_lite", "q__clean__proposed"]
        stored = pd.read_csv(args.results_root / detector / "results" / "scored_candidates.csv.gz",
                             usecols=stored_cols, dtype={"candidate_id": str}).set_index("candidate_id")
        test_frames = [str(f) for f in read_json(args.results_root / detector / "results" / "results_manifest.json")["test_frame_ids"]]
        for cond in sorted(test.condition.unique()):
            sub = test[(test.condition == cond) & (test.score >= .05) & (~test.ignored)]
            y = sub.correct.to_numpy()
            ids = sub.candidate_id.to_numpy()
            methods = {"native": stored.loc[ids, "q__clean__native"].to_numpy(),
                       "lmd_lite (registered)": stored.loc[ids, "q__clean__lmd_lite"].to_numpy(),
                       "proposed (registered)": stored.loc[ids, "q__clean__proposed"].to_numpy(),
                       **{k: v.loc[ids].to_numpy() for k, v in scores.items()}}
            cf = float(y.mean())
            for name, q in methods.items():
                m = quality_metrics(y, q)
                metric_rows.append({"detector": detector, "condition": cond, "method": name, "count": len(y),
                                    "aurc": m["aurc"], "error_auroc": m["error_auroc"],
                                    "risk_at_correct_fraction": RiskRanking(y, q).risk(cf), "correct_fraction": cf})
            for name in ["proposed (registered)", *scores]:
                rec = paired_bootstrap(sub.frame_id.to_numpy(), y, methods[name], methods["native"], test_frames,
                                       args.bootstrap, stable_seed(detector, cond, name, "anchoring", seed=SEED), cf)
                interval_rows.append({"detector": detector, "condition": cond, "method": name, "baseline": "native",
                                      "coverage": cf, "delta_pp": 100 * rec["delta"],
                                      "ci95_lower_pp": 100 * rec["ci95_lower"], "ci95_upper_pp": 100 * rec["ci95_upper"]})
            print(f"{detector} {cond}: evaluated", flush=True)
    metrics, intervals = pd.DataFrame(metric_rows), pd.DataFrame(interval_rows)
    residuals, fits = pd.DataFrame(residual_rows), pd.DataFrame(fit_rows)
    for frame, name in [(metrics, "metrics"), (intervals, "intervals"), (residuals, "residual_shift"), (fits, "fits")]:
        frame.to_csv(output / f"{name}.csv", index=False)
    aurc = metrics.pivot_table(index=["detector", "condition"], columns="method", values="aurc").reset_index()
    view = intervals.copy()
    view["ci95_pp"] = view.apply(lambda r: f"[{r.ci95_lower_pp:.2f}, {r.ci95_upper_pp:.2f}]", axis=1)
    lines = ["# EXPLORATORY shift-aware anchoring check (not the registered endpoint)", "",
             "Defined after the locked test was opened, at the course instructor's suggestion. "
             "Fitting uses only monitor-training and clean calibration frames; test frames are scored once. "
             "Score >= 0.05, non-ignored candidates. No multiplicity correction.", "",
             "## Mean relative support of correct and incorrect boxes", "", markdown_table(residuals), "",
             "## AURC by method (lower is better)", "", markdown_table(aurc), "",
             "## Risk at coverage = share of correct boxes, minus native (pp; negative favours the method)", "",
             markdown_table(view[["detector", "condition", "method", "delta_pp", "ci95_pp"]]), "",
             "## Fitted variants", "", markdown_table(fits)]
    (output / "anchoring_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_json(output / "anchoring_manifest.json", manifest(status="exploratory_not_registered", seed=SEED,
               bootstrap_resamples=args.bootstrap,
               inputs={d: sha256(args.collection_root / d / "collection" / "candidates.csv.gz") for d in DETECTORS}))
    print(f"Written to {output}")


if __name__ == "__main__":
    main()
