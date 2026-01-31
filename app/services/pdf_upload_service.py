"""Handle PDF upload: extract transactions, categorize, save to CSV and optionally DB."""
import uuid
from pathlib import Path
from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import UPLOAD_DIR, CSV_STORAGE_DIR
from app.utils.pdf_data_extractor import UPITransactionExtractor
from app.utils.transaction_categorizer import TransactionCategorizer
from app.models.transaction import Transaction
from app.utils.logger import setupLogger

logger = setupLogger(__name__)


def save_uploaded_pdf(content: bytes, filename: str, user_id: str = "default") -> Path:
    """Save uploaded file to UPLOAD_DIR. Returns path to saved file."""
    ext = Path(filename).suffix or ".pdf"
    safe_name = f"{user_id}_{uuid.uuid4().hex[:8]}{ext}"
    path = UPLOAD_DIR / safe_name
    path.write_bytes(content)
    return path


def extract_and_categorize(pdf_path: Path) -> List[Dict[str, Any]]:
    """Extract transactions from PDF and add categories."""
    extractor = UPITransactionExtractor(str(pdf_path))
    df = extractor.to_dataframe()
    if df.empty:
        return []
    categorizer = TransactionCategorizer()
    df = categorizer.categorize_dataframe(df)
    # Normalize column names for CSV/DB
    df = df.rename(columns={
        "Date": "Date", "Time": "Time", "Description": "Description",
        "Type": "Type", "Amount": "Amount", "Transaction_ID": "Transaction_ID",
        "Paid_By": "Paid_By", "Paid_To": "Paid_To", "Category": "Category",
    })
    return df.to_dict("records")


def merge_and_save_csv(records: List[Dict[str, Any]], user_id: str, source_file: str) -> Path:
    """Append new records to user CSV (or create). Returns path to CSV."""
    import pandas as pd
    csv_path = Path(CSV_STORAGE_DIR) / f"{user_id}_transactions.csv"
    for r in records:
        r["source_file"] = source_file
    new_df = pd.DataFrame(records)
    if csv_path.exists():
        existing = pd.read_csv(csv_path)
        combined = pd.concat([existing, new_df], ignore_index=True)
        if "Transaction_ID" in combined.columns:
            combined = combined.drop_duplicates(subset=["Transaction_ID"], keep="last")
        if "Date" in combined.columns:
            combined["Date"] = pd.to_datetime(combined["Date"], errors="coerce")
            combined = combined.sort_values(by="Date", ascending=False)
    else:
        combined = new_df
    combined.to_csv(csv_path, index=False)
    return csv_path


async def save_transactions_to_db(
    session: AsyncSession,
    records: List[Dict[str, Any]],
    user_id: str,
    source_file: str,
) -> int:
    """Insert transaction records into PostgreSQL. Returns count inserted."""
    import pandas as pd
    from datetime import datetime
    count = 0
    for r in records:
        date_val = r.get("Date")
        if date_val is None:
            pass
        elif isinstance(date_val, str):
            try:
                date_val = pd.to_datetime(date_val)
            except Exception:
                date_val = None
        if hasattr(date_val, "to_pydatetime"):
            date_val = date_val.to_pydatetime()
        elif isinstance(date_val, pd.Timestamp):
            date_val = date_val.to_pydatetime()
        row = Transaction(
            user_id=user_id,
            date=date_val,
            time=r.get("Time"),
            description=r.get("Description"),
            type_=r.get("Type"),
            amount=r.get("Amount"),
            transaction_id=r.get("Transaction_ID"),
            paid_by=r.get("Paid_By"),
            paid_to=r.get("Paid_To"),
            category=r.get("Category"),
            source_file=source_file,
        )
        session.add(row)
        count += 1
    await session.flush()
    return count


async def process_pdf_upload(
    file_content: bytes,
    filename: str,
    user_id: str = "default",
    save_to_db: bool = True,
    db_session: Optional[AsyncSession] = None,
) -> Dict[str, Any]:
    """
    Process uploaded PDF: save file, extract transactions, categorize, save to CSV and optionally DB.
    Returns dict with success, message, csv_path, transactions_count.
    """
    try:
        path = save_uploaded_pdf(file_content, filename, user_id)
    except Exception as e:
        logger.exception("Failed to save PDF")
        return {"success": False, "message": f"Failed to save file: {e}", "transactions_count": 0}
    try:
        records = extract_and_categorize(path)
    except Exception as e:
        logger.exception("Failed to extract/categorize PDF")
        return {"success": False, "message": f"Failed to extract transactions: {e}", "transactions_count": 0}
    if not records:
        return {
            "success": True,
            "message": "PDF processed but no transactions detected.",
            "csv_path": None,
            "transactions_count": 0,
            "user_id": user_id,
        }
    csv_path = merge_and_save_csv(records, user_id, path.name)
    db_count = 0
    if save_to_db and db_session:
        try:
            db_count = await save_transactions_to_db(db_session, records, user_id, path.name)
        except Exception as e:
            logger.warning("DB insert failed (CSV was saved): %s", e)
    return {
        "success": True,
        "message": f"Processed {len(records)} transactions.",
        "csv_path": str(csv_path),
        "transactions_count": len(records),
        "user_id": user_id,
    }
