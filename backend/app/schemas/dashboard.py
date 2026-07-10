"""Dashboard API response schemas."""
from pydantic import BaseModel


class DashboardStats(BaseModel):
    """Aggregated stats for the dashboard."""
    total_uploads: int
    total_transactions: int
    total_chat_sessions: int
    account_status: str  # "Active" | "Inactive"
    is_verified: bool


class DashboardResponse(BaseModel):
    """Dashboard API response (stats only; recent activity is static on frontend)."""
    stats: DashboardStats
