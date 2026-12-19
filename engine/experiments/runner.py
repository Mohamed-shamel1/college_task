"""Resumable experimental runner with matched seeds and shared initial populations."""

from __future__ import annotations

import json
import os
import platform
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import mealpy
import numpy as np
import pandas as pd
import scipy
import sklearn
from mealpy import FloatVar

from engine.algorithms import get_all_algorithm_specs, load_optimizer_class, verify_all_algorithms
from engine.analysis import (
    compute_friedman_test,
    compute_summary_statistics,
    compute_wilcoxon_pairwise,
)
from engine.configs import (
    ALGORITHM_ORDER,
    LOWER_BOUNDS,
    UPPER_BOUNDS,
    ExperimentProfile,
)
from engine.datasets import PreparedDataset, load_prepared_dataset
from engine.experiments.budget import BudgetedObjective, BudgetExhaustedError
from engine.models import evaluate_baseline_svm, evaluate_tuned_svm_on_test
from engine.schemas import (
    SCHEMA_VERSION,
    sync_profile_to_frontend,
    validate_experiment_bundle,
    write_json,
)
from engine.visualization import generate_all_figures


ROOT_DIR = Path(__file__).resolve().parents[2]
RESULTS_ROOT = ROOT_DIR / "results"
FRONTEND_DATA_DIR = ROOT_DIR / "frontend" / "public" / "data"


def generate_initial_population(pop_size: int, seed: int) -> np.ndarray:
    """Generate a deterministic shared initial population in log10 hyperparameter space."""
    rng = np.random.default_rng(seed)
    lb = np.asarray(LOWER_BOUNDS, dtype=np.float64)
    ub = np.asarray(UPPER_BOUNDS, dtype=np.float64)
    return rng.uniform(lb, ub, size=(pop_size, len(lb)))


def build_common_checkpoints(eval_budget: int, max_points: int = 60) -> List[int]:
    """Build an evenly spaced integer FE axis starting at 1 and ending at eval_budget."""
    if eval_budget <= max_points:
        return list(range(1, eval_budget + 1))
    pts = np.linspace(1, eval_budget, num=max_points)
    return sorted({int(round(p)) for p in pts} | {1, eval_budget})


def run_single_experiment(
    algorithm_key: str,
    profile: ExperimentProfile,
    seed: int,
    run_number: int,
    dataset: PreparedDataset,
    initial_pop: np.ndarray,
    checkpoints: List[int],
) -> Dict[str, Any]:
    """Execute one independent run with strict evaluation budget and shared initial population."""
    cls = load_optimizer_class(algorithm_key)
    objective = BudgetedObjective(
        dataset=dataset,
        eval_budget=profile.eval_budget,
        record_positions=profile.record_positions,
        memoize=True,
    )

    problem_dict = {
        "obj_func": objective,
        "bounds": FloatVar(lb=LOWER_BOUNDS, ub=UPPER_BOUNDS, name="svm_log_params"),
        "minmax": "min",
        "log_to": None,
        "save_population": False,
    }

    termination = {
        "max_fe": profile.eval_budget,
    }

    # Ensure deterministic NumPy seed inside the algorithm's RNG
    np.random.seed(seed)
    model = cls(epoch=profile.max_epochs, pop_size=profile.pop_size)

    status = "completed"
    error_message: Optional[str] = None
    stopped_by_guard = False

    t0 = time.perf_counter()
    try:
        model.solve(
            problem_dict,
            termination=termination,
            seed=seed,
            starting_solutions=initial_pop.copy(),
        )
    except BudgetExhaustedError:
        stopped_by_guard = True
    except Exception as exc:
        if objective.eval_count > 0 and objective.best_params is not None:
            status = "completed"
            error_message = f"Recovered after stopping exception: {exc}"
        else:
            status = "failed"
            error_message = f"{type(exc).__name__}: {exc}"

    elapsed = time.perf_counter() - t0
    best_params = objective.best_params or {
        "C": float("nan"),
        "gamma": float("nan"),
        "log10_C": float("nan"),
        "log10_gamma": float("nan"),
        "cv_f1_mean": float("nan"),
    }

    # Subsample trace only if extremely large, keeping all improving evaluations + endpoints
    trace = objective.trace
    if len(trace) > 250:
        keep_indices = {0, len(trace) - 1}
        for idx, pt in enumerate(trace):
            if pt.get("improved"):
                keep_indices.add(idx)
        step = max(1, len(trace) // 160)
        keep_indices.update(range(0, len(trace), step))
        trace = [trace[i] for i in sorted(keep_indices)]

    return {
        "algorithm": algorithm_key,
        "run_number": int(run_number),
        "seed": int(seed),
        "pop_size": int(profile.pop_size),
        "eval_budget": int(profile.eval_budget),
        "eval_count": int(objective.eval_count),
        "cache_hits_saved": int(objective.cache_hits_saved),
        "stopped_by_guard": bool(stopped_by_guard),
        "best_fitness": float(objective.best_fitness) if objective.best_params else float("nan"),
        "best_cv_f1": float(best_params["cv_f1_mean"]),
        "best_C": float(best_params["C"]),
        "best_gamma": float(best_params["gamma"]),
        "best_log10_C": float(best_params["log10_C"]),
        "best_log10_gamma": float(best_params["log10_gamma"]),
        "best_eval_index": int(objective.best_eval_index),
        "elapsed_s": round(elapsed, 4),
        "status": status,
        "error": error_message,
        "initial_pop_sample": [
            [round(float(row[0]), 5), round(float(row[1]), 5)] for row in initial_pop[: min(5, len(initial_pop))]
        ],
        "best_history": objective.best_history,
        "curve": objective.get_best_so_far_curve(checkpoints),
        "trace": trace,
    }


def _generate_findings(
    profile: ExperimentProfile,
    summary_df: pd.DataFrame,
    wilcoxon_df: pd.DataFrame,
    friedman: Dict[str, Any],
    model_evals: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Generate honest, data-driven findings without hardcoded winners or fabricated claims."""
    if summary_df.empty:
        return {"headline": "No completed runs available.", "bullets": []}

    top_row = summary_df.iloc[0]
    bottom_row = summary_df.iloc[-1]
    mean_spread = float(bottom_row["mean_fitness"] - top_row["mean_fitness"])

    n_sig_holm = int(wilcoxon_df["significant_holm"].sum()) if not wilcoxon_df.empty else 0
    n_pairs = int(len(wilcoxon_df)) if not wilcoxon_df.empty else 0

    best_std_row = summary_df.sort_values("std_fitness", ascending=True).iloc[0]
    fastest_row = summary_df.sort_values("mean_runtime_s", ascending=True).iloc[0]

    baseline = next((m for m in model_evals if m["algorithm"] == "Baseline"), None)
    best_model = max(model_evals, key=lambda m: m["test_f1"]) if model_evals else None

    if n_sig_holm == 0:
        stat_statement = (
            f"None of the {n_pairs} pairwise Wilcoxon signed-rank comparisons reached statistical "
            f"significance after Holm correction (α = {profile.alpha}). Therefore, observed mean "
            "fitness differences should not be interpreted as conclusive superiority."
        )
    else:
        stat_statement = (
            f"{n_sig_holm} of {n_pairs} pairwise Wilcoxon signed-rank comparisons reached "
            f"statistical significance after Holm correction (α = {profile.alpha})."
        )

    bullets = [
        {
            "category": "solution_quality",
            "text": (
                f"Lowest observed mean CV fitness was achieved by {top_row['algorithm']} "
                f"({top_row['mean_fitness']:.6f}, mean CV F1 = {top_row['mean_f1_cv']:.6f}), "
                f"with a mean spread of {mean_spread:.6f} across all five algorithms."
            ),
        },
        {
            "category": "stability",
            "text": (
                f"Smallest sample standard deviation across runs was observed for "
                f"{best_std_row['algorithm']} (SD = {best_std_row['std_fitness']:.6f})."
            ),
        },
        {
            "category": "runtime",
            "text": (
                f"Fastest average runtime per run was {fastest_row['algorithm']} "
                f"({fastest_row['mean_runtime_s']:.2f} s)."
            ),
        },
        {
            "category": "statistics",
            "text": stat_statement,
        },
    ]

    if friedman.get("p_value") is not None:
        bullets.append(
            {
                "category": "friedman",
                "text": (
                    f"Omnibus Friedman test across {friedman['n_blocks']} matched seed blocks yielded "
                    f"χ² = {friedman['statistic']:.4f}, p = {friedman['p_value']:.4f} "
                    f"({'significant' if friedman['significant'] else 'not significant'} at α = {profile.alpha})."
                ),
            }
        )

    if baseline and best_model:
        delta_f1 = best_model["test_f1"] - baseline["test_f1"]
        bullets.append(
            {
                "category": "test_evaluation",
                "text": (
                    f"On the untouched test set, Baseline SVM achieved F1 = {baseline['test_f1']:.4f} "
                    f"(ROC-AUC = {baseline['test_roc_auc']:.4f}), while CV-selected "
                    f"{best_model['model']} achieved F1 = {best_model['test_f1']:.4f} "
                    f"(ΔF1 = {delta_f1:+.4f}, ROC-AUC = {best_model['test_roc_auc']:.4f})."
                ),
            }
        )

    preliminary_note = (
        f"Note: These findings come from the '{profile.display_name}' profile "
        f"({profile.n_runs} runs, {profile.eval_budget} FE) and are preliminary. "
        "Run the Full Research profile (30 runs, 600 FE) for final statistical conclusions."
        if profile.is_preliminary
        else "Findings generated from the Full Research profile (30 independent runs, 600 FE each)."
    )

    return {
        "leading_algorithm": str(top_row["algorithm"]),
        "leading_statistically_confirmed": bool(n_sig_holm > 0 and friedman.get("significant", False)),
        "mean_spread": round(mean_spread, 6),
        "n_significant_pairs_holm": n_sig_holm,
        "n_total_pairs": n_pairs,
        "preliminary_note": preliminary_note,
        "bullets": bullets,
    }


def _build_available_profiles_manifest() -> List[Dict[str, Any]]:
    profiles: List[Dict[str, Any]] = []
    for name in ("full", "demo", "smoke"):
        bundle_path = RESULTS_ROOT / name / "experiment_bundle.json"
        if bundle_path.exists():
            try:
                with bundle_path.open("r", encoding="utf-8") as f:
                    b = json.load(f)
                profiles.append(
                    {
                        "name": name,
                        "display_name": b["profile"]["display_name"],
                        "n_runs": b["profile"]["n_runs"],
                        "pop_size": b["profile"]["pop_size"],
                        "eval_budget": b["profile"]["eval_budget"],
                        "is_preliminary": b["profile"]["is_preliminary"],
                        "generated_at": b["generated_at"],
                        "data_url": f"data/{name}/experiment_bundle.json",
                    }
                )
            except Exception:
                continue
    return profiles


def _worker_execute_task(
    args: Tuple[str, ExperimentProfile, int, int, List[int], str]
) -> Tuple[str, int, int, str, Dict[str, Any]]:
    """Top-level picklable worker for parallel execution of independent (algo, seed) runs."""
    algo, profile, seed, run_idx, checkpoints, ckpt_path_str = args
    # Keep BLAS/OpenMP single-threaded inside each worker to prevent oversubscription
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    os.environ.setdefault("MKL_NUM_THREADS", "1")
    dataset = load_prepared_dataset(cv_folds=profile.cv_folds)
    initial_pop = generate_initial_population(profile.pop_size, seed=seed)
    rec = run_single_experiment(
        algorithm_key=algo,
        profile=profile,
        seed=seed,
        run_number=run_idx,
        dataset=dataset,
        initial_pop=initial_pop,
        checkpoints=checkpoints,
    )
    write_json(Path(ckpt_path_str), rec)
    return algo, seed, run_idx, ckpt_path_str, rec


def run_profile_experiment(
    profile: ExperimentProfile,
    algorithms: Optional[List[str]] = None,
    resume: bool = True,
    sync_frontend: bool = True,
    generate_plots: bool = True,
    workers: int = 1,
) -> Tuple[Path, Dict[str, Any]]:
    """Run an entire experimental profile with checkpointing, analysis, plots, and export."""
    algos = algorithms or list(ALGORITHM_ORDER)
    out_dir = RESULTS_ROOT / profile.name
    ckpt_dir = out_dir / "checkpoints"
    out_dir.mkdir(parents=True, exist_ok=True)
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n=== Metaheuristic Optimization Lab | Profile: {profile.display_name} ({profile.name}) ===")
    print(f"Algorithms: {algos} | Runs: {profile.n_runs} | Pop: {profile.pop_size} | Budget: {profile.eval_budget} FE | Workers: {workers}")

    verified = verify_all_algorithms()
    dataset = load_prepared_dataset(cv_folds=profile.cv_folds)
    checkpoints = build_common_checkpoints(profile.eval_budget, max_points=60)

    all_records: List[Dict[str, Any]] = []
    pending_tasks: List[Tuple[str, ExperimentProfile, int, int, List[int], str]] = []

    for run_idx, seed in enumerate(profile.seeds, start=1):
        for algo in algos:
            ckpt_file = ckpt_dir / f"{algo}_seed_{seed:02d}.json"
            if resume and ckpt_file.exists():
                with ckpt_file.open("r", encoding="utf-8") as f:
                    rec = json.load(f)
                if rec.get("status") == "completed" and rec.get("eval_budget") == profile.eval_budget:
                    print(f"  [SKIP/RESUME] {algo} run {run_idx}/{profile.n_runs} (seed={seed}) -> fitness={rec['best_fitness']:.6f}", flush=True)
                    all_records.append(rec)
                    continue
            pending_tasks.append((algo, profile, seed, run_idx, checkpoints, str(ckpt_file)))

    total_tasks = len(all_records) + len(pending_tasks)
    completed_count = len(all_records)

    if pending_tasks:
        if workers <= 1:
            for algo, prof, seed, run_idx, cps, ckpt_path_str in pending_tasks:
                initial_pop = generate_initial_population(prof.pop_size, seed=seed)
                rec = run_single_experiment(
                    algorithm_key=algo,
                    profile=prof,
                    seed=seed,
                    run_number=run_idx,
                    dataset=dataset,
                    initial_pop=initial_pop,
                    checkpoints=cps,
                )
                write_json(Path(ckpt_path_str), rec)
                all_records.append(rec)
                completed_count += 1
                print(
                    f"  [DONE {completed_count:3d}/{total_tasks}] {algo:4s} run {run_idx:2d}/{profile.n_runs} (seed={seed:2d}) | "
                    f"FE={rec['eval_count']:3d} | fit={rec['best_fitness']:.6f} | "
                    f"C={rec['best_C']:.4g} | gamma={rec['best_gamma']:.4g} | {rec['elapsed_s']:.2f}s",
                    flush=True,
                )
        else:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                futures = [pool.submit(_worker_execute_task, task) for task in pending_tasks]
                for fut in as_completed(futures):
                    algo, seed, run_idx, _ckpt_path_str, rec = fut.result()
                    all_records.append(rec)
                    completed_count += 1
                    print(
                        f"  [DONE {completed_count:3d}/{total_tasks}] {algo:4s} run {run_idx:2d}/{profile.n_runs} (seed={seed:2d}) | "
                        f"FE={rec['eval_count']:3d} | fit={rec['best_fitness']:.6f} | "
                        f"C={rec['best_C']:.4g} | gamma={rec['best_gamma']:.4g} | {rec['elapsed_s']:.2f}s",
                        flush=True,
                    )

    # Sort deterministically by (run_number, algorithm order)
    algo_rank_idx = {a: i for i, a in enumerate(ALGORITHM_ORDER)}
    all_records.sort(key=lambda r: (int(r["seed"]), algo_rank_idx.get(r["algorithm"], 99)))

    # Tabular raw runs
    raw_rows = [
        {
            k: v
            for k, v in rec.items()
            if k not in ("best_history", "curve", "trace", "initial_pop_sample")
        }
        for rec in all_records
    ]
    runs_df = pd.DataFrame(raw_rows)
    runs_df.to_csv(out_dir / "runs_raw.csv", index=False)

    # Statistical analysis
    summary_df = compute_summary_statistics(runs_df)
    summary_df.to_csv(out_dir / "summary.csv", index=False)

    wilcoxon_df = compute_wilcoxon_pairwise(runs_df, alpha=profile.alpha)
    wilcoxon_df.to_csv(out_dir / "wilcoxon_pairwise.csv", index=False)

    friedman = compute_friedman_test(runs_df, alpha=profile.alpha)

    # Aggregate convergence curves on the common FE axis
    convergence_data: Dict[str, Dict[str, Any]] = {}
    individual_curves: Dict[str, List[List[Dict[str, Any]]]] = {}
    search_space_points: Dict[str, List[Dict[str, Any]]] = {}

    for algo in algos:
        algo_recs = [r for r in all_records if r["algorithm"] == algo and r["status"] == "completed"]
        if not algo_recs:
            continue
        matrix = np.array([[pt["best_fitness"] for pt in r["curve"]] for r in algo_recs], dtype=np.float64)
        mean_curve = np.mean(matrix, axis=0)
        std_curve = np.std(matrix, axis=0, ddof=1) if matrix.shape[0] > 1 else np.zeros_like(mean_curve)
        median_curve = np.median(matrix, axis=0)
        min_curve = np.min(matrix, axis=0)
        max_curve = np.max(matrix, axis=0)

        convergence_data[algo] = {
            "evals": checkpoints,
            "mean": [round(float(x), 6) for x in mean_curve],
            "std": [round(float(x), 6) for x in std_curve],
            "median": [round(float(x), 6) for x in median_curve],
            "min": [round(float(x), 6) for x in min_curve],
            "max": [round(float(x), 6) for x in max_curve],
        }
        individual_curves[algo] = [r["curve"] for r in algo_recs]

        # Collect search-space samples across runs (capped for compact plotting/JSON)
        pts: List[Dict[str, Any]] = []
        for r in algo_recs:
            for p in r["trace"]:
                pts.append(
                    {
                        "seed": r["seed"],
                        "log10_C": p["log10_C"],
                        "log10_gamma": p["log10_gamma"],
                        "fitness": p["fitness"],
                        "improved": p["improved"],
                    }
                )
        if len(pts) > 350:
            step = max(1, len(pts) // 350)
            best_pt = min(pts, key=lambda x: x["fitness"])
            pts = pts[::step] + [best_pt]
        search_space_points[algo] = pts

    # Final ML evaluation on untouched test set using CV-selected hyperparameters ONLY
    model_evals: List[Dict[str, Any]] = [evaluate_baseline_svm(dataset)]
    for _, row in summary_df.iterrows():
        algo = str(row["algorithm"])
        model_evals.append(
            evaluate_tuned_svm_on_test(
                dataset=dataset,
                C=float(row["best_C"]),
                gamma=float(row["best_gamma"]),
                label=algo,
                cv_fitness=float(row["best_fitness"]),
            )
        )
    pd.DataFrame(
        [
            {k: v for k, v in m.items() if k not in ("confusion_matrix", "roc_curve")}
            for m in model_evals
        ]
    ).to_csv(out_dir / "model_evaluation.csv", index=False)

    # Generate publication-quality figures (PNG + SVG)
    figure_files: List[str] = []
    if generate_plots:
        fig_dir = out_dir / "figures"
        figure_files = generate_all_figures(
            out_dir=fig_dir,
            profile_name=profile.name,
            runs_df=runs_df,
            summary_df=summary_df,
            wilcoxon_df=wilcoxon_df,
            convergence_data=convergence_data,
            individual_curves=individual_curves,
            model_evals=model_evals,
            search_space_points=search_space_points,
        )

    findings = _generate_findings(profile, summary_df, wilcoxon_df, friedman, model_evals)

    bundle = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "profile": profile.to_dict(),
        "environment": {
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "mealpy_version": str(mealpy.__version__),
            "sklearn_version": str(sklearn.__version__),
            "numpy_version": str(np.__version__),
            "pandas_version": str(pd.__version__),
            "scipy_version": str(scipy.__version__),
            "verified_algorithms": verified,
        },
        "dataset": dataset.metadata,
        "algorithms": get_all_algorithm_specs(),
        "checkpoints": checkpoints,
        "summary": summary_df.to_dict(orient="records"),
        "raw_runs": raw_rows,
        "statistics": {
            "alpha": profile.alpha,
            "std_definition": "Sample standard deviation (ddof=1)",
            "ranking_criterion": "Mean final fitness ascending (lower is better)",
            "wilcoxon_pairwise": wilcoxon_df.to_dict(orient="records"),
            "friedman": friedman,
        },
        "convergence": convergence_data,
        "search_space_samples": search_space_points,
        "model_evaluation": model_evals,
        "recordings": all_records,
        "figures": [Path(p).name for p in figure_files],
        "findings": findings,
    }

    validate_experiment_bundle(bundle)
    bundle_path = out_dir / "experiment_bundle.json"
    write_json(bundle_path, bundle)

    if sync_frontend:
        available = _build_available_profiles_manifest()
        sync_profile_to_frontend(profile.name, out_dir, FRONTEND_DATA_DIR, available)

    print(f"\n[SAVED] {bundle_path}")
    print(f"[FIGURES] {len(figure_files)} files generated in {out_dir / 'figures'}")
    print(f"[LEADING OBSERVED] {findings['leading_algorithm']} (statistically confirmed: {findings['leading_statistically_confirmed']})")
    return bundle_path, bundle
