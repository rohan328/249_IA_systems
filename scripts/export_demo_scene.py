"""Export real KITTI scans for the Three.js demo (demo/index.html).

For each frame the script writes demo/scene_<frame>.b64.txt (base64, since artifact
hosting serves text but not raw binary): one 8-byte record per point of the
clean scan within --radius metres, packed as int16 x, y, z in centimetres (LiDAR frame)
plus one uint8 ring id (frozen elevation centres, artifacts/kitti/sensor.json) and one
uint8 flag byte (bit 0: kept at 16 lines, bit 1: inside the clean hero box,
bit 2: inside the 16-line hero box). The 16-line scan is
exactly the subset with ring % 4 == 0, as in sparse_trust.corruption.corrupt.

It also writes demo/scene.json with the hero box, its recorded numbers and the other
VoxelNeXt detections above --min-score, all from the locked test results.

Usage (from the project root):
    python scripts/export_demo_scene.py --frames 001391:1 007012:3
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sparse_trust.corruption import assign_lines, corrupt  # noqa: E402
from sparse_trust.data import KittiFrames  # noqa: E402
from sparse_trust.utils import read_json  # noqa: E402


def in_box(points: np.ndarray, box: np.ndarray) -> np.ndarray:
    shifted = points[:, :3] - box[:3]
    c, s = np.cos(-box[6]), np.sin(-box[6])
    local_x = shifted[:, 0] * c - shifted[:, 1] * s
    local_y = shifted[:, 0] * s + shifted[:, 1] * c
    return (np.abs(local_x) <= box[3] / 2) & (np.abs(local_y) <= box[4] / 2) & (np.abs(shifted[:, 2]) <= box[5] / 2)


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--kitti", type=Path, default=Path("data/kitti"))
    cli.add_argument("--results", type=Path, default=Path("artifacts/kitti_ap_corrected/voxelnext/results"))
    cli.add_argument("--sensor", type=Path, default=Path("artifacts/kitti/sensor.json"))
    cli.add_argument("--frames", nargs="+", required=True, help="frame_id:gt_id pairs")
    cli.add_argument("--output", type=Path, default=Path("demo"))
    cli.add_argument("--radius", type=float, default=45.0)
    cli.add_argument("--min-score", type=float, default=0.5)
    args = cli.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    centers = np.array(read_json(args.sensor)["centers_radians"])
    cols = ["frame_id", "condition", "score", "correct", "matched_gt_id", "point_count", "relative_support",
            "q__clean__proposed", *[f"box_{i}" for i in range(7)]]
    table = pd.read_csv(args.results / "scored_candidates.csv.gz", usecols=cols,
                        dtype={"frame_id": str, "matched_gt_id": str})
    dataset = KittiFrames(args.kitti)
    manifest = {}
    for frame, gt in (p.split(":") for p in args.frames):
        raw = dataset.points(frame)
        rows = table[(table.frame_id == frame) & table.condition.isin(["clean", "lines_16"])]
        hero = {c: rows[(rows.condition == c) & (rows.matched_gt_id == gt) & (rows.correct == 1)].iloc[0]
                for c in ["clean", "lines_16"]}
        hero_box = np.array([hero["clean"][f"box_{i}"] for i in range(7)])
        ring = assign_lines(raw, centers)
        kept = ring % 4 == 0
        sparse, _ = corrupt(raw, frame, "lines_16", centers)
        assert len(sparse) == kept.sum(), "16-line subset must match the registered corruption"
        inside = in_box(raw, hero_box)
        inside16 = in_box(raw, np.array([hero["lines_16"][f"box_{i}"] for i in range(7)]))
        near = np.linalg.norm(raw[:, :2], axis=1) <= args.radius
        pts = raw[near]
        record = np.zeros(len(pts), dtype=[("x", "<i2"), ("y", "<i2"), ("z", "<i2"), ("ring", "u1"), ("flag", "u1")])
        record["x"], record["y"], record["z"] = (np.round(pts[:, :3] * 100).astype(np.int16).T)
        record["ring"] = ring[near]
        record["flag"] = kept[near].astype(np.uint8) | (inside[near].astype(np.uint8) << 1) | (inside16[near].astype(np.uint8) << 2)
        (args.output / f"scene_{frame}.b64.txt").write_text(base64.b64encode(record.tobytes()).decode("ascii"))
        others = []
        for _, r in rows[rows.score >= args.min_score].iterrows():
            if r.matched_gt_id == gt and r.correct == 1:
                continue
            others.append({"condition": r.condition, "score": round(float(r.score), 3),
                           "box": [round(float(r[f"box_{i}"]), 3) for i in range(7)]})
        manifest[frame] = {
            "gt_id": gt, "points": int(len(pts)), "points_total": int(len(raw)), "points_16": int(kept.sum()),
            "hero": {c: {"score": round(float(h.score), 3), "point_count": int(h.point_count),
                         "residual": round(float(h.relative_support), 3), "q": round(float(h.q__clean__proposed), 4),
                         "box": [round(float(h[f"box_{i}"]), 3) for i in range(7)]} for c, h in hero.items()},
            "hero_in_box_clean_check": int(inside.sum()),
            "hero_in_box_16_check": int((inside16 & kept).sum()),
            "others": others,
        }
        print(frame, gt, "points", len(pts), "of", len(raw), "kept16", int(kept.sum()),
              "in-box clean", int(inside.sum()), "recorded", int(hero["clean"].point_count),
              "in-box 16", int((inside16 & kept).sum()), "recorded", int(hero["lines_16"].point_count))
    (args.output / "scene.json").write_text(json.dumps(manifest, indent=1))
    print("Written to", args.output)


if __name__ == "__main__":
    main()
