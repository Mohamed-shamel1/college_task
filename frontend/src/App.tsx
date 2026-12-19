import { useEffect, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import { Upload, AlertTriangle } from "lucide-react";
import { Header } from "./sections/Header";
import { HeroSection } from "./sections/HeroSection";
import { MethodologySection } from "./sections/MethodologySection";
import { AlgorithmsSection } from "./sections/AlgorithmsSection";
import { RaceSection } from "./sections/RaceSection";
import { ResultsSection } from "./sections/ResultsSection";
import { EvaluationSection } from "./sections/EvaluationSection";
import { StatisticsSection } from "./sections/StatisticsSection";
import { FindingsDownloadsSection } from "./sections/FindingsDownloadsSection";
import type { ExperimentBundle, ManifestProfile } from "./types/experiment";
import {
  fetchExperimentBundle,
  fetchManifest,
  validateBundleShape,
} from "./utils/dataLoader";

export default function App() {
  const { t } = useTranslation();
  const [profiles, setProfiles] = useState<ManifestProfile[]>([]);
  const [activeProfile, setActiveProfile] = useState<string>("");
  const [bundle, setBundle] = useState<ExperimentBundle | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    let cancelled = false;
    async function init() {
      setLoading(true);
      const manifest = await fetchManifest();
      if (cancelled) return;
      if (!manifest || manifest.profiles.length === 0) {
        setLoading(false);
        return;
      }
      setProfiles(manifest.profiles);
      const def = manifest.default_profile || manifest.profiles[0].name;
      setActiveProfile(def);
      const entry = manifest.profiles.find((p) => p.name === def) ?? manifest.profiles[0];
      try {
        const loaded = await fetchExperimentBundle(`./${entry.data_url}`);
        if (!cancelled) setBundle(loaded);
      } catch (err) {
        if (!cancelled) setError(err instanceof Error ? err.message : "Failed to load data");
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    init();
    return () => {
      cancelled = true;
    };
  }, []);

  const handleSelectProfile = async (name: string) => {
    const entry = profiles.find((p) => p.name === name);
    if (!entry) return;
    setLoading(true);
    setError(null);
    try {
      const loaded = await fetchExperimentBundle(`./${entry.data_url}`);
      setActiveProfile(name);
      setBundle(loaded);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load profile");
    } finally {
      setLoading(false);
    }
  };

  const handleFileImport = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    try {
      const text = await file.text();
      const parsed: unknown = JSON.parse(text);
      if (!validateBundleShape(parsed)) {
        setError(t("states.invalidJson"));
        return;
      }
      setError(null);
      setActiveProfile(parsed.profile.name);
      setBundle(parsed);
    } catch {
      setError(t("states.invalidJson"));
    } finally {
      event.target.value = "";
    }
  };

  return (
    <div className="min-h-screen bg-canvas text-ink">
      <Header />

      <main>
        <HeroSection bundle={bundle} />

        {error && (
          <div className="mx-auto mb-6 max-w-7xl px-4 sm:px-6 lg:px-8">
            <div className="flex items-center gap-2 rounded-2xl border border-secondary/40 bg-secondary/10 px-4 py-3 text-sm text-ink">
              <AlertTriangle className="h-4 w-4 shrink-0 text-secondary" />
              <span>{error}</span>
            </div>
          </div>
        )}

        {loading && (
          <div className="mx-auto max-w-7xl px-4 py-16 text-center text-sm text-muted sm:px-6 lg:px-8">
            {t("states.loading")}
          </div>
        )}

        {!loading && !bundle && (
          <section className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
            <div className="lab-card p-8 text-center sm:p-12">
              <h2 className="text-xl font-bold text-ink">{t("states.emptyTitle")}</h2>
              <p className="mx-auto mt-2 max-w-xl text-sm text-muted">
                {t("states.emptyBody")}
              </p>
              <input
                ref={fileInputRef}
                type="file"
                accept="application/json,.json"
                onChange={handleFileImport}
                className="hidden"
              />
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                className="mt-6 inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-white hover:opacity-90"
              >
                <Upload className="h-4 w-4" />
                {t("states.importBtn")}
              </button>
            </div>
          </section>
        )}

        {!loading && bundle && (
          <>
            <MethodologySection bundle={bundle} />
            <AlgorithmsSection algorithms={bundle.algorithms} />
            <RaceSection
              bundle={bundle}
              profiles={profiles}
              activeProfileName={activeProfile}
              onSelectProfile={handleSelectProfile}
            />
            <ResultsSection bundle={bundle} />
            <EvaluationSection bundle={bundle} />
            <StatisticsSection bundle={bundle} />
            <FindingsDownloadsSection
              bundle={bundle}
              activeProfileName={activeProfile}
            />
          </>
        )}
      </main>

      <footer className="mt-10 border-t border-border bg-card/60 py-8">
        <div className="mx-auto max-w-7xl px-4 text-center text-xs leading-relaxed text-muted sm:px-6 lg:px-8">
          {t("footer.note")}
        </div>
      </footer>
    </div>
  );
}
