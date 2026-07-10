from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
import secrets
import bcrypt
from app.config.settings import settings

# bcrypt truncates at 72 bytes; we truncate explicitly for consistent hashing/verification
_BCRYPT_MAX_PASSWORD_BYTES = 72


class SecurityUtils:
    """Security utilities for JWT and OAuth token handling"""
    
    @staticmethod
    def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """
        Create a JWT access token.
        
        Args:
            data: Payload to encode in the token
            expires_delta: Optional custom expiration time
            
        Returns:
            Encoded JWT token string
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "access"
        })
        
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def create_refresh_token(data: Dict[str, Any]) -> str:
        """
        Create a JWT refresh token with longer expiration.
        
        Args:
            data: Payload to encode in the token
            
        Returns:
            Encoded JWT refresh token string
        """
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        
        to_encode.update({
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "refresh"
        })
        
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str, token_type: str = "access") -> Optional[Dict[str, Any]]:
        """
        Verify and decode a JWT token.
        
        Args:
            token: JWT token to verify
            token_type: Expected token type ('access' or 'refresh')
            
        Returns:
            Decoded payload if valid, None otherwise
        """
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM]
            )
            
            # Verify token type
            if payload.get("type") != token_type:
                return None
            
            # Check expiration
            exp = payload.get("exp")
            if exp and datetime.utcnow() > datetime.fromtimestamp(exp):
                return None
            
            return payload
            
        except JWTError:
            return None
    
    @staticmethod
    async def verify_google_token(token: str) -> Optional[Dict[str, Any]]:
        """
        Verify Google ID token using Google's public keys.

        Args:
            token: Google ID token to verify

        Returns:
            Decoded token payload if valid.

        Raises:
            ValueError: With a descriptive message if verification fails (e.g. wrong audience, expired).
        """
        # Audience: allow single client ID or multiple (e.g. web + backend)
        audience = settings.GOOGLE_CLIENT_ID
        if settings.GOOGLE_CLIENT_IDS:
            audience = [x.strip() for x in settings.GOOGLE_CLIENT_IDS.split(",") if x.strip()]
        if not audience:
            audience = [settings.GOOGLE_CLIENT_ID]
        if isinstance(audience, str):
            audience = [audience]

        try:
            # Allow clock skew so server time slightly behind/forward vs Google still works
            clock_skew = settings.GOOGLE_CLOCK_SKEW_SECONDS
            idinfo = id_token.verify_oauth2_token(
                token,
                google_requests.Request(),
                audience,
                clock_skew_in_seconds=clock_skew,
            )
        except ValueError as e:
            # Re-raise so caller can return a helpful message (e.g. "Wrong audience", "Token expired")
            raise ValueError(f"Invalid ID token: {e}") from e

        # Verify the issuer (Google may use either format)
        iss = idinfo.get("iss")
        if iss not in ("accounts.google.com", "https://accounts.google.com"):
            raise ValueError("Invalid ID token: unexpected issuer")

        return idinfo
    
    @staticmethod
    def generate_state_token() -> str:
        """
        Generate a secure random state token for OAuth CSRF protection.
        
        Returns:
            Random state token string
        """
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def create_oauth_state(state_token: str) -> str:
        """
        Create a signed state parameter for OAuth flow.
        Protects against CSRF attacks.
        
        Args:
            state_token: Random state token
            
        Returns:
            Signed state parameter
        """
        data = {
            "state": state_token,
            "exp": datetime.utcnow() + timedelta(minutes=10)
        }
        return jwt.encode(data, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    
    @staticmethod
    def verify_oauth_state(state: str) -> Optional[str]:
        """
        Verify the OAuth state parameter.
        
        Args:
            state: Signed state parameter to verify
            
        Returns:
            Original state token if valid, None otherwise
        """
        try:
            payload = jwt.decode(state, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            return payload.get("state")
        except JWTError:
            return None

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a plain password for storage (bcrypt). Password truncated at 72 bytes."""
        raw = password.encode("utf-8")[: _BCRYPT_MAX_PASSWORD_BYTES]
        return bcrypt.hashpw(raw, bcrypt.gensalt()).decode("utf-8")

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a plain password against a bcrypt hash."""
        raw = plain_password.encode("utf-8")[: _BCRYPT_MAX_PASSWORD_BYTES]
        return bcrypt.checkpw(raw, hashed_password.encode("utf-8"))


# Create singleton instance
security = SecurityUtils()
