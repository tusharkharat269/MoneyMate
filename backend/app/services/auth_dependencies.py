from fastapi import Depends, HTTPException, status, Request, Cookie
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.config.db_config import get_db
from app.config.security import security
from app.services.user_service import user_service
from app.models.user import User

# HTTP Bearer scheme for Authorization header
security_scheme = HTTPBearer(auto_error=False)


async def get_current_user_from_token(
    token: str,
    db: AsyncSession,
) -> User:
    """
    Validate JWT token and return the current user.

    Args:
        token: JWT access token
        db: Database session

    Returns:
        User object if token is valid

    Raises:
        HTTPException: If token is invalid or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Verify token
    payload = security.verify_token(token, token_type="access")
    if payload is None:
        raise credentials_exception

    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    # Get user from database
    user = await user_service.get_user_by_id(db, user_id=user_id)
    if user is None:
        raise credentials_exception

    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    return user


async def get_current_user_from_cookie(
    access_token: Optional[str] = Cookie(None),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Get current user from HTTP-only cookie.
    Use this for cookie-based authentication.
    
    Args:
        access_token: JWT token from cookie
        db: Database session
        
    Returns:
        Current user
        
    Raises:
        HTTPException: If authentication fails
    """
    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    return await get_current_user_from_token(access_token, db)


async def get_current_user_from_header(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Get current user from Authorization header.
    Use this for header-based authentication (recommended for APIs).
    
    Args:
        credentials: Bearer token credentials
        db: Database session
        
    Returns:
        Current user
        
    Raises:
        HTTPException: If authentication fails
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return await get_current_user_from_token(credentials.credentials, db)


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Flexible authentication: checks both cookie and Authorization header.
    Prioritizes Authorization header if both are present.
    
    Args:
        request: FastAPI request object
        db: Database session
        
    Returns:
        Current user
        
    Raises:
        HTTPException: If authentication fails
    """
    # Try Authorization header first
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.replace("Bearer ", "")
        return await get_current_user_from_token(token, db)
    
    # Fall back to cookie
    access_token = request.cookies.get("access_token")
    if access_token:
        return await get_current_user_from_token(access_token, db)
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Get current active user (additional check for active status).
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Active user
        
    Raises:
        HTTPException: If user is inactive
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    return current_user


# Export commonly used dependency
# For API routes with Authorization header: use get_current_user_from_header
# For web routes with cookies: use get_current_user_from_cookie  
# For flexible (both): use get_current_user
CurrentUser = Depends(get_current_user)
CurrentActiveUser = Depends(get_current_active_user)
