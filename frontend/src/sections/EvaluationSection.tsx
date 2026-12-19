import { useMemo } from "react";
import { useTranslation } from "react-i18next";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { SectionHeader } from "../components/SectionHeader";
import {
  ALGORITHM_COLORS,
  type AlgorithmKey,
  type ExperimentBundle,
} from "../types/experiment";
import { formatNum, formatSci } from "../utils/dataLoader";

interface EvaluationSectionProps {
  bundle: ExperimentBundle;
}

export function EvaluationSection({ bundle }: EvaluationSectionProps) {
  const { t } = useTranslation();

  // Sample ROC curves onto common FPR grid for smooth multi-series Recharts rendering
  const rocData = useMemo(() => {
    const grid = Array.from({ length: 26 }, (_, i) => Number((i * 0.04).toFixed(2)));
    return grid.map((fprTarget) => {
      const point: Record<string, number> = { fpr: fprTarget, diagonal: fprTarget };
      for (const m of bundle.model_evaluation) {
        const fprs = m.roc_curve.fpr;
        const tprs = m.roc_curve.tpr;
        let val = 0;
        for (let i = 0; i < fprs.length; i++) {
          if (fprs[i] <= fprTarget) val = tprs[i];
          else break;
        }
        point[m.algorithm] = val;
      }
      return point;
    });
  }, [bundle.model_evaluation]);

  return (
    <section id="evaluation" className="py-10 sm:py-14">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <SectionHeader
          eyebrow={t("evaluation.eyebrow")}
          title={t("evaluation.title")}
          subtitle={t("evaluation.subtitle")}
        />

        {/* Comparison Table */}
        <div className="lab-card mb-6 overflow-hidden">
          <div className="border-b border-border bg-canvas/60 px-4 py-2.5 text-xs text-muted">
            {t("evaluation.metricNote")}
          </div>
          <div className="table-scroll">
            <table className="w-full text-sm">
              <thead className="border-b border-border bg-canvas/80 text-xs uppercase text-muted">
                <tr>
                  <th className="px-4 py-3 text-start">{t("evaluation.table.model")}</th>
                  <th className="px-4 py-3 text-end">{t("evaluation.table.c")}</th>
                  <th className="px-4 py-3 text-end">{t("evaluation.table.gamma")}</th>
                  <th className="px-4 py-3 text-end">{t("evaluation.table.cvF1")}</th>
                  <th className="px-4 py-3 text-end">{t("evaluation.table.accuracy")}</th>
                  <th className="px-4 py-3 text-end">{t("evaluation.table.precision")}</th>
                  <th className="px-4 py-3 text-end">{t("evaluation.table.recall")}</th>
                  <th className="px-4 py-3 text-end">{t("evaluation.table.f1")}</th>
                  <th className="px-4 py-3 text-end">{t("evaluation.table.auc")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border/60">
                {bundle.model_evaluation.map((m) => {
                  const isBaseline = m.algorithm === "Baseline";
                  const color = isBaseline
                    ? "#242821"
                    : ALGORITHM_COLORS[m.algorithm as AlgorithmKey] ?? "#264D40";
                  return (
                    <tr key={m.model} className={isBaseline ? "bg-canvas/40" : ""}>
                      <td className="px-4 py-3">
                        <span className="inline-flex items-center gap-2 font-semibold text-ink">
                          <span
                            className="h-2.5 w-2.5 rounded-full"
                            style={{ backgroundColor: color }}
                          />
                          <span className="ltr-inline">{m.model}</span>
                        </span>
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                        {formatSci(m.C)}
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                        {typeof m.gamma === "number" ? formatSci(m.gamma) : m.gamma}
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                        {formatNum(m.cv_f1_mean, 4)}
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                        {formatNum(m.test_accuracy, 4)}
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                        {formatNum(m.test_precision, 4)}
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                        {formatNum(m.test_recall, 4)}
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs font-bold text-primary">
                        {formatNum(m.test_f1, 4)}
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                        {formatNum(m.test_roc_auc, 4)}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>

        {/* Metrics Glossary */}
        <div className="mb-6 grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-5">
          {(["accuracy", "precision", "recall", "f1", "auc"] as const).map((k) => (
            <div key={k} className="rounded-xl border border-border bg-card/70 p-3 text-xs text-muted">
              {t(`evaluation.metricsHelp.${k}`)}
            </div>
          ))}
        </div>

        {/* ROC Curve + Confusion Matrices */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="lab-card p-5">
            <h3 className="mb-3 text-base font-bold text-ink">
              {t("evaluation.rocTitle")}
            </h3>
            <div className="h-80 w-full" dir="ltr">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={rocData} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5DFD4" />
                  <XAxis dataKey="fpr" tick={{ fill: "#687268", fontSize: 11 }} />
                  <YAxis domain={[0, 1]} tick={{ fill: "#687268", fontSize: 11 }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#FFFDFA",
                      borderColor: "#E5DFD4",
                      borderRadius: "12px",
                      fontSize: 12,
                    }}
                  />
                  <Legend wrapperStyle={{ fontSize: 11 }} />
                  <Line
                    type="linear"
                    dataKey="diagonal"
                    name="Random"
                    stroke="#A3A8A1"
                    strokeDasharray="4 4"
                    dot={false}
                    strokeWidth={1.2}
                  />
                  {bundle.model_evaluation.map((m) => {
                    const isBase = m.algorithm === "Baseline";
                    return (
                      <Line
                        key={m.algorithm}
                        type="stepAfter"
                        dataKey={m.algorithm}
                        name={`${m.algorithm} (${m.test_roc_auc.toFixed(3)})`}
                        stroke={
                          isBase
                            ? "#242821"
                            : ALGORITHM_COLORS[m.algorithm as AlgorithmKey] ?? "#264D40"
                        }
                        strokeDasharray={isBase ? "5 4" : undefined}
                        strokeWidth={isBase ? 1.8 : 2.1}
                        dot={false}
                      />
                    );
                  })}
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="lab-card p-5">
            <h3 className="mb-3 text-base font-bold text-ink">
              {t("evaluation.cmTitle")}
            </h3>
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
              {bundle.model_evaluation.map((m) => {
                const cm = m.confusion_matrix;
                return (
                  <div
                    key={m.model}
                    className="rounded-xl border border-border bg-canvas/70 p-3 text-center"
                  >
                    <p className="ltr-inline mb-2 text-xs font-bold text-ink">
                      {m.algorithm}
                    </p>
                    <div className="grid grid-cols-2 gap-1 font-mono text-xs" dir="ltr">
                      <div className="rounded-lg bg-primary/15 py-2 font-bold text-primary" title="True Negative">
                        {cm.tn}
                        <span className="block text-[9px] font-normal text-muted">TN</span>
                      </div>
                      <div className="rounded-lg bg-secondary/15 py-2 font-bold text-secondary" title="False Positive">
                        {cm.fp}
                        <span className="block text-[9px] font-normal text-muted">FP</span>
                      </div>
                      <div className="rounded-lg bg-secondary/15 py-2 font-bold text-secondary" title="False Negative">
                        {cm.fn}
                        <span className="block text-[9px] font-normal text-muted">FN</span>
                      </div>
                      <div className="rounded-lg bg-primary/20 py-2 font-bold text-primary" title="True Positive">
                        {cm.tp}
                        <span className="block text-[9px] font-normal text-muted">TP</span>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
