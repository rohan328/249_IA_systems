"""Build every quantitative and qualitative figure of the final report as vector PDF.

All numbers are read from the authoritative results in artifacts/kitti_ap_corrected/
(and, for the bird's-eye examples, from the raw KITTI scans in data/kitti). Nothing is
re-fitted here. Run from the repository root:

    python paper/scripts/make_figures.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
RES = ROOT / "artifacts/kitti_ap_corrected"
OUT = ROOT / "paper/figures"
OUT.mkdir(parents=True, exist_ok=True)
PREVIEW = __import__("os").environ.get("FIG_PREVIEW_DIR")  # optional PNG previews for proofreading

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "mathtext.fontset": "stix",
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "legend.fontsize": 7,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.linewidth": 0.6, "lines.linewidth": 1.1,
    "pdf.fonttype": 42, "ps.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False,
})
COL = {"native": "#4A5568", "lmd_lite": "#2F6FEB", "proposed": "#C8611E", "oracle": "#9AA0A6",
       "clean_anchor": "#C8611E", "mixed_anchor": "#7B4FB8", "mixed_anchor_mixed": "#1A8F5A"}
NAME = {"native": "Native confidence", "lmd_lite": "LMD-lite", "proposed": "Proposed (clean anchor)"}
COND = ["clean", "dropout_075", "dropout_050", "dropout_025", "lines_32", "lines_16"]
CLABEL = {"clean": "Clean", "dropout_075": "Drop 75%", "dropout_050": "Drop 50%", "dropout_025": "Drop 25%",
          "lines_32": "32 lines", "lines_16": "16 lines"}
COL_W, TEXT_W = 3.45, 7.16


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    if PREVIEW:
        fig.savefig(Path(PREVIEW) / f"{name}.png", dpi=220, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print("wrote", OUT / f"{name}.pdf")


def risk_coverage():
    """Full curves (top) and risk difference to native confidence (bottom), VoxelNeXt."""
    rc = pd.read_csv(RES / "voxelnext/results/risk_coverage.csv.gz")
    rc = rc[(rc.regime == "clean") & (rc.score_min == 0.05)]
    diag = pd.read_csv(RES / "voxelnext/report/decoupling_diagnostics.csv")
    conds = ["clean", "lines_32", "lines_16"]
    fig, axes = plt.subplots(2, 3, figsize=(TEXT_W, 3.3), sharex=True, gridspec_kw={"height_ratios": [1.25, 1]})
    for j, cond in enumerate(conds):
        d = rc[rc.condition == cond]
        n_correct = diag[(diag.condition == cond) & (diag.correct == 1)]["count"].item()
        n_total = diag[diag.condition == cond]["count"].sum()
        share = n_correct / n_total
        base = d[d.method == "native"].sort_values("coverage")
        ax, bx = axes[0, j], axes[1, j]
        cov = base.coverage.to_numpy()
        ax.plot(cov, np.maximum(0, 1 - share / cov), color=COL["oracle"], ls=":", label="Oracle")
        for m in ["native", "lmd_lite", "proposed"]:
            cur = d[d.method == m].sort_values("coverage")
            step = max(1, len(cur) // 1500)
            ax.plot(cur.coverage.to_numpy()[::step], cur.risk.to_numpy()[::step], color=COL[m], label=NAME[m])
            if m != "native":
                diff = 100 * (cur.risk.to_numpy() - base.risk.to_numpy())
                bx.plot(cur.coverage.to_numpy()[::step], diff[::step], color=COL[m])
        for a in (ax, bx):
            a.axvline(share, color="k", lw=0.5, ls="--")
            a.axvline(0.8, color="#B00020", lw=0.5, ls="-.")
        bx.axhline(0, color=COL["native"], lw=0.8)
        ax.set_title(f"VoxelNeXt, {CLABEL[cond]} ({100 * (1 - share):.0f}% incorrect)")
        ax.set_ylim(0, 1)
        bx.set_ylim(-4, 8)
        bx.set_xlabel("Coverage")
        ax.text(share + 0.015, 0.05, "correct\nshare", fontsize=6)
        ax.text(0.805, 0.05, "registered\n80%", fontsize=6, color="#B00020")
    axes[0, 0].set_ylabel("Selective risk")
    axes[1, 0].set_ylabel(r"$\Delta$ risk vs native (pp)")
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 1.045))
    fig.align_ylabels(axes[:, 0])
    fig.tight_layout(h_pad=0.4, w_pad=0.6)
    save(fig, "risk_coverage")


def residual_shift():
    """Mean relative support of correct and incorrect boxes per condition, clean vs mixed anchor."""
    rs = pd.read_csv(RES / "exploratory/anchoring/residual_shift.csv")
    fig, axes = plt.subplots(1, 2, figsize=(COL_W, 1.85), sharey=True)
    x = np.arange(len(COND))
    for ax, det, title in zip(axes, ["voxelnext", "pointpillars"], ["VoxelNeXt", "PointPillars"]):
        for anchor, ls in [("clean_anchor", "-"), ("mixed_anchor", "--")]:
            d = rs[(rs.detector == det) & (rs.anchor == anchor)].set_index("condition").loc[COND]
            col = COL[anchor]
            ax.plot(x, d.correct_mean_residual, ls=ls, marker="o", ms=2.8, color=col)
            ax.plot(x, d.incorrect_mean_residual, ls=ls, marker="x", ms=3, color=col, alpha=0.75)
        ax.axhline(0, color="k", lw=0.4)
        ax.set_xticks(x, [CLABEL[c].replace(" ", "\n", 1) if c.startswith("drop") else CLABEL[c] for c in COND],
                      rotation=60, fontsize=6)
        ax.set_title(title)
    axes[0].set_ylabel(r"Mean relative support $r$")
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color=COL["clean_anchor"], ls="-", label="Clean anchor"),
               Line2D([], [], color=COL["mixed_anchor"], ls="--", label="Mixed anchor"),
               Line2D([], [], color="k", marker="o", ls="", ms=3, label="Correct"),
               Line2D([], [], color="k", marker="x", ls="", ms=3, label="Incorrect")]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.17),
               handlelength=1.5, columnspacing=0.8)
    fig.tight_layout(w_pad=0.3)
    save(fig, "residual_shift")


def residual_hist(sc):
    """Distribution of relative support for VoxelNeXt test candidates, clean vs 16-line input."""
    fig, axes = plt.subplots(1, 2, figsize=(COL_W, 1.6), sharey=True)
    bins = np.linspace(-6, 3, 61)
    for ax, cond in zip(axes, ["clean", "lines_16"]):
        d = sc[(sc.condition == cond)]
        for label, sel, col in [("Correct", d.correct == 1, "#1A8F5A"), ("Incorrect", d.correct == 0, "#B00020")]:
            ax.hist(d.relative_support[sel], bins=bins, density=True, histtype="step", color=col, lw=1.0, label=label)
            ax.axvline(d.relative_support[sel].mean(), color=col, lw=0.6, ls="--")
        ax.set_title(f"VoxelNeXt, {CLABEL[cond]}")
        ax.set_xlabel(r"Relative support $r$")
    clean_wrong = sc[(sc.condition == "clean") & (sc.correct == 0)].relative_support.mean()
    axes[1].axvline(clean_wrong, color="#B00020", lw=0.6, ls=":")
    axes[1].annotate("clean\nincorrect\nmean", xy=(clean_wrong, 0.62), xytext=(-5.9, 0.6), fontsize=5.5,
                     arrowprops={"arrowstyle": "-", "lw": 0.4})
    axes[0].set_ylabel("Density")
    axes[0].legend(frameon=False, loc="upper left", handlelength=1.0, fontsize=6, borderaxespad=0.1)
    fig.tight_layout(w_pad=0.3)
    save(fig, "residual_hist")


def ap_by_condition():
    fig, ax = plt.subplots(figsize=(COL_W, 1.6))
    x = np.arange(len(COND))
    for k, (det, col, title) in enumerate([("voxelnext", "#2F6FEB", "VoxelNeXt"),
                                           ("pointpillars", "#C8611E", "PointPillars")]):
        s = pd.read_csv(RES / f"{det}/results/detector_summary.csv")
        s = s[s.score_min == 0.05].set_index("condition").loc[COND]
        ax.bar(x + (k - 0.5) * 0.38, s.ap3d_moderate_r40, width=0.36, color=col, label=title)
        for xi, v in zip(x, s.ap3d_moderate_r40):
            ax.text(xi + (k - 0.5) * 0.38, v + 1, f"{v:.1f}", ha="center", fontsize=5.3)
    ax.set_xticks(x, [CLABEL[c] for c in COND])
    ax.set_ylabel(r"Car AP$_{3D}$ R40 (Mod.)")
    ax.set_ylim(0, 88)
    ax.legend(frameon=False, ncol=2, loc="upper right")
    fig.tight_layout()
    save(fig, "ap_by_condition")


def forest():
    """Risk at coverage = correct share, minus native confidence, with 95% paired bootstrap CIs."""
    iv = pd.read_csv(RES / "exploratory/anchoring/intervals.csv")
    methods = [("clean_anchor", "Clean anchor"), ("mixed_anchor", "Fix 1"), ("mixed_anchor_mixed", "Fix 2")]
    conds = ["clean", "lines_32", "dropout_025", "lines_16"]
    fig, axes = plt.subplots(1, 2, figsize=(COL_W, 2.0), sharey=True)
    for ax, det, title in zip(axes, ["voxelnext", "pointpillars"], ["VoxelNeXt", "PointPillars"]):
        for i, cond in enumerate(conds):
            for k, (m, _) in enumerate(methods):
                r = iv[(iv.detector == det) & (iv.condition == cond) & (iv.method == m)].iloc[0]
                y = i + (k - 1) * 0.24
                ax.errorbar(r.delta_pp, y, xerr=[[r.delta_pp - r.ci95_lower_pp], [r.ci95_upper_pp - r.delta_pp]],
                            fmt="o", ms=2.6, color=COL[m], elinewidth=0.9, capsize=1.2)
        ax.axvline(0, color="k", lw=0.5)
        ax.set_title(title)
        ax.set_xlabel(r"$\Delta$ risk vs native (pp)")
        ax.set_xlim(-3.5, 8.2)
    axes[0].set_yticks(range(len(conds)), [CLABEL[c] for c in conds])
    axes[0].invert_yaxis()
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color=COL[m], marker="o", ms=3, ls="", label=l) for m, l in methods]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.08),
               columnspacing=0.8, handletextpad=0.2)
    fig.tight_layout(w_pad=0.4)
    save(fig, "forest_anchoring")


def bev_examples(sc):
    """Bird's-eye views of real locked-test cars: clean vs 16-line, with in-box support and monitor verdicts."""
    from sparse_trust.corruption import corrupt
    from sparse_trust.data import KittiFrames
    from sparse_trust.geometry import corners_bev
    from sparse_trust.utils import read_json

    centers = np.array(read_json(ROOT / "artifacts/kitti/sensor.json")["centers_radians"])
    data = KittiFrames(ROOT / "data/kitti")
    # Acceptance cut-off at coverage = share of correct boxes, per condition, as in Sec. 4.
    cut = {}
    for cond in ["clean", "lines_16"]:
        d = sc[sc.condition == cond]
        k = int(round(d.correct.mean() * len(d)))
        for m in ["native", "proposed"]:
            cut[(cond, m)] = np.sort(d[f"q__clean__{m}"].to_numpy())[::-1][k - 1]
    pairs = [("001391", "1"), ("007012", "3")]
    fig, axes = plt.subplots(len(pairs), 2, figsize=(COL_W, 3.45))
    rows = []
    for i, (frame, gt) in enumerate(pairs):
        raw = data.points(frame)
        for j, cond in enumerate(["clean", "lines_16"]):
            hit = sc[(sc.frame_id == frame) & (sc.condition == cond) & (sc.matched_gt_id == gt) &
                     (sc.correct == 1)].iloc[0]
            box = np.array([hit[f"box_{t}"] for t in range(7)])
            cloud, _ = corrupt(raw, frame, cond, centers)
            near = cloud[(np.abs(cloud[:, 0] - box[0]) < 4) & (np.abs(cloud[:, 1] - box[1]) < 4) &
                         (cloud[:, 2] > box[2] - box[5] / 2 - 0.3) & (cloud[:, 2] < box[2] + box[5] / 2 + 0.3)]
            keep_n = hit["q__clean__native"] >= cut[(cond, "native")]
            keep_p = hit["q__clean__proposed"] >= cut[(cond, "proposed")]
            ax = axes[i, j]
            ax.scatter(near[:, 0], near[:, 1], s=0.6, c="#5B6475", linewidths=0)
            poly = np.vstack([corners_bev(box), corners_bev(box)[:1]])
            ax.plot(poly[:, 0], poly[:, 1], color="#1A8F5A" if keep_p else "#B00020", lw=1.3)
            ax.set_xlim(box[0] - 4, box[0] + 4), ax.set_ylim(box[1] - 4, box[1] + 4)
            ax.set_aspect("equal"), ax.set_xticks([]), ax.set_yticks([])
            for s in ax.spines.values():
                s.set_visible(True), s.set_linewidth(0.4), s.set_color("#999999")
            verdict = lambda b: "keep" if b else "drop"  # noqa: E731
            ax.set_title(f"{frame}, {CLABEL[cond]}, {hit['range']:.0f} m\n"
                         f"$n$={int(hit.point_count)}, $r$={hit.relative_support:+.2f}, $s$={hit.score:.2f}\n"
                         f"native: {verdict(keep_n)}, proposed: {verdict(keep_p)}", fontsize=6, loc="left")
            rows.append({"frame": frame, "gt": gt, "condition": cond, "range": hit["range"],
                         "points": int(hit.point_count), "residual": hit.relative_support, "score": hit.score,
                         "native_keep": keep_n, "proposed_keep": keep_p, "drawn_points": len(near)})
    fig.tight_layout(h_pad=0.3, w_pad=0.2)
    save(fig, "bev_examples")
    print(pd.DataFrame(rows).to_string())


if __name__ == "__main__":
    risk_coverage()
    residual_shift()
    ap_by_condition()
    forest()
    cols = ["frame_id", "condition", "score", "range", "correct", "ignored", "matched_gt_id", "point_count",
            "relative_support", "q__clean__native", "q__clean__proposed", *[f"box_{t}" for t in range(7)]]
    sc = pd.read_csv(RES / "voxelnext/results/scored_candidates.csv.gz", usecols=cols,
                     dtype={"frame_id": str, "matched_gt_id": str})
    sc = sc[(sc.score >= 0.05) & (~sc.ignored.astype(bool))]
    residual_hist(sc)
    bev_examples(sc)
