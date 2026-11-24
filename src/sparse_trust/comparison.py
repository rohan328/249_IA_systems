"""Feedback-driven cross-backbone tables and explicitly scoped research conclusions."""

from pathlib import Path

import numpy as np
import pandas as pd

from .reporting import markdown_table
from .utils import read_json, write_json


def compare_backbones(voxelnext: Path, pointpillars: Path, output: Path) -> None:
    """Compare each backbone with its own fixed candidates; never pool mismatched boxes."""
    records, intervals, manifests = [], [], []
    for detector, root in [("voxelnext", voxelnext), ("pointpillars", pointpillars)]:
        manifest = read_json(root / "results_manifest.json")
        if manifest["detector"] != detector:
            raise ValueError(f"Expected {detector} at {root}")
        manifests.append(manifest)
        metrics = pd.read_csv(root / "metrics.csv")
        records.append(metrics[(metrics.regime == "clean") & np.isclose(metrics.score_min, .05) &
                               metrics.method.isin(["native", "lmd_lite", "proposed"])])
        intervals.append(pd.read_csv(root / "primary_endpoint.csv"))
    if manifests[0]["data_kind"] != manifests[1]["data_kind"]:
        raise ValueError("Cannot compare synthetic and real results")
    for field in ["test_frame_ids", "conditions"]:
        if manifests[0].get(field) != manifests[1].get(field):
            raise ValueError(f"Backbones have different {field}; paired input conditions must agree")
    output.mkdir(parents=True, exist_ok=True)
    table = pd.concat(records)
    bootstrap = pd.concat(intervals)
    table.to_csv(output / "backbone_comparison.csv", index=False)
    bootstrap.to_csv(output / "paired_intervals.csv", index=False)
    scientific = manifests[0]["data_kind"] == "KITTI"
    modern_success = manifests[0]["primary_claim_supported"]
    historical_success = manifests[1]["primary_claim_supported"]
    conclusion = ("Synthetic software validation only; no cross-backbone research conclusion can be drawn."
                  if not scientific else f"Registered criterion met for VoxelNeXt: {modern_success}; PointPillars: {historical_success}. "
                  "The main conclusion follows VoxelNeXt. These two detectors do not establish universal generalization.")
    report = ["# Modern and historical detector comparison", "", conclusion, "",
              "Each method ranks the same candidates within a backbone. Different detectors emit different boxes, so candidate sets are never pooled.", "",
              "## Primary paired intervals", "", markdown_table(bootstrap), "",
              "## Main results", "", markdown_table(table[["detector", "condition", "method", "risk80", "aurc", "recall", "count"]])]
    (output / "comparison.md").write_text("\n".join(report) + "\n")
    write_json(output / "comparison_manifest.json", {"data_kind": manifests[0]["data_kind"], "conclusion": conclusion})
