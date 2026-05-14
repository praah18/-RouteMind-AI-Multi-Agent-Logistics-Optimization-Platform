# RouteMind

**RouteMind** is a logistics optimization workspace focused on the **capacitated vehicle routing problem (CVRP)**. It ships deterministic **Google OR-Tools** routing, a **nearest-neighbor** baseline for comparison, and **multi-agent orchestration** via **LangGraph** (local, no API keys) and **CrewAI** (LLM-driven tool use when `OPENAI_API_KEY` is set).

Repository: [RouteMind-AI-Multi-Agent-Logistics-Optimization-Platform](https://github.com/praah18/-RouteMind-AI-Multi-Agent-Logistics-Optimization-Platform)

## Features

- OR-Tools CVRP solver with heterogeneous vehicle capacities and per-km costs
- Nearest-neighbor heuristic on the same customer dataset (`data/customerData.csv`)
- **LangGraph** pipeline: OR-Tools → heuristic → markdown comparison (deterministic)
- **CrewAI** crew: single planning agent with both solver tools (requires an OpenAI API key)

## Requirements

- Python 3.10+
- Dependencies in `requirements.txt`

Use **Python 3.10–3.13** (CrewAI does not support 3.14 yet).

```bash
python3.13 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# optional CrewAI stack (large):
# pip install -r requirements-crew.txt
```

## Usage

### LangGraph (recommended default — no LLM keys)

```bash
python -m routemind --mode langgraph
```

### OR-Tools only (optional plot)

```bash
python -m routemind --mode ortools --plot
```

### Nearest neighbor only

```bash
python -m routemind --mode nearest
```

### CrewAI (requires `pip install -r requirements-crew.txt` and `OPENAI_API_KEY`)

```bash
export OPENAI_API_KEY=sk-...
python -m routemind --mode crew
```

## Data and customization

- Default customers live in `data/customerData.csv` (columns: `CustomerID`, `Latitude`, `Longitude`, `Demand`).
- OR-Tools instance parameters (fleet mix, coordinates, demands) are defined in `routemind/solvers/ortools_cvrp.py` in `create_data_model()`.

## Result comparison (typical benchmark)

| Solver           | Role                                      |
| ---------------- | ----------------------------------------- |
| OR-Tools         | Stronger optimization, lower cost / km    |
| Nearest neighbor | Fast baseline, useful for quick estimates |

Add your own route visualizations or exports under `data/` or extend the LangGraph state in `routemind/agents/graph_pipeline.py`.

## License

Use and modify for your own routing studies; attribute upstream OR-Tools and framework licenses as applicable.
