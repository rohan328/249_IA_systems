"""Profile the post-hoc monitor's per-frame CPU cost on real locked-test KITTI frames.

Uses the frozen VoxelNeXt monitor bundle (artifacts/kitti/voxelnext/fitted/models.joblib) and the
registered post-NMS candidates (score >= 0.01, the full master set the monitor must score). For
each sampled test frame and condition it times, separately: in-box point counting on the corrupted
cloud, feature assembly, the expected-support forest, and the logistic monitor. Detector inference
is not re-run here. Run from the repository root:

    python paper/scripts/profile_monitor.py --frames 200
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from sparse_trust.corruption import corrupt  # noqa: E402
from sparse_trust.data import KittiFrames  # noqa: E402
from sparse_trust.features import add_relative_support, extract_features  # noqa: E402
from sparse_trust.utils import read_json  # noqa: E402

warnings.filterwarnings("ignore")


def main() -> None:
    cli = argparse.ArgumentParser()
    cli.add_argument("--frames", type=int, default=200)
    cli.add_argument("--repeats", type=int, default=3)
    args = cli.parse_args()
    rng = np.random.default_rng(249)
    test = [x.strip() for x in (ROOT / "splits/test.txt").read_text().split() if x.strip()]
    frames = sorted(rng.choice(test, size=args.frames, replace=False).tolist())
    bundle = joblib.load(ROOT / "artifacts/kitti/voxelnext/fitted/models.joblib")
    model = bundle["models"][("clean", "proposed")]
    columns = bundle["feature_sets"]["proposed"]
    sensor = read_json(ROOT / "artifacts/kitti/sensor.json")
    centers, median = np.array(sensor["centers_radians"]), sensor["clean_training_median_points"]
    cols = ["frame_id", "condition", "score", *[f"box_{i}" for i in range(7)]]
    cand = pd.read_csv(ROOT / "artifacts/kitti_ap_corrected/voxelnext/results/scored_candidates.csv.gz",
                       usecols=cols, dtype={"frame_id": str})
    cand = cand[cand.frame_id.isin(frames)]
    data = KittiFrames(ROOT / "data/kitti")
    rows = []
    for cond in ["clean", "lines_16"]:
        for frame in frames:
            c = cand[(cand.frame_id == frame) & (cand.condition == cond)]
            if c.empty:
                continue
            cloud, _ = corrupt(data.points(frame), frame, cond, centers)
            boxes, scores = c[[f"box_{i}" for i in range(7)]].to_numpy(), c.score.to_numpy()
            best = {}
            for _ in range(args.repeats):
                t0 = time.perf_counter()
                feats = extract_features(cloud, boxes, scores, median)       # point counting + features
                t1 = time.perf_counter()
                table = pd.DataFrame(feats)
                t2 = time.perf_counter()
                table = add_relative_support(table, bundle["expected"], bundle["scale"])  # two forests
                t3 = time.perf_counter()
                model.predict_proba(table[columns])                          # logistic monitor
                t4 = time.perf_counter()
                for k, v in {"count_features": t1 - t0, "dataframe": t2 - t1, "support_forest": t3 - t2,
                             "logistic": t4 - t3, "total": t4 - t0}.items():
                    best[k] = min(best.get(k, np.inf), v)
            rows.append({"condition": cond, "frame": frame, "boxes": len(c), "points": len(cloud),
                         **{k: 1000 * v for k, v in best.items()}})
    df = pd.DataFrame(rows)
    summary = df.groupby("condition").agg(frames=("frame", "count"), boxes_mean=("boxes", "mean"),
                                          points_mean=("points", "mean"),
                                          **{f"{k}_ms_mean": (k, "mean") for k in
                                             ["count_features", "dataframe", "support_forest", "logistic", "total"]},
                                          total_ms_p95=("total", lambda x: np.percentile(x, 95)))
    print(summary.round(2).T.to_string())
    out = ROOT / "paper/data"
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "monitor_profile_frames.csv", index=False)
    summary.to_csv(out / "monitor_profile_summary.csv")
    size = (ROOT / "artifacts/kitti/voxelnext/fitted/models.joblib").stat().st_size
    nodes = sum(t.tree_.node_count for t in bundle["expected"].estimators_)
    meta = {"cpu": platform.processor(), "platform": platform.platform(), "python": platform.python_version(),
            "frames": args.frames, "repeats_min_of": args.repeats, "bundle_bytes": size,
            "expected_forest_nodes": int(nodes), "logistic_coefficients": int(model[-1].coef_.size + 1)}
    (out / "monitor_profile_meta.json").write_text(json.dumps(meta, indent=2))
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
