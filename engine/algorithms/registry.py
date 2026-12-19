"""Registry of the five verified MEALPY metaheuristic algorithms and metadata."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from importlib import import_module
from typing import Any, Dict, List, Type

import mealpy

from engine.configs import ALGORITHM_COLORS, ALGORITHM_ORDER


@dataclass(frozen=True)
class AlgorithmSpec:
    """Verified metadata and MEALPY import specification for an optimizer."""

    key: str
    full_name: str
    year: int
    module_path: str
    class_name: str
    inspiration: str
    color: str
    doi: str
    paper_title: str
    authors: str
    venue: str
    mealpy_docs_url: str
    summary: str
    exploration_mechanism: str
    exploitation_mechanism: str
    advantages: List[str]
    limitations: List[str]
    pseudocode: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


ALGORITHM_SPECS: Dict[str, AlgorithmSpec] = {
    "BBOA": AlgorithmSpec(
        key="BBOA",
        full_name="Brown-Bear Optimization Algorithm",
        year=2023,
        module_path="mealpy.bio_based.BBOA",
        class_name="OriginalBBOA",
        inspiration="Brown bear pedal scent-marking and sniffing behavior",
        color=ALGORITHM_COLORS["BBOA"],
        doi="https://www.riverpublishers.com/research_details.php?book_id=1083",
        paper_title="A Novel Brown-bear Optimization Algorithm for Solving Economic Dispatch Problem",
        authors="Prakash, T., Singh, P. P., Singh, V. P., & Singh, S. N.",
        venue="Advanced Control & Optimization Paradigms for Energy System Operation and Management, pp. 137–164, River Publishers",
        mealpy_docs_url="https://mealpy.readthedocs.io/en/latest/pages/models/mealpy.bio_based.html",
        summary=(
            "Inspired by how brown bears communicate territory via pedal scent-marking "
            "and track other bears using their acute sense of smell."
        ),
        exploration_mechanism=(
            "Pedal scent-marking phases combine characteristic gait stepping and foot-twisting "
            "movements to scatter candidate solutions across the search space."
        ),
        exploitation_mechanism=(
            "Sniffing behavior draws candidate bears toward stronger scent trails based on "
            "comparisons with the best, worst, and peer solutions."
        ),
        advantages=[
            "Simple parameter interface requiring only population size and epochs/termination.",
            "Balanced phase transitions between pedal marking and sniffing.",
        ],
        limitations=[
            "Performance depends on the fitness landscape geometry.",
            "Originally introduced on economic dispatch problems rather than ML tuning.",
        ],
        pseudocode=[
            "Initialize population X of N brown bears inside bounds",
            "Evaluate fitness of each bear; record g_best and g_worst",
            "while FE < budget:",
            "    for each bear i:",
            "        if early phase: apply pedal scent-marking update",
            "        else: apply sniffing update comparing peer, g_best, g_worst",
            "        clip to bounds and evaluate fitness",
            "        keep better position (greedy selection)",
            "return g_best",
        ],
    ),
    "APO": AlgorithmSpec(
        key="APO",
        full_name="Artificial Protozoa Optimizer",
        year=2024,
        module_path="mealpy.bio_based.APO",
        class_name="OriginalAPO",
        inspiration="Foraging, dormancy, and reproduction of single-celled protozoa",
        color=ALGORITHM_COLORS["APO"],
        doi="https://doi.org/10.1016/j.knosys.2024.111737",
        paper_title="Artificial Protozoa Optimizer (APO): A novel bio-inspired metaheuristic algorithm for engineering optimization",
        authors="Wang, X., Snášel, V., Mirjalili, S., Pan, J. S., Kong, L., & Shehadeh, H. A.",
        venue="Knowledge-Based Systems, Vol. 295, 111737",
        mealpy_docs_url="https://mealpy.readthedocs.io/en/latest/pages/models/mealpy.bio_based.html",
        summary=(
            "Models survival strategies of protozoa through autotrophic/heterotrophic foraging, "
            "dormancy during harsh conditions, and binary-fission-inspired reproduction."
        ),
        exploration_mechanism=(
            "Autotrophic foraging and dormancy introduce broad diversity by moving candidates "
            "toward peer neighborhoods or re-sampling dormant agents."
        ),
        exploitation_mechanism=(
            "Heterotrophic foraging and reproduction refine positions near high-quality "
            "regions and successful neighboring solutions."
        ),
        advantages=[
            "Rich multi-behavior search combining foraging, dormancy, and reproduction.",
            "Explicit dormancy/reproduction mechanism can escape stagnation.",
        ],
        limitations=[
            "Multiple internal branching conditions increase per-iteration complexity.",
            "Effectiveness on low-dimensional ML tuning must be verified empirically.",
        ],
        pseudocode=[
            "Initialize population X of N protozoa inside bounds",
            "Evaluate fitness of each protozoan; sort population",
            "while FE < budget:",
            "    Compute dormancy/reproduction fraction and foraging probability",
            "    for each protozoan i:",
            "        if selected for dormancy/reproduction:",
            "            apply dormancy re-sampling or reproduction perturbation",
            "        else:",
            "            apply autotrophic (global) or heterotrophic (local) foraging",
            "        clip to bounds, evaluate fitness, update if improved",
            "return g_best",
        ],
    ),
    "SBOA": AlgorithmSpec(
        key="SBOA",
        full_name="Secretary Bird Optimization Algorithm",
        year=2024,
        module_path="mealpy.bio_based.SBOA",
        class_name="OriginalSBOA",
        inspiration="Secretary bird hunting strategy and predator-escape behavior",
        color=ALGORITHM_COLORS["SBOA"],
        doi="https://doi.org/10.1007/s10462-024-10729-y",
        paper_title="Secretary bird optimization algorithm: a new metaheuristic for solving global optimization problems",
        authors="Fu, Y., Liu, D., Chen, J., & He, L.",
        venue="Artificial Intelligence Review, Vol. 57, Article 123",
        mealpy_docs_url="https://mealpy.readthedocs.io/en/latest/pages/models/mealpy.bio_based.html",
        summary=(
            "Simulates the secretary bird's multi-stage hunting of prey (searching, consuming, "
            "attacking with Lévy-like steps) and its escape strategies when threatened."
        ),
        exploration_mechanism=(
            "Three-stage hunting search combines differential movement, Brownian-like steps, "
            "and Lévy flights to traverse wide regions of the parameter space."
        ),
        exploitation_mechanism=(
            "Predator-escape phases guide candidates toward camouflage shelters or safe regions "
            "around the current best solution."
        ),
        advantages=[
            "Combines differential steps, Brownian motion, and Lévy flights.",
            "Designed to adapt search scale across the optimization timeline.",
        ],
        limitations=[
            "Multiple phases per iteration can consume the evaluation budget faster per epoch.",
            "Benchmark success does not guarantee superiority on SVM hyperparameter tuning.",
        ],
        pseudocode=[
            "Initialize population X of N secretary birds inside bounds",
            "Evaluate fitness of each bird; record g_best",
            "while FE < budget:",
            "    Phase 1 (Exploration / Hunting): update using search, consume, or attack rule",
            "    Phase 2 (Exploitation / Escape): update using camouflage or fleeing rule",
            "    clip to bounds and evaluate fitness",
            "    retain strictly better candidate solutions",
            "return g_best",
        ],
    ),
    "AOO": AlgorithmSpec(
        key="AOO",
        full_name="Animated Oat Optimization Algorithm",
        year=2025,
        module_path="mealpy.bio_based.AOO",
        class_name="OriginalAOO",
        inspiration="Dispersal, hygroscopic motion, and propulsion of wild animated oat seeds",
        color=ALGORITHM_COLORS["AOO"],
        doi="https://doi.org/10.1016/j.knosys.2025.113589",
        paper_title="The Animated Oat Optimization Algorithm: A nature-inspired metaheuristic for engineering optimization and a case study on Wireless Sensor Networks",
        authors="Wang, R.-B., Hu, R.-B., Geng, F.-D., Xu, L., Chu, S.-C., Pan, J.-S., Meng, Z.-Y., & Mirjalili, S.",
        venue="Knowledge-Based Systems, Vol. 318, 113589",
        mealpy_docs_url="https://mealpy.readthedocs.io/en/latest/pages/models/mealpy.bio_based.html",
        summary=(
            "Mimics wild oat seed dispersal driven by wind/natural forces, humidity-induced "
            "hygroscopic twisting, and elastic energy storage followed by propulsion."
        ),
        exploration_mechanism=(
            "Natural dispersal and obstacle-triggered propulsion launch candidate seeds into "
            "unexplored regions of the hyperparameter domain."
        ),
        exploitation_mechanism=(
            "Hygroscopic rolling adjusts seed positions gradually near promising soil sites "
            "(low-fitness hyperparameter combinations)."
        ),
        advantages=[
            "Distinct movement dynamics inspired by passive plant dispersal.",
            "Lightweight structure suitable for continuous bounded search spaces.",
        ],
        limitations=[
            "Very recent algorithm (2025) with limited independent ML benchmarking so far.",
            "Behavior near hard parameter bounds requires careful clipping.",
        ],
        pseudocode=[
            "Initialize population X of N oat seeds inside bounds",
            "Evaluate fitness of each seed; record g_best",
            "while FE < budget:",
            "    for each seed i:",
            "        if dispersal condition: move via natural/wind-driven step",
            "        elif obstacle condition: store energy and propel with perturbation",
            "        else: perform hygroscopic rolling toward better positions",
            "        clip to bounds, evaluate fitness, update if improved",
            "return g_best",
        ],
    ),
    "GJA": AlgorithmSpec(
        key="GJA",
        full_name="Gekko Japonicus Algorithm",
        year=2025,
        module_path="mealpy.swarm_based.GJA",
        class_name="OriginalGJA",
        inspiration="Predation, directional guidance, tail-shedding escape, and memory of Gekko japonicus",
        color=ALGORITHM_COLORS["GJA"],
        doi="https://doi.org/10.1007/s42235-025-00805-6",
        paper_title="Gekko Japonicus Algorithm: A Novel Nature-inspired Algorithm for Engineering Problems and Path Planning",
        authors="Zhang, K., Zhao, H., Li, X., Fu, C., & Jin, J.",
        venue="Journal of Bionic Engineering, Vol. 23, Issue 1, pp. 431–471",
        mealpy_docs_url="https://mealpy.readthedocs.io/en/latest/_modules/mealpy/swarm_based/GJA.html",
        summary=(
            "Models survival and predation strategies of the Japanese gecko, incorporating "
            "Lévy flights, Gaussian perturbations, directional information, tail-shedding "
            "escape, and solution memory."
        ),
        exploration_mechanism=(
            "Lévy flight jumps and tail-shedding escape perturbations help solutions break "
            "out of local plateaus."
        ),
        exploitation_mechanism=(
            "Gaussian local perturbation and retained memory refine candidates around the "
            "best historical locations."
        ),
        advantages=[
            "Integrates both global jump operators (Lévy) and local Gaussian refinement.",
            "Tail-shedding mechanism explicitly targets local-optima escape.",
        ],
        limitations=[
            "Recently published (2025/2026 volume print); fewer independent replications exist.",
            "Additional memory/perturbation steps can increase per-run overhead.",
        ],
        pseudocode=[
            "Initialize population X of N geckos and memory archive",
            "Evaluate fitness of each gecko; record g_best",
            "while FE < budget:",
            "    for each gecko i:",
            "        update using directional predation and Lévy/Gaussian steps",
            "        apply tail-shedding escape if triggered to diversify",
            "        clip to bounds, evaluate fitness, update memory if improved",
            "return g_best",
        ],
    ),
}


def _create_aoo_wrapper(base_cls: Type[Any]) -> Type[Any]:
    """Patch upstream MEALPY 3.1.0 AOO bug where levy_steps uses n_dims instead of (pop_size, n_dims).

    In mealpy/bio_based/AOO.py (commit 46b9850), line 130 allocates:
        levy_steps = self.get_levy_flight_step(..., size=self.problem.n_dims, case=-1)
    and then indexes levy_steps[idx] for idx in range(self.pop_size), which raises
    IndexError whenever pop_size > n_dims (e.g., 2D SVM tuning).
    """
    import numpy as np

    class PatchedOriginalAOO(base_cls):  # type: ignore[misc, valid-type]
        def evolve(self, epoch):
            pop_old = [agent.copy() for agent in self.pop]
            positions = np.array([agent.solution for agent in pop_old])
            mean_pos = np.mean(positions, axis=0)
            best_pos = self.g_best.solution.copy()

            c = (1.0 - epoch / self.epoch) ** 3
            # Upstream fix: one n_dims Levy vector per individual (pop_size, n_dims)
            levy_steps = self.get_levy_flight_step(
                beta=1.5,
                multiplier=0.01,
                size=(self.pop_size, self.problem.n_dims),
                case=-1,
            )
            pop_new = []
            for idx in range(self.pop_size):
                r_param = self.generator.random()
                mass = 0.5 * r_param / self.problem.n_dims
                awn_length = self.pop_size * r_param / self.problem.n_dims
                eccentricity = 0.5 * r_param / self.problem.n_dims

                if self.generator.random() > 0.5:
                    w = c / np.pi * (2.0 * self.generator.random(self.problem.n_dims) - 1.0) * self.problem.ub
                    i = idx + 1
                    interval = self.pop_size / 10.0
                    remainder = np.mod(i, interval)
                    if np.isclose(remainder, 0.0):
                        pos_new = mean_pos + w
                    elif np.isclose(remainder, 1.0):
                        pos_new = best_pos + w
                    else:
                        pos_new = pop_old[idx].solution + w
                else:
                    if self.generator.random() > 0.5:
                        r = self.generator.random()
                        a = self.problem.ub - np.abs(self.problem.ub * epoch * np.sin(2.0 * np.pi * r) / self.epoch)
                        random_vector = self.generator.uniform(-a, a)
                        rolling = (mass * eccentricity + awn_length ** 2) / self.problem.n_dims * random_vector
                        pos_new = best_pos + rolling + c * levy_steps[idx] * best_pos
                    else:
                        r = self.generator.random()
                        b = self.problem.ub - np.abs(self.problem.ub * epoch * np.cos(2.0 * np.pi * r) / self.epoch)
                        k = 0.5 + 0.5 * self.generator.random()
                        x = 3.0 * self.generator.random() / self.problem.n_dims
                        theta = np.pi * self.generator.random()
                        r_prime = self.generator.uniform(0.0, self.epoch)
                        alpha = np.exp(r_prime / self.epoch) / np.pi
                        gravity = 9.8 / self.problem.n_dims
                        random_vector = self.generator.uniform(-b, b)
                        jump = (
                            2.0
                            * k
                            * x ** 2
                            * np.sin(2.0 * theta)
                            / (mass * gravity + self.EPSILON)
                            * (1.0 - alpha)
                            / self.problem.n_dims
                            * random_vector
                        )
                        pos_new = best_pos + jump + c * levy_steps[idx] * best_pos

                pos_new = self.correct_solution(pos_new)
                agent = self.generate_empty_agent(pos_new)
                pop_new.append(agent)
                if self.mode not in self.AVAILABLE_MODES:
                    agent.target = self.get_target(pos_new)
                    self.pop[idx] = agent
            if self.mode in self.AVAILABLE_MODES:
                self.pop = self.update_target_for_population(pop_new)

    PatchedOriginalAOO.__module__ = base_cls.__module__
    PatchedOriginalAOO.__qualname__ = f"{base_cls.__qualname__} (levy_steps shape patch)"
    return PatchedOriginalAOO


def load_optimizer_class(key: str) -> Type[Any]:
    """Dynamically import and return the verified MEALPY optimizer class."""
    if key not in ALGORITHM_SPECS:
        raise ValueError(f"Unknown algorithm key '{key}'. Expected one of {ALGORITHM_ORDER}")
    spec = ALGORITHM_SPECS[key]
    module = import_module(spec.module_path)
    cls = getattr(module, spec.class_name, None)
    if cls is None:
        raise ImportError(
            f"Class '{spec.class_name}' not found in '{spec.module_path}' "
            f"(MEALPY {mealpy.__version__})."
        )
    if key == "AOO":
        return _create_aoo_wrapper(cls)
    return cls


def verify_all_algorithms() -> Dict[str, Dict[str, str]]:
    """Verify all five algorithm imports under the installed MEALPY version."""
    report: Dict[str, Dict[str, str]] = {}
    for key in ALGORITHM_ORDER:
        spec = ALGORITHM_SPECS[key]
        cls = load_optimizer_class(key)
        report[key] = {
            "mealpy_version": str(mealpy.__version__),
            "module_path": spec.module_path,
            "class_name": spec.class_name,
            "resolved_class": f"{cls.__module__}.{cls.__qualname__}",
            "status": "verified",
        }
    return report


def get_all_algorithm_specs() -> List[Dict[str, Any]]:
    return [ALGORITHM_SPECS[k].to_dict() for k in ALGORITHM_ORDER]
