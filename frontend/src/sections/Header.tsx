import { useTranslation } from "react-i18next";
import { FlaskConical, Globe } from "lucide-react";

const NAV_ITEMS = [
  { id: "overview", key: "nav.overview" },
  { id: "algorithms", key: "nav.algorithms" },
  { id: "race", key: "nav.race" },
  { id: "results", key: "nav.results" },
  { id: "statistics", key: "nav.statistics" },
];

export function Header() {
  const { t, i18n } = useTranslation();
  const isArabic = i18n.language === "ar";

  const toggleLanguage = () => {
    i18n.changeLanguage(isArabic ? "en" : "ar");
  };

  return (
    <header className="sticky top-0 z-40 border-b border-border/90 bg-canvas/95 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-3.5 sm:px-6 lg:px-8">
        <a href="#overview" className="flex items-center gap-2.5 text-ink">
          <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-primary text-white">
            <FlaskConical className="h-5 w-5" />
          </span>
          <div className="leading-tight">
            <span className="block text-sm font-bold sm:text-base">
              {t("brand.title")}
            </span>
            <span className="hidden text-[11px] text-muted sm:block">
              {t("brand.subtitle")}
            </span>
          </div>
        </a>

        <nav className="hidden items-center gap-6 md:flex">
          {NAV_ITEMS.map((item) => (
            <a
              key={item.id}
              href={`#${item.id}`}
              className="text-sm font-medium text-muted transition-colors hover:text-primary"
            >
              {t(item.key)}
            </a>
          ))}
        </nav>

        <button
          type="button"
          onClick={toggleLanguage}
          className="inline-flex items-center gap-1.5 rounded-full border border-border bg-card px-3.5 py-1.5 text-xs font-semibold text-ink transition-colors hover:border-primary hover:text-primary"
          aria-label="Switch language"
        >
          <Globe className="h-3.5 w-3.5 text-primary" />
          <span className="ltr-inline">{isArabic ? "EN" : "العربية"}</span>
        </button>
      </div>
    </header>
  );
}
