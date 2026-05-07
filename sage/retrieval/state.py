from __future__ import annotations
from typing import TypedDict, Optional


class RetrievalState(TypedDict):
    query: str
    raw_chunks: Optional[list[dict]]
    summary: Optional[str]
    source_ids: Optional[list[str]]
