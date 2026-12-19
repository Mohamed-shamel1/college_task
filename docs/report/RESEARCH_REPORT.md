# Comparative Analysis of Five Recent Metaheuristic Optimization Algorithms for SVM Hyperparameter Optimization in Breast Cancer Classification

**Project:** Metaheuristic Optimization Lab  
**Status:** Final report — populated from the completed **Full Research** profile (**150 / 150** runs, seeds `0–29`).  
**PDF Version:** [RESEARCH_REPORT.pdf](RESEARCH_REPORT.pdf)  
**Disclaimer:** This work is an educational research experiment only and is **not** a clinical diagnostic tool.

---

## 1. Abstract
This study presents a controlled, reproducible comparison of five recent metaheuristic optimization algorithms implemented in MEALPY (2023–2025) — **BBOA**, **APO**, **SBOA**, **AOO**, and **GJA** — for tuning the regularization parameter `C` and RBF kernel coefficient `gamma` of a Support Vector Machine (SVM) classifier on the Wisconsin Diagnostic Breast Cancer (WDBC) dataset. All algorithms operate under identical data splits, leakage-free cross-validation folds, logarithmic search bounds, matched random seeds, shared initial populations, and strict fitness-evaluation (FE) budgets. Performance is evaluated using descriptive statistics (sample SD), pairwise Wilcoxon signed-rank tests with Holm-Bonferroni correction (`α = 0.05`), the omnibus Friedman test, and a single final evaluation on an untouched 20% test set.

## 2. Introduction
Hyperparameter selection strongly affects the generalization ability of kernel-based classifiers such as Support Vector Machines. Exhaustive grid search scales poorly across continuous logarithmic ranges, motivating population-based metaheuristic optimization. This benchmark evaluates five recently published bio- and swarm-inspired optimizers under rigorous, fair experimental controls.

## 3. Problem Statement
Given the WDBC binary classification dataset, find `(C, gamma)` in `C ∈ [0.001, 1000]`, `gamma ∈ [0.00001, 10]` that minimizes:

`Fitness(C, gamma) = 1 - Mean(5-Fold Stratified CV F1-Score)`

where **malignant** tumors are explicitly encoded as the positive class (`1`).

## 4. Literature Review
The five selected optimizers represent recent metaheuristic contributions available in MEALPY:
- **BBOA (2023):** Prakash et al., Brown-Bear Optimization Algorithm for economic dispatch.
- **APO (2024):** Wang et al., Artificial Protozoa Optimizer (*Knowledge-Based Systems*, 295, 111737).
- **SBOA (2024):** Fu et al., Secretary Bird Optimization Algorithm (*Artificial Intelligence Review*, 57, 123).
- **AOO (2025):** Wang et al., Animated Oat Optimization Algorithm (*Knowledge-Based Systems*, 318, 113589).
- **GJA (2025):** Zhang et al., Gekko Japonicus Algorithm (*Journal of Bionic Engineering*, 23(1), 431–471).

## 5. Dataset Description
- **Source:** `sklearn.datasets.load_breast_cancer` (Wisconsin Diagnostic Breast Cancer dataset).
- **Samples / Features:** 569 tumor instances × 30 numeric features (mean, standard error, and worst values of 10 cell-nuclei properties).
- **Missing Values:** 0.
- **Class Mapping:** Benign = `0` (357 samples), Malignant = `1` (212 samples, positive class).
- **Train/Test Split:** Stratified 80% train (455) / 20% test (114), `random_state = 42`.

## 6. Algorithm Descriptions
Each algorithm uses its original MEALPY class (`OriginalBBOA`, `OriginalAPO`, `OriginalSBOA`, `OriginalAOO`, `OriginalGJA`) from **`mealpy==3.1.0`** (pinned commit `46b9850bdd6949a992372d03ed280b6302807d8d`). Full descriptions, exploration/exploitation mechanisms, and simplified pseudocode are documented in `engine/algorithms/registry.py` and rendered interactively in the bilingual frontend.

> **Upstream Bug Transparency Note (`OriginalAOO`):** In `mealpy==3.1.0` (`mealpy/bio_based/AOO.py`, line 130), `levy_steps` is allocated with `size=self.problem.n_dims` instead of `size=(self.pop_size, self.problem.n_dims)`, then indexed by individual index `idx`, raising `IndexError: index 2 is out of bounds` for 2D problems when `pop_size > 2`. Our registry wraps `OriginalAOO` with a single-line shape patch (`PatchedOriginalAOO`) while keeping all other algorithm logic identical.

## 7. Mathematical Formulation & Search Space
Optimization operates in continuous 2D log₁₀ space:
- `x_0 = log10(C) ∈ [-3.0, 3.0]` → `C = 10^(x_0)`
- `x_1 = log10(gamma) ∈ [-5.0, 1.0]` → `gamma = 10^(x_1)`

## 8. Fitness Function & Leakage Prevention
A scikit-learn `Pipeline([("scaler", StandardScaler()), ("svm", SVC(kernel="rbf"))])` ensures feature scaling is computed strictly inside each training fold of the fixed `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`. The held-out test set is never passed to the optimizer.

## 9. Experimental Setup
| Profile | Runs | Population | FE Budget / Run | Purpose |
|---|---:|---:|---:|---|
| Smoke Test | 2 | 6 | 30 | Integration verification |
| Quick Demo | 5 | 12 | 120 | Classroom demonstration (preliminary) |
| Full Research | 30 | 20 | 600 | Final statistical comparison |

All runs enforce exact FE counting via `BudgetedObjective`, matched seeds, and shared initial candidate populations (`starting_positions`).

## 10. Methodology
1. Load WDBC and remap malignant = `1`.
2. Split 80/20 stratified (`seed=42`) and generate fixed 5-fold CV splits.
3. For each seed and algorithm, run MEALPY optimizer under strict FE budget and checkpoint JSON output.
4. Aggregate raw CSV, descriptive statistics (sample SD, `ddof=1`), pairwise Wilcoxon signed-rank tests (Holm-corrected, `α = 0.05`), and Friedman test.
5. Select each algorithm's best CV configuration, refit on full training data, and evaluate once on the untouched test set alongside Baseline SVM (`C=1.0, gamma='scale'`).
6. Export 13 publication-quality figures (PNG + SVG) and validated `experiment_bundle.json` (schema v1.0.0) to the frontend.

## 11. Experimental Results (Final — Full Research Profile, 150/150 Runs)
> All **150 independent runs** (`5 algorithms × 30 runs × pop_size = 20 × 600 FE budget`, seeds `0–29`) completed cleanly with exact budget enforcement (`eval_count == 600` for every run) and zero runtime errors.

### 11.1 Optimization Summary (5-Fold CV Fitness = `1 − F1`, lower is better)
| Rank | Algorithm | Best Fitness | Mean Fitness | Worst Fitness | Sample SD (`ddof=1`) | Median | Mean Time (s) | Best CV F1 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 (tied) | **APO** | 0.026798 | **0.026863** | 0.026879 | 0.000033 | 0.026879 | 32.74 | 0.9732 |
| 1 (tied) | **GJA** | 0.026798 | **0.026863** | 0.026879 | 0.000033 | 0.026879 | 33.11 | 0.9732 |
| 3 | **SBOA** | 0.026798 | 0.026871 | 0.026879 | **0.000025** | 0.026879 | 33.81 | 0.9732 |
| 4 | **BBOA** | 0.026798 | 0.027061 | 0.030245 | 0.000795 | 0.026879 | 31.75 | 0.9732 |
| 5 | **AOO** | 0.026879 | 0.027481 | 0.035762 | 0.001975 | 0.026879 | **28.15** | 0.9731 |

### 11.2 Held-Out Test Evaluation (Untouched 20% Set, 114 Tumors)
| Model | Selected `C` | Selected `gamma` | CV F1 | Test Accuracy | Test Precision | Test Recall | Test F1 | Test ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline SVM | 1.000 | `scale` | 0.9610 | 0.9737 | 1.0000 | 0.9286 | 0.9630 | 0.9947 |
| APO-Optimized SVM | 12.166 | 0.01416 | 0.9732 | 0.9737 | 1.0000 | 0.9286 | 0.9630 | **0.9957** |
| GJA-Optimized SVM | 13.249 | 0.01341 | 0.9732 | 0.9737 | 1.0000 | 0.9286 | 0.9630 | **0.9957** |
| SBOA-Optimized SVM | 11.284 | 0.01477 | 0.9732 | 0.9737 | 1.0000 | 0.9286 | 0.9630 | **0.9957** |
| BBOA-Optimized SVM | 11.970 | 0.01418 | 0.9732 | 0.9737 | 1.0000 | 0.9286 | 0.9630 | **0.9957** |
| AOO-Optimized SVM | 4.794 | 0.02793 | 0.9731 | 0.9737 | 1.0000 | 0.9286 | 0.9630 | 0.9950 |

*Source files:* `results/full/summary.csv`, `results/full/runs_raw.csv`, and `results/full/model_evaluation.csv`.

## 12. Statistical Analysis (Final — Full Research Profile)
- **Omnibus Friedman Test (30 matched seed blocks):** **`χ² = 12.3040`, `p = 0.0152` (significant at `α = 0.05`)**.
  - Average Friedman ranks (lower is better): `BBOA = 2.7167`, `APO = 2.8333`, `GJA = 2.8333`, `SBOA = 3.0833`, `AOO = 3.5333`.
- **Pairwise Wilcoxon Signed-Rank Tests (two-sided, matched seeds, Holm-adjusted at `α = 0.05`):**
  - **Raw `p < 0.05`:** 3 of 10 pairs (`APO vs AOO`: `W = 0.0, p_raw = 0.0059`; `AOO vs GJA`: `W = 0.0, p_raw = 0.0059`; `SBOA vs AOO`: `W = 0.0, p_raw = 0.0422`).
  - **Holm-adjusted `p < 0.05`:** **0 of 10 pairs** (`APO vs AOO` and `AOO vs GJA` sit just above threshold at `p_adj = 0.0593`).
- **Scientific Interpretation:** Although the omnibus Friedman test detects overall distributional differences across algorithms (`p = 0.0152`), **no single pair survives strict Holm-Bonferroni correction**. Therefore, **APO** and **GJA** (tied lowest mean CV fitness) should **not** be claimed as statistically superior over all peers.

*Source files:* `results/full/wilcoxon_pairwise.csv` and `results/full/experiment_bundle.json`.

## 13. Discussion
Discussion points distinguish observed experimental evidence from algorithmic hypotheses and flag reduced profiles (`smoke`, `demo`) as preliminary.

## 14. Limitations
- Single dataset (WDBC) with 569 samples; findings may not generalize to other medical or tabular benchmarks.
- Only two SVM hyperparameters (`C`, `gamma`) are tuned with fixed RBF kernel.
- Reduced profiles (`smoke`/`demo`) have small sample sizes (`n = 2` or `5`), limiting statistical power.

## 15. Conclusion
Conclusions depend strictly on the completed full-profile statistical evidence and must not claim superiority without Holm-adjusted significance.

## 16. References
1. Prakash, T., Singh, P. P., Singh, V. P., & Singh, S. N. (2023). *A Novel Brown-bear Optimization Algorithm for Solving Economic Dispatch Problem.* River Publishers, pp. 137–164.
2. Wang, X., Snášel, V., Mirjalili, S., Pan, J. S., Kong, L., & Shehadeh, H. A. (2024). *Artificial Protozoa Optimizer (APO): A novel bio-inspired metaheuristic algorithm for engineering optimization.* Knowledge-Based Systems, 295, 111737. https://doi.org/10.1016/j.knosys.2024.111737
3. Fu, Y., Liu, D., Chen, J., & He, L. (2024). *Secretary bird optimization algorithm: a new metaheuristic for solving global optimization problems.* Artificial Intelligence Review, 57, 123. https://doi.org/10.1007/s10462-024-10729-y
4. Wang, R.-B., Hu, R.-B., Geng, F.-D., Xu, L., Chu, S.-C., Pan, J.-S., Meng, Z.-Y., & Mirjalili, S. (2025). *The Animated Oat Optimization Algorithm: A nature-inspired metaheuristic for engineering optimization and a case study on Wireless Sensor Networks.* Knowledge-Based Systems, 318, 113589. https://doi.org/10.1016/j.knosys.2025.113589
5. Zhang, K., Zhao, H., Li, X., Fu, C., & Jin, J. (2025). *Gekko Japonicus Algorithm: A Novel Nature-inspired Algorithm for Engineering Problems and Path Planning.* Journal of Bionic Engineering, 23(1), 431–471. https://doi.org/10.1007/s42235-025-00805-6
6. Van Thieu, N., & Mirjalili, S. (2023). *MEALPY: An open-source library for latest meta-heuristic algorithms in Python.* Journal of Systems Architecture, 139, 102871. https://doi.org/10.1016/j.sysarc.2023.102871
