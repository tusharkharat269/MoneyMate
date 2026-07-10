from typing import Dict, Any, Optional
import httpx
from urllib.parse import urlencode
from app.config.settings import settings
from app.config.security import security


class GoogleOAuthService:
    """Service for handling Google OAuth 2.0 flow"""
    
    # Google OAuth endpoints
    AUTHORIZATION_URL = "https://accounts.google.com/o/oauth2/v2/auth"
    TOKEN_URL = "https://oauth2.googleapis.com/token"
    USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"
    
    # Required scopes for Google OAuth
    SCOPES = [
        "openid",
        "https://www.googleapis.com/auth/userinfo.email",
        "https://www.googleapis.com/auth/userinfo.profile"
    ]
    
    @classmethod
    def get_authorization_url(cls, state: str) -> str:
        """
        Generate Google OAuth authorization URL.
        
        Args:
            state: CSRF protection state token
            
        Returns:
            Google authorization URL
        """
        params = {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": " ".join(cls.SCOPES),
            "state": state,
            "access_type": "offline",  # Request refresh token
            "prompt": "consent"  # Force consent screen to get refresh token
        }
        
        return f"{cls.AUTHORIZATION_URL}?{urlencode(params)}"
    
    @classmethod
    async def exchange_code_for_token(cls, code: str) -> Optional[Dict[str, Any]]:
        """
        Exchange authorization code for access token.
        
        Args:
            code: Authorization code from Google
            
        Returns:
            Token response containing access_token, id_token, etc.
        """
        data = {
            "code": code,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code"
        }
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(cls.TOKEN_URL, data=data)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                print(f"Error exchanging code for token: {e}")
                return None
    
    @classmethod
    async def get_user_info(cls, access_token: str) -> Optional[Dict[str, Any]]:
        """
        Get user information from Google using access token.
        
        Args:
            access_token: Google access token
            
        Returns:
            User information dictionary
        """
        headers = {"Authorization": f"Bearer {access_token}"}
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(cls.USERINFO_URL, headers=headers)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as e:
                print(f"Error fetching user info: {e}")
                return None
    
    @classmethod
    async def verify_id_token(cls, id_token_str: str) -> Optional[Dict[str, Any]]:
        """
        Verify Google ID token and extract user information.
        This is the recommended approach for security.

        Args:
            id_token_str: Google ID token

        Returns:
            Verified user information from token

        Raises:
            ValueError: If token is invalid (wrong audience, expired, etc.)
        """
        return await security.verify_google_token(id_token_str)


# Create singleton instance
google_oauth = GoogleOAuthService()
