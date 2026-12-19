"""Wisconsin Diagnostic Breast Cancer (WDBC) dataset loader and metadata."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import StratifiedKFold, train_test_split

from engine.configs import CV_FOLDS, CV_SEED, DATA_SPLIT_SEED, POSITIVE_CLASS_VALUE, TEST_SIZE


@dataclass(frozen=True)
class PreparedDataset:
    """Stratified train/test split with fixed CV folds and explicit class mapping."""

    X_train: np.ndarray
    X_test: np.ndarray
    y_train: np.ndarray
    y_test: np.ndarray
    feature_names: List[str]
    target_names: List[str]  # ["benign", "malignant"] mapped to [0, 1]
    cv_splits: List[Tuple[np.ndarray, np.ndarray]]
    metadata: Dict


def load_prepared_dataset(
    test_size: float = TEST_SIZE,
    split_seed: int = DATA_SPLIT_SEED,
    cv_folds: int = CV_FOLDS,
    cv_seed: int = CV_SEED,
) -> PreparedDataset:
    """Load WDBC and map malignant tumors explicitly to positive class 1.

    In scikit-learn's load_breast_cancer(), raw target 0 = malignant and 1 = benign.
    We invert the encoding so that:
        0 = Benign (negative class)
        1 = Malignant (positive class, for F1 / precision / recall / ROC-AUC)
    """
    raw = load_breast_cancer(as_frame=False)
    X = np.asarray(raw.data, dtype=np.float64)
    raw_y = np.asarray(raw.target, dtype=np.int64)

    # Verify raw label semantics before remapping
    assert str(raw.target_names[0]).lower() == "malignant", (
        f"Expected raw target 0 to be 'malignant', got '{raw.target_names[0]}'"
    )
    y = (raw_y == 0).astype(np.int64)

    n_samples, n_features = X.shape
    missing_count = int(np.isnan(X).sum())
    n_malignant = int((y == POSITIVE_CLASS_VALUE).sum())
    n_benign = int((y == 0).sum())

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        stratify=y,
        random_state=split_seed,
    )

    skf = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=cv_seed)
    cv_splits = [(tr_idx, va_idx) for tr_idx, va_idx in skf.split(X_train, y_train)]

    feature_names = [str(name) for name in raw.feature_names]
    metadata = {
        "name": "Wisconsin Diagnostic Breast Cancer (WDBC)",
        "source": "sklearn.datasets.load_breast_cancer",
        "disclaimer": (
            "Educational research experiment only — not a clinical diagnostic tool."
        ),
        "n_samples": n_samples,
        "n_features": n_features,
        "missing_values": missing_count,
        "class_mapping": {
            "0": "Benign (negative class)",
            "1": "Malignant (positive class)",
        },
        "class_distribution": {
            "total": {"benign": n_benign, "malignant": n_malignant},
            "train": {
                "benign": int((y_train == 0).sum()),
                "malignant": int((y_train == 1).sum()),
                "total": int(len(y_train)),
            },
            "test": {
                "benign": int((y_test == 0).sum()),
                "malignant": int((y_test == 1).sum()),
                "total": int(len(y_test)),
            },
        },
        "split": {
            "method": "Stratified train/test split",
            "test_size": test_size,
            "train_size": round(1.0 - test_size, 4),
            "random_seed": split_seed,
        },
        "cross_validation": {
            "method": "StratifiedKFold",
            "n_splits": cv_folds,
            "shuffle": True,
            "random_seed": cv_seed,
        },
        "feature_groups": {
            "mean": feature_names[0:10],
            "standard_error": feature_names[10:20],
            "worst": feature_names[20:30],
        },
        "feature_names": feature_names,
        "preprocessing": (
            "StandardScaler fitted strictly inside each cross-validation fold "
            "using a scikit-learn Pipeline to prevent data leakage."
        ),
    }

    return PreparedDataset(
        X_train=X_train,
        X_test=X_test,
        y_train=y_train,
        y_test=y_test,
        feature_names=feature_names,
        target_names=["benign", "malignant"],
        cv_splits=cv_splits,
        metadata=metadata,
    )
