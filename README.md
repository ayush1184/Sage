# Sage

Sage is a LangGraph-based AI research assistant that answers questions by retrieving relevant passages from a private document corpus and synthesising them into a coherent response. It uses a conditional routing graph to decide whether a query requires document retrieval — handled by an isolated retrieval sub-agent backed by ChromaDB and local sentence-transformer embeddings — or can be answered directly from the model's general knowledge; all interactions flow through a single shared TypedDict state, keeping the system auditable and easy to extend with additional sub-agents.

## Architecture

```
START → [router] ──── route_query() ────→ [run_retrieval] → [format_response] → END
                                      └──→ [direct_answer] → END

Retrieval sub-agent (isolated subgraph):
  START → [retrieve_chunks] → [synthesise] → END
```

- **Conditional routing:** keyword heuristic routes factual queries to retrieval, conversational queries to direct answer
- **Sub-agent isolation:** retrieval runs in its own compiled subgraph with a private state type
- **Eval-driven:** a 5-case eval harness validates retrieval accuracy before the full graph is exercised
- **Fault-tolerance scaffold:** `SageState` carries `error` and `retry_count` fields for future multi-layer fault handling

## Quickstart

```bash
# 1. Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Install dependencies
uv sync

# 3. Set your Anthropic API key
cp .env.example .env
# edit .env and set ANTHROPIC_API_KEY=sk-ant-...

# 4. Ingest the sample corpus into ChromaDB
uv run python scripts/ingest.py

# 5. Run the eval harness
uv run python -m evals.runner

# 6. Run an end-to-end query
uv run python -c "
from sage.graph import build_graph
g = build_graph()
r = g.invoke({'query': 'Who created Python?', 'retry_count': 0})
print(r['response'])
"
```

## Project Structure

```
sage/               # main package
  config.py         # settings from .env
  state.py          # SageState TypedDict
  graph.py          # top-level LangGraph graph
  retrieval/        # retrieval sub-agent (isolated subgraph)
    store.py        # ChromaDB client + helpers
    nodes.py        # retrieve_chunks_node, synthesise_node
    subgraph.py     # compiled retrieval subgraph
  nodes/            # top-level graph nodes
    router.py       # conditional edge routing function
    retrieval_node.py
    direct_answer_node.py
    format_response_node.py
data/corpus/        # document corpus (.txt / .md files)
scripts/ingest.py   # one-shot corpus ingestion
evals/              # eval harness
  cases.py          # 5 known-answer test cases
  runner.py         # runs evals and logs pass/fail JSON
tests/              # pytest (e.g. router keyword routing)
```

## Status and how to continue

**What this is.** Sage is a small LangGraph application: a keyword router sends some queries through a ChromaDB-backed retrieval subgraph (local `all-MiniLM-L6-v2` embeddings) and others to a direct Anthropic answer. Retrieved passages are synthesised by the same model family configured in `.env`.

**What runs today.**

- `uv sync` — install dependencies
- `cp .env.example .env` then set `ANTHROPIC_API_KEY` (and optionally `ANTHROPIC_MODEL`, `CHROMA_DB_PATH`)
- `uv run python scripts/ingest.py` — required before queries or evals (loads `data/corpus/` into Chroma)
- `uv run python -m evals.runner` — five-case harness over the **retrieval subgraph only**; writes timestamped JSON under `evals/results/`
- `uv run pytest` — includes deterministic router tests (`tests/test_router.py`)
- `uv run ruff check .` — lint
- One-off full graph: see the inline Python example under Quickstart

**Last verified evals.** Sample result files under `evals/results/` (including `results_20260423*.json` and a May 2026 re-run) record **5/5** passes on the five-case harness. Re-run `uv run python -m evals.runner` locally after ingest to add your own timestamped JSON. Failures, when they appear, are often LLM phrasing vs strict substring checks in `evals/cases.py`, or corpus changes after re-ingest.

**What is not done yet.**

- `SageState.error` and `retry_count` are not wired to automatic retries or recovery paths
- Routing is a fixed keyword substring heuristic in `sage/nodes/router.py`, not an LLM or learned classifier; casual phrasing can still hit the “wrong” branch (evals do not cover the full graph)
- Eval `pass_fn` checks are intentionally shallow; they guard regressions on known queries, not general answer quality
- No HTTP service, auth, or production observability in this repo

**How to continue.**

1. Add or edit `.txt` / `.md` under `data/corpus/`, then run `scripts/ingest.py` again.
2. Extend `EVAL_CASES` in `evals/cases.py` when you add corpus-backed facts you care about.
3. Tighten routing (token boundaries, extra keywords, or an LLM router) and extend `tests/test_router.py` alongside.
4. Optionally add eval cases or integration tests that invoke `build_graph()` once you want end-to-end coverage (today’s evals mirror retrieval quality in isolation).
