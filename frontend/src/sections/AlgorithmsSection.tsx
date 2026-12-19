import { useState } from "react";
import { useTranslation } from "react-i18next";
import { ChevronDown, ChevronUp, ExternalLink } from "lucide-react";
import { SectionHeader } from "../components/SectionHeader";
import type { AlgorithmSpec } from "../types/experiment";

interface AlgorithmsSectionProps {
  algorithms: AlgorithmSpec[];
}

export function AlgorithmsSection({ algorithms }: AlgorithmsSectionProps) {
  const { t } = useTranslation();
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});

  const toggle = (key: string) =>
    setExpanded((prev) => ({ ...prev, [key]: !prev[key] }));

  return (
    <section id="algorithms" className="py-10 sm:py-14">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <SectionHeader
          eyebrow={t("algorithms.eyebrow")}
          title={t("algorithms.title")}
          subtitle={t("algorithms.subtitle")}
        />

        <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3">
          {algorithms.map((algo) => {
            const isOpen = !!expanded[algo.key];
            return (
              <article
                key={algo.key}
                className="lab-card flex flex-col overflow-hidden"
              >
                <div
                  className="h-1.5 w-full"
                  style={{ backgroundColor: algo.color }}
                />
                <div className="flex flex-1 flex-col p-5">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span
                        className="ltr-inline inline-block rounded-lg px-2.5 py-0.5 text-xs font-bold text-white"
                        style={{ backgroundColor: algo.color }}
                      >
                        {algo.key}
                      </span>
                      <h3 className="mt-2 text-base font-bold text-ink">
                        <span className="ltr-inline">{algo.full_name}</span>
                      </h3>
                    </div>
                    <span className="ltr-inline shrink-0 rounded-md border border-border bg-canvas px-2 py-0.5 text-xs font-semibold text-muted">
                      {algo.year}
                    </span>
                  </div>

                  <p className="mt-3 text-xs font-semibold text-secondary">
                    {t("algorithms.inspiration")}
                  </p>
                  <p className="mt-0.5 text-sm text-ink">{algo.inspiration}</p>

                  <p className="mt-3 text-xs leading-relaxed text-muted">
                    {algo.summary}
                  </p>

                  <div className="mt-4 flex flex-wrap items-center gap-3 text-xs">
                    <a
                      href={algo.doi}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 font-semibold text-primary hover:underline"
                    >
                      {t("algorithms.paperLink")}
                      <ExternalLink className="h-3 w-3" />
                    </a>
                    <a
                      href={algo.mealpy_docs_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 font-medium text-muted hover:text-ink hover:underline"
                    >
                      {t("algorithms.docsLink")}
                      <ExternalLink className="h-3 w-3" />
                    </a>
                  </div>

                  <button
                    type="button"
                    onClick={() => toggle(algo.key)}
                    className="mt-4 inline-flex items-center justify-between rounded-xl border border-border bg-canvas px-3.5 py-2 text-xs font-semibold text-ink transition-colors hover:border-primary"
                  >
                    <span>
                      {isOpen ? t("algorithms.hideDetails") : t("algorithms.howItWorks")}
                    </span>
                    {isOpen ? (
                      <ChevronUp className="h-4 w-4 text-muted" />
                    ) : (
                      <ChevronDown className="h-4 w-4 text-muted" />
                    )}
                  </button>

                  {isOpen && (
                    <div className="mt-3 space-y-3 border-t border-border pt-3 text-xs">
                      <div>
                        <p className="font-bold text-primary">
                          {t("algorithms.exploration")}
                        </p>
                        <p className="mt-1 leading-relaxed text-muted">
                          {algo.exploration_mechanism}
                        </p>
                      </div>
                      <div>
                        <p className="font-bold text-secondary">
                          {t("algorithms.exploitation")}
                        </p>
                        <p className="mt-1 leading-relaxed text-muted">
                          {algo.exploitation_mechanism}
                        </p>
                      </div>
                      <div>
                        <p className="font-bold text-ink">
                          {t("algorithms.pseudocode")}
                        </p>
                        <pre
                          dir="ltr"
                          className="mt-1.5 overflow-x-auto rounded-lg border border-border bg-canvas p-2.5 font-mono text-[11px] leading-relaxed text-ink"
                        >
                          {algo.pseudocode.join("\n")}
                        </pre>
                      </div>
                      <p className="ltr-inline text-[11px] text-muted">
                        {algo.module_path}.{algo.class_name}
                      </p>
                    </div>
                  )}
                </div>
              </article>
            );
          })}
        </div>
      </div>
    </section>
  );
}
