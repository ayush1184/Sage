from sage.state import SageState
from sage.config import get_settings
from langchain_anthropic import ChatAnthropic


def direct_answer(state: SageState) -> dict:
    settings = get_settings()
    llm = ChatAnthropic(
        model=settings.anthropic_model,
        api_key=settings.require_api_key(),
    )
    response = llm.invoke(state["query"])
    return {"retrieved_summary": None, "source_ids": [], "response": response.content}
