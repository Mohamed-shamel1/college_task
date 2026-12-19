import { useTranslation } from "react-i18next";
import { ArrowDownRight, Play } from "lucide-react";
import type { ExperimentBundle } from "../types/experiment";

interface HeroSectionProps {
  bundle: ExperimentBundle | null;
}

export function HeroSection({ bundle }: HeroSectionProps) {
  const { t } = useTranslation();

  const metaItems = [
    { label: t("hero.meta.problem"), value: t("hero.meta.problemVal"), ltr: false },
    { label: t("hero.meta.dataset"), value: t("hero.meta.datasetVal"), ltr: true },
    { label: t("hero.meta.model"), value: t("hero.meta.modelVal"), ltr: true },
    { label: t("hero.meta.algorithms"), value: t("hero.meta.algorithmsVal"), ltr: false },
    {
      label: t("hero.meta.runs"),
      value: bundle ? `${bundle.profile.n_runs} × ${bundle.profile.eval_budget} FE` : "30 × 600 FE",
      ltr: true,
    },
    { label: t("hero.meta.fitness"), value: t("hero.meta.fitnessVal"), ltr: true },
  ];

  return (
    <section id="overview" className="py-12 sm:py-16 lg:py-20">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="lab-card p-6 sm:p-10 lg:p-12">
          <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-secondary/30 bg-secondary/10 px-3.5 py-1 text-xs font-semibold text-ink">
            <span className="h-2 w-2 rounded-full bg-secondary" />
            {t("hero.badge")}
          </div>

          <h1 className="max-w-4xl text-3xl font-extrabold tracking-tight text-primary sm:text-4xl lg:text-5xl">
            {t("hero.title")}
          </h1>

          <p className="mt-4 max-w-3xl text-base font-semibold leading-snug text-ink sm:text-lg">
            {t("hero.researchTitle")}
          </p>

          <p className="mt-3 max-w-3xl text-sm leading-relaxed text-muted sm:text-base">
            {t("hero.description")}
          </p>

          <div className="mt-7 flex flex-wrap items-center gap-3">
            <a
              href="#race"
              className="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-3 text-sm font-semibold text-white transition-opacity hover:opacity-90"
            >
              <Play className="h-4 w-4" />
              {t("hero.cta")}
            </a>
            <a
              href="#results"
              className="inline-flex items-center gap-1.5 rounded-xl border border-border bg-canvas px-5 py-3 text-sm font-semibold text-ink transition-colors hover:border-primary hover:text-primary"
            >
              {t("hero.secondaryCta")}
              <ArrowDownRight className="h-4 w-4" />
            </a>
          </div>

          <div className="mt-10 grid grid-cols-1 gap-3 border-t border-border pt-7 sm:grid-cols-2 lg:grid-cols-3">
            {metaItems.map((item) => (
              <div
                key={item.label}
                className="rounded-xl border border-border/80 bg-canvas/70 px-4 py-3"
              >
                <p className="text-xs font-medium text-muted">{item.label}</p>
                <p className={`mt-1 text-sm font-bold text-ink ${item.ltr ? "ltr-inline" : ""}`}>
                  {item.value}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
