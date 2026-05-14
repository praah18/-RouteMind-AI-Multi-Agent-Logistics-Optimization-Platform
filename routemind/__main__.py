from __future__ import annotations

import argparse

from routemind.agents.graph_pipeline import run_langgraph
from routemind.solvers.nearest_neighbor import solve as nn_solve
from routemind.solvers.ortools_cvrp import solve as ot_solve


def main() -> None:
    parser = argparse.ArgumentParser(description="RouteMind — CVRP solvers and agent pipelines.")
    parser.add_argument(
        "--mode",
        choices=["ortools", "nearest", "langgraph", "crew"],
        default="langgraph",
        help="Solver or agent pipeline to run.",
    )
    parser.add_argument("--plot", action="store_true", help="Show matplotlib figures (ortools / nearest only).")
    args = parser.parse_args()

    if args.mode == "ortools":
        print(ot_solve(plot=args.plot))
    elif args.mode == "nearest":
        print(nn_solve(plot=args.plot))
    elif args.mode == "langgraph":
        print(run_langgraph())
    else:
        from routemind.agents.crew_pipeline import run_crew

        print(run_crew())


if __name__ == "__main__":
    main()
