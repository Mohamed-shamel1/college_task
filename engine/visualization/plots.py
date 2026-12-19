"""Publication-quality scientific visualizations (PNG + SVG)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from engine.configs import (
    ALGORITHM_COLORS,
    ALGORITHM_ORDER,
    LOG10_C_BOUNDS,
    LOG10_GAMMA_BOUNDS,
)

# Warm scientific lab theme
BG_COLOR = "#F8F5EE"
CARD_COLOR = "#FFFDFA"
TEXT_COLOR = "#242821"
MUTED_COLOR = "#687268"
BORDER_COLOR = "#E5DFD4"
PRIMARY_COLOR = "#264D40"
SECONDARY_COLOR = "#B98454"


def _apply_style() -> None:
    sns.set_theme(style="whitegrid")
    plt.rcParams.update(
        {
            "figure.facecolor": BG_COLOR,
            "axes.facecolor": CARD_COLOR,
            "axes.edgecolor": BORDER_COLOR,
            "axes.labelcolor": TEXT_COLOR,
            "axes.titlecolor": TEXT_COLOR,
            "text.color": TEXT_COLOR,
            "xtick.color": MUTED_COLOR,
            "ytick.color": MUTED_COLOR,
            "grid.color": BORDER_COLOR,
            "grid.alpha": 0.7,
            "font.family": "DejaVu Sans",
            "legend.facecolor": CARD_COLOR,
            "legend.edgecolor": BORDER_COLOR,
            "savefig.facecolor": BG_COLOR,
            "savefig.bbox": "tight",
            "savefig.dpi": 200,
        }
    )


def _save_fig(fig: plt.Figure, out_dir: Path, name: str) -> List[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    saved = []
    for ext in ("png", "svg"):
        path = out_dir / f"{name}.{ext}"
        fig.savefig(path, format=ext)
        saved.append(str(path))
    plt.close(fig)
    return saved


def generate_all_figures(
    out_dir: Path,
    profile_name: str,
    runs_df: pd.DataFrame,
    summary_df: pd.DataFrame,
    wilcoxon_df: pd.DataFrame,
    convergence_data: Dict[str, Dict],
    individual_curves: Dict[str, List[List[Dict]]],
    model_evals: List[Dict],
    search_space_points: Dict[str, List[Dict]],
) -> List[str]:
    """Generate all 13 publication-quality figures in PNG and SVG formats."""
    _apply_style()
    algos = [a for a in ALGORITHM_ORDER if a in set(summary_df["algorithm"])]
    saved_files: List[str] = []
    tag = profile_name.upper()

    # 1. Mean best-so-far convergence curves with ±1 std band
    fig, ax = plt.subplots(figsize=(9, 5.2))
    for algo in algos:
        c = convergence_data.get(algo)
        if not c:
            continue
        x = np.array(c["evals"], dtype=float)
        mean = np.array(c["mean"], dtype=float)
        std = np.array(c["std"], dtype=float)
        color = ALGORITHM_COLORS[algo]
        ax.plot(x, mean, label=algo, color=color, linewidth=2.2)
        ax.fill_between(x, mean - std, mean + std, color=color, alpha=0.14)
    ax.set_title(f"Mean Best-so-Far Convergence ({tag} Profile)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Fitness Evaluations (FE)")
    ax.set_ylabel("Fitness = 1 - Mean 5-Fold CV F1 (lower is better)")
    ax.legend(frameon=True, ncol=len(algos))
    saved_files.extend(_save_fig(fig, out_dir, "01_mean_convergence"))

    # 2. Individual-run convergence curves
    fig, axes = plt.subplots(1, len(algos), figsize=(3.2 * len(algos), 3.6), sharey=True)
    if len(algos) == 1:
        axes = [axes]
    for ax, algo in zip(axes, algos):
        color = ALGORITHM_COLORS[algo]
        curves = individual_curves.get(algo, [])
        for curve in curves:
            xs = [pt["eval"] for pt in curve]
            ys = [pt["best_fitness"] for pt in curve]
            ax.plot(xs, ys, color=color, alpha=0.45, linewidth=1.3)
        c = convergence_data.get(algo)
        if c:
            ax.plot(c["evals"], c["mean"], color=TEXT_COLOR, linewidth=1.8, linestyle="--", label="Mean")
        ax.set_title(algo, fontweight="bold", color=color)
        ax.set_xlabel("FE")
    axes[0].set_ylabel("Best-so-Far Fitness")
    fig.suptitle(f"Individual-Run Convergence Trajectories ({tag})", fontsize=13, fontweight="bold", y=1.03)
    saved_files.extend(_save_fig(fig, out_dir, "02_individual_convergence"))

    # 3. Final fitness boxplots
    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    data_lists = [runs_df[runs_df["algorithm"] == a]["best_fitness"].to_numpy() for a in algos]
    bp = ax.boxplot(data_lists, patch_artist=True, tick_labels=algos, widths=0.52)
    for patch, algo in zip(bp["boxes"], algos):
        patch.set_facecolor(ALGORITHM_COLORS[algo])
        patch.set_alpha(0.75)
        patch.set_edgecolor(TEXT_COLOR)
    for median in bp["medians"]:
        median.set_color(TEXT_COLOR)
        median.set_linewidth(2)
    ax.set_title(f"Final Fitness Distribution Across Runs ({tag})", fontsize=13, fontweight="bold")
    ax.set_ylabel("Final Best Fitness (lower is better)")
    saved_files.extend(_save_fig(fig, out_dir, "03_fitness_boxplot"))

    # 4. Mean fitness comparison bar chart
    ordered = summary_df.sort_values("mean_fitness", ascending=True)
    fig, ax = plt.subplots(figsize=(8, 4.6))
    colors = [ALGORITHM_COLORS[a] for a in ordered["algorithm"]]
    bars = ax.bar(ordered["algorithm"], ordered["mean_fitness"], color=colors, edgecolor=TEXT_COLOR, linewidth=0.7)
    ax.errorbar(
        ordered["algorithm"],
        ordered["mean_fitness"],
        yerr=ordered["std_fitness"],
        fmt="none",
        ecolor=TEXT_COLOR,
        capsize=4,
        linewidth=1.2,
    )
    for bar, val in zip(bars, ordered["mean_fitness"]):
        ax.text(bar.get_x() + bar.get_width() / 2, val, f"{val:.5f}", ha="center", va="bottom", fontsize=8.5)
    ax.set_title(f"Mean Final Fitness ± Sample SD ({tag})", fontsize=13, fontweight="bold")
    ax.set_ylabel("Mean Fitness (lower is better)")
    saved_files.extend(_save_fig(fig, out_dir, "04_mean_fitness_bar"))

    # 5. Best, mean, and worst fitness comparison
    fig, ax = plt.subplots(figsize=(9, 4.8))
    x_pos = np.arange(len(algos))
    width = 0.25
    sub_map = summary_df.set_index("algorithm")
    ax.bar(x_pos - width, [sub_map.loc[a, "best_fitness"] for a in algos], width, label="Best", color=PRIMARY_COLOR)
    ax.bar(x_pos, [sub_map.loc[a, "mean_fitness"] for a in algos], width, label="Mean", color=SECONDARY_COLOR)
    ax.bar(x_pos + width, [sub_map.loc[a, "worst_fitness"] for a in algos], width, label="Worst", color="#8C6D62")
    ax.set_xticks(x_pos)
    ax.set_xticklabels(algos)
    ax.set_title(f"Best, Mean, and Worst Fitness ({tag})", fontsize=13, fontweight="bold")
    ax.set_ylabel("Fitness (lower is better)")
    ax.legend()
    saved_files.extend(_save_fig(fig, out_dir, "05_best_mean_worst"))

    # 6. Standard deviation comparison
    fig, ax = plt.subplots(figsize=(8, 4.4))
    vals = [sub_map.loc[a, "std_fitness"] for a in algos]
    bars = ax.bar(algos, vals, color=[ALGORITHM_COLORS[a] for a in algos], edgecolor=TEXT_COLOR, linewidth=0.7)
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, val, f"{val:.5f}", ha="center", va="bottom", fontsize=8.5)
    ax.set_title(f"Stability Comparison: Sample Standard Deviation ({tag})", fontsize=13, fontweight="bold")
    ax.set_ylabel("Sample SD (ddof=1)")
    saved_files.extend(_save_fig(fig, out_dir, "06_std_comparison"))

    # 7. Execution time comparison
    fig, ax = plt.subplots(figsize=(8, 4.4))
    rt_vals = [sub_map.loc[a, "mean_runtime_s"] for a in algos]
    rt_std = [sub_map.loc[a, "std_runtime_s"] for a in algos]
    bars = ax.bar(algos, rt_vals, yerr=rt_std, capsize=4, color=[ALGORITHM_COLORS[a] for a in algos], edgecolor=TEXT_COLOR, linewidth=0.7)
    for bar, val in zip(bars, rt_vals):
        ax.text(bar.get_x() + bar.get_width() / 2, val, f"{val:.2f}s", ha="center", va="bottom", fontsize=8.5)
    ax.set_title(f"Mean Execution Time per Run ({tag})", fontsize=13, fontweight="bold")
    ax.set_ylabel("Seconds")
    saved_files.extend(_save_fig(fig, out_dir, "07_runtime_comparison"))

    # 8. Algorithm ranking chart
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ord_r = summary_df.sort_values("mean_fitness", ascending=True)
    y_pos = np.arange(len(ord_r))
    ax.barh(y_pos, ord_r["rank"], color=[ALGORITHM_COLORS[a] for a in ord_r["algorithm"]], edgecolor=TEXT_COLOR, linewidth=0.7)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([f"{a} (#{r})" for a, r in zip(ord_r["algorithm"], ord_r["rank"])])
    ax.invert_yaxis()
    ax.set_xlabel("Rank (1 = lowest mean fitness)")
    ax.set_title(f"Algorithm Ranking by Mean Final Fitness ({tag})", fontsize=13, fontweight="bold")
    saved_files.extend(_save_fig(fig, out_dir, "08_ranking_chart"))

    # 9. Wilcoxon significance heatmap (Holm-adjusted p-values)
    mat = pd.DataFrame(np.ones((len(algos), len(algos))), index=algos, columns=algos)
    annot = pd.DataFrame([["" for _ in algos] for _ in algos], index=algos, columns=algos)
    for _, row in wilcoxon_df.iterrows():
        a, b = row["algorithm_a"], row["algorithm_b"]
        if a in mat.index and b in mat.columns:
            p_adj = float(row["p_adjusted_holm"])
            star = "*" if row["significant_holm"] else ""
            mat.loc[a, b] = p_adj
            mat.loc[b, a] = p_adj
            annot.loc[a, b] = f"{p_adj:.3f}{star}"
            annot.loc[b, a] = f"{p_adj:.3f}{star}"
    for a in algos:
        annot.loc[a, a] = "—"
    fig, ax = plt.subplots(figsize=(7.2, 5.8))
    sns.heatmap(
        mat,
        annot=annot,
        fmt="",
        cmap="YlGn_r",
        vmin=0.0,
        vmax=1.0,
        linewidths=0.8,
        linecolor=BG_COLOR,
        cbar_kws={"label": "Holm-Adjusted p-value (* < 0.05)"},
        ax=ax,
    )
    ax.set_title(f"Pairwise Wilcoxon Signed-Rank Test (Holm-Adjusted p, {tag})", fontsize=12, fontweight="bold")
    saved_files.extend(_save_fig(fig, out_dir, "09_wilcoxon_heatmap"))

    # 10. Baseline vs optimized SVM comparison
    if model_evals:
        fig, ax = plt.subplots(figsize=(10, 5.0))
        labels = [m["algorithm"] for m in model_evals]
        metrics = [
            ("test_accuracy", "Accuracy"),
            ("test_precision", "Precision"),
            ("test_recall", "Recall"),
            ("test_f1", "F1-Score"),
            ("test_roc_auc", "ROC-AUC"),
        ]
        x = np.arange(len(labels))
        w = 0.15
        palette = [PRIMARY_COLOR, "#527CBA", "#398A70", SECONDARY_COLOR, "#9073BB"]
        for i, (key, title) in enumerate(metrics):
            ax.bar(x + (i - 2) * w, [m[key] for m in model_evals], w, label=title, color=palette[i])
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.set_ylim(0.8, 1.02)
        ax.set_ylabel("Score (Held-Out Test Set)")
        ax.set_title(f"Baseline vs Optimized SVM Test Metrics ({tag})", fontsize=13, fontweight="bold")
        ax.legend(ncol=5, loc="lower center", bbox_to_anchor=(0.5, -0.22))
        saved_files.extend(_save_fig(fig, out_dir, "10_baseline_vs_optimized"))

        # 11. Confusion matrices
        n_models = len(model_evals)
        cols = 3
        rows = int(np.ceil(n_models / cols))
        fig, axes = plt.subplots(rows, cols, figsize=(3.6 * cols, 3.3 * rows))
        axes_flat = np.array(axes).ravel()
        for ax, m in zip(axes_flat, model_evals):
            cm = np.array(m["confusion_matrix"]["matrix"])
            sns.heatmap(
                cm,
                annot=True,
                fmt="d",
                cmap="Greens",
                cbar=False,
                xticklabels=["Benign", "Malignant"],
                yticklabels=["Benign", "Malignant"],
                ax=ax,
            )
            ax.set_title(m["model"], fontsize=10, fontweight="bold")
            ax.set_xlabel("Predicted")
            ax.set_ylabel("Actual")
        for ax in axes_flat[n_models:]:
            ax.axis("off")
        fig.suptitle(f"Held-Out Test Confusion Matrices ({tag})", fontsize=13, fontweight="bold", y=1.02)
        saved_files.extend(_save_fig(fig, out_dir, "11_confusion_matrices"))

        # 12. ROC curves
        fig, ax = plt.subplots(figsize=(7.2, 5.8))
        for m in model_evals:
            algo_name = m["algorithm"]
            color = TEXT_COLOR if algo_name == "Baseline" else ALGORITHM_COLORS.get(algo_name, PRIMARY_COLOR)
            ls = "--" if algo_name == "Baseline" else "-"
            ax.plot(
                m["roc_curve"]["fpr"],
                m["roc_curve"]["tpr"],
                label=f"{m['model']} (AUC = {m['test_roc_auc']:.4f})",
                color=color,
                linestyle=ls,
                linewidth=2.0 if algo_name != "Baseline" else 1.6,
            )
        ax.plot([0, 1], [0, 1], color=MUTED_COLOR, linestyle=":", linewidth=1.2)
        ax.set_xlabel("False Positive Rate")
        ax.set_ylabel("True Positive Rate (Malignant Recall)")
        ax.set_title(f"ROC Curves on Held-Out Test Set ({tag})", fontsize=13, fontweight="bold")
        ax.legend(loc="lower right", fontsize=8.5)
        saved_files.extend(_save_fig(fig, out_dir, "12_roc_curves"))

    # 13. Hyperparameter search-space visualization
    fig, ax = plt.subplots(figsize=(8.4, 5.4))
    for algo in algos:
        pts = search_space_points.get(algo, [])
        if not pts:
            continue
        xs = [p["log10_C"] for p in pts]
        ys = [p["log10_gamma"] for p in pts]
        ax.scatter(xs, ys, s=16, alpha=0.35, color=ALGORITHM_COLORS[algo], label=f"{algo} explored")
        best_pt = min(pts, key=lambda p: p["fitness"])
        ax.scatter(
            [best_pt["log10_C"]],
            [best_pt["log10_gamma"]],
            s=110,
            marker="*",
            color=ALGORITHM_COLORS[algo],
            edgecolor=TEXT_COLOR,
            linewidth=0.9,
            zorder=5,
        )
    ax.set_xlim(LOG10_C_BOUNDS)
    ax.set_ylim(LOG10_GAMMA_BOUNDS)
    ax.set_xlabel("log10(C)")
    ax.set_ylabel("log10(gamma)")
    ax.set_title(f"Hyperparameter Search Space Exploration (★ = Best Observed, {tag})", fontsize=12.5, fontweight="bold")
    ax.legend(loc="upper right", fontsize=8.5)
    saved_files.extend(_save_fig(fig, out_dir, "13_search_space"))

    return saved_files
