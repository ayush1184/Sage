"""Deterministic checks for keyword-based routing (no API, no Chroma)."""

from __future__ import annotations

import pytest

from sage.nodes.router import route_query
from sage.state import SageState


def _state(query: str) -> SageState:
    return {
        "query": query,
        "route": None,
        "retrieved_summary": None,
        "source_ids": None,
        "response": "",
        "error": None,
        "retry_count": 0,
    }


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("What is the largest planet?", "retrieval"),
        ("Who created Python?", "retrieval"),
        ("Explain how backprop works.", "retrieval"),
        ("Tell me about Jupiter.", "retrieval"),
        ("Summarise the document on ChromaDB.", "retrieval"),
        ("Hello, how are you?", "retrieval"),
        ("Nice weather today.", "direct"),
        ("Thanks!", "direct"),
    ],
)
def test_route_query(query: str, expected: str) -> None:
    assert route_query(_state(query)) == expected
