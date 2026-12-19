"""Experiment profiles and global scientific configuration."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, List, Tuple


DATASET_NAME = "Wisconsin Diagnostic Breast Cancer (WDBC)"
MODEL_NAME = "SVM (RBF Kernel) + StandardScaler Pipeline"
POSITIVE_CLASS_LABEL = "Malignant"
POSITIVE_CLASS_VALUE = 1
TEST_SIZE = 0.2
DATA_SPLIT_SEED = 42
CV_FOLDS = 5
CV_SEED = 42
ALPHA = 0.05

# Search bounds in original and log10 space
C_MIN = 0.001
C_MAX = 1000.0
GAMMA_MIN = 0.00001
GAMMA_MAX = 10.0

LOG10_C_BOUNDS: Tuple[float, float] = (-3.0, 3.0)      # [10^-3, 10^3]
LOG10_GAMMA_BOUNDS: Tuple[float, float] = (-5.0, 1.0)  # [10^-5, 10^1]

LOWER_BOUNDS: List[float] = [LOG10_C_BOUNDS[0], LOG10_GAMMA_BOUNDS[0]]
UPPER_BOUNDS: List[float] = [LOG10_C_BOUNDS[1], LOG10_GAMMA_BOUNDS[1]]

ALGORITHM_ORDER: List[str] = ["BBOA", "APO", "SBOA", "AOO", "GJA"]

ALGORITHM_COLORS: Dict[str, str] = {
    "BBOA": "#A47551",
    "APO": "#527CBA",
    "SBOA": "#398A70",
    "AOO": "#D89A43",
    "GJA": "#9073BB",
}


@dataclass(frozen=True)
class ExperimentProfile:
    """Configuration for a reproducible experimental profile."""

    name: str
    display_name: str
    description: str
    n_runs: int
    pop_size: int
    eval_budget: int
    max_epochs: int
    seeds: Tuple[int, ...]
    cv_folds: int = CV_FOLDS
    alpha: float = ALPHA
    record_positions: bool = True
    is_preliminary: bool = True

    def to_dict(self) -> dict:
        data = asdict(self)
        data["seeds"] = list(self.seeds)
        data["bounds"] = {
            "C": [C_MIN, C_MAX],
            "gamma": [GAMMA_MIN, GAMMA_MAX],
            "log10_C": list(LOG10_C_BOUNDS),
            "log10_gamma": list(LOG10_GAMMA_BOUNDS),
        }
        data["data_split_seed"] = DATA_SPLIT_SEED
        data["test_size"] = TEST_SIZE
        data["cv_seed"] = CV_SEED
        data["positive_class"] = POSITIVE_CLASS_LABEL
        return data


PROFILES: Dict[str, ExperimentProfile] = {
    "smoke": ExperimentProfile(
        name="smoke",
        display_name="Smoke Test",
        description="Integration verification profile (2 runs, small population and budget).",
        n_runs=2,
        pop_size=10,
        eval_budget=30,
        max_epochs=25,
        seeds=(0, 1),
        record_positions=True,
        is_preliminary=True,
    ),
    "demo": ExperimentProfile(
        name="demo",
        display_name="Quick Demo",
        description="Classroom demonstration profile (5 runs, reduced evaluation budget).",
        n_runs=5,
        pop_size=12,
        eval_budget=120,
        max_epochs=60,
        seeds=tuple(range(5)),
        record_positions=True,
        is_preliminary=True,
    ),
    "full": ExperimentProfile(
        name="full",
        display_name="Full Research",
        description="Full research experiment (30 independent runs, 600 fitness evaluations each).",
        n_runs=30,
        pop_size=20,
        eval_budget=600,
        max_epochs=200,
        seeds=tuple(range(30)),
        record_positions=True,
        is_preliminary=False,
    ),
}


def get_profile(name: str) -> ExperimentProfile:
    key = name.strip().lower()
    if key not in PROFILES:
        raise ValueError(f"Unknown profile '{name}'. Choose from: {list(PROFILES.keys())}")
    return PROFILES[key]
