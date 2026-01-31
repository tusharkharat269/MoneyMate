"""
Financial management agent: user query -> retrieve from CSV/SQL -> build answer -> response.
Uses LangGraph with memory (checkpointer) for chat continuity.
"""
from typing import Optional, List, Dict, Any, Annotated, TypedDict
import pandas as pd
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver

from app.services.csv_transaction_retriever import CSVTransactionRetriever
from app.services.responseBuilderService import ResponseBuilder
from app.utils.logger import setupLogger

logger = setupLogger(__name__)


class FinancialAgentState(TypedDict, total=False):
    """State for the financial agent. transactions_data is injected by API from CSV/DB."""
    messages: Annotated[list[BaseMessage], add_messages]
    transactions_data: Optional[List[Dict[str, Any]]]
    retrieved_data: List[Dict[str, Any]]
    current_query: str


def _retrieve_node(state: FinancialAgentState) -> Dict[str, Any]:
    """Retrieve relevant transactions from data using NL query."""
    messages = state.get("messages") or []
    transactions_data = state.get("transactions_data") or []
    query = ""
    for m in reversed(messages):
        if isinstance(m, HumanMessage):
            query = m.content if hasattr(m, "content") else str(m)
            break
    if not query:
        return {"retrieved_data": [], "current_query": ""}
    if not transactions_data:
        return {"retrieved_data": [], "current_query": query}
    try:
        df = pd.DataFrame(transactions_data)
        if "Date" in df.columns:
            df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        retriever = CSVTransactionRetriever(df=df)
        retrieved = retriever.retrieve_transactions(query, limit=50)

        logger.info(f"retrived data from csv: {retrieved}")
        
        return {"retrieved_data": retrieved, "current_query": query}
    except Exception as e:
        logger.exception("Retrieve node error: %s", e)
        return {"retrieved_data": [], "current_query": query}


def _answer_node(state: FinancialAgentState) -> Dict[str, Any]:
    """Build natural language answer from retrieved data and append assistant message."""
    query = state.get("current_query") or ""
    retrieved = state.get("retrieved_data") or []
    messages = state.get("messages") or []
    # Last few messages as context (avoid huge context)
    context_parts = []
    for m in messages[-6:]:
        if isinstance(m, HumanMessage):
            context_parts.append(f"User: {m.content if hasattr(m, 'content') else m}")
        elif isinstance(m, AIMessage):
            context_parts.append(f"Assistant: {m.content if hasattr(m, 'content') else m}")
    context_str = "\n".join(context_parts) if context_parts else ""
    builder = ResponseBuilder()
    response_text = builder.build(user_query=query, retrieved_data=retrieved, context=context_str)
    return {"messages": [AIMessage(content=response_text)]}


def create_financial_graph(use_memory: bool = True):
    """Build the LangGraph: START -> retrieve -> answer -> END. Optional memory checkpointer."""
    builder = StateGraph(FinancialAgentState)
    builder.add_node("retrieve", _retrieve_node)
    builder.add_node("answer", _answer_node)
    builder.add_edge(START, "retrieve")
    builder.add_edge("retrieve", "answer")
    builder.add_edge("answer", END)
    checkpointer = MemorySaver() if use_memory else None
    return builder.compile(checkpointer=checkpointer)
