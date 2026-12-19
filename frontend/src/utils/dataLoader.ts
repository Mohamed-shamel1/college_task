import type { ExperimentBundle, Manifest } from "../types/experiment";

export function validateBundleShape(data: unknown): data is ExperimentBundle {
  if (!data || typeof data !== "object") return false;
  const obj = data as Record<string, unknown>;
  return (
    obj.schema_version === "1.0.0" &&
    typeof obj.profile === "object" &&
    obj.profile !== null &&
    Array.isArray(obj.summary) &&
    obj.summary.length > 0 &&
    Array.isArray(obj.recordings) &&
    obj.recordings.length > 0 &&
    Array.isArray(obj.model_evaluation) &&
    typeof obj.statistics === "object" &&
    obj.statistics !== null
  );
}

export async function fetchManifest(): Promise<Manifest | null> {
  try {
    const res = await fetch("./data/manifest.json", { cache: "no-store" });
    if (!res.ok) return null;
    const data = (await res.json()) as Manifest;
    if (!data || !Array.isArray(data.profiles) || data.profiles.length === 0) {
      return null;
    }
    return data;
  } catch {
    return null;
  }
}

export async function fetchExperimentBundle(url: string): Promise<ExperimentBundle> {
  const res = await fetch(url, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`Failed to fetch experiment bundle (${res.status})`);
  }
  const data: unknown = await res.json();
  if (!validateBundleShape(data)) {
    throw new Error("Invalid experiment bundle schema");
  }
  return data;
}

export function formatNum(val: number | string | null | undefined, digits = 4): string {
  if (val === null || val === undefined) return "—";
  if (typeof val === "string") return val;
  if (!Number.isFinite(val)) return "—";
  return val.toFixed(digits);
}

export function formatSci(val: number | string | null | undefined): string {
  if (val === null || val === undefined) return "—";
  if (typeof val === "string") return val;
  if (!Number.isFinite(val)) return "—";
  if (Math.abs(val) >= 0.01 && Math.abs(val) < 1000) return val.toPrecision(4);
  return val.toExponential(2);
}
