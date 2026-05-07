from __future__ import annotations
from typing import Literal
from sage.state import SageState

_RETRIEVAL_KEYWORDS = {
    "what", "who", "when", "where", "how", "explain",
    "describe", "summarise", "summarize", "tell me about",
}


def route_query(state: SageState) -> Literal["retrieval", "direct"]:
    query_lower = state["query"].lower()
    if any(kw in query_lower for kw in _RETRIEVAL_KEYWORDS):
        return "retrieval"
    return "direct"
