from pydantic import BaseModel, Field
from typing import List, Optional


class MessageOut(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User message in natural language")
    session_id: Optional[str] = Field(None, description="Chat session ID for continuity; omit for new session")
    user_id: Optional[str] = Field("default", description="User identifier")


class ChatResponse(BaseModel):
    response: str
    session_id: str
    message_id: Optional[str] = None
