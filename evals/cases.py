from dataclasses import dataclass
from typing import Callable


@dataclass
class EvalCase:
    id: str
    query: str
    pass_fn: Callable[[str], bool]


EVAL_CASES: list[EvalCase] = [
    EvalCase(
        id="solar-largest-planet",
        query="What is the largest planet in the solar system?",
        pass_fn=lambda s: "jupiter" in s.lower(),
    ),
    EvalCase(
        id="gradient-descent",
        query="Explain how gradient descent works.",
        pass_fn=lambda s: "loss" in s.lower() and "parameter" in s.lower(),
    ),
    EvalCase(
        id="python-creator",
        query="Who created Python and when was it first released?",
        pass_fn=lambda s: "guido" in s.lower() and "1991" in s,
    ),
    EvalCase(
        id="transformer-paper",
        query="What paper introduced the Transformer architecture?",
        pass_fn=lambda s: "attention is all you need" in s.lower() or "vaswani" in s.lower(),
    ),
    EvalCase(
        id="chromadb-embedding-model",
        query="What is the default embedding model used by ChromaDB?",
        pass_fn=lambda s: "minilm" in s.lower(),
    ),
]
