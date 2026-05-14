"""Agent orchestration (LangGraph by default; CrewAI optional)."""

from routemind.agents.graph_pipeline import run_langgraph

__all__ = ["run_langgraph"]


def run_crew():
    """CrewAI pipeline; install with ``pip install -r requirements-crew.txt``."""
    from routemind.agents.crew_pipeline import run_crew as _run_crew

    return _run_crew()
