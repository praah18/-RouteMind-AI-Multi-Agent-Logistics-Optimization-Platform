"""Agent-facing tools (OR-Tools, heuristics) for RouteMind."""

from __future__ import annotations

import json
from typing import Any

from crewai.tools import tool


@tool("run_ortools_cvrp")
def run_ortools_cvrp(_: str = "") -> str:
    """Run the default capacitated VRP instance with Google OR-Tools. Returns JSON summary."""
    from routemind.solvers.ortools_cvrp import solve

    result: dict[str, Any] = solve(plot=False)
    return json.dumps(result, indent=2)


@tool("run_nearest_neighbor_cvrp")
def run_nearest_neighbor_cvrp(_: str = "") -> str:
    """Run the same delivery dataset with a fast nearest-neighbor heuristic. Returns JSON summary."""
    from routemind.solvers.nearest_neighbor import solve

    result: dict[str, Any] = solve(plot=False)
    return json.dumps(result, indent=2)
