"""Clean-anchored expected support, constrained calibration, and logistic monitors."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit, logit
from sklearn.ensemble import RandomForestRegressor
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .features import EXPECTED_INPUT, add_relative_support, feature_sets
from .metrics import quality_metrics

REGIMES = {"clean": ("clean",),
           "corruption_aware": ("clean", "dropout_075", "dropout_050", "dropout_025", "lines_32", "lines_16"),
           "dropout_to_lines": ("dropout_075", "dropout_050", "dropout_025"),
           "lines_to_dropout": ("lines_32", "lines_16")}


@dataclass
class MonotoneCalibration:
    """Positive-slope Platt/temperature scaling cannot reverse native confidence order."""

    kind: str
    slope: float = 1.0
    intercept: float = 0.0

    def fit(self, scores, correct):
        x = logit(np.clip(np.asarray(scores), 1e-6, 1 - 1e-6))
        y = np.asarray(correct)

        def objective(parameters):
            slope = np.exp(parameters[0])
            intercept = 0 if self.kind == "temperature" else parameters[1]
            z = slope * x + intercept
            return np.mean(np.logaddexp(0, z) - y * z)

        result = minimize(objective, [0.] if self.kind == "temperature" else [0., 0.],
                          method="L-BFGS-B", bounds=[(-6, 6)] if self.kind == "temperature" else [(-6, 6), (-20, 20)])
        if not result.success:
            raise RuntimeError(f"Calibration optimizer failed: {result.message}")
        self.slope = float(np.exp(result.x[0]))
        self.intercept = 0. if self.kind == "temperature" else float(result.x[1])
        return self

    def predict(self, scores):
        # Avoid exactly saturated endpoints creating artificial numerical plateaus.
        return np.clip(expit(self.slope * logit(np.clip(scores, 1e-6, 1 - 1e-6)) + self.intercept), 1e-15, 1 - 1e-15)


def fit_expected_support(training: pd.DataFrame, seed: int = 249) -> tuple:
    """Use ONLY clean, correct, nonignored monitor-training detections."""
    clean = training[(training.condition == "clean") & (training.correct == 1) & (~training.ignored.astype(bool))]
    if len(clean) < 10 or clean.frame_id.nunique() < 3:
        raise ValueError("Expected support needs >=10 clean correct candidates from >=3 training frames")
    expectation = RandomForestRegressor(n_estimators=80, max_depth=6, min_samples_leaf=8, n_jobs=1,
                                        oob_score=True, bootstrap=True, random_state=seed)
    expectation.fit(clean[EXPECTED_INPUT], clean.log_point_count)
    # OOB residuals reduce in-sample shrinkage in the conditional residual scale.
    residual = np.abs(clean.log_point_count.to_numpy() - expectation.oob_prediction_)
    scale = RandomForestRegressor(n_estimators=60, max_depth=4, min_samples_leaf=12, n_jobs=1, random_state=seed + 1)
    scale.fit(clean[EXPECTED_INPUT], residual * np.sqrt(np.pi / 2))
    metadata = {"fit_candidates": len(clean), "fit_frames": sorted(clean.frame_id.unique().tolist()),
                "training_condition": "clean", "required_correct": 1,
                "features": EXPECTED_INPUT, "scale": "conditional OOB absolute residual times sqrt(pi/2), floored at 0.1"}
    return expectation, scale, metadata


def fit_bundle(training: pd.DataFrame, calibration: pd.DataFrame, seed: int = 249, include_xgboost: bool = False) -> dict:
    """Select LR capacity on clean calibration only; never consume final-test rows."""
    if set(training.frame_id) & set(calibration.frame_id):
        raise ValueError("Monitor-training/calibration frame leakage")
    if not set(training.split) <= {"monitor_train"} or not set(calibration.split) <= {"calibration"}:
        raise ValueError("Incorrect partitions supplied to fit_bundle")
    expectation, scale, support_record = fit_expected_support(training, seed)
    train = add_relative_support(training, expectation, scale)
    cal = add_relative_support(calibration[calibration.condition == "clean"], expectation, scale)
    cal = cal[~cal.ignored.astype(bool)]
    if len(np.unique(cal.correct)) != 2:
        raise ValueError("Clean calibration needs both correct and incorrect predictions")
    bundle = {"expected": expectation, "scale": scale, "support_record": support_record,
              "models": {}, "calibrators": {}, "selection": [], "seed": seed, "feature_sets": feature_sets()}
    for kind in ["temperature", "platt"]:
        bundle["calibrators"][kind] = MonotoneCalibration(kind).fit(cal.score, cal.correct)
    bundle["calibrators"]["isotonic"] = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(cal.score, cal.correct)
    for regime, conditions in REGIMES.items():
        subset = train[train.condition.isin(conditions) & (~train.ignored.astype(bool))]
        if subset.correct.nunique() != 2:
            raise ValueError(f"Both labels are required in regime {regime}")
        for name, columns in feature_sets().items():
            best, best_key = None, (np.inf, np.inf)
            for strength in [.01, .1, 1., 10.]:
                model = make_pipeline(StandardScaler(), LogisticRegression(C=strength, max_iter=3000, random_state=seed))
                model.fit(subset[columns], subset.correct)
                q = model.predict_proba(cal[columns])[:, 1]
                metrics = quality_metrics(cal.correct, q)
                key = (metrics["aurc"], metrics["brier"])
                if key < best_key:
                    best, best_key = model, key
                    chosen = strength
            bundle["models"][(regime, name)] = best
            bundle["selection"].append({"regime": regime, "method": name, "C": chosen,
                                         "calibration_aurc": best_key[0], "calibration_brier": best_key[1],
                                         "train_candidates": len(subset), "train_conditions": list(conditions)})
        if include_xgboost:
            from xgboost import XGBClassifier
            columns = feature_sets()["proposed"]
            model = XGBClassifier(n_estimators=150, max_depth=3, learning_rate=.05, subsample=1,
                                  colsample_bytree=1, random_state=seed, n_jobs=1, eval_metric="logloss")
            model.fit(subset[columns], subset.correct)
            bundle["models"][(regime, "xgboost_capacity")] = model
            bundle["feature_sets"]["xgboost_capacity"] = columns
    return bundle


def score_bundle(bundle: dict, table: pd.DataFrame, regime: str) -> tuple[pd.DataFrame, dict]:
    """Inference uses candidate features only; labels are never passed to any model."""
    augmented = add_relative_support(table, bundle["expected"], bundle["scale"])
    scores = {"native": augmented.score.to_numpy()}
    for name, calibrator in bundle["calibrators"].items():
        scores[name] = np.asarray(calibrator.predict(augmented.score))
    for (model_regime, name), model in bundle["models"].items():
        if model_regime == regime:
            scores[name] = model.predict_proba(augmented[bundle["feature_sets"][name]])[:, 1]
    return augmented, scores
