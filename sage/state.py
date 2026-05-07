from __future__ import annotations
from typing import TypedDict, Optional, Literal


class SageState(TypedDict):
    query: str
    route: Optional[Literal["retrieval", "direct"]]
    retrieved_summary: Optional[str]
    source_ids: Optional[list[str]]
    response: str
    error: Optional[str]
    retry_count: int
