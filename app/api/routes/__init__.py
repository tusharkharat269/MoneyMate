from fastapi import APIRouter
from app.api.routes import pdf_upload, chat

api_router = APIRouter()
api_router.include_router(pdf_upload.router, prefix="/pdf-upload", tags=["pdf-upload"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
