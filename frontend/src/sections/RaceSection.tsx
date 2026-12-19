import { useEffect, useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import {
  Pause,
  Play,
  RotateCcw,
  SkipForward,
  Info,
} from "lucide-react";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";
import { SectionHeader } from "../components/SectionHeader";
import {
  ALGORITHM_COLORS,
  ALGORITHM_ORDER,
  type AlgorithmKey,
  type ExperimentBundle,
  type ManifestProfile,
} from "../types/experiment";
import { formatNum, formatSci } from "../utils/dataLoader";

interface RaceSectionProps {
  bundle: ExperimentBundle;
  profiles: ManifestProfile[];
  activeProfileName: string;
  onSelectProfile: (name: string) => void;
}

export function RaceSection({
  bundle,
  profiles,
  activeProfileName,
  onSelectProfile,
}: RaceSectionProps) {
  const { t } = useTranslation();
  const seeds = bundle.profile.seeds;
  const [selectedSeed, setSelectedSeed] = useState<number>(seeds[0] ?? 0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speed, setSpeed] = useState<number>(1);
  const [stepIdx, setStepIdx] = useState<number>(0);

  const checkpoints = bundle.checkpoints;
  const maxStep = Math.max(0, checkpoints.length - 1);

  useEffect(() => {
    setSelectedSeed(bundle.profile.seeds[0] ?? 0);
    setStepIdx(Math.max(0, bundle.checkpoints.length - 1));
    setIsPlaying(false);
  }, [bundle]);

  useEffect(() => {
    if (!isPlaying) return;
    if (stepIdx >= maxStep) {
      setIsPlaying(false);
      return;
    }
    const timer = window.setInterval(() => {
      setStepIdx((prev) => {
        if (prev >= maxStep) {
          setIsPlaying(false);
          return prev;
        }
        return prev + 1;
      });
    }, Math.max(60, 260 / speed));
    return () => window.clearInterval(timer);
  }, [isPlaying, speed, maxStep, stepIdx]);

  const currentEval = checkpoints[stepIdx] ?? bundle.profile.eval_budget;

  const seedRecordings = useMemo(() => {
    const map: Partial<Record<AlgorithmKey, (typeof bundle.recordings)[number]>> = {};
    for (const rec of bundle.recordings) {
      if (rec.seed === selectedSeed) {
        map[rec.algorithm] = rec;
      }
    }
    return map;
  }, [bundle.recordings, selectedSeed]);

  const liveCards = useMemo(() => {
    const items = ALGORITHM_ORDER.map((algo) => {
      const rec = seedRecordings[algo];
      const pt = rec?.curve[Math.min(stepIdx, (rec.curve.length || 1) - 1)];
      return {
        algorithm: algo,
        color: ALGORITHM_COLORS[algo],
        fitness: pt?.best_fitness ?? null,
        C: pt?.C ?? null,
        gamma: pt?.gamma ?? null,
        log10_C: pt?.log10_C ?? null,
        log10_gamma: pt?.log10_gamma ?? null,
        eval: Math.min(currentEval, rec?.eval_count ?? currentEval),
        budget: bundle.profile.eval_budget,
      };
    });

    const sorted = [...items]
      .filter((i) => i.fitness !== null)
      .sort((a, b) => (a.fitness ?? 1) - (b.fitness ?? 1));

    const rankMap: Record<string, number> = {};
    sorted.forEach((item, idx) => {
      if (idx > 0 && sorted[idx - 1].fitness === item.fitness) {
        rankMap[item.algorithm] = rankMap[sorted[idx - 1].algorithm];
      } else {
        rankMap[item.algorithm] = idx + 1;
      }
    });

    return items.map((item) => ({
      ...item,
      rank: rankMap[item.algorithm] ?? null,
    }));
  }, [seedRecordings, stepIdx, currentEval, bundle.profile.eval_budget]);

  const chartSeries = useMemo(() => {
    return checkpoints.slice(0, stepIdx + 1).map((ev, idx) => {
      const row: Record<string, number> = { eval: ev };
      for (const algo of ALGORITHM_ORDER) {
        const pt = seedRecordings[algo]?.curve[idx];
        if (pt) row[algo] = pt.best_fitness;
      }
      return row;
    });
  }, [checkpoints, stepIdx, seedRecordings]);

  const searchScatterByAlgo = useMemo(() => {
    const out: Record<AlgorithmKey, Array<{ x: number; y: number; fitness: number }>> = {
      BBOA: [],
      APO: [],
      SBOA: [],
      AOO: [],
      GJA: [],
    };
    for (const algo of ALGORITHM_ORDER) {
      const rec = seedRecordings[algo];
      if (!rec) continue;
      out[algo] = rec.trace
        .filter((p) => p.eval <= currentEval)
        .map((p) => ({ x: p.log10_C, y: p.log10_gamma, fitness: p.fitness }));
    }
    return out;
  }, [seedRecordings, currentEval]);

  const bestMarkers = useMemo(() => {
    return liveCards
      .filter((c) => c.log10_C !== null && c.log10_gamma !== null)
      .map((c) => ({
        algorithm: c.algorithm,
        x: c.log10_C as number,
        y: c.log10_gamma as number,
        fitness: c.fitness as number,
        color: c.color,
      }));
  }, [liveCards]);

  const handleRestart = () => {
    setIsPlaying(false);
    setStepIdx(0);
  };

  const handlePlayToggle = () => {
    if (!isPlaying && stepIdx >= maxStep) {
      setStepIdx(0);
    }
    setIsPlaying((p) => !p);
  };

  return (
    <section id="race" className="py-10 sm:py-14">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <SectionHeader
          eyebrow={t("race.eyebrow")}
          title={t("race.title")}
          subtitle={t("race.subtitle")}
        />

        {/* Experiment Configuration Bar (locked to recorded bundle) */}
        <div className="lab-card mb-6 p-5">
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-border pb-4">
            <div className="flex items-center gap-2 text-xs font-semibold text-primary">
              <Info className="h-4 w-4 shrink-0" />
              <span>{t("race.replayNotice")}</span>
            </div>

            <div className="flex flex-wrap items-center gap-3">
              {profiles.length > 0 && (
                <label className="flex items-center gap-2 text-xs font-medium text-muted">
                  <span>{t("config.selectProfile")}</span>
                  <select
                    value={activeProfileName}
                    onChange={(e) => onSelectProfile(e.target.value)}
                    className="rounded-lg border border-border bg-canvas px-2.5 py-1.5 text-xs font-semibold text-ink focus:border-primary focus:outline-none"
                  >
                    {profiles.map((p) => (
                      <option key={p.name} value={p.name}>
                        {p.display_name} ({p.n_runs}×{p.eval_budget})
                      </option>
                    ))}
                  </select>
                </label>
              )}

              <label className="flex items-center gap-2 text-xs font-medium text-muted">
                <span>{t("config.selectSeed")}</span>
                <select
                  value={selectedSeed}
                  onChange={(e) => setSelectedSeed(Number(e.target.value))}
                  className="ltr-inline rounded-lg border border-border bg-canvas px-2.5 py-1.5 text-xs font-semibold text-ink focus:border-primary focus:outline-none"
                >
                  {seeds.map((s, idx) => (
                    <option key={s} value={s}>
                      Run #{idx + 1} (seed {s})
                    </option>
                  ))}
                </select>
              </label>
            </div>
          </div>

          <div className="mt-4 grid grid-cols-2 gap-3 text-xs sm:grid-cols-3 lg:grid-cols-6">
            <div>
              <p className="text-muted">{t("config.profile")}</p>
              <p className="mt-0.5 font-bold text-ink">
                {bundle.profile.display_name}{" "}
                <span className="text-[10px] font-semibold text-secondary">
                  ({bundle.profile.is_preliminary ? t("config.preliminaryTag") : t("config.fullTag")})
                </span>
              </p>
            </div>
            <div>
              <p className="text-muted">{t("config.popSize")}</p>
              <p className="ltr-inline mt-0.5 font-bold text-ink">{bundle.profile.pop_size}</p>
            </div>
            <div>
              <p className="text-muted">{t("config.runs")}</p>
              <p className="ltr-inline mt-0.5 font-bold text-ink">{bundle.profile.n_runs}</p>
            </div>
            <div>
              <p className="text-muted">{t("config.budget")}</p>
              <p className="ltr-inline mt-0.5 font-bold text-ink">{bundle.profile.eval_budget} FE</p>
            </div>
            <div>
              <p className="text-muted">{t("config.cvFolds")}</p>
              <p className="ltr-inline mt-0.5 font-bold text-ink">{bundle.profile.cv_folds}-Fold</p>
            </div>
            <div>
              <p className="text-muted">{t("config.mealpyVer")}</p>
              <p className="ltr-inline mt-0.5 font-bold text-ink">{bundle.environment.mealpy_version}</p>
            </div>
          </div>
        </div>

        {/* Playback Controls */}
        <div className="lab-card mb-6 flex flex-wrap items-center gap-3 p-4">
          <button
            type="button"
            onClick={handlePlayToggle}
            className="inline-flex items-center gap-1.5 rounded-xl bg-primary px-4 py-2 text-xs font-semibold text-white transition-opacity hover:opacity-90"
          >
            {isPlaying ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
            {isPlaying ? t("race.pause") : t("race.play")}
          </button>

          <button
            type="button"
            onClick={handleRestart}
            className="inline-flex items-center gap-1.5 rounded-xl border border-border bg-canvas px-3 py-2 text-xs font-semibold text-ink hover:border-primary"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            {t("race.restart")}
          </button>

          <button
            type="button"
            onClick={() => setStepIdx((p) => Math.min(maxStep, p + 1))}
            disabled={stepIdx >= maxStep}
            className="inline-flex items-center gap-1.5 rounded-xl border border-border bg-canvas px-3 py-2 text-xs font-semibold text-ink hover:border-primary disabled:opacity-40"
          >
            <SkipForward className="h-3.5 w-3.5" />
            {t("race.stepForward")}
          </button>

          <div className="flex min-w-[180px] flex-1 items-center gap-3 px-2" dir="ltr">
            <span className="whitespace-nowrap font-mono text-xs font-semibold text-muted">
              FE {currentEval}/{bundle.profile.eval_budget}
            </span>
            <input
              type="range"
              min={0}
              max={maxStep}
              value={stepIdx}
              onChange={(e) => {
                setIsPlaying(false);
                setStepIdx(Number(e.target.value));
              }}
              className="lab-slider w-full cursor-pointer"
              aria-label="Evaluation timeline slider"
            />
          </div>

          <label className="flex items-center gap-2 text-xs font-medium text-muted">
            <span>{t("race.speed")}</span>
            <select
              value={speed}
              onChange={(e) => setSpeed(Number(e.target.value))}
              className="ltr-inline rounded-lg border border-border bg-canvas px-2 py-1.5 text-xs font-semibold text-ink"
            >
              <option value={0.5}>0.5×</option>
              <option value={1}>1×</option>
              <option value={2}>2×</option>
              <option value={4}>4×</option>
            </select>
          </label>
        </div>

        {/* 5 Live Algorithm Cards */}
        <div className="mb-6 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
          {liveCards.map((card) => {
            const pct = Math.min(100, Math.round((card.eval / Math.max(1, card.budget)) * 100));
            return (
              <div key={card.algorithm} className="lab-card overflow-hidden">
                <div className="h-1.5 w-full" style={{ backgroundColor: card.color }} />
                <div className="p-4">
                  <div className="flex items-center justify-between">
                    <span
                      className="ltr-inline text-sm font-extrabold"
                      style={{ color: card.color }}
                    >
                      {card.algorithm}
                    </span>
                    <span className="ltr-inline rounded-md border border-border bg-canvas px-2 py-0.5 text-[11px] font-bold text-ink">
                      #{card.rank ?? "—"}
                    </span>
                  </div>

                  <p className="mt-3 text-[11px] text-muted">{t("race.bestFitness")}</p>
                  <p className="ltr-inline font-mono text-lg font-extrabold text-ink">
                    {formatNum(card.fitness, 5)}
                  </p>

                  <div className="mt-3 grid grid-cols-2 gap-2 border-t border-border/70 pt-2.5 text-[11px]">
                    <div>
                      <span className="block text-muted">{t("race.bestC")}</span>
                      <span className="ltr-inline font-mono font-semibold text-ink">
                        {formatSci(card.C)}
                      </span>
                    </div>
                    <div>
                      <span className="block text-muted">{t("race.bestGamma")}</span>
                      <span className="ltr-inline font-mono font-semibold text-ink">
                        {formatSci(card.gamma)}
                      </span>
                    </div>
                  </div>

                  <div className="mt-3">
                    <div className="mb-1 flex justify-between text-[10px] text-muted">
                      <span>{t("race.progress")}</span>
                      <span className="ltr-inline">{card.eval}/{card.budget} FE</span>
                    </div>
                    <div className="h-1.5 w-full overflow-hidden rounded-full bg-border/60">
                      <div
                        className="h-full rounded-full transition-all duration-150"
                        style={{ width: `${pct}%`, backgroundColor: card.color }}
                      />
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Synchronized Charts */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="lab-card p-5">
            <h3 className="mb-3 text-base font-bold text-ink">
              {t("race.convergenceTitle")}
            </h3>
            <div className="h-72 w-full" dir="ltr">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartSeries} margin={{ top: 8, right: 16, left: 4, bottom: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5DFD4" />
                  <XAxis
                    dataKey="eval"
                    type="number"
                    domain={[1, bundle.profile.eval_budget]}
                    tick={{ fill: "#687268", fontSize: 11 }}
                    label={{ value: "FE", position: "insideBottomRight", offset: -4, fontSize: 11, fill: "#687268" }}
                  />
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
                    formatter={(val: number) => val.toFixed(6)}
                  />
                  <Legend wrapperStyle={{ fontSize: 12 }} />
                  {ALGORITHM_ORDER.map((algo) => (
                    <Line
                      key={algo}
                      type="stepAfter"
                      dataKey={algo}
                      stroke={ALGORITHM_COLORS[algo]}
                      strokeWidth={2.2}
                      dot={false}
                      isAnimationActive={false}
                    />
                  ))}
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="lab-card p-5">
            <h3 className="mb-1 text-base font-bold text-ink">
              {t("race.searchSpaceTitle")}
            </h3>
            <p className="mb-2 text-xs text-muted">{t("race.searchSpaceHint")}</p>
            <div className="h-72 w-full" dir="ltr">
              <ResponsiveContainer width="100%" height="100%">
                <ScatterChart margin={{ top: 8, right: 16, left: 4, bottom: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E5DFD4" />
                  <XAxis
                    type="number"
                    dataKey="x"
                    name="log10(C)"
                    domain={bundle.profile.bounds.log10_C}
                    tick={{ fill: "#687268", fontSize: 11 }}
                    label={{ value: "log10(C)", position: "insideBottomRight", offset: -4, fontSize: 11, fill: "#687268" }}
                  />
                  <YAxis
                    type="number"
                    dataKey="y"
                    name="log10(gamma)"
                    domain={bundle.profile.bounds.log10_gamma}
                    tick={{ fill: "#687268", fontSize: 11 }}
                    label={{ value: "log10(γ)", angle: -90, position: "insideLeft", fontSize: 11, fill: "#687268" }}
                  />
                  <ZAxis range={[22, 22]} />
                  <Tooltip
                    cursor={{ strokeDasharray: "3 3" }}
                    contentStyle={{
                      backgroundColor: "#FFFDFA",
                      borderColor: "#E5DFD4",
                      borderRadius: "12px",
                      fontSize: 12,
                    }}
                    formatter={(val: number, name: string) =>
                      name === "fitness" ? val.toFixed(6) : val.toFixed(3)
                    }
                  />
                  <Legend wrapperStyle={{ fontSize: 12 }} />
                  {ALGORITHM_ORDER.map((algo) => (
                    <Scatter
                      key={algo}
                      name={algo}
                      data={searchScatterByAlgo[algo]}
                      fill={ALGORITHM_COLORS[algo]}
                      fillOpacity={0.45}
                      isAnimationActive={false}
                    />
                  ))}
                  <Scatter
                    name="Current Best"
                    data={bestMarkers}
                    fill="#242821"
                    shape="star"
                    isAnimationActive={false}
                  />
                </ScatterChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
