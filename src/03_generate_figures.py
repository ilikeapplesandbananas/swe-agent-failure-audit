"""Generate 6 figures (300 DPI PNG + vector PDF) from empirical metrics."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
PROC_DIR = ROOT_DIR / "data" / "processed"
RES_DIR = ROOT_DIR / "results"
TABLES_DIR = RES_DIR / "tables"
FIG_DIR = RES_DIR / "figures"

PALETTE = {
    "blue": "#0072B2",
    "sky": "#56B4E9",
    "teal": "#009E73",
    "amber": "#E69F00",
    "vermilion": "#D55E00",
    "purple": "#CC79A7",
    "navy": "#1B365D",
    "slate": "#5C6B73",
}

TAXONOMY_ORDER = [
    ("empty_no_patch", "Empty / No Patch", "#6C757D"),
    ("missing_report_or_apply_fail", "Missing Report / Apply Fail", "#343A40"),
    ("localization_miss", "Localization Miss (0% File Overlap)", "#D55E00"),
    ("regression_induced", "Regression-Induced (Broke P2P)", "#CC79A7"),
    ("partial_loc_spillover", "Partial Loc. / Spillover", "#E69F00"),
    ("targeted_synthesis_failure", "Targeted Synthesis Failure", "#0072B2"),
]

PREDICTOR_LABELS = {
    "difficulty_ord": "Human Difficulty Tier",
    "gold_multi_file": "Multi-File Gold Patch",
    "log_gold_churn": "log(1 + Gold Prod. Churn)",
    "log_problem_words": "log(1 + Issue Length Words)",
    "log_f2p_count": "log(1 + FAIL_TO_PASS Count)",
    "log_p2p_count": "log(1 + PASS_TO_PASS Count)",
    "log_api_calls": "log(1 + Agent API Calls)",
}


def configure_matplotlib() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9.5,
            "axes.titlesize": 10.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 9.5,
            "xtick.labelsize": 8.5,
            "ytick.labelsize": 8.5,
            "legend.fontsize": 8.2,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#444444",
            "axes.linewidth": 0.8,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
            "savefig.dpi": 300,
        }
    )


def save_fig(fig: plt.Figure, stem: str) -> None:
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight")
    plt.close(fig)


def make_fig1_pareto(t1_df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9.6, 5.8))

    vmin = float(t1_df["median_churn_ratio_resolved"].min())
    vmax = float(t1_df["median_churn_ratio_resolved"].max())
    cmap = plt.cm.viridis_r
    norm = matplotlib.colors.Normalize(vmin=vmin, vmax=vmax)

    pareto_df = t1_df[t1_df["is_pareto_optimal"]].sort_values("total_cost_usd")
    ax.plot(
        pareto_df["total_cost_usd"],
        pareto_df["resolve_rate_pct"],
        linestyle="--",
        color="#2B2D42",
        linewidth=1.5,
        alpha=0.85,
        zorder=2,
        label="Cost-Accuracy Pareto Frontier",
    )

    for tier, marker in [("Proprietary", "o"), ("Open-Weights", "D")]:
        sub = t1_df[t1_df["license_tier"] == tier]
        yerr_lo = sub["resolve_rate_pct"] - sub["resolve_ci_low_pct"]
        yerr_hi = sub["resolve_ci_high_pct"] - sub["resolve_rate_pct"]
        ax.errorbar(
            sub["total_cost_usd"],
            sub["resolve_rate_pct"],
            yerr=[yerr_lo, yerr_hi],
            fmt="none",
            ecolor="#8D99AE",
            elinewidth=1.0,
            capsize=2.5,
            zorder=3,
        )
        sc = ax.scatter(
            sub["total_cost_usd"],
            sub["resolve_rate_pct"],
            c=sub["median_churn_ratio_resolved"],
            cmap=cmap,
            norm=norm,
            marker=marker,
            s=95 if marker == "o" else 85,
            edgecolors="#1D1E22",
            linewidths=0.9,
            zorder=4,
            label=f"{tier} Models",
        )

    cbar = fig.colorbar(sc, ax=ax, pad=0.02, aspect=28)
    cbar.set_label("Median Production Churn Ratio (Agent / Gold)", fontsize=8.8)

    # Carefully spaced non-overlapping annotation coordinates (data_x, data_y) -> (text_x, text_y, ha)
    label_positions = {
        "GPT-5 Mini": (62, 56.2, "left"),
        "MiniMax 2.5": (62, 76.2, "left"),
        "Kimi K2.5": (98, 69.2, "left"),
        "Claude 4.5 Haiku": (182, 64.5, "center"),
        "Gemini 3 Flash": (175, 79.4, "center"),
        "DeepSeek 3.2": (212, 67.2, "right"),
        "GPT-5.2 Codex": (195, 74.6, "right"),
        "GPT-5.2 High": (244, 77.9, "center"),
        "GLM-5": (315, 72.7, "left"),
        "Claude 4.6 Opus": (318, 76.4, "left"),
        "Claude 4.5 Sonnet": (368, 70.6, "left"),
        "Gemini 3 Pro": (480, 65.8, "center"),
    }

    for _, r in t1_df.iterrows():
        name = r["model_short"]
        tx, ty, ha = label_positions[name]
        label = f"{name}\n({r['resolve_rate_pct']:.1f}%, ${r['total_cost_usd']:.0f})"
        ax.annotate(
            label,
            xy=(r["total_cost_usd"], r["resolve_rate_pct"]),
            xytext=(tx, ty),
            textcoords="data",
            fontsize=7.6,
            ha=ha,
            va="center",
            color="#1A1A1A",
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.78),
            arrowprops=dict(arrowstyle="-", color="#777777", lw=0.7, shrinkA=2, shrinkB=5),
            zorder=5,
        )

    ax.set_xlabel("Total 500-Instance Evaluation Cost (USD)")
    ax.set_ylabel("SWE-bench Verified Resolve Rate (%) with 95% Wilson CI")
    ax.set_title("Cost-Accuracy Pareto Frontier Across 12 Models (mini-SWE-agent v2.0.0)")
    ax.set_xlim(-15, 555)
    ax.set_ylim(50.5, 82.5)
    ax.grid(True, linestyle=":", alpha=0.55)
    ax.legend(loc="lower right", frameon=True, framealpha=0.94, edgecolor="#CCCCCC")

    save_fig(fig, "fig1_pareto_frontier")


def make_fig2_failure_taxonomy(t2_df: pd.DataFrame, diff_df: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.4, 5.6), gridspec_kw={"width_ratios": [1.55, 1.0]}
    )

    mod_df = t2_df[t2_df["run_id"] != "POOLED"].iloc[::-1].reset_index(drop=True)
    y_pos = np.arange(len(mod_df))
    left = np.zeros(len(mod_df))

    for cat, label, color in TAXONOMY_ORDER:
        vals = mod_df[f"{cat}_pct"].to_numpy()
        ax1.barh(y_pos, vals, left=left, height=0.68, color=color, edgecolor="white", linewidth=0.5, label=label)
        for i, v in enumerate(vals):
            if v >= 9.0:
                ax1.text(
                    left[i] + v / 2.0,
                    y_pos[i],
                    f"{v:.0f}%",
                    ha="center",
                    va="center",
                    fontsize=7.3,
                    color="white",
                    fontweight="bold",
                )
        left += vals

    for i, r in mod_df.iterrows():
        ax1.text(101.2, y_pos[i], f"n={int(r['unresolved_count'])}", va="center", ha="left", fontsize=7.6, color="#333333")

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(mod_df["model_short"])
    ax1.set_xlim(0, 113)
    ax1.set_xlabel("Share of Unresolved Trajectories (%)")
    ax1.set_title("(A) Failure Taxonomy by Model (Sorted by Resolve Rate)")
    ax1.grid(axis="x", linestyle=":", alpha=0.4)

    d_rev = diff_df.iloc[::-1].reset_index(drop=True)
    y2 = np.arange(len(d_rev))
    left2 = np.zeros(len(d_rev))

    for cat, label, color in TAXONOMY_ORDER:
        vals = d_rev[f"{cat}_pct"].to_numpy()
        ax2.barh(y2, vals, left=left2, height=0.58, color=color, edgecolor="white", linewidth=0.5)
        for i, v in enumerate(vals):
            if v >= 9.0:
                ax2.text(
                    left2[i] + v / 2.0,
                    y2[i],
                    f"{v:.0f}%",
                    ha="center",
                    va="center",
                    fontsize=7.5,
                    color="white",
                    fontweight="bold",
                )
        left2 += vals

    for i, r in d_rev.iterrows():
        ax2.text(
            101.2,
            y2[i],
            f"n={int(r['unresolved_count'])}\n({r['resolve_rate_pct']:.1f}% res.)",
            va="center",
            ha="left",
            fontsize=7.3,
            color="#333333",
        )

    ax2.set_yticks(y2)
    ax2.set_yticklabels([f"{r['difficulty_short']}\n({int(r['n_instances'])} inst.)" for _, r in d_rev.iterrows()])
    ax2.set_xlim(0, 122)
    ax2.set_xlabel("Share of Unresolved Trajectories (%)")
    ax2.set_title("(B) Failure Taxonomy by Human Difficulty Tier")
    ax2.grid(axis="x", linestyle=":", alpha=0.4)

    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.03),
        ncol=3,
        frameon=True,
        edgecolor="#CCCCCC",
    )
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    save_fig(fig, "fig2_failure_taxonomy")


def make_fig3_structural_divergence(df: pd.DataFrame, t3_df: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.6, 5.8), gridspec_kw={"width_ratios": [1.08, 1.12]}
    )

    order_models = list(t3_df["model_short"])[::-1]
    res_df = df[df["resolved"] & df["churn_ratio"].notna()].copy()

    y_pos = np.arange(len(order_models))
    for i, m in enumerate(order_models):
        vals = res_df[res_df["model_short"] == m]["churn_ratio"].to_numpy()
        p10, p25, p50, p75, p90 = np.percentile(vals, [10, 25, 50, 75, 90])
        ax1.plot([p10, p90], [i, i], color="#8D99AE", linewidth=1.3, zorder=2)
        ax1.plot([p25, p75], [i, i], color=PALETTE["blue"], linewidth=4.8, solid_capstyle="round", zorder=3)
        ax1.scatter([p50], [i], color="white", edgecolor=PALETTE["navy"], s=42, linewidth=1.5, zorder=4)
        ax1.text(p90 * 1.12, i, f"med {p50:.2f}x", va="center", ha="left", fontsize=7.5, color="#222222")

    ax1.axvline(1.0, color=PALETTE["teal"], linestyle="--", linewidth=1.3, label="1.0x Gold Parity")
    ax1.axvline(3.0, color=PALETTE["vermilion"], linestyle=":", linewidth=1.4, label="3.0x Bloat Threshold")
    ax1.set_xscale("log")
    ax1.set_xlim(0.15, 24.0)
    ax1.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:g}x"))
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(order_models)
    ax1.set_xlabel("Production Churn Ratio (Agent / Gold, Log Scale)")
    ax1.set_title("(A) Patch Size Inflation (Median, IQR, P10-P90)")
    ax1.grid(axis="x", linestyle=":", alpha=0.45)
    # Place legend cleanly below x-axis so it never collides with GPT-5 Mini label
    ax1.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.14),
        ncol=2,
        frameon=True,
        edgecolor="#CCCCCC",
    )

    t3_ordered = t3_df.set_index("model_short").loc[order_models[::-1]]
    cols = [
        ("scope_spillover_pct", "Scope\nSpillover"),
        ("extreme_bloat_pct", "Extreme\nBloat (>=3x)"),
        ("defensive_excess_pct", "Defensive\nExcess"),
        ("test_file_leakage_pct", "Test-File\nLeakage"),
    ]
    mat = t3_ordered[[c[0] for c in cols]].to_numpy(dtype=float)

    im = ax2.imshow(mat, cmap="YlOrRd", aspect="auto", vmin=0, vmax=max(32.0, float(mat.max())))
    ax2.set_xticks(np.arange(len(cols)))
    ax2.set_xticklabels([c[1] for c in cols], fontsize=8.4)
    ax2.set_yticks(np.arange(len(t3_ordered)))
    ax2.set_yticklabels(t3_ordered.index)
    ax2.set_title("(B) Structural Divergence Among Resolved Patches (%)")

    for r_idx in range(mat.shape[0]):
        for c_idx in range(mat.shape[1]):
            val = mat[r_idx, c_idx]
            txt_color = "white" if val > 20.0 else "#1A1A1A"
            ax2.text(c_idx, r_idx, f"{val:.1f}%", ha="center", va="center", fontsize=7.8, color=txt_color, fontweight="bold")

    cbar = fig.colorbar(im, ax=ax2, pad=0.03, fraction=0.045)
    cbar.set_label("% of Resolved Patches", fontsize=8.5)

    fig.tight_layout()
    save_fig(fig, "fig3_structural_divergence")


def make_fig4_effort_and_stopping(
    t1_df: pd.DataFrame, mwu_df: pd.DataFrame, sim_df: pd.DataFrame, cal_df: pd.DataFrame
) -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.6, 5.4), gridspec_kw={"width_ratios": [1.06, 1.04]}
    )

    merged = mwu_df.merge(t1_df[["run_id", "spend_on_failure_pct", "resolve_rate_pct"]], on="run_id")
    merged = merged.sort_values("unresolved_to_resolved_call_ratio", ascending=True).reset_index(drop=True)
    y_pos = np.arange(len(merged))

    for i, r in merged.iterrows():
        c_res = r["calls_resolved_median"]
        c_unr = r["calls_unresolved_median"]
        ax1.plot([c_res, c_unr], [i, i], color="#ADB5BD", linewidth=2.0, zorder=2)
        ax1.scatter([c_res], [i], color=PALETTE["teal"], s=65, zorder=3, label="Resolved Median" if i == 0 else "")
        ax1.scatter([c_unr], [i], color=PALETTE["vermilion"], s=65, zorder=3, label="Unresolved Median" if i == 0 else "")
        ax1.text(
            c_unr + 3.5,
            i,
            f"{r['unresolved_to_resolved_call_ratio']:.2f}x ({r['spend_on_failure_pct']:.0f}% fail $)",
            va="center",
            ha="left",
            fontsize=7.4,
            color="#222222",
        )

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(merged["model_short"])
    ax1.set_xlim(0, merged["calls_unresolved_median"].max() + 68)
    ax1.set_xlabel("Median Trajectory Length (API Calls)")
    ax1.set_title("(A) Effort-Failure Inversion (11 Authentic Models, N = 5,500)")
    ax1.grid(axis="x", linestyle=":", alpha=0.45)
    ax1.legend(loc="lower right", frameon=True, edgecolor="#CCCCCC")

    rep_models = [
        ("POOLED_11", "Pooled (11 Authentic Models)", "#111111", "-", 2.6),
        ("Claude 4.6 Opus", "Claude 4.6 Opus", PALETTE["blue"], "--", 1.7),
        ("GPT-5.2 High", "GPT-5.2 High", PALETTE["teal"], "-.", 1.7),
        ("Gemini 3 Flash", "Gemini 3 Flash", PALETTE["amber"], ":", 1.9),
        ("DeepSeek 3.2", "DeepSeek 3.2", PALETTE["vermilion"], "--", 1.7),
    ]

    for scope, label, color, ls, lw in rep_models:
        sub = sim_df[(sim_df["scope"] == scope) & (sim_df["t_max"] < 1000)].sort_values("t_max")
        ax2.plot(
            sub["api_calls_saved_pct"],
            sub["resolve_retention_pct"],
            color=color,
            linestyle=ls,
            linewidth=lw,
            marker="o" if scope == "POOLED_11" else None,
            markersize=4.5,
            label=label,
        )
        if scope == "POOLED_11":
            offsets_t = {
                100: (6, -10),
                75: (6, -9),
                50: (7, -6),
                30: (8, 5),
            }
            for _, pt in sub[sub["t_max"].isin([30, 50, 75, 100])].iterrows():
                tmax = int(pt["t_max"])
                dx, dy = offsets_t[tmax]
                ax2.annotate(
                    f"T={tmax}",
                    xy=(pt["api_calls_saved_pct"], pt["resolve_retention_pct"]),
                    xytext=(dx, dy),
                    textcoords="offset points",
                    fontsize=7.7,
                    fontweight="bold",
                    color="#111111",
                )

    ax2.plot(
        cal_df["api_calls_saved_pct"],
        cal_df["resolve_retention_pct"],
        color="#882255",
        linestyle="-",
        linewidth=2.0,
        marker="D",
        markersize=4.4,
        zorder=4,
        label=r"Model-Calibrated ($\alpha \cdot \tilde{T}_{\mathrm{res}}$)",
    )
    cal_offsets = {1.5: (-42, -11), 2.0: (10, 7)}
    for _, pt in cal_df[cal_df["alpha"].isin([1.5, 2.0])].iterrows():
        a_val = float(pt["alpha"])
        dx, dy = cal_offsets[a_val]
        ax2.annotate(
            f"a={a_val:.1f}x",
            xy=(pt["api_calls_saved_pct"], pt["resolve_retention_pct"]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=7.3,
            fontweight="bold",
            color="#882255",
            arrowprops=dict(arrowstyle="-", color="#882255", lw=0.7) if a_val == 2.0 else None,
        )

    ax2.axhline(95.0, color="#8D99AE", linestyle=":", linewidth=1.1)
    ax2.text(36.0, 96.2, "95% Resolution Retention", fontsize=7.8, color="#444444")
    ax2.set_xlabel("Counterfactual API Calls Saved (%)")
    ax2.set_ylabel("Baseline Resolutions Retained (%)")
    ax2.set_title("(B) Step-Cap Frontier: Uniform vs. Calibrated Stopping")
    ax2.set_xlim(0, 72)
    ax2.set_ylim(24, 103)
    ax2.grid(True, linestyle=":", alpha=0.45)
    ax2.legend(
        loc="upper right",
        bbox_to_anchor=(0.985, 0.905),
        frameon=True,
        facecolor="white",
        framealpha=0.95,
        edgecolor="#CCCCCC",
        fontsize=7.7,
    )

    fig.tight_layout()
    save_fig(fig, "fig4_effort_failure_and_stopping")


def make_fig5_agreement_and_hardcore(kappa_df: pd.DataFrame, solve_df: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.8, 5.5), gridspec_kw={"width_ratios": [1.18, 1.0]}
    )

    mat = kappa_df.to_numpy(dtype=float)
    im = ax1.imshow(mat, cmap="Blues", vmin=0.30, vmax=1.0)
    n = len(kappa_df)
    ax1.set_xticks(np.arange(n))
    ax1.set_yticks(np.arange(n))
    ax1.set_xticklabels(kappa_df.columns, rotation=42, ha="right", fontsize=7.8)
    ax1.set_yticklabels(kappa_df.index, fontsize=7.8)
    ax1.set_title("(A) Pairwise Inter-Model Agreement (Cohen's Kappa)")

    for i in range(n):
        for j in range(n):
            v = mat[i, j]
            col = "white" if v > 0.65 else "#1A1A1A"
            txt = "1.00" if i == j else f"{v:.2f}"
            ax1.text(j, i, txt, ha="center", va="center", fontsize=6.6, color=col)

    cbar = fig.colorbar(im, ax=ax1, pad=0.02, fraction=0.044)
    cbar.set_label("Cohen's Kappa", fontsize=8.4)

    tiers = [
        ("<15m", "<15 min", PALETTE["teal"]),
        ("15m-1h", "15m - 1h", PALETTE["sky"]),
        ("1-4h", "1 - 4h", PALETTE["amber"]),
        (">4h", ">4 hours", PALETTE["vermilion"]),
    ]
    x_vals = np.arange(13)
    bottom = np.zeros(13)
    for t_short, t_label, t_col in tiers:
        counts = np.array([int(((solve_df["solve_count"] == k) & (solve_df["difficulty_short"] == t_short)).sum()) for k in range(13)])
        ax2.bar(x_vals, counts, bottom=bottom, color=t_col, edgecolor="white", linewidth=0.5, label=t_label)
        bottom += counts

    for k in range(13):
        if bottom[k] > 0:
            ax2.text(k, bottom[k] + 2.5, str(int(bottom[k])), ha="center", va="bottom", fontsize=7.6, color="#222222")

    hc_n = int(bottom[0])
    un_n = int(bottom[12])
    ax2.annotate(
        f"Hard Core\n({hc_n} issues, 0/12)",
        xy=(0, hc_n + 12),
        xytext=(1.6, 125),
        fontsize=8.1,
        fontweight="bold",
        color=PALETTE["vermilion"],
        arrowprops=dict(arrowstyle="->", color=PALETTE["vermilion"], lw=1.1),
    )
    ax2.annotate(
        f"Unanimous\n({un_n} issues, 12/12)",
        xy=(11.65, 165),
        xytext=(6.4, 152),
        fontsize=8.1,
        fontweight="bold",
        color=PALETTE["navy"],
        arrowprops=dict(arrowstyle="->", color=PALETTE["navy"], lw=1.1),
    )

    ax2.set_xticks(x_vals)
    ax2.set_xlabel("Number of Models Resolving Instance (out of 12)")
    ax2.set_ylabel("Number of SWE-bench Verified Instances")
    ax2.set_ylim(0, max(bottom) * 1.25)
    ax2.set_title("(B) Solve Frequency Distribution by Difficulty (N = 500)")
    ax2.grid(axis="y", linestyle=":", alpha=0.45)
    ax2.legend(loc="upper center", frameon=True, edgecolor="#CCCCCC", ncol=2)

    fig.tight_layout()
    save_fig(fig, "fig5_model_agreement_and_hardcore")


def make_fig6_failure_predictors(metrics: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.9))

    ma = metrics["logistic_regression"]["model_a_unresolved"]
    mb = metrics["logistic_regression"]["model_b_structural_divergence"]
    panels = [
        (
            ax1,
            ma,
            f"(A) Predictors of Unresolved Failure\n(12 Models, N = {ma['n_obs']:,}, 5-Fold CV AUC = {ma['cv_roc_auc']:.3f})",
            [0.8, 1.0, 1.5, 2.0, 3.0],
        ),
        (
            ax2,
            mb,
            f"(B) Predictors of Structural Divergence (Resolved)\n(11 Authentic Models, N = {mb['n_obs']:,}, 5-Fold CV AUC = {mb['cv_roc_auc']:.3f})",
            [0.7, 1.0, 1.5, 2.0, 3.0, 5.0, 8.0],
        ),
    ]

    for ax, m_res, title, ticks in panels:
        preds = list(reversed(m_res["predictors"]))
        y_pos = np.arange(len(preds))
        lo = [p["odds_ratio"] - p["or_ci_low"] for p in preds]
        hi = [p["or_ci_high"] - p["odds_ratio"] for p in preds]
        colors = [
            PALETTE["vermilion"]
            if (p["q_value"] < 0.05 and p["odds_ratio"] > 1.0)
            else (PALETTE["blue"] if p["q_value"] < 0.05 else PALETTE["slate"])
            for p in preds
        ]

        ax.axvline(1.0, color="#333333", linestyle="--", linewidth=1.1, zorder=1)
        for i, p in enumerate(preds):
            ax.errorbar(
                p["odds_ratio"],
                i,
                xerr=[[lo[i]], [hi[i]]],
                fmt="o",
                color=colors[i],
                ecolor=colors[i],
                elinewidth=1.8,
                capsize=3.5,
                markersize=6.5,
                zorder=3,
            )
            q_str = "q<0.001" if p["q_value"] < 0.001 else f"q={p['q_value']:.3f}"
            ax.text(
                p["or_ci_high"] * 1.07,
                i,
                f"{p['odds_ratio']:.2f} [{p['or_ci_low']:.2f}, {p['or_ci_high']:.2f}] ({q_str})",
                va="center",
                ha="left",
                fontsize=7.3,
                color="#222222",
            )

        ax.set_xscale("log")
        ax.set_xticks(ticks)
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:g}"))
        ax.xaxis.set_minor_formatter(mticker.NullFormatter())
        max_hi = max(p["or_ci_high"] for p in preds)
        min_lo = min(p["or_ci_low"] for p in preds)
        ax.set_xlim(min_lo * 0.78, max_hi * 2.55)
        ax.set_yticks(y_pos)
        ax.set_yticklabels([PREDICTOR_LABELS.get(p["feature"], p["feature"]) for p in preds])
        ax.set_xlabel("Standardized Odds Ratio (95% Wald CI, Log Scale)")
        ax.set_title(title)
        ax.grid(axis="x", linestyle=":", alpha=0.45)

    fig.tight_layout()
    save_fig(fig, "fig6_failure_predictors")


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    configure_matplotlib()

    df = pd.read_csv(PROC_DIR / "full_audit_dataset.csv")
    metrics = json.loads((RES_DIR / "metrics.json").read_text(encoding="utf-8"))
    t1_df = pd.read_csv(TABLES_DIR / "table1_model_leaderboard.csv")
    t2_df = pd.read_csv(TABLES_DIR / "table2_failure_taxonomy.csv")
    diff_df = pd.read_csv(TABLES_DIR / "table2b_failure_by_difficulty.csv")
    t3_df = pd.read_csv(TABLES_DIR / "table3_structural_divergence.csv")
    mwu_df = pd.read_csv(TABLES_DIR / "table4a_effort_failure_inversion.csv")
    sim_df = pd.read_csv(TABLES_DIR / "table4b_step_cap_simulation.csv")
    cal_df = pd.read_csv(TABLES_DIR / "table4c_calibrated_step_cap.csv")
    kappa_df = pd.read_csv(TABLES_DIR / "table5a_cohen_kappa_matrix.csv", index_col=0)
    solve_df = pd.read_csv(TABLES_DIR / "table5c_instance_solve_counts.csv", index_col=0)

    make_fig1_pareto(t1_df)
    make_fig2_failure_taxonomy(t2_df, diff_df)
    make_fig3_structural_divergence(df, t3_df)
    make_fig4_effort_and_stopping(t1_df, mwu_df, sim_df, cal_df)
    make_fig5_agreement_and_hardcore(kappa_df, solve_df)
    make_fig6_failure_predictors(metrics)
    print(f"[DONE] Saved all 6 figures (PNG + PDF) in {FIG_DIR}")


if __name__ == "__main__":
    main()
