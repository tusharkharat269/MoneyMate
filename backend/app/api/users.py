from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.config.db_config import get_db
from app.schemas.user import UserResponse, UserUpdate
from app.services.user_service import user_service
from app.services.auth_dependencies import get_current_user, get_current_user_from_header
from app.models.user import User

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """
    Get current authenticated user's information.
    
    This is a protected route that requires valid JWT token.
    
    Usage with Authorization header:
        GET /users/me
        Authorization: Bearer <access_token>
    
    Usage with cookie:
        GET /users/me
        Cookie: access_token=<access_token>
    
    Returns:
        Current user's profile information
    """
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update current user's profile information.
    
    Args:
        user_update: Fields to update (name, picture)
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated user information
    """
    updated_user = await user_service.update_user(db, current_user, user_update)
    return updated_user


@router.delete("/me")
async def delete_current_user(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Soft delete current user account.
    Sets is_active to False instead of hard deletion.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Success message
    """
    # Soft delete: set is_active to False
    current_user.is_active = False
    await db.commit()

    # Revoke all refresh tokens
    await user_service.revoke_all_user_tokens(db, current_user.id)

    return {
        "message": "Account deactivated successfully",
        "detail": "Your account has been deactivated. Contact support to reactivate.",
    }


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get user information by ID.
    Protected route - requires authentication.
    
    Args:
        user_id: User ID to fetch
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        User information
    """
    user = await user_service.get_user_by_id(db, user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


# Example of route that requires Authorization header specifically
@router.get("/api/profile", response_model=UserResponse)
async def get_profile_api(
    current_user: User = Depends(get_current_user_from_header)
):
    """
    Get user profile (API route - requires Authorization header).
    
    This route specifically requires Authorization header,
    won't accept cookies. Useful for API clients.
    
    Usage:
        GET /users/api/profile
        Authorization: Bearer <access_token>
    
    Returns:
        User profile
    """
    return current_user
