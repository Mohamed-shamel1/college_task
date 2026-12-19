"""Statistical analysis: descriptive metrics, Wilcoxon signed-rank + Holm, Friedman."""

from __future__ import annotations

from itertools import combinations
from typing import Dict, List

import numpy as np
import pandas as pd
from scipy import stats

from engine.configs import ALGORITHM_ORDER, ALPHA


def compute_summary_statistics(runs_df: pd.DataFrame) -> pd.DataFrame:
    """Compute descriptive statistics per algorithm using sample std (ddof=1).

    Primary ranking is by mean final fitness (ascending, since lower fitness is better).
    Ties are broken by median fitness, then sample std.
    """
    rows: List[Dict] = []
    present_algos = [a for a in ALGORITHM_ORDER if a in set(runs_df["algorithm"])]

    for algo in present_algos:
        sub = runs_df[(runs_df["algorithm"] == algo) & (runs_df["status"] == "completed")]
        if sub.empty:
            continue
        fit = sub["best_fitness"].to_numpy(dtype=np.float64)
        rt = sub["elapsed_s"].to_numpy(dtype=np.float64)
        fe = sub["eval_count"].to_numpy(dtype=np.float64)

        best_idx = int(np.argmin(fit))
        best_row = sub.iloc[best_idx]

        rows.append(
            {
                "algorithm": algo,
                "n_runs": int(len(fit)),
                "best_fitness": float(np.min(fit)),
                "mean_fitness": float(np.mean(fit)),
                "worst_fitness": float(np.max(fit)),
                "std_fitness": float(np.std(fit, ddof=1)) if len(fit) > 1 else 0.0,
                "median_fitness": float(np.median(fit)),
                "iqr_fitness": float(np.percentile(fit, 75) - np.percentile(fit, 25)),
                "mean_f1_cv": float(1.0 - np.mean(fit)),
                "best_f1_cv": float(1.0 - np.min(fit)),
                "mean_runtime_s": float(np.mean(rt)),
                "std_runtime_s": float(np.std(rt, ddof=1)) if len(rt) > 1 else 0.0,
                "mean_eval_count": float(np.mean(fe)),
                "best_C": float(best_row["best_C"]),
                "best_gamma": float(best_row["best_gamma"]),
                "best_seed": int(best_row["seed"]),
            }
        )

    summary = pd.DataFrame(rows)
    if not summary.empty:
        summary = summary.sort_values(
            by=["mean_fitness", "median_fitness", "std_fitness"],
            ascending=[True, True, True],
        ).reset_index(drop=True)
        # Competition ranking (1, 2, ...); tied means get average rank display
        summary["rank"] = summary["mean_fitness"].rank(method="min", ascending=True).astype(int)
    return summary


def holm_bonferroni(p_values: List[float]) -> List[float]:
    """Apply Holm-Bonferroni step-down adjustment to a list of raw p-values."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda item: item[1])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank_idx, (orig_idx, p_val) in enumerate(indexed):
        factor = m - rank_idx
        adj = min(1.0, p_val * factor)
        running_max = max(running_max, adj)
        adjusted[orig_idx] = running_max
    return adjusted


def compute_wilcoxon_pairwise(
    runs_df: pd.DataFrame,
    alpha: float = ALPHA,
) -> pd.DataFrame:
    """Compute all pairwise Wilcoxon signed-rank tests on matched seeds with Holm correction."""
    completed = runs_df[runs_df["status"] == "completed"].copy()
    present_algos = [a for a in ALGORITHM_ORDER if a in set(completed["algorithm"])]
    pairs = list(combinations(present_algos, 2))

    raw_rows: List[Dict] = []
    raw_p_values: List[float] = []

    for algo_a, algo_b in pairs:
        sub_a = completed[completed["algorithm"] == algo_a].set_index("seed")["best_fitness"]
        sub_b = completed[completed["algorithm"] == algo_b].set_index("seed")["best_fitness"]
        common_seeds = sorted(set(sub_a.index).intersection(set(sub_b.index)))

        if len(common_seeds) == 0:
            raw_rows.append(
                {
                    "algorithm_a": algo_a,
                    "algorithm_b": algo_b,
                    "n_pairs": 0,
                    "n_nonzero_diffs": 0,
                    "statistic": float("nan"),
                    "p_raw": 1.0,
                    "mean_a": float("nan"),
                    "mean_b": float("nan"),
                    "diff_mean_a_minus_b": float("nan"),
                    "direction": "insufficient_data",
                    "note": "No matched seeds available",
                }
            )
            raw_p_values.append(1.0)
            continue

        x = sub_a.loc[common_seeds].to_numpy(dtype=np.float64)
        y = sub_b.loc[common_seeds].to_numpy(dtype=np.float64)
        diffs = x - y
        nonzero = int(np.count_nonzero(np.abs(diffs) > 1e-12))

        mean_a = float(np.mean(x))
        mean_b = float(np.mean(y))
        diff_mean = mean_a - mean_b

        if diff_mean < -1e-12:
            direction = f"{algo_a} < {algo_b} ({algo_a} lower fitness)"
        elif diff_mean > 1e-12:
            direction = f"{algo_b} < {algo_a} ({algo_b} lower fitness)"
        else:
            direction = "tie"

        if nonzero == 0:
            stat = 0.0
            p_raw = 1.0
            note = "All matched differences are zero (identical fitness across runs)."
        else:
            try:
                res = stats.wilcoxon(x, y, zero_method="wilcox", alternative="two-sided")
                stat = float(res.statistic)
                p_raw = float(res.pvalue)
                if np.isnan(p_raw):
                    p_raw = 1.0
                    note = "Wilcoxon test returned NaN (degenerate differences)."
                else:
                    note = "Two-sided Wilcoxon signed-rank test on matched seeds."
            except ValueError as exc:
                stat = 0.0
                p_raw = 1.0
                note = f"Wilcoxon fallback: {exc}"

        raw_rows.append(
            {
                "algorithm_a": algo_a,
                "algorithm_b": algo_b,
                "n_pairs": int(len(common_seeds)),
                "n_nonzero_diffs": nonzero,
                "statistic": stat,
                "p_raw": p_raw,
                "mean_a": mean_a,
                "mean_b": mean_b,
                "diff_mean_a_minus_b": diff_mean,
                "direction": direction,
                "note": note,
            }
        )
        raw_p_values.append(p_raw)

    adjusted_p = holm_bonferroni(raw_p_values)
    for row, p_adj in zip(raw_rows, adjusted_p):
        row["p_adjusted_holm"] = float(p_adj)
        row["significant_raw"] = bool(row["p_raw"] < alpha)
        row["significant_holm"] = bool(p_adj < alpha)
        row["alpha"] = float(alpha)

    return pd.DataFrame(raw_rows)


def compute_friedman_test(runs_df: pd.DataFrame, alpha: float = ALPHA) -> Dict:
    """Compute overall Friedman test across matched seeds for all algorithms."""
    completed = runs_df[runs_df["status"] == "completed"].copy()
    present_algos = [a for a in ALGORITHM_ORDER if a in set(completed["algorithm"])]
    if len(present_algos) < 3:
        return {
            "statistic": None,
            "p_value": None,
            "n_blocks": 0,
            "algorithms": present_algos,
            "alpha": float(alpha),
            "significant": False,
            "average_ranks": {},
            "note": "Friedman test requires at least 3 algorithms.",
        }

    pivot = completed.pivot_table(
        index="seed", columns="algorithm", values="best_fitness", aggfunc="first"
    ).dropna(subset=present_algos)

    if pivot.empty or len(pivot) < 2:
        return {
            "statistic": None,
            "p_value": None,
            "n_blocks": int(len(pivot)),
            "algorithms": present_algos,
            "alpha": float(alpha),
            "significant": False,
            "average_ranks": {},
            "note": "Insufficient complete matched seed blocks for Friedman test.",
        }

    samples = [pivot[a].to_numpy(dtype=np.float64) for a in present_algos]
    # Check if all values across all algorithms are identical
    if all(np.allclose(s, samples[0], atol=1e-12) for s in samples[1:]):
        stat, p_val = 0.0, 1.0
        note = "All algorithms achieved identical fitness across all matched runs."
    else:
        res = stats.friedmanchisquare(*samples)
        stat = float(res.statistic) if not np.isnan(res.statistic) else 0.0
        p_val = float(res.pvalue) if not np.isnan(res.pvalue) else 1.0
        note = "Omnibus Friedman chi-square test on matched seeds."

    # Average ranks (lower fitness = better = rank 1)
    rank_matrix = pivot[present_algos].rank(axis=1, method="average", ascending=True)
    avg_ranks = {a: round(float(rank_matrix[a].mean()), 4) for a in present_algos}

    return {
        "statistic": round(stat, 6),
        "p_value": float(p_val),
        "n_blocks": int(len(pivot)),
        "algorithms": present_algos,
        "alpha": float(alpha),
        "significant": bool(p_val < alpha),
        "average_ranks": avg_ranks,
        "note": note,
    }
