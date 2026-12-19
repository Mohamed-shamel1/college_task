"""Strict fitness-evaluation budget enforcement and optimization recorder."""

from __future__ import annotations

import time
from typing import Dict, List, Optional, Tuple

import numpy as np

from engine.datasets import PreparedDataset
from engine.models import decode_hyperparameters, evaluate_cv_fitness


class BudgetExhaustedError(Exception):
    """Raised internally to halt optimization once the exact evaluation budget is reached."""


class BudgetedObjective:
    """Wraps the CV fitness function with exact evaluation counting and recording.

    Notes on fairness:
    - Every objective call requested by an optimizer counts as 1 fitness evaluation,
      even if the same coordinates were previously evaluated (memoization only avoids
      redundant CPU time while preserving exact evaluation counts and histories).
    - No candidate evaluated beyond `eval_budget` is recorded or allowed to update
      the best-so-far solution.
    - `starting_positions` can be inspected to confirm shared initial populations.
    """

    def __init__(
        self,
        dataset: PreparedDataset,
        eval_budget: int,
        record_positions: bool = True,
        memoize: bool = True,
    ) -> None:
        self.dataset = dataset
        self.eval_budget = int(eval_budget)
        self.record_positions = record_positions
        self.memoize = memoize

        self._cache: Dict[Tuple[float, float], Tuple[float, Dict[str, float]]] = {}
        self.eval_count: int = 0
        self.start_time: float = time.perf_counter()

        self.best_fitness: float = float("inf")
        self.best_params: Optional[Dict[str, float]] = None
        self.best_eval_index: int = 0

        # Best-so-far convergence checkpoints (only appended when improving or at checkpoints)
        self.best_history: List[Dict] = []
        # Full or sampled evaluation trace for 2D search-space visualization
        self.trace: List[Dict] = []

    def __call__(self, solution: np.ndarray) -> float:
        if self.eval_count >= self.eval_budget:
            raise BudgetExhaustedError(
                f"Evaluation budget of {self.eval_budget} reached."
            )

        params = decode_hyperparameters(solution)
        cache_key = (round(params["log10_C"], 7), round(params["log10_gamma"], 7))

        if self.memoize and cache_key in self._cache:
            fitness, meta = self._cache[cache_key]
        else:
            fitness, meta = evaluate_cv_fitness(self.dataset, [params["log10_C"], params["log10_gamma"]])
            if self.memoize:
                self._cache[cache_key] = (fitness, meta)

        self.eval_count += 1
        elapsed = time.perf_counter() - self.start_time

        improved = fitness < self.best_fitness
        if improved:
            self.best_fitness = float(fitness)
            self.best_params = dict(meta)
            self.best_eval_index = self.eval_count

        if self.record_positions:
            self.trace.append(
                {
                    "eval": self.eval_count,
                    "fitness": round(float(fitness), 6),
                    "best_fitness": round(self.best_fitness, 6),
                    "log10_C": round(float(meta["log10_C"]), 5),
                    "log10_gamma": round(float(meta["log10_gamma"]), 5),
                    "C": float(f"{meta['C']:.6g}"),
                    "gamma": float(f"{meta['gamma']:.6g}"),
                    "improved": improved,
                    "elapsed_s": round(elapsed, 4),
                }
            )

        if improved or self.eval_count == 1 or self.eval_count == self.eval_budget:
            self.best_history.append(
                {
                    "eval": self.eval_count,
                    "best_fitness": round(self.best_fitness, 6),
                    "C": float(f"{self.best_params['C']:.6g}"),
                    "gamma": float(f"{self.best_params['gamma']:.6g}"),
                    "log10_C": round(float(self.best_params["log10_C"]), 5),
                    "log10_gamma": round(float(self.best_params["log10_gamma"]), 5),
                    "elapsed_s": round(elapsed, 4),
                }
            )

        return float(fitness)

    def get_best_so_far_curve(self, checkpoints: Optional[List[int]] = None) -> List[Dict]:
        """Return step-function best-so-far curve evaluated on a common FE axis."""
        if not self.best_history:
            return []

        if checkpoints is None:
            return list(self.best_history)

        curve: List[Dict] = []
        idx = 0
        current = self.best_history[0]
        for cp in checkpoints:
            while idx < len(self.best_history) and self.best_history[idx]["eval"] <= cp:
                current = self.best_history[idx]
                idx += 1
            curve.append(
                {
                    "eval": int(cp),
                    "best_fitness": current["best_fitness"],
                    "C": current["C"],
                    "gamma": current["gamma"],
                    "log10_C": current["log10_C"],
                    "log10_gamma": current["log10_gamma"],
                }
            )
        return curve

    @property
    def cache_hits_saved(self) -> int:
        return max(0, self.eval_count - len(self._cache))
