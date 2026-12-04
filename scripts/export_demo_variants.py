"""EXPLORATORY: per-box scores of the anchoring variants for the extended demo.

Refits the three VoxelNeXt variants of scripts/exploratory_anchoring.py (clean_anchor,
mixed_anchor, mixed_anchor_mixed) with the same code and seed, then, on the locked
16-line test candidates (score >= 0.05, not ignored), compares every method at the
operating point coverage = share of correct boxes:

  native               detector confidence
  lmd_lite             registered LMD-lite, monitor trained on clean frames
  lmd_lite_mixed       registered LMD-lite, monitor trained on all six conditions
  proposed             registered clean-anchored monitor
  mixed_anchor         density-aware expectation, monitor trained on clean frames
  mixed_anchor_mixed   density-aware expectation, monitor trained on all six conditions

For each method it records risk, correct boxes kept, and correct boxes lost or rescued
relative to native, and for the two demo cars their q, rank, acceptance and residual.
Writes demo/variants.json. Fitting uses only monitor-training and clean calibration
frames, as in the anchoring script.

Usage (from the project root):
    python scripts/export_demo_variants.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from exploratory_anchoring import fit_expectation, fit_monitor, load, with_residual  # noqa: E402
from sparse_trust.features import GEOMETRY  # noqa: E402
from sparse_trust.metrics import RiskRanking, paired_bootstrap, quality_metrics  # noqa: E402
from sparse_trust.utils import read_json, stable_seed  # noqa: E402

CARS = {"A": ("001391", "1"), "C": ("007012", "3")}
CONDITIONS = ("clean", "lines_16")


def main() -> None:
    collection = Path("artifacts/kitti/voxelnext/collection")
    results = Path("artifacts/kitti_ap_corrected/voxelnext/results")
    table = load(collection)
    train = table[table.split == "monitor_train"]
    cal = table[(table.split == "calibration") & (table.condition == "clean") & (~table.ignored)]
    test = table[(table.split == "test") & table.condition.isin(CONDITIONS)]
    scores, residuals = {}, {}
    for anchor, (inputs, all_conditions) in {"clean_anchor": (GEOMETRY, False),
                                             "mixed_anchor": (GEOMETRY + ["frame_support_ratio"], True)}.items():
        expectation, _ = fit_expectation(train, inputs, all_conditions)
        tr, ca, te = (with_residual(part, expectation, inputs) for part in (train, cal, test))
        residuals[anchor] = pd.Series(te.relative_support.to_numpy(), index=te.candidate_id.to_numpy())
        regimes = {"clean": ("clean",)}
        if anchor == "mixed_anchor":
            regimes["mixed"] = tuple(sorted(train.condition.unique()))
        for regime, conditions in regimes.items():
            name = anchor if regime == "clean" else "mixed_anchor_mixed"
            model, columns, _, _ = fit_monitor(tr, ca, conditions)
            scores[name] = pd.Series(model.predict_proba(te[columns])[:, 1], index=te.candidate_id.to_numpy())
            print("fitted", name, flush=True)
    stored = pd.read_csv(results / "scored_candidates.csv.gz", dtype={"candidate_id": str, "frame_id": str, "matched_gt_id": str},
                         usecols=["candidate_id", "frame_id", "condition", "matched_gt_id", "q__clean__native",
                                  "q__clean__lmd_lite", "q__corruption_aware__lmd_lite", "q__clean__proposed"]).set_index("candidate_id")
    out = {"status": "exploratory_not_registered", "detector": "voxelnext", "conditions": {}}
    for cond in CONDITIONS:
        sub = test[(test.condition == cond) & (test.score >= .05) & (~test.ignored)]
        ids = sub.candidate_id.to_numpy()
        y = sub.correct.to_numpy()
        methods = {"native": stored.loc[ids, "q__clean__native"].to_numpy(),
                   "lmd_lite": stored.loc[ids, "q__clean__lmd_lite"].to_numpy(),
                   "lmd_lite_mixed": stored.loc[ids, "q__corruption_aware__lmd_lite"].to_numpy(),
                   "proposed": stored.loc[ids, "q__clean__proposed"].to_numpy(),
                   "clean_anchor_refit": scores["clean_anchor"].loc[ids].to_numpy(),
                   "mixed_anchor": scores["mixed_anchor"].loc[ids].to_numpy(),
                   "mixed_anchor_mixed": scores["mixed_anchor_mixed"].loc[ids].to_numpy()}
        cf = float(y.mean())
        k = int(round(cf * len(y)))
        accepted = {}
        for name, q in methods.items():
            order = np.argsort(-q, kind="stable")
            mask = np.zeros(len(q), dtype=bool)
            mask[order[:k]] = True
            accepted[name] = mask
        native_kept = accepted["native"] & (y == 1)
        rows = {}
        for name, q in methods.items():
            kept = accepted[name] & (y == 1)
            rows[name] = {"risk": RiskRanking(y, q).risk(cf), "correct_kept": int(kept.sum()),
                          "wrong_accepted": int((accepted[name] & (y == 0)).sum()),
                          "lost_vs_native": int((native_kept & ~kept).sum()),
                          "rescued_vs_native": int((kept & ~native_kept).sum())}
        test_frames = [str(f) for f in read_json(results / "results_manifest.json")["test_frame_ids"]]
        # Same seeds as scripts/exploratory_anchoring.py, so shared intervals match its report exactly
        seed_names = {"proposed": "proposed (registered)", "clean_anchor_refit": "clean_anchor",
                      "mixed_anchor": "mixed_anchor", "mixed_anchor_mixed": "mixed_anchor_mixed",
                      "lmd_lite": "lmd_lite", "lmd_lite_mixed": "lmd_lite_mixed"}
        for name in rows:
            rows[name]["risk_minus_native_pp"] = 100 * (rows[name]["risk"] - rows["native"]["risk"])
            rows[name]["aurc"] = quality_metrics(y, methods[name])["aurc"]
            if name in seed_names:
                rec = paired_bootstrap(sub.frame_id.to_numpy(), y, methods[name], methods["native"], test_frames, 1000,
                                       stable_seed("voxelnext", cond, seed_names[name], "anchoring", seed=249), cf)
                rows[name]["ci95_pp"] = [100 * rec["ci95_lower"], 100 * rec["ci95_upper"]]
        cars = {}
        for car, (frame, gt) in CARS.items():
            hit = np.flatnonzero((sub.frame_id.to_numpy() == frame) & (stored.loc[ids, "matched_gt_id"].to_numpy() == gt) & (y == 1))
            if not len(hit):
                continue
            i = int(hit[0])
            car_row = {"candidate_id": ids[i], "score": float(sub.score.iloc[i]),
                       "residual_clean_anchor": float(residuals["clean_anchor"].loc[ids[i]]),
                       "residual_mixed_anchor": float(residuals["mixed_anchor"].loc[ids[i]]), "methods": {}}
            for name, q in methods.items():
                rank = int((q > q[i]).sum()) + 1
                car_row["methods"][name] = {"q": float(q[i]), "rank": rank, "accepted": bool(accepted[name][i])}
            cars[car] = car_row
        out["conditions"][cond] = {"candidates": int(len(y)), "correct_fraction": cf, "accepted": k,
                                   "methods": rows, "cars": cars}
        print(cond, json.dumps({n: (round(r["risk_minus_native_pp"], 2), [round(v, 2) for v in r.get("ci95_pp", [])], round(r["aurc"], 4), r["lost_vs_native"], r["rescued_vs_native"]) for n, r in rows.items()}))
        for car, c in cars.items():
            print(cond, car, round(c["residual_clean_anchor"], 2), round(c["residual_mixed_anchor"], 2),
                  {n: (round(m["q"], 3), m["rank"], m["accepted"]) for n, m in c["methods"].items()})
    Path("demo/variants.json").write_text(json.dumps(out, indent=1))
    print("Written demo/variants.json")


if __name__ == "__main__":
    main()
