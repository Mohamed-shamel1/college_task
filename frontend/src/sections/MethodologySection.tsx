import { useTranslation } from "react-i18next";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { SectionHeader } from "../components/SectionHeader";
import type { ExperimentBundle } from "../types/experiment";

interface MethodologySectionProps {
  bundle: ExperimentBundle;
}

export function MethodologySection({ bundle }: MethodologySectionProps) {
  const { t } = useTranslation();
  const workflow = t("methodology.workflow", { returnObjects: true }) as Array<{
    step: string;
    title: string;
    desc: string;
  }>;

  const dist = bundle.dataset.class_distribution;
  const chartData = [
    {
      split: t("methodology.train"),
      benign: dist.train.benign,
      malignant: dist.train.malignant,
    },
    {
      split: t("methodology.test"),
      benign: dist.test.benign,
      malignant: dist.test.malignant,
    },
  ];

  return (
    <section id="methodology" className="py-10 sm:py-14">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <SectionHeader
          eyebrow={t("methodology.eyebrow")}
          title={t("methodology.title")}
          subtitle={t("methodology.subtitle")}
        />

        {/* Workflow strip */}
        <div className="mb-6 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-6">
          {workflow.map((item) => (
            <div key={item.step} className="lab-card flex flex-col p-4">
              <span className="mb-2 inline-flex h-7 w-7 items-center justify-center rounded-lg bg-primary/10 text-xs font-bold text-primary">
                {item.step}
              </span>
              <h3 className="text-sm font-bold text-ink">{item.title}</h3>
              <p className="mt-1.5 text-xs leading-relaxed text-muted">
                {item.desc}
              </p>
            </div>
          ))}
        </div>

        {/* Class distribution + Fitness formula */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="lab-card p-6">
            <h3 className="mb-4 text-base font-bold text-ink">
              {t("methodology.classChartTitle")}
            </h3>
            <div className="h-64 w-full" dir="ltr">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5DFD4" />
                  <XAxis dataKey="split" tick={{ fill: "#687268", fontSize: 12 }} />
                  <YAxis tick={{ fill: "#687268", fontSize: 12 }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#FFFDFA",
                      borderColor: "#E5DFD4",
                      borderRadius: "12px",
                    }}
                  />
                  <Legend wrapperStyle={{ fontSize: 12 }} />
                  <Bar
                    dataKey="benign"
                    name={t("methodology.benign")}
                    fill="#398A70"
                    radius={[6, 6, 0, 0]}
                  />
                  <Bar
                    dataKey="malignant"
                    name={t("methodology.malignant")}
                    fill="#A47551"
                    radius={[6, 6, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="flex flex-col gap-5">
            <div className="lab-card flex-1 p-6">
              <h3 className="text-base font-bold text-ink">
                {t("methodology.fitnessTitle")}
              </h3>
              <div className="mt-4 rounded-xl border border-border bg-canvas px-4 py-5 text-center">
                <span className="ltr-inline font-mono text-base font-bold text-primary sm:text-lg">
                  Fitness(C, γ) = 1 − Mean(F1_5fold_CV)
                </span>
              </div>
              <p className="mt-4 text-sm leading-relaxed text-muted">
                {t("methodology.fitnessDesc")}
              </p>
            </div>

            <div className="lab-card p-6">
              <h3 className="mb-3 text-base font-bold text-ink">
                {t("methodology.boundsTitle")}
              </h3>
              <div className="grid grid-cols-2 gap-3 text-sm">
                <div className="rounded-xl border border-border bg-canvas p-3">
                  <p className="text-xs text-muted">C (Regularization)</p>
                  <p className="ltr-inline mt-1 font-mono font-bold text-ink">
                    [0.001, 1000]
                  </p>
                  <p className="ltr-inline text-[11px] text-muted">
                    log₁₀(C) ∈ [-3, 3]
                  </p>
                </div>
                <div className="rounded-xl border border-border bg-canvas p-3">
                  <p className="text-xs text-muted">γ (RBF Kernel)</p>
                  <p className="ltr-inline mt-1 font-mono font-bold text-ink">
                    [0.00001, 10]
                  </p>
                  <p className="ltr-inline text-[11px] text-muted">
                    log₁₀(γ) ∈ [-5, 1]
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
