"""
MoneyMate – FastAPI app for personalized financial management and advice.
APIs: /pdf-upload, /chat (NL over transactions) with LangChain/LangGraph agent and memory.
"""
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import pdf_upload, chat
from app.database import init_db
from app.utils.logger import setupLogger

logger = setupLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: ensure DB tables exist (transactions, chat, etc.)
    try:
        await asyncio.to_thread(init_db)
        logger.info("Database tables initialized")
    except Exception as e:
        logger.warning("Database init failed (tables may already exist or DB unreachable): %s", e)
    yield
    # Shutdown
    pass


app = FastAPI(
    title="MoneyMate",
    description="Personalized AI agent for financial management and advice. Upload PDF statements, chat in natural language over your transactions.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(pdf_upload.router, prefix="/pdf-upload", tags=["pdf-upload"])
app.include_router(chat.router, prefix="/chat", tags=["chat"])


@app.get("/")
async def root():
    return {"service": "MoneyMate", "docs": "/docs", "health": "/health"}


@app.get("/health")
async def health():
    return {"status": "ok"}
