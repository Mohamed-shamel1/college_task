export type AlgorithmKey = "BBOA" | "APO" | "SBOA" | "AOO" | "GJA";

export const ALGORITHM_ORDER: AlgorithmKey[] = ["BBOA", "APO", "SBOA", "AOO", "GJA"];

export const ALGORITHM_COLORS: Record<AlgorithmKey, string> = {
  BBOA: "#A47551",
  APO: "#527CBA",
  SBOA: "#398A70",
  AOO: "#D89A43",
  GJA: "#9073BB",
};

export interface ManifestProfile {
  name: string;
  display_name: string;
  n_runs: number;
  pop_size: number;
  eval_budget: number;
  is_preliminary: boolean;
  generated_at: string;
  data_url: string;
}

export interface Manifest {
  schema_version: string;
  updated_at: string;
  default_profile: string;
  profiles: ManifestProfile[];
}

export interface AlgorithmSpec {
  key: AlgorithmKey;
  full_name: string;
  year: number;
  module_path: string;
  class_name: string;
  inspiration: string;
  color: string;
  doi: string;
  paper_title: string;
  authors: string;
  venue: string;
  mealpy_docs_url: string;
  summary: string;
  exploration_mechanism: string;
  exploitation_mechanism: string;
  advantages: string[];
  limitations: string[];
  pseudocode: string[];
}

export interface SummaryRow {
  algorithm: AlgorithmKey;
  n_runs: number;
  best_fitness: number;
  mean_fitness: number;
  worst_fitness: number;
  std_fitness: number;
  median_fitness: number;
  iqr_fitness: number;
  mean_f1_cv: number;
  best_f1_cv: number;
  mean_runtime_s: number;
  std_runtime_s: number;
  mean_eval_count: number;
  best_C: number;
  best_gamma: number;
  best_seed: number;
  rank: number;
}

export interface WilcoxonRow {
  algorithm_a: AlgorithmKey;
  algorithm_b: AlgorithmKey;
  n_pairs: number;
  n_nonzero_diffs: number;
  statistic: number;
  p_raw: number;
  p_adjusted_holm: number;
  significant_raw: boolean;
  significant_holm: boolean;
  alpha: number;
  mean_a: number;
  mean_b: number;
  diff_mean_a_minus_b: number;
  direction: string;
  note: string;
}

export interface FriedmanResult {
  statistic: number | null;
  p_value: number | null;
  n_blocks: number;
  algorithms: AlgorithmKey[];
  alpha: number;
  significant: boolean;
  average_ranks: Record<string, number>;
  note: string;
}

export interface CurvePoint {
  eval: number;
  best_fitness: number;
  C: number;
  gamma: number;
  log10_C: number;
  log10_gamma: number;
}

export interface TracePoint {
  eval: number;
  fitness: number;
  best_fitness: number;
  log10_C: number;
  log10_gamma: number;
  C: number;
  gamma: number;
  improved: boolean;
  elapsed_s: number;
}

export interface RunRecording {
  algorithm: AlgorithmKey;
  run_number: number;
  seed: number;
  pop_size: number;
  eval_budget: number;
  eval_count: number;
  best_fitness: number;
  best_cv_f1: number;
  best_C: number;
  best_gamma: number;
  best_log10_C: number;
  best_log10_gamma: number;
  best_eval_index: number;
  elapsed_s: number;
  status: string;
  error: string | null;
  curve: CurvePoint[];
  trace: TracePoint[];
}

export interface ConvergenceSeries {
  evals: number[];
  mean: number[];
  std: number[];
  median: number[];
  min: number[];
  max: number[];
}

export interface ModelEvaluationRow {
  model: string;
  algorithm: string;
  C: number;
  gamma: number | string;
  effective_gamma?: number;
  cv_fitness: number;
  cv_f1_mean: number;
  test_accuracy: number;
  test_precision: number;
  test_recall: number;
  test_f1: number;
  test_roc_auc: number;
  confusion_matrix: {
    tn: number;
    fp: number;
    fn: number;
    tp: number;
    matrix: number[][];
  };
  roc_curve: {
    fpr: number[];
    tpr: number[];
  };
}

export interface FindingBullet {
  category: string;
  text: string;
}

export interface ExperimentBundle {
  schema_version: string;
  generated_at: string;
  profile: {
    name: string;
    display_name: string;
    description: string;
    n_runs: number;
    pop_size: number;
    eval_budget: number;
    max_epochs: number;
    seeds: number[];
    cv_folds: number;
    alpha: number;
    is_preliminary: boolean;
    bounds: {
      C: [number, number];
      gamma: [number, number];
      log10_C: [number, number];
      log10_gamma: [number, number];
    };
    data_split_seed: number;
    test_size: number;
    cv_seed: number;
    positive_class: string;
  };
  environment: {
    python_version: string;
    platform: string;
    mealpy_version: string;
    sklearn_version: string;
    numpy_version: string;
    pandas_version: string;
    scipy_version: string;
    verified_algorithms: Record<string, { resolved_class: string; status: string; mealpy_version: string }>;
  };
  dataset: {
    name: string;
    source: string;
    disclaimer: string;
    n_samples: number;
    n_features: number;
    missing_values: number;
    class_mapping: Record<string, string>;
    class_distribution: {
      total: { benign: number; malignant: number };
      train: { benign: number; malignant: number; total: number };
      test: { benign: number; malignant: number; total: number };
    };
    split: { method: string; test_size: number; train_size: number; random_seed: number };
    cross_validation: { method: string; n_splits: number; shuffle: boolean; random_seed: number };
    preprocessing: string;
    feature_groups: Record<string, string[]>;
  };
  algorithms: AlgorithmSpec[];
  checkpoints: number[];
  summary: SummaryRow[];
  raw_runs: Array<{
    algorithm: AlgorithmKey;
    run_number: number;
    seed: number;
    eval_count: number;
    best_fitness: number;
    best_C: number;
    best_gamma: number;
    elapsed_s: number;
    status: string;
  }>;
  statistics: {
    alpha: number;
    std_definition: string;
    ranking_criterion: string;
    wilcoxon_pairwise: WilcoxonRow[];
    friedman: FriedmanResult;
  };
  convergence: Record<AlgorithmKey, ConvergenceSeries>;
  search_space_samples: Record<
    AlgorithmKey,
    Array<{ seed: number; log10_C: number; log10_gamma: number; fitness: number; improved: boolean }>
  >;
  model_evaluation: ModelEvaluationRow[];
  recordings: RunRecording[];
  figures: string[];
  findings: {
    leading_algorithm: string;
    leading_statistically_confirmed: boolean;
    mean_spread: number;
    n_significant_pairs_holm: number;
    n_total_pairs: number;
    preliminary_note: string;
    bullets: FindingBullet[];
  };
}
