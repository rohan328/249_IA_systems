"""Train-only fitting, clean-calibration threshold freezing, and locked final evaluation."""

from __future__ import annotations

import csv
import gzip
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from .features import add_relative_support
from .metrics import RiskRanking, frozen_threshold, paired_bootstrap, quality_metrics
from .monitors import REGIMES, fit_bundle, score_bundle
from .official import official_ap, rematched_object_recall
from .utils import manifest, read_json, sha256, stable_seed, write_json


def load_table(path: Path) -> pd.DataFrame:
    """Protect identifiers and boolean semantics when round-tripping CSV."""
    table = pd.read_csv(path, dtype={"frame_id": str, "candidate_id": str, "matched_gt_id": str})
    if table.candidate_id.duplicated().any():
        raise ValueError("Candidate IDs must be unique")
    if not pd.api.types.is_bool_dtype(table.ignored):
        values = table.ignored.astype(str).str.lower()
        if not set(values) <= {"true", "false", "0", "1"}:
            raise ValueError("Invalid ignore flags")
        table["ignored"] = values.isin(["true", "1"])
    if not set(table.correct) <= {0, 1}:
        raise ValueError("Correctness labels must be binary")
    partition_counts = table.groupby("frame_id").split.nunique()
    if (partition_counts > 1).any():
        raise ValueError("Versions of the same frame span different partitions")
    return table


def fit_experiment(collection: Path, output: Path, seed: int = 249, xgboost: bool = False) -> None:
    """Fit on score>=.01 candidates; clean calibration selects hyperparameters and thresholds."""
    if (output / "models.joblib").exists():
        raise FileExistsError("Fitted experiment exists; choose a fresh directory to preserve its registration")
    table = load_table(collection / "candidates.csv.gz")
    training = table[table.split == "monitor_train"]
    calibration = table[table.split == "calibration"]
    bundle = fit_bundle(training, calibration, seed, xgboost)
    thresholds = {}
    for regime in REGIMES:
        clean = calibration[(calibration.condition == "clean") & (~calibration.ignored)]
        _, quality = score_bundle(bundle, clean, regime)
        for score_min in [.05, .10]:
            eligible = clean.score.to_numpy() >= score_min
            for name, q in quality.items():
                cutoff = frozen_threshold(q[eligible], .8)
                thresholds[f"{regime}|{score_min:.2f}|{name}"] = cutoff
    output.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, output / "models.joblib")
    write_json(output / "thresholds.json", thresholds)
    write_json(output / "selection.json", bundle["selection"])
    write_json(output / "support_fit.json", bundle["support_record"])
    write_json(output / "fit_manifest.json", manifest(seed=seed,
        collection_sha256=sha256(collection / "candidates.csv.gz"),
        collection_manifest_sha256=sha256(collection / "manifest.json"),
        models_sha256=sha256(output / "models.joblib"), thresholds_sha256=sha256(output / "thresholds.json"),
        train_frame_ids=sorted(training.frame_id.unique()), calibration_frame_ids=sorted(calibration.frame_id.unique()),
        primary_method="proposed", primary_regime="clean", primary_condition="lines_32", primary_score_min=.05,
        bootstrap_resamples=1000, success_rule="Both native and LMD-lite paired CI upper bounds < 0"))
    print(f"Fitted all baselines, 4 training regimes, and ablations: {output}", flush=True)


def evaluate_experiment(collection: Path, fitted: Path, output: Path, bootstrap: int = 1000, seed: int = 249) -> None:
    """Open final test exactly once per output. A failed run leaves an auditable lock."""
    run_manifest = read_json(collection / "manifest.json")
    data_kind = run_manifest["data_kind"]
    if data_kind == "KITTI" and bootstrap != 1000:
        raise ValueError("The registered real-data protocol requires exactly 1000 bootstrap resamples")
    fit_manifest = read_json(fitted / "fit_manifest.json")
    for filename, key in [("models.joblib", "models_sha256"), ("thresholds.json", "thresholds_sha256")]:
        if sha256(fitted / filename) != fit_manifest[key]:
            raise ValueError(f"Fitted {filename} changed after registration")
    if sha256(collection / "candidates.csv.gz") != fit_manifest["collection_sha256"]:
        raise ValueError("Candidate table changed after monitor fitting")
    table = load_table(collection / "candidates.csv.gz")
    test = table[table.split == "test"].copy()
    all_frame_records = [frame for frame in read_json(collection / "frames.json") if frame["split"] == "test"]
    if set(test.frame_id) & set(fit_manifest["train_frame_ids"] + fit_manifest["calibration_frame_ids"]):
        raise ValueError("Final-test leakage")
    if data_kind == "KITTI":
        # Fail before locking, with an actionable import error if CUDA evaluator is absent.
        from pcdet.datasets.kitti.kitti_object_eval_python.eval import get_official_eval_result
    output.mkdir(parents=True, exist_ok=True)
    lock = output / "FINAL_TEST_LOCK.json"
    with lock.open("x") as stream:
        import json
        json.dump(manifest(models_sha256=sha256(fitted / "models.joblib"), data_kind=data_kind,
                           collection_sha256=sha256(collection / "candidates.csv.gz"), status="started"), stream, indent=2)
    bundle = joblib.load(fitted / "models.joblib")
    thresholds = read_json(fitted / "thresholds.json")
    metric_rows, operational_rows, primary_rows, scored_rows, detector_rows = [], [], [], [], []
    curve_path = output / "risk_coverage.csv.gz"
    with gzip.open(curve_path, "wt", newline="") as stream:
        csv.writer(stream).writerow(["detector", "regime", "condition", "score_min", "method", "coverage", "risk"])
    for condition in sorted(set(frame["condition"] for frame in all_frame_records)):
        frames = [frame for frame in all_frame_records if frame["condition"] == condition]
        frame_ids = sorted(frame["frame_id"] for frame in frames)
        n_gt = sum(frame["eligible_gt"] for frame in frames)
        condition_table = test[test.condition == condition].copy()
        # A completely empty condition has valid zero recall and AP but undefined selective risk.
        if not len(condition_table):
            raise ValueError(f"No emitted candidates at all in {condition}; selective ranking is undefined")
        augmented, _ = score_bundle(bundle, condition_table, "clean")
        # Monotone calibration and repeated regimes often retain identical box sets.
        # Cache official AP by exact native candidate IDs to avoid repeating GPU AP.
        ap_cache = {}

        def cached_ap(candidates):
            key = tuple(sorted(candidates.candidate_id))
            if key not in ap_cache:
                ap_cache[key] = official_ap(candidates, frames, data_kind)
                ap_cache[key]["rematched_object_recall"] = rematched_object_recall(candidates, frames)
            return ap_cache[key]

        for score_min in [.01, .05, .10]:
            native_subset = condition_table[condition_table.score >= score_min]
            labelled = native_subset[~native_subset.ignored]
            native_ap = cached_ap(native_subset)
            write_json(output / "official_ap" / f"{condition}_score{score_min:.2f}_native.json", native_ap)
            detector_rows.append({"detector": run_manifest["detector"], "condition": condition, "score_min": score_min,
                "candidate_count": len(native_subset), "nonignored_count": len(labelled), "eligible_gt": n_gt,
                "incorrect_prevalence": 1 - labelled.correct.mean() if len(labelled) else None,
                "recall": labelled.correct.sum() / n_gt if n_gt else None, "false_negatives": int(n_gt - labelled.correct.sum()),
                "ap3d_easy_r40": native_ap.get("Car_3d/easy_R40"), "ap3d_moderate_r40": native_ap.get("Car_3d/moderate_R40"),
                "ap3d_hard_r40": native_ap.get("Car_3d/hard_R40"), "ap_status": native_ap["status"]})

        for regime in REGIMES:
            _, quality = score_bundle(bundle, condition_table, regime)
            for name, q in quality.items():
                augmented[f"q__{regime}__{name}"] = q
            for score_min in [.05, .10]:
                mask = (condition_table.score.to_numpy() >= score_min) & (~condition_table.ignored.to_numpy())
                selected = condition_table.loc[mask]
                y = selected.correct.to_numpy()
                raw_subset = condition_table[condition_table.score >= score_min]
                detector_ap = cached_ap(raw_subset) if regime == "clean" else None
                if detector_ap is not None:
                    write_json(output / "official_ap" / f"{condition}_score{score_min:.2f}_native.json", detector_ap)
                for name, q_all in quality.items():
                    q = q_all[mask]
                    metrics = quality_metrics(y, q)
                    # These transforms are strictly monotone mathematically. Evaluate ranking
                    # using native scores to avoid finite-precision sigmoid saturation ties.
                    ranking_q = selected.score.to_numpy() if name in ["temperature", "platt"] else q
                    ranking_metrics = quality_metrics(y, ranking_q)
                    for key in ["risk60", "risk80", "risk90", "aurc", "error_auroc", "error_auprc"]:
                        metrics[key] = ranking_metrics[key]
                    common = {"detector": run_manifest["detector"], "regime": regime, "condition": condition,
                              "score_min": score_min, "method": name, "eligible_gt": n_gt,
                              "recall": float(y.sum() / n_gt) if n_gt else None,
                              "false_negatives": int(n_gt - y.sum()), "ignored_count": int(raw_subset.ignored.sum()),
                              "master_candidate_count": len(condition_table), "data_kind": data_kind}
                    if detector_ap is not None:
                        common.update({"native_ap3d_easy_r40": detector_ap.get("Car_3d/easy_R40"),
                                       "native_ap3d_moderate_r40": detector_ap.get("Car_3d/moderate_R40"),
                                       "native_ap3d_hard_r40": detector_ap.get("Car_3d/hard_R40")})
                    metric_rows.append({**common, **metrics})
                    coverage, risks = RiskRanking(y, ranking_q).curve()
                    # Exact full curve is retained, not downsampled.
                    with gzip.open(curve_path, "at", newline="") as stream:
                        writer = csv.writer(stream)
                        prefix = [common[k] for k in ["detector", "regime", "condition", "score_min", "method"]]
                        writer.writerows([*prefix, c, risk] for c, risk in zip(coverage, risks))
                    cutoff = thresholds[f"{regime}|{score_min:.2f}|{name}"]
                    operational_mask = (q_all >= cutoff) & (condition_table.score.to_numpy() >= score_min)
                    accepted = condition_table.loc[operational_mask]
                    scored_accepted = accepted[~accepted.ignored]
                    ap = cached_ap(accepted)
                    ap_file = f"{condition}_{regime}_{name}_score{score_min:.2f}.json"
                    write_json(output / "official_ap" / ap_file, ap)
                    operational_rows.append({**common, "threshold": cutoff, "accepted_count": len(scored_accepted),
                        "coverage": len(scored_accepted) / len(selected) if len(selected) else None,
                        "accepted_risk": float(1 - scored_accepted.correct.mean()) if len(scored_accepted) else None,
                        "accepted_recall": float(scored_accepted.correct.sum() / n_gt) if n_gt else None,
                        "rematched_object_recall": ap["rematched_object_recall"],
                        "ap_status": ap["status"], "ap3d_easy_r40": ap.get("Car_3d/easy_R40"),
                        "ap3d_moderate_r40": ap.get("Car_3d/moderate_R40"), "ap3d_hard_r40": ap.get("Car_3d/hard_R40")})
                if regime == "clean" and condition == "lines_32":
                    for baseline in ["native", "lmd_lite"]:
                        bootstrap_record = paired_bootstrap(selected.frame_id.to_numpy(), y,
                            quality["proposed"][mask], quality[baseline][mask], frame_ids, bootstrap,
                            stable_seed(run_manifest["detector"], score_min, seed=seed))
                        primary_rows.append({"detector": run_manifest["detector"], "baseline": baseline,
                                             "score_min": score_min, "condition": condition, **bootstrap_record})
        scored_rows.append(augmented)
        print(f"Evaluated {run_manifest['detector']} {condition}: all regimes and methods", flush=True)
    pd.DataFrame(metric_rows).to_csv(output / "metrics.csv", index=False)
    pd.DataFrame(operational_rows).to_csv(output / "operational_thresholds.csv", index=False)
    pd.DataFrame(primary_rows).to_csv(output / "primary_endpoint.csv", index=False)
    pd.DataFrame(detector_rows).to_csv(output / "detector_summary.csv", index=False)
    pd.concat(scored_rows).to_csv(output / "scored_candidates.csv.gz", index=False, compression="gzip")
    # Preserve all inference features for every partition, including ignored boxes.
    with gzip.open(output / "all_candidates_with_features.csv.gz", "wt", newline="") as stream:
        for start in range(0, len(table), 50000):
            block = add_relative_support(table.iloc[start:start + 50000], bundle["expected"], bundle["scale"])
            block.to_csv(stream, index=False, header=start == 0)
    primary = [row for row in primary_rows if row["score_min"] == .05]
    success = len(primary) == 2 and all(row["success"] for row in primary)
    write_json(output / "results_manifest.json", manifest(data_kind=data_kind, detector=run_manifest["detector"],
        test_frame_ids=sorted({frame["frame_id"] for frame in all_frame_records}),
        conditions=sorted({frame["condition"] for frame in all_frame_records}),
        primary_claim_supported=bool(success) if data_kind == "KITTI" else None,
        primary_claim_interpretation="Not a research result: synthetic validation" if data_kind != "KITTI" else
        ("Both paired confidence intervals exclude zero in the beneficial direction" if success else "Registered success criterion was not met"),
        bootstrap_resamples=bootstrap, fitted_models_sha256=sha256(fitted / "models.joblib"), status="completed"))
