import { useTranslation } from "react-i18next";
import { Download, ExternalLink, FileJson, FileSpreadsheet, FileText } from "lucide-react";
import { SectionHeader } from "../components/SectionHeader";
import { ALGORITHM_COLORS, type AlgorithmKey, type ExperimentBundle } from "../types/experiment";

interface FindingsDownloadsSectionProps {
  bundle: ExperimentBundle;
  activeProfileName: string;
}

export function FindingsDownloadsSection({
  bundle,
  activeProfileName,
}: FindingsDownloadsSectionProps) {
  const { t } = useTranslation();
  const basePath = `./data/${activeProfileName}`;

  const downloads = [
    { label: t("downloads.rawCsv"), href: `${basePath}/runs_raw.csv`, icon: FileSpreadsheet },
    { label: t("downloads.summaryCsv"), href: `${basePath}/summary.csv`, icon: FileSpreadsheet },
    { label: t("downloads.wilcoxonCsv"), href: `${basePath}/wilcoxon_pairwise.csv`, icon: FileSpreadsheet },
    { label: t("downloads.modelCsv"), href: `${basePath}/model_evaluation.csv`, icon: FileSpreadsheet },
    { label: t("downloads.bundleJson"), href: `${basePath}/experiment_bundle.json`, icon: FileJson },
    { label: t("downloads.reportPdf"), href: `./data/RESEARCH_REPORT.pdf`, icon: FileText },
  ];

  const leaderColor =
    ALGORITHM_COLORS[bundle.findings.leading_algorithm as AlgorithmKey] ?? "#264D40";

  return (
    <>
      {/* Findings & Conclusion */}
      <section id="findings" className="py-10 sm:py-14">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <SectionHeader
            eyebrow={t("findings.eyebrow")}
            title={t("findings.title")}
          />

          <div className="lab-card p-6 sm:p-8">
            <div className="flex flex-wrap items-center justify-between gap-4 border-b border-border pb-5">
              <div>
                <p className="text-xs font-medium text-muted">
                  {t("findings.leadingLabel")}
                </p>
                <p
                  className="ltr-inline mt-1 text-2xl font-extrabold"
                  style={{ color: leaderColor }}
                >
                  {bundle.findings.leading_algorithm}
                </p>
              </div>
              <span
                className={`rounded-full border px-3.5 py-1 text-xs font-semibold ${
                  bundle.findings.leading_statistically_confirmed
                    ? "border-primary/30 bg-primary/10 text-primary"
                    : "border-secondary/30 bg-secondary/10 text-ink"
                }`}
              >
                {bundle.findings.leading_statistically_confirmed
                  ? t("findings.statConfirmed")
                  : t("findings.statNotConfirmed")}
              </span>
            </div>

            <p className="mt-4 rounded-xl border border-border bg-canvas px-4 py-3 text-xs font-medium text-muted">
              {bundle.findings.preliminary_note}
            </p>

            <ul className="mt-5 space-y-2.5">
              {bundle.findings.bullets.map((b, idx) => (
                <li
                  key={`${b.category}-${idx}`}
                  className="flex items-start gap-2.5 text-sm leading-relaxed text-ink"
                >
                  <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-primary" />
                  <span>{b.text}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      {/* Downloads & References */}
      <section id="downloads" className="py-10 sm:py-14">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <SectionHeader
            eyebrow={t("downloads.eyebrow")}
            title={t("downloads.title")}
            subtitle={t("downloads.subtitle")}
          />

          <div className="mb-8 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {downloads.map((d) => {
              const Icon = d.icon;
              return (
                <a
                  key={d.href}
                  href={d.href}
                  download
                  className="lab-card flex items-center justify-between gap-2 p-4 text-xs font-semibold text-ink transition-colors hover:border-primary hover:text-primary"
                >
                  <span className="flex items-center gap-2">
                    <Icon className="h-4 w-4 shrink-0 text-primary" />
                    {d.label}
                  </span>
                  <Download className="h-3.5 w-3.5 shrink-0 text-muted" />
                </a>
              );
            })}
          </div>

          <div className="lab-card p-6">
            <h3 className="mb-4 text-base font-bold text-ink">
              {t("downloads.referencesTitle")}
            </h3>
            <ul className="space-y-3 text-xs leading-relaxed text-muted" dir="ltr">
              {bundle.algorithms.map((a) => (
                <li key={a.key} className="border-b border-border/50 pb-2.5 last:border-b-0 last:pb-0">
                  <span className="font-bold" style={{ color: a.color }}>
                    [{a.key}]
                  </span>{" "}
                  <span className="text-ink">{a.authors} ({a.year}).</span>{" "}
                  <em>“{a.paper_title}.”</em> {a.venue}.{" "}
                  <a
                    href={a.doi}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-0.5 font-semibold text-primary hover:underline"
                  >
                    Link <ExternalLink className="h-3 w-3" />
                  </a>
                </li>
              ))}
              <li className="pt-1">
                <span className="font-bold text-primary">[MEALPY]</span>{" "}
                <span className="text-ink">Van Thieu, N., & Mirjalili, S. (2023).</span>{" "}
                <em>“MEALPY: An open-source library for latest meta-heuristic algorithms in Python.”</em>{" "}
                Journal of Systems Architecture, 139, 102871.{" "}
                <a
                  href="https://doi.org/10.1016/j.sysarc.2023.102871"
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-0.5 font-semibold text-primary hover:underline"
                >
                  DOI <ExternalLink className="h-3 w-3" />
                </a>
              </li>
            </ul>
          </div>
        </div>
      </section>
    </>
  );
}
