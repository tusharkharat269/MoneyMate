"""Dashboard API: aggregated stats for the current user (recent activity is static on frontend)."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, distinct

from app.config.db_config import get_db
from app.models.transaction import Transaction
from app.models.chat import ChatSession
from app.schemas.dashboard import DashboardResponse, DashboardStats
from app.services.auth_dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("", response_model=DashboardResponse)
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get dashboard stats for the current user: uploads, transactions, chats, account status.
    Recent activity is static on the frontend.
    Requires authentication (Bearer token or cookie).
    """
    user_id = current_user.id

    # Count distinct uploads (source_file) for this user
    uploads_result = await db.execute(
        select(func.count(distinct(Transaction.source_file))).where(
            Transaction.user_id == user_id,
            Transaction.source_file.isnot(None),
            Transaction.source_file != "",
        )
    )
    total_uploads = uploads_result.scalar() or 0

    # Count transactions for this user
    tx_result = await db.execute(
        select(func.count(Transaction.id)).where(Transaction.user_id == user_id)
    )
    total_transactions = tx_result.scalar() or 0

    # Count chat sessions for this user
    chat_result = await db.execute(
        select(func.count(ChatSession.id)).where(ChatSession.user_id == user_id)
    )
    total_chat_sessions = chat_result.scalar() or 0

    stats = DashboardStats(
        total_uploads=total_uploads,
        total_transactions=total_transactions,
        total_chat_sessions=total_chat_sessions,
        account_status="Active" if current_user.is_active else "Inactive",
        is_verified=bool(current_user.is_verified),
    )

    return DashboardResponse(stats=stats)
