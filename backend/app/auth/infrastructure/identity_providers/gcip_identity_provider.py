# app/auth/infrastructure/identity_providers/gcip_identity_provider.py

import httpx
import jwt
from functools import lru_cache
from jwt import PyJWKClient

from app.auth.domain.entities.user import IdentityProviderUser
from app.auth.domain.interfaces.identity_provider import IdentityProvider
from app.settings import settings


class GCIPIdentityProvider(IdentityProvider):
    PROVIDERS = {
        "google": "google.com",
        "microsoft": "microsoft.com",
    }

    def __init__(self, api_key: str, project_id: str):
        self.api_key = api_key
        self.project_id = project_id

    async def login_with_credentials(
        self,
        email: str,
        password: str,
    ) -> IdentityProviderUser | None:
        try:
            data = await self._sign_in(email, password)
        except ValueError:
            # Invalid credentials
            return None

        id_token = data.get("idToken")
        if not id_token:
            return None

        # Verify Firebase/Identity Platform token
        claims = self._verify_firebase_token(id_token)

        return IdentityProviderUser.create(
            user_id=claims["sub"],
            email=claims["email"],
            provider="google"
        )

    async def _sign_in(self, email: str, password: str) -> dict:
        url = (
            "https://identitytoolkit.googleapis.com/v1/"
            f"accounts:signInWithPassword?key={self.api_key}"
        )

        async with httpx.AsyncClient() as client:
            resp = await client.post(url, json={
                "email": email,
                "password": password,
                "returnSecureToken": True,
            })

        if resp.status_code != 200:
            raise ValueError("GCIP authentication failed")

        return resp.json()

    async def get_sso_authorization_url(self, provider: str) -> str:
        """Generate Google OAuth authorization URL"""
        # For standard Google OAuth, we don't need providerId
        return (
            "https://accounts.google.com/o/oauth2/v2/auth"
            f"?client_id={settings.gcip_oauth_client_id}"
            f"&redirect_uri={settings.sso_redirect_uri}"
            f"&response_type=code"
            f"&scope=openid%20email%20profile"
            f"&prompt=select_account"
            f"&access_type=offline"
        )

    async def verify_sso(
        self,
        provider: str,
        code: str,
    ) -> IdentityProviderUser | None:
        """
        Exchange authorization code with Google OAuth, then verify with Identity Platform
        """
        token_url = "https://oauth2.googleapis.com/token"
        
        token_payload = {
            "code": code,
            "client_id": settings.gcip_oauth_client_id,
            "client_secret": settings.gcip_oauth_client_secret,
            "redirect_uri": settings.sso_redirect_uri,
            "grant_type": "authorization_code",
        }

        async with httpx.AsyncClient() as client:
            token_resp = await client.post(token_url, data=token_payload)

        if token_resp.status_code != 200:
            raise ValueError(f"Google token exchange failed: {token_resp.text}")

        token_data = token_resp.json()
        
        id_token = token_data.get("id_token")
        if not id_token:
            raise ValueError("No ID token in Google response")

        claims = self._verify_oauth_token(id_token)

        return IdentityProviderUser.create(
            user_id=claims["sub"],
            email=claims["email"],
            provider="google"
        )

    def _verify_firebase_token(self, id_token: str) -> dict:
        """Verify Firebase/Identity Platform ID token"""
        signing_key = self._firebase_jwk_client().get_signing_key_from_jwt(id_token)

        return jwt.decode(
            id_token,
            signing_key.key,
            algorithms=["RS256"],
            audience=self.project_id,
            issuer=f"https://securetoken.google.com/{self.project_id}",
        )

    def _verify_oauth_token(self, id_token: str) -> dict:
        """Verify Google OAuth ID token"""
        signing_key = self._google_oauth_jwk_client().get_signing_key_from_jwt(id_token)

        return jwt.decode(
            id_token,
            signing_key.key,
            algorithms=["RS256"],
            audience=settings.gcip_oauth_client_id,  # OAuth client ID
            issuer="https://accounts.google.com",     # Google OAuth issuer
        )

    @staticmethod
    @lru_cache
    def _google_oauth_jwk_client() -> PyJWKClient:
        """JWK client for Google OAuth tokens (not Firebase tokens)"""
        return PyJWKClient("https://www.googleapis.com/oauth2/v3/certs")

    @staticmethod
    @lru_cache
    def _firebase_jwk_client() -> PyJWKClient:
        """JWK client for Firebase/Identity Platform tokens"""
        return PyJWKClient(
            "https://www.googleapis.com/service_accounts/v1/jwk/securetoken@system.gserviceaccount.com"
        )

    def _provider_id(self, provider: str) -> str:
        if provider not in self.PROVIDERS:
            raise ValueError(f"Unsupported SSO provider: {provider}")
        return self.PROVIDERS[provider]
