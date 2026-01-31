"""Load transaction data for a user from CSV or PostgreSQL."""
import pandas as pd
from pathlib import Path
from typing import Optional, List, Dict, Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import CSV_STORAGE_DIR
from app.models.transaction import Transaction
from app.utils.logger import setupLogger

logger = setupLogger(__name__)


def get_user_csv_path(user_id: str) -> Path:
    return Path(CSV_STORAGE_DIR) / f"{user_id}_transactions.csv"


def load_transactions_from_csv(csv_path: Path) -> pd.DataFrame:
    if not csv_path.exists():
        return pd.DataFrame()
    df = pd.read_csv(csv_path)
    col_map = {
        "date": "Date", "time": "Time", "description": "Description",
        "type": "Type", "amount": "Amount", "transaction_id": "Transaction_ID",
        "paid_by": "Paid_By", "paid_to": "Paid_To", "category": "Category",
    }
    for old, new in col_map.items():
        if old in df.columns and new not in df.columns:
            df = df.rename(columns={old: new})
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    return df


async def load_transactions_from_db(session: AsyncSession, user_id: str) -> pd.DataFrame:
    result = await session.execute(
        select(Transaction).where(Transaction.user_id == user_id).order_by(Transaction.date.desc())
    )
    rows = result.scalars().all()
    if not rows:
        return pd.DataFrame()
    data = [
        {
            "Date": r.date,
            "Time": r.time,
            "Description": r.description,
            "Type": r.type_,
            "Amount": r.amount,
            "Transaction_ID": r.transaction_id,
            "Paid_By": r.paid_by,
            "Paid_To": r.paid_to,
            "Category": r.category,
        }
        for r in rows
    ]
    return pd.DataFrame(data)


async def get_transactions_df(
    user_id: str,
    db_session: Optional[AsyncSession] = None,
    csv_path: Optional[Path] = None,
) -> pd.DataFrame:
    """Get transaction DataFrame for user: prefer DB if session given and has data, else CSV."""
    if db_session:
        df_db = await load_transactions_from_db(db_session, user_id)
        if not df_db.empty:
            return df_db
    path = csv_path or get_user_csv_path(user_id)
    return load_transactions_from_csv(path)
