"""Create DB tables. Run once or on startup."""
from sqlalchemy import create_engine
from app.config.settings import get_postgres_uri_sync
from app.config.db_config import Base
from app.models import Transaction, ChatSession, ChatMessage  # noqa: F401 - register models
from app.models.user import User, RefreshToken  # noqa: F401 - register models


def init_db():
    engine = create_engine(get_postgres_uri_sync().replace("postgresql+asyncpg", "postgresql"))
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
