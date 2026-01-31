"""Build natural language answer from retrieved transaction data and user query."""
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from app.config.settings import LLMConfiguration
from app.utils.logger import setupLogger

logger = setupLogger(__name__)


class ResponseBuilder:
    def __init__(self):
        cfg = LLMConfiguration()
        self.llm = ChatOpenAI(
            model=cfg.LLM_MODEL,
            temperature=cfg.TEMPERATURE,
            api_key=cfg.API_KEY,
            base_url=cfg.BASE_URL,
        )

    def build(
        self,
        user_query: str,
        retrieved_data: List[Dict[str, Any]],
        context: str = "",
    ) -> str:
        """Generate a concise, friendly NL response from query and transaction data."""
        if not retrieved_data:
            prompt = f"""You are a helpful financial assistant. The user asked: "{user_query}"
No matching transactions were found in their data.
Reply briefly and helpfully (e.g. suggest time range, category, or confirm no data). Do not make up numbers."""
        else:
            data_str = self._format_data(retrieved_data)
            prompt = f"""You are a helpful financial assistant. Use ONLY the transaction data below to answer the user.

User question: {user_query}
{("Context from previous messages: " + context) if context else ""}

Transaction data (use only this):
{data_str}

Provide a clear, concise answer. Summarize totals or counts when relevant. Do not invent data."""

        response = self.llm.invoke(prompt)
        return response.content if hasattr(response, "content") else str(response)

    def _format_data(self, rows: List[Dict[str, Any]], max_rows: int = 30) -> str:
        """Format transaction rows for LLM context."""
        lines = []
        for i, row in enumerate(rows[:max_rows]):
            parts = [f"{k}: {v}" for k, v in row.items() if v is not None and str(v).strip()]
            lines.append(f"  {i+1}. " + " | ".join(parts))
        return "\n".join(lines) if lines else "No rows"
