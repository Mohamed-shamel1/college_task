"""Automated unit and integration tests for Metaheuristic Optimization Lab engine."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from engine.algorithms import verify_all_algorithms
from engine.analysis import (
    compute_friedman_test,
    compute_summary_statistics,
    compute_wilcoxon_pairwise,
    holm_bonferroni,
)
from engine.configs import ALGORITHM_ORDER, C_MAX, C_MIN, GAMMA_MAX, GAMMA_MIN, get_profile
from engine.datasets import load_prepared_dataset
from engine.experiments import (
    BudgetedObjective,
    build_common_checkpoints,
    generate_initial_population,
    run_single_experiment,
)
from engine.models import decode_hyperparameters, evaluate_baseline_svm, evaluate_cv_fitness
from engine.schemas import SCHEMA_VERSION, validate_experiment_bundle


def test_verify_all_five_algorithms():
    report = verify_all_algorithms()
    assert list(report.keys()) == ALGORITHM_ORDER
    for key in ALGORITHM_ORDER:
        assert report[key]["status"] == "verified"


def test_dataset_mapping_and_isolation():
    ds = load_prepared_dataset()
    assert ds.X_train.shape[1] == 30
    assert ds.X_train.shape[0] + ds.X_test.shape[0] == 569
    assert ds.metadata["missing_values"] == 0
    assert ds.target_names == ["benign", "malignant"]
    # Malignant is positive class 1 (212 total in WDBC, 357 benign)
    assert int((ds.y_train == 1).sum() + (ds.y_test == 1).sum()) == 212
    assert int((ds.y_train == 0).sum() + (ds.y_test == 0).sum()) == 357
    # Fixed CV splits reference only training indices
    for tr_idx, va_idx in ds.cv_splits:
        assert len(set(tr_idx).intersection(set(va_idx))) == 0
        assert tr_idx.max() < len(ds.X_train)
        assert va_idx.max() < len(ds.X_train)


def test_hyperparameter_decoding_bounds():
    low = decode_hyperparameters([-100.0, -100.0])
    assert low["C"] == pytest.approx(C_MIN)
    assert low["gamma"] == pytest.approx(GAMMA_MIN)

    high = decode_hyperparameters([100.0, 100.0])
    assert high["C"] == pytest.approx(C_MAX)
    assert high["gamma"] == pytest.approx(GAMMA_MAX)

    mid = decode_hyperparameters([0.0, -2.0])
    assert mid["C"] == pytest.approx(1.0)
    assert mid["gamma"] == pytest.approx(0.01)


def test_fitness_function_range_and_baseline():
    ds = load_prepared_dataset()
    fitness, meta = evaluate_cv_fitness(ds, [0.0, -1.5])
    assert 0.0 <= fitness <= 1.0
    assert fitness == pytest.approx(1.0 - meta["cv_f1_mean"])

    baseline = evaluate_baseline_svm(ds)
    assert baseline["algorithm"] == "Baseline"
    assert 0.0 <= baseline["test_f1"] <= 1.0
    assert 0.0 <= baseline["test_roc_auc"] <= 1.0
    cm = baseline["confusion_matrix"]
    assert cm["tn"] + cm["fp"] + cm["fn"] + cm["tp"] == len(ds.y_test)


def test_budget_enforcement():
    ds = load_prepared_dataset()
    obj = BudgetedObjective(dataset=ds, eval_budget=5, record_positions=True)
    for i in range(5):
        val = obj([0.0, -2.0 + 0.1 * i])
        assert 0.0 <= val <= 1.0
    assert obj.eval_count == 5
    with pytest.raises(Exception):
        obj([1.0, -1.0])
    assert obj.eval_count == 5


def test_initial_population_reproducibility():
    p1 = generate_initial_population(10, seed=7)
    p2 = generate_initial_population(10, seed=7)
    p3 = generate_initial_population(10, seed=8)
    np.testing.assert_allclose(p1, p2)
    assert not np.allclose(p1, p3)


def test_holm_bonferroni_and_zero_diffs():
    adj = holm_bonferroni([0.01, 0.04, 0.20, 0.50])
    assert adj[0] == pytest.approx(0.04)
    assert adj[1] == pytest.approx(0.12)
    assert adj[2] == pytest.approx(0.40)
    assert adj[3] == pytest.approx(0.50)

    # Identical runs should produce p_raw = 1.0, p_adj = 1.0 without crashing
    rows = []
    for algo in ALGORITHM_ORDER:
        for seed in range(5):
            rows.append(
                {
                    "algorithm": algo,
                    "seed": seed,
                    "status": "completed",
                    "best_fitness": 0.05,
                    "elapsed_s": 1.0,
                    "eval_count": 30,
                    "best_C": 1.0,
                    "best_gamma": 0.01,
                }
            )
    df = pd.DataFrame(rows)
    summary = compute_summary_statistics(df)
    assert len(summary) == 5
    wilc = compute_wilcoxon_pairwise(df)
    assert len(wilc) == 10
    assert (wilc["p_raw"] == 1.0).all()
    assert (wilc["significant_holm"] == False).all()  # noqa: E712
    friedman = compute_friedman_test(df)
    assert friedman["p_value"] == 1.0
    assert friedman["significant"] is False


def test_single_run_all_algorithms_small_budget():
    ds = load_prepared_dataset()
    profile = get_profile("smoke")
    init_pop = generate_initial_population(profile.pop_size, seed=0)
    cps = build_common_checkpoints(profile.eval_budget, max_points=10)
    for algo in ALGORITHM_ORDER:
        rec = run_single_experiment(
            algorithm_key=algo,
            profile=profile,
            seed=0,
            run_number=1,
            dataset=ds,
            initial_pop=init_pop,
            checkpoints=cps,
        )
        assert rec["status"] == "completed", f"{algo} failed: {rec.get('error')}"
        assert rec["error"] is None, f"{algo} reported error: {rec.get('error')}"
        assert rec["eval_count"] == profile.eval_budget, (
            f"{algo} did not use full budget: {rec['eval_count']} != {profile.eval_budget}"
        )
        assert 0.0 <= rec["best_fitness"] <= 1.0


def test_bundle_validator_rejects_budget_overflow():
    bad = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": "2026-01-01T00:00:00Z",
        "profile": {"eval_budget": 10},
        "environment": {},
        "dataset": {},
        "algorithms": [],
        "summary": [{"algorithm": "BBOA"}],
        "statistics": {},
        "convergence": {},
        "model_evaluation": [],
        "recordings": [{"algorithm": "BBOA", "seed": 0, "eval_count": 11}],
        "findings": {},
    }
    with pytest.raises(ValueError, match="exceeded budget"):
        validate_experiment_bundle(bad)
