"""Generate result tables, interpretation text, figures, and a self-contained HTML report."""

from __future__ import annotations

import base64
import html
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from .experiment import load_table
from .utils import read_json, write_json

MAIN_METHODS = ["native", "temperature", "platt", "isotonic", "confidence_range", "lmd_lite", "proposed"]


def markdown_table(table: pd.DataFrame) -> str:
    """Small Markdown table renderer without an undeclared tabulate dependency."""
    def value(item):
        if isinstance(item, (float, np.floating)):
            return f"{item:.5f}" if np.isfinite(item) else "undefined"
        return str(item).replace("|", "/").replace("\n", " ")
    rows = ["| " + " | ".join(map(str, table.columns)) + " |", "| " + " | ".join(["---"] * len(table.columns)) + " |"]
    rows += ["| " + " | ".join(value(item) for item in row) + " |" for row in table.itertuples(index=False, name=None)]
    return "\n".join(rows)


def build_report(collection: Path, results: Path, output: Path) -> None:
    """Derive all text from measured outputs; synthetic reports are conspicuously marked."""
    output.mkdir(parents=True, exist_ok=True)
    figure_dir = output / "figures"
    figure_dir.mkdir(exist_ok=True)
    metrics = pd.read_csv(results / "metrics.csv")
    primary = pd.read_csv(results / "primary_endpoint.csv")
    operational = pd.read_csv(results / "operational_thresholds.csv")
    scored = load_table(results / "scored_candidates.csv.gz")
    curves = pd.read_csv(results / "risk_coverage.csv.gz")
    record = read_json(results / "results_manifest.json")
    audits = read_json(collection / "corruption_audits.json")
    title = f"Relative Point Support under Sparse LiDAR — {record['detector']}"
    status = ("SYNTHETIC SOFTWARE VALIDATION — These outputs are generated fixtures, not KITTI or detector performance results."
              if record["data_kind"] != "KITTI" else "KITTI final-test results using the registered frozen detector and monitor.")
    main = metrics[(metrics.regime == "clean") & np.isclose(metrics.score_min, .05) & metrics.method.isin(MAIN_METHODS)]
    summary_columns = ["condition", "method", "count", "error_prevalence", "risk60", "risk80", "risk90", "aurc", "error_auroc", "error_auprc", "ece15", "brier", "nll", "recall", "false_negatives"]
    summary_columns += [c for c in ["native_ap3d_easy_r40", "native_ap3d_moderate_r40", "native_ap3d_hard_r40"] if c in main]
    main[summary_columns].to_csv(output / "main_results.csv", index=False)
    ablations = metrics[(metrics.regime == "clean") & np.isclose(metrics.score_min, .05)]
    ablations.to_csv(output / "ablation_results.csv", index=False)
    regimes = metrics[np.isclose(metrics.score_min, .05) & metrics.method.isin(["native", "lmd_lite", "proposed"])]
    regimes.to_csv(output / "training_regimes.csv", index=False)
    sensitivity = metrics[np.isclose(metrics.score_min, .10)]
    sensitivity.to_csv(output / "score010_sensitivity.csv", index=False)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    figures = []
    conditions = sorted(main.condition.unique())
    fig, axes = plt.subplots(2, 3, figsize=(15, 8), sharex=True, sharey=True)
    for ax, condition in zip(axes.flat, conditions):
        for method in ["native", "confidence_range", "lmd_lite", "proposed"]:
            curve = curves[(curves.condition == condition) & (curves.regime == "clean") &
                           np.isclose(curves.score_min, .05) & (curves.method == method)]
            ax.plot(curve.coverage, curve.risk, label=method)
        ax.set_title(condition)
        ax.set_xlabel("Candidate coverage")
        ax.set_ylabel("Accepted error rate")
    axes.flat[0].legend(fontsize=8)
    fig.suptitle(status.split(" — ")[0] if record["data_kind"] != "KITTI" else title)
    fig.tight_layout()
    path = figure_dir / "risk_coverage.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    figures.append(path)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    for method in ["native", "temperature", "platt", "isotonic", "lmd_lite", "proposed"]:
        q_name = f"q__clean__{method}"
        selected = scored[(scored.condition == "lines_32") & (~scored.ignored) & (scored.score >= .05)]
        q = selected[q_name].to_numpy()
        bins = np.minimum((q * 15).astype(int), 14)
        values = [(q[bins == b].mean(), selected.correct.to_numpy()[bins == b].mean()) for b in range(15) if np.any(bins == b)]
        if values:
            axes[0].plot(*np.array(values).T, marker=".", label=method)
    axes[0].plot([0, 1], [0, 1], "k--", alpha=.4)
    axes[0].set(xlabel="Predicted correctness", ylabel="Observed correctness", title="32-line reliability (15 bins)")
    axes[0].legend(fontsize=7)
    diagnostic_rows = []
    for condition in conditions:
        subset = scored[(scored.condition == condition) & (~scored.ignored) & (scored.score >= .05)]
        if len(subset):
            axes[1].scatter(subset.log_point_count, subset.score, s=5, alpha=.15, label=condition)
        for correct in [0, 1]:
            group = subset[subset.correct == correct]
            if len(group):
                diagnostic_rows.append({"condition": condition, "correct": correct, "count": len(group),
                    "mean_score": group.score.mean(), "mean_log_points": group.log_point_count.mean(),
                    "mean_relative_support": group.relative_support.mean(),
                    "score_support_spearman": spearmanr(group.score, group.relative_support).statistic if len(group) > 2 and group.relative_support.nunique() > 1 else None})
        correct_group = subset[subset.correct == 1]
        if len(correct_group):
            axes[2].hist(correct_group.relative_support, bins=24, density=True, alpha=.35, label=condition)
    axes[1].set(xlabel="log(1 + points in predicted box)", ylabel="Native confidence", title="Confidence / observed support")
    axes[2].set(xlabel="Relative support, correct candidates", ylabel="Density", title="Expected-support transfer")
    axes[2].legend(fontsize=7)
    if record["data_kind"] != "KITTI":
        fig.suptitle("SYNTHETIC SOFTWARE VALIDATION")
    fig.tight_layout()
    path = figure_dir / "calibration_and_decoupling.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    figures.append(path)
    diagnostics = pd.DataFrame(diagnostic_rows)
    diagnostics.to_csv(output / "decoupling_diagnostics.csv", index=False)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    audit_rows = []
    for condition in conditions:
        selected = [a for a in audits if a["condition"] == condition]
        fractions = np.array([a["retained_fraction"] for a in selected])
        occupancy = np.sum([a["line_occupancy"] for a in selected], axis=0)
        histogram = np.sum([a["elevation_histogram"] for a in selected], axis=0)
        edges = np.array(selected[0]["elevation_histogram_edges"])
        axes[0].bar(condition, fractions.mean())
        axes[1].plot(np.arange(64), occupancy / max(1, occupancy.sum()), label=condition)
        axes[2].plot(np.degrees((edges[1:] + edges[:-1]) / 2), histogram / max(1, histogram.sum()), label=condition)
        audit_rows.append({"condition": condition, "mean_retained_fraction": fractions.mean(),
                           "min_retained_fraction": fractions.min(), "max_retained_fraction": fractions.max(),
                           "frames": len(selected)})
    axes[0].tick_params(axis="x", rotation=55)
    axes[0].set_ylabel("Mean retained point fraction")
    axes[1].set(xlabel="Frozen elevation-center index", ylabel="Normalized occupancy")
    axes[2].set(xlabel="Elevation (degrees)", ylabel="Normalized frequency", xlim=(-30, 10))
    axes[2].legend(fontsize=7)
    if record["data_kind"] != "KITTI":
        fig.suptitle("SYNTHETIC SOFTWARE VALIDATION")
    fig.tight_layout()
    path = figure_dir / "corruption_validation.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    figures.append(path)
    audit_table = pd.DataFrame(audit_rows)
    audit_table.to_csv(output / "corruption_summary.csv", index=False)

    result_text = record["primary_claim_interpretation"]
    sections = [("Run status", status + "\n\n" + result_text, None),
        ("Protocol", "VoxelNeXt is the primary detector; PointPillars is the historical comparison. "
         "All conditions of a frame share a partition. Models are frozen after clean calibration. "
         "The primary endpoint uses score >= 0.05, simulated 32-line inputs, and 80% matched coverage. "
         "The paired frame bootstrap recomputes the coverage cut in each resample. "
         "Negative delta means relative support improved ranking. Both upper confidence bounds must be below zero.", None),
        ("Primary endpoint and sensitivity", "Differences are proportions; multiply by 100 for percentage points. Synthetic confidence intervals have no scientific interpretation.", primary),
        ("Main clean-to-sparse results", "Risk and calibration values are proportions. Recall is candidate-label recall at the listed native-score floor; ignored candidates are excluded from the risk denominator. "
         "AURC averages risk at every integer acceptance count and tie-averages score plateaus.", main[summary_columns]),
        ("Operational threshold transfer", "Each threshold was chosen on clean calibration to retain at least 80%, including all boundary ties. "
         "The identical threshold was then used on each test condition. Official AP uses native detector scores, never monitor scores. "
         "Undefined or inapplicable AP is explicitly marked, not imputed.", operational[(operational.regime == "clean") & np.isclose(operational.score_min, .05) & operational.method.isin(MAIN_METHODS)]),
        ("Required ablations", "All ablations and all four training regimes are saved in ablation_results.csv and training_regimes.csv. "
         "The corruption-aware regime includes all six training conditions; cross-corruption training uses only the source corruption family. "
         "Every regime uses clean-only expected support and clean calibration. Primary transfer comparisons remain the registered clean regime.",
         ablations[ablations.condition == "lines_32"][["method", "risk80", "aurc", "brier"]]),
        ("Confidence and support diagnostics", "Compare confidence versus relative support and the correct-candidate residual distribution across conditions. "
         "A shift in correct-candidate residuals diagnoses expected-support transfer failure. If LMD-lite matches the proposed monitor, "
         "ordinary post-NMS features may already explain the useful support information; this alone does not prove a causal explanation.", diagnostics),
        ("Corruption validation", "Line reduction is simulated elevation-center selection, not physical laser-ring removal. "
         "These aggregate checks include all collected frames, while the centers were fitted exclusively on monitor-training clouds.", audit_table),
        ("Limitations and interpretation", "The monitor ranks emitted boxes and cannot recover objects the detector misses. "
         "Report detector recall/false negatives alongside selective risk. Simulated resolution shift does not establish real-sensor robustness "
         "or a safety guarantee. Frame-random splits follow the proposal and can retain temporal correlation between neighboring KITTI frames. "
         "Do not compare these LMD-lite results to full LidarMetaDetect. A negative registered result is valid. "
         "The separate per-detector tests do not automatically establish a cross-backbone claim.", None)]
    markdown = [f"# {title}", "", f"**{status}**", ""]
    html_parts = [f"<!doctype html><html lang='en'><meta charset='utf-8'><title>{html.escape(title)}</title>",
                  "<style>body{font:15px system-ui;max-width:1450px;margin:35px auto;padding:20px;color:#16222d}"
                  "table{border-collapse:collapse;font-size:11px;display:block;overflow:auto}td,th{border:1px solid #ddd;padding:6px}"
                  "th{background:#e9f0f5}img{max-width:100%}.status{padding:18px;background:#fff1cc}@media print{table{font-size:8px}h2{break-after:avoid}}</style>",
                  f"<h1>{html.escape(title)}</h1><p class='status'>{html.escape(status)}</p>"]
    for heading, text, table in sections:
        markdown.extend([f"## {heading}", "", text, ""])
        html_parts.extend([f"<h2>{html.escape(heading)}</h2>", f"<p>{html.escape(text)}</p>"])
        if table is not None:
            markdown.extend([markdown_table(table), ""])
            html_parts.append(table.to_html(index=False, na_rep="undefined", float_format=lambda x: f"{x:.5f}"))
    for path in figures:
        markdown.extend([f"![{path.stem}](figures/{path.name})", ""])
        encoded = base64.b64encode(path.read_bytes()).decode()
        html_parts.append(f"<h2>{html.escape(path.stem.replace('_', ' ').title())}</h2><img alt='{path.stem}' src='data:image/png;base64,{encoded}'>")
    html_parts.append("</html>")
    (output / "report.md").write_text("\n".join(markdown))
    (output / "report.html").write_text("\n".join(html_parts))
    write_json(output / "report_manifest.json", record)
    print(f"Generated complete report: {output / 'report.html'}", flush=True)
