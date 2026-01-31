"""PDF upload API: extract transactions, categorize, save to CSV and optionally PostgreSQL."""
from fastapi import APIRouter, UploadFile, File, Depends, Form
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.db_config import get_db
from app.schemas.pdf import PdfUploadResponse
from app.services.pdf_upload_service import process_pdf_upload
from app.utils.logger import setupLogger

logger = setupLogger(__name__)
router = APIRouter()


@router.post("", response_model=PdfUploadResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    user_id: str = Form("default"),
    save_to_db: str = Form("true"),
    db: AsyncSession = Depends(get_db),
):
    """Upload a bank statement PDF. Transactions are extracted, categorized, and saved to CSV (and optionally PostgreSQL)."""
    save_to_db_bool = str(save_to_db).lower() in ("true", "1", "yes")
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        return PdfUploadResponse(success=False, message="Please upload a PDF file.")
    try:
        content = await file.read()
    except Exception as e:
        logger.exception("Failed to read upload: %s", e)
        return PdfUploadResponse(success=False, message=str(e))
    result = await process_pdf_upload(
        file_content=content,
        filename=file.filename,
        user_id=user_id,
        save_to_db=save_to_db_bool,
        db_session=db,
    )
    return PdfUploadResponse(**result)
