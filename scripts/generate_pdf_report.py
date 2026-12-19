"""Generate a publication-quality PDF Research Report from real Full Research results."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
PRIMARY = colors.HexColor("#264D40")
SECONDARY = colors.HexColor("#B98454")
INK = colors.HexColor("#242821")
MUTED = colors.HexColor("#687268")
BG_LIGHT = colors.HexColor("#F8F5EE")
BORDER = colors.HexColor("#E5DFD4")


def _styled_table(data: list[list[str]], col_widths=None) -> Table:
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 8.2),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("ALIGN", (0, 1), (1, -1), "LEFT"),
                ("FONTSIZE", (0, 1), (-1, -1), 7.8),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, BG_LIGHT]),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return tbl


def build_report(profile: str = "full") -> Path:
    bundle_path = ROOT / "results" / profile / "experiment_bundle.json"
    fig_dir = ROOT / "results" / profile / "figures"
    out_pdf = ROOT / "docs" / "report" / "RESEARCH_REPORT.pdf"
    frontend_pdf = ROOT / "frontend" / "public" / "data" / "RESEARCH_REPORT.pdf"
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    frontend_pdf.parent.mkdir(parents=True, exist_ok=True)

    with bundle_path.open("r", encoding="utf-8") as f:
        bundle = json.load(f)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "LabTitle",
        parent=styles["Title"],
        fontSize=20,
        leading=25,
        textColor=PRIMARY,
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "LabSubtitle",
        parent=styles["Normal"],
        fontSize=11,
        leading=15,
        textColor=INK,
        spaceAfter=10,
    )
    h1_style = ParagraphStyle(
        "LabH1",
        parent=styles["Heading1"],
        fontSize=13,
        leading=17,
        textColor=PRIMARY,
        spaceBefore=12,
        spaceAfter=5,
    )
    body_style = ParagraphStyle(
        "LabBody",
        parent=styles["Normal"],
        fontSize=9.2,
        leading=13.5,
        textColor=INK,
        spaceAfter=6,
    )
    muted_style = ParagraphStyle(
        "LabMuted",
        parent=styles["Normal"],
        fontSize=8.0,
        leading=11.5,
        textColor=MUTED,
        spaceAfter=5,
    )

    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title="Metaheuristic Optimization Lab — Research Report",
    )

    story = []
    prof = bundle["profile"]
    env = bundle["environment"]
    ds = bundle["dataset"]
    findings = bundle["findings"]
    friedman = bundle["statistics"]["friedman"]

    # Cover Header
    story.append(Paragraph("METAHEURISTIC OPTIMIZATION LAB", title_style))
    story.append(
        Paragraph(
            "Comparative Analysis of Five Recent Metaheuristic Optimization Algorithms "
            "for SVM Hyperparameter Optimization in Breast Cancer Classification",
            subtitle_style,
        )
    )
    story.append(
        Paragraph(
            f"<b>Profile:</b> {prof['display_name']} ({prof['n_runs']} independent runs x "
            f"{prof['pop_size']} pop x {prof['eval_budget']} FE budget, seeds 0–{prof['n_runs']-1}) &nbsp;|&nbsp; "
            f"<b>MEALPY:</b> {env['mealpy_version']} &nbsp;|&nbsp; "
            f"<b>scikit-learn:</b> {env['sklearn_version']} &nbsp;|&nbsp; "
            f"<b>Generated:</b> {bundle['generated_at'][:10]}",
            muted_style,
        )
    )
    story.append(
        Paragraph(
            "<i>Disclaimer: Educational research experiment only — not a clinical diagnostic tool.</i>",
            muted_style,
        )
    )
    story.append(Spacer(1, 0.3 * cm))

    # 1. Abstract
    story.append(Paragraph("1. Abstract", h1_style))
    story.append(
        Paragraph(
            "This study presents a reproducible, evaluation-budget-controlled benchmark of five "
            "recent metaheuristic optimization algorithms implemented in MEALPY (2023–2025): "
            "Brown-Bear Optimization Algorithm (BBOA), Artificial Protozoa Optimizer (APO), "
            "Secretary Bird Optimization Algorithm (SBOA), Animated Oat Optimization Algorithm (AOO), "
            "and Gekko Japonicus Algorithm (GJA). Each optimizer tunes the regularization parameter C "
            "and RBF kernel coefficient gamma of a Support Vector Machine (SVM) classifier on the "
            "Wisconsin Diagnostic Breast Cancer (WDBC) dataset. All algorithms share identical stratified "
            "splits, leakage-free 5-fold cross-validation pipelines, logarithmic search bounds, matched "
            "random seeds, shared initial populations, and strict fitness-evaluation budgets.",
            body_style,
        )
    )

    # 2. Dataset & Methodology
    story.append(Paragraph("2. Dataset, Model, and Fair Methodology", h1_style))
    story.append(
        Paragraph(
            f"<b>Dataset:</b> {ds['name']} ({ds['n_samples']} samples, {ds['n_features']} continuous features, "
            f"{ds['missing_values']} missing values). Malignant tumors are explicitly mapped to positive class 1 "
            f"(212 malignant, 357 benign). A stratified 80/20 split (seed {ds['split']['random_seed']}) yields "
            f"{ds['class_distribution']['train']['total']} training samples and "
            f"{ds['class_distribution']['test']['total']} untouched test samples.",
            body_style,
        )
    )
    story.append(
        Paragraph(
            "<b>Pipeline & Fitness Function:</b> StandardScaler is fitted strictly inside each stratified "
            "5-fold cross-validation fold via a scikit-learn Pipeline to prevent data leakage. Optimization "
            "minimizes <b>Fitness(C, gamma) = 1 - Mean(5-Fold CV F1-Score)</b> in log10 space over "
            "C in [0.001, 1000] and gamma in [0.00001, 10]. Exact evaluation counting enforces a hard budget "
            f"of {prof['eval_budget']} fitness evaluations per run. "
            "Note: Upstream MEALPY 3.1.0 OriginalAOO allocates levy_steps with size n_dims instead of "
            "(pop_size, n_dims); a single-line shape patch (PatchedOriginalAOO) resolves this IndexError "
            "for 2D tuning while preserving all original algorithm equations.",
            body_style,
        )
    )

    # 3. Optimization Results Table
    story.append(Paragraph("3. Optimization Results Summary (5-Fold CV Fitness)", h1_style))
    sum_rows = [["Rank", "Alg.", "Best", "Mean", "Worst", "Sample SD", "Median", "Best CV F1", "Time (s)"]]
    for r in bundle["summary"]:
        sum_rows.append(
            [
                f"#{r['rank']}",
                r["algorithm"],
                f"{r['best_fitness']:.6f}",
                f"{r['mean_fitness']:.6f}",
                f"{r['worst_fitness']:.6f}",
                f"{r['std_fitness']:.6f}",
                f"{r['median_fitness']:.6f}",
                f"{r['best_f1_cv']:.4f}",
                f"{r['mean_runtime_s']:.2f}",
            ]
        )
    story.append(_styled_table(sum_rows, col_widths=[1.1*cm, 1.4*cm, 2.0*cm, 2.0*cm, 2.0*cm, 2.0*cm, 2.0*cm, 1.9*cm, 1.7*cm]))
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(findings["preliminary_note"], muted_style))

    # 4. Statistical Analysis
    story.append(Paragraph("4. Statistical Significance Analysis", h1_style))
    story.append(
        Paragraph(
            f"<b>Omnibus Friedman Test</b> ({friedman['n_blocks']} matched seed blocks): "
            f"chi-square = {friedman['statistic']:.4f}, p = {friedman['p_value']:.4f} "
            f"({'significant' if friedman['significant'] else 'not significant'} at alpha = {bundle['statistics']['alpha']}).",
            body_style,
        )
    )
    wilc_rows = [["Pair", "W Stat", "Raw p", "Holm Adj. p", "Significant?", "Observed Direction"]]
    for w in bundle["statistics"]["wilcoxon_pairwise"]:
        wilc_rows.append(
            [
                f"{w['algorithm_a']} vs {w['algorithm_b']}",
                f"{w['statistic']:.2f}",
                f"{w['p_raw']:.4f}",
                f"{w['p_adjusted_holm']:.4f}",
                "Yes" if w["significant_holm"] else "No",
                w["direction"],
            ]
        )
    story.append(_styled_table(wilc_rows, col_widths=[2.5*cm, 1.6*cm, 1.7*cm, 2.0*cm, 1.8*cm, 6.5*cm]))
    story.append(
        Paragraph(
            "Note: A non-significant p-value does not prove two algorithms are identical; it indicates "
            "insufficient evidence to reject the null hypothesis at alpha = 0.05.",
            muted_style,
        )
    )

    # 5. Held-out Test Set Evaluation
    story.append(PageBreak())
    story.append(Paragraph("5. Held-Out Test Set Evaluation (Untouched 20% Split)", h1_style))
    eval_rows = [["Model", "C", "gamma", "CV F1", "Accuracy", "Precision", "Recall", "Test F1", "ROC-AUC"]]
    for m in bundle["model_evaluation"]:
        g_str = f"{m['gamma']:.5f}" if isinstance(m["gamma"], (int, float)) else str(m["gamma"])
        eval_rows.append(
            [
                m["model"],
                f"{m['C']:.3f}",
                g_str,
                f"{m['cv_f1_mean']:.4f}",
                f"{m['test_accuracy']:.4f}",
                f"{m['test_precision']:.4f}",
                f"{m['test_recall']:.4f}",
                f"{m['test_f1']:.4f}",
                f"{m['test_roc_auc']:.4f}",
            ]
        )
    story.append(_styled_table(eval_rows, col_widths=[3.4*cm, 1.5*cm, 1.7*cm, 1.5*cm, 1.6*cm, 1.6*cm, 1.5*cm, 1.6*cm, 1.7*cm]))
    story.append(Spacer(1, 0.35 * cm))

    # 6. Key Findings
    story.append(Paragraph("6. Key Evidence-Based Findings", h1_style))
    for bullet in findings["bullets"]:
        story.append(Paragraph(f"&bull; {bullet['text']}", body_style))

    # 7. Figures
    story.append(Paragraph("7. Publication Figures", h1_style))
    for fname, caption in [
        ("01_mean_convergence.png", "Figure 1: Mean best-so-far convergence curves with sample SD bands across matched FE checkpoints."),
        ("03_fitness_boxplot.png", "Figure 2: Distribution of final best fitness across all 30 independent runs per algorithm."),
        ("09_wilcoxon_heatmap.png", "Figure 3: Pairwise Wilcoxon signed-rank test heatmap (Holm-adjusted p-values, * indicates p < 0.05)."),
        ("12_roc_curves.png", "Figure 4: Held-out test set ROC curves comparing Baseline SVM and CV-selected metaheuristic models."),
        ("13_search_space.png", "Figure 5: Explored log10(C) vs log10(gamma) hyperparameter search space with best observed points."),
    ]:
        fpath = fig_dir / fname
        if fpath.exists():
            story.append(Image(str(fpath), width=15.8 * cm, height=9.2 * cm, kind="proportional"))
            story.append(Paragraph(caption, muted_style))
            story.append(Spacer(1, 0.3 * cm))

    # 8. References
    story.append(PageBreak())
    story.append(Paragraph("8. Limitations & Conclusion", h1_style))
    story.append(
        Paragraph(
            "This study evaluates a single benchmark dataset (WDBC, 569 samples) with two tuned SVM "
            "hyperparameters (C and gamma) under a fixed RBF kernel. Generalization to other clinical "
            "or high-dimensional tabular datasets requires independent replication. The leading algorithm "
            f"by observed mean CV fitness is <b>{findings['leading_algorithm']}</b> "
            f"(statistically confirmed via Friedman + Holm Wilcoxon: "
            f"<b>{'Yes' if findings['leading_statistically_confirmed'] else 'No'}</b>).",
            body_style,
        )
    )

    story.append(Paragraph("9. Verified Scientific References", h1_style))
    for a in bundle["algorithms"]:
        story.append(
            Paragraph(
                f"<b>[{a['key']}]</b> {a['authors']} ({a['year']}). <i>{a['paper_title']}.</i> "
                f"{a['venue']}. {a['doi']}",
                muted_style,
            )
        )
    story.append(
        Paragraph(
            "<b>[MEALPY]</b> Van Thieu, N., & Mirjalili, S. (2023). <i>MEALPY: An open-source library "
            "for latest meta-heuristic algorithms in Python.</i> Journal of Systems Architecture, 139, 102871. "
            "https://doi.org/10.1016/j.sysarc.2023.102871",
            muted_style,
        )
    )

    doc.build(story)
    shutil.copy2(out_pdf, frontend_pdf)
    print(f"[PDF SAVED] {out_pdf}")
    print(f"[PDF SYNCED] {frontend_pdf}")
    return out_pdf


if __name__ == "__main__":
    import sys
    prof = sys.argv[1] if len(sys.argv) > 1 else "full"
    build_report(prof)
