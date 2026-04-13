"""LangGraph StateGraph definition for the Country Information Agent."""

import logging
from langgraph.graph import StateGraph, START, END
from app.agent.state import AgentState
from app.agent.nodes.intent import identify_intent
from app.agent.nodes.tool_invoker import invoke_tool
from app.agent.nodes.synthesizer import synthesize_answer

logger = logging.getLogger(__name__)


def route_after_intent(state: AgentState) -> str:
    """Route after intent identification.

    If an error was set (e.g., no country found), skip directly to the
    answer synthesizer. Otherwise, proceed to tool invocation.

    Args:
        state: The current agent state.

    Returns:
        The name of the next node to execute.
    """
    if state.get("error"):
        logger.info("Routing to synthesizer (error detected in intent)")
        return "synthesize_answer"
    logger.info("Routing to tool invocation")
    return "invoke_tool"


def build_agent_graph():
    """Build and compile the LangGraph agent.

    The agent follows a 3-step flow:
    1. Intent Identification — extract country + fields from user query
    2. Tool Invocation — call REST Countries API (skipped on error)
    3. Answer Synthesis — compose a natural language response

    Returns:
        The compiled LangGraph agent ready for invocation.
    """
    workflow = StateGraph(AgentState)

    # Add the three nodes
    workflow.add_node("identify_intent", identify_intent)
    workflow.add_node("invoke_tool", invoke_tool)
    workflow.add_node("synthesize_answer", synthesize_answer)

    # Define the flow
    workflow.add_edge(START, "identify_intent")

    # Conditional routing: if intent identification found an error,
    # skip tool invocation and go directly to synthesis
    workflow.add_conditional_edges(
        "identify_intent",
        route_after_intent,
        {
            "invoke_tool": "invoke_tool",
            "synthesize_answer": "synthesize_answer",
        },
    )

    # After tool invocation, always go to synthesis
    workflow.add_edge("invoke_tool", "synthesize_answer")

    # After synthesis, we're done
    workflow.add_edge("synthesize_answer", END)

    agent = workflow.compile()
    logger.info("Agent graph compiled successfully")

    return agent


# Module-level singleton — compiled once, reused for all requests
agent = build_agent_graph()
