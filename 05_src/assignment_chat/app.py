"""Gradio chat interface for the Omics Intelligence assistant."""

import gradio as gr
from langchain_core.messages import AIMessage, HumanMessage

from assignment_chat.config import MAX_HISTORY_MESSAGES
from assignment_chat.guardrails import apply_guardrails
from assignment_chat.main import get_graph
from utils.logger import get_logger

_logs = get_logger(__name__)

llm = get_graph()


def omics_intelligence_chat(message: str, history: list[dict]) -> str:
    guardrail_response = apply_guardrails(message)
    if guardrail_response:
        return guardrail_response

    trimmed_history = history[-MAX_HISTORY_MESSAGES:]

    langchain_messages = []
    for msg in trimmed_history:
        if msg["role"] == "user":
            langchain_messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            langchain_messages.append(AIMessage(content=msg["content"]))
    langchain_messages.append(HumanMessage(content=message))

    response = llm.invoke({"messages": langchain_messages})
    return response["messages"][-1].content


chat = gr.ChatInterface(
    fn=omics_intelligence_chat,
    title="Omics Intelligence — QC-1",
    description="A lab-mentor assistant for OmiQC, quality control, and omics literature.",
)

if __name__ == "__main__":
    _logs.info("Starting Omics Intelligence chat app...")
    chat.launch()