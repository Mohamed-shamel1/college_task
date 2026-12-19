"""Command-line interface for running Metaheuristic Optimization Lab experiments."""

from __future__ import annotations

import argparse
import sys

from engine.configs import ALGORITHM_ORDER, get_profile
from engine.experiments.runner import run_profile_experiment


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Metaheuristic Optimization Lab — Scientific Experiment Runner"
    )
    parser.add_argument(
        "--profile",
        choices=["smoke", "demo", "full"],
        default="demo",
        help="Execution profile to run (default: demo)",
    )
    parser.add_argument(
        "--algorithms",
        nargs="+",
        choices=ALGORITHM_ORDER,
        default=None,
        help="Optional subset of algorithms to execute",
    )
    parser.add_argument(
        "--no-resume",
        action="store_true",
        help="Re-run all experiments from scratch instead of resuming completed checkpoints",
    )
    parser.add_argument(
        "--no-sync",
        action="store_true",
        help="Skip copying exported JSON/CSV/figures to frontend/public/data/",
    )
    parser.add_argument(
        "--no-plots",
        action="store_true",
        help="Skip generating PNG/SVG plots",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Number of parallel worker processes for independent runs (default: 1)",
    )
    args = parser.parse_args(argv)

    profile = get_profile(args.profile)
    run_profile_experiment(
        profile=profile,
        algorithms=args.algorithms,
        resume=not args.no_resume,
        sync_frontend=not args.no_sync,
        generate_plots=not args.no_plots,
        workers=max(1, args.workers),
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
