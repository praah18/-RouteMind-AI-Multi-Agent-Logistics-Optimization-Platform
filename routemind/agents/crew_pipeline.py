"""CrewAI multi-agent crew for logistics optimization (LLM + tools)."""

from __future__ import annotations

import os

from crewai import Agent, Crew, Process, Task

from routemind.agents.tools import run_nearest_neighbor_cvrp, run_ortools_cvrp


def run_crew() -> str:
    """Kick off a small crew that compares OR-Tools vs nearest neighbor. Requires OPENAI_API_KEY."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Set OPENAI_API_KEY to run the CrewAI pipeline. "
            "Use `python -m routemind --mode langgraph` for a fully local deterministic run."
        )

    planner = Agent(
        role="Logistics planning lead",
        goal="Compare deterministic OR-Tools and heuristic routes on the benchmark dataset.",
        backstory="You lead routing optimization for RouteMind and rely on solver tools, not hand-waved geometry.",
        tools=[run_ortools_cvrp, run_nearest_neighbor_cvrp],
        verbose=True,
        allow_delegation=False,
    )

    task = Task(
        description=(
            "Call `run_ortools_cvrp` then `run_nearest_neighbor_cvrp`. "
            "Parse the JSON outputs and write a concise comparison: total km, total RM cost, "
            "and one sentence on which solver to prefer for production vs quick what-if runs."
        ),
        expected_output="Markdown bullet summary comparing the two JSON solver outputs.",
        agent=planner,
    )

    crew = Crew(agents=[planner], tasks=[task], process=Process.sequential, verbose=True)
    return str(crew.kickoff())
