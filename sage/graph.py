from langgraph.graph import StateGraph, START, END
from sage.state import SageState
from sage.nodes.router import route_query
from sage.nodes.retrieval_node import run_retrieval
from sage.nodes.direct_answer_node import direct_answer
from sage.nodes.format_response_node import format_response


def build_graph():
    g = StateGraph(SageState)

    g.add_node("router", lambda state: {})
    g.add_node("run_retrieval", run_retrieval)
    g.add_node("direct_answer", direct_answer)
    g.add_node("format_response", format_response)

    g.add_edge(START, "router")

    g.add_conditional_edges(
        "router",
        route_query,
        {
            "retrieval": "run_retrieval",
            "direct": "direct_answer",
        },
    )

    g.add_edge("run_retrieval", "format_response")
    g.add_edge("format_response", END)
    g.add_edge("direct_answer", END)

    return g.compile()
