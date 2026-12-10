
from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

from app.case_resolver import resolve_commission_case
from app.rag.vector_store import search_policy
from app.llm import explain_commission_case


class CompensationState(TypedDict, total=False):
    record: dict[str, Any]
    policy: dict[str, Any]
    case_result: dict[str, Any]
    policy_context: str
    explanation: str


def resolve_case_node(state: CompensationState):
    """
    Node 1: Calculate and validate commission using Python.
    """

    result = resolve_commission_case(
        state["record"],
        state["policy"]
    )

    return {
        "case_result": result
    }


def retrieve_policy_node(state: CompensationState):
    """
    Node 2: Retrieve relevant policy evidence from ChromaDB.
    """

    case_result = state["case_result"]

    question = (
        f"Explain the commission rules for an employee "
        f"with sales amount {case_result['sales_amount']} "
        f"and eligibility {case_result['eligibility']}."
    )

    retrieved_results = search_policy(question)

    documents = retrieved_results["documents"][0]

    policy_context = "\n\n".join(documents)

    return {
        "policy_context": policy_context
    }


def generate_explanation_node(state: CompensationState):
    """
    Node 3: Generate an explanation using Qwen and RAG evidence.
    """

    explanation = explain_commission_case(
        state["case_result"],
        policy_context=state["policy_context"]
    )

    return {
        "explanation": explanation
    }


def build_compensation_graph():
    """
    Create and compile the LangGraph workflow.
    """

    builder = StateGraph(CompensationState)

    builder.add_node("resolve_case", resolve_case_node)
    builder.add_node("retrieve_policy", retrieve_policy_node)
    builder.add_node("generate_explanation", generate_explanation_node)

    builder.add_edge(START, "resolve_case")
    builder.add_edge("resolve_case", "retrieve_policy")
    builder.add_edge("retrieve_policy", "generate_explanation")
    builder.add_edge("generate_explanation", END)

    return builder.compile()


compensation_graph = build_compensation_graph()


def run_compensation_workflow(record, policy):
    """
    Execute the complete compensation workflow.
    """

    initial_state = {
        "record": record,
        "policy": policy
    }

    return compensation_graph.invoke(initial_state)
