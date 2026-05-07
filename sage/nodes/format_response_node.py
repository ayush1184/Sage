from sage.state import SageState


def format_response(state: SageState) -> dict:
    summary = state.get("retrieved_summary") or "I could not find relevant information."
    sources = state.get("source_ids") or []
    source_line = ("\n\nSources: " + ", ".join(sources)) if sources else ""
    return {"response": summary + source_line}
