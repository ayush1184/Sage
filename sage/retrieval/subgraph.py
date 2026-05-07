from langgraph.graph import StateGraph, START, END
from sage.retrieval.state import RetrievalState
from sage.retrieval.nodes import retrieve_chunks_node, synthesise_node


def build_retrieval_subgraph():
    sg = StateGraph(RetrievalState)
    sg.add_node("retrieve_chunks", retrieve_chunks_node)
    sg.add_node("synthesise", synthesise_node)

    sg.add_edge(START, "retrieve_chunks")
    sg.add_edge("retrieve_chunks", "synthesise")
    sg.add_edge("synthesise", END)

    return sg.compile()
