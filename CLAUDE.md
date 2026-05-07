# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
uv sync

# Ingest corpus into ChromaDB (required before running queries or evals)
uv run python scripts/ingest.py

# Run the eval harness
uv run python -m evals.runner

# Run a one-off query
uv run python -c "
from sage.graph import build_graph
g = build_graph()
r = g.invoke({'query': 'Who created Python?', 'retry_count': 0})
print(r['response'])
"

# Lint
uv run ruff check .

# Run tests (if added)
uv run pytest
```

## Environment

Copy `.env.example` to `.env` and set:
- `ANTHROPIC_API_KEY` — required
- `ANTHROPIC_MODEL` — defaults to `claude-haiku-4-5-20251001`
- `CHROMA_DB_PATH` — defaults to `./data/chroma_db`

Settings are loaded via `sage/config.py` (`get_settings()` is `lru_cache`-cached; instantiate once per process).

## Architecture

Sage is a two-tier LangGraph application:

**Top-level graph** (`sage/graph.py`): Routes queries through a `StateGraph[SageState]`. The `router` node is a no-op; routing logic lives in `route_query()` (a conditional edge function in `sage/nodes/router.py`) that uses keyword heuristics to pick `"retrieval"` or `"direct"`. The retrieval path ends at `format_response`; the direct path ends immediately.

**Retrieval subgraph** (`sage/retrieval/subgraph.py`): A self-contained `StateGraph[RetrievalState]` with its own private state type. Two nodes in sequence: `retrieve_chunks_node` (ChromaDB vector query) → `synthesise_node` (Claude LLM call). The compiled subgraph is invoked as a single node (`run_retrieval`) in the top-level graph.

**State types**: `SageState` (top-level, `sage/state.py`) carries `query`, `route`, `retrieved_summary`, `source_ids`, `response`, `error`, and `retry_count`. `RetrievalState` (`sage/retrieval/state.py`) is isolated to the subgraph.

**ChromaDB**: Persisted at `CHROMA_DB_PATH`. Collection `sage_corpus` uses `all-MiniLM-L6-v2` sentence-transformer embeddings. `scripts/ingest.py` must be run before first use — it reads `.txt`/`.md` files from `data/corpus/`.

**Evals**: Run against the retrieval subgraph directly (not the full graph) to isolate retrieval quality. Results are written as timestamped JSON to `evals/results/`. Each `EvalCase` has an `id`, a `query`, and a `pass_fn` that checks the synthesised summary string.

## Key design constraints

- The retrieval subgraph is intentionally isolated — do not bleed top-level `SageState` fields into `RetrievalState`.
- `error` and `retry_count` in `SageState` are scaffolding for future fault-tolerance; they are not yet wired to any retry logic.
- Routing is keyword-based (not LLM-based); changes to `_RETRIEVAL_KEYWORDS` in `sage/nodes/router.py` directly affect which path queries take.
