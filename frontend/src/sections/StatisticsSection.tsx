import { useTranslation } from "react-i18next";
import { AlertCircle, CheckCircle2, MinusCircle } from "lucide-react";
import { SectionHeader } from "../components/SectionHeader";
import { ALGORITHM_COLORS, type ExperimentBundle } from "../types/experiment";
import { formatNum } from "../utils/dataLoader";

interface StatisticsSectionProps {
  bundle: ExperimentBundle;
}

export function StatisticsSection({ bundle }: StatisticsSectionProps) {
  const { t } = useTranslation();
  const friedman = bundle.statistics.friedman;
  const pairs = bundle.statistics.wilcoxon_pairwise;

  return (
    <section id="statistics" className="py-10 sm:py-14">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <SectionHeader
          eyebrow={t("statistics.eyebrow")}
          title={t("statistics.title")}
          subtitle={t("statistics.subtitle")}
        />

        {/* Omnibus Friedman Summary */}
        <div className="lab-card mb-6 p-5">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h3 className="text-base font-bold text-ink">
                {t("statistics.friedmanTitle")}
              </h3>
              <p className="mt-1 text-xs text-muted">{friedman.note}</p>
            </div>
            <span
              className={`inline-flex items-center gap-1.5 rounded-full border px-3.5 py-1 text-xs font-semibold ${
                friedman.significant
                  ? "border-primary/30 bg-primary/10 text-primary"
                  : "border-border bg-canvas text-muted"
              }`}
            >
              {friedman.significant ? (
                <CheckCircle2 className="h-3.5 w-3.5" />
              ) : (
                <MinusCircle className="h-3.5 w-3.5" />
              )}
              {friedman.significant
                ? t("statistics.significant")
                : t("statistics.notSignificant")}
            </span>
          </div>

          <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
            <div className="rounded-xl border border-border bg-canvas/70 p-3">
              <p className="text-[11px] text-muted">{t("statistics.statistic")}</p>
              <p className="ltr-inline mt-1 font-mono text-base font-bold text-ink">
                {formatNum(friedman.statistic, 4)}
              </p>
            </div>
            <div className="rounded-xl border border-border bg-canvas/70 p-3">
              <p className="text-[11px] text-muted">{t("statistics.pValue")}</p>
              <p className="ltr-inline mt-1 font-mono text-base font-bold text-ink">
                {formatNum(friedman.p_value, 4)}
              </p>
            </div>
            <div className="rounded-xl border border-border bg-canvas/70 p-3">
              <p className="text-[11px] text-muted">{t("statistics.blocks")}</p>
              <p className="ltr-inline mt-1 font-mono text-base font-bold text-ink">
                {friedman.n_blocks}
              </p>
            </div>
            <div className="rounded-xl border border-border bg-canvas/70 p-3">
              <p className="text-[11px] text-muted">α</p>
              <p className="ltr-inline mt-1 font-mono text-base font-bold text-ink">
                {bundle.statistics.alpha}
              </p>
            </div>
          </div>
        </div>

        {/* Scientific Caveat */}
        <div className="mb-6 flex items-start gap-3 rounded-2xl border border-secondary/30 bg-secondary/10 p-4 text-xs leading-relaxed text-ink">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-secondary" />
          <span>{t("statistics.caveat")}</span>
        </div>

        {/* Pairwise Wilcoxon Table */}
        <div className="lab-card overflow-hidden">
          <div className="table-scroll">
            <table className="w-full text-sm">
              <thead className="border-b border-border bg-canvas/80 text-xs uppercase text-muted">
                <tr>
                  <th className="px-4 py-3 text-start">{t("statistics.table.pair")}</th>
                  <th className="px-4 py-3 text-end">{t("statistics.table.stat")}</th>
                  <th className="px-4 py-3 text-end">{t("statistics.table.pRaw")}</th>
                  <th className="px-4 py-3 text-end">{t("statistics.table.pAdj")}</th>
                  <th className="px-4 py-3 text-center">{t("statistics.table.decision")}</th>
                  <th className="px-4 py-3 text-start">{t("statistics.table.direction")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border/60">
                {pairs.map((row) => (
                  <tr key={`${row.algorithm_a}-${row.algorithm_b}`}>
                    <td className="px-4 py-3">
                      <span className="ltr-inline inline-flex items-center gap-1.5 font-bold">
                        <span style={{ color: ALGORITHM_COLORS[row.algorithm_a] }}>
                          {row.algorithm_a}
                        </span>
                        <span className="text-muted">vs</span>
                        <span style={{ color: ALGORITHM_COLORS[row.algorithm_b] }}>
                          {row.algorithm_b}
                        </span>
                      </span>
                    </td>
                    <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                      {formatNum(row.statistic, 2)}
                    </td>
                    <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                      {formatNum(row.p_raw, 4)}
                    </td>
                    <td className="ltr-inline px-4 py-3 text-end font-mono text-xs font-bold text-ink">
                      {formatNum(row.p_adjusted_holm, 4)}
                    </td>
                    <td className="px-4 py-3 text-center">
                      <span
                        className={`inline-block rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                          row.significant_holm
                            ? "bg-primary/15 text-primary"
                            : "bg-canvas text-muted"
                        }`}
                      >
                        {row.significant_holm ? "Yes (α=0.05)" : "No"}
                      </span>
                    </td>
                    <td className="ltr-inline px-4 py-3 text-xs text-muted">
                      {row.direction}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>
  );
}
