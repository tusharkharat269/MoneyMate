from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, update, delete
from typing import Optional
from datetime import datetime, timedelta
from app.models.user import User, RefreshToken
from app.schemas.user import UserCreate, UserUpdate
from app.config.settings import settings


class UserService:
    """Service layer for user-related database operations (async)."""

    @staticmethod
    async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
        """Get user by email address"""
        stmt = select(User).where(User.email == email)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_user_by_id(db: AsyncSession, user_id: str) -> Optional[User]:
        """Get user by ID"""
        stmt = select(User).where(User.id == user_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def get_user_by_provider_id(
        db: AsyncSession, provider: str, provider_id: str
    ) -> Optional[User]:
        """Get user by OAuth provider and provider ID"""
        stmt = select(User).where(
            and_(User.provider == provider, User.provider_id == provider_id)
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def create_user(db: AsyncSession, user_data: UserCreate) -> User:
        """Create a new user (OAuth flow)."""
        user = User(
            email=user_data.email,
            name=user_data.name,
            picture=user_data.picture,
            provider=user_data.provider,
            provider_id=user_data.provider_id,
            is_verified=True,
            last_login=datetime.utcnow(),
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def create_user_with_password(
        db: AsyncSession,
        email: str,
        hashed_password: str,
        name: Optional[str] = None,
    ) -> User:
        """Create a new user with email/password (no OAuth)."""
        user = User(
            email=email,
            name=name,
            provider=None,
            provider_id=None,
            hashed_password=hashed_password,
            is_verified=False,
            last_login=datetime.utcnow(),
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def update_user(
        db: AsyncSession, user: User, user_data: UserUpdate
    ) -> User:
        """Update user information"""
        update_data = user_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        user.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def update_last_login(db: AsyncSession, user: User) -> User:
        """Update user's last login timestamp"""
        user.last_login = datetime.utcnow()
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def create_refresh_token(
        db: AsyncSession, user_id: str, token: str
    ) -> RefreshToken:
        """Store a refresh token in the database"""
        expires_at = datetime.utcnow() + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
        refresh_token = RefreshToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at,
        )
        db.add(refresh_token)
        await db.commit()
        await db.refresh(refresh_token)
        return refresh_token

    @staticmethod
    async def get_refresh_token(
        db: AsyncSession, token: str
    ) -> Optional[RefreshToken]:
        """Get refresh token from database"""
        stmt = select(RefreshToken).where(
            and_(
                RefreshToken.token == token,
                RefreshToken.revoked == False,
                RefreshToken.expires_at > datetime.utcnow(),
            )
        )
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    @staticmethod
    async def revoke_refresh_token(db: AsyncSession, token: str) -> bool:
        """Revoke a refresh token"""
        stmt = select(RefreshToken).where(RefreshToken.token == token)
        result = await db.execute(stmt)
        refresh_token = result.scalar_one_or_none()
        if refresh_token:
            refresh_token.revoked = True
            await db.commit()
            return True
        return False

    @staticmethod
    async def revoke_all_user_tokens(db: AsyncSession, user_id: str) -> int:
        """Revoke all refresh tokens for a user (logout from all devices)"""
        stmt = (
            update(RefreshToken)
            .where(
                and_(
                    RefreshToken.user_id == user_id,
                    RefreshToken.revoked == False,
                )
            )
            .values(revoked=True)
        )
        result = await db.execute(stmt)
        await db.commit()
        return result.rowcount or 0

    @staticmethod
    async def cleanup_expired_tokens(db: AsyncSession) -> int:
        """Remove expired refresh tokens from database"""
        stmt = delete(RefreshToken).where(
            RefreshToken.expires_at < datetime.utcnow()
        )
        result = await db.execute(stmt)
        await db.commit()
        return result.rowcount or 0


user_service = UserService()
