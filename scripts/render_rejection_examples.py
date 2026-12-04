"""Render bird's-eye views of correct cars that the clean-anchored monitor rejects at 16 lines.

For each (frame, ground-truth id) the script reads the raw KITTI scan, applies the
registered clean and lines_16 transformations (frozen elevation centres from
artifacts/kitti/sensor.json), and draws the points around the detected box together
with the box itself. Box geometry, scores and residuals come from the locked
VoxelNeXt test results.

Usage (from the project root):
    python scripts/render_rejection_examples.py --kitti data/kitti --frames 001391:1 005136:3
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sparse_trust.corruption import corrupt  # noqa: E402
from sparse_trust.data import KittiFrames  # noqa: E402
from sparse_trust.geometry import corners_bev  # noqa: E402
from sparse_trust.utils import read_json  # noqa: E402

PAPER, INK, SOFT, ACCENT, WARM, POINT = "#F7F6F2", "#14213D", "#4A5568", "#2F6FEB", "#C8611E", "#5B6475"


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--kitti", type=Path, default=Path("data/kitti"))
    cli.add_argument("--results", type=Path, default=Path("artifacts/kitti_ap_corrected/voxelnext/results"))
    cli.add_argument("--sensor", type=Path, default=Path("artifacts/kitti/sensor.json"))
    cli.add_argument("--frames", nargs="+", required=True, help="frame_id:gt_id pairs")
    cli.add_argument("--output", type=Path, default=Path("artifacts/kitti_ap_corrected/exploratory/examples"))
    cli.add_argument("--figure-name", default="rejection_examples.png", help="file name of the combined figure")
    cli.add_argument("--figure-title", default="Correct VoxelNeXt cars, bird's-eye view (4.5 m around the box)")
    cli.add_argument("--sparse-kept", action="store_true", help="draw the 16-line box in the 'kept' colour")
    args = cli.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    centers = np.array(read_json(args.sensor)["centers_radians"])
    cols = ["frame_id", "condition", "score", "correct", "matched_gt_id", "point_count", "relative_support",
            "q__clean__proposed", *[f"box_{i}" for i in range(7)]]
    table = pd.read_csv(args.results / "scored_candidates.csv.gz", usecols=cols,
                        dtype={"frame_id": str, "matched_gt_id": str})
    dataset = KittiFrames(args.kitti)
    pairs = [p.split(":") for p in args.frames]
    fig, axes = plt.subplots(len(pairs), 2, figsize=(9, 4.4 * len(pairs)), facecolor=PAPER)
    axes = np.atleast_2d(axes)
    for row, (frame, gt) in enumerate(pairs):
        raw = dataset.points(frame)
        for col, condition in enumerate(["clean", "lines_16"]):
            hit = table[(table.frame_id == frame) & (table.condition == condition) &
                        (table.matched_gt_id == gt) & (table.correct == 1)].iloc[0]
            box = np.array([hit[f"box_{i}"] for i in range(7)])
            cloud, _ = corrupt(raw, frame, condition, centers)
            near = cloud[(np.abs(cloud[:, 0] - box[0]) < 4.5) & (np.abs(cloud[:, 1] - box[1]) < 4.5) &
                         (cloud[:, 2] > box[2] - box[5] / 2 - 0.3) & (cloud[:, 2] < box[2] + box[5] / 2 + 0.3)]
            ax = axes[row, col]
            ax.set_facecolor(PAPER)
            ax.scatter(near[:, 0], near[:, 1], s=2.5, c=POINT, linewidths=0)
            corners = np.vstack([corners_bev(box), corners_bev(box)[:1]])
            colour = ACCENT if condition == "clean" or args.sparse_kept else WARM
            ax.plot(corners[:, 0], corners[:, 1], color=colour, lw=2.2)
            ax.set_xlim(box[0] - 4.5, box[0] + 4.5)
            ax.set_ylim(box[1] - 4.5, box[1] + 4.5)
            ax.set_aspect("equal")
            ax.set_xticks([]), ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_color("#D5D2C8")
            label = "Clean input" if condition == "clean" else "16-line input"
            ax.set_title(f"{label}: {int(hit.point_count)} points in box\nresidual {hit.relative_support:+.2f}, "
                         f"detector score {hit.score:.2f}", color=INK, fontsize=11, loc="left")
            single = plt.figure(figsize=(4.4, 4.4), facecolor=PAPER)
            sax = single.add_axes([0, 0, 1, 1])
            sax.set_facecolor(PAPER)
            sax.scatter(near[:, 0], near[:, 1], s=4, c=POINT, linewidths=0)
            sax.plot(corners[:, 0], corners[:, 1], color=colour, lw=3)
            sax.set_xlim(box[0] - 4.5, box[0] + 4.5), sax.set_ylim(box[1] - 4.5, box[1] + 4.5)
            sax.set_aspect("equal"), sax.axis("off")
            single.savefig(args.output / f"{frame}_gt{gt}_{condition}.png", dpi=150, facecolor=PAPER)
            plt.close(single)
            print(frame, gt, condition, int(hit.point_count), round(hit.relative_support, 2),
                  round(hit.score, 3), f"q={hit.q__clean__proposed:.4f}", "points drawn:", len(near))
    fig.suptitle(args.figure_title, color=INK, fontsize=12, x=0.02, ha="left")
    fig.tight_layout()
    fig.savefig(args.output / args.figure_name, dpi=150, facecolor=PAPER)
    print("Written to", args.output)


if __name__ == "__main__":
    main()
