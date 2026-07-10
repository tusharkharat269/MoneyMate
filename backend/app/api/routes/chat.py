"""Chat API: natural language queries over transactions with LangGraph agent and memory."""
import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from langchain_core.messages import HumanMessage

from app.config.db_config import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.transaction_data_service import get_transactions_df
from app.agents.financial_agent import create_financial_graph
from app.utils.logger import setupLogger

logger = setupLogger(__name__)
router = APIRouter()

# Single compiled graph with in-memory checkpointer (per-process; use PostgresSaver for multi-instance)
_financial_graph = None


def get_financial_graph():
    global _financial_graph
    if _financial_graph is None:
        _financial_graph = create_financial_graph(use_memory=True)
    return _financial_graph


@router.post("", response_model=ChatResponse)
async def chat(
    body: ChatRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Send a natural language message. The agent retrieves relevant transactions (from CSV/PostgreSQL),
    builds an answer, and returns a response. Use the same session_id for multi-turn conversation.
    """
    session_id = body.session_id or str(uuid.uuid4())
    user_id = body.user_id or "default"
    message = body.message.strip()

    # Load transaction data for this user (from DB or CSV)
    df = await get_transactions_df(user_id=user_id, db_session=db)
    transactions_data = df.to_dict("records") if not df.empty else []

    graph = get_financial_graph()
    config = {"configurable": {"thread_id": session_id}}

    # Input: new user message + transaction data for retrieval
    initial_state = {
        "messages": [HumanMessage(content=message)],
        "transactions_data": transactions_data,
    }

    # Invoke graph (sync); state from checkpointer is merged with initial_state
    result = graph.invoke(initial_state, config)

    # Last message is the assistant reply
    messages = result.get("messages") or []
    response_text = ""
    for m in reversed(messages):
        if hasattr(m, "type") and m.type == "ai":
            response_text = m.content if hasattr(m, "content") else str(m)
            break
        if isinstance(m, dict) and m.get("type") == "ai":
            response_text = m.get("content", "")
            break

    return ChatResponse(response=response_text, session_id=session_id)
