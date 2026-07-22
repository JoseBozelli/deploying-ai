"""LangGraph chat workflow for the Omics Intelligence assistant."""

import os

from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt.tool_node import ToolNode, tools_condition

from assignment_chat.config import MODEL, OPENAI_GATEWAY_BASE_URL
from assignment_chat.prompts import return_instructions
from assignment_chat.tools.tool_knowledge import search_knowledge
from assignment_chat.tools.tool_pubmed import search_literature
from assignment_chat.tools.tool_qc import analyze_qc_report

chat_agent = init_chat_model(
    f"openai:{MODEL}",
    temperature=0.3,
    base_url=OPENAI_GATEWAY_BASE_URL,
    api_key="any value",  # placeholder — real auth is the x-api-key header below
    default_headers={"x-api-key": os.getenv("API_GATEWAY_KEY")},
)

tools = [analyze_qc_report, search_knowledge, search_literature]
instructions = return_instructions()


def call_model(state: MessagesState):
    """LLM decides whether to call a tool or respond directly."""
    response = chat_agent.bind_tools(tools).invoke([SystemMessage(content=instructions)] + state["messages"])
    return {"messages": [response]}


def get_graph():
    builder = StateGraph(MessagesState)
    builder.add_node(call_model)
    builder.add_node(ToolNode(tools))
    builder.add_edge(START, "call_model")
    builder.add_conditional_edges("call_model", tools_condition)
    builder.add_edge("tools", "call_model")
    return builder.compile()