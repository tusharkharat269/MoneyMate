import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from pydantic import field_validator, validator
from typing import Literal, Optional

load_dotenv()

# Project root (parent of app/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
UPLOAD_DIR = PROJECT_ROOT / "data" / "uploads"
CSV_STORAGE_DIR = PROJECT_ROOT / "data" / "csv"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
CSV_STORAGE_DIR.mkdir(parents=True, exist_ok=True)

def get_postgres_uri() -> str:
    user = os.getenv("POSTGRES_USER", "postgres")
    password = os.getenv("POSTGRES_PASSWORD", "tushar")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "moneymate")
    return f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{db}"


def get_postgres_uri_sync() -> str:
    """Sync URI for LangGraph checkpoint (psycopg2)."""
    user = os.getenv("POSTGRES_USER", "postgres")
    password = os.getenv("POSTGRES_PASSWORD", "tushar")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "moneymate")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"

class Settings(BaseSettings):
    # ---------------- Google OAuth ----------------
    GOOGLE_CLIENT_ID: str
    GOOGLE_CLIENT_SECRET: str
    GOOGLE_REDIRECT_URI: str
    # Optional: comma-separated list if you have multiple OAuth clients (e.g. web + backend)
    GOOGLE_CLIENT_IDS: Optional[str] = None
    # Clock skew tolerance (seconds) for ID token iat/exp validation; increase if you see "Token used too early"
    GOOGLE_CLOCK_SKEW_SECONDS: int = 10

    # ---------------- JWT ----------------
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ---------------- Application ----------------
    ENVIRONMENT: str = "development"
    FRONTEND_URL: str = "http://localhost:3000"
    BACKEND_URL: str = "http://localhost:8000"

    # ---------------- Cookies ----------------
    SECURE_COOKIES: bool = False
    SAMESITE_COOKIES: Literal["lax", "strict", "none"] = "lax"

    # ---------------- OpenRouter LLM ----------------
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    OPENROUTER_API_KEY: str
    LLM_MODEL: str = "arcee-ai/trinity-large-preview:free"
    LLM_TEMPERATURE: float = 0.3


    # ✅ Pydantic v2 config
    model_config = {
        "env_file": ".env",
        "case_sensitive": True,
        "extra":"allow"
    }

    @field_validator("SAMESITE_COOKIES")
    @classmethod
    def validate_samesite(cls, v: str) -> str:
        return v.lower()


settings = Settings()

class LLMConfiguration:
    BASE_URL = settings.OPENROUTER_BASE_URL
    API_KEY = settings.OPENROUTER_API_KEY
    LLM_MODEL = settings.LLM_MODEL
    TEMPERATURE = settings.LLM_TEMPERATURE