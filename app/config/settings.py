import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Project root (parent of app/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
UPLOAD_DIR = PROJECT_ROOT / "data" / "uploads"
CSV_STORAGE_DIR = PROJECT_ROOT / "data" / "csv"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
CSV_STORAGE_DIR.mkdir(parents=True, exist_ok=True)


class LLMConfiguration:
    BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    API_KEY = os.getenv("OPENROUTER_API_KEY")
    LLM_MODEL = os.getenv("LLM_MODEL", "arcee-ai/trinity-large-preview:free")
    TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.3"))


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