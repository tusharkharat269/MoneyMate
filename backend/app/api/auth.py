from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import datetime

from app.config.db_config import get_db
from app.config.security import security
from app.config.settings import settings
from app.schemas.user import (
    GoogleAuthResponse,
    Token,
    RefreshTokenRequest,
    MessageResponse,
    UserCreate,
    UserResponse,
    RegisterRequest,
    LoginRequest,
)
from app.services.user_service import user_service
from app.services.google_oauth import google_oauth

router = APIRouter(prefix="/auth", tags=["authentication"])


def _set_auth_cookies(response: Response, access_token: str, refresh_token: str) -> None:
    """Set HTTP-only auth cookies (same as OAuth callback)."""
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=settings.SECURE_COOKIES,
        samesite=settings.SAMESITE_COOKIES,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.SECURE_COOKIES,
        samesite=settings.SAMESITE_COOKIES,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
    )


@router.get("/google/login")
async def google_login(request: Request):
    """
    Initiate Google OAuth login flow.
    Redirects user to Google's authorization page.
    
    Flow:
    1. Generate CSRF protection state token
    2. Store state in session/cookie for verification
    3. Redirect to Google OAuth consent screen
    
    Returns:
        Redirect to Google authorization URL
    """
    # Generate CSRF state token
    state_token = security.generate_state_token()
    signed_state = security.create_oauth_state(state_token)
    
    # Get Google authorization URL
    auth_url = google_oauth.get_authorization_url(signed_state)
    
    # Create response with redirect
    response = RedirectResponse(url=auth_url)
    
    # Store state in HTTP-only cookie for verification in callback
    response.set_cookie(
        key="oauth_state",
        value=signed_state,
        httponly=True,
        secure=settings.SECURE_COOKIES,  # True in production with HTTPS
        samesite=settings.SAMESITE_COOKIES,
        max_age=600  # 10 minutes
    )
    
    return response


@router.get("/google/callback")
async def google_callback(
    request: Request,
    code: Optional[str] = None,
    state: Optional[str] = None,
    error: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """
    Handle Google OAuth callback.
    
    Flow:
    1. Verify state parameter (CSRF protection)
    2. Exchange authorization code for tokens
    3. Verify ID token and extract user info
    4. Create or update user in database
    5. Generate our own JWT tokens
    6. Return tokens to frontend or set cookies
    
    Args:
        code: Authorization code from Google
        state: State parameter for CSRF verification
        error: Error from Google (if any)
        db: Database session
        
    Returns:
        Redirect to frontend with tokens or user data
    """
    # Check for OAuth errors
    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"OAuth error: {error}"
        )
    
    if not code or not state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing code or state parameter"
        )
    
    # Verify state parameter (CSRF protection)
    stored_state = request.cookies.get("oauth_state")
    if not stored_state or stored_state != state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid state parameter"
        )
    
    # Verify the signed state
    verified_state = security.verify_oauth_state(state)
    if not verified_state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="State verification failed"
        )
    
    # Exchange authorization code for tokens
    token_response = await google_oauth.exchange_code_for_token(code)
    if not token_response:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to exchange code for token"
        )
    
    # Extract and verify ID token
    id_token = token_response.get("id_token")
    if not id_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No ID token received"
        )
    
    # Verify ID token using Google's public keys
    try:
        user_info = await google_oauth.verify_id_token(id_token)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e) or "Invalid ID token"
        )
    if not user_info:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid ID token"
        )
    
    # Extract user information
    email = user_info.get("email")
    name = user_info.get("name")
    picture = user_info.get("picture")
    google_id = user_info.get("sub")
    
    if not email or not google_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing required user information"
        )
    
    # Check if user exists
    user = await user_service.get_user_by_provider_id(
        db, provider="google", provider_id=google_id
    )

    if not user:
        # Check if email already exists with different provider
        existing_user = await user_service.get_user_by_email(db, email=email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered with different provider",
            )

        # Create new user
        user_data = UserCreate(
            email=email,
            name=name,
            picture=picture,
            provider="google",
            provider_id=google_id,
        )
        user = await user_service.create_user(db, user_data)
    else:
        # Update last login
        user = await user_service.update_last_login(db, user)

    # Generate our JWT tokens
    access_token = security.create_access_token(data={"sub": user.id})
    refresh_token = security.create_refresh_token(data={"sub": user.id})

    # Store refresh token in database
    await user_service.create_refresh_token(db, user.id, refresh_token)
    
    # Redirect to frontend auth callback with tokens in URL
    # Frontend will store tokens in localStorage and redirect to dashboard
    frontend_url = (
        f"{settings.FRONTEND_URL}/auth/callback"
        f"?access_token={access_token}"
        f"&refresh_token={refresh_token}"
    )
    response = RedirectResponse(url=frontend_url)
    
    # Also set HTTP-only cookies as fallback for cookie-based auth
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=settings.SECURE_COOKIES,
        samesite=settings.SAMESITE_COOKIES,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.SECURE_COOKIES,
        samesite=settings.SAMESITE_COOKIES,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
    )
    
    # Clear OAuth state cookie
    response.delete_cookie("oauth_state")
    
    return response


@router.post("/register", response_model=Token)
async def register(
    response: Response,
    body: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Register a new user with email and password.
    Returns access and refresh tokens (same shape as OAuth callback).
    """
    existing = await user_service.get_user_by_email(db, email=body.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists.",
        )
    hashed = security.hash_password(body.password)
    user = await user_service.create_user_with_password(
        db,
        email=body.email,
        hashed_password=hashed,
        name=body.name,
    )
    access_token = security.create_access_token(data={"sub": user.id})
    refresh_token = security.create_refresh_token(data={"sub": user.id})
    await user_service.create_refresh_token(db, user.id, refresh_token)

    _set_auth_cookies(response, access_token, refresh_token)
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )


@router.post("/login", response_model=Token)
async def login(
    response: Response,
    body: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Login with email and password.
    Returns access and refresh tokens (same shape as OAuth).
    """
    user = await user_service.get_user_by_email(db, email=body.email)
    if not user or not user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated.",
        )
    if not security.verify_password(body.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    await user_service.update_last_login(db, user)
    access_token = security.create_access_token(data={"sub": user.id})
    refresh_token = security.create_refresh_token(data={"sub": user.id})
    await user_service.create_refresh_token(db, user.id, refresh_token)

    _set_auth_cookies(response, access_token, refresh_token)
    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )


@router.post("/refresh", response_model=Token)
async def refresh_token(
    request: Request,
    refresh_request: Optional[RefreshTokenRequest] = None,
    db: AsyncSession = Depends(get_db),
):
    """
    Refresh access token using refresh token.
    
    Accepts refresh token from:
    1. Request body (RefreshTokenRequest)
    2. HTTP-only cookie (fallback)
    
    Flow:
    1. Verify refresh token
    2. Check if token is in database and not revoked
    3. Generate new access token
    4. Rotate refresh token
    
    Args:
        request: FastAPI request (for cookie fallback)
        refresh_request: Contains refresh token (body)
        db: Database session
        
    Returns:
        New access and refresh tokens
    """
    # Get refresh token from body or cookie
    token_value = None
    if refresh_request and refresh_request.refresh_token:
        token_value = refresh_request.refresh_token
    else:
        token_value = request.cookies.get("refresh_token")
    
    if not token_value:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No refresh token provided"
        )
    
    # Verify refresh token
    payload = security.verify_token(token_value, token_type="refresh")
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )
    
    # Check if refresh token exists in database and is not revoked
    stored_token = await user_service.get_refresh_token(db, token_value)
    if not stored_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found or expired",
        )

    # Verify user exists and is active
    user = await user_service.get_user_by_id(db, user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )

    # Generate new access token
    new_access_token = security.create_access_token(data={"sub": user.id})

    # Rotate refresh token (recommended for security)
    new_refresh_token = security.create_refresh_token(data={"sub": user.id})

    # Revoke old refresh token
    await user_service.revoke_refresh_token(db, token_value)

    # Store new refresh token
    await user_service.create_refresh_token(db, user.id, new_refresh_token)
    
    return Token(
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        token_type="bearer"
    )


@router.post("/logout", response_model=MessageResponse)
async def logout(
    request: Request,
    response: Response,
    logout_all: bool = False,
    db: AsyncSession = Depends(get_db),
):
    """
    Logout user by revoking refresh token(s).
    
    Args:
        request: FastAPI request
        response: FastAPI response
        logout_all: If True, logout from all devices
        db: Database session
        
    Returns:
        Success message
    """
    # Get refresh token from cookie or request body
    refresh_token = request.cookies.get("refresh_token")
    
    if not refresh_token:
        # Try to get from request body
        try:
            body = await request.json()
            refresh_token = body.get("refresh_token")
        except:
            pass
    
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No refresh token provided"
        )
    
    # Verify token to get user ID
    payload = security.verify_token(refresh_token, token_type="refresh")
    if payload:
        user_id = payload.get("sub")

        if logout_all and user_id:
            # Revoke all refresh tokens for this user
            await user_service.revoke_all_user_tokens(db, user_id)
        else:
            # Revoke only this refresh token
            await user_service.revoke_refresh_token(db, refresh_token)
    
    # Clear cookies
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    
    return MessageResponse(
        message="Logged out successfully",
        detail="All sessions" if logout_all else "Current session"
    )


@router.get("/verify")
async def verify_token(request: Request):
    """
    Verify if current token is valid.
    Useful for frontend to check authentication status.
    
    Returns:
        Token validity status
    """
    # Try to get token from cookie or header
    token = request.cookies.get("access_token")
    
    if not token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.replace("Bearer ", "")
    
    if not token:
        return {"valid": False, "detail": "No token provided"}
    
    # Verify token
    payload = security.verify_token(token, token_type="access")
    
    if payload:
        return {
            "valid": True,
            "user_id": payload.get("sub"),
            "expires_at": payload.get("exp")
        }
    
    return {"valid": False, "detail": "Invalid or expired token"}
