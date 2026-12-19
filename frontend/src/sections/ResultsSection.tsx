import { useMemo } from "react";
import { useTranslation } from "react-i18next";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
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
  ALGORITHM_ORDER,
  type ExperimentBundle,
} from "../types/experiment";
import { formatNum } from "../utils/dataLoader";

interface ResultsSectionProps {
  bundle: ExperimentBundle;
}

export function ResultsSection({ bundle }: ResultsSectionProps) {
  const { t } = useTranslation();

  const meanConvData = useMemo(() => {
    return bundle.checkpoints.map((ev, idx) => {
      const row: Record<string, number> = { eval: ev };
      for (const algo of ALGORITHM_ORDER) {
        const val = bundle.convergence[algo]?.mean[idx];
        if (val !== undefined) row[algo] = val;
      }
      return row;
    });
  }, [bundle]);

  const topMean = bundle.summary[0]?.mean_fitness;

  return (
    <section id="results" className="py-10 sm:py-14">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <SectionHeader
          eyebrow={t("results.eyebrow")}
          title={t("results.title")}
          subtitle={t("results.subtitle")}
        />

        {/* Comparative Summary Table */}
        <div className="lab-card mb-6 overflow-hidden">
          <div className="table-scroll">
            <table className="w-full text-sm">
              <thead className="border-b border-border bg-canvas/80 text-xs uppercase text-muted">
                <tr>
                  <th className="px-4 py-3 text-start">{t("results.table.rank")}</th>
                  <th className="px-4 py-3 text-start">{t("results.table.algorithm")}</th>
                  <th className="px-4 py-3 text-end">{t("results.table.best")}</th>
                  <th className="px-4 py-3 text-end">{t("results.table.mean")}</th>
                  <th className="px-4 py-3 text-end">{t("results.table.worst")}</th>
                  <th className="px-4 py-3 text-end">{t("results.table.std")}</th>
                  <th className="px-4 py-3 text-end">{t("results.table.median")}</th>
                  <th className="px-4 py-3 text-end">{t("results.table.bestF1")}</th>
                  <th className="px-4 py-3 text-end">{t("results.table.runtime")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border/60">
                {bundle.summary.map((row) => {
                  const isTop = row.mean_fitness === topMean;
                  return (
                    <tr
                      key={row.algorithm}
                      className={isTop ? "bg-primary/5" : "hover:bg-canvas/50"}
                    >
                      <td className="ltr-inline px-4 py-3 font-bold text-ink">
                        #{row.rank}
                      </td>
                      <td className="px-4 py-3">
                        <span className="inline-flex items-center gap-2 font-bold text-ink">
                          <span
                            className="h-2.5 w-2.5 rounded-full"
                            style={{ backgroundColor: ALGORITHM_COLORS[row.algorithm] }}
                          />
                          <span className="ltr-inline">{row.algorithm}</span>
                        </span>
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                        {formatNum(row.best_fitness, 5)}
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs font-bold text-primary">
                        {formatNum(row.mean_fitness, 5)}
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                        {formatNum(row.worst_fitness, 5)}
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                        {formatNum(row.std_fitness, 5)}
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                        {formatNum(row.median_fitness, 5)}
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                        {formatNum(row.best_f1_cv, 4)}
                      </td>
                      <td className="ltr-inline px-4 py-3 text-end font-mono text-xs">
                        {formatNum(row.mean_runtime_s, 2)}s
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>

        {/* Mean Convergence + Distribution + Runtime */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="lab-card p-5 lg:col-span-2">
            <h3 className="mb-3 text-base font-bold text-ink">
              {t("results.meanConvergence")}
            </h3>
            <div className="h-72 w-full" dir="ltr">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={meanConvData} margin={{ top: 8, right: 16, left: 4, bottom: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5DFD4" />
                  <XAxis dataKey="eval" tick={{ fill: "#687268", fontSize: 11 }} />
                  <YAxis
                    domain={["auto", "auto"]}
                    tick={{ fill: "#687268", fontSize: 11 }}
                    tickFormatter={(v) => Number(v).toFixed(3)}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#FFFDFA",
                      borderColor: "#E5DFD4",
                      borderRadius: "12px",
                      fontSize: 12,
                    }}
                    formatter={(v: number) => v.toFixed(6)}
                  />
                  <Legend wrapperStyle={{ fontSize: 12 }} />
                  {ALGORITHM_ORDER.map((algo) => (
                    <Line
                      key={algo}
                      type="monotone"
                      dataKey={algo}
                      stroke={ALGORITHM_COLORS[algo]}
                      strokeWidth={2.3}
                      dot={false}
                    />
                  ))}
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="lab-card p-5">
            <h3 className="mb-3 text-base font-bold text-ink">
              {t("results.distributionChart")}
            </h3>
            <div className="h-64 w-full" dir="ltr">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={bundle.summary} margin={{ top: 8, right: 16, left: 4, bottom: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5DFD4" />
                  <XAxis dataKey="algorithm" tick={{ fill: "#687268", fontSize: 12 }} />
                  <YAxis domain={["auto", "auto"]} tick={{ fill: "#687268", fontSize: 11 }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#FFFDFA",
                      borderColor: "#E5DFD4",
                      borderRadius: "12px",
                      fontSize: 12,
                    }}
                    formatter={(v: number) => v.toFixed(6)}
                  />
                  <Legend wrapperStyle={{ fontSize: 12 }} />
                  <Bar dataKey="best_fitness" name="Best" fill="#264D40" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="mean_fitness" name="Mean" fill="#B98454" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="worst_fitness" name="Worst" fill="#8C6D62" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="lab-card p-5">
            <h3 className="mb-3 text-base font-bold text-ink">
              {t("results.runtimeChart")}
            </h3>
            <div className="h-64 w-full" dir="ltr">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={bundle.summary} margin={{ top: 8, right: 16, left: 4, bottom: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5DFD4" />
                  <XAxis dataKey="algorithm" tick={{ fill: "#687268", fontSize: 12 }} />
                  <YAxis tick={{ fill: "#687268", fontSize: 11 }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#FFFDFA",
                      borderColor: "#E5DFD4",
                      borderRadius: "12px",
                      fontSize: 12,
                    }}
                    formatter={(v: number) => `${v.toFixed(2)} s`}
                  />
                  <Bar dataKey="mean_runtime_s" name="Mean Time (s)" radius={[6, 6, 0, 0]}>
                    {bundle.summary.map((row) => (
                      <Cell key={row.algorithm} fill={ALGORITHM_COLORS[row.algorithm]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
