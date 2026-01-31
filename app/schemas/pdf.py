from pydantic import BaseModel
from typing import Optional


class PdfUploadResponse(BaseModel):
    success: bool
    message: str
    csv_path: Optional[str] = None
    transactions_count: Optional[int] = None
    user_id: Optional[str] = None
