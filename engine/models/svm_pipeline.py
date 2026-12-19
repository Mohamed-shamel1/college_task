"""SVM (RBF) pipeline, log-space hyperparameter decoding, and fitness evaluation."""

from __future__ import annotations

from typing import Dict, Tuple

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from engine.configs import (
    C_MAX,
    C_MIN,
    GAMMA_MAX,
    GAMMA_MIN,
    LOG10_C_BOUNDS,
    LOG10_GAMMA_BOUNDS,
    POSITIVE_CLASS_VALUE,
)
from engine.datasets import PreparedDataset


def decode_hyperparameters(position: np.ndarray | list | tuple) -> Dict[str, float]:
    """Convert a 2D log10-space vector [log10(C), log10(gamma)] to valid SVM parameters."""
    arr = np.asarray(position, dtype=np.float64).ravel()
    if arr.size != 2:
        raise ValueError(f"Expected 2D position [log10_C, log10_gamma], got shape {arr.shape}")

    log_c = float(np.clip(arr[0], LOG10_C_BOUNDS[0], LOG10_C_BOUNDS[1]))
    log_g = float(np.clip(arr[1], LOG10_GAMMA_BOUNDS[0], LOG10_GAMMA_BOUNDS[1]))

    c_val = float(np.clip(10.0 ** log_c, C_MIN, C_MAX))
    gamma_val = float(np.clip(10.0 ** log_g, GAMMA_MIN, GAMMA_MAX))

    return {
        "log10_C": log_c,
        "log10_gamma": log_g,
        "C": c_val,
        "gamma": gamma_val,
    }


def build_svm_pipeline(C: float = 1.0, gamma: str | float = "scale") -> Pipeline:
    """Create the StandardScaler + SVC(RBF) pipeline."""
    return Pipeline(
        [
            ("scaler", StandardScaler()),
            (
                "svm",
                SVC(
                    kernel="rbf",
                    C=C,
                    gamma=gamma,
                    random_state=42,
                ),
            ),
        ]
    )


def evaluate_cv_fitness(
    dataset: PreparedDataset,
    position: np.ndarray | list | tuple,
) -> Tuple[float, Dict[str, float]]:
    """Compute minimization fitness = 1 - mean 5-fold CV F1 score (malignant=1)."""
    params = decode_hyperparameters(position)
    pipeline = build_svm_pipeline(C=params["C"], gamma=params["gamma"])
    scores = cross_val_score(
        pipeline,
        dataset.X_train,
        dataset.y_train,
        cv=dataset.cv_splits,
        scoring="f1",
        n_jobs=1,
    )
    mean_f1 = float(np.mean(scores))
    fitness = float(1.0 - mean_f1)
    return fitness, {
        **params,
        "cv_f1_mean": mean_f1,
        "cv_f1_std": float(np.std(scores, ddof=1)) if len(scores) > 1 else 0.0,
    }


def evaluate_baseline_svm(dataset: PreparedDataset) -> Dict:
    """Evaluate default scikit-learn SVC(C=1.0, gamma='scale', kernel='rbf')."""
    pipeline = build_svm_pipeline(C=1.0, gamma="scale")
    cv_scores = cross_val_score(
        pipeline,
        dataset.X_train,
        dataset.y_train,
        cv=dataset.cv_splits,
        scoring="f1",
        n_jobs=1,
    )
    cv_f1_mean = float(np.mean(cv_scores))
    cv_fitness = float(1.0 - cv_f1_mean)

    # Fit on full training set, evaluate once on untouched test set
    pipeline.fit(dataset.X_train, dataset.y_train)
    metrics = compute_test_metrics(pipeline, dataset.X_test, dataset.y_test)

    # Effective gamma for 'scale' on scaled training data (var ≈ 1 per feature)
    effective_gamma = 1.0 / float(dataset.X_train.shape[1])

    return {
        "model": "Baseline SVM",
        "algorithm": "Baseline",
        "C": 1.0,
        "gamma": "scale",
        "effective_gamma": effective_gamma,
        "cv_fitness": cv_fitness,
        "cv_f1_mean": cv_f1_mean,
        "cv_f1_std": float(np.std(cv_scores, ddof=1)),
        **metrics,
    }


def evaluate_tuned_svm_on_test(
    dataset: PreparedDataset,
    C: float,
    gamma: float,
    label: str,
    cv_fitness: float,
) -> Dict:
    """Refit selected hyperparameters on full training set and evaluate on untouched test set."""
    pipeline = build_svm_pipeline(C=C, gamma=gamma)
    pipeline.fit(dataset.X_train, dataset.y_train)
    metrics = compute_test_metrics(pipeline, dataset.X_test, dataset.y_test)
    return {
        "model": f"{label}-Optimized SVM",
        "algorithm": label,
        "C": float(C),
        "gamma": float(gamma),
        "log10_C": float(np.log10(C)),
        "log10_gamma": float(np.log10(gamma)),
        "cv_fitness": float(cv_fitness),
        "cv_f1_mean": float(1.0 - cv_fitness),
        **metrics,
    }


def compute_test_metrics(pipeline: Pipeline, X_test: np.ndarray, y_test: np.ndarray) -> Dict:
    """Compute test-set classification metrics and ROC curve points."""
    y_pred = pipeline.predict(X_test)
    decision_scores = pipeline.decision_function(X_test)

    cm = confusion_matrix(y_test, y_pred, labels=[0, 1])
    fpr, tpr, thresholds = roc_curve(y_test, decision_scores, pos_label=POSITIVE_CLASS_VALUE)

    return {
        "test_accuracy": float(accuracy_score(y_test, y_pred)),
        "test_precision": float(precision_score(y_test, y_pred, pos_label=POSITIVE_CLASS_VALUE, zero_division=0)),
        "test_recall": float(recall_score(y_test, y_pred, pos_label=POSITIVE_CLASS_VALUE, zero_division=0)),
        "test_f1": float(f1_score(y_test, y_pred, pos_label=POSITIVE_CLASS_VALUE, zero_division=0)),
        "test_roc_auc": float(roc_auc_score(y_test, decision_scores)),
        "confusion_matrix": {
            "tn": int(cm[0, 0]),
            "fp": int(cm[0, 1]),
            "fn": int(cm[1, 0]),
            "tp": int(cm[1, 1]),
            "matrix": [[int(cm[0, 0]), int(cm[0, 1])], [int(cm[1, 0]), int(cm[1, 1])]],
        },
        "roc_curve": {
            "fpr": [round(float(x), 6) for x in fpr],
            "tpr": [round(float(x), 6) for x in tpr],
        },
    }
