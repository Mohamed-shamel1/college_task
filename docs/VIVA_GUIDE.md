# Viva & Oral Examination Guide — Metaheuristic Optimization Lab

This guide prepares you to present and defend **Metaheuristic Optimization Lab** clearly during a university examination. Each core topic includes a concise **English** answer and a short **Arabic** oral-exam explanation.

---

## 1. Core Concepts Q&A

### Q1: What is metaheuristic optimization?
- **EN:** A high-level, problem-independent search strategy (often nature-inspired) that finds near-optimal solutions for complex, nonlinear, or non-differentiable problems when exact methods are impractical.
- **AR:** هي استراتيجية بحث ذكية وعامة (غالبًا مستوحاة من الطبيعة) لإيجاد حلول شبه مثالية للمشكلات المعقدة وغير الخطية عندما يصعب استخدام الطرق الرياضية الدقيقة.

### Q2: What is the difference between exploration and exploitation?
- **EN:** **Exploration** searches broad, unvisited regions of the solution space to avoid local optima. **Exploitation** intensifies search around promising solutions to refine accuracy. A good optimizer balances both.
- **AR:** **الاستكشاف** يبحث في مناطق جديدة وواسعة لتجنب الوقوع في الحلول المحلية، أما **الاستغلال** فيركز البحث حول أفضل الحلول الحالية لتحسين دقتها.

### Q3: Why do we use Support Vector Machine (SVM) with an RBF kernel?
- **EN:** WDBC has 30 continuous features with nonlinear class boundaries. RBF-kernel SVM handles nonlinear separation effectively on medium-sized datasets when properly scaled and tuned.
- **AR:** لأن بيانات سرطان الثدي تحتوي على 30 ميزة مستمرة وقد لا تكون مفصولة خطيًا، ونواة RBF تسمح لـ SVM بفصل الفئات بدقة عند ضبط المعاملات وتوحيد المقاييس.

### Q4: What do the hyperparameters `C` and `gamma` control?
- **EN:** `C` controls the trade-off between margin width and misclassification penalty (high `C` risks overfitting; low `C` increases bias). `gamma` controls the radius of influence of each support vector in the RBF kernel.
- **AR:** المعامل `C` يتحكم في الموازنة بين اتساع الهامش وعقوبة الخطأ، أما `gamma` فيتحكم في مدى تأثير كل نقطة دعم (Support Vector) على حد القرار.

### Q5: Why optimize `C` and `gamma` in log₁₀ space?
- **EN:** Both parameters span several orders of magnitude (`C ∈ [10⁻³, 10³]`, `γ ∈ [10⁻⁵, 10¹]`). Searching uniformly in linear space would waste almost all evaluations on large values; log₁₀ space gives equal resolution across every decade.
- **AR:** لأن القيم تمتد عبر عدة رتب عشرية، والبحث في الفضاء اللوغاريتمي يعطي الخوارزميات فرصة متساوية لاستكشاف القيم الصغيرة جدًا والكبيرة جدًا.

### Q6: What is data leakage, and how did we prevent it?
- **EN:** Data leakage happens when information from validation or test data influences training/tuning. We prevented it by (1) keeping a stratified 20% test set completely untouched until final evaluation, and (2) fitting `StandardScaler` strictly **inside** each CV fold via a scikit-learn `Pipeline`.
- **AR:** تسرب البيانات يحدث عندما تؤثر بيانات الاختبار على التدريب. منعناه بعزل 20% من البيانات كاختبار نهائي لا يُلمس أثناء التحسين، وبوضع `StandardScaler` داخل `Pipeline` ليُدرَّب داخل كل طية تحقق فقط.

### Q7: Explain the fitness function.
- **EN:** `Fitness(C, γ) = 1 − Mean(5-Fold CV F1-Score)` with **malignant tumors mapped to positive class `1`**. Because MEALPY minimizes by default, lower fitness means better F1-score.
- **AR:** دالة الملاءمة هي `1 − متوسط F1` عبر 5 طيات تحقق متقاطع مع اعتبار الورم الخبيث الفئة الإيجابية `1`. بما أننا نصغّر الدالة، فالأقل قيمة هو الأفضل.

### Q8: Why use F1-score instead of plain accuracy?
- **EN:** In medical datasets (here 357 benign vs 212 malignant), class imbalance makes accuracy less informative. F1 balances precision and recall on the critical malignant class.
- **AR:** لأن الفئات غير متوازنة (357 حميد مقابل 212 خبيث)، وقياس F1 يوازن بين الضبط (Precision) والاستدعاء (Recall) للفئة الأهم وهي الورم الخبيث.

### Q9: Why enforce a fitness-evaluation (FE) budget instead of equal epochs?
- **EN:** Different algorithms perform different numbers of objective evaluations per epoch. Comparing only by epoch gives some algorithms an unfair computational advantage. Counting exact FEs ensures a fair comparison.
- **AR:** لأن بعض الخوارزميات تجري تقييمات أكثر داخل كل دورة (epoch). توحيد عدد تقييمات دالة الملاءمة يضمن عدالة المقارنة الحسابية.

### Q10: Why run 30 independent repeats with matched seeds and shared initial populations?
- **EN:** Metaheuristics are stochastic. Multiple repeats measure stability (sample SD) and enable valid non-parametric statistical testing. Matched seeds and shared initial populations reduce random variance between algorithms.
- **AR:** لأن الخوارزميات عشوائية، وتكرار التجربة 30 مرة يقيس الاستقرار ويسمح باختبارات إحصائية موثوقة، كما أن البذور المتطابقة والمجتمع الابتدائي المشترك يرفعان عدالة المقارنة.

### Q11: What are the Wilcoxon signed-rank test and Holm correction?
- **EN:** Wilcoxon is a non-parametric paired test comparing two algorithms across matched seeds (no normality assumption). Holm correction adjusts p-values across all 10 pairs to control the family-wise false-positive rate (α = 0.05).
- **AR:** ويلكوكسون اختبار غير معلمي يقارن خوارزميتين عبر نفس البذور، وتصحيح هولم يعدّل قيم `p` عبر الأزواج العشرة لتجنب الأخطاء الإيجابية الكاذبة الناتجة عن تعدد المقارنات.

### Q12: What does a non-significant p-value mean?
- **EN:** It does **not** prove the two algorithms are identical. It only means the sample does not provide enough statistical evidence to reject the null hypothesis at α = 0.05.
- **AR:** لا يعني أن الخوارزميتين متطابقتان، بل يعني أن البيانات الحالية لا تقدم دليلًا إحصائيًا كافيًا لإثبات تفوق إحداهما عند مستوى دلالة 0.05.

---

## 2. Five Algorithms Quick Reference

| Algorithm | Year | Inspiration | Exploration | Exploitation | Main Advantage | Main Limitation |
|---|---|---|---|---|---|---|
| **BBOA** | 2023 | Brown bear pedal marking & sniffing | Gait stepping / foot twisting | Sniffing toward best/peer marks | Very simple interface | Depends on landscape shape |
| **APO** | 2024 | Protozoa foraging, dormancy, reproduction | Autotrophic foraging & dormancy | Heterotrophic foraging & reproduction | Rich multi-behavior search | More internal branching |
| **SBOA** | 2024 | Secretary bird hunting & escape | Search / Brownian / Lévy hunting | Camouflage / safe-refuge escape | Adaptive step scales | Can consume FEs quickly per epoch |
| **AOO** | 2025 | Animated oat seed dispersal & hygroscopic motion | Wind dispersal & propulsion | Hygroscopic rolling | Unique plant-inspired dynamics | Very recent; fewer ML studies |
| **GJA** | 2025 | Japanese gecko predation, tail shedding, memory | Lévy flight & tail-shedding escape | Gaussian local step & memory | Targets local-optima escape | Slightly higher per-run overhead |

---

## 3. Professor Demonstration Checklist

1. **Start Frontend:** Run `START_FRONTEND.bat` and open the displayed `localhost:5173` URL.
2. **Overview & Methodology:** Point out the educational disclaimer, WDBC dataset (569 samples, 30 features, malignant = 1), leakage-free `StandardScaler` pipeline, and `min (1 − 5-Fold CV F1)`.
3. **Meet the Algorithms:** Expand one or two “How it works” panels to show exploration, exploitation, pseudocode, and verified DOIs.
4. **Interactive Algorithm Race:** Select a recorded profile & seed, click **Play**, pause mid-run, scrub the timeline slider, and show the synchronized 2D `log10(C)` vs `log10(γ)` search space. Clearly state it replays **real Python-recorded logs**.
5. **Results & Evaluation:** Show the ranking table (with sample SD), mean convergence curve, Baseline vs Optimized SVM test table, ROC curves, and confusion matrices.
6. **Statistics & Honesty:** Show Friedman test + 10-pair Wilcoxon table with Holm adjustment, and explain why non-significance does not prove equivalence.
7. **Language Switch:** Toggle **EN / العربية** live in the header to demonstrate RTL/LTR layout, Cairo/Manrope fonts, and LTR preservation on math and metrics.
8. **Reproducibility:** Show `RUN_SMOKE_TEST.bat`, `RUN_DEMO.bat`, `RUN_FULL_EXPERIMENT.bat`, and the CSV/JSON downloads.
