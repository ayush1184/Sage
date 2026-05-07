from sage.retrieval.state import RetrievalState
from sage.retrieval.store import get_collection, query_collection
from sage.config import get_settings
from langchain_anthropic import ChatAnthropic


def retrieve_chunks_node(state: RetrievalState) -> dict:
    settings = get_settings()
    collection = get_collection(settings)
    chunks = query_collection(collection, state["query"], n_results=5)
    return {"raw_chunks": chunks}


def synthesise_node(state: RetrievalState) -> dict:
    settings = get_settings()
    llm = ChatAnthropic(
        model=settings.anthropic_model,
        api_key=settings.require_api_key(),
    )
    chunks = state.get("raw_chunks") or []
    if not chunks:
        return {"summary": "No relevant documents found.", "source_ids": []}

    context = "\n\n".join(f"[{c['id']}] {c['document']}" for c in chunks)
    prompt = (
        f"Using only the following source passages, write a concise, accurate "
        f"summary that answers the question. Include all key facts, names, and "
        f"dates from the sources.\n\n"
        f"Question: {state['query']}\n\n"
        f"Sources:\n{context}\n\n"
        f"Summary:"
    )
    response = llm.invoke(prompt)
    source_ids = [c["id"] for c in chunks]
    return {"summary": response.content, "source_ids": source_ids}
