"""LangGraph orchestration for RouteMind (no LLM required)."""

from __future__ import annotations

import json
from typing import Any, TypedDict

from langgraph.graph import END, StateGraph


class RouteMindState(TypedDict, total=False):
    ortools_json: str
    heuristic_json: str
    report: str


def _node_ortools(state: RouteMindState) -> dict[str, Any]:
    from routemind.solvers.ortools_cvrp import solve

    payload = solve(plot=False)
    return {"ortools_json": json.dumps(payload, indent=2)}


def _node_heuristic(state: RouteMindState) -> dict[str, Any]:
    from routemind.solvers.nearest_neighbor import solve

    payload = solve(plot=False)
    return {"heuristic_json": json.dumps(payload, indent=2)}


def _node_report(state: RouteMindState) -> dict[str, Any]:
    o = json.loads(state["ortools_json"])
    h = json.loads(state["heuristic_json"])
    okm = o.get("total_distance_km")
    hkm = h.get("total_distance_km")
    lines = [
        "# RouteMind — LangGraph run",
        "",
        "## OR-Tools",
        f"- total_distance_km: **{okm:.3f}**" if isinstance(okm, (int, float)) else f"- total_distance_km: **{okm}**",
        f"- total_cost_rm: **{o.get('total_cost_rm', 0):.2f}**" if isinstance(o.get("total_cost_rm"), (int, float)) else f"- total_cost_rm: **{o.get('total_cost_rm')}**",
        "",
        "## Nearest neighbor",
        f"- total_distance_km: **{hkm:.3f}**" if isinstance(hkm, (int, float)) else f"- total_distance_km: **{hkm}**",
        f"- total_cost_rm: **{h.get('total_cost_rm', 0):.2f}**" if isinstance(h.get("total_cost_rm"), (int, float)) else f"- total_cost_rm: **{h.get('total_cost_rm')}**",
        "",
        "_Graph edges: ortools → heuristic → report (deterministic, no API keys)._",
    ]
    return {"report": "\n".join(lines)}


def build_graph():
    graph = StateGraph(RouteMindState)
    graph.add_node("ortools", _node_ortools)
    graph.add_node("heuristic", _node_heuristic)
    graph.add_node("report", _node_report)
    graph.set_entry_point("ortools")
    graph.add_edge("ortools", "heuristic")
    graph.add_edge("heuristic", "report")
    graph.add_edge("report", END)
    return graph.compile()


def run_langgraph() -> str:
    app = build_graph()
    final = app.invoke({})
    return final.get("report", "")
