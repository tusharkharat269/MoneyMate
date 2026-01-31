"""PostgreSQL async engine and session for FastAPI."""
import sqlalchemy.exc as sa_exc
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.config.settings import get_postgres_uri

Base = declarative_base()

engine = create_async_engine(
    get_postgres_uri(),
    echo=False,
    pool_pre_ping=True,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            try:
                await session.commit()
            except sa_exc.PendingRollbackError:
                # Session was already rolled back (e.g. flush failed); clear state and close cleanly.
                await session.rollback()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
