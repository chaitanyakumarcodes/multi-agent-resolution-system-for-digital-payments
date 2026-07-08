from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from resolve.agents.complaint_understanding import complaint_understanding_agent
from resolve.agents.evidence_collection import evidence_collection_agent
from resolve.agents.explanation_generation import explanation_generation_agent
from resolve.agents.human_review import human_review_gate_agent
from resolve.agents.policy_retrieval import policy_retrieval_agent
from resolve.agents.resolution_recommendation import resolution_recommendation_agent
from resolve.agents.timeline_reconstruction import timeline_reconstruction_agent
from resolve.agents.transaction_retrieval import transaction_retrieval_agent
from resolve.state import DisputeState


def build_graph():
    g = StateGraph(DisputeState)

    g.add_node("complaint_understanding", complaint_understanding_agent)
    g.add_node("transaction_retrieval", transaction_retrieval_agent)
    g.add_node("evidence_collection", evidence_collection_agent)
    g.add_node("policy_retrieval", policy_retrieval_agent)
    g.add_node("timeline_reconstruction", timeline_reconstruction_agent)
    g.add_node("resolution_recommendation", resolution_recommendation_agent)
    g.add_node("explanation_generation", explanation_generation_agent)
    g.add_node("human_review_gate", human_review_gate_agent)

    g.add_edge(START, "complaint_understanding")
    g.add_edge("complaint_understanding", "transaction_retrieval")
    g.add_edge("transaction_retrieval", "evidence_collection")
    g.add_edge("evidence_collection", "policy_retrieval")
    g.add_edge("policy_retrieval", "timeline_reconstruction")
    g.add_edge("timeline_reconstruction", "resolution_recommendation")
    g.add_edge("resolution_recommendation", "explanation_generation")
    g.add_edge("explanation_generation", "human_review_gate")

    def route_after_gate(state: DisputeState):
        return "human_review" if state.get("requires_human_review") else END

    # Human review is modeled as an interrupt-like placeholder node.
    g.add_node("human_review", lambda s: {"human_review": {"status": "PENDING", "note": "Requires human approval"}})
    g.add_conditional_edges("human_review_gate", route_after_gate, {"human_review": "human_review", END: END})
    g.add_edge("human_review", END)

    return g.compile()


graph = build_graph()

