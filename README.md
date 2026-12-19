# Metaheuristic Optimization Lab

**Comparative Analysis of Five Recent Metaheuristic Optimization Algorithms for SVM Hyperparameter Optimization in Breast Cancer Classification**

- **Live Visualizer:** https://mohamed-shamel1.github.io/college_task/
- **Repository:** https://github.com/Mohamed-shamel1/college_task
- **Research Report (PDF):** [docs/report/RESEARCH_REPORT.pdf](docs/report/RESEARCH_REPORT.pdf)

> **Educational Research Disclaimer:** This project is an academic machine learning and optimization benchmark only. It is **not** a clinical diagnostic tool.

---

## Key Highlights

- **150 / 150 Full Research runs completed** (`5 algorithms × 30 independent runs × pop_size=20 × 600 FE budget`, seeds `0–29`).
- **Verified MEALPY 3.1.0** (`git+https://github.com/thieu1995/mealpy.git@46b9850bdd6949a992372d03ed280b6302807d8d`) with transparent upstream `OriginalAOO` `levy_steps` shape patch (`PatchedOriginalAOO`).
- **Bilingual static visualizer** (English LTR + Manrope / Arabic RTL + Cairo) with synchronized experiment replay, 2D `log10(C)` vs `log10(γ)` search-space scatter, convergence curves, ROC curves, confusion matrices, statistics, and downloadable CSV/JSON/PDF artifacts.
- **26 publication-quality figures** (13 PNG + 13 SVG) generated per profile.

---

## Final Full Research Results (`30 runs × 600 FE`, `min 1 − 5-Fold CV F1`)

| Rank | Algorithm | Best Fitness | Mean Fitness | Worst Fitness | Sample SD (`ddof=1`) | Median | Mean Time (s) | Test ROC-AUC |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 (tied) | **APO** | 0.026798 | **0.026863** | 0.026879 | 0.000033 | 0.026879 | 32.74 | **0.9957** |
| 1 (tied) | **GJA** | 0.026798 | **0.026863** | 0.026879 | 0.000033 | 0.026879 | 33.11 | **0.9957** |
| 3 | **SBOA** | 0.026798 | 0.026871 | 0.026879 | **0.000025** | 0.026879 | 33.81 | **0.9957** |
| 4 | **BBOA** | 0.026798 | 0.027061 | 0.030245 | 0.000795 | 0.026879 | 31.75 | **0.9957** |
| 5 | **AOO** | 0.026879 | 0.027481 | 0.035762 | 0.001975 | 0.026879 | **28.15** | 0.9950 |

- **Baseline SVM (`C=1.0, gamma='scale'`):** CV F1 `0.9610`, Test F1 `0.9630`, Test ROC-AUC `0.9947`.
- **Omnibus Friedman Test:** `χ² = 12.3040`, **`p = 0.0152`** (significant at `α = 0.05` across 30 matched seed blocks).
- **Pairwise Wilcoxon Signed-Rank Tests:** 3/10 pairs had raw `p < 0.05` (`APO vs AOO`, `AOO vs GJA` at `p_raw = 0.0059`; `SBOA vs AOO` at `p_raw = 0.0422`), while **0/10 survived Holm-Bonferroni correction** (`p_adj = 0.0593` for `APO/GJA vs AOO`). Therefore, observed mean differences are **not** claimed as conclusive statistical superiority.

---

## Algorithms Evaluated

1. **BBOA** — Brown-Bear Optimization Algorithm (2023) · `mealpy.bio_based.BBOA.OriginalBBOA`
2. **APO** — Artificial Protozoa Optimizer (2024) · `mealpy.bio_based.APO.OriginalAPO`
3. **SBOA** — Secretary Bird Optimization Algorithm (2024) · `mealpy.bio_based.SBOA.OriginalSBOA`
4. **AOO** — Animated Oat Optimization Algorithm (2025) · `mealpy.bio_based.AOO.OriginalAOO` *(with documented 1-line `levy_steps` shape patch)*
5. **GJA** — Gekko Japonicus Algorithm (2025) · `mealpy.swarm_based.GJA.OriginalGJA`

---

## Scientific Design

- **Dataset:** `sklearn.datasets.load_breast_cancer` (569 samples, 30 numeric features, 0 missing values). **Malignant** explicitly mapped to positive class `1` (212 malignant, 357 benign).
- **Leakage Prevention:** Stratified 80/20 train/test split (`seed=42`). `StandardScaler` fitted strictly inside each of the 5 stratified CV folds via a scikit-learn `Pipeline`.
- **Search Space (log₁₀):** `C ∈ [10⁻³, 10³]`, `γ ∈ [10⁻⁵, 10¹]`.
- **Fitness Function (minimize):** `1 − Mean(5-Fold CV F1-Score)`.
- **Fair Budget Enforcement:** Exact fitness evaluation counting (`BudgetedObjective`) with strict termination cap, matched seeds, and shared initial populations across all 5 algorithms.

---

## Project Structure

```text
├── engine/               # Python scientific engine (datasets, SVM, MEALPY registry, budget runner, stats, plots, tests)
├── frontend/             # Bilingual React + TypeScript + Vite + Tailwind + Recharts static visualizer
├── results/              # Complete outputs for smoke, demo, and full profiles (JSON, CSV, PNG/SVG figures)
├── docs/                 # Viva guide, Arabic guide, research report (MD + PDF)
├── scripts/              # PDF report generator
├── .github/workflows/    # GitHub Pages automated deployment workflow
├── SETUP.bat
├── RUN_SMOKE_TEST.bat
├── RUN_DEMO.bat
├── RUN_FULL_EXPERIMENT.bat
└── START_FRONTEND.bat
```

---

## Quick Start & Reproduction

```bash
# 1. Automated tests (9/9 passing)
.venv/Scripts/python.exe -m pytest engine/tests -v

# 2. Run experiments (resumable per (algorithm, seed) checkpoint; auto-syncs to frontend/public/data/)
.venv/Scripts/python.exe -m engine.experiments.cli --profile smoke
.venv/Scripts/python.exe -m engine.experiments.cli --profile demo
.venv/Scripts/python.exe -m engine.experiments.cli --profile full --workers 6

# 3. Generate PDF report
.venv/Scripts/python.exe scripts/generate_pdf_report.py full

# 4. Run frontend locally
cd frontend && npm install && npm run dev
```

On Windows, you can also double-click `SETUP.bat`, `RUN_SMOKE_TEST.bat`, `RUN_DEMO.bat`, `RUN_FULL_EXPERIMENT.bat`, or `START_FRONTEND.bat`.

---

## Documentation

- [Final Research Report (PDF)](docs/report/RESEARCH_REPORT.pdf)
- [Final Research Report (Markdown)](docs/report/RESEARCH_REPORT.md)
- [Viva & Oral Examination Guide (EN/AR)](docs/VIVA_GUIDE.md)
- [Arabic Student Methodology Guide](docs/methodology/ARABIC_GUIDE.md)

---

## Verified References

1. Prakash, T., Singh, P. P., Singh, V. P., & Singh, S. N. (2023). *A Novel Brown-bear Optimization Algorithm for Solving Economic Dispatch Problem.* River Publishers, pp. 137–164.
2. Wang, X., Snášel, V., Mirjalili, S., Pan, J. S., Kong, L., & Shehadeh, H. A. (2024). *Artificial Protozoa Optimizer (APO): A novel bio-inspired metaheuristic algorithm for engineering optimization.* Knowledge-Based Systems, 295, 111737. https://doi.org/10.1016/j.knosys.2024.111737
3. Fu, Y., Liu, D., Chen, J., & He, L. (2024). *Secretary bird optimization algorithm: a new metaheuristic for solving global optimization problems.* Artificial Intelligence Review, 57, 123. https://doi.org/10.1007/s10462-024-10729-y
4. Wang, R.-B., Hu, R.-B., Geng, F.-D., Xu, L., Chu, S.-C., Pan, J.-S., Meng, Z.-Y., & Mirjalili, S. (2025). *The Animated Oat Optimization Algorithm: A nature-inspired metaheuristic for engineering optimization and a case study on Wireless Sensor Networks.* Knowledge-Based Systems, 318, 113589. https://doi.org/10.1016/j.knosys.2025.113589
5. Zhang, K., Zhao, H., Li, X., Fu, C., & Jin, J. (2025). *Gekko Japonicus Algorithm: A Novel Nature-inspired Algorithm for Engineering Problems and Path Planning.* Journal of Bionic Engineering, 23(1), 431–471. https://doi.org/10.1007/s42235-025-00805-6
6. Van Thieu, N., & Mirjalili, S. (2023). *MEALPY: An open-source library for latest meta-heuristic algorithms in Python.* Journal of Systems Architecture, 139, 102871. https://doi.org/10.1016/j.sysarc.2023.102871
