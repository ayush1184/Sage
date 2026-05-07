from sage.state import SageState
from sage.retrieval.subgraph import build_retrieval_subgraph

_retrieval_subgraph = build_retrieval_subgraph()


def run_retrieval(state: SageState) -> dict:
    result = _retrieval_subgraph.invoke({"query": state["query"]})
    return {
        "retrieved_summary": result.get("summary"),
        "source_ids": result.get("source_ids", []),
    }
