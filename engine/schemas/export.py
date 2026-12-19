"""Versioned JSON schema validation and export utilities for frontend integration."""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

SCHEMA_VERSION = "1.0.0"

REQUIRED_TOP_LEVEL_KEYS = [
    "schema_version",
    "generated_at",
    "profile",
    "environment",
    "dataset",
    "algorithms",
    "summary",
    "statistics",
    "convergence",
    "model_evaluation",
    "recordings",
    "findings",
]


def validate_experiment_bundle(bundle: Dict[str, Any]) -> None:
    """Validate that an exported experiment bundle conforms to schema v1.0.0."""
    missing = [k for k in REQUIRED_TOP_LEVEL_KEYS if k not in bundle]
    if missing:
        raise ValueError(f"Experiment bundle missing required keys: {missing}")
    if bundle["schema_version"] != SCHEMA_VERSION:
        raise ValueError(
            f"Unsupported schema_version '{bundle['schema_version']}', expected '{SCHEMA_VERSION}'."
        )
    if not isinstance(bundle["summary"], list) or len(bundle["summary"]) == 0:
        raise ValueError("Experiment bundle 'summary' must be a non-empty list.")
    if not isinstance(bundle["recordings"], list) or len(bundle["recordings"]) == 0:
        raise ValueError("Experiment bundle 'recordings' must be a non-empty list.")
    # Ensure every recording has strictly bounded evaluation count
    budget = int(bundle["profile"]["eval_budget"])
    for rec in bundle["recordings"]:
        if int(rec["eval_count"]) > budget:
            raise ValueError(
                f"Recording {rec['algorithm']} seed {rec['seed']} exceeded budget "
                f"({rec['eval_count']} > {budget})."
            )


def write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def sync_profile_to_frontend(
    profile_name: str,
    result_dir: Path,
    frontend_data_dir: Path,
    available_profiles: List[Dict[str, Any]],
) -> None:
    """Copy validated frontend JSON, CSVs, and figures into frontend/public/data/."""
    target_dir = frontend_data_dir / profile_name
    target_dir.mkdir(parents=True, exist_ok=True)

    for filename in (
        "experiment_bundle.json",
        "runs_raw.csv",
        "summary.csv",
        "wilcoxon_pairwise.csv",
        "model_evaluation.csv",
    ):
        src = result_dir / filename
        if src.exists():
            shutil.copy2(src, target_dir / filename)

    fig_src = result_dir / "figures"
    fig_dst = target_dir / "figures"
    if fig_src.exists():
        if fig_dst.exists():
            shutil.rmtree(fig_dst)
        shutil.copytree(fig_src, fig_dst)

    manifest = {
        "schema_version": SCHEMA_VERSION,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "default_profile": _choose_default_profile(available_profiles),
        "profiles": available_profiles,
    }
    write_json(frontend_data_dir / "manifest.json", manifest)


def _choose_default_profile(profiles: List[Dict[str, Any]]) -> str:
    names = {p["name"] for p in profiles}
    for preferred in ("full", "demo", "smoke"):
        if preferred in names:
            return preferred
    return profiles[0]["name"] if profiles else "demo"
